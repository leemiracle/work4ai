<!-- source: DeepWiki mcp.deepwiki.com · repo matrixorigin/matrixone · page 9 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/backup/tae_copy_connection_test.go](pkg/backup/tae_copy_connection_test.go)
- [pkg/cdc/reader_v2_change_collector.go](pkg/cdc/reader_v2_change_collector.go)
- [pkg/cdc/reader_v2_data_processor.go](pkg/cdc/reader_v2_data_processor.go)
- [pkg/cdc/sinker.go](pkg/cdc/sinker.go)
- [pkg/cdc/sinker_test.go](pkg/cdc/sinker_test.go)
- [pkg/cdc/sinker_v2.go](pkg/cdc/sinker_v2.go)
- [pkg/cdc/sinker_v2_command.go](pkg/cdc/sinker_v2_command.go)
- [pkg/cdc/sinker_v2_command_test.go](pkg/cdc/sinker_v2_command_test.go)
- [pkg/cdc/sinker_v2_executor.go](pkg/cdc/sinker_v2_executor.go)
- [pkg/cdc/sinker_v2_executor_test.go](pkg/cdc/sinker_v2_executor_test.go)
- [pkg/cdc/sinker_v2_test.go](pkg/cdc/sinker_v2_test.go)
- [pkg/cdc/sql_builder.go](pkg/cdc/sql_builder.go)
- [pkg/cdc/sql_builder_clear_errors_test.go](pkg/cdc/sql_builder_clear_errors_test.go)
- [pkg/cdc/table_change_stream.go](pkg/cdc/table_change_stream.go)
- [pkg/cdc/table_change_stream_test.go](pkg/cdc/table_change_stream_test.go)
- [pkg/cdc/table_scanner.go](pkg/cdc/table_scanner.go)
- [pkg/cdc/table_scanner_test.go](pkg/cdc/table_scanner_test.go)
- [pkg/cdc/types.go](pkg/cdc/types.go)
- [pkg/cdc/types_test.go](pkg/cdc/types_test.go)
- [pkg/cdc/util.go](pkg/cdc/util.go)
- [pkg/cdc/util_test.go](pkg/cdc/util_test.go)
- [pkg/cdc/watermark_updater.go](pkg/cdc/watermark_updater.go)
- [pkg/cdc/watermark_updater_test.go](pkg/cdc/watermark_updater_test.go)
- [pkg/fileservice/cache.go](pkg/fileservice/cache.go)
- [pkg/fileservice/caching_file_service_test.go](pkg/fileservice/caching_file_service_test.go)
- [pkg/fileservice/disk_cache.go](pkg/fileservice/disk_cache.go)
- [pkg/fileservice/disk_cache_test.go](pkg/fileservice/disk_cache_test.go)
- [pkg/fileservice/example_test.go](pkg/fileservice/example_test.go)
- [pkg/fileservice/file_service.go](pkg/fileservice/file_service.go)
- [pkg/fileservice/file_service_bench_test.go](pkg/fileservice/file_service_bench_test.go)
- [pkg/fileservice/file_service_test.go](pkg/fileservice/file_service_test.go)
- [pkg/fileservice/file_services.go](pkg/fileservice/file_services.go)
- [pkg/fileservice/get.go](pkg/fileservice/get.go)
- [pkg/fileservice/get_test.go](pkg/fileservice/get_test.go)
- [pkg/fileservice/io_entry.go](pkg/fileservice/io_entry.go)
- [pkg/fileservice/local_etl_fs.go](pkg/fileservice/local_etl_fs.go)
- [pkg/fileservice/local_etl_fs_test.go](pkg/fileservice/local_etl_fs_test.go)
- [pkg/fileservice/local_fs.go](pkg/fileservice/local_fs.go)
- [pkg/fileservice/local_fs_test.go](pkg/fileservice/local_fs_test.go)
- [pkg/fileservice/mem_cache.go](pkg/fileservice/mem_cache.go)
- [pkg/fileservice/mem_cache_test.go](pkg/fileservice/mem_cache_test.go)
- [pkg/fileservice/memory_fs.go](pkg/fileservice/memory_fs.go)
- [pkg/fileservice/memory_fs_test.go](pkg/fileservice/memory_fs_test.go)
- [pkg/fileservice/path.go](pkg/fileservice/path.go)
- [pkg/fileservice/path_test.go](pkg/fileservice/path_test.go)
- [pkg/fileservice/s3_fs.go](pkg/fileservice/s3_fs.go)
- [pkg/fileservice/s3_fs_test.go](pkg/fileservice/s3_fs_test.go)
- [pkg/fileservice/sub_path.go](pkg/fileservice/sub_path.go)
- [pkg/frontend/authenticate.go](pkg/frontend/authenticate.go)
- [pkg/frontend/authenticate_test.go](pkg/frontend/authenticate_test.go)
- [pkg/frontend/back_exec.go](pkg/frontend/back_exec.go)
- [pkg/frontend/cdc_exector.go](pkg/frontend/cdc_exector.go)
- [pkg/frontend/cdc_start_cleanup_test.go](pkg/frontend/cdc_start_cleanup_test.go)
- [pkg/frontend/cdc_state_machine.go](pkg/frontend/cdc_state_machine.go)
- [pkg/frontend/cdc_state_machine_test.go](pkg/frontend/cdc_state_machine_test.go)
- [pkg/frontend/cdc_test.go](pkg/frontend/cdc_test.go)
- [pkg/frontend/internal_executor.go](pkg/frontend/internal_executor.go)
- [pkg/frontend/mysql_cmd_executor.go](pkg/frontend/mysql_cmd_executor.go)
- [pkg/frontend/mysql_cmd_executor_test.go](pkg/frontend/mysql_cmd_executor_test.go)
- [pkg/frontend/mysql_protocol.go](pkg/frontend/mysql_protocol.go)
- [pkg/frontend/mysql_protocol_test.go](pkg/frontend/mysql_protocol_test.go)
- [pkg/frontend/protocol.go](pkg/frontend/protocol.go)
- [pkg/frontend/protocol_test.go](pkg/frontend/protocol_test.go)
- [pkg/frontend/routine.go](pkg/frontend/routine.go)
- [pkg/frontend/routine_manager.go](pkg/frontend/routine_manager.go)
- [pkg/frontend/routine_manager_test.go](pkg/frontend/routine_manager_test.go)
- [pkg/frontend/routine_test.go](pkg/frontend/routine_test.go)
- [pkg/frontend/session.go](pkg/frontend/session.go)
- [pkg/frontend/session_test.go](pkg/frontend/session_test.go)
- [pkg/frontend/test/engine_mock.go](pkg/frontend/test/engine_mock.go)
- [pkg/frontend/test/types_mock.go](pkg/frontend/test/types_mock.go)
- [pkg/frontend/txn.go](pkg/frontend/txn.go)
- [pkg/frontend/txn_test.go](pkg/frontend/txn_test.go)
- [pkg/frontend/types.go](pkg/frontend/types.go)
- [pkg/frontend/util.go](pkg/frontend/util.go)
- [pkg/frontend/util_test.go](pkg/frontend/util_test.go)
- [pkg/hakeeper/rsm.go](pkg/hakeeper/rsm.go)
- [pkg/hakeeper/rsm_test.go](pkg/hakeeper/rsm_test.go)
- [pkg/lockservice/btree_storage.go](pkg/lockservice/btree_storage.go)
- [pkg/lockservice/lock.go](pkg/lockservice/lock.go)
- [pkg/lockservice/lock_table_allocator.go](pkg/lockservice/lock_table_allocator.go)
- [pkg/lockservice/lock_table_allocator_test.go](pkg/lockservice/lock_table_allocator_test.go)
- [pkg/lockservice/lock_table_keeper.go](pkg/lockservice/lock_table_keeper.go)
- [pkg/lockservice/lock_table_keeper_test.go](pkg/lockservice/lock_table_keeper_test.go)
- [pkg/lockservice/lock_table_local.go](pkg/lockservice/lock_table_local.go)
- [pkg/lockservice/lock_table_local_test.go](pkg/lockservice/lock_table_local_test.go)
- [pkg/lockservice/lock_table_remote.go](pkg/lockservice/lock_table_remote.go)
- [pkg/lockservice/lock_table_remote_test.go](pkg/lockservice/lock_table_remote_test.go)
- [pkg/lockservice/lock_test.go](pkg/lockservice/lock_test.go)
- [pkg/lockservice/log.go](pkg/lockservice/log.go)
- [pkg/lockservice/rpc.go](pkg/lockservice/rpc.go)
- [pkg/lockservice/rpc_test.go](pkg/lockservice/rpc_test.go)
- [pkg/lockservice/service.go](pkg/lockservice/service.go)
- [pkg/lockservice/service_remote.go](pkg/lockservice/service_remote.go)
- [pkg/lockservice/service_remote_test.go](pkg/lockservice/service_remote_test.go)
- [pkg/lockservice/service_test.go](pkg/lockservice/service_test.go)
- [pkg/lockservice/storage_test.go](pkg/lockservice/storage_test.go)
- [pkg/lockservice/txn.go](pkg/lockservice/txn.go)
- [pkg/lockservice/txn_test.go](pkg/lockservice/txn_test.go)
- [pkg/lockservice/types.go](pkg/lockservice/types.go)
- [pkg/lockservice/waiter.go](pkg/lockservice/waiter.go)
- [pkg/lockservice/waiter_events.go](pkg/lockservice/waiter_events.go)
- [pkg/lockservice/waiter_queue.go](pkg/lockservice/waiter_queue.go)
- [pkg/lockservice/waiter_queue_test.go](pkg/lockservice/waiter_queue_test.go)
- [pkg/lockservice/waiter_test.go](pkg/lockservice/waiter_test.go)
- [pkg/logservice/client.go](pkg/logservice/client.go)
- [pkg/logservice/client_test.go](pkg/logservice/client_test.go)
- [pkg/logservice/config.go](pkg/logservice/config.go)
- [pkg/logservice/config_test.go](pkg/logservice/config_test.go)
- [pkg/logservice/hakeeper_client.go](pkg/logservice/hakeeper_client.go)
- [pkg/logservice/hakeeper_client_test.go](pkg/logservice/hakeeper_client_test.go)
- [pkg/logservice/service.go](pkg/logservice/service.go)
- [pkg/logservice/service_bootstrap.go](pkg/logservice/service_bootstrap.go)
- [pkg/logservice/service_bootstrap_test.go](pkg/logservice/service_bootstrap_test.go)
- [pkg/logservice/service_commands.go](pkg/logservice/service_commands.go)
- [pkg/logservice/service_commands_test.go](pkg/logservice/service_commands_test.go)
- [pkg/logservice/service_test.go](pkg/logservice/service_test.go)
- [pkg/logservice/shardinfo.go](pkg/logservice/shardinfo.go)
- [pkg/logservice/shardinfo_test.go](pkg/logservice/shardinfo_test.go)
- [pkg/logservice/store.go](pkg/logservice/store.go)
- [pkg/logservice/store_hakeeper_check.go](pkg/logservice/store_hakeeper_check.go)
- [pkg/logservice/store_hakeeper_check_test.go](pkg/logservice/store_hakeeper_check_test.go)
- [pkg/logservice/store_test.go](pkg/logservice/store_test.go)
- [pkg/logservice/testclient.go](pkg/logservice/testclient.go)
- [pkg/logservice/zombie_repro_test.go](pkg/logservice/zombie_repro_test.go)
- [pkg/pb/lock/lock.go](pkg/pb/lock/lock.go)
- [pkg/pb/lock/lock.pb.go](pkg/pb/lock/lock.pb.go)
- [pkg/pb/logservice/logservice.go](pkg/pb/logservice/logservice.go)
- [pkg/pb/logservice/logservice.pb.go](pkg/pb/logservice/logservice.pb.go)
- [pkg/pb/logservice/logservice_test.go](pkg/pb/logservice/logservice_test.go)
- [pkg/pb/pipeline/pipeline.pb.go](pkg/pb/pipeline/pipeline.pb.go)
- [pkg/pb/plan/plan.pb.go](pkg/pb/plan/plan.pb.go)
- [pkg/sql/compile/compile.go](pkg/sql/compile/compile.go)
- [pkg/sql/compile/compile_test.go](pkg/sql/compile/compile_test.go)
- [pkg/sql/compile/operator.go](pkg/sql/compile/operator.go)
- [pkg/sql/compile/remoterun.go](pkg/sql/compile/remoterun.go)
- [pkg/sql/compile/remoterunClient.go](pkg/sql/compile/remoterunClient.go)
- [pkg/sql/compile/remoterunServer.go](pkg/sql/compile/remoterunServer.go)
- [pkg/sql/compile/remoterunServer_test.go](pkg/sql/compile/remoterunServer_test.go)
- [pkg/sql/compile/remoterun_test.go](pkg/sql/compile/remoterun_test.go)
- [pkg/sql/compile/scope.go](pkg/sql/compile/scope.go)
- [pkg/sql/compile/scope_test.go](pkg/sql/compile/scope_test.go)
- [pkg/sql/compile/types.go](pkg/sql/compile/types.go)
- [pkg/sql/parsers/dialect/mysql/keywords.go](pkg/sql/parsers/dialect/mysql/keywords.go)
- [pkg/sql/parsers/dialect/mysql/mysql_sql.go](pkg/sql/parsers/dialect/mysql/mysql_sql.go)
- [pkg/sql/parsers/dialect/mysql/mysql_sql.y](pkg/sql/parsers/dialect/mysql/mysql_sql.y)
- [pkg/sql/parsers/dialect/mysql/mysql_sql_test.go](pkg/sql/parsers/dialect/mysql/mysql_sql_test.go)
- [pkg/sql/parsers/tree/alter.go](pkg/sql/parsers/tree/alter.go)
- [pkg/sql/parsers/tree/create.go](pkg/sql/parsers/tree/create.go)
- [pkg/sql/plan/deepcopy.go](pkg/sql/plan/deepcopy.go)
- [pkg/txn/client/timestamp_waiter.go](pkg/txn/client/timestamp_waiter.go)
- [pkg/txn/client/timestamp_waiter_test.go](pkg/txn/client/timestamp_waiter_test.go)
- [pkg/util/metric/v2/logservice.go](pkg/util/metric/v2/logservice.go)
- [pkg/util/status/logtail_client.go](pkg/util/status/logtail_client.go)
- [pkg/vm/engine/disttae/db.go](pkg/vm/engine/disttae/db.go)
- [pkg/vm/engine/disttae/engine.go](pkg/vm/engine/disttae/engine.go)
- [pkg/vm/engine/disttae/logtail.go](pkg/vm/engine/disttae/logtail.go)
- [pkg/vm/engine/disttae/logtail_consumer.go](pkg/vm/engine/disttae/logtail_consumer.go)
- [pkg/vm/engine/disttae/logtail_consumer_test.go](pkg/vm/engine/disttae/logtail_consumer_test.go)
- [pkg/vm/engine/disttae/logtailreplay/partition.go](pkg/vm/engine/disttae/logtailreplay/partition.go)
- [pkg/vm/engine/disttae/tools.go](pkg/vm/engine/disttae/tools.go)
- [pkg/vm/engine/disttae/txn.go](pkg/vm/engine/disttae/txn.go)
- [pkg/vm/engine/disttae/txn_database.go](pkg/vm/engine/disttae/txn_database.go)
- [pkg/vm/engine/disttae/txn_table.go](pkg/vm/engine/disttae/txn_table.go)
- [pkg/vm/engine/disttae/types.go](pkg/vm/engine/disttae/types.go)
- [pkg/vm/engine/disttae/util.go](pkg/vm/engine/disttae/util.go)
- [pkg/vm/engine/disttae/util_test.go](pkg/vm/engine/disttae/util_test.go)
- [pkg/vm/engine/tae/db/checkpoint/entry.go](pkg/vm/engine/tae/db/checkpoint/entry.go)
- [pkg/vm/engine/tae/db/checkpoint/info.go](pkg/vm/engine/tae/db/checkpoint/info.go)
- [pkg/vm/engine/tae/db/checkpoint/replay.go](pkg/vm/engine/tae/db/checkpoint/replay.go)
- [pkg/vm/engine/tae/db/checkpoint/runner.go](pkg/vm/engine/tae/db/checkpoint/runner.go)
- [pkg/vm/engine/tae/db/checkpoint/runner_test.go](pkg/vm/engine/tae/db/checkpoint/runner_test.go)
- [pkg/vm/engine/tae/db/checkpoint/store.go](pkg/vm/engine/tae/db/checkpoint/store.go)
- [pkg/vm/engine/tae/db/checkpoint/testutils.go](pkg/vm/engine/tae/db/checkpoint/testutils.go)
- [pkg/vm/engine/tae/db/checkpoint/types.go](pkg/vm/engine/tae/db/checkpoint/types.go)
- [pkg/vm/engine/tae/db/db.go](pkg/vm/engine/tae/db/db.go)
- [pkg/vm/engine/tae/db/gc/v3/deleter.go](pkg/vm/engine/tae/db/gc/v3/deleter.go)
- [pkg/vm/engine/tae/db/open.go](pkg/vm/engine/tae/db/open.go)
- [pkg/vm/engine/tae/db/test/catalog_test.go](pkg/vm/engine/tae/db/test/catalog_test.go)
- [pkg/vm/engine/tae/db/test/db_test.go](pkg/vm/engine/tae/db/test/db_test.go)
- [pkg/vm/engine/tae/db/test/replay_test.go](pkg/vm/engine/tae/db/test/replay_test.go)
- [pkg/vm/engine/tae/db/testutil/engine.go](pkg/vm/engine/tae/db/testutil/engine.go)
- [pkg/vm/engine/tae/db/testutil/funcs.go](pkg/vm/engine/tae/db/testutil/funcs.go)
- [pkg/vm/engine/tae/logtail/handle.go](pkg/vm/engine/tae/logtail/handle.go)
- [pkg/vm/engine/tae/logtail/txn_handle.go](pkg/vm/engine/tae/logtail/txn_handle.go)
- [pkg/vm/engine/tae/logtail/utils.go](pkg/vm/engine/tae/logtail/utils.go)
- [pkg/vm/engine/tae/txn/txnimpl/table_space.go](pkg/vm/engine/tae/txn/txnimpl/table_space.go)
- [pkg/vm/engine/types.go](pkg/vm/engine/types.go)
- [proto/lock.proto](proto/lock.proto)
- [proto/logservice.proto](proto/logservice.proto)
- [proto/pipeline.proto](proto/pipeline.proto)
- [proto/plan.proto](proto/plan.proto)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the MatrixOne repository. It is intended to help onboarding engineers navigate the architectural layers from SQL processing to the distributed storage engine.

