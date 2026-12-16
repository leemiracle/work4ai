<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 11 Monitoring and Dashboard · fetched 2026-11-18 -->

# Monitoring and Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/pages/dashboard/MemoryTraces.tsx](dashboard/src/pages/dashboard/MemoryTraces.tsx)
- [mirix/orm/memory_agent_trace.py](mirix/orm/memory_agent_trace.py)
- [mirix/orm/memory_queue_trace.py](mirix/orm/memory_queue_trace.py)
- [mirix/queue/queue_util.py](mirix/queue/queue_util.py)
- [mirix/queue/worker.py](mirix/queue/worker.py)
- [mirix/schemas/memory_queue_trace.py](mirix/schemas/memory_queue_trace.py)
- [mirix/services/memory_queue_trace_manager.py](mirix/services/memory_queue_trace_manager.py)
- [tests/test_credit_system.py](tests/test_credit_system.py)
- [tests/test_queue.py](tests/test_queue.py)

</details>



This page documents MIRIX's monitoring and observability infrastructure, including the memory trace system for tracking asynchronous queue processing and the React-based dashboard for visualizing agent execution. The trace system records the lifecycle of memory updates from queue submission through completion, capturing agent runs, tool calls, and memory operations. For information about the asynchronous queue processing itself, see [Asynchronous Processing](#8).

## Overview

MIRIX provides monitoring capabilities through:

1. **Memory Queue Traces**: Database-backed tracking of asynchronous memory processing jobs
2. **Memory Agent Traces**: Detailed execution logs for each agent run within a job
3. **Memory Agent Tool Calls**: Individual tool execution records with token usage and costs
4. **React Dashboard**: Web-based UI for viewing and debugging trace execution
5. **OpenTelemetry Integration**: Distributed tracing support for correlating operations

The monitoring system operates at three hierarchical levels:

| Level | Entity | Purpose |
|-------|--------|---------|
| 1 | `MemoryQueueTrace` | Top-level job submitted to queue |
| 2 | `MemoryAgentTrace` | Individual agent run (meta or sub-agent) |
| 3 | `MemoryAgentToolCall` | Single tool execution within agent run |

---

## Memory Trace Data Model

### Database Schema

The trace system uses three ORM models to capture the complete execution hierarchy:

```mermaid
erDiagram
    MemoryQueueTrace ||--o{ MemoryAgentTrace : "contains"
    MemoryAgentTrace ||--o{ MemoryAgentTrace : "parent-child"
    MemoryAgentTrace ||--o{ MemoryAgentToolCall : "contains"
    
    MemoryQueueTrace {
        string id PK "mqt-*"
        string organization_id
        string client_id
        string user_id
        string agent_id
        string status "queued|processing|completed|failed"
        datetime queued_at
        datetime started_at
        datetime completed_at
        datetime interrupt_requested_at
        string interrupt_reason
        int message_count
        bool success
        string error_message
        string meta_agent_output
        json triggered_memory_types
        json memory_update_counts
    }
    
    MemoryAgentTrace {
        string id PK "mat-*"
        string queue_trace_id FK
        string parent_trace_id FK
        string agent_id
        string agent_type
        string agent_name
        string status "running|completed|failed"
        datetime started_at
        datetime completed_at
        bool success
        string error_message
        json assistant_messages
        json triggered_memory_types
        json memory_update_counts
    }
    
    MemoryAgentToolCall {
        string id PK "mtc-*"
        string agent_trace_id FK
        string tool_call_id
        string function_name
        json function_args
        string llm_call_id
        int prompt_tokens
        int completion_tokens
        int cached_tokens
        int total_tokens
        float credit_cost
        string status
        datetime started_at
        datetime completed_at
        bool success
        string response_text
        string error_message
    }
```

**Sources**: [mirix/orm/memory_queue_trace.py:1-57](), [mirix/orm/memory_agent_trace.py:1-52]()

### Trace Lifecycle States

#### MemoryQueueTrace Status Flow

```mermaid
stateDiagram-v2
    [*] --> queued: create_trace()
    queued --> processing: mark_started()
    processing --> completed: mark_completed(success=True)
    processing --> failed: mark_completed(success=False)
    processing --> interrupted: request_interrupt()
    interrupted --> failed: mark_completed()
    completed --> [*]
    failed --> [*]
```

