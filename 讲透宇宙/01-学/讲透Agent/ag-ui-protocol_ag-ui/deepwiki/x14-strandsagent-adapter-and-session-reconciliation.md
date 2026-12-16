<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page StrandsAgent Adapter and Session Reconciliation · fetched 2026-11-13 -->

# 7.4.1 StrandsAgent Adapter and Session Reconciliation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/aws-strands/python/src/ag_ui_strands/agent.py](integrations/aws-strands/python/src/ag_ui_strands/agent.py)
- [integrations/aws-strands/python/src/ag_ui_strands/client_proxy_tool.py](integrations/aws-strands/python/src/ag_ui_strands/client_proxy_tool.py)
- [integrations/aws-strands/python/src/ag_ui_strands/frontend_tool_interrupt.py](integrations/aws-strands/python/src/ag_ui_strands/frontend_tool_interrupt.py)
- [integrations/aws-strands/python/src/ag_ui_strands/interrupt_checkpoint.py](integrations/aws-strands/python/src/ag_ui_strands/interrupt_checkpoint.py)
- [integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py](integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py)
- [integrations/aws-strands/python/tests/hook_helpers.py](integrations/aws-strands/python/tests/hook_helpers.py)
- [integrations/aws-strands/python/tests/interrupt_state_stub.py](integrations/aws-strands/python/tests/interrupt_state_stub.py)
- [integrations/aws-strands/python/tests/provider_binding.py](integrations/aws-strands/python/tests/provider_binding.py)
- [integrations/aws-strands/python/tests/test_client_proxy_tool.py](integrations/aws-strands/python/tests/test_client_proxy_tool.py)
- [integrations/aws-strands/python/tests/test_context_forwarding.py](integrations/aws-strands/python/tests/test_context_forwarding.py)
- [integrations/aws-strands/python/tests/test_frontend_tool_halt_stops_loop.py](integrations/aws-strands/python/tests/test_frontend_tool_halt_stops_loop.py)
- [integrations/aws-strands/python/tests/test_frontend_tool_native_wait.py](integrations/aws-strands/python/tests/test_frontend_tool_native_wait.py)
- [integrations/aws-strands/python/tests/test_frontend_tool_wait_endpoint.py](integrations/aws-strands/python/tests/test_frontend_tool_wait_endpoint.py)
- [integrations/aws-strands/python/tests/test_history_replay.py](integrations/aws-strands/python/tests/test_history_replay.py)
- [integrations/aws-strands/python/tests/test_interrupt.py](integrations/aws-strands/python/tests/test_interrupt.py)
- [integrations/aws-strands/python/tests/test_reconciliation_decline.py](integrations/aws-strands/python/tests/test_reconciliation_decline.py)
- [integrations/aws-strands/python/tests/test_session_manager.py](integrations/aws-strands/python/tests/test_session_manager.py)
- [integrations/aws-strands/python/tests/test_session_reconcile.py](integrations/aws-strands/python/tests/test_session_reconcile.py)
- [integrations/aws-strands/python/tests/test_strands_minimum_version.py](integrations/aws-strands/python/tests/test_strands_minimum_version.py)
- [integrations/aws-strands/python/tests/test_template_agent_propagation.py](integrations/aws-strands/python/tests/test_template_agent_propagation.py)
- [integrations/aws-strands/python/tests/test_thread_agent_kwargs.py](integrations/aws-strands/python/tests/test_thread_agent_kwargs.py)
- [integrations/aws-strands/python/tests/test_tool_error_status.py](integrations/aws-strands/python/tests/test_tool_error_status.py)
- [integrations/aws-strands/typescript/src/__tests__/agent-config-forwarded-real-sdk.test.ts](integrations/aws-strands/typescript/src/__tests__/agent-config-forwarded-real-sdk.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/agent-config-forwarded.test.ts](integrations/aws-strands/typescript/src/__tests__/agent-config-forwarded.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/client-result-parity.test.ts](integrations/aws-strands/typescript/src/__tests__/client-result-parity.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/cold-continuation-replay-disabled.test.ts](integrations/aws-strands/typescript/src/__tests__/cold-continuation-replay-disabled.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/continuation-decision.test.ts](integrations/aws-strands/typescript/src/__tests__/continuation-decision.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/frontend-tool-restart.test.ts](integrations/aws-strands/typescript/src/__tests__/frontend-tool-restart.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/interrupt-real-sdk.test.ts](integrations/aws-strands/typescript/src/__tests__/interrupt-real-sdk.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/strands-sdk-harness.ts](integrations/aws-strands/typescript/src/__tests__/strands-sdk-harness.ts)
- [integrations/aws-strands/typescript/src/__tests__/thread-agent-config-real-sdk.test.ts](integrations/aws-strands/typescript/src/__tests__/thread-agent-config-real-sdk.test.ts)
- [integrations/aws-strands/typescript/src/model-context.ts](integrations/aws-strands/typescript/src/model-context.ts)

