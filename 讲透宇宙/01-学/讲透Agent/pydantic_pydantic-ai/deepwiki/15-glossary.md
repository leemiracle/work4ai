<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 15 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/add-new-model/SKILL.md](.agents/skills/add-new-model/SKILL.md)
- [README.md](README.md)
- [docs/capabilities/overview.md](docs/capabilities/overview.md)
- [docs/coding-agent-skills.md](docs/coding-agent-skills.md)
- [docs/comparisons/index.md](docs/comparisons/index.md)
- [docs/comparisons/vs-openhands.md](docs/comparisons/vs-openhands.md)
- [docs/comparisons/vs-strands.md](docs/comparisons/vs-strands.md)
- [docs/durable_execution/overview.md](docs/durable_execution/overview.md)
- [docs/harness/index.md](docs/harness/index.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/navigation.yml](docs/navigation.yml)
- [docs/output.md](docs/output.md)
- [docs/production.md](docs/production.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/AGENTS-CORE.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/AGENTS-CORE.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/TESTING-AND-DEBUGGING.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/TESTING-AND-DEBUGGING.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/TOOLS-ADVANCED.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/TOOLS-ADVANCED.md)
- [pydantic_ai_slim/pydantic_ai/_agent_graph.py](pydantic_ai_slim/pydantic_ai/_agent_graph.py)
- [pydantic_ai_slim/pydantic_ai/agent/__init__.py](pydantic_ai_slim/pydantic_ai/agent/__init__.py)
- [pydantic_ai_slim/pydantic_ai/agent/abstract.py](pydantic_ai_slim/pydantic_ai/agent/abstract.py)
- [pydantic_ai_slim/pydantic_ai/agent/wrapper.py](pydantic_ai_slim/pydantic_ai/agent/wrapper.py)
- [pydantic_ai_slim/pydantic_ai/capabilities/__init__.py](pydantic_ai_slim/pydantic_ai/capabilities/__init__.py)
- [pydantic_ai_slim/pydantic_ai/capabilities/abstract.py](pydantic_ai_slim/pydantic_ai/capabilities/abstract.py)
- [pydantic_ai_slim/pydantic_ai/capabilities/combined.py](pydantic_ai_slim/pydantic_ai/capabilities/combined.py)
- [pydantic_ai_slim/pydantic_ai/capabilities/hooks.py](pydantic_ai_slim/pydantic_ai/capabilities/hooks.py)
- [pydantic_ai_slim/pydantic_ai/capabilities/wrapper.py](pydantic_ai_slim/pydantic_ai/capabilities/wrapper.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_agent.py](pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_agent.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_agent.py](pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_agent.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py)
- [pydantic_ai_slim/pydantic_ai/messages.py](pydantic_ai_slim/pydantic_ai/messages.py)
- [pydantic_ai_slim/pydantic_ai/models/_known_model_names.py](pydantic_ai_slim/pydantic_ai/models/_known_model_names.py)
- [pydantic_ai_slim/pydantic_ai/result.py](pydantic_ai_slim/pydantic_ai/result.py)
- [pydantic_ai_slim/pydantic_ai/tool_manager.py](pydantic_ai_slim/pydantic_ai/tool_manager.py)
- [src/pydantic_ai_harness/README.md](src/pydantic_ai_harness/README.md)
- [src/pydantic_ai_harness/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md](src/pydantic_ai_harness/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md)
- [src/pydantic_ai_harness/pydantic_ai_harness/__init__.py](src/pydantic_ai_harness/pydantic_ai_harness/__init__.py)
- [src/pydantic_ai_harness/pyproject.toml](src/pydantic_ai_harness/pyproject.toml)
- [tests/harness/test_capability_combine.py](tests/harness/test_capability_combine.py)
- [tests/harness/test_docs_parity.py](tests/harness/test_docs_parity.py)
- [tests/models/test_model_names.py](tests/models/test_model_names.py)
- [tests/test_agent.py](tests/test_agent.py)
- [tests/test_capabilities.py](tests/test_capabilities.py)
- [tests/test_capability_hooks.py](tests/test_capability_hooks.py)
- [tests/test_capability_spec.py](tests/test_capability_spec.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/test_messages.py](tests/test_messages.py)
- [tests/test_streaming.py](tests/test_streaming.py)
- [tests/test_thinking_wire_contract.py](tests/test_thinking_wire_contract.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Pydantic AI framework. It serves as a technical reference for onboarding engineers to understand how natural language concepts map to specific code entities.

Sources: [docs/index.md:1-50]()

## Core Concepts

### Agent
The primary orchestration abstraction in the framework. An `Agent` coordinates interactions between a `Model`, a set of `Tools`, and the user's application logic. It maintains message history, manages the tool call lifecycle, and validates outputs.

- **Class**: `Agent` [pydantic_ai_slim/pydantic_ai/agent/__init__.py:194-210]()
- **Base interface**: `AbstractAgent` [pydantic_ai_slim/pydantic_ai/agent/abstract.py:160-174]()
- **Wrapper**: `WrapperAgent` [pydantic_ai_slim/pydantic_ai/agent/wrapper.py:1-50]()
- **Execution graph**: Controlled via an internal state machine graph [pydantic_ai_slim/pydantic_ai/_agent_graph.py:60-98]()

Sources: [pydantic_ai_slim/pydantic_ai/agent/__init__.py:194-210](), [pydantic_ai_slim/pydantic_ai/agent/abstract.py:160-174](), [pydantic_ai_slim/pydantic_ai/agent/wrapper.py:1-50](), [pydantic_ai_slim/pydantic_ai/_agent_graph.py:60-98]()

### Model
An abstraction encapsulating interaction with a language model or service provider. `Model` unifies interfaces across different LLM providers (OpenAI, Anthropic, Google, Bedrock, local runtimes), handling request construction and response parsing.

- **Base class**: `Model` [tests/test_agent.py:88-91]()
- **Known model names**: Enumerated via `KnownModelName` [tests/test_agent.py:88-91]()

Sources: [tests/test_agent.py:88-91]()

### Tool / Function Call
Tools are Python functions registered with the `Agent` that the model can invoke during a conversation to execute code or access external services.

- **Tool Definition**: `ToolDefinition` [pydantic_ai_slim/pydantic_ai/tools.py:1-50]()
- **Tool Manager**: `ToolManager` [pydantic_ai_slim/pydantic_ai/tool_manager.py:1-50]()
- **Deferred Execution**: Handled via `DeferredToolRequests` [tests/test_agent.py:103-105]()

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:1-50](), [pydantic_ai_slim/pydantic_ai/tool_manager.py:1-50](), [tests/test_agent.py:103-105]()

