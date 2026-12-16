<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · extra page Message Processing and Batching · fetched 2026-11-19 -->

# Message Processing and Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/python/src/opik/api_objects/connection_resources.py](sdks/python/src/opik/api_objects/connection_resources.py)
- [sdks/python/src/opik/message_processing/data_loss.py](sdks/python/src/opik/message_processing/data_loss.py)
- [sdks/python/src/opik/message_processing/flush_reporter.py](sdks/python/src/opik/message_processing/flush_reporter.py)
- [sdks/python/src/opik/message_processing/payload_truncation.py](sdks/python/src/opik/message_processing/payload_truncation.py)
- [sdks/python/src/opik/message_processing/processors/attachments_extraction_processor.py](sdks/python/src/opik/message_processing/processors/attachments_extraction_processor.py)
- [sdks/python/src/opik/message_processing/processors/message_processors_chain.py](sdks/python/src/opik/message_processing/processors/message_processors_chain.py)
- [sdks/python/src/opik/message_processing/processors/online_message_processor.py](sdks/python/src/opik/message_processing/processors/online_message_processor.py)
- [sdks/python/src/opik/message_processing/queue_consumer.py](sdks/python/src/opik/message_processing/queue_consumer.py)
- [sdks/python/src/opik/message_processing/streamer.py](sdks/python/src/opik/message_processing/streamer.py)
- [sdks/python/src/opik/message_processing/streamer_constructors.py](sdks/python/src/opik/message_processing/streamer_constructors.py)
- [sdks/python/src/opik/rate_limit/rate_limit.py](sdks/python/src/opik/rate_limit/rate_limit.py)
- [sdks/python/src/opik/url_helpers.py](sdks/python/src/opik/url_helpers.py)
- [sdks/python/tests/unit/api_objects/test_connection_resource_manager.py](sdks/python/tests/unit/api_objects/test_connection_resource_manager.py)
- [sdks/python/tests/unit/evaluation/conftest.py](sdks/python/tests/unit/evaluation/conftest.py)
- [sdks/python/tests/unit/message_processing/processors/test_opik_message_processor_replay.py](sdks/python/tests/unit/message_processing/processors/test_opik_message_processor_replay.py)
- [sdks/python/tests/unit/message_processing/processors/test_opik_message_processor_unauthorized_message_type.py](sdks/python/tests/unit/message_processing/processors/test_opik_message_processor_unauthorized_message_type.py)
- [sdks/python/tests/unit/message_processing/test_dynamic_rate_limiting.py](sdks/python/tests/unit/message_processing/test_dynamic_rate_limiting.py)
- [sdks/python/tests/unit/message_processing/test_payload_truncation.py](sdks/python/tests/unit/message_processing/test_payload_truncation.py)
- [sdks/python/tests/unit/message_processing/test_replay_on_shutdown.py](sdks/python/tests/unit/message_processing/test_replay_on_shutdown.py)
- [sdks/python/tests/unit/message_processing/test_uploads_streaming.py](sdks/python/tests/unit/message_processing/test_uploads_streaming.py)
- [sdks/python/tests/unit/rate_limit/test_rate_limit.py](sdks/python/tests/unit/rate_limit/test_rate_limit.py)
- [sdks/python/tests/unit/test_url_helpers.py](sdks/python/tests/unit/test_url_helpers.py)

</details>



## Purpose and Scope

This document describes the asynchronous message processing pipeline in the Opik Python SDK, which enables non-blocking observability operations. The pipeline processes traces, spans, feedback scores, and other observability data in the background without blocking user code execution.

**Scope:** This page covers the internal message processing system used for observability operations (trace/span/feedback logging). Resource management operations such as creating datasets, experiments, or prompts bypass this asynchronous system and use direct synchronous REST API calls.

**Sources:** [sdks/python/src/opik/message_processing/streamer.py:20-83](), [sdks/python/src/opik/message_processing/processors/online_message_processor.py:33-149]()

---

## Message Types

The SDK defines a hierarchy of message types that represent operations to be performed on the backend. All messages inherit from `BaseMessage` [sdks/python/src/opik/message_processing/messages.py:48-55]().

### Core Message Classes

| Message Type | Purpose | Supports Batching |
|--------------|---------|-------------------|
| `CreateTraceMessage` | Create a new trace [sdks/python/src/opik/message_processing/messages.py:76-90]() | Yes (batched into `CreateTraceBatchMessage`) |
| `CreateSpanMessage` | Create a new span [sdks/python/src/opik/message_processing/messages.py:147-167]() | Yes (batched into `CreateSpansBatchMessage`) |
| `UpdateTraceMessage` | Update existing trace [sdks/python/src/opik/message_processing/messages.py:111-128]() | No |
| `UpdateSpanMessage` | Update existing span [sdks/python/src/opik/message_processing/messages.py:189-209]() | No |
| `AddTraceFeedbackScoresBatchMessage` | Log feedback scores for traces | Yes [sdks/python/src/opik/message_processing/batching/batchers.py:135-147]() |
| `AddSpanFeedbackScoresBatchMessage` | Log feedback scores for spans | Yes [sdks/python/src/opik/message_processing/batching/batchers.py:121-133]() |
| `GuardrailBatchMessage` | Log guardrail validation results | Yes [sdks/python/src/opik/message_processing/batching/batchers.py:163-176]() |
| `CreateExperimentItemsBatchMessage` | Create experiment items | Yes [sdks/python/src/opik/message_processing/batching/batchers.py:181-190]() |
| `CreateAttachmentMessage` | Handle file attachments / uploads | No [sdks/python/src/opik/message_processing/processors/online_message_processor.py:75]() |

