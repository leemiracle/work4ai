<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page StreamingCoord and Channel Management · fetched 2026-11-19 -->

# StreamingCoord and Channel Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/coordinator/snmanager/streaming_node_manager.go](internal/coordinator/snmanager/streaming_node_manager.go)
- [internal/coordinator/snmanager/streaming_node_manager_test.go](internal/coordinator/snmanager/streaming_node_manager_test.go)
- [internal/coordinator/snmanager/test_utility.go](internal/coordinator/snmanager/test_utility.go)
- [internal/metastore/kv/streamingcoord/constant.go](internal/metastore/kv/streamingcoord/constant.go)
- [internal/metastore/kv/streamingcoord/kv_catalog.go](internal/metastore/kv/streamingcoord/kv_catalog.go)
- [internal/metastore/kv/streamingcoord/kv_catalog_test.go](internal/metastore/kv/streamingcoord/kv_catalog_test.go)
- [internal/mocks/mock_metastore/mock_StreamingCoordCataLog.go](internal/mocks/mock_metastore/mock_StreamingCoordCataLog.go)
- [internal/mocks/streamingcoord/server/mock_balancer/mock_Balancer.go](internal/mocks/streamingcoord/server/mock_balancer/mock_Balancer.go)
- [internal/streamingcoord/server/balancer/balancer.go](internal/streamingcoord/server/balancer/balancer.go)
- [internal/streamingcoord/server/balancer/balancer_impl.go](internal/streamingcoord/server/balancer/balancer_impl.go)
- [internal/streamingcoord/server/balancer/balancer_test.go](internal/streamingcoord/server/balancer/balancer_test.go)
- [internal/streamingcoord/server/balancer/channel/manager.go](internal/streamingcoord/server/balancer/channel/manager.go)
- [internal/streamingcoord/server/balancer/channel/manager_test.go](internal/streamingcoord/server/balancer/channel/manager_test.go)
- [internal/streamingcoord/server/balancer/request.go](internal/streamingcoord/server/balancer/request.go)
- [internal/streamingcoord/server/broadcaster/broadcast/singleton_test.go](internal/streamingcoord/server/broadcaster/broadcast/singleton_test.go)
- [internal/streamingcoord/server/broadcaster/registry/specialized_callback.go](internal/streamingcoord/server/broadcaster/registry/specialized_callback.go)
- [internal/streamingcoord/server/service/assignment.go](internal/streamingcoord/server/service/assignment.go)
- [internal/streamingcoord/server/service/assignment_test.go](internal/streamingcoord/server/service/assignment_test.go)
- [pkg/proto/messages.proto](pkg/proto/messages.proto)
- [pkg/proto/messagespb/messages.pb.go](pkg/proto/messagespb/messages.pb.go)
- [pkg/proto/streaming.proto](pkg/proto/streaming.proto)
- [pkg/proto/streamingpb/streaming.pb.go](pkg/proto/streamingpb/streaming.pb.go)
- [pkg/streaming/util/message/codegen/main.go](pkg/streaming/util/message/codegen/main.go)
- [pkg/streaming/util/message/codegen/reflect_info.json](pkg/streaming/util/message/codegen/reflect_info.json)
- [pkg/streaming/util/message/message_type.go](pkg/streaming/util/message/message_type.go)
- [pkg/streaming/util/message/reflect_info.go](pkg/streaming/util/message/reflect_info.go)
- [pkg/util/replicateutil/config_validator.go](pkg/util/replicateutil/config_validator.go)
- [pkg/util/replicateutil/config_validator_test.go](pkg/util/replicateutil/config_validator_test.go)
- [pkg/util/replicateutil/sanitize.go](pkg/util/replicateutil/sanitize.go)
- [pkg/util/replicateutil/sanitize_test.go](pkg/util/replicateutil/sanitize_test.go)

</details>



