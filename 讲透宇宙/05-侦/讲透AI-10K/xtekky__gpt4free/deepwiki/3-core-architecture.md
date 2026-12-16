<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [g4f/__init__.py](g4f/__init__.py)
- [g4f/client/__init__.py](g4f/client/__init__.py)
- [g4f/client/service.py](g4f/client/service.py)
- [g4f/client/stubs.py](g4f/client/stubs.py)
- [g4f/gui/server/internet.py](g4f/gui/server/internet.py)
- [g4f/providers/retry_provider.py](g4f/providers/retry_provider.py)
- [g4f/requests/raise_for_status.py](g4f/requests/raise_for_status.py)
- [requirements-slim.txt](requirements-slim.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document describes the architectural layers, component interactions, and data flow of the GPT4Free (g4f) system. It explains how the system transforms abstract user requests into specific provider API calls and processes multi-modal responses at a high level.

For details on specific subsystems, see [System Components](#3.1). For the execution flow, see [Request Processing Pipeline](#3.2). For response structures, see [Response Types & Streaming](#3.3).

---

## Architectural Layers

GPT4Free is organized into six primary architectural layers, ranging from user interfaces down to core provider abstractions and supporting services:

```mermaid
graph TB
    subgraph Layer1["Layer 1: User Interface"]
        CLI["g4f.cli:main"]
        Client["g4f.client.Client"]
        WebGUI["g4f.gui.run:run_gui"]
        JSClient["GPT4Free.js"]
    end
    
    subgraph Layer2["Layer 2: API Gateway"]
        FastAPIApp["g4f.api.run:run_api"]
        BackendApi["g4f.gui.server.backend_api:Backend_Api"]
        MCPServer["g4f.mcp.server:main"]
    end
    
    subgraph Layer3["Layer 3: Client Library"]
        ChatCompletion["g4f.ChatCompletion"]
        AsyncClient["g4f.client.AsyncClient"]
    end
    
    subgraph Layer4["Layer 4: Core Orchestration"]
        GetModelAndProvider["g4f.client.service:get_model_and_provider"]
        IterListProvider["g4f.providers.retry_provider:IterListProvider"]
        RotatedProvider["g4f.providers.retry_provider:RotatedProvider"]
    end
    
    subgraph Layer5["Layer 5: Provider Abstraction"]
        BaseProvider["g4f.providers.types:BaseProvider"]
        AbstractProvider["g4f.providers.base_provider:AbstractProvider"]
        ProviderImplementations["OpenaiChat, Gemini, Copilot, etc."]
    end
    
    subgraph Layer6["Layer 6: Supporting Services"]
        ModelRegistry["g4f.models:Model"]
        CookieManager["g4f.cookies:get_cookies"]
        ErrorHandler["g4f.errors:ResponseError"]
    end
    
    CLI --> FastAPIApp
    Client --> ChatCompletion
    WebGUI --> BackendApi
    
    FastAPIApp --> ChatCompletion
    BackendApi --> ChatCompletion
    
    ChatCompletion --> GetModelAndProvider
    GetModelAndProvider --> ModelRegistry
    GetModelAndProvider --> IterListProvider
    
    IterListProvider --> ProviderImplementations
    ProviderImplementations --> CookieManager
    ProviderImplementations --> ErrorHandler
```

*Figure 1: Architectural Layer Overview connecting user entrypoints to core orchestration, providers, and supporting services.*

**Sources:** [g4f/__init__.py:29-120](), [g4f/providers/retry_provider.py:58-172](), [setup.py:117-123]()

---

## System Components

The g4f architecture is composed of several major subsystems working in concert. These include the programmatic `Client` and `AsyncClient` interfaces, the `ChatCompletion` static orchestrator, the model registry, authentication managers, and the extensive provider layer. 

For a comprehensive breakdown of major subsystems including Client, ChatCompletion, Provider layer, Model Registry, and Authentication, see [System Components](#3.1).

**Sources:** [g4f/__init__.py:11-20](), [g4f/client/__init__.py:20-33]()

---

## Request Processing Pipeline

When a user submits a prompt, the request flows through preparation, model and provider resolution via `get_model_and_provider()`, and dynamic retry orchestration via `IterListProvider` or `RotatedProvider` before hitting the underlying AI service provider.

```mermaid
sequenceDiagram
    participant U as "User/Client"
    participant CC as "g4f.ChatCompletion"
    participant GS as "g4f.client.service:get_model_and_provider"
    participant RP as "g4f.providers.retry_provider:IterListProvider"
    participant P as "Provider Implementation"

    U->>CC: "create(model, messages)"
    CC->>CC: "_prepare_request()"
    CC->>GS: "get_model_and_provider(model, provider)"
    GS-->>CC: "Resolved Model & Provider"
    CC->>RP: "create_async_generator()"
    loop "for each provider in IterList"
        RP->>P: "get_async_provider_method()"
        alt "Success"
            P-->>RP: "yields chunks"
            RP-->>CC: "yields response"
        else "Failure"
            Note over RP: "Log error, try next provider"
        end
    end
    CC-->>U: "Final Content / Stream"
```

*Figure 2: Sequence diagram illustrating request resolution and failover handling across providers.*

For a detailed flow from user requests through provider selection to response streaming, see [Request Processing Pipeline](#3.2).

**Sources:** [g4f/__init__.py:29-120](), [g4f/client/service.py:35-164](), [g4f/providers/retry_provider.py:112-171]()

---

## Response Types & Streaming

GPT4Free handles a diverse set of response types, ranging from plain text strings and binary media to structured reasoning tokens and tool calls. Chunks are normalized and streamed asynchronously or synchronously using utility wrappers.

| Type | Code Symbol | Description |
|------|-------------|-------------|
| **Text** | `str` | Standard message content fragments. |
| **Media** | `ImageType` | Images or binary media attachments [g4f/__init__.py:13](). |
| **Reasoning** | `Reasoning` | Thinking or reasoning tokens [g4f/client/__init__.py:122](). |
| **Tool Calls** | `ToolCalls` | Structured tool execution requests [g4f/client/__init__.py:112](). |
| **Async Chunks** | `AsyncResult` | AsyncIterator for non-blocking streams [g4f/__init__.py:13](). |

For details on the response type hierarchy, streaming patterns, and chunk processing, see [Response Types & Streaming](#3.3).

**Sources:** [g4f/__init__.py:11-18](), [g4f/client/__init__.py:83-202](), [g4f/client/stubs.py:125-157]()

---

