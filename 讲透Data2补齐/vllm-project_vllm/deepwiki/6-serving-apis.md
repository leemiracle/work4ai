<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 6 Serving APIs · fetched 2026-11-22 -->

# Serving APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/serving/online_serving/openai_compatible_server.md](docs/serving/online_serving/openai_compatible_server.md)
- [tests/entrypoints/openai/chat_completion/test_batched_chat_completions.py](tests/entrypoints/openai/chat_completion/test_batched_chat_completions.py)
- [tests/entrypoints/openai/chat_completion/test_chat_error.py](tests/entrypoints/openai/chat_completion/test_chat_error.py)
- [tests/entrypoints/openai/chat_completion/test_serving_chat.py](tests/entrypoints/openai/chat_completion/test_serving_chat.py)
- [tests/entrypoints/openai/completion/test_completion.py](tests/entrypoints/openai/completion/test_completion.py)
- [tests/entrypoints/openai/completion/test_completion_error.py](tests/entrypoints/openai/completion/test_completion_error.py)
- [tests/entrypoints/openai/completion/test_lora_resolvers.py](tests/entrypoints/openai/completion/test_lora_resolvers.py)
- [tests/entrypoints/openai/test_render_parity.py](tests/entrypoints/openai/test_render_parity.py)
- [tests/entrypoints/scale_out/render/test_launch_render.py](tests/entrypoints/scale_out/render/test_launch_render.py)
- [tests/entrypoints/serve/lora/test_serving_models.py](tests/entrypoints/serve/lora/test_serving_models.py)
- [tests/entrypoints/serve/tokenize/test_max_tokenize_tokens.py](tests/entrypoints/serve/tokenize/test_max_tokenize_tokens.py)
- [tests/entrypoints/serve/tokenize/test_serving_tokenization.py](tests/entrypoints/serve/tokenize/test_serving_tokenization.py)
- [tests/entrypoints/serve/utils/test_request_logger.py](tests/entrypoints/serve/utils/test_request_logger.py)
- [tests/renderers/test_metrics.py](tests/renderers/test_metrics.py)
- [vllm/entrypoints/common/cli_args.py](vllm/entrypoints/common/cli_args.py)
- [vllm/entrypoints/generate/api_router.py](vllm/entrypoints/generate/api_router.py)
- [vllm/entrypoints/generate/base/serving.py](vllm/entrypoints/generate/base/serving.py)
- [vllm/entrypoints/launchers/api_server/app_state.py](vllm/entrypoints/launchers/api_server/app_state.py)
- [vllm/entrypoints/launchers/render/app_state.py](vllm/entrypoints/launchers/render/app_state.py)
- [vllm/entrypoints/openai/chat_completion/batch_serving.py](vllm/entrypoints/openai/chat_completion/batch_serving.py)
- [vllm/entrypoints/openai/chat_completion/protocol.py](vllm/entrypoints/openai/chat_completion/protocol.py)
- [vllm/entrypoints/openai/chat_completion/serving.py](vllm/entrypoints/openai/chat_completion/serving.py)
- [vllm/entrypoints/openai/completion/protocol.py](vllm/entrypoints/openai/completion/protocol.py)
- [vllm/entrypoints/openai/completion/serving.py](vllm/entrypoints/openai/completion/serving.py)
- [vllm/entrypoints/openai/models/serving.py](vllm/entrypoints/openai/models/serving.py)
- [vllm/entrypoints/openai/responses/protocol.py](vllm/entrypoints/openai/responses/protocol.py)
- [vllm/entrypoints/serve/engine/serving.py](vllm/entrypoints/serve/engine/serving.py)
- [vllm/entrypoints/serve/tokenize/api_router.py](vllm/entrypoints/serve/tokenize/api_router.py)
- [vllm/entrypoints/serve/tokenize/serving.py](vllm/entrypoints/serve/tokenize/serving.py)
- [vllm/entrypoints/serve/utils/request_logger.py](vllm/entrypoints/serve/utils/request_logger.py)
- [vllm/renderers/__init__.py](vllm/renderers/__init__.py)
- [vllm/renderers/metrics.py](vllm/renderers/metrics.py)
- [vllm/renderers/online_renderer.py](vllm/renderers/online_renderer.py)

</details>



## Purpose and Scope

