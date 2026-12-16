<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page StreamingNode WAL and Recovery · fetched 2026-11-19 -->

# StreamingNode WAL and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/flushcommon/pipeline/flow_graph_dmstream_input_node.go](internal/flushcommon/pipeline/flow_graph_dmstream_input_node.go)
- [internal/flushcommon/pipeline/flow_graph_dmstream_input_node_test.go](internal/flushcommon/pipeline/flow_graph_dmstream_input_node_test.go)
- [internal/mocks/streamingnode/server/mock_wal/mock_WAL.go](internal/mocks/streamingnode/server/mock_wal/mock_WAL.go)
- [internal/mocks/streamingnode/server/wal/interceptors/timetick/mock_inspector/mock_TimeTickSyncOperator.go](internal/mocks/streamingnode/server/wal/interceptors/timetick/mock_inspector/mock_TimeTickSyncOperator.go)
- [internal/mocks/streamingnode/server/wal/mock_recovery/mock_RecoveryStorage.go](internal/mocks/streamingnode/server/wal/mock_recovery/mock_RecoveryStorage.go)
- [internal/proxy/mock_msgstream_test.go](internal/proxy/mock_msgstream_test.go)
- [internal/proxy/mock_test.go](internal/proxy/mock_test.go)
- [internal/streamingnode/server/flusher/flusherimpl/data_service_wrapper.go](internal/streamingnode/server/flusher/flusherimpl/data_service_wrapper.go)
- [internal/streamingnode/server/flusher/flusherimpl/flusher_components.go](internal/streamingnode/server/flusher/flusherimpl/flusher_components.go)
- [internal/streamingnode/server/flusher/flusherimpl/msg_handler_impl.go](internal/streamingnode/server/flusher/flusherimpl/msg_handler_impl.go)
- [internal/streamingnode/server/flusher/flusherimpl/msg_handler_impl_test.go](internal/streamingnode/server/flusher/flusherimpl/msg_handler_impl_test.go)
- [internal/streamingnode/server/flusher/flusherimpl/util.go](internal/streamingnode/server/flusher/flusherimpl/util.go)
- [internal/streamingnode/server/flusher/flusherimpl/wal_flusher.go](internal/streamingnode/server/flusher/flusherimpl/wal_flusher.go)
- [internal/streamingnode/server/flusher/flusherimpl/wal_flusher_test.go](internal/streamingnode/server/flusher/flusherimpl/wal_flusher_test.go)
- [internal/streamingnode/server/service/handler/producer/produce_server.go](internal/streamingnode/server/service/handler/producer/produce_server.go)
- [internal/streamingnode/server/service/handler/producer/produce_server_test.go](internal/streamingnode/server/service/handler/producer/produce_server_test.go)
- [internal/streamingnode/server/wal/adaptor/initializing.go](internal/streamingnode/server/wal/adaptor/initializing.go)
- [internal/streamingnode/server/wal/adaptor/initializing_test.go](internal/streamingnode/server/wal/adaptor/initializing_test.go)
- [internal/streamingnode/server/wal/adaptor/opener.go](internal/streamingnode/server/wal/adaptor/opener.go)
- [internal/streamingnode/server/wal/adaptor/opener_test.go](internal/streamingnode/server/wal/adaptor/opener_test.go)
- [internal/streamingnode/server/wal/adaptor/ro_wal_adaptor.go](internal/streamingnode/server/wal/adaptor/ro_wal_adaptor.go)
- [internal/streamingnode/server/wal/adaptor/scanner_adaptor.go](internal/streamingnode/server/wal/adaptor/scanner_adaptor.go)
- [internal/streamingnode/server/wal/adaptor/scanner_adaptor_test.go](internal/streamingnode/server/wal/adaptor/scanner_adaptor_test.go)
- [internal/streamingnode/server/wal/adaptor/scanner_switchable.go](internal/streamingnode/server/wal/adaptor/scanner_switchable.go)
- [internal/streamingnode/server/wal/adaptor/wal_adaptor.go](internal/streamingnode/server/wal/adaptor/wal_adaptor.go)
- [internal/streamingnode/server/wal/adaptor/wal_adaptor_fence_test.go](internal/streamingnode/server/wal/adaptor/wal_adaptor_fence_test.go)
- [internal/streamingnode/server/wal/adaptor/wal_test.go](internal/streamingnode/server/wal/adaptor/wal_test.go)
- [internal/streamingnode/server/wal/interceptors/interceptor.go](internal/streamingnode/server/wal/interceptors/interceptor.go)
- [internal/streamingnode/server/wal/interceptors/timetick/inspector/impls.go](internal/streamingnode/server/wal/interceptors/timetick/inspector/impls.go)
- [internal/streamingnode/server/wal/interceptors/timetick/inspector/inspector.go](internal/streamingnode/server/wal/interceptors/timetick/inspector/inspector.go)
- [internal/streamingnode/server/wal/interceptors/timetick/inspector/inspector_test.go](internal/streamingnode/server/wal/interceptors/timetick/inspector/inspector_test.go)
- [internal/streamingnode/server/wal/interceptors/timetick/inspector/notifier.go](internal/streamingnode/server/wal/interceptors/timetick/inspector/notifier.go)
- [internal/streamingnode/server/wal/interceptors/timetick/inspector/notifier_test.go](internal/streamingnode/server/wal/interceptors/timetick/inspector/notifier_test.go)
- [internal/streamingnode/server/wal/interceptors/timetick/timetick_sync_operator.go](internal/streamingnode/server/wal/interceptors/timetick/timetick_sync_operator.go)
- [internal/streamingnode/server/wal/interceptors/timetick/timetick_sync_operator_test.go](internal/streamingnode/server/wal/interceptors/timetick/timetick_sync_operator_test.go)
- [internal/streamingnode/server/wal/recovery/recovery_background_task.go](internal/streamingnode/server/wal/recovery/recovery_background_task.go)
- [internal/streamingnode/server/wal/recovery/recovery_persisted.go](internal/streamingnode/server/wal/recovery/recovery_persisted.go)
- [internal/streamingnode/server/wal/recovery/recovery_persisted_test.go](internal/streamingnode/server/wal/recovery/recovery_persisted_test.go)
- [internal/streamingnode/server/wal/recovery/recovery_storage.go](internal/streamingnode/server/wal/recovery/recovery_storage.go)
- [internal/streamingnode/server/wal/recovery/recovery_storage_impl.go](internal/streamingnode/server/wal/recovery/recovery_storage_impl.go)
- [internal/streamingnode/server/wal/recovery/recovery_storage_test.go](internal/streamingnode/server/wal/recovery/recovery_storage_test.go)
- [internal/streamingnode/server/wal/utility/reorder_buffer.go](internal/streamingnode/server/wal/utility/reorder_buffer.go)
- [internal/streamingnode/server/wal/wal.go](internal/streamingnode/server/wal/wal.go)
- [internal/streamingnode/server/walmanager/manager_impl.go](internal/streamingnode/server/walmanager/manager_impl.go)
- [internal/streamingnode/server/walmanager/manager_impl_test.go](internal/streamingnode/server/walmanager/manager_impl_test.go)
- [internal/streamingnode/server/walmanager/wal_lifetime.go](internal/streamingnode/server/walmanager/wal_lifetime.go)
- [internal/streamingnode/server/walmanager/wal_lifetime_test.go](internal/streamingnode/server/walmanager/wal_lifetime_test.go)
- [internal/streamingnode/server/walmanager/wal_state.go](internal/streamingnode/server/walmanager/wal_state.go)
- [internal/streamingnode/server/walmanager/wal_state_pair.go](internal/streamingnode/server/walmanager/wal_state_pair.go)
- [pkg/mq/common/message.go](pkg/mq/common/message.go)
- [pkg/mq/msgstream/factory_stream_test.go](pkg/mq/msgstream/factory_stream_test.go)
- [pkg/mq/msgstream/mock_msgstream.go](pkg/mq/msgstream/mock_msgstream.go)
- [pkg/mq/msgstream/mq_msgstream.go](pkg/mq/msgstream/mq_msgstream.go)
- [pkg/mq/msgstream/mq_msgstream_test.go](pkg/mq/msgstream/mq_msgstream_test.go)
- [pkg/mq/msgstream/mqwrapper/kafka/kafka_consumer.go](pkg/mq/msgstream/mqwrapper/kafka/kafka_consumer.go)
- [pkg/mq/msgstream/mqwrapper/kafka/kafka_consumer_test.go](pkg/mq/msgstream/mqwrapper/kafka/kafka_consumer_test.go)
- [pkg/mq/msgstream/mqwrapper/kafka/kafka_producer.go](pkg/mq/msgstream/mqwrapper/kafka/kafka_producer.go)
- [pkg/mq/msgstream/mqwrapper/kafka/kafka_producer_test.go](pkg/mq/msgstream/mqwrapper/kafka/kafka_producer_test.go)
- [pkg/mq/msgstream/mqwrapper/pulsar/pulsar_consumer.go](pkg/mq/msgstream/mqwrapper/pulsar/pulsar_consumer.go)
- [pkg/mq/msgstream/mqwrapper/pulsar/pulsar_id.go](pkg/mq/msgstream/mqwrapper/pulsar/pulsar_id.go)
- [pkg/mq/msgstream/msgstream.go](pkg/mq/msgstream/msgstream.go)
- [pkg/streaming/util/message/marshal_log_object.go](pkg/streaming/util/message/marshal_log_object.go)

