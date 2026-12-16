<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 4 API Server · fetched 2026-11-19 -->

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/admin-api.md](docs/admin-api.md)
- [omlx/api/adapters/base.py](omlx/api/adapters/base.py)
- [omlx/api/adapters/openai.py](omlx/api/adapters/openai.py)
- [omlx/api/anthropic_models.py](omlx/api/anthropic_models.py)
- [omlx/api/anthropic_utils.py](omlx/api/anthropic_utils.py)
- [omlx/api/thinking.py](omlx/api/thinking.py)
- [omlx/api/tool_calling.py](omlx/api/tool_calling.py)
- [omlx/api/utils.py](omlx/api/utils.py)
- [omlx/server.py](omlx/server.py)
- [tests/integration/test_e2e_streaming.py](tests/integration/test_e2e_streaming.py)
- [tests/integration/test_responses_tool_merge.py](tests/integration/test_responses_tool_merge.py)
- [tests/integration/test_server_endpoints.py](tests/integration/test_server_endpoints.py)
- [tests/test_anthropic_adapter.py](tests/test_anthropic_adapter.py)
- [tests/test_anthropic_models.py](tests/test_anthropic_models.py)
- [tests/test_api_utils.py](tests/test_api_utils.py)
- [tests/test_chat_stream_thinking_static.py](tests/test_chat_stream_thinking_static.py)
- [tests/test_thinking.py](tests/test_thinking.py)
- [tests/test_tool_calling.py](tests/test_tool_calling.py)

</details>



This page documents the FastAPI-based server defined in [omlx/server.py](), which exposes OpenAI and Anthropic compatible inference endpoints, the Responses API for Codex compatibility, and Model Context Protocol (MCP) integration. It covers the server-level infrastructure, lifecycle management, authentication, middleware, and request routing shared across all endpoints.

As a parent page, this document provides a high-level overview of the server architecture. For detailed request/response schemas, parameter specs, and implementation logic, refer to the child pages linked in each section below:
- [OpenAI-Compatible API](#4.1) — `/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`, `/v1/rerank`, and `/v1/responses`
- [Anthropic Messages API](#4.2) — `/v1/messages` and streaming behavior
- [Tool Calling and Structured Output](#4.3) — Function calling parsers and JSON schema enforcement
- [MCP Integration](#4.4) — Model Context Protocol configuration, discovery, and execution

---

## Application Composition and Architecture

The core server is a FastAPI application initialized in [omlx/server.py:374-379](). It mounts the MCP router [omlx/server.py:392-392]() and Admin router [omlx/server.py:395-395](), while registering inference endpoints directly as decorated route handlers.

Diagram: Application Component Mapping
```mermaid
graph TD
  app["FastAPIInstance [omlx/server.py:374-379]"]
  lifespan["LifespanManager [omlx/server.py:296-371]"]
  mcpRouter["mcp_router [/v1/mcp/*] [omlx/server.py:392-392]"]
  adminRouter["admin_router [/admin/*] [omlx/server.py:395-395]"]
  inferenceRoutes["InferenceEndpoints [/v1/*, /health]"]
  corsMiddleware["CORSMiddleware [omlx/server.py:898-905]"]
  debugMiddleware["debug_request_logging [omlx/server.py:452-464]"]
  
  app --> lifespan
  app --> mcpRouter
  app --> adminRouter
  app --> inferenceRoutes
  app --> corsMiddleware
  app --> debugMiddleware
```
Sources: [omlx/server.py:296-396](), [omlx/server.py:452-464](), [omlx/server.py:898-905]()

---

## Server Lifecycle and State Management

Global server state is managed through the `ServerState` dataclass [omlx/server.py:220-244](), accessed globally via `get_server_state()` [omlx/server.py:248-250]() and `get_engine_pool()` [omlx/server.py:253-259](). The lifespan context manager [omlx/server.py:296-371]() orchestrates startup (preloading pinned models, initializing memory enforcers and MCP managers) and shutdown (persisting all-time metrics, stopping background tasks and engine pools).

Sources: [omlx/server.py:220-371]()

---

Abu-authentication and Middleware

When an `api_key` is configured [omlx/server.py:233-233](), all `/v1/*` endpoints enforce bearer token authentication using `verify_api_key` [omlx/server.py:277-293](), which employs constant-time comparison via `secrets.compare_digest`. CORS middleware is dynamically injected during server initialization [omlx/server.py:898-905](), and custom exception handlers [omlx/server.py:398-449]() ensure consistent JSON error responses.

Sources: [omlx/server.py:277-293](), [omlx/server.py:398-449](), [omlx/server.py:898-905]()

---

## Engine Resolution and Routing

Incoming inference requests are routed to specific engine instances through centralized resolution functions defined in [omlx/server.py:472-573](). These functions interact with the underlying `EnginePool` to lease models, validate engine types (`EngineType` [omlx/server.py:212-218]()), and map pool exceptions to standard HTTP error codes.

Diagram: Request Routing to Engines
```mermaid
flowchart TD
  incomingReq["IncomingAPIRequest"]
  getEngine["get_engine() [omlx/server.py:472-537]"]
  enginePool["EnginePool.get_engine()"]
  llmEngine["BaseEngine [omlx/engine/base.py]"]
  embedEngine["EmbeddingEngine [omlx/engine/embedding.py]"]
  rerankEngine["RerankerEngine [omlx/engine/reranker.py]"]
  httpErr["HTTPExceptionMapping (404/507/409/500)"]

  incomingReq --> getEngine
  getEngine --> enginePool
  enginePool -- success --> llmEngine & embedEngine & rerankEngine
  enginePool -- error --> httpErr
```
Sources: [omlx/server.py:212-218](), [omlx/server.py:472-573]()

---

## OpenAI-Compatible API

The server implements standard OpenAI endpoints including `/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`, `/v1/rerank`, and `/v1/responses`. The Responses API maintains compatibility with Codex workflows and maintains state via `ResponseStore`.

For full request/response schemas, tokenization details, and response state management, see [OpenAI-Compatible API](#4.1).

Sources: [omlx/server.py:30-38]()

---

## Anthropic Messages API

Compatibility with the Claude API is exposed via `/v1/messages`. Anthropic request blocks, system prompts, tool uses, and streaming events are translated into internal oMLX representations.

For details on request normalization, context scaling, and streaming server-sent events (SSE), see [Anthropic Messages API](#4.2).

Sources: [omlx/server.py:32](), [omlx/api/anthropic_utils.py:1]()

---

## Tool Calling and Structured Output

oMLX supports tool and function calling across multiple model architectures (such as Qwen, Llama, MiniMax, and Gemma) using specialized parsers. It also enforces JSON schemas for structured output generation.

For information on tool parsing formats and schema validation, see [Tool Calling and Structured Output](#4.3).

Sources: [omlx/server.py:16-17](), [omlx/api/tool_calling.py:1]()

---

## MCP Integration

Model Context Protocol (MCP) support allows external tool servers to be integrated into inference sessions. Tools can be discovered via `/v1/mcp/tools`, inspected via `/v1/mcp/servers`, and executed via `/v1/mcp/execute`.

For server configuration, tool discovery, and execution mechanics, see [MCP Integration](#4.4).

Sources: [omlx/server.py:36-38](), [omlx/mcp/types.py:1]()

---