#### MemoryAgentTrace Status Flow

```mermaid
stateDiagram-v2
    [*] --> running: Agent.step() begins
    running --> completed: Normal completion
    running --> failed: Exception raised
    completed --> [*]
    failed --> [*]
```

**Sources**: [mirix/orm/memory_queue_trace.py:33-34](), [mirix/orm/memory_agent_trace.py:36-37]()

---

## Memory Queue Trace Manager

### Class: MemoryQueueTraceManager

The `MemoryQueueTraceManager` class provides the primary interface for creating and updating memory queue traces.

**Location**: [mirix/services/memory_queue_trace_manager.py:14-172]()

#### Key Methods

| Method | Purpose | When Called |
|--------|---------|-------------|
| `create_trace()` | Initialize new trace with status='queued' | Before enqueuing message to queue |
| `mark_started()` | Update status to 'processing' | Worker begins processing |
| `mark_completed()` | Finalize trace with success/failure | Worker finishes processing |
| `request_interrupt()` | Set interrupt flag | User requests cancellation via API |
| `is_interrupt_requested()` | Check if interrupt pending | Agent checks during execution |
| `set_meta_agent_output()` | Store meta agent's analysis | Meta agent completes reasoning |
| `set_triggered_memory_types()` | Record which memory types triggered | Meta agent determines memory updates |
| `aggregate_memory_update_counts()` | Sum updates across all sub-agents | Final trace completion |

#### Trace Creation Flow

```mermaid
sequenceDiagram
    participant Client as MirixClient
    participant API as "/memory/add"
    participant QueueUtil as queue_util.put_messages()
    participant TraceMgr as MemoryQueueTraceManager
    participant DB as PostgreSQL
    participant Queue as MemoryQueue
    
    Client->>API: POST /memory/add
    API->>QueueUtil: put_messages(actor, messages)
    
    QueueUtil->>TraceMgr: create_trace()
    TraceMgr->>DB: INSERT memory_queue_traces<br/>(status='queued')
    DB-->>TraceMgr: trace_id (mqt-*)
    TraceMgr-->>QueueUtil: trace object
    
    QueueUtil->>QueueUtil: Add trace_id to filter_tags<br/>as "__queue_trace_id"
    QueueUtil->>Queue: save(QueueMessage)
    QueueUtil-->>API: trace_id
    API-->>Client: {"trace_id": "mqt-xyz"}
```

**Sources**: [mirix/services/memory_queue_trace_manager.py:42-64](), [mirix/queue/queue_util.py:30-193]()

### Trace Context Propagation

The system propagates trace context through the queue using filter tags:

**In `queue_util.put_messages()`**:
- [mirix/queue/queue_util.py:175-178]() - Trace ID added to `filter_tags["__queue_trace_id"]`

**In `QueueWorker._process_message()`**:
- [mirix/queue/worker.py:194-200]() - Extract trace_id from filter_tags
- [mirix/queue/worker.py:203-204]() - Set context via `set_queue_trace_id()`
- [mirix/queue/worker.py:330-331]() - Reset context via `reset_queue_trace_id()`

This allows nested operations to access the current trace ID without explicit parameter passing.

**Sources**: [mirix/queue/worker.py:169-332](), [mirix/queue/queue_util.py:67-80]()

---

## Worker Integration with Traces

### Trace Updates During Processing

The `QueueWorker` updates traces at key lifecycle points:

```mermaid
graph TB
    Start["QueueWorker._process_message()"] --> Extract["Extract trace_id<br/>from filter_tags"]
    Extract --> SetCtx["set_queue_trace_id(trace_id)"]
    SetCtx --> MarkStart["trace_manager.mark_started()"]
    
    MarkStart --> Process["server.send_messages()"]
    Process --> Success{Success?}
    
    Success -->|Yes| AggCounts["aggregate_memory_update_counts()"]
    Success -->|No| SetError["error_message = str(e)"]
    
    AggCounts --> MarkDone["mark_completed(success=True)"]
    SetError --> MarkDone2["mark_completed(success=False)"]
    
    MarkDone --> Reset["reset_queue_trace_id()"]
    MarkDone2 --> Reset
    
    Reset --> End["Return"]
```

