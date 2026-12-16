<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 6 Tools & Custom Code · fetched 2026-11-19 -->

# Tools & Custom Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/agents/ToolAgent/ToolAgent.ts](packages/components/nodes/agents/ToolAgent/ToolAgent.ts)
- [packages/components/nodes/documentloaders/CustomDocumentLoader/CustomDocumentLoader.ts](packages/components/nodes/documentloaders/CustomDocumentLoader/CustomDocumentLoader.ts)
- [packages/components/nodes/sequentialagents/Agent/Agent.ts](packages/components/nodes/sequentialagents/Agent/Agent.ts)
- [packages/components/nodes/sequentialagents/Condition/Condition.ts](packages/components/nodes/sequentialagents/Condition/Condition.ts)
- [packages/components/nodes/sequentialagents/ConditionAgent/ConditionAgent.ts](packages/components/nodes/sequentialagents/ConditionAgent/ConditionAgent.ts)
- [packages/components/nodes/sequentialagents/CustomFunction/CustomFunction.ts](packages/components/nodes/sequentialagents/CustomFunction/CustomFunction.ts)
- [packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts](packages/components/nodes/sequentialagents/LLMNode/LLMNode.ts)
- [packages/components/nodes/sequentialagents/State/State.ts](packages/components/nodes/sequentialagents/State/State.ts)
- [packages/components/nodes/sequentialagents/ToolNode/ToolNode.ts](packages/components/nodes/sequentialagents/ToolNode/ToolNode.ts)
- [packages/components/nodes/sequentialagents/commonUtils.ts](packages/components/nodes/sequentialagents/commonUtils.ts)
- [packages/components/nodes/tools/CustomTool/CustomTool.ts](packages/components/nodes/tools/CustomTool/CustomTool.ts)
- [packages/components/nodes/tools/CustomTool/core.ts](packages/components/nodes/tools/CustomTool/core.ts)
- [packages/components/nodes/tools/OpenAPIToolkit/OpenAPIToolkit.ts](packages/components/nodes/tools/OpenAPIToolkit/OpenAPIToolkit.ts)
- [packages/components/nodes/tools/OpenAPIToolkit/core.ts](packages/components/nodes/tools/OpenAPIToolkit/core.ts)
- [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts](packages/components/nodes/utilities/CustomFunction/CustomFunction.ts)
- [packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts](packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts)

</details>



This page documents the tool system and custom code execution capabilities in Flowise. It covers how tools are defined, invoked by agents, and how custom JavaScript and Python code can be securely executed within the system. For deep technical details on specific tool and code subsystems, see the child pages linked below.

---

## Overview

Flowise provides a flexible and extensible tool system designed to extend agent capabilities beyond text generation. This system allows agents and workflows to perform external actions such as API calls, database queries, calling other chatflows or agentflows, document retrieval, and executing custom code snippets. 

Tools implement a unified interface built upon LangChain’s `StructuredTool` class, enabling consistent invocation and schema-driven input validation (`packages/components/nodes/tools/CustomTool/core.ts:32-35`()). The platform enables custom code execution mainly through sandboxed JavaScript environments (`NodeVM`) and also supports Python execution via external sandbox mechanisms.

Additionally, Flowise integrates the Model Context Protocol (MCP) standard, allowing seamless connection with external MCP servers hosted independently, supporting various transport protocols including `stdio`, `sse`, and `http`.

Sources:  
[packages/components/nodes/tools/CustomTool/core.ts:32-35]()  
[packages/components/nodes/tools/CustomTool/CustomTool.ts:1-5]()  

---

## Tool Architecture

All tools in Flowise extend LangChain's foundational `StructuredTool` class (`packages/components/nodes/tools/CustomTool/core.ts:35`()). This class formalizes tool behavior with properties such as `name`, `description`, and `schema`. Flowise tools are instantiated via specific `INode` classes which configure these properties and behavior.

