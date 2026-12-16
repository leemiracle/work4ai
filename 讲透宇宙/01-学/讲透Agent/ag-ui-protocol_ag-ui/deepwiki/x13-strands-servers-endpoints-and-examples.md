<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page Strands Servers, Endpoints, and Examples · fetched 2026-11-13 -->

# Strands Servers, Endpoints, and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/aws-strands/python/examples/server/__init__.py](integrations/aws-strands/python/examples/server/__init__.py)
- [integrations/aws-strands/python/examples/server/api/__init__.py](integrations/aws-strands/python/examples/server/api/__init__.py)
- [integrations/aws-strands/python/examples/server/api/agentic_chat_multimodal.py](integrations/aws-strands/python/examples/server/api/agentic_chat_multimodal.py)
- [integrations/aws-strands/python/examples/server/api/agentic_chat_reasoning.py](integrations/aws-strands/python/examples/server/api/agentic_chat_reasoning.py)
- [integrations/aws-strands/python/examples/server/model_factory.py](integrations/aws-strands/python/examples/server/model_factory.py)
- [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py](integrations/aws-strands/python/src/ag_ui_strands/endpoint.py)
- [integrations/aws-strands/python/tests/endpoint_helpers.py](integrations/aws-strands/python/tests/endpoint_helpers.py)
- [integrations/aws-strands/python/tests/test_endpoint.py](integrations/aws-strands/python/tests/test_endpoint.py)
- [integrations/aws-strands/python/tests/test_endpoint_accept.py](integrations/aws-strands/python/tests/test_endpoint_accept.py)
- [integrations/aws-strands/python/tests/test_endpoint_cors.py](integrations/aws-strands/python/tests/test_endpoint_cors.py)
- [integrations/aws-strands/python/tests/test_endpoint_disconnect.py](integrations/aws-strands/python/tests/test_endpoint_disconnect.py)
- [integrations/aws-strands/python/tests/test_endpoint_errors.py](integrations/aws-strands/python/tests/test_endpoint_errors.py)
- [integrations/aws-strands/python/tests/test_endpoint_validation.py](integrations/aws-strands/python/tests/test_endpoint_validation.py)
- [integrations/aws-strands/typescript/examples/package.json](integrations/aws-strands/typescript/examples/package.json)
- [integrations/aws-strands/typescript/examples/server/api/a2ui-fixed-schema.ts](integrations/aws-strands/typescript/examples/server/api/a2ui-fixed-schema.ts)
- [integrations/aws-strands/typescript/examples/server/api/tool-based-generative-ui.ts](integrations/aws-strands/typescript/examples/server/api/tool-based-generative-ui.ts)
- [integrations/aws-strands/typescript/examples/server/cors.ts](integrations/aws-strands/typescript/examples/server/cors.ts)
- [integrations/aws-strands/typescript/examples/server/model-factory.ts](integrations/aws-strands/typescript/examples/server/model-factory.ts)
- [integrations/aws-strands/typescript/examples/server/server.ts](integrations/aws-strands/typescript/examples/server/server.ts)
- [integrations/aws-strands/typescript/package.json](integrations/aws-strands/typescript/package.json)
- [integrations/aws-strands/typescript/src/__tests__/agent.test.ts](integrations/aws-strands/typescript/src/__tests__/agent.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/auth-middleware.test.ts](integrations/aws-strands/typescript/src/__tests__/auth-middleware.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/client-proxy-tool.test.ts](integrations/aws-strands/typescript/src/__tests__/client-proxy-tool.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/continue-after-frontend.test.ts](integrations/aws-strands/typescript/src/__tests__/continue-after-frontend.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/cors-middleware-installation.test.ts](integrations/aws-strands/typescript/src/__tests__/cors-middleware-installation.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/cors-peer-missing.test.ts](integrations/aws-strands/typescript/src/__tests__/cors-peer-missing.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/cors-peer-not-loaded.test.ts](integrations/aws-strands/typescript/src/__tests__/cors-peer-not-loaded.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/cors-postures.ts](integrations/aws-strands/typescript/src/__tests__/cors-postures.ts)
- [integrations/aws-strands/typescript/src/__tests__/cors.test.ts](integrations/aws-strands/typescript/src/__tests__/cors.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/hook-error-logging.test.ts](integrations/aws-strands/typescript/src/__tests__/hook-error-logging.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/interrupt-atomicity.test.ts](integrations/aws-strands/typescript/src/__tests__/interrupt-atomicity.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/multimodal-passthrough.test.ts](integrations/aws-strands/typescript/src/__tests__/multimodal-passthrough.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/orchestrator-path.test.ts](integrations/aws-strands/typescript/src/__tests__/orchestrator-path.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/orchestrator-real-graph.test.ts](integrations/aws-strands/typescript/src/__tests__/orchestrator-real-graph.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/orchestrator-stop-reasons.test.ts](integrations/aws-strands/typescript/src/__tests__/orchestrator-stop-reasons.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/parallel-tool-calls.test.ts](integrations/aws-strands/typescript/src/__tests__/parallel-tool-calls.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/seed-concurrency.test.ts](integrations/aws-strands/typescript/src/__tests__/seed-concurrency.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/stop-reasons.test.ts](integrations/aws-strands/typescript/src/__tests__/stop-reasons.test.ts)
- [integrations/aws-strands/typescript/src/client-proxy-tool.ts](integrations/aws-strands/typescript/src/client-proxy-tool.ts)
- [integrations/aws-strands/typescript/src/logger.ts](integrations/aws-strands/typescript/src/logger.ts)
- [integrations/aws-strands/typescript/src/server.ts](integrations/aws-strands/typescript/src/server.ts)

