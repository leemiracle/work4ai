<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page Event Store and Persistence · fetched 2026-11-16 -->

# Event Store and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/control-contract.md](docs/contributing/control-contract.md)
- [docs/rfc/interview-hardening.md](docs/rfc/interview-hardening.md)
- [src/ouroboros/auto/execution_acceptance.py](src/ouroboros/auto/execution_acceptance.py)
- [src/ouroboros/core/control_contract.py](src/ouroboros/core/control_contract.py)
- [src/ouroboros/core/errors.py](src/ouroboros/core/errors.py)
- [src/ouroboros/core/types.py](src/ouroboros/core/types.py)
- [src/ouroboros/events/control.py](src/ouroboros/events/control.py)
- [src/ouroboros/mcp/errors.py](src/ouroboros/mcp/errors.py)
- [src/ouroboros/mcp/tools/job_handlers.py](src/ouroboros/mcp/tools/job_handlers.py)
- [src/ouroboros/persistence/checkpoint.py](src/ouroboros/persistence/checkpoint.py)
- [src/ouroboros/persistence/event_store.py](src/ouroboros/persistence/event_store.py)
- [src/ouroboros/persistence/uow.py](src/ouroboros/persistence/uow.py)
- [src/ouroboros/providers/claude_code_adapter.py](src/ouroboros/providers/claude_code_adapter.py)
- [src/ouroboros/secondary/scheduler.py](src/ouroboros/secondary/scheduler.py)
- [src/ouroboros/secondary/todo_registry.py](src/ouroboros/secondary/todo_registry.py)
- [tests/unit/auto/test_adapters_client_gates.py](tests/unit/auto/test_adapters_client_gates.py)
- [tests/unit/auto/test_adapters_ralph_poller.py](tests/unit/auto/test_adapters_ralph_poller.py)
- [tests/unit/auto/test_execution_acceptance.py](tests/unit/auto/test_execution_acceptance.py)
- [tests/unit/core/test_control_contract.py](tests/unit/core/test_control_contract.py)
- [tests/unit/events/test_control_events.py](tests/unit/events/test_control_events.py)
- [tests/unit/mcp/test_job_manager.py](tests/unit/mcp/test_job_manager.py)
- [tests/unit/mcp/tools/test_auto_interview_construction.py](tests/unit/mcp/tools/test_auto_interview_construction.py)
- [tests/unit/mcp/tools/test_start_auto.py](tests/unit/mcp/tools/test_start_auto.py)
- [tests/unit/persistence/test_checkpoint.py](tests/unit/persistence/test_checkpoint.py)
- [tests/unit/persistence/test_event_store.py](tests/unit/persistence/test_event_store.py)
- [tests/unit/providers/test_claude_code_adapter.py](tests/unit/providers/test_claude_code_adapter.py)

</details>



## Purpose and Scope

This document describes the event sourcing architecture and persistence layer in Ouroboros. All state changes in the system flow through the `EventStore`, which provides an append-only log of immutable events. State is never persisted directly; instead, read models are reconstructed on-demand by replaying events through projector functions. This architecture supports the evolutionary nature of Ouroboros by providing a complete audit trail of ontology mutations, execution results, and evaluation scores. It additionally incorporates a robust checkpointing system for workflow state recovery and integrity validation.

---

## Event Sourcing Architecture

Ouroboros uses **event sourcing** as its primary persistence pattern. Every state change is captured as an immutable event and appended to the event store. Read models are ephemeral and reconstructed by folding events through projector functions.

### Core Principles

| Principle | Implementation |
|-----------|----------------|
| **Append-Only** | Events are never modified or deleted after writing [src/ouroboros/persistence/event_store.py:101-103](). |
| **Immutable Events** | `BaseEvent` instances represent discrete state changes [src/ouroboros/persistence/event_store.py:24](). |
| **Payload Sanitization** | Replay-unsafe keys and raw subscribed event stream payloads are stripped before persistence to ensure the store contains only normalized records [src/ouroboros/persistence/event_store.py:191-197](). |
| **Event Replay** | Aggregates are reconstructed by replaying events filtered by `aggregate_type` and `aggregate_id` [src/ouroboros/persistence/event_store.py:112-113](). |

**Data Flow: Event Sourcing Lifecycle**
```mermaid
graph TB
    subgraph "Event_Append_Flow"
        StateChange["State Change<br/>(e.g., Job Progress Updated)"]
        EventFactory["BaseEvent<br/>(Normalization)"]
        EventStore_append["EventStore.append()<br/>(Transactional)"]
        SQLite["SQLite Database<br/>~/.ouroboros/ouroboros.db<br/>events_table"]
    end
    
    subgraph "State_Reconstruction_Flow"
        Query["Query Request<br/>(e.g., Job Snapshot)"]
        Replay["EventStore.replay()<br/>aggregate_type + aggregate_id"]
        Projector["Job Projector<br/>(fold events → state)"]
        ReadModel["JobSnapshot<br/>(JobStatus, Message)"]
    end
    
    StateChange --> EventFactory
    EventFactory --> EventStore_append
    EventStore_append --> SQLite
    
    Query --> Replay
    Replay --> Projector
    SQLite --> Projector
    Projector --> ReadModel
```
**Sources:** [src/ouroboros/persistence/event_store.py:100-117](), [src/ouroboros/mcp/job_manager.py:14](), [src/ouroboros/persistence/schema.py:25]()

