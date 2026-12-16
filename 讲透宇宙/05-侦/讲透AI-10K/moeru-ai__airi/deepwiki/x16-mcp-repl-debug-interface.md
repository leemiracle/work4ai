<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page MCP REPL Debug Interface · fetched 2026-11-19 -->

# MCP REPL Debug Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.test.ts](apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.test.ts)
- [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts](apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts)
- [apps/stage-tamagotchi/src/main/windows/chat/rpc/index.electron.ts](apps/stage-tamagotchi/src/main/windows/chat/rpc/index.electron.ts)
- [apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue](apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue)
- [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.test.ts](apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.test.ts)
- [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts](apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts)
- [apps/stage-tamagotchi/src/shared/mcp-config.ts](apps/stage-tamagotchi/src/shared/mcp-config.ts)
- [packages/stage-ui/src/stores/mcp-tool-bridge.ts](packages/stage-ui/src/stores/mcp-tool-bridge.ts)
- [packages/stage-ui/src/tools/mcp.test.ts](packages/stage-ui/src/tools/mcp.test.ts)
- [packages/stage-ui/src/tools/mcp.ts](packages/stage-ui/src/tools/mcp.ts)

</details>



This document details the Model Context Protocol (MCP) REPL debug interface and server management architecture implemented for AIRI and integrated into the desktop UI tool layer, configuration forms, and inter-process communication bridges.

---

## Purpose and Scope

The MCP REPL Debug Interface exposes stdio- and HTTP-based MCP endpoints to external debugging clients, AI assistants, IDEs, and custom CLI tools. The shared `stage-ui` package provides tool definitions and proxies (`createMcpTools`, `mcp`) for exposing MCP tools to the shared LLM tool store [packages/stage-ui/src/tools/mcp.ts:76-147](), while desktop runtimes manage local MCP servers via `createMcpManager` [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:191-216]() and validate user configuration via Zod schemas [apps/stage-tamagotchi/src/shared/mcp-config.ts:54-135]().

It supports:
- Interactive execution inside REPL runtimes, allowing runtime code experimentation.
- Snapshotting of internal state, turn counters, event queues, and memory.
- Injection of synthetic events for testing and debugging.
- Retrieval of prompt history, runtime logs, and telemetry traces.
- Querying introspection data including defined REPL globals and deployed MCP tools.

Sources: [packages/stage-ui/src/tools/mcp.ts:1-147](), [packages/stage-ui/src/stores/mcp-tool-bridge.ts:1-50](), [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:1-216](), [apps/stage-tamagotchi/src/shared/mcp-config.ts:54-135]()

---

## Architecture Overview and Tool Contracts

The REPL debug interface acts as a bridge between external MCP clients and internal bot logic. The UI tool layer uses `McpToolRuntime` and `createMcpTools` defined in `packages/stage-ui/src/tools/mcp.ts` to proxy tools into the xsAI tool system.

Title: MCP Tool Architecture and Code Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AI["AI_Assistant"]
        LLM["Shared_LLM_Runtime"]
    end

    subgraph "CodeEntitySpace"
        CREATE_TOOLS["createMcpTools()"]
        MCP_FUNC["mcp()"]
        RUNTIME["McpToolRuntime"]
        BRIDGE["McpToolBridge"]
    end

    AI --> LLM
    LLM --> CREATE_TOOLS
    CREATE_TOOLS --> MCP_FUNC
    MCP_FUNC --> RUNTIME
    RUNTIME --> BRIDGE
```
Sources: [packages/stage-ui/src/tools/mcp.ts:76-132](), [packages/stage-ui/src/tools/mcp.test.ts:1-26]()

The core interfaces and helper functions in `packages/stage-ui/src/tools/mcp.ts` include:
- `McpToolDescriptor`: Describes tool metadata including `serverName`, `name`, `toolName`, `description`, and `inputSchema` [packages/stage-ui/src/tools/mcp.ts:19-25]().
- `McpCallToolPayload`: Defines invocation payloads with `name` and `arguments` [packages/stage-ui/src/tools/mcp.ts:40-43]().
- `McpCallToolResult`: Encapsulates tool results (`content`, `structuredContent`, `toolResult`, `isError`) [packages/stage-ui/src/tools/mcp.ts:57-62]().
- `McpToolRuntime`: Interface requiring `listTools()` and `callTool()` [packages/stage-ui/src/tools/mcp.ts:76-79]().
- `createMcpTools()`: Factory returning `builtIn_mcpListTools` and `builtIn_mcpCallTool` tool definitions [packages/stage-ui/src/tools/mcp.ts:93-132]().

Sources: [packages/stage-ui/src/tools/mcp.ts:1-147](), [packages/stage-ui/src/tools/mcp.test.ts:1-26]()

---

## Desktop Runtime Integration and MCP Server Management

The AIRI desktop application (`stage-tamagotchi`) hosts local MCP debug servers as child processes managed via stdio or HTTP streaming transports under `apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts`. Configurations are validated against runtime-safe schemas defined in `apps/stage-tamagotchi/src/shared/mcp-config.ts`.

Title: MCP Server Management and Transport Flow
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        MODEL["LLM_Model_Turn"]
        DISCOVERY["builtIn_mcpListTools"]
    end

    subgraph "CodeEntitySpace"
        MGR["createMcpManager()"]
        TRANS["createTransport()"]
        CONFIG["parseElectronMcpConfig()"]
    end

    subgraph "External_Process"
        CLI["StdioClientTransport"]
        HTTP["StreamableHTTPClientTransport"]
    end

    MODEL --> DISCOVERY
    DISCOVERY --> CONFIG
    CONFIG --> MGR
    MGR --> TRANS
    TRANS --> CLI
    TRANS --> HTTP
```
Sources: [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:132-207](), [apps/stage-tamagotchi/src/shared/mcp-config.ts:54-135]()