</details>



This page documents the implementation details, architecture, and examples of the AWS Strands integration servers and endpoints in the AG-UI protocol repository. It focuses on the Python and TypeScript server-side modules that wrap Strands agents, the transport layers, Cross-Origin Resource Sharing (CORS) and authentication middleware, and example server code that demonstrates hosting multiple agents in a unified service.

---

## 1. Overview and Purpose

The AWS Strands integration provides adapters, transport helpers, and example servers enabling Strands agents (`@strands-agents/sdk`) to communicate via the AG-UI protocol [integrations/aws-strands/typescript/package.json:1-107](). This integration offers:

- **StrandsAgent**: A wrapper that translates Strands SDK streaming events into AG-UI events.
- **Transport helpers**: Functions such as `create_strands_app` (Python) and `addStrandsExpressEndpoint` (TypeScript) for hosting AG-UI-compatible HTTP endpoints with SSE streaming [integrations/aws-strands/typescript/src/server.ts:1-27]().
- **CORS and Authentication**: Fine-grained control of cross-origin access and route authentication [integrations/aws-strands/typescript/src/server.ts:36-114]().
- **Example servers**: Both TypeScript and Python example suites that launch multiple demo agents on distinct endpoints, facilitating prototyping and testing [integrations/aws-strands/typescript/examples/server/server.ts:1-120](), [integrations/aws-strands/python/examples/server/__init__.py:1-100]().

These components enable seamless, protocol-compliant exposure of Strands-powered AI models over HTTP, used both as reference implementations and as starter templates for custom deployments.

Sources:
- `integrations/aws-strands/typescript/package.json:1-107`
- `integrations/aws-strands/typescript/src/server.ts:1-27`
- `integrations/aws-strands/python/examples/server/__init__.py:1-100`
- `integrations/aws-strands/typescript/examples/server/server.ts:1-121`

---

## 2. Key Server API Components

### 2.1 `create_strands_app` (Python)
- Returns a FastAPI application configured to expose an AG-UI agent as a FastAPI endpoint, streaming events via Server-Sent Events (SSE) [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:1-25]().
- Takes parameters for the `StrandsAgent` instance, mount path, and allowed CORS origins.
- Supports JSON schema validation for incoming requests (`RunAgentInput`) [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:26-88]().
- Handles content negotiation for SSE or optional protobuf transport encoding [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:90-143]().
- Can be combined with additional FastAPI middlewares, including CORS and authentication guards.

