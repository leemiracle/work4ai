<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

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
- [src/agentscope/_version.py](src/agentscope/_version.py)
- [src/agentscope/agent/_agent.py](src/agentscope/agent/_agent.py)
- [src/agentscope/event/_event.py](src/agentscope/event/_event.py)
- [src/agentscope/message/_base.py](src/agentscope/message/_base.py)
- [src/agentscope/middleware/__init__.py](src/agentscope/middleware/__init__.py)
- [src/agentscope/middleware/_longterm_memory/__init__.py](src/agentscope/middleware/_longterm_memory/__init__.py)
- [src/agentscope/middleware/_longterm_memory/_reme/__init__.py](src/agentscope/middleware/_longterm_memory/_reme/__init__.py)
- [tests/agent_basic_test.py](tests/agent_basic_test.py)
- [tests/agent_interrupt_test.py](tests/agent_interrupt_test.py)
- [tests/compress_context_test.py](tests/compress_context_test.py)
- [tests/event_test.py](tests/event_test.py)
- [tests/event_to_message_test.py](tests/event_to_message_test.py)
- [tests/hitl_external_execution_test.py](tests/hitl_external_execution_test.py)
- [tests/hitl_user_confirmation_test.py](tests/hitl_user_confirmation_test.py)

</details>



This page provides technical definitions and implementation details for the core concepts, abbreviations, and domain-specific terms used throughout the AgentScope codebase.

## Purpose and Scope
The glossary acts as the canonical reference for architecture terms, class identifiers, and runtime concepts in AgentScope v2. Each entry links directly to its source code implementation and provides a summary of its role within the SDK or agent service backend.

Sources: [README.md:64-70]()

---

## Core Concepts

### Agent
The fundamental unit of execution in AgentScope. An `Agent` encapsulates a Large Language Model (LLM), a `Toolkit`, and a set of `Middleware` to perform reasoning and actions.
*   **Implementation**: Defined in the `Agent` class [src/agentscope/agent/_agent.py:125-200]().
*   **Data Flow**: The agent operates within a **ReAct Loop** (Reasoning-Acting), processing inputs via `reply` or asynchronous streams [src/agentscope/agent/_agent.py:228-260]().

### ReAct Loop
The Reasoning-Acting cycle where the agent iteratively generates reasoning (thoughts) and actions (tool calls) until a termination condition is met or maximum iterations are reached.
*   **Configuration**: Managed via `ReActConfig` [src/agentscope/agent/_agent.py:179-179]().
*   **Logic**: Implemented in reply loops that orchestrate reasoning and acting phases, handling structured outputs via `_GenerateStructuredOutput` [src/agentscope/agent/_agent.py:113-113](). The core logic involves `Reasoning` and `Acting` states [src/agentscope/agent/_agent.py:36-36]().

### Middleware
A system of composable hooks that wrap agent operations (onion pattern). Middlewares can intercept and modify data at various stages: model calls, tool execution, system prompt generation, and context compression.
*   **Hook Points**: Supported hooks include `on_reply`, `on_reasoning`, `on_acting`, `on_model_call`, `on_system_prompt`, `on_compress_context`, and `on_check_permission` [src/agentscope/agent/_agent.py:151-153]().
*   **Built-in Middlewares**: Examples include RAG and TTS middlewares, as well as model routers and memory integrations [README.md:128-134]().

### Toolkit
A registry and execution manager for tools, MCP clients, and skills. It handles the generation of JSON schemas for LLM consumption and the dispatching of tool calls.
*   **Implementation**: `Toolkit` class [tests/agent_basic_test.py:119-120]().
*   **Key Function**: Translates Python functions and tools into LLM-readable definitions, including support for MCP tools.

### Workspace
An isolated environment for agent execution, file storage, and tool provisioning. Workspaces provide resources (skills), tools (MCPs), and offloading persistence.
*   **Management**: Handled by workspace manager interfaces and providers [README.md:129-130](). The `LocalWorkspace` class defines local file storage [tests/compress_context_test.py:34-34]().
*   **Sandboxing**: Supports providers like Docker, Kubernetes, E2B, and Daytona via optional packages.

