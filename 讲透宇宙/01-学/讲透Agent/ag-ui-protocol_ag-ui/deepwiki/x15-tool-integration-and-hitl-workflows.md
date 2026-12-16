<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page Tool Integration and HITL Workflows · fetched 2026-11-13 -->

# Tool Integration and HITL Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/adk-middleware/python/examples/server/api/human_in_the_loop.py](integrations/adk-middleware/python/examples/server/api/human_in_the_loop.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/agui_toolset.py](integrations/adk-middleware/python/src/ag_ui_adk/agui_toolset.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py](integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py)
- [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_toolset.py](integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_toolset.py)
- [integrations/adk-middleware/python/tests/test_adk_2_0_compat.py](integrations/adk-middleware/python/tests/test_adk_2_0_compat.py)
- [integrations/adk-middleware/python/tests/test_agui_toolset_concurrency.py](integrations/adk-middleware/python/tests/test_agui_toolset_concurrency.py)
- [integrations/adk-middleware/python/tests/test_client_proxy_tool.py](integrations/adk-middleware/python/tests/test_client_proxy_tool.py)

</details>



## Purpose and Scope

This document details the tool integration architecture and human-in-the-loop (HITL) workflows implemented within the Google ADK Middleware for the AG-UI protocol. It covers how client-side tools declared via AG-UI are bridged into ADK agents, the implementation of `AGUIToolset` and `ClientProxyToolset`, schema sanitization for GenAI compatibility, predictive state updates, pending tool call tracking, and the mechanics of agent pause/resume patterns.

---

## Tool Integration Architecture

The ADK middleware maps AG-UI tool definitions into Google ADK toolsets, allowing remote client-side tools to be invoked seamlessly during agent execution while tracking state for interactive approvals.

### Overview Diagram: Tool Integration and HITL Workflow

```mermaid
graph TB
    subgraph AGUI["AG-UI Client Layer"]
        CliTools["RunAgentInput_tools<br/>(AG-UI Tool definitions)"]
        ToolMessages["ToolMessage results"]
    end
    
    subgraph Middleware["ADK Middleware Layer"]
        AGUITs["AGUIToolset<br/>BaseToolset Wrapper"]
        CPTSet["ClientProxyToolset<br/>Dynamic Toolset"]
        CPT1["ClientProxyTool<br/>Tool Instance"]
        EventQ["asyncio.Queue<br/>Event Queue"]
        LongRunningIDs["_long_running_tool_ids<br/>Set_str"]
        PendingCalls["ExecutionState.pending_tool_calls<br/>Set_str"]
        Translator["ADKAgent Event Translator"]
        SessionMgr["SessionManager<br/>(Session Persistence)"]
    end
    
    subgraph ADKAgentLayer["Google ADK Agent Layer"]
        ADKAgent["LlmAgent / Agent"]
        ToolCtx["ToolContext"]
    end

    CliTools -->|Provides| AGUITs
    AGUITs -->|Replaced at run-time| CPTSet
    CPTSet -->|Generates| CPT1

    ADKAgent -->|Calls Tool| CPT1
    CPT1 -->|Adds Call ID| LongRunningIDs
    CPT1 -->|Emits Call Events| EventQ

    EventQ -->|Streams to Client| CliTools
    ToolMessages -->|Tool Result| CPT1

    LongRunningIDs -->|Used to gate Persistence| PendingCalls
    PendingCalls -->|Persisted via SessionMgr| SessionMgr

    Translator -->|Converts ADK Events| EventQ
    Translator -->|Marks Pending Calls| PendingCalls
```

**Explanation:**
- The client provides tool specifications through `RunAgentInput` [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_toolset.py:20-44]().
- `AGUIToolset` acts as an initial placeholder that `ADKAgent` replaces per-run with a distinct `ClientProxyToolset` instance, guaranteeing concurrency safety [integrations/adk-middleware/python/src/ag_ui_adk/agui_toolset.py:1-80]().
- `ClientProxyToolset` instantiates `ClientProxyTool` objects which emit AG-UI lifecycle events (`TOOL_CALL_START`, `TOOL_CALL_ARGS`, `TOOL_CALL_END`) to an `asyncio.Queue` [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_toolset.py:83-140](), [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:122-147]().
- Tool results returned via `ToolMessage` resume the agent run, governed by `ExecutionState.pending_tool_calls` [integrations/adk-middleware/python/src/ag_ui_adk/execution_state.py:40-60]().

Sources:
[integrations/adk-middleware/python/src/ag_ui_adk/adk_agent.py:1100-1150](),
[integrations/adk-middleware/python/src/ag_ui_adk/agui_toolset.py:1-80](),
[integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_toolset.py:20-140](),
[integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:122-147](),
[integrations/adk-middleware/python/src/ag_ui_adk/execution_state.py:40-60]()

---

## Toolset and Proxy Tool Implementation

### AGUIToolset and Per-Run Replacement