### 2.2 `add_strands_fastapi_endpoint` (Python)
- A helper function to add the agent route to an existing FastAPI app.
- Supports custom authentication dependencies and request validation [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:8-25]().
- Manages request parsing, input validation, and event streaming with proper lifecycle handling.

### 2.3 `createStrandsApp` (TypeScript)
- Located in `integrations/aws-strands/typescript/src/server.ts` [integrations/aws-strands/typescript/src/server.ts:1-27]().
- Creates an Express application that serves the agent endpoint, plus optional `/ping` and `/capabilities` endpoints [integrations/aws-strands/typescript/src/server.ts:36-47]().
- Supports configuration options for:
  - Endpoint paths like `/` for the agent, `/ping` health check, and `/capabilities` describing supported events.
  - CORS cross-origin policies (`corsOrigin`) with various modes: wildcard, exact origin strings, allowlists, and dynamic reflection [integrations/aws-strands/typescript/src/server.ts:48-99]().
  - Route-level authentication middleware guards (`auth`).
  - Allowed HTTP methods and headers for CORS [integrations/aws-strands/typescript/src/server.ts:115-141]().
- Abstracts CORS middleware intelligently so that it is only installed if configured.
- Provides detailed control to balance security and developer convenience during local development and public hosting.

### 2.4 `addStrandsExpressEndpoint` (TypeScript)
- Adds the Strands agent endpoint middleware to an Express app on a specified path [integrations/aws-strands/typescript/src/server.ts:10-15]().
- Handles body parsing (JSON), optional authentication middleware delegation before the agent, and streaming response generation.
- Implements standard HTTP error handling patterns for authentication failures.
- Validates request content type (must be JSON).
- Supports control-flow signals for Express routes, enabling graceful fallthrough and error isolation.

Sources:
- `integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:1-143`
- `integrations/aws-strands/typescript/src/server.ts:1-141`

---

## 3. Data Flow and Interaction

### Agent to Endpoint Data Flow

1. **Agent Invocation**: The client sends a POST with a `RunAgentInput` JSON payload to the agent endpoint (e.g., `/`).
2. **Validation**: The endpoint validates content-type and request body structure [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:40-88]().
3. **Agent Streaming**: The agent (a `StrandsAgent` wrapping a Strands SDK `Agent`) starts its asynchronous event stream by calling `agent.stream()`.
4. **Event Translation**: The `StrandsAgent` translates native Strands streaming events (e.g., text chunks, tool calls, state snapshots) into AG-UI protocol events.
5. **Encoding**: An `EventEncoder` serializes these events to SSE or protobuf frames [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:20-21]().
6. **Streaming Response**: The endpoint writes the encoded events to the client as an HTTP streaming response [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:10]().
7. **Completion**: On agent run completion or cancellation, the stream is properly closed, and the HTTP connection is ended [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:153-181]().

### CORS and Authentication Handling

- If `corsOrigin` is configured, the CORS middleware intercepts preflight and actual requests to inject appropriate Access-Control headers [integrations/aws-strands/typescript/src/__tests__/cors.test.ts:58-100]().
- The endpoint optionally applies a guard middleware (`auth`) before parsing the body and invoking the agent, allowing rejections with a 401 Unauthorized HTTP status [integrations/aws-strands/typescript/src/__tests__/auth-middleware.test.ts:136-142]().
- CORS origins can be set to `"*"`, an explicit list, or reflect the requesting origin dynamically (`true`), with credentials support managed accordingly [integrations/aws-strands/typescript/src/server.ts:56-74]().
- Preflight OPTIONS requests do not reach the agent; they are handled fully by the CORS middleware [integrations/aws-strands/typescript/src/__tests__/cors.test.ts:88-99]().

Sources:
- `integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:40-181`
- `integrations/aws-strands/typescript/src/__tests__/cors.test.ts:58-100`
- `integrations/aws-strands/typescript/src/__tests__/auth-middleware.test.ts:136-142`

---

## 4. TypeScript Server and Endpoint Modules

