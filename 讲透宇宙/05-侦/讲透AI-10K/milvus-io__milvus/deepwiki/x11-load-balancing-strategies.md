<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Load Balancing Strategies · fetched 2026-11-19 -->

# Load Balancing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/querycoordv2/balance/balance.go](internal/querycoordv2/balance/balance.go)
- [internal/querycoordv2/balance/balance_test.go](internal/querycoordv2/balance/balance_test.go)
- [internal/querycoordv2/balance/channel_level_score_balancer.go](internal/querycoordv2/balance/channel_level_score_balancer.go)
- [internal/querycoordv2/balance/channel_level_score_balancer_test.go](internal/querycoordv2/balance/channel_level_score_balancer_test.go)
- [internal/querycoordv2/balance/multi_target_balance.go](internal/querycoordv2/balance/multi_target_balance.go)
- [internal/querycoordv2/balance/multi_target_balancer_test.go](internal/querycoordv2/balance/multi_target_balancer_test.go)
- [internal/querycoordv2/balance/rowcount_based_balancer.go](internal/querycoordv2/balance/rowcount_based_balancer.go)
- [internal/querycoordv2/balance/rowcount_based_balancer_test.go](internal/querycoordv2/balance/rowcount_based_balancer_test.go)
- [internal/querycoordv2/balance/score_based_balancer.go](internal/querycoordv2/balance/score_based_balancer.go)
- [internal/querycoordv2/balance/score_based_balancer_test.go](internal/querycoordv2/balance/score_based_balancer_test.go)
- [internal/querycoordv2/meta/replica.go](internal/querycoordv2/meta/replica.go)
- [internal/querycoordv2/meta/replica_manager.go](internal/querycoordv2/meta/replica_manager.go)
- [internal/querycoordv2/meta/replica_manager_test.go](internal/querycoordv2/meta/replica_manager_test.go)
- [internal/querycoordv2/meta/replica_test.go](internal/querycoordv2/meta/replica_test.go)
- [internal/querycoordv2/observers/replica_observer.go](internal/querycoordv2/observers/replica_observer.go)
- [internal/querycoordv2/observers/replica_observer_test.go](internal/querycoordv2/observers/replica_observer_test.go)
- [internal/querycoordv2/ops_service_test.go](internal/querycoordv2/ops_service_test.go)
- [internal/querycoordv2/utils/meta.go](internal/querycoordv2/utils/meta.go)

</details>



## Purpose and Scope

