<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page FastAPI Endpoints and HTTP Interface · fetched 2026-11-13 -->

# FastAPI Endpoints and HTTP Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py](integrations/adk-middleware/python/src/ag_ui_adk/__init__.py)
- [integrations/adk-middleware/python/tests/test_endpoint.py](integrations/adk-middleware/python/tests/test_endpoint.py)
- [integrations/adk-middleware/python/tests/test_endpoint_agent_resolver.py](integrations/adk-middleware/python/tests/test_endpoint_agent_resolver.py)
- [integrations/adk-middleware/python/tests/test_endpoint_error_handling.py](integrations/adk-middleware/python/tests/test_endpoint_error_handling.py)
- [integrations/adk-middleware/python/tests/test_sse_starlette_dependency.py](integrations/adk-middleware/python/tests/test_sse_starlette_dependency.py)

</details>



This page documents the HTTP interface layer of the ADK middleware that bridges Google ADK agents with the AG-UI protocol by exposing FastAPI endpoints. It provides a fully detailed technical overview of the following:

- The `add_adk_fastapi_endpoint` function that sets up streaming and state retrieval endpoints on FastAPI apps or routers [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py:17-22]().
- The agent resolution mechanism including the `agent_resolver` callable and the utility `resolve_agent_from_message_history` [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py:18-21]().
- The `/agents/state` endpoint for retrieving session persistent state and message history.
- Key HTTP streaming patterns using Server-Sent Events (SSE) via `sse-starlette` [integrations/adk-middleware/python/tests/test_sse_starlette_dependency.py:70-83]().
- Robust error handling for graceful client communication in streaming [integrations/adk-middleware/python/tests/test_endpoint_error_handling.py:13-164]().
- A2UI endpoints, their integration points, and relevant error propagation patterns.

This HTTP interface serves as the fundamental external communication layer enabling client applications to interact with ADK agents over the AG-UI protocol with reliable streaming and session continuity.

---

## Overview

The ADK middleware connects Google ADK agents with clients using FastAPI, delivering:

- HTTP POST endpoints accepting `RunAgentInput` JSON payloads for agent execution requests.
- Real-time event streaming conforming to the AG-UI protocol via Server-Sent Events (SSE).
- A non-streaming `/agents/state` endpoint for returning full session state and message history snapshots to clients.
- Facilities for dynamic agent routing per request through resolver callbacks [integrations/adk-middleware/python/tests/test_endpoint_agent_resolver.py:179-206]().
- Proper OpenAPI metadata and flexible endpoint path registration [integrations/adk-middleware/python/tests/test_endpoint.py:62-77]().

### Main HTTP Components and Endpoints

| Component | Description |
| :--- | :--- |
| `add_adk_fastapi_endpoint` | Function to add the main POST endpoint and `/agents/state` endpoint to a FastAPI app or router [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py:17-22](). |
| POST `{path}` | Main agent execution endpoint accepting `RunAgentInput` and streaming AG-UI events via SSE [integrations/adk-middleware/python/tests/test_endpoint.py:78-85](). |
| POST `/agents/state` | Endpoint querying session state and message history for a given thread ID without running agent. |
| `create_adk_app()` | Factory function that generates a FastAPI app instance with ADK middleware endpoints pre-registered [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py:20](). |

The streaming endpoint uses the robust `sse-starlette` package's `EventSourceResponse` to provide proper SSE behavior including keep-alive pings and required HTTP headers [integrations/adk-middleware/python/tests/test_sse_starlette_dependency.py:70-83]().

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py:15-22](), [integrations/adk-middleware/python/tests/test_endpoint.py:62-85](), [integrations/adk-middleware/python/tests/test_sse_starlette_dependency.py:70-83]()

---

## Endpoint Registration Architecture

The core FastAPI endpoint registration occurs via `add_adk_fastapi_endpoint`, which installs two POST routes:
- The main streaming endpoint at a configurable `path` (default `/`) [integrations/adk-middleware/python/tests/test_endpoint.py:62-77]()
- The `/agents/state` endpoint for fetching session metadata and message history snapshots

Alternatively, `create_adk_app` constructs a new FastAPI application with these endpoints registered by default [integrations/adk-middleware/python/tests/test_endpoint_agent_resolver.py:208-225]().

### Registration Flow and Runtime Request Handling

```mermaid
graph TB
    subgraph "Registration"
        create_adk_app["create_adk_app"]
        add_adk_fastapi_endpoint["add_adk_fastapi_endpoint"]
    end
    
    subgraph "Endpoints"
        MainEndpoint["POST {path}"]
        StateEndpoint["POST /agents/state"]
    end
    
    subgraph "Config"
        DefaultAgent["ADKAgent"]
        Extractor["extract_state_from_request"]
        Resolver["agent_resolver"]
        Request["Incoming HTTP Request"]
        InputData["RunAgentInput"]
    end
    
    create_adk_app --> add_adk_fastapi_endpoint
    add_adk_fastapi_endpoint --> MainEndpoint
    add_adk_fastapi_endpoint --> StateEndpoint
    
    DefaultAgent --> add_adk_fastapi_endpoint
    Extractor --> add_adk_fastapi_endpoint
    Resolver --> add_adk_fastapi_endpoint
    
    Request -->|POST JSON payload| InputData
    InputData -->|1. State Extraction| Extractor
    InputData -->|2. Agent Resolution| Resolver
    Resolver -->|Determines agent instance| DefaultAgent
    MainEndpoint -->|Runs agent.run(input_data)| DefaultAgent
```

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py:17-22](), [integrations/adk-middleware/python/tests/test_endpoint.py:62-104]()

---

