<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/entry.py](kirara_ai/entry.py)
- [kirara_ai/llm/llm_manager.py](kirara_ai/llm/llm_manager.py)
- [kirara_ai/llm/model_types.py](kirara_ai/llm/model_types.py)
- [kirara_ai/plugins/im_http_legacy_adapter/adapter.py](kirara_ai/plugins/im_http_legacy_adapter/adapter.py)
- [kirara_ai/plugins/im_http_legacy_adapter/tests/api_test.py](kirara_ai/plugins/im_http_legacy_adapter/tests/api_test.py)
- [kirara_ai/web/api/llm/routes.py](kirara_ai/web/api/llm/routes.py)
- [kirara_ai/web/api/system/routes.py](kirara_ai/web/api/system/routes.py)
- [kirara_ai/web/app.py](kirara_ai/web/app.py)
- [kirara_ai/web/utils.py](kirara_ai/web/utils.py)

</details>



This page provides an overview of the main functional components that make up the `kirara-ai` system (`[kirara_ai/entry.py:115-180]()`). Each component handles specific aspects of the chatbot framework, from message processing to LLM integration, media management, and workflow execution.

For detailed information about individual subsystems, follow the links provided in each subsection.

Sources: [`kirara_ai/entry.py:115-180`]()

## System Architecture Overview

The `kirara-ai` system follows a modular architecture where core services are orchestrated via an Inversion of Control container (`[kirara_ai/ioc/container.py]()`) and communicate across well-defined managers and registries.

**System Architecture Overview Diagram**
```mermaid
graph TB
    subgraph "External Interfaces"
        WebUI["WebUI Dashboard"]
        HttpAPI["HTTP API v1/v2"]
        TelegramPlatform["Telegram Bot API"]
    end
    
    subgraph "Web Management Layer [kirara_ai/web/app.py]"
        FastAPIApp["FastAPIApp"]
        QuartAPIApp["QuartApp"]
    end
    
    subgraph "IM Adapter Layer [kirara_ai/im/manager.py]"
        IMManager["IMManager"]
        IMRegistry["IMRegistry"]
        HttpLegacyAdapter["HttpLegacyAdapter"]
    end
    
    subgraph "Orchestration Layer [kirara_ai/workflow/core/]"
        WorkflowDispatcher["WorkflowDispatcher"]
        WorkflowExecutor["WorkflowExecutor"]
        WorkflowRegistry["WorkflowRegistry"]
        BlockRegistry["BlockRegistry"]
    end
    
    subgraph "AI/LLM Layer [kirara_ai/llm/llm_manager.py]"
        LLMManager["LLMManager"]
        LLMBackendRegistry["LLMBackendRegistry"]
    end
    
    subgraph "Core Services Layer"
        DependencyContainer["DependencyContainer"]
        MediaManager["MediaManager"]
        MemoryManager["MemoryManager"]
        TracingManager["TracingManager"]
    end
    
    WebUI --> FastAPIApp
    HttpAPI --> QuartAPIApp
    FastAPIApp --> DependencyContainer
    QuartAPIApp --> DependencyContainer
    IMManager --> WorkflowDispatcher
    WorkflowDispatcher --> WorkflowExecutor
    WorkflowExecutor --> BlockRegistry
    BlockRegistry --> LLMManager
    LLMManager --> LLMBackendRegistry
    DependencyContainer --> MediaManager
    DependencyContainer --> MemoryManager
    DependencyContainer --> TracingManager
```
Sources: [`kirara_ai/entry.py:66-290`](), [`kirara_ai/web/app.py:68-105`]()

---

## 2.1. Web Server and APIs

The web server component provides both the management WebUI and comprehensive REST APIs for system interaction. Implemented using a dual-application architecture, `FastAPI` handles static file hosting and Single Page Application (SPA) routing (`[kirara_ai/web/app.py:107-191]()`), while `Quart` manages asynchronous REST API blueprints and WebSocket connections (`[kirara_ai/web/app.py:69-105]()`).