## Core System Components

### CN (Compute Node)
The stateless compute layer responsible for parsing SQL, planning, and executing queries. It maintains a `disttae` engine instance to interact with storage.
*   **Code Pointers:** `pkg/sql/compile/compile.go`, `pkg/vm/engine/disttae/engine.go`.

### TN (Transactions Node) / DN (Data Node)
The node responsible for handling transaction serialization, maintaining the WAL (Write Ahead Log), and managing the metadata for the storage engine (TAE). It is the single point of truth for transaction commits.
*   **Code Pointers:** `pkg/pb/metadata/metadata.pb.go`, `pkg/vm/engine/tae/db/open.go`.

### Log Service / HAKeeper
A Raft-based distributed log service that provides high-availability logging and cluster coordination (HAKeeper). It serves as the "Source of Truth" for the cluster state.
*   **Code Pointers:** `pkg/logservice/service.go`.

---

## SQL & Execution Layer

### Scope
A `Scope` represents a physical unit of execution in the query pipeline. A query plan is compiled into a tree of Scopes. Scopes can be executed locally or distributed across multiple CN nodes.
*   **Implementation:** Defined as `Scope` in [pkg/sql/compile/scope.go:65-68]().
*   **Lifecycle:** Allocated via `newScope` [pkg/sql/compile/scope.go:65-69]() and managed through `Reset` [pkg/sql/compile/scope.go:100-106]() and `release` [pkg/sql/compile/scope.go:82-98]().