**Key Code Sections**:

1. **Trace Setup** [mirix/queue/worker.py:196-217]()
   - Extract trace ID from `filter_tags`
   - Create `MemoryQueueTraceManager` instance
   - Set context token for thread-local storage
   - Mark trace as started

2. **Processing** [mirix/queue/worker.py:219-300]()
   - Convert protobuf messages to Pydantic
   - Validate actor exists
   - Call `server.send_messages()` with trace context active

3. **Completion** [mirix/queue/worker.py:320-331]()
   - Aggregate memory update counts from all sub-agents
   - Mark trace completed with success flag
   - Reset context token

**Sources**: [mirix/queue/worker.py:169-332]()

---

## Memory Agent Trace System

### Agent Trace Recording

Agent traces are automatically created during agent execution to capture:

- Agent type and name
- Execution duration
- LLM assistant messages
- Tool calls made
- Memory updates performed
- Errors encountered

The system uses a parent-child relationship to model the meta-agent/sub-agent hierarchy:

```mermaid
graph TB
    QueueTrace["MemoryQueueTrace<br/>mqt-abc123"]
    
    MetaTrace["MemoryAgentTrace<br/>mat-meta001<br/>agent_type: meta_memory_agent<br/>parent_trace_id: NULL"]
    
    CoreTrace["MemoryAgentTrace<br/>mat-core001<br/>agent_type: core_memory_agent<br/>parent_trace_id: mat-meta001"]
    
    EpisTrace["MemoryAgentTrace<br/>mat-epis001<br/>agent_type: episodic_memory_agent<br/>parent_trace_id: mat-meta001"]
    
    SemTrace["MemoryAgentTrace<br/>mat-sem001<br/>agent_type: semantic_memory_agent<br/>parent_trace_id: mat-meta001"]
    
    QueueTrace --> MetaTrace
    MetaTrace --> CoreTrace
    MetaTrace --> EpisTrace
    MetaTrace --> SemTrace
```

### Memory Update Counting

Each `MemoryAgentTrace` includes a `memory_update_counts` JSON field structured as:

```json
{
  "episodic": {
    "insert": 5,
    "update": 2
  },
  "semantic": {
    "insert": 3
  },
  "core": {
    "append": 1,
    "rewrite": 1
  }
}
```

The `MemoryQueueTraceManager.aggregate_memory_update_counts()` method sums these across all child traces:

- [mirix/services/memory_queue_trace_manager.py:157-171]()

**Sources**: [mirix/orm/memory_agent_trace.py:1-52](), [mirix/services/memory_queue_trace_manager.py:157-171]()

---

## Memory Traces Dashboard

### Frontend Architecture

The dashboard is a React application that provides real-time monitoring of queue traces and agent execution.

**Main Component**: [dashboard/src/pages/dashboard/MemoryTraces.tsx:384-1380]()

```mermaid
graph TB
    subgraph "React Component Hierarchy"
        MemoryTraces["MemoryTraces<br/>(Main Page)"]
        TraceList["Trace List<br/>(Condensed Cards)"]
        TraceDetail["Trace Detail Panel<br/>(Expanded View)"]
        AgentTraceCard["Agent Trace Cards<br/>(Sub-agent Execution)"]
        ToolCallCard["Tool Call Cards<br/>(Individual Tools)"]
    end
    
    subgraph "API Endpoints"
        ListAPI["/memory/queue-traces?user_id=X&limit=50"]
        DetailAPI["/memory/queue-traces/{trace_id}"]
        InterruptAPI["/memory/queue-traces/{trace_id}/interrupt"]
    end
    
    subgraph "State Management"
        Traces["traces: MemoryQueueTrace[]"]
        Detail["detail: MemoryQueueTraceDetailResponse"]
        Live["liveTraceSummaries<br/>liveTraceActivity<br/>liveTraceStatus"]
    end
    
    MemoryTraces --> TraceList
    MemoryTraces --> TraceDetail
    TraceDetail --> AgentTraceCard
    AgentTraceCard --> ToolCallCard
    
    TraceList -.fetch.-> ListAPI
    TraceDetail -.fetch.-> DetailAPI
    TraceDetail -.post.-> InterruptAPI
    
    ListAPI --> Traces
    DetailAPI --> Detail
    Detail --> Live
```

