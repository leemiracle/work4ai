<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 14 Custom Tools & MCP · fetched 2026-11-19 -->

# Custom Tools & MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sim/app/api/mcp/servers/[id]/refresh/route.test.ts](apps/sim/app/api/mcp/servers/[id]/refresh/route.test.ts)
- [apps/sim/app/api/mcp/servers/[id]/refresh/route.ts](apps/sim/app/api/mcp/servers/[id]/refresh/route.ts)
- [apps/sim/app/api/mcp/servers/[id]/route.ts](apps/sim/app/api/mcp/servers/[id]/route.ts)
- [apps/sim/app/api/mcp/servers/route.ts](apps/sim/app/api/mcp/servers/route.ts)
- [apps/sim/app/api/mcp/servers/test-connection/route.ts](apps/sim/app/api/mcp/servers/test-connection/route.ts)
- [apps/sim/app/api/mcp/tools/stored/route.ts](apps/sim/app/api/mcp/tools/stored/route.ts)
- [apps/sim/app/api/mcp/workflow-servers/[id]/route.ts](apps/sim/app/api/mcp/workflow-servers/[id]/route.ts)
- [apps/sim/app/api/mcp/workflow-servers/[id]/tools/[toolId]/route.ts](apps/sim/app/api/mcp/workflow-servers/[id]/tools/[toolId]/route.ts)
- [apps/sim/app/api/mcp/workflow-servers/[id]/tools/route.ts](apps/sim/app/api/mcp/workflow-servers/[id]/tools/route.ts)
- [apps/sim/app/api/mcp/workflow-servers/route.ts](apps/sim/app/api/mcp/workflow-servers/route.ts)
- [apps/sim/app/workspace/[workspaceId]/settings/components/mcp/components/mcp-server-form-modal/mcp-server-form-modal.tsx](apps/sim/app/workspace/[workspaceId]/settings/components/mcp/components/mcp-server-form-modal/mcp-server-form-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/mcp-dynamic-args/mcp-dynamic-args.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/mcp-dynamic-args/mcp-dynamic-args.tsx)
- [apps/sim/hooks/queries/mcp.ts](apps/sim/hooks/queries/mcp.ts)
- [apps/sim/lib/api/contracts/mcp.ts](apps/sim/lib/api/contracts/mcp.ts)
- [apps/sim/lib/mcp/client.test.ts](apps/sim/lib/mcp/client.test.ts)
- [apps/sim/lib/mcp/client.ts](apps/sim/lib/mcp/client.ts)
- [apps/sim/lib/mcp/connection-manager.test.ts](apps/sim/lib/mcp/connection-manager.test.ts)
- [apps/sim/lib/mcp/connection-manager.ts](apps/sim/lib/mcp/connection-manager.ts)
- [apps/sim/lib/mcp/connection-pool.test.ts](apps/sim/lib/mcp/connection-pool.test.ts)
- [apps/sim/lib/mcp/connection-pool.ts](apps/sim/lib/mcp/connection-pool.ts)
- [apps/sim/lib/mcp/domain-check.test.ts](apps/sim/lib/mcp/domain-check.test.ts)
- [apps/sim/lib/mcp/domain-check.ts](apps/sim/lib/mcp/domain-check.ts)
- [apps/sim/lib/mcp/oauth/auth.test.ts](apps/sim/lib/mcp/oauth/auth.test.ts)
- [apps/sim/lib/mcp/oauth/auth.ts](apps/sim/lib/mcp/oauth/auth.ts)
- [apps/sim/lib/mcp/pubsub.ts](apps/sim/lib/mcp/pubsub.ts)
- [apps/sim/lib/mcp/service-pool.test.ts](apps/sim/lib/mcp/service-pool.test.ts)
- [apps/sim/lib/mcp/service.test.ts](apps/sim/lib/mcp/service.test.ts)
- [apps/sim/lib/mcp/service.ts](apps/sim/lib/mcp/service.ts)
- [apps/sim/lib/mcp/types.ts](apps/sim/lib/mcp/types.ts)
- [apps/sim/lib/mcp/utils.test.ts](apps/sim/lib/mcp/utils.test.ts)
- [apps/sim/lib/mcp/utils.ts](apps/sim/lib/mcp/utils.ts)

</details>



This page provides a high-level guide to extending Sim by creating user-defined custom tools and integrating external tools via the Model Context Protocol (MCP). It explains how Sim accommodates custom JavaScript tools executed in an isolated sandbox, alongside external MCP servers managed through dedicated client and service layers. The page also outlines the tool parameter schema system and runtime schema enrichment mechanisms.

