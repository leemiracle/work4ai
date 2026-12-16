<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [docs/tool-reference.md](docs/tool-reference.md)
- [src/McpContext.ts](src/McpContext.ts)
- [src/McpResponse.ts](src/McpResponse.ts)
- [src/ToolHandler.ts](src/ToolHandler.ts)
- [src/config/browser-options.ts](src/config/browser-options.ts)
- [src/config/category-options.ts](src/config/category-options.ts)
- [src/config/mcp-options.ts](src/config/mcp-options.ts)
- [src/index.ts](src/index.ts)
- [src/telemetry/flag_usage_metrics.json](src/telemetry/flag_usage_metrics.json)
- [src/telemetry/tool_call_metrics.json](src/telemetry/tool_call_metrics.json)
- [src/tools/ToolDefinition.ts](src/tools/ToolDefinition.ts)
- [src/tools/memory.ts](src/tools/memory.ts)
- [tests/ToolHandler.test.ts](tests/ToolHandler.test.ts)
- [tests/cli.test.ts](tests/cli.test.ts)
- [tests/e2e/chrome-devtools-commands.test.ts](tests/e2e/chrome-devtools-commands.test.ts)
- [tests/tools/memory.test.ts](tests/tools/memory.test.ts)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the `chrome-devtools-mcp` project. It serves as a technical reference for onboarding engineers to understand the underlying implementation, architecture, and data structures.

## Purpose and Scope
The glossary documents the precise terminology, classes, protocols, and architectural patterns implemented across `chrome-devtools-mcp`. Each term is paired with its functional role and code pointers to facilitate navigation through the codebase.

---

## Core Infrastructure & Runtime

### MCP (Model Context Protocol)
The open standard protocol used to connect AI models to external tools and data sources. This project implements an MCP server (`McpServer`) that exposes Chrome DevTools as structured tools over stdio or custom transports.
*   **Sources**: [src/index.ts:58-100]()

### CDP (Chrome DevTools Protocol)
The low-level protocol used to instrument, inspect, debug, and profile Chromium-based browsers. Puppeteer (used internally as a core dependency) acts as a high-level wrapper around CDP sessions.
*   **Sources**: [src/third_party/index.js:29-33]()

### McpServer
The central server wrapper that initializes the underlying SDK MCP server, negotiates capabilities (such as logging, roots, and tool list changes), registers tool handlers via `createTools`, and processes client requests.
*   **Implementation**: `McpServer` class in [src/index.ts:58-100]().
*   **Sources**: [src/index.ts:58-208]()

### BrowserManager
Manages the lifecycle of the browser instance, including launching Chromium with specific flags, setting up proxies, viewports, temporary user data directories, and connecting to existing browser instances via WebSocket endpoints or browser URLs.
*   **Implementation**: `BrowserManager` class in [src/BrowserManager.ts:1-120]().
*   **Sources**: [src/BrowserManager.ts:1-120]()

### Daemon & DaemonMessage
An optional background process running the MCP server over a Unix socket or named pipe. The CLI client uses the daemon protocol (`DaemonMessage` types like `invoke_tool`, `status`, `stop`) to proxy tool calls efficiently without spawning a new browser instance per command.
*   **Implementation**: Daemon communication logic in [src/daemon/client.ts:113-186]().
*   **Sources**: [src/daemon/client.ts:113-186]()

---

## Context & State Management

### McpContext
The central state manager for the MCP server session. It maintains the lifecycle of the browser connection, manages multiple pages, isolated browser contexts, service workers, heap snapshots, and workspace roots.
*   **Implementation**: `McpContext` class in [src/McpContext.ts:88-143]().
*   **Sources**: [src/McpContext.ts:88-143]()

### Isolated Context
A temporary, isolated `BrowserContext` created via Puppeteer that provides storage, cookie, and cache separation from the main browser profile, preventing cross-session contamination during agentic execution.
*   **Implementation**: `#isolatedContexts` map inside `McpContext` [src/McpContext.ts:92-95]().
*   **Sources**: [src/McpContext.ts:92-95]()

