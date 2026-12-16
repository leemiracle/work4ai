<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page Session Management and State Persistence · fetched 2026-11-13 -->

# Session Management and State Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/adk-middleware/python/ARCHITECTURE.md](integrations/adk-middleware/python/ARCHITECTURE.md)
- [integrations/adk-middleware/python/CHANGELOG.md](integrations/adk-middleware/python/CHANGELOG.md)
- [integrations/adk-middleware/python/CONFIGURATION.md](integrations/adk-middleware/python/CONFIGURATION.md)
- [integrations/adk-middleware/python/USAGE.md](integrations/adk-middleware/python/USAGE.md)
- [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py](integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/endpoint.py](integrations/adk-middleware/python/src/ag_ui_adk/endpoint.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py](integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py](integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py)
- [integrations/adk-middleware/python/tests/test_adk_130_invocation_id_override.py](integrations/adk-middleware/python/tests/test_adk_130_invocation_id_override.py)
- [integrations/adk-middleware/python/tests/test_adk_agent.py](integrations/adk-middleware/python/tests/test_adk_agent.py)
- [integrations/adk-middleware/python/tests/test_concurrent_limits.py](integrations/adk-middleware/python/tests/test_concurrent_limits.py)
- [integrations/adk-middleware/python/tests/test_duplicate_function_response.py](integrations/adk-middleware/python/tests/test_duplicate_function_response.py)
- [integrations/adk-middleware/python/tests/test_first_run_history.py](integrations/adk-middleware/python/tests/test_first_run_history.py)
- [integrations/adk-middleware/python/tests/test_hitl_resumption_text_output.py](integrations/adk-middleware/python/tests/test_hitl_resumption_text_output.py)
- [integrations/adk-middleware/python/tests/test_lro_sse_id_remap.py](integrations/adk-middleware/python/tests/test_lro_sse_id_remap.py)
- [integrations/adk-middleware/python/tests/test_lro_tool_response_persistence.py](integrations/adk-middleware/python/tests/test_lro_tool_response_persistence.py)
- [integrations/adk-middleware/python/tests/test_message_history.py](integrations/adk-middleware/python/tests/test_message_history.py)
- [integrations/adk-middleware/python/tests/test_multi_instance_hitl.py](integrations/adk-middleware/python/tests/test_multi_instance_hitl.py)
- [integrations/adk-middleware/python/tests/test_multi_lro_resume_gating.py](integrations/adk-middleware/python/tests/test_multi_lro_resume_gating.py)
- [integrations/adk-middleware/python/tests/test_multi_turn_conversation.py](integrations/adk-middleware/python/tests/test_multi_turn_conversation.py)
- [integrations/adk-middleware/python/tests/test_native_session_lookup.py](integrations/adk-middleware/python/tests/test_native_session_lookup.py)
- [integrations/adk-middleware/python/tests/test_pending_tool_calls_gating.py](integrations/adk-middleware/python/tests/test_pending_tool_calls_gating.py)
- [integrations/adk-middleware/python/tests/test_run_terminal_order.py](integrations/adk-middleware/python/tests/test_run_terminal_order.py)
- [integrations/adk-middleware/python/tests/test_session_deletion.py](integrations/adk-middleware/python/tests/test_session_deletion.py)
- [integrations/adk-middleware/python/tests/test_session_memory.py](integrations/adk-middleware/python/tests/test_session_memory.py)
- [integrations/adk-middleware/python/tests/test_tool_error_handling.py](integrations/adk-middleware/python/tests/test_tool_error_handling.py)
- [integrations/adk-middleware/python/tests/test_tool_result_flow.py](integrations/adk-middleware/python/tests/test_tool_result_flow.py)
- [integrations/adk-middleware/python/tests/test_tool_tracking_hitl.py](integrations/adk-middleware/python/tests/test_tool_tracking_hitl.py)
- [integrations/adk-middleware/python/tests/test_use_thread_id_as_session_id.py](integrations/adk-middleware/python/tests/test_use_thread_id_as_session_id.py)
- [integrations/adk-middleware/python/tests/test_vertex_session_service.py](integrations/adk-middleware/python/tests/test_vertex_session_service.py)

</details>



## Purpose and Scope

This page documents the session management and state persistence architecture in the Google ADK middleware integration for the AG-UI Protocol (`ag-ui-adk`). It details how the `SessionManager` class manages conversations by mapping the client-visible `thread_id` to the ADK backend-generated `session_id`, ensuring session lifecycle maintenance with timeouts, cleanup tasks, and preservation for human-in-the-loop (HITL) sessions. It also covers dual session recovery strategies, native session continuation, internal state protection, and backend service integration (`InMemorySessionService`, `VertexAiSessionService`, and memory/artifact services).

Relevant companion pages cover the middleware core architecture ([7.3.1]()), event translation system ([7.3.2]()), and tool integration with HITL workflows ([7.3.4]()).

