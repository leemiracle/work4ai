<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · page 5 Client Libraries · fetched 2026-11-19 -->

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/src/main/java/org/apache/kafka/clients/consumer/Consumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/Consumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/MockConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/MockConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ClassicKafkaConsumer.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/ClassicKafkaConsumer.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/RequestManagers.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/RequestManagers.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEvent.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEvent.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessor.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/BackgroundEvent.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/events/BackgroundEvent.java)
- [clients/src/main/java/org/apache/kafka/clients/producer/RecordMetadata.java](clients/src/main/java/org/apache/kafka/clients/producer/RecordMetadata.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/KafkaConsumerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/KafkaConsumerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/MockConsumerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/MockConsumerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/CommitRequestManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/CommitRequestManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/CoordinatorRequestManagerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessorTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/events/ApplicationEventProcessorTest.java)
- [clients/src/test/java/org/apache/kafka/clients/producer/RecordMetadataTest.java](clients/src/test/java/org/apache/kafka/clients/producer/RecordMetadataTest.java)

</details>



## Purpose and Scope

This section documents Kafka's client libraries, which provide APIs for applications to interact with a Kafka cluster. The client libraries enable producers to write data to topics, consumers to read data from topics, and administrators to manage cluster resources.

This page provides an overview of all client types and common patterns. For detailed information about specific clients, see:
- **Producer API**: [Producer API](#5.1) — Architecture, batching, and the `Sender` thread.
- **Consumer API**: [Consumer API](#5.2) — Overview of subscription and polling.
    - **Async Consumer**: [Async Consumer Architecture](#5.2.1) — Modern threading model and event queues.
- **Admin API**: [Admin API](#5.3) — Programmatic cluster management.
- **Share Consumer API**: [Share Consumer API](#5.4) — Shared consumption and record-level locking.

---

## Client Library Architecture

Kafka provides four primary client types, each designed for specific use cases. While `KafkaProducer` [clients/src/main/java/org/apache/kafka/clients/producer/KafkaProducer.java:18-38]() and `KafkaAdminClient` [clients/src/main/java/org/apache/kafka/clients/admin/KafkaAdminClient.java:18-68]() are standard, the consumer space has evolved to include both a classic implementation and a modern async model.

### Code-to-System Mapping: Client Hierarchy
The following diagram maps the high-level client roles to their primary implementing classes in the codebase.

```mermaid
graph TB
    subgraph "Client Library Types (Code Entities)"
        Producer["KafkaProducer<br/>(org.apache.kafka.clients.producer)"]
        Admin["KafkaAdminClient<br/>(org.apache.kafka.clients.admin)"]
        
        subgraph "Consumer Implementations"
            ClassicConsumer["ClassicKafkaConsumer<br/>(org.apache.kafka.clients.consumer.internals)"]
            AsyncConsumer["AsyncKafkaConsumer<br/>(org.apache.kafka.clients.consumer.internals)"]
            ShareConsumer["KafkaShareConsumer<br/>(org.apache.kafka.clients.consumer)"]
        end
    end
    
    subgraph "Shared Internal Infrastructure"
        NetworkClient["NetworkClient<br/>(org.apache.kafka.clients)"]
        Metadata["ConsumerMetadata / ProducerMetadata<br/>(org.apache.kafka.clients)"]
        Metrics["Metrics / Sensor<br/>(org.apache.kafka.common.metrics)"]
    end
    
    Producer --> NetworkClient
    ClassicConsumer --> NetworkClient
    AsyncConsumer --> NetworkClient
    ShareConsumer --> NetworkClient
    Admin --> NetworkClient
    
    Producer --> Metadata
    AsyncConsumer --> Metadata
    Admin --> Metadata
```

**Sources:**
- [clients/src/main/java/org/apache/kafka/clients/admin/Admin.java:53-127]()
- [clients/src/main/java/org/apache/kafka/clients/producer/KafkaProducer.java:18-38]()
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:17-32]()
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/ClassicKafkaConsumer.java:17-28]()
- [clients/src/main/java/org/apache/kafka/clients/admin/KafkaAdminClient.java:18-30]()

---

## Client Types Comparison

| Client Type | Primary Use Case | Thread Safety | Implementing Class |
|-------------|------------------|---------------|---------------------|
| `Producer` | Write records to topics | **Thread-safe** | `KafkaProducer` |
| `Consumer` (Classic) | Read records (Legacy) | **NOT thread-safe** | `ClassicKafkaConsumer` |
| `Consumer` (Async) | Read records (Modern) | **Thread-safe** | `AsyncKafkaConsumer` |
| `Share Consumer` | Cooperative sharing | **Thread-safe** | `KafkaShareConsumer` |
| `Admin` | Cluster management | **Thread-safe** | `KafkaAdminClient` |

**Sources:**
- [clients/src/main/java/org/apache/kafka/clients/producer/KafkaProducer.java:112-113]()
- [clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java:63-63]()
- [clients/src/main/java/org/apache/kafka/clients/admin/Admin.java:55-55]()
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:25-32]()

---

## Common Client Patterns

### Configuration Management
All clients are instantiated via a `Properties` object or `Map<String, Object>` [clients/src/main/java/org/apache/kafka/clients/admin/Admin.java:135-147](). These configurations define behavior for networking, security, and performance via classes like `AdminClientConfig`, `ProducerConfig`, and `ConsumerConfig`.

### Network I/O and Request Routing
Clients use a common `NetworkClient` to manage TCP connections. Requests are routed based on the metadata cached in the client:
- **Produce/Fetch**: Routed to the partition leader using `ProducerMetadata` or `ConsumerMetadata`.
- **Admin Mutations**: Often routed to the cluster Controller, managed internally by `AdminMetadataManager` [clients/src/main/java/org/apache/kafka/clients/admin/internals/AdminMetadataManager.java:45-45]().
- **Least Loaded Node**: Used for metadata queries or general requests to distribute load via `LeastLoadedNode` [clients/src/main/java/org/apache/kafka/clients/admin/KafkaAdminClient.java:28-30]().

### API Version Negotiation
On initial connection, clients send an `ApiVersionsRequest` to the broker. The broker responds with its supported version ranges for every API key, allowing the client to select the highest mutually supported version [clients/src/main/java/org/apache/kafka/clients/admin/KafkaAdminClient.java:20-22]().

---

## Thread Safety Considerations

### Thread-Safe Design
The `KafkaProducer` is explicitly designed to be shared across threads [clients/src/main/java/org/apache/kafka/clients/producer/KafkaProducer.java:112-113](). It uses a `RecordAccumulator` to batch records from multiple application threads before the `Sender` background thread transmits them [clients/src/main/java/org/apache/kafka/clients/producer/KafkaProducer.java:37-38]().

Similarly, the `AsyncKafkaConsumer` uses an event-driven architecture where application calls are converted into `ApplicationEvent` objects and processed by a background thread, making the user-facing API thread-safe [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:39-40]().

### The Thread-Safety Exception: Classic Consumer
The classic `KafkaConsumer` (and its implementation `ClassicKafkaConsumer`) is **NOT thread-safe**. Multi-threaded access will trigger a `ConcurrentModificationException` [clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java:63-63](). The only exception is the `wakeup()` method, which is intended to break a thread out of a blocking `poll()`.

---

## Client Lifecycle: Initialization and Shutdown

### Code Flow: Client Startup to Request
This diagram bridges the natural language "Start a client" to the code entities involved in the first request.

```mermaid
sequenceDiagram
    participant App as "ApplicationThread"
    participant Client as "KafkaProducer/KafkaAdminClient"
    participant Meta as "ProducerMetadata/AdminMetadataManager"
    participant Net as "NetworkClient"
    participant Broker as "KafkaBroker"

    App->>Client: "new KafkaProducer(Properties)"
    Client->>Meta: "bootstrap()"
    Client->>Net: "initiate connection"
    Net->>Broker: "ApiVersionsRequest"
    Broker-->>Net: "ApiVersionsResponse"
    Net->>Broker: "MetadataRequest"
    Broker-->>Meta: "Cluster Topology (Nodes, Partitions)"
    App->>Client: "send() / describeTopics()"
```

**Sources:**
- [clients/src/main/java/org/apache/kafka/clients/admin/Admin.java:135-147]()
- [clients/src/main/java/org/apache/kafka/clients/producer/KafkaProducer.java:118-130]()
- [clients/src/main/java/org/apache/kafka/clients/admin/KafkaAdminClient.java:18-40]()

### Graceful Shutdown
Properly closing clients is essential to flush buffers and leave consumer groups gracefully [clients/src/main/java/org/apache/kafka/clients/admin/Admin.java:150-160]().
- **Producer**: Flushes the `RecordAccumulator` and waits for the `Sender` thread to finish in-flight requests [clients/src/main/java/org/apache/kafka/clients/producer/KafkaProducer.java:129-130]().
- **Consumer**: Commits final offsets and sends a `LeaveGroupRequest` to the coordinator [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:60-60]().

---

## Detailed API Documentation (Child Pages)

For deep dives into the implementation of these clients, refer to the following sub-pages:

*   **[Producer API](#5.1)**: Details on the `RecordAccumulator`, idempotence, and transaction management via `TransactionManager` [clients/src/main/java/org/apache/kafka/clients/producer/internals/TransactionManager.java:99-131]().
*   **[Consumer API](#5.2)**: Subscription logic and the `poll()` loop [clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java:82-89]().
    *   **[Async Consumer Architecture](#5.2.1)**: Internal event loop and `ApplicationEventHandler` implementation [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:40-41]().
    *   **[Commit and Offset Management](#5.2.2)**: How `CommitRequestManager` handles auto-commits and manual offsets [clients/src/main/java/org/apache/kafka/clients/consumer/internals/CommitRequestManager.java:76-94]().
*   **[Admin API](#5.3)**: Implementation of `KafkaAdminClient` and its various `Handler` classes (e.g., `DescribeConsumerGroupsHandler`) for cluster tasks [clients/src/main/java/org/apache/kafka/clients/admin/KafkaAdminClient.java:55-60]().
*   **[Share Consumer API](#5.4)**: How `KafkaShareConsumer` implements shared consumption patterns.

**Sources:**
- [clients/src/main/java/org/apache/kafka/clients/admin/Admin.java:53-127]()
- [clients/src/main/java/org/apache/kafka/clients/producer/KafkaProducer.java:103-140]()
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AsyncKafkaConsumer.java:17-82]()
- [clients/src/main/java/org/apache/kafka/clients/admin/KafkaAdminClient.java:47-68]()
- [clients/src/main/java/org/apache/kafka/clients/producer/internals/TransactionManager.java:99-131]()

---