### Workspace Roots
Allowed filesystem directories negotiated with the MCP client via the `roots` capability. Filesystem-writing and reading tools use `validatePath` against these roots to enforce security boundaries.
*   **Implementation**: `#roots` property and root updates in [src/McpContext.ts:118-119]().
*   **Sources**: [src/McpContext.ts:118-119]()

### Page-ID Routing
A routing strategy that requires a numeric `pageId` on page-scoped tool calls, allowing concurrent agent sessions to target specific browser tabs unambiguously. It can be disabled via `--no-page-id-routing`.
*   **Implementation**: `pageIdRouting` configuration flag in [src/config/mcp-options.ts:28-33]().
*   **Sources**: [src/config/mcp-options.ts:28-33]()

### ViaCli (`--viaCli`)
A configuration flag and mode indicator set by the Chrome DevTools CLI when it spawns the MCP server, adjusting default behaviors such as unrestricted paths, memory debugging, and log formatting.
*   **Implementation**: `viaCli` flag in [src/config/mcp-options.ts:168-174]() and parsing checks in [tests/cli.test.ts:74-84]().
*   **Sources**: [src/config/mcp-options.ts:168-174](), [tests/cli.test.ts:74-84]()

### Slim Mode (`--slim`)
An operational mode that restricts the exposed toolset to a minimal set of 3 core utilities (navigation, script execution, and screenshots) for lightweight browser automation tasks.
*   **Implementation**: `slim` option description in [src/config/mcp-options.ts:162-167]() and mode filtering in [src/ToolHandler.ts:60-68]().
*   **Sources**: [src/config/mcp-options.ts:162-167](), [src/ToolHandler.ts:60-68]()

---

## Target & Page Abstractions

### McpPage
A wrapper around a Puppeteer `Page` object that adds MCP-specific metadata, such as a stable numeric `pageId`, element UID resolution, dialog handling, and event-waiting synchronization.
*   **Implementation**: `McpPage` class in [src/McpPage.ts:25-102]().
*   **Sources**: [src/McpPage.ts:25-102]()

### McpWorker
A wrapper over background service worker targets that handles console message collection and script inspection across worker lifecycles.
*   **Implementation**: `McpWorker` class in [src/McpWorker.ts:1-50]().
*   **Sources**: [src/McpWorker.ts:1-50]()

### UID (Unique Identifier)
A stable string identifier assigned to DOM and accessibility nodes within page content snapshots. AI agents reference these `uid` values in interaction tools (like `click` or `fill`) to target specific elements reliably.
*   **Implementation**: UID assignment in accessibility/text snapshots [src/McpPage.ts:249-250]().
*   **Sources**: [src/McpPage.ts:249-250]()

---

## Tool Execution & Definition

### ToolDefinition
A structured object defining an MCP tool's metadata, Zod schema, category annotations, file verification rules, and execution handler.
*   **Implementation**: `ToolDefinition` interface in [src/tools/ToolDefinition.ts:105-114]().
*   **Sources**: [src/tools/ToolDefinition.ts:105-114]()

### DefineTool / DefinePageTool
Factory helper functions used to construct global tools (`defineTool`) or page-scoped tools (`definePageTool`), where the latter automatically injects the resolved `McpPage` and validates page routing.
*   **Implementation**: Factory definitions in [src/tools/ToolDefinition.ts:271-307]().
*   **Sources**: [src/tools/ToolDefinition.ts:271-307]()

### ToolCategory
An enum categorizing tools into logical groups (e.g., `INPUT`, `NAVIGATION`, `EMULATION`, `PERFORMANCE`, `NETWORK`, `DEBUGGING`, `MEMORY`, `PWA`) which correspond to enabling CLI flags.
*   **Implementation**: `ToolCategory` enum in [src/tools/categories.ts:1-33]().
*   **Sources**: [src/tools/categories.ts:1-33]()