**Sources:**  
[integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:46-140](),  
[integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:82-110](),  
[integrations/adk-middleware/python/tests/test_use_thread_id_as_session_id.py:93-126]()  

---

## Thread ID to Session ID Mapping

The middleware bridges AG-UI’s client-supplied `thread_id` with ADK’s internal `session_id` used by the underlying backend session service (`BaseSessionService`). This mapping remains transparent to frontend clients and ensures conversation continuity regardless of backend session ID semantics.

- **AG-UI `thread_id`**: The client-generated unique identifier (typically a UUID) representing a conversation thread from the frontend perspective.  
- **ADK `session_id`**: The backend-generated or assigned opaque session identifier (e.g., numeric IDs in Vertex AI Agent Engine, or arbitrary strings in `InMemorySessionService`).

### Backend Variations

- **`InMemorySessionService`**: Permits caller-provided session IDs. When `use_thread_id_as_session_id=True`, the middleware sets `session_id = thread_id`, achieving $O(1)$ direct session lookup.
- **`VertexAiSessionService`**: Generates internal numeric or engine-wide session IDs and rejects client-provided session IDs during creation. In this configuration, the middleware locates sessions via `list_sessions()` scans.

### Metadata for Mapping and Recovery

To maintain mapping consistency across middleware restarts, the session state dictionary stores reserved metadata keys:

| Key | Description |
| :--- | :--- |
| `_ag_ui_thread_id` (`THREAD_ID_STATE_KEY`) | Stores the original AG-UI `thread_id` for recovery. |
| `_ag_ui_app_name` (`APP_NAME_STATE_KEY`) | Application identifier used to scope sessions. |
| `_ag_ui_user_id` (`USER_ID_STATE_KEY`) | User identifier owning the session. |

### Code-Entity Mapping Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Client["AG-UI Client"]
        ThreadID["Client thread_id"]
    end

    subgraph "CodeEntitySpace"
        Agent["ADKAgent.run()"]
        Mgr["SessionManager.get_or_create_session()"]
        DirectLookup["SessionManager._get_or_create_by_thread_id()"]
        ScanLookup["SessionManager._get_or_create_by_scan()"]
        Service["BaseSessionService"]
        State["Session.state (_ag_ui_thread_id)"]
    end

    Client -->|"RunAgentInput(thread_id)"| Agent
    Agent -->|"get_or_create_session()"| Mgr
    Mgr --> DirectLookup
    Mgr --> ScanLookup
    DirectLookup -->|"get_session(session_id=thread_id)"| Service
    ScanLookup -->|"list_sessions(app_name, user_id)"| Service
    Service --> State

    style Client fill:none,stroke:#000,stroke-width:1px
    style Agent fill:none,stroke:#000,stroke-width:1px
    style Mgr fill:none,stroke:#000,stroke-width:1px
```

**Sources:**  
[integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:17-30](),  
[integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:116-140](),  
[integrations/adk-middleware/python/tests/test_native_session_lookup.py:93-111]()  

---

## SessionManager Architecture

`SessionManager` is defined in `ag_ui_adk.session_manager` as a singleton class wrapping ADK session services with production features [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:46-63]().

### Key Features and Configuration

- **Timeout Monitoring**: Evaluates session expiration against `last_update_time` and `session_timeout_seconds` [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:70-87]().
- **Session Tracking Toggle**: `track_sessions=False` disables the in-memory session index and background cleanup task, bypassing global session scanning overhead for deployments managing sessions externally [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:78-132]().
- **Per-User Session Limits**: Enforces `max_sessions_per_user` when tracking is enabled [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:89-114]().
- **Native Session Continuation**: `resolve_existing_session()` resolves native ADK sessions created outside AG-UI when no explicit metadata mapping exists [integrations/adk-middleware/python/CHANGELOG.md:65-76]().

### Core Internal State Attributes

| Attribute | Type | Purpose |
| :--- | :--- | :--- |
| `_session_service` | `BaseSessionService` | Wrapped ADK session service backend. |
| `_memory_service` | `Optional[BaseMemoryService]` | Optional service for archiving expired sessions. |
| `_timeout` | `Optional[int]` | Inactivity timeout in seconds (default: 1200s). |
| `_track_sessions` | `bool` | Whether to maintain an in-memory session index. |
| `_session_keys` | `Set[Tuple[str, str, str]]` | Tracked `(app_name, user_id, session_id)` triples. |
| `_processed_message_ids` | `Dict` | Deduplication ledger per `(app, user, thread)`. |

### Execution-Local Read Cache

`SessionManager` utilizes a `contextvars.ContextVar` (`_SESSION_READ_CACHE`) to cache session retrievals within a single execution context, reducing redundant backend roundtrips [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:41-43]().

**Sources:**  
[integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:46-140](),  
[integrations/adk-middleware/python/CHANGELOG.md:75-90]()  

---

## Session Creation and Recovery Strategies

`SessionManager` implements dual session lookup paths governed by `use_thread_id_as_session_id`.

### Direct Lookup vs. Scan-Based Recovery

1. **Direct Lookup Path (`_get_or_create_by_thread_id`)**: Invokes `get_session(session_id=thread_id)`. If missing, creates a session with `session_id=thread_id`.
2. **Scan-Based Path (`_get_or_create_by_scan`)**: Enumerates sessions via `list_sessions()`, filtering for state matching `_ag_ui_thread_id == thread_id`. If unmapped, falls back to checking whether `thread_id` exists as a native ADK session.

### Dual-Path Session Flow

```mermaid
flowchart TD
    Start["RunAgentInput(thread_id)"] --> CheckDirect{"use_thread_id_as_session_id?"}
    CheckDirect -- Yes --> DirectGet["SessionManager._get_or_create_by_thread_id()"]
    CheckDirect -- No --> ScanGet["SessionManager._get_or_create_by_scan()"]
    
    DirectGet --> GetSess["session_service.get_session()"]
    GetSess -- Found --> ReturnExisting["Return Session"]
    GetSess -- None --> CreateDirect["session_service.create_session(session_id=thread_id)"]
    
    ScanGet --> ListSess["session_service.list_sessions()"]
    ListSess --> MatchMeta{"Match _ag_ui_thread_id?"}
    MatchMeta -- Yes --> ReturnExisting
    MatchMeta -- No --> MatchNative{"Match native session ID?"}
    MatchNative -- Yes --> AdoptNative["Adopt Native Session"]
    MatchNative -- No --> CreateScan["session_service.create_session()"]

    CreateDirect --> ReturnExisting
    AdoptNative --> ReturnExisting
    CreateScan --> ReturnExisting

    style Start fill:none,stroke:#000,stroke-width:1px
    style SessionManager fill:none,stroke:#000,stroke-width:1px
