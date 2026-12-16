<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 3 Tools and Function Calling · fetched 2026-11-25 -->

# Tools and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deferred-tools.md](docs/deferred-tools.md)
- [docs/multi-agent-applications.md](docs/multi-agent-applications.md)
- [docs/tools-advanced.md](docs/tools-advanced.md)
- [docs/tools.md](docs/tools.md)
- [docs/toolsets.md](docs/toolsets.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/TOOLS-ADVANCED.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/TOOLS-ADVANCED.md)
- [pydantic_ai_slim/pydantic_ai/capabilities/_ordering.py](pydantic_ai_slim/pydantic_ai/capabilities/_ordering.py)
- [pydantic_ai_slim/pydantic_ai/capabilities/_tool_search.py](pydantic_ai_slim/pydantic_ai/capabilities/_tool_search.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_dynamic_toolset.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_dynamic_toolset.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_function_toolset.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_function_toolset.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_mcp_toolset.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_mcp_toolset.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_model.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_model.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_toolset.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_toolset.py)
- [pydantic_ai_slim/pydantic_ai/tools.py](pydantic_ai_slim/pydantic_ai/tools.py)
- [pydantic_ai_slim/pydantic_ai/toolsets/_tool_search.py](pydantic_ai_slim/pydantic_ai/toolsets/_tool_search.py)
- [pydantic_ai_slim/pydantic_ai/toolsets/abstract.py](pydantic_ai_slim/pydantic_ai/toolsets/abstract.py)
- [pydantic_ai_slim/pydantic_ai/toolsets/combined.py](pydantic_ai_slim/pydantic_ai/toolsets/combined.py)
- [pydantic_ai_slim/pydantic_ai/toolsets/function.py](pydantic_ai_slim/pydantic_ai/toolsets/function.py)
- [pydantic_ai_slim/pydantic_ai/toolsets/wrapper.py](pydantic_ai_slim/pydantic_ai/toolsets/wrapper.py)
- [tests/test_tool_search.py](tests/test_tool_search.py)
- [tests/test_tools.py](tests/test_tools.py)
- [tests/test_toolsets.py](tests/test_toolsets.py)

</details>



This page provides an overview of the tool system in Pydantic AI, which enables agents to execute Python functions, access external resources, and perform actions during agent runs [docs/tools.md:5-10]().

Tools allow models to retrieve additional information, perform calculations, call external APIs, or execute other deterministic logic that would be impractical to provide in system prompts [docs/tools.md:7-10](). When a model determines it needs to use a tool, it generates a tool call request which Pydantic AI validates, executes, and returns to the model with the result.

