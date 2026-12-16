<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · extra page Async Consumer Architecture · fetched 2026-11-19 -->

# Async Consumer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/src/main/java/org/apache/kafka/clients/consumer/Consumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/Consumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/MockConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/MockConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ClassicKafkaConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ClassicKafkaConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkThread.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkThread.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/NetworkClientDelegate.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/NetworkClientDelegate.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/RequestManagers.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/RequestManagers.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEvent.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEvent.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventHandler.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventHandler.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/BackgroundEvent.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/BackgroundEvent.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/BackgroundEventHandler.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/BackgroundEventHandler.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/EventProcessor.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/EventProcessor.java)
- [clients/src/main/java/org/apache/kafka/clients/producer/RecordMetadata.java](clients/src/main/java/org/apache/kafka/clients/producer/RecordMetadata.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/KafkaConsumerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/KafkaConsumerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/MockConsumerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/MockConsumerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/ApplicationEventHandlerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/ApplicationEventHandlerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/CommitRequestManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/CommitRequestManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkThreadTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkThreadTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/NetworkClientDelegateTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/NetworkClientDelegateTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessorTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessorTest.java)
- [clients/src/test/java/org/apache/kafka/clients/producer/RecordMetadataTest.java](clients/src/test/java/org/apache/kafka/clients/producer/RecordMetadataTest.java)

</details>



## Purpose and Scope

This document describes the internal architecture of the `AsyncKafkaConsumer`, the event-driven consumer implementation introduced in KIP-848. The `AsyncKafkaConsumer` separates application logic from network I/O using dedicated threads that communicate via event queues. This design prevents the application thread from blocking on network operations while maintaining thread-safety.

The `AsyncKafkaConsumer` is a `ConsumerDelegate` implementation that supports the `GroupProtocol.CONSUMER`, `STREAMS`, and `SHARE` protocols [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:160-173]().

---

## Thread Separation Model

The `AsyncKafkaConsumer` uses a two-thread architecture to decouple application logic from network I/O operations.

### Thread Architecture Diagram

```mermaid
graph TB
    subgraph ApplicationThread["Application Thread"]
        UserCode["User Application Code"]
        AsyncConsumer["AsyncKafkaConsumer"]
        AppEventHandler["ApplicationEventHandler"]
        BgEventProcessor["BackgroundEventProcessor"]
        FetchCollector["FetchCollector"]
    end
    
    subgraph NetworkThread["ConsumerNetworkThread"]
        EventLoop["runOnce()"]
        AppEventProcessor["ApplicationEventProcessor"]
        RequestManagers["RequestManagers"]
        NetworkClient["NetworkClientDelegate"]
        BgEventHandler["BackgroundEventHandler"]
    end
    
    subgraph SharedState["Shared Thread-Safe State"]
        AppEventQueue["LinkedBlockingQueue"]
        BgEventQueue["LinkedBlockingQueue"]
        FetchBuffer["FetchBuffer"]
    end
    
    UserCode -->|API Calls| AsyncConsumer
    AsyncConsumer -->|Creates Events| AppEventHandler
    AppEventHandler -->|Enqueue| AppEventQueue
    
    AppEventQueue -->|Dequeue| AppEventProcessor
    AppEventProcessor -->|Process| RequestManagers
    RequestManagers -->|Generate| NetworkClient
    
    NetworkClient -->|Fetched Data| FetchBuffer
    RequestManagers -->|Errors/Callbacks| BgEventHandler
    BgEventHandler -->|Enqueue| BgEventQueue
    
    BgEventQueue -->|Dequeue| BgEventProcessor
    BgEventProcessor -->|Handle| AsyncConsumer
    
    FetchBuffer -->|Collect| FetchCollector
    FetchCollector -->|Return Records| UserCode
    
    EventLoop -->|Drives| AppEventProcessor
    EventLoop -->|Drives| RequestManagers
    EventLoop -->|Drives| NetworkClient
```

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:287-341](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkThread.java:84-110]()

### Thread Responsibilities

| Thread | Responsibilities | Key Components |
|--------|-----------------|----------------|
| **Application Thread** | • Expose consumer API to user<br/>• Generate `ApplicationEvent`s<br/>• Process `BackgroundEvent`s<br/>• Collect fetched records<br/>• Invoke user callbacks | `AsyncKafkaConsumer`<br/>`ApplicationEventHandler`<br/>`BackgroundEventProcessor`<br/>`FetchCollector` |
| **Network Thread** | • Process `ApplicationEvent`s<br/>• Generate network requests<br/>• Send/receive from brokers<br/>• Update shared state<br/>• Generate `BackgroundEvent`s | `ConsumerNetworkThread`<br/>`ApplicationEventProcessor`<br/>`RequestManagers`<br/>`NetworkClientDelegate` |

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:173-187](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkThread.java:112-140]()

---

## Event-Driven Communication

The two threads communicate exclusively through event queues, ensuring thread-safety without requiring locks on the main data structures.

### Event Types and Flow

