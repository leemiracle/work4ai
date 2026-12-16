<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design-principles.md](docs/design-principles.md)
- [src/McpContext.ts](src/McpContext.ts)
- [src/McpResponse.ts](src/McpResponse.ts)
- [src/ToolHandler.ts](src/ToolHandler.ts)
- [src/index.ts](src/index.ts)
- [src/tools/ToolDefinition.ts](src/tools/ToolDefinition.ts)
- [tests/ToolHandler.test.ts](tests/ToolHandler.test.ts)
- [tests/e2e/chrome-devtools-commands.test.ts](tests/e2e/chrome-devtools-commands.test.ts)

</details>



This document provides a high-level architectural overview of `chrome-devtools-mcp`, explaining how all major subsystems fit together to enable AI coding agents and CLI users to control Chrome DevTools via the Model Context Protocol (MCP).

For details on the design philosophy guiding these subsystems, see the design principles in `docs/design-principles.md` [docs/design-principles.md:1-12]().

---

## High-Level System Architecture

`chrome-devtools-mcp` is designed around a layered architecture. Incoming requests via `stdio` or a background daemon are handled by the core server, validated through Zod schemas, serialized via a mutex, and routed to browser contexts managed by Puppeteer and Chrome DevTools Protocol (CDP).

### System Component Diagram

The following diagram maps high-level architectural concepts to specific code entities across the codebase:

```mermaid
graph TB
    subgraph Client["External Client Layer"]
        MCPClients[""MCP Clients (Claude, Cursor, VS Code)""]
        CLI[""CLI Binary (src/bin/chrome-devtools.ts)""]
    end
    
    subgraph ServerCore["Server Core Layer"]
        McpServerInstance[""McpServer (src/index.ts)""]
        ToolHandlerClass[""ToolHandler (src/ToolHandler.ts)""]
        ToolRegistry[""createTools (src/tools/tools.ts)""]
    end
    
    subgraph BrowserMgmt["Browser Management Layer"]
        BrowserMgr[""BrowserManager (src/BrowserManager.ts)""]
        McpCtx[""McpContext (src/McpContext.ts)""]
    end
    
    subgraph ExecutionPipeline["Execution & Formatting Layer"]
        McpResp[""McpResponse / SlimMcpResponse (src/McpResponse.ts)""]
        Processors[""Processors (src/processors/)""]
    end
    
    subgraph Chrome["Chrome / CDP Layer"]
        CDP[""Chrome DevTools Protocol""]
    end
    
    MCPClients -->|"stdio / transport"| McpServerInstance
    CLI -->|"daemon socket"| McpServerInstance
    McpServerInstance --> ToolHandlerClass
    ToolHandlerClass --> ToolRegistry
    ToolHandlerClass --> McpCtx
    McpCtx --> BrowserMgr
    McpCtx -.->|"CDP commands"| CDP
    ToolHandlerClass --> McpResp
    McpResp --> Processors
```

**Sources:** [src/index.ts:58-62](), [src/ToolHandler.ts:177-183](), [src/McpContext.ts:88-91](), [src/McpResponse.ts:88-91]()

---

## Architectural Subsystems

### 3.1 System Overview
An end-to-end tool call traverses multiple layers: the binary entrypoint initializes configuration [src/bin/chrome-devtools-mcp.ts](), `McpServer` [src/index.ts:58-62]() registers and exposes tools, `ToolHandler` [src/ToolHandler.ts:177-183]() serializes execution and validates parameters, and `McpContext` [src/McpContext.ts:88-91]() manages page states and delegates data collection. Responses are collected and formatted into agent-readable outputs [src/McpResponse.ts:88-91]().

