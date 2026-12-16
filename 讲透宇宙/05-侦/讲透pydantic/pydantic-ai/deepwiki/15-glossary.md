<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 15 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/providers.md](docs/api/providers.md)
- [docs/capabilities/overview.md](docs/capabilities/overview.md)
- [docs/comparisons/index.md](docs/comparisons/index.md)
- [docs/harness/clai2.md](docs/harness/clai2.md)
- [docs/harness/index.md](docs/harness/index.md)
- [docs/models/compatible-apis.md](docs/models/compatible-apis.md)
- [docs/models/google.md](docs/models/google.md)
- [docs/models/overview.md](docs/models/overview.md)
- [docs/navigation.yml](docs/navigation.yml)
- [docs/output.md](docs/output.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/ARCHITECTURE.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/ARCHITECTURE.md)
- [pydantic_ai_slim/pydantic_ai/_agent_graph.py](pydantic_ai_slim/pydantic_ai/_agent_graph.py)
- [pydantic_ai_slim/pydantic_ai/_output.py](pydantic_ai_slim/pydantic_ai/_output.py)
- [pydantic_ai_slim/pydantic_ai/agent/__init__.py](pydantic_ai_slim/pydantic_ai/agent/__init__.py)
- [pydantic_ai_slim/pydantic_ai/agent/abstract.py](pydantic_ai_slim/pydantic_ai/agent/abstract.py)
- [pydantic_ai_slim/pydantic_ai/agent/wrapper.py](pydantic_ai_slim/pydantic_ai/agent/wrapper.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_agent.py](pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_agent.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_agent.py](pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_agent.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py)
- [pydantic_ai_slim/pydantic_ai/messages.py](pydantic_ai_slim/pydantic_ai/messages.py)
- [pydantic_ai_slim/pydantic_ai/models/__init__.py](pydantic_ai_slim/pydantic_ai/models/__init__.py)
- [pydantic_ai_slim/pydantic_ai/models/google.py](pydantic_ai_slim/pydantic_ai/models/google.py)
- [pydantic_ai_slim/pydantic_ai/output.py](pydantic_ai_slim/pydantic_ai/output.py)
- [pydantic_ai_slim/pydantic_ai/profiles/_special_tokens.py](pydantic_ai_slim/pydantic_ai/profiles/_special_tokens.py)
- [pydantic_ai_slim/pydantic_ai/providers/__init__.py](pydantic_ai_slim/pydantic_ai/providers/__init__.py)
- [pydantic_ai_slim/pydantic_ai/result.py](pydantic_ai_slim/pydantic_ai/result.py)
- [src/pydantic_ai_harness/README.md](src/pydantic_ai_harness/README.md)
- [src/pydantic_ai_harness/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md](src/pydantic_ai_harness/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md)
- [src/pydantic_ai_harness/pydantic_ai_harness/__init__.py](src/pydantic_ai_harness/pydantic_ai_harness/__init__.py)
- [src/pydantic_ai_harness/pyproject.toml](src/pydantic_ai_harness/pyproject.toml)
- [src/pydantic_clai2/AGENTS.md](src/pydantic_clai2/AGENTS.md)
- [src/pydantic_clai2/FILE_MAP.md](src/pydantic_clai2/FILE_MAP.md)
- [src/pydantic_clai2/PLUGINS.md](src/pydantic_clai2/PLUGINS.md)
- [src/pydantic_clai2/README.md](src/pydantic_clai2/README.md)
- [src/pydantic_clai2/docs/reference.md](src/pydantic_clai2/docs/reference.md)
- [src/pydantic_clai2/pydantic_clai2/cli/headless.py](src/pydantic_clai2/pydantic_clai2/cli/headless.py)
- [src/pydantic_clai2/pydantic_clai2/commands.py](src/pydantic_clai2/pydantic_clai2/commands.py)
- [src/pydantic_clai2/pydantic_clai2/config/__init__.py](src/pydantic_clai2/pydantic_clai2/config/__init__.py)
- [src/pydantic_clai2/pydantic_clai2/config/features.py](src/pydantic_clai2/pydantic_clai2/config/features.py)
- [src/pydantic_clai2/pydantic_clai2/config/project_settings.py](src/pydantic_clai2/pydantic_clai2/config/project_settings.py)
- [src/pydantic_clai2/pydantic_clai2/config/settings_store.py](src/pydantic_clai2/pydantic_clai2/config/settings_store.py)
- [src/pydantic_clai2/pydantic_clai2/customization.md](src/pydantic_clai2/pydantic_clai2/customization.md)
- [src/pydantic_clai2/pydantic_clai2/plugins/__init__.py](src/pydantic_clai2/pydantic_clai2/plugins/__init__.py)
- [src/pydantic_clai2/pydantic_clai2/plugins/loader.py](src/pydantic_clai2/pydantic_clai2/plugins/loader.py)
- [src/pydantic_clai2/pydantic_clai2/runtime/session_runtime.py](src/pydantic_clai2/pydantic_clai2/runtime/session_runtime.py)
- [src/pydantic_clai2/pydantic_clai2/runtime/sessions.py](src/pydantic_clai2/pydantic_clai2/runtime/sessions.py)
- [src/pydantic_clai2/pyproject.toml](src/pydantic_clai2/pyproject.toml)
- [tests/clai2/test_command_edges.py](tests/clai2/test_command_edges.py)
- [tests/clai2/test_model_base_url.py](tests/clai2/test_model_base_url.py)
- [tests/clai2/test_plugin_git.py](tests/clai2/test_plugin_git.py)
- [tests/clai2/test_plugin_requirements.py](tests/clai2/test_plugin_requirements.py)
- [tests/clai2/test_project_settings.py](tests/clai2/test_project_settings.py)
- [tests/clai2/test_set_menu.py](tests/clai2/test_set_menu.py)
- [tests/clai2/test_settings_compatibility.py](tests/clai2/test_settings_compatibility.py)
- [tests/harness/test_capability_combine.py](tests/harness/test_capability_combine.py)
- [tests/harness/test_docs_parity.py](tests/harness/test_docs_parity.py)
- [tests/models/test_google.py](tests/models/test_google.py)
- [tests/models/test_model.py](tests/models/test_model.py)
- [tests/providers/test_openai_compatible_http_clients.py](tests/providers/test_openai_compatible_http_clients.py)
- [tests/providers/test_provider_names.py](tests/providers/test_provider_names.py)
- [tests/test_agent.py](tests/test_agent.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/test_messages.py](tests/test_messages.py)
- [tests/test_special_tokens.py](tests/test_special_tokens.py)
- [tests/test_streaming.py](tests/test_streaming.py)
- [tests/typed_agent.py](tests/typed_agent.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Pydantic AI framework. It serves as a technical reference for onboarding engineers to understand how natural language concepts map to specific code entities.

Sources: [docs/index.md:1-50]()

## Core Concepts

### Agent
The primary orchestration abstraction in the framework. An `Agent` coordinates interactions between a `Model`, a set of `Tools`, and the user's application logic. It maintains message history, manages the tool call lifecycle, and validates outputs.

- **Class**: `Agent` [pydantic_ai_slim/pydantic_ai/agent/__init__.py:200-202]()
- **Base interface**: `AbstractAgent` [pydantic_ai_slim/pydantic_ai/agent/abstract.py:167-169]()
- **Wrapper**: `WrapperAgent` [pydantic_ai_slim/pydantic_ai/agent/wrapper.py:1-40]()
- **Execution graph**: Controlled via an internal state machine graph [pydantic_ai_slim/pydantic_ai/_agent_graph.py:60-98]()

Sources: [pydantic_ai_slim/pydantic_ai/agent/__init__.py:200-202](), [pydantic_ai_slim/pydantic_ai/agent/abstract.py:167-169](), [pydantic_ai_slim/pydantic_ai/agent/wrapper.py:1-40](), [pydantic_ai_slim/pydantic_ai/_agent_graph.py:60-98]()

### Model
An abstraction encapsulating interaction with a language model or service provider. `Model` unifies interfaces across different LLM providers (OpenAI, Anthropic, Google, Bedrock, local runtimes), handling request construction and response parsing.

- **Base class**: `Model` [pydantic_ai_slim/pydantic_ai/models/__init__.py:206-206]()
- **Known model names**: Enumerated via `KnownModelName` [pydantic_ai_slim/pydantic_ai/models/__init__.py:207-207]()

Sources: [pydantic_ai_slim/pydantic_ai/models/__init__.py:206-207]()

### Tool / Function Call
Tools are Python functions registered with the `Agent` that the model can invoke during a conversation to execute code or access external services.

- **Tool Definition**: `ToolDefinition` [pydantic_ai_slim/pydantic_ai/tools.py:1-50]()
- **Tool Manager**: `ToolManager` [pydantic_ai_slim/pydantic_ai/tool_manager.py:1-50]()
- **Deferred Execution**: Handled via `DeferredToolRequests` [tests/test_agent.py:103-106]()

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:1-50](), [pydantic_ai_slim/pydantic_ai/tool_manager.py:1-50](), [tests/test_agent.py:103-106]()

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
Sources: [pydantic_ai_slim/pydantic_ai/_agent_graph.py:177-190]()

