<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 3 Chat Execution Engine · fetched 2026-11-24 -->

# Chat Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/chat/models/chat_config_models.py](private_gpt/components/chat/models/chat_config_models.py)
- [private_gpt/components/engines/chat/async_chat_engine.py](private_gpt/components/engines/chat/async_chat_engine.py)
- [private_gpt/components/engines/chat/chat_engine.py](private_gpt/components/engines/chat/chat_engine.py)
- [private_gpt/components/ingest/ingest_component.py](private_gpt/components/ingest/ingest_component.py)
- [private_gpt/components/ingest/transformations/vision_docs_transformations.py](private_gpt/components/ingest/transformations/vision_docs_transformations.py)
- [private_gpt/events/models/_content_blocks.py](private_gpt/events/models/_content_blocks.py)
- [private_gpt/server/chat/chat_service.py](private_gpt/server/chat/chat_service.py)
- [tests/engines/test_async_chat_engine.py](tests/engines/test_async_chat_engine.py)
- [tests/models/anthropic/openapi_drift_whitelist.json](tests/models/anthropic/openapi_drift_whitelist.json)
- [tests/models/anthropic/registry.py](tests/models/anthropic/registry.py)

</details>



## Purpose and Scope

The Chat Execution Engine coordinates the lifecycle of chat requests from the HTTP API layer down to iterative Language Model (LLM) calls, tool scheduling, interceptor pipelines, and Server-Sent Events (SSE) streaming. It bridges high-level client intent to stateful execution loops, managing multi-turn agentic behaviors, context stacks, and asynchronous background tasks.

For detailed technical references, refer to the child pages:
- [Chat Loop & Async Engine](#3.1)
- [Resumable Runner & Checkpoint Store](#3.2)
- [Interceptor Pipeline](#3.3)
- [Events, Content Blocks & Streaming (SSE)](#3.4)
- [Prompts & History Processing](#3.5)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Incoming Chat Request"] --> B["Chat Loop & Iterative LLM Calls"]
        B --> C["Tool Execution & Interceptor Pipeline"]
        C --> D["Streamed SSE Events"]
    end

    subgraph "Code Entity Space"
        A2["/v1/messages Endpoint / ChatService"] --> B2["AsyncChatEngine & ChatLoopEngine"]
        B2 --> C2["ChatRequestLoopInterceptor & BaseToolScheduler"]
        C2 --> D2["Event Models & LocalEventChannel"]
    end

    A --> A2
    B --> B2
    C --> C2
    D --> D2
```
*Sources: [private_gpt/components/engines/chat/async_chat_engine.py:1-16](), [private_gpt/components/engines/chat/chat_engine.py:1-209](), [private_gpt/server/chat/chat_service.py:1-60]() *

---

## 3.1. Chat Loop & Async Engine

The execution engine provides two primary runtime implementations for processing chat interactions: `ChatLoopEngine` for synchronous iterative loops, and `AsyncChatEngine` for job-native asynchronous execution [private_gpt/components/engines/chat/async_chat_engine.py:1-16](), [private_gpt/components/engines/chat/chat_engine.py:1-209](). Both engines maintain chat state models (`ChatInputState`, `ChatOutputState`, `ChatRuntimeState`) and track `ChatStatus` across iterations [private_gpt/components/engines/chat/async_chat_engine.py:73-80]().

For deep dives into iteration checkpoints, state models, and execution structures, see [Chat Loop & Async Engine](#3.1).

*Sources: [private_gpt/components/engines/chat/async_chat_engine.py:1-197](), [private_gpt/components/engines/chat/chat_engine.py:1-131]() *

---

## 3.2. Resumable Runner & Checkpoint Store

Long-running chat workflows and asynchronous tool calls require persistent state checkpointing. The engine supports resumable execution via `AsyncChatCheckpoint` and `IterationCheckpointPayload`, capturing pending tool handles, token usage, and runtime caches [private_gpt/components/engines/chat/async_chat_engine.py:161-191](). Context stacks and request builders reconstruct execution states across worker handoffs.

For implementation details on checkpoint leases and runner persistence, see [Resumable Runner & Checkpoint Store](#3.2).

*Sources: [private_gpt/components/engines/chat/async_chat_engine.py:161-197]() *

---

## 3.3. Interceptor Pipeline

Requests and responses flow through a configurable interceptor pipeline defined by `ChatRequestLoopInterceptor` and `ChatResponseLoopInterceptor` [private_gpt/components/engines/chat/async_chat_engine.py:48-51](). Interceptors execute across distinct phases (`InterceptorPhase`), handling system prompts, document preprocessing, citations, multimodal data, and tool schema coercion [private_gpt/components/engines/chat/async_chat_engine.py:64-72]().

For a complete catalogue of request and response interceptors, see [Interceptor Pipeline](#3.3).

```mermaid
graph TD
    subgraph "Interceptor Mapping"
        CP["ChatInterceptorContext"] --> REQ["ChatRequestLoopInterceptor"]
        REQ --> RESP["ChatResponseLoopInterceptor"]
        RESP --> SCH["schema_coercing_tool_interceptor"]
    end
```
*Sources: [private_gpt/components/engines/chat/async_chat_engine.py:48-72](), [private_gpt/server/chat/interceptors/schema_coercing_tool_interceptor.py:1-143]() *

---

## 3.4. Events, Content Blocks & Streaming (SSE)

The engine communicates progress and completion using structured `Event` models, content blocks (`TextBlock`, `ToolUseBlock`, `ToolResultBlock`), and delta streams (`RawContentBlockDeltaEvent`) [private_gpt/components/engines/chat/async_chat_engine.py:107-125](). Events are pushed through an event channel and serialized into SSE transport formats for client consumption [private_gpt/events/models/_content_blocks.py:51-73]().

For detailed event types, block schemas, and serializer logic, see [Events, Content Blocks & Streaming (SSE)](#3.4).

*Sources: [private_gpt/components/engines/chat/async_chat_engine.py:107-125](), [private_gpt/events/models/_content_blocks.py:51-73]() *

---

## 3.5. Prompts & History Processing

Chat history preprocessing and prompt assembly are handled via template engines and prompt builders. Strategies include condensation/TLDR memory management, multi-turn document injection, and multimodal history formatting before token budgeting [private_gpt/components/chat/models/chat_config_models.py:36-109]().

For template structures and preprocessing pipelines, see [Prompts & History Processing](#3.5).

*Sources: [private_gpt/components/chat/models/chat_config_models.py:36-109]() *

---

