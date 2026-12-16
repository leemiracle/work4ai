<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 16 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate_enum_util.py](scripts/generate_enum_util.py)
- [src/common/enum_util.cpp](src/common/enum_util.cpp)
- [src/common/enums/optimizer_type.cpp](src/common/enums/optimizer_type.cpp)
- [src/common/types/data_chunk.cpp](src/common/types/data_chunk.cpp)
- [src/common/types/vector.cpp](src/common/types/vector.cpp)
- [src/common/types/vector_buffer.cpp](src/common/types/vector_buffer.cpp)
- [src/common/types/vector_cache.cpp](src/common/types/vector_cache.cpp)
- [src/common/vector/array_vector.cpp](src/common/vector/array_vector.cpp)
- [src/common/vector/dictionary_vector.cpp](src/common/vector/dictionary_vector.cpp)
- [src/common/vector/flat_vector.cpp](src/common/vector/flat_vector.cpp)
- [src/common/vector/fsst_vector.cpp](src/common/vector/fsst_vector.cpp)
- [src/common/vector/list_vector.cpp](src/common/vector/list_vector.cpp)
- [src/common/vector/sequence_vector.cpp](src/common/vector/sequence_vector.cpp)
- [src/common/vector/shredded_vector.cpp](src/common/vector/shredded_vector.cpp)
- [src/common/vector/string_vector.cpp](src/common/vector/string_vector.cpp)
- [src/common/vector/struct_vector.cpp](src/common/vector/struct_vector.cpp)
- [src/common/vector_operations/vector_copy.cpp](src/common/vector_operations/vector_copy.cpp)
- [src/execution/operator/persistent/physical_batch_insert.cpp](src/execution/operator/persistent/physical_batch_insert.cpp)
- [src/execution/operator/persistent/physical_insert.cpp](src/execution/operator/persistent/physical_insert.cpp)
- [src/execution/operator/projection/physical_unnest.cpp](src/execution/operator/projection/physical_unnest.cpp)
- [src/include/duckdb/common/enum_util.hpp](src/include/duckdb/common/enum_util.hpp)
- [src/include/duckdb/common/enums/checkpoint_abort.hpp](src/include/duckdb/common/enums/checkpoint_abort.hpp)
- [src/include/duckdb/common/enums/metric_type.hpp](src/include/duckdb/common/enums/metric_type.hpp)
- [src/include/duckdb/common/enums/optimizer_type.hpp](src/include/duckdb/common/enums/optimizer_type.hpp)
- [src/include/duckdb/common/types/data_chunk.hpp](src/include/duckdb/common/types/data_chunk.hpp)
- [src/include/duckdb/common/types/vector.hpp](src/include/duckdb/common/types/vector.hpp)
- [src/include/duckdb/common/types/vector_buffer.hpp](src/include/duckdb/common/types/vector_buffer.hpp)
- [src/include/duckdb/common/vector/array_vector.hpp](src/include/duckdb/common/vector/array_vector.hpp)
- [src/include/duckdb/common/vector/dictionary_vector.hpp](src/include/duckdb/common/vector/dictionary_vector.hpp)
- [src/include/duckdb/common/vector/flat_vector.hpp](src/include/duckdb/common/vector/flat_vector.hpp)
- [src/include/duckdb/common/vector/fsst_vector.hpp](src/include/duckdb/common/vector/fsst_vector.hpp)
- [src/include/duckdb/common/vector/list_vector.hpp](src/include/duckdb/common/vector/list_vector.hpp)
- [src/include/duckdb/common/vector/sequence_vector.hpp](src/include/duckdb/common/vector/sequence_vector.hpp)
- [src/include/duckdb/common/vector/shredded_vector.hpp](src/include/duckdb/common/vector/shredded_vector.hpp)
- [src/include/duckdb/common/vector/string_vector.hpp](src/include/duckdb/common/vector/string_vector.hpp)
- [src/include/duckdb/common/vector/struct_vector.hpp](src/include/duckdb/common/vector/struct_vector.hpp)
- [src/include/duckdb/execution/operator/join/join_filter_pushdown.hpp](src/include/duckdb/execution/operator/join/join_filter_pushdown.hpp)
- [src/include/duckdb/execution/operator/persistent/physical_batch_insert.hpp](src/include/duckdb/execution/operator/persistent/physical_batch_insert.hpp)
- [src/include/duckdb/execution/operator/projection/physical_unnest.hpp](src/include/duckdb/execution/operator/projection/physical_unnest.hpp)
- [src/include/duckdb/optimizer/join_filter_pushdown_optimizer.hpp](src/include/duckdb/optimizer/join_filter_pushdown_optimizer.hpp)
- [src/include/duckdb/optimizer/rule/list.hpp](src/include/duckdb/optimizer/rule/list.hpp)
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
- [src/optimizer/CMakeLists.txt](src/optimizer/CMakeLists.txt)
- [src/optimizer/join_filter_pushdown_optimizer.cpp](src/optimizer/join_filter_pushdown_optimizer.cpp)
- [src/optimizer/optimizer.cpp](src/optimizer/optimizer.cpp)
- [src/optimizer/rule/CMakeLists.txt](src/optimizer/rule/CMakeLists.txt)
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
- [test/optimizer/pushdown/join_filter_pushdown_right_anti.test](test/optimizer/pushdown/join_filter_pushdown_right_anti.test)
- [test/sql/optimizer/secure_view_join_filter_pushdown.test](test/sql/optimizer/secure_view_join_filter_pushdown.test)
- [test/sql/pragma/profiling/test_all_profiling_settings.test](test/sql/pragma/profiling/test_all_profiling_settings.test)
- [test/sql/pragma/profiling/test_custom_profiling_optimizer_settings.test](test/sql/pragma/profiling/test_custom_profiling_optimizer_settings.test)
- [test/sql/pragma/profiling/test_custom_profiling_using_groups.test](test/sql/pragma/profiling/test_custom_profiling_using_groups.test)
- [test/sql/pragma/profiling/test_default_profiling_settings.test](test/sql/pragma/profiling/test_default_profiling_settings.test)
- [test/sql/storage/attach/attach_autocheckpoint_in_memory.test](test/sql/storage/attach/attach_autocheckpoint_in_memory.test)
- [test/sql/storage/attach/attach_autocheckpoint_propagation.test](test/sql/storage/attach/attach_autocheckpoint_propagation.test)
- [test/sql/storage/attach/attach_invalidation.test](test/sql/storage/attach/attach_invalidation.test)
- [test/sql/storage/attach/attach_invalidation_sibling_commit.test](test/sql/storage/attach/attach_invalidation_sibling_commit.test)
- [test/sql/storage/attach/attach_invalidation_sibling_rollback.test](test/sql/storage/attach/attach_invalidation_sibling_rollback.test)
- [test/sql/storage/checkpoint/initial_database_autocheckpoint_failure.test](test/sql/storage/checkpoint/initial_database_autocheckpoint_failure.test)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the DuckDB project. It is intended for onboarding engineers to bridge the gap between high-level database concepts and their specific implementations in the DuckDB source code.

