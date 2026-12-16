<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 7 Storage Engine · fetched 2026-11-19 -->

# Storage Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/execution/operator/persistent/physical_batch_insert.cpp](src/execution/operator/persistent/physical_batch_insert.cpp)
- [src/execution/operator/persistent/physical_insert.cpp](src/execution/operator/persistent/physical_insert.cpp)
- [src/include/duckdb/execution/operator/persistent/physical_batch_insert.hpp](src/include/duckdb/execution/operator/persistent/physical_batch_insert.hpp)
- [src/include/duckdb/storage/data_table.hpp](src/include/duckdb/storage/data_table.hpp)
- [src/include/duckdb/storage/table/array_column_data.hpp](src/include/duckdb/storage/table/array_column_data.hpp)
- [src/include/duckdb/storage/table/column_data.hpp](src/include/duckdb/storage/table/column_data.hpp)
- [src/include/duckdb/storage/table/list_column_data.hpp](src/include/duckdb/storage/table/list_column_data.hpp)
- [src/include/duckdb/storage/table/row_group.hpp](src/include/duckdb/storage/table/row_group.hpp)
- [src/include/duckdb/storage/table/row_group_collection.hpp](src/include/duckdb/storage/table/row_group_collection.hpp)
- [src/include/duckdb/storage/table/scan_state.hpp](src/include/duckdb/storage/table/scan_state.hpp)
- [src/include/duckdb/storage/table/segment_tree.hpp](src/include/duckdb/storage/table/segment_tree.hpp)
- [src/include/duckdb/storage/table/standard_column_data.hpp](src/include/duckdb/storage/table/standard_column_data.hpp)
- [src/include/duckdb/storage/table/struct_column_data.hpp](src/include/duckdb/storage/table/struct_column_data.hpp)
- [src/include/duckdb/storage/table/table_index_list.hpp](src/include/duckdb/storage/table/table_index_list.hpp)
- [src/include/duckdb/storage/table/validity_column_data.hpp](src/include/duckdb/storage/table/validity_column_data.hpp)
- [src/include/duckdb/transaction/local_storage.hpp](src/include/duckdb/transaction/local_storage.hpp)
- [src/storage/data_table.cpp](src/storage/data_table.cpp)
- [src/storage/local_storage.cpp](src/storage/local_storage.cpp)
- [src/storage/table/array_column_data.cpp](src/storage/table/array_column_data.cpp)
- [src/storage/table/column_data.cpp](src/storage/table/column_data.cpp)
- [src/storage/table/list_column_data.cpp](src/storage/table/list_column_data.cpp)
- [src/storage/table/row_group.cpp](src/storage/table/row_group.cpp)
- [src/storage/table/row_group_collection.cpp](src/storage/table/row_group_collection.cpp)
- [src/storage/table/scan_state.cpp](src/storage/table/scan_state.cpp)
- [src/storage/table/standard_column_data.cpp](src/storage/table/standard_column_data.cpp)
- [src/storage/table/struct_column_data.cpp](src/storage/table/struct_column_data.cpp)
- [src/storage/table/validity_column_data.cpp](src/storage/table/validity_column_data.cpp)
- [src/storage/table_index_list.cpp](src/storage/table_index_list.cpp)

</details>



## Purpose and scope

DuckDB’s storage engine manages persistent table data and its interaction with transaction-local changes. Its table-storage path connects `DataTable` to a `RowGroupCollection`, which organizes rows into row groups; each row group holds column data. Transaction-local storage and index structures participate in writes. This page is a high-level map; subsystem details are covered by the child pages. [src/include/duckdb/storage/data_table.hpp:68-84](), [src/storage/data_table.cpp:74-92](), [src/storage/local_storage.cpp:24-34]()

Sources: [src/include/duckdb/storage/data_table.hpp:68-84](), [src/storage/data_table.cpp:74-92](), [src/storage/local_storage.cpp:24-34]()

For details on specific subsystems, see the child pages:

- [Table Storage and Transactions](#7.1) — `DataTable`, `LocalStorage`, and transaction-local data management, including MVCC and commit/rollback.
- [Row Groups and Column Data](#7.2) — `RowGroup`, `RowGroupCollection`, `ColumnData`, and the organization of table data.
- [Insert, Update, and Index Operations](#7.3) — Physical data-modification operators, constraint and conflict handling, and indexes.
- [Block Manager, WAL, and Checkpointing](#7.4) — Persistent blocks, WAL, checkpointing, metadata, compatibility, and encryption.
- [Buffer Management and Compression](#7.5) — Buffer management, temporary storage, and storage compression.
- [File Systems and External File Cache](#7.6) — File-system abstractions and caching for external files.

Sources: [src/include/duckdb/storage/data_table.hpp:68-84](), [src/storage/data_table.cpp:30-43](), [src/storage/table/row_group.hpp:139-163](), [src/storage/table/column_data.cpp:12-28](), [src/storage/table/table_index_list.hpp:38-69]()

---

## Architecture Overview

A physical `DataTable` initializes a `RowGroupCollection` for its column types. The collection manages row groups, and each `RowGroup` holds column data that can be loaded as needed. This hierarchy is the core of the persistent table-data path. [src/storage/data_table.cpp:74-92](), [src/storage/table/row_group_collection.cpp:143-156](), [src/storage/table/row_group.cpp:48-68]()

### Storage hierarchy

```mermaid
graph TD
    DT["DataTable"] --> RGC["RowGroupCollection"]
    RGC --> RG["RowGroup"]
    RG --> CD["ColumnData"]
    CD --> SEG["Column segments"]
```

Sources: [src/storage/data_table.cpp:74-92](), [src/storage/table/row_group_collection.cpp:143-156](), [src/storage/table/row_group.cpp:48-68](), [src/storage/table/column_data.cpp:132-153]()

### From storage concepts to code entities

This diagram maps the table-storage terms to the main code entities involved in constructing and traversing the hierarchy. [src/storage/data_table.cpp:74-92](), [src/storage/table/row_group_collection.cpp:100-137](), [src/storage/table/row_group.cpp:42-68]()

```mermaid
graph LR
    TABLE["Physical table"] --> DT["DataTable"]
    GROUPS["Collection of row groups"] --> RGC["RowGroupCollection"]
    GROUP["Rows plus column data"] --> RG["RowGroup"]
    COLUMN["Stored column"] --> CD["ColumnData"]
    DT --> RGC
    RGC --> RG
    RG --> CD
```

Sources: [src/storage/data_table.cpp:74-92](), [src/storage/table/row_group_collection.cpp:100-137](), [src/storage/table/row_group.cpp:42-68]()

Sources: [src/storage/data_table.cpp:74-92](), [src/storage/table/row_group_collection.cpp:100-137](), [src/storage/table/row_group.cpp:42-68]()

---

## DataTable: Physical Table Representation

`DataTable` represents a physical table and owns its column definitions and row-group collection. When constructed, it creates the collection and initializes it from persistent table data when present, or initializes it empty otherwise. Its interface includes table scanning and transaction-local append operations. For details on table representation and transaction management, see [Table Storage and Transactions](#7.1). [src/include/duckdb/storage/data_table.hpp:68-84](), [src/include/duckdb/storage/data_table.hpp:99-145](), [src/storage/data_table.cpp:74-92]()

### DataTable structure

```mermaid
classDiagram
    class DataTable {
        +AttachedDatabase db
        +GetTypes()
        +InitializeScan()
        +Scan()
        +LocalAppend()
        +Fetch()
    }
    class DataTableInfo {
        +BindIndexes()
        +IsTemporary()
    }
    class RowGroupCollection {
        +Initialize()
        +InitializeEmpty()
        +Verify()
    }
    DataTable --> DataTableInfo
    DataTable --> RowGroupCollection
```

`DataTableInfo` carries table-associated information, including index binding; `RowGroupCollection` is initialized by `DataTable` to represent its row data. [src/storage/data_table.cpp:48-60](), [src/storage/data_table.cpp:74-92]()

Sources: [src/include/duckdb/storage/data_table.hpp:68-145](), [src/storage/data_table.cpp:48-60](), [src/storage/data_table.cpp:74-92]()

---

## Row Groups, Column Data, and Compression

`RowGroupCollection` manages the table’s row groups. A `RowGroup` contains column data and version information; its persistent-data constructor creates the appropriate `ColumnData` instances for the table’s types. `ColumnData` provides the scan and segment-level storage interface. For details on row-group layout and column types, see [Row Groups and Column Data](#7.2); for storage compression, see [Buffer Management and Compression](#7.5). [src/storage/table/row_group_collection.cpp:143-156](), [src/storage/table/row_group.cpp:42-83](), [src/storage/table/column_data.cpp:61-69](), [src/storage/table/column_data.cpp:132-153]()

Sources: [src/storage/table/row_group_collection.cpp:143-156](), [src/storage/table/row_group.cpp:42-83](), [src/storage/table/column_data.cpp:61-69](), [src/storage/table/column_data.cpp:132-153]()

---

## Insert, Update, and Index Operations

`PhysicalInsert` binds indexes for its target table and maintains insert state, while `PhysicalBatchInsert` uses a preferred batch size based on the table’s row-group size. `TableIndexList` provides the table-level interface for maintaining index entries and applying appends or removals. For details on modification operators, constraints, conflicts, and ART indexes, see [Insert, Update, and Index Operations](#7.3). [src/execution/operator/persistent/physical_insert.cpp:82-104](), [src/execution/operator/persistent/physical_batch_insert.cpp:21-37](), [src/storage/table/table_index_list.hpp:38-69]()

Sources: [src/execution/operator/persistent/physical_insert.cpp:82-104](), [src/execution/operator/persistent/physical_batch_insert.cpp:21-37](), [src/storage/table/table_index_list.hpp:38-69]()

---

## Block Management, Checkpointing, and WAL

The table-storage code connects to persistence-related components including `StorageManager`, `TableDataWriter`, and WAL and transaction interfaces. The details of block allocation, WAL replay, checkpointing, metadata, and storage compatibility belong in [Block Manager, WAL, and Checkpointing](#7.4). [src/storage/data_table.cpp:30-43](), [src/include/duckdb/storage/data_table.hpp:36-44]()

Sources: [src/storage/data_table.cpp:30-43](), [src/include/duckdb/storage/data_table.hpp:36-44]()

---

## Buffer Management and File Systems

Storage components connect table and column data to block-management interfaces, while the broader engine also has separate buffer-management and file-system subsystems. This page does not detail those implementations: see [Buffer Management and Compression](#7.5) and [File Systems and External File Cache](#7.6). [src/storage/table/column_data.cpp:18-28](), [src/storage/table/row_group_collection.cpp:30-34]()

Sources: [src/storage/table/column_data.cpp:18-28](), [src/storage/table/row_group_collection.cpp:30-34]()

---

## Child Pages

- [Table Storage and Transactions](#7.1)
- [Row Groups and Column Data](#7.2)
- [Insert, Update, and Index Operations](#7.3)
- [Block Manager, WAL, and Checkpointing](#7.4)
- [Buffer Management and Compression](#7.5)
- [File Systems and External File Cache](#7.6)

Sources: [src/include/duckdb/storage/data_table.hpp:68-145](), [src/storage/table/row_group.hpp:139-163](), [src/storage/table/table_index_list.hpp:38-69]()

---

