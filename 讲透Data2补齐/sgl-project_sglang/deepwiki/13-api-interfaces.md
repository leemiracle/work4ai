<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 13 API Interfaces · fetched 2026-11-22 -->

# API Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/runtime/hidden_states/hidden_states_engine.py](examples/runtime/hidden_states/hidden_states_engine.py)
- [examples/runtime/hidden_states/hidden_states_server.py](examples/runtime/hidden_states/hidden_states_server.py)
- [python/sglang/srt/entrypoints/context.py](python/sglang/srt/entrypoints/context.py)
- [python/sglang/srt/entrypoints/harmony_utils.py](python/sglang/srt/entrypoints/harmony_utils.py)
- [python/sglang/srt/entrypoints/openai/chat_encoding.py](python/sglang/srt/entrypoints/openai/chat_encoding.py)
- [python/sglang/srt/entrypoints/openai/chat_encoding_adapters.py](python/sglang/srt/entrypoints/openai/chat_encoding_adapters.py)
- [python/sglang/srt/entrypoints/openai/protocol.py](python/sglang/srt/entrypoints/openai/protocol.py)
- [python/sglang/srt/entrypoints/openai/responses_adapters.py](python/sglang/srt/entrypoints/openai/responses_adapters.py)
- [python/sglang/srt/entrypoints/openai/serving_base.py](python/sglang/srt/entrypoints/openai/serving_base.py)
- [python/sglang/srt/entrypoints/openai/serving_chat.py](python/sglang/srt/entrypoints/openai/serving_chat.py)
- [python/sglang/srt/entrypoints/openai/serving_completions.py](python/sglang/srt/entrypoints/openai/serving_completions.py)
- [python/sglang/srt/entrypoints/openai/serving_deepseek_recipe.py](python/sglang/srt/entrypoints/openai/serving_deepseek_recipe.py)
- [python/sglang/srt/entrypoints/openai/serving_inkling.py](python/sglang/srt/entrypoints/openai/serving_inkling.py)
- [python/sglang/srt/entrypoints/openai/serving_responses.py](python/sglang/srt/entrypoints/openai/serving_responses.py)
- [python/sglang/srt/entrypoints/openai/utils.py](python/sglang/srt/entrypoints/openai/utils.py)
- [python/sglang/srt/parser/deepseek_recipe_output.py](python/sglang/srt/parser/deepseek_recipe_output.py)
- [python/sglang/srt/parser/jinja_template_utils.py](python/sglang/srt/parser/jinja_template_utils.py)
- [python/sglang/srt/parser/template_manager.py](python/sglang/srt/parser/template_manager.py)
- [test/registered/lora/test_lora_openai_api.py](test/registered/lora/test_lora_openai_api.py)
- [test/registered/openai_server/basic/test_openai_server.py](test/registered/openai_server/basic/test_openai_server.py)
- [test/registered/unit/entrypoints/openai/test_protocol.py](test/registered/unit/entrypoints/openai/test_protocol.py)
- [test/registered/unit/entrypoints/openai/test_responses_custom_tools.py](test/registered/unit/entrypoints/openai/test_responses_custom_tools.py)
- [test/registered/unit/entrypoints/openai/test_responses_namespace_tools.py](test/registered/unit/entrypoints/openai/test_responses_namespace_tools.py)
- [test/registered/unit/entrypoints/openai/test_responses_protocol.py](test/registered/unit/entrypoints/openai/test_responses_protocol.py)
- [test/registered/unit/entrypoints/openai/test_serving_chat.py](test/registered/unit/entrypoints/openai/test_serving_chat.py)
- [test/registered/unit/entrypoints/openai/test_serving_completions.py](test/registered/unit/entrypoints/openai/test_serving_completions.py)
- [test/registered/unit/entrypoints/openai/test_serving_deepseek_recipe.py](test/registered/unit/entrypoints/openai/test_serving_deepseek_recipe.py)
- [test/registered/unit/entrypoints/openai/test_serving_embedding.py](test/registered/unit/entrypoints/openai/test_serving_embedding.py)
- [test/registered/unit/entrypoints/openai/test_serving_responses.py](test/registered/unit/entrypoints/openai/test_serving_responses.py)
- [test/registered/unit/entrypoints/openai/test_serving_responses_stream.py](test/registered/unit/entrypoints/openai/test_serving_responses_stream.py)
- [test/registered/unit/entrypoints/openai/utils.py](test/registered/unit/entrypoints/openai/utils.py)
- [test/registered/unit/parser/test_jinja_template_utils.py](test/registered/unit/parser/test_jinja_template_utils.py)