## Core System Entities

The following diagram illustrates the relationship between the primary classes involved in the lifecycle of a DuckDB instance and a client session.

### System Hierarchy Diagram

```mermaid
graph TD
    subgraph "Global_Scope"
        DatabaseInstance["DatabaseInstance"] -- "owns" --> DatabaseManager["DatabaseManager"]
        DatabaseInstance["DatabaseInstance"] -- "owns" --> DBConfig["DBConfig"]
        DatabaseInstance["DatabaseInstance"] -- "owns" --> StorageManager["StorageManager"]
        DatabaseManager["DatabaseManager"] -- "manages" --> AttachedDatabase["AttachedDatabase"]
    end

    subgraph "Session_Scope"
        Connection["Connection"] -- "wraps" --> ClientContext["ClientContext"]
        ClientContext["ClientContext"] -- "references" --> DatabaseInstance["DatabaseInstance"]
        ClientContext["ClientContext"] -- "owns" --> ClientData["ClientData"]
        ClientContext["ClientContext"] -- "owns" --> TransactionContext["TransactionContext"]
        ClientContext["ClientContext"] -- "manages" --> ActiveQueryContext["ActiveQueryContext"]
    end

    AttachedDatabase["AttachedDatabase"] -- "contains" --> Catalog["Catalog"]
    AttachedDatabase["AttachedDatabase"] -- "contains" --> DataTable["DataTable"]
```

