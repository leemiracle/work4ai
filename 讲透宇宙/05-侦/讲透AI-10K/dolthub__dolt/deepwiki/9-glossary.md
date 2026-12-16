<!-- source: DeepWiki mcp.deepwiki.com · repo dolthub/dolt · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/cmd/dolt/commands/show.go](go/cmd/dolt/commands/show.go)
- [go/gen/fb/serial/tag.go](go/gen/fb/serial/tag.go)
- [go/gen/fb/serial/workingset.go](go/gen/fb/serial/workingset.go)
- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/libraries/doltcore/diff/diff_stat.go](go/libraries/doltcore/diff/diff_stat.go)
- [go/libraries/doltcore/doltdb/commit.go](go/libraries/doltcore/doltdb/commit.go)
- [go/libraries/doltcore/doltdb/doltdb.go](go/libraries/doltcore/doltdb/doltdb.go)
- [go/libraries/doltcore/doltdb/doltdb_test.go](go/libraries/doltcore/doltdb/doltdb_test.go)
- [go/libraries/doltcore/doltdb/durable/artifact_index.go](go/libraries/doltcore/doltdb/durable/artifact_index.go)
- [go/libraries/doltcore/doltdb/durable/index.go](go/libraries/doltcore/doltdb/durable/index.go)
- [go/libraries/doltcore/doltdb/durable/table.go](go/libraries/doltcore/doltdb/durable/table.go)
- [go/libraries/doltcore/doltdb/foreign_key_test.go](go/libraries/doltcore/doltdb/foreign_key_test.go)
- [go/libraries/doltcore/doltdb/hooksdatabase.go](go/libraries/doltcore/doltdb/hooksdatabase.go)
- [go/libraries/doltcore/doltdb/root_val.go](go/libraries/doltcore/doltdb/root_val.go)
- [go/libraries/doltcore/doltdb/table.go](go/libraries/doltcore/doltdb/table.go)
- [go/libraries/doltcore/doltdb/table_test.go](go/libraries/doltcore/doltdb/table_test.go)
- [go/libraries/doltcore/doltdb/workingset.go](go/libraries/doltcore/doltdb/workingset.go)
- [go/libraries/doltcore/merge/keyless_integration_test.go](go/libraries/doltcore/merge/keyless_integration_test.go)
- [go/libraries/doltcore/merge/merge.go](go/libraries/doltcore/merge/merge.go)
- [go/libraries/doltcore/merge/merge_prolly_indexes.go](go/libraries/doltcore/merge/merge_prolly_indexes.go)
- [go/libraries/doltcore/merge/merge_prolly_rows.go](go/libraries/doltcore/merge/merge_prolly_rows.go)
- [go/libraries/doltcore/merge/merge_rows.go](go/libraries/doltcore/merge/merge_rows.go)
- [go/libraries/doltcore/merge/merge_schema.go](go/libraries/doltcore/merge/merge_schema.go)
- [go/libraries/doltcore/merge/merge_test.go](go/libraries/doltcore/merge/merge_test.go)
- [go/libraries/doltcore/merge/mutable_secondary_index.go](go/libraries/doltcore/merge/mutable_secondary_index.go)
- [go/libraries/doltcore/merge/schema_integration_test.go](go/libraries/doltcore/merge/schema_integration_test.go)
- [go/libraries/doltcore/merge/schema_merge_test.go](go/libraries/doltcore/merge/schema_merge_test.go)
- [go/libraries/doltcore/merge/violations_fk.go](go/libraries/doltcore/merge/violations_fk.go)
- [go/libraries/doltcore/merge/violations_fk_prolly.go](go/libraries/doltcore/merge/violations_fk_prolly.go)
- [go/libraries/doltcore/merge/violations_unique_prolly.go](go/libraries/doltcore/merge/violations_unique_prolly.go)
- [go/libraries/doltcore/remotestorage/chunk_store.go](go/libraries/doltcore/remotestorage/chunk_store.go)
- [go/libraries/doltcore/schema/check_coll.go](go/libraries/doltcore/schema/check_coll.go)
- [go/libraries/doltcore/schema/check_coll_test.go](go/libraries/doltcore/schema/check_coll_test.go)
- [go/libraries/doltcore/schema/col_coll.go](go/libraries/doltcore/schema/col_coll.go)
- [go/libraries/doltcore/schema/col_coll_test.go](go/libraries/doltcore/schema/col_coll_test.go)
- [go/libraries/doltcore/schema/collation_comparator.go](go/libraries/doltcore/schema/collation_comparator.go)
- [go/libraries/doltcore/schema/encoding/schema_marshaling.go](go/libraries/doltcore/schema/encoding/schema_marshaling.go)
- [go/libraries/doltcore/schema/encoding/schema_marshaling_test.go](go/libraries/doltcore/schema/encoding/schema_marshaling_test.go)
- [go/libraries/doltcore/schema/index.go](go/libraries/doltcore/schema/index.go)
- [go/libraries/doltcore/schema/index_coll.go](go/libraries/doltcore/schema/index_coll.go)
- [go/libraries/doltcore/schema/index_test.go](go/libraries/doltcore/schema/index_test.go)
- [go/libraries/doltcore/schema/integration_test.go](go/libraries/doltcore/schema/integration_test.go)
- [go/libraries/doltcore/schema/schema.go](go/libraries/doltcore/schema/schema.go)
- [go/libraries/doltcore/schema/schema_impl.go](go/libraries/doltcore/schema/schema_impl.go)
- [go/libraries/doltcore/schema/schema_test.go](go/libraries/doltcore/schema/schema_test.go)
- [go/libraries/doltcore/schema/tag.go](go/libraries/doltcore/schema/tag.go)
- [go/libraries/doltcore/sqle/database.go](go/libraries/doltcore/sqle/database.go)
- [go/libraries/doltcore/sqle/database_provider.go](go/libraries/doltcore/sqle/database_provider.go)
- [go/libraries/doltcore/sqle/database_provider_test.go](go/libraries/doltcore/sqle/database_provider_test.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_branch.go](go/libraries/doltcore/sqle/dprocedures/dolt_branch.go)
- [go/libraries/doltcore/sqle/dprocedures/dolt_conflicts_resolve.go](go/libraries/doltcore/sqle/dprocedures/dolt_conflicts_resolve.go)
- [go/libraries/doltcore/sqle/dsess/database_session_state.go](go/libraries/doltcore/sqle/dsess/database_session_state.go)
- [go/libraries/doltcore/sqle/dsess/session.go](go/libraries/doltcore/sqle/dsess/session.go)
- [go/libraries/doltcore/sqle/dsess/session_cache.go](go/libraries/doltcore/sqle/dsess/session_cache.go)
- [go/libraries/doltcore/sqle/dsess/session_state_adapter.go](go/libraries/doltcore/sqle/dsess/session_state_adapter.go)
- [go/libraries/doltcore/sqle/dsess/transactions.go](go/libraries/doltcore/sqle/dsess/transactions.go)
- [go/libraries/doltcore/sqle/dsess/variables.go](go/libraries/doltcore/sqle/dsess/variables.go)
- [go/libraries/doltcore/sqle/dtables/prolly_row_conv.go](go/libraries/doltcore/sqle/dtables/prolly_row_conv.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go](go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_harness.go](go/libraries/doltcore/sqle/enginetest/dolt_harness.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_queries.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_merge.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_merge.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_schema_merge.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_schema_merge.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_transaction_queries.go](go/libraries/doltcore/sqle/enginetest/dolt_transaction_queries.go)
- [go/libraries/doltcore/sqle/index/dolt_index.go](go/libraries/doltcore/sqle/index/dolt_index.go)
- [go/libraries/doltcore/sqle/index/key_builder.go](go/libraries/doltcore/sqle/index/key_builder.go)
- [go/libraries/doltcore/sqle/index/key_builder_test.go](go/libraries/doltcore/sqle/index/key_builder_test.go)
- [go/libraries/doltcore/sqle/system_variables.go](go/libraries/doltcore/sqle/system_variables.go)
- [go/libraries/doltcore/sqle/tables.go](go/libraries/doltcore/sqle/tables.go)
- [go/libraries/doltcore/table/editor/creation/external_build_index.go](go/libraries/doltcore/table/editor/creation/external_build_index.go)
- [go/libraries/doltcore/table/editor/creation/index.go](go/libraries/doltcore/table/editor/creation/index.go)
- [go/serial/tag.fbs](go/serial/tag.fbs)
- [go/serial/workingset.fbs](go/serial/workingset.fbs)
- [go/store/chunks/chunk_store.go](go/store/chunks/chunk_store.go)
- [go/store/chunks/chunk_store_common_test.go](go/store/chunks/chunk_store_common_test.go)
- [go/store/chunks/memory_store.go](go/store/chunks/memory_store.go)
- [go/store/chunks/test_utils.go](go/store/chunks/test_utils.go)
- [go/store/constants/version.go](go/store/constants/version.go)
- [go/store/datas/commit.go](go/store/datas/commit.go)
- [go/store/datas/commit_test.go](go/store/datas/commit_test.go)
- [go/store/datas/database.go](go/store/datas/database.go)
- [go/store/datas/database_common.go](go/store/datas/database_common.go)
- [go/store/datas/database_test.go](go/store/datas/database_test.go)
- [go/store/datas/dataset.go](go/store/datas/dataset.go)
- [go/store/datas/dataset_test.go](go/store/datas/dataset_test.go)
- [go/store/datas/ref_closure.go](go/store/datas/ref_closure.go)
- [go/store/datas/refmap.go](go/store/datas/refmap.go)
- [go/store/datas/tag.go](go/store/datas/tag.go)
- [go/store/datas/tag_test.go](go/store/datas/tag_test.go)
- [go/store/datas/workingset.go](go/store/datas/workingset.go)
- [go/store/nbs/benchmarks/block_store_benchmarks.go](go/store/nbs/benchmarks/block_store_benchmarks.go)
- [go/store/nbs/benchmarks/file_block_store.go](go/store/nbs/benchmarks/file_block_store.go)
- [go/store/nbs/benchmarks/null_block_store.go](go/store/nbs/benchmarks/null_block_store.go)
- [go/store/nbs/generational_chunk_store.go](go/store/nbs/generational_chunk_store.go)
- [go/store/nbs/nbs_metrics_wrapper.go](go/store/nbs/nbs_metrics_wrapper.go)
- [go/store/nbs/store.go](go/store/nbs/store.go)
- [go/store/nbs/store_test.go](go/store/nbs/store_test.go)
- [go/store/prolly/sort/external.go](go/store/prolly/sort/external.go)
- [go/store/prolly/tree/blob_builder.go](go/store/prolly/tree/blob_builder.go)
- [go/store/prolly/tree/blob_builder_test.go](go/store/prolly/tree/blob_builder_test.go)
- [go/store/prolly/tree/blob_builder_unescape_test.go](go/store/prolly/tree/blob_builder_unescape_test.go)
- [go/store/prolly/tree/node_store.go](go/store/prolly/tree/node_store.go)
- [go/store/prolly/tree/prolly_fields.go](go/store/prolly/tree/prolly_fields.go)
- [go/store/prolly/tree/prolly_fields_test.go](go/store/prolly/tree/prolly_fields_test.go)
- [go/store/prolly/tree/testutils.go](go/store/prolly/tree/testutils.go)
- [go/store/types/format.go](go/store/types/format.go)
- [go/store/types/value_store.go](go/store/types/value_store.go)
- [go/store/val/adaptive_value.go](go/store/val/adaptive_value.go)
- [go/store/val/codec.go](go/store/val/codec.go)
- [go/store/val/codec_test.go](go/store/val/codec_test.go)
- [go/store/val/tuple_builder.go](go/store/val/tuple_builder.go)
- [go/store/val/tuple_builder_test.go](go/store/val/tuple_builder_test.go)
- [go/store/val/tuple_compare.go](go/store/val/tuple_compare.go)
- [go/store/val/tuple_descriptor.go](go/store/val/tuple_descriptor.go)
- [go/store/val/value_store.go](go/store/val/value_store.go)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts essential for understanding Dolt's implementation. It maps high-level version control and database concepts to their specific implementations in the Dolt source code.