Key functions in `apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts`:
- `createTransport`: Instantiates either a `StdioClientTransport` or `StreamableHTTPClientTransport` depending on server configuration [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:132-146]().
- `describeRuntime`: Builds runtime status records for processes and endpoints [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:161-182]().
- `createMcpManager`: Manages the collection of active MCP server sessions, configuration persistence, process startup/shutdown, and tool proxying, accumulating errors into an `AggregateError` during mixed-server discovery failures [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:191-216](), [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.test.ts:139-152]().

Sources: [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:1-216](), [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.test.ts:1-188]()

---

## Configuration Management and Settings UI

Users configure MCP servers via the settings module (`apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue`), which binds form rows to configuration models using `apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts`. Zod schemas validate both standard `stdio` transport parameters (command, arguments, environment variables, working directory) and `HTTP` endpoints (URLs, custom authorization headers).

The `McpServerForm.vue` component [apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue:1-118]() provides a user interface for defining MCP servers. It dynamically renders input fields based on the selected transport type (`stdio` or `http`) [apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue:37-70]().
- For `http` transport, it includes fields for `url` and `headerEntries` [apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue:38-45](), [apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue:73-82]().
- For `stdio` transport, it includes fields for `command`, `argsText`, `cwd`, and `envEntries` [apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue:46-69](), [apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue:83-92]().

The `mcp-config.ts` module [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts:1-266]() provides helper functions for managing the form state:
- `ServerForm`: Defines the editable state for an MCP server row [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts:26-37]().
- `createServerForm()`: Creates a blank `ServerForm` for new entries [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts:69-81]().
- `buildServerConfig()`: Converts an editable `ServerForm` into a persisted `ElectronMcpServerConfig` [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts:90-125]().
- `validateServerForm()`: Reports validation issues for a server row before saving or testing [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts:146-162]().
- `buildConfigFile()`: Builds the complete `ElectronMcpConfigFile` from a list of `ServerForm` instances, performing identifier uniqueness and form validation [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts:165-189]().
- `loadServerForms()`: Loads editable rows from a persisted `ElectronMcpConfigFile` [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts:213-234]().

Sources: [apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue:1-118](), [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts:26-125](), [apps/stage-tamagotchi/src/shared/mcp-config.ts:54-135]()

---

## Renderer Bridge and Inter-Process Communication

To allow overlay renderers to call MCP tools without direct singleton dependencies on main process modules, `packages/stage-ui/src/stores/mcp-tool-bridge.ts` establishes a decoupled bridge interface. Main window RPC initialization wiring is handled in `apps/stage-tamagotchi/src/main/windows/chat/rpc/index.electron.ts`.

Functions and types provided:
- `McpToolBridge`: Interface containing `listTools` and `callTool` methods [packages/stage-ui/src/stores/mcp-tool-bridge.ts:29-32]().
- `setMcpToolBridge`: Registers the active bridge implementation from the preload or main layer [packages/stage-ui/src/stores/mcp-tool-bridge.ts:36-38]().
- `getMcpToolBridge`: Retrieves the active bridge or throws if unavailable in the current runtime [packages/stage-ui/src/stores/mcp-tool-bridge.ts:44-50]().

Sources: [packages/stage-ui/src/stores/mcp-tool-bridge.ts:1-50](), [apps/stage-tamagotchi/src/main/windows/chat/rpc/index.electron.ts:17-36]()

---

# Summary

The MCP REPL Debug Interface bridges external diagnostic clients with internal AIRI runtimes. Through `packages/stage-ui/src/tools/mcp.ts`, `packages/stage-ui/src/stores/mcp-tool-bridge.ts`, and `apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts`, it supports dynamic tool discovery, process lifecycle management, settings configuration validation, and remote code execution for developer introspection.

---