Sources: [src/main/database.cpp:121-126](), [src/main/database.cpp:180-207](), [src/main/client_context.cpp:79-105](), [src/storage/data_table.cpp:71-89]()

### Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AttachedDatabase** | A database file (or in-memory store) connected to the current instance. Every instance has at least a `system` and a `temp` database. | [src/main/database.cpp:180-207]() |
| **ClientContext** | The central state for a single client session. It manages the query lifecycle, transactions, and session-local settings. | [src/main/client_context.cpp:191-210]() |
| **DatabaseInstance** | The global object representing the running DuckDB engine. Shared across all connections. | [src/main/database.cpp:77-81]() |
| **DBConfig** | Global configuration settings for the `DatabaseInstance`, established at startup. It contains `DBConfigOptions`. | [src/main/config.cpp:67-150](), [src/include/duckdb/main/config.hpp:72-152]() |
| **DataTableInfo** | Metadata container for a `DataTable`, shared across different versions of a table during `ALTER` operations. | [src/storage/data_table.cpp:44-49]() |
| **ActiveQueryContext** | Holds the state of the query currently being executed by a `ClientContext`, including the `Executor` and `ProgressBar`. | [src/main/client_context.cpp:79-105]() |

Sources: [src/main/database.cpp:77-207](), [src/main/client_context.cpp:79-210](), [src/storage/data_table.cpp:44-49]()

---

## Data Model and Types

DuckDB uses a vectorized, columnar data model. Data is processed in batches rather than row-by-row.

### Vector and DataChunk Architecture

```mermaid
graph BT
    subgraph "Code_Entity_Space"
        Vector["Vector"] -- "contains" --> VectorBuffer["VectorBuffer"]
        Vector["Vector"] -- "uses" --> ValidityMask["ValidityMask"]
        DataChunk["DataChunk"] -- "holds_N" --> Vector["Vector"]
        Vector["Vector"] -- "typed_by" --> LogicalType["LogicalType"]
    end

    subgraph "Natural_Language_Space"
        ColumnBatch["Column_Batch"] -.-> Vector["Vector"]
        QueryBatch["Query_Batch"] -.-> DataChunk["DataChunk"]
        NullBitset["Null_Bitset"] -.-> ValidityMask["ValidityMask"]
        SQLType["SQL_Type"] -.-> LogicalType["LogicalType"]
    end
```

Sources: [src/common/types/vector.cpp:30-32](), [src/include/duckdb/common/types/vector.hpp:1-50](), [src/common/types/data_chunk.cpp:1-50](), [src/common/types.cpp:40-49]()

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DataChunk** | A collection of `Vector` objects representing a horizontal slice of a table (a batch of rows). This is the unit of data passed between operators. | [src/common/types/data_chunk.cpp:1-50]() |
| **LogicalType** | The SQL-level type (e.g., `VARCHAR`, `TIMESTAMP`). It contains metadata like decimal width/scale or struct member names. | [src/common/types.cpp:40-49]() |
| **PhysicalType** | The underlying C++ storage type (e.g., `INT32`, `VARCHAR`). Multiple `LogicalTypes` map to one `PhysicalType`. | [src/common/types.cpp:63-174]() |
| **SelectionVector** | An array of indices used to "view" a subset of a `Vector` without copying data. Essential for filter pushdown. | [src/common/types/vector.cpp:64-67]() |
| **Vector** | A 1D array of data of a single type. Vectors can be `FLAT`, `CONSTANT`, `DICTIONARY`, `SEQUENCE`, `FSST`, or `SHREDDED`. | [src/common/types/vector.cpp:1-10]() |
| **VectorBuffer** | The underlying memory management class for `Vector` data. | [src/common/types/vector.cpp:30-32](), [src/include/duckdb/common/types/vector_buffer.hpp:1-20]() |