---

## Execution Logic & State

### Agent Graph
An internal finite state machine defining the run lifecycle of an agent, composed of nodes such as `UserPromptNode`, `ModelRequestNode`, and `CallToolsNode`.

Title: "Agent Graph State Machine Flow"
```mermaid
graph LR
    UPN["UserPromptNode"]
    MRN["ModelRequestNode"]
    CTN["CallToolsNode"]
    END["End"]

    UPN --> MRN
    MRN --> CTN
    CTN --> MRN
    MRN --> END
```
Sources: [pydantic_ai_slim/pydantic_ai/_agent_graph.py:171-177]()

### RunContext
An object passed to tools and system prompt functions, encapsulating dependencies (`deps`), current agent state, and run metadata.

- **Class**: `RunContext` [tests/test_agent.py:50-50]()

Sources: [tests/test_agent.py:50-50]()

---

## Message System

Pydantic AI uses a typed message hierarchy representing conversation contents.

| Term | Code Entity | Description |
| ---- | ----------- | ----------- |
| **Model Request** | `ModelRequest` [tests/test_agent.py:38-38]() | Message sent from agent to model containing input parts. |
| **Model Response** | `ModelResponse` [tests/test_agent.py:40-40]() | Message from model containing output parts. |
| **User Prompt Part** | `UserPromptPart` [tests/test_agent.py:62-62]() | Part representing user communication. |
| **Tool Call Part** | `ToolCallPart` [tests/test_agent.py:56-56]() | Model response part indicating a tool invocation request. |
| **Tool Return Part** | `ToolReturnPart` [tests/test_agent.py:58-58]() | Request part carrying back the tool execution result. |
| **Thinking Part** | `ThinkingPart` [tests/test_agent.py:54-54]() | Represents internal reasoning or chain-of-thought. |