</details>



This page details the Write-Ahead Log (WAL) implementations used by the StreamingNode, the mechanisms for recovery, and the role of the flusher component. The StreamingNode is responsible for persisting incoming data and ensuring its durability and recoverability via a distributed streaming architecture.

---

## StreamingNode WAL Backend Implementations

The StreamingNode utilizes a pluggable message queue (MQ) system as its WAL backend [pkg/mq/msgstream/mq_msgstream.go:48-66](). The core `mqMsgStream` [pkg/mq/msgstream/mq_msgstream.go:48-66]() struct provides a generic interface for interacting with various MQ implementations.

Supported WAL backends include:
*   **Pulsar**: Distributed messaging and streaming platform (`mqwrapper/pulsar`).
*   **Kafka**: Distributed streaming platform (`mqwrapper/kafka`).
*   **Woodpecker**: Custom WAL implementation.
*   **RocksMQ**: Embedded/local WAL implementation based on RocksDB.

### Producer and Consumer Creation
The `mqMsgStream` manages producers and consumers across multiple channels:
*   **Producer Creation**: `AsProducer` [pkg/mq/msgstream/mq_msgstream.go:105-133]() initializes topic producers with retry logic.
*   **Consumer Creation**: `AsConsumer` [pkg/mq/msgstream/mq_msgstream.go:153-191]() sets up consumers with initial subscription positions like `SubscriptionPositionEarliest` or `SubscriptionPositionLatest` [pkg/mq/common/message.go:30-33]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["StreamingNodeClient"] --> B["WALAccesser"]
    end
    subgraph "CodeEntitySpace"
        B --> C["walAdaptorImpl"]
        C --> D["walimpls.WALImpls"]
        D --> E["mqMsgStream"]
        E --> F["kafka.Consumer"]
        E --> G["pulsar.Consumer"]
    end