For detailed information on REST endpoints, authentication middleware, and web UI integration, see [Web Server and APIs](#2.1).

### 2.1.1. Block Editor and Diagnostics API

The system provides dedicated REST endpoints and code diagnostics integration (`[kirara_ai/web/app.py:79]()`) to power the visual workflow block editor in the WebUI, integrating static analysis and mandatory function checks.

For details, see [Web Server and APIs](#2.1).

Sources: [`kirara_ai/web/app.py:69-191`]()

---

## 2.2. IM Adapters

The Instant Messaging adapter system (`[kirara_ai/im/manager.py]()`) normalizes inbound and outbound messages across different chat platforms into unified `IMMessage` and `ChatSender` models (`[kirara_ai/plugins/im_http_legacy_adapter/adapter.py:93-117]()`). The `IMManager` coordinates registration via `IMRegistry` (`[kirara_ai/entry.py:170-174]()`) and dispatches messages to the workflow engine.

For detailed platform implementations (Telegram, WeChat, QQ, HTTP legacy), see [IM Adapters](#2.2).

Sources: [`kirara_ai/entry.py:170-174`](), [`kirara_ai/plugins/im_http_legacy_adapter/adapter.py:93-117`]()

---

## 2.3. LLM Backends

The LLM integration system (`[kirara_ai/llm/llm_manager.py:17-45]()`) abstracts various language model providers through `LLMBackendAdapter` protocols, managed centrally by `LLMManager` and `LLMBackendRegistry` (`[kirara_ai/entry.py:171-177]()`). It supports multiple model types and capabilities such as chat, embedding, and function calling (`[kirara_ai/llm/model_types.py:5-64]()`).

For detailed backend configurations and bundled provider adapters, see [LLM Backends](#2.3).

### 2.3.1. Preset Provider Adapters

The framework bundles pre-configured adapters for major LLM providers including OpenAI, Gemini, Ollama, Claude, DeepSeek, and others, supporting embeddings and reranking (`[kirara_ai/llm/llm_manager.py:46-100]()`).

For details, see [LLM Backends](#2.3).

Sources: [`kirara_ai/entry.py:171-177`](), [`kirara_ai/llm/llm_manager.py:17-100`](), [`kirara_ai/llm/model_types.py:5-64`]()

---

## 2.4. Media Management

The media asset management system (`[kirara_ai/entry.py:156-160]()`) handles media carriers, MIME type detection, reference counting, metadata extraction, and automatic file cleanup across workflow executions and carrier services.

For detailed information, see [Media Management](#2.4).

Sources: [`kirara_ai/entry.py:156-160`]()

---

## 2.5. Workflow System

The workflow system provides a graph-based execution engine (`[kirara_ai/entry.py:149-168]()`) utilizing `WorkflowBuilder`, `WorkflowRegistry`, `BlockRegistry`, and `DispatchRuleRegistry` to route incoming IM messages through block pipelines.

For detailed documentation, see [Workflow System](#2.5).

### 2.5.1. Workflow Builder and Execution Engine
Covers the DSL, wire/node graph structures, YAML serialization, and executor runtime exceptions. For details, see [Workflow System](#2.5).

### 2.5.2. Built-in Blocks
Catalogs bundled blocks including LLM chat/tools, IM messages, memory queries, and system utilities. For details, see [Workflow System](#2.5).

### 2.5.3. Dispatch Rules
Covers rule registries and types (message, sender, system) routing incoming messages. For details, see [Workflow System](#2.5).

Sources: [`kirara_ai/entry.py:149-168`]()

---

## 2.6. Memory System

The conversational memory system (`[kirara_ai/entry.py:73-88]()`) manages conversation history across `MemberScope`, `GroupScope`, and `GlobalScope` (`[kirara_ai/entry.py:78-80]()`), using composers and decomposers (`[kirara_ai/entry.py:82-85]()`) with file and Redis persistence backends.

For detailed information, see [Memory System](#2.6).

Sources: [`kirara_ai/entry.py:73-88`]()

---

## 2.7. Tracing and Observability

The tracing subsystem (`[kirara_ai/entry.py:96-113]()`) captures LLM interactions, workflow execution steps, and system events via `TracingManager` and `LLMTracer` (`[kirara_ai/entry.py:101-107]()`), supporting WebSocket log streaming and REST APIs (`[kirara_ai/web/api/system/routes.py:37-63]()`).

For detailed information, see [Tracing and Observability](#2.7).

Sources: [`kirara_ai/entry.py:96-113`](), [`kirara_ai/web/api/system/routes.py:37-63`]()

---

