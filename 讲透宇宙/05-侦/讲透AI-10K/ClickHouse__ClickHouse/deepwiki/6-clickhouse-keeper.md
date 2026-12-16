<!-- source: DeepWiki mcp.deepwiki.com · repo ClickHouse/ClickHouse · page 6 ClickHouse Keeper · fetched 2026-11-19 -->

# ClickHouse Keeper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration/test_broken_projections/test.py](tests/integration/test_broken_projections/test.py)
- [tests/integration/test_distributed_async_insert_for_node_changes/test.py](tests/integration/test_distributed_async_insert_for_node_changes/test.py)
- [tests/integration/test_drop_is_lock_free/test.py](tests/integration/test_drop_is_lock_free/test.py)
- [tests/integration/test_drop_replica_with_auxiliary_zookeepers/test.py](tests/integration/test_drop_replica_with_auxiliary_zookeepers/test.py)
- [tests/integration/test_inserts_with_keeper_retries/test.py](tests/integration/test_inserts_with_keeper_retries/test.py)
- [tests/integration/test_jbod_balancer/test.py](tests/integration/test_jbod_balancer/test.py)
- [tests/integration/test_jbod_ha/test.py](tests/integration/test_jbod_ha/test.py)
- [tests/integration/test_keeper_4lw_reconfiguration/test.py](tests/integration/test_keeper_4lw_reconfiguration/test.py)
- [tests/integration/test_keeper_as_server/test.py](tests/integration/test_keeper_as_server/test.py)
- [tests/integration/test_keeper_auth/test.py](tests/integration/test_keeper_auth/test.py)
- [tests/integration/test_keeper_back_to_back/test.py](tests/integration/test_keeper_back_to_back/test.py)
- [tests/integration/test_keeper_block_acl/test.py](tests/integration/test_keeper_block_acl/test.py)
- [tests/integration/test_keeper_broken_logs/test.py](tests/integration/test_keeper_broken_logs/test.py)
- [tests/integration/test_keeper_catchup_response_queue/test.py](tests/integration/test_keeper_catchup_response_queue/test.py)
- [tests/integration/test_keeper_client_config/test.py](tests/integration/test_keeper_client_config/test.py)
- [tests/integration/test_keeper_commit_readahead_no_reset/test.py](tests/integration/test_keeper_commit_readahead_no_reset/test.py)
- [tests/integration/test_keeper_disks/test.py](tests/integration/test_keeper_disks/test.py)
- [tests/integration/test_keeper_feature_flags_config/test.py](tests/integration/test_keeper_feature_flags_config/test.py)
- [tests/integration/test_keeper_four_word_command/test.py](tests/integration/test_keeper_four_word_command/test.py)
- [tests/integration/test_keeper_http_jemalloc/test.py](tests/integration/test_keeper_http_jemalloc/test.py)
- [tests/integration/test_keeper_http_storage_control/test.py](tests/integration/test_keeper_http_storage_control/test.py)
- [tests/integration/test_keeper_invalid_digest/test.py](tests/integration/test_keeper_invalid_digest/test.py)
- [tests/integration/test_keeper_leader_metrics/test.py](tests/integration/test_keeper_leader_metrics/test.py)
- [tests/integration/test_keeper_log_gap_before_committed/test.py](tests/integration/test_keeper_log_gap_before_committed/test.py)
- [tests/integration/test_keeper_map/test.py](tests/integration/test_keeper_map/test.py)
- [tests/integration/test_keeper_max_append_byte_size/test.py](tests/integration/test_keeper_max_append_byte_size/test.py)
- [tests/integration/test_keeper_max_request_size/test.py](tests/integration/test_keeper_max_request_size/test.py)
- [tests/integration/test_keeper_multinode_simple/test.py](tests/integration/test_keeper_multinode_simple/test.py)
- [tests/integration/test_keeper_nodes_add/test.py](tests/integration/test_keeper_nodes_add/test.py)
- [tests/integration/test_keeper_nodes_move/test.py](tests/integration/test_keeper_nodes_move/test.py)
- [tests/integration/test_keeper_nodes_remove/test.py](tests/integration/test_keeper_nodes_remove/test.py)
- [tests/integration/test_keeper_persistent_log/test.py](tests/integration/test_keeper_persistent_log/test.py)
- [tests/integration/test_keeper_persistent_log_multinode/test.py](tests/integration/test_keeper_persistent_log_multinode/test.py)
- [tests/integration/test_keeper_persistent_watches/test.py](tests/integration/test_keeper_persistent_watches/test.py)
- [tests/integration/test_keeper_readahead/test.py](tests/integration/test_keeper_readahead/test.py)
- [tests/integration/test_keeper_reconfig_add/test.py](tests/integration/test_keeper_reconfig_add/test.py)
- [tests/integration/test_keeper_reconfig_remove/test.py](tests/integration/test_keeper_reconfig_remove/test.py)
- [tests/integration/test_keeper_reconfig_remove_many/test.py](tests/integration/test_keeper_reconfig_remove_many/test.py)
- [tests/integration/test_keeper_reconfig_replace_leader/test.py](tests/integration/test_keeper_reconfig_replace_leader/test.py)
- [tests/integration/test_keeper_reconfig_replace_leader_in_one_command/test.py](tests/integration/test_keeper_reconfig_replace_leader_in_one_command/test.py)
- [tests/integration/test_keeper_rejoin_removed_member_without_restart/test.py](tests/integration/test_keeper_rejoin_removed_member_without_restart/test.py)
- [tests/integration/test_keeper_restore_from_snapshot/test.py](tests/integration/test_keeper_restore_from_snapshot/test.py)
- [tests/integration/test_keeper_restore_from_snapshot/test_disk_s3.py](tests/integration/test_keeper_restore_from_snapshot/test_disk_s3.py)
- [tests/integration/test_keeper_s3_snapshot/test.py](tests/integration/test_keeper_s3_snapshot/test.py)
- [tests/integration/test_keeper_shutdown_connections/test.py](tests/integration/test_keeper_shutdown_connections/test.py)
- [tests/integration/test_keeper_slow_member_backpressure/test.py](tests/integration/test_keeper_slow_member_backpressure/test.py)
- [tests/integration/test_keeper_snapshot_on_exit/test.py](tests/integration/test_keeper_snapshot_on_exit/test.py)
- [tests/integration/test_keeper_snapshot_small_distance/test.py](tests/integration/test_keeper_snapshot_small_distance/test.py)
- [tests/integration/test_keeper_snapshots/test.py](tests/integration/test_keeper_snapshots/test.py)
- [tests/integration/test_keeper_snapshots_multinode/test.py](tests/integration/test_keeper_snapshots_multinode/test.py)
- [tests/integration/test_keeper_three_nodes_two_alive/test.py](tests/integration/test_keeper_three_nodes_two_alive/test.py)
- [tests/integration/test_keeper_two_nodes_cluster/test.py](tests/integration/test_keeper_two_nodes_cluster/test.py)
- [tests/integration/test_keeper_unpreprocessed_logs_livelock/test.py](tests/integration/test_keeper_unpreprocessed_logs_livelock/test.py)
- [tests/integration/test_keeper_watch_profile_events/test.py](tests/integration/test_keeper_watch_profile_events/test.py)
- [tests/integration/test_keeper_watches/test.py](tests/integration/test_keeper_watches/test.py)
- [tests/integration/test_keeper_znode_time/test.py](tests/integration/test_keeper_znode_time/test.py)
- [tests/integration/test_keeper_zookeeper_converter/test.py](tests/integration/test_keeper_zookeeper_converter/test.py)
- [tests/integration/test_lost_part_during_startup/test.py](tests/integration/test_lost_part_during_startup/test.py)
- [tests/integration/test_parallel_replicas_custom_key/test.py](tests/integration/test_parallel_replicas_custom_key/test.py)
- [tests/integration/test_parallel_replicas_insert_select/test.py](tests/integration/test_parallel_replicas_insert_select/test.py)
- [tests/integration/test_parallel_replicas_insert_select_coordinator_reuse/test.py](tests/integration/test_parallel_replicas_insert_select_coordinator_reuse/test.py)
- [tests/integration/test_parallel_replicas_invisible_parts/test.py](tests/integration/test_parallel_replicas_invisible_parts/test.py)
- [tests/integration/test_parallel_replicas_over_distributed/test.py](tests/integration/test_parallel_replicas_over_distributed/test.py)
- [tests/integration/test_parts_delete_zookeeper/test.py](tests/integration/test_parts_delete_zookeeper/test.py)
- [tests/integration/test_plain_rewr_legacy_layout/test.py](tests/integration/test_plain_rewr_legacy_layout/test.py)
- [tests/integration/test_random_inserts/test.py](tests/integration/test_random_inserts/test.py)
- [tests/integration/test_refreshable_mv_no_multi_read/test.py](tests/integration/test_refreshable_mv_no_multi_read/test.py)
- [tests/integration/test_reload_clusters_config/test.py](tests/integration/test_reload_clusters_config/test.py)
- [tests/integration/test_reload_zookeeper/test.py](tests/integration/test_reload_zookeeper/test.py)
- [tests/integration/test_remove_stale_moving_parts/test.py](tests/integration/test_remove_stale_moving_parts/test.py)
- [tests/integration/test_replicated_merge_tree_encrypted_disk/test.py](tests/integration/test_replicated_merge_tree_encrypted_disk/test.py)
- [tests/integration/test_replicated_merge_tree_encryption_codec/test.py](tests/integration/test_replicated_merge_tree_encryption_codec/test.py)
- [tests/integration/test_replicated_merge_tree_with_auxiliary_zookeepers/test.py](tests/integration/test_replicated_merge_tree_with_auxiliary_zookeepers/test.py)
- [tests/integration/test_s3_plain_rewritable/test.py](tests/integration/test_s3_plain_rewritable/test.py)
- [tests/integration/test_s3_plain_rewritable_rotate_tables/test.py](tests/integration/test_s3_plain_rewritable_rotate_tables/test.py)
- [tests/integration/test_scheduler_cpu/test.py](tests/integration/test_scheduler_cpu/test.py)
- [tests/integration/test_scheduler_cpu_preemptive/test.py](tests/integration/test_scheduler_cpu_preemptive/test.py)
- [tests/integration/test_scheduler_memory/test.py](tests/integration/test_scheduler_memory/test.py)
- [tests/integration/test_scheduler_query/test.py](tests/integration/test_scheduler_query/test.py)
- [tests/integration/test_shutdown_cancels_merges/test.py](tests/integration/test_shutdown_cancels_merges/test.py)
- [tests/integration/test_storage_url/test.py](tests/integration/test_storage_url/test.py)
- [tests/integration/test_system_start_stop_listen/test.py](tests/integration/test_system_start_stop_listen/test.py)
- [tests/integration/test_temporary_data/test.py](tests/integration/test_temporary_data/test.py)
- [tests/integration/test_zookeeper_connection_log/test.py](tests/integration/test_zookeeper_connection_log/test.py)
- [tests/queries/0_stateless/03272_parallel_replicas_read_in_order.sql](tests/queries/0_stateless/03272_parallel_replicas_read_in_order.sql)
- [tests/queries/0_stateless/04024_pr_read_in_order_through_join.sql](tests/queries/0_stateless/04024_pr_read_in_order_through_join.sql)
- [tests/queries/0_stateless/04073_parallel_replicas_in_order_splits.sql](tests/queries/0_stateless/04073_parallel_replicas_in_order_splits.sql)