### Compile
The `Compile` object encapsulates the entire lifecycle of a single SQL statement execution, including its AST, query plan, and the resulting execution scopes.
*   **Entry Point:** `NewCompile` in [pkg/sql/compile/compile.go:124-154]().
*   **Data Flow:** It holds references to the `engine.Engine` [pkg/sql/compile/compile.go:135]() and `process.Process` [pkg/sql/compile/compile.go:127]().

### Session
Represents a client connection and its associated state, including variables, temporary tables, and transaction handles.
*   **Implementation:** `Session` struct in [pkg/frontend/session.go:137-205]().
*   **Tenant Info:** Tracks account-level details via `TenantInfo` [pkg/frontend/authenticate.go:77-94]().

### ComputationWrapper
An interface that wraps the execution logic for a statement, abstracting the transition from SQL text to execution results.
*   **Code Pointer:** Used in `RecordStatement` [pkg/frontend/mysql_cmd_executor.go:194-203]().

---

## Storage & Transaction Layer (TAE/Disttae)

### Disttae (Distributed Transaction Engine)
The CN-side engine implementation that provides a distributed view of data. it manages a local workspace for uncommitted writes.
*   **Workspace Management:** Uses `writes` (a slice of `Entry`) to track pending changes [pkg/vm/engine/disttae/txn.go:139-142]().
*   **Entry Types:** Supports `INSERT`, `DELETE`, `ALTER`, and `SOFT_DELETE_OBJECT` [pkg/vm/engine/disttae/types.go:72-77]().