</details>



## Purpose and Scope

This page documents the AWS Strands integration within the AG-UI protocol focusing on the `StrandsAgent` adapter implementation and the session reconciliation mechanism [integrations/aws-strands/python/src/ag_ui_strands/agent.py:1-4](). The adapter translates Strands native streaming events into the AG-UI event protocol, implements per-thread agent isolation, propagates template agent settings, and ensures transparent session state reconciliation between client and server [integrations/aws-strands/python/src/ag_ui_strands/agent.py:1-63]().

Sources: `integrations/aws-strands/python/src/ag_ui_strands/agent.py:1-63`()

---

## 1. StrandsAgent Adapter Overview

### Role

The `StrandsAgent` wraps an instance of a native `strands.Agent` (`StrandsAgentCore`) from the Strands SDK, adapting its streaming API into AG-UI protocol event streams [integrations/aws-strands/python/src/ag_ui_strands/agent.py:36-39](). It translates native events like content deltas, tool calls, and interruptions into AG-UI event types [integrations/aws-strands/python/tests/test_interrupt.py:1-10]().

### Per-Thread Agent Isolation

The adapter manages **per-thread agents** keyed by unique `thread_id`. Instead of running the template agent directly, it replicates a fresh `strands.Agent` for each thread using constructor parameters extracted from the template [integrations/aws-strands/python/tests/test_template_agent_propagation.py:1-15]().

- Explicit parameters such as `messages`, `hooks`, `session_manager`, and `plugins` are excluded from auto-forwarding because they must be bound per-thread or consumed dynamically [integrations/aws-strands/python/src/ag_ui_strands/agent.py:54-63]().
- The `session_manager` is supplied per-thread via `StrandsAgentConfig.session_manager_provider` so each thread retains a unique session ID [integrations/aws-strands/python/src/ag_ui_strands/agent.py:47-49]().
- The adapter maintains a private map (`_agents_by_thread`) to store active per-thread agent instances [integrations/aws-strands/python/tests/test_template_agent_propagation.py:119-131]().

### Template Agent Propagation

- Constructor parameters are derived using Python `inspect` introspection utilities [integrations/aws-strands/python/tests/test_template_agent_propagation.py:1-15]().
- Attribute probing handles multiple internal naming conventions used across Strands releases (`_candidate_attributes()`) [integrations/aws-strands/python/src/ag_ui_strands/agent.py:99-131]().

Sources: `integrations/aws-strands/python/src/ag_ui_strands/agent.py:36-131()`, `integrations/aws-strands/python/tests/test_template_agent_propagation.py:1-15`()

---

## 2. Event Translation and Streaming

The adapter starts a run by emitting a `RunStartedEvent`, delegates to `StrandsAgentCore.stream_async()`, and translates output blocks into AG-UI events [integrations/aws-strands/python/tests/test_interrupt.py:90-95]().