---

## EventStore Implementation

The `EventStore` class provides async methods for appending and replaying events using SQLAlchemy Core with an `aiosqlite` backend. It handles transaction management and strict payload sanitization.

### Initialization and Configuration

The `EventStore` defaults to a local SQLite database at `~/.ouroboros/ouroboros.db` [src/ouroboros/persistence/event_store.py:143-146](). It supports a strict `read_only` mode which rewrites the URL to enforce the contract at the connection layer via `mode=ro` [src/ouroboros/persistence/event_store.py:149-152]().

### Core Operations

| Operation | Method | Behavior |
|-----------|--------|----------|
| **Append** | `append(event)` | Persists a single `BaseEvent`. It strictly rejects raw subscribed event stream payloads to prevent circular dependencies or bloat [src/ouroboros/persistence/event_store.py:191-197](). |
| **Replay** | `replay(agg_type, agg_id)` | Retrieves events for a specific aggregate ordered by their sequence in the store [src/ouroboros/persistence/event_store.py:112-113](). |
| **Query** | `query_events(...)` | Provides filtered access to events by type, ID, or time range for complex reconstructions like job monitoring [src/ouroboros/mcp/tools/job_handlers.py:168-173](). |

**Code Entity Mapping: Persistence Layer**
```mermaid
classDiagram
    class EventStore {
        +initialize(create_schema: bool)
        +append(event: BaseEvent)
        +replay(aggregate_type: str, aggregate_id: str)
        +query_events(aggregate_id: str, event_type: str)
        -_coerce_to_readonly_url(database_url: str)
    }
    class BaseEvent {
        +id: str
        +type: str
        +aggregate_type: str
        +aggregate_id: str
        +data: dict
        +timestamp: datetime
    }
    class events_table {
        +id: Integer
        +event_type: String
        +aggregate_id: String
        +payload: JSON
    }
    EventStore ..> BaseEvent : manages
    BaseEvent ..> events_table : persists to
```
**Sources:** [src/ouroboros/persistence/event_store.py:99-175](), [src/ouroboros/persistence/schema.py:25](), [src/ouroboros/events/base.py:24]()

---

## Job and Execution Persistence

Background operations, such as those triggered by `ooo auto` or `ooo run`, rely on the `EventStore` to maintain job state across process restarts.

### Job Management
The `JobManager` uses the `EventStore` to track the lifecycle of background tasks [src/ouroboros/mcp/job_manager.py:76](). It persists events such as `mcp.job.started`, `mcp.job.completed`, and `mcp.job.failed` [tests/unit/mcp/test_job_manager.py:193-194](). 

### State Reconstruction
When a user queries a job's status via the MCP `JobStatusHandler`, the system:
1. Replays events for the job's `aggregate_id` [src/ouroboros/mcp/tools/job_handlers.py:153-154]().
2. Filters for progress updates like `workflow.progress.updated` or `execution.subtask.updated` [src/ouroboros/mcp/tools/job_handlers.py:46-51]().
3. Derives a `JobSnapshot` containing the current status and a human-readable summary [src/ouroboros/mcp/job_manager.py:30]().

**Sources:** [src/ouroboros/mcp/job_manager.py:14-31](), [src/ouroboros/mcp/tools/job_handlers.py:4-13](), [tests/unit/mcp/test_job_manager.py:76-87]()

---

## Checkpoint System

The `CheckpointStore` provides a secondary persistence mechanism for heavy workflow state that requires integrity validation and rollback capabilities.

### CheckpointData and Integrity
`CheckpointData` is an immutable model containing `seed_id`, `phase`, `state`, and a SHA-256 `hash` [src/ouroboros/persistence/checkpoint.py:29-44](). Integrity is validated by recomputing the hash of the serialized state and comparing it to the stored hash [src/ouroboros/persistence/checkpoint.py:77-94]().

### Recovery and Rollback
The `CheckpointStore` supports rollback up to 3 levels (`MAX_ROLLBACK_DEPTH`) [src/ouroboros/persistence/checkpoint.py:151](). If the latest checkpoint is corrupted (hash mismatch), the system can fall back to previous valid versions stored with numeric suffixes (e.g., `.json.1`, `.json.2`) [src/ouroboros/persistence/checkpoint.py:172-173]().

**Checkpoint Lifecycle**
1. **Create**: `CheckpointData.create()` generates timestamp and hash [src/ouroboros/persistence/checkpoint.py:47-75]().
2. **Save**: `CheckpointStore.save()` writes to `~/.ouroboros/data/checkpoints/` using a `file_lock` to prevent concurrent write corruption [src/ouroboros/persistence/checkpoint.py:133-143]().
3. **Load**: `CheckpointStore.load()` performs integrity checks and triggers recovery logic if the primary file is missing or invalid [src/ouroboros/persistence/checkpoint.py:145-149]().

**Sources:** [src/ouroboros/persistence/checkpoint.py:28-175](), [tests/unit/persistence/test_checkpoint.py:38-71]()

---