**Sources**: [dashboard/src/pages/dashboard/MemoryTraces.tsx:1-1380]()

### Key Features

#### 1. Real-Time Polling

The dashboard polls active traces every 3 seconds to show live updates:

**Polling Logic**: [dashboard/src/pages/dashboard/MemoryTraces.tsx:611-686]()

```typescript
useEffect(() => {
  const processingTraceIds = traces
    .filter((trace) => ['queued', 'processing'].includes(liveStatus))
    .map((trace) => trace.id);
  
  if (processingTraceIds.length === 0) return;
  
  const intervalId = window.setInterval(() => {
    if (document.hidden) return; // Pause when tab hidden
    
    if (selectedTraceId) {
      fetchTraceDetail(selectedTraceId, { silent: true });
    }
    
    const idsToPoll = processingTraceIds.filter(id => id !== selectedTraceId);
    fetchLiveSummaries(idsToPoll);
  }, 3000);
  
  return () => window.clearInterval(intervalId);
}, [traces, detail?.trace?.status, /* ... */]);
```

#### 2. Trace Signature Detection

To minimize UI flicker, the dashboard computes a "signature" of each trace and only triggers re-renders when the signature changes:

**Signature Function**: [dashboard/src/pages/dashboard/MemoryTraces.tsx:319-345]()

The signature includes:
- Trace status and success
- Error message
- Number of agent traces
- Tool call statuses
- Memory update counts

#### 3. Memory Type Visualization

The dashboard displays memory updates with color-coded badges:

| Memory Type | Icon | Color Scheme |
|-------------|------|--------------|
| Core | CPU icon | Sky blue |
| Episodic | Brain icon | Amber |
| Semantic | Book icon | Emerald |
| Procedural | Wrench icon | Indigo |
| Resource | Layers icon | Fuchsia |
| Knowledge | Database icon | Rose |

**Configuration**: [dashboard/src/pages/dashboard/MemoryTraces.tsx:169-207]()

#### 4. Interrupt Support

Users can interrupt running traces via the dashboard:

**Interrupt Request**: [dashboard/src/pages/dashboard/MemoryTraces.tsx:716-732]()

```typescript
const requestInterrupt = useCallback(async (traceId: string) => {
  setInterruptingTraces((prev) => ({ ...prev, [traceId]: true }));
  try {
    await apiClient.post(`/memory/queue-traces/${traceId}/interrupt`, {
      reason: 'Interrupted by user',
    });
    // Spinner remains until status changes from 'processing'
  } catch (err) {
    console.error('Failed to request interrupt', err);
    setError('Failed to interrupt the running trace. Please try again.');
    setInterruptingTraces((prev) => ({ ...prev, [traceId]: false }));
  }
}, [setError]);
```

**Sources**: [dashboard/src/pages/dashboard/MemoryTraces.tsx:384-1380]()

### Dashboard Data Flow

```mermaid
sequenceDiagram
    participant User as User Browser
    participant Dashboard as MemoryTraces.tsx
    participant API as REST API
    participant Worker as QueueWorker
    participant DB as PostgreSQL
    
    User->>Dashboard: Load page
    Dashboard->>API: GET /memory/queue-traces?user_id=X
    API->>DB: SELECT * FROM memory_queue_traces
    DB-->>API: traces[]
    API-->>Dashboard: MemoryQueueTrace[]
    Dashboard->>Dashboard: Render trace cards
    
    User->>Dashboard: Click trace card
    Dashboard->>API: GET /memory/queue-traces/{id}
    API->>DB: SELECT with JOINs<br/>(agent_traces, tool_calls)
    DB-->>API: detail
    API-->>Dashboard: MemoryQueueTraceDetailResponse
    Dashboard->>Dashboard: Expand detail panel
    
    loop Every 3s for processing traces
        Dashboard->>API: GET /memory/queue-traces/{id} (silent)
        API->>DB: SELECT latest state
        DB-->>API: updated detail
        API-->>Dashboard: Updated data
        Dashboard->>Dashboard: Compare signature
        Dashboard->>Dashboard: Update UI if changed
    end
    
    Note over Worker,DB: Background: Worker updates traces
    Worker->>DB: UPDATE memory_queue_traces<br/>SET status='completed'
    
    Dashboard->>API: GET /memory/queue-traces/{id}
    API->>DB: SELECT
    DB-->>API: status='completed'
    API-->>Dashboard: Final state
    Dashboard->>Dashboard: Stop polling<br/>Show completion badge
```