### ToolHandler
A execution pipeline class that wraps individual tool definitions, performs Zod input validation, enforces concurrency serialization via `Mutex`, handles timeout bounds (`TOOL_CALL_TIMEOUT_MS`), and executes file path security checks.
*   **Implementation**: `ToolHandler` class in [src/ToolHandler.ts:177-204]().
*   **Sources**: [src/ToolHandler.ts:177-204]()

### WaitForHelper
A synchronization utility used by tool handlers to wait for specific network requests, console logs, or DOM stability events after performing an automation action.
*   **Implementation**: Helper routines in [src/utils/WaitForHelper.ts:1-50]().
*   **Sources**: [src/utils/WaitForHelper.ts:1-50]()

---

## Responses & Formatting Layers

### McpResponse & SlimMcpResponse
Builder classes used by tool handlers to accumulate textual output, structured JSON data, attachments (images, files), and diagnostics before serializing them into MCP-compliant responses. `SlimMcpResponse` provides lightweight output serialization for slim mode.
*   **Implementation**: `McpResponse` class in [src/McpResponse.ts:88-161]().
*   **Sources**: [src/McpResponse.ts:88-161]()

### SnapshotFormatter & TextSnapshot
Formatters that transform raw accessibility trees and DOM structures into agent-readable text formats, assigning stable `uid` attributes to elements.
*   **Implementation**: `TextSnapshot` class in [src/TextSnapshot.ts:1-80]() and `SnapshotFormatter`.
*   **Sources**: [src/TextSnapshot.ts:1-80]()

### CssFormatter
A formatting engine that processes matched CSS rules, inline styles, inherited properties, container queries, and ancestor at-rules for inspected DOM elements.
*   **Implementation**: `CssFormatter` class in [src/formatters/CssFormatter.ts:1-50]().
*   **Sources**: [src/formatters/CssFormatter.ts:1-50]()

### HeapSnapshotManager
Manages the parsing, caching, and querying of V8 heap snapshots (`.heapsnapshot` files). It interfaces with the DevTools frontend heap snapshot model to extract aggregates, retaining paths, dominators, and class node statistics.
*   **Implementation**: `HeapSnapshotManager` class in [src/processors/HeapSnapshotManager.ts:1-60]() and delegated in [src/McpContext.ts:117-118]().
*   **Sources**: [src/processors/HeapSnapshotManager.ts:1-60](), [src/McpContext.ts:117-118]()

---

## Data Collection & Telemetry

### PageCollector & ServiceWorkerCollector
Specialized collector classes (`ConsoleCollector`, `NetworkCollector`, `ServiceWorkerConsoleCollector`) that observe browser target events across navigations, maintaining preserved historical logs.
*   **Implementation**: `PageCollector` base class and `ServiceWorkerConsoleCollector` in [src/collectors/ServiceWorkerCollector.ts:1-40]().
*   **Sources**: [src/collectors/ServiceWorkerCollector.ts:1-40]()

### TraceResult & Insight Set
The parsed output of a performance trace, containing raw profiling buffers and high-level performance insights (such as LCP, CLS, and TBT breakdowns) generated by the DevTools Trace Engine.
*   **Implementation**: `TraceResult` and insight extraction functions in [src/processors/PerformanceTrace.ts:1-50]().
*   **Sources**: [src/processors/PerformanceTrace.ts:1-50]()

### CrUX (Chrome User Experience Report)
Field performance data integration that queries real-world user experience metrics for URLs encountered during performance analysis.
*   **Implementation**: `performanceCrux` option handling in [src/McpContext.ts:59-60]() and [src/config/mcp-options.ts:116-121]().
*   **Sources**: [src/McpContext.ts:59-60](), [src/config/mcp-options.ts:116-121]()

