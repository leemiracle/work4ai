<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 7 Queue & Worker System · fetched 2026-11-13 -->

# Queue & Worker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/datadog-query-recipes/references/queue-consumers.md](.agents/skills/datadog-query-recipes/references/queue-consumers.md)
- [worker/src/__tests__/workerManager.test.ts](worker/src/__tests__/workerManager.test.ts)
- [worker/src/__tests__/workerManagerMetrics.test.ts](worker/src/__tests__/workerManagerMetrics.test.ts)
- [worker/src/features/queue-metrics-runner/index.test.ts](worker/src/features/queue-metrics-runner/index.test.ts)
- [worker/src/features/queue-metrics-runner/index.ts](worker/src/features/queue-metrics-runner/index.ts)
- [worker/src/queues/workerManager.ts](worker/src/queues/workerManager.ts)
- [worker/src/services/ClickhouseWriter/ClickhouseWriter.unit.test.ts](worker/src/services/ClickhouseWriter/ClickhouseWriter.unit.test.ts)
- [worker/src/services/ClickhouseWriter/index.ts](worker/src/services/ClickhouseWriter/index.ts)
- [worker/src/services/ClickhouseWriter/jsonRecords.ts](worker/src/services/ClickhouseWriter/jsonRecords.ts)
- [worker/src/services/ClickhouseWriter/types.ts](worker/src/services/ClickhouseWriter/types.ts)
- [worker/src/services/ClickhouseWriter/writeStrategies.ts](worker/src/services/ClickhouseWriter/writeStrategies.ts)

</details>



## Purpose and scope

The queue and worker system runs background work through BullMQ workers, with Redis connection options supplied when workers and queues are created. `WorkerManager` registers workers and wraps processors with queue metrics and project-aware context; processors perform the work, which can include buffering writes to ClickHouse. [worker/src/queues/workerManager.ts:1-20](), [packages/shared/src/server/redis/traceUpsert.ts:1-6](), [worker/src/services/ClickhouseWriter/index.ts:45-95]()

