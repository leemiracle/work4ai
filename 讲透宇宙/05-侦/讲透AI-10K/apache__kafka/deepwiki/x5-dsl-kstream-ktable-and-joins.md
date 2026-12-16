<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · extra page DSL: KStream, KTable and Joins · fetched 2026-11-19 -->

# DSL: KStream, KTable and Joins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [streams/src/main/java/org/apache/kafka/streams/internals/ApiUtils.java](streams/src/main/java/org/apache/kafka/streams/internals/ApiUtils.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/KStream.java](streams/src/main/java/org/apache/kafka/streams/kstream/KStream.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/TransformerSupplier.java](streams/src/main/java/org/apache/kafka/streams/kstream/TransformerSupplier.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/ValueJoinerWithStreamAndMappedKey.java](streams/src/main/java/org/apache/kafka/streams/kstream/ValueJoinerWithStreamAndMappedKey.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/ValueTransformer.java](streams/src/main/java/org/apache/kafka/streams/kstream/ValueTransformer.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/ValueTransformerSupplier.java](streams/src/main/java/org/apache/kafka/streams/kstream/ValueTransformerSupplier.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/ValueTransformerWithKey.java](streams/src/main/java/org/apache/kafka/streams/kstream/ValueTransformerWithKey.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/ValueTransformerWithKeySupplier.java](streams/src/main/java/org/apache/kafka/streams/kstream/ValueTransformerWithKeySupplier.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/AbstractStream.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/AbstractStream.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamGlobalKTableJoin.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamGlobalKTableJoin.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImpl.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImpl.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImplJoin.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImplJoin.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamJoinWindow.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamJoinWindow.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamJoin.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamJoin.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamSelfJoin.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamSelfJoin.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKTableJoin.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKTableJoin.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKTableJoinProcessor.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKTableJoinProcessor.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KTableImpl.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/KTableImpl.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/CombinedKeySchema.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/CombinedKeySchema.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/ForeignTableJoinProcessorSupplier.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/ForeignTableJoinProcessorSupplier.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/ResponseJoinProcessorSupplier.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/ResponseJoinProcessorSupplier.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionJoinProcessorSupplier.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionJoinProcessorSupplier.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionReceiveProcessorSupplier.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionReceiveProcessorSupplier.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionSendProcessorSupplier.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionSendProcessorSupplier.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/graph/ForeignTableJoinNode.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/graph/ForeignTableJoinNode.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/graph/StreamStreamJoinNode.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/graph/StreamStreamJoinNode.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/graph/TableFilterNode.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/graph/TableFilterNode.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/suppress/KTableSuppressProcessorSupplier.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/suppress/KTableSuppressProcessorSupplier.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/ConnectedStoreProvider.java](streams/src/main/java/org/apache/kafka/streams/processor/ConnectedStoreProvider.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/SerdeGetter.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/SerdeGetter.java)
- [streams/src/main/java/org/apache/kafka/streams/state/internals/InMemoryTimeOrderedKeyValueChangeBuffer.java](streams/src/main/java/org/apache/kafka/streams/state/internals/InMemoryTimeOrderedKeyValueChangeBuffer.java)
- [streams/src/main/java/org/apache/kafka/streams/state/internals/RocksDBTimeOrderedKeyValueBuffer.java](streams/src/main/java/org/apache/kafka/streams/state/internals/RocksDBTimeOrderedKeyValueBuffer.java)
- [streams/src/main/java/org/apache/kafka/streams/state/internals/RocksDBTimeOrderedKeyValueBytesStoreSupplier.java](streams/src/main/java/org/apache/kafka/streams/state/internals/RocksDBTimeOrderedKeyValueBytesStoreSupplier.java)
- [streams/src/main/java/org/apache/kafka/streams/state/internals/StoreSerdeInitializer.java](streams/src/main/java/org/apache/kafka/streams/state/internals/StoreSerdeInitializer.java)
- [streams/src/main/java/org/apache/kafka/streams/state/internals/TimeOrderedKeyValueBuffer.java](streams/src/main/java/org/apache/kafka/streams/state/internals/TimeOrderedKeyValueBuffer.java)
- [streams/src/test/java/org/apache/kafka/streams/StreamsBuilderTest.java](streams/src/test/java/org/apache/kafka/streams/StreamsBuilderTest.java)
- [streams/src/test/java/org/apache/kafka/streams/TopologyTest.java](streams/src/test/java/org/apache/kafka/streams/TopologyTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamGlobalKTableJoinTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamGlobalKTableJoinTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamGlobalKTableLeftJoinTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamGlobalKTableLeftJoinTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamImplTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamImplTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamImplValueJoinerWithKeyTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamImplValueJoinerWithKeyTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamJoinTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamJoinTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamLeftJoinTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamLeftJoinTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamOuterJoinTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamOuterJoinTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamKTableJoinTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamKTableJoinTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamKTableLeftJoinTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/KStreamKTableLeftJoinTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/CombinedKeySchemaTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/CombinedKeySchemaTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/ForeignTableJoinProcessorSupplierTests.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/ForeignTableJoinProcessorSupplierTests.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/ResponseJoinProcessorSupplierTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/ResponseJoinProcessorSupplierTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionJoinProcessorSupplierTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionJoinProcessorSupplierTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionReceiveProcessorSupplierTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionReceiveProcessorSupplierTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionSendProcessorSupplierTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionSendProcessorSupplierTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/suppress/KTableSuppressProcessorMetricsTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/suppress/KTableSuppressProcessorMetricsTest.java)
- [streams/src/test/java/org/apache/kafka/streams/kstream/internals/suppress/KTableSuppressProcessorTest.java](streams/src/test/java/org/apache/kafka/streams/kstream/internals/suppress/KTableSuppressProcessorTest.java)
- [streams/src/test/java/org/apache/kafka/streams/state/internals/RocksDBTimeOrderedKeyValueBufferTest.java](streams/src/test/java/org/apache/kafka/streams/state/internals/RocksDBTimeOrderedKeyValueBufferTest.java)
- [streams/src/test/java/org/apache/kafka/streams/state/internals/StoreSerdeInitializerTest.java](streams/src/test/java/org/apache/kafka/streams/state/internals/StoreSerdeInitializerTest.java)
- [streams/src/test/java/org/apache/kafka/streams/state/internals/TimeOrderedKeyValueBufferTest.java](streams/src/test/java/org/apache/kafka/streams/state/internals/TimeOrderedKeyValueBufferTest.java)
- [streams/streams-scala/src/main/scala/org/apache/kafka/streams/scala/kstream/KStream.scala](streams/streams-scala/src/main/scala/org/apache/kafka/streams/scala/kstream/KStream.scala)