</details>



ClickHouse Keeper is an embedded distributed coordination service that provides a ZooKeeper-compatible interface. It is designed to manage key coordination tasks for ClickHouse such as replication management, distributed DDL execution, session management, and leader election. Keeper can run either as an integrated part of the `clickhouse-server` process or as a standalone daemon (`clickhouse-keeper`). It implements the Raft consensus algorithm using the `NuRaft` library, providing fault-tolerant, strongly consistent replication of coordination state across a cluster.

---

## Core Coordination Service

ClickHouse Keeper maintains a hierarchical, in-memory key-value data structure known as the **ZNode tree**, which holds all coordination metadata. This ZNode tree is kept consistent across Keeper nodes by applying committed Raft log entries in a deterministic order via a replicated state machine.

### System Components and Request Pipeline

Client requests—arriving from ZooKeeper-compatible TCP clients or HTTP control endpoints—are routed through several layers that bridge network communication with the Raft consensus engine and ultimately with the ZNode storage.

### Request Pipeline and Component Interactions
```mermaid
graph TD
    subgraph "Network & Interface Layer"
        TCP["KeeperTCPHandler"]
        HTTP["FourLetterCommand"]
    end

    subgraph "Orchestration"
        Dispatcher["KeeperDispatcher"]
        Context["KeeperContext"]
    end

    subgraph "Consensus & State (Code Entities)"
        Server["KeeperServer (NuRaft Integration)"]
        SM["KeeperStateMachine"]
        Storage["KeeperStorage (ZNode Tree)"]
        Log["Changelog / KeeperLogStore"]
    end

    TCP -->|"ZooKeeperRequest"| Dispatcher
    HTTP --> Dispatcher
    Dispatcher -->|"request_queue"| Server
    Server -->|"commit_callback"| SM
    SM -->|"apply_request"| Storage
    SM -->|"append_entry"| Log
    Context -.->|"Settings/Disks"| Dispatcher
    Context -.->|"Settings/Disks"| SM
```
Sources: [src/Coordination/KeeperDispatcher.cpp:112-141](), [src/Coordination/KeeperStorage.h:32-44](), [src/Coordination/KeeperServer.cpp:129-154](), [src/Coordination/KeeperStateMachine.cpp:104-125](), [src/Coordination/Changelog.cpp:9-25]()

