<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 15 Serving Infrastructure · fetched 2026-11-19 -->

# Serving Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorrt_llm/llmapi/reasoning_parser.py](tensorrt_llm/llmapi/reasoning_parser.py)
- [tensorrt_llm/serve/chat_tokenization.py](tensorrt_llm/serve/chat_tokenization.py)
- [tensorrt_llm/serve/extensions/__init__.py](tensorrt_llm/serve/extensions/__init__.py)
- [tensorrt_llm/serve/extensions/nemotron.py](tensorrt_llm/serve/extensions/nemotron.py)
- [tensorrt_llm/serve/harmony_adapter.py](tensorrt_llm/serve/harmony_adapter.py)
- [tensorrt_llm/serve/openai_protocol.py](tensorrt_llm/serve/openai_protocol.py)
- [tensorrt_llm/serve/openai_server.py](tensorrt_llm/serve/openai_server.py)
- [tensorrt_llm/serve/postprocess_handlers.py](tensorrt_llm/serve/postprocess_handlers.py)
- [tensorrt_llm/serve/render/__init__.py](tensorrt_llm/serve/render/__init__.py)
- [tensorrt_llm/serve/render/chat.py](tensorrt_llm/serve/render/chat.py)
- [tensorrt_llm/serve/render/prompt_types.py](tensorrt_llm/serve/render/prompt_types.py)
- [tensorrt_llm/serve/render/resources.py](tensorrt_llm/serve/render/resources.py)
- [tensorrt_llm/serve/resource_governor.py](tensorrt_llm/serve/resource_governor.py)
- [tensorrt_llm/serve/responses_utils.py](tensorrt_llm/serve/responses_utils.py)
- [tensorrt_llm/serve/router_utils.py](tensorrt_llm/serve/router_utils.py)
- [tensorrt_llm/serve/serving_extensions.py](tensorrt_llm/serve/serving_extensions.py)
- [tensorrt_llm/serve/tool_parser/base_tool_parser.py](tensorrt_llm/serve/tool_parser/base_tool_parser.py)
- [tensorrt_llm/serve/tool_parser/kimi_k3_tool_parser.py](tensorrt_llm/serve/tool_parser/kimi_k3_tool_parser.py)
- [tensorrt_llm/serve/tool_parser/qwen3_coder_parser.py](tensorrt_llm/serve/tool_parser/qwen3_coder_parser.py)
- [tensorrt_llm/serve/tool_parser/tool_parser_factory.py](tensorrt_llm/serve/tool_parser/tool_parser_factory.py)
- [tests/unittest/api_stability/references/trtllm_serve_api.yaml](tests/unittest/api_stability/references/trtllm_serve_api.yaml)
- [tests/unittest/llmapi/apps/_test_openai_chat_harmony.py](tests/unittest/llmapi/apps/_test_openai_chat_harmony.py)
- [tests/unittest/llmapi/apps/_test_openai_chat_harmony_perf_metrics.py](tests/unittest/llmapi/apps/_test_openai_chat_harmony_perf_metrics.py)
- [tests/unittest/llmapi/apps/_test_openai_responses.py](tests/unittest/llmapi/apps/_test_openai_responses.py)
- [tests/unittest/llmapi/apps/test_chat_template_kwargs_guard.py](tests/unittest/llmapi/apps/test_chat_template_kwargs_guard.py)
- [tests/unittest/llmapi/apps/test_harmony_channel_validation.py](tests/unittest/llmapi/apps/test_harmony_channel_validation.py)
- [tests/unittest/llmapi/apps/test_harmony_parsing.py](tests/unittest/llmapi/apps/test_harmony_parsing.py)
- [tests/unittest/llmapi/apps/test_openai_protocol_chat_store.py](tests/unittest/llmapi/apps/test_openai_protocol_chat_store.py)
- [tests/unittest/llmapi/apps/test_reasoning_prompt_resolution.py](tests/unittest/llmapi/apps/test_reasoning_prompt_resolution.py)
- [tests/unittest/llmapi/apps/test_render_callers.py](tests/unittest/llmapi/apps/test_render_callers.py)
- [tests/unittest/llmapi/apps/test_render_core.py](tests/unittest/llmapi/apps/test_render_core.py)
- [tests/unittest/llmapi/apps/test_responses_streaming_tool_calls.py](tests/unittest/llmapi/apps/test_responses_streaming_tool_calls.py)
- [tests/unittest/llmapi/apps/test_serving_extensions.py](tests/unittest/llmapi/apps/test_serving_extensions.py)
- [tests/unittest/llmapi/apps/test_tool_parsers.py](tests/unittest/llmapi/apps/test_tool_parsers.py)
- [tests/unittest/llmapi/test_reasoning_parser.py](tests/unittest/llmapi/test_reasoning_parser.py)

