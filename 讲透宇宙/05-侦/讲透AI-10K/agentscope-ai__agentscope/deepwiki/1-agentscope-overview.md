<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 1 AgentScope Overview · fetched 2026-11-19 -->

# AgentScope Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/styleguide.md](.gemini/styleguide.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/images/agentscope.png](assets/images/agentscope.png)
- [docs/NEWS.md](docs/NEWS.md)
- [docs/NEWS_zh.md](docs/NEWS_zh.md)
- [examples/agent_service/README.md](examples/agent_service/README.md)
- [src/agentscope/__init__.py](src/agentscope/__init__.py)
- [src/agentscope/_version.py](src/agentscope/_version.py)
- [src/agentscope/middleware/__init__.py](src/agentscope/middleware/__init__.py)
- [src/agentscope/middleware/_longterm_memory/__init__.py](src/agentscope/middleware/_longterm_memory/__init__.py)
- [src/agentscope/middleware/_longterm_memory/_reme/__init__.py](src/agentscope/middleware/_longterm_memory/_reme/__init__.py)

</details>



AgentScope v2 is a production-ready, high-performance multi-agent framework designed to leverage the reasoning and tool-calling capabilities of modern Large Language Models (LLMs) [README.md:64-70](). Unlike frameworks that rely on rigid prompt templates, AgentScope focuses on flexible abstractions that allow agents to operate autonomously while providing developers with robust control through a two-layer architecture [README.md:64-70]().

