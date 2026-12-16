<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page ADKAgent Core Architecture · fetched 2026-11-13 -->

# ADKAgent Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dojo/e2e/tests/adkMiddlewareTests/a2uiDynamicSchema.spec.ts](apps/dojo/e2e/tests/adkMiddlewareTests/a2uiDynamicSchema.spec.ts)
- [apps/dojo/e2e/tests/adkMiddlewareTests/a2uiFixedSchema.spec.ts](apps/dojo/e2e/tests/adkMiddlewareTests/a2uiFixedSchema.spec.ts)
- [apps/dojo/e2e/tests/adkMiddlewareTests/a2uiRecovery.spec.ts](apps/dojo/e2e/tests/adkMiddlewareTests/a2uiRecovery.spec.ts)
- [integrations/adk-middleware/python/ARCHITECTURE.md](integrations/adk-middleware/python/ARCHITECTURE.md)
- [integrations/adk-middleware/python/CHANGELOG.md](integrations/adk-middleware/python/CHANGELOG.md)
- [integrations/adk-middleware/python/CONFIGURATION.md](integrations/adk-middleware/python/CONFIGURATION.md)
- [integrations/adk-middleware/python/README.md](integrations/adk-middleware/python/README.md)
- [integrations/adk-middleware/python/STREAMING_FC_ARGS_RECONSTRUCTION.md](integrations/adk-middleware/python/STREAMING_FC_ARGS_RECONSTRUCTION.md)
- [integrations/adk-middleware/python/USAGE.md](integrations/adk-middleware/python/USAGE.md)
- [integrations/adk-middleware/python/examples/other/complete_setup.py](integrations/adk-middleware/python/examples/other/complete_setup.py)
- [integrations/adk-middleware/python/examples/pyproject.toml](integrations/adk-middleware/python/examples/pyproject.toml)
- [integrations/adk-middleware/python/examples/server/api/a2ui_dynamic_schema.py](integrations/adk-middleware/python/examples/server/api/a2ui_dynamic_schema.py)
- [integrations/adk-middleware/python/examples/server/api/a2ui_fixed_schema.py](integrations/adk-middleware/python/examples/server/api/a2ui_fixed_schema.py)
- [integrations/adk-middleware/python/examples/server/api/a2ui_fixed_schema_schemas/flight_schema.json](integrations/adk-middleware/python/examples/server/api/a2ui_fixed_schema_schemas/flight_schema.json)
- [integrations/adk-middleware/python/examples/server/api/a2ui_fixed_schema_schemas/hotel_schema.json](integrations/adk-middleware/python/examples/server/api/a2ui_fixed_schema_schemas/hotel_schema.json)
- [integrations/adk-middleware/python/examples/server/api/a2ui_recovery.py](integrations/adk-middleware/python/examples/server/api/a2ui_recovery.py)
- [integrations/adk-middleware/python/examples/uv.lock](integrations/adk-middleware/python/examples/uv.lock)
- [integrations/adk-middleware/python/pyproject.toml](integrations/adk-middleware/python/pyproject.toml)
- [integrations/adk-middleware/python/src/ag_ui_adk/a2ui_google_sdk.py](integrations/adk-middleware/python/src/ag_ui_adk/a2ui_google_sdk.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/a2ui_tool.py](integrations/adk-middleware/python/src/ag_ui_adk/a2ui_tool.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py](integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/endpoint.py](integrations/adk-middleware/python/src/ag_ui_adk/endpoint.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py](integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py](integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py)
- [integrations/adk-middleware/python/tests/test_a2ui_dependency.py](integrations/adk-middleware/python/tests/test_a2ui_dependency.py)
- [integrations/adk-middleware/python/tests/test_a2ui_google_sdk.py](integrations/adk-middleware/python/tests/test_a2ui_google_sdk.py)
- [integrations/adk-middleware/python/tests/test_a2ui_import_hygiene.py](integrations/adk-middleware/python/tests/test_a2ui_import_hygiene.py)
- [integrations/adk-middleware/python/tests/test_a2ui_tool.py](integrations/adk-middleware/python/tests/test_a2ui_tool.py)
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
- [integrations/adk-middleware/python/uv.lock](integrations/adk-middleware/python/uv.lock)

</details>



## Purpose and Scope

This document details the `ADKAgent` class, the central component of the Google ADK middleware integration within AG-UI. The `ADKAgent` serves as the bridge between the AG-UI protocol's stateless event model and the Google ADK's stateful agent execution environment. It manages session lifecycle, execution orchestration, message filtering, and integration with agent tools, ensuring seamless translation and execution of conversations and tool invocations.

For related concepts and further detail, see adjacent pages on the Event Translation System (**7.3.2**) and FastAPI HTTP interface (**7.3.5**).

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:1-4](), [integrations/adk-middleware/python/README.md:1-25]()