### BaseMessage Structure

All messages include:
- `delivery_time`: Timestamp for rate-limiting and retry logic [sdks/python/src/opik/message_processing/messages.py:50]().
- `delivery_attempts`: Retry counter [sdks/python/src/opik/message_processing/messages.py:51]().
- `as_payload_dict()`: Method to convert message to API request payload, stripping internal metadata [sdks/python/src/opik/message_processing/messages.py:56-69]().

**Sources:** [sdks/python/src/opik/message_processing/messages.py:48-209]()

---

## Architecture Overview

The message processing system consists of four main components that work together to provide asynchronous, batched communication with the backend.

### Code Entity Relationship Diagram

```mermaid
graph TB
    UserCode["User Code<br/>@opik.track or<br/>client.trace()"]
    Streamer["streamer.Streamer"]
    BatchMgr["batch_manager.BatchManager"]
    Queue["message_queue.MessageQueue"]
    Consumers["queue_consumer.QueueConsumer<br/>Background Threads"]
    Processor["online_message_processor.OpikMessageProcessor"]
    RestClient["rest_api_client.OpikApi"]
    
    UserCode -->|"put(message)"| Streamer
    Streamer -->|"Check if batchable"| BatchMgr
    BatchMgr -->|"Accumulate & batch"| BatchMgr
    BatchMgr -->|"Flush batches via queue.put"| Queue
    Streamer -->|"Non-batchable messages"| Queue
    Queue -->|"Pull messages"| Consumers
    Consumers -->|"process(message)"| Processor
    Processor -->|"HTTP requests"| RestClient
```

**Key Design Principles:**
1. **Non-blocking:** User code returns immediately after a message is placed into the `Streamer` [sdks/python/src/opik/message_processing/streamer.py:52-77]().
2. **Background processing:** Background `QueueConsumer` threads handle all network I/O and processing [sdks/python/src/opik/message_processing/streamer.py:32-42](), [sdks/python/src/opik/message_processing/queue_consumer.py:17-34]().
3. **Intelligent batching:** Messages are accumulated and sent in batches based on time or size to optimize throughput [sdks/python/src/opik/message_processing/batching/batch_manager_constuctors.py:22-83]().
4. **Data Anonymization and Preprocessing:** Attachments and payloads are processed before being enqueued [sdks/python/src/opik/message_processing/streamer.py:58-67]().

**Sources:** [sdks/python/src/opik/message_processing/streamer.py:20-83](), [sdks/python/src/opik/message_processing/batching/batchers.py:10-82](), [sdks/python/src/opik/message_processing/queue_consumer.py:17-56]()

---

## Streamer Component

The `Streamer` is the entry point for all asynchronous operations. It manages the lifecycle of messages from the user-facing client to the background processing workers [sdks/python/src/opik/message_processing/streamer.py:20-47]().

### Initialization

The streamer is constructed via factory functions [sdks/python/src/opik/message_processing/streamer_constructors.py:1-83](). It initializes the `AttachmentsPreprocessor`, `BatchingPreprocessor`, `MessageQueue`, and coordinates background consumer threads [sdks/python/src/opik/message_processing/streamer.py:20-47]().

### Batching Decision Logic

The streamer determines if a message should be handled by a batcher or sent directly to the queue:

```mermaid
graph TD
    Start["put(message)"] --> Attachments["attachments_preprocessor.preprocess(message)"]
    Attachments --> BatchCheck{"batch_preprocessor.preprocess(message)"}
    BatchCheck -->|Returns None| Done["Message batched in BatchManager"]
    BatchCheck -->|Returns Message| Queue["MessageQueue.put(message)"]
    Queue --> Done
```

**Sources:** [sdks/python/src/opik/message_processing/streamer.py:52-82](), [sdks/python/src/opik/message_processing/streamer_constructors.py:1-83]()

---

## BatchManager and Batchers

The `BatchManager` coordinates multiple `BaseBatcher` instances and uses a `FlushingThread` to periodically flush data [sdks/python/src/opik/message_processing/batching/batch_manager_constuctors.py:22-83]().

### BatchManager Architecture

