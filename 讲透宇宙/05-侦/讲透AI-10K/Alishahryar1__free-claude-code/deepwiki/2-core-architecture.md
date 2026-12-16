<!-- source: DeepWiki mcp.deepwiki.com · repo Alishahryar1/free-claude-code · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/api/app.py](src/free_claude_code/api/app.py)
- [src/free_claude_code/api/request_outcomes.py](src/free_claude_code/api/request_outcomes.py)
- [src/free_claude_code/api/response_streams.py](src/free_claude_code/api/response_streams.py)
- [src/free_claude_code/core/anthropic/stream_contracts.py](src/free_claude_code/core/anthropic/stream_contracts.py)
- [src/free_claude_code/core/anthropic/streaming/decoder.py](src/free_claude_code/core/anthropic/streaming/decoder.py)
- [src/free_claude_code/core/request_outcomes.py](src/free_claude_code/core/request_outcomes.py)
- [src/free_claude_code/providers/anthropic_messages/transport.py](src/free_claude_code/providers/anthropic_messages/transport.py)
- [src/free_claude_code/providers/gemini/transport.py](src/free_claude_code/providers/gemini/transport.py)
- [src/free_claude_code/providers/openai_chat/transport.py](src/free_claude_code/providers/openai_chat/transport.py)
- [src/free_claude_code/providers/openai_responses/transport.py](src/free_claude_code/providers/openai_responses/transport.py)
- [src/free_claude_code/providers/openai_stream.py](src/free_claude_code/providers/openai_stream.py)
- [src/free_claude_code/providers/stream_failure_resolution/__init__.py](src/free_claude_code/providers/stream_failure_resolution/__init__.py)
- [src/free_claude_code/providers/stream_failure_resolution/decision.py](src/free_claude_code/providers/stream_failure_resolution/decision.py)
- [tests/api/test_request_outcomes.py](tests/api/test_request_outcomes.py)
- [tests/contracts/test_import_boundaries.py](tests/contracts/test_import_boundaries.py)
- [tests/core/anthropic/test_sse_decoder.py](tests/core/anthropic/test_sse_decoder.py)
- [tests/providers/test_sdk_stream_lifecycle.py](tests/providers/test_sdk_stream_lifecycle.py)
- [tests/providers/test_stream_failure_resolution.py](tests/providers/test_stream_failure_resolution.py)

</details>



## Purpose and Scope

This page provides an architectural overview of the Free Claude Code proxy request pipeline. It details how agent client requests flow from ingress through the FastAPI proxy layer, application model routing, request optimization, protocol translation, and out to backend LLM providers. As a parent page, it introduces the core architectural packages and layers, linking to detailed child pages for deeper technical reference.

Sources: [tests/contracts/test_import_boundaries.py:13-32](), [src/free_claude_code/api/app.py:1-63]()

---

### Request Pipeline Overview

The system operates through a multi-layered pipeline that handles everything from local request optimization to complex tool-call parsing, stream adaptation, and model fallback orchestration.

#### High-Level Data Flow
The following diagram illustrates the path of a request from the user's terminal, IDE, or messaging app through the proxy layers to the final LLM provider.

**Diagram: Request Flow from Clients to Providers**
```mermaid
flowchart TD
    subgraph "ClientSpace"["Client Space"]
        [CLI]["fcc-claude / fcc-codex / fcc-pi"]
        [IDE]["VSCode / JetBrains Extensions"]
        [MSG]["Messaging (Discord / Telegram)"]
    end

    subgraph "APILayer"["API Layer (api/)"]
        [ROUTES]["api/routes.py: /v1/messages"]
        [HANDLERS]["api/handlers/: MessagesHandler"]
        [FASTPATH]["api/optimization_handlers.py"]
    end

    subgraph "ApplicationLayer"["Application Layer (application/)"]
        [EXECUTOR]["application/execution.py: ProviderExecutor"]
        [ROUTER]["application/routing.py: ModelRouter"]
    end

    subgraph "RuntimeLayer"["Runtime Layer (runtime/)"]
        [LEASE]["runtime/generation.py: ProviderGenerationLease"]
        [PRUN]["runtime/provider_runtime.py: ProviderRuntime"]
    end

    subgraph "ProviderLayer"["Provider Layer (providers/)"]
        [OPENAI]["providers/openai_chat/: OpenAIChatProvider"]
        [NIM]["providers/nvidia_nim/: NvidiaNimProvider"]
    end

    [CLI] -->|HTTP| [ROUTES]
    [IDE] -->|HTTP| [ROUTES]
    [MSG] -->|CLI Subprocess| [CLI]
    
    [ROUTES] --> [HANDLERS]
    [HANDLERS] --> [FASTPATH]
    [HANDLERS] --> [ROUTER]
    [HANDLERS] --> [EXECUTOR]
    
    [EXECUTOR] --> [LEASE]
    [LEASE] --> [PRUN]
    [PRUN] --> [OPENAI]
    [PRUN] --> [NIM]
```
Sources: [src/free_claude_code/api/app.py:51-63](), [src/free_claude_code/api/routes.py:1-35]()

---

### Core Subsystems

#### 1. FastAPI Application & Lifecycle
The proxy is built on FastAPI (`create_app` in `src/free_claude_code/api/app.py:51`), utilizing an asynchronous lifecycle to manage provider runtimes and background tasks. The `ApplicationRuntime` orchestrates startup and shutdown, while runtime supervision handles hot-reloads via provider generation leases, allowing active streams to finish on old configurations while new requests use updated settings.

