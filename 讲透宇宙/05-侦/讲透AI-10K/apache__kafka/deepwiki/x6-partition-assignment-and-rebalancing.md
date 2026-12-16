<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · extra page Partition Assignment and Rebalancing · fetched 2026-11-19 -->

# Partition Assignment and Rebalancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsGroupHeartbeatRequestManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsGroupHeartbeatRequestManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsMembershipManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsMembershipManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceData.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceData.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceListener.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceListener.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceListenerInvoker.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceListenerInvoker.java)
- [clients/src/main/resources/common/message/StreamsGroupHeartbeatResponse.json](clients/src/main/resources/common/message/StreamsGroupHeartbeatResponse.json)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/RequestManagersTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/RequestManagersTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/StreamsGroupHeartbeatRequestManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/StreamsGroupHeartbeatRequestManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/StreamsMembershipManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/StreamsMembershipManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceDataTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceDataTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceListenerInvokerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceListenerInvokerTest.java)
- [core/src/test/scala/unit/kafka/server/StreamsGroupHeartbeatRequestTest.scala](core/src/test/scala/unit/kafka/server/StreamsGroupHeartbeatRequestTest.scala)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/DefaultStreamsRebalanceListener.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/DefaultStreamsRebalanceListener.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/PartitionGrouper.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/PartitionGrouper.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamsPartitionAssignor.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamsPartitionAssignor.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/ClientState.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/ClientState.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/ClientTagAwareStandbyTaskAssignor.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/ClientTagAwareStandbyTaskAssignor.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/FallbackPriorTaskAssignor.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/FallbackPriorTaskAssignor.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/HighAvailabilityTaskAssignor.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/HighAvailabilityTaskAssignor.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/StandbyTaskAssignor.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/StandbyTaskAssignor.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/StandbyTaskAssignorFactory.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/StandbyTaskAssignorFactory.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/TaskMovement.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/assignment/TaskMovement.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/DefaultStreamsRebalanceListenerTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/DefaultStreamsRebalanceListenerTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/PartitionGrouperTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/PartitionGrouperTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/StreamsAssignmentScaleTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/StreamsAssignmentScaleTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/StreamsPartitionAssignorTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/StreamsPartitionAssignorTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/AssignorConfigurationTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/AssignorConfigurationTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/ClientStateTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/ClientStateTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/ClientTagAwareStandbyTaskAssignorTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/ClientTagAwareStandbyTaskAssignorTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/ConstrainedPrioritySetTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/ConstrainedPrioritySetTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/FallbackPriorTaskAssignorTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/FallbackPriorTaskAssignorTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/HighAvailabilityTaskAssignorTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/HighAvailabilityTaskAssignorTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/StandbyTaskAssignmentUtilsTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/StandbyTaskAssignmentUtilsTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/StandbyTaskAssignorFactoryTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/StandbyTaskAssignorFactoryTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/SubscriptionInfoTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/SubscriptionInfoTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/TaskAssignorConvergenceTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/TaskAssignorConvergenceTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/TaskMovementTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/TaskMovementTest.java)
- [streams/src/test/java/org/apache/kafka/test/MockApiFixedKeyProcessor.java](streams/src/test/java/org/apache/kafka/test/MockApiFixedKeyProcessor.java)
- [streams/src/testFixtures/java/org/apache/kafka/streams/processor/internals/assignment/AssignmentTestUtils.java](streams/src/testFixtures/java/org/apache/kafka/streams/processor/internals/assignment/AssignmentTestUtils.java)
- [streams/src/testFixtures/java/org/apache/kafka/streams/utils/TestUtils.java](streams/src/testFixtures/java/org/apache/kafka/streams/utils/TestUtils.java)
- [streams/src/testFixtures/java/org/apache/kafka/streams/utils/UniqueTopicSerdeScope.java](streams/src/testFixtures/java/org/apache/kafka/streams/utils/UniqueTopicSerdeScope.java)
- [streams/src/testFixtures/java/org/apache/kafka/test/MockApiProcessor.java](streams/src/testFixtures/java/org/apache/kafka/test/MockApiProcessor.java)
- [streams/src/testFixtures/java/org/apache/kafka/test/MockClientSupplier.java](streams/src/testFixtures/java/org/apache/kafka/test/MockClientSupplier.java)
- [streams/src/testFixtures/java/org/apache/kafka/test/StreamsTestUtils.java](streams/src/testFixtures/java/org/apache/kafka/test/StreamsTestUtils.java)

</details>



## Purpose and Scope
This page details the partition assignment and rebalancing mechanisms in Apache Kafka Streams. It covers both the classic consumer-group-based assignor framework (`StreamsPartitionAssignor` [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamsPartitionAssignor.java:105](), `HighAvailabilityTaskAssignor`), and the modern server-side coordinated streams rebalance protocol implemented via the async consumer client stack (`StreamsGroupHeartbeatRequestManager` [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsGroupHeartbeatRequestManager.java:57](), `StreamsMembershipManager` [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsMembershipManager.java:59](), and `StreamsRebalanceData` [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceData.java:38]()).

---

## 1. Classic Streams Partition Assignor (`StreamsPartitionAssignor`)

Kafka Streams uses a custom `ConsumerPartitionAssignor` implementation called `StreamsPartitionAssignor` [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamsPartitionAssignor.java:105]() to map stream tasks (active, standby, and warm-up) to stream threads across client instances.