## Core Version Control Concepts

### RootValue
The `RootValue` is the top-level object representing the entire state of a database at a specific point in time [go/libraries/doltcore/doltdb/root_val.go:58-59](). It acts as a container for all tables, schemas, foreign keys, and views [go/libraries/doltcore/doltdb/root_val.go:40-50](). In the storage layer, it is the value pointed to by every Dolt commit [go/libraries/doltcore/doltdb/root_val.go:57-58]().

### Working Set
A `WorkingSet` represents the uncommitted state of the database, including the `Working` root (current session state) and the `Staged` root (changes prepared for the next commit) [go/libraries/doltcore/doltdb/doltdb.go:47-52]().

### Commit
A `Commit` is an immutable snapshot of a `RootValue` with associated metadata (author, timestamp, message) and parent pointers, forming a Directed Acyclic Graph (DAG) [go/libraries/doltcore/doltdb/commit.go:1-20](). Dolt caches materialized commits in an LRU cache `commitCache` to speed up log traversal [go/libraries/doltcore/doltdb/doltdb.go:140-142]().

### Noms Bin Format (NBF)
The `NomsBinFormat` defines the serialization format used for chunks in storage [go/libraries/doltcore/sqle/tables.go:96-96](). It ensures compatibility across different versions of Dolt storage.