```
**Diagram: StreamingNode WAL Backend Component Bridge**
Sources:
- [pkg/mq/msgstream/mq_msgstream.go:48-66]()
- [pkg/mq/msgstream/mq_msgstream.go:105-133]()
- [pkg/mq/msgstream/mq_msgstream.go:153-191]()
- [pkg/mq/common/message.go:30-33]()
- [internal/streamingnode/server/wal/adaptor/wal_adaptor.go:96-109]()

---

## Recovery Storage

The `recoveryStorageImpl` [internal/streamingnode/server/wal/recovery/recovery_storage_impl.go:82-104]() manages recovery state within the StreamingNode. It consumes WAL entries, updates recovery info, and tracks checkpoints.

### Recovery Workflow
1.  `RecoverRecoveryStorage` [internal/streamingnode/server/wal/recovery/recovery_storage_impl.go:34-61]() creates and initializes the recovery storage.
2.  `recoverRecoveryInfoFromMeta` retrieves baseline metadata.
3.  `recoverFromStream` re-consumes unflushed WAL records.
4.  A background task [internal/streamingnode/server/wal/recovery/recovery_storage_impl.go:59]() persists snapshots periodically.

```mermaid
graph TD
    subgraph "Recovery Execution Flow"
        S1["RecoverRecoveryStorage"] --> S2["newRecoveryStorage"]
        S2 --> S3["recoverRecoveryInfoFromMeta"]
        S3 --> S4["recoverFromStream"]
        S4 --> S5["backgroundTask"]
    end