### RunContext
An object passed to tools and system prompt functions, encapsulating dependencies (`deps`), current agent state, and run metadata.

- **Class**: `RunContext` [tests/test_agent.py:50-53]()

Sources: [tests/test_agent.py:50-53]()

---

## Message System

Pydantic AI uses a typed message hierarchy representing conversation contents.

| Term | Code Entity | Description |
| ---- | ----------- | ----------- |
| **Model Request** | `ModelRequest` [tests/test_agent.py:40-40]() | Message sent from agent to model containing input parts. |
| **Model Response** | `ModelResponse` [tests/test_agent.py:42-42]() | Message from model containing output parts. |
| **User Prompt Part** | `UserPromptPart` [tests/test_agent.py:65-65]() | Part representing user communication. |
| **Tool Call Part** | `ToolCallPart` [tests/test_agent.py:59-59]() | Model response part indicating a tool invocation request. |
| **Tool Return Part** | `ToolReturnPart` [tests/test_agent.py:61-61]() | Request part carrying back the tool execution result. |
| **Thinking Part** | `ThinkingPart` [tests/test_agent.py:57-57]() | Represents internal reasoning or chain-of-thought. |

Sources: [tests/test_agent.py:40-65]()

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
Sources: [tests/test_agent.py:40-65]()