Sources: [tests/test_agent.py:38-62]()

Title: "Natural Language to Code Entity Mapping for Messages"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserMsg[""What is the weather?""]
        ModelReasoning[""Let's check weather tool...""]
        ModelAction[""Tool call: get_weather(city=London)""]
        ToolResult[""20 degrees Celsius""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Req1["ModelRequest"] --> UPP["UserPromptPart"]
        UPP -.-> UserMsg

        Resp1["ModelResponse"] --> TP["ThinkingPart"]
        Resp1 --> TCP["ToolCallPart"]
        TP -.-> ModelReasoning
        TCP -.-> ModelAction

        Req2["ModelRequest"] --> TRP["ToolReturnPart"]
        TRP -.-> ToolResult
    end

    Req1 -- "Send to Model" --> Resp1
    Resp1 -- "Tool calls emit" --> Req2
```
Sources: [tests/test_agent.py:38-62]()

---

## Technical Jargon & Abbreviations

### MCP (Model Context Protocol)
An open standard for connecting LLMs to external tool servers and resources.
- **Entity**: `MCPServerTool` [tests/test_agent.py:94-94]()

Sources: [tests/test_agent.py:94-94]()

### Capabilities
Composable units bundling reusable agent behaviors (tools, hooks, instructions, settings).
- **Base class**: `AbstractCapability` [tests/test_capabilities.py:38-44]()

Sources: [tests/test_capabilities.py:38-44]()

### Structured Output
Output mode instructing the model to produce JSON validating against Pydantic types or schemas.
- **Entity**: `ToolOutput` [tests/test_agent.py:98-98]()

Sources: [tests/test_agent.py:98-98]()

### Finish Reason
Enumerated reasons why an LLM stopped generating text (`stop`, `length`, `content_filter`, `tool_call`, `error`).
- **Type alias**: `FinishReason` [pydantic_ai_slim/pydantic_ai/messages.py:169-175]()

Sources: [pydantic_ai_slim/pydantic_ai/messages.py:169-175]()

### Usage
Accounting for token consumption and API request costs.
- **RunUsage**: [tests/test_agent.py:101-101]()
- **RequestUsage**: [tests/test_agent.py:47-47]()

Sources: [tests/test_agent.py:47-47](), [tests/test_agent.py:101-101]()

---

## System Architecture Bridge

Title: "End-to-End System Space Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserInput[""User Input""]
        ModelReply[""LLM Response""]
        ToolAction[""Tool Call/Action""]
        ToolResult[""Tool Result""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Agent["Agent"]
        Model["Model"]
        ToolMgr["ToolManager"]
        MsgReq["ModelRequest"]
        MsgResp["ModelResponse"]
        Parts["Message Parts"]

        Agent --> MsgReq
        MsgReq --> Model
        Model --> MsgResp
        MsgResp --> Agent
        Agent --> ToolMgr
        ToolMgr --> ToolAction
        ToolAction --> ToolResult
        ToolResult --> MsgReq
    end

    UserInput -.-> UserPromptPart["UserPromptPart in ModelRequest"]
    ModelReply -.-> ModelResponse["ModelResponse with ToolCallPart or TextPart"]
    ToolAction -.-> ToolCallPart["ToolCallPart in ModelResponse"]
    ToolResult -.-> ToolReturnPart["ToolReturnPart in ModelRequest"]
```
Sources: [pydantic_ai_slim/pydantic_ai/agent/__init__.py:194-210](), [tests/test_agent.py:88-91](), [pydantic_ai_slim/pydantic_ai/tool_manager.py:1-50]()