</details>



This page provides full technical detail on the Kafka Streams Domain Specific Language (DSL) implementation, focusing on `KStreamImpl` and `KTableImpl` operators, stream-stream joins with windowing, stream-table joins, foreign-key joins, and result suppression.

Sources: [`streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImpl.java:79-150`]()

---

## 1. KStreamImpl and KTableImpl Architecture & Operators

The Kafka Streams DSL translates high-level data transformations into lower-level Processor API (PAPI) topologies via a directed graph of `GraphNode` instances. `KStreamImpl` [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImpl.java:79-150]() and `KTableImpl` [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KTableImpl.java:104-131]() extend `AbstractStream`, building up optimization nodes (such as `OptimizableRepartitionNode` or `ProcessorGraphNode`) before the topology is finalized.

* **Stateless Operators**: `filter`, `map`, `flatMap`, and `peek` execute record-by-record without maintaining local state.
* **Stateful Operators**: Aggregations, windowed operations, and joins instantiate state stores via `StoreBuilder` or `StoreFactory`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StreamInput["Stream Source"] --> Filter["Filter & Map"]
        Filter --> Join["Stream-Stream Join"]
    end

    subgraph "CodeEntitySpace"
        KStreamImpl["KStreamImpl<K, V>"] --> GraphNode["GraphNode"]
        GraphNode --> ProcessorGraphNode["ProcessorGraphNode"]
        KStreamImplJoin["KStreamImplJoin"] --> StreamStreamJoinNode["StreamStreamJoinNode"]
    end

    StreamInput -.-> KStreamImpl
    Filter -.-> GraphNode
    Join -.-> KStreamImplJoin