</details>



## Purpose and scope

SGLang exposes multiple user-facing interfaces for model serving across programmatic Python applications, HTTP/OpenAI-compatible clients (including chat, completions, and `/v1/responses` endpoints), gRPC clients, Anthropic/Ollama compatibility layers, and chat-oriented frontends. This parent page provides a high-level overview of these entry points and maps them to their underlying serving, protocol, and formatting components. Detailed method signatures, parameter specifications, and wire formats are documented in the respective child pages.

Sources: [python/sglang/srt/entrypoints/openai/serving_chat.py:50-87](), [python/sglang/srt/entrypoints/openai/protocol.py:14-38](), [python/sglang/srt/entrypoints/openai/serving_responses.py:180-196]()

## Interface overview

The SGLang runtime (SRT) architecture organizes its external interfaces by communication channel. The Python Engine serves embedded applications, FastAPI powers the HTTP and OpenAI-compatible REST endpoints, and a Rust-backed gRPC server via PyO3 handles typed and pass-through RPCs. 

### Interface-to-code map

| User-facing Area | Code Entity | Role / File Location |
|---|---|---|
| HTTP FastAPI Server | `FastAPI` app | Implements REST routes and middleware |
| OpenAI Chat Serving | `OpenAIServingChat` | Handles chat completion routes and request translation [python/sglang/srt/entrypoints/openai/serving_chat.py:50-87]() |
| OpenAI Completion Serving | `OpenAIServingCompletion` | Converts text completion requests into `GenerateReqInput` [python/sglang/srt/entrypoints/openai/serving_completions.py:49-75]() |
| OpenAI Responses Serving | `OpenAIServingResponses` | Handles `/v1/responses` requests and structured tool call pipelines [python/sglang/srt/entrypoints/openai/serving_responses.py:180-196]() |
| Python-gRPC Bridge | `RuntimeHandle` | Exposes synchronous methods called by Rust gRPC via PyO3 |

Sources: [python/sglang/srt/entrypoints/openai/serving_chat.py:50-87](), [python/sglang/srt/entrypoints/openai/serving_completions.py:49-75](), [python/sglang/srt/entrypoints/openai/serving_responses.py:180-196]()

### Natural Language Requests to Serving Code Entities

This diagram bridges natural language interface concepts to concrete classes and protocol definitions across the HTTP and gRPC subsystems.

Title for Diagram: "API Request Types to Code Entities"

```mermaid
flowchart LR
    HTTPRequest["HTTP_REST_Request"]
    GrpcRequest["gRPC_Protocol_Request"]
    FastAPIApp["FastAPI_Server"]
    GrpcBridge["RuntimeHandle"]
    ChatServing["OpenAIServingChat"]
    CompletionServing["OpenAIServingCompletion"]
    ResponsesServing["OpenAIServingResponses"]

    HTTPRequest --> FastAPIApp
    GrpcRequest --> GrpcBridge
    FastAPIApp --> ChatServing
    FastAPIApp --> CompletionServing
    FastAPIApp --> ResponsesServing
```

Sources: [python/sglang/srt/entrypoints/openai/serving_chat.py:50-87](), [python/sglang/srt/entrypoints/openai/serving_completions.py:49-75](), [python/sglang/srt/entrypoints/openai/serving_responses.py:180-196]()

## Python Engine API

The Python Engine API provides a direct programmatic interface to the SGLang runtime for embedded workflows, automated testing, and custom orchestration scripts. It wraps process managers, tokenization pipelines, and model execution loops into a unified class interface. 