**Sources**: [dashboard/src/pages/dashboard/MemoryTraces.tsx:447-561]()

---

## REST API Endpoints for Traces

The dashboard communicates with the server via three main endpoints:

### GET /memory/queue-traces

List traces for a specific user.

**Query Parameters**:
- `user_id` (required): Filter traces by user
- `limit` (optional): Maximum traces to return (default: 50)

**Response**:
```typescript
interface MemoryQueueTrace {
  id: string;
  status: "queued" | "processing" | "completed" | "failed";
  queued_at?: string;
  started_at?: string;
  completed_at?: string;
  success?: boolean;
  error_message?: string;
  user_id?: string;
  agent_id?: string;
  message_count?: number;
  triggered_memory_types?: string[];
  meta_agent_output?: string;
  memory_update_counts?: Record<string, Record<string, number>>;
}
```

### GET /memory/queue-traces/{trace_id}

Fetch detailed information about a specific trace, including all child agent traces and tool calls.

**Response**:
```typescript
interface MemoryQueueTraceDetailResponse {
  trace: MemoryQueueTrace;
  agent_traces: MemoryAgentTraceWithTools[];
}

interface MemoryAgentTraceWithTools {
  agent_trace: MemoryAgentTrace;
  tool_calls: MemoryAgentToolCall[];
}

interface MemoryAgentTrace {
  id: string;
  agent_id?: string;
  agent_name?: string;
  agent_type?: string;
  status: "running" | "completed" | "failed";
  started_at?: string;
  completed_at?: string;
  success?: boolean;
  error_message?: string;
  triggered_memory_types?: string[];
  assistant_messages?: AssistantMessage[];
  memory_update_counts?: Record<string, Record<string, number>>;
  parent_trace_id?: string | null;
}

interface MemoryAgentToolCall {
  id: string;
  tool_call_id?: string;
  function_name: string;
  function_args?: Record<string, unknown>;
  llm_call_id?: string;
  prompt_tokens?: number;
  completion_tokens?: number;
  cached_tokens?: number;
  total_tokens?: number;
  credit_cost?: number;
  status: string;
  started_at?: string;
  completed_at?: string;
  success?: boolean;
  response_text?: string;
  error_message?: string;
}
```

### POST /memory/queue-traces/{trace_id}/interrupt

Request cancellation of a running trace.

**Request Body**:
```json
{
  "reason": "Interrupted by user"
}
```

**Backend Implementation**:
- Sets `interrupt_requested_at` timestamp
- Stores `interrupt_reason` message
- Agent checks `is_interrupt_requested()` during execution loops

**Sources**: [dashboard/src/pages/dashboard/MemoryTraces.tsx:28-94](), [mirix/services/memory_queue_trace_manager.py:97-125]()

---

## OpenTelemetry Integration

### Trace Context Management

MIRIX integrates OpenTelemetry for distributed tracing, allowing correlation of operations across the system.

**Context Storage**: Thread-local storage via `contextvars`

**Key Functions**:

| Function | Location | Purpose |
|----------|----------|---------|
| `set_queue_trace_id()` | [mirix/services/queue_trace_context.py]() | Store trace ID in context |
| `get_queue_trace_id()` | [mirix/services/queue_trace_context.py]() | Retrieve current trace ID |
| `reset_queue_trace_id()` | [mirix/services/queue_trace_context.py]() | Clear trace context |

### Usage Pattern