**Component Roles:**

- **`KeeperTCPHandler`**: Manages TCP connections including ZooKeeper protocol handshake, session establishment, and request processing [src/Server/KeeperTCPHandler.cpp:8-107]().

- **`FourLetterCommand`**: Handles administrative HTTP commands (commonly known as Four Letter Words, e.g., `stat`, `mntr`) used for monitoring and diagnostics [src/Coordination/FourLetterCommand.cpp:1-50]().

- **`KeeperDispatcher`**: Acts as the central coordinator routing client requests to the Raft cluster, managing sessions, watches, and request timeouts [src/Coordination/KeeperDispatcher.cpp:112-141]().

- **`KeeperStorage`**: Implements the in-memory hierarchical ZNode tree supporting ephemeral nodes, watches, access control lists (ACLs), and versioning [src/Coordination/KeeperStorage.h:32-44]().

- **`KeeperServer`**: Integrates with the NuRaft library to handle Raft consensus protocol messages, leader election, and cluster membership [src/Coordination/KeeperServer.cpp:129-154]().

- **`KeeperStateMachine`**: Applies committed Raft log entries to mutate the KeeperStorage and manage snapshots [src/Coordination/KeeperStateMachine.cpp:104-125]().

- **`Changelog` / `KeeperLogStore`**: Persistent storage mechanism for Raft log entries, ensuring durability and recoverability [src/Coordination/Changelog.cpp:9-25]().