## Main Streaming Endpoint

### Functional Description

The main POST endpoint responds at `/` or custom paths registered via `add_adk_fastapi_endpoint` [integrations/adk-middleware/python/tests/test_endpoint.py:62-77](). It:
1. Receives `RunAgentInput` JSON payloads from clients [integrations/adk-middleware/python/tests/test_endpoint.py:96-103]().
2. Optionally merges extracted state/context via `extract_state_from_request` callback to augment input state [integrations/adk-middleware/python/tests/test_endpoint_agent_resolver.py:133-177]().
3. Resolves per-request `ADKAgent` to execute, using an `agent_resolver` or default [integrations/adk-middleware/python/tests/test_endpoint_agent_resolver.py:133-177]().
4. Calls `.run(input_data)` on the resolved agent to obtain an async generator emitting AG-UI events [integrations/adk-middleware/python/tests/test_endpoint.py:86-103]().
5. Encodes events as JSON and streams them over SSE using `EventSourceResponse` [integrations/adk-middleware/python/tests/test_endpoint.py:125-157]().

### Streaming Execution Flow Diagram

```mermaid
flowchart TD
    Incoming["IncomingHTTPPOST"]
    ExtractState["_merge_extractor_state"]
    ResolveAgent["_resolve_agent"]
    AgentRun["agent.run(input)"]
    EventEncode["model_dump_json"]
    SSEResponse["EventSourceResponse"]
    ClientStream["ClientSSEStream"]

    Incoming --> ExtractState
    ExtractState --> ResolveAgent
    ResolveAgent --> AgentRun
    AgentRun -->|yield event| EventEncode
    EventEncode --> SSEResponse
    SSEResponse --> ClientStream
```

Sources: [integrations/adk-middleware/python/tests/test_endpoint.py:86-182]()

---

## Dynamic Agent Resolution via Message History

To handle multi-agent scenarios and tool-result resumption, the middleware supports resolving an appropriate subagent based on input message history or custom request parameters [integrations/adk-middleware/python/tests/test_endpoint_agent_resolver.py:119-206]():
- `resolve_agent_from_message_history` inspects message history against an agent registry [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py:21]().
- Custom `agent_resolver` callables can inspect request headers, query parameters, or state dictionaries to select the correct agent instance [integrations/adk-middleware/python/tests/test_endpoint_agent_resolver.py:179-206]().

### Resolution Process Diagram

```mermaid
flowchart TD
    InputMsgs["RunAgentInputMessages"]
    LastMsg["InspectLastMessage"]
    ReverseSearch["SearchBackwardForAssistantMessage"]
    AgentKey["ExtractAgentName"]
    AgentRegistry["AgentRegistryLookup"]
    ResolvedAgent["ResolvedADKAgent"]

    InputMsgs --> LastMsg
    LastMsg --> ReverseSearch
    ReverseSearch --> AgentKey
    AgentKey --> AgentRegistry
    AgentRegistry --> ResolvedAgent
```

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py:21](), [integrations/adk-middleware/python/tests/test_endpoint_agent_resolver.py:119-225]()

---

## Error Handling

The HTTP streaming endpoint includes structured error handling to ensure clients receive clear failure notifications rather than abrupt disconnects:
- When event serialization (`model_dump_json`) fails, a `RUN_ERROR` event with code `"ENCODING_ERROR"` is generated and streamed [integrations/adk-middleware/python/tests/test_endpoint.py:159-182]().
- If exceptions arise in the agent's async run generator, a `RUN_ERROR` event with code `"AGENT_ERROR"` is yielded [integrations/adk-middleware/python/tests/test_endpoint_error_handling.py:104-164]().

### Error Handling Diagram

```mermaid
flowchart TD
    AgentRun["AgentAsyncGeneratorRun"]
    EventSerialize["EventModelDumpJson"]
    SerializeSuccess["SendSSEvent"]
    SerializeFailure["EncodingExceptionCaught"]
    AgentError["AgentExecutionException"]
    BuildErrorEvent["BuildRunErrorEvent"]
    SSEWrap["SSEEventWrapper"]
    YieldToClient["YieldToHTTPStream"]

    AgentRun -->|yield| EventSerialize
    EventSerialize -- success --> SerializeSuccess --> YieldToClient
    EventSerialize -- failure --> SerializeFailure --> BuildErrorEvent --> SSEWrap --> YieldToClient
    AgentRun -- exception --> AgentError --> BuildErrorEvent --> SSEWrap --> YieldToClient
```

Sources: [integrations/adk-middleware/python/tests/test_endpoint.py:159-182](), [integrations/adk-middleware/python/tests/test_endpoint_error_handling.py:13-164]()

---

## The `/agents/state` Endpoint

`/agents/state` is a POST endpoint allowing clients to retrieve persistent session state and message history converted from raw ADK events into AG-UI `Message` instances without re-running the agent. It facilitates client-side state recovery, UI state hydration, and debugging.

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py:15-22]()

---

## A2UI Endpoints

The ADK middleware integrates specialized endpoints for the A2UI toolkit, facilitating rich user interactions with advanced AG-UI tooling. These endpoints leverage the same FastAPI interface and share session and state management features.

Sources: [integrations/adk-middleware/python/src/ag_ui_adk/__init__.py:25-30]()

---

## HTTP Streaming and SSE Integration

The middleware uses the `sse-starlette` package for SSE responses, ensuring compatibility across FastAPI versions and supplying keep-alive pings [integrations/adk-middleware/python/tests/test_sse_starlette_dependency.py:70-83]().

Sources: [integrations/adk-middleware/python/tests/test_sse_starlette_dependency.py:1-83]()

---

