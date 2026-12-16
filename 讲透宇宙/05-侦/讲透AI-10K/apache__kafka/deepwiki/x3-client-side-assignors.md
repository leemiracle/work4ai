<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · extra page Client-Side Assignors · fetched 2026-11-19 -->

# Client-Side Assignors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/src/main/java/org/apache/kafka/clients/consumer/CooperativeStickyAssignor.java](clients/src/main/java/org/apache/kafka/clients/consumer/CooperativeStickyAssignor.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/RangeAssignor.java](clients/src/main/java/org/apache/kafka/clients/consumer/RangeAssignor.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/StickyAssignor.java](clients/src/main/java/org/apache/kafka/clients/consumer/StickyAssignor.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractPartitionAssignor.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractPartitionAssignor.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractStickyAssignor.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractStickyAssignor.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsAggregator.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsAggregator.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManager.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManager.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsRegistry.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsRegistry.java)
- [clients/src/main/java/org/apache/kafka/clients/consumer/internals/Utils.java](clients/src/main/java/org/apache/kafka/clients/consumer/internals/Utils.java)
- [clients/src/main/java/org/apache/kafka/common/security/oauthbearer/OAuthBearerExtensionsValidatorCallback.java](clients/src/main/java/org/apache/kafka/common/security/oauthbearer/OAuthBearerExtensionsValidatorCallback.java)
- [clients/src/main/resources/common/message/DescribeProducersRequest.json](clients/src/main/resources/common/message/DescribeProducersRequest.json)
- [clients/src/test/java/org/apache/kafka/clients/admin/internals/DescribeProducersHandlerTest.java](clients/src/test/java/org/apache/kafka/clients/admin/internals/DescribeProducersHandlerTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/CooperativeStickyAssignorTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/CooperativeStickyAssignorTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/RangeAssignorTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/RangeAssignorTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/StickyAssignorTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/StickyAssignorTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/AbstractPartitionAssignorTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/AbstractPartitionAssignorTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/AbstractStickyAssignorTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/AbstractStickyAssignorTest.java)
- [clients/src/test/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManagerTest.java](clients/src/test/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManagerTest.java)
- [clients/src/test/java/org/apache/kafka/common/metrics/stats/SampledStatTest.java](clients/src/test/java/org/apache/kafka/common/metrics/stats/SampledStatTest.java)
- [streams/src/main/java/org/apache/kafka/streams/internals/metrics/StreamsThreadMetricsDelegatingReporter.java](streams/src/main/java/org/apache/kafka/streams/internals/metrics/StreamsThreadMetricsDelegatingReporter.java)
- [streams/src/test/java/org/apache/kafka/streams/internals/metrics/StreamsClientMetricsDelegatingReporterTest.java](streams/src/test/java/org/apache/kafka/streams/internals/metrics/StreamsClientMetricsDelegatingReporterTest.java)
- [streams/src/test/java/org/apache/kafka/streams/internals/metrics/StreamsThreadMetricsDelegatingReporterTest.java](streams/src/test/java/org/apache/kafka/streams/internals/metrics/StreamsThreadMetricsDelegatingReporterTest.java)

</details>



## Purpose and Scope

This wiki page covers the technical architecture and implementation details of classic client-side partition assignors and fetch metrics management within the Apache Kafka Java consumer client. Specifically, it examines how partition assignment strategies (`RangeAssignor`, `StickyAssignor`, and `CooperativeStickyAssignor`) divide topic partitions among consumer group members, how rack-awareness is factored into assignments, and how consumer telemetry and fetch metrics (`FetchMetricsRegistry` and `FetchMetricsManager`) record performance indicators such as latency, bytes fetched, records consumed, and partition lag.

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/RangeAssignor.java:45-102](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractStickyAssignor.java:45-53](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManager.java:36-43]()

---

## 1. Partition Assignor Framework

Client-side assignors implement the `ConsumerPartitionAssignor` interface, governed by the base abstract class `AbstractPartitionAssignor`. During a consumer group rebalance under the classic or cooperative protocol, group members exchange subscription metadata (subscribed topics, owned partitions, and rack IDs) with the group coordinator. The leader consumer (or the coordinator in some newer designs, though classic assignors execute on the client side) computes the final partition assignment mapping.

The following diagram illustrates the relationship between the base assignor interface, abstract implementation classes, and concrete assignors in code entity space.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        APA["AbstractPartitionAssignor\nclients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractPartitionAssignor.java"]
        RA["RangeAssignor\nclients/src/main/java/org/apache/kafka/clients/consumer/RangeAssignor.java"]
        ASA["AbstractStickyAssignor\nclients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractStickyAssignor.java"]
        SA["StickyAssignor\nclients/src/main/java/org/apache/kafka/clients/consumer/StickyAssignor.java"]
        CSA["CooperativeStickyAssignor\nclients/src/main/java/org/apache/kafka/clients/consumer/CooperativeStickyAssignor.java"]

        APA --> RA
        APA --> ASA
        ASA --> SA
        ASA --> CSA
    end