**Natural Language to Code Entity Space: Versioning**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database Snapshot"]
        B["Branch Head"]
        C["Uncommitted Changes"]
    end

    subgraph "Code Entity Space"
        A --> RV["doltdb.RootValue (Interface)"]
        B --> DS["dsess.DatabaseSessionState"]
        C --> WS["doltdb.WorkingSet"]
        
        RV --> DT["doltdb.Table"]
        DS --> BS["dsess.branchState"]
        WS --> WR["doltdb.Working (RootValue)"]
        WS --> SR["doltdb.Staged (RootValue)"]
    end
```
Sources: [go/libraries/doltcore/doltdb/root_val.go:58-59](), [go/libraries/doltcore/sqle/dsess/session.go:176-180](), [go/libraries/doltcore/doltdb/doltdb.go:47-52]()

---

## SQL Engine Integration

### DoltSession
`DoltSession` is the implementation of `sql.Session` used by Dolt [go/libraries/doltcore/sqle/dsess/session.go:48-48](). It manages session-local state, including the `DatabaseCache` and `DatabaseSessionState` for each active database [go/libraries/doltcore/sqle/dsess/session.go:64-66]().

### DatabaseSessionState
This structure tracks the state of a database within a specific session, including the current transaction, checked-out branch, and session-local caches [go/libraries/doltcore/sqle/dsess/session.go:176-180]().

### DoltTable
The `DoltTable` struct implements the `sql.Table` interface for the `go-mysql-server` engine [go/libraries/doltcore/sqle/tables.go:88-88](). It provides access to the underlying `prolly.Map` row data and handles schema overrides [go/libraries/doltcore/sqle/tables.go:92-94]().

### TableResolver
An interface used to resolve table names to `*doltdb.Table` objects [go/libraries/doltcore/doltdb/doltdb.go:98-104](). It handles case-insensitive resolution and "non-local" tables (tables that might exist on other branches/revisions) [go/libraries/doltcore/sqle/database.go:115-127]().

**Natural Language to Code Entity Space: SQL Execution**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["SQL Query"]
        S["User Session"]
        T["SQL Table"]
    end

    subgraph "Code Entity Space"
        Q --> GMS["go-mysql-server (External Engine)"]
        S --> DS["dsess.DoltSession"]
        T --> DT["sqle.DoltTable"]
        
        DS --> DP["sqle.DoltDatabaseProvider"]
        DP --> DB["sqle.Database"]
        DB --> TR["sqle.TableResolver"]
        DT --> DM["durable.Index (Prolly Map)"]
    end
```
Sources: [go/libraries/doltcore/sqle/dsess/session.go:48-48](), [go/libraries/doltcore/sqle/tables.go:88-88](), [go/libraries/doltcore/sqle/database_provider.go:55-55](), [go/libraries/doltcore/sqle/database.go:76-76]()

