<!-- source: DeepWiki mcp.deepwiki.com · repo jo-inc/camofox-browser · page 5 OpenClaw Plugin Integration · fetched 2026-11-19 -->

# OpenClaw Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openclaw.plugin.json](openclaw.plugin.json)
- [plugin.ts](plugin.ts)
- [tests/unit/macros.test.js](tests/unit/macros.test.js)

</details>



This document covers the OpenClaw plugin adapter that wraps the `camofox-browser` REST API server, enabling AI agents to use browser automation through OpenClaw's tool-based framework. The plugin provides 10 registered tools, automatic server lifecycle management, and CLI commands for server control.

For information about the underlying REST API endpoints, see [REST API Reference](#4). For details on the standalone server operation, see [Getting Started](#2).

---

## Architecture Overview

The OpenClaw plugin operates as an adapter layer that manages the REST API server and translates tool calls into HTTP requests. The plugin can auto-start the server process or connect to an externally managed instance.

### Plugin Integration Architecture

```mermaid
graph TB
    subgraph "OpenClaw Framework"
        Agent["AI Agent"]
        ToolRegistry["Tool Registry"]
        CLICommands["CLI Commands"]
    end
    
    subgraph "plugin.ts - OpenClaw Adapter"
        RegisterFunc["register(api: PluginApi)"]
        ToolFactories["Tool Factories<br/>(10 camofox_* tools)"]
        StartServer["startServer(pluginDir, port, log)"]
        FetchApi["fetchApi(baseUrl, path, options)"]
        ToToolResult["toToolResult(data)"]
        ServerProcess["serverProcess: ChildProcess"]
    end
    
    subgraph "server.js - Express Server"
        RESTEndpoints["REST Endpoints<br/>POST /tabs<br/>GET /snapshot<br/>etc."]
        BrowserContext["Browser Contexts"]
    end
    
    subgraph "Camoufox Engine"
        CamofoxBrowser["Camoufox Binary<br/>(Firefox fork)"]
    end
    
    Agent --> ToolRegistry
    ToolRegistry --> ToolFactories
    ToolFactories --> FetchApi
    FetchApi --> RESTEndpoints
    
    RegisterFunc --> ToolFactories
    RegisterFunc --> StartServer
    RegisterFunc --> CLICommands
    
    StartServer --> ServerProcess
    ServerProcess --> RESTEndpoints
    
    RESTEndpoints --> BrowserContext
    BrowserContext --> CamofoxBrowser
    
    FetchApi --> ToToolResult
    ToToolResult --> Agent
```

**Sources:** [plugin.ts:1-112](), [plugin.ts:193-662](), [openclaw.plugin.json:1-178]()

---

## Plugin Registration System

The plugin entry point is the `register()` function exported from [plugin.ts](), which receives a `PluginApi` interface from OpenClaw. The function registers tools, CLI commands, health checks, and RPC methods.

### Core Plugin Interfaces

| Interface | Purpose | Key Properties |
|-----------|---------|----------------|
| `PluginApi` | Main plugin registration API | `registerTool()`, `registerCommand()`, `registerCli()`, `registerHealthCheck()`, `config`, `log` |
| `PluginConfig` | Plugin configuration schema | `url`, `port` (default: 9377), `autoStart` (default: true), `maxSessions` |
| `ToolContext` | Context passed to tool factories | `sessionKey`, `agentId`, `workspaceDir`, `sandboxed` |
| `ToolResult` | Tool execution result format | `content: Array<{type, text, data, mimeType}>` |

**Sources:** [plugin.ts:28-110](), [openclaw.plugin.json:30-92]()

---

## The 10 Registered Tools

The plugin registers 10 tools using the `api.registerTool()` method. Each tool is defined as a factory function that receives a `ToolContext` and returns a `ToolDefinition`.

### Tool Summary Table

| Tool Name | Method | Endpoint | Description | Key Parameters |
|-----------|--------|----------|-------------|----------------|
| `camofox_create_tab` | POST | `/tabs` | Create new browser tab | `url` (required) |
| `camofox_snapshot` | GET | `/tabs/:id/snapshot` | Get accessibility snapshot with element refs | `tabId` (required) |
| `camofox_click` | POST | `/tabs/:id/click` | Click element by ref or selector | `tabId`, `ref` or `selector` |
| `camofox_type` | POST | `/tabs/:id/type` | Type text into element | `tabId`, `text`, `ref`/`selector` |
| `camofox_navigate` | POST | `/tabs/:id/navigate` | Navigate to URL or search macro | `tabId`, `url` |
| `camofox_scroll` | POST | `/tabs/:id/scroll` | Scroll page | `tabId`, `direction`, `amount` |
| `camofox_screenshot` | GET | `/tabs/:id/screenshot` | Take page screenshot (PNG) | `tabId` (required) |
| `camofox_close_tab` | DELETE | `/tabs/:id` | Close tab | `tabId` (required) |
| `camofox_list_tabs` | GET | `/tabs` | List all open tabs for user | (none) |
| `camofox_import_cookies` | POST | `/sessions/:id/cookies` | Import cookies from file | `cookieFile` (required) |

**Sources:** [plugin.ts:217-478](), [openclaw.plugin.json:167-178]()

---

## Configuration Schema

The plugin configuration is defined in [openclaw.plugin.json]() and enforced through TypeScript interfaces in [plugin.ts]().

### Configuration Properties Detail

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `url` | `string` | `undefined` | Full server URL (overrides `port` if set) |
| `port` | `number` | `9377` | Server port (used if `url` not provided) |
| `autoStart` | `boolean` | `true` | Whether to spawn server process on plugin load |
| `maxSessions` | `number` | `5` | Maximum concurrent browser sessions |
| `maxTabsPerSession`| `number` | `3` | Maximum tabs per session |
| `sessionTimeoutMs` | `number` | `600000` | Session inactivity timeout (ms) |

**Sources:** [openclaw.plugin.json:30-92](), [plugin.ts:28-37]()

---

## Server Lifecycle Management

The plugin can manage the server process lifecycle through the `startServer()` function or connect to an existing server instance.

### Server Startup Logic

```mermaid
sequenceDiagram
    participant Plugin as "plugin.ts"
    participant Launcher as "lib/launcher.js"
    participant Server as "server.js Process"
    participant Health as "/health Endpoint"
    
    Plugin->>Plugin: Check autoStart config
    Plugin->>Health: checkServerRunning(baseUrl)
    
    alt Not Running
        Plugin->>Launcher: launchServer({port, env, log})
        Launcher->>Server: spawn(node server.js)
        loop Startup Polling (15s max)
            Plugin->>Health: fetch('/health')
            Health-->>Plugin: 200 OK
        end
        Plugin->>Plugin: Log "Camoufox server ready"
    else Already Running
        Plugin->>Plugin: Log "Already running at {url}"
    end
```

**Sources:** [plugin.ts:114-156](), [plugin.ts:202-215]()

---

## CLI Commands

The plugin registers a `camofox` command with multiple subcommands for server control and inspection via `api.registerCli()`.

### CLI Subcommands

| Command | Action | Implementation |
|---------|--------|----------------|
| `status` | Show server health | Queries `/health` and returns engine/tabs info |
| `start` | Launch server | Calls `startServer()` if not already running |
| `stop` | Kill process | Kills the managed `serverProcess` |
| `configure` | Show config | Displays `openclaw.json` configuration examples |
| `tabs` | List active tabs | Queries `GET /tabs` for the specified user |

**Sources:** [plugin.ts:538-661]()

---

## Child Pages

For detailed information on specific plugin components, refer to the following sub-pages:

*   **[Plugin Overview](#5.1)**: Deep dive into the tool-based interaction model and internal architecture.
*   **[Tool Reference](#5.2)**: Comprehensive documentation of every `camofox_*` tool, including parameters and response formats.
*   **[Plugin Configuration](#5.3)**: Detailed guide to `openclaw.plugin.json` settings and environment variables like `CAMOFOX_ACCESS_KEY`.
*   **[CLI Commands](#5.4)**: Usage guide for `openclaw camofox` subcommands.
*   **[Server Lifecycle Management](#5.5)**: Technical details on process spawning, health polling, and resource limits like `maxOldSpaceSize`.

---