As a parent page, this section offers a high-level architectural overview of the tool system. For in-depth technical details, refer to the child pages:
- [Tool Registration and Types](#3.1) — Document `@agent.tool`, `@agent.tool_plain` decorators, `FunctionToolset`, and tool schema generation from function signatures [pydantic_ai_slim/pydantic_ai/tools.py:96-188]().
- [Tool Execution and Lifecycle](#3.2) — Explain tool execution flow, retry mechanisms, args validation, dynamic tool preparation, `prepare_tools`, and tool search / on-demand loading [pydantic_ai_slim/pydantic_ai/tools.py:80-200]().
- [Deferred Execution and Approval](#3.3) — Document `DeferredToolRequests`, `ApprovalRequired`, `CallDeferred`, and how external/unapproved tools work [pydantic_ai_slim/pydantic_ai/tools.py:30-40]().
- [Built-in Tools](#3.4) — Describe built-in and native tools (web search, web fetch, code execution, file search, image generation, memory, MCP server tool), SSRF protection, and provider support [docs/tools-advanced.md:9-11]().
- [Third-Party Tool Integrations](#3.5) — Document integrations with external tool ecosystems including LangChain tools, ACI.dev tools, and common search tools (DuckDuckGo, Tavily, Exa) [docs/toolsets.md:8-10]().

## Tool System Architecture

The tool system bridges natural language intentions from language models with concrete Python code entities via robust validation, toolsets, and lifecycle management.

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
        end

        subgraph "Tool Execution & Lifecycle"
            RunContextClass["RunContext[AgentDepsT]"]
            ToolFuncEitherType["ToolFuncEither"]
            PrepareToolsFuncType["ToolsPrepareFunc"]
            ModelRetryException["ModelRetry"]
            ToolFailedException["ToolFailed"]
            DeferredToolRequestsClass["DeferredToolRequests"]
            ApprovalRequiredException["ApprovalRequired"]
            CallDeferredException["CallDeferred"]
        end

        subgraph "Tool Output"
            ToolReturnPartNode["ToolReturnPart (content, outcome)"]
        end
    end

    ModelRequestNode --> ToolCallPartNode
    ToolCallPartNode --> ToolFuncEitherType : "Model requests tool call"

    ToolFuncEitherType --> RunContextClass : "Provides execution context"
    ToolFuncEitherType --"raises"--> ModelRetryException
    ToolFuncEitherType --"raises"--> ToolFailedException
    ToolFuncEitherType --> ToolReturnPartNode : "Returns result"
    ToolReturnPartNode --> ModelRequestNode : "Result sent back to LLM"

    AgentToolDecorator --> ToolDefinitionClass : "Registers tool"
    ToolClass --> ToolDefinitionClass : "Defines tool"
    FunctionToolsetClass --> ToolDefinitionClass : "Manages tool collection"
    ToolDefinitionClass --> ModelRequestNode : "Schema sent to LLM"

    PrepareToolsFuncType --> ToolDefinitionClass : "Dynamically modifies tool definitions"
    DeferredToolRequestsClass --"raises"--> ApprovalRequiredException
    DeferredToolRequestsClass --"raises"--> CallDeferredException
```

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:30-40](), [pydantic_ai_slim/pydantic_ai/toolsets/function.py:59-93](), [docs/tools.md:13-20]()

---

## 3.1. Tool Registration and Types

Pydantic AI offers flexible ways to register tools with an agent. The primary methods involve using decorators directly on functions or encapsulating tools within `FunctionToolset` instances [docs/tools.md:13-20](). The `@agent.tool` decorator is used for functions that require access to the `RunContext`, while `@agent.tool_plain` is for functions that do not [docs/tools.md:15-16](). Pydantic AI automatically generates a JSON schema for each tool based on its Python function signature and docstring, which is then provided to the LLM [pydantic_ai_slim/pydantic_ai/tools.py:96-113]().

For details, see [Tool Registration and Types](#3.1).

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:96-113](), [docs/tools.md:13-20](), [docs/toolsets.md:64-75]()

---

## 3.2. Tool Execution and Lifecycle

When an LLM requests a tool call, Pydantic AI orchestrates its execution. This process includes validating the arguments provided by the model against the tool's schema and any custom `ArgsValidatorFunc` [pydantic_ai_slim/pydantic_ai/tools.py:114-126](). Tools can also be dynamically prepared using `ToolPrepareFunc` for individual tools or `ToolsPrepareFunc` for a collection of tools, allowing for conditional availability or modification based on the `RunContext` [pydantic_ai_slim/pydantic_ai/tools.py:127-188](). If validation fails, a `ModelRetry` exception can be raised to prompt the model to correct its call [pydantic_ai_slim/pydantic_ai/tools.py:123]().

For details, see [Tool Execution and Lifecycle](#3.2).

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:80-188](), [docs/tools-advanced.md:1-5]()

---

## 3.3. Deferred Execution and Approval

For scenarios requiring human intervention or asynchronous processing, Pydantic AI supports deferred tool execution. Tools can be configured to raise `ApprovalRequired` or `CallDeferred` exceptions [docs/deferred-tools.md:7-17](), which halt the agent's execution and return `DeferredToolRequests` [docs/deferred-tools.md:21-27](). This allows the host application to review the tool calls, potentially approve or deny them, and then resume the agent run with the results [docs/deferred-tools.md:21-37]().

For details, see [Deferred Execution and Approval](#3.3).

Sources: [pydantic_ai_slim/pydantic_ai/tools.py:30-40](), [docs/deferred-tools.md:5-37]()

---

## 3.4. Built-in Tools

Pydantic AI provides a rich suite of native and built-in capabilities covering web search, code execution, file search, and MCP server tools, equipped with built-in security features such as SSRF protection [docs/tools-advanced.md:9-11](). These tools are often executed directly by the LLM provider's infrastructure, offering optimized performance and integration [docs/tools-advanced.md:71-78]().

For details, see [Built-in Tools](#3.4).

Sources: [docs/tools-advanced.md:9-78](), [docs/toolsets.md:8-10]()

---

## 3.5. Third-Party Tool Integrations

Pydantic AI is designed for extensibility, allowing seamless integration with various third-party tool ecosystems. This includes support for tools from frameworks like LangChain, ACI.dev, and common search tools such as DuckDuckGo, Tavily, and Exa [docs/toolsets.md:8-10]().

For details, see [Third-Party Tool Integrations](#3.5).

Sources: [docs/toolsets.md:8-10]()

---

