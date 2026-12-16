<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · extra page Commit and Offset Management · fetched 2026-11-19 -->

# Commit and Offset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/src/main/java/org/apache/kafka/clients/GroupRebalanceConfig.java](clients/src/main/java/org/apache/kafka/clients/GroupRebalanceConfig.java)
- [clients/src/main/java/org/apache/kafka/clients/NetworkClientUtils.java](clients/src/main/java/org/apache/kafka/clients/NetworkClientUtils.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/Consumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/Consumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/MockConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/MockConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractCoordinator.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractCoordinator.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractHeartbeatRequestManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractHeartbeatRequestManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractMembershipManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractMembershipManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ClassicKafkaConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ClassicKafkaConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerCoordinator.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerCoordinator.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerHeartbeatRequestManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerHeartbeatRequestManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerMembershipManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerMembershipManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkClient.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkClient.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerUtils.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerUtils.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/RequestManagers.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/RequestManagers.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ShareHeartbeatRequestManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ShareHeartbeatRequestManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ShareMembershipManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ShareMembershipManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEvent.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEvent.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/BackgroundEvent.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/BackgroundEvent.java)
- [clients/src/main/java/org/apache/kafka/clients/producer/RecordMetadata.java](clients/src/main/java/org/apache/kafka/clients/producer/RecordMetadata.java)
- [clients/src/main/java/org/apache/kafka/common/requests/ConsumerGroupHeartbeatRequest.java](clients/src/main/java/org/apache/kafka/common/requests/ConsumerGroupHeartbeatRequest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/KafkaConsumerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/KafkaConsumerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/MockConsumerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/MockConsumerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/AbstractCoordinatorTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/AbstractCoordinatorTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/AbstractHeartbeatRequestManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/AbstractHeartbeatRequestManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/CommitRequestManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/CommitRequestManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/ConsumerCoordinatorTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/ConsumerCoordinatorTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/ConsumerHeartbeatRequestManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/ConsumerHeartbeatRequestManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/ConsumerMembershipManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/ConsumerMembershipManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/HeartbeatTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/HeartbeatTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/ShareHeartbeatRequestManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/ShareHeartbeatRequestManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/ShareMembershipManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/ShareMembershipManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessorTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessorTest.java)
- [clients/src/test/java/org/apache/kafka/clients/producer/RecordMetadataTest.java](clients/src/test/java/org/apache/kafka/clients/producer/RecordMetadataTest.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/ConnectAssignor.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/ConnectAssignor.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/ConnectProtocol.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/ConnectProtocol.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/EagerAssignor.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/EagerAssignor.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/ExtendedAssignment.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/ExtendedAssignment.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/IncrementalCooperativeAssignor.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/IncrementalCooperativeAssignor.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/IncrementalCooperativeConnectProtocol.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/IncrementalCooperativeConnectProtocol.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/WorkerCoordinator.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/WorkerCoordinator.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/integration/RebalanceSourceConnectorsIntegrationTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/integration/RebalanceSourceConnectorsIntegrationTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/runtime/distributed/ConnectProtocolCompatibilityTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/runtime/distributed/ConnectProtocolCompatibilityTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/runtime/distributed/IncrementalCooperativeAssignorTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/runtime/distributed/IncrementalCooperativeAssignorTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/runtime/distributed/WorkerCoordinatorIncrementalTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/runtime/distributed/WorkerCoordinatorIncrementalTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/runtime/distributed/WorkerCoordinatorTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/runtime/distributed/WorkerCoordinatorTest.java)

</details>



## Purpose and Scope

This document describes how the async consumer architecture manages offset commits, including coordinator discovery, commit request strategies, member epoch tracking, and the interaction between application-thread event emitters and the background `ConsumerNetworkThread`. This details `CommitRequestManager`, `CoordinatorRequestManager`, and related components governing synchronous, asynchronous, and automatic periodic offset commits.

For information about the broader consumer threading model, see [Async Consumer Architecture (5.2.1)]().

---

## Overview and Architecture

The offset commit subsystem within the modern consumer cleanly decouples the application thread (which triggers commits via public APIs) from the background network thread (which dispatches wire requests). 

The primary component orchestrating these operations is `CommitRequestManager`, which works in tandem with `CoordinatorRequestManager` and `SubscriptionState` [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:76-1595]().

