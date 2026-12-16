<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · extra page Anthropic-compatible API · fetched 2026-11-19 -->

# 4.2.2 Anthropic-compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/serve/anthropic/adapter.py](lmdeploy/serve/anthropic/adapter.py)
- [lmdeploy/serve/anthropic/endpoints/messages.py](lmdeploy/serve/anthropic/endpoints/messages.py)
- [lmdeploy/serve/anthropic/endpoints/messages_count_tokens.py](lmdeploy/serve/anthropic/endpoints/messages_count_tokens.py)
- [lmdeploy/serve/anthropic/protocol.py](lmdeploy/serve/anthropic/protocol.py)
- [lmdeploy/serve/anthropic/router.py](lmdeploy/serve/anthropic/router.py)
- [lmdeploy/serve/anthropic/streaming.py](lmdeploy/serve/anthropic/streaming.py)
- [lmdeploy/serve/openai/endpoints/generate.py](lmdeploy/serve/openai/endpoints/generate.py)
- [tests/test_lmdeploy/serve/anthropic/test_adapter_conversion.py](tests/test_lmdeploy/serve/anthropic/test_adapter_conversion.py)
- [tests/test_lmdeploy/serve/anthropic/test_endpoints.py](tests/test_lmdeploy/serve/anthropic/test_endpoints.py)

</details>



This section covers the Anthropic Messages API support in LMDeploy. It details the router assembly, protocol models, request/response adapters, streaming response management, and token counting endpoint implementation. The Anthropic-compatible API enables interaction with deployed language models following Anthropic's conversational message schema and streaming expectations. This design ensures compatibility with Anthropic-style clients while leveraging LMDeploy's inference backends and utilities.

---

## Purpose and Scope

The Anthropic-compatible API provides HTTP endpoints, data models, adapters, and streaming helpers that conform to Anthropic's message-based protocol. LMDeploy uses this layer to:

- Accept and validate Anthropic-style message requests.
- Adapt these requests into the LMDeploy internal chat completion requests.
- Execute model inference and chat generation via `ChatRunner`.
- Stream results or return completed responses in Anthropic's SSE event and message formats.
- Support token counting for input messages.
- Expose Anthropic-compatible model listing.

The implementation is organized around a FastAPI router with multiple submodules for endpoint logic, data protocol models, and conversion utilities.

---

## 1. Router Assembly

The router aggregates all Anthropic-compatible endpoints under one API sub-router for FastAPI usage.

### Key component:

- `create_anthropic_router(server_context) -> APIRouter`

  - Creates an `APIRouter` tagged `'anthropic'`.
  - Automatically detects whether the underlying chat template supports rendering system messages inline, using `detect_inline_system_support`.
  - Registers three major endpoint groups:

    - `/v1/messages` for language model chat completions.
    - `/v1/messages/count_tokens` for token usage counting.
    - `/v1/models` for retrieving model info.

  - Returns the configured `APIRouter` to be included in the main server app.

```mermaid
flowchart TD
  A[server_context] --> B[create_anthropic_router]
  B --> C[APIRouter(tags='anthropic')]
  C --> D[messages.register(router, server_context, merge_inline_system)]
  C --> E[messages_count_tokens.register(router, server_context, merge_inline_system)]
  C --> F[models.register(router, server_context)]
  F -.->|Returns| B
```

---

## 2. Protocol Models

Anthropic's JSON-based request and response schemas are fully modeled in Pydantic for request validation and response serialization.

### Major models:

- `MessagesRequest`

  - Represents the body of `POST /v1/messages`.
  - Fields include `model`, `messages` (list of Anthropic messages with roles `'user'`, `'assistant'`, or `'system'`), generation parameters like `max_tokens`, `temperature`, tool-related params, and extended fields like `input_ids` (raw token IDs fallback) and `image_data` (for multimodal inputs).

- `MessagesResponse`

  - The response body for `/v1/messages`, carrying the generation result.
  - Contains fields like response `id`, `model`, `content` (list of blocks), `stop_reason`, token usage, optionally output token IDs, log probabilities, and routed MoE experts.

- Other data types for content blocks differentiate normal text, thinking blocks, and tool usage blocks.

- Errors follow an Anthropic-style error wrapper schema.

### Example (simplified snippet of `MessagesRequest`):

```python
class MessagesRequest(BaseModel):
    model: str
    messages: list[MessageParam] | None = None
    max_tokens: int = Field(gt=0)
    stop_sequences: list[str] | None = None
    stream: bool = False
    temperature: float | None = None
    tools: list[ToolParam] | None = None
    tool_choice: ToolChoiceParam | Literal['auto', 'any'] | None = None
    input_ids: list[int] | None = None  # used if messages is empty
    image_data: Union[str, dict, List[Union[str, dict]]] | None = None
    # return flags
    return_routed_experts: bool | None = False
    return_token_ids: bool | None = False
    return_logprob: bool | None = False
    include_stop_str_in_output: bool | None = False
```