```

**Sources:**  
[integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:127-140](),  
[integrations/adk-middleware/python/tests/test_native_session_lookup.py:93-126]()  

---

## State Persistence and HITL Management

### Protected Internal State Keys

To prevent frontend client state payloads from overwriting critical backend metadata (such as Long-Running Operation ID remaps and invocation IDs), `ADKAgent` enforces `_INTERNAL_STATE_KEYS` [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:89-100]():

```python
_INTERNAL_STATE_KEYS = frozenset({
    "lro_tool_call_id_remap",
    CONTEXT_STATE_KEY,
    THREAD_ID_STATE_KEY,
    APP_NAME_STATE_KEY,
    USER_ID_STATE_KEY,
    INVOCATION_ID_STATE_KEY,
    PENDING_CONFIRM_CHANGES_STATE_KEY,
})
```

### HITL Resumption Gating

When human-in-the-loop workflows pause a run (e.g., via `adk_request_confirmation` or predictive state reviews), pending states are persisted in session state. Rules enforced by the middleware include:
- Rejecting runs lacking a valid `resume` input or tool response when open interrupts exist.
- Tracking processed message IDs per `(app_name, user_id, thread_id)` to avoid duplicate message injection.

**Sources:**  
[integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:89-100](),  
[integrations/adk-middleware/python/CHANGELOG.md:21-48]()  

---

## Session Cleanup Lifecycle

When session tracking and timeouts are enabled (`track_sessions=True` and `session_timeout_seconds` is set), an asynchronous cleanup task executes periodically [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:127-132]().

### Cleanup Flow Diagram

```mermaid
flowchart TD
    Task["Cleanup Task Loop"] --> Iter["Iterate _session_keys"]
    Iter --> Fetch["SessionService.get_session()"]
    Fetch --> CheckExp{"Expired based on last_update_time?"}
    CheckExp -- No --> Skip["Keep Session"]
    CheckExp -- Yes --> CheckHITL{"Has active HITL tool calls?"}
    CheckHITL -- Yes --> CheckWait{"Exceeded hitl_max_wait?"}
    CheckHITL -- No --> Archive["Archive to MemoryService"]
    CheckWait -- Yes --> Archive
    CheckWait -- No --> Skip
    Archive --> Delete["SessionService.delete_session()"]
    Delete --> Purge["Remove from _session_keys"]

    style Task fill:none,stroke:#000,stroke-width:1px
    style SessionManager fill:none,stroke:#000,stroke-width:1px
```

**Sources:**  
[integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:70-132](),  
[integrations/adk-middleware/python/tests/test_session_memory.py:65-117]()  

---

## Backend Services Integration

- **Session Service (`BaseSessionService`)**: Integrates with in-memory (`InMemorySessionService`), request-state (`RequestStateSessionService`), or cloud-managed backend services [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:13-130]().
- **Memory Service (`BaseMemoryService`)**: Optionally captures session data upon cleanup to persist long-term agent memory [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:70-91]().

**Sources:**  
[integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:13-130]()

---