### Code-to-System Architecture

```mermaid
graph TB
    subgraph "Application Thread"
        AC["AsyncKafkaConsumer<br/><i>[AsyncKafkaConsumer.java]</i>"]
    end
    
    subgraph "Event & Queue Space"
        AEH["ApplicationEventHandler<br/><i>[ApplicationEventHandler.java]</i>"]
        AEP["ApplicationEventProcessor<br/><i>[ApplicationEventProcessor.java]</i>"]
    end
    
    subgraph "Network Thread Request Managers"
        CRM["CommitRequestManager<br/><i>[CommitRequestManager.java]</i>"]
        CRMReqs["PendingRequests<br/><i>[CommitRequestManager.java]</i>"]
        CoReqM["CoordinatorRequestManager<br/><i>[CoordinatorRequestManager.java]</i>"]
    end
    
    AC -->|"Enqueue Sync/Async Commit"| AEH
    AEH -->|"Process ApplicationEvent"| AEP
    AEP -->|"Delegates to"| CRM
    CRM -->|"Buffers Requests"| CRMReqs
    CRM -->|"Discovers Coordinator"| CoReqM
    
    style AC fill:none
    style CRM fill:none
    style CoReqM fill:none
```

**Sources:**
- `AsyncKafkaConsumer` definition: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:32-33]()
- `CommitRequestManager` definition: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:76-95]()
- `ApplicationEventProcessor` definition: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java:59-60]()

---

## Coordinator Discovery

Before any offset commit or fetch request can be dispatched to the cluster, the consumer must discover its group coordinator. This is managed by `CoordinatorRequestManager`, which issues `FindCoordinatorRequest` structures. `CommitRequestManager` holds a mandatory reference to `CoordinatorRequestManager` to verify and route offset operations [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:83-83]().

### Coordinator Discovery State Machine

```mermaid
stateDiagram-v2
    [*] --> Unknown: "ConsumerInit"
    Unknown --> Discovering: "poll() triggers FindCoordinator"
    Discovering --> Known: "FindCoordinatorResponse success"
    Discovering --> Backoff: "Retriable network/broker error"
    Backoff --> Discovering: "Backoff timer expires"
    Known --> Unknown: "markCoordinatorUnknown()"
    Known --> [*]: "ConsumerClose"
```

| State | Code Representation / Behavior | Next Action |
|-------|-------------------------------|-------------|
| **Unknown** | No valid coordinator node assigned | Queue `FindCoordinatorRequest` via `CoordinatorRequestManager` |
| **Discovering** | `FindCoordinator` in flight | Await network response |
| **Known** | Target `Node` address established | Allow `OffsetCommitRequest` dispatch |
| **Backoff** | Exponential backoff active | Wait for `retryBackoffMs` duration |

**Sources:**
- `CoordinatorRequestManager` reference in `CommitRequestManager`: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:83-83]()
- Constructor validation: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:150-154]()

---

## Offset Commit Strategies

`CommitRequestManager` supports three primary commit paradigms, varying in blocking behavior, callback execution, and retry limits.

### Commit Strategy Matrix

| Strategy | Retry Policy | Application Blocking | Trigger Mechanism |
|----------|-------------|---------------------|-------------------|
| **Sync Commit** | Retries until timeout / non-retriable error | Yes (blocks application thread) | `commitSync()` API call |
| **Async Commit** | No retries; fails immediately on error | No | `commitAsync()` API call |
| **Auto Commit** | Internal retries managed by network loop | No | Periodic timer based on interval |

### Synchronous Commits
Synchronous commits block the calling thread until a `CompletableFuture` is resolved by the background thread. Retries continue internally according to backoff configurations until the overall API timeout (`defaultApiTimeoutMs`) is exhausted.

### Asynchronous Commits
Asynchronous commits return immediately without blocking. If a failure occurs, the exception is routed to the provided `OffsetCommitCallback` without retrying.

### Automatic Periodic Commits
When `enable.auto.commit` is enabled, `CommitRequestManager` evaluates an internal `AutoCommitState` timer during network thread poll iterations. If the interval has elapsed, it fires a commit request for currently assigned partition positions.

**Sources:**
- `CommitRequestManager` class declaration: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:76-76]()
- Configuration properties: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:155-159]()

---

## Commit Request Flow and Lifecycle

When an application thread calls a commit method, the event is serialized into an application event, pushed to the event queue, and processed by the background thread's `ApplicationEventProcessor`.