### 4.1 `server.ts`
- Exports:
  - `createStrandsApp`: Application factory supporting all endpoint configuration options [integrations/aws-strands/typescript/src/server.ts:21-27]().
  - `addStrandsExpressEndpoint`: Route-level registration helper [integrations/aws-strands/typescript/src/server.ts:11-14]().
  - Ping and capabilities endpoint registration functions (`addPing`, `addCapabilities`) [integrations/aws-strands/typescript/src/server.ts:10-14]().
- Defines the `CreateStrandsAppOptions` interface that controls paths, CORS policies, capabilities overrides, and authentication middleware [integrations/aws-strands/typescript/src/server.ts:36-114]().
- Implements detailed CORS policies, describing allowed origins, methods, headers, credentials, and veto logic (`corsEnabled`) [integrations/aws-strands/typescript/src/server.ts:48-114]().

### 4.2 Capability Endpoints and Ping
- The `/capabilities` endpoint returns a JSON document describing client-observable support flags (which event types are emitted by the agent, supported features like interrupts and protobuf encoding) [integrations/aws-strands/typescript/src/server.ts:41-47]().
- The `/ping` endpoint returns a simple health check `{ status: "healthy" }` [integrations/aws-strands/typescript/src/server.ts:39-40]().

Sources:
- `integrations/aws-strands/typescript/src/server.ts:1-114`

---

## 5. Python Server Module and Endpoint

### 5.1 `endpoint.py`
- Core FastAPI utilities to expose `StrandsAgent`s as HTTP streaming endpoints [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:1-25]().
- Uses `FastAPI` decorators and dependencies for:
  - Content-type validation, rejecting non-`application/json` requests with status 415 [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:40-54]().
  - Body parsing and Pydantic schema validation (`RunAgentInput`) [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:56-88]().
  - SSE streaming response via `StreamingResponse` with `EventEncoder` [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:10-20]().
- Provides utility functions for:
  - Graceful shutdown of asynchronous agent streams after cancellation [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:153-181]().
  - Negotiating binary/protobuf support with fallback to SSE [integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:93-122]().
- Implements request authentication via FastAPI's dependency injection pattern, allowing custom guards.

Sources:
- `integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:1-181`

---

## 6. Example Servers

### 6.1 TypeScript Dojo Server (`examples/server/server.ts`)
- Imports and mounts all example agent factories exported under `examples/server/api/*.ts` on distinct routes matching the Python reference server [integrations/aws-strands/typescript/examples/server/server.ts:21-36]().
- Each demo agent factory returns a Promise resolving to a `StrandsAgent` [integrations/aws-strands/typescript/examples/server/server.ts:44-76]().
- The server:
  - Installs CORS middleware with origins parsed from environment/config [integrations/aws-strands/typescript/examples/server/server.ts:80-83]().
  - Uses Express's built-in JSON parser with a large request limit (`50mb`) [integrations/aws-strands/typescript/examples/server/server.ts:87]().
  - Adds `/ping` and `/capabilities` endpoints [integrations/aws-strands/typescript/examples/server/server.ts:88-89]().
  - For each demo path, adds the agent endpoint via `addStrandsExpressEndpoint` [integrations/aws-strands/typescript/examples/server/server.ts:91-108]().
- Listens on port 8022 by default for the full dojo set [integrations/aws-strands/typescript/examples/server/server.ts:118]().

### 6.2 Python Dojo Server (`examples/server/__init__.py`)
- Creates a FastAPI app with middleware including CORS configured by environment variables [integrations/aws-strands/python/examples/server/__init__.py:50-83]().
- Automatically mounts demos via the import of `api/` modules on their prefixed paths [integrations/aws-strands/python/examples/server/__init__.py:85-87]().
- Supports:
  - Environment-driven CORS origin lists, with developer warnings about unsafe configurations [integrations/aws-strands/python/examples/server/__init__.py:64-76]().
  - Multiple agent apps mounted as sub-applications via the FastAPI `app.mount()` method [integrations/aws-strands/python/examples/server/__init__.py:87]().
  - A root endpoint summarizing available demo endpoints [integrations/aws-strands/python/examples/server/__init__.py:89-94]().

Sources:
- `integrations/aws-strands/python/examples/server/__init__.py:1-100`
- `integrations/aws-strands/typescript/examples/server/server.ts:1-121`

