<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/design-principles.md](docs/design-principles.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/generate-cli.ts](scripts/generate-cli.ts)
- [scripts/generate-docs.ts](scripts/generate-docs.ts)
- [server.json](server.json)
- [tests/index.test.ts](tests/index.test.ts)

</details>



## Purpose and Scope

`chrome-devtools-mcp` is a Model Context Protocol (MCP) server and command-line interface (CLI) that enables AI coding agents (such as Claude Code, Gemini, Cursor, VS Code Copilot, and Windsurf) to control and inspect a live Chrome browser instance [README.md:1-9](). The system exposes the full capabilities of Chrome DevTools—including browser automation via [puppeteer](https://github.com/puppeteer/puppeteer), in-depth debugging, network inspection, performance analysis, and memory debugging—through a standardized MCP interface over STDIO transport [README.md:5-8](), [package.json:6-10]().

The project is structured into several architectural layers covering entry points, the MCP server implementation, tool execution pipelines, browser management, data collection, domain formatters, trace and heap snapshot processors, daemon systems, and telemetry [package.json:1-121]().

## System Identity and Architecture

The server acts as an MCP bridge, translating client requests into Chrome DevTools Protocol (CDP) commands and returning token-optimized, semantic summaries or reference files rather than raw data dumps [docs/design-principles.md:1-12](). 

### Natural Language to Code Entity Space: System Architecture

The following diagram maps high-level system concepts and runtime flows to the specific TypeScript classes and entry files that implement them in the codebase.

Title: "System Architecture and Code Mapping"
```mermaid
graph TB
    subgraph "External_Interface"
        [Client] --> ["MCP_Clients (Claude, Cursor, Copilot)"]
    end
    
    subgraph "Server_Layer"
        [McpServer] --> ["McpServer Instance (src/index.ts)"]
        [ConfigParser] --> ["ConfigParser Class (src/config/ConfigParser.ts)"]
        [Telemetry] --> ["ClearcutLogger (src/telemetry/ClearcutLogger.ts)"]
    end
    
    subgraph "Coordination_Layer"
        [McpContext] --> ["McpContext Class (src/McpContext.ts)"]
        [McpResponse] --> ["McpResponse Class (src/McpResponse.ts)"]
    end
    
    subgraph "Execution_Layer"
        [ToolHandler] --> ["ToolHandler Class (src/ToolHandler.ts)"]
        [Tools] --> ["createTools() (src/tools/tools.ts)"]
    end
    
    subgraph "Browser_Layer"
        [BrowserManager] --> ["BrowserManager Class (src/BrowserManager.ts)"]
        [Puppeteer] --> ["puppeteer-core (package.json)"]
        [Chrome] --> ["Chrome_Browser_Instance"]
    end
    
    [Client] <-->|"STDIO"| [McpServer]
    [ConfigParser] --> [McpServer]
    [McpServer] --> [ToolHandler]
    [McpServer] --> [Telemetry]
    [McpServer] --> [McpContext]
    [McpServer] --> [McpResponse]
    [ToolHandler] --> [McpContext]
    [ToolHandler] --> [McpResponse]
    [McpContext] --> [BrowserManager]
    [BrowserManager] --> [Puppeteer]
    [Puppeteer] --> [Chrome]
```

**Sources:** [package.json:1-121](), [README.md:1-9](), [scripts/generate-docs.ts:11-25]()

## Core Execution Flow

Tool calls received from MCP clients undergo argument validation, mutex serialization, and page-scoped routing before execution via Puppeteer and CDP.

Title: "Tool Execution Sequence"
```mermaid
sequenceDiagram
    participant Client as "MCP_Client"
    participant Server as "src/index.ts (McpServer)"
    participant Handler as "ToolHandler (src/ToolHandler.ts)"
    participant Context as "McpContext (src/McpContext.ts)"
    participant Browser as "BrowserManager (src/BrowserManager.ts)"
    participant Response as "McpResponse (src/McpResponse.ts)"
    
    Client->>Server: "Tool_Call (e.g., 'click')"
    Server->>Handler: "handleToolCall()"
    Handler->>Context: "getContext()"
    alt "Browser_Not_Connected"
        Context->>Browser: "ensureBrowserConnected()"
    end
    
    Handler->>Context: "Execute_Tool_Logic"
    Context->>Browser: "Puppeteer_CDP_Action"
    Browser-->>Context: "CDP_Events_And_Results"
    Context->>Response: "serialize()"
    Response-->>Server: "CallToolResult"
    Server-->>Client: "Tool_Result"
```

**Sources:** [README.md:1-22](), [tests/index.test.ts:86-122]()

## Supported AI Clients and Integration

`chrome-devtools-mcp` integrates with a wide variety of AI code assistants and editors through standardized MCP configuration (`mcpServers`) and plugin manifests (`.claude-plugin`, `.cursor-plugin`, `.github/plugin`, `gemini-extension.json`, `mcp.json`, `server.json`) [README.md:70-81](), [server.json:1-23](). Supported clients include:
- **Claude / Claude Code** [README.md:5-8]()
- **Cursor** [README.md:5-8]()
- **GitHub Copilot / VS Code** [README.md:5-8]()
- **Gemini CLI & Extensions** [README.md:131-135]()
- **Cline, Windsurf, JetBrains, Warp, Kiro, Amp, and others** [CHANGELOG.md:47-48]()

## Task Types Enabled

The server enables several core engineering task categories:
1. **Browser Automation**: Element clicking, filling forms, keyboard navigation, dialog handling, and file uploads using Puppeteer with automatic action synchronization [README.md:19-22]().
2. **Debugging**: Console message inspection with source-mapped stack traces, network request tracing, and script evaluation [README.md:17-19]().
3. **Performance and Memory Analysis**: Recording performance traces, running Lighthouse audits, parsing CrUX field data, and capturing/comparing heap snapshots for memory leak detection [README.md:15-18](), [CHANGELOG.md:17-40]().
4. **CSS Inspection**: Cascade rule analysis, computed styles, matched rules, at-rule ancestors, and container query resolution [CHANGELOG.md:15-28]().
5. **PWA Automation**: Installing, launching, and inspecting Progressive Web Apps [package.json:1-121]().

## Distribution and Metadata

The package is distributed via npm under the Apache-2.0 license [README.md:3](), [package.json:1-55]().

| Metadata Property | Value | Code Reference |
|-------------------|-------|----------------|
| **Package Name** | `chrome-devtools-mcp` | [package.json:2]() |
| **Current Version** | `1.10.1` | [package.json:3]() |
| **Node.js Engines** | `^20.19.0 \|\| ^22.12.0 \|\| >=23` | [package.json:105-107]() |
| **Binaries** | `chrome-devtools`, `chrome-devtools-mcp` | [package.json:6-9]() |
| **Server Schema** | `io.github.ChromeDevTools/chrome-devtools-mcp` | [server.json:3]() |

**Sources:** [package.json:1-121](), [server.json:1-23](), [README.md:1-67]()

## Usage Statistics and Privacy

Google collects anonymous usage statistics (invocation success rates, latency, environment info) by default to improve the tool [README.md:41-43]().
- **Opt-out**: Pass the `--no-usage-statistics` flag or set the `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS` or `CI` environment variables [README.md:45-55]().
- **CrUX Field Data**: Performance tools query the Google CrUX API unless disabled with `--no-performance-crux` [README.md:35-39]().

**Sources:** [README.md:35-56]()

---

