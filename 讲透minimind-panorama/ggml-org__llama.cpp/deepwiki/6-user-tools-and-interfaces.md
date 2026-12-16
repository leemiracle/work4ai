<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 6 User Tools and Interfaces · fetched 2026-11-26 -->

# User Tools and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [common/http.h](common/http.h)
- [include/llama.h](include/llama.h)
- [src/llama.cpp](src/llama.cpp)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/cli/cli.cpp](tools/cli/cli.cpp)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



## Purpose and scope

This page introduces the user-facing interfaces around `llama.cpp`: local command-line programs, the HTTP server and its router role, the Web UI, multimodal and speech-related tools, and built-in tools with Model Context Protocol (MCP) integration. It maps these user-level concepts to selected code entities; the child pages cover each area in detail. The shared `llama_example` enumeration includes CLI, server, multimodal, TTS, and other tool categories, while the server README describes the HTTP APIs, web UI, and tool support at a feature level. [common/common.h:89-118]() [tools/server/README.md:1-20]()

Sources: [common/common.h:89-118](), [tools/server/README.md:1-20]()

## User-facing tool families

| User need | Representative names | Where to go next |
|---|---|---|
| Run inference or utility tasks locally | `llama-cli`, `bench`, `perplexity`, `completion`, `tokenize`, `results`, `fit-params`, `diffusion-cli` | [Command-Line Tools](#6.1) |
| Expose inference over HTTP | `llama-server`, REST APIs, streaming and monitoring | [llama-server HTTP API](#6.2) |
| Serve and manage multiple models | Router role, model instances | [Router Mode and Model Management](#6.3) |
| Interact through a browser | Web UI | [Web UI](#6.4) |
| Process image and audio inputs | `libmtmd`, `mtmd-cli`, `.mmproj` | [Multimodal Support (libmtmd)](#6.5) |
| Generate speech | `llama-tts`, OuteTTS, WavTokenizer | [Text-to-Speech (TTS)](#6.6) |
| Execute tools and MCP integrations | `/tools` API, filesystem/shell tools, MCP server | [Built-in Tools and MCP Integration](#6.7) |

The common example categories identify CLI, server, multimodal, TTS, diffusion, benchmarking, tokenization, and other utilities. The server README describes a REST API and an accompanying Web UI, with compatible chat and embeddings interfaces, function calling, tool use, and multimodal support. [common/common.h:89-118]() [tools/server/README.md:1-20]()

Sources: [common/common.h:89-118](), [tools/server/README.md:1-20]()

## How the interfaces fit together

The tools present different entry points to inference and related workflows. Command-line programs use shared argument definitions; the server exposes HTTP routes and distinguishes a model-serving instance from a router role. Server request handling, model management, and tool integration are implemented in separate components [tools/server/server.cpp:1-8](), while the shared example enumeration identifies multimodal, TTS, and tool execution categories [common/common.h:89-118]().

Diagram: User-facing entry points mapped to code entities
```mermaid
flowchart LR
    CLI["Localcommand-linetools"]
    EX["LLAMA_EXAMPLE_CLI"]
    ARGS["common_arg_defs"]
    CLI --> EX
    CLI --> ARGS

    HTTP["HTTPinferenceservice"]
    SERVER["llama_server"]
    ROUTES["server_register_routes"]
    HTTP --> SERVER
    SERVER --> ROUTES

    ROUTER["Multi-modelrouter"]
    ROLE["SERVER_ROLE_ROUTER"]
    MODELS["server_models"]
    ROUTER --> ROLE
    ROUTER --> MODELS

    MEDIA["Multimodalandspeechtools"]
    MTMD["LLAMA_EXAMPLE_MTMD"]
    TTS["LLAMA_EXAMPLE_TTS"]
    MEDIA --> MTMD
    MEDIA --> TTS

    TOOLS["Built-intoolsandMCP"]
    STOOLS["server_tools"]
    TOOLS --> STOOLS
```
Sources: [common/common.h:89-118](), [common/arg.cpp:54-61](), [tools/server/server.cpp:1-8](), [tools/server/server.cpp:49-53,106-115,172-175](), [tools/server/server-models.cpp:1-13]()

## 6.1. Command-Line Tools

The command-line tool family includes interactive inference and utility tasks such as benchmarking, perplexity evaluation, completion, tokenization, results handling, parameter fitting, and diffusion. The common example categories include CLI, benchmark, perplexity, tokenization, results, fit-params, and diffusion [common/common.h:89-118]().

For details, see [Command-Line Tools](#6.1).

Sources: [common/common.h:89-118]()

## 6.2. llama-server HTTP API

`llama-server` provides an HTTP interface to inference. Its README describes OpenAI-compatible chat, responses, and embeddings routes, Anthropic Messages compatibility, reranking, multimodal API support, monitoring, function calling, and a Web UI. The server source registers routes through `server_register_routes`; request exceptions are wrapped into HTTP error responses [tools/server/README.md:1-20]() [tools/server/server.cpp:62-100,172-175]().

For details, see [llama-server HTTP API](#6.2).

Sources: [tools/server/README.md:1-20](), [tools/server/server.cpp:62-100,172-175]()

## 6.3. Router Mode and Model Management

The server identifies its role from whether a model is configured: a server without a model is treated as a router, while a configured model yields an instance role. Model-management code includes a `server_monitor` that watches child processes and processes watch, stop, and quit commands [tools/server/server.cpp:106-115]() [tools/server/server-models.cpp:52-84,112-143]().

For details, see [Router Mode and Model Management](#6.3).

Sources: [tools/server/server.cpp:106-115](), [tools/server/server-models.cpp:52-84,112-143]()

## 6.4. Web UI

The server README identifies an easy-to-use Web UI as part of the server offering. This page treats the browser interface as a user-facing layer alongside the HTTP API; implementation and build details belong in the child page [tools/server/README.md:3-5,7-20]().

For details, see [Web UI](#6.4).

Sources: [tools/server/README.md:3-5,7-20]()

## 6.5. Multimodal Support (libmtmd)

Multimodal inference is represented in the shared tool categories by `LLAMA_EXAMPLE_MTMD`; the server README also lists multimodal support, including OpenAI-compatible API support. The associated child page covers `libmtmd`, image and audio inference, CLIP, projection files, and the command-line tool [common/common.h:89-118]() [tools/server/README.md:7-20]().

For details, see [Multimodal Support (libmtmd)](#6.5).

Sources: [common/common.h:89-118](), [tools/server/README.md:7-20]()

## 6.6. Text-to-Speech (TTS)

TTS has its own shared example category, `LLAMA_EXAMPLE_TTS`. The child page covers the speech tools and audio decoding pipeline [common/common.h:89-118]().

For details, see [Text-to-Speech (TTS)](#6.6).

Sources: [common/common.h:89-118]()

## 6.7. Built-in Tools and MCP Integration

The server provides built-in tool capabilities and Model Context Protocol (MCP) server integration, managed via components like `server-tools.h` included in the server module [tools/server/server.cpp:1-8](). This layer handles execution isolation (local, container, or SSH) and standard filesystem or shell operations exposed through the `/tools` API.

For details, see [Built-in Tools and MCP Integration](#6.7).

Sources: [tools/server/server.cpp:1-8]()

## Natural-language concepts mapped to code entities

This view connects user-facing names with identifiers that are useful when navigating the code. The common example enum names tool categories; the server uses `llama_server`, `SERVER_ROLE_ROUTER`, `server_models`, and `server-tools.h` for server, model-management, and tool-integration concerns [common/common.h:89-118]() [tools/server/server.cpp:1-8]() [tools/server/server.cpp:49-53,106-115]() [tools/server/server-models.cpp:52-64]().

Diagram: User terminology to implementation identifiers
```mermaid
flowchart LR
    USERCLI["Runalocaltool"]
    EXCLI["LLAMA_EXAMPLE_CLI"]
    ARGS["common_arg_defs"]
    USERCLI --> EXCLI
    USERCLI --> ARGS

    USERHTTP["ServerequestsoverHTTP"]
    ENTRY["llama_server"]
    REGISTER["server_register_routes"]
    USERHTTP --> ENTRY
    ENTRY --> REGISTER

    USERMODELS["Managemultiplemodelprocesses"]
    ROUTER["SERVER_ROLE_ROUTER"]
    MONITOR["server_monitor"]
    USERMODELS --> ROUTER
    USERMODELS --> MONITOR

    USERMEDIA["Usemultimodalandspeechtools"]
    MTMD["LLAMA_EXAMPLE_MTMD"]
    TTS["LLAMA_EXAMPLE_TTS"]
    USERMEDIA --> MTMD
    USERMEDIA --> TTS

    USERTOOLS["ExecutetoolsandsCPintegration"]
    STOOLS["server_tools"]
    USERTOOLS --> STOOLS
```
Sources: [common/common.h:89-118](), [common/arg.cpp:54-61](), [tools/server/server.cpp:1-8](), [tools/server/server.cpp:49-53,106-115,172-175](), [tools/server/server-models.cpp:52-64]()

## Summary

The user-facing tools provide several complementary entry points: local command-line programs, an HTTP API, router-based model serving, a browser UI, multimodal and speech tools, and built-in tools with MCP server integration. Shared example categories and server components provide code navigation points; the child pages describe each interface in detail [common/common.h:89-118]() [tools/server/README.md:1-20]() [tools/server/server.cpp:1-8]() [tools/server/server.cpp:106-115]().

Sources: [common/common.h:89-118](), [tools/server/README.md:1-20](), [tools/server/server.cpp:1-8](), [tools/server/server.cpp:106-115]()

---