This page gives a high-level map of the system. For implementation details, see [Queue Architecture](#7.1), [Worker Manager](#7.2), [Queue Processors](#7.3), [Error Handling & Retries](#7.4), [Background Services](#7.5), and [Scheduled Jobs](#7.6).

Sources: [worker/src/queues/workerManager.ts:1-20](), [packages/shared/src/server/redis/traceUpsert.ts:1-6](), [worker/src/services/ClickhouseWriter/index.ts:45-95]()

## 7.1. Queue Architecture

Queue producers and consumers use BullMQ queue names to address work, and queue construction uses Redis-specific options. For example, `TraceUpsertQueue` derives shard names from configuration and can select a shard using a sharding key; its default job options include retry attempts, a delay, and exponential backoff. Other queues like `IngestionQueue` and `SecondaryIngestionQueue` also support sharding based on `projectId-eventBodyId` [packages/shared/src/server/redis/ingestionQueue.ts:36-52](). `CloudUsageMeteringQueue` and `CoreDataS3ExportQueue` are examples of non-sharded queues [packages/shared/src/server/redis/cloudUsageMeteringQueue.ts:8-11](), [packages/shared/src/server/redis/coreDataS3ExportQueue.ts:8-11](). For queue types, naming conventions, and Redis configuration, see [Queue Architecture](#7.1). [packages/shared/src/server/redis/traceUpsert.ts:8-19](), [packages/shared/src/server/redis/traceUpsert.ts:36-77]()

**Diagram: Queue names and worker registration**

```mermaid
flowchart LR
    Producer["Queue producer"] -->|"BullMQ queue name"| Redis["Redis queue state"]
    Redis -->|"queueName"| Register["WorkerManager.register"]
    Register -->|"processor"| Processor["Queue processor"]
    Processor -->|"optional buffered writes"| Writer["ClickhouseWriter"]
```

Sources: [packages/shared/src/server/redis/traceUpsert.ts:1-6](), [packages/shared/src/server/redis/traceUpsert.ts:41-77](), [worker/src/queues/workerManager.ts:165-190](), [worker/src/services/ClickhouseWriter/index.ts:45-95](), [packages/shared/src/server/redis/ingestionQueue.ts:36-52](), [packages/shared/src/server/redis/cloudUsageMeteringQueue.ts:8-11](), [packages/shared/src/server/redis/coreDataS3ExportQueue.ts:8-11]()

## 7.2. Worker Manager

`WorkerManager` keeps a process-local registry of BullMQ workers. Its `register` method creates a worker with Redis options, wraps the processor for metrics, and attaches activity and failure handlers. The manager also exposes worker lookup and registration methods and can close registered workers. For lifecycle and instrumentation details, see [Worker Manager](#7.2). [worker/src/queues/workerManager.ts:22-23](), [worker/src/queues/workerManager.ts:100-147](), [worker/src/queues/workerManager.ts:150-193]()

The wrapper records request, wait-time, and processing-time metrics, and runs the processor with project and ClickHouse route context where a project ID is available. The separate `ClickhouseWriter` service buffers table records and flushes them periodically; its JSON and native writer instances have distinct singleton accessors. [worker/src/queues/workerManager.ts:25-43](), [worker/src/queues/workerManager.ts:100-147](), [worker/src/services/ClickhouseWriter/index.ts:45-95](), [worker/src/services/ClickhouseWriter/index.ts:99-131]()

**Diagram: Worker registration to processing and buffered writes**

```mermaid
flowchart LR
    QueueName["QueueName"] --> Register["WorkerManager.register"]
    Register --> Wrapper["WorkerManager.metricWrapper"]
    Wrapper --> Processor["BullMQ Processor"]
    Wrapper --> Metrics["recordIncrement and recordDistribution"]
    Wrapper --> Context["contextWithLangfuseProps"]
    Processor --> Writer["ClickhouseWriter.addToQueue"]
    Writer --> Flush["ClickhouseWriter.flushAll"]
```

Sources: [worker/src/queues/workerManager.ts:45-61](), [worker/src/queues/workerManager.ts:100-147](), [worker/src/queues/workerManager.ts:165-190](), [worker/src/services/ClickhouseWriter/index.ts:45-95](), [worker/src/services/ClickhouseWriter/index.ts:175-200]()

## 7.3. Queue Processors

Processors contain job-specific behavior, while `WorkerManager` supplies a common execution wrapper and worker event handling. The visible queue definitions include trace upsert; the worker-side code also contains a core-data S3 export processor that obtains a `StorageService` client from `StorageServiceFactory`. This processor maps various Prisma models like `User`, `JobConfiguration`, `EvaluationRule`, `EvaluatorVersion`, `DashboardWidget`, and `Dashboard` to a format suitable for export, ensuring sensitive data like passwords are excluded and data types are consistent. [worker/src/queues/coreDataS3ExportQueue.ts:49-195](). Other processor families are covered in [Queue Processors](#7.3). [worker/src/queues/workerManager.ts:100-147](), [packages/shared/src/server/redis/traceUpsert.ts:8-19](), [worker/src/queues/coreDataS3ExportQueue.ts:1-38]()

Sources: [worker/src/queues/workerManager.ts:100-147](), [packages/shared/src/server/redis/traceUpsert.ts:8-19](), [worker/src/queues/coreDataS3ExportQueue.ts:1-38](), [worker/src/queues/coreDataS3ExportQueue.ts:49-195]()

## 7.4. Error Handling & Retries

Retry behavior can be configured through BullMQ job options. The trace-upsert queue sets an attempt limit and exponential backoff [packages/shared/src/server/redis/traceUpsert.ts:62-77](); the worker manager classifies job failures and logs them, while tracking failure-related worker events [worker/src/queues/workerManager.ts:19-20](), [worker/src/queues/workerManager.ts:211-217](). BullMQ queue options also include settings for `removeOnComplete` and `removeOnFail` to manage job lifecycle in Redis [packages/shared/src/server/redis/batchExport.ts:23-26](). For retry policies, failure classification, health endpoints, and dead-letter handling, see [Error Handling & Retries](#7.4).

Sources: [packages/shared/src/server/redis/traceUpsert.ts:62-77](), [worker/src/queues/workerManager.ts:19-20](), [worker/src/queues/workerManager.ts:211-217](), [packages/shared/src/server/redis/batchExport.ts:23-26]()

## 7.5. Background Services

Background processing includes services that support queue consumers rather than representing a single queue processor. `ClickhouseWriter` maintains per-table buffers, flushes them on an interval, and drains active flushes during shutdown. Other background services include data retention, media cleaners, project deletion, and caches. For example, `EventPropagationQueue` ensures sequential partition processing by enforcing a global concurrency of 1 [packages/shared/src/server/redis/eventPropagationQueue.ts:38-44](). For other background services—including migrations, retention, cleaners, project deletion, and caches—see [Background Services](#7.5). [worker/src/services/ClickhouseWriter/index.ts:45-95](), [worker/src/services/ClickhouseWriter/index.ts:142-173]()

Sources: [worker/src/services/ClickhouseWriter/index.ts:45-95](), [worker/src/services/ClickhouseWriter/index.ts:142-173](), [packages/shared/src/server/redis/eventPropagationQueue.ts:38-44]()

## 7.6. Scheduled Jobs

Scheduled jobs are managed through recurring jobs added to specific queues. For instance, `CloudUsageMeteringQueue` schedules a recurring job to run every hour at minute 5 (`5 * * * *`) and also enqueues a bootstrap job on startup [packages/shared/src/server/redis/cloudUsageMeteringQueue.ts:43-71](). `CoreDataS3ExportQueue` schedules a daily export at 3:15 AM (`15 3 * * *`) [packages/shared/src/server/redis/coreDataS3ExportQueue.ts:46-47](). `BlobStorageIntegrationQueue` runs every 20 minutes (`*/20 * * * *`) [packages/shared/src/server/redis/blobStorageIntegrationQueue.ts:41-42](), and `MeteringDataPostgresExportQueue` runs daily at 2:30 AM UTC (`30 2 * * *`) [packages/shared/src/server/redis/meteringDataPostgresExportQueue.ts:46-47](). The dedicated child page covers periodic tasks, including metering, exports, integrations, and monitor scheduling. For those details, see [Scheduled Jobs](#7.6).

Sources: [worker/src/queues/workerManager.ts:1-20](), [packages/shared/src/server/redis/cloudUsageMeteringQueue.ts:43-71](), [packages/shared/src/server/redis/coreDataS3ExportQueue.ts:46-47](), [packages/shared/src/server/redis/blobStorageIntegrationQueue.ts:41-42](), [packages/shared/src/server/redis/meteringDataPostgresExportQueue.ts:46-47]()

## Queue concepts mapped to code

The diagram associates system concepts with concrete code entities to make the main navigation points searchable. Queue construction and sharding are represented by `TraceUpsertQueue`; worker registration and execution instrumentation by `WorkerManager`; and buffered database writes by `ClickhouseWriter`. [packages/shared/src/server/redis/traceUpsert.ts:8-19](), [worker/src/queues/workerManager.ts:22-23](), [worker/src/services/ClickhouseWriter/index.ts:45-62]()

**Diagram: Queue concepts and code entities**

```mermaid
flowchart TD
    QueueArchitecture["Queue architecture"] --> TraceUpsertQueue["TraceUpsertQueue"]
    TraceUpsertQueue --> GetShardNames["TraceUpsertQueue.getShardNames"]
    TraceUpsertQueue --> GetInstance["TraceUpsertQueue.getInstance"]
    WorkerLifecycle["Worker lifecycle"] --> WorkerManager["WorkerManager"]
    WorkerManager --> Register["WorkerManager.register"]
    WorkerManager --> MetricWrapper["WorkerManager.metricWrapper"]
    BufferedClickHouseWrites["Buffered ClickHouse writes"] --> ClickhouseWriter["ClickhouseWriter"]
    ClickhouseWriter --> FlushAll["ClickhouseWriter.flushAll"]
    ClickhouseWriter --> ShutdownAll["ClickhouseWriter.shutdownAll"]
```

Sources: [packages/shared/src/server/redis/traceUpsert.ts:8-19](), [packages/shared/src/server/redis/traceUpsert.ts:41-86](), [worker/src/queues/workerManager.ts:22-23](), [worker/src/queues/workerManager.ts:100-147](), [worker/src/queues/workerManager.ts:165-190](), [worker/src/services/ClickhouseWriter/index.ts:45-62](), [worker/src/services/ClickhouseWriter/index.ts:132-173]()

---