---

## Storage and Data Structures

### Prolly Tree
A probabilistic B-Tree (Prolly Tree) used as the primary data structure for storing rows and indexes [go/store/prolly/tree/prolly_fields.go:1-20](). Prolly trees are content-addressed and balanced based on the hash of the data, which makes them highly efficient for structural equality checks and diff operations [go/libraries/doltcore/merge/merge_prolly_rows.go:84-90]().

### NomsBlockStore (NBS)
The `NomsBlockStore` is the core content-addressable chunk store [go/store/nbs/store.go:97-97](). It manages the `memtable` (in-memory buffer), `tables` (on-disk chunk sources), and the `manifest` (metadata tracking current root and table files) [go/store/nbs/store.go:98-100]().

### Chunk
The fundamental unit of storage in Dolt, identified by a 20-byte hash [go/store/nbs/store.go:167-167](). Chunks are immutable and stored in NBS.

### Tuple
A serialized sequence of fields representing a row or a key in a Prolly Tree [go/store/val/tuple_descriptor.go:1-20](). Tuples are governed by a `TupleDescriptor` which defines the types and order of fields.

| Term | Implementation | Role |
| :--- | :--- | :--- |
| **Row Data** | `durable.ProllyMap` | High-level map interface for row storage [go/libraries/doltcore/merge/merge_prolly_rows.go:77-80]() |
| **Node Store** | `tree.NodeStore` | Cache and loader for Prolly Tree nodes [go/libraries/doltcore/doltdb/doltdb.go:131-131]() |
| **Manifest** | `nbs.manifest` | Tracks the root hash and active table files [go/store/nbs/store.go:99-99]() |
| **MemTable** | `nbs.memTable` | Buffers new chunks before flushing to disk [go/store/nbs/store.go:112-112]() |