### TAE (Transactional Analytical Engine)
The storage engine core located on the TN, implementing MVCC, columnar storage, and checkpointing.
*   **Code Pointer:** `pkg/vm/engine/tae/db/`.

### Logtail
A stream of data changes (inserts/deletes) sent from the TN to CNs to keep the CN's in-memory partition state up to date.
*   **Consumption:** Managed via `logtailreplay` and `PartitionState` [pkg/vm/engine/disttae/txn_table.go:56]().

### Checkpoint
The process of persisting in-memory data and WAL entries to S3 (Object Storage) to truncate logs and speed up recovery.
*   **Types:** Incremental Checkpoint (ICKP) and Global Checkpoint (GCKP) [pkg/vm/engine/tae/db/test/db_test.go:86-89]().

---

## Data Structures

### Batch & Vector
The fundamental columnar data containers. A `Vector` represents a single column, and a `Batch` is a collection of Vectors representing a set of rows.
*   **Code Pointers:** `pkg/container/vector/vector.go`, `pkg/container/batch/batch.go`.

### RowID
A 18-byte unique identifier for every row in the system, used for MVCC and delete tracking.
*   **Implementation:** `types.Rowid`.

---

## Code Entity Maps

### SQL Execution Flow
The following diagram maps the natural language "SQL Execution" to specific code entities and functions.