---

## Class Overview

The `ADKAgent` class is the middleware adapter that exposes an asynchronous `run()` method accepting `RunAgentInput` and yielding `BaseEvent` objects corresponding to the updated conversation and tooling outputs [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:158-163](). It wraps and adapts a Google ADK `BaseAgent` instance, managing all interactions with ADK features under the hood.

| Responsibility               | Description                                                        | Code Location                                                          |
|-----------------------------|--------------------------------------------------------------------|------------------------------------------------------------------------|
| Agent Execution             | Wraps ADK `BaseAgent`, managing `Runner` lifecycle, async streaming | [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:1053-1191]() |
| Session Management          | Uses the `SessionManager` singleton for lifecycle and persistence   | [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:171-179](), [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:32-78]() |
| Thread-to-Session ID Mapping| Maps AG-UI `thread_id` to ADK backend `session_id` transparently   | [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:14-23]() |
| Execution Tracking          | Tracks active concurrent runs and limits                            | [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:182-186]() |
| Tool Integration            | Instantiates `ClientProxyToolset` and `AGUIToolset` for tool support | [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:921-932]() |
| Event Translation           | Converts ADK events to AG-UI messages via `EventTranslator`         | [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:1095-1109]() |

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:158-163](), [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:1053-1191](), [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:171-179](), [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:32-78](), [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:182-186](), [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:921-932](), [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:1095-1109]()

---

## Initialization and Configuration

### Constructor Pattern

The constructor of `ADKAgent` supports comprehensive configuration for agent identity, session persistence, tool integration, and runtime behaviors. It facilitates flexible app/user identification and backend service selection.

**Key Initialization Parameters:**

| Category                 | Parameters                                                                                          | Description / Behavior                                         |
|--------------------------|--------------------------------------------------------------------------------------------------|---------------------------------------------------------------|
| Agent/User Identification | - `app_name` (str) Static app name<br/>- `app_name_extractor` (Callable[RunAgentInput, str])<br/>- `user_id` (str) Static user ID<br/>- `user_id_extractor` (Callable[RunAgentInput, str]) | Static or dynamic extraction of app and user identifiers from input context |
| ADK Services              | - `session_service` (ADK session backend)(default: `InMemorySessionService`)<br/>- `artifact_service`<br/>- `memory_service`<br/>- `credential_service`<br/>- `use_in_memory_services` (bool, default `True`) | Setup of service dependencies; auto-instantiates in-memory adapters for quick setup |
| Execution Configuration   | - `execution_timeout_seconds` (default 600s)<br/>- `tool_timeout_seconds` (default 300s)<br/>- `max_concurrent_executions` (default 10) | Control overall and per-tool execution timeouts, concurrent limits |
| Session Management        | - `session_timeout_seconds` (default 1200s)<br/>- `cleanup_interval_seconds`<br/>- `max_sessions_per_user`<br/>- `use_thread_id_as_session_id` (default False) Enables O(1) session recovery instead of O(n) scan<br/>- `hitl_max_wait_seconds` Optional time limit for preserving abandoned HITL sessions<br/>- `track_sessions` (bool, default `True`) Controls whether the session manager tracks sessions in-memory | Controls session lifecycle, cleanup, and mapping behavior      |
| AG-UI Protocol Options    | - `predict_state` (`PredictStateMapping`) for optimistic UI updates<br/>- `emit_messages_snapshot` (bool) emits `MESSAGES_SNAPSHOT` events at run completion<br/>- `streaming_function_call_arguments` (bool) enables streaming function call args<br/>- `emit_interrupt_outcome` (bool, default `False`) controls whether `RUN_FINISHED` carries an interrupt outcome | Protocol-specific options for enhanced streaming and UI features |

The constructor also sanitizes `input.state` updates to prevent overwriting internal backend keys which store metadata critical for session and invocation fidelity [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:92-100]().

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:164-190](), [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:68-79](), [integrations/adk-middleware/python/CHANGELOG.md:21-29]()

---

### from_app() Classmethod

The `from_app()` classmethod enables construction of `ADKAgent` instances starting from a full Google ADK `App` object rather than just a `BaseAgent`. This allows the middleware to profit from the ADK `App` ecosystem features such as plugins, resumability, and event compaction.