For details, see [FastAPI Application & Lifecycle](#2.1).

Sources: [src/free_claude_code/api/app.py:51-63](), [src/free_claude_code/api/response_streams.py:59-116]()

#### 2. API Routes & Request Handling
The `api/` package acts as the HTTP adapter. It hosts endpoints for `/v1/messages` (Anthropic), `/v1/responses` (OpenAI), `/v1/chat/completions`, Gemini ingress, and `/v1/models`. Handlers manage the transition from HTTP requests to internal application logic, including validation, token counting, auth middleware, and streaming response construction (`ManagedStreamingResponse`).

For details, see [API Routes & Request Handling](#2.2).

Sources: [src/free_claude_code/api/app.py:51-63](), [src/free_claude_code/api/response_streams.py:59-177]()

#### 3. Request Optimization (Fast-Path Handlers)
To reduce latency and save API quota, the proxy includes a detection and optimization layer that intercepts trivial requests (quota probes, title generation, suggestion mode, filepath extraction, and network probes), alongside inline system turns handling, bypassing remote provider calls entirely.

For details, see [Request Optimization (Fast-Path Handlers)](#2.3).

Sources: [src/free_claude_code/api/app.py:51-63]()

#### 4. Application Layer & Model Routing
The `application/` package acts as the dependency leaf. The `ModelRouter` maps abstract model tiers to provider references, while the `ProviderExecutor` orchestrates execution, reasoning policies, and error handling. This includes the `model_fallback` subsystem providing decision logic, commit-barrier semantics, and midstream fallback behavior.

For details, see [Application Layer & Model Routing](#2.4), and [Model Fallback & Commit Barriers](#2.4.1).

Sources: [tests/contracts/test_import_boundaries.py:13-32]()

#### 5. Web Server Tools
The `api/web_tools/` subsystem provides server-side `web_search` and `web_fetch` execution via `WebToolService`, runtime web tools clients, egress policies, and parsers controlled by `ENABLE_WEB_SERVER_TOOLS`.

For details, see [Web Server Tools](#2.5).

Sources: [tests/contracts/test_import_boundaries.py:13-32]()

#### 6. Protocol Translation Core (`core/`)
The `core/` package handles Anthropic message models and conversion, SSE building, decoding (`AnthropicSSEDecoder`), aggregation, stream ledgers, OpenAI Responses core structures, Gemini native request/response formatting, chat completions accounting, token estimation, and history replay.

For details, see [Protocol Translation Core (core/)](#2.6).

Sources: [src/free_claude_code/providers/gemini/transport.py:66-73](), [tests/contracts/test_import_boundaries.py:13-32]()

---

### System Entity Mappings

The following diagrams bridge the natural language concepts of the architecture to their concrete code entities.

**Diagram: Request Ingress and Routing Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        direction TB
        [L1]["The Request Entrypoint"]
        [L2]["The FastAPI App Factory"]
        [L3]["The Model Decision Maker"]
        [L4]["The Provider Orchestrator"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        direction TB
        [E1]["api/routes.py"]
        [E2]["api/app.py: create_app"]
        [E3]["application/routing.py: ModelRouter"]
        [E4]["application/execution.py: ProviderExecutor"]
    end

    [L1] -.-> [E1]
    [L2] -.-> [E2]
    [L3] -.-> [E3]
    [L4] -.-> [E4]
```
Sources: [src/free_claude_code/api/app.py:51-63](), [src/free_claude_code/api/routes.py:1-35]()

**Diagram: Provider Transport and Stream Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        direction TB
        [P1]["OpenAI Chat Transport"]
        [P2]["OpenAI Responses Transport"]
        [P3]["Anthropic Messages Transport"]
        [P4]["Gemini Native Transport"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        direction TB
        [C1]["providers/openai_chat/transport.py: OpenAIAsyncCredentialProvider"]
        [C2]["providers/openai_responses/transport.py: OpenAIResponsesTransport"]
        [C3]["providers/anthropic_messages/transport.py: AnthropicMessagesTransport"]
        [C4]["providers/gemini/transport.py: GeminiTransport"]
    end

    [P1] -.-> [C1]
    [P2] -.-> [C2]
    [P3] -.-> [C3]
    [P4] -.-> [C4]
```
Sources: [src/free_claude_code/providers/openai_chat/transport.py:1-139](), [src/free_claude_code/providers/openai_responses/transport.py:113-144](), [src/free_claude_code/providers/anthropic_messages/transport.py:161-184](), [src/free_claude_code/providers/gemini/transport.py:75-88]()

---

### Package Boundary Model

The codebase enforces a strict least-privilege dependency policy validated statically by import contract tests (`tests/contracts/test_import_boundaries.py`) [tests/contracts/test_import_boundaries.py:1-32]().

| Package | Responsibility | Direct Dependencies |
| :--- | :--- | :--- |
| `config` | Settings, logging, and provider catalogs. | `core` |
| `core` | Wire models, SSE logic, token counting, and traces. | None |
| `application` | Model routing, execution, and error definitions. | `config`, `core` |
| `messaging` | Remote agent bots and conversation tree state. | `core` |
| `providers` | Concrete provider adapters, transports, and attempt loops. | `application`, `config`, `core` |
| `api` | FastAPI routes, handlers, and response streaming. | `application`, `config`, `core` |
| `harnesses` | Agent process launch wrappers and config writers. | `application`, `config`, `core` |
| `cli` | Command-line interface entrypoints (`fcc-*`). | `application`, `config`, `core`, `harnesses` |
| `runtime` | Process composition, bootstrap, and diagnostics. | `api`, `application`, `cli`, `config`, `core`, `harnesses`, `messaging`, `providers` |

Sources: [tests/contracts/test_import_boundaries.py:13-32]()

---