**Title: SQL Execution Pipeline Map**
```mermaid
graph TD
    subgraph "Frontend (MySQL Protocol)"
        A["Client Query"] --> B["RoutineManager"]
        B --> C["mysql_cmd_executor.go: doComQuery"]
    end

    subgraph "Compilation (Code Entity Space)"
        C --> D["compile.go: NewCompile"]
        D --> E["compile.go: Compile.Compile"]
        E --> F["scope.go: newScope"]
    end

    subgraph "Execution (Runtime)"
        F --> G["scope.go: Scope.Run"]
        G --> H["vm/operator: op.Exec"]
    end

    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
```
**Sources:** [pkg/sql/compile/compile.go:124-154](), [pkg/sql/compile/scope.go:65-69](), [pkg/frontend/mysql_cmd_executor.go:194-205]().

### Transaction Workspace Flow
The following diagram bridges the concept of "Transaction Writes" to the internal `disttae` structures.

**Title: Disttae Workspace Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Write["SQL INSERT/DELETE"]
    end

    subgraph "Code Entity Space (disttae)"
        Write --> Entry["Entry (types.go)"]
        Entry --> Workspace["Transaction.writes (txn.go)"]
        Workspace --> Accounting["txn.workspaceSize (txn.go)"]
        
        Accounting --> Commit["Engine.Commit (engine.go)"]
    end

    subgraph "Storage Entities"
        Commit --> S3["ObjectIO (S3)"]
        Commit --> TN["TN Service (Logtail)"]
    end
