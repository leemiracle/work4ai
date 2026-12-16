<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 3 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/controllers/pageController.ts](packages/extension/controllers/pageController.ts)
- [packages/extension/runtime.ts](packages/extension/runtime.ts)
- [packages/extension/tests/stagehand-clients.test.ts](packages/extension/tests/stagehand-clients.test.ts)
- [packages/extension/understudy/frame.ts](packages/extension/understudy/frame.ts)
- [packages/extension/understudy/page.ts](packages/extension/understudy/page.ts)
- [packages/extension/understudy/pdf.test.ts](packages/extension/understudy/pdf.test.ts)
- [packages/extension/understudy/screenshotUtils.test.ts](packages/extension/understudy/screenshotUtils.test.ts)
- [packages/extension/understudy/screenshotUtils.ts](packages/extension/understudy/screenshotUtils.ts)
- [packages/protocol/json-rpc/wire-casing.ts](packages/protocol/json-rpc/wire-casing.ts)
- [packages/protocol/tests/protocol/page-command-schemas.test.ts](packages/protocol/tests/protocol/page-command-schemas.test.ts)
- [packages/protocol/tests/protocol/schema-registry.test-d.ts](packages/protocol/tests/protocol/schema-registry.test-d.ts)
- [packages/sdk-go/internal/extensionassets/stagehand-extension.zip](packages/sdk-go/internal/extensionassets/stagehand-extension.zip)
- [packages/sdk-go/models.gen.go](packages/sdk-go/models.gen.go)
- [packages/sdk-go/page_test.go](packages/sdk-go/page_test.go)
- [packages/sdk-python/src/stagehand/_generated/input_types.py](packages/sdk-python/src/stagehand/_generated/input_types.py)
- [packages/sdk-ts/tests/objectWrapper.test.ts](packages/sdk-ts/tests/objectWrapper.test.ts)
- [rules/ast-grep/sdk-field-pipeline.test.ts](rules/ast-grep/sdk-field-pipeline.test.ts)
- [scripts/test-integration.ts](scripts/test-integration.ts)

</details>



This page documents the internal architecture of the Stagehand v4 SDK: the extension runtime, protocol layer, and key SDK classes. Stagehand v4 is designed as a protocol-first monorepo that facilitates multi-language SDK parity (TypeScript, Python, and Go) through a unified browser runtime and a JSON-RPC based communication protocol.