</details>



## Purpose and scope

This page maps the serving layer between client-facing APIs and TensorRT-LLM inference components. It focuses on the main serving patterns and their code entities; implementation details are covered in the child pages. The HTTP server imports FastAPI and Uvicorn alongside `AsyncLLM`, protocol schemas, post-processing, routing, and metrics components. [tensorrt_llm/serve/openai_server.py:28-40]()

For server launch options, see [trtllm-serve: Inference Server](#4.1). For the lower-level runtime, see [C++ Runtime and Batch Manager](#20).

Sources: [tensorrt_llm/serve/openai_server.py:28-40]()

---

## Architecture Overview

Serving translates incoming requests into model-facing work, then formats generated results for clients. The HTTP path brings together protocol models, request handling, `AsyncLLM`, and response post-processing. A disaggregated path adds an orchestration service and routers to coordinate context and generation roles. [tensorrt_llm/serve/openai_server.py:39-69]()

The serving layer also includes modules for tool parsing, reasoning extraction, response formatting, cluster routing, and performance metrics. The gRPC and OpenEngine interfaces are covered separately in [gRPC and OpenEngine Interfaces](#15.7). [tensorrt_llm/serve/openai_server.py:87-124]()

### Serving request path: client concepts to code entities

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Client["HTTP client"]
        ChatRoute["Chat completion request"]
        Result["Formatted response"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Protocol["openai_protocol.py"]
        Server["openai_server.py"]
        Model["AsyncLLM"]
        Postproc["postprocess_handlers.py"]
    end
    Client --> ChatRoute
    ChatRoute --> Protocol
    Protocol --> Server
    Server --> Model
    Model --> Postproc
    Postproc --> Result
```

Sources: [tensorrt_llm/serve/openai_server.py:28-40](), [tensorrt_llm/serve/openai_server.py:96-124](), [tensorrt_llm/serve/openai_protocol.py:50-66](), [tensorrt_llm/serve/postprocess_handlers.py:39-63]()

### Disaggregated serving path: roles to code entities

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Request["Inference request"]
        Ctx["Context role"]
        Gen["Generation role"]
        Response["Client response"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        DisaggServer["openai_disagg_server.py"]
        Service["OpenAIDisaggregatedService"]
        Coordinator["DisaggCoordinator"]
        CtxRouter["ctx_router"]
        GenRouter["gen_router"]
    end
    Request --> DisaggServer
    DisaggServer --> Service
    Service --> Coordinator
    Coordinator --> CtxRouter
    Coordinator --> GenRouter
    CtxRouter --> Ctx
    GenRouter --> Gen
    Gen --> Response
```

Sources: [tensorrt_llm/serve/openai_disagg_server.py:57-72](), [tensorrt_llm/serve/openai_disagg_service.py:48-73](), [tensorrt_llm/serve/openai_disagg_service.py:93-120]()

---

## 15.1 OpenAI Compatible Server

`openai_server.py` is the HTTP serving entry point represented in the supplied code. It imports FastAPI/Uvicorn, `AsyncLLM`, protocol schemas, render helpers, response post-processors, and performance metrics middleware. The protocol models are defined in `openai_protocol.py`; together these components connect API requests to model execution and response formatting. [tensorrt_llm/serve/openai_server.py:28-40](), [tensorrt_llm/serve/openai_server.py:96-124]()

The server imports OpenAI protocol types for chat completions, completions, and responses, as well as video route support and Anthropic adapters. For endpoint and protocol details, see [OpenAI Compatible Server](#15.1). [tensorrt_llm/serve/openai_server.py:70-119]()

Sources: [tensorrt_llm/serve/openai_server.py:28-40](), [tensorrt_llm/serve/openai_server.py:70-119](), [tensorrt_llm/serve/openai_protocol.py:50-66]()

---

## 15.2 Disaggregated Serving Architecture

Disaggregated serving separates context and generation roles behind `OpenAIDisaggregatedService`. The service obtains context and generation routers from its coordinator and selects a scheduling style; its completion methods dispatch requests through the selected disaggregated path. [tensorrt_llm/serve/openai_disagg_service.py:48-90](), [tensorrt_llm/serve/openai_disagg_service.py:93-120]()

`openai_disagg_server.py` connects this service with the coordinator, routing, clients, cluster storage, and performance metrics. For the KV-cache transfer mechanisms and full lifecycle, see [Disaggregated Serving Architecture](#15.2). [tensorrt_llm/serve/openai_disagg_server.py:52-72]()

Sources: [tensorrt_llm/serve/openai_disagg_service.py:48-90](), [tensorrt_llm/serve/openai_disagg_service.py:93-120](), [tensorrt_llm/serve/openai_disagg_server.py:52-72]()

---

## 15.3 Service Discovery and Routing

The routing layer represents backend servers with `ServerState`, which tracks active request and token counts and exposes an asynchronous health check against `/health`. `KvCacheAwareServerState` adds KV-cache block tracking. [tensorrt_llm/serve/router.py:57-103](), [tensorrt_llm/serve/router.py:105-161]()

`openai_disagg_service.py` uses coordinator-provided context and generation routers, while `router.py` imports metadata configuration and request-routing utilities. For discovery, affinity, authentication, and scaling details, see [Service Discovery and Routing](#15.3). [tensorrt_llm/serve/openai_disagg_service.py:57-63](), [tensorrt_llm/serve/router.py:25-37]()

Sources: [tensorrt_llm/serve/router.py:25-37](), [tensorrt_llm/serve/router.py:57-103](), [tensorrt_llm/serve/router.py:105-161](), [tensorrt_llm/serve/openai_disagg_service.py:57-63]()

---

## 15.4 Tool Calling and Function Calling

Tool parsing is part of response handling: `postprocess_handlers.py` imports `ToolParserFactory` and tool-parser interfaces, and `ChatPostprocArgs` carries tool configuration and parser state. The protocol layer defines OpenAI-style tool-related request types. [tensorrt_llm/serve/postprocess_handlers.py:42-63](), [tensorrt_llm/serve/postprocess_handlers.py:89-110](), [tensorrt_llm/serve/openai_protocol.py:50-66]()

The `ToolParserFactory` [tensorrt_llm/serve/tool_parser/tool_parser_factory.py:68-84]() maps model types to specific tool parser implementations, such as `Qwen3ToolParser`, `DeepSeekV3Parser`, `Gemma4ToolParser`, and `Glm4ToolParser`. [tensorrt_llm/serve/tool_parser/tool_parser_factory.py:9-23]() These parsers implement the `BaseToolParser` interface [tensorrt_llm/serve/tool_parser/base_tool_parser.py:66-80]() to detect and extract tool calls from model output, handling both one-time and streaming incremental parsing. [tensorrt_llm/serve/tool_parser/base_tool_parser.py:81-105]()

For parser implementations, factory behavior, and structural tag handling, see [Tool Calling and Function Calling](#15.4).

Sources: [tensorrt_llm/serve/postprocess_handlers.py:42-63](), [tensorrt_llm/serve/postprocess_handlers.py:89-110](), [tensorrt_llm/serve/openai_protocol.py:50-66](), [tensorrt_llm/serve/tool_parser/tool_parser_factory.py:9-23](), [tensorrt_llm/serve/tool_parser/tool_parser_factory.py:68-84](), [tensorrt_llm/serve/tool_parser/base_tool_parser.py:66-80](), [tensorrt_llm/serve/tool_parser/base_tool_parser.py:81-105]()

---

## 15.5 Response Post-Processing and Reasoning Parsers

`postprocess_handlers.py` brings together response schemas, tool parsing, Harmony handling, and reasoning parser interfaces. The `ReasoningParserFactory` [tensorrt_llm/llmapi/reasoning_parser.py:68-85]() supports registered parser implementations and creates a parser from a key, allowing response processing to select model-appropriate reasoning behavior. [tensorrt_llm/serve/postprocess_handlers.py:34-63](), [tensorrt_llm/llmapi/reasoning_parser.py:37-85]()

The `BaseReasoningParser` [tensorrt_llm/llmapi/reasoning_parser.py:152-162]() defines the interface for parsing reasoning content, with implementations like `DeepSeekV41ReasoningParser` and `NemotronV3ReasoningParser` handling model-specific reasoning formats. [tests/unittest/llmapi/test_reasoning_parser.py:24-27]() The factory also provides methods to determine if a parser resolves thinking from the prompt [tensorrt_llm/llmapi/reasoning_parser.py:88-91]() and to resolve prefilled thinking markers. [tensorrt_llm/llmapi/reasoning_parser.py:94-135]()

The serving protocol also imports guided-decoding and thinking-budget support. For reasoning extraction, formatting, and guided decoding details, see [Response Post-Processing and Reasoning Parsers](#15.5). [tensorrt_llm/serve/openai_protocol.py:59-66](), [tensorrt_llm/serve/openai_server.py:59-69]()

Sources: [tensorrt_llm/serve/postprocess_handlers.py:34-63](), [tensorrt_llm/llmapi/reasoning_parser.py:37-85](), [tensorrt_llm/llmapi/reasoning_parser.py:68-85](), [tensorrt_llm/llmapi/reasoning_parser.py:88-91](), [tensorrt_llm/llmapi/reasoning_parser.py:94-135](), [tensorrt_llm/llmapi/reasoning_parser.py:152-162](), [tensorrt_llm/serve/openai_protocol.py:59-66](), [tensorrt_llm/serve/openai_server.py:59-69](), [tests/unittest/llmapi/test_reasoning_parser.py:24-27]()

---

## 15.6 Harmony Adapter for GPT-OSS Models

Harmony support is integrated into response handling: `postprocess_handlers.py` imports Harmony response handlers, and `responses_utils.py` imports Harmony message and encoding types. The Responses API utilities also provide Harmony encoding access for token decoding. [tensorrt_llm/serve/postprocess_handlers.py:39-41](), [tensorrt_llm/serve/responses_utils.py:39-43](), [tensorrt_llm/serve/responses_utils.py:121-135]()

The `HarmonyAdapter` [tensorrt_llm/serve/harmony_adapter.py:101]() and `HarmonyStreamState` [tensorrt_llm/serve/harmony_adapter.py:47-97]() classes manage the conversion of model outputs into OpenAI-compatible deltas, handling channel transitions and tool calls for streaming responses. [tensorrt_llm/serve/harmony_adapter.py:102-152]() This adapter ensures that GPT-OSS models can produce structured outputs that align with the Harmony protocol.

For the specialized GPT-OSS adapter and channel-based formatting, see [Harmony Adapter for GPT-OSS Models](#15.6).

Sources: [tensorrt_llm/serve/postprocess_handlers.py:39-41](), [tensorrt_llm/serve/responses_utils.py:39-43](), [tensorrt_llm/serve/responses_utils.py:121-135](), [tensorrt_llm/serve/harmony_adapter.py:47-97](), [tensorrt_llm/serve/harmony_adapter.py:101](), [tensorrt_llm/serve/harmony_adapter.py:102-152]()

---

## 15.7 gRPC and OpenEngine Interfaces

The gRPC and OpenEngine interfaces form a separate serving topic from the HTTP components described here. Their package structure, server implementation, bindings, and optional-dependency behavior are covered in [gRPC and OpenEngine Interfaces](#15.7).

Sources: [tensorrt_llm/serve/openai_server.py:28-40]()

---

## Summary

The serving layer connects HTTP-facing protocol handling to model execution and response processing, and supports a disaggregated path that coordinates context and generation services through routers. The child pages provide the implementation detail for API compatibility, routing, tool and reasoning parsing, Harmony handling, disaggregated serving, and gRPC/OpenEngine interfaces. [tensorrt_llm/serve/openai_server.py:28-40](), [tensorrt_llm/serve/openai_disagg_service.py:48-90]()

Sources: [tensorrt_llm/serve/openai_server.py:28-40](), [tensorrt_llm/serve/openai_disagg_service.py:48-90]()

---

## References to Child Pages

- [OpenAI Compatible Server](#15.1)
- [Disaggregated Serving Architecture](#15.2)
- [Service Discovery and Routing](#15.3)
- [Tool Calling and Function Calling](#15.4)
- [Response Post-Processing and Reasoning Parsers](#15.5)
- [Harmony Adapter for GPT-OSS Models](#15.6)
- [gRPC and OpenEngine Interfaces](#15.7)

Sources: [tensorrt_llm/serve/openai_server.py:28-40](), [tensorrt_llm/serve/openai_disagg_server.py:52-72](), [tensorrt_llm/serve/openai_disagg_service.py:48-90](), [tensorrt_llm/serve/router.py:57-103](), [tensorrt_llm/serve/postprocess_handlers.py:34-63](), [tensorrt_llm/llmapi/reasoning_parser.py:37-85]()

---