Sources: `lmdeploy/serve/anthropic/protocol.py:10-230`()

---

## 3. Request and Response Adapter

Since LMDeploy internally uses an OpenAI-compatible protocol for chat inference, adapter functions convert Anthropic message requests into OpenAI-style chat completions and convert the output back to Anthropic-compatible structures.

### Adapter functionality highlights:

- **Input conversion**

  - `to_openai_messages` converts Anthropic's structured messages (including system blocks, tool use blocks, and image blocks) into OpenAI message objects.
  - Merges multiple inline system messages into a single system prompt if required.
  - Converts image blocks into OpenAI image URL format.
  - Converts Anthropic tool usage blocks into OpenAI tool call requests complying with function call API.

- **Output conversion**

  - Constructs Anthropic content blocks from LMDeploy parser outputs, supporting text, thinking, and tool usage blocks.
  - Safe parses tool call inputs from raw JSON strings.
  - Normalizes tool choice enumerations.

- Supports detection of chat templates that render inline system roles to properly merge or separate system messages.

### Example adapter data flow for converting Anthropic request to internal format:

```mermaid
flowchart LR
  AnthropicMessagesRequest[Anthropic MessagesRequest]
    --> Adapter[to_openai_messages()]
  Adapter --> OpenAIRequest[OpenAI ChatCompletionRequest]
  OpenAIRequest --> ChatRunner[LMDeploy ChatRunner invocation]
```

Sources: `lmdeploy/serve/anthropic/adapter.py:10-195`(), `tests/test_lmdeploy/serve/anthropic/test_adapter_conversion.py:1-233`()

---

## 4. `/v1/messages` Endpoint

This is the main inference endpoint for Anthropic message generation.

### Key flow and components:

- **Request validation**

  - Uses Pydantic to validate incoming JSON payload as `MessagesRequest`.
  - Additional app-level validation for message correctness and the current server context.

- **Request preparation**

  - Converts the Anthropic `MessagesRequest` to LMDeploy's internal OpenAI-compatible `ChatCompletionRequest`.
  - Handles fallback input via `input_ids` if `messages` is empty.
  - Builds parsing and generation options accordingly.

- **Generation invocation**

  - Prepares a `ChatRunner` instance asynchronously which manages the generation session.
  - Calls `chat_runner.stream()` generator for streaming or `chat_runner.collect()` coroutine for non-streaming generation.

- **Response delivery**

  - For streaming requests (`stream=True`), wraps result events via `stream_messages_response` and returns them as an SSE stream with proper event formatting.
  - For non-streaming, collects the entire generated response, builds Anthropic-style content blocks, and returns a JSON response.

- **Error handling**

  - Catches `RequestError` exceptions from internal calls, converts and returns Anthropic error JSON.

### Simplified endpoint interaction diagram:

```mermaid
sequenceDiagram
  participant Client
  participant FastAPI_AnthropicMessages
  participant Adapter
  participant ChatRunner
  participant LMDeployEngine

  Client->>FastAPI_AnthropicMessages: POST /v1/messages
  FastAPI_AnthropicMessages->>Adapter: to_openai_messages & build ChatCompletionRequest
  FastAPI_AnthropicMessages->>ChatRunner: prepare(request)
  ChatRunner->>LMDeployEngine: Generate text (stream or batch)
  LMDeployEngine-->>ChatRunner: stream or result
  ChatRunner-->>FastAPI_AnthropicMessages: generator or collected response
  FastAPI_AnthropicMessages-->>Client: SSE stream or JSON message response
```

#### Key functions and classes:

- `create_message` endpoint function registers on router for POST `/v1/messages`.
- Internally calls:

  - `check_request` (validation),
  - `to_openai_messages` (adapter),
  - `ChatRunner.prepare` (setup),
  - `chat_runner.stream()` or `chat_runner.collect()` depending on streaming flag,
  - `stream_messages_response` for streaming event formatting,
  - `build_message_content_blocks` to convert LMDeploy results back to Anthropic content blocks.

Sources: `lmdeploy/serve/anthropic/endpoints/messages.py:30-146`()

---

## 5. Streaming Support

Anthropic-style streaming uses Server-Sent Events (SSE) with event types and message content formatted according to Anthropic's streaming protocol.

### Streaming implementation details:

- Stream generator `_gen` inside `ChatRunner` yields partial text chunks with token IDs and optional metadata.
- The `stream_messages_response` coroutine converts LMDeploy internal stream of parsed chunks into a sequence of SSE events.
- Manages content block transitions (text, thinking, tool usage) and emits appropriate `ContentBlockStartEvent`, `ContentBlockDeltaEvent`, and `ContentBlockStopEvent`.
- Handles `output_ids`, token logprobs, and expert routing information emission conditionally.
- Wraps errors in SSE event format with an error event.