This page documents the load balancing strategies used by `QueryCoord` (`internal/querycoordv2/balance/`) to distribute segments and channels across `QueryNode` instances. These strategies determine how data is assigned to nodes to optimize query performance, resource utilization, and high availability. For information about how `QueryCoord` manages `QueryNode` instances and coordinates query operations, see [Query Coordinator](#2.4). For details on how segments are distributed and tracked, see [Segment Assignment and Distribution](#2.4.2).

---

## Overview

QueryCoord manages load distribution across `QueryNode` workers through three fundamental mechanisms:

1.  **Shard Leaders**: Each DML channel is assigned a shard leader via the `ShardDelegator` pattern, coordinating query execution for that channel's data.
2.  **Replica Management**: Collections are organized into replicas managed by `ReplicaManager` (`internal/querycoordv2/meta/replica_manager.go`), where each replica contains a set of `QueryNode` instances holding identical data.
3.  **Load Balancing Algorithms**: Pluggable balancers (implementing the `Balance` interface) redistribute segments and channels across nodes within a replica based on strategies such as row count, node scoring, and multi-target cost optimization.

**Balancer Architecture & Code Entity Mapping**:
The following diagram bridges natural language balancer descriptions to their concrete Go structs and files under `internal/querycoordv2/balance/`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_RR["Round-Robin Balancer"]
        NL_RowCount["Row-Count Balancer"]
        NL_Score["Score-Based Balancer"]
        NL_Multi["Multi-Target Balancer"]
    end

    subgraph "CodeEntitySpace"
        CE_RR["RoundRobinBalancer<br/>internal/querycoordv2/balance/balance.go"]
        CE_RowCount["RowCountBasedBalancer<br/>internal/querycoordv2/balance/rowcount_based_balancer.go"]
        CE_Score["ScoreBasedBalancer<br/>internal/querycoordv2/balance/score_based_balancer.go"]
        CE_Multi["MultiTargetBalancer<br/>internal/querycoordv2/balance/multi_target_balance.go"]
    end

    NL_RR --> CE_RR
    NL_RowCount --> CE_RowCount
    NL_Score --> CE_Score
    NL_Multi --> CE_Multi
```
Sources: [internal/querycoordv2/balance/balance.go:37-61](), [internal/querycoordv2/balance/rowcount_based_balancer.go:39-45](), [internal/querycoordv2/balance/score_based_balancer.go:39-45](), [internal/querycoordv2/balance/multi_target_balance.go:1-22]()

---

## Replica Management and Resource Groups

### Replica Structure and Manager

A replica is represented by the `Replica` struct, and its lifecycle is managed by `ReplicaManager` (`internal/querycoordv2/meta/replica_manager.go`). Load balancing operations execute independently within each replica boundary.

```mermaid
classDiagram
    class ReplicaManagerInterface {
        <<interface>>
        +Recover()
        +Get()
        +Spawn()
        +TransferReplica()
        +GetByCollection()
    }

    class ReplicaManager {
        -collLock: KeyLock
        -flatReplicas: ConcurrentMap
        -coll2Replicas: ConcurrentMap
        +Recover()
        +Get()
    }

    ReplicaManagerInterface <|.. ReplicaManager
```
Sources: [internal/querycoordv2/meta/replica_manager.go:43-110]()

### Resource Group Integration

Resource groups isolate physical nodes. `QueryCoord` assigns replicas to specific resource groups using policies defined in `internal/querycoordv2/utils/meta.go`:
-   **Node Allocation**: `AssignReplica()` verifies that target resource groups have sufficient online nodes to satisfy replica requirements [internal/querycoordv2/utils/meta.go:109-157]().
-   **Dynamic Recovery**: `RecoverReplicaOfCollection()` synchronizes node membership when resource group configurations or node topologies change [internal/querycoordv2/utils/meta.go:84-100]().

Sources: [internal/querycoordv2/utils/meta.go:84-157]()

---

## Load Balancing Algorithms

### RowCountBasedBalancer

The `RowCountBasedBalancer` (`internal/querycoordv2/balance/rowcount_based_balancer.go`) balances segments by computing total row counts on each `QueryNode` within a replica, attempting to equalize data volume rather than segment count.

**Execution Flow**:
1.  `BalanceReplica()` checks if channel balancing is enabled via `AutoBalanceChannel`, falling back to `balanceSegments()` [internal/querycoordv2/balance/rowcount_based_balancer.go:55-78]().
2.  `genSegmentPlan()` calculates the average row count across all read-write nodes (`rwNodes`) [internal/querycoordv2/balance/rowcount_based_balancer.go:111-131]().
3.  Segments from nodes exceeding the average are selected and assigned to nodes with row counts below the average using `assignPolicy.AssignSegment()` [internal/querycoordv2/balance/rowcount_based_balancer.go:132-169]().

```mermaid
sequenceDiagram
    participant QC as "QueryCoord"
    participant Balancer as "RowCountBasedBalancer"
    participant Dist as "DistributionManager"
    participant Policy as "AssignPolicy"

    QC->>Balancer: "BalanceReplica(ctx, replica)"
    activate Balancer
    Balancer->>Dist: "GetByFilter(CollectionID, NodeID)"
    Dist-->>Balancer: "Segments distribution"
    Balancer->>Balancer: "Calculate total row count & average"
    Balancer->>Policy: "AssignSegment(ctx, collectionID, segmentsToMove, nodesWithLessRow)"
    Policy-->>Balancer: "segmentPlans"
    Balancer-->>QC: "segmentPlans, channelPlans"
    deactivate Balancer
```
Sources: [internal/querycoordv2/balance/rowcount_based_balancer.go:39-169]()

### ScoreBasedBalancer

The `ScoreBasedBalancer` (`internal/querycoordv2/balance/score_based_balancer.go`) evaluates node load using a composite score formula factoring in collection-specific and global workload metrics.

-   **Scoring Formula**: `Score = collection_row_count + (global_row_count * factor)` [internal/querycoordv2/balance/score_based_balancer.go:35-38]().
-   **Redundancy Check**: Segments appearing multiple times in the distribution are filtered out to prevent conflicting multi-node moves [internal/querycoordv2/balance/score_based_balancer.go:127-130]().

Sources: [internal/querycoordv2/balance/score_based_balancer.go:39-170]()

### ChannelLevelScoreBalancer

The `ChannelLevelScoreBalancer` (`internal/querycoordv2/balance/channel_level_score_balancer.go`) extends `ScoreBasedBalancer` to offer channel-aware distribution. It attempts to operate in an "exclusive mode" where segments belonging to a specific DML channel are restricted to the subset of nodes assigned to watch that channel. If any channel has no dedicated nodes, it safely falls back to standard score-based balancing [internal/querycoordv2/balance/channel_level_score_balancer.go:37-107]().

Sources: [internal/querycoordv2/balance/channel_level_score_balancer.go:37-107]()

### MultiTargetBalancer

The `MultiTargetBalancer` (`internal/querycoordv2/balance/multi_target_balance.go`) optimizes distribution across multiple collections simultaneously by minimizing a normalized cost function.

-   **Cost Models**: It defines `rowCountCostModel` and `segmentCountCostModel` to measure imbalance on a scale from `0` (perfectly balanced) to `1` (all data on one node) [internal/querycoordv2/balance/multi_target_balance.go:24-103]().
-   **Plan Generators**: `basePlanGenerator` manages cluster states and applies weighted cost factors (`RowCountFactor`, `GlobalRowCountFactor`, `SegmentCountFactor`, `GlobalSegmentCountFactor`) to evaluate candidate migration plans [internal/querycoordv2/balance/multi_target_balance.go:132-151]().

Sources: [internal/querycoordv2/balance/multi_target_balance.go:24-151]()

---