### Core Responsibilities
* **Subscription Encoding**: Encodes topology metadata, assigned tasks, user endpoints, and client tags into the consumer subscription metadata via `SubscriptionInfo`.
* **Task Distribution**: Evaluates partition availability, changelog offsets, and state lag to distribute stateful and stateless tasks across available client states.
* **Assignor Delegation**: Delegates the actual task assignment algorithm to concrete implementations such as `HighAvailabilityTaskAssignor`, `LegacyStickyTaskAssignor` [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamsPartitionAssignor.java:59](), or `FallbackPriorTaskAssignor` [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamsPartitionAssignor.java:58]().

```mermaid
graph TD
    A["StreamsPartitionAssignor"] -->|Reads Subscription| B["SubscriptionInfo"]
    A -->|Invokes Task Assignor| C["HighAvailabilityTaskAssignor"]
    C -->|Computes Placement| D["ClientState"]
    D -->|Produces Assignment| E["AssignmentInfo"]
    
    subgraph "Code Entities"
    A
    B
    C
    D
    E
    end
```
*Sources: [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamsPartitionAssignor.java:105-144](), [streams/src/test/java/org/apache/kafka/streams/processor/internals/StreamsPartitionAssignorTest.java:65-72]()*

---

## 2. High-Availability Task Assignment (`HighAvailabilityTaskAssignor`)

The `HighAvailabilityTaskAssignor` aims to minimize state movement and maximize availability by preferring tasks on nodes that already hold local state (state directories), taking task lag and warmup replicas into account.

### Key Mechanisms
* **Active Task Placement**: Assigns active tasks to clients that previously owned them, provided their recovery lag is within `acceptableRecoveryLag`.
* **Standby Task Allocation**: Distributes standby tasks across different process IDs (`ProcessId`) to ensure fault tolerance against node failures.
* **Rack-Aware Assignment**: Optimizes cross-rack data transfer by aligning task assignment with rack topology metadata when configured.

```mermaid
graph TD
    HW["HighAvailabilityTaskAssignor"] -->|Check Lag| LG["ClientState taskLagTotals"]
    HW -->|Place Active Tasks| ACT["Assigned Active Tasks"]
    HW -->|Place Standby Tasks| STB["Assigned Standby Tasks"]
    HW -->|Rack Awareness| RACK["RackAwareTaskAssignor"]

    subgraph "Assignment Execution"
    HW
    LG
    ACT
    STB
    RACK
    end
```
*Sources: [streams/src/test/java/org/apache/kafka/streams/processor/internals/assignment/HighAvailabilityTaskAssignorTest.java:90-115]()*

---

## 3. The New Streams Rebalance Protocol

In modern Kafka releases, Kafka Streams leverages the group coordinator's native streams group protocol via `StreamsGroupHeartbeatRequest` and specialized client-side managers.

### 3.1 Streams Group Heartbeat Request Manager (`StreamsGroupHeartbeatRequestManager`)
The `StreamsGroupHeartbeatRequestManager` coordinates periodic heartbeats to the group coordinator, communicating the member's topology, active/standby tasks, and changelog offsets [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsGroupHeartbeatRequestManager.java:57]().

* **Request Building**: `HeartbeatState.buildRequestData()` constructs the `StreamsGroupHeartbeatRequestData` payload, including subtopologies, process IDs, and rebalance timeouts [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsGroupHeartbeatRequestManager.java:125-142]().
* **Error Handling**: Handles protocol-level errors such as `STREAMS_INVALID_TOPOLOGY`, `STREAMS_TOPOLOGY_FENCED`, and version mismatches.

### 3.2 Membership Manager (`StreamsMembershipManager`)
`StreamsMembershipManager` tracks the lifecycle and task assignments of a single member within a streams group [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsMembershipManager.java:59]().

* **Local Assignment Tracking**: Uses `LocalAssignment` to maintain active, standby, and warm-up task allocations along with a local epoch that bumps whenever assignments change [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsMembershipManager.java:79-126]().
* **Callback Invocations**: Triggers task revocation (`StreamsOnTasksRevokedCallbackNeededEvent`) and task assignment (`StreamsTasksAssignedEvent`) callbacks on the streams client [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsMembershipManager.java:21-28]().

### 3.3 Rebalance Data Structures (`StreamsRebalanceData`)
`StreamsRebalanceData` encapsulates all runtime topology and assignment artifacts required for the protocol [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceData.java:38]().

* `StreamsRebalanceData.TaskId`: Identifies a task by its subtopology ID and partition ID [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceData.java:43-51]().
* `StreamsRebalanceData.Assignment`: Represents immutable sets of active, standby, and warm-up tasks assigned by the group coordinator [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceData.java:172-189]().
* `StreamsRebalanceData.HostInfo`: Encapsulates user-defined RPC endpoints for Interactive Queries (IQ).

```mermaid
graph TD
    MM["StreamsMembershipManager"] -->|Updates State| HS["StreamsGroupHeartbeatRequestManager.HeartbeatState"]
    HS -->|Builds Request| REQ["StreamsGroupHeartbeatRequest"]
    REQ -->|Dispatched via NetworkClient| GC["Group Coordinator"]
    GC -->|Returns Response| RESP["StreamsGroupHeartbeatResponse"]
    RESP -->|Updates Assignment| MM
    MM -->|Triggers Callbacks| CB["StreamsTasksAssignedEvent"]

    subgraph "Client-Side Rebalance Protocol"
    MM
    HS
    REQ
    RESP
    CB
    end
```
*Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsGroupHeartbeatRequestManager.java:57-142](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsMembershipManager.java:59-126](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/StreamsRebalanceData.java:38-85]()*, [clients/src/main/resources/common/message/StreamsGroupHeartbeatResponse.json:1-89]()*

---