### Clearcut & WatchdogClient
The internal telemetry logging system (`ClearcutLogger`) that records usage metrics (`tool_call_metrics.json`, `flag_usage_metrics.json`) and persists them or forwards them via a watchdog background process. Can be opted out via `--no-usage-statistics`.
*   **Implementation**: `ClearcutLogger` in [src/telemetry/ClearcutLogger.ts:1-50]() and configuration options in [src/config/mcp-options.ts:122-128]().
*   **Sources**: [src/telemetry/ClearcutLogger.ts:1-50](), [src/config/mcp-options.ts:122-128]()

---

## WebMCP, PWA & Advanced Features

### WebMCP & `devtoolstooldiscovery`
An experimental capability allowing inspected web pages to expose custom developer tools directly to the MCP server through browser events or JavaScript bindings.
*   **Implementation**: WebMCP tool routing and `devtoolstooldiscovery` handlers in [src/tools/thirdPartyDeveloper.ts:1-40]().
*   **Sources**: [src/tools/thirdPartyDeveloper.ts:1-40]()

### `window.__dtmcp`
A global JavaScript namespace injected into target pages to bridge page-level custom tools and diagnostic hooks back to the MCP runtime.
*   **Implementation**: Global override and utility bindings in [src/devtools/DevtoolsUtils.js:1-30]().
*   **Sources**: [src/devtools/DevtoolsUtils.js:1-30]()

### PWA `manifestId`
The unique string identifier for a Progressive Web App derived from its web app manifest (`id` or `start_url`), used by PWA automation tools (`install_pwa`, `launch_pwa`, `uninstall_pwa`).
*   **Implementation**: PWA automation handlers in [src/tools/pwa.ts:1-60]().
*   **Sources**: [src/tools/pwa.ts:1-60]()

### DevTools Comments
An internal feature bridging DevTools comment threads (`CD4ACommentThread`) and snapshot regeneration workflows to enable interactive debugging feedback loops.
*   **Implementation**: `DevToolsCommentBridge` in [src/devtools/DevToolsCommentBridge.ts:1-40]() and response integration in [src/McpResponse.ts:153-154]().
*   **Sources**: [src/devtools/DevToolsCommentBridge.ts:1-40](), [src/McpResponse.ts:153-154]()

---

## Technical Diagrams

### Diagram 1: End-to-End Tool Execution Flow
This diagram bridges the Natural Language Space (agent tool call) to the Code Entity Space by illustrating how `McpServer` dispatches requests through `ToolHandler` and `McpContext` to browser targets.

```mermaid
graph TD
    subgraph "Agent Space"
        A["AgentToolCallJSON"]
    end

    subgraph "Server Layer [src/index.ts]"
        B["McpServer.callTool()"]
        C["Mutex.runExclusive()"]
    end

    subgraph "Execution Pipeline [src/ToolHandler.ts]"
        D["ToolHandler.handle()"]
        E["validateToolFiles()"]
    end

    subgraph "State & Browser [src/McpContext.ts]"
        F["McpContext.getPageById()"]
        G["McpPage.pptrPage"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
**Sources**: [src/index.ts:137-172](), [src/ToolHandler.ts:177-204](), [src/McpContext.ts:88-143]().

### Diagram 2: Daemon Proxy Architecture
This diagram illustrates how client CLI commands are serialized into `DaemonMessage` payloads and transmitted across local sockets to the persistent `McpServer` daemon instance.

```mermaid
graph LR
    subgraph "CLI Client Space"
        CLI["chrome-devtools CLI"]
        SC["sendCommand()"]
    end

    subgraph "Daemon Layer [src/daemon/]"
        D["Daemon Process"]
        PT["PipeTransport"]
        DM["DaemonMessage (invoke_tool)"]
    end

    subgraph "Server Core [src/index.ts]"
        S["McpServer"]
    end

    CLI --> SC
    SC -- "Socket/NamedPipe" --> PT
    PT --> DM
    DM --> S