For details, see [System Overview](#3.1).
**Sources:** [src/bin/chrome-devtools-mcp.ts:1](), [src/index.ts:58-62](), [src/ToolHandler.ts:177-183](), [src/McpContext.ts:88-91](), [src/McpResponse.ts:88-91]()

### 3.2 Application Entry Points
The package provides two primary binaries: the MCP server entry point (`src/bin/chrome-devtools-mcp.ts` and `src/bin/chrome-devtools-mcp-main.ts`) which enforces Node.js version guards and starts the stdio transport, and the CLI binary (`src/bin/chrome-devtools.ts`) for command-line control. Startup also initializes logging utilities in `src/utils/logger.ts` and checks for version updates.

For details, see [Application Entry Points](#3.2).
**Sources:** [src/bin/chrome-devtools-mcp.ts:1](), [src/bin/chrome-devtools.ts:1](), [src/utils/logger.ts:1]()

### 3.3 MCP Server Implementation
The core `McpServer` class in `src/index.ts` handles tool registration via `createTools`, client workspace roots negotiation, telemetry wiring via `ClearcutLogger`, and connection management through the `createMcpServer` factory [src/index.ts:58-87]().

For details, see [MCP Server Implementation](#3.3).
**Sources:** [src/index.ts:58-87](), [src/index.ts:201-208]()

### 3.4 Tool Execution Pipeline
`ToolHandler` in `src/ToolHandler.ts` manages argument validation via Zod schemas, mutex serialization across tool calls, global timeouts (`TOOL_CALL_TIMEOUT_MS`), file path verification (`verifyFilesSchema`), page-scoped routing, and error reporting [src/ToolHandler.ts:40-41](), [src/ToolHandler.ts:177-204](). Tools are defined using `defineTool` or `definePageTool` in `src/tools/ToolDefinition.ts` [src/tools/ToolDefinition.ts:79-114]().

For details, see [Tool Execution Pipeline](#3.4).
**Sources:** [src/ToolHandler.ts:40-41](), [src/ToolHandler.ts:177-204](), [src/tools/ToolDefinition.ts:79-114]()

### 3.5 Browser Connection and Management
`BrowserManager` coordinates connecting to existing browser instances (via `wsEndpoint`, `browserURL`, or `--autoConnect`) or launching a new browser instance with isolated user data profiles, viewports, proxy settings, and URL block/allow patterns [src/BrowserManager.ts:1]().

For details, see [Browser Connection and Management](#3.5).
**Sources:** [src/BrowserManager.ts:1]()

### 3.6 Context and State Management
`McpContext` acts as the central state manager (`src/McpContext.ts`), maintaining page and worker lifecycles, isolated contexts, extension management, workspace root security validations (`validatePath`), file saving, and heap snapshot manager delegation [src/McpContext.ts:88-120](). This includes wrappers like `McpPage` and `McpWorker` alongside passive data collectors [src/McpPage.ts:1](), [src/McpWorker.ts:1]().

For details, see [Context and State Management](#3.6).
**Sources:** [src/McpContext.ts:88-120](), [src/McpPage.ts:1](), [src/McpWorker.ts:1]()

### 3.7 Snapshots and Formatters
The formatting layer transforms raw CDP and Puppeteer data into agent-readable text or structured payloads via `McpResponse` [src/McpResponse.ts:88-91]() and domain-specific formatters (e.g., `SnapshotFormatter`, `NetworkFormatter`, `ConsoleFormatter`, `CssFormatter`) [src/formatters/SnapshotFormatter.ts:1](), [src/formatters/NetworkFormatter.ts:1]().

For details, see [Snapshots and Formatters](#3.7).
**Sources:** [src/McpResponse.ts:88-91](), [src/formatters/SnapshotFormatter.ts:1](), [src/formatters/NetworkFormatter.ts:1]()

### 3.8 DevTools Frontend Integration
`third_party/devtools-frontend` integrates upstream DevTools modules into the server via `src/third_party/index.ts`, exposing the DevTools namespace, `DevtoolsUtils`, `McpHostBindingAdapter`, and worker threads for heap snapshots and formatting [src/third_party/index.ts:1]().

For details, see [DevTools Frontend Integration](#3.8).
**Sources:** [src/third_party/index.ts:1]()

### 3.9 Trace and Heap Snapshot Processors
The `src/processors` directory contains heavy-duty trace and memory analysis engines. `PerformanceTrace` parses tracing timelines using DevTools' TraceEngine, while `HeapSnapshotManager` computes aggregates, retainers, dominators, and class diffs [src/processors/HeapSnapshotManager.ts:1]() and `src/processors/PerformanceTrace.ts:1]().

For details, see [Trace and Heap Snapshot Processors](#3.9).
**Sources:** [src/processors/HeapSnapshotManager.ts:1](), [src/processors/PerformanceTrace.ts:1]()

### 3.10 Daemon System
The daemon module in `src/daemon` runs a background MCP server over a Unix socket or named pipe with a PID file lifecycle and `DaemonMessage` protocol, allowing the `chrome-devtools` CLI to efficiently proxy tool calls without spinning up a fresh browser instance on every invocation [src/daemon/index.ts:1]().

For details, see [Daemon System](#3.10).
**Sources:** [src/daemon/index.ts:1]()

### 3.11 Telemetry System
The telemetry subsystem in `src/telemetry` logs usage metrics via `ClearcutLogger`, handles event types, manages metric registries (`tool_call_metrics.json`, `flag_usage_metrics.json`), handles background sending via watchdog subprocesses, and respects opt-out flags [src/telemetry/ClearcutLogger.ts:1]().

For details, see [Telemetry System](#3.11).
**Sources:** [src/telemetry/ClearcutLogger.ts:1]()

---