vLLM’s serving layer exposes inference through API-specific handlers and request protocols. For generation requests, `OnlineRenderer` prepares inputs for the engine-facing serving classes; chat serving also coordinates response formatting and parser selection. This page maps those responsibilities at a high level and links to child pages for implementation details. [vllm/renderers/online_renderer.py:168-191]()[vllm/entrypoints/openai/chat_completion/serving.py:127-178]()

- For the FastAPI application, route registration, middleware, lifecycle, and endpoint families, see [OpenAI-Compatible API Server](#6.1).
- For chat message processing, multimodal content, templates, tokenizers, and renderers, see [Chat Utilities and Message Processing](#6.2).
- For tool and reasoning parsers and structured output, see [Tool Calling, Reasoning Parsers and Structured Output](#6.3).
- For dynamic LoRA adapter management, see [LoRA Adapter Management](#6.4).
- For the Rust HTTP/gRPC frontend and its engine integration, see [Rust Frontend (vllm-frontend-rs)](#6.5).
- For rendering and token-in-token-out scale-out serving, see [Scale-Out and Token-in-Token-out Serving](#6.6).

Sources: [vllm/renderers/online_renderer.py:168-191](), [vllm/entrypoints/openai/chat_completion/serving.py:127-178]()

---

## System Architecture Overview

The generation API layer separates request schemas, request rendering, and serving handlers. `OnlineRenderer` is shared by chat, completions, and Responses rendering; `register_generate_api_routers` attaches the corresponding API routers. `init_generate_state` constructs serving objects using the engine client, model registry, and renderer, when the supported tasks include generation. [vllm/entrypoints/generate/api_router.py:21-55]()[vllm/entrypoints/generate/api_router.py:57-88]()[vllm/entrypoints/generate/api_router.py:98-160]()[vllm/renderers/online_renderer.py:168-191]()

### High-Level Component Diagram

Title: "Generation Request Components"
```mermaid
graph LR
    Client["HTTP client"] --> Routes["register_generate_api_routers"]
    Routes --> ChatRouter["chat_completion.api_router"]
    Routes --> CompletionRouter["completion.api_router"]
    Routes --> ResponsesRouter["responses.api_router"]
    ChatRouter --> ChatServing["OpenAIServingChat"]
    CompletionRouter --> CompletionServing["OpenAIServingCompletion"]
    ResponsesRouter --> ResponsesServing["OpenAIServingResponses"]
    ChatServing --> Renderer["OnlineRenderer"]
    CompletionServing --> Renderer
    ResponsesServing --> Renderer
    Renderer --> EngineInput["EngineInput"]
    ChatServing --> EngineClient["EngineClient"]
    CompletionServing --> EngineClient
    ResponsesServing --> EngineClient
```

The diagram shows the high-level relationship between router registration, generation serving classes, shared rendering, and the engine-client interface. The listed serving classes are instantiated in `init_generate_state`; the router registration function attaches the chat, completion, and Responses routers. [vllm/entrypoints/generate/api_router.py:21-55]()[vllm/entrypoints/generate/api_router.py:104-160]()[vllm/renderers/online_renderer.py:46-52]()

Sources: [vllm/entrypoints/generate/api_router.py:21-55](), [vllm/entrypoints/generate/api_router.py:104-160](), [vllm/renderers/online_renderer.py:46-52]()

---

## Serving Entity Mapping

This diagram maps API concepts to code entities: protocol classes describe request and response shapes, `OnlineRenderer` prepares inputs, and serving classes handle endpoint-specific generation behavior. [vllm/entrypoints/openai/chat_completion/protocol.py:79-98]()[vllm/entrypoints/openai/completion/protocol.py:51-76]()[vllm/entrypoints/openai/responses/protocol.py:102-122]()[vllm/entrypoints/openai/chat_completion/serving.py:127-178]()[vllm/entrypoints/openai/completion/serving.py:103-159]()

Title: "API Concepts to Serving Code"
```mermaid
graph LR
    subgraph "Natural Language Space"
        Chat["Chat conversation request"]
        Text["Text prompt request"]
        Response["Responses API request"]
        Render["Prepare model input"]
        Generate["Generate and format output"]
    end

    subgraph "Code Entity Space"
        ChatProtocol["ChatCompletionRequest"]
        TextProtocol["CompletionRequest"]
        ResponsesProtocol["ResponsesRequest"]
        OnlineRenderer["OnlineRenderer"]
        ChatServing["OpenAIServingChat"]
        TextServing["OpenAIServingCompletion"]
        ResponsesServing["OpenAIServingResponses"]
        EngineInput["EngineInput"]
    end

    Chat --> ChatProtocol
    Text --> TextProtocol
    Response --> ResponsesProtocol
    ChatProtocol --> ChatServing
    TextProtocol --> TextServing
    ResponsesProtocol --> ResponsesServing
    ChatServing --> OnlineRenderer
    TextServing --> OnlineRenderer
    ResponsesServing --> OnlineRenderer
    OnlineRenderer --> EngineInput
    ChatServing --> Generate
    TextServing --> Generate
    ResponsesServing --> Generate
```

`ChatCompletionRequest` and `CompletionRequest` are defined in their protocol modules. The serving classes receive an `OnlineRenderer`; the renderer module defines `EngineInput`-oriented rendering and preprocessing interfaces. [vllm/entrypoints/openai/chat_completion/protocol.py:79-98]()[vllm/entrypoints/openai/completion/protocol.py:51-76]()[vllm/entrypoints/openai/responses/protocol.py:102-122]()[vllm/entrypoints/openai/chat_completion/serving.py:127-178]()[vllm/entrypoints/openai/completion/serving.py:103-159]()[vllm/renderers/online_renderer.py:46-52]()

Sources: [vllm/entrypoints/openai/chat_completion/protocol.py:79-98](), [vllm/entrypoints/openai/completion/protocol.py:51-76](), [vllm/entrypoints/openai/responses/protocol.py:102-122](), [vllm/entrypoints/openai/chat_completion/serving.py:127-178](), [vllm/entrypoints/openai/completion/serving.py:103-159](), [vllm/renderers/online_renderer.py:46-52]()

---

## Request Processing and Rendering

`OnlineRenderer` centralizes preprocessing for chat, completions, and Responses requests. Its inputs and configuration include model settings, a renderer, chat-template options, and parser-related options; it also handles rendering concerns such as Harmony input conversion and multimodal content checks. [vllm/renderers/online_renderer.py:9-43]()[vllm/renderers/online_renderer.py:62-73]()[vllm/renderers/online_renderer.py:168-191]()

The serving handlers layer endpoint-specific work on top of that shared renderer. For example, `OpenAIServingCompletion.render_completion_request` checks the model and request before delegating preprocessing to `online_renderer.render_completion`; chat serving is initialized with an `OnlineRenderer` and parser settings. [vllm/entrypoints/openai/completion/serving.py:140-159]()[vllm/entrypoints/openai/chat_completion/serving.py:127-178]()

### Rendering and Serving Path

Title: "Request Rendering to Engine Input"
```mermaid
graph LR
    Request["API request"] --> Handler["OpenAIServingChat or OpenAIServingCompletion"]
    Handler --> Renderer["OnlineRenderer"]
    Renderer --> Preprocess["parse_model_prompt and prompt_to_seq"]
    Renderer --> ChatProcess["preprocess_chat"]
    Preprocess --> EngineInput["EngineInput"]
    ChatProcess --> EngineInput
    EngineInput --> EngineClient["EngineClient"]
```

The renderer module imports the prompt preprocessing utilities and defines `OnlineRenderer`; completion serving calls its `render_completion` method after request checks. The diagram is a high-level view of these relationships, not a claim that every API follows the same internal sequence. [vllm/renderers/online_renderer.py:68-73]()[vllm/renderers/online_renderer.py:168-191]()[vllm/entrypoints/openai/completion/serving.py:140-159]()

Sources: [vllm/renderers/online_renderer.py:68-73](), [vllm/renderers/online_renderer.py:168-191](), [vllm/entrypoints/openai/completion/serving.py:140-159]()

---

## Serving Features and Entry Points

The generation router registration covers chat completions, Responses, text completions, Anthropic, Cohere, and generative scoring routers. It constructs chat, batch-chat, completion, and Responses serving objects when generation is among the supported tasks. [vllm/entrypoints/generate/api_router.py:21-55]()[vllm/entrypoints/generate/api_router.py:104-160]()

| Serving area | Representative code entities | Overview |
|---|---|---|
| Chat completions | `OpenAIServingChat`, `ChatCompletionRequest` | Chat request handling and response formatting. [vllm/entrypoints/openai/chat_completion/serving.py:127-178]()[vllm/entrypoints/openai/chat_completion/protocol.py:79-98]() |
| Batched chat | `OpenAIServingChatBatch`, `BatchChatCompletionRequest` | Extends chat serving for multiple conversations in one request; the implementation documents that streaming, tool use, and beam search are unsupported for this endpoint. [vllm/entrypoints/openai/chat_completion/batch_serving.py:48-53]()[vllm/entrypoints/openai/chat_completion/batch_serving.py:128-138]() |
| Text completions | `OpenAIServingCompletion`, `CompletionRequest` | Completion request preprocessing delegates to `OnlineRenderer`. [vllm/entrypoints/openai/completion/serving.py:103-159]()[vllm/entrypoints/openai/completion/protocol.py:51-76]() |
| Responses | `OpenAIServingResponses`, `ResponsesRequest` | Responses protocol and serving object are integrated into generation state initialization. [vllm/entrypoints/openai/responses/protocol.py:102-122]()[vllm/entrypoints/generate/api_router.py:104-126]() |
| Other API families | Anthropic, Cohere, generative scoring routers | Registered alongside the OpenAI-style generation routers. [vllm/entrypoints/generate/api_router.py:40-55]() |

For the FastAPI server lifecycle and endpoint-family details, see [OpenAI-Compatible API Server](#6.1). For request processing, parser integration, adapter management, and the alternative frontend, see the corresponding child pages. [vllm/entrypoints/generate/api_router.py:21-55]()[vllm/entrypoints/generate/api_router.py:57-88]()

Sources: [vllm/entrypoints/generate/api_router.py:21-55](), [vllm/entrypoints/generate/api_router.py:57-88](), [vllm/entrypoints/generate/api_router.py:104-160](), [vllm/entrypoints/openai/chat_completion/batch_serving.py:48-53](), [vllm/entrypoints/openai/chat_completion/batch_serving.py:128-138](), [vllm/entrypoints/openai/completion/serving.py:103-159](), [vllm/entrypoints/openai/completion/protocol.py:51-76](), [vllm/entrypoints/openai/responses/protocol.py:102-122]()

---

## Core Serving Subsystems and Their Relationships

Serving connects endpoint protocols and routers to shared request rendering and endpoint-specific handlers. Parser selection is configured as part of chat serving initialization, while `OnlineRenderer` receives parser-related options and contains the common rendering responsibilities. [vllm/entrypoints/openai/chat_completion/serving.py:168-178]()[vllm/renderers/online_renderer.py:168-187]()

| Subsystem | Role in this overview | Details |
|---|---|---|
| OpenAI-Compatible API Server | Router registration and generation serving-object initialization | [OpenAI-Compatible API Server](#6.1) |
| Chat Utilities and Message Processing | Shared rendering, templates, tokenization, and multimodal request preparation | [Chat Utilities and Message Processing](#6.2) |
| Tool Calling, Reasoning Parsers and Structured Output | Parser selection and parsing-related serving behavior | [Tool Calling, Reasoning Parsers and Structured Output](#6.3) |
| LoRA Adapter Management | Adapter APIs and lifecycle | [LoRA Adapter Management](#6.4) |
| Rust Frontend | Alternative OpenAI-compatible frontend | [Rust Frontend (vllm-frontend-rs)](#6.5) |
| Scale-Out and Token-in-Token-out Serving | Rendering and token-oriented serving paths | [Scale-Out and Token-in-Token-out Serving](#6.6) |

The shared renderer and generation serving classes are central to the Python request path; the child pages cover specialized implementations and deployment paths without duplicating their details here. [vllm/entrypoints/generate/api_router.py:104-160]()[vllm/entrypoints/openai/chat_completion/serving.py:127-178]()[vllm/renderers/online_renderer.py:168-191]()

Sources: [vllm/entrypoints/generate/api_router.py:104-160](), [vllm/entrypoints/openai/chat_completion/serving.py:127-178](), [vllm/renderers/online_renderer.py:168-191]()

---

This page maps the serving layer at a high level. For implementation details, follow the child-page links above.

---