StreamingCoord is a crucial component in Milvus's streaming system, primarily responsible for managing PChannels (physical channels), providing cross-PChannel atomic broadcasting for DDL/DCL operations with resource locking, operating the tombstone scheduler, and monitoring the health of StreamingNodes.

## Purpose and Scope

This page details the internal architecture and implementation of StreamingCoord, focusing on:
1. **PChannel Assignment & Channel Manager**: Dynamic assignment, state transitions, and load balancing of physical channels across StreamingNodes (`channel.ChannelManager` [internal/streamingcoord/server/balancer/channel/manager.go](), `balancer.Balancer` [internal/streamingcoord/server/balancer/balancer.go]()).
2. **Cross-PChannel Atomic Broadcast & Resource Locking**: Managing distributed DDL and DCL tasks via `broadcaster.Broadcaster` [internal/streamingcoord/server/service/assignment.go]() with exclusive resource locking (`message.MessageType` [pkg/streaming/util/message/message_type.go]()).
3. **Tombstone Scheduler**: Managing broadcast task states including `BROADCAST_TASK_STATE_TOMBSTONE` for idempotency and deferred cleanup (`streamingpb.BroadcastTaskState` [pkg/proto/streamingpb/streaming.pb.go]()).
4. **Node Health Monitoring**: Tracking cluster topology, session revisions, and streaming node states.

---

## PChannel Assignment & Channel Manager

StreamingCoord manages the assignment of physical channels (`PChannel`) to `StreamingNode` instances via a pluggable balancer and a robust channel manager.

### Implementation Details
* **ChannelManager**: Defined in `internal/streamingcoord/server/balancer/channel/manager.go` [internal/streamingcoord/server/balancer/channel/manager.go](), it recovers channel view states from the catalog and tracks global/local version pairs [internal/streamingcoord/server/balancer/channel/manager.go:73-84]().
* **Balancer**: Defined via `balancer.Balancer` [internal/streamingcoord/server/balancer/balancer.go:31-93]() and implemented by `balancerImpl` [internal/streamingcoord/server/balancer/balancer_impl.go:80-97](), it handles policy building, frozen nodes tracking, and resource group validation [internal/streamingcoord/server/balancer/balancer_impl.go:41-77]().

```mermaid
graph TD
    subgraph "StreamingCoord Balancer & Channel Manager"
        BI["balancerImpl\ninternal/streamingcoord/server/balancer/balancer_impl.go"]
        CM["ChannelManager\ninternal/streamingcoord/server/balancer/channel/manager.go"]
        POL["Policy\ninternal/streamingcoord/server/balancer/balancer_impl.go"]
    end

    subgraph "External/Meta"
        CAT["StreamingCatalog"]
        SNM["StreamingNodeManagerClient"]
    end

    BI --> CM
    BI --> POL
    CM --> CAT
    BI --> SNM
```
**Diagram: PChannel Assignment Architecture**
Sources:
* [internal/streamingcoord/server/balancer/balancer_impl.go:41-97]()
* [internal/streamingcoord/server/balancer/balancer.go:31-93]()
* [internal/streamingcoord/server/balancer/channel/manager.go:51-90]()

---

## DDL/DCL Broadcaster and Resource Locking

StreamingCoord acts as the coordinator for cluster-wide DDL and DCL operations, ensuring cross-PChannel atomic broadcast and proper sequencing.

### Atomic Broadcast and Exclusive Requirements
* **Message Types**: Defined in `messages.proto` [pkg/proto/messages.proto]() and `messages.pb.go` [pkg/proto/messagespb/messages.pb.go](), covering operations like `MessageType_CreateCollection`, `MessageType_DropCollection`, and `MessageType_AlterReplicateConfig`.
* **Exclusive Required**: Certain DDL/DCL messages require exclusive append operations where the timetick maintains strict ordering with message IDs and prevents concurrent conflicting appends on the same vchannel [pkg/streaming/util/message/message_type.go:155-162]().
* **Resource Keys**: Operations acquire exclusive cluster or resource keys via `StartBroadcastWithResourceKeys` to prevent race conditions during DDL application [internal/streamingcoord/server/service/assignment.go:105-117]().