`AGUIToolset` inherits from ADK's `BaseToolset` and serves as a placeholder declared on agents at construction time [integrations/adk-middleware/python/src/ag_ui_adk/agui_toolset.py:33-80](). Because toolsets must maintain isolated queues and filters per execution, `ADKAgent` replaces the placeholder in the per-run agent copy with a concrete `ClientProxyToolset` [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_toolset.py:20-82]().

### Schema Sanitization (`_clean_schema_for_genai`)

Client tools defined in frontends (such as CopilotKit via Zod) often emit JSON Schemas containing properties rejected by Google GenAI's `types.Schema` or Gemini's function calling API (e.g., `additionalProperties`, `$schema`, `oneOf`). `ClientProxyTool` runs `_clean_schema_for_genai` to sanitize schemas recursively:
- Strips `$`-prefixed infrastructure keys (`$schema`, `$ref`, etc.) [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:61-78]().
- Removes Gemini-rejected keys like `additionalProperties` [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:79-82]().
- Maps `examples` to `example` and `oneOf` to `anyOf` [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:83-100]().

### Class Diagram: Toolset Classes

```mermaid
classDiagram
    class BaseToolset {
        <<abstract>>
        +get_tools(context) List~BaseTool~
    }
    
    class AGUIToolset {
        +tool_filter: Union~ToolPredicate, List~str~~
        +tool_name_prefix: str
        +__init__(tool_filter, tool_name_prefix)
        +get_tools(readonly_context) List~BaseTool~
    }

    class ClientProxyToolset {
        -ag_ui_tools: List~AGUITool~
        -event_queue: asyncio.Queue
        -predict_state: List~PredictStateMapping~
        -_emitted_predict_state: Set~str~
        -_accumulated_predict_state: Dict~str, Any~
        -_long_running_tool_ids: Set~str~
        +__init__(ag_ui_tools, event_queue, tool_filter, tool_name_prefix, predict_state)
        +get_tools(readonly_context) List~BaseTool~
    }
    
    class ClientProxyTool {
        -ag_ui_tool: AGUITool
        -event_queue: asyncio.Queue
        +__init__(ag_ui_tool, event_queue, ...)
        +run_async(args, tool_context) Any
        -_get_declaration() types.FunctionDeclaration
    }
    
    BaseToolset <|-- AGUIToolset
    BaseToolset <|-- ClientProxyToolset
    ClientProxyToolset --> ClientProxyTool : creates
    ClientProxyTool --> AGUITool : references
```

Sources:
[integrations/adk-middleware/python/src/ag_ui_adk/agui_toolset.py:33-80](),
[integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_toolset.py:20-140](),
[integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:61-147]()

---

## ClientProxyTool Execution Flow

When an agent invokes a client-side tool, `ClientProxyTool.run_async()` executes to stream protocol events and suspend local execution.

### Sequence Diagram: ClientProxyTool Execution

```mermaid
sequenceDiagram
    participant ADKAgent as "ADK Agent"
    participant CPT as "ClientProxyTool"
    participant EventQueue as "Event Queue"
    participant LongRunningSet as "_long_running_tool_ids"
    participant Client as "AG-UI Client"
    
    ADKAgent->>CPT: run_async(args, tool_context)
    
    note over CPT: Extract `function_call_id` as `tool_call_id`
    CPT->>LongRunningSet: Add `tool_call_id`
    
    CPT->>EventQueue: ToolCallStartEvent(tool_call_id, tool_name)
    CPT->>EventQueue: ToolCallArgsEvent(tool_call_id, args)
    
    alt Predictive State enabled
        CPT->>EventQueue: CustomEvent(predictive state update)
    end
    
    CPT->>EventQueue: ToolCallEndEvent(tool_call_id)
    EventQueue-->>Client: Events streamed via SSE
    
    CPT->>ADKAgent: Returns None (long-running call)
```

**Explanation:**
- `run_async()` extracts the ADK `function_call_id` as the `tool_call_id` [integrations/adk-middleware/python/tests/test_client_proxy_tool.py:101-125]().
- Registers the call ID in `_long_running_tool_ids` to signal that this tool requires external resolution [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:110-120]().
- Emits `ToolCallStartEvent`, `ToolCallArgsEvent`, and `ToolCallEndEvent` to the `event_queue` [integrations/adk-middleware/python/tests/test_client_proxy_tool.py:121-137]().
- Returns `None`, signaling to ADK that execution is suspended pending an asynchronous tool result [integrations/adk-middleware/python/tests/test_client_proxy_tool.py:113-116]().

Sources:
[integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:111-147](),
[integrations/adk-middleware/python/tests/test_client_proxy_tool.py:100-140]()

---

## Predictive State Updates

`PredictStateMapping` configuration enables live synchronization between tool arguments and session state before a tool call finishes executing [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:130-155]().

