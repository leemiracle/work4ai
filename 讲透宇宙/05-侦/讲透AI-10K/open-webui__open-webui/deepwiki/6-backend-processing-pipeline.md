<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 6 Backend Processing Pipeline · fetched 2026-11-19 -->

# Backend Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/config.py](backend/open_webui/config.py)
- [backend/open_webui/main.py](backend/open_webui/main.py)
- [backend/open_webui/retrieval/loaders/datalab_marker.py](backend/open_webui/retrieval/loaders/datalab_marker.py)
- [backend/open_webui/retrieval/loaders/external_document.py](backend/open_webui/retrieval/loaders/external_document.py)
- [backend/open_webui/retrieval/loaders/main.py](backend/open_webui/retrieval/loaders/main.py)
- [backend/open_webui/retrieval/loaders/mineru.py](backend/open_webui/retrieval/loaders/mineru.py)
- [backend/open_webui/retrieval/loaders/mistral.py](backend/open_webui/retrieval/loaders/mistral.py)
- [backend/open_webui/retrieval/utils.py](backend/open_webui/retrieval/utils.py)
- [backend/open_webui/retrieval/web/firecrawl.py](backend/open_webui/retrieval/web/firecrawl.py)
- [backend/open_webui/retrieval/web/main.py](backend/open_webui/retrieval/web/main.py)
- [backend/open_webui/retrieval/web/utils.py](backend/open_webui/retrieval/web/utils.py)
- [backend/open_webui/routers/retrieval.py](backend/open_webui/routers/retrieval.py)
- [backend/open_webui/utils/middleware.py](backend/open_webui/utils/middleware.py)
- [src/lib/apis/retrieval/index.ts](src/lib/apis/retrieval/index.ts)
- [src/lib/components/admin/Settings/Documents.svelte](src/lib/components/admin/Settings/Documents.svelte)

</details>



## Purpose and Scope

This page provides a high-level overview of the backend middleware and request processing pipeline in Open WebUI. This pipeline processes AI chat requests from initial reception through tool execution, context enrichment (including RAG), and streaming the AI-generated response back to clients.

The backend pipeline is the core of Open WebUI's AI orchestration, managing complex workflows such as tool function calling, plugin filters, context compaction, multi-iteration tool execution loops, and incremental response streaming.

For detailed implementation and components, please refer to the following child pages:

* [FastAPI Application Core](#6.1) — Application startup, router registration, middleware setup, and lifecycle events.
* [Chat Middleware and Request Flow](#6.2) — The middleware pipeline for processing chat requests, filters, tool calls, and streaming.
* [Tool Execution System](#6.3) — Built-in tools, tool servers, MCP protocol, function pipelines, sub-agent delegation, and approvals.
* [Memory and Context Management](#6.4) — Context storage, retrieval, and compaction strategies.
* [Web Search Integration](#6.5) — Web search tool integration with multiple engines and safe content fetching.
* [Image Generation Integration](#6.6) — Integrations with ComfyUI, Automatic1111, DALL-E, and image generation APIs.
* [Observability and Audit Logging](#6.7) — Tracing, metrics, audit logs, and webhook notifications for compliance and monitoring.

Sources: [backend/open_webui/utils/middleware.py:1-203]()

---

## Request Flow Overview

Incoming chat requests enter the backend through FastAPI routers and traverse a layered middleware pipeline that applies filters, executes tools, injects retrieval context, and manages response streaming.

### Request Orchestration Flow
```mermaid
graph TD
    Client[""Client Request""]
    Router[""FastAPI Router""]
    Generate[""generate_chat_completion""]
    Middleware[""Middleware Pipeline""]
    InletFilters[""Inlet Filters""]
    RAG[""RAG Processing""]
    ToolExec[""Tool Execution""]
    AIProvider[""AI Provider""]
    OutletFilters[""Outlet Filters""]
    StreamResponse[""Streaming Response""]

    Client --> Router
    Router --> Generate
    Generate --> Middleware
    Middleware --> InletFilters
    InletFilters --> RAG
    RAG --> ToolExec
    ToolExec --> AIProvider
    AIProvider --> OutletFilters
    OutletFilters --> StreamResponse
    StreamResponse --> Client

    ToolExec -.->|"Multiple iterations for tool calls"| AIProvider
```
Sources: [backend/open_webui/utils/middleware.py:1-203]()

This flow highlights how the system interleaves retrieval-augmented generation (RAG) context and tool function calls within the AI response generation process, employing filters at both the inlet and outlet stages.

Sources: [backend/open_webui/utils/middleware.py:60-85]()

---

## Core Middleware Components

The core middleware pipeline resides primarily in `backend/open_webui/utils/middleware.py` and manages chat completions, tool calls, context preparation, and response streaming.

### Middleware Entry Points and Components

| Component | Location | Description |
|-----------|----------|-------------|
| Chat Completion Endpoints | `routers/openai.py`, `routers/ollama.py` | FastAPI routes accept chat requests compatible with OpenAI and Ollama APIs. |
| `generate_chat_completion` | [backend/open_webui/utils/middleware.py:89-89]() | Core middleware handler orchestrating the full request lifecycle. |
| Context Preparation | [backend/open_webui/utils/middleware.py:92-92]() | Builds request and response context including memory and RAG data. |
| Tool Execution | `utils/tools.py` and `utils/middleware.py` | Manages discovery, loading, and execution of built-in and external tools. |
| Streaming Response | `starlette.responses.StreamingResponse` | Streams incremental AI completions and tool outputs back to clients. |

The middleware also integrates user access control, variable substitution, system prompt application, and error handling.

Sources: [backend/open_webui/utils/middleware.py:89-185]()

---

## Request Preprocessing Pipeline

Before invoking AI providers, requests are processed through several transformations and filters to normalize, augment, and secure data.

### Message Preprocessing Sequence
```mermaid
graph LR
    RawRequest[""Incoming API Request""]
    ModelLookup[""Models.get_by_id""]
    InletPipeline[""process_pipeline_inlet_filter""]
    FilterFunctions[""process_filter_functions""]
    SysPrompt[""resolve_system_prompt""]
    VarSubstitution[""normalize_chat_variables""]
    ApplyParams[""apply_params_to_form_data""]

    RawRequest --> ModelLookup
    ModelLookup --> InletPipeline
    InletPipeline --> FilterFunctions
    FilterFunctions --> SysPrompt
    SysPrompt --> VarSubstitution
    VarSubstitution --> ApplyParams
```
Sources: [backend/open_webui/utils/middleware.py:62-130]()

### Key Preprocessing Functions

| Function | Location | Role |
|----------|----------|------|
| `apply_system_prompt_to_body` | [backend/open_webui/utils/payload.py:1-30]() | Injects system prompt messages based on model config or user input. |
| `process_filter_functions` | [backend/open_webui/utils/filter.py:100-104]() | Applies inbound chat filters like sanitization, brevity, or custom plugins. |
| `process_pipeline_inlet_filter` | [backend/open_webui/routers/pipelines.py:62-66]() | Applies pipeline filters configured per model or user settings. |
| `strip_empty_content_blocks` | [backend/open_webui/utils/misc.py:127-128]() | Cleans empty content blocks from messages. |
| `merge_system_messages` | [backend/open_webui/utils/misc.py:124-125]() | Merges redundant system messages. |

This pipeline ensures chat messages conform to expected formats and context rules before AI generation.

Sources: [backend/open_webui/utils/filter.py:99-104](), [backend/open_webui/utils/misc.py:123-128]()

---

## Tool Execution Pipeline

A key backend feature is the middleware’s integrated tool execution system. It supports a variety of tool types including built-in commands, external OpenAPI tool servers, MCP protocol-based sub-agents, and interactive tool approvals.

### Tool Loading Pipeline
```mermaid
graph TD
    ToolsRequested[""Tool IDs from Request""]
    GetTools[""get_tools""]
    BuiltIn[""get_builtin_tools""]
    LocalTool[""load_function_module_by_id""]
    ToolServer[""connect_mcp_server""]

    ToolsRequested --> GetTools
    GetTools --> BuiltIn
    GetTools --> LocalTool
    GetTools --> ToolServer
```
Sources: [backend/open_webui/utils/middleware.py:173-184]()

### Tool Execution Details

The middleware iterates over tool calls requested by the AI assistant, performing the following:

- Detect and execute code blocks via `execute_code_jupyter` supporting Jupyter/Python code [backend/open_webui/utils/middleware.py:91-91].
- Perform web searches through the integrated search pipeline [backend/open_webui/utils/middleware.py:67-70].
- Utilize built-in tools seamlessly [backend/open_webui/utils/tools.py:174-184]().
- Integrate external tools accessed via OpenAPI or MCP sub-agents [backend/open_webui/utils/tools.py:174-184]().
- Manage human-in-the-loop approvals using `stage_ask_user_tool_calls` [backend/open_webui/utils/middleware.py:86-86].
- Detect tool execution errors robustly with `_is_tool_result_error` [backend/open_webui/utils/middleware.py:191-203]().
- Limit the number of iterations by environment variable `CHAT_RESPONSE_MAX_TOOL_CALL_ITERATIONS` [backend/open_webui/env.py:33-36].

Sources: [backend/open_webui/utils/middleware.py:86-91](), [backend/open_webui/utils/middleware.py:173-203](), [backend/open_webui/utils/tools.py:174-184]()

---

## RAG and Context Injection

Open WebUI supports Retrieval-Augmented Generation (RAG) to incorporate external knowledge into chat responses.

### Components of RAG

- Vector embeddings generated via multiple supported providers (Ollama, OpenAI, Azure, Sentence Transformers) [backend/open_webui/routers/retrieval.py:143-163]().
- Hybrid search combining vector similarity with BM25 keyword methods [backend/open_webui/retrieval/utils.py:67-74]().
- Content extraction engines including Tika, Docling, Marker, MinerU, and Mistral OCR [backend/open_webui/retrieval/loaders/main.py:1-226]().
- Context templates formatted using `rag_template` to prepend retrieved chunks as system or user messages based on configuration [backend/open_webui/utils/task.py:148-153]().

The RAG context is injected before AI generation to inform responses with relevant external or indexed information.

Sources: [backend/open_webui/routers/retrieval.py:143-185](), [backend/open_webui/retrieval/utils.py:67-74]()

---

## Configuration Reference

The middleware pipeline’s behavior is controlled by environment settings and configuration options for fine-tuning.

| Environment Variable | Default | Description |
|----------------------|---------|-------------|
| `CHAT_RESPONSE_MAX_TOOL_CALL_ITERATIONS` | 10 | Max iterations to apply tool calls in response generation. |
| `ENABLE_FUNCTIONS` | true | Enables filters and tool plugin loading globally. |
| `ENABLE_API_OUTLET_FILTERS` | false | Enables applying outlet filters on API response messages. |
| `RAG_SYSTEM_CONTEXT` | false | Controls if RAG context is inserted as system or user prompt. |
| `ENABLE_REALTIME_CHAT_SAVE` | false | Saves chat responses incrementally during streaming for real-time persistence. |

Sources: [backend/open_webui/env.py:33-47](), [backend/open_webui/utils/middleware.py:33-47]()

---

# Summary

The backend processing pipeline is the heart of Open WebUI’s AI orchestration, linking request routing, middleware filters, model interaction, rich tool execution, and response streaming with RAG and context management. This design enables flexible, powerful, and extensible AI-powered chat experiences.

Sources: [backend/open_webui/main.py:151-187]()

---

# Diagrams Bridging Natural Language to Code Entities

### 1) System Request Flow to Code Functions
```mermaid
graph TD
    ClientReq[""Client Request API Call""]
    RouterOpenAI[""Router /v1/chat/completions routers/openai.py""]
    RouterOllama[""Router /api/chat routers/ollama.py""]
    GenerateChat[""generate_chat_completion utils/middleware.py""]
    Middleware[""Middleware Pipeline utils/middleware.py""]
    InletFilters[""process_pipeline_inlet_filter routers/pipelines.py""]
    ToolExec[""get_tools / execute_code_jupyter utils/tools.py""]
    AIProvider[""Model Client Invocation""]
    StreamResponse[""StreamingResponse starlette.responses""]

    ClientReq --> RouterOpenAI
    ClientReq --> RouterOllama
    RouterOpenAI --> GenerateChat
    RouterOllama --> GenerateChat
    GenerateChat --> Middleware
    Middleware --> InletFilters
    InletFilters --> ToolExec
    ToolExec --> AIProvider
    AIProvider --> StreamResponse
```
Sources: [backend/open_webui/main.py:174-175](), [backend/open_webui/utils/middleware.py:89-91]()

### 2) Tools System Mapping
```mermaid
graph LR
    ToolCall[""Tool Calls Requested""]
    GetTools[""get_tools utils/tools.py""]
    BuiltIn[""get_builtin_tools utils/tools.py""]
    LocalTool[""load_function_module_by_id utils/plugin.py""]
    ToolServer[""connect_mcp_server utils/tools.py""]

    ToolCall --> GetTools
    GetTools --> BuiltIn
    GetTools --> LocalTool
    GetTools --> ToolServer
```
Sources: [backend/open_webui/utils/tools.py:174-184](), [backend/open_webui/utils/plugin.py:131-131]()

---

For full implementation details and usage, please refer to the child pages:

* [FastAPI Application Core](#6.1)
* [Chat Middleware and Request Flow](#6.2)
* [Tool Execution System](#6.3)
* [Memory and Context Management](#6.4)
* [Web Search Integration](#6.5)
* [Image Generation Integration](#6.6)
* [Observability and Audit Logging](#6.7)

Sources: [backend/open_webui/utils/middleware.py:1-203]()

---

