<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 2 Core Agent System · fetched 2026-11-19 -->

# Core Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent.md](docs/agent.md)
- [docs/models/azure.md](docs/models/azure.md)
- [docs/output.md](docs/output.md)
- [pydantic_ai_slim/pydantic_ai/__init__.py](pydantic_ai_slim/pydantic_ai/__init__.py)
- [pydantic_ai_slim/pydantic_ai/_agent_graph.py](pydantic_ai_slim/pydantic_ai/_agent_graph.py)
- [pydantic_ai_slim/pydantic_ai/_model_errors.py](pydantic_ai_slim/pydantic_ai/_model_errors.py)
- [pydantic_ai_slim/pydantic_ai/_output.py](pydantic_ai_slim/pydantic_ai/_output.py)
- [pydantic_ai_slim/pydantic_ai/agent/__init__.py](pydantic_ai_slim/pydantic_ai/agent/__init__.py)
- [pydantic_ai_slim/pydantic_ai/agent/abstract.py](pydantic_ai_slim/pydantic_ai/agent/abstract.py)
- [pydantic_ai_slim/pydantic_ai/agent/wrapper.py](pydantic_ai_slim/pydantic_ai/agent/wrapper.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_agent.py](pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_agent.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_agent.py](pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_agent.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py)
- [pydantic_ai_slim/pydantic_ai/exceptions.py](pydantic_ai_slim/pydantic_ai/exceptions.py)
- [pydantic_ai_slim/pydantic_ai/messages.py](pydantic_ai_slim/pydantic_ai/messages.py)
- [pydantic_ai_slim/pydantic_ai/models/anthropic/_errors.py](pydantic_ai_slim/pydantic_ai/models/anthropic/_errors.py)
- [pydantic_ai_slim/pydantic_ai/models/anthropic/_thinking_binding.py](pydantic_ai_slim/pydantic_ai/models/anthropic/_thinking_binding.py)
- [pydantic_ai_slim/pydantic_ai/models/openai/_chat_model.py](pydantic_ai_slim/pydantic_ai/models/openai/_chat_model.py)
- [pydantic_ai_slim/pydantic_ai/models/openai/_errors.py](pydantic_ai_slim/pydantic_ai/models/openai/_errors.py)
- [pydantic_ai_slim/pydantic_ai/models/openai/_responses_model.py](pydantic_ai_slim/pydantic_ai/models/openai/_responses_model.py)
- [pydantic_ai_slim/pydantic_ai/output.py](pydantic_ai_slim/pydantic_ai/output.py)
- [pydantic_ai_slim/pydantic_ai/result.py](pydantic_ai_slim/pydantic_ai/result.py)
- [tests/models/anthropic/test_code_execution_files.py](tests/models/anthropic/test_code_execution_files.py)
- [tests/models/anthropic/test_thinking_block_binding.py](tests/models/anthropic/test_thinking_block_binding.py)
- [tests/models/test_error_categories.py](tests/models/test_error_categories.py)
- [tests/test_agent.py](tests/test_agent.py)
- [tests/test_exceptions.py](tests/test_exceptions.py)
- [tests/test_messages.py](tests/test_messages.py)
- [tests/test_streaming.py](tests/test_streaming.py)
- [tests/typed_agent.py](tests/typed_agent.py)

</details>



## Purpose and Scope

The Core Agent System is the central orchestration layer in Pydantic AI that manages the interaction between language models, tools, and user code. It provides a stateful execution framework built on a graph-based architecture that handles conversation flow, tool execution, output validation, and dependency injection [pydantic_ai_slim/pydantic_ai/agent/__init__.py:64-71]().

As a parent page, this section provides a high-level overview of the agent architecture and execution model. Detailed technical mechanics are delegated to the child pages listed below:

- [Agent Classes and Architecture](#2.1) — Detail the `Agent`, `AbstractAgent`, and `WrapperAgent` classes, their initialization, configuration, and the override system [pydantic_ai_slim/pydantic_ai/agent/abstract.py:161-174]().
- [Execution Flow and State Management](#2.2) — Explain the agent execution loop: `UserPromptNode` → `ModelRequestNode` → `CallToolsNode` → `End`, and the `AgentRun` state machine [pydantic_ai_slim/pydantic_ai/_agent_graph.py:171-184]().
- [Message System and Types](#2.3) — Document the `ModelMessage` hierarchy (`ModelRequest`/`ModelResponse`) and their parts (`UserPromptPart`, `ToolCallPart`, `TextPart`, etc.) [pydantic_ai_slim/pydantic_ai/messages.py:35-63]().
- [Message History and Context](#2.4) — Explain how message history is maintained, accessed via `all_messages()` / `new_messages()`, and processed with history processors [pydantic_ai_slim/pydantic_ai/_history_processor.py:1-1]().
- [Dependencies and RunContext](#2.5) — Document the dependency injection system, `RunContext`, and how tools/instructions access dependencies during execution [pydantic_ai_slim/pydantic_ai/tools.py:133-156]().
- [Output Modes and Validation](#2.6) — Explain output modes (`text`, `tool`, `native`, `prompted`, `auto`), structured output, and the validation pipeline [pydantic_ai_slim/pydantic_ai/_output.py:1-30]().
- [Streaming Responses](#2.7) — Detail the streaming architecture, `StreamedResponse`, `AgentStream`, and how partial outputs are validated and yielded [pydantic_ai_slim/pydantic_ai/result.py:58-149]().
- [Capabilities System](#2.8) — Explain the Capabilities abstraction for bundling reusable agent behaviors (tools, hooks, instructions, model settings) into composable units [pydantic_ai_slim/pydantic_ai/agent/__init__.py:87-95]().
- [Usage Tracking and Limits](#2.9) — Document `RequestUsage`/`RunUsage` accounting, `UsageLimits`, model settings, retries, timeouts, and concurrency limiting [pydantic_ai_slim/pydantic_ai/usage.py:1-50]().

Sources: [pydantic_ai_slim/pydantic_ai/agent/__init__.py:64-95](), [pydantic_ai_slim/pydantic_ai/_agent_graph.py:171-184](), [pydantic_ai_slim/pydantic_ai/messages.py:35-63](), [pydantic_ai_slim/pydantic_ai/tools.py:133-156](), [pydantic_ai_slim/pydantic_ai/_output.py:1-30](), [pydantic_ai_slim/pydantic_ai/result.py:58-149]()

---

## 2.1. Agent Classes and Architecture

The agent system is built around a core hierarchy of agent classes that manage configuration, prompts, tool registration, and execution wrappers [pydantic_ai_slim/pydantic_ai/agent/abstract.py:161-174](). The primary concrete implementation is `Agent`, which inherits from `AbstractAgent`. Wrapper patterns like `WrapperAgent` and specialized wrappers (`TemporalAgent`, `DBOSAgent`) enable transparent extension for durable execution and capabilities.

Title: Agent Class Hierarchy and Code Mapping
```mermaid
graph TD
    AbstractAgent["AbstractAgent\n(pydantic_ai/agent/abstract.py)"] --> Agent["Agent\n(pydantic_ai/agent/__init__.py)"]
    AbstractAgent --> WrapperAgent["WrapperAgent\n(pydantic_ai/agent/wrapper.py)"]
    WrapperAgent --> TemporalAgent["TemporalAgent\n(durable_exec/temporal/_agent.py)"]
    WrapperAgent --> DBOSAgent["DBOSAgent\n(durable_exec/dbos/_agent.py)"]
```

For full details on initialization, configuration parameters, and the override system, see [Agent Classes and Architecture](#2.1).

Sources: [pydantic_ai_slim/pydantic_ai/agent/abstract.py:161-174](), [pydantic_ai_slim/pydantic_ai/agent/wrapper.py:1-20](), [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py:1-127](), [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_agent.py:1-109]()

---

## 2.2. Execution Flow and State Management

Agent execution runs as a state machine orchestrated by graph nodes defined in `_agent_graph.py` [pydantic_ai_slim/pydantic_ai/_agent_graph.py:171-184](). The execution loop transitions between user prompt intake (`UserPromptNode`), model interactions (`ModelRequestNode`), and tool execution (`CallToolsNode`) until a terminal state (`End`) is reached.

Title: Core Agent Execution Loop and Node Classes
```mermaid
graph LR
    UserPromptNode["UserPromptNode\n(_agent_graph.py)"] --> ModelRequestNode["ModelRequestNode\n(_agent_graph.py)"]
    ModelRequestNode --> CallToolsNode["CallToolsNode\n(_agent_graph.py)"]
    CallToolsNode -->|"tool calls"| ModelRequestNode
    CallToolsNode -->|"final output"| End["End\n(pydantic_graph)"]
```

For details on the `AgentRun` state machine and node execution rules, see [Execution Flow and State Management](#2.2).

Sources: [pydantic_ai_slim/pydantic_ai/_agent_graph.py:171-184]()

---

## 2.3. Message System and Types

Communication between the agent and models relies on structured message types (`ModelRequest` and `ModelResponse`), composed of granular parts like `UserPromptPart`, `ToolCallPart`, `TextPart`, and `ThinkingPart` [pydantic_ai_slim/pydantic_ai/messages.py:35-63]().

Title: Message Hierarchy Overview
```mermaid
graph TB
    ModelMessage["ModelMessage"] --> ModelRequest["ModelRequest"]
    ModelMessage --> ModelResponse["ModelResponse"]
    ModelRequest --> UserPromptPart["UserPromptPart"]
    ModelRequest --> ToolReturnPart["ToolReturnPart"]
    ModelResponse --> TextPart["TextPart"]
    ModelResponse --> ToolCallPart["ToolCallPart"]
    ModelResponse --> ThinkingPart["ThinkingPart"]
    ModelResponse --> NativeToolCallPart["NativeToolCallPart"]
    ModelResponse --> NativeToolReturnPart["NativeToolReturnPart"]
```

For details on message definitions and serialization, see [Message System and Types](#2.3).

Sources: [pydantic_ai_slim/pydantic_ai/messages.py:35-63]()

---

## 2.4. Message History and Context

Message history preserves conversation state across multiple turns. It can be accessed programmatically via `all_messages()` and `new_messages()` on run results, and processed with history processors to manage token budgets or redact sensitive content [pydantic_ai_slim/pydantic_ai/_agent_graph.py:171-184]().

For details on managing history, caching, and custom processors, see [Message History and Context](#2.4).

Sources: [pydantic_ai_slim/pydantic_ai/_agent_graph.py:171-184]()

---

## 2.5. Dependencies and RunContext

The dependency injection framework passes runtime dependencies and execution context to tools, system prompt functions, and validators via the `RunContext` generic class [pydantic_ai_slim/pydantic_ai/tools.py:133-156]().

For details on dependency declaration and resolution, see [Dependencies and RunContext](#2.5).

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:133-156]()

---

## 2.6. Output Modes and Validation

Agents support diverse output specifications ranging from plain text (`str`) to structured Pydantic models and union types, governed by strategies like `'early'`, `'graceful'`, and `'exhaustive'` [pydantic_ai_slim/pydantic_ai/_agent_graph.py:187-199]().

For details on the validation pipeline and retry handling, see [Output Modes and Validation](#2.6).

Sources: [pydantic_ai_slim/pydantic_ai/_agent_graph.py:187-199]()

---

## 2.7. Streaming Responses

Streaming is managed through `AgentStream` and `StreamedRunResult`, enabling real-time consumption of text deltas, structured output progress, and underlying model response events [pydantic_ai_slim/pydantic_ai/result.py:58-149]().

For details on streaming architecture and partial validation, see [Streaming Responses](#2.7).

Sources: [pydantic_ai_slim/pydantic_ai/result.py:58-149]()

---

## 2.8. Capabilities System

The Capabilities abstraction allows developers to bundle reusable behaviors—such as hooks, tools, instructions, and model settings—into composable units that can be attached declaratively to an agent [pydantic_ai_slim/pydantic_ai/agent/__init__.py:87-95]().

For details on hooks, `AgentSpec`, and built-in capabilities, see [Capabilities System](#2.8).

Sources: [pydantic_ai_slim/pydantic_ai/agent/__init__.py:87-95]()

---

## 2.9. Usage Tracking and Limits

Usage accounting tracks token counts, request counts, and execution costs via `RequestUsage` and `RunUsage`, while `UsageLimits` enforces boundaries on runs to prevent runaway loops [pydantic_ai_slim/pydantic_ai/messages.py:82-82]().

For details on limits, timeouts, and retries, see [Usage Tracking and Limits](#2.9).

Sources: [pydantic_ai_slim/pydantic_ai/messages.py:82-82]()

---

