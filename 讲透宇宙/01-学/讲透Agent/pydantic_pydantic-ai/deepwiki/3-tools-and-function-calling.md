<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 3 Tools and Function Calling · fetched 2026-11-13 -->

# Tools and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/multi-agent-applications.md](docs/multi-agent-applications.md)
- [docs/tools-advanced.md](docs/tools-advanced.md)
- [docs/tools.md](docs/tools.md)
- [pydantic_ai_slim/pydantic_ai/_function_schema.py](pydantic_ai_slim/pydantic_ai/_function_schema.py)
- [pydantic_ai_slim/pydantic_ai/_griffe.py](pydantic_ai_slim/pydantic_ai/_griffe.py)
- [pydantic_ai_slim/pydantic_ai/_json_schema.py](pydantic_ai_slim/pydantic_ai/_json_schema.py)
- [pydantic_ai_slim/pydantic_ai/_spec.py](pydantic_ai_slim/pydantic_ai/_spec.py)
- [pydantic_ai_slim/pydantic_ai/format_prompt.py](pydantic_ai_slim/pydantic_ai/format_prompt.py)
- [pydantic_ai_slim/pydantic_ai/models/_anthropic_schema_limits.py](pydantic_ai_slim/pydantic_ai/models/_anthropic_schema_limits.py)
- [pydantic_ai_slim/pydantic_ai/output.py](pydantic_ai_slim/pydantic_ai/output.py)
- [pydantic_ai_slim/pydantic_ai/tools.py](pydantic_ai_slim/pydantic_ai/tools.py)
- [tests/models/test_openai_strict_schema.py](tests/models/test_openai_strict_schema.py)
- [tests/test_format_as_xml.py](tests/test_format_as_xml.py)
- [tests/test_history_processor.py](tests/test_history_processor.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_tools.py](tests/test_tools.py)
- [tests/typed_agent.py](tests/typed_agent.py)

</details>



This page provides an overview of the tool system in Pydantic AI, which enables agents to execute Python functions, access external resources, and perform actions during agent runs [docs/tools.md:5-10]().

Tools allow models to retrieve additional information, perform calculations, call external APIs, or execute other deterministic logic that would be impractical to provide in system prompts [docs/tools.md:7-10](). When a model determines it needs to use a tool, it generates a tool call request which Pydantic AI validates, executes, and returns to the model with the result.