Title: "ADKAgent from_app Initialization and Per-Request Execution Flow"
```mermaid
graph LR
    subgraph "ADKAgent_from_app_Initialization"
        APP["google.adk.apps.App"]
        CLASSMETH["ADKAgent.from_app()"]
        EXTRACT["Extract app.name and root_agent"]
        STORE["Store _app reference and plugin_close_timeout"]
        INSTANCE["ADKAgent Instance"]
    end
    
    subgraph "Per_Request_Execution"
        MODIFIED_AG["Modified Agent with ClientProxyToolset"]
        MODEL_COPY["app.model_copy(update={'root_agent': modified_agent})"]
        REQUEST_APP["Per-request shallow copy of App"]
        RUNNER["google.adk.Runner instantiated with App"]
    end
    
    APP --> CLASSMETH
    CLASSMETH --> EXTRACT
    EXTRACT --> STORE
    STORE --> INSTANCE
    INSTANCE --> MODIFIED_AG
    MODIFIED_AG --> MODEL_COPY
    MODEL_COPY --> REQUEST_APP
    REQUEST_APP --> RUNNER
```

**Execution Flow Summary:**

1. Accept a configured ADK `App` instance, which includes the root agent and any plugins [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:203-229]().
2. Extract the app's name and root agent from the `App`.
3. Store a reference to the original `App` and the discovered configuration.
4. On each request, create a shallow `model_copy()` of the `App` with the root agent replaced by an augmented agent wrapped with `ClientProxyToolset` [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:570-573]().
5. Pass the copied `App` instance to the ADK `Runner` for execution [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:531-541]().

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:203-229](), [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:531-541](), [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:570-573]()

---

## Session Management Architecture

### SessionManager Singleton

The `SessionManager` is a production-hardened wrapper around ADK's native session service, providing persistent conversation state management and user/session lifecycle features [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:46-63](). This manager is designed as a singleton, shared across all `ADKAgent` instances by default to coordinate session access and cleanup [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:64-66]().

**Core Features:**

| Feature                    | Description                                        |
|----------------------------|--------------------------------------------------|
| Per-App/User Session Tracking | Maps users to their active sessions, limiting concurrent sessions if configured [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:133-136]() |
| Session Timeout and Cleanup | Automatically marks sessions expired and performs cleanup cycles [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:70-76]() |
| Memory Persistence         | Optionally stores session data in a memory service before deletion [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:74-75]() |
| Thread ID to Session ID Map | Stores AG-UI `thread_id` and associated metadata inside session state for recovery [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:17-22]() |
| Read Cache Optimization    | Uses execution-local `ContextVar` cache to memoize repeated session fetches [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:41-43]() |

**Recovery Algorithms:**

- **O(n) Scan Recovery:** The default mode scans all user's sessions with `list_sessions()` then finds matching sessions carrying the `_ag_ui_thread_id` state key [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:17-18]().
- **O(1) Direct Recovery:** When `use_thread_id_as_session_id=True`, the manager directly reads a session matching the `thread_id` as its `session_id`, avoiding full scans for improved performance [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:76-79]().

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:46-79](), [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:133-136]()

---

### Thread ID to Session ID Mapping

The middleware manages seamless mapping between:

- **AG-UI `thread_id`**: The frontend client-provided conversation/thread identifier [integrations/adk-middleware/python/USAGE.md:61-62]().
- **ADK `session_id`**: The internal backend session identifier, potentially opaque or numeric (e.g., Vertex AI) [integrations/adk-middleware/python/USAGE.md:63]().

This mapping is persisted using internal session state keys to allow recovery of conversation continuity across restarts:

| Key Constant                 | Purpose                                         |
|-----------------------------|-------------------------------------------------|
| `_ag_ui_thread_id`           | Maps to AG-UI thread ID [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:18]() |
| `_ag_ui_app_name`            | App name for scoping [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:19]() |
| `_ag_ui_user_id`             | User ID for scoping [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:20]() |
| `_ag_ui_invocation_id`       | Current invocation tracking [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:22]() |

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:14-23](), [integrations/adk-middleware/python/USAGE.md:57-68]()

---

## Execution Lifecycle

### run() Method Execution Flow

The `run()` method is the core async generator implementing AG-UI event streaming from the given `RunAgentInput`. Its logic blends message filtering, session resolution, routing for tool-result vs new execution flows, and event translation.

Title: "ADKAgent Execution and Event Streaming Pipeline"
```mermaid
graph TD
    subgraph "ADKAgent_run_Pipeline"
        INPUT["RunAgentInput"]
        ENSURE_SESS["_ensure_session_exists()"]
        FILTER_MSG["Filter unseen messages via _processed_message_ids"]
        DETECT_TOOL["_has_pending_tool_calls()"]
        
        subgraph "Routing_Logic"
            IS_TOOL{Is Run a tool-result submission?}
            TOOL_FLOW["_handle_tool_result_submission()"]
            NEW_FLOW["_start_new_execution()"]
        end
        
        BG_RUN["_run_adk_in_background()"]
        TRANS["EventTranslator.translate()"]
        QUEUE["_HitlDeferringQueue"]
        YIELD["Yield BaseEvent"]
    end

    INPUT --> ENSURE_SESS
    ENSURE_SESS --> FILTER_MSG
    FILTER_MSG --> DETECT_TOOL
    DETECT_TOOL --> IS_TOOL
    IS_TOOL -- Yes --> TOOL_FLOW
    IS_TOOL -- No --> NEW_FLOW
    TOOL_FLOW --> BG_RUN
    NEW_FLOW --> BG_RUN
    BG_RUN --> TRANS
    TRANS --> QUEUE
    QUEUE --> YIELD
```

