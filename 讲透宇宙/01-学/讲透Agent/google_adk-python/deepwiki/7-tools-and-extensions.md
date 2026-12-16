<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-python · page 7 Tools and Extensions · fetched 2026-11-13 -->

# Tools and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adk-agent-builder/references/tool-catalog.md](.agents/skills/adk-agent-builder/references/tool-catalog.md)

</details>



This page provides a high-level overview of the ADK tool framework and extension subsystems, enabling agents to interact with external APIs, databases, execution environments, and user interfaces. With support for advanced capabilities like the skill and environment toolsets, MCP SDK compatibility, and enhanced data connectors, the tool framework normalizes diverse capabilities into a unified execution pipeline [.agents/skills/adk-agent-builder/references/tool-catalog.md:1-224]().

For details on model-specific function calling, see [Function Call Handling](#6.6). For tool usage in agent contexts and callbacks, see [Callbacks and Hooks](#3.6).

---

## Tool Framework Overview

The ADK tool framework provides core abstractions like `BaseTool` and `BaseToolset` to normalize diverse tool sources—ranging from simple Python functions to Model Context Protocol (MCP) servers and cloud services—into a common execution interface [.agents/skills/adk-agent-builder/references/tool-catalog.md:176-224](). Every tool extends from `BaseTool` and can configure execution behaviors, metadata, and scheduling [.agents/skills/adk-agent-builder/references/tool-catalog.md:176-202]().

### Tool Entity Mapping

The following diagram maps high-level tool concepts in natural language space to their concrete implementation classes within the codebase.

**Tool Entity Mapping**
```mermaid
graph TB
    subgraph "Code Entity Space"
        BaseTool["class BaseTool(ABC)<br/>[.agents/skills/adk-agent-builder/references/tool-catalog.md]"]
        BaseToolset["class BaseToolset(ABC)<br/>[.agents/skills/adk-agent-builder/references/tool-catalog.md]"]
        FunctionTool["class FunctionTool(BaseTool)<br/>[.agents/skills/adk-agent-builder/references/tool-catalog.md]"]
        NodeTool["class NodeTool(BaseTool)<br/>[.agents/skills/adk-agent-builder/references/tool-catalog.md]"]
        McpToolset["class McpToolset(BaseToolset)<br/>[.agents/skills/adk-agent-builder/references/tool-catalog.md]"]
    end

    subgraph "Natural Language Space"
        Callable["Python Callable<br/>def my_tool(x: int)"]
        Workflow["Workflow-as-Tool<br/>Node / Graph Execution"]
        MCPServer["MCP Server Connection"]
        ToolCollection["Collection of Tools"]
    end
    
    Callable --> FunctionTool
    Workflow --> NodeTool
    MCPServer --> McpToolset
    ToolCollection --> BaseToolset
    
    BaseTool --> FunctionTool
    BaseTool --> NodeTool
    BaseToolset --> McpToolset
```

Sources: [.agents/skills/adk-agent-builder/references/tool-catalog.md:1-224]()

### Extension Toolset Mapping

The following diagram maps additional specialized extension toolsets from natural language descriptions to their corresponding code entities.

**Extension Toolset Mapping**
```mermaid
graph TB
    subgraph "Code Entity Space"
        OpenAPIToolset["class OpenAPIToolset<br/>[.agents/skills/adk-agent-builder/references/tool-catalog.md]"]
        BigQueryToolset["class BigQueryToolset<br/>[.agents/skills/adk-agent-builder/references/tool-catalog.md]"]
        BuiltInCodeExecutor["class BuiltInCodeExecutor<br/>[.agents/skills/adk-agent-builder/references/tool-catalog.md]"]
    end

    subgraph "Natural Language Space"
        OpenAPISpec["OpenAPI Spec Toolset"]
        BigQueryAPI["BigQuery API Toolset"]
        CodeExecution["Code Executor Agent Field"]
    end

    OpenAPISpec --> OpenAPIToolset
    BigQueryAPI --> BigQueryToolset
    CodeExecution --> BuiltInCodeExecutor
```

Sources: [.agents/skills/adk-agent-builder/references/tool-catalog.md:1-224]()

---

## Tool Execution Pipeline

Tools execute through a managed pipeline that handles argument validation, context injection, and asynchronous execution. The `BaseTool.run_async` method serves as the primary execution entry point [.agents/skills/adk-agent-builder/references/tool-catalog.md:199-201](). Output events and function calls are finalized via helper routines that manage display names and long-running tracking [.agents/skills/adk-agent-builder/references/tool-catalog.md:66-68]().

**Tool Execution Flow**
```mermaid
sequenceDiagram
    participant Agent as LlmAgent
    participant Tool as BaseTool
    participant Context as ToolContext

    Agent->>Tool: run_async(args=args, tool_context=tool_context)
    Tool->>Context: Access session/state via tool_context
    Tool-->>Agent: Return execution result
```

Sources: [.agents/skills/adk-agent-builder/references/tool-catalog.md:31-47](), [.agents/skills/adk-agent-builder/references/tool-catalog.md:199-201]()

---

## Subsystem Overviews and Child Pages

The tool and extension ecosystem spans several modular subsystems. Below is a high-level summary linking to each dedicated child page.

### Tool Framework {#7.1}
The core abstractions `BaseToolset`, `BaseTool`, tool filtering, and prefix application allow granular control over tool exposure. This subsystem also covers `AgentTool`, `NodeTool`, and long-running tool execution wrappers [.agents/skills/adk-agent-builder/references/tool-catalog.md:176-224]().
For details, see [Tool Framework](#7.1).

### Python Function Tools {#7.2}
`FunctionTool` wraps standard Python functions, automatically mapping docstrings and type annotations to JSON schemas. It integrates argument mapping, `ExampleTool`, `LongRunningFunctionTool`, user choice utilities, and response scheduling alongside LangChain and CrewAI wrappers [.agents/skills/adk-agent-builder/references/tool-catalog.md:6-30]().
For details, see [Python Function Tools](#7.2).

### MCP (Model Context Protocol) Tools {#7.3}
`McpToolset` and `MCPSessionManager` handle connection types (stdio, SSE, streamable HTTP), session pooling, idle eviction, and MCP resources with SDK compatibility. It also includes `to_mcp_server` for exposing ADK agents over MCP [.agents/skills/adk-agent-builder/references/tool-catalog.md:107-135]().
For details, see [MCP (Model Context Protocol) Tools](#7.3).

### Data and Database Tools {#7.4}
Provides query, metadata, search, and data-insights tools via `tools/bigquery`, alongside Dataplex search, `DataAgentToolset`, and Spanner, Bigtable, and PubSub toolsets [.agents/skills/adk-agent-builder/references/tool-catalog.md:148-165]().
For details, see [Data and Database Tools](#7.4).

### OpenAPI and REST Tools {#7.5}
Enables dynamic tool generation from API specs via `OpenAPIToolset`, `RestApiTool`, operation parsers, credential exchangers, `APIHubToolset`, `ApplicationIntegrationToolset`, and the API Registry [.agents/skills/adk-agent-builder/references/tool-catalog.md:136-147]().
For details, see [OpenAPI and REST Tools](#7.5).

### Built-In Tools {#7.6}
Covers Google Search, `url_context`, enterprise search, `google_maps_grounding`, memory/artifact loading utilities, GCS storage toolsets, and Computer Use [.agents/skills/adk-agent-builder/references/tool-catalog.md:51-63]().
For details, see [Built-in Tools](#7.6).

### Tool Authentication {#7.7}
Manages credentials, auth configuration, and token exchange via `AuthConfig`, `CredentialManager`, `AuthProviderRegistry`, OAuth2, API keys, GCP agent identity IAM connectors, and mTLS utilities.
For details, see [Tool Authentication](#7.7).

### Tool Confirmation (HITL) {#7.8}
Supports Human-in-the-Loop workflows using `require_confirmation`, `ToolConfirmation`, confirmation events, and the `request_input` flow processor.
For details, see [Tool Confirmation (HITL)](#7.8).

### Skills and Environment Toolsets {#7.9}
Includes `SkillToolset` and the skills subsystem (registry, models, prompt assembly), GCP skill integration, the feature registry gating experimental capabilities, `BashTool`, and environment toolsets with local and remote execution capabilities [.agents/skills/adk-agent-builder/references/tool-catalog.md:166-175]().
For details, see [Skills and Environment Toolsets](#7.9).

Sources: [.agents/skills/adk-agent-builder/references/tool-catalog.md:1-224]()

---