```mermaid
graph LR
    subgraph ApplicationEvents["ApplicationEvent Types"]
        direction TB
        AsyncPollEvent["AsyncPollEvent"]
        CommitSync["SyncCommitEvent"]
        CommitAsync["AsyncCommitEvent"]
        Subscribe["TopicSubscriptionChangeEvent"]
        Assign["AssignmentChangeEvent"]
        FetchOffsets["FetchCommittedOffsetsEvent"]
        ListOffsets["ListOffsetsEvent"]
        SeekEvent["SeekUnvalidatedEvent"]
        Unsubscribe["UnsubscribeEvent"]
    end
    
    subgraph BackgroundEvents["BackgroundEvent Types"]
        direction TB
        ErrorEvent["ErrorEvent"]
        RebalanceCallback["ConsumerRebalanceListenerCallbackNeededEvent"]
        StreamsCallback["StreamsOnTasksAssignedCallbackNeededEvent"]
    end
    
    ApplicationEvents -->|ApplicationEventQueue| BackgroundEvents
    BackgroundEvents -->|BackgroundEventQueue| ApplicationEvents
```

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java:85-228](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:188-217]()

### Event Processing Pattern

Each event follows a completable future pattern using `CompletableApplicationEvent` [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/CompletableApplicationEvent.java:1-50]():

```mermaid
sequenceDiagram
    participant App as "Application Thread"
    participant Queue as "ApplicationEventQueue"
    participant Net as "ConsumerNetworkThread"
    participant Future as "CompletableFuture"
    
    App->>App: "Create CompletableApplicationEvent"
    App->>Queue: "ApplicationEventHandler.add()"
    App->>Future: "Wait via addAndGet()"
    
    Net->>Queue: "Dequeue event"
    Net->>Net: "ApplicationEventProcessor.process()"
    Net->>Future: "Complete or completeExceptionally"
    
    Future-->>App: "Result or Exception"
```

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java:81-228](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventHandler.java:1-150]()

---

## Core Components

### AsyncKafkaConsumer

The main consumer class that implements the `ConsumerDelegate` interface [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:160-173]().

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `applicationEventHandler` | `ApplicationEventHandler` | Sends events to network thread [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:291]() |
| `backgroundEventQueue` | `BlockingQueue<BackgroundEvent>` | Receives events from network thread [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:293]() |
| `backgroundEventProcessor` | `BackgroundEventProcessor` | Processes background events on app thread [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:294]() |
| `fetchBuffer` | `FetchBuffer` | Thread-safe buffer for fetch results [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:301]() |
| `fetchCollector` | `FetchCollector` | Collects and deserializes records [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:302]() |
| `subscriptions` | `SubscriptionState` | Tracks subscription and assignment state [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:305]() |
| `wakeupTrigger` | `WakeupTrigger` | Interrupts blocking operations [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:330]() |
| `currentThread` | `AtomicLong` | Enforces single-threaded access [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:338]() |

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:287-341]()

### ApplicationEventHandler

Manages the queue of application events sent to the network thread. The handler enqueues events and optionally waits for their completion.

**Key Methods:**
- `add(ApplicationEvent)`: Non-blocking enqueue, returns immediately [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventHandler.java:100-102]().
- `addAndGet(CompletableApplicationEvent<T>, Timer)`: Blocking enqueue, waits until the event's future completes or timeout expires [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventHandler.java:114-123]().

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventHandler.java:1-150]()

### BackgroundEventProcessor

An inner class of `AsyncKafkaConsumer` that processes background events on the application thread during `poll()` or other API calls [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:188-217]().

**Event Processing Logic:**
It routes events such as `ErrorEvent` to throw exceptions on the application thread [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:219-221]() and handles rebalance callbacks by invoking the `ConsumerRebalanceListener` [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:223-234]().

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:188-284]()

### FetchBuffer and FetchCollector

The `FetchBuffer` is a thread-safe buffer that holds fetched records. The `FetchCollector` drains these records on the application thread during `poll()` [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:863-936]().

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:493-500]()

---

## ConsumerNetworkThread

The background thread that runs the event loop, processing application events and managing network I/O.

### Event Loop Structure

```mermaid
graph TD
    Start["run()"] --> Init["ConsumerNetworkThread.initializeResources()"]
    Init --> Loop{running?}
    
    Loop -->|Yes| RunOnce["ConsumerNetworkThread.runOnce()"]
    RunOnce --> ProcessApp["ApplicationEventProcessor.process()"]
    ProcessApp --> PollManagers["RequestManagers.poll()"]
    PollManagers --> AddRequests["NetworkClientDelegate.addAll()"]
    AddRequests --> NetworkPoll["NetworkClientDelegate.poll()"]
    NetworkPoll --> ReapEvents["CompletableEventReaper.reapExpiredEvents()"]
    ReapEvents --> Loop
    
    Loop -->|No| Cleanup["cleanup()"]
    Cleanup --> End["Thread exits"]
```

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkThread.java:64-290]()

---