- On normal completion, a `RunFinishedEvent` is emitted [integrations/aws-strands/python/tests/test_frontend_tool_halt_stops_loop.py:164-173]().
- On failure, a `RunErrorEvent` is emitted with standardized error codes (e.g., `STRANDS_FORCE_STOP`, `FRONTEND_TOOL_IDENTITY_ERROR`, `ADAPTER_BUG`, `SESSION_MANAGER_ERROR`) [integrations/aws-strands/python/tests/test_session_manager.py:163-185]().
- Text appended automatically by Strands after frontend tool calls is pruned to avoid contaminating client round-trips [integrations/aws-strands/python/src/ag_ui_strands/client_proxy_tool.py:29-32]().

Sources: `integrations/aws-strands/python/src/ag_ui_strands/agent.py:1-5]`, `integrations/aws-strands/python/tests/test_session_manager.py:163-185`()

---

## 3. Session Reconciliation

### Problem

Frontend tools execute client-side and return a server-side placeholder result (`"Forwarded to client"`). The real tool result arrives asynchronously in subsequent runs inside `RunAgentInput.messages` under the same persistent `toolUseId` [integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py:1-15]().

### Mechanism

The adapter records frontend call IDs and tool metadata in session state keys:
- `AG_UI_FRONTEND_CALL_IDS_STATE_KEY` (`"__ag_ui_wire_to_native__"`): Stores a JSON list of frontend tool call IDs in order [integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py:28-44]().
- `AG_UI_TOOL_CALL_MAP_STATE_KEY` (`"__ag_ui_tool_call_map__"`): Stores metadata (name, arguments, input) for each frontend call [integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py:46-54]().

On subsequent runs, reconciliation routines (`reconcile_snapshot_tool_results()`, `reconcile_frontend_tool_results()`) locate placeholders in persisted history and overwrite them with actual client results [integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py:118-154]().

Sources: `integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py:1-154()`, `integrations/aws-strands/python/src/ag_ui_strands/client_proxy_tool.py:29-32`()

---

## 4. Error Codes and Termination Reasons

- `STRANDS_FORCE_STOP`: Run terminated by Strands SDK [integrations/aws-strands/python/src/ag_ui_strands/agent.py:1-5]()
- `FRONTEND_TOOL_IDENTITY_ERROR`: Frontend tool call missing safe native ID [integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py:28-44]()
- `ADAPTER_BUG`: Internal adapter failure (`TypeError`, `AttributeError`) [integrations/aws-strands/python/src/ag_ui_strands/agent.py:46-63]()
- `SESSION_MANAGER_ERROR`: Failure invoking the `session_manager_provider` [integrations/aws-strands/python/tests/test_session_manager.py:163-185]()

Sources: `integrations/aws-strands/python/src/ag_ui_strands/agent.py:46-63()`, `integrations/aws-strands/python/tests/test_session_manager.py:163-185`()

---

## 5. Data Flow Diagram: Agent Event Processing Pipeline

Title: "StrandsAgent Event Processing and Code Entity Mapping"

```mermaid
flowchart TD
    UIClient["RunAgentInput"]
    HttpAgent["ag_ui.client.HttpAgent"]
    FastAPIEndpoint["add_strands_fastapi_endpoint"]
    StrandsAgentAdapter["ag_ui_strands.StrandsAgent"]
    TemplateCore["strands.Agent Template"]
    ThreadAgents["StrandsAgentCore instances\n(_agents_by_thread)"]
    NativeSDK["StrandsAgentCore.stream_async()"]

    UIClient -->|HTTP POST| HttpAgent
    HttpAgent -->|SSE Stream| FastAPIEndpoint
    FastAPIEndpoint -->|Calls run()| StrandsAgentAdapter
    StrandsAgentAdapter -->|Clones via _extract_agent_kwargs| TemplateCore
    TemplateCore -->|Instantiates per-thread| ThreadAgents
    ThreadAgents -->|Drives execution| NativeSDK
    NativeSDK -->|Yields native dicts| StrandsAgentAdapter
    StrandsAgentAdapter -->|Translates to EventType| FastAPIEndpoint
```

**Legend:**
- Bridges natural language concepts (Client Application, FastAPI Endpoint, Adapter) to exact repository code entities (`HttpAgent`, `add_strands_fastapi_endpoint`, `StrandsAgent`, `StrandsAgentCore`).