```mermaid
graph TD
    subgraph "Broadcaster & DDL Flow"
        AS["assignmentServiceImpl\ninternal/streamingcoord/server/service/assignment.go"]
        BC["Broadcaster\ninternal/streamingcoord/server/broadcaster/broadcaster.go"]
        BT["BroadcastTask\npkg/proto/streaming.proto"]
    end

    AS -->|"StartBroadcastWithResourceKeys"| BC
    BC -->|"Manages"| BT
```
**Diagram: DDL/DCL Broadcast Architecture**
Sources:
* [internal/streamingcoord/server/service/assignment.go:73-133]()
* [pkg/proto/streaming.proto:98-104]()
* [pkg/streaming/util/message/message_type.go:155-162]()

---

## Tombstone Scheduler and Task States

Broadcast tasks undergo explicit lifecycle state transitions to guarantee idempotency and support replication.

### Task States (`BroadcastTaskState`)
Defined in `streaming.proto` [pkg/proto/streaming.proto:88-96]() and `streaming.pb.go` [pkg/proto/streamingpb/streaming.pb.go:135-145]():
* `BROADCAST_TASK_STATE_PENDING` (1): Task is initialized and pending broadcast.
* `BROADCAST_TASK_STATE_DONE` (2): Task has been broadcast and acknowledged, resource locks released.
* `BROADCAST_TASK_STATE_REPLICATED` (4): Task is replicated from a source cluster.
* `BROADCAST_TASK_STATE_TOMBSTONE` (5): Task is marked as completed/acked but retained in recovery storage temporarily for idempotency and deduplication.

Sources:
* [pkg/proto/streaming.proto:88-96]()
* [pkg/proto/streamingpb/streaming.pb.go:135-145]()

---

## Node Health Monitoring

StreamingCoord continuously monitors streaming nodes to manage availability and trigger rebalancing.

### Monitoring Mechanisms
* **StreamingNodeManagerClient**: Interacts with the node manager to fetch all streaming nodes and collect status updates [internal/streamingcoord/server/balancer/balancer_impl.go:143-161]().
* **Frozen Nodes**: Tracks nodes marked for drainage or failure via `freezeNodes` concurrent sets [internal/streamingcoord/server/balancer/balancer_impl.go:80-97]().

Sources:
* [internal/streamingcoord/server/balancer/balancer_impl.go:80-161]()

---

## Code Entity to System Name Mapping

This section bridges natural language abstractions to exact code entities in the Milvus codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_SC["StreamingCoord Service"]
        NL_BM["Balancer Implementation"]
        NL_CM["Channel Manager"]
        NL_BC["Broadcaster Service"]
        NL_BT["Broadcast Task State"]
    end

    subgraph "Code Entity Space"
        CE_SC["internal/streamingcoord/server/service/assignment.go"]
        CE_BM["internal/streamingcoord/server/balancer/balancer_impl.go"]
        CE_CM["internal/streamingcoord/server/balancer/channel/manager.go"]
        CE_BC["internal/streamingcoord/server/broadcaster/broadcast/"]
        CE_BT["pkg/proto/streamingpb/streaming.pb.go::BroadcastTaskState"]
    end

    NL_SC --> CE_SC
    NL_BM --> CE_BM
    NL_CM --> CE_CM
    NL_BC --> CE_BC
    NL_BT --> CE_BT
```
**Diagram: System to Code Entity Mapping**
Sources:
* [internal/streamingcoord/server/service/assignment.go]()
* [internal/streamingcoord/server/balancer/balancer_impl.go]()
* [internal/streamingcoord/server/balancer/channel/manager.go]()
* [pkg/proto/streamingpb/streaming.pb.go]()

---