The current version of the framework is `2.0.12dev` [src/agentscope/_version.py:4-4](). For quick setup and guidelines on contributing, see the child pages below:
- [Getting Started & Installation](#1.1) — How to install AgentScope, configure API keys via credentials, set up the environment, and run the first agent [README.md:98-120]().
- [Contributing & Development Standards](#1.2) — Guidelines for contributing, coding standards, and repository workflows [.github/copilot-instructions.md:1-12]() (for details, see [Contributing & Development Standards](#1.2)).

Sources: [README.md:64-70](), [src/agentscope/_version.py:4-4](), [README.md:98-120](), [.github/copilot-instructions.md:1-12]()

## Two-Layer Architecture

AgentScope is structured into two primary layers: the **SDK Layer** for local development and agent logic, and the **Agent Service Layer** for production deployment and multi-agent orchestration [README.md:124-142]().

### SDK Layer (Core Logic)
The SDK provides the building blocks for creating individual agents. It revolves around the `Agent` class and the **ReAct** (Reasoning-Acting) loop, which handles structured outputs, real-time interruptions, and tool execution [README.md:128-128](). Recent additions include `PipelineProtocol` and `GoalPipeline`, which allow for fixed-logic multi-agent execution and goal-oriented iteration [README_zh.md:79-79]().

*   **Models:** Support for LLM, Embedding, and TTS providers including OpenAI, Anthropic, Gemini, DashScope, DeepSeek, Moonshot, Volcengine, xAI, and Ollama [README.md:130-130]().
*   **Middleware:** A hook-based system (e.g., `RAGMiddleware`, `TTSMiddleware`, `ModelRouterMiddleware`) that wraps agent actions to handle context compression, memory, and tracing [src/agentscope/middleware/__init__.py:4-14]().
*   **Tool System:** Managed via `Toolkit` and `ToolGroup`, supporting Python functions, MCP (Model Context Protocol), and specialized skills [README.md:129-129]().

### Agent Service Layer (Backend & Deployment)
The Service layer facilitates scaling agents into multi-user, multi-session applications. It utilizes a FastAPI-based backend to manage agent lifecycles, persistence, and communication [examples/agent_service/README.md:1-3]().

*   **Persistence:** Standardized `StorageBase` for SQL and Redis backends [examples/agent_service/README.md:7-7]().
*   **Workspaces:** Sandboxed environments for safe tool execution including Docker, K8s, Daytona, E2B, and OpenSandbox [docs/NEWS.md:21-22]().
*   **Channels:** Integration with IM platforms like Feishu (Lark), Discord, and DingTalk [docs/NEWS.md:15-17]().

#### AgentScope Architecture Overview
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInteraction["User Interaction"]
        WebUI["Web UI"]
        Console["Console launch_console"]
    end

    subgraph "CodeEntitySpaceSDK"
        AgentClass["Agent Class"]
        GoalPipeline["GoalPipeline"]
        ReActLoop["ReAct Loop"]
        MiddlewareBase["MiddlewareBase"]
        Toolkit["Toolkit"]
    end

    subgraph "CodeEntitySpaceService"
        FastAPIApp["FastAPI create_app"]
        MessageBus["MessageBus"]
        StorageRedis["StorageBase Redis"]
        WorkspaceDaytona["WorkspaceBase Daytona"]
    end

    UserInteraction <--> WebUI
    UserInteraction <--> Console
    WebUI <--> FastAPIApp
    Console <--> AgentClass
    FastAPIApp <--> AgentClass
    AgentClass --> ReActLoop
    GoalPipeline --> AgentClass
    ReActLoop --> MiddlewareBase
    ReActLoop --> Toolkit
    FastAPIApp --> MessageBus
    FastAPIApp --> StorageRedis
    Toolkit --> WorkspaceDaytona
```
Sources: [README.md:124-142](), [README_zh.md:79-79](), [README.md:130-130](), [src/agentscope/middleware/__init__.py:4-14](), [README.md:129-129](), [examples/agent_service/README.md:1-3](), [examples/agent_service/README.md:7-7](), [docs/NEWS.md:21-22](), [docs/NEWS.md:15-17]()

## Key Design Principles

AgentScope is built on several core principles to ensure maintainability and performance:

1.  **Reasoning over Constraints:** The framework prioritizes the model's innate reasoning and tool-use abilities over opinionated orchestrations [README.md:68-70]().
2.  **Lazy Loading:** To keep the core package lightweight, third-party dependencies are imported only when needed at the function level [.github/copilot-instructions.md:10-19](). This is enforced by the `[MUST] Lazy Loading` rule in the contribution guidelines [.github/copilot-instructions.md:10-19]().
3.  **Strict Encapsulation:** Internal framework components are prefixed with `_` to distinguish them from the public API, with exposure controlled through `__init__.py` [src/agentscope/__init__.py:5-10](). This is part of the `[MUST] Encapsulation Standards` [.github/copilot-instructions.md:27-30]().
4.  **Extensibility:** Features like Long-term Memory are implemented as swappable middlewares, such as `ReMeMiddleware`, `Mem0Middleware`, and `AgenticMemoryMiddleware` [src/agentscope/middleware/_longterm_memory/__init__.py:4-6]().

#### Bridging NL and Code Entities
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        direction TB
        Memory["Memory"]
        Tools["Tools"]
        Sandbox["Sandbox"]
        IMChannels["IM Channels"]
        FixedLogic["Fixed Logic"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        ReMeMemory["ReMeMiddleware AgenticMemoryMiddleware Mem0Middleware"]
        ToolkitTools["Toolkit MCPTool FunctionTool"]
        SandboxBackends["DaytonaBackend DockerBackend K8sBackend"]
        Channels["FeishuChannel DiscordChannel DingTalkChannel"]
        Pipelines["GoalPipeline PipelineProtocol"]
    end

    Memory -.-> ReMeMemory
    Tools -.-> ToolkitTools
    Sandbox -.-> SandboxBackends
    IMChannels -.-> Channels
    FixedLogic -.-> Pipelines
```
Sources: [README.md:68-70](), [.github/copilot-instructions.md:10-19](), [src/agentscope/__init__.py:5-10](), [.github/copilot-instructions.md:27-30](), [src/agentscope/middleware/_longterm_memory/__init__.py:4-6]()

## Wiki Navigation

This wiki is organized to take you from basic setup to deep architectural dives:

*   **[Getting Started & Installation](#1.1):** Environment setup (Python 3.11+), API key configuration, and running your first agent via package installation [README.md:98-120]().
*   **[Contributing & Development Standards](#1.2):** Guidelines for contributions, lazy-loading rules, docstring formats, and coding style [.github/copilot-instructions.md:1-97]().
*   **[Core SDK Architecture](#2):** Deep dive into the `Agent` class, message system, and middleware hooks. Covers `GoalPipeline` orchestration [README_zh.md:79-79]().
*   **[Model Layer](#3):** Details on LLM adapters (OpenAI, Anthropic, Gemini, etc.), embedding models, and TTS integration [README.md:130-130]().
*   **[Tool System](#4):** How to build skills, use built-in tools (Bash, Filesystem), and integrate with MCP servers [README.md:129-129]().
*   **[Workspace & Execution Environments](#5):** Managing local and sandboxed environments like Docker, K8s, and Daytona [docs/NEWS.md:21-22]().
*   **[RAG (Retrieval-Augmented Generation)](#6):** Implementing document pipelines, vector stores, and long-term memory [src/agentscope/middleware/_longterm_memory/__init__.py:4-6]().
*   **[Agent Service (Backend)](#7):** Building and deploying the FastAPI backend, session management, and multi-agent teams [examples/agent_service/README.md:1-3]().
*   **[Web UI Frontend](#8):** Exploring the React-based frontend components and SSE streaming [examples/agent_service/README.md:53-61]().
*   **[Realtime Voice & Terminal Interfaces](#9):** Overview of the speech-to-speech realtime stack and text-based terminal interfaces [README_zh.md:81-82]().
*   **[Testing Infrastructure](#10):** Overview of unit tests, integration tests, and model example scripts.
*   **[Glossary](#11):** Definitions of codebase-specific terms and code pointers.

Sources: [README.md:98-120](), [.github/copilot-instructions.md:1-97](), [README_zh.md:79-79](), [README.md:130-130](), [README.md:129-129](), [docs/NEWS.md:21-22](), [src/agentscope/middleware/_longterm_memory/__init__.py:4-6](), [examples/agent_service/README.md:1-3](), [examples/agent_service/README.md:53-61](), [README_zh.md:81-82]()

---