Sources: [src/agentscope/agent/_agent.py:36-260](), [tests/agent_basic_test.py:119-120](), [README.md:128-134](), [tests/compress_context_test.py:34-34]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Msg** | The unified message object (`Msg`). Variants include `UserMsg`, `AssistantMsg`, and `SystemMsg`. | [src/agentscope/message/_base.py:70-118]() |
| **ContentBlock** | A structured unit within a `Msg`, such as `TextBlock`, `ThinkingBlock`, `ToolCallBlock`, or `ToolResultBlock`. | [src/agentscope/message/_base.py:9-22]() |
| **HITL** | Human-In-The-Loop. Implemented via `RequireUserConfirmEvent` and `UserConfirmResultEvent`. | [src/agentscope/agent/_agent.py:63-66]() |
| **MCP** | Model Context Protocol. Integration via `MCPClient` for external tool interaction. | [src/agentscope/agent/_agent.py:99-106]() |
| **Offloader** | A component responsible for moving large data (like files/images) to persistent storage to save context window space. | [src/agentscope/agent/_agent.py:114-114]() |
| **RAG** | Retrieval-Augmented Generation. Orchestrated via knowledge bases and document parsers. | [README.md:131-131]() |
| **SSE** | Server-Sent Events. Used to stream `AgentEvent` objects from the backend to the UI. | [README.md:132-132]() |
| **ToolChunk** | A granular unit of tool execution output, used for streaming tool results. | [tests/agent_basic_test.py:14-15]() |
| **Pipeline** | A mechanism to run multiple agents with a fixed logic, providing a unified interface and event stream. | [docs/NEWS.md:16-16]() |
| **VAD** | Voice Activity Detection. Used in realtime voice models to detect speech. | [README_zh.md:75-84]() |
| **SOP** | Standard Operating Procedure. Refers to engine-driven workflows, often used in terminal UIs. | [docs/NEWS.md:7-7]() |
| **Channel** | A mechanism to connect agents to instant messaging platforms. | [docs/NEWS.md:20-20]() |
| **ASR** | Automatic Speech Recognition subsystem for speech-to-text processing. | [README_zh.md:75-84]() |
| **Classifier** | Typed probabilistic classifier subsystem for answering structured question types. | [docs/NEWS.md:11-11]() |

Sources: [src/agentscope/message/_base.py:9-118](), [src/agentscope/agent/_agent.py:63-114](), [tests/agent_basic_test.py:14-15](), [README.md:128-134](), [docs/NEWS.md:7-20]()

---

## Architecture Diagrams

### SDK Entity Mapping
This diagram maps conceptual agent components to the specific classes and data structures that implement them, bridging Natural Language Space to Code Entity Space.

Title: SDK Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["Agent"]
        N2["Tools"]
        N3["Memory/Context"]
        N4["ReActLoop"]
    end

    subgraph "CodeEntitySpace"
        AgentClass["Agent (src/agentscope/agent/_agent.py)"]
        ToolkitClass["Toolkit (tests/agent_basic_test.py)"]
        AgentStateClass["AgentState (src/agentscope/state/_state.py)"]
        ReActLoopImpl["Agent._reply_loop (src/agentscope/agent/_agent.py)"]

        N1 --> AgentClass
        N2 --> ToolkitClass
        N3 --> AgentStateClass
        N4 --> ReActLoopImpl

        AgentClass -- "uses" --> ToolkitClass
        AgentClass -- "manages" --> AgentStateClass
        AgentClass -- "implements" --> ReActLoopImpl
    end
```
Sources: [src/agentscope/agent/_agent.py:125-197](), [src/agentscope/state/_state.py](), [tests/agent_basic_test.py:119-120]()

### Model and State Entity Mapping
This diagram maps conceptual model invocations and state management to underlying classes in the codebase.

Title: Model and State Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N5["ChatModel"]
        N6["ContextConfiguration"]
        N7["PermissionManagement"]
    end

    subgraph "CodeEntitySpace"
        ChatModelBase["ChatModelBase (src/agentscope/model/_base.py)"]
        ContextConfig["ContextConfig (src/agentscope/agent/_config.py)"]
        PermissionEngine["PermissionEngine (src/agentscope/permission/_engine.py)"]

        N5 --> ChatModelBase
        N6 --> ContextConfig
        N7 --> PermissionEngine

        AgentClass["Agent (src/agentscope/agent/_agent.py)"]
        AgentClass -- "uses" --> ChatModelBase
        AgentClass -- "configures with" --> ContextConfig
        AgentClass -- "integrates" --> PermissionEngine
    end
```
Sources: [src/agentscope/agent/_config.py:31-33](), [src/agentscope/agent/_agent.py:202-204](), [src/agentscope/permission/__init__.py]()

---

## Domain Concepts

### Permission Engine
A system that evaluates `PermissionRule` objects against a `PermissionContext` to decide if an action is allowed.
*   **Implementation**: `PermissionEngine` initialized within the `Agent` [src/agentscope/agent/_agent.py:202-204](). It uses `PermissionDecision` to convey the outcome.
*   **Rules**: Defined via `PermissionRule` and `PermissionDecision` [src/agentscope/agent/_agent.py:107-112]().

### Message Formatters
Adapters that translate AgentScope's internal `Msg` objects into the specific payload formats required by different LLM providers.
*   **Provider Support**: Includes OpenAI, Anthropic, Gemini, DashScope, DeepSeek, and Ollama.

### Knowledge Base (RAG)
An abstraction over vector databases and document parsers used to provide agents with external information.
*   **Pipelines**: Document parsing, chunking, and vector embedding indexing [README.md:131-131]().

### Skills
Instructions, scripts, and resources that extend agent capabilities. Unlike tools, skills are not called directly; agents use viewers to read instructions.
*   **Registration**: Handled via `Toolkit` using skill loaders [README.md:129-129]().

### Classifier Subsystem
A typed probabilistic classifier subsystem supporting binary, choice, and scoring questions via specialized models such as `JevClassifierModel` [docs/NEWS.md:11-11]().

Sources: [src/agentscope/agent/_agent.py:107-204](), [README.md:129-131](), [docs/NEWS.md:11-11]()