## Request Managers

The network thread uses specialized `RequestManager` instances to handle different types of operations. All request managers are contained in the `RequestManagers` class [clients/src/main/java/org/apache/kafka/clients/consumer/internals/RequestManagers.java:49-64]().

### Request Manager Architecture

```mermaid
graph TB
    RequestManagers["RequestManagers<br/>entries()"]
    
    RequestManagers -->|Optional| CoordinatorRM["CoordinatorRequestManager"]
    RequestManagers -->|Optional| CommitRM["CommitRequestManager"]
    RequestManagers -->|Optional| HeartbeatRM["ConsumerHeartbeatRequestManager"]
    RequestManagers -->|Required| OffsetsRM["OffsetsRequestManager"]
    RequestManagers -->|Required| FetchRM["FetchRequestManager"]
    RequestManagers -->|Required| TopicMetadataRM["TopicMetadataRequestManager"]
    RequestManagers -->|Optional| MembershipMgr["ConsumerMembershipManager"]
    RequestManagers -->|Optional| ShareRM["ShareConsumeRequestManager"]
    
    CommitRM -->|coordinatorRequestManager| CoordinatorRM
    HeartbeatRM -->|coordinatorRequestManager| CoordinatorRM
    HeartbeatRM -->|membershipManager| MembershipMgr
```

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/RequestManagers.java:49-149](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkThread.java:210-238]()

### CommitRequestManager

Handles offset commit and fetch operations. It supports auto-commit logic and tracks member epochs for requests [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:76-107]().

**Key Responsibilities:**
- `maybeAutoCommitAsync()`: Triggers auto-commit if the interval has expired [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:276-307]().
- `fetchOffsets()`: Enqueues an `OffsetFetchRequest` [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:365-385]().
- `onMemberEpochUpdated()`: Updates the member ID and epoch used in requests [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:248-253]().

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:1-175]()

---

## NetworkClientDelegate

The `NetworkClientDelegate` wraps the `KafkaClient` to manage network requests on the network thread [clients/src/main/java/org/apache/kafka/clients/consumer/internals/NetworkClientDelegate.java:64-90]().

**Key Responsibilities:**
- `addAll(PollResult)`: Queues `UnsentRequest` objects from request managers [clients/src/main/java/org/apache/kafka/clients/consumer/internals/NetworkClientDelegate.java:114-123]().
- `poll(long, long)`: Sends ready requests and processes responses via the underlying `NetworkClient` [clients/src/main/java/org/apache/kafka/clients/consumer/internals/NetworkClientDelegate.java:146-216]().

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/NetworkClientDelegate.java:64-420]()

---

## ApplicationEventProcessor

The `ApplicationEventProcessor` runs on the network thread and routes incoming `ApplicationEvent` instances to the appropriate request manager [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java:63-80]().

### Poll Event Processing

The `AsyncPollEvent` is triggered by every `poll()` call and coordinates background tasks:

```mermaid
sequenceDiagram
    participant Consumer as "AsyncKafkaConsumer"
    participant Processor as "ApplicationEventProcessor"
    participant Commit as "CommitRequestManager"
    participant Membership as "ConsumerMembershipManager"
    participant Offsets as "OffsetsRequestManager"
    participant Fetch as "FetchRequestManager"
    
    Consumer->>Processor: "AsyncPollEvent"
    Processor->>Commit: "updateTimerAndMaybeCommit()"
    Processor->>Membership: "onConsumerPoll()"
    Processor->>Offsets: "updateFetchPositions()"
    Processor->>Fetch: "createFetchRequests()"
```

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java:291-304](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:863-936]()

---

## Synchronization and Thread Safety

### Single-Threaded Access Enforcement

The `AsyncKafkaConsumer` enforces single-threaded access using an `AtomicLong` to track the current thread ID and a `refCount` for re-entrancy [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:338-341]().

- `acquire()`: Checks if the calling thread is the owner or if the consumer is unowned [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:1405-1428]().
- `release()`: Decrements the reference count and clears the owner thread if it reaches zero [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:1430-1442]().

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:1405-1442]()

### Event Expiration

The `CompletableEventReaper` is used to remove and fail expired events that have exceeded their deadline [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/AsyncKafkaConsumer.java:317](). This is called in the network thread's `runOnce()` cycle [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkThread.java:196-201]().

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkThread.java:196-201]()

---

## Summary

The `AsyncKafkaConsumer` architecture achieves non-blocking operation through:
1. **Thread Separation**: Application and network threads operate independently [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:173-187]().
2. **Event-Driven Communication**: All cross-thread communication via `LinkedBlockingQueue` [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:291-293]().
3. **Request Managers**: Specialized managers handle different operation types (Commit, Fetch, Heartbeat, Share) [clients/src/main/java/org/apache/kafka/clients/consumer/internals/RequestManagers.java:49-64]().
4. **State Management**: Membership and fetch state are updated on the network thread and propagated back via background events [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:188-217]().

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:173-217](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/RequestManagers.java:49-64]()

---

