<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 8 Asynchronous Processing · fetched 2026-11-16 -->

# Asynchronous Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mirix/queue/__init__.py](mirix/queue/__init__.py)
- [mirix/queue/config.py](mirix/queue/config.py)
- [mirix/queue/kafka_queue.py](mirix/queue/kafka_queue.py)
- [mirix/queue/manager.py](mirix/queue/manager.py)
- [mirix/queue/memory_queue.py](mirix/queue/memory_queue.py)
- [mirix/queue/queue_util.py](mirix/queue/queue_util.py)
- [mirix/queue/worker.py](mirix/queue/worker.py)
- [mirix/settings.py](mirix/settings.py)
- [tests/test_credit_system.py](tests/test_credit_system.py)

</details>



## Purpose and Scope

This document describes MIRIX's asynchronous processing system, which enables non-blocking memory operations through a queue-based architecture. When clients send messages to the REST API for memory addition, the system immediately returns a `202 Accepted` response while processing the memory updates in background worker threads.

The asynchronous system decouples API response time from memory processing latency, allowing high-throughput message ingestion while maintaining per-user message ordering guarantees. This is critical for MIRIX's ability to handle multiple concurrent users and scale horizontally.

For detailed information about specific subsystems:
- Queue implementations and configuration: see [Queue System Architecture](#8.1)
- Worker thread implementation and message processing: see [Message Processing Workers](#8.2)
- Job status tracking and debugging: see [Memory Traces and Monitoring](#8.3)

**Sources:** [mirix/queue/__init__.py:1-27](), [mirix/queue/manager.py:1-9]()

## System Architecture

The asynchronous processing system consists of four main components that work together to enable non-blocking memory operations:

```mermaid
graph TB
    subgraph "REST API Layer"
        AddAPI["POST /memory/add<br/>FastAPI endpoint"]
    end
    
    subgraph "Queue Layer"
        QueueMgr["QueueManager<br/>Singleton lifecycle manager"]
        QueueImpl["QueueInterface<br/>MemoryQueue | PartitionedMemoryQueue | KafkaQueue"]
    end
    
    subgraph "Worker Layer"
        Worker1["QueueWorker<br/>partition=0<br/>daemon thread"]
        Worker2["QueueWorker<br/>partition=1<br/>daemon thread"]
        WorkerN["QueueWorker<br/>partition=N-1<br/>daemon thread"]
    end
    
    subgraph "Processing Layer"
        Server["SyncServer<br/>send_messages()"]
        MetaAgent["MetaAgent<br/>Memory orchestration"]
    end
    
    subgraph "Tracing Layer"
        TraceCreate["create_trace()<br/>status='queued'"]
        TraceUpdate["mark_started()<br/>mark_completed()"]
        TraceTable[("memory_queue_traces<br/>PostgreSQL table")]
    end
    
    AddAPI -->|"1. create_trace()"| TraceCreate
    TraceCreate --> TraceTable
    AddAPI -->|"2. put_messages()"| QueueMgr
    QueueMgr -->|"routes by user_id hash"| QueueImpl
    
    QueueImpl -->|"partition 0"| Worker1
    QueueImpl -->|"partition 1"| Worker2
    QueueImpl -->|"partition N-1"| WorkerN
    
    Worker1 -->|"mark_started()"| TraceUpdate
    Worker2 -->|"mark_started()"| TraceUpdate
    WorkerN -->|"mark_started()"| TraceUpdate
    
    TraceUpdate --> TraceTable
    
    Worker1 -->|"3. _process_message()"| Server
    Worker2 -->|"3. _process_message()"| Server
    WorkerN -->|"3. _process_message()"| Server
    
    Server --> MetaAgent
    
    MetaAgent -->|"4. mark_completed()"| TraceUpdate
    
    AddAPI -.->|"returns immediately<br/>202 Accepted + trace_id"| Client["Client<br/>polls GET /memory/queue-traces/{id}"]
```

**Key Components:**

| Component | File | Description |
|-----------|------|-------------|
| `QueueManager` | [mirix/queue/manager.py:24-265]() | Singleton manager that initializes queue and workers during server startup |
| `QueueInterface` | [mirix/queue/queue_interface.py]() | Abstract interface implemented by all queue types |
| `MemoryQueue` | [mirix/queue/memory_queue.py:19-59]() | Single-partition in-memory queue using Python's `queue.Queue` |
| `PartitionedMemoryQueue` | [mirix/queue/memory_queue.py:61-201]() | Multi-partition in-memory queue for parallel processing |
| `KafkaQueue` | [mirix/queue/kafka_queue.py:15-156]() | Production-ready Kafka implementation with protobuf serialization |
| `QueueWorker` | [mirix/queue/worker.py:23-428]() | Background worker thread that consumes and processes messages |

**Sources:** [mirix/queue/manager.py:24-39](), [mirix/queue/__init__.py:1-27](), [mirix/queue/worker.py:23-53]()

## Queue Implementations

MIRIX supports three queue implementations, selected via the `QUEUE_TYPE` environment variable:

### MemoryQueue (Default)

The simplest implementation, suitable for single-worker deployments:

- Uses Python's thread-safe `queue.Queue` internally
- Single partition, single consumer
- No external dependencies
- Recommended for development and small deployments

**Configuration:**
```bash
export QUEUE_TYPE=memory
export MIRIX_MEMORY_QUEUE_NUM_WORKERS=1  # Single worker
```

**Sources:** [mirix/queue/memory_queue.py:19-59](), [mirix/queue/config.py:1-15]()

### PartitionedMemoryQueue

Multi-partition in-memory queue that simulates Kafka's partitioning behavior:

- Routes messages by `user_id` hash to ensure per-user ordering
- Supports parallel processing across multiple worker threads
- Each partition is consumed by exactly one worker
- Uses `hash(user_id) % num_partitions` for routing (same algorithm as Kafka)

**Configuration:**
```bash
export QUEUE_TYPE=memory
export MIRIX_MEMORY_QUEUE_NUM_WORKERS=8  # 8 partitions, 8 workers
```

**Partitioning Logic:**

The partition key is determined in this order:
1. `message.user_id` if present
2. `message.actor.id` (client ID) as fallback
3. `message.agent_id` as final fallback

This ensures all messages for the same user are processed serially by the same worker, preventing race conditions in memory updates.

**Sources:** [mirix/queue/memory_queue.py:61-201](), [mirix/queue/memory_queue.py:95-126]()

### KafkaQueue

Production-ready distributed queue using Apache Kafka:

- Protobuf serialization for efficient message encoding
- Partition key routing based on `user_id` (same as PartitionedMemoryQueue)
- Consumer group coordination for multi-instance deployments
- Horizontal scalability across multiple server instances
- Durable message persistence

**Configuration:**
```bash
export QUEUE_TYPE=kafka
export KAFKA_BOOTSTRAP_SERVERS=localhost:9092
export KAFKA_TOPIC=mirix-memory-queue
export KAFKA_GROUP_ID=mirix-workers
```

**Kafka Benefits:**
- Messages survive server restarts
- Multiple server instances can share workload via consumer groups
- Automatic partition rebalancing when workers join/leave
- Built-in at-least-once delivery guarantees

**Sources:** [mirix/queue/kafka_queue.py:15-156](), [mirix/queue/kafka_queue.py:87-121](), [mirix/queue/config.py:10-14]()

## Worker System

Workers are daemon threads that continuously consume messages from the queue and invoke `SyncServer.send_messages()` for processing.

### Worker Initialization

The `QueueManager` creates and starts workers during server initialization:

```mermaid
sequenceDiagram
    participant Lifespan as "FastAPI Lifespan"
    participant Init as "initialize_queue()"
    participant Manager as "QueueManager"
    participant Workers as "QueueWorker threads"
    
    Lifespan->>Init: server instance + num_workers
    Init->>Manager: initialize(server, num_workers)
    
    alt num_workers == 1
        Manager->>Manager: _create_queue() → MemoryQueue
        Manager->>Workers: Create 1 worker (no partition_id)
    else num_workers > 1
        Manager->>Manager: _create_queue() → PartitionedMemoryQueue(num_workers)
        loop for partition_id in range(num_workers)
            Manager->>Workers: Create worker(partition_id)
        end
    end
    
    Manager->>Workers: worker.start() for all workers
    Workers->>Workers: Start daemon threads
    Workers->>Workers: Enter _consume_messages() loop
    
    Manager->>Manager: Register atexit.register(cleanup)
```

**Worker Configuration:**

| Setting | Environment Variable | Default | Description |
|---------|---------------------|---------|-------------|
| Number of workers | `MIRIX_MEMORY_QUEUE_NUM_WORKERS` | `1` | Only applies to memory queues; Kafka uses consumer groups |
| Worker threads | N/A | Daemon threads | Automatically terminated when main process exits |

**Sources:** [mirix/queue/manager.py:41-152](), [mirix/queue/__init__.py:44-71](), [mirix/settings.py:233-236]()

### Message Consumption Loop

Each worker runs `_consume_messages()` in a daemon thread:

```mermaid
flowchart TD
    Start["Worker thread starts<br/>_consume_messages()"] --> CheckRunning{"_running == True?"}
    CheckRunning -->|No| Exit["Thread exits"]
    CheckRunning -->|Yes| GetMsg["queue.get(timeout=1.0)<br/>or get_from_partition(partition_id)"]
    
    GetMsg -->|Empty/Timeout| CheckRunning
    GetMsg -->|QueueMessage| Convert["Convert protobuf to Pydantic:<br/>- actor (Client)<br/>- input_messages (MessageCreate[])"]
    
    Convert --> ResolveUser["Resolve or auto-create User<br/>from user_id"]
    ResolveUser --> MarkStarted["mark_started(trace_id)"]
    MarkStarted --> Process["server.send_messages(<br/>actor, agent_id, input_messages,<br/>user, filter_tags)"]
    
    Process -->|Success| Aggregate["aggregate_memory_update_counts()"]
    Process -->|Exception| LogError["Log error message"]
    
    Aggregate --> MarkComplete["mark_completed(<br/>success, error_message, counts)"]
    LogError --> MarkComplete
    
    MarkComplete --> CheckRunning
```

**Key Responsibilities:**

1. **Protobuf → Pydantic Conversion:** [mirix/queue/worker.py:55-156]()
   - `_convert_proto_user_to_pydantic()` converts actor
   - `_convert_proto_message_to_pydantic()` converts messages

2. **User Resolution:** [mirix/queue/worker.py:230-270]()
   - Auto-creates missing users with client's organization
   - Falls back to admin user if creation fails

3. **Trace Management:** [mirix/queue/worker.py:203-204](), [mirix/queue/worker.py:216-217](), [mirix/queue/worker.py:321-331]()
   - Sets trace context via `set_queue_trace_id()`
   - Updates status: `queued` → `processing` → `completed`

4. **Server Invocation:** [mirix/queue/worker.py:291-300]()
   - Calls `server.send_messages()` with actor and user
   - Returns `UsageStatistics` for cost tracking

**Sources:** [mirix/queue/worker.py:333-375](), [mirix/queue/worker.py:169-332]()

## Message Flow

This diagram shows the complete lifecycle of a memory addition request:

```mermaid
sequenceDiagram
    participant Client as "MirixClient<br/>SDK"
    participant API as "POST /memory/add<br/>REST endpoint"
    participant Util as "put_messages()<br/>queue_util.py"
    participant TraceMgr as "MemoryQueueTraceManager"
    participant Queue as "QueueInterface"
    participant Worker as "QueueWorker<br/>daemon thread"
    participant Server as "SyncServer"
    participant Meta as "MetaAgent"
    
    Client->>API: POST /memory/add<br/>{messages, user_id, filter_tags}
    
    Note over API: Synchronous Phase
    API->>TraceMgr: create_trace(actor, agent_id, user_id)
    TraceMgr-->>API: trace_id
    
    API->>Util: put_messages(actor, agent_id, messages)
    Util->>Util: Convert Pydantic → Protobuf<br/>Add trace_id to filter_tags
    Util->>Queue: put(QueueMessage)
    Queue->>Queue: Route to partition<br/>hash(user_id) % num_partitions
    Queue-->>Util: Enqueued
    Util-->>API: trace_id
    API-->>Client: 202 Accepted {trace_id}
    
    Note over Worker,Meta: Asynchronous Phase
    Worker->>Queue: get_from_partition(partition_id)
    Queue-->>Worker: QueueMessage
    
    Worker->>Worker: Extract trace_id from filter_tags
    Worker->>TraceMgr: mark_started(trace_id)
    
    Worker->>Worker: Convert Protobuf → Pydantic
    Worker->>Worker: Resolve/create User from user_id
    
    Worker->>Server: send_messages(actor, agent_id,<br/>messages, user, filter_tags)
    Server->>Meta: step(messages)
    Meta->>Meta: Process memory updates
    Meta-->>Server: Updated agent state
    Server-->>Worker: UsageStatistics
    
    Worker->>TraceMgr: aggregate_memory_update_counts(trace_id)
    Worker->>TraceMgr: mark_completed(trace_id, success=True)
    
    Note over Client: Client polls for status
    Client->>API: GET /memory/queue-traces/{trace_id}
    API-->>Client: {status: "completed", counts: {...}}
```

**Message Structure:**

The `QueueMessage` protobuf contains:
- `actor` (User proto): Client performing the action
- `agent_id` (string): Target agent ID
- `input_messages` (MessageCreate[]): List of messages to process
- `user_id` (string): End-user identifier for partitioning
- `filter_tags` (map<string, string>): Includes `__queue_trace_id` for tracking
- `chaining` (bool): Enable/disable agent chaining
- `use_cache` (bool): Control Redis cache behavior
- `occurred_at` (string): ISO 8601 timestamp for episodic memory

**Sources:** [mirix/queue/queue_util.py:30-192](), [mirix/queue/worker.py:169-332](), [mirix/queue/message_pb2.py]()

## Partitioning and Parallelism

MIRIX's partitioning strategy ensures per-user ordering while enabling parallel processing across users:

### Partitioning Strategy

```mermaid
graph TB
    subgraph "Message Routing"
        Msg1["Message<br/>user_id='alice'"]
        Msg2["Message<br/>user_id='bob'"]
        Msg3["Message<br/>user_id='alice'"]
        Msg4["Message<br/>user_id='charlie'"]
    end
    
    subgraph "Hash Function"
        Hash["hash(user_id) % num_partitions"]
    end
    
    subgraph "Partitions (num_partitions=3)"
        P0["Partition 0<br/>Queue"]
        P1["Partition 1<br/>Queue"]
        P2["Partition 2<br/>Queue"]
    end
    
    subgraph "Workers (num_workers=3)"
        W0["Worker 0<br/>Thread"]
        W1["Worker 1<br/>Thread"]
        W2["Worker 2<br/>Thread"]
    end
    
    Msg1 --> Hash
    Msg2 --> Hash
    Msg3 --> Hash
    Msg4 --> Hash
    
    Hash -.->|"hash('alice') % 3 = 1"| P1
    Hash -.->|"hash('bob') % 3 = 2"| P2
    Hash -.->|"hash('alice') % 3 = 1"| P1
    Hash -.->|"hash('charlie') % 3 = 0"| P0
    
    P0 --> W0
    P1 --> W1
    P2 --> W2
    
    style P1 fill:#f9f9f9
```

**Guarantees:**

1. **Per-User Ordering:** All messages from `alice` go to Partition 1, processed serially by Worker 1
2. **Parallel Processing:** Messages from different users (`alice`, `bob`, `charlie`) are processed concurrently
3. **Load Distribution:** Hash function distributes users evenly across partitions
4. **Kafka Compatibility:** Uses same algorithm as Kafka's default partitioner

**Implementation:**

| Queue Type | Partition Key Extraction | Partition Calculation |
|------------|-------------------------|----------------------|
| `PartitionedMemoryQueue` | [mirix/queue/memory_queue.py:95-112]() | [mirix/queue/memory_queue.py:114-126]() |
| `KafkaQueue` | [mirix/queue/kafka_queue.py:104]() | Kafka's default partitioner |

**Sources:** [mirix/queue/memory_queue.py:61-145](), [mirix/queue/kafka_queue.py:87-121]()

### Scalability Configuration

**Single Worker (Development):**
```bash
export MIRIX_MEMORY_QUEUE_NUM_WORKERS=1
# Uses MemoryQueue (no partitioning)
# All messages processed serially
```

**Multiple Workers (Production):**
```bash
export MIRIX_MEMORY_QUEUE_NUM_WORKERS=8
# Uses PartitionedMemoryQueue with 8 partitions
# Up to 8x throughput (assuming even user distribution)
```

**Kafka (Distributed):**
```bash
export QUEUE_TYPE=kafka
export KAFKA_TOPIC=mirix-memory-queue
# Multiple server instances can share workload
# Kafka handles partition rebalancing automatically
```

**Performance Characteristics:**

| Configuration | Throughput | Latency | Use Case |
|--------------|-----------|---------|----------|
| 1 worker | Baseline | Lowest | Development, small deployments |
| N workers | N× baseline* | Low | Production, high user concurrency |
| Kafka | Elastic | Slightly higher | Multi-instance, enterprise |

*Assumes even user distribution across partitions

**Sources:** [mirix/queue/manager.py:79-90](), [mirix/settings.py:233-236]()

## Integration with REST API

The queue system is initialized during FastAPI server startup:

### Server Lifecycle

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Lifespan as "@asynccontextmanager<br/>lifespan()"
    participant SyncServer as "SyncServer"
    participant QueueInit as "initialize_queue()"
    participant Manager as "QueueManager"
    participant Workers as "QueueWorker[]"
    
    Main->>Lifespan: FastAPI startup
    Lifespan->>SyncServer: Initialize server
    SyncServer-->>Lifespan: server instance
    
    Lifespan->>QueueInit: initialize_queue(server, num_workers)
    QueueInit->>Manager: initialize(server, num_workers)
    
    alt num_workers from settings
        Manager->>Manager: num_workers = settings.memory_queue_num_workers
    else num_workers from parameter
        Manager->>Manager: num_workers = parameter
    end
    
    Manager->>Manager: _create_queue()
    Manager->>Workers: Create N QueueWorker instances
    Manager->>Workers: worker.start() × N
    Workers->>Workers: Daemon threads enter _consume_messages()
    
    Manager-->>QueueInit: Initialized
    QueueInit-->>Lifespan: Queue ready
    
    Note over Lifespan: Server runs...
    
    Main->>Lifespan: FastAPI shutdown
    Lifespan->>Manager: cleanup() (via atexit)
    Manager->>Workers: worker.stop() × N
    Workers->>Workers: Exit _consume_messages() loop
    Workers->>Workers: Join threads (timeout=5s)
    Manager->>Manager: Close queue resources
```

**Key Files:**

- FastAPI lifespan: [mirix/server/rest_api/app.py]()
- Server initialization: [mirix/server/server.py]()
- Queue initialization: [mirix/queue/__init__.py:44-71]()
- Manager lifecycle: [mirix/queue/manager.py:41-152](), [mirix/queue/manager.py:219-236]()

**Sources:** [mirix/queue/__init__.py:44-71](), [mirix/queue/manager.py:41-236]()

### API Endpoint Integration

The `/memory/add` endpoint uses `put_messages()` to enqueue work:

**Endpoint Flow:**
1. Client calls `POST /memory/add` with messages
2. Endpoint creates trace record: [mirix/queue/queue_util.py:68-78]()
3. Endpoint calls `put_messages()`: [mirix/queue/queue_util.py:30-192]()
4. Returns `202 Accepted` with `trace_id`
5. Client polls `GET /memory/queue-traces/{trace_id}` for status

**Example:**

```python
# Client-side (mirix-client)
response = client.add_memory(
    messages=[Message(role="user", content="...")],
    user_id="alice",
)
trace_id = response.trace_id  # e.g., "tr_abc123"

# Poll for completion
while True:
    status = client.get_queue_trace(trace_id)
    if status.status == "completed":
        print(f"Processed {status.memory_update_counts}")
        break
```

**Sources:** [mirix/queue/queue_util.py:30-192](), [mirix/server/rest_api/routers/memory.py]()

## Configuration Reference

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `QUEUE_TYPE` | string | `"memory"` | Queue implementation: `memory` or `kafka` |
| `MIRIX_MEMORY_QUEUE_NUM_WORKERS` | int | `1` | Number of worker threads (memory queue only) |
| `KAFKA_BOOTSTRAP_SERVERS` | string | `"localhost:9092"` | Kafka broker addresses |
| `KAFKA_TOPIC` | string | `"queue-sample-topic"` | Kafka topic name |
| `KAFKA_GROUP_ID` | string | `"queue-sample-consumer-group"` | Kafka consumer group ID |

**Configuration Precedence:**

1. `initialize_queue(num_workers=...)` parameter (highest)
2. `MIRIX_MEMORY_QUEUE_NUM_WORKERS` environment variable
3. Default value of `1` (lowest)

**Sources:** [mirix/queue/config.py:1-15](), [mirix/settings.py:233-236](), [mirix/queue/manager.py:79-86]()

---

