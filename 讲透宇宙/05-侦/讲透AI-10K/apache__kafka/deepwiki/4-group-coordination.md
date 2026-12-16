<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · page 4 Group Coordination · fetched 2026-11-19 -->

# Group Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/Group.java](group-coordinator/src/main/java/org/apache/kafka/coordinator/group/Group.java)
- [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorService.java](group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorService.java)
- [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java](group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java)
- [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java](group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java)
- [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/OffsetMetadataManager.java](group-coordinator/src/main/java/org/apache/kafka/coordinator/group/OffsetMetadataManager.java)
- [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/streams/StreamsGroup.java](group-coordinator/src/main/java/org/apache/kafka/coordinator/group/streams/StreamsGroup.java)
- [group-coordinator/src/test/java/org/apache/kafka/coordinator/group/GroupCoordinatorServiceTest.java](group-coordinator/src/test/java/org/apache/kafka/coordinator/group/GroupCoordinatorServiceTest.java)
- [group-coordinator/src/test/java/org/apache/kafka/coordinator/group/GroupCoordinatorShardTest.java](group-coordinator/src/test/java/org/apache/kafka/coordinator/group/GroupCoordinatorShardTest.java)
- [group-coordinator/src/test/java/org/apache/kafka/coordinator/group/GroupMetadataManagerTest.java](group-coordinator/src/test/java/org/apache/kafka/coordinator/group/GroupMetadataManagerTest.java)
- [group-coordinator/src/test/java/org/apache/kafka/coordinator/group/GroupMetadataManagerTestContext.java](group-coordinator/src/test/java/org/apache/kafka/coordinator/group/GroupMetadataManagerTestContext.java)
- [group-coordinator/src/test/java/org/apache/kafka/coordinator/group/OffsetMetadataManagerTest.java](group-coordinator/src/test/java/org/apache/kafka/coordinator/group/OffsetMetadataManagerTest.java)
- [group-coordinator/src/test/java/org/apache/kafka/coordinator/group/streams/StreamsGroupTest.java](group-coordinator/src/test/java/org/apache/kafka/coordinator/group/streams/StreamsGroupTest.java)

</details>



Group coordination is the subsystem within Kafka brokers responsible for managing consumer groups, streams groups, share groups, and their associated offset storage. The group coordinator handles group membership, rebalancing, assignment computation, and persisting committed offsets to the `__consumer_offsets` internal topic. This page covers the overall architecture and coordination mechanisms; for specific group types and detailed component descriptions, see [Group Coordinator Architecture](#4.1), [Consumer Groups](#4.2), [Streams Groups](#4.3), [Share Groups](#4.4), and [Offset Management](#4.5).

## Overview

The group coordination system enables multiple clients to coordinate consumption of Kafka topics. It supports four distinct group types:

| Group Type | Protocol | Use Case | API Keys |
|------------|----------|----------|----------|
| **Classic** | Join/Sync/Heartbeat | Legacy consumer groups | `JOIN_GROUP`, `SYNC_GROUP`, `HEARTBEAT`, `LEAVE_GROUP` |
| **Consumer** | ConsumerGroupHeartbeat | Modern consumer groups with server-side assignment | `CONSUMER_GROUP_HEARTBEAT` |
| **Streams** | StreamsGroupHeartbeat | Kafka Streams applications with task assignment | `STREAMS_GROUP_HEARTBEAT` |
| **Share** | ShareGroupHeartbeat | Shared consumption with record-level acknowledgment | `SHARE_GROUP_HEARTBEAT` |

Each group type has distinct coordination semantics but shares common infrastructure for storing metadata and offsets.

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java:41-81](), [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java:74-110]()

## Architecture

### Component Hierarchy

```mermaid
graph TD
    subgraph "Request Routing Layer"
        [KafkaApis]
        [GroupCoordinatorService]
    end

    subgraph "Execution Layer (CoordinatorRuntime)"
        [CoordinatorRuntime]
        Shard0["GroupCoordinatorShard (Partition 0)"]
        Shard1["GroupCoordinatorShard (Partition 1)"]
    end
    
    subgraph "Logic Layer (Per Shard)"
        [GroupMetadataManager]
        [OffsetMetadataManager]
    end
    
    subgraph "Storage Layer"
        ConsumerOffsets["__consumer_offsets"]
        ShareState["__share_group_state"]
    end
    
    [KafkaApis] -->|"Route by groupId"| [GroupCoordinatorService]
    [GroupCoordinatorService] -->|"Manages"| [CoordinatorRuntime]
    [CoordinatorRuntime] -->|"Shard 0"| Shard0
    [CoordinatorRuntime] -->|"Shard 1"| Shard1
    
    Shard0 -->|"Contains"| [GroupMetadataManager]
    Shard0 -->|"Contains"| [OffsetMetadataManager]
    
    [GroupMetadataManager] -->|"Delegates Offsets"| [OffsetMetadataManager]
    [GroupMetadataManager] -.->|"Writes to"| ConsumerOffsets
    [GroupMetadataManager] -.->|"Writes to"| ShareState
```

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorService.java:160-258](), [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java:71-120]()

### Request Processing Flow

```mermaid
graph LR
    Client["Client"]
    [KafkaApis]
    [GroupCoordinatorService]
    [GroupCoordinatorShard]
    [GroupMetadataManager]
    
    Client -->|"1. Heartbeat/Join/Commit"| [KafkaApis]
    [KafkaApis] -->|"2. Route to"| [GroupCoordinatorService]
    [GroupCoordinatorService] -->|"3. submitTransaction / submitQuery"| [GroupCoordinatorShard]
    [GroupCoordinatorShard] -->|"4. Process Request"| [GroupMetadataManager]
    [GroupMetadataManager] -->|"5. Generate CoordinatorResult"| [GroupCoordinatorShard]
    [GroupCoordinatorShard] -->|"6. Commit Records to Log"| Client
```