Sources: [src/common/types/vector.cpp:1-67](), [src/include/duckdb/common/types/vector.hpp:1-50](), [src/common/types/data_chunk.cpp:1-50]()

---

## Storage Engine Concepts

DuckDB’s storage engine is optimized for analytical workloads using a versioned, block-based architecture.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Block** | The unit of I/O. Data is persisted in blocks on disk managed by the `BufferManager`. | [src/main/config.cpp:95-95]() |
| **ColumnData** | Manages the storage and retrieval of a single column within a `RowGroup`. | [src/storage/table/row_group.cpp:157-171](), [src/storage/table/column_data.cpp:1-50]() |
| **DataTable** | The physical implementation of a table, managing `RowGroup` collections and MVCC. | [src/storage/data_table.cpp:71-89]() |
| **LocalStorage** | Buffer for uncommitted data belonging to a specific transaction (e.g., for `INSERT` or `UPDATE`). | [src/storage/local_storage.cpp:1-50]() |
| **RowGroup** | A horizontal partition of a table (default 122,880 rows) stored contiguously. | [src/storage/table/row_group.cpp:40-44]() |
| **RowGroupCollection** | A segment tree of `RowGroup` objects that forms the physical data of a `DataTable`. | [src/storage/table/row_group_collection.cpp:134-156]() |
| **SegmentTree** | A data structure used to manage collections of segments (like `RowGroup` or `ColumnSegment`) based on row ID ranges. | [src/storage/table/row_group_collection.cpp:101-103]() |
| **VacuumIndexStrategy** | Strategy for updating indexes during a vacuum/checkpoint (REMAP, REBUILD, KEEP_ROW_IDS, NO_INDEXES). | [src/storage/table/row_group_collection.cpp:81-94]() |
| **MVCC** | Multi-Version Concurrency Control mechanism implemented via `RowVersionManager` and `ChunkInfo` to support concurrent transactions without locks. | [src/storage/table/row_group.cpp:40-44](), [src/storage/data_table.cpp:71-89]() |
| **ART** | Adaptive Radix Tree, an in-memory indexing structure used for primary keys and secondary indexes. | [src/storage/table/row_group_collection.cpp:9-45]() |
| **FSST** | Fast Static Symbol Table compression, used for high-speed string compression in vectors and columns. | [src/common/types/vector.cpp:13-13](), [src/storage/table/column_data.cpp:1-50]() |
| **ALP** | Adaptive Lossless Floating-Point compression, used for efficient floating-point data compression. | [src/storage/table/column_data.cpp:1-50]() |
| **Shredding** | The transformation of semi-structured or complex types (like `VARIANT` or `GEOMETRY`) into decomposed primitive columns for efficient storage and querying. | [src/common/types/vector.cpp:7-7](), [src/function/variant/variant_shredding.hpp:1-20]() |

Sources: [src/storage/data_table.cpp:71-89](), [src/storage/table/row_group.cpp:40-44](), [src/storage/table/row_group_collection.cpp:9-156](), [src/storage/table/column_data.cpp:1-50]()

---

## Execution and Optimization

DuckDB uses a Pull-Based Vectorized Execution model with a pipeline-based scheduler.

### Join Execution Flow

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        InputData["Input_Data"]
        HashTable["Hash_Table"]
        JoinedResult["Joined_Result"]
    end

    subgraph "Code_Entity_Space"
        InputData["Input_Data"] --> PhysicalHashJoin["PhysicalHashJoin"]
        PhysicalHashJoin["PhysicalHashJoin"] -- "Builds" --> JoinHashTable["JoinHashTable"]
        JoinHashTable["JoinHashTable"] -- "Stores" --> TupleDataCollection["TupleDataCollection"]
        JoinHashTable["JoinHashTable"] -- "Uses" --> RadixPartitionedTupleData["RadixPartitionedTupleData"]
        PhysicalHashJoin["PhysicalHashJoin"] -- "Probes" --> JoinHashTable["JoinHashTable"]
        JoinHashTable["JoinHashTable"] --> JoinedResult["Joined_Result"]
    end