---

## Raft Consensus and Persistent Storage

ClickHouse Keeper leverages the Raft consensus algorithm to guarantee both high availability and consistency. Any state change is appended as a log entry that is replicated across a majority of nodes before being committed and applied to the in-memory ZNode tree via the replicated state machine.

### Durability and Recovery Architecture

Persistence and recovery features include:

| Feature               | Description                                                          | Code Entity                                   |
|-----------------------|----------------------------------------------------------------------|-----------------------------------------------|
| **Changelog**         | Disk-backed log for Raft entries, optionally compressed with ZSTD    | `Changelog` [src/Coordination/Changelog.cpp:141-144]()     |
| **Snapshots**         | Periodic full state dumps of the ZNode tree to local storage or S3   | `KeeperSnapshotManager` [src/Coordination/KeeperSnapshotManager.cpp:79-85]() |
| **State Machine**     | Coordinates application of committed log entries and snapshot management | `KeeperStateMachine` [src/Coordination/KeeperStateMachine.cpp:133-160]()     |
| **In-Memory Tree**    | Hierarchical ZNode storage structure                                 | `KeeperStorage` [src/Coordination/KeeperStorage.h:345]()   |
| **ACL Management**    | Efficient ACL encoding via ID mapping                               | `ACLMap` [src/Coordination/KeeperStorage.h:115]()          |

### Keeper Persistence and State Machine Class Structure
```mermaid
classDiagram
    class KeeperStorage {
        +KeeperNodesStorage nodes
        +ACLMap acl_map
        +processRequest(KeeperRequest)
    }
    class KeeperStateMachine {
        +KeeperSnapshotManager snapshot_manager
        +KeeperLogStore log_store
        +commit(log_index, data)
    }
    class Changelog {
        +computeRecordChecksum()
        +appendEntry(entry)
    }
    class KeeperSnapshotManager {
        +serializeSnapshotToDisk()
        +deserializeSnapshotFromBuffer()
    }
    KeeperStateMachine --> KeeperStorage : applies committed logs
    KeeperStateMachine --> KeeperSnapshotManager : manages snapshots
    KeeperStateMachine --> Changelog : persists Raft logs
    KeeperSnapshotManager ..> KeeperStorage : restores state from
```
Sources: [src/Coordination/Changelog.cpp:141-144](), [src/Coordination/KeeperSnapshotManager.cpp:79-85](), [src/Coordination/KeeperStateMachine.cpp:133-160](), [src/Coordination/KeeperStorage.h:115]()