```
**Diagram: Recovery Storage Lifecycle**
Sources:
- [internal/streamingnode/server/wal/recovery/recovery_storage_impl.go:34-61]()
- [internal/streamingnode/server/wal/recovery/recovery_storage_impl.go:82-104]()

---

## Flusher Component

The `WALFlusherImpl` [internal/streamingnode/server/flusher/flusherimpl/wal_flusher.go:64-75]() consumes messages from the WAL, processes schema evolution and collection states, and synchronizes data via `flusherComponents` [internal/streamingnode/server/flusher/flusherimpl/flusher_components.go:28-38]().

### Flusher Execution & Message Routing
*   **Initialization**: `RecoverWALFlusher` [internal/streamingnode/server/flusher/flusherimpl/wal_flusher.go:47-62]() boots the flusher engine.
*   **Dispatch**: `WALFlusherImpl.Execute` [internal/streamingnode/server/flusher/flusherimpl/wal_flusher.go:78-149]() reads from the scanner and calls `dispatch()`.
*   **Event Handling**: `WhenCreateCollection` [internal/streamingnode/server/flusher/flusherimpl/flusher_components.go:41-107]() and `WhenDropCollection` [internal/streamingnode/server/flusher/flusherimpl/flusher_components.go:110-117]() manage collection pipelines.

Sources:
- [internal/streamingnode/server/flusher/flusherimpl/wal_flusher.go:47-75]()
- [internal/streamingnode/server/flusher/flusherimpl/flusher_components.go:28-117]()

---

## WAL Adaptors and Interceptors

The `walAdaptorImpl` [internal/streamingnode/server/wal/adaptor/wal_adaptor.go:96-109]() wraps underlying `WALImpls` to inject interceptors, manage fencing status, and record metrics [internal/streamingnode/server/wal/adaptor/wal_adaptor.go:84]().

*   **Opener**: `NewOpenerAdaptor` [internal/streamingnode/server/wal/adaptor/opener.go:58-68]() dynamically selects WAL implementations based on runtime configurations [internal/streamingnode/server/wal/adaptor/opener.go:131-160]().
*   **Scanner**: `newScannerAdaptor` [internal/streamingnode/server/wal/adaptor/scanner_adaptor.go:87-120]() provides buffered, time-tick-ordered message streaming with transaction support [internal/streamingnode/server/wal/adaptor/scanner_adaptor.go:130-132]().

Sources:
- [internal/streamingnode/server/wal/adaptor/wal_adaptor.go:96-109]()
- [internal/streamingnode/server/wal/adaptor/opener.go:58-68]()
- [internal/streamingnode/server/wal/adaptor/scanner_adaptor.go:87-132]()

---