```
*Sources: [`streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImpl.java:79-150`]()*, [`streams/src/main/java/org/apache/kafka/streams/kstream/internals/KTableImpl.java:104-131`]()

---

## 2. Stream-Stream Joins and Windowing

Stream-stream joins require matching records across two independent streams within a bounded time interval defined by `JoinWindows`. 

### Implementation Mechanics
* **`KStreamImplJoin`**: Coordinates the setup of window stores, repartition topics, and processor nodes for both left and right branches [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImplJoin.java:87-142]().
* **`KStreamKStreamJoin`**: Implements the `ProcessorSupplier` that initializes `TimestampedWindowStoreWithHeaders` and processes incoming records [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamJoin.java:52-100]().
* **`TimeTracker`**: Tracks stream time advancement per task to handle outer join grace periods and spurious result prevention [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImplJoin.java:64-85]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LhsStream["Left Stream"] --> JoinOp["Join Operation"]
        RhsStream["Right Stream"] --> JoinOp
        JoinOp --> Output["Joined Stream Output"]
    end

    subgraph "CodeEntitySpace"
        KStreamImplJoin["KStreamImplJoin"] --> KStreamKStreamJoin["KStreamKStreamJoin"]
        KStreamKStreamJoin --> Processor["KStreamKStreamJoinProcessor"]
        Processor --> Store["TimestampedWindowStoreWithHeaders"]
    end

    JoinOp -.-> KStreamImplJoin
    Output -.-> Processor
```
*Sources: [`streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImplJoin.java:46-142`]()*, [`streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKStreamJoin.java:52-100`]()

---

## 3. Stream-Table and Table-Table Joins

Stream-table joins enrich a record stream with state from a `KTable` (or `GlobalKTable`).

* **`KStreamKTableJoinProcessor`**: Evaluates incoming stream records, uses a `KTableValueGetter` to fetch the latest table value for a mapped key, and applies the `ValueJoiner` [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKTableJoinProcessor.java:45-75]().
* **Grace Periods and Buffering**: When a versioned `KTable` and grace period are configured, `TimeOrderedKeyValueBuffer` buffers out-of-order records to ensure correct join results within the window [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKTableJoinProcessor.java:84-108]().

Sources: [`streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamKTableJoinProcessor.java:45-139`]()

---

## 4. Foreign-Key Joins

Foreign-key joins (`join` on `KTable` via an extracted foreign key) decouple primary keys from foreign keys using a distributed subscription protocol.

### Sub-Processor Pipeline
1. **`SubscriptionSendProcessorSupplier`**: Computes foreign keys from left records and sends `SubscriptionWrapper` messages to an internal subscription topic [streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionSendProcessorSupplierTest.java:44-62]().
2. **`SubscriptionReceiveProcessorSupplier`**: Manages subscription state on the table side.
3. **`ResponseJoinProcessorSupplier`**: Propagates updates back to the primary key space when foreign table values change.

Sources: [`streams/src/main/java/org/apache/kafka/streams/kstream/internals/KTableImpl.java:40-51`]()*, [`streams/src/test/java/org/apache/kafka/streams/kstream/internals/foreignkeyjoin/SubscriptionSendProcessorSupplierTest.java:44-62`]()

---

## 5. Suppression and Change Buffering

Suppression operators (`suppress()`) limit downstream emission rates by buffering intermediate aggregation results and emitting only final or throttled updates.

* **`KTableSuppressProcessorSupplier`**: Integrates with `TimeOrderedKeyValueChangeBuffer` (or `RocksDBTimeOrderedKeyValueBuffer`) to store updates until time-bound or count-bound suppression criteria are met [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KTableImpl.java:64-67]().

Sources: [`streams/src/main/java/org/apache/kafka/streams/kstream/internals/KTableImpl.java:64-67`]()

---