As a parent page, this section offers a high-level architectural overview of the tool system. For in-depth technical details, refer to the child pages:
- [Tool Registration and Types](#3.1) — Document `@agent.tool`, `@agent.tool_plain` decorators, `FunctionToolset`, and tool schema generation from function signatures [pydantic_ai_slim/pydantic_ai/tools.py:32-56]().
- [Tool Execution and Lifecycle](#3.2) — Explain tool execution flow, retry mechanisms, args validation, dynamic tool preparation, `prepare_tools`, and tool search / on-demand loading [pydantic_ai_slim/pydantic_ai/tools.py:84-154]().
- [Deferred Execution and Approval](#3.3) — Document `DeferredToolRequests`, `ApprovalRequired`, `CallDeferred`, and how external/unapproved tools work [pydantic_ai_slim/pydantic_ai/tools.py:30-38]().
- [Built-in Tools](#3.4) — Describe built-in and native tools (web search, web fetch, code execution, file search, image generation, memory, MCP server tool), SSRF protection, and provider support [docs/native-tools.md:10-22]().
- [Third-Party Tool Integrations](#3.5) — Document integrations with external tool ecosystems including LangChain tools, ACI.dev tools, and common search tools (DuckDuckGo, Tavily, Exa) [docs/third-party-tools.md:1-10]().

## Tool System Architecture

The tool system connects natural language intentions from language models with concrete Python code entities via robust validation and lifecycle management.

Title: "Tool System Architecture and Component Flow"
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        ModelRequestNode["ModelRequest (User Prompt, Instructions)"]
        ToolCallPartNode["ToolCallPart (tool_name, args)"]
    end

    subgraph "Code Entity Space (Pydantic AI)"
        subgraph "Tool Definition & Registration"
            AgentToolDecorator["@agent.tool / @agent.tool_plain"]
            ToolClass["Tool[AgentDepsT]"]
            FunctionToolsetClass["FunctionToolset"]
            ToolDefinitionClass["ToolDefinition"]
            FunctionSignatureClass["FunctionSignature"]
        end

        subgraph "Tool Execution & Lifecycle"
            RunContextClass["RunContext[AgentDepsT]"]
            ArgsValidatorFuncType["ArgsValidatorFunc"]
            ToolFuncEitherType["ToolFuncEither"]
            PrepareToolsFuncType["ToolsPrepareFunc"]
            ToolManagerClass["ToolManager"]
            ModelRetryException["ModelRetry"]
            ToolFailedException["ToolFailed"]
            DeferredToolRequestsClass["DeferredToolRequests"]
            ApprovalRequiredException["ApprovalRequired"]
            CallDeferredException["CallDeferred"]
        end

        subgraph "Tool Output"
            ToolReturnPartNode["ToolReturnPart (content, outcome)"]
            ToolOutputClass["ToolOutput"]
            NativeOutputClass["NativeOutput"]
            PromptedOutputClass["PromptedOutput"]
        end
    end

    ModelRequestNode --> ToolCallPartNode
    ToolCallPartNode --> ToolManagerClass : "Model requests tool call"

    ToolManagerClass --> RunContextClass : "Provides execution context"
    ToolManagerClass --> ArgsValidatorFuncType : "Validates arguments"
    ArgsValidatorFuncType --"raises"--> ModelRetryException
    ArgsValidatorFuncType --"raises"--> ToolFailedException
    ArgsValidatorFuncType --> ToolFuncEitherType : "If valid, executes tool"

    ToolFuncEitherType --> ToolReturnPartNode : "Returns result"
    ToolReturnPartNode --> ModelRequestNode : "Result sent back to LLM"

    AgentToolDecorator --> ToolDefinitionClass : "Registers tool"
    ToolClass --> ToolDefinitionClass : "Defines tool"
    FunctionToolsetClass --> ToolDefinitionClass : "Manages tool collection"
    ToolDefinitionClass --> FunctionSignatureClass : "Generates schema from signature"
    FunctionSignatureClass --> ModelRequestNode : "Schema sent to LLM"

    PrepareToolsFuncType --> ToolDefinitionClass : "Dynamically modifies tool definitions"
    ToolManagerClass --> PrepareToolsFuncType : "Applies preparation before model request"

    ToolManagerClass --> DeferredToolRequestsClass : "Handles deferred tools"
    DeferredToolRequestsClass --"raises"--> ApprovalRequiredException
    DeferredToolRequestsClass --"raises"--> CallDeferredException

    ToolOutputClass --> ToolDefinitionClass : "Output as a tool"
    NativeOutputClass --> ToolDefinitionClass : "Native output as a tool"
    PromptedOutputClass --> ToolDefinitionClass : "Prompted output as a tool"
```

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:40-47](), [pydantic_ai_slim/pydantic_ai/_function_schema.py:44-60](), [pydantic_ai_slim/pydantic_ai/toolsets/abstract.py:43-73](), [pydantic_ai_slim/pydantic_ai/tools.py:30-38](), [pydantic_ai_slim/pydantic_ai/output.py:104-184](), [pydantic_ai_slim/pydantic_ai/output.py:181-184](), [pydantic_ai_slim/pydantic_ai/output.py:187-190]()

---

## 3.1. Tool Registration and Types

Pydantic AI offers flexible ways to register tools with an agent. The primary methods involve using decorators directly on functions or encapsulating tools within `FunctionToolset` instances. The `@agent.tool` decorator is used for functions that require access to the `RunContext` [docs/tools.md:15-16](), while `@agent.tool_plain` is for functions that do not [docs/tools.md:16-17](). Pydantic AI automatically generates a JSON schema for each tool based on its Python function signature and docstring, which is then provided to the LLM [pydantic_ai_slim/pydantic_ai/_function_schema.py:44-60](). This schema allows the model to understand the tool's purpose, arguments, and return types.

For details, see [Tool Registration and Types](#3.1).

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:32-56](), [docs/tools.md:13-20](), [docs/toolsets.md:64-75](), [pydantic_ai_slim/pydantic_ai/_function_schema.py:44-60]()

---

## 3.2. Tool Execution and Lifecycle

When an LLM requests a tool call, Pydantic AI orchestrates its execution. This process includes validating the arguments provided by the model against the tool's schema and any custom `ArgsValidatorFunc` [pydantic_ai_slim/pydantic_ai/tools.py:112-124](). Tools can also be dynamically prepared using `ToolPrepareFunc` for individual tools or `ToolsPrepareFunc` for a collection of tools, allowing for conditional availability or modification based on the `RunContext` [pydantic_ai_slim/pydantic_ai/tools.py:125-184](). If validation fails, a `ModelRetry` exception can be raised to prompt the model to correct its call [pydantic_ai_slim/pydantic_ai/exceptions.py:47](). The tool's output is then returned to the model, influencing its subsequent responses [pydantic_ai_slim/pydantic_ai/messages.py:44-46]().

For details, see [Tool Execution and Lifecycle](#3.2).

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:84-154](), [docs/tools-advanced.md:1-5](), [pydantic_ai_slim/pydantic_ai/tools.py:112-124](), [pydantic_ai_slim/pydantic_ai/tools.py:125-184](), [pydantic_ai_slim/pydantic_ai/exceptions.py:47](), [pydantic_ai_slim/pydantic_ai/messages.py:44-46]()

---

## 3.3. Deferred Execution and Approval

For scenarios requiring human intervention or asynchronous processing, Pydantic AI supports deferred tool execution. Tools can be configured to raise `ApprovalRequired` or `CallDeferred` exceptions [pydantic_ai_slim/pydantic_ai/exceptions.py:45-46](), which halt the agent's execution and return `DeferredToolRequests` [pydantic_ai_slim/pydantic_ai/tools.py:34](). This allows the host application to review the tool calls, potentially approve or deny them, and then resume the agent run with the results [pydantic_ai_slim/pydantic_ai/tools.py:36-37](). This mechanism is crucial for managing external tools that might have side effects or require explicit user consent.

For details, see [Deferred Execution and Approval](#3.3).

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:30-38](), [tests/test_tools.py:41-55](), [pydantic_ai_slim/pydantic_ai/exceptions.py:45-46]()

---

## 3.4. Built-in Tools

Pydantic AI provides a rich suite of native and built-in capabilities covering web search, code execution, file search, and MCP server tools, equipped with built-in security features such as SSRF protection [docs/native-tools.md:10-22](). These tools are often executed directly by the LLM provider's infrastructure, offering optimized performance and integration. Examples include `WebSearchTool`, `CodeExecutionTool`, `ImageGenerationTool`, and `MCPServerTool` [pydantic_ai_slim/pydantic_ai/native_tools/__init__.py:1-10](). Pydantic AI also offers provider-adaptive capabilities like `WebSearch` and `ImageGeneration` that can automatically use native tools when available or fall back to local implementations [docs/native-tools.md:32-35]().

For details, see [Built-in Tools](#3.4).

Sources: [docs/tools-advanced.md:9-11](), [docs/mcp/overview.md:1-10](), [docs/native-tools.md:10-22](), [pydantic_ai_slim/pydantic_ai/native_tools/__init__.py:1-10](), [docs/native-tools.md:32-35]()

---

## 3.5. Third-Party Tool Integrations

Pydantic AI is designed for extensibility, allowing seamless integration with various third-party tool ecosystems. This includes support for tools from frameworks like LangChain and ACI.dev, as well as common search tools such as DuckDuckGo, Tavily, and Exa [docs/third-party-tools.md:1-10](). These integrations enable agents to leverage a vast array of existing functionalities and data sources, expanding their capabilities beyond what is natively provided.

For details, see [Third-Party Tool Integrations](#3.5).

Sources: [docs/third-party-tools.md:1-10]()

---