### Streaming state is managed through `_StreamBlockState` dataclass tracking:

- Current block kind and index.
- Tool blocks separately tracked for tool use emissions.
- Ensures proper open/close event sequences on block changes.

### Illustration of streaming flow:

```mermaid
flowchart TD
  ChatRunner.stream() --> ParsedChunks[Parsed generation chunks]
  ParsedChunks --> StreamingHelper[stream_messages_response]
  StreamingHelper --> SSEEvents[Anthropic SSE events]
  SSEEvents --> Client
```

Sources: `lmdeploy/serve/anthropic/streaming.py:40-195`()

---

## 6. Token Counting Endpoint

The `/v1/messages/count_tokens` endpoint returns the total input token count for a given Anthropic message request, useful for budgeting or diagnostics.

### Implementation summary:

- Validates presence of `anthropic-version` header.
- Converts message history to LMDeploy internal message format via the adapter.
- Uses engine tokenizer to count input tokens accurately.
- Returns token count info within a `CountTokensResponse` model.
- Handles errors for missing model or invalid inputs with Anthropic-style error responses.

### Example usage flow:

```mermaid
sequenceDiagram
  participant Client
  participant FastAPI_TokenCount
  participant Adapter
  participant DeviceEngine

  Client->>FastAPI_TokenCount: POST /v1/messages/count_tokens
  FastAPI_TokenCount->>Adapter: Convert messages to LMDeploy format
  FastAPI_TokenCount->>DeviceEngine: count_input_tokens(...)
  DeviceEngine-->>FastAPI_TokenCount: input token count
  FastAPI_TokenCount-->>Client: JSON response with count
```

Sources: `lmdeploy/serve/anthropic/endpoints/messages_count_tokens.py:20-46`()

---

# Summary Mermaid Diagram: Anthropic-compatible API Code Structure and Data Flow

```mermaid
graph TD
  subgraph API Layer
    AnthropicRouter["create_anthropic_router(router)"] -->|register| MessagesEP["/v1/messages (messages.py)"]
    AnthropicRouter -->|register| TokenCountEP["/v1/messages/count_tokens (messages_count_tokens.py)"]
    AnthropicRouter --> ModelsEP["/v1/models (models.py)"]
  end

  subgraph Protocol Models
    MessagesRequest["MessagesRequest (protocol.py)"]
    MessagesResponse["MessagesResponse (protocol.py)"]
  end

  subgraph Adapter
    Anthropic2OpenAI["to_openai_messages, to_openai_tools (adapter.py)"]
    OpenAI2Anthropic["build_message_content_blocks (adapter.py)"]
  end
  
  subgraph Core Logic
    ChatRunner["ChatRunner (core/chat_runner.py)"]
    StreamResponse["stream_messages_response (streaming.py)"]
  end

  API Layer --> MessagesRequest
  MessagesRequest --> Anthropic2OpenAI
  Anthropic2OpenAI --> ChatRunner
  ChatRunner --> StreamResponse
  StreamResponse --> OpenAI2Anthropic
  OpenAI2Anthropic --> MessagesResponse
  MessagesResponse --> API Layer
```

---

# Detailed Summary

The Anthropic-compatible API in LMDeploy enables clients to interact with language models using Anthropic’s conversational message formats. The API is implemented over FastAPI, encapsulated under a dedicated router created by `create_anthropic_router()`. This router registers endpoints for message completions, token counting, and model info.

At the core, the system leverages detailed Pydantic protocol models that mirror Anthropic's message and content block schemas, ensuring strict request validation and well-formed responses. The API integrates adapters that bridge Anthropic message semantics with LMDeploy’s internally used OpenAI-compatible chat format, enabling reuse of existing infrastructure and chat runners.

The `/v1/messages` endpoint handles both streaming and non-streaming generation workflows, invoking LMDeploy's asynchronous `ChatRunner` for responses. Streaming responses are translated into Anthropic-compatible SSE events with content block granularity, reflecting text, thinking, and tool usage stages in the generated output.

A supplementary `/v1/messages/count_tokens` endpoint aids in estimating input token usage according to the engine’s tokenizer, verifying model availability and input correctness before providing token counts.

Together, these components provide a robust, extensible Anthropic Messages API interface within LMDeploy, enhancing interoperability and adopting the evolving standards of conversational language model interaction.

---

# Sources

- `lmdeploy/serve/anthropic/router.py:10-21`  
- `lmdeploy/serve/anthropic/protocol.py:10-230`  
- `lmdeploy/serve/anthropic/adapter.py:10-195`  
- `lmdeploy/serve/anthropic/endpoints/messages.py:30-146`  
- `lmdeploy/serve/anthropic/streaming.py:40-195`  
- `lmdeploy/serve/anthropic/endpoints/messages_count_tokens.py:20-46`  
- `tests/test_lmdeploy/serve/anthropic/test_adapter_conversion.py:1-233`

---