```

Sources: [src/execution/operator/join/physical_hash_join.cpp:45-53](), [src/execution/join_hashtable.cpp:49-57](), [src/execution/join_hashtable.cpp:136-140]()

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **JoinHashTable** | A specialized hash table used for `PhysicalHashJoin`. Supports partitioned and external (out-of-core) joins. | [src/execution/join_hashtable.cpp:49-146]() |
| **PhysicalOperator** | A node in the physical plan that implements a specific database operation (e.g., `PhysicalHashJoin`). | [src/execution/operator/join/physical_hash_join.cpp:45-53]() |
| **QueryProfiler** | Tracks timing and metrics for each operator and optimization pass. | [src/main/query_profiler.cpp:75-78]() |
| **TupleDataCollection** | A flexible container for storing row-based data, used extensively by the `JoinHashTable`. | [src/execution/join_hashtable.cpp:136-137]() |
| **RadixPartitioning** | Mechanism for partitioning data into smaller chunks based on hash bits, used for large joins and aggregates. | [src/execution/join_hashtable.cpp:138-140](), [src/common/radix_partitioning.cpp:1-50]() |
| **ResidualPredicateInfo** | Metadata for non-equality conditions in a join that must be evaluated after hash table probing. | [src/execution/operator/join/physical_hash_join.cpp:71-72]() |
| **Sink/Source** | The execution phases of physical operators; `Sink` accumulates input data (e.g., building a hash table), while `Source` produces output data (e.g., probing or scanning). | [src/execution/operator/join/physical_hash_join.cpp:45-53]() |
| **Delim Join** | `PhysicalDelimJoin`, a specialized join operator used to handle correlated subqueries by uncorrelating and materializing delimiter columns. | [src/execution/operator/join/physical_hash_join.cpp:18-18]() |
| **PEG** | Parsing Expression Grammar, used by DuckDB's custom parser and autocomplete engines for SQL grammar parsing. | [src/common/enum_util.cpp:1-5]() |
| **DPhyp** | Dynamic Programming Hypergraph-based join order optimization algorithm used in the optimizer for complex join enumeration. | [src/optimizer/filter_combiner.cpp:1-30]() |

Sources: [src/execution/operator/join/physical_hash_join.cpp:18-53](), [src/execution/join_hashtable.cpp:49-140](), [src/common/radix_partitioning.cpp:1-50]()

---

## Build and Infrastructure Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **EnumUtil** | Automatically generated utility class for converting between Enums and Strings. | [src/common/enum_util.cpp:1-12]() |
| **Settings System** | Autogenerated infrastructure for managing global and local configuration options using `DUCKDB_SETTING` macros. | [src/main/config.cpp:30-60](), [src/include/duckdb/main/settings.hpp:108-138]() |
| **Extension Registry** | A static list of functions and their corresponding extensions, used for autoloading. | [src/include/duckdb/main/extension_entries.hpp:42-126]() |
| **Code Generation** | Scripts (e.g., `generate_enum_util.py`, `generate_extensions_function.py`) that create C++ boilerplate from metadata. | [src/common/enum_util.cpp:1-5](), [src/include/duckdb/main/extension_entries.hpp:14-21]() |
| **Amalgamation** | The process of combining source files into a single large file for easier distribution and compilation. | [scripts/amalgamation.py:1-20]() |
| **Unity Build** | A build optimization where multiple `.cpp` files are included in a single translation unit to speed up compilation. | [Makefile:93-95]() |
| **OOTE** | Out-Of-Tree Extensions; custom extensions developed outside the core DuckDB repository that link dynamically or statically via the C extension API. | [src/include/duckdb/main/extension.hpp:1-50]() |

Sources: [src/common/enum_util.cpp:1-12](), [src/main/config.cpp:30-65](), [src/include/duckdb/main/settings.hpp:1-168](), [src/include/duckdb/main/extension_entries.hpp:1-126](), [Makefile:1-210]()