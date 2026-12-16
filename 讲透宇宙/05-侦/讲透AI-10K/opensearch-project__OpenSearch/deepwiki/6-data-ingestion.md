<!-- source: DeepWiki mcp.deepwiki.com · repo opensearch-project/OpenSearch · page 6 Data Ingestion · fetched 2026-11-19 -->

# Data Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/ingest-common/src/yamlRestTest/resources/rest-api-spec/test/ingest/70_bulk.yml](modules/ingest-common/src/yamlRestTest/resources/rest-api-spec/test/ingest/70_bulk.yml)
- [plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/IngestFromKafkaIT.java](plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/IngestFromKafkaIT.java)
- [plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/IngestPipelineFromKafkaIT.java](plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/IngestPipelineFromKafkaIT.java)
- [plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/KafkaIngestionBaseIT.java](plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/KafkaIngestionBaseIT.java)
- [plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/RemoteStoreKafkaIT.java](plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/RemoteStoreKafkaIT.java)
- [plugins/ingestion-kafka/src/test/java/org/opensearch/plugin/kafka/KafkaUtils.java](plugins/ingestion-kafka/src/test/java/org/opensearch/plugin/kafka/KafkaUtils.java)
- [server/src/internalClusterTest/java/org/opensearch/ingest/IngestClientIT.java](server/src/internalClusterTest/java/org/opensearch/ingest/IngestClientIT.java)
- [server/src/main/java/org/opensearch/action/bulk/BulkRequest.java](server/src/main/java/org/opensearch/action/bulk/BulkRequest.java)
- [server/src/main/java/org/opensearch/action/bulk/BulkRequestBuilder.java](server/src/main/java/org/opensearch/action/bulk/BulkRequestBuilder.java)
- [server/src/main/java/org/opensearch/action/bulk/BulkRequestParser.java](server/src/main/java/org/opensearch/action/bulk/BulkRequestParser.java)
- [server/src/main/java/org/opensearch/action/bulk/TransportBulkAction.java](server/src/main/java/org/opensearch/action/bulk/TransportBulkAction.java)
- [server/src/main/java/org/opensearch/cluster/metadata/IndexMetadata.java](server/src/main/java/org/opensearch/cluster/metadata/IndexMetadata.java)
- [server/src/main/java/org/opensearch/cluster/metadata/IngestionSource.java](server/src/main/java/org/opensearch/cluster/metadata/IngestionSource.java)
- [server/src/main/java/org/opensearch/common/metrics/OperationMetrics.java](server/src/main/java/org/opensearch/common/metrics/OperationMetrics.java)
- [server/src/main/java/org/opensearch/common/settings/IndexScopedSettings.java](server/src/main/java/org/opensearch/common/settings/IndexScopedSettings.java)
- [server/src/main/java/org/opensearch/index/IndexSettings.java](server/src/main/java/org/opensearch/index/IndexSettings.java)
- [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java](server/src/main/java/org/opensearch/index/engine/IngestionEngine.java)
- [server/src/main/java/org/opensearch/indices/pollingingest/DefaultStreamPoller.java](server/src/main/java/org/opensearch/indices/pollingingest/DefaultStreamPoller.java)
- [server/src/main/java/org/opensearch/indices/pollingingest/IngestPipelineExecutor.java](server/src/main/java/org/opensearch/indices/pollingingest/IngestPipelineExecutor.java)
- [server/src/main/java/org/opensearch/indices/pollingingest/MessageProcessorRunnable.java](server/src/main/java/org/opensearch/indices/pollingingest/MessageProcessorRunnable.java)
- [server/src/main/java/org/opensearch/indices/pollingingest/PartitionedBlockingQueueContainer.java](server/src/main/java/org/opensearch/indices/pollingingest/PartitionedBlockingQueueContainer.java)
- [server/src/main/java/org/opensearch/indices/pollingingest/StreamPoller.java](server/src/main/java/org/opensearch/indices/pollingingest/StreamPoller.java)
- [server/src/main/java/org/opensearch/ingest/CompoundProcessor.java](server/src/main/java/org/opensearch/ingest/CompoundProcessor.java)
- [server/src/main/java/org/opensearch/ingest/IngestDocumentWrapper.java](server/src/main/java/org/opensearch/ingest/IngestDocumentWrapper.java)
- [server/src/main/java/org/opensearch/ingest/IngestService.java](server/src/main/java/org/opensearch/ingest/IngestService.java)
- [server/src/main/java/org/opensearch/ingest/Pipeline.java](server/src/main/java/org/opensearch/ingest/Pipeline.java)
- [server/src/main/java/org/opensearch/ingest/Processor.java](server/src/main/java/org/opensearch/ingest/Processor.java)
- [server/src/main/java/org/opensearch/rest/action/document/RestBulkAction.java](server/src/main/java/org/opensearch/rest/action/document/RestBulkAction.java)
- [server/src/test/java/org/opensearch/action/bulk/BulkRequestParserTests.java](server/src/test/java/org/opensearch/action/bulk/BulkRequestParserTests.java)
- [server/src/test/java/org/opensearch/action/bulk/TransportBulkActionIndicesThatCannotBeCreatedTests.java](server/src/test/java/org/opensearch/action/bulk/TransportBulkActionIndicesThatCannotBeCreatedTests.java)
- [server/src/test/java/org/opensearch/action/bulk/TransportBulkActionIngestTests.java](server/src/test/java/org/opensearch/action/bulk/TransportBulkActionIngestTests.java)
- [server/src/test/java/org/opensearch/action/bulk/TransportBulkActionTests.java](server/src/test/java/org/opensearch/action/bulk/TransportBulkActionTests.java)
- [server/src/test/java/org/opensearch/action/bulk/TransportBulkActionTookTests.java](server/src/test/java/org/opensearch/action/bulk/TransportBulkActionTookTests.java)
- [server/src/test/java/org/opensearch/cluster/metadata/IngestionSourceTests.java](server/src/test/java/org/opensearch/cluster/metadata/IngestionSourceTests.java)
- [server/src/test/java/org/opensearch/index/IndexSettingsTests.java](server/src/test/java/org/opensearch/index/IndexSettingsTests.java)
- [server/src/test/java/org/opensearch/indices/pollingingest/DefaultStreamPollerTests.java](server/src/test/java/org/opensearch/indices/pollingingest/DefaultStreamPollerTests.java)
- [server/src/test/java/org/opensearch/indices/pollingingest/IngestPipelineExecutorTests.java](server/src/test/java/org/opensearch/indices/pollingingest/IngestPipelineExecutorTests.java)
- [server/src/test/java/org/opensearch/indices/pollingingest/MessageProcessorTests.java](server/src/test/java/org/opensearch/indices/pollingingest/MessageProcessorTests.java)
- [server/src/test/java/org/opensearch/indices/pollingingest/PartitionedBlockingQueueContainerTests.java](server/src/test/java/org/opensearch/indices/pollingingest/PartitionedBlockingQueueContainerTests.java)
- [server/src/test/java/org/opensearch/ingest/CompoundProcessorTests.java](server/src/test/java/org/opensearch/ingest/CompoundProcessorTests.java)
- [server/src/test/java/org/opensearch/ingest/IngestDocumentPreparer.java](server/src/test/java/org/opensearch/ingest/IngestDocumentPreparer.java)
- [server/src/test/java/org/opensearch/ingest/IngestDocumentWrapperTests.java](server/src/test/java/org/opensearch/ingest/IngestDocumentWrapperTests.java)
- [server/src/test/java/org/opensearch/ingest/IngestServiceTests.java](server/src/test/java/org/opensearch/ingest/IngestServiceTests.java)