```
*Figure 1: Client-Side Partition Assignor Class Hierarchy.*

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractPartitionAssignor.java:1-50](), [clients/src/main/java/org/apache/kafka/clients/consumer/RangeAssignor.java:100-110](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractStickyAssignor.java:50-60]()

---

## 2. Range Partition Assignor (`RangeAssignor`)

The `RangeAssignor` operates on a per-topic basis. For each subscribed topic, it sorts the available partitions in numeric order and the subscribed consumers in lexicographic order. It divides the number of partitions by the number of consumers to determine the base allocation per consumer, assigning any remainder partitions one-by-one to the first few consumers.

### Implementation Details

`RangeAssignor` checks if rack-awareness is configured. If consumer racks and partition replica racks are both available, it attempts best-effort rack alignment prior to standard range assignment while preserving co-partitioning guarantees.

```java
// Conceptual flow inside RangeAssignor.assignPartitions
Map<String, List<MemberInfo>> consumersPerTopic = consumersPerTopic(subscriptions);
Map<String, String> consumerRacks = consumerRacks(subscriptions);
```

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/RangeAssignor.java:45-131]()

---

## 3. Sticky and Cooperative Sticky Assignors

The sticky assignment strategy (`StickyAssignor` and `CooperativeStickyAssignor`) extends `AbstractStickyAssignor` to fulfill two primary objectives:
1. **Maximum Balance**: Ensures the number of partitions assigned to consumers differs by at most one, or that unbalanced partitions cannot be legally transferred.
2. **Minimal Movement (Stickiness)**: Preserves existing partition assignments across rebalances as much as possible to minimize state teardown and reconstruction overhead.

### Data Flow and Assignment Builders

When `AbstractStickyAssignor.assignPartitions` is invoked, it analyzes whether all consumers share identical subscriptions (`allSubscriptionsEqual`). If true, it dispatches to `ConstrainedAssignmentBuilder`; otherwise, it falls back to `GeneralAssignmentBuilder`.

```mermaid
sequenceDiagram
    participant C as "ConsumerClient"
    participant ASA as "AbstractStickyAssignor\nAbstractStickyAssignor.java"
    participant CAB as "ConstrainedAssignmentBuilder"
    participant GAB as "GeneralAssignmentBuilder"

    C->>ASA: assignPartitions(partitionsPerTopic, subscriptions)
    ASA->>ASA: allSubscriptionsEqual(...)
    alt All Subscriptions Equal
        ASA->>CAB: new ConstrainedAssignmentBuilder(...)
        CAB-->>ASA: assignment
    else Subscriptions Differ
        ASA->>GAB: new GeneralAssignmentBuilder(...)
        GAB-->>ASA: assignment
    end
    ASA-->>C: Map<String, List<TopicPartition>> assignment
```
*Figure 2: Execution flow for Sticky Partition Assignment.*

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractStickyAssignor.java:53-116](), [clients/src/main/java/org/apache/kafka/clients/consumer/StickyAssignor.java:38-55]()

### Cooperative Rebalancing (`CooperativeStickyAssignor`)

The `CooperativeStickyAssignor` works alongside the cooperative rebalance protocol. Instead of revoking all partitions globally during a rebalance, members retain their current assignments while unassigned or migrating partitions are transferred smoothly across generations via multiple rebalance phases. `partitionsTransferringOwnership` tracks migrations between members.

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractStickyAssignor.java:53-65](), [clients/src/main/java/org/apache/kafka/clients/consumer/CooperativeStickyAssignor.java:48-80]()

---

## 4. Consumer Fetch Metrics and Management

The consumer client tracks runtime performance using `FetchMetricsRegistry` and `FetchMetricsManager`. These classes define metric name templates and record events such as bytes consumed, fetch latency, record drop rates, and partition lag/lead.

### Metrics Architecture

```mermaid
graph TD
    subcode ["Code Entity Space"]
        FMM["FetchMetricsManager\nclients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManager.java"]
        FMR["FetchMetricsRegistry\nclients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsRegistry.java"]
        SB["SensorBuilder\nclients/src/main/java/org/apache/kafka/clients/consumer/internals/metrics/SensorBuilder.java"]
        M["Metrics\norg.apache.kafka.common.metrics.Metrics"]

        FMM -->|uses| FMR
        FMM -->|builds sensors via| SB
        SB -->|registers with| M
    end
```
*Figure 3: Fetch Metrics Component Interaction.*

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsRegistry.java:28-63](), [clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManager.java:44-92]()

### Key Sensor Operations

`FetchMetricsManager` exposes granular recording wrappers that feed into underlying drop-in sensors:
* `recordLatency(String node, long requestLatencyMs)`: Records request round-trip time and optional node-specific latency sensors [clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManager.java:97-105]().
* `recordBytesFetched(int bytes)` / `recordBytesFetched(String topic, int bytes)`: Tracks average and maximum fetch sizes as well as aggregate consumption rates [clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManager.java:107-125]().
* `recordPartitionLag(TopicPartition tp, long lag)`: Updates partition-level lag gauges and max lag metrics [clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManager.java:138-151]().

Sources: [clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchMetricsManager.java:93-160]()

---