### Request Lifecycle Code Flow

```mermaid
graph TB
    subgraph "ApplicationSpace"
        AppCall["AsyncKafkaConsumer.commitSync()"]
    end
    
    subgraph "EventSpace"
        EventObj["SyncCommitEvent<br/><i>[SyncCommitEvent.java]</i>"]
        Processor["ApplicationEventProcessor<br/><i>[ApplicationEventProcessor.java]</i>"]
    end
    
    subgraph "CodeEntitySpace"
        CRM["CommitRequestManager<br/><i>[CommitRequestManager.java]</i>"]
        Pending["PendingRequests<br/><i>[CommitRequestManager.java]</i>"]
        NetDel["NetworkClientDelegate<br/><i>[NetworkClientDelegate.java]</i>"]
    end
    
    AppCall -->|"Enqueues"| EventObj
    EventObj -->|"Polled by Network Thread"| Processor
    Processor -->|"Invokes process()"| CRM
    CRM -->|"Queues into"| Pending
    Pending -->|"Drained into UnsentRequest"| NetDel
    NetDel -->|"OffsetCommitRequest"| Broker["Broker Coordinator"]
    
    style AppCall fill:none
    style CRM fill:none
    style Pending fill:none
    style NetDel fill:none
```

### Request Processing Steps
1. **Application Thread Submission**: `AsyncKafkaConsumer` constructs an event instance and submits it via `ApplicationEventHandler`.
2. **Event Routing**: `ApplicationEventProcessor` intercepts the event in the background thread [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java:94-100]().
3. **Internal Queuing**: `CommitRequestManager` records the request in its internal `PendingRequests` structure [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:93-94]().
4. **Network Dispatch**: During `CommitRequestManager.poll()`, pending entries are converted into `NetworkClientDelegate.UnsentRequest` wrappers containing `OffsetCommitRequest` payloads.

**Sources:**
- `ApplicationEventProcessor` routing switches: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java:90-100]()
- `CommitRequestManager` pending queue field: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:93-94]()

---

## Member Epoch Management

Under KIP-848 group coordination, consumer group requests include the latest member epoch and member ID to prevent stale or zombie member operations.

### Member Epoch Synchronization Sequence

```mermaid
sequenceDiagram
    participant MM as MembershipManager
    participant CRM as CommitRequestManager
    participant Coord as GroupCoordinator
    
    Note over MM: Epoch updated via ConsumerGroupHeartbeat
    MM->>CRM: onMemberEpochUpdated(Optional<Integer> epoch, String memberId)
    Note over CRM: Updates internal MemberInfo
    CRM->>Coord: OffsetCommitRequest(memberEpoch, memberId)
    Coord-->>CRM: OffsetCommitResponse (Success / StaleEpoch)
```

The `CommitRequestManager` implements `MemberStateListener` to receive immediate notifications whenever the member epoch changes [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:76-76]().

**Sources:**
- `CommitRequestManager` implements `MemberStateListener`: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:76-76]()
- Epoch update callback method implementation: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:608-613]()

---

## Error Handling and Retry Logic

Responses from the coordinator for `OffsetCommitRequest` and `OffsetFetchRequest` are inspected for retriable exceptions and protocol errors.

- **Retriable Errors**: Errors such as `COORDINATOR_LOAD_IN_PROGRESS`, `NOT_COORDINATOR`, or network timeouts trigger automatic backoff and re-queueing for sync and auto-commits [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:914-930]().
- **Stale Member Epochs**: If a `STALE_MEMBER_EPOCH` error code is returned, `CommitRequestManager` updates its request metadata with the latest member epoch received from the membership manager before retrying [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:914-925]().

**Sources:**
- Error handling in request state classes: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:893-945]()

---

## Integration with Consumer Lifecycle

### Closing Sequence
When the consumer shuts down, `CommitRequestManager` receives a close signal (`signalClose()`), ensuring that any pending synchronous commits or final auto-commits are flushed before network connections tear down [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:212-214]().

### Pre-Rebalance Sync Commits
Before partition revocation or rebalance state transitions, the consumer can execute synchronous commits via `maybeAutoCommitSyncBeforeRebalance()` to secure current consumption progress before ownership changes [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:330-371]().

**Sources:**
- `signalClose` implementation: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:212-214]()
- Pre-rebalance commit logic: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:330-371]()

---