For full documentation on the `Engine` class, `generate` and `async_generate` methods, session management, and weight update APIs, see [Python Engine API](#13.1).

Sources: [python/sglang/srt/entrypoints/openai/serving_base.py:27-38]()

## HTTP Server and OpenAI-Compatible API

The HTTP server is built on FastAPI and uvicorn, exposing a comprehensive set of REST endpoints mirroring the OpenAI API specification (including `/v1/chat/completions`, `/v1/completions`, and `/v1/responses`), alongside extensions for Anthropic and Ollama compatibility. It manages request routing, JSON validation, streaming response serialization via `StreamingResponse`, and metrics middleware.

For detailed endpoint documentation, request/response formats, and third-party compatibility layers, see [HTTP Server and OpenAI-Compatible API](#13.2).

Sources: [python/sglang/srt/entrypoints/openai/protocol.py:14-38](), [python/sglang/srt/entrypoints/openai/serving_base.py:79-142](), [python/sglang/srt/entrypoints/openai/serving_responses.py:180-196]()

## Chat Templates and Conversation Formatting

SGLang includes a robust chat template and formatting engine managed by model-specific encoding adapters and prompt segment renderers [python/sglang/srt/entrypoints/openai/chat_encoding.py:20-30](). It automatically detects model metadata or uses explicit user configurations to apply correct chat templates (`tokenizer.apply_chat_template`), parsing multi-turn conversations and formatting system prompts.

For details on the template system, model-specific overrides, and conversation formatting rules, see [Chat Templates and Conversation Formatting](#13.3).

Sources: [python/sglang/srt/entrypoints/openai/chat_encoding.py:20-59]()

### Natural Language Chat Prompts to Template Code Entities

This diagram maps user-facing chat message inputs to the underlying template management and encoding structures.

Title for Diagram: "Chat Prompts to Template Code Entities"

```mermaid
flowchart LR
    UserChat["User_Chat_Messages"]
    ChatEncoding["resolve_chat_encoding_spec"]
    EncodeSimpleChat["encode_simple_chat"]
    ApplyTemplate["apply_chat_template"]
    PromptTokens["Prompt_Token_IDs"]

    UserChat --> ChatEncoding
    ChatEncoding --> EncodeSimpleChat
    ChatEncoding --> ApplyTemplate
    EncodeSimpleChat --> PromptTokens
    ApplyTemplate --> PromptTokens
```

Sources: [python/sglang/srt/entrypoints/openai/chat_encoding.py:20-59](), [python/sglang/srt/entrypoints/openai/chat_encoding.py:91-135]()

## gRPC Server Interface

SGLang features a high-performance Rust-based gRPC frontend (`sglang-grpc`) integrated via PyO3. The service definitions are established via Protocol Buffers (`sglang.proto`), supporting both SGLang-native typed RPCs and OpenAI-compatible JSON pass-through RPCs. 

For detailed protobuf specifications, the gRPC request manager, and the Rust frontend pipeline, see [gRPC Server Interface](#13.4).

Sources: [python/sglang/srt/entrypoints/openai/protocol.py:14-38]()

## Child pages

- [Python Engine API](#13.1) — Document Engine class, generate/async_generate methods, session management, and weight update APIs.
- [HTTP Server and OpenAI-Compatible API](#13.2) — Explain FastAPI server, OpenAI API endpoints, Anthropic/Ollama compatibility, and request/response formats.
- [Chat Templates and Conversation Formatting](#13.3) — Document ChatTemplate system, model-specific templates, template detection, and conversation formatting.
- [gRPC Server Interface](#13.4) — Document the gRPC server, protobuf definitions (proto/), gRPC request manager, the Rust-based sglang-grpc extension, and the sglang-server Rust frontend pipeline.

Sources: [python/sglang/srt/entrypoints/openai/serving_chat.py:50-87](), [python/sglang/srt/entrypoints/openai/protocol.py:14-38]()

---

