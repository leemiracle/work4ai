<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Live-Delivery-Plugin · page 3 MCP Server and Agent Integration · fetched 2026-11-18 -->

# MCP Server and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/src/server.ts](live-delivery/src/server.ts)
- [live-delivery/src/tools.ts](live-delivery/src/tools.ts)

</details>



The Model Context Protocol (MCP) server integration provides the core communication and tool surface that enables long-horizon Codex agents to interact with the continuous delivery runtime. Powered by the `@modelcontextprotocol/sdk` [live-delivery/src/server.ts:1-2] and structured via Zod schemas [live-delivery/src/tools.ts:1-95], the MCP server handles runtime session binding, tool registration, and background state ticks [live-delivery/src/server.ts:14-124].

```mermaid
graph TD
    subgraph "Natural Language & Agent Space"
        AgentPrompt["Agent Prompt / $ld:go"] --> MCPClient["MCP Client / Codex Host"]
    end
    subgraph "Code Entity Space"
        MCPClient --> StdioTransport["StdioServerTransport (live-delivery/src/server.ts)"]
        StdioTransport --> McpServerInstance["McpServer 'live-delivery' (live-delivery/src/server.ts)"]
        McpServerInstance --> InitializeRuntime["initializeRuntime() (live-delivery/src/server.ts)"]
        InitializeRuntime --> ToolSchemas["TOOL_SCHEMAS (live-delivery/src/tools.ts)"]
    end
    
    style McpServerInstance fill:#fff,stroke:#333,stroke-width:2px
    style ToolSchemas fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [live-delivery/src/server.ts:1-150](), [live-delivery/src/tools.ts:1-95]()*

---

## Tool Execution Architecture

When an agent invokes a delivery tool, the MCP server maps the incoming payload through `callTool` [live-delivery/src/server.ts:102], validating inputs against strict Zod definitions [live-delivery/src/tools.ts:37-95] before dispatching execution to the core state machine.

```mermaid
graph TD
    subgraph "Agent Command Space"
        ToolInvocation["MCP Tool Request (ld_begin, ld_publish, ld_status, ld_done)"]
    end
    subgraph "Code Entity Space"
        ToolInvocation --> CallToolFunc["callTool(cfg, name, raw) (live-delivery/src/tools.ts)"]
        CallToolFunc --> ZodParse["TOOL_SCHEMAS[name].parse(raw) (live-delivery/src/tools.ts)"]
        ZodParse --> CoreDispatch{"Tool Name Match"}
        CoreDispatch -->|ld_begin| BeginCd["beginCd() (live-delivery/src/core.js)"]
        CoreDispatch -->|ld_publish| PublishVer["publishVersion() (live-delivery/src/core.js)"]
        CoreDispatch -->|ld_status| RepActivity["reportActivity() (live-delivery/src/controls.js)"]
        CoreDispatch -->|ld_done| MarkDone["markDone() (live-delivery/src/core.js)"]
    end

    style CallToolFunc fill:#fff,stroke:#333,stroke-width:2px
    style CoreDispatch fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [live-delivery/src/server.ts:86-113](), [live-delivery/src/tools.ts:37-177]()*

---

## 3.1 MCP Tools (`ld_begin`, `ld_publish`, `ld_status`, `ld_done`)

The tool surface exposes four primary methods for orchestrating delivery sessions. Each tool validates parameters using strict Zod schemas (`TOOL_SCHEMAS`) to guarantee proper types for tasks, milestones, file paths, and feedback IDs [live-delivery/src/tools.ts:37-95].

For details on Zod schemas, argument payloads, validation error handling (such as `no_files_resolved` fallback suggestions), and structured responses, see [MCP Tools (ld_begin, ld_publish, ld_status, ld_done)](#3.1).

*Sources: [live-delivery/src/tools.ts:37-177]()*

---

## 3.2 Prompts, Skills and Tool Descriptions

Codex agents are primed for continuous delivery operations via specialized skill definitions and prompt contracts. The `$ld:go` skill script (`SKILL.md`), paired with `tool-descriptions.json`, provides clear operational guidelines for agents entering a live delivery session. 

For details on SKILL.md layout, generated prompt modules (`prompts.generated.ts`), and automated prompt contract test suites, see [Prompts, Skills and Tool Descriptions](#3.2).

*Sources: [live-delivery/src/tools.ts:14]()*

---

## 3.3 Lifecycle Hooks

Lifecycle hooks (`hook.ts`) bridge the gap between Codex host events (such as `SessionStart`, `UserPromptSubmit`, and agent `Stop` signals) and the live-delivery server runtime. They ensure proper session binding, handle user feedback injection, and manage hook trust controls.

For details on hook execution, prior context handoff, and event listener bindings, see [Lifecycle Hooks](#3.3).

*Sources: [live-delivery/src/server.ts:23-32]() *

---