Sources: [go/store/nbs/store.go:97-112](), [go/libraries/doltcore/doltdb/doltdb.go:131-131](), [go/store/val/tuple_descriptor.go:1-20]()

---

## Merging and Diffs

### Three-Way Merge
The algorithm used to combine changes from a `left` branch and a `right` branch based on a common `ancestor` (anc) [go/libraries/doltcore/merge/merge_prolly_rows.go:57-63]().

### TableMerger
A helper struct that manages the state of a merge for a specific table, including schema merging and conflict detection [go/libraries/doltcore/merge/merge_prolly_rows.go:59-59]().

### Conflict
A state where the same row was modified in incompatible ways on both branches being merged. Conflicts are stored in a special "artifacts" index within the table [go/libraries/doltcore/merge/merge_prolly_rows.go:192-196]().

**Data Flow: Three-Way Merge Execution**

```mermaid
graph TD
    A["Anc (Ancestor)"] --> Diff["threeWayDiffer"]
    L["Left (Ours)"] --> Diff
    R["Right (Theirs)"] --> Diff
    
    Diff --> PM["primaryMerger"]
    PM --> PB["patchBuffer"]
    
    subgraph "Validation"
        PB --> CV["checkValidator"]
        PB --> UV["uniqValidator"]
        PB --> NV["nullValidator"]
    end
    
    CV --> ME["mergeProllyTableData"]
    UV --> ME
    NV --> ME
    
    ME --> RT["Result Table"]
```
Sources: [go/libraries/doltcore/merge/merge_prolly_rows.go:149-221]()

---

## Jargon and Abbreviations

*   **GMS**: `go-mysql-server`. The SQL engine Dolt integrates with.
*   **NBF**: `Noms Bin Format`. The binary serialization version [go/libraries/doltcore/sqle/tables.go:96-96]().
*   **PK**: `Primary Key`.
*   **VRW**: `ValueReadWriter`. An interface for reading and writing Noms values [go/libraries/doltcore/doltdb/doltdb.go:130-130]().
*   **NS**: `NodeStore`. The storage layer for Prolly tree nodes [go/libraries/doltcore/doltdb/doltdb.go:131-131]().
*   **AS OF**: A SQL syntax extension used to query the database at a specific point in history (commit hash, branch, or timestamp) [go/libraries/doltcore/sqle/enginetest/dolt_queries.go:63-74]().

Sources: [go/libraries/doltcore/doltdb/doltdb.go:130-131](), [go/libraries/doltcore/sqle/enginetest/dolt_queries.go:63-74]()