<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 6 High Availability and Distribution · fetched 2026-11-19 -->

# High Availability and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sentinel.conf](sentinel.conf)
- [src/cluster.c](src/cluster.c)
- [src/cluster.h](src/cluster.h)
- [src/cluster_legacy.c](src/cluster_legacy.c)
- [src/cluster_legacy.h](src/cluster_legacy.h)
- [src/cluster_slot_stats.c](src/cluster_slot_stats.c)
- [src/sentinel.c](src/sentinel.c)
- [tests/sentinel/tests/00-base.tcl](tests/sentinel/tests/00-base.tcl)
- [tests/sentinel/tests/01-conf-update.tcl](tests/sentinel/tests/01-conf-update.tcl)
- [tests/sentinel/tests/02-slaves-reconf.tcl](tests/sentinel/tests/02-slaves-reconf.tcl)
- [tests/sentinel/tests/05-manual.tcl](tests/sentinel/tests/05-manual.tcl)
- [tests/sentinel/tests/06-ckquorum.tcl](tests/sentinel/tests/06-ckquorum.tcl)
- [tests/sentinel/tests/07-down-conditions.tcl](tests/sentinel/tests/07-down-conditions.tcl)
- [tests/sentinel/tests/09-acl-support.tcl](tests/sentinel/tests/09-acl-support.tcl)
- [tests/sentinel/tests/10-replica-priority.tcl](tests/sentinel/tests/10-replica-priority.tcl)
- [tests/sentinel/tests/11-port-0.tcl](tests/sentinel/tests/11-port-0.tcl)
- [tests/unit/cluster/slot-stats.tcl](tests/unit/cluster/slot-stats.tcl)

</details>



## Purpose and Scope

This document covers Redis's mechanisms for achieving high availability and horizontal scalability. Redis provides two complementary systems:

- **Redis Cluster**: A distributed implementation that partitions data across multiple master nodes using hash slots, enabling horizontal scaling and automatic failover within the cluster topology.
- **Redis Sentinel**: A monitoring and failover system for traditional master-replica deployments, providing high availability without data partitioning.