**Description of Key Steps:**

- **Session Resolution:** Calls `_ensure_session_exists` to bind `thread_id` to backend session state [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:612-628]().
- **Message Filtering:** Filters out previously processed messages using the session's processed message ledger to avoid replaying duplicate events [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:841-864]().
- **Execution Path Routing:**
  - If the run includes tool result messages, routes to `_handle_tool_result_submission()` which processes and acknowledges tool call completions [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:705-711]().
  - Otherwise, starts a new run via `_start_new_execution()` initiating ADK `Runner` [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:775-777]().

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:582-777](), [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:841-864]()

---

### Thought and Reasoning Handling

`ADKAgent` includes support for reasoning and thought parts in events, aligned with Google Genai SDK capabilities handled through the `EventTranslator` [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:85-110]().

- It feature-detects thought support in the underlying Google GenAI SDK and emits reasoning events when appropriate [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:85-110]().
- This allows transparent handling of special reasoning content with no additional client effort [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:101-105]().

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/event_translator.py:85-110]()

---

### Background Execution and Event Deferral

The private `_run_adk_in_background()` executes the ADK agent's run asynchronously, producing events that propagate via a custom async queue to the AG-UI event stream consumer [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:157-162]().

- To avoid conflicts arising from ADK's DatabaseSessionService optimistic concurrency control on HITL endings, it uses a specialized `_HitlDeferringQueue` [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:157-162]().
- This queue defers only `ToolCallEndEvent` instances for tools flagged as HITL, ensuring that the session state update with pending tool calls occurs before their completion events are emitted [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:157-162]().
- All other events stream immediately to maintain low latency and fidelity in the event stream.

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:157-162]()

---

## Summary Diagrams: Linking Natural Language Concepts to Code Entities

Title: "Mapping User Interaction and Session Management to ADKAgent Core Components"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UI["Frontend Client"]
        UserID["User ID Extraction"]
        AppID["App Name Extraction"]
        SessionMgmt["Session Lifecycle"]
        ToolCalls["Tool Calls and HITL"]
        Execution["Run Execution Flow"]
    end

    subgraph "Code_Entity_Space"
        ADKAgent["ADKAgent class"]
        SessMgr["SessionManager singleton"]
        EventTrans["EventTranslator"]
        ClientProxy["ClientProxyToolset"]
        HitlQueue["_HitlDeferringQueue"]
        Runner["google.adk.Runner"]
    end

    UI -->|RunAgentInput| ADKAgent
    UserID -->|_get_user_id|_get_app_name| ADKAgent
    AppID -->|_get_user_id|_get_app_name| ADKAgent
    SessionMgmt -->|Session lookup and cleanup| SessMgr
    SessMgr -->|session mapping| ADKAgent
    ToolCalls -->|HITL management| ClientProxy
    ClientProxy --> HitlQueue
    Execution -->|asynchronous run| Runner
    Runner -->|emit ADK events| EventTrans
    EventTrans -->|AG-UI events| ADKAgent
```

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:158-229](), [integrations/adk-middleware/python/src/ag_ui_adk/session_manager.py:46-79]()

---

Title: "Code Entity Flow from Initialization to Event Stream in ADKAgent"
```mermaid
graph TD
    subgraph "Initialization_and_Configuration"
        ADKAgentCtor["ADKAgent.__init__"]
        FromApp["ADKAgent.from_app()"]
        SessionMgrInit["SessionManager Initialization"]
    end

    subgraph "Execution_Pipeline"
        RunEntry["ADKAgent.run()"]
        EnsureSess["_ensure_session_exists()"]
        MsgFilter["_filter_unseen_messages()"]
        ToolResultBranch["_handle_tool_result_submission()"]
        NewRunBranch["_start_new_execution()"]
        BackgroundRun["_run_adk_in_background()"]
        EventTrans["EventTranslator.translate()"]
        EventQueue["_HitlDeferringQueue"]
    end
    
    ADKAgentCtor --> SessionMgrInit
    FromApp --> ADKAgentCtor
    RunEntry --> EnsureSess --> MsgFilter
    MsgFilter -->|pending tool calls| ToolResultBranch
    MsgFilter -->|no prior calls| NewRunBranch
    ToolResultBranch --> BackgroundRun
    NewRunBranch --> BackgroundRun
    BackgroundRun --> EventTrans --> EventQueue
```

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:158-229](), [integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:582-777]()

---