Clients discover their coordinator using the `FindCoordinator` API. The coordinator is determined by the leader of the `__consumer_offsets` partition computed as `hash(groupId) % numPartitions`. The `GroupCoordinatorService` routes requests to the specific `GroupCoordinatorShard` responsible for that partition [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorService.java:330-350]().

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorService.java:350-400](), [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java:255-300]()

## Core Components

### GroupCoordinatorService

The `GroupCoordinatorService` is the top-level entry point in the broker. It manages the lifecycle of the `CoordinatorRuntime`, which in turn manages individual shards [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorService.java:160-258]().

**Key Responsibilities:**
- Creating and managing `GroupCoordinatorShard` instances.
- Handling partition leadership changes (loading/unloading shards) [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorService.java:103-105]().
- Validating and routing group-related RPCs to the correct shard.

For details, see [Group Coordinator Architecture](#4.1).

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorService.java:103-258]()

### GroupCoordinatorShard

Each `GroupCoordinatorShard` represents a unit of concurrency and state for a single partition of the `__consumer_offsets` topic. It implements the `CoordinatorShard` interface required by the `CoordinatorRuntime` [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java:71-120]().

**Shard Lifecycle:**
- **onLoaded**: Triggered when the broker becomes the leader for the partition; it loads group and offset metadata from the log [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java:122-135]().
- **onUnloaded**: Triggered on leadership loss; it clears in-memory state and cancels pending timers [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java:140-150]().

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java:71-150]()

### GroupMetadataManager

The `GroupMetadataManager` contains the business logic for all group types (Classic, Consumer, Streams, and Share). It maintains the in-memory state using `TimelineHashMap` and `SnapshotRegistry` to support the `CoordinatorRuntime`'s multi-versioned concurrency model [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java:310-350]().

**Core Logic:**
- **Membership**: Manages member join/leave and heartbeats.
- **Assignment**: Coordinates with assignors to compute partition distributions [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java:88-96]().
- **State Transitions**: Manages group states (e.g., `EMPTY`, `STABLE`, `RECONCILING`) [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/streams/StreamsGroup.java:98-107]().

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java:88-110](), [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/streams/StreamsGroup.java:98-127]()

### OffsetMetadataManager

The `OffsetMetadataManager` manages the storage, retrieval, and expiration of consumer offsets. It is encapsulated within each shard to ensure offset commits are processed alongside group metadata updates [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/OffsetMetadataManager.java:80-142]().

**Key Operations:**
- `commitOffset()`: Generates `OffsetCommitValue` records to persist offsets [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/OffsetMetadataManager.java:350-400]().
- `fetchOffsets()`: Reads committed offsets from the versioned in-memory state [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/OffsetMetadataManager.java:580-620]().

For details, see [Offset Management](#4.5).

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/OffsetMetadataManager.java:80-142]()

## Group Types and State Machines

### Group Type Mapping to Code Entities

```mermaid
graph TD
    subgraph "Group Implementation Space"
        [ConsumerGroup]
        [StreamsGroup]
        [ShareGroup]
        [ClassicGroup]
    end
    
    subgraph "Record Key Space (__consumer_offsets)"
        [ConsumerGroupMemberMetadataKey]
        [StreamsGroupTopologyKey]
        [ShareGroupMetadataKey]
        [GroupMetadataKey]
    end
    
    [ConsumerGroup] --- [ConsumerGroupMemberMetadataKey]
    [StreamsGroup] --- [StreamsGroupTopologyKey]
    [ShareGroup] --- [ShareGroupMetadataKey]
    [ClassicGroup] --- [GroupMetadataKey]
```

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java:74-110](), [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/streams/StreamsGroup.java:72-107]()

### Consumer Groups (Modern Protocol)
Modern consumer groups (introduced in KIP-848) move the assignment logic to the server. The `ConsumerGroup` class manages member epochs and incremental rebalancing.
For details, see [Consumer Groups](#4.2).

### Streams Groups
Streams groups extend the modern coordination protocol to support Kafka Streams-specific concepts like subtopologies and task assignments [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/streams/StreamsGroup.java:72-107](). They transition through states such as `NOT_READY`, `ASSIGNING`, and `STABLE` [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/streams/StreamsGroup.java:98-107]().
For details, see [Streams Groups](#4.3).

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/streams/StreamsGroup.java:72-127]()

### Share Groups
Share groups support "share" consumption where multiple consumers pull from the same partition with record-level state tracking, rather than exclusive partition ownership [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java:60-62]().
For details, see [Share Groups](#4.4).

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java:60-65]()

## Storage and Persistence

### Internal Topics
- **`__consumer_offsets`**: Stores `OffsetCommitValue` and `GroupMetadataValue` records. It is the primary log for group and offset state [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java:89-94]().
- **`__share_group_state`**: Stores state for share groups, including record-level locks and acknowledgments [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorService.java:109-117]().

Sources: [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorShard.java:89-98](), [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorService.java:105-120]()

### Record Replay and State Recovery
The `CoordinatorRuntime` ensures that state is only updated by replaying records committed to the log. When a shard is loaded, it reads the partition log and calls `replay()` on the `GroupMetadataManager` and `OffsetMetadataManager` to rebuild the in-memory state [coordinator-common/src/main/java/org/apache/kafka/coordinator/common/runtime/CoordinatorRuntime.java:76-84]().

Sources: [coordinator-common/src/main/java/org/apache/kafka/coordinator/common/runtime/CoordinatorRuntime.java:76-95](), [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java:71-80]()

---