---

## Technical Jargon & Abbreviations

### MCP (Model Context Protocol)
An open standard for connecting LLMs to external tool servers and resources.
- **Entity**: `MCPServerTool` [tests/test_agent.py:95-99]()

Sources: [tests/test_agent.py:95-99]()

### Capabilities
Composable units bundling reusable agent behaviors (tools, hooks, instructions, settings).
- **Base class**: `AbstractCapability` [tests/test_agent.py:78-80]()

Sources: [tests/test_agent.py:78-80]()

### Structured Output
Output mode instructing the model to produce JSON validating against Pydantic types or schemas.
- **Entity**: `ToolOutput` [tests/test_agent.py:101-101]()

Sources: [tests/test_agent.py:101-101]()

### Finish Reason
Enumerated reasons why an LLM stopped generating text (`stop`, `length`, `content_filter`, `tool_call`, `error`).
- **Type alias**: `FinishReason` [pydantic_ai_slim/pydantic_ai/messages.py:176-182]()

Sources: [pydantic_ai_slim/pydantic_ai/messages.py:176-182]()

### Usage
Accounting for token consumption and API request costs.
- **RunUsage**: [pydantic_ai_slim/pydantic_ai/result.py:1-50]()
- **RequestUsage**: [tests/test_agent.py:50-50]()

Sources: [pydantic_ai_slim/pydantic_ai/result.py:1-50](), [tests/test_agent.py:50-50]()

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
Sources: [pydantic_ai_slim/pydantic_ai/agent/__init__.py:200-214](), [pydantic_ai_slim/pydantic_ai/models/__init__.py:206-207](), [pydantic_ai_slim/pydantic_ai/tool_manager.py:1-50]()