```
**Sources:** [pkg/vm/engine/disttae/txn.go:82-103](), [pkg/vm/engine/disttae/types.go:72-77](), [pkg/vm/engine/disttae/txn.go:139-142]().

---

## Technical Terms Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ObjectIO** | The library for reading/writing MatrixOne's proprietary columnar file format on S3. | `pkg/objectio/` |
| **Mpool** | A memory pool implementation used to reduce GC pressure by reusing byte slices. | [pkg/common/mpool/mpool.go]() |
| **HAKeeper** | The component within LogService that monitors node heartbeats and manages cluster topology. | `pkg/logservice/` |
| **Tombstone** | An object or record marking data as deleted in the storage layer without immediate physical removal. | [pkg/vm/engine/disttae/types.go:98-104]() |
| **TxnOffset** | The write offset in the workspace that a specific `Compile` instance reads from. | [pkg/sql/compile/compile.go:164-169]() |

**Sources:**
*   `pkg/sql/compile/compile.go`
*   `pkg/sql/compile/scope.go`
*   `pkg/frontend/session.go`
*   `pkg/frontend/authenticate.go`
*   `pkg/vm/engine/disttae/txn.go`
*   `pkg/vm/engine/disttae/types.go`
*   `pkg/vm/engine/disttae/txn_table.go`