| Field               | Type   | Description                                                    |
|---------------------|--------|----------------------------------------------------------------|
| `state_key`         | `str`  | Target key in session state to update                          |
| `tool`              | `str`  | Name of the tool triggering the mapping                        |
| `tool_argument`     | `str`  | Argument name containing the value to project                  |
| `emit_confirm_tool` | `bool` | Whether to emit a confirmation tool call upon completion       |

Sources:
[integrations/adk-middleware/python/src/ag_ui_adk/config.py:12-41](),
[integrations/adk-middleware/python/tests/test_predictive_state.py:90-190]()

---

## Human-in-the-Loop (HITL) Workflows

HITL workflows allow agents to pause execution, present tool outputs or plans for user approval or modification, and resume once feedback is supplied.

### Pending Tool Call Tracking and Persistence

- `ExecutionState.pending_tool_calls` tracks open tool call IDs awaiting responses [integrations/adk-middleware/python/src/ag_ui_adk/execution_state.py:45-55]().
- When `TOOL_CALL_END` is emitted for a long-running tool, its ID is recorded so session persistence (`SessionManager`) can checkpoint the paused state.
- Resumption occurs when the client submits a `ToolMessage`, which matches pending calls and triggers agent continuation.

### Sequence Diagram: HITL Resumption Flow

```mermaid
sequenceDiagram
    participant Client as "AG-UI Client"
    participant Middleware as "ADK Middleware"
    participant ADKAgent as "Google ADK Agent"
    participant SessionMgr as "SessionManager"
    
    Client->>Middleware: Submit ToolResult (ToolMessage)
    Middleware->>SessionMgr: Retrieve session and state
    
    alt Tool call_id remapping needed
        Middleware->>Middleware: Remap partial IDs to persisted IDs
    end
    
    Middleware->>ADKAgent: Resume agent with tool result and invocation_id
    
    ADKAgent->>Middleware: Emit events (text, tool calls)
    Middleware->>Client: Stream events
    
    Middleware->>ExecutionState: Update pending_tool_calls (remove resolved calls)
    Middleware->>SessionMgr: Persist updated session state
```

Sources:
[integrations/adk-middleware/python/src/ag_ui_adk/execution_state.py:45-55](),
[integrations/adk-middleware/python/tests/test_lro_sse_id_remap.py:60-150](),
[integrations/adk-middleware/python/tests/test_pending_tool_calls_gating.py:100-140]()

---

## Bridge Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TB
    NL_Intent["User Natural Language Request<br/>(e.g. Generate task plan)"] -->|Parsed into| AGUI_Tool["Tool(name='generate_task_steps')<br/>ag_ui.core.Tool"]
    
    AGUI_Tool -->|Provided via RunAgentInput| AGUI_Toolset["AGUIToolset<br/>ag_ui_adk.agui_toolset.AGUIToolset"]
    AGUI_Toolset -->|Swapped per run to| CPT_Toolset["ClientProxyToolset<br/>ag_ui_adk.client_proxy_toolset.ClientProxyToolset"]
    
    CPT_Toolset -->|Instantiates| CPT_Tool["ClientProxyTool<br/>ag_ui_adk.client_proxy_tool.ClientProxyTool"]
    CPT_Tool -->|Invoked by| ADK_LlmAgent["LlmAgent<br/>google.adk.agents.LlmAgent"]
    
    ADK_LlmAgent -->|Triggers tool call| LongRunningSet["_long_running_tool_ids<br/>Set[str]"]
    CPT_Tool -->|Puts events into| Event_Queue["asyncio.Queue<br/>Event Queue"]
    
    Event_Queue -->|Streamed via SSE| UI_Client["AG-UI Frontend Client"]
    UI_Client -->|User Approval / Edit| Tool_Msg["ToolMessage<br/>ag_ui.core.ToolMessage"]
    
    Tool_Msg -->|Resumes execution via| Session_Mgr["SessionManager<br/>ag_ui_adk.session_manager.SessionManager"]
    Session_Mgr -->|Updates state via| Exec_State["ExecutionState<br/>ag_ui_adk.execution_state.ExecutionState"]
```

Sources:
[integrations/adk-middleware/python/src/ag_ui_adk/agui_toolset.py:1-80](),
[integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_toolset.py:20-140](),
[integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:122-147](),
[integrations/adk-middleware/python/src/ag_ui_adk/execution_state.py:40-60]()

---

## References

- `AGUIToolset` implementation: [integrations/adk-middleware/python/src/ag_ui_adk/agui_toolset.py:33-80]()
- `ClientProxyToolset` dynamic generation: [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_toolset.py:20-140]()
- `ClientProxyTool` and schema cleaning: [integrations/adk-middleware/python/src/ag_ui_adk/client_proxy_tool.py:61-147]()
- `ExecutionState` and pending calls: [integrations/adk-middleware/python/src/ag_ui_adk/execution_state.py:40-60]()
- HITL task planning example: [integrations/adk-middleware/python/examples/server/api/human_in_the_loop.py:1-135]()

---