```python
# Worker process begins
trace_id = filter_tags.pop("__queue_trace_id", None)
if trace_id:
    trace_manager = MemoryQueueTraceManager()
    trace_token = set_queue_trace_id(trace_id)

try:
    # All operations within this scope can access trace_id
    # via get_queue_trace_id()
    server.send_messages(...)
finally:
    if trace_token:
        reset_queue_trace_id(trace_token)
```

This pattern enables:
- Automatic trace propagation without explicit parameters
- Correlation of logs and operations
- Hierarchical trace nesting

**Sources**: [mirix/queue/worker.py:203-204](), [mirix/queue/worker.py:330-331]()

---

## Testing the Monitoring System

### Test Coverage

The queue and trace system includes comprehensive tests:

**Test File**: [tests/test_queue.py:1-857]()

**Key Test Classes**:

| Test Class | Focus | Key Tests |
|------------|-------|-----------|
| `TestMemoryQueue` | Basic queue operations | Put/get, FIFO ordering, timeout handling |
| `TestPartitionedMemoryQueue` | Partitioned queue | User routing, partition isolation |
| `TestQueueWorker` | Worker lifecycle | Start/stop, message processing, server integration |
| `TestQueueManager` | Manager initialization | Singleton, multi-worker setup, cleanup |
| `TestMultiWorkerManager` | Multiple workers | Worker assignment, parallel processing |
| `TestWorkerPartitionAssignment` | Partition routing | Worker-partition binding, isolation |

### Example: Testing Trace Creation

```python
def test_worker_process_message_with_server(mock_server, sample_queue_message):
    """Test processing message with server available"""
    queue = MemoryQueue()
    worker = QueueWorker(queue, server=mock_server)
    
    # Process message
    worker._process_message(sample_queue_message)
    
    # Verify server.send_messages was called
    mock_server.send_messages.assert_called_once()
    
    # Check call arguments
    call_args = mock_server.send_messages.call_args
    assert call_args.kwargs['agent_id'] == sample_queue_message.agent_id
    assert len(call_args.kwargs['input_messages']) > 0
```

**Sources**: [tests/test_queue.py:437-451]()

---

## Performance Considerations

### Dashboard Optimization Strategies

1. **Silent Polling**: Background updates use `silent: true` flag to avoid loading spinners [dashboard/src/pages/dashboard/MemoryTraces.tsx:475-488]()

2. **Signature Comparison**: Only re-render when trace content actually changes [dashboard/src/pages/dashboard/MemoryTraces.tsx:513-525]()

3. **Tab Visibility**: Pause polling when tab is hidden to reduce server load [dashboard/src/pages/dashboard/MemoryTraces.tsx:637]()

4. **Stale Data Detection**: Track last activity timestamp and log stale traces [dashboard/src/pages/dashboard/MemoryTraces.tsx:638-669]()

### Database Query Optimization

The trace system uses careful querying to minimize database load:

- **Batch Aggregation**: Sum memory counts in single query [mirix/services/memory_queue_trace_manager.py:157-171]()
- **Indexed Queries**: Filter by `queue_trace_id` for efficient joins
- **Lazy Loading**: Dashboard fetches detailed trace data only on expansion

**Sources**: [dashboard/src/pages/dashboard/MemoryTraces.tsx:611-686](), [mirix/services/memory_queue_trace_manager.py:157-171]()

---

## Summary

The MIRIX monitoring system provides comprehensive observability through:

1. **Three-tier trace hierarchy**: Queue traces → Agent traces → Tool calls
2. **Real-time dashboard**: React UI with 3-second polling for active jobs
3. **Interrupt support**: User-initiated cancellation of running traces
4. **Memory update tracking**: Detailed counts by type and operation
5. **OpenTelemetry integration**: Distributed tracing context propagation

The system is designed for:
- **Debugging**: Inspect why memory updates failed or took unexpected paths
- **Monitoring**: Track queue processing health and throughput
- **Cost tracking**: View token usage and credit costs per operation
- **User experience**: Provide status updates for async operations

**Sources**: [mirix/orm/memory_queue_trace.py:1-57](), [mirix/orm/memory_agent_trace.py:1-52](), [dashboard/src/pages/dashboard/MemoryTraces.tsx:1-1380](), [mirix/services/memory_queue_trace_manager.py:1-172]()

---