For user-facing API guidance, see [Introduction to Stagehand](#1). For detailed explanations of specific automation operations like `act()` and `extract()`, see [Browser Automation Operations](#4).

---

## System Overview

Stagehand v4’s core architecture centers around a shared browser extension that acts as the in-browser runtime [packages/extension/runtime.ts:139-196](). The SDKs communicate with this runtime over the Chrome DevTools Protocol (CDP) using a JSON-RPC 2.0 protocol defined by the protocol schema file `[packages/protocol/stagehand.v4.json]()`.

### System Architecture Overview
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TS["packages/sdk-ts"]
        PY["packages/sdk-python"]
        GO["packages/sdk-go"]
    end
    
    subgraph "ProtocolLayer"
        Schema["stagehand.v4.json"]
        RPC["rpcRouter.ts"]
    end
    
    subgraph "BrowserRuntimeExtension"
        SW["service-worker.ts"]
        CS["Content Script"]
        Runtime["runtime.ts"]
    end

    subgraph "BrowserInfrastructure"
        CDP["CdpConnection"]
        BB["Browserbase Cloud Infrastructure"]
        Local["Local Chromium Browser"]
    end

    TS -- "JSON-RPC calls" --> Schema
    PY -- "JSON-RPC calls" --> Schema
    GO -- "JSON-RPC calls" --> Schema
    
    TS -- "CDP binding" --> SW
    PY -- "CDP binding" --> SW
    GO -- "CDP binding" --> SW
    
    SW -- "Dispatch RPC requests" --> RPC
    RPC -- "Execute methods" --> Runtime
    Runtime --> CS
    
    SW -- "Control browser via CDP" --> CDP
    CDP --> BB
    CDP --> Local
```

Sources:  
[packages/protocol/stagehand.v4.json:1-22](),  
[packages/extension/runtime.ts:139-186](),  
[packages/extension/tests/stagehand-clients.test.ts:40-140]()  

---

## Core Components & Child Pages

The architecture is organized into several key subsystems, each detailed in its own child wiki page.

### 3.1 Stagehand Class and Initialization (v4)

The `Stagehand` class is the main entry point for automation. v4 uses a static factory `Stagehand.create()` to initialize, returning a fully constructed Stagehand instance with an attached `StagehandBrowser` handle representing the connected browser session [packages/sdk-ts/tests/objectWrapper.test.ts:116-130](). Lifecycle management is handled through the browser handle, including closing and experimental batch operations.

For full details, see [Stagehand Class and Initialization (v4)](#3.1).

Sources:  
[packages/sdk-ts/tests/objectWrapper.test.ts:116-130](),  
[packages/extension/runtime.ts:139-196]()  

---

### 3.2 Browser Connection Layer (CDP and Understudy)

This layer manages the low-level Chrome DevTools Protocol connection and introduces the `Understudy` abstraction [packages/extension/understudy/page.ts:1-187](). The extension’s service worker functions as an RPC router, dispatching incoming JSON-RPC messages over CDP to appropriate handlers for pages, frames, and contexts. It also manages event subscriptions and lifecycle tracking.

For deep explanation, see [Browser Connection Layer (CDP and Understudy)](#3.2).

Sources:  
[packages/extension/runtime.ts:139-196](),  
[packages/extension/understudy/page.ts:1-187](),  
[packages/extension/tests/stagehand-clients.test.ts:40-140]()  

---

### 3.3 Browser Factories and Session Management

Stagehand supports launching and connecting to browsers either locally or remotely via Browserbase cloud infrastructure. The browser factory functions `browserbase.launch()` / `connect()` and `localBrowser.launch()` / `connect()` handle session lifecycle, including keep-alive, reconnection strategies, and context management tailored for multi-region and persistent sessions.

See [Browser Factories and Session Management](#3.3) for architecture and usage.

Sources:  
[packages/sdk-go/models.gen.go:70-130]()  

---

### 3.4 Page, Frame, and Context Management

Within a connected browser session, Stagehand models the environment using `Page`, `Frame`, and `BrowserContext` abstractions [packages/extension/understudy/page.ts:181-187](), [packages/extension/understudy/frame.ts:32-44](). These classes handle multi-page workflows, out-of-process iframes (OOPIF), domain policy enforcement, clipboard APIs, and provide the management of the "active page." Frames are managed with full topology tracking, bridging CDP sessions to DOM frames for evaluation and interaction.

For detailed component explanations, see [Page, Frame, and Context Management](#3.4).

Sources:  
[packages/extension/understudy/page.ts:181-187](),  
[packages/extension/understudy/frame.ts:32-44](),  
[packages/extension/runtime.ts:139-196]()  

---

### 3.5 Protocol Layer and Extension Runtime

The protocol layer is formally specified in the JSON schema file `[packages/protocol/stagehand.v4.json]()`. It defines all supported RPC methods and message structures for Stagehand’s browser automation features. Using this schema, code generation pipelines produce client models and serializers in TypeScript, Python, and Go to ensure parity between SDKs. The extension runtime, implemented primarily in TypeScript, hosts the service worker, content scripts, and handlers that realize protocol method implementations inside the browser [packages/extension/runtime.ts:139-196]().

See [Protocol Layer and Extension Runtime](#3.5) for a comprehensive description.

Sources:  
[packages/protocol/stagehand.v4.json:1-150](),  
[packages/extension/runtime.ts:139-196]()  

---

### 3.6 LLM Provider System

Stagehand abstracts LLM providers through a unified provider system. The Model Gateway automatically selects appropriate models, while explicit model configuration allows users to specify providers or override defaults. The system supports API key management, multi-provider routing, and per-operation overrides via the `ModelConfig` and integration client `AISdkClient` [packages/sdk-go/models.gen.go:9-30]().

See [LLM Provider System](#3.6) for architecture and usage details.

Sources:  
[packages/sdk-go/models.gen.go:9-30](),  
[packages/extension/runtime.ts:120-135]()  

---

### 3.7 Schema System and Type Safety

Stagehand enforces strict type safety across the protocol boundary with Zod schemas in TypeScript, Pydantic models in Python, and Go struct tags [packages/sdk-go/models.gen.go:9-30](). These correspond directly to the protocol definitions to ensure all data structures are validated consistently at runtime, enable strong typing, and simplify SDK maintenance.

For an in-depth explanation, see [Schema System and Type Safety](#3.7).

Sources:  
[packages/protocol/stagehand.v4.json:1-80](),  
[packages/sdk-go/models.gen.go:9-30]()  

---

### 3.8 Error Handling and SDK Errors

A robust error hierarchy rooted in `StagehandError` is implemented to standardize error handling across the protocol boundary. SDKs propagate structured exceptions with meaningful error codes and messages, enabling consistent debugging and recovery patterns in all supported languages [packages/extension/tests/stagehand-clients.test.ts:27-27]().

See [Error Handling and SDK Errors](#3.8) for the error classification and handling model.

Sources:  
[packages/extension/tests/stagehand-clients.test.ts:27-27]()  

---

## Code Entity Mapping

This diagram maps user-level concepts such as natural language instructions and automation calls to their corresponding protocol methods, runtime implementations, and code modules in the repository.

### Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Instruction["\"Click the login button\" (User instruction)"]
        PageAccess["Active Page Access"]
    end

    subgraph "ProtocolMethods"
        Init["stagehand.init"]
        Act["stagehand.act"]
        Observe["stagehand.observe"]
        Extract["stagehand.extract"]
        ActivePage["context.active_page"]
    end

    subgraph "ExtensionRuntime"
        SW["service-worker.ts"]
        RPCRouter["rpcRouter.ts"]
        RuntimeImpl["runtime.ts"]
        PageImpl["Page"]
    end

    Instruction --> Act
    Act --> SW
    SW --> RPCRouter
    RPCRouter --> RuntimeImpl
    RuntimeImpl --> PageImpl
    Init --> SW
    PageAccess --> ActivePage
    ActivePage --> PageImpl
```

Sources:  
[packages/protocol/stagehand.v4.json:7-160](),  
[packages/extension/runtime.ts:139-196](),  
[packages/extension/understudy/page.ts:181-187]()  

---

## Child Pages

- [Stagehand Class and Initialization (v4)](#3.1) — Covers `Stagehand` object lifecycle and factory pattern.  
- [Browser Connection Layer (CDP and Understudy)](#3.2) — Details CDP management and the `Understudy` abstraction.  
- [Browser Factories and Session Management](#3.3) — Documents browser launch/connect sequences and session lifecycles.  
- [Page, Frame, and Context Management](#3.4) — Explores page/frame/context classes and multi-page workflows.  
- [Protocol Layer and Extension Runtime](#3.5) — Describes JSON-RPC protocol, extension runtime architecture, and code generation.  
- [LLM Provider System](#3.6) — Explains the LLM provider abstraction and model selection system.  
- [Schema System and Type Safety](#3.7) — Discusses schema systems that enforce protocol and SDK typing.  
- [Error Handling and SDK Errors](#3.8) — Covers error types and cross-language error propagation strategies.

---