Sources: `integrations/aws-strands/python/src/ag_ui_strands/agent.py:30-114()`, `integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:1-50`()

---

## 6. Data Flow Diagram: Session Reconciliation for Frontend Tool Results

Title: "Session Reconciliation Pipeline and Code Entity Mapping"

```mermaid
flowchart TD
    AdapterRun["StrandsAgent.run()"]
    SessionManager["strands.session.SessionManager"]
    CallIdsKey["AG_UI_FRONTEND_CALL_IDS_STATE_KEY"]
    ToolMapKey["AG_UI_TOOL_CALL_MAP_STATE_KEY"]
    ProxyTool["ag_ui_strands.create_proxy_tool"]
    Placeholder["PROXY_RESULT_PLACEHOLDER\n('Forwarded to client')"]
    ReconcileFunc["session_reconcile.reconcile_frontend_tool_results"]

    AdapterRun -->|Records emitted IDs| CallIdsKey
    CallIdsKey -->|Stored in| SessionManager
    AdapterRun -->|Stores metadata| ToolMapKey
    ToolMapKey -->|Stored in| SessionManager
    ProxyTool -->|Returns placeholder| Placeholder
    Placeholder -->|Persisted in history| SessionManager
    SessionManager -->|Next run messages| ReconcileFunc
    ReconcileFunc -->|Overwrites placeholder| SessionManager
```

**Explanation:**
- Associates conceptual reconciliation phases with code symbols (`AG_UI_FRONTEND_CALL_IDS_STATE_KEY`, `create_proxy_tool`, `reconcile_frontend_tool_results`).

Sources: `integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py:1-54()`, `integrations/aws-strands/python/src/ag_ui_strands/client_proxy_tool.py:29-133`()

---

## 7. Key Classes and Functions

- `StrandsAgent`: Main adapter class managing per-thread agent isolation and event loops [integrations/aws-strands/python/src/ag_ui_strands/agent.py:36-63]()
- `_extract_agent_kwargs()`: Introspects template agent constructor parameters [integrations/aws-strands/python/tests/test_template_agent_propagation.py:36-48]()
- `recorded_frontend_call_ids()`: Reads recorded frontend call IDs from agent session state [integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py:57-76]()
- `create_proxy_tool()`: Converts AG-UI `Tool` definitions into Strands dynamic `PythonAgentTool` objects [integrations/aws-strands/python/src/ag_ui_strands/client_proxy_tool.py:70-133]()

Sources: `integrations/aws-strands/python/src/ag_ui_strands/agent.py:36-63()`, `integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py:57-76()`, `integrations/aws-strands/python/src/ag_ui_strands/client_proxy_tool.py:70-133`()

---

## 8. Error Code Summary

| Error Code | Meaning / Handling Context |
|------------|----------------------------|
| `STRANDS_FORCE_STOP` | Forced termination by Strands SDK |
| `FRONTEND_TOOL_IDENTITY_ERROR` | Frontend tool missing safe native ID for reconciliation |
| `ADAPTER_BUG` | Internal adapter failure (`TypeError`, `AttributeError`) |
| `SESSION_MANAGER_ERROR` | Exception raised by `session_manager_provider` |

Sources: `integrations/aws-strands/python/src/ag_ui_strands/agent.py:46-63()`, `integrations/aws-strands/python/tests/test_session_manager.py:163-185`()

---

## References

Sources used in this page:
- `integrations/aws-strands/python/src/ag_ui_strands/agent.py:1-185`()
- `integrations/aws-strands/python/src/ag_ui_strands/session_reconcile.py:1-154`()
- `integrations/aws-strands/python/src/ag_ui_strands/client_proxy_tool.py:1-187`()
- `integrations/aws-strands/python/tests/test_template_agent_propagation.py:1-131`()
- `integrations/aws-strands/python/tests/test_session_manager.py:1-185`()
- `integrations/aws-strands/python/tests/test_interrupt.py:1-95`()

---