</details>



This document provides an overview of data ingestion mechanisms in OpenSearch. It covers the core ingestion paths available in OpenSearch: traditional bulk indexing, stream-based ingestion, and ingest pipelines. For detailed information on specific ingestion mechanisms, see [Stream-Based Ingestion Architecture](#6.1), [Ingest Pipelines and Processors](#6.2), and [Bulk Indexing and Write Path](#6.3).

## Overview

OpenSearch supports multiple data ingestion mechanisms to accommodate different use cases:

1.  **Bulk Indexing** - Traditional REST API-based document ingestion through bulk operations, managed by `TransportBulkAction` [server/src/main/java/org/opensearch/action/bulk/TransportBulkAction.java:139-141]().
2.  **Stream-Based Ingestion** - Continuous polling from external streaming sources (e.g., Kafka, Kinesis) using the `IngestionEngine` [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java:62-68]().
3.  **Ingest Pipelines** - Document preprocessing, transformation, and enrichment before indexing, managed by `IngestService` [server/src/main/java/org/opensearch/ingest/IngestService.java:118-120]().

These mechanisms flow through OpenSearch's node and shard architecture, ultimately reaching the engine layer where documents are indexed into Lucene.

## Data Ingestion Architecture

The following diagram bridges the high-level ingestion concepts to the specific classes and components in the codebase.

### Ingestion Flow: API vs. Stream

```mermaid
graph TB
    subgraph "Client/External Layer"
        BulkClient["Bulk API Client"]
        StreamSource["External Stream Source<br/>(e.g., Kafka)"]
    end
    
    subgraph "Node Layer [TransportAction Space]"
        TransportBulkAction["TransportBulkAction"]
        IngestService["IngestService"]
        TransportShardBulkAction["TransportShardBulkAction"]
    end
    
    subgraph "Pipeline Processing [Ingest Module]"
        IngestPipeline["Ingest Pipeline"]
        IngestPipelineExecutor["IngestPipelineExecutor"]
    end
    
    subgraph "Index/Shard Layer [IndicesService]"
        IndexShard["IndexShard"]
        InternalEngine["InternalEngine"]
        IngestionEngine["IngestionEngine"]
    end
    
    subgraph "Stream Polling [pollingingest Package]"
        DefaultStreamPoller["DefaultStreamPoller"]
        MessageProcessor["MessageProcessor"]
    end
    
    BulkClient -->|REST| TransportBulkAction
    TransportBulkAction --> IngestService
    IngestService --> IngestPipeline
    IngestPipeline --> TransportShardBulkAction
    TransportShardBulkAction --> IndexShard
    IndexShard --> InternalEngine
    
    StreamSource --> DefaultStreamPoller
    DefaultStreamPoller --> MessageProcessor
    MessageProcessor --> IngestPipelineExecutor
    IngestPipelineExecutor --> IngestService
    MessageProcessor --> IngestionEngine
    IngestionEngine --> IndexShard
```

**Sources:**
- [server/src/main/java/org/opensearch/action/bulk/TransportBulkAction.java:149-150]()
- [server/src/main/java/org/opensearch/ingest/IngestService.java:118-120]()
- [server/src/main/java/org/opensearch/indices/pollingingest/IngestPipelineExecutor.java:39-43]()
- [server/src/main/java/org/opensearch/indices/pollingingest/MessageProcessorRunnable.java:119-128]()
- [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java:62-68]()

## Bulk Indexing and Write Path

Bulk indexing is the primary mechanism for high-throughput document ingestion via the REST API. Requests are processed by a coordinating node, optionally passed through ingest pipelines, and then routed to the primary shards.

### Components of the Write Path
- **TransportBulkAction**: Orchestrates the overall bulk request, splitting it into sub-requests per shard [server/src/main/java/org/opensearch/action/bulk/TransportBulkAction.java:139-141]().
- **TransportShardBulkAction**: Executes the actual indexing operation on the primary shard and coordinates replication to replicas.
- **BulkRequestParser**: Responsible for parsing the REST bulk request body into actionable `DocWriteRequest` objects.
- **Indexing Pressure**: A mechanism to prevent node saturation by tracking memory usage of outstanding indexing requests [server/src/main/java/org/opensearch/action/bulk/TransportBulkAction.java:156-157]().

For detailed information on the write path and bulk indexing, see [Bulk Indexing and Write Path](#6.3).

## Stream-Based Ingestion

Stream-based ingestion allows OpenSearch to act as a consumer for external data streams. This is enabled by the `IngestionEngine`, which provides specialized polling and indexing capabilities [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java:62-68]().

### Ingestion Engine and Polling
The `IngestionEngine` manages the background polling of external messages through a `StreamPoller`. Unlike standard push-based indexing, `IngestionEngine` focuses on pulling data from sources like Kafka or Kinesis [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java:141-147]().

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Poller** | `DefaultStreamPoller` | Orchestrates the polling lifecycle, handling pause/resume and retries [server/src/main/java/org/opensearch/indices/pollingingest/DefaultStreamPoller.java:43-54](). |
| **Message Processor** | `MessageProcessor` | Deserializes payloads and converts them into `Engine.Index` or `Engine.Delete` operations [server/src/main/java/org/opensearch/indices/pollingingest/MessageProcessorRunnable.java:152-167](). |
| **Consumer Interface** | `IngestionShardConsumer` | Interface for source-specific implementations (e.g., Kafka) [server/src/main/java/org/opensearch/indices/pollingingest/DefaultStreamPoller.java:77-78](). |

For details, see [Stream-Based Ingestion Architecture](#6.1).

## Ingest Pipelines and Processors

Ingest pipelines allow users to transform data before it is indexed. The `IngestService` manages the lifecycle of these pipelines and their associated processors [server/src/main/java/org/opensearch/ingest/IngestService.java:118-120]().

### Pipeline Execution and Resolution
- **Default and Final Pipelines**: Indices can specify `index.default_pipeline` and `index.final_pipeline`. The final pipeline is applied after the default and cannot be overridden by the request [server/src/main/java/org/opensearch/ingest/IngestService.java:108-111]().
- **Processor Factories**: Plugins contribute `Processor.Factory` implementations to `IngestService` to extend transformation capabilities [server/src/main/java/org/opensearch/ingest/IngestService.java:151-152]().
- **IngestPipelineExecutor**: In stream-based ingestion, this component executes pipelines synchronously for polled messages before they hit the engine [server/src/main/java/org/opensearch/indices/pollingingest/IngestPipelineExecutor.java:125-131]().

### Pipeline Logic Flow

```mermaid
graph LR
    subgraph "IngestService [ingest Package]"
        Pipes["Map<String, PipelineHolder>"]
        Exec["executeBulkRequest()"]
    end
    
    subgraph "Pipeline [Pipeline.java]"
        Compound["CompoundProcessor"]
        Proc1["Processor A"]
        Proc2["Processor B"]
    end
    
    Exec --> Pipes
    Pipes --> Compound
    Compound --> Proc1
    Proc1 --> Proc2
```

**Sources:**
- [server/src/main/java/org/opensearch/ingest/IngestService.java:157-160]()
- [server/src/main/java/org/opensearch/ingest/Pipeline.java:30-40]()
- [server/src/main/java/org/opensearch/ingest/CompoundProcessor.java:30-35]()

For details, see [Ingest Pipelines and Processors](#6.2).

## Key Settings and Metadata

Ingestion behavior is governed by both cluster-level and index-level settings.

| Setting | Purpose |
|---------|---------|
| `cluster.ingest.max_number_processors` | Limits the number of processors per pipeline [server/src/main/java/org/opensearch/ingest/IngestService.java:128-135](). |
| `cluster.ingest.system_pipeline_enabled` | Enables or disables system-level ingest pipelines [server/src/main/java/org/opensearch/ingest/IngestService.java:138-145](). |
| `ingestion_source` | Configuration object in `IndexMetadata` defining source types and polling parameters [server/src/main/java/org/opensearch/cluster/metadata/IndexMetadata.java:105-106](). |

**Sources:**
- [server/src/main/java/org/opensearch/ingest/IngestService.java:128-145]()
- [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java:103-106]()
- [server/src/main/java/org/opensearch/indices/pollingingest/DefaultStreamPoller.java:141-160]()

---