For comprehensive technical details, refer to the child pages:
- [Custom Tool Creation](#14.1) — Covers API, sandbox execution, parameter schemas, and storage for custom tools.
- [MCP Tool Integration](#14.2) — Details MCP client/service, server lifecycle, OAuth flows, tool discovery, and schema caching.
- [Tool Parameter Schemas](#14.3) — Documents schema generation for UI rendering, LLM consumption, and tool execution.
- [Dynamic Schema Enrichment & Selectors](#14.4) — Explains dynamic schema enrichment and selector providers supporting dropdowns.

---

## System Overview

Sim supports a unified tool execution framework that seamlessly integrates three primary tool categories:

| Tool Type   | Description                          | Discovery Method                      | Execution Path                                                        |
|-------------|------------------------------------|-------------------------------------|----------------------------------------------------------------------|
| **Built-in**| Platform-provided integrations      | Internal registry                   | Via `executeTool` with SSRF protection [apps/sim/tools/index.ts:105-106]() |
| **Custom**  | User-defined JavaScript functions   | Stored in workspace database        | Executed securely in isolated VM environment [apps/sim/tools/index.ts:67]() |
| **MCP**     | External tools over MCP protocol    | Registered in `mcpServers` table   | Accessed via `McpClient` using JSON-RPC over HTTP [apps/sim/lib/mcp/client.ts:81-150]() |

Sim orchestrates MCP servers' lifecycle and tool discovery through `mcpService`, which manages connection pooling, caching, and handles authentication methods including OAuth [apps/sim/lib/mcp/service.ts:1-1367]().

**Diagram: Tool Types and Execution Flow**

```mermaid
graph TD
  UserInput["User Input / Agent Intent"]
  BuiltIn["Built-in Tools (Registry)"]
  CustomTool["Custom JS Tools (DB + VM)"]
  MCPServer["MCP Servers (External)"]

  UserInput --> BuiltIn
  UserInput --> CustomTool
  UserInput --> MCPServer

  BuiltIn --> ExecuteTool["executeTool(...)"]
  CustomTool --> IsolatedSandbox["Isolated VM Execution"]
  MCPServer --> McpService["McpService (apps/sim/lib/mcp/service.ts)"]
  McpService --> McpClient["McpClient (apps/sim/lib/mcp/client.ts)"]
  McpClient --> MCPServerAPI["MCP Server API (Streamable HTTP)"]
```

Sources:  
[apps/sim/tools/index.ts:67-106](), [apps/sim/lib/mcp/service.ts:1-1367](), [apps/sim/lib/mcp/client.ts:81-150](), [apps/sim/db/schema.ts:8]()

---

## Custom Tools Architecture

Custom tools enable users to define JavaScript functions as tools scoped within a workspace. These tools run inside a secure, sandboxed isolated VM environment that enforces execution safety, isolates side effects, and controls resource usage.

Key architectural points:
- Tools are stored as records in the workspace's database.
- Execution occurs in an isolated VM sandbox with strict egress filtering and execution time limits.
- The code execution mechanism includes strict isolation and exception containment.
- Input parameters and return values adhere to strict JSON schemas for validation.
- Execution is integrated via Sim's `executeFunctionTool` mechanism in relevant workflow blocks.

This architecture empowers users to extend Sim organically with programmable logic while maintaining platform security and stability.

**Diagram: Custom Tool Execution Mapping**

```mermaid
graph TD
  NaturalLanguage["User / Natural Language Input"]
  AgentWand["Agent Wand Component"]
  BuildJSFunction["buildFunctionExecuteBody()"]
  FunctionSchema["Function Code + JSON Schema"]
  FuncExecute["executeFunctionTool (Isolated VM)"]

  NaturalLanguage --> AgentWand
  AgentWand --> BuildJSFunction
  BuildJSFunction --> FunctionSchema
  FunctionSchema --> FuncExecute
```

Sources:  
[apps/sim/tools/index.ts:67](), [apps/sim/tools/function/execute.ts:41-60]()

---

## MCP Integration

Sim integrates external MCP servers exposing tools via the Model Context Protocol with a comprehensive lifecycle and client-service infrastructure.

Key components and features:
- `McpService` manages MCP server lifecycles including connection pooling, tool discovery, caching, and error handling [apps/sim/lib/mcp/service.ts:1-1367]().
- Authentication methods include static headers, unauthenticated approaches, and OAuth. OAuth integration leverages `mcpAuthGuarded` to wrap SDK auth with SSRF-guarded fetch [apps/sim/lib/mcp/oauth/auth.ts:8-28]().
- `McpClient` is a robust client wrapping streamable HTTP JSON-RPC communication, managing pagination, tool list updates, and tool invocations [apps/sim/lib/mcp/client.ts:81-150]().
- Real-time push events (`notifications/tools/list_changed`) are subscribed to for keeping tool lists fresh.
- OAuth token management is coordinated to avoid redundant refreshes across clients.
- MCP servers are registered and managed in the `mcpServers` database table, with UI forms enforcing validation and SSRF protections [apps/sim/app/workspace/[workspaceId]/settings/components/mcp/components/mcp-server-form-modal/mcp-server-form-modal.tsx:1-225]().
- Connection testing API validates server connection parameters, resolves environment variables, validates domain and SSRF policies, and detects authentication types [apps/sim/app/api/mcp/servers/test-connection/route.ts:1-205]().

**Diagram: MCP Client and Service Flow**

```mermaid
graph TD
  AgentGoal["Agent Request / Tool Invocation"]
  McpService["McpService (apps/sim/lib/mcp/service.ts)"]
  ConnectionPool["mcpConnectionPool (apps/sim/lib/mcp/connection-pool.ts)"]
  McpClient["McpClient (apps/sim/lib/mcp/client.ts)"]
  MCPServerAPI["MCP Server API (Streamable HTTP)"]

  AgentGoal --> McpService
  McpService -->|Acquire Connection| ConnectionPool
  ConnectionPool -->|Provide McpClient| McpClient
  McpClient -->|Invoke Tool via JSON-RPC| MCPServerAPI
```

Sources:  
[apps/sim/lib/mcp/service.ts:1-1367](), [apps/sim/lib/mcp/client.ts:81-150](), [apps/sim/lib/mcp/oauth/auth.ts:8-28](), [apps/sim/app/workspace/[workspaceId]/settings/components/mcp/components/mcp-server-form-modal/mcp-server-form-modal.tsx:1-225](), [apps/sim/app/api/mcp/servers/test-connection/route.ts:1-205]()

---

## Parameter Schemas & Enrichment

Tool parameter schemas are central for input validation, dynamic UI rendering, and agent prompt construction. Sim represents these schemas using JSON Schema definitions enriched to target multiple audiences:

- **User Interface Schemas:** Used to render interactive forms with appropriate input widgets and validation constraints.
- **LLM Consumption Schemas:** Used to describe input parameters in agent prompts and function call specifications.
- **Execution Validation Schemas:** Used at runtime to strictly validate tool input arguments.

Dynamic schema enrichment at runtime allows parameter schemas to be augmented with live data, such as enum selectors populated from current MCP server data or internal registries. This powers dropdown inputs and selector manifests in the UI, improving usability and correctness. Enrichment changes propagate with real-time updates to all interested editors.

**Diagram: Schema Flow Bridging Natural Language to Code Entities**

```mermaid
graph TD
  UserInput["User Input / Agent Intent"]
  SchemaGenerator["Tool Parameter Schema Generator"]
  UiSchema["UI Schema (JSON Schema + UI hints)"]
  LLMModel["LLM Prompt / Function Call Schema"]
  ExecutionLayer["Execution Validation Schema"]
  DynamicSelectors["Dynamic Selector Providers"]
  ToolRuntime["Tool Execution Environment"]

  UserInput --> SchemaGenerator
  SchemaGenerator --> UiSchema
  SchemaGenerator --> LLMModel
  SchemaGenerator --> ExecutionLayer
  DynamicSelectors --> UiSchema
  UiSchema --> ToolRuntime
  ExecutionLayer --> ToolRuntime
```

Sources:  
[apps/sim/hooks/queries/mcp.ts:187-191](), [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/mcp-dynamic-args/mcp-dynamic-args.tsx:102-130]()

---

## Navigation & Child Pages

For in-depth exploration of each aspect, the following child pages provide detailed documentation:  
- [Custom Tool Creation](#14.1) — Explore the custom tool API, sandbox execution model, parameter schema design, and persistent storage.  
- [MCP Tool Integration](#14.2) — Dive into the MCP client architecture, server lifecycle management, OAuth workflows, tool discovery, and schema caching mechanisms.  
- [Tool Parameter Schemas](#14.3) — Documentation on schema variations tailored for UI, agents, and execution environments.  
- [Dynamic Schema Enrichment & Selectors](#14.4) — Understand runtime schema enrichment and the selector infrastructure enabling dynamic dropdowns.

Sources:  
[apps/sim/lib/mcp/service.ts:1-1367](), [apps/sim/lib/mcp/client.ts:1-578](), [apps/sim/hooks/queries/mcp.ts:1-212](), [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/mcp-dynamic-args/mcp-dynamic-args.tsx:1-149](),  
[apps/sim/app/workspace/[workspaceId]/settings/components/mcp/components/mcp-server-form-modal/mcp-server-form-modal.tsx:1-225](), [apps/sim/app/api/mcp/servers/test-connection/route.ts:1-205]()

---