For details on how these subsystems interface with code entities, see the sections below. For information about master-replica replication mechanics, see [Persistence and Replication](#7). For data storage internals, see [Data Storage and Management](#3).

Sources: `[src/cluster.c:15-19]()`, `[src/sentinel.c:34-160]()`, `[src/cluster.h:22-41]()`

---

## Architecture Overview

Redis supports two distinct deployment patterns for high availability and distribution, each mapping to specific source files and core data structures in the codebase:

```mermaid
graph TB
    subgraph "ClusterModeCodeSpace"
        CLUSTER_C["src/cluster.c"]
        CLUSTER_STATE["clusterState struct"]
        CLUSTER_NODE["clusterNode struct"]
        CLUSTER_C --> CLUSTER_STATE
        CLUSTER_STATE --> CLUSTER_NODE
    end

    subgraph "SentinelModeCodeSpace"
        SENTINEL_C["src/sentinel.c"]
        SENTINEL_STATE["sentinelRedisInstance struct"]
        INSTANCE_LINK["instanceLink struct"]
        SENTINEL_C --> SENTINEL_STATE
        SENTINEL_STATE --> INSTANCE_LINK
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Mapping High-Availability Modes to Code Entities*

Sources: `[src/cluster.c:15-28]`, `[src/sentinel.c:38-160]()`

---

## Redis Cluster

### Core Architecture

Redis Cluster implements a distributed, sharded data store where data is partitioned across multiple master nodes. The cluster is initialized through `clusterInit`, `clusterCommonInit`, and `clusterInitLast` functions `[src/cluster.h:82-84]()`.

```mermaid
graph TB
    subgraph "ClusterStateEntitySpace"
        SERVER_SERVER["redisServer struct"]
        CLUSTER_STATE_STRUCT["clusterState struct<br/>[src/cluster_legacy.c]"]
        MYSELF_NODE["clusterNode *myself<br/>[src/cluster_legacy.c]"]
        NODES_DICT["dict *nodes<br/>[src/cluster_legacy.c]"]
        SLOTS_ARRAY["clusterNode *slots[16384]<br/>[src/cluster_legacy.h]"]
        
        SERVER_SERVER --> CLUSTER_STATE_STRUCT
        CLUSTER_STATE_STRUCT --> MYSELF_NODE
        CLUSTER_STATE_STRUCT --> NODES_DICT
        CLUSTER_STATE_STRUCT --> SLOTS_ARRAY
        
        NODES_DICT --> CLUSTER_NODE_STRUCT["clusterNode struct"]
        CLUSTER_NODE_STRUCT --> CLUSTER_LINK_STRUCT["clusterLink *link<br/>[src/cluster_legacy.h]"]
        CLUSTER_LINK_STRUCT --> CONNECTION_STRUCT["connection *conn<br/>[src/connection.h]"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Redis Cluster State and Node Code Architecture*

Nodes communicate using a binary protocol on a separate cluster bus port (`server.port + CLUSTER_PORT_INCR`, where `CLUSTER_PORT_INCR` is `10000`) `[src/cluster_legacy.h:18-18]()`. The local view is maintained via `clusterState` `[src/cluster_legacy.c:117-120]()`, and `myself` tracks the current instance `[src/cluster_legacy.c:40-40]()`.

For full technical details on hash slot sharding, cluster bus messages, redirection handling, and commands, see [Redis Cluster](#6.1).

Sources: `[src/cluster.c:15-28]()`, `[src/cluster.h:22-41]()`, `[src/cluster_legacy.h:18-48]()`, `[src/cluster_legacy.c:37-41]()`

### Hash Slot Partitioning and Slot Stats

The key space is partitioned into 16,384 hash slots (`CLUSTER_SLOTS`) `[src/cluster.h:23-23]()`. Keys are mapped to slots via CRC16 (`keyHashSlot`), supporting hash tags (`{...}`) to force specific keys into the same slot `[src/cluster.h:60-79]()`. 

Redis 8.x extends this with `CLUSTER SLOT-STATS` (`src/cluster_slot_stats.c`), tracking per-slot metrics such as CPU usage (`cpu-usec`), memory size (`memory-bytes`), key count, and network traffic (`network-bytes-in`/`out`).

Sources: `[src/cluster.h:23-79]()`, `[src/cluster_slot_stats.c:49-138]()`

### Atomic Slot Migration (ASM) and Redis 8.x Commands

Redis 8.x features enhanced Atomic Slot Migration (ASM) implemented via `cluster_asm.h` and helper routines in `src/cluster.c`. This allows live movement of hash slots between cluster nodes without stopping client traffic.

For details, see [Redis Cluster](#6.1).

Sources: `[src/cluster.c:22-25]()`, `[src/cluster.h:109-110]()`

---

## Redis Sentinel

### Architecture and Components

Sentinel provides high availability for non-clustered Redis deployments by monitoring instances and automating failovers. Core data structures include `sentinelAddr` for addressing `[src/sentinel.c:41-45]()`, `sentinelRedisInstance` representing monitored nodes `[src/sentinel.c:48-64]()`, and `instanceLink` managing asynchronous `hiredis` connections (`cc` for commands, `pc` for Pub/Sub) `[src/sentinel.c:141-152]()`.

For details, see [Redis Sentinel](#6.2).

Sources: `[src/sentinel.c:38-160]()`

### Monitoring and Failure Detection

Sentinels interact with monitored instances using periodic `PING`, `INFO`, and Pub/Sub messages over the `__sentinel__:hello` channel `[src/sentinel.c:63-83]()`. Instances transition into Subjectively Down (`SRI_S_DOWN`) or Objectively Down (`SRI_O_DOWN`) states based on quorum agreements `[src/sentinel.c:51-52]()`.

For details, see [Redis Sentinel](#6.2).

Sources: `[src/sentinel.c:47-83]()`

### Failover State Machine

When a master enters `SRI_O_DOWN`, Sentinels run an election protocol and execute a multi-state failover machine (`SENTINEL_FAILOVER_STATE_*`) ranging from replica selection to configuration propagation `[src/sentinel.c:92-102]()`. Testing features like `SENTINEL SIMULATE-FAILURE` allow injecting faults (e.g., `crash-after-election`) during automated test suites `[src/sentinel.c:122-126]()`, `[tests/sentinel/tests/05-manual.tcl:65-94]()`.

For details, see [Redis Sentinel](#6.2).

Sources: `[src/sentinel.c:89-126]`, `[tests/sentinel/tests/05-manual.tcl:65-94]()`

---

## Comparison: Cluster vs Sentinel

| Feature | Redis Cluster | Redis Sentinel |
| :--- | :--- | :--- |
| **Sharding** | Native (16,384 slots) `[src/cluster.h:23]()` | None (Single Master) |
| **High Availability** | Built-in `[src/cluster.c:15]()` | External (Sentinel processes) `[src/sentinel.c:1]()` |
| **Scaling** | Horizontal (add/remove nodes) | Vertical (larger master) |
| **Client Interaction** | Handles `MOVED`/`ASK` redirects `[src/cluster.h:31-36]()` | Queries Sentinel for master `[sentinel.conf:75-92]()` |
| **Primary Use Case** | Large datasets, high throughput | HA for smaller, single-master sets |

Sources: `[src/cluster.c:15-19]()`, `[src/sentinel.c:1-10]()`, `[src/cluster.h:23-36]()`, `[sentinel.conf:75-92]()`

---