---

## 7. Mermaid Diagrams

### Architecture to Code Mapping: TypeScript Server Entities

```mermaid
flowchart TD
  subgraph "NaturalLanguageSpace"
  NL["AWS Strands Integration Server (TypeScript)"]
  end

  subgraph "CodeEntitySpace"
  TSServer["createStrandsApp\nintegrations/aws-strands/typescript/src/server.ts"]
  TSEndpoint["addStrandsExpressEndpoint\nintegrations/aws-strands/typescript/src/endpoint.ts"]
  CORS["CORS Middleware\nintegrations/aws-strands/typescript/src/server.ts"]
  Auth["StrandsAuthMiddleware\nintegrations/aws-strands/typescript/src/server.ts"]
  Agent["StrandsAgent\nintegrations/aws-strands/typescript/src/agent.ts"]
  end

  NL --> TSServer
  TSServer --> TSEndpoint
  TSServer --> CORS
  TSServer --> Auth
  TSEndpoint --> Agent
```
Sources:
- `integrations/aws-strands/typescript/src/server.ts:1-141`

---

### Architecture to Code Mapping: Python Server Entities

```mermaid
flowchart TD
  subgraph "NaturalLanguageSpace"
  NL["AWS Strands Integration Server (Python)"]
  end

  subgraph "CodeEntitySpace"
  PyApp["create_strands_app\nintegrations/aws-strands/python/src/ag_ui_strands/endpoint.py"]
  PyEndpoint["add_strands_fastapi_endpoint\nintegrations/aws-strands/python/src/ag_ui_strands/endpoint.py"]
  PyValidation["_parse_run_agent_input\nintegrations/aws-strands/python/src/ag_ui_strands/endpoint.py"]
  PyAgent["StrandsAgent\nintegrations/aws-strands/python/src/ag_ui_strands/agent.py"]
  end

  NL --> PyApp
  PyApp --> PyEndpoint
  PyEndpoint --> PyValidation
  PyEndpoint --> PyAgent
```
Sources:
- `integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:1-88`

---

## 8. Summary Table of Server and Endpoint Modules

| Environment | Module / Function              | Role                                        | Location                                     |
|-------------|-------------------------------|---------------------------------------------|----------------------------------------------|
| TypeScript  | `createStrandsApp`             | Application factory with CORS/auth config   | `integrations/aws-strands/typescript/src/server.ts` |
| TypeScript  | `addStrandsExpressEndpoint`    | Agent endpoint middleware registration       | `integrations/aws-strands/typescript/src/endpoint.ts` |
| Python      | `create_strands_app`           | FastAPI app factory wrapping StrandsAgent   | `integrations/aws-strands/python/src/ag_ui_strands/endpoint.py` |
| Python      | `add_strands_fastapi_endpoint` | Endpoint route addition with guards          | `integrations/aws-strands/python/src/ag_ui_strands/endpoint.py` |
| Example TS  | Unified Dojo app mounting agents | Multi-agent example host                    | `integrations/aws-strands/typescript/examples/server/server.ts` |
| Example Py  | FastAPI app mounting agents    | Multi-agent example host                      | `integrations/aws-strands/python/examples/server/__init__.py` |

Sources:
- `integrations/aws-strands/typescript/src/server.ts:1-27`
- `integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:1-25`
- `integrations/aws-strands/typescript/examples/server/server.ts:1-121`
- `integrations/aws-strands/python/examples/server/__init__.py:1-100`

---

## Sources

- `integrations/aws-strands/typescript/package.json:1-107`
- `integrations/aws-strands/typescript/src/server.ts:1-141`
- `integrations/aws-strands/python/src/ag_ui_strands/endpoint.py:1-181`
- `integrations/aws-strands/typescript/src/__tests__/cors.test.ts:58-100`
- `integrations/aws-strands/typescript/src/__tests__/auth-middleware.test.ts:136-142`
- `integrations/aws-strands/python/examples/server/__init__.py:1-100`
- `integrations/aws-strands/typescript/examples/server/server.ts:1-121`

---