For detailed architectural and implementation details of Raft integration, Keeper storage, snapshot management, and changelog persistence, refer to **[Keeper Architecture and Raft Consensus](#6.1)**.

---

## ZooKeeper Compatibility and Operational Tooling

Keeper is fully compatible with the Apache ZooKeeper wire protocol, enabling seamless use of existing ZooKeeper clients and administration tools.

### Client Library and Session Features

- **`ZooKeeperImpl`**: Native C++ client implementation used internally by ClickHouse, handling client session lifecycle, authentication, and request handling [src/Common/ZooKeeper/ZooKeeperImpl.cpp:138-175]().

- **Session Management**: Supports client sessions with session IDs and passwords; ephemeral nodes linked to sessions are auto-deleted on session expiration [src/Coordination/KeeperStorage.cpp:201-210]().

- **Watches**: Implements ZooKeeper-standard watches (on data and child nodes) as well as persistent recursive watches, to notify clients of node changes efficiently [src/Coordination/KeeperStorage.h:54-61]().

### Administrative Commands and Monitoring

- **Four-Letter Word (4LW) Commands**: Supports common ZooKeeper admin commands like `stat`, `mntr`, `ruok`, and `cons` for diagnostics and cluster health checking [src/Coordination/FourLetterCommand.cpp:1-50]().

- **`keeper-client`**: Command-line interface tool to interact with Keeper clusters.

- **Profile Events and Metrics**: Internal instrumentation tracks operational metrics such as committed entries, snapshot creations, and watch triggers [src/Coordination/KeeperStorage.cpp:43-50](), [src/Coordination/KeeperStateMachine.cpp:41-60]().

For comprehensive details on the client library, testing utilities, CLI tooling, and HTTP administrative endpoints, see **[ZooKeeper Client and Keeper Tooling](#6.2)**.

Sources: [src/Common/ZooKeeper/ZooKeeperImpl.cpp:138-175](), [src/Coordination/KeeperStorage.cpp:43-50](), [src/Coordination/KeeperStateMachine.cpp:41-60](), [src/Coordination/KeeperStorage.h:54-61](), [src/Coordination/FourLetterCommand.cpp:1-50]()

---

## Configuration and Context

Keeper’s runtime behavior and cluster topology are configured and managed via the `KeeperContext` and `CoordinationSettings`. These configure key parameters such as cluster membership, timeouts, storage paths, and quorum policies.

### Important Configuration Settings

Notable coordination settings include:

| Setting             | Description                                    | Location                                   |
|---------------------|------------------------------------------------|--------------------------------------------|
| `session_timeout_ms`| Maximum client session timeout in milliseconds | [src/Coordination/CoordinationSettings.cpp:25]()      |
| `snapshot_distance` | Number of log entries between snapshots       | [src/Coordination/CoordinationSettings.cpp:38]()      |
| `raft_logs_level`   | Log level for NuRaft library logs              | [src/Coordination/CoordinationSettings.cpp:44]()      |
| `compress_logs`     | Whether to compress Raft logs (ZSTD compression) | [src/Coordination/CoordinationSettings.cpp:65]()      |
| `quorum_reads`      | Whether to perform linearizable quorum reads  | [src/Coordination/CoordinationSettings.cpp:63]()      |

### Disk and Snapshot Storage

`KeeperContext` initializes storage for Raft logs and snapshots, supporting both local disks and S3-compatible backends. This abstraction allows transparent persistence and recovery [src/Coordination/KeeperContext.cpp:150-183]().

Sources: [src/Coordination/CoordinationSettings.cpp:25-71](), [src/Coordination/KeeperContext.cpp:150-183]()

---

## Summary

ClickHouse Keeper is a native, embedded, Raft-based coordination service that offers ZooKeeper wire protocol compatibility. It enables ClickHouse clusters to manage replication, distributed DDL, and leader election with strong consistency and high availability. Its architecture separates network handling, consensus, and state management clearly, and it provides persistent state with snapshots and changelog for fault tolerance.

For complete technical details, refer to the child documents:  
- [Keeper Architecture and Raft Consensus](#6.1) — detailed coverage of `KeeperStorage`, Raft integration via `NuRaft`, snapshot lifecycle, and `Changelog` management.  
- [ZooKeeper Client and Keeper Tooling](#6.2) — detailed coverage of the `ZooKeeperImpl` client library, Keeper CLI tooling, HTTP endpoints, and administrative commands.

---

**Sources:**  
[src/Coordination/KeeperDispatcher.cpp:112-141](), [src/Coordination/KeeperStorage.h:32-61](), [src/Coordination/KeeperServer.cpp:129-154](), [src/Coordination/KeeperStateMachine.cpp:41-60](), [src/Coordination/Changelog.cpp:9-25](), [src/Coordination/KeeperSnapshotManager.cpp:79-85](), [src/Common/ZooKeeper/ZooKeeperImpl.cpp:138-175](), [src/Coordination/FourLetterCommand.cpp:1-50](), [src/Coordination/CoordinationSettings.cpp:25-71](), [src/Coordination/KeeperContext.cpp:150-183]()

---