A common design pattern is the `DynamicStructuredTool`, which extends `StructuredTool` with runtime capabilities such as dynamic variable injection (`$vars`, `$flow`) and credentials (`packages/components/nodes/tools/CustomTool/core.ts:32-57`()).

### Natural Language to Code Entity Space: Tool Invocation

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & UI Space"]
        UserInput["UserInput (\"Query or Tool Args\")"]
        ToolConfig["ToolConfig (\"Custom Tool Definition\")"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CustomToolNode["CustomTool_Tools.init() [packages/components/nodes/tools/CustomTool/CustomTool.ts:96-139]()"]
        DynamicTool["DynamicStructuredTool._call() [packages/components/nodes/tools/CustomTool/core.ts:108-134]()"]
        SandboxExec["executeJavaScriptCode() [packages/components/nodes/tools/CustomTool/core.ts:127]()"]
    end

    UserInput --> DynamicTool
    ToolConfig --> CustomToolNode
    CustomToolNode -->|instantiates| DynamicTool
    DynamicTool --> SandboxExec
```
Sources:  
[packages/components/nodes/tools/CustomTool/CustomTool.ts:96-139]()  
[packages/components/nodes/tools/CustomTool/core.ts:108-134]()  

For detailed coverage on tool schemas, `ChatflowTool`, `AgentAsTool`, `RetrieverTool`, `OpenAPIToolkit`, HTTP request tools, and Composio integration, see [Tool Architecture](#6.1).

---

## Custom Function Execution

The `CustomFunction` node enables execution of user-provided JavaScript code inside a secure sandbox (`packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:21-59`()). The system prepares a sandbox environment with injected variables (`$vars`, `$flow`) and utility functions (`packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:85-137`()).

Similarly, `IfElseFunction` splits workflow branches based on dynamic JavaScript evaluation (`packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts:25-77`()).

### Natural Language to Code Entity Space: Custom Code Execution

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language & UI Space"]
        JSFunction["javascriptFunction (UI Code Input)"]
        InputVars["functionInputVariables ($vars)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CustomFunc["CustomFunction_Utilities.init() [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:75-149]()"]
        SandboxBuilder["createCodeExecutionSandbox() [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:137]()"]
        JSRuntime["executeJavaScriptCode() [packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:140]()"]
    end

    JSFunction --> JSRuntime
    InputVars --> CustomFunc
    CustomFunc --> SandboxBuilder
    SandboxBuilder --> JSRuntime
```
Sources:  
[packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:75-149]()  
[packages/components/nodes/utilities/IfElseFunction/IfElseFunction.ts:80-145]()  

For deep technical details on `CustomFunction`, `CustomTool`, NodeVM JavaScript execution, variable injection, and Python code validation, see [Custom Function Execution](#6.2).

---

## Sandbox Security

Flowise enforces sandbox security by restricting code execution environments through dependency whitelisting, built-in module limitations, and MCP security validations. The code execution sandbox isolates user code from the host operating system while permitting safe execution of custom scripts.

For details on the NodeVM sandbox, `availableDependencies`, built-in module restrictions, and MCP security validation, see [Sandbox Security](#6.3).

Sources:  
[packages/components/nodes/utilities/CustomFunction/CustomFunction.ts:4-5]()  

---

## Child Pages

For deep technical details on specific tool and code subsystems, see the following child pages:

* **[Tool Architecture](#6.1)** — Covers the `DynamicStructuredTool` pattern, tool schema definitions, ChatflowTool, AgentAsTool, RetrieverTool, OpenAPIToolkit, HTTP request tools, and Composio integration.
* **[Custom Function Execution](#6.2)** — Details the `CustomFunction` and `CustomTool` nodes, sandbox JavaScript execution, variable injection rules, Python code validation, and the `IfElseFunction` utility node.
* **[Sandbox Security](#6.3)** — Explains the NodeVM sandboxing environment, the `availableDependencies` whitelist, restrictions on built-in dependencies, security isolation practices, and MCP integration via `CustomMCP` and `SupergatewayMCP` nodes.

---