```mermaid
graph TB
    BatchMgr["batch_manager.BatchManager"]
    FlushThread["flushing_thread.FlushingThread<br/>(daemon thread)"]
    SpanBatcher["batchers.CreateSpanMessageBatcher"]
    TraceBatcher["batchers.CreateTraceMessageBatcher"]
    FeedbackBatcher["batchers.AddSpanFeedbackScoresBatchMessageBatcher"]
    
    BatchMgr -->|"manages"| FlushThread
    BatchMgr -->|"owns"| SpanBatcher
    BatchMgr -->|"owns"| TraceBatcher
    BatchMgr -->|"owns"| FeedbackBatcher
    
    FlushThread -.->|"periodically calls<br/>flush_ready()"| BatchMgr
    BatchMgr -.->|"calls flush() on ready batchers"| SpanBatcher
    BatchMgr -.->|"calls flush() on ready batchers"| TraceBatcher
```

### Batcher Configuration

Each batcher is configured with specific flush intervals and maximum batch sizes [sdks/python/src/opik/message_processing/batching/batch_manager_constuctors.py:6-20]():

| Batcher | Flush Interval | Max Batch Size | Message Type |
|---------|----------------|----------------|--------------|
| `CreateSpanMessageBatcher` | 2.0s | 1000 | `CreateSpanMessage` |
| `CreateTraceMessageBatcher` | 2.0s | 1000 | `CreateTraceMessage` |
| `AddSpanFeedbackScoresBatchMessageBatcher` | 1.0s | 1000 | `AddSpanFeedbackScoresBatchMessage` |
| `CreateExperimentItemsBatchMessageBatcher` | 3.0s | 1000 | `CreateExperimentItemsBatchMessage` |

**Sources:** [sdks/python/src/opik/message_processing/batching/batch_manager_constuctors.py:6-83]()

### Batcher Lifecycle

A batcher flushes when:
1. **Size threshold:** The number of accumulated messages reaches `max_batch_size` [sdks/python/src/opik/message_processing/batching/batchers.py:108-116]().
2. **Time threshold:** The `FlushingThread` triggers a flush based on `flush_interval_seconds` [sdks/python/src/opik/message_processing/batching/batch_manager_constuctors.py:22-83]().
3. **Memory limit:** The sequence splitter ensures that individual batches do not exceed memory limits [sdks/python/src/opik/message_processing/batching/batchers.py:28-31]().

**Sources:** [sdks/python/src/opik/message_processing/batching/batchers.py:10-190](), [sdks/python/src/opik/message_processing/batching/batch_manager_constuctors.py:22-83]()

---

## Attachment Upload and Preprocessing

The `AttachmentsPreprocessor` intercepts messages containing file attachments, extracts files, registers `CreateAttachmentMessage` objects, and coordinates with `FileUploadManager` to upload binaries asynchronously [sdks/python/src/opik/file_upload/upload_manager.py:1-120](), [sdks/python/tests/unit/message_processing/test_uploads_streaming.py:16-96]().

**Sources:** [sdks/python/src/opik/file_upload/upload_manager.py:1-120](), [sdks/python/tests/unit/message_processing/test_uploads_streaming.py:16-96]()

---

## Testing and Emulation

To facilitate testing without a live backend, the SDK provides an emulator message processor and test doubles.

### Emulator Architecture

```mermaid
graph LR
    subgraph SDK_Testing
        Processor["BackendEmulatorMessageProcessor"]
        TraceTree["TraceModel Tree"]
        SpanTree["SpanModel Tree"]
    end
    
    Messages["Messages"] --> Processor
    Processor -->|"builds"| TraceTree
    TraceTree -->|"contains"| SpanTree
```

The emulator acts as a stand-in for the real backend, collecting all logged messages for assertions in tests [sdks/python/tests/testlib/backend_emulator_message_processor.py:12-160]().

**Sources:** [sdks/python/tests/testlib/backend_emulator_message_processor.py:12-160](), [sdks/python/tests/unit/message_processing/test_message_streaming.py:37-81]()

---

## Flush and Shutdown Mechanism

The flush mechanism ensures all data is sent before the application exits or the client is closed [sdks/python/src/opik/message_processing/streamer.py:84-157](), [sdks/python/src/opik/api_objects/connection_resources.py:81-111]().

1. **Force batch flush:** `BatchManager.flush()` forces all batchers to push their accumulated data to the `MessageQueue`.
2. **Wait for queue:** The `Streamer.flush()` method waits for background consumers to finish processing queued messages [sdks/python/src/opik/message_processing/streamer.py:84-135]().
3. **Drain to Processors:** Ensures messages reach local consumers before application termination [sdks/python/src/opik/message_processing/streamer.py:158-167]().
4. **Shutdown:** During `Streamer.close()`, the streamer signals a drain, stops preprocessors, and joins background threads [sdks/python/src/opik/message_processing/streamer.py:84-157]().

**Sources:** [sdks/python/src/opik/message_processing/streamer.py:84-170](), [sdks/python/src/opik/api_objects/connection_resources.py:81-111]()

---