```
**Sources**: [src/daemon/client.ts:113-186](), [src/index.ts:58-100]().

---

## Comprehensive Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **uid** | Stable string identifier assigned to DOM/accessibility nodes in snapshots. | [src/McpPage.ts:249-250]() |
| **McpServer** | Main MCP server wrapper managing tool registrations and client requests. | [src/index.ts:58-100]() |
| **ToolHandler** | Execution pipeline enforcing validation, mutex locking, and timeouts. | [src/ToolHandler.ts:177-204]() |
| **McpContext** | Central state manager for browser targets, isolated contexts, and roots. | [src/McpContext.ts:88-143]() |
| **McpPage** | Wrapper around Puppeteer Page adding stable pageId and event-waiting. | [src/McpPage.ts:25-102]() |
| **McpWorker** | Wrapper over background service worker targets for log collection. | [src/McpWorker.ts:1-50]() |
| **McpResponse** | Builder class for serializing text, structured content, and attachments. | [src/McpResponse.ts:88-161]() |
| **ToolDefinition** | Object defining tool metadata, Zod schema, and execution handler. | [src/tools/ToolDefinition.ts:105-114]() |
| **defineTool / definePageTool** | Factories for creating global or page-scoped tools. | [src/tools/ToolDefinition.ts:271-307]() |
| **ToolCategory** | Enum grouping tools into logical domains (INPUT, MEMORY, etc.). | [src/tools/categories.ts:1-33]() |
| **Slim mode** | Reduced toolset mode (`--slim`) for lightweight browser tasks. | [src/config/mcp-options.ts:162-167]() |
| **ViaCli** | Flag indicating server was spawned via the Chrome DevTools CLI client. | [src/config/mcp-options.ts:168-174]() |
| **BrowserManager** | Manages browser process lifecycles, connections, and profiles. | [src/BrowserManager.ts:1-120]() |
| **HeapSnapshotManager** | Manages V8 heap snapshot parsing, aggregates, and retainers. | [src/processors/HeapSnapshotManager.ts:1-60]() |
| **TraceResult** | Parsed performance trace output containing buffers and insight sets. | [src/processors/PerformanceTrace.ts:1-50]() |
| **CrUX** | Chrome User Experience Report field data integration. | [src/config/mcp-options.ts:116-121]() |
| **Clearcut** | Telemetry logging system for usage statistics and metric collection. | [src/telemetry/ClearcutLogger.ts:1-50]() |
| **DaemonMessage** | Protocol payload for IPC communication between CLI and daemon. | [src/daemon/client.ts:113-186]() |
| **Isolated context** | Temporary `BrowserContext` providing storage and cookie separation. | [src/McpContext.ts:92-95]() |
| **Page-id routing** | Mechanism routing tool calls by numeric `pageId` for concurrency. | [src/config/mcp-options.ts:28-33]() |
| **WaitForHelper** | Synchronization utility for awaiting network and console events. | [src/utils/WaitForHelper.ts:1-50]() |
| **WebMCP** | Experimental feature exposing page-defined tools via discovery. | [src/tools/thirdPartyDeveloper.ts:1-40]() |
| **window.__dtmcp** | Global JS namespace for custom page tool discovery. | [src/devtools/DevtoolsUtils.js:1-30]() |
| **PWA manifestId** | Unique identifier for Progressive Web Apps based on manifest data. | [src/tools/pwa.ts:1-60]() |
| **DevTools comments** | Feature bridging DevTools comment threads and snapshot updates. | [src/devtools/DevToolsCommentBridge.ts:1-40]() |

**Sources**:
- `McpContext`: [src/McpContext.ts:1-143]()
- `McpResponse`: [src/McpResponse.ts:1-161]()
- `ToolDefinition`: [src/tools/ToolDefinition.ts:1-307]()
- `ToolHandler`: [src/ToolHandler.ts:1-204]()
- `McpServer`: [src/index.ts:1-100]()
- `BrowserManager`: [src/BrowserManager.ts:1-120]()