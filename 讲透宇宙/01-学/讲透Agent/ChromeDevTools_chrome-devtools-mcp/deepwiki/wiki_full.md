# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/advanced-usage.md](docs/advanced-usage.md)
- [docs/client-configurations.md](docs/client-configurations.md)
- [scripts/generate-cli.ts](scripts/generate-cli.ts)
- [scripts/generate-docs.ts](scripts/generate-docs.ts)
- [tests/index.test.ts](tests/index.test.ts)

</details>



This page provides a top-level guide covering the path from installation to your first use with an AI client or the CLI using `chrome-devtools-mcp`. 

For detailed coverage of individual topics, refer to the child pages:
- **Installation**: For details, see [Installation](#2.1).
- **MCP Client Configuration**: For details, see [MCP Client Configuration](#2.2).
- **Connection Modes**: For details, see [Connection Modes](#2.3).
- **Command-Line Client (`chrome-devtools` CLI)**: For details, see [Command-Line Client (chrome-devtools CLI)](#2.4).

Sources: [README.md:1-12]()

---

## Prerequisites

`chrome-devtools-mcp` enforces strict environment requirements at startup to ensure compatibility with the underlying MCP SDK and Puppeteer.

| Requirement | Version / Specification |
|---|---|
| Node.js | `^20.19.0`, `^22.12.0`, or `>=23` enforced in `package.json` [package.json:101]() |
| Chrome | Current stable version or newer [README.md:65]() |
| npm | Required for execution via `npx` [README.md:66]() |

Chrome does **not** need to be running prior to starting the MCP server. The server automatically initializes a browser instance via `BrowserManager` upon the first tool execution requiring a page context [README.md:115-117]().

Sources: [package.json:100-102](), [README.md:62-66]()

---

## Quick Start

Add the minimal JSON configuration block to your MCP client configuration file:

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest"]
    }
  }
}
```

The `-y` flag skips confirmation prompts when running via `npx`. The server entrypoint logic is handled by `src/bin/chrome-devtools-mcp-main.ts`. For basic browser automation tasks, you can pass the `--slim` flag to expose a reduced toolset [README.md:86-97]().

Sources: [README.md:68-97](), [src/bin/chrome-devtools-mcp-main.ts:74-77]()

---

## Initialization and Tool Execution Flow

The following diagram maps high-level user intents and tool calls from natural language space to internal code entities in the codebase.

**Diagram: Path from natural language request to execution pipeline**

```mermaid
flowchart TD
    A["Natural Language: 'Check performance of https://developers.chrome.com'"] --> B["MCP Client Configuration JSON mcpServers"]
    B --> C["StdioClientTransport / StdioServerTransport"]
    C --> D["src/bin/chrome-devtools-mcp-main.ts: main()"]
    D --> E["src/index.ts: McpServer initialization"]
    E --> F["AI Tool Call: performance_start_trace"]
    F --> G{"Browser active?"}
    G -->|"No"| H["src/BrowserManager.ts: ensureBrowserLaunched()"]
    H --> I["Puppeteer Process Launch"]
    G -->|"Yes"| J["src/McpContext.ts: getContext()"]
    I --> J
    J --> K["src/ToolHandler.ts: executeTool()"]
    K --> L["src/McpResponse.ts: McpResponse serialization"]
```

Sources: [src/bin/chrome-devtools-mcp-main.ts:74-83](), [src/index.ts:75-77](), [src/BrowserManager.ts:40-60](), [src/McpContext.ts:100-102](), [src/ToolHandler.ts:30-50]()

---

## Connection Modes Overview

By default, the server launches a new managed Chrome instance. You can configure alternative connection methods using CLI flags parsed by `mcpOptions` [src/config/mcp-options.ts:10-120](). For comprehensive instructions, see [Connection Modes](#2.3).

| Connection Mode | CLI Flag | Target Requirement |
|---|---|---|
| Managed Launch (Default) | *(none)* | Chrome stable installed |
| Auto-Connect | `--autoConnect` | Chrome 144+, remote debugging enabled at `chrome://inspect/#remote-debugging` [src/config/mcp-options.ts:11]() |
| HTTP Endpoint | `--browserUrl http://127.0.0.1:9222` | Chrome running with `--remote-debugging-port=9222` [src/config/mcp-options.ts:24]() |
| WebSocket Endpoint | `--wsEndpoint ws://...` | Chrome running with remote debugging port [src/config/mcp-options.ts:42]() |

**Diagram: CLI arguments mapping to connection code paths**

```mermaid
flowchart LR
    subgraph "User Intent / CLI Flags"
        direction TB
        F1["--browserUrl"]
        F2["--wsEndpoint"]
        F3["--autoConnect"]
        F4["Default Launch"]
    end
    subgraph "Code Entity Space"
        direction TB
        P["src/config/mcp-options.ts: parseArguments()"]
        M["src/bin/chrome-devtools-mcp-main.ts: main()"]
        BM["src/BrowserManager.ts: ensureBrowserConnected() / ensureBrowserLaunched()"]
    end
    F1 --> P
    F2 --> P
    F3 --> P
    F4 --> P
    P --> M
    M --> BM
```

Sources: [src/config/mcp-options.ts:10-120](), [src/bin/chrome-devtools-mcp-main.ts:20-40](), [src/BrowserManager.ts:50-90]()

---

## MCP Client Configuration

`chrome-devtools-mcp` integrates with numerous AI coding agents and editors. For detailed JSON and plugin configurations for specific tools (Claude, Cursor, VS Code, Cline, Windsurf, Zed, etc.), see [MCP Client Configuration](#2.2).

Sources: [README.md:103-132]()

---

## Command-Line Client (chrome-devtools CLI)

In addition to operating as an MCP server, `chrome-devtools-mcp` provides a standalone CLI binary (`chrome-devtools`) generated from tool schemas [src/config/cli-options.ts:1-20](). For usage guides, output formats, and daemon management, see [Command-Line Client (chrome-devtools CLI)](#2.4).

Sources: [src/config/cli-options.ts:1-20]()

---

## Verification and First Prompt

To verify your configuration, send the following prompt to your AI assistant:

```
Check the performance of https://developers.chrome.com
```

A successful response confirms that the client successfully spawned the server, negotiated the connection, and invoked `performance_start_trace`.

Sources: [README.md:15-17](), [README.md:115-117]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server.json](server.json)
- [src/bin/check-latest-version.ts](src/bin/check-latest-version.ts)
- [src/bin/chrome-devtools-mcp.ts](src/bin/chrome-devtools-mcp.ts)
- [src/utils/check-for-updates.ts](src/utils/check-for-updates.ts)

</details>



This page covers prerequisites, installation methods, binary configurations, version checks, and startup verification for `chrome-devtools-mcp`. It focuses on running the package on your machine. For configuring specific AI clients after installation, see **2.2 MCP Client Configuration**. For connecting the server to an existing Chrome instance, see **2.3 Connection Modes**.

---

## Prerequisites and Node.js Engine Enforcement

| Requirement | Version / Specification |
|---|---|
| **Node.js** | `^20.19.0 || ^22.12.0 || >=23` |
| **Chrome** | Current stable or newer (144+ for `--autoConnect`) |
| **npm** | Any current version supporting `npx` |

The Node.js version constraint is strictly enforced at two levels:
1. **Manifest level**: Declared in `package.json` under the `engines` field [package.json:105-107]().
2. **Runtime entrypoint**: Checked inside `src/bin/chrome-devtools-mcp.ts` prior to loading the main logic [src/bin/chrome-devtools-mcp.ts:13-34](). If an unsupported minor version of Node.js (e.g., Node 20.x where `x < 19`) is detected, the runtime prints an error message to `stderr` and terminates via `process.exit(1)` [src/bin/chrome-devtools-mcp.ts:15-20]().

> **Why these specific minor versions?** Node.js 20.19 and 22.12 are the first releases in their respective major lines to ship the built-in experimental strip types and module instrumentation features utilized by the toolchain [package.json:105-107]().

Sources: [package.json:105-107](), [src/bin/chrome-devtools-mcp.ts:13-34]()

---

## Startup Sequence and Entry Points

When the server starts via the `chrome-devtools-mcp` binary, it executes `src/bin/chrome-devtools-mcp.ts`, enforces version constraints, triggers update checks via `checkForUpdates`, and loads `src/bin/chrome-devtools-mcp-main.ts`.

**Startup sequence diagram: Entry Point to McpContext**

```mermaid
flowchart TD
  node["node build/src/bin/chrome-devtools-mcp.js"] --> versionCheck["validateNodeVersion\nsrc/bin/chrome-devtools-mcp.ts"]
  versionCheck --> update["checkForUpdates()\nsrc/utils/check-for-updates.ts"]
  update --> main["src/bin/chrome-devtools-mcp-main.ts"]
  main --> parse["parseArguments()\nsrc/bin/chrome-devtools-mcp-cli-options.ts"]
  parse --> create["createMcpServer()\nsrc/index.ts"]
  create --> browser["ensureBrowserConnected\nsrc/BrowserManager.ts"]
  browser --> context["McpContext.from(browser)\nsrc/McpContext.ts"]
  context --> tools["createTools()\nsrc/tools/tools.ts"]
  tools --> transport["StdioServerTransport\nsrc/bin/chrome-devtools-mcp-main.ts"]
```

Sources: [src/bin/chrome-devtools-mcp.ts:11-36](), [src/utils/check-for-updates.ts:27-31](), [src/index.ts:32-190]()

---

## Installation Methods

### Option 1: Run with npx (Recommended)

No manual installation step is required. MCP clients execute the package on demand via `npx`, ensuring you always run a compatible version without global pollution.

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest"]
    }
  }
}
```

The `-y` flag bypasses confirmation prompts, and `@latest` pulls the latest stable build published on npm [package.json:2-3]().

Sources: [package.json:2-3](), [server.json:11-22]()

### Option 2: Global Installation

```bash
npm install -g chrome-devtools-mcp
```

The package defines two binaries under the `bin` field of `package.json`:
1. `chrome-devtools-mcp`: The primary MCP server transport layer entry point [package.json:7]().
2. `chrome-devtools`: The command-line client interface for background daemon communication [package.json:8]().

**Mapping CLI Binaries to Code Entities**

```mermaid
flowchart LR
    subgraph Binaries["package.json bin field"]
        B1["chrome-devtools-mcp"]
        B2["chrome-devtools"]
    end

    subgraph Source["Code Entities"]
        S1["src/bin/chrome-devtools-mcp.ts\n(Node Version Guard & Entry)"]
        S2["src/bin/chrome-devtools.ts\n(CLI Daemon Client Proxy)"]
        S3["src/index.ts\n(createMcpServer Factory)"]
    end

    B1 --> S1
    B2 --> S2
    S1 --> S3
```

Sources: [package.json:6-9](), [src/bin/chrome-devtools-mcp.ts:1-36]()

---

## Startup Verification and Background Updates

### Check the Version
To query the installed version against the internal package constant:
```bash
npx chrome-devtools-mcp@latest --version
```
Sources: [src/version.ts:1-10]()

### Background Update Checks
The server initiates a background update check via `checkForUpdates()` when invoked [src/utils/check-for-updates.ts:27-31](). It spawns a detached background helper script `src/bin/check-latest-version.ts` to fetch version metadata from the user's active npm registry (`npm config get registry`) [src/bin/check-latest-version.ts:14-35](), caching the result in `~/.cache/chrome-devtools-mcp/latest.json` [src/utils/check-for-updates.ts:33-38](). If an update exists, a notification is written to `stderr` [src/utils/check-for-updates.ts:50-54]().

Sources: [src/bin/check-latest-version.ts:1-56](), [src/utils/check-for-updates.ts:27-98]()

---

## Common Installation & Startup Issues

| Symptom | Likely Cause | Resolution |
|---|---|---|
| `ERROR: ... does not support Node X` | Node.js minor version below supported floor | Upgrade Node.js to `^20.19.0 || ^22.12.0 || >=23` [src/bin/chrome-devtools-mcp.ts:15-34](). |
| `Update available` notification | Local cache is older than npm registry | Run `npm install -g chrome-devtools-mcp@latest` or use `npx` [src/utils/check-for-updates.ts:50-54](). |
| `ERR_MODULE_NOT_FOUND` on build outputs | Missing compilation step or stale `build/` | Run `npm run build` or use `npm run bundle` to regenerate build artifacts [package.json:15-16](). |

Sources: [package.json:15-16](), [src/bin/chrome-devtools-mcp.ts:13-34](), [src/utils/check-for-updates.ts:50-54]()

---

# Page: MCP Client Configuration

# MCP Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.github/plugin/plugin.json](.github/plugin/plugin.json)
- [docs/advanced-usage.md](docs/advanced-usage.md)
- [docs/client-configurations.md](docs/client-configurations.md)
- [gemini-extension.json](gemini-extension.json)
- [mcp.json](mcp.json)
- [plugin.json](plugin.json)
- [src/version.ts](src/version.ts)

</details>



This page covers how to configure supported MCP clients to use `chrome-devtools-mcp` as an MCP server. It includes configuration snippets, per-client setup instructions, plugin manifests (`.claude-plugin`, `.cursor-plugin`, `.github/plugin`, `gemini-extension.json`, `mcp.json`), and details on how CLI flags flow from client configuration files to the server implementation.

For details on CLI flags, see **2.3 Connection Modes** and **5 Configuration Reference**. For installation prerequisites, see **2.1 Installation**.

---

## Standard Configuration and Plugin Manifests

All supported MCP clients accept a JSON configuration block that identifies the server command and its arguments. The canonical form across clients is:

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest"]
    }
  }
}
```

The repository also ships with various extension and plugin manifests that bundle the MCP server definition with agent metadata or skill definitions for specific IDEs and environments:

- **Claude Plugin Manifest (`.claude-plugin/plugin.json`)**: Defines the `chrome-devtools-mcp` server version and command for Claude Code [`[.claude-plugin/plugin.json:1-13]()`].
- **Claude Marketplace Manifest (`.claude-plugin/marketplace.json`)**: Bundles plugins for repository distribution [`[.claude-plugin/marketplace.json:1-17]()`].
- **Cursor Plugin Manifest (`.cursor-plugin/plugin.json`)**: Configures the `devtools-for-agents` plugin integration [`[.cursor-plugin/plugin.json:1-19]()`].
- **GitHub Plugin Manifest (`.github/plugin/plugin.json`)**: Configures MCP integration for GitHub-based workflows [`[.github/plugin/plugin.json:1-13]()`].
- **Gemini Extension Manifest (`gemini-extension.json`)**: Configures the server for Gemini CLI and extensions [`[gemini-extension.json:1-12]()`].
- **Universal Agent Plugin Manifest (`mcp.json`)**: Standard schema configuration utilizing `PLUGIN_DATA` prefixes [`[mcp.json:1-14]()`].

Sources: `[.claude-plugin/plugin.json:1-13]()`, `[.claude-plugin/marketplace.json:1-17]()`, `[.cursor-plugin/plugin.json:1-19]()`, `[.github/plugin/plugin.json:1-13]()`, `[gemini-extension.json:1-12]()`, `[mcp.json:1-14]()`

---

## Data Flow: Config to Code

The following diagram bridges the Natural Language configuration space to the Code Entity space, showing how JSON configuration options translate into typed runtime structures.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    JSON["mcpServersConfigJSON"]
    MANIFEST["PluginManifests"]
  end

  subgraph "CodeEntitySpace"
    OPTS["mcpOptionsSchema"]
    MAIN["mainEntrypoint"]
    SRV["McpServerInstance"]
    MGR["BrowserManager"]
  end

  JSON -->|"spawnsProcess"| MAIN
  MANIFEST -->|"configuresServer"| MAIN
  MAIN -->|"parsesArgs"| OPTS
  MAIN -->|"initializes"| SRV
  SRV -->|"triggersLazyLaunch"| MGR
```
Sources: `[.claude-plugin/plugin.json:1-13]`, `[.cursor-plugin/plugin.json:1-19]`, `[gemini-extension.json:1-12]`

---

## Client Configuration Reference

### Claude Code
Claude Code supports both a standard MCP installation and a plugin installation that includes pre-configured Skills.

**Install via CLI (MCP only):**
```bash
claude mcp add chrome-devtools --scope user npx chrome-devtools-mcp@latest
```

**Install as a Plugin (MCP + Skills):**
To install with skills, add the marketplace registry and install the plugin [`[docs/client-configurations.md:79-89]()`]:
```sh
/plugin marketplace add ChromeDevTools/chrome-devtools-mcp
/plugin install chrome-devtools-mcp@chrome-devtools-plugins
```

Sources: `[docs/client-configurations.md:64-96]()`

### Codex
Codex requires specific environment variables on Windows 11 to locate the Chrome executable and handle `npx` timeouts.

**Windows 11 `.codex/config.toml`:**
```toml
[mcp_servers.chrome-devtools]
command = "cmd"
args = [
    "/c",
    "npx",
    "-y",
    "chrome-devtools-mcp@latest",
]
env = { SystemRoot="C:\\Windows", PROGRAMFILES="C:\\Program Files" }
startup_timeout_ms = 20_000
```
Sources: `[docs/client-configurations.md:104-129]()`

### Antigravity
Antigravity typically runs its own browser. Configure the MCP server to connect to the existing instance using `--browser-url` [`[docs/client-configurations.md:20-35]()`]:

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": [
        "-y",
        "chrome-devtools-mcp@latest",
        "--browser-url=http://127.0.0.1:9222"
      ]
    }
  }
}
```
Sources: `[docs/client-configurations.md:18-41]()`

### Amp
Amp can be configured manually via its config file or via its CLI [`[docs/client-configurations.md:9-13]()`]:
```bash
amp mcp add chrome-devtools -- npx chrome-devtools-mcp@latest
```
Sources: `[docs/client-configurations.md:7-15]()`

### Cline / Windsurf / JetBrains / Warp / Kiro / Copilot / VS Code / Gemini / Cursor
Most modern MCP-compatible clients use the standard `mcpServers` JSON format. For instance, in VS Code / GitHub Copilot, you can install via the Chat interface or configure `mcp.json` directly.

Sources: `[docs/client-configurations.md:100-189]()`

---

## Connection and Launch Logic

The system coordinates the transition from CLI arguments to a live browser connection via `BrowserManager` and connection helpers [`[docs/advanced-usage.md:47-49]()`].

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    CFG["CliArgumentsConfig"]
  end

  subgraph "CodeEntitySpace"
    BM["BrowserManager"]
    EBC["ensureBrowserConnected"]
    P_CONN["puppeteerConnect"]
    P_LAUNCH["puppeteerLaunch"]
  end

  CFG -->|"passesFlags"| BM
  BM -->|"evaluatesMode"| EBC
  EBC -->|"wsEndpointOrBrowserUrl"| P_CONN
  EBC -->|"headlessOrExecutablePath"| P_LAUNCH
```
Sources: `[docs/advanced-usage.md:105-127]()`

### Key Parameters in Configuration
The following arguments are parsed and used to control browser behavior:
- `headless`: Boolean flag to run Chrome without a GUI.
- `userDataDir`: Path to persistent Chrome profile [`[docs/advanced-usage.md:31-37]()`].
- `channel`: Supports release channels like `stable`, `beta`, `dev`, and `canary` [`[docs/advanced-usage.md:39-40]()`].

Sources: `[docs/advanced-usage.md:31-40]()`

---

## Passing CLI Flags in Configuration

Any supported flag can be added to the `args` array in your client configuration.

| Flag | Type | Description |
| :--- | :--- | :--- |
| `--autoConnect` | boolean | Automatically connects to a local Chrome (v144+) [`[docs/advanced-usage.md:71-72]()`]. |
| `--browser-url` | string | Connects to a browser via HTTP remote debugging URL [`[docs/advanced-usage.md:107-113]()`]. |
| `--ws-endpoint` | string | Connects to a browser via WebSocket URL. |
| `--headless` | boolean | Runs Chrome in headless mode. |
| `--slim` | boolean | Enables a reduced toolset for basic tasks. |
| `--no-usage-statistics` | boolean | Opt-out of usage statistics collection. |
| `--memoryDebugging` | boolean | Enables memory analysis tools. |
| `--category-extensions`| boolean | Enables extension management tools. |

**Example with multiple flags:**
```json
"args": [
  "-y", 
  "chrome-devtools-mcp@latest", 
  "--headless", 
  "--no-usage-statistics",
  "--channel=canary",
  "--memoryDebugging"
]
```
Sources: `[docs/advanced-usage.md:71-113]()`

---

## Usage Statistics and Privacy
Telemetry collection operates by default to gather tool invocation metrics. To disable telemetry, use the `--no-usage-statistics` flag or set environment variables accordingly.

Sources: `[src/version.ts:1-10]()`

---

# Page: Connection Modes

# Connection Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [src/BrowserManager.ts](src/BrowserManager.ts)
- [src/config/browser-options.ts](src/config/browser-options.ts)
- [src/config/category-options.ts](src/config/category-options.ts)
- [src/config/mcp-options.ts](src/config/mcp-options.ts)
- [src/daemon/client.ts](src/daemon/client.ts)
- [src/daemon/types.ts](src/daemon/types.ts)
- [src/telemetry/flag_usage_metrics.json](src/telemetry/flag_usage_metrics.json)
- [tests/browser.test.ts](tests/browser.test.ts)
- [tests/cli.test.ts](tests/cli.test.ts)
- [tests/daemon/client.test.ts](tests/daemon/client.test.ts)

</details>



This page describes every way that `chrome-devtools-mcp` can connect to or launch a Chrome browser, along with the CLI flags that control each mode. It covers the decision logic and lifecycle management handled by `BrowserManager` [src/BrowserManager.ts:33-50](), and the flag definitions in [src/config/browser-options.ts:9-123]().

For the complete list of all CLI flags including non-connection flags, see the [Configuration System](#5). For how the browser connection fits into the overall startup sequence, see [Application Entry Points](#3.2) and [Browser Connection and Management](#3.5).

---

## Overview of Modes

At a high level there are two top-level strategies for operating with Chrome:

1. **Connect to an existing Chrome instance:** Chrome must already be running with remote debugging enabled.
2. **Launch a new Chrome instance:** `chrome-devtools-mcp` starts Chrome itself via Puppeteer.

The `BrowserManager` class orchestrates these strategies based on which configuration options and CLI flags are passed [src/BrowserManager.ts:33-50]().

**High-level decision diagram for connection modes:**

```mermaid
flowchart TD
    start["BrowserManager.ensureBrowser (src/BrowserManager.ts:119-132)"]
    start --> hasConnect{"Connect options set?\n(autoConnect, browserUrl, wsEndpoint)"}
    hasConnect -- "yes" --> connectBranch["Connect via Puppeteer\n(src/BrowserManager.ts:125)"]
    hasConnect -- "no" --> launchBranch["Launch new Chrome via Puppeteer\n(src/BrowserManager.ts:155)"]
    launchBranch --> hasExec{"--executablePath?"}
    hasExec -- "yes" --> customExec["puppeteer.launch\nexecutablePath (src/config/browser-options.ts:84-88)"]
    hasExec -- "no" --> channelLaunch["puppeteer.launch\nchannel (stable/beta/dev/canary) (src/config/browser-options.ts:100-106)"]
```

Sources: [src/BrowserManager.ts:33-170](), [src/config/browser-options.ts:9-123]()

---

## Connecting to an Existing Chrome Instance

The connection to an already running Chrome instance is managed by `BrowserManager` [src/BrowserManager.ts:33-50](). It maintains a cached singleton browser instance and guards concurrent initialization attempts using a mutex [src/BrowserManager.ts:37-38]().

### `--autoConnect` (Chrome 144+)

- **Flag:** `--autoConnect` / `--auto-connect`  
- **Type:** boolean  
- **Default:** `false` [src/config/browser-options.ts:10-15]()

This mode automatically connects to a Chrome instance the user is already running, leveraging the `DevToolsActivePort` file that Chrome writes inside its user data directory. This file contains the remote debugging port and WebSocket path.

**Prerequisites:**
1. Chrome must be version 144 or newer.
2. Remote debugging must be enabled via the URL `chrome://inspect/#remote-debugging`.
3. The user needs to click **Allow** in the Chrome permission dialog when the MCP server tries to connect.

Sources: [src/config/browser-options.ts:10-15](), [tests/browser.test.ts:125-150]()

---

### `--browserUrl` (HTTP endpoint)

- **Flag:** `--browserUrl` / `--browser-url` / `-u`  
- **Type:** string  
- **Example:** `http://127.0.0.1:9222` [src/config/browser-options.ts:16-32]()

This connects to a running Chrome that exposes a remote debugging endpoint over HTTP. Coercion logic in `browserOptions` validates that the provided string is a valid URL before passing it to Puppeteer as `browserURL` [src/config/browser-options.ts:21-31]().

Sources: [src/config/browser-options.ts:16-32](), [tests/browser.test.ts:125-150]()

---

### `--wsEndpoint` and `--wsHeaders` (WebSocket endpoint)

- **Flag:** `--wsEndpoint` / `--ws-endpoint` / `-w`  
- **Type:** string  
- **Example:** `ws://127.0.0.1:9222/devtools/browser/<id>` [src/config/browser-options.ts:33-57]()

Allows connecting directly to a Chrome remote debugging WebSocket URL, validating that the protocol is `ws:` or `wss:` [src/config/browser-options.ts:43-48]().

- **Companion Flag:** `--wsHeaders` / `--ws-headers` [src/config/browser-options.ts:58-78]()
- Parses custom JSON headers for the WebSocket upgrade handshake [src/config/browser-options.ts:66-71](). Only functions when `--wsEndpoint` is specified [src/config/browser-options.ts:60]().

Sources: [src/config/browser-options.ts:33-78]()

---

## Launching a New Chrome Instance

If no external connection flags are provided, `BrowserManager` launches a new browser instance [src/BrowserManager.ts:154-156](). 

### Key Launch Parameters

| Flag | Type | Default | Description |
| --- | --- | --- | --- |
| `--headless` | boolean | `false` | Run Chrome in headless mode [src/config/browser-options.ts:79-83]() |
| `--channel` | string | `stable` | Chrome release channel (`canary`, `dev`, `beta`, `stable`) [src/config/browser-options.ts:100-106]() |
| `--executablePath` | string | `undefined` | Custom path to Chrome executable [src/config/browser-options.ts:84-88]() |
| `--userDataDir` | string | `undefined` | Custom profile directory path [src/config/browser-options.ts:95-99]() |
| `--isolated` | boolean | `false` | Use a temporary, auto-cleaned profile directory [src/config/browser-options.ts:89-94]() |
| `--proxyServer` | string | `undefined` | Proxy server configuration passed to Chrome [src/config/browser-options.ts:107-110]() |

Sources: [src/config/browser-options.ts:9-123]()

### Sandbox Error Handling for Root Users

When launching Chrome on Linux as the `root` user, Chrome refuses to start unless `--no-sandbox` is passed. `BrowserManager` includes a specialized static helper `rootSandboxLaunchError()` that intercepts this failure and provides diagnostic instructions [src/BrowserManager.ts:91-117]().

Sources: [src/BrowserManager.ts:91-117]()

---

## Summary Table Comparing Connection Modes

| Mode | Requires Running Chrome | Profile Persistence | Key Configuration Option |
| --- | --- | --- | --- |
| `--autoConnect` | Yes | Chrome-managed profile | `--autoConnect` [src/config/browser-options.ts:10-15]() |
| `--browserUrl` | Yes | External profile | `--browserUrl` [src/config/browser-options.ts:16-32]() |
| `--wsEndpoint` | Yes | External profile | `--wsEndpoint` [src/config/browser-options.ts:33-57]() |
| Launch (Default) | No | Persistent user data dir | `--channel` [src/config/browser-options.ts:100-106]() |
| Launch (`--isolated`) | No | Temporary / auto-cleanup | `--isolated` [src/config/browser-options.ts:89-94]() |
| Custom Executable | No | Configurable | `--executablePath` [src/config/browser-options.ts:84-88]() |

Sources: [src/config/browser-options.ts:9-123](), [src/BrowserManager.ts:33-170]()

---

## Concept to Code Entity Diagrams

### Natural Language "Connection Modes" to Core Code Entities

```mermaid
graph TD
    AutoConnect["--autoConnect"] --> BM[BrowserManager]
    BrowserUrl["--browserUrl"] --> BM
    WsEndpoint["--wsEndpoint"] --> BM
    ChannelLaunch["--channel / launch new Chrome"] --> BM
    ExecPath["--executablePath"] --> BM

    BM -->|calls| pptrConnect[puppeteer.connect]
    BM -->|calls| pptrLaunch[puppeteer.launch]
```

Sources: [src/BrowserManager.ts:33-170](), [src/config/browser-options.ts:9-123]()

### Browser Connection Lifecycle in `BrowserManager`

```mermaid
sequenceDiagram
    participant Caller as "ToolHandler / Server Startup"
    participant Manager as "BrowserManager"
    participant Mutex as "Mutex (src/BrowserManager.ts:37)"
    participant Puppeteer as "puppeteer"

    Caller->>Manager: "ensureBrowser()"
    Manager->>Mutex: "acquire()"
    Mutex-->>Manager: "lock granted"
    Manager->>Manager: "Check if #browser?.connected"
    alt Not Connected
        Manager->>Puppeteer: "launch() or connect()"
        Puppeteer-->>Manager: "Browser instance"
    end
    Manager-->>Caller: "Resolved Browser"
```

Sources: [src/BrowserManager.ts:37-38](), [src/BrowserManager.ts:119-170]()

---

# Page: Command-Line Client (chrome-devtools CLI)

# Command-Line Client (chrome-devtools CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [skills/chrome-devtools-cli/SKILL.md](skills/chrome-devtools-cli/SKILL.md)
- [skills/chrome-devtools/SKILL.md](skills/chrome-devtools/SKILL.md)
- [skills/cookie-debugging/SKILL.md](skills/cookie-debugging/SKILL.md)
- [skills/troubleshooting/SKILL.md](skills/troubleshooting/SKILL.md)
- [src/bin/chrome-devtools.ts](src/bin/chrome-devtools.ts)
- [src/config/cli-commands.ts](src/config/cli-commands.ts)
- [src/config/cli-options.ts](src/config/cli-options.ts)
- [src/tools/css.ts](src/tools/css.ts)
- [tests/e2e/chrome-devtools-start-stop.test.ts](tests/e2e/chrome-devtools-start-stop.test.ts)
- [tests/tools/css.test.ts](tests/tools/css.test.ts)

</details>



The `chrome-devtools` command-line interface (CLI) provides a direct terminal entry point into the browser automation, debugging, and inspection capabilities of `chrome-devtools-mcp`. This page details the internal architecture, schema generation, argument mapping, implicit daemon lifecycle, and output serialization used by the CLI binary.

---

## Purpose and Scope

The `chrome-devtools` CLI binary (`[src/bin/chrome-devtools.ts]()`) acts as a client wrapper over the background MCP daemon (`[src/daemon/client.ts]()`). Its primary responsibilities include:
- Generating dynamic command definitions from MCP tool schemas (`[src/config/cli-options.ts]()`).
- Mapping required tool arguments to positional CLI parameters and optional arguments to flags (`[src/config/cli-commands.ts]()`).
- Managing implicit background daemon startup, health checks, and session scoping.
- Serializing tool results into human-readable Markdown or machine-readable JSON formats (`[docs/cli.md]()`).

Sources: `[src/bin/chrome-devtools.ts:1-44]()`, `[src/config/cli-options.ts:1-28]()`, `[src/config/cli-commands.ts:1-43]()`, `[docs/cli.md:1-45]()`

---

## 1. CLI Binary Entry Point and Yargs Configuration

The CLI binary is initialized via `[src/bin/chrome-devtools.ts]()`, setting the process title to `chrome-devtools` and parsing inputs using `yargs` wrapped around `hideBin(process.argv)` (`[src/bin/chrome-devtools.ts:9-60]()`).

```mermaid
graph TD
  A["Process CLI Invocation\nprocess.argv"] --> B["hideBin()\n[src/bin/chrome-devtools.ts:60]"]
  B --> C["yargs Instance\n[src/bin/chrome-devtools.ts:60]"]
  C --> D{"Command Type"}
  D -->|Built-in| E["start / status / stop\n[src/bin/chrome-devtools.ts:121-186]"]
  D -->|Tool Command| F["Dynamic Command Iteration\n[src/bin/chrome-devtools.ts:188-210]"]
  E --> G["ConfigParser Validation\n[src/bin/chrome-devtools.ts:48]"]
  G --> H["startDaemon() / sendCommand()\n[src/daemon/client.ts]"]
  F --> I["Daemon IPC Proxy\n[src/daemon/client.ts]"]

  subgraph "Code Entity Space"
    C
    E
    F
    G
    H
    I
  end

  subgraph "Natural Language Space"
    A
    D
  end
```
*Figure 1: Bridge from CLI command execution to daemon IPC proxying.*

Sources: `[src/bin/chrome-devtools.ts:9-60]`, `[src/bin/chrome-devtools.ts:121-186]`, `[src/bin/chrome-devtools.ts:188-210]`

---

## 2. Command Syntax and Tool Schema Generation

The CLI commands are dynamically registered by iterating over the auto-generated `commands` dictionary defined in `[src/config/cli-options.ts]()`. Each tool's arguments are parsed to generate yargs positional arguments and option flags via `buildCommand` in `[src/config/cli-commands.ts]()`.

```mermaid
graph TD
  A["commands Object\n[src/config/cli-options.ts:29]"] --> B["buildCommand()\n[src/config/cli-commands.ts:26]"]
  B --> C{"Argument Property"}
  C -->|arg.required === true| D["Positional Argument\n<name> or <name..>"]
  C -->|isOptionalPositionalArg() === true| E["Optional Positional\n[name]"]
  C -->|Default / Optional| F["Optional Flag\n[--name]"]
  D --> G["yargs Command Definition\n[src/bin/chrome-devtools.ts:192]"]
  E --> G
  F --> G

  subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
    G
  end
```
*Figure 2: Command syntax generation pipeline translating tool schemas into yargs bindings.*

### Positional vs Flag Argument Rules
- **Required Parameters**: Must be passed as positional arguments without preceding double-dash flags. For example, `chrome-devtools click <pageId> <uid>` (`[src/bin/chrome-devtools.ts:95-99]()`, `[docs/cli.md:55-56]()`).
- **Optional Parameters**: Passed as double-dash options (e.g., `--dblClick true`), except for a restricted set of optional positional parameters defined in `OPTIONAL_POSITIONAL_ARGS` (`[src/config/cli-commands.ts:9-16]`, `[src/bin/chrome-devtools.ts:105]`).
- **Page-Scoped Routing**: Tools that operate on a page require `<pageId>` as their first positional argument (`[docs/cli.md:55]()`).

Sources: `[src/config/cli-options.ts:1-28]()`, `[src/config/cli-commands.ts:1-43]`, `[src/bin/chrome-devtools.ts:92-114]`

---

## 3. Implicit Daemon Lifecycle & Session Management

The CLI communicates with a background daemon running over Unix sockets (Linux/macOS) or named pipes (Windows). When a tool command is executed, the client checks if the daemon is active; if not, it implicitly starts the server (`[docs/cli.md:26-29]()`).

### Daemon Management Commands
- `chrome-devtools start`: Explicitly starts or restarts the `chrome-devtools-mcp` server daemon with specified CLI options (`[src/bin/chrome-devtools.ts:121-137]()`).
- `chrome-devtools status`: Inspects process running state, PID, socket path, start date, and version compatibility (`[src/bin/chrome-devtools.ts:139-172]()`).
- `chrome-devtools stop`: Terminates the background daemon associated with the current session ID (`[src/bin/chrome-devtools.ts:174-186]()`).

Session scoping is controlled via the `sessionId` option, defaulting to `process.env.CD4A_INTERNAL_DAEMON_SESSION_ID` or an empty string (`[src/bin/chrome-devtools.ts:68-77]()`).

Sources: `[src/bin/chrome-devtools.ts:121-186]`, `[docs/cli.md:26-44]`

---

## 4. Output Formats and Agent Guidance Error Handling

CLI responses default to human-readable Markdown text (`--output-format=md`), but can be toggled to raw structured JSON using `--output-format=json` (`[docs/cli.md:98-104]()`).

### Error Handling & Agent Guidance
When yargs validation fails due to incorrect argument counts or unknown arguments, the `.fail()` callback intercepts the error (`[src/bin/chrome-devtools.ts:83-119]()`). If missing arguments or parsing mismatches are detected, it outputs structured diagnostic advice for AI agents and developers, demonstrating incorrect versus correct positional argument usage:

```
=========================================
💡 TIP FOR AI AGENT / DEVELOPER:
In the `chrome-devtools` CLI:
1. Required parameters MUST be passed as positional arguments (without flags).
   - INCORRECT: chrome-devtools click --pageId 1 --uid "1_2"
   - CORRECT:   chrome-devtools click 1 "1_2"
2. Optional parameters are passed as double-dash options/flags...
=========================================
```
(`[src/bin/chrome-devtools.ts:91-114]()`)

Sources: `[src/bin/chrome-devtools.ts:83-119]`, `[docs/cli.md:98-105]`

---

# Page: Architecture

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

# Page: System Overview

# System Overview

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



## Purpose and Scope

This document provides a comprehensive architectural overview of the `chrome-devtools-mcp` codebase. It details the end-to-end life cycle of a tool call—tracing execution from binary entry points, configuration parsing, MCP server initialization, tool handling, state management via `McpContext` and `McpPage`, data collectors, formatters, and finally serialization into an `McpResponse`. It also outlines the foundational engineering design principles governing the system.

Sources: [src/index.ts:58-172](), [src/ToolHandler.ts:177-204](), [src/McpContext.ts:88-144](), [src/McpResponse.ts:88-161]()

## Design Principles

The architecture is driven by several core design principles documented in `docs/design-principles.md` to ensure predictable performance, secure execution, and effective human-agent collaboration:

*   **Agent-Agnostic API**: Adheres to the open Model Context Protocol (MCP) standard to avoid lock-in with specific language models or proprietary clients [docs/design-principles.md:6-6]().
*   **Token-Optimized**: Returns concise semantic summaries (e.g., LCP metrics) rather than verbose, raw JSON payloads. Files or URIs are utilized for heavy assets [docs/design-principles.md:7-7]().
*   **Small, Deterministic Blocks**: Exposes granular, composable tools (such as `click` or `take_screenshot`) rather than opaque macro buttons [docs/design-principles.md:8-8]().
*   **Self-Healing Errors**: Emits actionable error messages containing context and recommended remediation steps [docs/design-principles.md:9-9]().
*   **Human-Agent Collaboration**: Outputs are structured for machine parsing while remaining human-readable [docs/design-principles.md:10-10]().
*   **Progressive Complexity**: Keeps tools straightforward by default while offering advanced, optional parameters for power users [docs/design-principles.md:11-11]().
*   **Reference over Value**: Returns file paths or resource URIs for heavy objects (like memory dumps, traces, or screenshots) instead of embedding raw data streams [docs/design-principles.md:12-12]().

Sources: [docs/design-principles.md:1-12]()

## End-to-End Tool Call Pipeline

When an AI client invokes a tool, the request flows through a strict sequential pipeline from the transport layer down to the browser bindings and back up as a serialized response. 

### Pipeline Flow Narrative

1. **Binary Entrypoint & Configuration**: The process starts via executable entry points (`src/bin/chrome-devtools-mcp.ts` or the CLI daemon), which instantiate `ConfigParser` to evaluate command-line arguments, environment variables, and configuration files.
2. **MCP Server & Tool Registration**: `McpServer` (`src/index.ts`) initializes the underlying SDK server (`SdkMcpServer`), registers available tools from `createTools()`, negotiates client capabilities (such as filesystem roots), and wires up telemetry via `ClearcutLogger` [src/index.ts:73-131]().
3. **Tool Dispatch & Mutex Serialization**: When a tool call request hits `McpServer.callTool()`, it looks up the corresponding `ToolHandler` (`src/ToolHandler.ts`). The handler validates arguments against Zod schemas and executes the request under a mutual exclusion lock (`#toolMutex`) to prevent race conditions on browser state [src/index.ts:137-172]().
4. **Context & Page Resolution**: `ToolHandler` retrieves or initializes an `McpContext` instance (`src/McpContext.ts`), resolving target pages (via `pageId` or the currently selected page wrapper, `McpPage`) [src/McpContext.ts:88-144]().
5. **Data Collection & Tool Execution**: The tool's handler function executes against the browser instance, interacting with Puppeteer elements and background collectors (such as console or network collectors).
6. **Formatting & Response Serialization**: Results are fed into an `McpResponse` instance (`src/McpResponse.ts`), which delegates token optimization, accessibility snapshot generation, and domain-specific formatting (e.g., `ConsoleFormatter`, `NetworkFormatter`, `CssFormatter`) before returning the final `CallToolResult` to the MCP client [src/McpResponse.ts:88-161]().

Sources: [src/index.ts:73-189](), [src/ToolHandler.ts:177-204](), [src/McpContext.ts:88-144](), [src/McpResponse.ts:88-161]()

### End-to-End Execution Diagram

Title: "End-to-End Tool Call Sequence and Component Interaction"

```mermaid
sequenceDiagram
    participant Client as "AI Client / Agent"
    participant Server as "McpServer [src/index.ts]"
    participant Handler as "ToolHandler [src/ToolHandler.ts]"
    participant Context as "McpContext [src/McpContext.ts]"
    participant ToolDef as "ToolDefinition [src/tools/ToolDefinition.ts]"
    participant Response as "McpResponse [src/McpResponse.ts]"

    Client->>Server: "callTool(name, args)"
    Server->>Handler: "handle(args)"
    activate Handler
    Handler->>Handler: "Zod Schema Validation"
    Handler->>Context: "await getContext()"
    Context-->>Handler: "McpContext instance"
    Handler->>Response: "new McpResponse(args)"
    Handler->>ToolDef: "handler(request, response, context)"
    activate ToolDef
    ToolDef->>Context: "CDP / Puppeteer Actions"
    ToolDef->>Response: "appendResponseLine() / includeSnapshot()"
    ToolDef-->>Handler: "void"
    deactivate ToolDef
    Handler->>Response: "Format & Serialize Data"
    Response-->>Handler: "CallToolResult"
    deactivate Handler
    Handler-->>Server: "CallToolResult"
    Server-->>Client: "JSON-RPC Response"
```

Sources: [src/index.ts:137-172](), [src/ToolHandler.ts:177-204](), [src/McpContext.ts:88-144](), [src/McpResponse.ts:88-161]()

## System Architecture and Code Mapping

The following diagram bridges the high-level natural language concepts to their concrete code entities within the repository.

Title: "System Component Map: Natural Language to Code Entity Space"

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        AIClient["AI Coding Assistant"]
        Server["MCP Server Core"]
        Validation["Tool Execution & Validation"]
        StateMgr["State & Context Manager"]
        PageWrap["Page & Worker Wrappers"]
        Formatting["Formatting & Serialization"]
    end

    subgraph CodeSpace["Code Entity Space"]
        SdkServer["SdkMcpServer [src/index.ts]"]
        McpServerClass["McpServer [src/index.ts]"]
        ToolHandlerClass["ToolHandler [src/ToolHandler.ts]"]
        ZodSchema["registeredInputSchema [src/ToolHandler.ts]"]
        McpContextClass["McpContext [src/McpContext.ts]"]
        McpPageClass["McpPage [src/McpPage.ts]"]
        McpWorkerClass["McpWorker [src/McpWorker.ts]"]
        McpResponseClass["McpResponse [src/McpResponse.ts]"]
        Formatters["Formatters [src/formatters/]"]
    end

    AIClient --> SdkServer
    SdkServer --> McpServerClass
    McpServerClass --> ToolHandlerClass
    ToolHandlerClass --> ZodSchema
    ToolHandlerClass --> McpContextClass
    McpContextClass --> McpPageClass
    McpContextClass --> McpWorkerClass
    ToolHandlerClass --> McpResponseClass
    McpResponseClass --> Formatters
```

Sources: [src/index.ts:58-131](), [src/ToolHandler.ts:177-204](), [src/McpContext.ts:88-144](), [src/McpResponse.ts:88-161]()

## Core Subsystem Components

### McpServer

Defined in `src/index.ts`, `McpServer` acts as the primary container for the Model Context Protocol server instance. It configures connection handlers, initializes logging via `ClearcutLogger`, sets up the SDK's `SdkMcpServer`, and coordinates tool registration based on active command-line flags and running modes [src/index.ts:58-131]().

Sources: [src/index.ts:58-131]()

### ToolHandler

The `ToolHandler` class (`src/ToolHandler.ts`) bridges incoming tool execution requests with specific `ToolDefinition` objects. It is responsible for:
* Enforcing timeout boundaries via `TOOL_CALL_TIMEOUT_MS` [src/ToolHandler.ts:40-40]().
* Validating tool availability based on configuration flags and operational mode [src/ToolHandler.ts:56-91]().
* Running file and path security checks (`validateToolFiles`) [src/ToolHandler.ts:146-175]().
* Managing single-threaded execution using a mutex to prevent race conditions during browser state modifications [src/index.ts:70-70]().

Sources: [src/ToolHandler.ts:40-204]()

### McpContext and McpPage

`McpContext` (`src/McpContext.ts`) serves as the central state coordinator for all browser interactions. It manages open browser targets, maps isolated browser contexts, handles path security checks, and oversees background collectors like `ServiceWorkerConsoleCollector` [src/McpContext.ts:88-144](). Each open tab or target is wrapped by `McpPage` (`src/McpPage.ts`), which provides higher-level abstractions over Puppeteer's `Page` objects (such as UID resolution and emulation states).

Sources: [src/McpContext.ts:88-144](), [src/McpPage.ts:1-50]()

### McpResponse and Formatters

`McpResponse` (`src/McpResponse.ts`) implements the `Response` interface and gathers asynchronous output data during tool execution [src/McpResponse.ts:88-161](). It aggregates text output lines, accessibility snapshots, network request summaries, console logs, and memory heap profiles, translating raw CDP structures into token-optimized strings via dedicated formatters (`SnapshotFormatter`, `ConsoleFormatter`, `NetworkFormatter`, `CssFormatter`, etc.).

Sources: [src/McpResponse.ts:88-161]()

---

# Page: Application Entry Points

# Application Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [scripts/test.js](scripts/test.js)
- [src/bin/chrome-devtools-mcp-main.ts](src/bin/chrome-devtools-mcp-main.ts)
- [src/bin/chrome-devtools-mcp.ts](src/bin/chrome-devtools-mcp.ts)
- [src/config/ConfigLocator.ts](src/config/ConfigLocator.ts)
- [src/config/ConfigParser.ts](src/config/ConfigParser.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/config/ConfigLocator.test.ts](tests/config/ConfigLocator.test.ts)
- [tests/config/mcp-options.test.ts](tests/config/mcp-options.test.ts)
- [tests/roots.test.ts](tests/roots.test.ts)
- [tests/utils/files.test.ts](tests/utils/files.test.ts)
- [tests/utils/logger.test.ts](tests/utils/logger.test.ts)

</details>



This section covers the entry point execution layer of `chrome-devtools-mcp`, detailing process initialization, binary execution flows, environment setup, argument parsing via `ConfigParser`, logging mechanisms, update checks, and lifecycle/signal management.

---

## Overview and Scope

The server and CLI utilities expose multiple entry points under `src/bin/`:
- `src/bin/chrome-devtools-mcp.ts` and `src/bin/chrome-devtools-mcp-main.ts`: The main MCP server entry points handling process startup, configuration loading, update checking, and stdio transport connection [src/bin/chrome-devtools-mcp-main.ts:1-90]().
- `src/bin/chrome-devtools.ts`: The standalone command-line interface (CLI) entry point.
- `src/utils/logger.ts`: The logging subsystem managing file streams, debug namespaces, and log sanitization [src/utils/logger.ts:1-83]().

---

## Server Initialization Sequence (`chrome-devtools-mcp-main.ts`)

The execution sequence begins when an MCP client spawns the `chrome-devtools-mcp` binary. The script performs sequential initialization steps before binding the stdio transport.

### Natural Language to Code Entity Space: Startup Flow

The following diagram bridges the high-level startup description to specific files, classes, and methods involved in booting the server:

```mermaid
flowchart TD
    subgraph "Execution Binary"
        EntryPoint["chrome-devtools-mcp-main.ts"]
    end

    subgraph "Configuration & Updates"
        CheckUpdates["checkForUpdates()<br/>src/utils/check-for-updates.ts"]
        Parser["ConfigParser<br/>src/config/ConfigParser.ts"]
    end

    subgraph "Subsystem Managers"
        Logger["saveLogsToFile()<br/>src/utils/logger.ts"]
        BrowserMgr["BrowserManager<br/>src/BrowserManager.ts"]
        McpServerFactory["McpServer.from()<br/>src/index.ts"]
    end

    subgraph "Transport & Telemetry"
        Transport["StdioServerTransport<br/>src/third_party/index.js"]
        Clearcut["ClearcutLogger<br/>src/telemetry/ClearcutLogger.ts"]
    end

    EntryPoint --> CheckUpdates
    EntryPoint --> Parser
    Parser -->|args| Logger
    Parser -->|args| BrowserMgr
    Parser -->|args| McpServerFactory
    BrowserMgr --> McpServerFactory
    McpServerFactory --> Transport
    McpServerFactory --> Clearcut
```

Sources: [src/bin/chrome-devtools-mcp-main.ts:1-90](), [src/config/ConfigParser.ts:41-56](), [src/utils/logger.ts:18-27]()

### Startup Flow Details

1. **Update Check**: The process first invokes `checkForUpdates()` to check for newer package versions on the npm registry [src/bin/chrome-devtools-mcp-main.ts:24-26]().
2. **Configuration Parsing**: A `ConfigParser` instance is instantiated using the current package `VERSION`, parsing arguments from `process.argv` and environment variables [src/bin/chrome-devtools-mcp-main.ts:28-29]().
3. **File Logging Setup**: If `args.logFile` is configured, `saveLogsToFile(args.logFile)` initializes an append-only file stream [src/bin/chrome-devtools-mcp-main.ts:31](), [src/utils/logger.ts:18-19]().
4. **Error Boundaries**: Unhandled promise rejections are intercepted via `setupUnhandledRejectionHandler()` to log the failure and cleanly terminate the process [src/bin/chrome-devtools-mcp-main.ts:33-35]().
5. **Browser & Server Instantiation**: `BrowserManager` is created with the parsed arguments [src/bin/chrome-devtools-mcp-main.ts:38-40](), followed by asynchronous factory creation of the `McpServer` [src/bin/chrome-devtools-mcp-main.ts:41-43]().
6. **Transport Binding**: Upon resolving the server promise, an instance of `StdioServerTransport` is connected to the server [src/bin/chrome-devtools-mcp-main.ts:84-86]().
7. **Telemetry Reporting**: Server start telemetry and flag usage metrics are recorded via `ClearcutLogger` [src/bin/chrome-devtools-mcp-main.ts:89-90]().

Sources: [src/bin/chrome-devtools-mcp-main.ts:1-90]()

---

## Configuration Processing via `ConfigParser`

Arguments are processed through `ConfigParser` in `src/config/ConfigParser.ts`. The parser handles CLI flag parsing, configuration file discovery via `ConfigLocator`, conflict validation, and defaulting.

- **CLI Parsing (`parseCliArgs`)**: Parses raw arguments using `yargs` while stripping out positional parameters and default assignments [src/config/ConfigParser.ts:79-84]().
- **Config File Parsing (`parseConfigFile`)**: Reads JSON-based configuration files (`cd4a.config.json`), validating them against known options and rejecting unknown keys [src/config/ConfigParser.ts:90-113]().
- **Conflict Validation (`validateConflicts`)**: Iterates through `CONFLICTING_ARGS` groups to reject mutually exclusive options (such as specifying both `browserUrl` and `channel`) [src/config/ConfigParser.ts:129-145]().
- **Implications (`validateImplications`)**: Ensures required dependent flags are present when conditional flags are enabled [src/config/ConfigParser.ts:147-159]().
- **Default Application (`applyDefaults`)**: Fills in missing parameters based on whether `--viaCli` mode is active [src/config/ConfigParser.ts:166-208]().

Sources: [src/config/ConfigParser.ts:41-208](), [tests/config/mcp-options.test.ts:18-200]()

---

## Logging System (`src/utils/logger.ts`)

The logging architecture routes debug logs either to `util.debuglog` or to a persistent file stream when `--logFile` is provided [src/utils/logger.ts:1-83]().

### Natural Language to Code Entity Space: Logging Architecture

The diagram below connects logging requirements to the concrete implementation functions in `src/utils/logger.ts`:

```mermaid
flowchart TD
    subgraph "Logging Invocation"
        LogCall["logger(...)<br/>src/utils/logger.ts"]
        PuppeteerLog["puppeteerLogger(prefix)<br/>src/utils/logger.ts"]
    end

    subgraph "Stream Routing"
        CheckStream{"logFileStream<br/>defined?"}
        FileStream["WriteStream<br/>saveLogsToFile()"]
        DebugLog["util.debuglog('mcp:log')"]
    end

    subgraph "Sanitization"
        Sanitizer["escapeForLog()<br/>Escapes control chars / U+2028"]
    end

    LogCall --> CheckStream
    PuppeteerLog --> CheckStream
    CheckStream -->|Yes| FileStream
    CheckStream -->|No| DebugLog
    LogCall --> Sanitizer
```

Sources: [src/utils/logger.ts:18-83]()

### Key Logging Functions

- **`saveLogsToFile(fileName)`**: Creates an `a+` write stream for file logging and registers an error handler that logs failures and exits the process [src/utils/logger.ts:18-27]().
- **`flushLogs(logFile, timeoutMs)`**: Gracefully ends the log write stream, returning a promise resolved upon flush completion or rejected after `timeoutMs` [src/utils/logger.ts:29-40]().
- **`escapeForLog(value)`**: Encodes a string literal for safe inclusion in single-line logs, escaping DEL, C1 control characters, and line separators (`U+2028`, `U+2029`) [src/utils/logger.ts:42-53]().
- **`logger`**: The default logging export that formats and writes output with an ISO timestamp and the `mcp:log` debug namespace [src/utils/logger.ts:55-63]().
- **`puppeteerLogger(prefix)`**: Generates scoped logger functions for Puppeteer diagnostics based on `util.debuglog` or the active log file stream [src/utils/logger.ts:65-83]().

Sources: [src/utils/logger.ts:1-83](), [tests/utils/logger.test.ts:1-95]()

---

## Lifecycle and Graceful Shutdown

To prevent orphaned Chrome subprocesses from keeping the Node event loop alive, the server listens for transport termination and standard operating system signals [src/bin/chrome-devtools-mcp-main.ts:45-82]().

- **Stdin Termination**: Listens to `stdin` `end` and `close` events, representing the MCP client closing the standard transport pipe [src/bin/chrome-devtools-mcp-main.ts:68-73]().
- **Signal Interception**: Intercepts `SIGTERM`, `SIGINT`, and `SIGHUP` to trigger orderly teardown [src/bin/chrome-devtools-mcp-main.ts:74-82]().
- **Shutdown Guard & Timeout Backstop**: 
  - `shuttingDown` flag prevents re-entrant shutdown calls [src/bin/chrome-devtools-mcp-main.ts:49-54]().
  - A 5-second `setTimeout` backstop calls `process.exit(0)` if browser teardown hangs (e.g., due to slow `beforeunload` handlers or unresponsive browser targets) [src/bin/chrome-devtools-mcp-main.ts:60-63]().

Sources: [src/bin/chrome-devtools-mcp-main.ts:45-83]()

---

# Page: MCP Server Implementation

# MCP Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/update_metrics.ts](scripts/update_metrics.ts)
- [src/ToolHandler.ts](src/ToolHandler.ts)
- [src/index.ts](src/index.ts)
- [src/tools/tools.ts](src/tools/tools.ts)
- [tests/McpServer.test.ts](tests/McpServer.test.ts)
- [tests/ToolHandler.test.ts](tests/ToolHandler.test.ts)
- [tests/e2e/chrome-devtools-commands.test.ts](tests/e2e/chrome-devtools-commands.test.ts)

</details>



## Purpose and Scope

This page covers the core MCP server implementation residing in `src/index.ts` [src/index.ts:58](). It details how the `McpServer` class manages the MCP protocol layer, tool registration via `createTools` [src/index.ts:211](), client roots negotiation (`#updateRoots` and `oninitialized`) [src/index.ts:106](), transport connections [src/index.ts:133](), telemetry wiring via `ClearcutLogger` [src/index.ts:77](), and lifecycle management including cleanup and disposal [src/index.ts:177]().

---

## Architecture of `McpServer`

The central entry point for the MCP protocol server is the `McpServer` class in `src/index.ts` [src/index.ts:58](). It wraps an underlying `SdkMcpServer` from the Model Context Protocol SDK [src/index.ts:19]() and manages synchronization through a shared `Mutex` (`#toolMutex`) [src/index.ts:70]() to ensure tool calls do not conflict over browser state.

### Core Fields and Properties

| Property | Type | Description |
|---|---|---|
| `server` | `SdkMcpServer` | The underlying MCP SDK server instance configured with logging and tool capabilities [src/index.ts:59](), [src/index.ts:89](). |
| `#serverArgs` | `ParsedArguments` | Parsed configuration flags and arguments governing server behavior [src/index.ts:60](). |
| `#browserManager` | `BrowserManager` | Manager responsible for connecting to or launching the target browser instance [src/index.ts:61](). |
| `#context` | `McpContext` | Lazy-initialized browser session context wrapper [src/index.ts:62](). |
| `#lastClientRoots` | `Root[]` | Cached client filesystem/workspace roots across reconnects [src/index.ts:69](). |
| `#toolMutex` | `Mutex` | Mutex instance serializing incoming tool executions [src/index.ts:70](). |
| `#tools` | `Map<string, ToolEntry>` | Registry mapping tool names to their `ToolHandler` instances and metadata [src/index.ts:71](). |

Sources: [src/index.ts:58-71]()

---

## Server Initialization and Tool Registration

The server is constructed asynchronously using the static `McpServer.from()` factory method [src/index.ts:201](). This factory instantiates the class and invokes `#init()` [src/index.ts:206]().

```mermaid
flowchart TD
  start["McpServer.from()"] --> inst["new McpServer()"]
  inst --> telemetry["Initialize ClearcutLogger (if usageStatistics)"]
  inst --> sdkServer["Instantiate SdkMcpServer"]
  inst --> handlers["Register request & notification handlers"]
  inst --> initCall["server.#init()"]
  initCall --> createTools["createTools(this.#serverArgs)"]
  createTools --> modeCheck{"isAvailableInMode(tool)"}
  modeCheck -->|Yes| reg["#registerTool(tool)"]
  modeCheck -->|No| skip["Skip Tool"]
  reg --> loadIssues["loadIssueDescriptions()"]
  loadIssues --> done["Return McpServer instance"]
```
Sources: [src/index.ts:73-131](), [src/index.ts:201-218]()

### Tool Registration Process
During `#init()`, the server iterates over the array produced by `createTools(this.#serverArgs)` [src/index.ts:211](). Tools are filtered by mode (e.g., standard vs. `--slim` mode) via `isAvailableInMode()` [src/index.ts:213](). Valid tools are registered into the internal `#tools` map and exposed to the MCP SDK client [src/index.ts:211-215](). Finally, issue descriptions are loaded asynchronously [src/index.ts:217]().

Sources: [src/index.ts:211-218]()

---

## Client Roots Negotiation and Security

The MCP protocol supports workspace roots negotiation (`roots/list`), allowing clients to declare which directories an MCP server is permitted to read or write.

1. **Initialization Callback**: Upon client initialization (`oninitialized`), the server checks if the client advertises `roots` capabilities [src/index.ts:106-111]().
2. **Roots Sync**: If supported, `#updateRoots()` is invoked immediately, and a notification handler is registered for `notifications/roots/list_changed` to keep roots synchronized [src/index.ts:112-118]().
3. **Fallback Warning**: If the client does not negotiate roots and unrestricted paths are not explicitly enabled via `--allow-unrestricted-paths`, a warning is emitted to standard error restricting file-writing tools to the OS temp directory [src/index.ts:119-129]().

Sources: [src/index.ts:106-130]()

---

## Transport Connection and Lifecycle Management

`McpServer` exposes standard methods for connecting to transport layers, handling requests, and safely shutting down resources:

- **`connect(transport: Transport)`**: Delegates directly to the underlying `SdkMcpServer` connection routine [src/index.ts:133-135]().
- **`close()`**: Disposes the active `McpContext` safely, catching and logging any disposal errors, and subsequently settles promises to close both the `BrowserManager` and the MCP server instance [src/index.ts:177-189]().
- **Disposal Symbols**: Implements `[Symbol.dispose]` and `[Symbol.asyncDispose]` to support modern resource management patterns (`using` declarations) [src/index.ts:191-199]().

Sources: [src/index.ts:133-199]()

---

## Tool Dispatch and Input Validation

When an MCP client invokes a tool, `McpServer.callTool()` handles schema validation and execution routing [src/index.ts:137]().

```mermaid
sequenceDiagram
  participant client as "MCP Client"
  participant server as "McpServer.callTool()"
  participant handler as "ToolHandler"
  participant zod as "registeredInputSchema"
  participant exec as "ToolHandler.handle()"

  client->>server: "callTool(name, args)"
  server->>server: "Lookup tool by name in #tools"
  alt "Tool not found"
    server-->>client: "Return error: Tool not found"
  else "Tool found"
    server->>zod: "safeParseAsync(args)"
    alt "Validation failure"
      zod-->>server: "Validation Error"
      server-->>client: "Return validation error response"
    else "Validation success"
      zod-->>server: "Parsed Data"
      server->>handler: "handler.handle(parseResult.data)"
      handler-->>server: "CallToolResult"
      server-->>client: "Return CallToolResult"
    end
  end
```
Sources: [src/index.ts:137-172]()

1. **Lookup**: Retrieves the `ToolHandler` associated with the tool name from the `#tools` map [src/index.ts:141](). If missing, returns an error result [src/index.ts:143-152]().
2. **Schema Validation**: Evaluates incoming arguments against the tool's compiled Zod schema using `safeParseAsync` [src/index.ts:153-154](). Validation issues are formatted and returned to the client as an error result if parsing fails [src/index.ts:155-170]().
3. **Execution**: Delegates successful payloads to `toolHandler.handle()` [src/index.ts:171]().

Sources: [src/index.ts:137-172]()

---

## Telemetry Wiring

If usage statistics are enabled (`serverArgs.usageStatistics` is true), `McpServer` initializes the `ClearcutLogger` during its constructor execution [src/index.ts:77-87]() using `FilePersistence` and configuration arguments [src/index.ts:78-86](). Once the client initializes, the client name is retrieved from the MCP SDK session and registered with the logger via `ClearcutLogger.get()?.setClientName(clientName)` [src/index.ts:106-110]().

Sources: [src/index.ts:77-87](), [src/index.ts:106-110]()

---

## Natural Language to Code Mapping

The following diagram illustrates how high-level client interactions map to internal code structures within `McpServer` and its subsystems:

```mermaid
flowchart LR
  subgraph "NaturalLanguageSpace"
    NL1["'Initialize MCP Server'"]
    NL2["'Invoke Tool with Arguments'"]
    NL3["'Negotiate Workspace Roots'"]
    NL4["'Track Usage Telemetry'"]
  end

  subgraph "CodeEntitySpace"
    CE1["McpServer.from()"]
    CE2["McpServer.callTool()"]
    CE3["McpServer.#updateRoots()"]
    CE4["ClearcutLogger.initialize()"]
  end

  NL1 -.-> CE1
  NL2 -.-> CE2
  NL3 -.-> CE3
  NL4 -.-> CE4

  CE1 --> CE4
  CE2 --> CE3
```
Sources: [src/index.ts:73-131](), [src/index.ts:137-172](), [src/index.ts:201-208]()

---

# Page: Tool Execution Pipeline

# Tool Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/McpContext.ts](src/McpContext.ts)
- [src/McpResponse.ts](src/McpResponse.ts)
- [src/ToolHandler.ts](src/ToolHandler.ts)
- [src/index.ts](src/index.ts)
- [src/tools/ToolDefinition.ts](src/tools/ToolDefinition.ts)
- [src/tools/categories.ts](src/tools/categories.ts)
- [tests/ToolHandler.test.ts](tests/ToolHandler.test.ts)
- [tests/e2e/chrome-devtools-commands.test.ts](tests/e2e/chrome-devtools-commands.test.ts)
- [tests/tools/tools.test.ts](tests/tools/tools.test.ts)

</details>



## Purpose and Scope
This page details the implementation of the tool execution pipeline in `src/ToolHandler.ts`, covering Zod-based argument validation, mutex serialization, `TOOL_CALL_TIMEOUT_MS`, `verifyFilesSchema` path validation, page-scoped routing, error handling, and telemetry integration. It also covers tool definition abstractions (`defineTool`, `definePageTool`) in `src/tools/ToolDefinition.ts` and category metadata in `src/tools/categories.ts`.

---

## 1. Tool Definitions and Metadata (`ToolDefinition.ts`, `categories.ts`)

Tools are declared using typed interfaces and factory functions that enforce schemas, category annotations, and verification constraints.

### `ToolDefinition` and `BaseToolDefinition`
Every tool in the codebase is represented by a `ToolDefinition` structure extending `BaseToolDefinition` [src/tools/ToolDefinition.ts:79-114](). 
- `name`: Unique string identifier exposed to MCP clients [src/tools/ToolDefinition.ts:82]().
- `description`: Human-readable explanation of tool behavior [src/tools/ToolDefinition.ts:83]().
- `annotations`: Metadata including `category` (from `ToolCategory`), `readOnlyHint`, and optional execution `conditions` [src/tools/ToolDefinition.ts:84-97]().
- `schema`: A Zod raw shape defining parameter requirements [src/tools/ToolDefinition.ts:98]().
- `blockedByDialog`: Boolean indicating if execution pauses when a modal dialog is active [src/tools/ToolDefinition.ts:99]().
- `verifyFilesSchema`: Specifies path validation rules for parameters representing local or remote files [src/tools/ToolDefinition.ts:100-102]().
- `handler`: Async function executing the tool's core logic [src/tools/ToolDefinition.ts:109-113]().

### Categories (`categories.ts`)
Tool categories are defined by the `ToolCategory` enum and mapped to user-facing strings via `labels` [src/tools/categories.ts:7-33](). Categories such as `ToolCategory.EXTENSIONS`, `ToolCategory.THIRD_PARTY`, `ToolCategory.WEBMCP`, and `ToolCategory.PWA` are off by default and require explicit CLI flag activation [src/tools/categories.ts:7-33]().

### `defineTool` and `definePageTool`
Factory functions wrap tool creation to inject type safety and context routing:
- `defineTool`: Constructs global tools [src/tools/ToolDefinition.ts:358-384]().
- `definePageTool`: Specialized wrapper that marks the tool as `pageScoped: true` and injects page references into the handler [src/tools/ToolDefinition.ts:405-438]().

**Diagram: Tool Definition to Execution Entity Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentReq["AI Agent Tool Request"]
    end
    subgraph "CodeEntitySpace"
        Cat["ToolCategory src/tools/categories.ts:7"]
        Def["BaseToolDefinition src/tools/ToolDefinition.ts:79"]
        PageTool["definePageTool() src/tools/ToolDefinition.ts:405"]
        GlobalTool["defineTool() src/tools/ToolDefinition.ts:358"]
        Handler["ToolHandler src/ToolHandler.ts:177"]
    end
    AgentReq -->|"invokes by name"| Handler
    Cat -->|"annotates"| Def
    Def --> PageTool
    Def --> GlobalTool
    PageTool -->|"routes via pageId"| Handler
    GlobalTool -->|"executes globally"| Handler
```
Sources: [src/tools/categories.ts:7-33](), [src/tools/ToolDefinition.ts:79-114](), [src/tools/ToolDefinition.ts:358-384](), [src/tools/ToolDefinition.ts:405-438](), [src/ToolHandler.ts:177-204]()

---

## 2. Tool Handler and Registration (`ToolHandler.ts`, `index.ts`)

The `ToolHandler` class encapsulates validation, synchronization, and invocation lifecycle management for a registered tool [src/ToolHandler.ts:177-204]().

### Argument Validation with Zod
During initialization, `ToolHandler` compiles the raw Zod shape into a strict Zod object schema:
```ts
this.inputSchema = tool.schema;
this.registeredInputSchema = zod.object(this.inputSchema).strict();
```
Incoming arguments are validated against `registeredInputSchema` asynchronously before the tool handler runs [src/index.ts:153-170]().

### Mutex Serialization and `TOOL_CALL_TIMEOUT_MS`
To prevent concurrent browser state corruption, tool execution is serialized via a shared `Mutex` instance (`toolMutex`) [src/index.ts:70](). 

`TOOL_CALL_TIMEOUT_MS` is set to `60_000` ms (60 seconds) to bound executions that stall due to silent transport failures (such as a severed ADB port-forward) [src/ToolHandler.ts:40](). If a tool call exceeds this threshold, a `ToolCallTimeoutError` is thrown, triggering browser handle cleanup via `forgetBrowserOnTimeout` [src/ToolHandler.ts:42]().

### Status Checks and Disabled Messaging
`getToolStatusInfo` checks whether a tool's category or explicit condition flags are enabled in `ParsedArguments` [src/ToolHandler.ts:56-91](). If disabled, `ToolHandler` constructs a detailed remediation message pointing users to restart options [src/ToolHandler.ts:44-54]().

**Diagram: Execution Pipeline Code Flow**
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        McpServer["McpServer.callTool() src/index.ts:137"]
        Handler["ToolHandler.handle() src/ToolHandler.ts:177"]
        Mutex["Mutex.acquire() src/ToolHandler.ts:26"]
        Timeout["TOOL_CALL_TIMEOUT_MS src/ToolHandler.ts:40"]
        Validate["validateToolFiles() src/ToolHandler.ts:146"]
        Exec["ToolDefinition.handler() src/tools/ToolDefinition.ts:109"]
    end
    McpServer -->|"parses Zod schema"| Handler
    Handler -->|"acquires lock"| Mutex
    Mutex -->|"races timeout"| Timeout
    Timeout -->|"validates paths"| Validate
    Validate -->|"invokes"| Exec
```
Sources: [src/index.ts:70](), [src/index.ts:137-172](), [src/ToolHandler.ts:26-91](), [src/ToolHandler.ts:146-175](), [src/ToolHandler.ts:177-204]()

---

## 3. Path Validation and Page-Scoped Routing

### `verifyFilesSchema` Path Validation
Before tool execution, `validateToolFiles` inspects parameters corresponding to `verifyFilesSchema` entries [src/ToolHandler.ts:146-175](). 
- `validateAndResolvePathOrUrl` processes file paths or URLs, enforcing workspace root constraints and security boundaries via `context.validatePath()` [src/ToolHandler.ts:99-117]().
- Supports local file path checks, remote HTTP/HTTPS targets, and array expansions [src/ToolHandler.ts:152-174]().

### Page-Scoped Routing
For tools designated as page-scoped (`isPageScopedTool`), the pipeline resolves the active target page prior to handler invocation [src/ToolHandler.ts:93-97]():
1. If `pageId` is supplied in the parameters and page-id routing is enabled, `context.getPageById(pageId)` is called [src/ToolHandler.ts:233-247]().
2. Otherwise, it defaults to `context.getSelectedMcpPage()` [src/ToolHandler.ts:257]().
3. If no matching page exists, an error result is returned [src/ToolHandler.ts:260-267]().

Sources: [src/ToolHandler.ts:93-175](), [src/ToolHandler.ts:233-267]()

---

## 4. Error Handling and Telemetry

The tool execution pipeline wraps handler execution in try-catch blocks to catch runtime exceptions, validation failures, and timeout errors, converting them into standard MCP error responses (`isError: true`) [src/ToolHandler.ts:271-305](). Successful runs and errors record metrics through Clearcut telemetry integration when `usageStatistics` is active [src/index.ts:77-87]().

Sources: [src/index.ts:77-87](), [src/ToolHandler.ts:271-305]()

---

# Page: Browser Connection and Management

# Browser Connection and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BrowserManager.ts](src/BrowserManager.ts)
- [src/daemon/client.ts](src/daemon/client.ts)
- [src/daemon/types.ts](src/daemon/types.ts)
- [tests/browser.test.ts](tests/browser.test.ts)
- [tests/daemon/client.test.ts](tests/daemon/client.test.ts)
- [tests/network_blocking.test.ts](tests/network_blocking.test.ts)
- [tests/shutdown.test.ts](tests/shutdown.test.ts)

</details>



This document details the browser connection and management subsystem, which is responsible for establishing and maintaining connections to Chrome browser instances. It covers the implementation of connection strategies, browser lifecycle management, profile directory management, target filtering, and security controls.

## Purpose and Scope

The browser connection and management layer provides a unified interface for connecting to existing Chrome instances or launching new ones. It abstracts the complexity of different connection modes (WebSocket, HTTP, Auto-Connect, or Profile-based), handles profile directory management, proxy settings, viewport configuration, URL filtering, and proper resource cleanup. The implementation is primarily located in `src/BrowserManager.ts` [src/BrowserManager.ts:1-538]().

## System Overview

The subsystem is centered around the `BrowserManager` class [src/BrowserManager.ts:33-538](), which manages a singleton browser session with mutex-protected initialization and concurrent call deduplication.

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `BrowserManager` | Manages browser lifecycle, connection, and cleanup | [src/BrowserManager.ts:33-538]() |
| `ensureBrowser()` | Acquires the active browser instance, launching or connecting as needed | [src/BrowserManager.ts:119-132]() |
| `makeTargetFilter()` | Filters browser targets based on URL and extension allowances | [src/BrowserManager.ts:52-60]() |
| `rootSandboxLaunchError()` | Explains sandbox failures when launching Chrome as root | [src/BrowserManager.ts:91-117]() |

### Code Entity Map: Connection Flow

The following diagram maps the logical connection flow to the specific code entities in `src/BrowserManager.ts`.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Start["Start Connection"]
        Existing["Existing Chrome Connection"]
        New["New Chrome Launch"]
    end

    subgraph "Code Entity Space (src/BrowserManager.ts)"
        Ensure["BrowserManager#ensureBrowser()"]
        Lock["BrowserManager#ensureBrowserLocked()"]
        Init["BrowserManager#initBrowser()"]
        PptrConn["puppeteer.connect()"]
        PptrLaunch["puppeteer.launch()"]
        TFilter["BrowserManager#makeTargetFilter()"]
        
        Ensure --> Lock
        Lock --> Init
        Init -- "wsEndpoint/browserURL" --> PptrConn
        Init -- "launch options" --> PptrLaunch
        PptrConn -- "applies" --> TFilter
        PptrLaunch -- "applies" --> TFilter
    end

    Start --> Ensure
    Existing -.-> Init
    New -.-> Init
```

Sources: [src/BrowserManager.ts:33-60](), [src/BrowserManager.ts:119-170]()

## Connection Strategies

The `BrowserManager` implements several distinct connection strategies, selected based on CLI and configuration arguments parsed into `ParsedArguments` [src/BrowserManager.ts:39]().

### 1. Launch New Instance
When no direct connection endpoints are provided, the system launches a new Chrome instance via Puppeteer.
*   **Profile Logic**: Uses a persistent user data directory or a temporary profile if `isolated` is specified [tests/browser.test.ts:74-80]().
*   **Arguments**: Automatically configures `--hide-crash-restore-bubble`, screen metrics, and proxy configurations [tests/browser.test.ts:90-98]().
*   **Root Sandbox Detection**: On Linux, if Chrome fails to start because it is run as `root` without `--no-sandbox`, `rootSandboxLaunchError()` intercepts the error and provides instructions [src/BrowserManager.ts:91-117]().

### 2. WebSocket Direct Connection
Connects to a running Chrome browser's WebSocket endpoint.
*   **Implementation**: Utilizes `browserWSEndpoint` and optional `wsHeaders` in connection configurations.

### 3. HTTP Remote Debugging
Connects via an HTTP remote debugging URL (e.g., `http://127.0.0.1:9222`).
*   **Implementation**: Utilizes `browserURL` in Puppeteer connection options.

### 4. UserDataDir Inference (Auto-Connect)
Connects to a running browser by inspecting its `DevToolsActivePort` file within a specified `userDataDir`.

### 5. Channel-based Connection
Connects to a browser based on its release channel (`stable`, `beta`, `dev`, `canary`) via Puppeteer channel mappings [tests/browser.test.ts:77]().

Sources: [src/BrowserManager.ts:91-117](), [tests/browser.test.ts:74-123]()

## Browser Instance Management and Concurrency

### Mutex Serialization and Attempt Abstraction
To prevent race conditions during concurrent tool calls or initialization, `BrowserManager` serializes initialization through a `Mutex` [src/BrowserManager.ts:37](). It uses an internal `BrowserAttempt` token [src/BrowserManager.ts:31]() to track in-flight connection attempts. If a caller times out or abandons the attempt via `abandonPendingAttempt()`, the token is rotated so that late-resolving promises are safely discarded [src/BrowserManager.ts:188-190]().

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        ConcurrentCalls["Concurrent ensureBrowser() Requests"]
        MutexGuard["Mutex Serialization"]
        AttemptCheck["BrowserAttempt Token Validation"]
    end

    subgraph "Code Entity Space (src/BrowserManager.ts)"
        Ensure["BrowserManager#ensureBrowser()"]
        LockFn["BrowserManager#ensureBrowserLocked()"]
        MutexObj["BrowserManager#mutex"]
        Abandon["BrowserManager#abandonPendingAttempt()"]
        
        ConcurrentCalls --> Ensure
        Ensure --> LockFn
        LockFn --> MutexObj
        MutexObj -- "acquires guard" --> AttemptCheck
        Abandon -- "rotates token" --> AttemptCheck
    end
```

Sources: [src/BrowserManager.ts:37](), [src/BrowserManager.ts:119-190]()

## Target Filtering and URL Patterns

The `makeTargetFilter` method creates a target filter predicate used during browser connection or launching to restrict Puppeteer from attaching to disallowed internal targets [src/BrowserManager.ts:52-60]().

*   **URL validation**: Relies on `isAllowedUrl()` to check permitted paths, handling extension allowances when `categoryExtensions` is enabled [src/BrowserManager.ts:58]().

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Target["Browser Target URL"]
        FilterCheck["Target Filter Evaluation"]
        AllowDeny["Allow or Deny Target"]
    end

    subgraph "Code Entity Space (src/BrowserManager.ts)"
        TFilter["BrowserManager#makeTargetFilter()"]
        IsAllowed["isAllowedUrl()"]
        
        Target --> TFilter
        TFilter --> IsAllowed
        IsAllowed --> AllowDeny
    end
```

Sources: [src/BrowserManager.ts:52-60](), [src/BrowserManager.ts:20-21]()

## Proxy, Viewport, and Launch Options

`BrowserManager` passes robust configuration flags down to the Puppeteer launch layer:
*   **Proxy Servers**: Configured via `--proxy-server` flags injected into browser arguments [tests/browser.test.ts:78]().
*   **Viewport & Display**: Manages headless dimensions, injecting screen info parameters (e.g., `--screen-info={3840x2160}`) when headless mode is active [tests/browser.test.ts:97]().
*   **Shutdown Handlers**: Ensures clean disconnection or process termination (`browser.close()` vs `browser.disconnect()`) depending on whether the browser was launched or connected externally [tests/browser.test.ts:101-104](), [tests/browser.test.ts:147-150]().

Sources: [tests/browser.test.ts:74-150]()

## Error Handling and Recovery

*   **Launch Failures**: Clears pending state and initialization promises if an initial launch fails, allowing subsequent `ensureBrowser()` calls to retry [tests/browser.test.ts:174-194]().
*   **Disconnection Detection**: Automatically detects when an existing browser drops its connection (`!this.#browser.connected`) and triggers reconnection logic [tests/browser.test.ts:196-211]().
*   **Graceful Shutdown**: Validates exit budgets and process cleanup via integration test suites like `tests/shutdown.test.ts` [tests/shutdown.test.ts:17-34]().

Sources: [tests/browser.test.ts:174-211](), [tests/shutdown.test.ts:17-34]()

---

# Page: Context and State Management

# Context and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/McpContext.ts](src/McpContext.ts)
- [src/McpResponse.ts](src/McpResponse.ts)
- [src/tools/ToolDefinition.ts](src/tools/ToolDefinition.ts)
- [src/utils/files.ts](src/utils/files.ts)
- [tests/McpContext.test.ts](tests/McpContext.test.ts)
- [tests/McpResponse.test.ts](tests/McpResponse.test.ts)
- [tests/tools/console.test.js.snapshot](tests/tools/console.test.js.snapshot)
- [tests/tools/console.test.ts](tests/tools/console.test.ts)
- [tests/utils.ts](tests/utils.ts)

</details>



This page describes how `McpContext` acts as the central state manager for `chrome-devtools-mcp`, maintaining runtime state across tool calls including browser sessions, page and worker lifecycles, isolated browser contexts, extension tracking, filesystem security roots, file saving, and delegation to the heap snapshot processor.

For detailed technical breakdowns of page and worker wrappers, see [McpPage and McpWorker](#3.6.1). For details on console and network data collection across navigation, see [Data Collection System](#3.6.2).

---

## 1. McpContext Architecture

`McpContext` ([src/McpContext.ts:88]()) is the single, long-lived object holding all mutable runtime state for the duration of a browser connection. It wraps a Puppeteer `Browser` instance and coordinates all subsystems, exposing a unified `Context` interface to tool handlers.

**Diagram: McpContext Entity Relationships**

```mermaid
graph TD
  McpContext["McpContext (src/McpContext.ts)"] --> Browser["Browser (puppeteer)"]
  McpContext --> HeapSnapshotManager["HeapSnapshotManager (src/processors/HeapSnapshotManager.ts)"]
  McpContext --> ServiceWorkerConsoleCollector["ServiceWorkerConsoleCollector (src/collectors/ServiceWorkerCollector.ts)"]
  McpContext --> McpPageMap["#mcpPages Map<Target, McpPage>"]
  McpContext --> WorkerMap["#workers Map<Target, McpWorker>"]
  McpContext --> IsolatedMap["#isolatedContexts Map<string, BrowserContext>"]
  McpPageMap --> McpPage["McpPage (src/McpPage.ts)"]
  WorkerMap --> McpWorker["McpWorker (src/McpWorker.ts)"]

  subgraph "Code Entity Space"
    McpContext
    HeapSnapshotManager
    ServiceWorkerConsoleCollector
    McpPage
    McpWorker
  end
```

Sources: [src/McpContext.ts:88-120](), [src/McpPage.ts:113](), [src/McpWorker.ts:1]()

---

## 2. Page, Worker, and Isolated Context Lifecycle

`McpContext` tracks all active browser targets, automatically creating and pruning `McpPage` and `McpWorker` wrappers as targets are created or destroyed (`targetcreated` and `targetdestroyed` events) [src/McpContext.ts:150-151](). 

- **Pages**: Managed via `createPagesSnapshot()` [src/McpContext.ts:494-537](), which enumerates browser targets, assigns stable process-wide numeric IDs (`nextPageId`) [src/McpContext.ts:86](), and handles selection state.
- **Workers**: Managed via `createWorkersSnapshot()` and wrapped in `McpWorker` instances.
- **Isolated Contexts**: `McpContext` manages isolated browsing environments via `#isolatedContexts`, mapping names to Puppeteer `BrowserContext` instances [src/McpContext.ts:93-95](). This allows sandboxed pages to run independently without sharing session state with the default context.

For detailed implementation of page element resolution, emulation state, dialog management, and workers, see [McpPage and McpWorker](#3.6.1).

Sources: [src/McpContext.ts:86-102](), [src/McpContext.ts:150-194](), [src/McpContext.ts:494-537]()

---

## 3. Data Collection System

Console messages, network requests, uncaught errors, and service worker logs are captured asynchronously via dedicated collectors bound to page targets. These collectors maintain stable IDs and preserve records across page navigations.

For complete architectural details on collectors, see [Data Collection System](#3.6.2).

Sources: [src/collectors/PageCollector.ts:1](), [src/collectors/ServiceWorkerCollector.ts:1]()

---

## 4. Extension Management

When extension support is enabled (`categoryExtensions`), `McpContext` interacts directly with the Puppeteer `Browser` instance to manage browser extensions [src/McpContext.ts:77]().

Methods on `McpContext` delegate to browser extension APIs:
- `installExtension(path)` calls `browser.installExtension(path)` [src/McpContext.ts:866-868]().
- `uninstallExtension(id)` calls `browser.uninstallExtension(id)` [src/McpContext.ts:870-873]().
- `listExtensions()` returns `browser.extensions()` [src/McpContext.ts:879]().

Extension service workers are tracked and collected alongside standard web workers.

Sources: [src/McpContext.ts:77](), [src/McpContext.ts:462-492](), [src/McpContext.ts:866-880]()

---

## 5. Workspace Roots, Path Validation, and File Saving

`McpContext` enforces security boundaries for filesystem operations by negotiating workspace roots (`#roots`) with the MCP client [src/McpContext.ts:118](). 

File writing and saving tools rely on canonical path resolution and validation (`resolveCanonicalPath`) [src/utils/files.ts:18-64]() to prevent path traversal vulnerabilities. Unless `allowUnrestrictedPaths` is enabled, operations are restricted to the OS temporary directory or negotiated workspace roots [src/McpContext.ts:67-70]().

**Diagram: Path Validation Flow**

```mermaid
sequenceDiagram
  participant Tool as "Tool Handler"
  participant Ctx as "McpContext"
  participant FileUtils as "resolveCanonicalPath (src/utils/files.ts)"
  participant FS as "Node fs/promises"

  Tool->>Ctx: "saveFile(filePath, content)"
  Ctx->>FileUtils: "resolveCanonicalPath(filePath)"
  FileUtils->>FS: "fs.realpath(absolutePath)"
  FS-->>FileUtils: "canonical path"
  FileUtils-->>Ctx: "validated absolute path"
  Ctx->>FS: "writeFile(validatedPath, content)"
  FS-->>Ctx: "success"
  Ctx-->>Tool: "completion"
```

Sources: [src/McpContext.ts:67-70](), [src/McpContext.ts:118](), [src/utils/files.ts:18-64]()

---

## 6. Heap Snapshot Manager Delegation

Memory debugging tools do not parse raw heap dumps directly inside tool handlers. Instead, `McpContext` instantiates and delegates memory analysis tasks to `HeapSnapshotManager` (`#heapSnapshotManager`) [src/McpContext.ts:117](). 

`HeapSnapshotManager` coordinates snapshot parsing, aggregate statistics computation, class diffs, retainers, dominator trees, and context leak analysis using DevTools heap snapshot models.

Sources: [src/McpContext.ts:13](), [src/McpContext.ts:117](), [src/processors/HeapSnapshotManager.js:1]()

---

## 7. The Tool Context Interface

Tool handlers never receive the raw `McpContext` class directly. Instead, they receive an instance typed as the `Context` interface defined in `src/tools/ToolDefinition.ts` [src/tools/ToolDefinition.ts:214-246](). 

This interface restricts tool handlers to public state accessors, selected page manipulation, snapshot lookup methods (`getAXNodeByUid`, `getElementByUid`), and helper utilities, decoupling tool implementations from internal context bookkeeping.

Sources: [src/tools/ToolDefinition.ts:214-246]()

---

# Page: McpPage and McpWorker

# McpPage and McpWorker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/McpPage.ts](src/McpPage.ts)
- [src/McpWorker.ts](src/McpWorker.ts)
- [src/collectors/ServiceWorkerCollector.ts](src/collectors/ServiceWorkerCollector.ts)
- [src/utils/WaitForHelper.ts](src/utils/WaitForHelper.ts)
- [tests/McpPage.test.ts](tests/McpPage.test.ts)
- [tests/McpWorker.test.ts](tests/McpWorker.test.ts)
- [tests/collectors/ServiceWorkerCollector.test.ts](tests/collectors/ServiceWorkerCollector.test.ts)
- [tests/index.test.js.snapshot](tests/index.test.js.snapshot)
- [tests/utils/WaitForHelper.test.ts](tests/utils/WaitForHelper.test.ts)

</details>



## Purpose and Scope
This document covers the technical implementation of `McpPage` (`src/McpPage.ts`) and `McpWorker` (`src/McpWorker.ts`), alongside associated execution helpers and worker collectors (`src/utils/WaitForHelper.ts` and `src/collectors/ServiceWorkerCollector.ts`). These classes encapsulate per-page and per-worker state, browser target wrappers, action synchronization, dialog handling, element UID resolution, and background extension logging.

---

## 1. McpPage Architecture and Puppeteer Wrapping

`McpPage` implements the `ContextPage` interface and serves as a per-page state wrapper [src/McpPage.ts:36-40, src/McpPage.ts:130]. It consolidates dialog monitoring, text snapshots, backend node ID mappings, emulation settings, and lifecycle flags that were previously scattered across map structures in `McpContext`.

### Key Fields and State Management
*   `target`: The underlying Puppeteer `Target` associated with the page [src/McpPage.ts:131].
*   `id`: A numeric sequential page identifier [src/McpPage.ts:132].
*   `textSnapshot`: Holds the active `TextSnapshot` instance for element coordinate and UID resolution [src/McpPage.ts:140].
*   `uniqueBackendNodeIdToMcpId`: A lookup map mapping DevTools backend node IDs to MCP element UIDs [src/McpPage.ts:141].
*   `emulationSettings`: Configuration object for viewport, user agent, geolocation, and network conditions [src/McpPage.ts:145].

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      A["Agent Tool Execution"] --> B["McpContext"]
      B --> C["McpPage"]
      C --> D["Target (Puppeteer Target)"]
      C --> E["TextSnapshot"]
      C --> F["NetworkCollector"]
      C --> G["ConsoleCollector"]
    end
```
*Sources: [src/McpPage.ts:130-166]*

---

## 2. Element UID Resolution and HTML Schema Transformation

To allow AI agents to interact with DOM elements through simple string UIDs, the server transforms JSON schemas containing `HTMLElement` types into UID parameters [src/McpPage.ts:57-73]. 

The utility function `replaceHtmlElementsWithUids` recursively traverses schema definitions (properties, array items, `anyOf`, `allOf`, `oneOf`) and replaces any schema object specifying `x-mcp-type: "HTMLElement"` with a strict `{ uid: { type: 'string' } }` schema definition [src/McpPage.ts:57-106].

```mermaid
graph TD
    subgraph "Schema Transformation Pipeline"
      S1["JSONSchema7Definition"] --> S2["replaceHtmlElementsWithUids"]
      S2 --> S3{"Check x-mcp-type === HTMLElement"}
      S3 -- Yes --> S4["Replace properties with {uid: string}"]
      S3 -- No --> S5["Recurse into properties/items/anyOf"]
    end
```
*Sources: [src/McpPage.ts:57-106], [tests/McpPage.test.ts:28-227]*

---

## 3. Dialog Interception and Action Coordination (`WaitForHelper`)

Page interactions that trigger JavaScript dialogs (`alert`, `confirm`, `prompt`) or page navigation are coordinated by `WaitForHelper` (`src/utils/WaitForHelper.ts`).

### Action Execution and Dialog Interruption
`WaitForHelper.waitForEventsAfterAction` wraps tool actions, attaching a temporary dialog event listener [src/utils/WaitForHelper.ts:115-156]. 

```mermaid
graph TD
    subgraph "Action Execution and Dialog Coordination"
      W1["waitForEventsAfterAction"] --> W2["Attach Dialog Listener"]
      W2 --> W3["Execute Tool Action Callback"]
      W3 --> W4{"Dialog Triggered?"}
      W4 -- Yes --> W5{"handleDialog Provided?"}
      W5 -- Yes --> W6["Accept or Dismiss Dialog"]
      W5 -- No --> W7["Abort Action Signal / Throw Error"]
      W4 -- No --> W8["WaitForStableDom / Navigation Probe"]
    end
```
*Sources: [src/utils/WaitForHelper.ts:13-160]*

Key behaviors of `WaitForHelper`:
*   **Dialog Detection**: Any unhandled dialog aborts the active signal with an `Action interrupted by a dialog` error [src/utils/WaitForHelper.ts:151-154].
*   **Stable DOM Observation**: Monitors `MutationObserver` events inside the renderer context to guarantee the DOM is quiescent before returning control to the agent [src/utils/WaitForHelper.ts:44-100].

---

## 4. McpWorker and Service Worker Collection

Background execution contexts, service workers, and extension workers are modeled via `McpWorker` (`src/McpWorker.ts`) and monitored by `ServiceWorkerConsoleCollector` (`src/collectors/ServiceWorkerCollector.ts`).

### McpWorker Implementation
`McpWorker` wraps a Puppeteer worker `Target`, exposing a stable string ID prefixed by its worker type (`sw` for service workers, `dw` for dedicated workers, `shw` for shared workers) [src/McpWorker.ts:14-26, src/McpWorker.ts:43-52].

### Service Worker Log Collection
`ServiceWorkerConsoleCollector` listens to browser target creation and destruction events [src/collectors/ServiceWorkerCollector.ts:69-94]. For each extension service worker target, a `ServiceWorkerSubscriber` attaches a CDP session, enables `Runtime`, and forwards console messages and uncaught exception details into bounded internal storage [src/collectors/ServiceWorkerCollector.ts:22-67].

```mermaid
graph TD
    subgraph "Worker Subscriptions and Console Collection"
      BW["Browser Target"] -->|targetcreated| SWC["ServiceWorkerConsoleCollector"]
      SWC --> SWS["ServiceWorkerSubscriber"]
      SWS -->|Runtime.enable| CDP["CDPSession"]
      CDP -->|console / exceptionThrown| LOG["addLog Storage"]
    end
```
*Sources: [src/McpWorker.ts:43-89], [src/collectors/ServiceWorkerCollector.ts:22-142]*

---

# Page: Data Collection System

# Data Collection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/collectors/PageCollector.ts](src/collectors/PageCollector.ts)
- [src/tools/console.ts](src/tools/console.ts)
- [src/tools/network.ts](src/tools/network.ts)
- [src/tools/performance.ts](src/tools/performance.ts)
- [src/tools/snapshot.ts](src/tools/snapshot.ts)
- [tests/collectors/PageCollector.test.ts](tests/collectors/PageCollector.test.ts)
- [tests/tools/network.test.ts](tests/tools/network.test.ts)
- [tests/tools/performance.test.ts](tests/tools/performance.test.ts)

</details>



This page describes how `chrome-devtools-mcp` collects and stores browser events — such as network requests, console messages, and DevTools issues — on a per-page, per-navigation basis. It covers the generic `PageCollector` base class, its concrete subclasses `ConsoleCollector` and `NetworkCollector`, and the stable ID mechanism.

For how collected data is formatted and exposed in tool responses, see [src/tools/network.ts:35-147]() and [src/tools/console.ts:43-131](). For how tools invoke retrieval of this data (`list_network_requests`, `list_console_messages`, etc.), see [4 Tool Reference]().

---

## Overview

The data collection system is responsible for:
- **Subscribing** to Puppeteer and CDP events on each open page.
- **Storing** collected items in a per-page, per-navigation ring buffer (`storage`) [src/collectors/PageCollector.ts:68]().
- **Assigning** stable sequential numeric IDs to each item using `stableIdSymbol` [src/collectors/PageCollector.ts:82]() so tools can reference them by ID.
- **Providing** retrieval APIs that expose either the current navigation's data or data preserved across past navigations [src/collectors/PageCollector.ts:163-175]().

The core implementation resides in [src/collectors/PageCollector.ts:56-424]().

---

## `PageCollector<T>` — Generic Base Class

`PageCollector` is a generic class that tracks items emitted by page events [src/collectors/PageCollector.ts:56](). It manages navigation-split storage, maintaining a ring buffer of navigation buckets so data from previous navigations can be optionally retrieved.

### Storage Model

```mermaid
flowchart LR
    subgraph "PageCollectorInstance"
        storage["storage: Array<Array<WithSymbolId<T>>>"]
        subgraph "NavigationBuckets"
            nav0["storage[0]: Current Navigation Items"]
            nav1["storage[1]: Previous Navigation Items"]
            nav2["storage[2]: Older Navigation Items"]
        end
        storage --> nav0
    end
    nav0 --> id1["item_{stableIdSymbol: 1}"]
    nav0 --> id2["item_{stableIdSymbol: 2}"]
    nav1 --> id3["item_{stableIdSymbol: 3}"]
```
*Figure 1: Navigation-split ring buffer architecture in `PageCollector`.*

Sources: [src/collectors/PageCollector.ts:56-175]()

### Navigation Splitting and History Rotation

On each main-frame `framenavigated` event, the base class checks if the navigation belongs to the main frame and is not a same-document (SPA) navigation [src/collectors/PageCollector.ts:95-113](). If it is a cross-document main frame navigation, it calls `splitAfterNavigation()` [src/collectors/PageCollector.ts:112](), which unshifts a new empty bucket and limits history length to `maxNavigationSaved` (default 3) [src/collectors/PageCollector.ts:61, 157-161]().

```mermaid
flowchart TD
    A["Event: pptrPage.on('framenavigated', frame)"] --> B{"frame === pptrPage.mainFrame()?"}
    B -- "No" --> C["Ignore (Subframe navigation)"]
    B -- "Yes" --> D{"#pendingSameDocumentNavigation is true?"}
    D -- "Yes" --> E["Reset flag & skip split (SPA Navigation)"]
    D -- "No" --> F["Call splitAfterNavigation()"]
    F --> G["storage.unshift([])"]
    G --> H["storage.splice(maxNavigationSaved)"]
```
*Bridge Diagram: Mapping Natural Language Navigation Events to `PageCollector` Code Entities.*

Sources: [src/collectors/PageCollector.ts:95-161]()

### Data Retrieval

`getData(includePreservedData?: boolean)` [src/collectors/PageCollector.ts:163-175]() returns:
- `storage[0]` when `includePreservedData` is falsy [src/collectors/PageCollector.ts:164-166]().
- A concatenated array of items across all stored navigation buckets (up to `maxNavigationSaved`) when `includePreservedData` is true [src/collectors/PageCollector.ts:168-174]().

`getById(stableId: number)` searches all navigation buckets for an item matching the stable ID symbol [src/collectors/PageCollector.ts:181-189]().

Sources: [src/collectors/PageCollector.ts:163-189]()

---

## Stable ID Assignment

Every collected item is decorated with a stable numeric ID using a Symbol key [src/collectors/PageCollector.ts:80-83]().

```mermaid
flowchart LR
    ItemIn["Raw Collected Item (T)"] --> Listener["Listener Callback (collect)"]
    Listener --> Gen["idGenerator()"]
    Gen --> Assign["withId[stableIdSymbol] = id"]
    Assign --> Store["storage[0].push(withId)"]
```
*Figure 2: Stable ID assignment pipeline during event collection.*

- `stableIdSymbol` is attached to each collected resource [src/collectors/PageCollector.ts:82]().
- `getIdForResource(resource)` retrieves the ID or returns `-1` if absent [src/collectors/PageCollector.ts:177-179]().

Sources: [src/collectors/PageCollector.ts:78-93, 177-179]()

---

## Concrete Collectors: `ConsoleCollector` and `NetworkCollector`

### `ConsoleCollector`
`ConsoleCollector` extends `PageCollector` to capture console messages, uncaught errors, DevTools issues, and exceptions [src/collectors/PageCollector.ts:204-206](). It initializes a `PageEventSubscriber` to listen to CDP domain events such as `Runtime.exceptionThrown` and `Audits.issueAdded` [src/collectors/PageCollector.ts:221-222]().

### `NetworkCollector`
`NetworkCollector` extends `PageCollector<HTTPRequest>` to track network requests across page navigations. It preserves network requests and supports pagination, resource type filtering, and preserved request views [src/tools/network.ts:35-89]().

Sources: [src/collectors/PageCollector.ts:204-224](), [src/tools/network.ts:35-89]()

---

## Architecture Summary

```mermaid
classDiagram
    class PageCollector~T~ {
        #pptrPage: Page
        #storage: Array~Array~WithSymbolId~T~~~
        #maxNavigationSaved: number
        +getData(includePreservedData?)
        +getIdForResource(resource)
        +getById(stableId)
        +find(filter)
        +dispose()
        #splitAfterNavigation()
    }

    class ConsoleCollector {
        #subscriber: PageEventSubscriber
    }

    class NetworkCollector {
        +MAX_REQUESTS_PER_NAVIGATION: number
    }

    class PageEventSubscriber {
        #session: CDPSession
        +subscribe()
        +unsubscribe()
    }

    PageCollector <|-- ConsoleCollector
    PageCollector <|-- NetworkCollector
    ConsoleCollector *-- PageEventSubscriber
```
*Figure 3: Class hierarchy of collectors within `chrome-devtools-mcp`.*

Sources: [src/collectors/PageCollector.ts:56-424]()

---

# Page: Snapshots and Formatters

# Snapshots and Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formatters/NetworkFormatter.ts](src/formatters/NetworkFormatter.ts)
- [src/formatters/SnapshotFormatter.ts](src/formatters/SnapshotFormatter.ts)
- [tests/McpContext.test.js.snapshot](tests/McpContext.test.js.snapshot)
- [tests/formatters/NetworkFormatter.test.ts](tests/formatters/NetworkFormatter.test.ts)
- [tests/formatters/snapshotFormatter.test.js.snapshot](tests/formatters/snapshotFormatter.test.js.snapshot)
- [tests/formatters/snapshotFormatter.test.ts](tests/formatters/snapshotFormatter.test.ts)

</details>



The formatting layer in `chrome-devtools-mcp` is responsible for translating raw data gathered from collectors (such as accessibility trees, network transactions, console messages, heap snapshots, and CSS property rules) into concise, agent-readable text representations and structured JSON responses. This system bridges the gap between raw Chrome DevTools Protocol (CDP) and Puppeteer objects and the LLM context window limits.

For details on the individual sub-systems, refer to the child pages:
- [Accessibility Snapshot System](#3.7.1)
- [McpResponse and Output Serialization](#3.7.2)
- [Domain Formatters](#3.7.3)

---

## Overview of the Formatting Architecture

The formatting pipeline receives raw runtime data from various browser collectors and applies filtering, compression, stable UID assignment, and text serialization rules. This ensures that AI agents receive structured, token-efficient, and easily parseable payloads.

### Formatting Pipeline Architecture
Title: "Formatting Pipeline Overview"
```mermaid
graph TB
    subgraph "Raw Data Sources"
        CDP["CDP / Puppeteer Objects"]
    end
    
    subgraph "Collectors"
        Col["Collectors & Managers"]
    end
    
    subgraph "Formatters Layer"
        SnapFmt["SnapshotFormatter"]
        NetFmt["NetworkFormatter"]
        ConFmt["ConsoleFormatter"]
        CssFmt["CssFormatter"]
    end
    
    subgraph "Output Layer"
        Resp["McpResponse"]
        Text["Agent-Readable Text"]
        JSON["Structured JSON"]
    end
    
    CDP --> Col
    Col --> SnapFmt
    Col --> NetFmt
    Col --> ConFmt
    Col --> CssFmt
    
    SnapFmt --> Resp
    NetFmt --> Resp
    ConFmt --> Resp
    CssFmt --> Resp
    
    Resp --> Text
    Resp --> JSON
```

**Sources:** [src/formatters/SnapshotFormatter.ts:10-37](), [src/formatters/NetworkFormatter.ts:52-74]()

---

## 3.7.1 Accessibility Snapshot System

The accessibility snapshot system generates text-based representations of the page's accessibility tree, assigning stable unique identifiers (`uid`) to elements so that subsequent tool calls (such as `click` or `fill`) can precisely target them. 

- **Generation & UIDs**: `TextSnapshot.ts` builds the accessibility tree hierarchy, while `SnapshotFormatter` handles text indentation and attribute serialization [src/formatters/SnapshotFormatter.ts:10-57]().
- **Modes**: Supports compact modes (omitting redundant text nodes or duplicate `StaticText`) and verbose modes for full inspection [tests/formatters/snapshotFormatter.test.ts:34-81]().

For deep technical details, see [Accessibility Snapshot System](#3.7.1).

**Sources:** [src/formatters/SnapshotFormatter.ts:10-181](), [tests/formatters/snapshotFormatter.test.ts:1-100]()

---

## 3.7.2 McpResponse and Output Serialization

`McpResponse` orchestrates how individual tools return data to MCP clients. It utilizes a builder pattern where tools register required sections and data streams during execution, which are then resolved and formatted into parallel outputs.

- **Deferred Gathering**: Data is lazily fetched during `handle()` based on requested options [src/McpResponse.ts:382-515]().
- **Output Channels**: Formats responses into human-readable markdown text arrays (`TextContent`), base64 images (`ImageContent`), and machine-readable JSON (`structuredContent`) [src/McpResponse.ts:543-800]().

For deep technical details, see [McpResponse and Output Serialization](#3.7.2).

**Sources:** [src/McpResponse.ts:70-324](), [src/McpResponse.ts:382-800]()

---

## 3.7.3 Domain Formatters

Specific DevTools domains have dedicated formatters that encapsulate complex rules for grouping, redacting, and formatting specialized diagnostic data:
- **NetworkFormatter**: Formats `HTTPRequest` and `HTTPRequest` response streams, handling body truncation, redirect chains, and header redaction [src/formatters/NetworkFormatter.ts:52-216]().
- **ConsoleFormatter**: Formats console logs, uncaught exceptions, source-mapped stack traces, and cause chains with message grouping [src/formatters/ConsoleFormatter.ts:47-243]().
- **Other Domain Formatters**: Includes `IssueFormatter`, `CssFormatter` (cascade rules and container queries), `HeapSnapshotFormatter`, and `CommentFormatter`.

For deep technical details, see [Domain Formatters](#3.7.3).

**Sources:** [src/formatters/NetworkFormatter.ts:52-74]()

---

# Page: Accessibility Snapshot System

# Accessibility Snapshot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TextSnapshot.ts](src/TextSnapshot.ts)
- [src/formatters/SnapshotFormatter.ts](src/formatters/SnapshotFormatter.ts)
- [src/utils/polyfill.ts](src/utils/polyfill.ts)
- [tests/formatters/snapshotFormatter.test.js.snapshot](tests/formatters/snapshotFormatter.test.js.snapshot)
- [tests/formatters/snapshotFormatter.test.ts](tests/formatters/snapshotFormatter.test.ts)
- [tests/tools/snapshot.test.ts](tests/tools/snapshot.test.ts)

</details>



## Purpose and Scope

The Accessibility Snapshot System creates structured representations of web pages using Chrome's Accessibility API and assigns stable unique identifiers (UIDs) to elements. These snapshots enable AI agents to target specific page elements for interaction without relying on brittle CSS selectors or XPath expressions. The system translates the accessibility tree into a human-readable text format, supporting both compact and verbose modes, and integrates with DevTools selection state.

**Sources:** [src/formatters/SnapshotFormatter.ts:10-15](), [src/TextSnapshot.ts:17-30]()

## Snapshot Data Model

The system uses the `TextSnapshot` class to encapsulate the tree state and `TextSnapshotNode` for individual nodes.

```mermaid
classDiagram
    class TextSnapshot {
        +TextSnapshotNode root
        +Map~string, TextSnapshotNode~ idToNode
        +string snapshotId
        +string? selectedElementUid
        +boolean hasSelectedElement
        +boolean verbose
        +create(page, options) static
        +resolveCdpElementId(cdpBackendNodeId) string?
    }
    
    class TextSnapshotNode {
        +string id
        +number? backendNodeId
        +string? loaderId
        +TextSnapshotNode[] children
        +string? role
        +string? name
        +string? value
        +boolean? disabled
        +boolean? focused
        +boolean? checked
        +elementHandle() Promise~ElementHandle|null~
    }
    
    TextSnapshot "1" --> "1" TextSnapshotNode : root
    TextSnapshot "1" --> "*" TextSnapshotNode : idToNode map
    TextSnapshotNode "1" --> "*" TextSnapshotNode : children
```

**Key Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `root` | `TextSnapshotNode` | The root of the accessibility tree [src/TextSnapshot.ts:24]() |
| `idToNode` | `Map<string, TextSnapshotNode>` | Fast lookup map for resolving UIDs to nodes [src/TextSnapshot.ts:25]() |
| `snapshotId` | `string` | Unique identifier for the snapshot session [src/TextSnapshot.ts:26]() |
| `selectedElementUid` | `string?` | UID of element currently selected in DevTools [src/TextSnapshot.ts:27]() |
| `verbose` | `boolean` | Flag indicating if non-interactive nodes are included [src/TextSnapshot.ts:29]() |

**Sources:** [src/TextSnapshot.ts:17-45](), [src/types.js:15-27]()

## Snapshot Creation and Formatting

The `TextSnapshot` class handles tree generation and UID assignment, while `SnapshotFormatter` handles the presentation layer.

### Creation and Formatting Flow

```mermaid
sequenceDiagram
    participant Tool as take_snapshot Tool
    participant TS as TextSnapshot
    participant Page as McpPage
    participant Formatter as SnapshotFormatter
    
    Tool->>TS: create(page, {verbose})
    TS->>Page: pptrPage.accessibility.snapshot()
    Page-->>TS: SerializedAXNode Tree
    TS->>TS: assignIds(node)
    Note over TS: Assigns stable UIDs based on loaderId + backendNodeId
    TS->>TS: insertExtraNodes()
    Note over TS: Injects custom handles from in-page tools
    TS-->>Tool: TextSnapshot Instance
    
    Tool->>Formatter: new SnapshotFormatter(snapshot)
    Formatter->>Formatter: toString()
    Note over Formatter: Recursive #formatNode traversal
    Formatter-->>Tool: Formatted Text String
```

**Sources:** [src/TextSnapshot.ts:47-62](), [src/TextSnapshot.ts:73-110](), [src/formatters/SnapshotFormatter.ts:17-33]()

### Verbose vs. Compact Modes
- **Compact (Default)**: Uses `interestingOnly: true` in the CDP accessibility snapshot. This filters out presentational and structural nodes that don't contribute to the interactive tree, significantly saving tokens. [src/TextSnapshot.ts:55-59]()
- **Verbose**: Includes the full tree (`interestingOnly: false`). If a DevTools-selected element is missing from a compact snapshot, the `SnapshotFormatter` prepends a warning note suggesting a verbose snapshot. [src/TextSnapshot.ts:55-59](), [src/formatters/SnapshotFormatter.ts:22-29]()

**Sources:** [src/TextSnapshot.ts:55-59](), [src/formatters/SnapshotFormatter.ts:22-29]()

## UID Assignment and Stability

The system ensures UIDs remain stable across multiple snapshots to prevent AI agents from losing track of elements after navigations or DOM mutations.

### UID Generation Strategy
1. **Unique Backend Key**: Combines `loaderId` and `backendNodeId` to create a globally unique identifier for the node within the browser session. [src/TextSnapshot.ts:78]()
2. **ID Mapping Persistence**: `McpPage` maintains a `uniqueBackendNodeIdToMcpId` map. If a node with the same unique key is encountered again, its previous MCP ID is reused. [src/TextSnapshot.ts:79-87](), [src/McpPage.ts:119]()
3. **ID Format**: New IDs are generated as `${snapshotId}_${idCounter++}`. [src/TextSnapshot.ts:85]()
4. **Cleanup**: After snapshotting, the system removes keys from the persistence map that were not seen in the current tree, preventing memory leaks. [src/TextSnapshot.ts:142-146]()

**Sources:** [src/TextSnapshot.ts:73-90](), [src/TextSnapshot.ts:142-146](), [src/McpPage.ts:119]()

## Formatting Implementation

The `SnapshotFormatter` performs a recursive traversal of the tree, generating an indented text representation.

### Attribute Mapping
The formatter maps internal boolean properties to descriptive strings to make them more readable for AI agents. If a boolean property like `disabled` is true, it appends both the state (`disabled`) and the capability (`disableable`).
- `disabled` -> `disableable` [src/formatters/SnapshotFormatter.ts:184]()
- `expanded` -> `expandable` [src/formatters/SnapshotFormatter.ts:185]()
- `focused` -> `focusable` [src/formatters/SnapshotFormatter.ts:186]()
- `selected` -> `selectable` [src/formatters/SnapshotFormatter.ts:187]()

### Example Output
```text
uid=1_1 root "My App"
  uid=1_2 button "Submit" disableable disabled
  uid=1_3 textbox "Username" value="guest" focusable focused [selected in the DevTools Elements panel]
```

**Sources:** [src/formatters/SnapshotFormatter.ts:39-55](), [src/formatters/SnapshotFormatter.ts:183-188](), [tests/formatters/snapshotFormatter.test.ts:44-50]()

## Element Resolution for Input Tools

Input tools (e.g., `click`, `type_text`, `hover`) resolve the snapshot-provided `uid` back to a live Puppeteer `ElementHandle`.

```mermaid
graph TD
    subgraph "ToolExecution"
        UID["Input Param: uid='1_3'"]
    end
    
    subgraph "McpPageState"
        Page["McpPage"]
        TS["TextSnapshot (textSnapshot field)"]
    end
    
    subgraph "ResolutionPipeline"
        GetPage["context.getSelectedMcpPage()"]
        MapLookup["Page.textSnapshot.idToNode.get(uid)"]
        LiveHandle["node.elementHandle()"]
    end
    
    UID --> GetPage
    GetPage --> MapLookup
    MapLookup --> LiveHandle
    LiveHandle --> Action["Puppeteer Action (e.g. pptrPage.click())"]
```

### Resolution Logic
The `McpPage` provides `getElementByUid(uid)`, which retrieves the node from the stored `textSnapshot.idToNode` map and calls the `elementHandle()` factory. [src/McpPage.ts:118](), [src/McpPage.ts:251-257](). The `elementHandle` is an asynchronous function that returns the live reference to the browser element. [src/types.js:25]()

**Sources:** [src/McpPage.ts:118-120](), [src/McpPage.ts:251-257](), [src/types.js:25]()

## Integration with DevTools Selection

The snapshot system tracks the element currently selected in the Chrome DevTools Elements panel.

1. **Detection**: During snapshot creation, the system retrieves `cdpBackendNodeId` from `DevToolsData` (which is populated via the `UniverseManager`). [src/TextSnapshot.ts:133-134]()
2. **Resolution**: It resolves this backend ID to the corresponding MCP `uid` by traversing the snapshot tree. [src/TextSnapshot.ts:136-138](), [src/TextSnapshot.ts:151-168]()
3. **Annotation**: The `SnapshotFormatter` appends ` [selected in the DevTools Elements panel]` to the line representing that specific node during stringification. [src/formatters/SnapshotFormatter.ts:45-47]()

**Sources:** [src/TextSnapshot.ts:133-140](), [src/TextSnapshot.ts:151-168](), [src/formatters/SnapshotFormatter.ts:45-47]()

## Summary of Key Classes and Functions

| Entity | Location | Role |
|--------|----------|------|
| `TextSnapshot` | `src/TextSnapshot.ts` | Orchestrates tree capture, stable ID assignment, and extra node insertion. [src/TextSnapshot.ts:17]() |
| `SnapshotFormatter` | `src/formatters/SnapshotFormatter.ts` | Generates string/JSON representations of the accessibility tree. [src/formatters/SnapshotFormatter.ts:10]() |
| `assignIds` | `src/TextSnapshot.ts` | Internal function that maps CDP backend IDs to stable MCP UIDs. [src/TextSnapshot.ts:73]() |
| `insertExtraNodes` | `src/TextSnapshot.ts` | Injects DOM nodes (e.g. from 3P tools) into the accessibility tree by finding closest ancestors. [src/TextSnapshot.ts:173]() |
| `McpPage.textSnapshot` | `src/McpPage.ts` | Stores the last captured snapshot for UID-to-element resolution. [src/McpPage.ts:118]() |

**Sources:** [src/TextSnapshot.ts:17](), [src/formatters/SnapshotFormatter.ts:10](), [src/TextSnapshot.ts:73](), [src/TextSnapshot.ts:173](), [src/McpPage.ts:118]()

---

# Page: McpResponse and Output Serialization

# McpResponse and Output Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/McpContext.ts](src/McpContext.ts)
- [src/McpResponse.ts](src/McpResponse.ts)
- [src/SlimMcpResponse.ts](src/SlimMcpResponse.ts)
- [src/tools/ToolDefinition.ts](src/tools/ToolDefinition.ts)
- [src/utils/pagination.ts](src/utils/pagination.ts)
- [tests/McpContext.test.ts](tests/McpContext.test.ts)
- [tests/McpResponse.test.ts](tests/McpResponse.test.ts)
- [tests/tools/console.test.js.snapshot](tests/tools/console.test.js.snapshot)
- [tests/tools/console.test.ts](tests/tools/console.test.ts)
- [tests/utils.ts](tests/utils.ts)

</details>



## Purpose and Scope
This page details the implementation of `McpResponse` and its subclass `SlimMcpResponse`, which orchestrate deferred data gathering, response serialization, pagination, and experimental compact encodings (`toon` and `gcf`) for the Chrome DevTools MCP server. 

For information on the underlying data collection systems, see [Data Collection System (3.6)](). For information on formatters used by the response system, see [Domain Formatters (3.7.3)]().

**Sources:** [src/McpResponse.ts:88-161](), [src/SlimMcpResponse.ts:11-25]()

---

## Architectural Overview: `McpResponse` and `SlimMcpResponse`

`McpResponse` implements a two-phase builder pattern. In the configuration phase, tool handlers invoke setter methods (such as `setIncludePages()`, `includeSnapshot()`, or `setIncludeNetworkRequests()`) to declare what domain data is required. In the execution phase, the `handle(context)` method lazily evaluates these requirements, queries the `McpContext` and associated collectors, and builds parallel representations: an array of MCP content items (`TextContent` or `ImageContent`) and a machine-readable `structuredContent` object.

`SlimMcpResponse` overrides `handle()` to bypass rich formatting and structured builders, returning a lightweight text payload constructed strictly from accumulated response lines [`src/SlimMcpResponse.ts:11-25]()`.

### Deferred Data Gathering Data Flow
Title: "Deferred Data Gathering in McpResponse.handle()"
```mermaid
graph TB
    subgraph "Code Entity Space"
        ToolHandler["Tool Handler"]
        McpResp["McpResponse.handle()"]
        Context["McpContext"]
        Paginate["paginate()"]
        Encoders["getToonEncode / getGcfEncode"]
    end

    ToolHandler -->|"Configure flags & IDs"| McpResp
    McpResp -->|"Lazy Evaluation"| Context
    Context -->|"Fetch pages, snapshots, logs"| McpResp
    McpResp -->|"Apply pagination options"| Paginate
    McpResp -->|"Format payload (default/toon/gcf)"| Encoders
    Encoders -->|"Return {content, structuredContent}"| ToolHandler
```

**Sources:** [src/McpResponse.ts:382-515](), [src/SlimMcpResponse.ts:11-25](), [src/utils/pagination.ts:22-62]()

---

## Text vs. StructuredContent Output

`McpResponse` translates domain objects into two distinct channels required by the Model Context Protocol:
1. **`content`**: An array of content nodes (primarily `TextContent` with Markdown formatting or `ImageContent` for screenshots) designed for consumption by LLM context windows [`src/McpResponse.ts:543-666]()`.
2. **`structuredContent`**: A serializable JSON object containing raw records, pagination metadata, and structured maps (e.g., accessibility nodes, console messages, or network entries) [`src/McpResponse.ts:681-800]()`.

`SlimMcpResponse` optimizes this process by collapsing both channels into a single plain-text string joined by newlines [`src/SlimMcpResponse.ts:16-23]()`.

**Sources:** [src/McpResponse.ts:543-800](), [src/SlimMcpResponse.ts:11-25]()

---

## Pagination Utilities

To prevent large context payloads when inspecting extensive domain data (such as network request logs or console message histories), response serialization delegates slicing and index validation to the `paginate()` utility function [`src/utils/pagination.ts:22-62]()`.

The pagination configuration accepts `PaginationOptions` (containing `pageIdx` and `pageSize`) and produces a `PaginationResult<Item>` structure:

```typescript
export interface PaginationResult<Item> {
  items: readonly Item[];
  currentPage: number;
  totalPages: number;
  hasNextPage: boolean;
  hasPreviousPage: boolean;
  startIndex: number;
  endIndex: number;
  invalidPage: boolean;
}
```
If no pagination parameters are supplied, `paginate()` returns the entire dataset with `totalPages: 1` and boundary indices set to cover all items [`src/utils/pagination.ts:28-39]()`.

**Sources:** [src/utils/pagination.ts:22-62]()

---

## Experimental Compact Encodings (`toon` and `gcf`)

`McpResponse` supports alternate data serialization formats defined by the `DataFormat` type (`'default' | 'toon' | 'gcf'`) [`src/McpResponse.ts:77]()`. 

When requested, the response serializes structured payloads using experimental compact encodings via `getToonEncode` and `getGcfEncode` imported from the third-party integration layer [`src/McpResponse.ts:44]()`. These encodings reduce token overhead for LLMs by stripping redundant keys and applying dense formatting rules to hierarchical diagnostics.

**Sources:** [src/McpResponse.ts:44](), [src/McpResponse.ts:77]()

---

# Page: Domain Formatters

# Domain Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formatters/CommentFormatter.ts](src/formatters/CommentFormatter.ts)
- [src/formatters/ConsoleFormatter.ts](src/formatters/ConsoleFormatter.ts)
- [src/formatters/CssFormatter.ts](src/formatters/CssFormatter.ts)
- [src/formatters/HeapSnapshotFormatter.ts](src/formatters/HeapSnapshotFormatter.ts)
- [src/formatters/IssueFormatter.ts](src/formatters/IssueFormatter.ts)
- [src/formatters/NetworkFormatter.ts](src/formatters/NetworkFormatter.ts)
- [src/third_party/index.ts](src/third_party/index.ts)
- [src/utils/text.ts](src/utils/text.ts)
- [tests/McpContext.test.js.snapshot](tests/McpContext.test.js.snapshot)
- [tests/formatters/CommentFormatter.test.js.snapshot](tests/formatters/CommentFormatter.test.js.snapshot)
- [tests/formatters/CommentFormatter.test.ts](tests/formatters/CommentFormatter.test.ts)
- [tests/formatters/ConsoleFormatter.test.js.snapshot](tests/formatters/ConsoleFormatter.test.js.snapshot)
- [tests/formatters/ConsoleFormatter.test.ts](tests/formatters/ConsoleFormatter.test.ts)
- [tests/formatters/ConsoleFormatterGrouping.test.ts](tests/formatters/ConsoleFormatterGrouping.test.ts)
- [tests/formatters/CssFormatter.test.js.snapshot](tests/formatters/CssFormatter.test.js.snapshot)
- [tests/formatters/CssFormatter.test.ts](tests/formatters/CssFormatter.test.ts)
- [tests/formatters/HeapSnapshotFormatter.test.js.snapshot](tests/formatters/HeapSnapshotFormatter.test.js.snapshot)
- [tests/formatters/HeapSnapshotFormatter.test.ts](tests/formatters/HeapSnapshotFormatter.test.ts)
- [tests/formatters/IssueFormatter.test.js.snapshot](tests/formatters/IssueFormatter.test.js.snapshot)
- [tests/formatters/IssueFormatter.test.ts](tests/formatters/IssueFormatter.test.ts)
- [tests/formatters/NetworkFormatter.test.ts](tests/formatters/NetworkFormatter.test.ts)
- [tests/mocks.ts](tests/mocks.ts)

</details>



This page details the implementation and data flow of the domain-specific formatting layer in `chrome-devtools-mcp`. Formatters are responsible for transforming raw CDP (Chrome DevTools Protocol), Puppeteer, and DevTools frontend internal models into clean, structured, agent-readable text (`toString()`, `toStringDetailed()`) and JSON objects (`toJSON()`, `toJSONDetailed()`).

---

## 1. NetworkFormatter

`NetworkFormatter` encapsulates HTTP request and response inspection, formatting network events into concise logs or detailed inspection payloads with support for header redaction and body persistence.

### Key Classes and Functions
- `NetworkFormatter` class defined in `[src/formatters/NetworkFormatter.ts:52-218]()`.
- `NetworkFormatter.from()` asynchronous factory: initializes the formatter and optionally loads detailed payloads via `[src/formatters/NetworkFormatter.ts:65-74]()`.
- `#loadDetailedData()`: fetches post data or response buffers, enforcing size limits (`BODY_CONTEXT_SIZE_LIMIT = 10000`) or writing them to disk if `requestFilePath` / `responseFilePath` are supplied with a `saveFile` callback [src/formatters/NetworkFormatter.ts:76-149]().
- `#redactNetworkHeaders()`: sanitizes sensitive headers using DevTools frontend helpers (`[src/formatters/NetworkFormatter.ts:169-181]()`).

### Data Flow & Serialization
1. **Concise View (`toJSON()`)**: Outputs HTTP method, full URL (with concise representation truncating strings exceeding `URL_CONTEXT_SIZE_LIMIT`), status code (or `[pending]` / error text), and UI selection flags [src/formatters/NetworkFormatter.ts:159-167]().
2. **Detailed View (`toJSONDetailed()`)**: Recursively processes `redirectChain()`, extracts request and response headers (optionally redacted), captures body content or file paths, and logs request failures [src/formatters/NetworkFormatter.ts:183-217]().

```mermaid
graph TD
    A["HTTPRequest"] -->|NetworkFormatter.from| B["NetworkFormatter"]
    B -->|options.fetchData=true| C["#loadDetailedData"]
    C -->|Has Post Data| D["Fetch/Save Request Body"]
    C -->|Has Response| E["Buffer Response / Save to File"]
    B -->|toJSON| F["NetworkRequestConcise"]
    B -->|toJSONDetailed| G["NetworkRequestDetailed"]
    G -->|Includes| H["Redirect Chain & Sanitized Headers"]

    Sources: [src/formatters/NetworkFormatter.ts:52-217]()
```

Sources: [src/formatters/NetworkFormatter.ts:52-218]()

---

## 2. ConsoleFormatter

`ConsoleFormatter` parses console messages and unhandled runtime exceptions (`UncaughtError`), producing structured diagnostics enriched with source-mapped stack traces, cause chains, and DevTools ignore-list filtering.

### Key Classes and Functions
- `ConsoleFormatter` class defined in `[src/formatters/ConsoleFormatter.ts:51-470]().`
- `ConsoleFormatter.from()`: processes `ConsoleMessage` or `UncaughtError` instances, querying `IgnoreListManager` to filter out ignore-listed frames [src/formatters/ConsoleFormatter.ts:87-187]().
- `SymbolizedError`: resolves error objects, stack traces, and `cause` property chains across targets [src/formatters/ConsoleFormatter.ts:116-124]().
- `createStackTraceForConsoleMessage`: integrates with DevTools frontend stack trace engines to reconstruct source-mapped positions [src/formatters/ConsoleFormatter.ts:171]() (`[src/devtools/DevtoolsUtils.js]()`).

### Grouping and Cause Chains
Console messages support chronological grouping and cause hierarchies. When an error encapsulates a nested exception via `cause`, `SymbolizedError` recursively traverses the cause chain, appending `Caused by:` annotations to the serialized output. Stack trace fragment separators (e.g., `--- setTimeout ---`, `--- await ---`) demarcate asynchronous boundaries.

```mermaid
graph TD
    A["ConsoleMessage | UncaughtError"] -->|ConsoleFormatter.from| B["ConsoleFormatter"]
    B -->|Check ignoreListManager| C["Filter Ignored Frames"]
    B -->|Resolve Arguments| D["Evaluate Remote Objects"]
    B -->|Fetch Stack Trace| E["SymbolizedError / createStackTraceForConsoleMessage"]
    E -->|Traverse Cause Chain| F["Format Nested Causes"]
    B -->|toStringDetailed| G["Structured Diagnostic Output"]

    Sources: [src/formatters/ConsoleFormatter.ts:51-187]()
```

Sources: [src/formatters/ConsoleFormatter.ts:51-470]()

---

## 3. IssueFormatter

`IssueFormatter` processes DevTools issue models (such as Content Security Policy violations, cookie issues, mixed content warnings, and header deprecations) into standardized agent-consumable text and JSON payloads.

### Key Classes and Functions
- `IssueFormatter` defined in `[src/formatters/IssueFormatter.ts]()`.
- Formats issue codes, descriptions, mitigation steps, and affected resource contexts (URLs, frame IDs, request IDs).

Sources: [src/formatters/IssueFormatter.ts]()

---

## 4. CssFormatter

`CssFormatter` processes matched style models from DevTools CSS agents to format the CSS cascade for specific element UIDs, including inline styles, matched rules, inheritance chains, pseudo-elements, at-rules, keyframes, and container queries.

### Key Classes and Functions
- `CssFormatter` class defined in `[src/formatters/CssFormatter.ts]()`.
- `CascadeRule` union type covering `NodeStyleRule`, `AnimationRule`, `MatchedRule`, `InheritedRule`, `PseudoElementRule`, `KeyframesRule`, `AtRule`, `PositionTryRule`, `PropertyRule`, and `FunctionRule` [src/formatters/CssFormatter.ts:180-190]().
- `CssPropertyStatus`: tracks property state as `'active'`, `'overloaded'`, `'invalid'`, or `'disabled'` [src/formatters/CssPropertyStatus:34-35]().
- `AncestorCSSRule`: represents ancestor at-rules enclosing a CSS rule, such as `@layer`, `@media`, `@supports`, `@container`, `@starting-style`, `@navigation`, and nesting selectors [src/formatters/CssFormatter.ts:37-70]().

### Container Queries & Ancestor At-Rules
When inspecting styles for elements governed by responsive container queries or nested within CSS layers and media queries, `CssFormatter` builds an hierarchical representation (`ancestors`) that reflects the nested scope indentation in `toString()` outputs. Container details associate query descriptors with matching container element UIDs [src/formatters/CssFormatter.ts:14-25]().

```mermaid
graph TD
    A["MatchedStyles Model"] -->|CssFormatter| B["Extract Cascade Rules"]
    B --> C["Matched / Inherited Rules"]
    B --> D["Pseudo-Element Rules"]
    B --> E["Ancestor At-Rules (@layer, @media, @container)"]
    C --> F["StructuredCssProperty Status (active/overloaded/invalid)"]
    E --> G["Hierarchical Indented Output"]

    Sources: [src/formatters/CssFormatter.ts:1-250]()
```

Sources: [src/formatters/CssFormatter.ts:1-1246]()

---

## 5. HeapSnapshotFormatter

`HeapSnapshotFormatter` converts heap snapshot aggregations, nodes, edges, retaining paths, and diff summaries into human-readable CSV or structured JSON formats.

### Key Classes and Functions
- `HeapSnapshotFormatter` class defined in `[src/formatters/HeapSnapshotFormatter.ts:135-449]()`.
- `formatName()`: truncates strings exceeding `MAX_NAME_LENGTH` (100 characters) and escapes control characters [src/formatters/HeapSnapshotFormatter.ts:33-40]().
- `formatNodes()`: formats node or edge lists into CSV tables [src/formatters/HeapSnapshotFormatter.ts:142-173]().
- `formatRetainingPaths()`: renders indented trees of retaining edges [src/formatters/HeapSnapshotFormatter.ts:175-199]().
- `collectRankedContexts()`: filters and sorts context analysis results by dead-field retained size scores [src/formatters/HeapSnapshotFormatter.ts:82-109]().

Sources: [src/formatters/HeapSnapshotFormatter.ts:1-449]()

---

## 6. CommentFormatter

`CommentFormatter` manages the serialization and formatting of DevTools comment threads and annotation notes attached to workspace sources, elements, or network items.

### Key Classes and Functions
- `CommentFormatter` defined in `[src/formatters/CommentFormatter.ts]()`.
- Coordinates with `DevToolsCommentBridge` to expose collaborative annotation threads to AI agents.

Sources: [src/formatters/CommentFormatter.ts]()

---

# Page: DevTools Frontend Integration

# DevTools Frontend Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [.prettierignore](.prettierignore)
- [scripts/clean-submodules.ts](scripts/clean-submodules.ts)
- [scripts/prepare.ts](scripts/prepare.ts)
- [src/devtools/DevToolsCommentBridge.ts](src/devtools/DevToolsCommentBridge.ts)
- [src/devtools/DevtoolsUtils.ts](src/devtools/DevtoolsUtils.ts)
- [src/devtools/McpHostBindingAdapter.ts](src/devtools/McpHostBindingAdapter.ts)
- [src/formatters/CssFormatter.ts](src/formatters/CssFormatter.ts)
- [src/third_party/devtools-formatter-worker.ts](src/third_party/devtools-formatter-worker.ts)
- [src/third_party/devtools-heap-snapshot-worker.ts](src/third_party/devtools-heap-snapshot-worker.ts)
- [src/third_party/index.ts](src/third_party/index.ts)
- [src/tools/comments.ts](src/tools/comments.ts)
- [src/types.ts](src/types.ts)
- [tests/devtools/DevToolsCommentBridge.test.ts](tests/devtools/DevToolsCommentBridge.test.ts)
- [tests/devtools/DevtoolsUtils.test.ts](tests/devtools/DevtoolsUtils.test.ts)
- [tests/formatters/CssFormatter.test.js.snapshot](tests/formatters/CssFormatter.test.js.snapshot)
- [tests/formatters/CssFormatter.test.ts](tests/formatters/CssFormatter.test.ts)
- [tests/mocks.ts](tests/mocks.ts)
- [tests/tools/comments.test.ts](tests/tools/comments.test.ts)

</details>



## Purpose and Scope
The DevTools Frontend Integration subsystem bridges `chrome-devtools-mcp` with the upstream `devtools-frontend` codebase via a git submodule, a centralized re-export barrel (`src/third_party/index.ts`) [src/third_party/index.ts:1-116](), universe management utilities (`DevtoolsUtils.ts`) [src/devtools/DevtoolsUtils.ts:1-206](), host binding adapters (`McpHostBindingAdapter.ts`), interactive comment bridges (`DevToolsCommentBridge.ts`), and dedicated background workers for heap snapshots and source formatting.

Sources: [src/third_party/index.ts:1-116](), [src/devtools/DevtoolsUtils.ts:1-206](), [scripts/prepare.ts:41-110]()

---

## Submodule Management and Sparse Checkout
The `third_party/devtools-frontend` directory is incorporated as a git submodule managed by `scripts/prepare.ts`. To avoid downloading the entire Chromium frontend history, the setup script uses a sparse checkout configuration targeting only `front_end/`, `/mcp/`, and `/extension-api/`, while excluding large non-essential panels and UI subtrees.

Title: Submodule Sparse Checkout Flow
```mermaid
graph TD
    "MainPrepare[scripts/prepare.ts]" -->|"ensureSubmodule()"| "CheckExists{existsSync mcp/mcp.ts}"
    "CheckExists" -->|"No"| "Clone[git clone --filter=blob:none]"
    "Clone" --> "SparseCheckout[git sparse-checkout set]"
    "SparseCheckout" --> "Absorb[git submodule absorbgitdirs]"
    "Absorb" --> "Update[git submodule update --init]"
    "CheckExists" -->|"Yes"| "Ready[Submodule Ready]"
    "Update" --> "Ready"
```
Sources: [scripts/prepare.ts:41-110]()

---

## Re-Export Barrel (`src/third_party/index.ts`)
`src/third_party/index.ts` serves as the single re-export module for external dependencies and the embedded DevTools namespace. This encapsulates version mismatches, provides polyfills via `core-js`, and bundles Lighthouse and DevTools SDK components [src/third_party/index.ts:1-116]().

| Export Category | Key Entities | Source File |
| :--- | :--- | :--- |
| **Puppeteer & CDP** | `puppeteer`, `CdpBrowser`, `CdpPage`, `CdpFrame`, `CDPSessionEvent`, `Locator` | [src/third_party/index.ts:46-70]() |
| **MCP SDK** | `McpServer`, `StdioServerTransport`, `CallToolResult`, `TextContent` | [src/third_party/index.ts:21-39]() |
| **Validation & CLI** | `zod`, `yargs`, `hideBin`, `semver`, `ajv` | [src/third_party/index.ts:13-20](), [src/third_party/index.ts:40-45]() |
| **Lighthouse** | `lighthouseRunner`, `generateReport` | [src/third_party/index.ts:99-114]() |
| **DevTools Namespace** | `export * as DevTools` | [src/third_party/index.ts:116-116]() |

Sources: [src/third_party/index.ts:1-116]()

---

## Universe Management and `DevtoolsUtils`
`DevtoolsUtils.ts` handles the creation of isolated DevTools "universes" (`createTargetUniverse`) and overrides global frontend settings (`overrideDevToolsGlobals`). Each browser page gets its own `Universe` instance equipped with a `TargetManager`, `SettingsStorage`, and configured source map settings [src/devtools/DevtoolsUtils.ts:27-206]().

Title: Universe Creation and Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace[Natural Language Space]"
        "CreateUniverse[Universe Initialization]"
        "GlobalOverrides[DevTools Globals Override]"
    end
    
    subgraph "CodeEntitySpace[Code Entity Space]"
        "CreateFn[createTargetUniverse]"
        "OverrideFn[overrideDevToolsGlobals]"
        "UniverseClass[DevTools.Foundation.Universe.Universe]"
        "ConnectionClass[DevTools.PuppeteerDevToolsConnection]"
        "SettingsClass[DevTools.Common.Settings.SettingsStorage]"
    end
    
    "CreateUniverse" --> "CreateFn"
    "GlobalOverrides" --> "OverrideFn"
    "CreateFn" --> "UniverseClass"
    "CreateFn" --> "ConnectionClass"
    "CreateFn" --> "SettingsClass"
```
Sources: [src/devtools/DevtoolsUtils.ts:27-206]()

Key implementation details in `overrideDevToolsGlobals` include installing `McpHostBindingAdapter`, suppressing CDP request errors, stubbing out network and audits agent invoke commands so Puppeteer retains control, and configuring the `FormatterWorkerPool` [src/devtools/DevtoolsUtils.ts:27-130]().

Sources: [src/devtools/DevtoolsUtils.ts:27-206](), [tests/devtools/DevtoolsUtils.test.ts:21-200]()

---

## Host Binding Adapter (`McpHostBindingAdapter`)
`McpHostBindingAdapter` implements the `InspectorFrontendHostAPI`, translating host requests from DevTools models into Node.js operations, such as loading external network resources (source maps, style sheets) and reporting platform metadata (`mac`, `windows`, `linux`) [src/devtools/McpHostBindingAdapter.ts:1-291]().

Sources: [src/devtools/McpHostBindingAdapter.ts:1-291](), [src/devtools/DevtoolsUtils.ts:32-34]()

---

## Comment Bridge and Interactive Debugging (`DevToolsCommentBridge`)
The `DevToolsCommentBridge` and associated tools (`open_devtools`, `get_devtools_comments`, `resolve_devtools_comment`, `reveal_in_devtools`) enable bidirectional communication between AI agents and an open DevTools window. Users can leave comments or markers in DevTools, which agents can inspect, reply to, and resolve [src/tools/comments.ts:1-226]().

Title: Comment Bridge and Tool Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Natural Language Space]"
        "OpenTool[Open DevTools Window]"
        "GetComments[Retrieve Comments]"
        "ResolveComment[Resolve Thread]"
        "RevealTarget[Reveal Element or Request]"
    end
    
    subgraph "CodeEntitySpace[Code Entity Space]"
        "OpenFn[open_devtools]"
        "GetFn[get_devtools_comments]"
        "ResolveFn[resolve_devtools_comment]"
        "RevealFn[reveal_in_devtools]"
        "BridgeClass[DevToolsCommentBridge]"
    end
    
    "OpenTool" --> "OpenFn"
    "GetComments" --> "GetFn"
    "GetFn" --> "BridgeClass"
    "ResolveComment" --> "ResolveFn"
    "RevealTarget" --> "RevealFn"
```
Sources: [src/tools/comments.ts:1-226](), [src/devtools/DevToolsCommentBridge.ts:1-100]()

Sources: [src/tools/comments.ts:1-226](), [src/devtools/DevToolsCommentBridge.ts:1-100](), [tests/tools/comments.test.ts:1-334]()

---

## Heap Snapshot and Formatter Workers
The integration layer relies on dedicated Web Workers for heavy computational tasks:
- **Formatter Worker (`src/third_party/devtools-formatter-worker.ts`)**: Handles syntax formatting and source expansion via `FormatterWorkerPool` [src/devtools/DevtoolsUtils.ts:125-129]().
- **Heap Snapshot Worker (`src/third_party/devtools-heap-snapshot-worker.ts`)**: Parses and analyzes V8 heap snapshots, calculating aggregate statistics, retainers, and dominators off the main execution thread.

Sources: [src/devtools/DevtoolsUtils.ts:125-129](), [src/third_party/devtools-formatter-worker.ts:1-8](), [src/third_party/devtools-heap-snapshot-worker.ts:1-8]()

---

# Page: Trace and Heap Snapshot Processors

# Trace and Heap Snapshot Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/profile/scenarios/performance_trace.ts](scripts/profile/scenarios/performance_trace.ts)
- [src/formatters/HeapSnapshotFormatter.ts](src/formatters/HeapSnapshotFormatter.ts)
- [src/processors/ChunkedTraceParser.ts](src/processors/ChunkedTraceParser.ts)
- [src/processors/HeapSnapshotManager.ts](src/processors/HeapSnapshotManager.ts)
- [src/processors/PerformanceTrace.ts](src/processors/PerformanceTrace.ts)
- [tests/formatters/HeapSnapshotFormatter.test.js.snapshot](tests/formatters/HeapSnapshotFormatter.test.js.snapshot)
- [tests/formatters/HeapSnapshotFormatter.test.ts](tests/formatters/HeapSnapshotFormatter.test.ts)
- [tests/processors/HeapSnapshotManager.test.ts](tests/processors/HeapSnapshotManager.test.ts)
- [tests/setup.ts](tests/setup.ts)
- [tests/trace-processing/ChunkedTraceParser.test.ts](tests/trace-processing/ChunkedTraceParser.test.ts)
- [tests/trace-processing/parse.test.ts](tests/trace-processing/parse.test.ts)

</details>



This page details the implementation of the processors subsystem located in `src/processors`, which is responsible for parsing and analyzing heavy performance trace files (`PerformanceTrace.ts`, `ChunkedTraceParser.ts`) and memory dump heap snapshots (`HeapSnapshotManager.ts`). These processors bridge raw CDP data streams and agent-driven analysis tools by utilizing the Chrome DevTools frontend engine (`DevTools.TraceEngine` and `DevTools.HeapSnapshotModel`).

---

## 1. Performance Trace Parsing Pipeline

The performance trace processing pipeline transforms raw Chrome DevTools Protocol (CDP) trace buffers into structured `TraceResult` models containing event graphs and performance insights (`DevTools.TraceEngine.Insights.Types.TraceInsightSets`) [src/processors/PerformanceTrace.ts:14-19]().

### Data Flow and Architecture

```mermaid
graph TD
    RawBuffer[""Raw Buffer (Uint8Array)""] -->|"parseTraceEventsFromBuffer()"| ChunkParser[""ChunkedTraceParser""]
    ChunkParser -->|"events & fileMetadata"| TraceModel[""TraceModel.createWithAllHandlers()""]
    TraceModel -->|"engine.parse()"| ParsedTrace[""ParsedTrace & Insights""]
    ParsedTrace -->|"getTraceSummary()"| SummaryMarkdown[""Markdown Summary""]
    ParsedTrace -->|"getInsightOutput()"| InsightMarkdown[""Insight Details""]

    subgraph "Code Entity Space"
        ChunkParser
        TraceModel
        ParsedTrace
    end

    subgraph "Natural Language Space"
        RawBuffer
        SummaryMarkdown
        InsightMarkdown
    end
```
**Sources:** [src/processors/PerformanceTrace.ts:53-104](), [src/processors/ChunkedTraceParser.ts:18-23]()

### Core Trace Functions

| Function / Interface | File Path | Role |
|:---|:---|:---|
| `parseRawTraceBuffer` | [src/processors/PerformanceTrace.ts:53-111]() | Decodes the trace buffer in chunks, instantiates a fresh `TraceModel`, and returns `TraceResult`. |
| `TraceResult` | [src/processors/PerformanceTrace.ts:14-19]() | Interface holding `parsedTrace` and `insights`. |
| `getTraceSummary` | [src/processors/PerformanceTrace.ts:126-138]() | Formats main thread call trees and network metrics into agent-readable Markdown using `PerformanceTraceFormatter`. |
| `getInsightOutput` | [src/processors/PerformanceTrace.ts:156-189]() | Extracts specific navigation insight sets and formats them with `PerformanceInsightFormatter`. |

**Sources:** [src/processors/PerformanceTrace.ts:14-189]()

---

## 2. Chunked Trace Parsing Architecture

Large performance traces frequently exceed V8 string length limits, triggering heap exhaustion when parsed with standard `JSON.parse()`. `ChunkedTraceParser.ts` implements a low-level memory-efficient state machine that scans raw byte buffers and decodes trace events in bounded batches [src/processors/ChunkedTraceParser.ts:8-11]().

### Implementation Mechanics

- **ASCII-Safe Byte Scanning:** The parser searches for standard ASCII delimiters (`0x22` quote, `0x5c` backslash, `0x7b` open brace, `0x5d` close bracket) directly on `Uint8Array` views [src/processors/ChunkedTraceParser.ts:59-66](). Because UTF-8 multi-byte code units reside entirely in the `0x80`-`0xFF` range, scanning for ASCII markers never misinterprets internal character bytes [src/processors/ChunkedTraceParser.ts:55-58]().
- **Batching Controls:** Configured via `ParsedTraceBuffer` options (`eventsPerBatch` defaulting to 10,000 events and `maxBatchBytes` defaulting to 32 MB), preventing memory spikes during string decoding [src/processors/ChunkedTraceParser.ts:28-53]().

```mermaid
graph TD
    Buffer[""Uint8Array Trace Buffer""] -->|"skipWhitespace()"| StateMachine[""State Machine Scanner""]
    StateMachine -->|"Extract JSON Array / Object"| Batcher[""Batcher (eventsPerBatch)""]
    Batcher -->|"TextDecoder.decode()"| JSONParse[""JSON.parse() per batch""]
    JSONParse -->|"Accumulate Events"| ParsedOutput[""ParsedTraceBuffer (events + metadata)""]

    subgraph "Code Entity Space"
        StateMachine
        Batcher
        JSONParse
    end

    subgraph "Natural Language Space"
        Buffer
        ParsedOutput
    end
```
**Sources:** [src/processors/ChunkedTraceParser.ts:28-88](), [src/processors/ChunkedTraceParser.ts:195-206]()

**Sources:** [src/processors/ChunkedTraceParser.ts:8-206](), [tests/trace-processing/ChunkedTraceParser.test.ts:14-41]()

---

## 3. Heap Snapshot Management & Analysis

`HeapSnapshotManager.ts` manages `.heapsnapshot` and `.heaptimeline` files, wrapping `DevTools.HeapSnapshotModel.HeapSnapshotProxy` to query memory graphs, compute class aggregates, build diffs, and resolve retainers [src/processors/HeapSnapshotManager.ts:51-68]().

### Session Isolation and Caching
- **Extension Validation:** Enforces strict `.heapsnapshot` or `.heaptimeline` file extensions [src/processors/HeapSnapshotManager.ts:53-56]().
- **Worker Management:** Loads snapshots into isolated DevTools worker proxies. If loading fails mid-stream, workers are immediately disposed to prevent memory leaks [src/processors/HeapSnapshotManager.ts:70-103](), [tests/processors/HeapSnapshotManager.test.ts:30-48]().
- **Deterministic Stable IDs:** Assigns stable integer IDs to every class aggregate across snapshots to ensure robust referencing by AI agents [src/processors/HeapSnapshotManager.ts:92-100](), [tests/processors/HeapSnapshotManager.test.ts:123-157]().

```mermaid
graph TD
    Manager[""HeapSnapshotManager""] -->|"getSnapshot()"| Validate[""hasValidHeapSnapshotExtension()""]
    Validate -->|"Cache Hit / Miss"| Loader[""#loadSnapshot()""]
    Loader -->|"Proxy Worker"| Aggregates[""aggregatesWithFilter()""]
    Aggregates -->|"Assign stableIdSymbol"| Result[""HeapSnapshotAggregateData""]

    subgraph "Code Entity Space"
        Manager
        Validate
        Loader
        Aggregates
    end

    subgraph "Natural Language Space"
        Result
    end
```
**Sources:** [src/processors/HeapSnapshotManager.ts:57-153](), [tests/processors/HeapSnapshotManager.test.ts:21-77]()

**Sources:** [src/processors/HeapSnapshotManager.ts:1-192](), [tests/processors/HeapSnapshotManager.test.ts:1-194]()

---

## 4. Heap Snapshot Inspection and Formatting

`HeapSnapshotFormatter.ts` converts complex heap data structures into clean tabular CSV or structured JSON formats suitable for LLM parsing [src/formatters/HeapSnapshotFormatter.ts:135-219]().

### Key Formatting Capabilities
- **Node & Edge Formatting:** Formats heap nodes, incoming/outgoing edges, and class distribution counts with byte sizes formatted via `DevTools.I18n.ByteUtilities.formatBytesToKb` [src/formatters/HeapSnapshotFormatter.ts:142-173]().
- **Retaining Paths:** Renders hierarchical retaining paths using indented edge type trees [src/formatters/HeapSnapshotFormatter.ts:175-199]().
- **Dominator Chains:** Outputs dominator tree hierarchies ordered by retained size [src/formatters/HeapSnapshotFormatter.ts:201-213]().
- **Snapshot Diffs:** Formats summary and detailed allocation/deletion comparisons between base and current heap snapshots [tests/formatters/HeapSnapshotFormatter.test.ts:171-215]().

**Sources:** [src/formatters/HeapSnapshotFormatter.ts:135-219](), [tests/formatters/HeapSnapshotFormatter.test.ts:117-215]()

---

# Page: Daemon System

# Daemon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BrowserManager.ts](src/BrowserManager.ts)
- [src/bin/chrome-devtools.ts](src/bin/chrome-devtools.ts)
- [src/config/cli-commands.ts](src/config/cli-commands.ts)
- [src/daemon/client.ts](src/daemon/client.ts)
- [src/daemon/daemon.ts](src/daemon/daemon.ts)
- [src/daemon/types.ts](src/daemon/types.ts)
- [src/daemon/utils.ts](src/daemon/utils.ts)
- [tests/browser.test.ts](tests/browser.test.ts)
- [tests/daemon/client.test.ts](tests/daemon/client.test.ts)
- [tests/daemon/symlink.test.ts](tests/daemon/symlink.test.ts)
- [tests/daemon/utils.test.ts](tests/daemon/utils.test.ts)
- [tests/e2e/chrome-devtools-start-stop.test.ts](tests/e2e/chrome-devtools-start-stop.test.ts)

</details>



## Overview and Purpose

The **Daemon System** provides an optional background process that maintains a persistent instance of the `chrome-devtools-mcp` server. By running as a daemon, the system avoids the overhead of launching a new browser connection and initializing the MCP server for every CLI invocation, enabling faster tool execution, interactive workflows, and session persistence across multiple `chrome-devtools` CLI commands.

The implementation resides under `src/daemon/` and interacts directly with the CLI binary (`src/bin/chrome-devtools.ts`) and the underlying MCP server architecture.

Sources: [src/bin/chrome-devtools.ts:16-58](), [src/daemon/daemon.ts:1-27]()

---

## Architecture and Code Entity Mapping

The daemon architecture bridges high-level CLI commands with background IPC communication over a platform-specific Unix domain socket or Windows named pipe.

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    CLI["Command-Line Interface"]
    ClientAPI["Daemon Client API"]
    BackgroundDaemon["Background Daemon Process"]
    SocketPipe["Unix Socket / Named Pipe"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    ChromeDevtoolsCLI["src/bin/chrome-devtools.ts"]
    ClientModule["src/daemon/client.ts\nstartDaemon() / sendCommand()"]
    DaemonScript["src/daemon/daemon.ts\nstartSocketServer()"]
    UtilsModule["src/daemon/utils.ts\ngetSocketPath() / getPidFilePath()"]
    TypesModule["src/daemon/types.ts\nDaemonMessage"]
  end

  CLI --> ChromeDevtoolsCLI
  ClientAPI --> ClientModule
  BackgroundDaemon --> DaemonScript
  SocketPipe --> UtilsModule

  ChromeDevtoolsCLI --> ClientModule
  ClientModule -->|IPC| DaemonScript
  DaemonScript --> TypesModule
```
Sources: [src/bin/chrome-devtools.ts:16-27](), [src/daemon/client.ts:110-195](), [src/daemon/daemon.ts:133-217](), [src/daemon/utils.ts:30-74](), [src/daemon/types.ts:7-18]()

---

## Daemon Lifecycle & PID File Security

The daemon manages its persistence using a PID file and platform-specific socket paths. Session scoping is supported via a `sessionId` parameter (derived from `CHROME_DEVTOOLS_MCP_SESSION_ID` or `--sessionId`), enabling multiple isolated daemon instances to run concurrently on the same machine [src/bin/chrome-devtools.ts:68-77](), [src/daemon/daemon.ts:39-40]().

### Path Resolution
Path logic is centralized in `src/utils/` and `src/daemon/utils.ts` to handle cross-platform differences between POSIX systems and Windows. POSIX implementations prioritize `XDG_RUNTIME_DIR` but fall back to `/tmp` to avoid path length limits for Unix domain sockets [src/daemon/utils.ts:46-67]().

| Entity | Windows Implementation | POSIX (macOS/Linux) Implementation |
| :--- | :--- | :--- |
| **Socket/Pipe** | `\\.\pipe\chrome-devtools-mcp[-sessionId]\server.sock` | `/tmp/chrome-devtools-mcp[-sessionId]-<uid>.sock` |
| **PID File** | `%TEMP%\chrome-devtools-mcp[-sessionId]\daemon.pid` | `/tmp/chrome-devtools-mcp[-sessionId]-<uid>/daemon.pid` |

Sources: [src/daemon/utils.ts:30-74]()

### Startup, Symlink Safety, and Security Checks
When the daemon script (`src/daemon/daemon.ts`) initializes, it establishes strict runtime environment validations to prevent symlink traversal and unauthorized access:

1.  **Directory Validation**: On POSIX systems, `daemon.ts` uses `fs.lstatSync()` on the PID directory (`pidDir`) to verify that it is not a symbolic link, is owned by the current user (`currentUserUid`), and does not have insecure permissions (rejecting group- or world-writable modes via `constants.S_IWGRP` and `constants.S_IWOTH`) [src/daemon/daemon.ts:50-89]().
2.  **PID File Creation**: The PID file is opened using `openSync()` with `constants.O_WRONLY | constants.O_CREAT | constants.O_TRUNC | constants.O_NOFOLLOW` and `0o600` permissions. The `O_NOFOLLOW` flag ensures that if an attacker creates a symbolic link at the PID file path pointing to a sensitive file, the open operation fails rather than overwriting the target file [src/daemon/daemon.ts:98-121]().
3.  **Process Liveness**: `isDaemonRunning(sessionId)` checks whether the process stored in `daemon.pid` is active by invoking `process.kill(pid, 0)` [src/daemon/utils.ts:96-108]().

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    PidLifecycle["PID File Lifecycle & Security"]
    SymlinkCheck["Symlink & Permission Safety"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    DaemonProcess["src/daemon/daemon.ts\nopenSync(..., O_NOFOLLOW)"]
    UtilsPid["src/daemon/utils.ts\nPidFilePath / getDaemonPid()"]
    ClientWait["src/daemon/client.ts\nwaitForFile() / waitForDaemonReady()"]
    TestSymlink["tests/daemon/symlink.test.ts\nsymlinkSync() / exitCode == 1"]
  end

  PidLifecycle --> UtilsPid
  SymlinkCheck --> DaemonProcess
  DaemonProcess --> TestSymlink
  ClientWait --> UtilsPid
```
Sources: [src/daemon/daemon.ts:46-130](), [src/daemon/utils.ts:70-108](), [src/daemon/client.ts:43-108](), [tests/daemon/symlink.test.ts:44-91]()

---

## DaemonMessage Protocol

Communication between the CLI client and the background daemon occurs over a Unix domain socket or named pipe using a JSON-serialized protocol wrapped in `PipeTransport` [src/daemon/client.ts:175-194](), [src/daemon/daemon.ts:213-240]().

### Message Schema
The protocol is defined by the `DaemonMessage` and `DaemonResponse` interfaces in `src/daemon/types.ts`:

*   **`invoke_tool`**: Requests execution of an MCP tool, containing `tool` (string name) and optional `args` (record) [src/daemon/types.ts:15-18]().
*   **`status`**: Requests runtime metadata including `pid`, `socketPath`, `startDate`, `version`, and startup arguments [src/daemon/types.ts:11-13](), [src/daemon/daemon.ts:184-196]().
*   **`stop`**: Requests graceful termination of the daemon process [src/daemon/types.ts:8-10](), [src/daemon/daemon.ts:173-183]().

Responses are returned via `DaemonResponse`, encapsulating `success`, `result` (stringified tool output), and `error` [src/daemon/types.ts:20-25]().

Sources: [src/daemon/types.ts:7-33](), [src/daemon/client.ts:175-194](), [src/daemon/daemon.ts:158-211]()

---

## Client API & Command Proxying

The client module (`src/daemon/client.ts`) and CLI runner (`src/bin/chrome-devtools.ts`) manage daemon lifecycle operations and tool call dispatching.

### Key Client Functions
*   **`startDaemon(mcpArgs: string[], sessionId: string)`**: Checks if the daemon is running; if not, spawns `src/daemon/daemon.ts` as a detached child process using `child_process.spawn()`, passing session identification and arguments. It then awaits file creation and health readiness via `waitForFile()` and `waitForDaemonReady()` [src/daemon/client.ts:79-146]().
*   **`sendCommand(command: DaemonMessage, sessionId: string, timeout)`**: Opens a TCP/Unix connection to `getSocketPath(sessionId)`, instantiates a `PipeTransport`, sends the JSON-serialized `DaemonMessage`, and awaits the response with a timeout (default 60 seconds) [src/daemon/client.ts:153-195]().
*   **`stopDaemon(sessionId: string)`**: Sends the `stop` command and polls for PID file removal, falling back to `SIGKILL` if necessary [src/daemon/client.ts:197-227]().

### CLI Integration
When users execute commands via `chrome-devtools`, `src/bin/chrome-devtools.ts` automatically verifies daemon status, starts the daemon if needed, and proxies tool calls directly through the daemon socket [src/bin/chrome-devtools.ts:45-58]().

Sources: [src/bin/chrome-devtools.ts:45-58](), [src/daemon/client.ts:79-227](), [src/daemon/utils.ts:76-108]()

---

# Page: Telemetry System

# Telemetry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/update_metrics.ts](scripts/update_metrics.ts)
- [src/telemetry/ClearcutLogger.ts](src/telemetry/ClearcutLogger.ts)
- [src/telemetry/WatchdogClient.ts](src/telemetry/WatchdogClient.ts)
- [src/telemetry/errors.ts](src/telemetry/errors.ts)
- [src/telemetry/flagUtils.ts](src/telemetry/flagUtils.ts)
- [src/telemetry/metricsRegistry.ts](src/telemetry/metricsRegistry.ts)
- [src/telemetry/persistence.ts](src/telemetry/persistence.ts)
- [src/telemetry/transformation.ts](src/telemetry/transformation.ts)
- [src/telemetry/types.ts](src/telemetry/types.ts)
- [src/telemetry/watchdog/ClearcutSender.ts](src/telemetry/watchdog/ClearcutSender.ts)
- [src/telemetry/watchdog/main.ts](src/telemetry/watchdog/main.ts)
- [tests/McpServer.test.ts](tests/McpServer.test.ts)
- [tests/e2e/telemetry.test.ts](tests/e2e/telemetry.test.ts)
- [tests/telemetry/ClearcutLogger.test.ts](tests/telemetry/ClearcutLogger.test.ts)
- [tests/telemetry/WatchdogClient.test.ts](tests/telemetry/WatchdogClient.test.ts)
- [tests/telemetry/flagUtils.test.ts](tests/telemetry/flagUtils.test.ts)
- [tests/telemetry/metricsRegistry.test.ts](tests/telemetry/metricsRegistry.test.ts)
- [tests/telemetry/persistence.test.ts](tests/telemetry/persistence.test.ts)
- [tests/telemetry/transformation.test.ts](tests/telemetry/transformation.test.ts)

</details>



This leaf page details the telemetry architecture of `chrome-devtools-mcp` located in `src/telemetry`. It covers event coordination via `ClearcutLogger`, parameter sanitization and transformation routines, flag usage metrics, JSON metric registries, local persistence, error code categorization, the watchdog subprocess communication model, and opt-out mechanisms.

---

## 1. Overview and Data Flow

The telemetry system captures anonymous tool invocations, server lifecycle milestones (start, error, shutdown), and CLI/server flag usage. To prevent blocking the main MCP server event loop and isolate network activities, log events are batched and shipped asynchronously via an IPC channel to a dedicated background watchdog subprocess, which ultimately uploads batches to the Clearcut backend endpoint.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AIClientToolCall"] --> B["ToolHandlerExecution"]
    end

    subgraph "CodeEntitySpace"
        B --> C["ClearcutLogger.logToolInvocation"]
        C --> D["transformation.ts:sanitizeParams"]
        C --> E["WatchdogClient.send"]
        E --> F["WatchdogProcess (src/telemetry/watchdog/main.ts)"]
        F --> G["ClearcutSender.enqueueEvent"]
        G --> H["ClearcutSender.#flush"]
        H --> I["Fetch Clearcut Endpoint"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/telemetry/ClearcutLogger.ts:1-216](), [src/telemetry/WatchdogClient.ts:1-85](), [src/telemetry/watchdog/ClearcutSender.ts:42-108]()

---

## 2. ClearcutLogger and Event Types

The core logging facade is implemented by `ClearcutLogger` in `src/telemetry/ClearcutLogger.ts`. It acts as a singleton managed via static initialization and test-reset hooks [src/telemetry/ClearcutLogger.ts:86-110]().

### Client Identification (`setClientName`)
When a connection is established, the client name string is normalized and mapped to an enumeration value (`McpClient`) [src/telemetry/ClearcutLogger.ts:137-165]() defined in [src/telemetry/types.ts:97-111](). Recognized clients include Claude Code, Claude Desktop, Gemini CLI, OpenCode, Codex, and GitHub Copilot. Unrecognized clients are scrubbed through `sanitizeClientName` [src/telemetry/transformation.ts:34-43]().

### Protobuf-Like Interfaces
Payload structures mirror Google Clearcut log extensions (`ChromeDevToolsMcpExtension`) defined in [src/telemetry/types.ts:10-22](). Supported event categories include:
- `ToolInvocation`: Tool name, success status, bucketized latency, parameters, and context [src/telemetry/types.ts:46-52]().
- `ServerStart`: Flag usage statistics [src/telemetry/types.ts:54-56]().
- `DailyActive` & `ToolActive`: Activity pacing metrics [src/telemetry/types.ts:58-64]().
- `ServerError`: Error code categorization [src/telemetry/types.ts:28-31]().

Sources: [src/telemetry/ClearcutLogger.ts:89-216](), [src/telemetry/types.ts:10-122]()

---

## 3. Data Transformation and Sanitization

To preserve user privacy, all sensitive parameters and identifiers undergo strict sanitization before telemetry emission in `src/telemetry/transformation.ts`.

### Parameter Blocklisting and Type Mapping
- Parameters such as `uid`, `reqid`, and `msgid` are dropped via `PARAM_BLOCKLIST` [src/telemetry/transformation.ts:45]().
- Strings are transformed into their length equivalents (`_length`) and bucketized via `bucketize()` [src/telemetry/transformation.ts:163-176]().
- Arrays are converted to item counts (`_count`) [src/telemetry/transformation.ts:171]().
- Latency measurements are mapped to predefined buckets (`LATENCY_BUCKETS`) ranging from 50ms to 10,000ms [src/telemetry/transformation.ts:13-22]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        J["RawToolParams"] --> K["sanitizeParams"]
        K --> L{"Check PARAM_BLOCKLIST"}
        L -- "Is uid/reqid/msgid" --> M["DropParameter"]
        L -- "Allowed Parameter" --> N{"Inspect Zod Type"}
        N -- "ZodString" --> O["ComputeStringLength & bucketize"]
        N -- "ZodArray" --> P["ComputeArrayCount"]
        N -- "ZodNumber/Boolean/Enum" --> Q["PreservePrimitiveValue"]
        O --> R["SanitizedToolParams"]
        P --> R
        Q --> R
    end

    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
    style M fill:none,stroke:#000,stroke-width:1px
    style N fill:none,stroke:#000,stroke-width:1px
    style O fill:none,stroke:#000,stroke-width:1px
    style P fill:none,stroke:#000,stroke-width:1px
    style Q fill:none,stroke:#000,stroke-width:1px
    style R fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/telemetry/transformation.ts:13-242]()

---

## 4. Flag Usage and Metrics Registry

Metrics definition schemas and automated generators ensure synchronization between server capabilities and telemetry reporting.

### Flag Usage (`flagUtils.ts`)
`computeFlagUsage` inspects parsed CLI arguments against `mcpOptions` [src/telemetry/flagUtils.ts:41-75](). Boolean flags are recorded directly, while enumeration choices are formatted in uppercase via `formatEnumChoice` [src/telemetry/flagUtils.ts:22-26](). Presence flags (`{flag_name}_present`) are emitted whenever a user explicitly supplies an argument or overrides a default value [src/telemetry/flagUtils.ts:57-59]().

### Metrics Registry (`metricsRegistry.ts` & JSON Files)
Tools and flag schemas are codified into static definitions stored at:
- `src/telemetry/tool_call_metrics.json`
- `src/telemetry/flag_usage_metrics.json`

The maintenance script `scripts/update_metrics.ts` regenerates and merges these files against current tool registrations and CLI configuration definitions [scripts/update_metrics.ts:31-101]().

Sources: [src/telemetry/flagUtils.ts:1-126](), [scripts/update_metrics.ts:31-135]()

---

## 5. State Persistence and Error Codes

### Local State Persistence (`persistence.ts`)
`FilePersistence` manages persistent telemetry records (such as `lastActive` and `lastToolCall timestamps`) stored inside local state files (`telemetry_state.json`) [tests/telemetry/persistence.test.ts:54](). Corruption or disk read/write failures trigger explicit error logging via structured `ErrorCode` values [tests/telemetry/persistence.test.ts:61-63]().

### Error Codes (`errors.ts`)
The `ErrorCode` enum enumerates failure modes, such as persistence read/save failures [src/telemetry/errors.ts:13-17](). `scripts/update_metrics.ts` validates that all enum identifiers follow sequential indexing starting at `0` and omit underscores preceding numbers [scripts/update_metrics.ts:103-127]().

Sources: [src/telemetry/persistence.ts:1-100](), [src/telemetry/errors.ts:1-17](), [tests/telemetry/persistence.test.ts:20-184]()

---

## 6. Watchdog Subprocess and Clearcut Sender

To prevent network operations from impacting MCP response latency, the `WatchdogClient` communicates with a background subprocess (`src/telemetry/watchdog/main.ts`) via IPC channels [src/telemetry/WatchdogClient.ts:1-50]().

### ClearcutSender (`ClearcutSender.ts`)
The `ClearcutSender` class buffers telemetry events up to `MAX_BUFFER_SIZE` (1000 items) [src/telemetry/watchdog/ClearcutSender.ts:25](). Batches are flushed periodically or upon receiving a shutdown signal (`sendShutdownEvent`) [src/telemetry/watchdog/ClearcutSender.ts:88-108](). Transient network errors (status codes 500+ or 429) trigger re-queuing, whereas permanent errors drop the batch [src/telemetry/watchdog/ClearcutSender.ts:138-148]().

Sources: [src/telemetry/WatchdogClient.ts:1-80](), [src/telemetry/watchdog/ClearcutSender.ts:42-257]()

---

## 7. Opt-Out Behavior

Telemetry collection can be completely disabled by setting specific environment variables. The configuration parser checks for opt-out flags such as `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS` [tests/McpServer.test.ts:40](). When enabled or opted-out, instantiation of the `ClearcutLogger` is bypassed or its event dispatching is suppressed.

Sources: [tests/McpServer.test.ts:36-42]()

---

# Page: Tool Reference

# Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool-reference.md](docs/tool-reference.md)
- [src/telemetry/tool_call_metrics.json](src/telemetry/tool_call_metrics.json)
- [src/tools/memory.ts](src/tools/memory.ts)
- [src/tools/tools.ts](src/tools/tools.ts)
- [tests/tools/memory.test.ts](tests/tools/memory.test.ts)

</details>



This page serves as the parent reference section for all tools exposed by the `chrome-devtools-mcp` server. Tools are the primary mechanism through which AI clients interact with Chrome browser instances, allowing them to automate inputs, navigate pages, emulate device conditions, analyze performance, inspect networks, debug scripts, examine memory, and manage extensions or Progressive Web Apps.

For details on how tools are registered and initialized, see [Application Entry Points](#3.2). For information on how tool calls are dispatched and validated, see [Tool Execution Pipeline](#3.4).

## Tool System Architecture

The tool system uses a modular definition pattern where each tool is constructed via helper functions (`defineTool` or `definePageTool`) and registered dynamically into the MCP server instance based on runtime flags and configuration.

### Code-to-System Mapping: Tool Definition
The following diagram bridges high-level agent concepts to the corresponding TypeScript entities and handlers in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space (AI Agent / User)"
        [NL_Tool] -- "maps to" --> [DefinePageTool]
        [NL_Params] -- "validated by" --> [ZodSchema]
    end

    subgraph "Code Entity Space (TypeScript)"
        [ToolDef] ["ToolDefinition (Interface)"]
        [DefinePageTool] ["definePageTool (Function)"]
        [ZodSchema] ["schema (ZodObject)"]
        [Handler] ["handler (Async Function)"]
        [McpContext] ["McpContext (Class)"]
        [McpResponse] ["McpResponse (Class)"]
    end

    [DefinePageTool] -- "produces" --> [ToolDef]
    [ToolDef] -- "contains" --> [Handler]
    [Handler] -- "uses" --> [McpContext]
    [Handler] -- "populates" --> [McpResponse]
```
Sources: [src/tools/ToolDefinition.ts:1-60](), [src/index.ts:1-50]()

### Tool Handler Interface
Tool execution handlers are asynchronous functions receiving a structured request context, response wrapper, and system state manager:

| Parameter | Type | Description |
|-----------|------|-------------|
| `request` | `Request<Schema>` | Contains `params` validated against the tool's Zod schema and target `page` references [src/tools/ToolDefinition.ts:1-60](). |
| `response` | `McpResponse` | Aggregates response output lines, snapshots, and binary attachments [src/McpResponse.ts:1-50](). |
| `context` | `McpContext` | Manages page lifecycle, workspace security checks, and heap snapshot caches [src/McpContext.ts:1-80](). |

Sources: [src/tools/ToolDefinition.ts:1-60](), [src/McpResponse.ts:1-50](), [src/McpContext.ts:1-80]()

## Tool Categories and Filtering

The server aggregates tools using `createTools`, filtering capabilities according to CLI flags and internal category definitions [src/tools/tools.ts:32-63]().

### Code-to-System Mapping: Category Mapping
This diagram illustrates how command-line flags and internal category constants map to individual tool modules inside `src/tools/`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        [AgentFeatureRequest] ["Feature Request"]
    end

    subgraph "Code Entity Space (TypeScript)"
        [FlagMem] ["ParsedArguments.memoryDebugging"]
        [MOD_MEM] ["memory.ts"]
        [CreateTools] ["createTools(args)"]
        [ToolList] ["Array<ToolDefinition>"]
    end

    [AgentFeatureRequest] -- "requires flag" --> [FlagMem]
    [FlagMem] -- "conditionally loads" --> [MOD_MEM]
    [MOD_MEM] -- "defines" --> [CreateTools]
    [CreateTools] -- "returns" --> [ToolList]
```
Sources: [src/tools/tools.ts:32-63](), [src/tools/memory.ts:33-72]()

### Category Summary
Tools are grouped into distinct functional categories, many of which require explicit enabling flags:

| Category | Description | Enabling Flag / Condition |
|----------|-------------|----------------------------|
| **Input Automation** | Element interaction (`click`, `fill`, `drag`, etc.) | None (Default) |
| **Navigation & Pages** | Page lifecycle and tab management | None (Default) |
| **Emulation** | Network conditions, CPU throttling, geolocation | None (Default) |
| **Performance Analysis** | Tracing, insight analysis, Lighthouse | None (Default) |
| **Network Inspection** | HTTP request and response tracking | None (Default) |
| **Debugging & Scripting** | Script execution, snapshots, screenshots | None (Default) |
| **Console Messages** | Console log filtering and error inspection | None (Default) |
| **CSS Inspection** | Cascade and rule evaluation via CDP | None (Default) |
| **Memory Debugging** | Heap snapshots, retainers, and dominator analysis | `--memoryDebugging` [src/tools/memory.ts:70-72]() |
| **Extensions** | Chrome extension loading and management | `--categoryExtensions` |
| **Third-Party Tools** | Third-party developer tool execution | `--categoryExperimentalThirdParty` |
| **WebMCP** | In-page tool integration | `--categoryExperimentalWebmcp` |
| **PWA Automation** | Progressive Web App lifecycle tools | `--categoryPwa` |
| **DevTools Comments** | Comment thread resolution and inspection | None (Default) |

Sources: [docs/tool-reference.md:5-75](), [src/tools/tools.ts:32-63](), [src/tools/memory.ts:33-72]()

## Slim Mode
When operating in resource-constrained contexts, the server supports a `--slim` mode which restricts the registered toolset to a minimal set defined in `src/tools/slim/tools.ts`, reducing token overhead for connected LLMs [src/tools/tools.ts:26-49]().

Sources: [src/tools/tools.ts:26-49]()

## Child Pages

For comprehensive parameter listings, schemas, and usage instructions, see the following child pages:

- [Tool Categories Overview](#4.1) — Cross-cutting concepts (`uid`, `pageId`, `filePath`, timeout, `includeSnapshot`).
- [Input Automation Tools](#4.2) — `click`, `drag`, `fill`, `fill_form`, `handle_dialog`, `hover`, `press_key`, `type_text`, `upload_file`, `click_at`.
- [Navigation and Page Management](#4.3) — `close_page`, `list_pages`, `navigate_page`, `new_page`, `select_page`, `wait_for`.
- [Emulation Tools](#4.4) — `emulate` and `resize_page`.
- [Performance Analysis Tools](#4.5) — `performance_start_trace`, `performance_stop_trace`, `performance_analyze_insight`, `lighthouse_audit`.
- [Network Inspection Tools](#4.6) — `list_network_requests` and `get_network_request`.
- [Debugging and Scripting Tools](#4.7) — `evaluate_script`, `take_screenshot`, `take_snapshot`, `screencast_start`, `screencast_stop`.
- [Console Tools](#4.8) — `list_console_messages` and `get_console_message`.
- [CSS Inspection Tools](#4.9) — `get_css_styles` and cascade inspection.
- [Memory Debugging Tools](#4.10) — Heap snapshot tool suite (`take_heapsnapshot`, `get_heapsnapshot_summary`, `get_heapsnapshot_details`, etc.) [src/tools/memory.ts:33-211]().
- [Extensions and Third-Party Tools](#4.11) — Extension management, 3P developer tools, and WebMCP.
- [PWA Automation Tools](#4.12) — `install_pwa`, `uninstall_pwa`, `launch_pwa`, `get_os_app_state`.
- [DevTools Comments and Reveal Tools](#4.13) — Comment threads and `reveal_in_devtools`.

Sources: [docs/tool-reference.md:1-75](), [src/tools/memory.ts:33-211]()

---

# Page: Tool Categories Overview

# Tool Categories Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/slim-tool-reference.md](docs/slim-tool-reference.md)
- [docs/tool-reference.md](docs/tool-reference.md)
- [src/config/puppeteer-options.ts](src/config/puppeteer-options.ts)
- [src/config/tool-options.ts](src/config/tool-options.ts)
- [src/telemetry/tool_call_metrics.json](src/telemetry/tool_call_metrics.json)
- [src/tools/categories.ts](src/tools/categories.ts)
- [src/tools/memory.ts](src/tools/memory.ts)
- [src/tools/slim/tools.ts](src/tools/slim/tools.ts)
- [src/utils/url.ts](src/utils/url.ts)
- [tests/tools/memory.test.ts](tests/tools/memory.test.ts)
- [tests/tools/slim/tools.test.js.snapshot](tests/tools/slim/tools.test.js.snapshot)
- [tests/tools/slim/tools.test.ts](tests/tools/slim/tools.test.ts)
- [tests/utils/url.test.ts](tests/utils/url.test.ts)

</details>



This page introduces the tool categorization system used by `chrome-devtools-mcp`. The system organizes tools across functional categories, each targeting a specific automation domain. Category-based configuration allows selective enabling or disabling of tool groups via CLI flags, and a specialized "slim mode" provides a minimal footprint for specific LLM contexts.

## Category System Overview

The tool categorization system serves three primary purposes:

1.  **Logical Organization**: Groups related tools by functional domain (input automation, network inspection, etc.) defined in the `ToolCategory` enum [src/tools/categories.ts:7-19]().
2.  **Selective Enabling**: Allows clients to enable or disable entire categories via CLI flags (e.g., `--categoryPerformance`, `--categoryNetwork`), reducing tool surface area and token usage [src/tools/categories.ts:7-19]().
3.  **Documentation Structure**: Provides a hierarchical organization for tool reference documentation [docs/tool-reference.md:1-75]().

Categories are fixed at design time. The category membership of each tool is determined by its functional purpose. Some categories, such as `EXTENSIONS` (`extensions`), `THIRD_PARTY` (`experimentalThirdParty`), `WEBMCP` (`experimentalWebmcp`), and `PWA` (`pwa`), are off by default and require explicit flags to enable [src/tools/categories.ts:7-19]().

**Sources:** [src/tools/categories.ts:7-19](), [docs/tool-reference.md:1-75]()

## Tool Distribution by Category

The following diagram maps the relationship between the natural language categories and the code entities (tool names) defined in the system.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        InputCat["Input automation"]
        NavCat["Navigation automation"]
        EmulCat["Emulation"]
        PerfCat["Performance"]
        NetCat["Network"]
        DebugCat["Debugging"]
        MemCat["Memory"]
        ExtCat["Extensions"]
        WebMcpCat["WebMCP"]
        ThirdPartyCat["Third-party"]
        PwaCat["Progressive Web Apps"]
    end

    subgraph "Code_Entity_Space_Tool_Names"
        InputCat --> "click"
        InputCat --> "drag"
        InputCat --> "fill"
        InputCat --> "fill_form"
        InputCat --> "handle_dialog"
        InputCat --> "hover"
        InputCat --> "press_key"
        InputCat --> "type_text"
        InputCat --> "upload_file"
        InputCat --> "click_at"
        
        NavCat --> "close_page"
        NavCat --> "list_pages"
        NavCat --> "navigate_page"
        NavCat --> "new_page"
        NavCat --> "select_page"
        NavCat --> "wait_for"
        
        EmulCat --> "emulate"
        EmulCat --> "resize_page"
        
        PerfCat --> "performance_analyze_insight"
        PerfCat --> "performance_start_trace"
        PerfCat --> "performance_stop_trace"
        
        NetCat --> "get_network_request"
        NetCat --> "list_network_requests"
        
        DebugCat --> "evaluate_script"
        DebugCat --> "get_console_message"
        DebugCat --> "lighthouse_audit"
        DebugCat --> "list_console_messages"
        DebugCat --> "take_screenshot"
        DebugCat --> "take_snapshot"
        DebugCat --> "screencast_start"
        DebugCat --> "screencast_stop"

        MemCat --> "take_heapsnapshot"
        MemCat --> "close_heapsnapshot"
        MemCat --> "compare_heapsnapshots"
        MemCat --> "get_heapsnapshot_class_nodes"
        MemCat --> "get_heapsnapshot_details"
        MemCat --> "get_heapsnapshot_dominators"
        MemCat --> "get_heapsnapshot_duplicate_strings"
        MemCat --> "get_heapsnapshot_edges"
        MemCat --> "get_heapsnapshot_object_details"
        MemCat --> "get_heapsnapshot_retainers"
        MemCat --> "get_heapsnapshot_retaining_paths"
        MemCat --> "get_heapsnapshot_summary"
        MemCat --> "query_heapsnapshot_objects"

        ExtCat --> "install_extension"
        ExtCat --> "list_extensions"
        ExtCat --> "reload_extension"
        ExtCat --> "trigger_extension_action"
        ExtCat --> "uninstall_extension"

        ThirdPartyCat --> "execute_3p_developer_tool"
        ThirdPartyCat --> "list_3p_developer_tools"

        WebMcpCat --> "execute_webmcp_tool"
        WebMcpCat --> "list_webmcp_tools"

        PwaCat --> "get_os_app_state"
        PwaCat --> "install_pwa"
        PwaCat --> "launch_pwa"
        PwaCat --> "uninstall_pwa"
    end
```

**Sources:** [docs/tool-reference.md:5-75](), [src/tools/categories.ts:7-19]()

## Cross-Cutting Concepts

Several parameters and concepts appear across multiple categories to maintain a consistent API.

| Concept | Parameter | Description |
| :--- | :--- | :--- |
| **Element Identity** | `uid` | A unique identifier for a DOM element, obtained from a `take_snapshot` call. Used by input tools to target elements [docs/tool-reference.md:85](). |
| **Page Identity** | `pageId` | A numeric ID for a specific browser tab, obtained from `list_pages`. Used to target specific tabs [docs/tool-reference.md:84](). |
| **Persistence** | `filePath` | A local path where the tool should save its output (e.g., screenshots, traces, heap snapshots) [src/tools/memory.ts:41-44](). |
| **Control Flow** | `timeout` | Maximum wait time in milliseconds for navigation or action completion [src/tools/slim/tools.ts:63-65](). |
| **Feedback Loop** | `includeSnapshot` | A boolean that, when true, triggers an automatic accessibility snapshot in the tool response to help the agent verify the state [docs/tool-reference.md:87](). |

**Sources:** [docs/tool-reference.md:84-87](), [src/tools/memory.ts:41-44](), [src/tools/slim/tools.ts:63-65]()

## Category Breakdown

### Input Automation (10 tools)
Simulates user input actions including mouse operations, keyboard input, and complex form interactions.
*   **Key tools:** `click`, `drag`, `fill`, `fill_form`, `handle_dialog`, `hover`, `press_key`, `type_text`, `upload_file`, `click_at`.
*   **Sources:** [docs/tool-reference.md:5-15](), [src/telemetry/tool_call_metrics.json:3-43]()

### Navigation Automation (6 tools)
Controls browser page lifecycle and URL navigation. Includes tools for listing pages, creating/closing tabs, selecting active pages, and navigating.
*   **Key tools:** `close_page`, `list_pages`, `navigate_page`, `new_page`, `select_page`, `wait_for`.
*   **Sources:** [docs/tool-reference.md:16-22](), [src/telemetry/tool_call_metrics.json:45-52]()

### Emulation (2 tools)
Configures environment overrides such as network conditions, CPU throttling, and viewport dimensions.
*   **Key tools:** `emulate`, `resize_page`.
*   **Sources:** [docs/tool-reference.md:23-25](), [src/telemetry/tool_call_metrics.json:75-110]()

### Performance (3 tools)
Provides tracing and performance insights. Includes the `performance_analyze_insight` tool which uses the DevTools Trace Engine.
*   **Key tools:** `performance_analyze_insight`, `performance_start_trace`, `performance_stop_trace`.
*   **Sources:** [docs/tool-reference.md:26-29]()

### Network (2 tools)
Inspects HTTP traffic, allowing retrieval of request metadata and bodies.
*   **Key tools:** `get_network_request`, `list_network_requests`.
*   **Sources:** [docs/tool-reference.md:30-32](), [src/telemetry/tool_call_metrics.json:215-230]()

### Debugging and Console (9 tools)
General-purpose tools for script execution, visual verification (screenshots), and inspecting console logs or Lighthouse audits.
*   **Key tools:** `evaluate_script`, `get_console_message`, `get_css_styles`, `lighthouse_audit`, `list_console_messages`, `take_screenshot`, `take_snapshot`, `screencast_start`, `screencast_stop`.
*   **Sources:** [docs/tool-reference.md:33-42](), [src/telemetry/tool_call_metrics.json:121-156]()

### Memory (14 tools)
Comprehensive suite for heap analysis. Requires the `--memoryDebugging` flag for analysis tools.
*   **Key tools:** `take_heapsnapshot`, `analyze_heapsnapshot_contexts`, `close_heapsnapshot`, `compare_heapsnapshots`, `get_heapsnapshot_class_nodes`, `get_heapsnapshot_details`, `get_heapsnapshot_dominators`, `get_heapsnapshot_duplicate_strings`, `get_heapsnapshot_edges`, `get_heapsnapshot_object_details`, `get_heapsnapshot_retainers`, `get_heapsnapshot_retaining_paths`, `get_heapsnapshot_summary`, `query_heapsnapshot_objects`.
*   **Sources:** [docs/tool-reference.md:43-57](), [src/tools/memory.ts:33-211]()

### Extensions and Third-Party (9 tools)
Tools for managing Chrome extensions and interacting with third-party developer tools or WebMCP-enabled pages.
*   **Key tools:** `install_extension`, `list_extensions`, `reload_extension`, `trigger_extension_action`, `uninstall_extension`, `execute_3p_developer_tool`, `list_3p_developer_tools`, `execute_webmcp_tool`, `list_webmcp_tools`.
*   **Sources:** [docs/tool-reference.md:58-69](), [src/telemetry/tool_call_metrics.json:271-278]()

### Progressive Web Apps (4 tools)
Tools for automating PWA installation, uninstallation, launching, and querying OS app state.
*   **Key tools:** `get_os_app_state`, `install_pwa`, `launch_pwa`, `uninstall_pwa`.
*   **Sources:** [docs/tool-reference.md:70-74]()

## Slim Mode Reduced Toolset

The server supports a "slim mode" (activated via the `--slim` flag) which exposes a drastically reduced set of tools. This mode is designed for LLMs with smaller context windows.

```mermaid
graph TD
    subgraph "Slim_Tools"
        NAV["navigate"]
        EVAL["evaluate"]
        SHOT["screenshot"]
    end

    NAV --- NAV_IMPL["navigate.handler<br/>src/tools/slim/tools.ts"]
    EVAL --- EVAL_IMPL["evaluate.handler<br/>src/tools/slim/tools.ts"]
    SHOT --- SHOT_IMPL["screenshot.handler<br/>src/tools/slim/tools.ts"]
```

**Slim Tool Details:**
*   **`navigate`**: Simplified URL loading with a 30s timeout and automatic `beforeunload` dialog handling [src/tools/slim/tools.ts:40-86]().
*   **`evaluate`**: Direct JavaScript execution via `pptrPage.evaluate`, returning stringified results [src/tools/slim/tools.ts:88-110]().
*   **`screenshot`**: Captures a PNG and saves it to a temporary file via `context.saveTemporaryFile` [src/tools/slim/tools.ts:14-38]().

**Sources:** [docs/slim-tool-reference.md:1-41](), [src/tools/slim/tools.ts:14-110](), [tests/tools/slim/tools.test.ts:20-211]()

---

# Page: Input Automation Tools

# Input Automation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/input.ts](src/tools/input.ts)
- [src/tools/script.ts](src/tools/script.ts)
- [src/utils/keyboard.ts](src/utils/keyboard.ts)
- [tests/tools/input.test.ts](tests/tools/input.test.ts)
- [tests/tools/script.test.ts](tests/tools/script.test.ts)

</details>



This page documents the input automation tools provided by `chrome-devtools-mcp` (`src/tools/input.ts`) for simulating user interactions with web pages. These tools enable automated clicking, typing, hovering, dragging, file uploads, and keyboard navigation through UID-based element targeting derived from accessibility tree snapshots.

For page lifecycle management (navigation, page creation, dialogs), see [Navigation and Page Management](4.3). For viewport and device emulation, see [Emulation Tools](4.4). For capturing page state, see [Debugging and Scripting Tools](4.7).

---

## Tool Categories and Overview

Input automation tools fall under `ToolCategory.INPUT` [src/tools/input.ts:14]() and provide user interaction simulation capabilities. All input tools share common patterns: UID-based element targeting, optional snapshot inclusion, and integration with the event coordination system via `WaitForHelper`.

**Available Input Tools:**

| Tool Name | Primary Function | Target Elements | Special Behavior |
|-----------|------------------|-----------------|------------------|
| `click` | Single/double click | Any interactive element | Resolves `option` roles to native select actions [src/tools/input.ts:125-135]() |
| `hover` | Mouse hover | Any element | Triggers hover-dependent content [src/tools/input.ts:198]() |
| `fill` | Type text or select options | Input, textarea, select | Handles combobox and checkbox/radio roles [src/tools/input.ts:219-287]() |
| `drag` | Drag-and-drop | Any draggable element | Requires source and target UIDs |
| `fill_form` | Batch form filling | Multiple form elements | Sequential fills with event coordination |
| `handle_dialog` | Browser dialogs | N/A | Handled via dialog event listeners |
| `upload_file` | File selection | File input or button | Fallback to file chooser API [src/tools/input.ts:394-443]() |
| `press_key` | Keyboard shortcuts | Page-level | Supports modifier combinations via `parseKey` [src/utils/keyboard.ts:280-305]() |
| `type_text` | Sequential typing | Active element | Supports optional submission key [src/tools/input.ts:28-33]() |
| `click_at` | Coordinate-based click | Screen coordinates | Requires `experimentalVision` condition [src/tools/input.ts:169]() |

Sources: [src/tools/input.ts:1-223](), [src/tools/categories.js](), [src/utils/keyboard.ts:280-305]()

---

## Element Targeting System

### UID-Based Locators

All input tools (except `press_key`, `type_text`, and `click_at`) use UIDs to identify target elements. UIDs are stable identifiers assigned to elements in the accessibility tree snapshot and follow the format `{snapshotId}_{nodeIndex}`.

**Code Entity Mapping: Natural Language to System Implementation**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Snap["TakeASnapshot"]
        NL_UID["ElementUID_1_5"]
        NL_Action["ClickTheButton"]
    end

    subgraph "CodeEntitySpace"
        McpContext["McpContext"]
        McpPage["McpPage"]
        AXNode["TextSnapshotNode"]
        
        takeSnapshot["take_snapshot"]
        getAXNode["getAXNodeByUid"]
        getElement["getElementByUid"]
        
        Locator["ElementHandleAsLocator"]
    end

    NL_Snap -.-> takeSnapshot
    takeSnapshot -.-> AXNode
    NL_UID -.-> getAXNode
    NL_UID -.-> getElement
    NL_Action -.-> Locator

    McpContext --> McpPage
    McpPage --> getAXNode
    McpPage --> getElement
    getElement --> Locator
```
Sources: [src/tools/input.ts:121-124](), [tests/tools/input.test.ts:34-72]()

**UID Resolution Flow:**

1. Tool handler receives `uid` parameter (e.g., `"1_1"`) [src/tools/input.ts:122]().
2. Calls `request.page.getElementByUid(uid)` to retrieve `ElementHandle<Element>` [src/tools/input.ts:123]().
3. Converts to Puppeteer `Locator` via `handle.asLocator()` [src/tools/input.ts:137]().
4. Executes action through Locator API with auto-waiting.

Sources: [src/tools/input.ts:121-141](), [tests/tools/input.test.ts:47-71]()

---

## Core Input Actions

### Click Tool

The `click` tool performs single or double-clicks on elements. It automatically waits for navigation and DOM stability via `waitForEventsAfterAction` [src/tools/input.ts:128]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `uid` | string | **Required**. The element UID from the page content snapshot [src/tools/input.ts:111-115](). |
| `dblClick` | boolean | Optional. Set to `true` for double clicks. Default is `false` [src/tools/input.ts:18-21](). |
| `includeSnapshot` | boolean | Optional. Whether to include a snapshot in the response. Default is `false` [src/tools/input.ts:23-26](). |

**Click Implementation Sequence:**

```mermaid
sequenceDiagram
    participant Agent as AIAGENT
    participant ClickTool as clickHandler
    participant McpPage as McpPage
    participant Waiter as WaitForEventsAfterAction
    participant Pptr as PuppeteerLocator
    
    Agent->>ClickTool: RequestParameters_uid_1_1
    ClickTool->>McpPage: getElementByUid_1_1
    McpPage-->>ClickTool: ElementHandle
    ClickTool->>Waiter: waitForEventsAfterAction
    Waiter->>Pptr: click_count_1_or_2
    Pptr-->>Waiter: ActionFinished
    Waiter->>Waiter: WaitForNavigationAndStableDom
    Waiter-->>ClickTool: WaitForEventsResult
    ClickTool->>Agent: SuccessResponse
```
Sources: [src/tools/input.ts:103-161](), [tests/tools/input.test.ts:46-72]()

- **Native Select Handling:** If the target node has an `option` role, `selectNativeSelectOption` evaluates whether it belongs to a valid `<select>` element and fills the select accordingly [src/tools/input.ts:62-101]().
- **Dialog Interruption Handling:** If an action opens a JavaScript dialog, the action may be interrupted or throw a `TimeoutError`. `handleActionError` intercepts this and recognizes the open dialog rather than failing [src/tools/input.ts:41-60]().

Sources: [src/tools/input.ts:41-161](), [tests/tools/input.test.ts:46-102]()

### Click At Tool

The `click_at` tool performs clicks at specific screen coordinates [src/tools/input.ts:163-196](). It requires the `experimentalVision` condition [src/tools/input.ts:169]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `x` | number | **Required**. The x coordinate [src/tools/input.ts:172](). |
| `y` | number | **Required**. The y coordinate [src/tools/input.ts:173](). |
| `dblClick` | boolean | Optional. Set to `true` for double clicks [src/tools/input.ts:174](). |
| `includeSnapshot` | boolean | Optional. Include snapshot in response [src/tools/input.ts:175](). |

Sources: [src/tools/input.ts:163-196]()

### Hover Tool

The `hover` tool moves the mouse cursor over a specified element via its UID [src/tools/input.ts:198-223]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `uid` | string | **Required**. The element UID [src/tools/input.ts:206-210](). |
| `includeSnapshot` | boolean | Optional. Include snapshot in response [src/tools/input.ts:211](). |

Sources: [src/tools/input.ts:198-223]()

---

## Form and Keyboard Tools

### Keyboard Parsing and Modifiers

Keyboard automation relies on `parseKey` in `src/utils/keyboard.ts` to interpret shortcut strings containing modifiers (e.g., `"Control+S"`, `"Shift+Enter"`) [src/utils/keyboard.ts:280-305]().

**Key Parsing Data Flow:**

```mermaid
graph LR
    subgraph "KeyInputProcessing"
        AgentInput["KeyString_Control_S"] --> ParseKey["parseKey"]
        ParseKey --> Validate["throwIfInvalidKey"]
        Validate --> ResultTuple["KeyInputTuple"]
    end
    
    subgraph "PuppeteerExecution"
        ResultTuple --> Down["keyboard.down"]
        Down --> Press["keyboard.press"]
        Press --> Up["keyboard.up"]
    end
```
Sources: [src/utils/keyboard.ts:268-305]()

### Press Key Tool

The `press_key` tool dispatches key combinations and single keys to the active page context.

| Parameter | Type | Description |
|-----------|------|-------------|
| `key` | string | **Required**. The key combination string (e.g., `"Enter"`, `"Control+KeyA"`). |
| `includeSnapshot` | boolean | Optional. Include snapshot in response. |

Sources: [src/tools/input.ts:1-223]()

### Type Text Tool

The `type_text` tool types a sequence of characters into the currently focused element, with an optional trailing `submitKey` (e.g., `"Enter"`, `"Tab"`) [src/tools/input.ts:28-33]().

Sources: [src/tools/input.ts:1-223]()

---

## File Upload Tool

The `upload_file` tool handles local file uploads to file input elements or buttons triggering file choosers [src/tools/input.ts:1-223]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `filePath` | string | **Required**. Absolute or relative path to the local file. |
| `uid` | string | **Required**. UID of the file input element or trigger button. |
| `includeSnapshot` | boolean | Optional. Include snapshot in response. |

**Implementation Logic:**
1. Attempts direct `ElementHandle.uploadFile()` on the resolved element handle.
2. Fallback: If direct upload fails, it listens for the page `filechooser` event, clicks the element, and invokes `chooser.setFiles()`.

Sources: [src/tools/input.ts:1-223](), [tests/tools/input.test.ts:603-718]()

---

## Dialog Interruption Handling & Error Management

When input actions or script evaluations trigger synchronous JavaScript dialogs (`alert`, `confirm`, `prompt`), the browser page blocks execution. 
- Tools marked with `blockedByDialog: true` or wrapped with `waitForEventsAfterAction` coordinate dialog handling [src/tools/input.ts:119]().
- `handleActionError` catches `TimeoutError` or execution errors when a dialog opens unexpectedly, verifying whether `page.getDialog()` is active and preventing false test failures [src/tools/input.ts:41-60]().

Sources: [src/tools/input.ts:41-60](), [src/tools/script.ts:101-188]()

---

# Page: Navigation and Page Management

# Navigation and Page Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/pages.ts](src/tools/pages.ts)
- [src/utils/WaitForHelper.ts](src/utils/WaitForHelper.ts)
- [tests/index.test.js.snapshot](tests/index.test.js.snapshot)
- [tests/tools/pages.test.js.snapshot](tests/tools/pages.test.js.snapshot)
- [tests/tools/pages.test.ts](tests/tools/pages.test.ts)
- [tests/utils/WaitForHelper.test.ts](tests/utils/WaitForHelper.test.ts)

</details>



This page documents the navigation tools exposed by `chrome-devtools-mcp`: `close_page`, `list_pages`, `navigate_page`, `new_page`, `select_page`, and `wait_for`. These tools control which browser pages exist and which page is the active context for subsequent tool calls. For emulation tools that affect an already-open page (viewport, user agent, network throttling), see [Emulation Tools](4.4). For the underlying `McpContext` page lifecycle implementation, see [Context and State Management](3.6).

All navigation tools are implemented in `src/tools/pages.ts` and are annotated with `ToolCategory.NAVIGATION` [src/tools/pages.ts:1-213]().

---

## Concepts

### Page Identity and Selection

Each open browser tab is wrapped in an `McpPage` object and assigned a stable numeric `pageId` starting at 1 using an ID generator. The MCP server maintains a single "selected page" that acts as the implicit target for page-scoped tools. You change the selected page with `select_page` [src/tools/pages.ts:40-71]() and inspect available pages with `list_pages` [src/tools/pages.ts:21-38]().

```
pageId  →  McpPage  →  pptrPage (Puppeteer Page)
```

Any tool call that takes a `pageId` parameter uses `context.getPageById(pageId)` to resolve the target [src/tools/pages.ts:61](). Tools that are page-scoped (defined with `definePageTool`) operate on the page they are dispatched with, which is provided in the `request.page` property [src/tools/pages.ts:197-198]().

### Browser Contexts and Isolation

Chrome distinguishes browser contexts: pages in the same context share cookies and storage; pages in different contexts are fully isolated. By default, `new_page` creates tabs in the shared default context. Passing `isolatedContext` creates (or reuses) a named isolated context [src/tools/pages.ts:117-125]().

| Scenario | Context |
|---|---|
| `new_page` without `isolatedContext` | Default browser context |
| `new_page` with `isolatedContext: "session-a"` | Named isolated context "session-a" |
| Second `new_page` with `isolatedContext: "session-a"` | Same isolated context (shared storage) |
| `new_page` with `isolatedContext: "session-b"` | Separate isolated context |

Sources: [src/tools/pages.ts:100-155](), [tests/tools/pages.test.ts:1-66]()

---

## Tool Flow Diagram

**Navigation tools and their runtime interactions**

```mermaid
flowchart TD
    AI["AI Agent (MCP Client)"]

    subgraph "Navigation Tools (src/tools/pages.ts)"
        LP["list_pages\n(listPages)"]
        SP["select_page\n(selectPage)"]
        CP["close_page\n(closePage)"]
        NP["new_page\n(newPage)"]
        NAV["navigate_page\n(navigatePage)"]
    end

    subgraph "McpContext & McpPage (src/context.ts)"
        SEL["selectedPage"]
        MAP["pageId → McpPage map"]
        NEWP["context.newPage()"]
        CLOSEP["context.closePage()"]
        SELP["context.selectPage()"]
        GETBYID["context.getPageById()"]
        PPTRPAGE["pptrPage (Puppeteer Page)"]
    end

    AI --> LP
    AI --> SP
    AI --> CP
    AI --> NP
    AI --> NAV

    LP --> MAP
    SP --> GETBYID --> SELP --> SEL
    CP --> CLOSEP
    NP --> NEWP --> MAP
    NAV --> PPTRPAGE

    NEWP --> PPTRPAGE
    CLOSEP --> PPTRPAGE
```

Sources: [src/tools/pages.ts:1-213](), [src/utils/WaitForHelper.ts:1-323]()

---

## Tool Reference

### `list_pages`

**File:** [src/tools/pages.ts:21-38]()

Returns the list of all open pages in the browser. It sets `response.setIncludePages(true)` [src/tools/pages.ts:33](), which triggers the MCP response formatter to include a structured snapshot of all open pages.

| Parameter | Type | Required | Description |
|---|---|---|---|
| _(none)_ | — | — | — |

**Notes:**
- When the server is launched with `--category-extensions`, the description and response include extension service workers [src/tools/pages.ts:24]().
- This tool is defined using a factory function that can take `args` to adjust its description based on server configuration [src/tools/pages.ts:21]().

Sources: [src/tools/pages.ts:21-38](), [tests/tools/pages.test.ts:46-155]()

### `select_page`

**File:** [src/tools/pages.ts:40-71]()

Changes the globally selected page in the `McpContext`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `pageId` | number | ✅ | ID of the page to select. |
| `bringToFront` | boolean | ❌ | If `true`, calls `page.pptrPage.bringToFront()` [src/tools/pages.ts:67-69](). |

Sources: [src/tools/pages.ts:40-71]()

### `close_page`

**File:** [src/tools/pages.ts:73-100]()

Closes a browser tab by its `pageId`. The last open page cannot be closed; attempting to do so results in the error message `CLOSE_PAGE_ERROR` being appended to the response [src/tools/pages.ts:88-96]().

| Parameter | Type | Required | Description |
|---|---|---|---|
| `pageId` | number | ✅ | ID of the page to close. |

Sources: [src/tools/pages.ts:73-100]()

### `new_page`

**File:** [src/tools/pages.ts:102-155]()

Opens a new browser tab, navigates it to the given URL, and makes it the selected page.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `url` | string | ✅ | URL to load in a new tab [src/tools/pages.ts:111](). |
| `background` | boolean | ❌ | If `true`, creates the tab without bringing it to the front [src/tools/pages.ts:112-117](). |
| `isolatedContext` | string | ❌ | Named isolated browser context [src/tools/pages.ts:118-125](). |
| `timeout` | integer | ❌ | Navigation timeout in ms [src/tools/pages.ts:126](). |

**Implementation detail:** The handler uses `page.waitForEventsAfterAction` [src/tools/pages.ts:142-149]() to ensure navigation and subsequent DOM stability are achieved.

Sources: [src/tools/pages.ts:102-155]()

### `navigate_page`

**File:** [src/tools/pages.ts:157-213]()

Navigates the page. Supports four navigation types: `url`, `back`, `forward`, and `reload` [src/tools/pages.ts:166-171]().

| Parameter | Type | Required | Description |
|---|---|---|---|
| `type` | enum | ❌ | Navigation mode. Defaults to `url` [src/tools/pages.ts:166-171](). |
| `url` | string | ❌ | Target URL. Required for `type: 'url'` [src/tools/pages.ts:172](). |
| `ignoreCache` | boolean | ❌ | Whether to ignore cache on reload [src/tools/pages.ts:173-176](). |
| `handleBeforeUnload` | enum | ❌ | Auto `accept` or `dismiss` for `beforeunload` dialogs [src/tools/pages.ts:177-182](). |
| `initScript` | string | ❌ | JS to run on new document before any other scripts for the next navigation [src/tools/pages.ts:183-192](). |
| `timeout` | integer | ❌ | Navigation timeout in ms [src/tools/pages.ts:193](). |

Sources: [src/tools/pages.ts:157-213]()

---

## Behavioral Details

### Stable DOM Waiting and Event Synchronization

The system uses `WaitForHelper` [src/utils/WaitForHelper.ts:13-323]() to ensure tools return only after the page is in a usable state. The `waitForEventsAfterAction` method [src/utils/WaitForHelper.ts:115-323]() wraps navigation actions, performing the following:
1. Detects dialogs and aborts or auto-handles them [src/utils/WaitForHelper.ts:128-159]().
2. Tracks if a navigation has started via CDP frame navigation events [src/utils/WaitForHelper.ts:168-202]().
3. Executes `waitForStableDom` [src/utils/WaitForHelper.ts:44-100](), which uses a `MutationObserver` inside the page to wait for a period of inactivity.

Sources: [src/utils/WaitForHelper.ts:13-323](), [tests/utils/WaitForHelper.test.ts:24-179]()

**Code Entity Space to Implementation Mapping**

```mermaid
classDiagram
    class McpContext {
        +newPage(background, isolatedContext)
        +closePage(pageId)
        +selectPage(page)
        +getPageById(pageId)
    }
    class WaitForHelper {
        +waitForStableDom()
        +waitForEventsAfterAction(action, options)
    }
    class McpPage {
        +pptrPage: Page
        +waitForEventsAfterAction(action, options)
    }

    McpContext "1" *-- "n" McpPage : manages
    McpPage ..> WaitForHelper : uses for synchronization
    McpPage "1" -- "1" Page : wraps Puppeteer
```

Sources: [src/utils/WaitForHelper.ts:13-323](), [src/tools/pages.ts:1-213]()

---

## Slim Mode

In Slim Mode (enabled via `--slim`), navigation tools are preserved as they are essential for browser interaction [src/tools/pages.ts:21-21](), [src/tools/pages.ts:40-40](), [src/tools/pages.ts:73-73](). For more details on tool filtering, see [Tool Categories Overview](4.1).

Sources: [src/tools/pages.ts:21-38](), [src/tools/pages.ts:40-71](), [src/tools/pages.ts:73-100]()

---

# Page: Emulation Tools

# Emulation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/eval_scenarios/emulation_userAgent_test.ts](scripts/eval_scenarios/emulation_userAgent_test.ts)
- [scripts/eval_scenarios/emulation_viewport_test.ts](scripts/eval_scenarios/emulation_viewport_test.ts)
- [src/tools/emulation.ts](src/tools/emulation.ts)
- [tests/tools/emulation.test.ts](tests/tools/emulation.test.ts)

</details>



This page documents the tools in the **Emulation** category: `emulate` and `resize_page`. These tools modify how the selected page renders and behaves—simulating network conditions, CPU speed, geolocation, color scheme, user agent, viewport, and custom headers. They operate on the currently-selected page's state as tracked in `McpContext`.

---

## emulate

**Source:** [src/tools/emulation.ts:48-109]()

`emulate` is a page-scoped tool defined with `definePageTool` [src/tools/emulation.ts:48](). Its handler calls `page.emulate(request.params)` [src/tools/emulation.ts:106](), delegating the application of CDP/Puppeteer settings to the `McpPage` instance.

All parameters are optional. Omitting a parameter leaves that aspect of emulation unchanged. Each emulation setting is tracked independently per page; a new page always starts with default values [tests/tools/emulation.test.ts:165-191]().

### Parameters

| Parameter | Type | Description |
|---|---|---|
| `networkConditions` | enum | Predefined network throttling preset. [src/tools/emulation.ts:56-59]() |
| `cpuThrottlingRate` | number | CPU slowdown factor (1 to 20). [src/tools/emulation.ts:60-67]() |
| `geolocation` | string | Geolocation as `<latitude>,<longitude>`. [src/tools/emulation.ts:68-74]() |
| `userAgent` | string | Custom user-agent string. [src/tools/emulation.ts:75-80]() |
| `colorScheme` | enum | `"dark"`, `"light"`, or `"auto"`. [src/tools/emulation.ts:81-86]() |
| `viewport` | string | Viewport descriptor string. [src/tools/emulation.ts:87-93]() |
| `extraHttpHeaders` | string | JSON string object of custom headers. [src/tools/emulation.ts:94-100]()

### Network Conditions Presets

The valid enum values are derived from `PredefinedNetworkConditions` [src/tools/emulation.ts:43-46]().

| Value | Effect |
|---|---|
| `Offline` | Simulates no connectivity. [src/tools/emulation.ts:44]() |
| `Slow 3G` | Low-bandwidth mobile throttling. [tests/tools/emulation.test.ts:112]() |
| `Fast 3G` | Moderate mobile throttling. |
| `Slow 4G` | Near-broadband throttling. |
| `Fast 4G` | Light throttling. |

### Data Transformations

The `emulate` tool uses specialized transformers in its Zod schema to convert string inputs from the AI into structured objects required by the browser:

1.  **`geolocationTransform`**: Converts a string like `48.137154,11.576124` into a `GeolocationOptions` object with `latitude` and `longitude`. [tests/tools/emulation.test.ts:73-84](), [src/tools/emulation.ts:71]()
2.  **`viewportTransform`**: Converts a string like `375x667x2,mobile,touch` into a `Viewport` object. It parses width, height, device scale factor, and boolean flags for mobile, touch, and landscape. [tests/tools/emulation.test.ts:23-71](), [src/tools/emulation.ts:90]()
3.  **`headerStringTransform`**: Parses a JSON string into a `Record<string, string>` for extra HTTP headers. [src/tools/emulation.ts:17-41]()

### Reset / Clear Semantics

| Parameter | "Clear" value | Internal state behavior |
|---|---|---|
| `networkConditions` | Omit parameter | Disables throttling. [src/tools/emulation.ts:59]() |
| `cpuThrottlingRate` | Omit or `1` | Disables CPU throttling. [src/tools/emulation.ts:66]() |
| `colorScheme` | `"auto"` | Resets to default. [src/tools/emulation.ts:85]() |
| `userAgent` | `""` (empty string) | Clears override. [src/tools/emulation.ts:79]() |
| `geolocation` | Omit parameter | Clears override. [src/tools/emulation.ts:73]() |
| `extraHttpHeaders` | `""` (empty string) | Clears all extra headers. [src/tools/emulation.ts:99]() |

Sources: [src/tools/emulation.ts:1-109](), [tests/tools/emulation.test.ts:1-251]()

---

## resize_page

`resize_page` is used to adjust the dimensions of the browser window for the selected page. While `emulate` with a `viewport` string simulates a device's screen within the existing window (often adding scrollbars or letterboxing), `resize_page` physically resizes the page's container.

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `width` | number | Yes | Target page width in pixels. |
| `height` | number | Yes | Target page height in pixels. |

Sources: [docs/tool-reference.md:25]()

---

## Per-page Emulation Scope

Emulation settings are scoped to the `McpPage` instance. Creating a new page or switching selection resets the active emulation state for the session until configured for that specific page.

- **Network Isolation**: Throttling applied to one page does not affect others. [tests/tools/emulation.test.ts:165-191]()
- **CPU Isolation**: Throttling is applied per-page. [tests/tools/emulation.test.ts:212-240]()

Sources: [tests/tools/emulation.test.ts:165-240]()

---

## Tool Architecture and Data Flow

**Diagram: Emulation Tool Execution Flow**

```mermaid
flowchart TD
    A["AIAgentToolCall\n(emulate)"] --> B["McpServerDispatcher\n(src/server.ts)"]
    B --> C["definePageToolHandler\n(src/tools/emulation.ts:104-108)"]
    C --> D["ZodTransformation\n(viewportTransform / geolocationTransform / headerStringTransform)"]
    D --> E["McpPageEmulate\n(src/context.ts)"]
    E --> F["PuppeteerPageAPI\n(page.setViewport / page.emulateNetworkConditions)"]
    F --> G["ChromeDevToolsProtocol"]

    subgraph "TransformationLayer"
    D
    end
```

Sources: [src/tools/emulation.ts:104-108](), [tests/tools/emulation.test.ts:11-15](), [src/tools/ToolDefinition.js:11-15]()

**Diagram: Emulation Schema and Code Entities**

```mermaid
flowchart LR
    subgraph "src_tools_emulation" ["src/tools/emulation.ts"]
        T1["emulate"] -- "uses" --> T2["throttlingOptions"]
        T1 -- "uses" --> T3["viewportTransform"]
        T1 -- "uses" --> T4["geolocationTransform"]
        T1 -- "uses" --> T5["headerStringTransform"]
    end

    subgraph "src_tools_ToolDefinition" ["src/tools/ToolDefinition.js"]
        T3
        T4
    end

    subgraph "src_third_party" ["src/third_party/index.js"]
        P1["PredefinedNetworkConditions"]
    end

    T2 -- "extends" --> P1
    T3 -- "returns" --> P2["Viewport"]
    T4 -- "returns" --> P3["GeolocationOptions"]
```

Sources: [src/tools/emulation.ts:43-46](), [src/tools/ToolDefinition.js:11-15](), [src/third_party/index.js:8]()

---

# Page: Performance Analysis Tools

# Performance Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/profile/scenarios/performance_trace.ts](scripts/profile/scenarios/performance_trace.ts)
- [src/processors/ChunkedTraceParser.ts](src/processors/ChunkedTraceParser.ts)
- [src/processors/PerformanceTrace.ts](src/processors/PerformanceTrace.ts)
- [src/tools/console.ts](src/tools/console.ts)
- [src/tools/lighthouse.ts](src/tools/lighthouse.ts)
- [src/tools/network.ts](src/tools/network.ts)
- [src/tools/performance.ts](src/tools/performance.ts)
- [src/tools/screencast.ts](src/tools/screencast.ts)
- [src/tools/snapshot.ts](src/tools/snapshot.ts)
- [tests/setup.ts](tests/setup.ts)
- [tests/tools/lighthouse.test.ts](tests/tools/lighthouse.test.ts)
- [tests/tools/network.test.ts](tests/tools/network.test.ts)
- [tests/tools/performance.test.ts](tests/tools/performance.test.ts)
- [tests/tools/screencast.test.ts](tests/tools/screencast.test.ts)
- [tests/trace-processing/ChunkedTraceParser.test.ts](tests/trace-processing/ChunkedTraceParser.test.ts)
- [tests/trace-processing/parse.test.ts](tests/trace-processing/parse.test.ts)

</details>



## Purpose and Scope

This page documents the performance and auditing tools in `chrome-devtools-mcp`: `performance_start_trace`, `performance_stop_trace`, `performance_analyze_insight`, `lighthouse_audit`, and CrUX (Chrome UX Report) field data integration. These tools enable AI agents to capture Chrome performance traces, evaluate Core Web Vitals (LCP, INP, CLS), analyze trace insights using DevTools Trace Engine models, run Lighthouse audits across navigation and snapshot modes, and query real-user field metrics.

Sources: [src/tools/performance.ts:28-192](), [src/tools/lighthouse.ts:34-194]()

---

## Overview and Architecture Mapping

The performance subsystem bridges high-level AI commands with low-level Chrome DevTools Protocol (CDP) tracing APIs and the `DevTools.TraceEngine`. 

### Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space (MCP Tools)"
        T1["performance_start_trace"]
        T2["performance_stop_trace"]
        T3["performance_analyze_insight"]
        T4["lighthouse_audit"]
    end

    subgraph "Code Entity Space (Implementation)"
        startTrace["src/tools/performance.ts:startTrace"]
        stopTrace["src/tools/performance.ts:stopTrace"]
        analyzeInsight["src/tools/performance.ts:analyzeInsight"]
        lighthouseAudit["src/tools/lighthouse.ts:lighthouseAudit"]
        parseRawTraceBuffer["src/processors/PerformanceTrace.ts:parseRawTraceBuffer()"]
    end

    T1 --> startTrace
    T2 --> stopTrace
    T3 --> analyzeInsight
    T4 --> lighthouseAudit

    startTrace --> parseRawTraceBuffer
    stopTrace --> parseRawTraceBuffer
```

Sources: [src/tools/performance.ts:28-192](), [src/tools/lighthouse.ts:34-194]()

---

## Trace Recording Tools

### performance_start_trace

Initiates a performance trace recording on the target webpage using Puppeteer's tracing API configured with default DevTools tracing categories, JS sampling, and screenshots [src/tools/performance.ts:28-85]().

**Parameters:**
- `reload` (`boolean`, default: `true`): Determines if the target page should be automatically reloaded once tracing starts. If set to `true`, the page navigates to `about:blank` first to clear state, starts tracing, and then reloads the target URL [src/tools/performance.ts:36-41](), [src/tools/performance.ts:67-91]().
- `autoStop` (`boolean`, default: `true`): Determines if the trace recording should automatically stop after waiting 5 seconds post-load [src/tools/performance.ts:42-47](), [src/tools/performance.ts:93-94]().
- `filePath` (`string`, optional): The absolute or relative path to save raw trace data (e.g., `trace.json.gz` or `trace.json`) [src/tools/performance.ts:21-26]().

**Implementation Details:**
The handler enforces that only one trace runs concurrently via `context.isRunningPerformanceTrace()` [src/tools/performance.ts:55-60](). If any setup step fails before stopping, a `try...catch` block ensures the running flag is unwound and tracing is stopped [src/tools/performance.ts:106-122]().

Sources: [src/tools/performance.ts:28-124]()

### performance_stop_trace

Stops an active performance trace recording manually when `autoStop` is set to `false`.

**Parameters:**
- `filePath` (`string`, optional): Path to store the serialized trace buffer [src/tools/performance.ts:134-136]().

**Implementation Flow:**
It verifies if a trace is active, calls `page.pptrPage.tracing.stop()`, compresses or writes the resulting `Uint8Array` buffer to disk if `filePath` is supplied, and parses the buffer into a trace result [src/tools/performance.ts:141-152](), [src/tools/performance.ts:194-240]().

Sources: [src/tools/performance.ts:126-153]()

---

## Trace Processing Pipeline and Insight Analysis

### performance_analyze_insight

Provides detailed information on a specific Performance Insight from an insight set generated during the last trace recording [src/tools/performance.ts:155-192]().

**Parameters:**
- `insightSetId` (`string`): The identifier for the specific insight set [src/tools/performance.ts:164-168]().
- `insightName` (`string`): The name of the insight (e.g., `"DocumentLatency"`, `"LCPBreakdown"`) [src/tools/performance.ts:169-173]().

### Trace Engine Data Flow

```mermaid
sequenceDiagram
    participant T as "src/tools/performance.ts"
    participant P as "src/processors/PerformanceTrace.ts"
    participant E as "DevTools.TraceEngine"
    participant F as "DevTools.PerformanceTraceFormatter"

    T->>P: parseRawTraceBuffer(buffer)
    P->>P: TextDecoder().decode()
    P->>E: engine.parse(events)
    E-->>P: parsedTrace
    P-->>T: TraceResult {parsedTrace, insights}
    T->>F: formatTraceSummary()
    F-->>T: Markdown Summary
```

Sources: [src/tools/performance.ts:155-192](), [tests/trace-processing/parse.test.ts:25-73]()

---

## Lighthouse Auditing Integration

### lighthouse_audit

Runs a Lighthouse audit for non-performance categories (accessibility, seo, best-practices, agentic-browsing) in either navigation or snapshot modes [src/tools/lighthouse.ts:34-68]().

**Parameters:**
- `mode` (`enum`: `'navigation'`, `'snapshot'`, default: `'navigation'`): `"navigation"` reloads and audits; `"snapshot"` analyzes the current page state [src/tools/lighthouse.ts:42-47]().
- `device` (`enum`: `'desktop'`, `'mobile'`, default: `'desktop'`): Device form factor and screen emulation profile to apply [src/tools/lighthouse.ts:48-51]().
- `outputDirPath` (`string`, optional): Directory to write JSON and HTML report outputs [src/tools/lighthouse.ts:52-55]().

**Implementation Flow:**
```mermaid
graph TD
    A["lighthouse_audit handler"] --> B["Configure Flags & Form Factor"]
    B --> C{Audit Mode}
    C -->|navigation| D["lighthouseRunner.navigation()"]
    C -->|snapshot| E["lighthouseRunner.snapshot()"]
    D --> F["page.restoreEmulation()"]
    E --> F
    F --> G["Generate JSON & HTML Reports"]
    G --> H["response.attachLighthouseResult()"]
```

Sources: [src/tools/lighthouse.ts:34-194](), [tests/tools/lighthouse.test.ts:26-107]()

---

## CrUX Field Data Integration

The server integrates Chrome UX Report (CrUX) field data capabilities via direct endpoint queries (such as `https://chromeuxreport.googleapis.com/v1/records:queryRecord`), which are validated and tested in performance and network suites to compare real-user experience metrics against lab traces and Lighthouse audits [tests/tools/performance.test.ts:34-45]().

Sources: [tests/tools/performance.test.ts:34-45]()

---

# Page: Network Inspection Tools

# Network Inspection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formatters/NetworkFormatter.ts](src/formatters/NetworkFormatter.ts)
- [src/tools/console.ts](src/tools/console.ts)
- [src/tools/network.ts](src/tools/network.ts)
- [src/tools/performance.ts](src/tools/performance.ts)
- [src/tools/snapshot.ts](src/tools/snapshot.ts)
- [tests/McpContext.test.js.snapshot](tests/McpContext.test.js.snapshot)
- [tests/formatters/NetworkFormatter.test.ts](tests/formatters/NetworkFormatter.test.ts)
- [tests/network_blocking.test.ts](tests/network_blocking.test.ts)
- [tests/tools/network.test.ts](tests/tools/network.test.ts)
- [tests/tools/performance.test.ts](tests/tools/performance.test.ts)

</details>



## Purpose and Scope

The Network Inspection Tools provide access to HTTP request data collected from Chrome pages. These tools allow AI agents to examine network traffic, analyze request/response patterns, and diagnose network-related issues. The system captures requests automatically as they occur and preserves them across navigations for retrospective analysis, maintaining up to 3 prior navigations.

This page covers the two network inspection tools (`list_network_requests` and `get_network_request`), the underlying data collection and formatting infrastructure, and how network requests interact with URL blocking patterns.

**Sources:** [src/tools/network.ts:35-41](), [src/tools/network.ts:91-97](), [src/PageCollector.ts:54]()

---

## 1. `list_network_requests` Tool

The `list_network_requests` tool lists recent requests for the target page since the last navigation [src/tools/network.ts:35-37](). It supports flexible filtering, pagination, and inclusion of preserved requests from prior navigation events.

### Tool Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pageSize` | integer | `undefined` | Maximum number of requests to return. When omitted, returns all requests [src/tools/network.ts:43-50](). |
| `pageIdx` | integer | `undefined` | Page number to return (0-based). When omitted, returns the first page [src/tools/network.ts:51-58](). |
| `resourceTypes` | array of enum | `undefined` | Filter requests by resource types (e.g., `'document'`, `'xhr'`, `'fetch'`, `'script'`) [src/tools/network.ts:59-64](). |
| `includePreservedRequests` | boolean | `false` | When set to `true`, returns preserved requests over the last 3 navigations [src/tools/network.ts:65-72](). |

### Implementation Details
The tool handler invokes `response.setIncludeNetworkRequests(true, ...)` passing the parsed schema parameters, alongside any active DevTools UI request selection resolved via `page.resolveCdpRequestId` [src/tools/network.ts:75-87]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_List["'Show me XHR network requests'"]
        NL_Page["'Give me page 2 of network logs'"]
    end

    subgraph "Code Entity Space"
        Handler["listNetworkRequests handler [src/tools/network.ts:35]"]
        GetDevTools["page.getDevToolsData() [src/tools/network.ts:76]"]
        ResolveCdp["page.resolveCdpRequestId() [src/tools/network.ts:79]"]
        SetInclude["response.setIncludeNetworkRequests() [src/tools/network.ts:81]"]
    end

    NL_List --> Handler
    NL_Page --> Handler
    Handler --> GetDevTools
    GetDevTools --> ResolveCdp
    ResolveCdp --> SetInclude
```

**Sources:** [src/tools/network.ts:35-89](), [tests/tools/network.test.ts:22-113]()

---

## 2. `get_network_request` Tool

The `get_network_request` tool retrieves detailed information about a specific network request, including request/response headers and bodies [src/tools/network.ts:91-97]().

### Tool Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `reqid` | number | No | The unique request identifier (`reqid`). If omitted, falls back to the currently selected request in the DevTools Network panel [src/tools/network.ts:98-104](). |
| `requestFilePath` | string | No | Absolute or relative file path to save the request body (e.g., `.network-request`). If omitted, returns inline [src/tools/network.ts:105-110](). |
| `responseFilePath` | string | No | Absolute or relative file path to save the response body (e.g., `.network-response`). If omitted, returns inline [src/tools/network.ts:111-116](). |

### DevTools Selection Fallback and Redirect Chains
When `reqid` is omitted, the handler queries `page.getDevToolsData()` to detect the active selection in the DevTools Network panel [src/tools/network.ts:130](). If a `cdpRequestId` is present, it is mapped to a numeric `reqid` [src/tools/network.ts:131-134](). Detailed retrieval via `NetworkFormatter` also includes redirect chains when present [src/formatters/NetworkFormatter.ts:183-217]().

**Sources:** [src/tools/network.ts:91-147](), [src/formatters/NetworkFormatter.ts:183-217]()

---

## 3. Data Collection & Formatting Infrastructure

Network requests are captured by `NetworkCollector` and serialized via `NetworkFormatter`.

### NetworkCollector Architecture
`NetworkCollector` extends `PageCollector<HTTPRequest>` to listen to Puppeteer page events (`'request'`) and manage navigation splits [src/PageCollector.ts:351-390]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Capture["'Track network requests across navigation'"]
    end

    subgraph "Code Entity Space"
        Event["page.on('request') [src/PageCollector.ts:358]"]
        Collector["NetworkCollector [src/PageCollector.ts:351]"]
        Storage["PageCollector.storage WeakMap [src/PageCollector.ts:61]"]
        Split["splitAfterNavigation() [src/PageCollector.ts:366]"]
    end

    NL_Capture --> Event
    Event --> Collector
    Collector --> Storage
    Collector --> Split
```

**Sources:** [src/PageCollector.ts:54-69](), [src/PageCollector.ts:351-390]()

### NetworkFormatter and File Saving
The `NetworkFormatter` handles data fetching, size limitation, and persistence to disk:
- **Body Size Limit:** Inline bodies are truncated to `BODY_CONTEXT_SIZE_LIMIT` (10,000 characters) [src/formatters/NetworkFormatter.ts:15](), [src/formatters/NetworkFormatter.ts:105-113]().
- **File Saving:** If `requestFilePath` or `responseFilePath` are provided, raw buffers are saved via the `saveFile` callback [src/formatters/NetworkFormatter.ts:87-99](), [src/formatters/NetworkFormatter.ts:121-134]().
- **Header Redacting:** Sensitive headers can be sanitized via `DevTools.NetworkRequestFormatter.sanitizeHeaders` when `redactNetworkHeaders` is enabled [src/formatters/NetworkFormatter.ts:169-181]().

**Sources:** [src/formatters/NetworkFormatter.ts:15-149](), [src/formatters/NetworkFormatter.ts:169-217]()

---

## 4. URL Blocking Interaction

Network inspection tools operate alongside the server's URL blocking configuration (`blockedUrlPattern` and `allowedUrlPattern`) [tests/network_blocking.test.ts:21-82](). When requests match a blocklist pattern or fail allowlist validation, they surface in network inspection with appropriate failure states or connection abortions.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Block["'Block tracking scripts during test'"]
    end

    subgraph "Code Entity Space"
        Navigate["navigate_page [tests/network_blocking.test.ts:29]"]
        Evaluate["evaluateScript / fetch [tests/network_blocking.test.ts:60]"]
        BlockCheck["blockedUrlPattern / allowedUrlPattern [tests/network_blocking.test.ts:80]"]
        CollectorLog["NetworkCollector / NetworkFormatter"]
    end

    NL_Block --> Navigate
    Navigate --> BlockCheck
    Evaluate --> BlockCheck
    BlockCheck --> CollectorLog
```

**Sources:** [tests/network_blocking.test.ts:21-148](), [src/tools/network.ts:35-147]()

---

# Page: Debugging and Scripting Tools

# Debugging and Scripting Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/input.ts](src/tools/input.ts)
- [src/tools/lighthouse.ts](src/tools/lighthouse.ts)
- [src/tools/screencast.ts](src/tools/screencast.ts)
- [src/tools/screenshot.ts](src/tools/screenshot.ts)
- [src/tools/script.ts](src/tools/script.ts)
- [tests/tools/input.test.ts](tests/tools/input.test.ts)
- [tests/tools/lighthouse.test.ts](tests/tools/lighthouse.test.ts)
- [tests/tools/screencast.test.ts](tests/tools/screencast.test.ts)
- [tests/tools/screenshot.test.ts](tests/tools/screenshot.test.ts)
- [tests/tools/script.test.ts](tests/tools/script.test.ts)
- [tests/tools/snapshot.test.ts](tests/tools/snapshot.test.ts)

</details>



This page documents the tools in the **Debugging** category that AI agents use to inspect, script, and capture visual state of browser pages: `evaluate_script`, `take_screenshot`, `take_snapshot`, `screencast_start`, and `screencast_stop`. These tools form the primary read/inspect surface of the MCP server — agents use them to understand what is on a page, run arbitrary JavaScript, and capture visual evidence.

For console log inspection see [Console Tools](#4.8). For network traffic inspection see [Network Inspection Tools](#4.6). For accessibility tree internals see [Snapshots and Formatters](#3.7). For the tool execution pipeline that dispatches calls to these handlers see [Trace and Heap Snapshot Processors](#3.9).

---

## Overview

**Tool-to-source mapping:**

| Tool | Source File | Factory Function |
|---|---|---|
| `evaluate_script` | `src/tools/script.ts` [src/tools/script.ts:19-19]() | `defineTool` [src/tools/script.ts:19-19]() |
| `take_screenshot` | `src/tools/screenshot.ts` [src/tools/screenshot.ts:126-126]() | `definePageTool` [src/tools/screenshot.ts:126-126]() |
| `take_snapshot` | `src/tools/snapshot.ts` [src/tools/snapshot.ts:1-1]() | `definePageTool` [src/tools/snapshot.ts:1-1]() |
| `screencast_start` | `src/tools/screencast.ts` [src/tools/screencast.ts:27-27]() | `definePageTool` [src/tools/screencast.ts:27-27]() |
| `screencast_stop` | `src/tools/screencast.ts` [src/tools/screencast.ts:126-126]() | `definePageTool` [src/tools/screencast.ts:126-126]() |

All five tools are assigned `ToolCategory.DEBUGGING` [src/tools/script.ts:24](), [src/tools/screenshot.ts:140](), [src/tools/screencast.ts:31](), [src/tools/screencast.ts:130]() and are registered with `readOnlyHint: false` because they can write files to disk via `filePath` parameters or execute state-changing scripts [src/tools/script.ts:25](), [src/tools/screenshot.ts:142](), [src/tools/screencast.ts:32](), [src/tools/screencast.ts:131]().

**Tool interaction flow:**

The following diagram illustrates how an AI agent transitions from the "Natural Language Space" (e.g., "Find the login button and get its text") to the "Code Entity Space" using `take_snapshot` to discover `uid` identifiers.

Title: Natural Language to Code Entity Mapping

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
    NL[""What is the text of the main button?""]
    end

    subgraph "CodeEntitySpace"
    TS[""take_snapshot""]
    UID[""uid: '1_5'""]
    ES[""evaluate_script""]
    SS[""take_screenshot""]
    MP[""McpPage.getElementByUid()""]
    end

    NL --> TS
    TS --> UID
    UID --> ES
    UID --> SS
    ES --> MP
    SS --> MP
```

Sources: [src/tools/script.ts:19-19](), [src/tools/screenshot.ts:126-126](), [src/tools/screencast.ts:27-27]()

---

## `take_snapshot`

### Purpose

Generates a text representation of the page's accessibility (a11y) tree. Every node in the tree is assigned a stable **uid** (e.g., `1_3`). These uids are the input tokens that all other uid-accepting tools (`click`, `fill`, `evaluate_script`, `take_screenshot`, etc.) require.

### Parameters

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `verbose` | boolean | No | `false` | Include all a11y node properties. When false, a compact representation is emitted. |
| `filePath` | string | No | — | Absolute or relative path to write the snapshot text to. |

### Implementation

The handler is minimal — it calls `response.includeSnapshot({verbose, filePath})` [tests/tools/snapshot.test.ts:23-26](). The actual accessibility tree traversal and uid assignment are handled by the `SnapshotFormatter` (see [Snapshots and Formatters](#3.7)).

Title: Snapshot Execution Sequence

```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "take_snapshot handler" as handler
    participant "McpResponse.includeSnapshot()" as resp
    participant "SnapshotFormatter" as snap

    agent->>handler: "{ verbose, filePath }"
    handler->>resp: "includeSnapshot({ verbose, filePath })"
    resp->>snap: "generate a11y tree"
    snap-->>resp: "snapshot text + uid map"
    resp-->>agent: "snapshot text (inline or saved)"
```

Sources: [tests/tools/snapshot.test.ts:19-41]()

---

## `evaluate_script`

### Purpose

Executes an arbitrary JavaScript function in the context of the currently selected page (or a specific frame, page, or service worker). Returns the result as a JSON-serialized string [src/tools/script.ts:19-22]().

### Parameters

| Parameter | Type | Required | Conditional On | Description |
|---|---|---|---|---|
| `function` | string | Yes | — | A JavaScript function declaration string [src/tools/script.ts:41-49](). |
| `sourcePath` | string | No | — | Absolute or relative path to a JavaScript file on the MCP server's local filesystem [src/tools/script.ts:50-55](). |
| `format` | `"function" \| "script"` | No | `"function"` | How to interpret the source: `"function"` treats it as a function declaration and supports args; `"script"` evaluates it as classic JS [src/tools/script.ts:56-61](). |
| `args` | array of `string` | No | — | List of element uids resolved from a snapshot and passed to the function [src/tools/script.ts:62-71](). |
| `filePath` | string | No | — | The absolute or relative path to a file to save the script output to. If omitted, the output is returned inline [src/tools/script.ts:72-77](). |
| `dialogAction` | string | No | — | How to handle dialogs (alert/prompt) during execution: "accept", "dismiss", or a prompt response string. Defaults to "accept" [src/tools/script.ts:78-83](). |
| `waitForStableDom` | boolean | No | — | Whether to wait for the DOM to settle. Pass `false` if the script only reads data. Defaults to `true` [src/tools/script.ts:84-89](). |
| `pageId` | number | No | `--pageIdRouting` | Targets a specific page by ID. Required when not evaluating in a service worker [src/tools/script.ts:32-39](). |
| `serviceWorkerId` | string | No | `--categoryExtensions` | The optional service worker id to evaluate the script in. If provided, `pageId` should be omitted. Note: `args` (element UIDs) cannot be used when evaluating in a service worker [src/tools/script.ts:91-98](). |

### Constraints

- `args` (element uids) cannot be used when evaluating in a service worker [src/tools/script.ts:125-129]() or when `format` is `"script"` [src/tools/script.ts:120-122]().
- `pageId` and `serviceWorkerId` are mutually exclusive [src/tools/script.ts:130-132]().
- All elements referenced in `args` must belong to the **same frame**. The frames set handles this by ensuring all `uidArgs` resolve to elements within the frame or main page [src/tools/script.ts:168-174]().
- Return values must be JSON-serializable [src/tools/script.ts:22]().

### Execution Path

The tool resolves the target (`Page`, `Frame`, or `WebWorker`) and then executes the script using `performEvaluation`. It uses `waitForEventsAfterAction` to manage potential navigations or dialogs triggered by the script [src/tools/script.ts:134-186]().

Title: Script Evaluation Architecture

```mermaid
flowchart TD
    subgraph "McpContext"
    GP[""getPageById()""]
    GSW[""getWebWorker()""]
    end

    subgraph "McpPage"
    GE[""getElementByUid()""]
    WF[""waitForEventsAfterAction()""]
    end

    subgraph "script.ts"
    PE[""performEvaluation()""]
    GF[""getPageOrFrame()""]
    end

    H[""evaluate_script handler""] --> SWCheck{""serviceWorkerId present?""}
    SWCheck -- ""yes"" --> GSW
    GSW --> PE
    SWCheck -- ""no"" --> PG[""Get Page (GP or Selected)""]
    PG --> GE
    GE --> GF
    GF --> WF
    WF --> PE
```

Sources: [src/tools/script.ts:19-190]()

---

## `take_screenshot`

### Purpose

Captures a PNG, JPEG, or WebP image of either the full viewport, the full page (scrolled), or a specific element identified by uid [src/tools/screenshot.ts:137-143]().

### Parameters

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `format` | `"png"` \| `"jpeg"` \| `"webp"` | No | `"png"` | Type of format to save the screenshot as [src/tools/screenshot.ts:145-150](). |
| `quality` | number (0–100) | No | — | Compression quality for JPEG and WebP formats (0-100). Ignored for PNG format [src/tools/screenshot.ts:151-158](). |
| `uid` | string | No | — | The uid of an element on the page from the page content snapshot [src/tools/screenshot.ts:159-164](). |
| `fullPage` | boolean | No | `false` | If set to true takes a screenshot of the full page instead of the currently visible viewport. Incompatible with `uid` [src/tools/screenshot.ts:165-170](). |
| `filePath` | string | No | — | The absolute path, or a path relative to the current working directory, to save the screenshot to [src/tools/screenshot.ts:171-176](). |

### Implementation Logic

The tool selects the target (`Page` or `ElementHandle`) and determines the output destination based on file path and file size. If the screenshot exceeds 2MB, it is automatically saved to a temporary file instead of being attached inline to the response [src/tools/screenshot.ts:187-225]().

Title: Screenshot Storage Logic

```mermaid
flowchart TD
    S[""pageOrHandle.screenshot()""] --> FP{""filePath provided?""}
    FP -- ""yes"" --> SAVE[""context.saveFile()""]
    FP -- ""no"" --> SIZE{""size >= 2MB?""}
    SIZE -- ""yes"" --> TEMP[""context.saveTemporaryFile()""]
    SIZE -- ""no"" --> INLINE[""response.attachImage()""]
```

Sources: [src/tools/screenshot.ts:126-290]()

---

## `screencast_start` and `screencast_stop`

These tools enable video recording of the browser page and require the `--experimentalScreencast` flag [src/tools/screencast.ts:33](), [src/tools/screencast.ts:132]().

### `screencast_start`

#### Purpose
Starts recording a screencast (video) of the target page in a specified format [src/tools/screencast.ts:27-29]().

#### Parameters

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `filePath` | string | No | (generated temp path) | Output file path (`.webm`, `.mp4` are supported). Uses `mkdtemp` if not provided [src/tools/screencast.ts:36-42](). |

#### Implementation Details
- If a screencast is already in progress, an error message is appended [src/tools/screencast.ts:48-53]().
- Determines the video format from the `filePath` extension case-insensitively, defaulting to `.mp4` [src/tools/screencast.ts:63-78]().
- Uses Puppeteer's `page.screencast()` method [src/tools/screencast.ts:89-94]().
- **FFmpeg Requirement:** `ffmpeg` must be installed and available in the system's PATH [src/tools/screencast.ts:109-114]().

Title: Screencast Start Flow

```mermaid
flowchart TD
    A[""Agent calls screencast_start""] --> B{""Is a screencast already active?""};
    B -- ""Yes"" --> C[""Return error""];
    B -- ""No"" --> D{""filePath provided?""};
    D -- ""No"" --> E[""Generate temporary filePath""];
    D -- ""Yes"" --> F[""Use provided filePath""];
    E --> G[""Determine format from filePath""];
    F --> G;
    G --> H[""Call page.screencast() with filePath and format""];
    H -- ""Success"" --> I[""Store recorder and filePath in context""];
    H -- ""Failure"" --> J[""If temp path, clean up temp dir""];
    J --> K[""Return error about ffmpeg""];
    I --> L[""Return success message with filePath""];
```

Sources: [src/tools/screencast.ts:27-124]()

### `screencast_stop`

#### Purpose
Stops the active screencast recording on the target page [src/tools/screencast.ts:126-128]().

#### Parameters
None [src/tools/screencast.ts:134]().

#### Implementation Details
- Checks if an active screencast exists in `McpContext` [src/tools/screencast.ts:138-144]().
- Calls `stop()` on the active `ScreenRecorder` instance [src/tools/screencast.ts:146]().
- Clears the recorder from context [src/tools/screencast.ts:151]().

Title: Screencast Stop Flow

```mermaid
flowchart TD
    A[""Agent calls screencast_stop""] --> B{""Is a screencast active?""};
    B -- ""No"" --> C[""Return error""];
    B -- ""Yes"" --> D[""Call recorder.stop()""];
    D --> E[""Clear recorder from context""];
    E --> F[""Return success message""];
```

Sources: [src/tools/screencast.ts:126-154]()

---

## Cross-Tool uid Dependency

The uid values that `evaluate_script` and `take_screenshot` accept are valid only after a `take_snapshot` call on the current page state. Stale uids (from before a navigation) will cause lookup failures in `mcpPage.getElementByUid(uid)` [src/tools/script.ts:170](), [src/tools/screenshot.ts:189]().

Sources: [src/tools/script.ts:169-174](), [src/tools/screenshot.ts:188-190]()

---

# Page: Console Tools

# Console Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formatters/ConsoleFormatter.ts](src/formatters/ConsoleFormatter.ts)
- [src/formatters/IssueFormatter.ts](src/formatters/IssueFormatter.ts)
- [src/utils/text.ts](src/utils/text.ts)
- [tests/McpContext.test.ts](tests/McpContext.test.ts)
- [tests/McpResponse.test.ts](tests/McpResponse.test.ts)
- [tests/formatters/ConsoleFormatter.test.js.snapshot](tests/formatters/ConsoleFormatter.test.js.snapshot)
- [tests/formatters/ConsoleFormatter.test.ts](tests/formatters/ConsoleFormatter.test.ts)
- [tests/formatters/ConsoleFormatterGrouping.test.ts](tests/formatters/ConsoleFormatterGrouping.test.ts)
- [tests/formatters/IssueFormatter.test.js.snapshot](tests/formatters/IssueFormatter.test.js.snapshot)
- [tests/formatters/IssueFormatter.test.ts](tests/formatters/IssueFormatter.test.ts)
- [tests/tools/console.test.js.snapshot](tests/tools/console.test.js.snapshot)
- [tests/tools/console.test.ts](tests/tools/console.test.ts)
- [tests/utils.ts](tests/utils.ts)

</details>



This page documents the console tools for retrieving and inspecting console messages, including JavaScript console output, DevTools Issues, and uncaught exceptions. These tools provide access to all browser console activity captured since the last navigation, with support for stack trace symbolization, error cause chains, and issue resolution.

For evaluating JavaScript code in the browser, see [Debugging and Scripting Tools](#4.7). For network request inspection, see [Network Inspection Tools](#4.6).

---

## Overview

The console tools category provides two primary tools for accessing browser console data:

| Tool | Description | Primary Use Case |
|-----------|-------------|------------------|
| `list_console_messages` | Lists all console messages with pagination and filtering | Getting an overview of console activity |
| `get_console_message` | Retrieves detailed information for a specific message | Inspecting stack traces, arguments, and issue details |

Both tools access data collected by `ConsoleCollector` (a specialized `PageCollector`), which passively captures console events via Chrome DevTools Protocol (CDP) and maintains stable message IDs across tool invocations.

Sources: [src/tools/console.js:42-120](), [src/formatters/ConsoleFormatter.ts:47-83]()

---

## Tool Execution Flow

The following diagram maps tool handler calls to their underlying code paths, showing how data flows from tool invocation to formatted output.

**`listConsoleMessages` / `get_console_message` — call flow**

```mermaid
sequenceDiagram
    participant Handler as "listConsoleMessages.handler /<br/>getConsoleMessage.handler"
    participant Response as "McpResponse"
    participant Context as "McpContext"
    participant Collector as "ConsoleCollector"
    participant Formatter as "ConsoleFormatter"
    participant SymError as "SymbolizedError"

    Handler->>Response: "setIncludeConsoleData(true, opts) or<br/>attachConsoleMessage(msgid)"
    Note over Handler: [src/tools/console.js:89-119]()

    Note over Response: "During response.handle()"
    Response->>Context: "getConsoleData(page)"
    Context->>Collector: "getMessages()"
    Collector-->>Response: "ConsoleMessage[] | AggregatedIssue[] | UncaughtError[]"

    Response->>Formatter: "ConsoleFormatter.from(msg, options)"
    Note over Formatter: [src/formatters/ConsoleFormatter.ts:80-83]()
    
    Formatter->>SymError: "SymbolizedError.fromDetails() [UncaughtError]<br/>SymbolizedError.fromError() [error args]"
    Note over SymError: [src/formatters/ConsoleFormatter.ts:108-152]()
    
    SymError-->>Formatter: "Symbolized stack traces + cause chain"
    Formatter-->>Response: "toString() [list] or toStringDetailed() [detail]"

    Response-->>Handler: "Formatted text + JSON content"
```

Sources: [src/tools/console.js:89-120](), [src/formatters/ConsoleFormatter.ts:80-174](), [tests/tools/console.test.ts:148-185]()

---

## Console Message Types

The console system captures three primary types of messages:

### Regular Console Messages

Standard JavaScript console API calls (`console.log`, `console.warn`, `console.error`, etc.) captured through CDP's `Runtime.consoleAPICalled` event. The system supports a wide range of types defined in `FILTERABLE_MESSAGE_TYPES`.

```mermaid
graph LR
    subgraph "Console API"
        Log["console.log()"]
        Warn["console.warn()"]
        Error["console.error()"]
        Info["console.info()"]
        Debug["console.debug()"]
    end
    
    subgraph "CDP Events"
        ConsoleEvent["Runtime.consoleAPICalled"]
    end
    
    subgraph "Internal Representation"
        ConsoleMessage["ConsoleMessage<br/>type: log/warn/error/etc.<br/>text: string<br/>args: RemoteObject[]<br/>stackTrace?: StackTrace"]
    end
    
    Log --> ConsoleEvent
    Warn --> ConsoleEvent
    Error --> ConsoleEvent
    Info --> ConsoleEvent
    Debug --> ConsoleEvent
    
    ConsoleEvent --> ConsoleMessage
```

Sources: [src/tools/console.js:14-38](), [src/formatters/ConsoleFormatter.ts:126-173]()

### DevTools Issues

Issues detected by Chrome's DevTools issue system (e.g., CORS errors, CSP violations, missing autocomplete attributes). These are aggregated by type and count. The `IssueFormatter` handles descriptions and links to documentation.

```mermaid
graph TB
    subgraph "CDP Issue System"
        IssueAdded["Audits.issueAdded"]
    end
    
    subgraph "Internal Processing"
        AggIssue["AggregatedIssue<br/>code: string<br/>count: number<br/>representative: Protocol.Issue"]
        Details["IssueDetails<br/>nodeIds: number[]<br/>requestIds: string[]<br/>description: string"]
    end
    
    subgraph "Resolution"
        NodeRes["Node ID → uid<br/>(via snapshot)"]
        ReqRes["Request ID → reqid<br/>(via NetworkCollector)"]
    end
    
    IssueAdded --> AggIssue
    AggIssue --> Details
    Details --> NodeRes
    Details --> ReqRes
```

Issues are resolved to UIDs and request IDs when formatted, allowing users to reference affected elements and network requests directly in the console output.

Sources: [tests/tools/console.test.js.snapshot:101-128](), [src/tools/console.js:37-38]()

### Uncaught Errors

Unhandled JavaScript exceptions captured through CDP's `Runtime.exceptionThrown` event. These include stack traces and optional error causes, symbolized via `SymbolizedError`.

```mermaid
graph LR
    subgraph "Exception Event"
        Exception["Runtime.exceptionThrown<br/>exceptionDetails"]
    end
    
    subgraph "Internal Type"
        UncaughtErr["UncaughtError<br/>details: ExceptionDetails<br/>targetId: string"]
    end
    
    subgraph "Formatted Output"
        SymError["SymbolizedError<br/>message: string<br/>stackTrace: StackTrace<br/>cause?: SymbolizedError"]
    end
    
    Exception --> UncaughtErr
    UncaughtErr --> SymError
```

Sources: [src/formatters/ConsoleFormatter.ts:108-125](), [tests/tools/console.test.ts:191-204]()

---

## Console Data Collection

### ConsoleCollector Architecture

`ConsoleCollector` captures console events with navigation-aware segmentation. It maintains separate collections per navigation, allowing tools to query preserved messages across navigations using the `includePreservedMessages` parameter. It also handles extension service worker logs if `serviceWorkerId` is provided.

| Feature | Description |
|---------|-------------|
| **Passive Collection** | Subscribes to CDP events without blocking page execution |
| **Stable IDs** | Assigns monotonically increasing IDs to messages |
| **Navigation Segmentation** | Maintains separate collections per navigation (last 3) |
| **Extension Support** | Filters logs for specific service workers via `serviceWorkerId` |

Sources: [src/tools/console.js:73-85](), [tests/tools/console.test.ts:44-110]()

### Message Grouping

`ConsoleFormatter` implements grouping to collapse identical consecutive messages, mirroring the behavior of the Chrome DevTools console. This groups by type, text, and argument count.

Sources: [src/formatters/ConsoleFormatter.ts:211-232]()

---

## Console Message Formatting

### ConsoleFormatter

The `ConsoleFormatter` class handles transformation of console messages into human-readable and machine-readable formats. It is instantiated via the static `from()` method, which handles both standard `ConsoleMessage` and `UncaughtError` types.

Sources: [src/formatters/ConsoleFormatter.ts:80-174]()

### Output Formats

The formatter provides three output methods:

#### Short Format (`toString()`)

Compact single-line format for list views:
`msgid=1 [error] This is an error (2 args)`

Sources: [src/formatters/ConsoleFormatter.ts:177-179](), [tests/formatters/ConsoleFormatter.test.js.snapshot:10-12]()

#### Detailed Format (`toStringDetailed()`)

Multi-line format with arguments and stack traces. It includes argument serialization and cause chain visualization.

```
ID: 1
Message: log> An error happened: Error: b00m!
### Arguments
Arg #0: An error happened:
Arg #1: Error: b00m!
at bar (main.js:3:9)
at foo (main.js:7:3)
### Stack trace
at Iife (main.js:14:13)
Note: line and column numbers use 1-based indexing
```

Sources: [src/formatters/ConsoleFormatter.ts:182-184](), [tests/tools/console.test.js.snapshot:30-45]()

#### JSON Format (`toJSON()` and `toJSONDetailed()`)

Machine-readable structured output used by MCP clients for programmatic access to console data.

Sources: [src/formatters/ConsoleFormatter.ts:198-205]()

---

## Stack Trace Symbolization

### Source Map Processing

Stack traces are automatically symbolized using source maps when available through DevTools integration. This resolves minified production code back to original source files and lines using `createStackTraceForConsoleMessage`.

```mermaid
graph LR
    subgraph "Minified Code"
        Min["main.min.js:1:15"]
    end
    
    subgraph "Source Map"
        Map["DevTools.IgnoreListManager"]
    end
    
    subgraph "Original Source"
        Orig["main.js:3:9"]
    end
    
    subgraph "Symbolized Output"
        Stack["at bar (main.js:3:9)"]
    end
    
    Min --> Map
    Map --> Orig
    Orig --> Stack
```

Sources: [src/formatters/ConsoleFormatter.ts:154-164](), [tests/tools/console.test.js.snapshot:47-58]()

### Async Stack Traces

The formatter handles async fragments with descriptive separators like `--- setTimeout ---` or `--- await ---`.

Sources: [tests/formatters/ConsoleFormatter.test.js.snapshot:105-114](), [tests/formatters/ConsoleFormatter.test.ts:204-234]()

---

## Error Cause Chains

JavaScript error causes (e.g., `new Error('failed', { cause: originalError })`) are recursively formatted to show the full chain of failure via `SymbolizedError`.

```mermaid
graph TD
    Error1["Error: foo failed"]
    Stack1["at Iife (main.js:18:11)"]
    
    Error2["Caused by: Error: bar failed"]
    Stack2["at foo (main.js:10:11)"]
    
    Error3["Caused by: Error: b00m!"]
    Stack3["at bar (main.js:3:9)"]
    
    Error1 --> Stack1
    Stack1 --> Error2
    Error2 --> Stack2
    Stack2 --> Error3
    Error3 --> Stack3
```

Sources: [tests/tools/console.test.js.snapshot:71-87](), [src/formatters/ConsoleFormatter.ts:56-77]()

---

## Ignore List Filtering

Stack frames from ignore-listed sources (e.g., internal browser scripts or specified third-party libraries) are automatically filtered using the DevTools `IgnoreListManager`.

Sources: [src/formatters/ConsoleFormatter.ts:84-106]()

The `IgnoreCheck` type is the predicate used to filter frames. Async fragments where all frames are ignored are completely omitted from output.

Sources: [src/formatters/ConsoleFormatter.ts:84-106](), [tests/formatters/ConsoleFormatter.test.js.snapshot:89-99]()

---

## Tool Parameters

### list_console_messages

| Parameter | Type | Description |
|-----------|------|-------------|
| `pageSize` | `number` | Max messages to return. |
| `pageIdx` | `number` | Page number (0-based). |
| `types` | `array` | Filter by type (e.g., `log`, `error`, `issue`). |
| `includePreservedMessages` | `boolean` | Return messages from last 3 navigations. |
| `serviceWorkerId` | `string` | Filter for a specific extension service worker. |

Sources: [src/tools/console.js:51-86]()

### get_console_message

| Parameter | Type | Description |
|-----------|------|----------|
| `msgid` | `number` | The stable message ID from the list output. |

Sources: [src/tools/console.js:109-114]()

---

## DevTools Issue Resolution

When retrieving detailed issue information, the system resolves internal CDP identifiers to user-facing references:

### Node ID Resolution
Backend node IDs are resolved to UIDs from the accessibility snapshot, allowing agents to interact with the violating element.
Example: `uid=1_1 data={"violatingNodeAttribute":"name"}`

Sources: [tests/tools/console.test.js.snapshot:101-112]()

### Request ID Resolution
Network request IDs are resolved to `reqid` values from the `NetworkCollector`, enabling inspection of the failed network exchange.
Example: `reqid=<reqid> data={"corsErrorStatus":{...}}`

Sources: [tests/tools/console.test.js.snapshot:114-128]()

---

## Usage Patterns

### Inspecting a specific error
1. Call `list_console_messages` to find the `msgid`.
2. Call `get_console_message` with that `msgid` to see the full stack trace and cause chain.

### Debugging Extension Service Workers
Provide the `serviceWorkerId` to `list_console_messages` to isolate logs originating from a specific extension's background context.

Sources: [tests/tools/console.test.ts:100-110]()

### Handling Dialog Blocks
Console tools are configured with `blockedByDialog: false`, meaning they can be called even when a JavaScript `alert()` or `confirm()` is blocking page execution, which is critical for diagnosing errors that trigger dialogs.

Sources: [src/tools/console.js:87](), [src/tools/console.js:115]()

---

# Page: CSS Inspection Tools

# CSS Inspection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/eval_result.ts](scripts/eval_result.ts)
- [scripts/eval_scenarios/css_cascade_layer_override_test.ts](scripts/eval_scenarios/css_cascade_layer_override_test.ts)
- [scripts/eval_scenarios/css_custom_property_resolution_test.ts](scripts/eval_scenarios/css_custom_property_resolution_test.ts)
- [scripts/eval_scenarios/css_descendant_specificity_test.ts](scripts/eval_scenarios/css_descendant_specificity_test.ts)
- [scripts/eval_scenarios/css_important_vs_specificity_test.ts](scripts/eval_scenarios/css_important_vs_specificity_test.ts)
- [scripts/eval_scenarios/css_inline_style_override_test.ts](scripts/eval_scenarios/css_inline_style_override_test.ts)
- [skills/chrome-devtools-cli/SKILL.md](skills/chrome-devtools-cli/SKILL.md)
- [skills/chrome-devtools/SKILL.md](skills/chrome-devtools/SKILL.md)
- [src/config/cli-options.ts](src/config/cli-options.ts)
- [src/formatters/CssFormatter.ts](src/formatters/CssFormatter.ts)
- [src/third_party/index.ts](src/third_party/index.ts)
- [src/tools/css.ts](src/tools/css.ts)
- [tests/formatters/CssFormatter.test.js.snapshot](tests/formatters/CssFormatter.test.js.snapshot)
- [tests/formatters/CssFormatter.test.ts](tests/formatters/CssFormatter.test.ts)
- [tests/mocks.ts](tests/mocks.ts)
- [tests/tools/css.test.ts](tests/tools/css.test.ts)

</details>



The CSS Inspection subsystem within `chrome-devtools-mcp` provides AI agents with comprehensive access to an element's computed cascade, style rules, inheritance chain, and custom property evaluations. Driven primarily by the `get_css_styles` tool [src/tools/css.ts:12-57]() and the `CssFormatter` class [src/formatters/CssFormatter.ts:27](), this subsystem queries Chrome DevTools Protocol (CDP) CSS domains via Puppeteer to expose detailed cascade information, including matched rules, inherited properties, pseudo-element states, container queries, at-rule wrappers (`@layer`, `@media`, etc.), and property override statuses.

---

## 4.9.1. Tool Definition and Routing

The `get_css_styles` tool is defined as a page-scoped tool using the `definePageTool` helper function [src/tools/css.ts:10](). It requires a target element's unique identifier (`uid`) obtained from a prior `take_snapshot` call, alongside optional pagination parameters (`pageSize` defaulting to 10 rules and `pageIdx` defaulting to 0) [src/tools/css.ts:22-44]().

When invoked, the tool handler executes the following data-flow sequence:
1. Validates the incoming arguments via its Zod schema.
2. Calls `request.page.getMatchedStylesForUid(request.params.uid)` on the active `McpPage` instance [src/tools/css.ts:48-50]().
3. Passes the resulting CDP matched styles object and pagination options to `response.setIncludeCssStyles()` [src/tools/css.ts:51-55]().

```mermaid
graph TD
  A["AI Client Call: get_css_styles"] --> B["getCssStyles handler [src/tools/css.ts:47]"]
  B --> C["McpPage.getMatchedStylesForUid [src/tools/css.ts:48]"]
  C --> D["CDP CSS.getMatchedStyles for backendNodeId"]
  D --> E["CssFormatter [src/formatters/CssFormatter.ts:27]"]
  E --> F["McpResponse.setIncludeCssStyles [src/tools/css.ts:51]"]
  F --> G["Structured / Text Output to Agent"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
```

*Sources:* [src/tools/css.ts:12-57](), [src/formatters/CssFormatter.ts:27]()

---

## 4.9.2. Formatting the Cascade

The core formatting logic is encapsulated within `CssFormatter` [src/formatters/CssFormatter.ts:27](). It translates raw CDP matched styles into structured cascading rules (`CascadeRule`) and properties (`StructuredCssProperty`), supporting text serialization (`toString()`) and JSON serialization (`toJSON()`).

### Property Statuses
Every CSS declaration is evaluated against the cascade to assign a `CssPropertyStatus` [src/formatters/CssFormatter.ts:34-35]():
* `active`: The winning declaration for a given property name (printed without prefix tags).
* `overloaded`: Overridden by a more specific or later CSS rule, tagged with `[overloaded]`.
* `invalid`: Property name or value failed CSS parsing (`[invalid]`).
* `disabled`: Commented out or programmatically disabled (`[disabled]`).

### Rule Types
`CssFormatter` processes various rule categories into distinct types [src/formatters/CssFormatter.ts:180-190]():
* `matched`: Standard rules matching the element selector.
* `inherited`: Styles inherited from ancestor elements.
* `pseudo`: Styles applied to pseudo-elements (e.g., `::before`, `::after`).
* `keyframes`: At-rules defining CSS animations with keyframe steps.
* `at-rule`: Global or scoped at-rules (e.g., `@font-face`, `@property`, `@font-palette-values`).
* `function`: Custom CSS functions (`@function`).
* `position-try`: Anchor positioning try rules (`@position-try`).

```mermaid
graph TD
  CF["CssFormatter [src/formatters/CssFormatter.ts:27]"] --> MR["MatchedRule [src/formatters/CssFormatter.ts:92]"]
  CF --> IR["InheritedRule [src/formatters/CssFormatter.ts:103]"]
  CF --> PR["PseudoElementRule [src/formatters/CssFormatter.ts:115]"]
  CF --> AR["AtRule [src/formatters/CssFormatter.ts:143]"]
  CF --> KR["KeyframesRule [src/formatters/CssFormatter.ts:135]"]
  
  MR --> SP["StructuredCssProperty [src/formatters/CssFormatter.ts:72]"]
  IR --> SP
  PR --> SP
  AR --> SP
  
  SP --> ST["CssPropertyStatus: active / overloaded / invalid / disabled [src/formatters/CssFormatter.ts:34]"]

  style CF fill:none,stroke:#000,stroke-width:2px
  style MR fill:none,stroke:#000,stroke-width:2px
  style IR fill:none,stroke:#000,stroke-width:2px
  style PR fill:none,stroke:#000,stroke-width:2px
  style AR fill:none,stroke:#000,stroke-width:2px
  style KR fill:none,stroke:#000,stroke-width:2px
  style SP fill:none,stroke:#000,stroke-width:2px
  style ST fill:none,stroke:#000,stroke-width:2px
```

*Sources:* [src/formatters/CssFormatter.ts:27-190]()

---

## 4.9.3. Ancestor At-Rules and Container Queries

Rules in the cascade frequently reside inside wrapping at-rule blocks. `CssFormatter` reconstructs these nesting structures through `AncestorCSSRule` definitions [src/formatters/CssFormatter.ts:37-70]():

```ts
export type AncestorCSSRule =
  | { type: 'layer'; name?: string; }
  | { type: 'media' | 'supports' | 'navigation'; query: string; }
  | { type: 'scope'; query?: string; }
  | { type: 'container'; query: string; name?: string; container?: { uid?: string; selector: string; }; }
  | { type: 'starting-style'; }
  | { type: 'nesting'; selector: string; }
  | { type: 'at-rule'; atRuleType: string; name?: string; };
```

For container queries (`@container`), the formatter resolves container details (`ResolvedContainerDetails`), mapping query constraints back to the nearest matching ancestor container element UID and selector [src/formatters/CssFormatter.ts:14-19]().

*Sources:* [src/formatters/CssFormatter.ts:14-70]()

---

## 4.9.4. Source Location and Origin Resolution

To help AI agents trace stylesheet origins and line numbers, `CssFormatter` utilizes `getSourceLocation()` [src/formatters/CssFormatter.ts:260](). Precedence is checked in the following order:
1. Special origins: `user agent stylesheet`, `injected stylesheet`, `via inspector`, `constructed stylesheet` [src/formatters/CssFormatter.ts:261-272]().
2. 1-based line coordinates derived from rule headers or style ranges [src/formatters/CssFormatter.ts:274-]().
3. Source file identifiers: `<style>` for inline sheets, `(index)` for root documents, or filename extraction via `ParsedURL` for external stylesheets [src/formatters/CssFormatter.ts:238-250]().

*Sources:* [src/formatters/CssFormatter.ts:238-275]()

---

# Page: Memory Debugging Tools

# Memory Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool-reference.md](docs/tool-reference.md)
- [src/formatters/HeapSnapshotFormatter.ts](src/formatters/HeapSnapshotFormatter.ts)
- [src/processors/HeapSnapshotManager.ts](src/processors/HeapSnapshotManager.ts)
- [src/telemetry/tool_call_metrics.json](src/telemetry/tool_call_metrics.json)
- [src/tools/memory.ts](src/tools/memory.ts)
- [tests/formatters/HeapSnapshotFormatter.test.js.snapshot](tests/formatters/HeapSnapshotFormatter.test.js.snapshot)
- [tests/formatters/HeapSnapshotFormatter.test.ts](tests/formatters/HeapSnapshotFormatter.test.ts)
- [tests/processors/HeapSnapshotManager.test.ts](tests/processors/HeapSnapshotManager.test.ts)
- [tests/tools/memory.test.ts](tests/tools/memory.test.ts)

</details>



The Memory Debugging toolset in `chrome-devtools-mcp` provides a comprehensive suite for capturing and analyzing JavaScript heap snapshots via `src/tools/memory.ts`. These tools enable AI agents to detect memory leaks, identify bloated data structures, and inspect object retention patterns directly within the browser context.

Analysis tools (summaries, details, diffs, retainers, paths, edges, dominators, duplicate strings, object details, context analysis) require the `--memoryDebugging` CLI flag to be enabled during server startup [src/tools/memory.ts:71]().

Sources: [src/tools/memory.ts:33-104]()

## Architectural Overview

Memory analysis is managed by the `HeapSnapshotManager` [src/processors/HeapSnapshotManager.ts:57](), which acts as a bridge between the MCP tools and the `chrome-devtools-frontend` memory modeling engine.

### Data Flow: Capture to Analysis

The following diagram illustrates how a heap snapshot is captured from the browser and subsequently processed for analysis, linking natural language intents to concrete code entities.

**Memory Tooling Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User[""Find memory leaks""]
        Agent[""AI Agent""]
    end

    subgraph "MCP Tool Layer (Code Entity Space)"
        T1["takeHeapSnapshot"]
        T2["getHeapSnapshotSummary"]
        T3["compareHeapSnapshots"]
    end

    subgraph "Core Logic (HeapSnapshotManager)"
        HSM["HeapSnapshotManager"]
        Proxy["HeapSnapshotProxy"]
        Worker["HeapSnapshotWorkerProxy"]
    end

    subgraph "Browser and Filesystem"
        PPage["puppeteer.Page"]
        FS["File System (.heapsnapshot)"]
    end

    User --> Agent
    Agent --> T1
    T1 -- "captureHeapSnapshot()" --> PPage
    PPage -- "Write File" --> FS
    
    Agent --> T2
    T2 -- "getSnapshot(filePath)" --> HSM
    HSM -- "loadSnapshot()" --> FS
    HSM -- "Worker Analysis" --> Worker
    Worker -- "Aggregate Data" --> Proxy
    Proxy --> T2
```
Sources: [src/tools/memory.ts:33-104](), [src/processors/HeapSnapshotManager.ts:57-103]()

## Tool Reference

The memory tool suite exposes 14 tools covering capture, lifecycle, deep inspection, querying, and diffing.

### Snapshot Management & Lifecycle

| Tool | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `take_heapsnapshot` | Captures a live heap snapshot to a `.heapsnapshot` file [src/tools/memory.ts:33-62](). | `filePath` |
| `close_heapsnapshot` | Unloads a snapshot from memory to free up server resources. | `filePath` |

Sources: [src/tools/memory.ts:33-62]()

### Analysis & Inspection Tools

*   **`get_heapsnapshot_summary`**: Loads and caches a memory heapsnapshot and returns snapshot summary stats, including native contexts, their sizes, and retained by context summary [src/tools/memory.ts:64-104]().
*   **`get_heapsnapshot_details`**: Loads a memory heapsnapshot and returns all available information including statistics, static data, and aggregated node information. Supports pagination and filters [src/tools/memory.ts:106-152]().
*   **`get_heapsnapshot_class_nodes`**: Returns instances of a specific class with their IDs, supporting filters and pagination [src/tools/memory.ts:154-198]().
*   **`get_heapsnapshot_retainers`**: Returns retainers for a specific node ID.
*   **`get_heapsnapshot_retaining_paths`**: Returns retaining paths for a specific node ID.
*   **`get_heapsnapshot_edges`**: Returns outgoing references (edges) for a specific node ID.
*   **`get_heapsnapshot_dominators`**: Returns the dominator chain for a specific node ID.
*   **`get_heapsnapshot_duplicate_strings`**: Returns groups of duplicate strings found in the snapshot.
*   **`get_heapsnapshot_object_details`**: Returns details for a specific object ID.
*   **`query_heapsnapshot_objects`**: Queries objects using a JavaScript expression filter.
*   **`analyze_heapsnapshot_contexts`**: Analyzes closure scopes and native contexts.

Sources: [src/tools/memory.ts:64-198]()

### Comparison (Diffing)

*   **`compare_heapsnapshots`**: Compares two snapshots to identify object allocations, removals, and size deltas between states. Supports summary mode and detailed class diffing.

Sources: [src/tools/memory.ts:383-475]()

## Implementation Details

### HeapSnapshotManager
The `HeapSnapshotManager` class manages the lifecycle of snapshot workers and caching. It uses `createIdGenerator` to assign stable, session-internal IDs to object classes, allowing AI agents to refer to specific classes reliably across tool invocations [src/processors/HeapSnapshotManager.ts:57-103](). It also enforces file extension validations (`.heapsnapshot` or `.heaptimeline`) [src/processors/HeapSnapshotManager.ts:51-55]().

Sources: [src/processors/HeapSnapshotManager.ts:51-103]()

### HeapSnapshotFormatter
The `HeapSnapshotFormatter` converts complex DevTools model objects into compact string or JSON representations optimized for token consumption.

**Code Entity Mapping: Formatter Methods**
```mermaid
classDiagram
    class HeapSnapshotFormatter {
        +formatNodes(items, options) String
        +formatRetainingPaths(retainingPaths, options) String
        +formatDominators(dominators, options) String
        +formatDuplicateStrings(groups, options) String
        +toString() String
        +toJSON() FormattedSnapshotEntry[]
    }
    
    HeapSnapshotFormatter ..> DevTools.I18n.ByteUtilities : uses for formatBytesToKb
    HeapSnapshotFormatter ..> stableIdSymbol : uses for ID resolution
```
Sources: [src/formatters/HeapSnapshotFormatter.ts:135-219](), [src/utils/id.ts:13-15]()

### Key Data Structures

*   **Node**: Represents a memory object containing `id`, `name`, `type`, `selfSize`, and `retainedSize` [src/formatters/HeapSnapshotFormatter.ts:111-117]().
*   **Edge**: Represents a reference between nodes containing `name`, `type`, and a target `node` [src/formatters/HeapSnapshotFormatter.ts:119-133]().
*   **AggregatedInfoWithId**: Extends `DevTools.HeapSnapshotModel.HeapSnapshotModel.AggregatedInfo` with a stable ID for class identification [src/processors/HeapSnapshotManager.ts:17-19]().
*   **HeapSnapshotClassDiff**: Summarizes object count and size differences for a class between two snapshots [src/processors/HeapSnapshotManager.ts:26-34]().
*   **HeapSnapshotDetailedClassDiff**: Provides granular details of added and deleted object IDs and their self-sizes for a specific class diff [src/processors/HeapSnapshotManager.ts:36-41]().

Sources: [src/formatters/HeapSnapshotFormatter.ts:111-133](), [src/processors/HeapSnapshotManager.ts:17-41]()

---

# Page: Extensions and Third-Party Tools

# Extensions and Third-Party Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/extensions.ts](src/tools/extensions.ts)
- [src/tools/thirdPartyDeveloper.ts](src/tools/thirdPartyDeveloper.ts)
- [src/tools/webmcp.ts](src/tools/webmcp.ts)
- [tests/tools/extensions.test.ts](tests/tools/extensions.test.ts)
- [tests/tools/fixtures/extension-content-script/content.js](tests/tools/fixtures/extension-content-script/content.js)
- [tests/tools/fixtures/extension-content-script/manifest.json](tests/tools/fixtures/extension-content-script/manifest.json)
- [tests/tools/thirdPartyDeveloper.test.ts](tests/tools/thirdPartyDeveloper.test.ts)
- [tests/tools/webmcp.test.ts](tests/tools/webmcp.test.ts)

</details>



This page documents the implementation and data flow for extension management, third-party developer tools (`window.__dtmcp`), and WebMCP tools within `chrome-devtools-mcp`. These tools enable AI agents to interact with browser extensions, custom runtime diagnostics exposed by web pages via the `devtoolstooldiscovery` event, and the experimental WebMCP protocol.

---

## 1. Chrome Extensions Management

The extensions tool category provides methods to install, uninstall, list, reload, and trigger actions on unpacked Chrome extensions [src/tools/extensions.ts:1-110](). These operations are guarded by the `ToolCategory.EXTENSIONS` category and require the `--categoryExtensions` flag.

### Implementation and Data Flow
- **`install_extension`**: Takes an absolute path to an unpacked extension folder (`verifyFilesSchema: { path: { local: true } }`) and delegates to `context.installExtension(path)`, returning the assigned extension ID [src/tools/extensions.ts:12-33]().
- **`uninstall_extension`**: Removes an extension by its string `id` via `context.uninstallExtension(id)` [src/tools/extensions.ts:35-52]().
- **`list_extensions`**: Sets the list extensions flag on `response` to return all currently loaded browser extensions [src/tools/extensions.ts:54-68]().
- **`reload_extension`**: Looks up the extension path using `context.getExtension(id)`, then re-installs it using `context.installExtension(extension.path)` to pick up live code changes [src/tools/extensions.ts:70-91]().
- **`trigger_extension_action`**: Simulates clicking the extension's action icon or popup via `context.triggerExtensionAction(id)` [src/tools/extensions.ts:93-110]().

### Extension Tools Reference

| Tool Name | Parameters | Description | Citations |
| :--- | :--- | :--- | :--- |
| `install_extension` | `path` (string) | Installs an unpacked extension from a local directory | [src/tools/extensions.ts:12-33]() |
| `uninstall_extension` | `id` (string) | Removes an extension by its ID | [src/tools/extensions.ts:35-52]() |
| `list_extensions` | None | Lists all installed extensions, including name, version, and status | [src/tools/extensions.ts:54-68]() |
| `reload_extension` | `id` (string) | Reloads an unpacked extension by its ID | [src/tools/extensions.ts:70-91]() |
| `trigger_extension_action`| `id` (string) | Triggers the default action of an extension by its ID | [src/tools/extensions.ts:93-110]() |

Sources: [src/tools/extensions.ts:1-110](), [tests/tools/extensions.test.ts:1-146]()

---

## 2. Third-Party Developer Tools and `window.__dtmcp`

The third-party developer tool category (requiring `ToolCategory.THIRD_PARTY` and the `--categoryExperimentalThirdParty` flag) allows web pages to expose custom runtime diagnostic tools to AI agents [src/tools/thirdPartyDeveloper.ts:9-64]().

### The `window.__dtmcp` Global Interface
Web pages can define a global `window.__dtmcp` object that exposes custom tool groups, stashed elements, and an execution dispatcher [src/tools/thirdPartyDeveloper.ts:26-43]().

```typescript
declare global {
  interface Window {
    __dtmcp?: {
      toolGroups?: Array<
        ToolGroup<
          ToolDefinition & {
            execute: (args: Record<string, unknown>) => unknown;
          }
        >
      >;
      stashedElements?: Element[];
      executeTool?: (
        toolName: string,
        args: Record<string, unknown>,
      ) => unknown;
    };
  }
}
```[src/tools/thirdPartyDeveloper.ts:26-43]()

### Tools Overview
- **`list_3p_developer_tools`**: Inspects `window.__dtmcp.toolGroups` and page-level event listeners to enumerate available third-party developer tools and their JSON schemas [src/tools/thirdPartyDeveloper.ts:45-64]().
- **`execute_3p_developer_tool`**: Accepts a `toolName` and JSON-stringified `params`. It validates the input against the tool's JSON schema using `ajv` before invoking `request.page.executeThirdPartyDeveloperTool(toolName, params, response)` [src/tools/thirdPartyDeveloper.ts:66-131]().

**Third-Party Tool Execution Bridge**
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Server as "McpServer"
    participant Handler as "executeThirdPartyDeveloperTool [src/tools/thirdPartyDeveloper.ts:66]"
    participant Page as "McpPage [src/McpPage.ts]"
    participant Browser as "Page Context window.__dtmcp [src/tools/thirdPartyDeveloper.ts:26]"

    Agent->>Server: Call "execute_3p_developer_tool"
    Server->>Handler: Invoke handler(request, response)
    Handler->>Handler: Parse and validate params via ajv [src/tools/thirdPartyDeveloper.ts:84-123]
    Handler->>Page: Call request.page.executeThirdPartyDeveloperTool(toolName, params, response) [src/tools/thirdPartyDeveloper.ts:125-129]
    Page->>Browser: Evaluate window.__dtmcp.executeTool(toolName, params)
    Browser-->>Page: Return execution result
    Page-->>Handler: Return result
    Handler-->>Server: Append response line / format output
    Server-->>Agent: Return tool response
```
Sources: [src/tools/thirdPartyDeveloper.ts:1-131](), [tests/tools/thirdPartyDeveloper.test.ts:1-206]()

---

## 3. WebMCP Tools and Discovery

WebMCP tools (guarded by `ToolCategory.WEBMCP` and `--categoryExperimentalWebmcp`) allow web applications to expose standardized toolsets using custom DOM events [src/tools/webmcp.ts:1-76]().

### Discovery Mechanism: `devtoolstooldiscovery`
Web pages can register WebMCP tools by listening for or responding to the `devtoolstooldiscovery` event [src/tools/thirdPartyDeveloper.ts:47-53](). The MCP server discovers these tools dynamically during page navigation and inspection [src/tools/webmcp.ts:12-25]().

### WebMCP Tools Reference
- **`list_webmcp_tools`**: Returns all WebMCP tools exposed by the current page (excluding debugging tools) [src/tools/webmcp.ts:12-25]().
- **`execute_webmcp_tool`**: Parses JSON input, looks up the tool via `request.page.getWebMcpTools()`, executes it via `tool.execute(input)`, and returns a formatted JSON status, output, and error text [src/tools/webmcp.ts:27-76]().

Sources: [src/tools/webmcp.ts:1-76](), [tests/tools/webmcp.test.ts:1-212]()

---

## 4. Architectural Integration & Code Entity Mapping

This section bridges natural language concepts to the underlying code entities for extensions, third-party tools, and WebMCP subsystems.

**Natural Language to Code Entity Space: Tool Registration and Routing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Ext["Extension Management"]
        NL_3P["Third-Party Developer Tools"]
        NL_WebMCP["WebMCP Application Tools"]
    end

    subgraph "CodeEntitySpace"
        E_Ext["installExtension / uninstallExtension\n[src/tools/extensions.ts]"]
        E_3P["listThirdPartyDeveloperTools / executeThirdPartyDeveloperTool\n[src/tools/thirdPartyDeveloper.ts]"]
        E_WM["listWebMcpTools / executeWebMcpTool\n[src/tools/webmcp.ts]"]
        Ctx["McpContext & McpPage\n[src/McpContext.ts, src/McpPage.ts]"]
    end

    NL_Ext --> E_Ext
    NL_3P --> E_3P
    NL_WebMCP --> E_WM

    E_Ext --> Ctx
    E_3P --> Ctx
    E_WM --> Ctx
```

**Natural Language to Code Entity Space: Execution Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent Request"]
    end

    subgraph "CodeEntitySpace"
        H["ToolHandler.ts"]
        Z["Zod Schema & ajv Validation\n[src/tools/thirdPartyDeveloper.ts]"]
        P["McpPage.executeThirdPartyDeveloperTool\n[src/McpPage.ts]"]
        W["window.__dtmcp / webmcp\n[src/tools/thirdPartyDeveloper.ts:26]"]
    end

    A --> H
    H --> Z
    Z --> P
    P --> W
```

Sources: [src/tools/extensions.ts:1-110](), [src/tools/thirdPartyDeveloper.ts:1-131](), [src/tools/webmcp.ts:1-76](), [src/McpPage.ts:1-250]()

---

# Page: PWA Automation Tools

# PWA Automation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool-reference.md](docs/tool-reference.md)
- [src/telemetry/tool_call_metrics.json](src/telemetry/tool_call_metrics.json)
- [src/tools/memory.ts](src/tools/memory.ts)
- [tests/tools/memory.test.ts](tests/tools/memory.test.ts)
- [tests/tools/pwa.test.ts](tests/tools/pwa.test.ts)

</details>



This page documents the Progressive Web App (PWA) automation tools available in the `chrome-devtools-mcp` codebase. These tools allow AI agents to install, uninstall, launch, and query the operating system state of PWAs via Chrome DevTools Protocol (CDP). All PWA tools require the `--categoryPwa` flag to be enabled [src/tools/categories.ts:33]().

## 1. Overview and Scope

The PWA automation tool suite provides native browser-level control over Progressive Web Apps without requiring user gestures or manual interactive install dialogs. This makes them ideal for automated testing, continuous integration, and agent-driven validation of web app installation flows.

The suite consists of four tools defined in `src/tools/pwa.ts` and registered through `src/tools/tools.ts`:
*   `install_pwa`: Installs a PWA given its manifest ID and source URL.
*   `uninstall_pwa`: Uninstalls a PWA by its manifest ID and cleans up associated windows.
*   `launch_pwa`: Launches an installed PWA in a standalone window or tab.
*   `get_os_app_state`: Queries the operating system integration state (such as badge counts and file handlers).

Sources: [src/tools/categories.ts:33](), [src/tools/tools.ts:41]()

## 2. PWA Tool Category and Activation

PWA automation tools belong to `ToolCategory.PWA` [src/tools/categories.ts:18](). Because PWA installation and OS-level interactions affect the browser state globally rather than inspecting a single DOM tree, these tools are off by default and must be explicitly enabled using the `--categoryPwa` flag when starting the MCP server or CLI daemon [src/config/category-options.ts:40-42]().

When enabled, `src/tools/tools.ts` registers the PWA tools into the main MCP server toolset [src/tools/tools.ts:41](). Unlike page-scoped DOM manipulation tools, PWA operations are browser-scoped and do not require a currently selected page context (`getSelectedMcpPage`) to execute successfully [tests/tools/pwa.test.ts:144-169]().

Sources: [src/tools/categories.ts:18](), [src/tools/tools.ts:41](), [tests/tools/pwa.test.ts:144-169]()

## 3. Core Concepts

### Manifest ID (`manifestId`)
The `manifestId` is the primary identifier used across all PWA tools [src/tools/pwa.ts:12-18](). It corresponds to the resolved `id` member of a web app's `manifest.webmanifest`. If the `id` member is omitted in the manifest file, Chrome defaults it to the resolved `start_url`. This identifier uniquely tracks the PWA across installation and uninstallation routines.

### Display Modes
When invoking `install_pwa`, an optional `displayMode` parameter can be provided [src/tools/pwa.ts:20-29](). This parameter dictates how the application window renders upon launch:
*   `standalone`: The PWA opens in its own dedicated operating system window, stripping away standard browser navigation and address bars.
*   `browser`: The PWA opens as a standard browser tab.

Because CDP-driven installations bypass the interactive browser prompt, installations default to `browser` display mode unless `standalone` is explicitly requested [src/tools/pwa.ts:20-29]().

Sources: [src/tools/pwa.ts:12-29]()

## 4. Tool Definitions and Handlers

All PWA tools use the `defineTool` helper factory [src/tools/pwa.ts:31,77,101,132](), binding Zod validation schemas to asynchronous handlers that delegate directly to `McpContext` methods.

### `install_pwa`
Installs a Progressive Web App using the CDP PWA domain without requiring user intervention.
*   **Parameters**:
    *   `manifestId` (string, required): The manifest ID of the web app [src/tools/pwa.ts:42]().
    *   `installUrlOrBundleUrl` (string, required): The URL of the app or signed web bundle [src/tools/pwa.ts:43-49]().
    *   `displayMode` (enum: `'standalone'`, `'browser'`, optional): Desired display mode preference [src/tools/pwa.ts:50]().
*   **Handler**: Invokes `context.installPWA()` with the supplied parameters [src/tools/pwa.ts:61-67]().

Sources: [src/tools/pwa.ts:31-75]()

### `uninstall_pwa`
Uninstalls a Progressive Web App and terminates any active standalone application windows [src/tools/pwa.ts:78-80]().
*   **Parameters**:
    *   `manifestId` (string, required): The manifest ID of the web app to remove [src/tools/pwa.ts:87]().
*   **Handler**: Calls `context.uninstallPWA()` and triggers `response.setIncludePages(true)` to refresh the active page list [src/tools/pwa.ts:92-98]().

Sources: [src/tools/pwa.ts:77-99]()

### `launch_pwa`
Launches an installed PWA into its saved display mode or opens a specific sub-URL [src/tools/pwa.ts:102-106]().
*   **Parameters**:
    *   `manifestId` (string, required): The manifest ID of the web app [src/tools/pwa.ts:112]().
    *   `url` (string, optional): Specific URL within the app scope to open [src/tools/pwa.ts:113-118]().
*   **Handler**: Delegates to `context.launchPWA()` and sets `response.setIncludePages(true)` [src/tools/pwa.ts:123-129]().

Sources: [src/tools/pwa.ts:101-130]()

### `get_os_app_state`
Retrieves the operating system integration status, such as badge counts and registered file handlers [src/tools/pwa.ts:133-136]().
*   **Parameters**:
    *   `manifestId` (string, required): The manifest ID of the web app [src/tools/pwa.ts:142]().
*   **Handler**: Calls `context.getPWAState()` and formats the returned state metrics into response lines [src/tools/pwa.ts:147-154]().

Sources: [src/tools/pwa.ts:132-155]()

## 5. Architecture and Data Flow

PWA tools bridge agent requests to underlying Chrome DevTools Protocol commands via `McpContext`.

### PWA Execution Architecture (Natural Language to Code Entities)

Title: "PWA Tool Execution Flow and Code Mapping"

```mermaid
graph TD
    Agent["AI Agent"] -->|CallToolRequest| McpServer["McpServer (src/index.ts)"]
    McpServer -->|Route to Category| ToolHandler["ToolHandler (src/ToolHandler.ts)"]
    ToolHandler -->|Execute Handler| PwaTools["installPwa / uninstallPwa (src/tools/pwa.ts)"]
    PwaTools -->|Method Delegation| McpContext["McpContext (src/context/context.ts)"]
    McpContext -->|CDP PWA Domain| Chrome["Chrome Browser"]

    subgraph "Code Entity Space"
        McpServer
        ToolHandler
        PwaTools
        McpContext
    end
```
Sources: [src/index.ts](), [src/ToolHandler.ts](), [src/tools/pwa.ts](), [src/context/context.ts]()

### Component Relationship Diagram

Title: "PWA Module Dependencies and Registrations"

```mermaid
graph TD
    subgraph "Configuration Space"
        Config["CategoryOptions (--categoryPwa)"] -->|Enables| ToolsReg["tools.ts createTools()"]
    end

    subgraph "Tool Definition Space"
        ToolsReg -->|Registers| PwaModule["src/tools/pwa.ts"]
        PwaModule -->|installPwa| InstallDef["installPwa definition"]
        PwaModule -->|uninstallPwa| UninstallDef["uninstallPwa definition"]
        PwaModule -->|launchPwa| LaunchDef["launchPwa definition"]
        PwaModule -->|getOsAppState| StateDef["getOsAppState definition"]
    end

    subgraph "Execution Space"
        InstallDef -->|context.installPWA| Context["McpContext"]
        UninstallDef -->|context.uninstallPWA| Context
        LaunchDef -->|context.launchPWA| Context
        StateDef -->|context.getPWAState| Context
    end
```
Sources: [src/config/category-options.ts](), [src/tools/tools.ts](), [src/tools/pwa.ts](), [src/context/context.ts]()

---

# Page: DevTools Comments and Reveal Tools

# DevTools Comments and Reveal Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/post-build.ts](scripts/post-build.ts)
- [src/devtools/DevToolsCommentBridge.ts](src/devtools/DevToolsCommentBridge.ts)
- [src/formatters/CommentFormatter.ts](src/formatters/CommentFormatter.ts)
- [src/tools/comments.ts](src/tools/comments.ts)
- [src/types.ts](src/types.ts)
- [tests/McpResponse.test.js.snapshot](tests/McpResponse.test.js.snapshot)
- [tests/devtools/DevToolsCommentBridge.test.ts](tests/devtools/DevToolsCommentBridge.test.ts)
- [tests/formatters/CommentFormatter.test.js.snapshot](tests/formatters/CommentFormatter.test.js.snapshot)
- [tests/formatters/CommentFormatter.test.ts](tests/formatters/CommentFormatter.test.ts)
- [tests/tools/comments.test.js.snapshot](tests/tools/comments.test.js.snapshot)
- [tests/tools/comments.test.ts](tests/tools/comments.test.ts)
- [tests/tools/performance.test.js.snapshot](tests/tools/performance.test.js.snapshot)
- [tests/trace-processing/parse.test.js.snapshot](tests/trace-processing/parse.test.js.snapshot)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the DevTools comments and reveal tools subsystem (`src/tools/comments.ts`) [src/tools/comments.ts:1-226](), the `DevToolsCommentBridge` (`src/devtools/DevToolsCommentBridge.ts`) [src/devtools/DevToolsCommentBridge.ts:1-117](), and associated formatting utilities (`src/formatters/CommentFormatter.ts`) [src/formatters/CommentFormatter.ts:1-99](). This infrastructure enables AI agents to read, resolve, and interact with user-created comment threads inside Google Chrome DevTools, bridge backend DOM nodes/network request identifiers to DevTools panels, and receive real-time change notifications via debounced event bridges.

---

## 1. Architecture of DevTools Comment Integration

The DevTools comment subsystem bridges the Chrome DevTools frontend's internal comment engine (backed by `window.universe.cd4aBridge`) with the Model Context Protocol (MCP) server. When an AI agent runs debugging workflows with the `--devtoolsComments` flag enabled, the server attaches a bridge to the DevTools page to listen for comment thread changes.

```mermaid
graph TD
  subgraph "Code Entity Space"
    A["DevToolsCommentBridge"] --> B["devtoolsPage.exposeFunction"]
    B --> C["__onDevToolsCommentEvent"]
    C --> D["setTimeout #handleCommentEvent"]
    D --> E["onNotification callback"]
    F["window.universe.cd4aBridge"] -->|"CommentThreadsChanged"| G["window.__onDevToolsCommentListener"]
  end
  subgraph "Natural Language Space"
    H["User comments in DevTools"] --> F
    E --> I["AI Agent notified of thread updates"]
  end

  style A fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Event and notification flow across the DevToolsCommentBridge.*

Sources: `src/devtools/DevToolsCommentBridge.ts:22-85` [src/devtools/DevToolsCommentBridge.ts:22-85](), `src/types.ts:42-74` [src/types.ts:42-74]()

---

## 2. Comment and Reveal Tools (`src/tools/comments.ts`)

The tools defined in `src/tools/comments.ts` operate under the `ToolCategory.DEBUGGING` category and require the `devtoolsComments` condition [src/tools/comments.ts:17-24](). They allow interacting with open DevTools windows.

### Tool Definitions

1. **`open_devtools`**: Opens a DevTools window for the selected page instance using `page.openDevTools()` [src/tools/comments.ts:17-39]().
2. **`get_devtools_comments`**: Retrieves user comments from the active DevTools page via `DevToolsCommentBridge.getComments()` [src/tools/comments.ts:41-67]().
3. **`resolve_devtools_comment`**: Appends an agent reply to a comment thread and marks it resolved via `window.universe?.cd4aBridge?.resolveCommentThread(id, reply)` [src/tools/comments.ts:69-127]().
4. **`reveal_in_devtools`**: Navigates DevTools to a target panel (`panelName`) and highlights either a DOM node (via snapshot `uid`) or a network request (via `reqid`) [src/tools/comments.ts:129-226]().

```mermaid
graph TD
  subgraph "Tool Execution Pipeline"
    J["get_devtools_comments"] --> K["page.getDevToolsPage"]
    K --> L["page.ensureDevToolsCommentBridge"]
    L --> M["bridge.getComments"]
    
    N["reveal_in_devtools"] --> O["page.resolveUidToBackendNodeId"]
    N --> P["page.resolveReqidToCdpRequestId"]
    O --> Q["CD4ARevealTarget construction"]
    P --> Q
    Q --> R["devtoolsPage.evaluate cd4aBridge.reveal"]
  end

  style J fill:none,stroke:#000,stroke-width:1px
  style N fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data resolution flow for comment fetching and target revealing.*

Sources: `src/tools/comments.ts:17-227` [src/tools/comments.ts:17-226]()

---

## 3. Comment Formatting and Data Mapping (`src/formatters/CommentFormatter.ts`)

`CommentFormatter` transforms raw `CD4ACommentThread` structures into human-readable text and structured JSON payloads for AI consumption [src/formatters/CommentFormatter.ts:48-99]().

### Key Methods

- `CommentFormatter.from(threads, options)`: Asynchronously resolves backend node IDs to element UIDs (`resolveBackendNodeId`) and CDP request IDs to numeric request identifiers (`resolveCdpRequestId`) [src/formatters/CommentFormatter.ts:55-86]().
- `CommentFormatter.prototype.toString()`: Serializes comment threads into markdown headings (`### Thread: ...`) with comment texts and mapped targets [src/formatters/CommentFormatter.ts:35-46]().
- `CommentFormatter.prototype.toJSON()`: Returns structured array representations of comment threads [src/formatters/CommentFormatter.ts:92-94]().

Sources: `src/formatters/CommentFormatter.ts:1-100` [src/formatters/CommentFormatter.ts:1-99]()

---

## 4. Snapshot Regeneration and Notification Triggering

The `DevToolsCommentBridge` implements a debounced event handler to prevent notification flooding when users rapidly edit comments in the DevTools UI [src/devtools/DevToolsCommentBridge.ts:28-84]().

- **Debounce Timer**: Defaults to `200ms` (`DEFAULT_DEBOUNCE_MS`) [src/devtools/DevToolsCommentBridge.ts:16]().
- **Event Forwarding**: Registers `__onDevToolsCommentEvent` via `devtoolsPage.exposeFunction`, linking frontend `CommentThreadsChanged` events to server notifications [src/devtools/DevToolsCommentBridge.ts:37-68]().
- **Cleanup**: `dispose()` unbinds event listeners and resets `setAgentAttached(false)` across all attached DevTools pages [src/devtools/DevToolsCommentBridge.ts:86-116]().

Sources: `src/devtools/DevToolsCommentBridge.ts:1-118` [src/devtools/DevToolsCommentBridge.ts:1-117]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [src/config/browser-options.ts](src/config/browser-options.ts)
- [src/config/category-options.ts](src/config/category-options.ts)
- [src/config/mcp-options.ts](src/config/mcp-options.ts)
- [src/telemetry/flag_usage_metrics.json](src/telemetry/flag_usage_metrics.json)
- [tests/cli.test.ts](tests/cli.test.ts)

</details>



The configuration system in `chrome-devtools-mcp` is responsible for collecting, parsing, and validating options from command-line arguments, configuration files, and environment variables. It orchestrates browser connection parameters, feature toggles, security boundaries, and telemetry options before initializing the MCP server and its underlying components.

This is a parent section. For deep technical details, refer to the child pages:
- **Configuration Architecture** — [Configuration Architecture](#5.1): Internals of `src/config`, option composition, precedence (`ConfigParser`, `ConfigLocator`), conflict resolution, and `--viaCli` defaults.
- **Flag Reference** — [Flag Reference](#5.2): Complete reference of all CLI flags categorized by connection, launch, categories, filesystem roots, and URL patterns.
- **Security Model: Filesystem Roots and Network Blocking** — [Security Model: Filesystem Roots and Network Blocking](#5.3): Workspace negotiation, path validation, symlink protection, and allowed/blocked URL patterns.

---

## 5.1 Configuration Architecture

The configuration subsystem aggregates disparate option sets—specifically `browserOptions` [src/config/browser-options.ts:9-123](), `getCategoryOptions()` [src/config/category-options.ts:82-90](), `puppeteerOptions`, and `toolOptions`—into a unified schema known as `mcpOptions` [src/config/mcp-options.ts:18-22](). The `ConfigParser` class parses raw arguments, applies environmental overrides, enforces parsing precedence (`CLI > config file > env > defaults`), and handles option conflicts via rules like `CONFLICTING_ARGS` and `IMPLICATIONS`.

For a detailed breakdown of option composition, precedence resolution, and `getCliOptions`, see [Configuration Architecture](#5.1).

**Diagram: Configuration Composition and Parsing**
```mermaid
graph TB
    subgraph "Code Entity Space"
        A["mcpOptions<br/>src/config/mcp-options.ts:18"]
        B["getCategoryOptions()<br/>src/config/category-options.ts:82"]
        C["browserOptions<br/>src/config/browser-options.ts:9"]
        D["ConfigParser<br/>src/config/ConfigParser.ts"]
        E["ConfigLocator<br/>src/config/ConfigLocator.ts"]
        F["parseConfig()<br/>tests/cli.test.ts:20"]
    end
    
    B -->|"composed into"| A
    C -->|"composed into"| A
    A -->|"parsed by"| D
    E -->|"locates config file"| D
    F -->|"invokes"| D
```
**Sources:** [src/config/mcp-options.ts:18-22](), [src/config/category-options.ts:82-90](), [src/config/browser-options.ts:9-123](), [tests/cli.test.ts:20-27]()

---

## 5.2 Flag Reference

All command-line flags accepted by the server are declared in the option modules under `src/config/` and mirror the documentation found in `docs/configuration.md`. These flags are grouped logically into connection strategies (e.g., `--autoConnect`, `--browserUrl`, `--wsEndpoint`), browser launch parameters (`--headless`, `--channel`, `--userDataDir`, `--viewport`), tool category toggles (`--categoryInput`, `--categoryNavigation`, `--categoryMemory`), and experimental features (`--experimentalVision`, `--slim`, `--viaCli`).

For a complete reference table of all flags, their types, defaults, and descriptions, see [Flag Reference](#5.2) and [docs/configuration.md:1-134]().

**Diagram: Flag Categories and Handlers**
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Connection Flags"]
        N2["Launch Flags"]
        N3["Category Flags"]
    end
    subgraph "Code Entity Space"
        C1["browserOptions<br/>src/config/browser-options.ts:9"]
        C2["getCategoryOptions()<br/>src/config/category-options.ts:82"]
        C3["mcpOptions<br/>src/config/mcp-options.ts:18"]
    end
    N1 --> C1
    N2 --> C1
    N3 --> C2
    C1 --> C3
    C2 --> C3
```
**Sources:** [src/config/browser-options.ts:9-123](), [src/config/category-options.ts:82-90](), [src/config/mcp-options.ts:18-22](), [docs/configuration.md:1-134]()

---

## 5.3 Security Model: Filesystem Roots and Network Blocking

The configuration system enforces strict security boundaries around local file access and network requests. Filesystem interactions are restricted by default to temporary directories or explicitly provided workspace roots (e.g., `--filesystem-root` or `--workspace`), validated at runtime to prevent path traversal and symlink attacks. Similarly, network traffic can be constrained using `--blockedUrlPattern` and `--allowedUrlPattern`.

For details on workspace negotiation, `validatePath` checks, and URL pattern rules, see [Security Model: Filesystem Roots and Network Blocking](#5.3).

**Sources:** [src/config/mcp-options.ts:11](), [tests/cli.test.ts:163-215](), [docs/configuration.md:124-130]()

---

# Page: Configuration Architecture

# Configuration Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [scripts/test.js](scripts/test.js)
- [skills/chrome-devtools-cli/SKILL.md](skills/chrome-devtools-cli/SKILL.md)
- [skills/chrome-devtools/SKILL.md](skills/chrome-devtools/SKILL.md)
- [src/bin/chrome-devtools-mcp-main.ts](src/bin/chrome-devtools-mcp-main.ts)
- [src/config/ConfigLocator.ts](src/config/ConfigLocator.ts)
- [src/config/ConfigParser.ts](src/config/ConfigParser.ts)
- [src/config/browser-options.ts](src/config/browser-options.ts)
- [src/config/category-options.ts](src/config/category-options.ts)
- [src/config/cli-options.ts](src/config/cli-options.ts)
- [src/config/mcp-options.ts](src/config/mcp-options.ts)
- [src/telemetry/flag_usage_metrics.json](src/telemetry/flag_usage_metrics.json)
- [src/tools/css.ts](src/tools/css.ts)
- [tests/cli.test.ts](tests/cli.test.ts)
- [tests/config/ConfigLocator.test.ts](tests/config/ConfigLocator.test.ts)
- [tests/config/mcp-options.test.ts](tests/config/mcp-options.test.ts)
- [tests/tools/css.test.ts](tests/tools/css.test.ts)

</details>



## Purpose and Scope

This page documents the internal architecture of the `src/config` subsystem in `chrome-devtools-mcp`. It covers how discrete option schemas (`browser-options.ts`, `category-options.ts`, `puppeteer-options.ts`, and `tool-options.ts`) are composed into the master `mcpOptions` registry [src/config/mcp-options.ts:18-22](), how option precedence is resolved (`CLI > config file > env > defaults`) via `ConfigParser` [src/config/ConfigParser.ts:41-273]() and `ConfigLocator` [src/config/ConfigLocator.ts](), and how validation engines handle mutually exclusive parameters (`CONFLICTING_ARGS`), conditional requirements (`IMPLICATIONS`), and `--viaCli` overrides [src/config/ConfigParser.ts:129-208]().

---

## 1. Option Schema Composition (`src/config` Internals)

The configuration framework separates options into domain-specific modules, which are aggregated into a single Yargs-compatible schema object called `mcpOptions` [src/config/mcp-options.ts:18-22](). 

The constituent modules include:
- **`browser-options.ts`**: Defines connectivity and launch parameters such as `--autoConnect`, `--browserUrl`, `--wsEndpoint`, `--headless`, `--executablePath`, `--isolated`, `--userDataDir`, `--channel`, `--proxyServer`, `--chromeArg`, and `--ignoreDefaultChromeArg` [src/config/browser-options.ts:9-123]().
- **`category-options.ts`**: Dynamically generates boolean flags for each value in the `ToolCategory` enum (e.g., `categoryInput`, `categoryNavigation`, `categoryPerformance`, `categoryMemory`, `categoryExtensions`, `categoryWebmcp`) using `getCategoryOptions()` [src/config/category-options.ts:82-90](). Off-by-default categories omit default values to keep them clean of implicit activation [src/config/category-options.ts:71-76]().
- **`puppeteer-options.ts`**: Handles Puppeteer-specific runtime adjustments.
- **`tool-options.ts`**: Configures individual tool constraints, timeouts, and experimental feature flags.

```mermaid
title "OptionSchemaComposition"
graph TD
    subgraph "Code Entity Space"
        BO[getBrowserOptions] --> MO[mcpOptions]
        CO[getCategoryOptions] --> MO
        PO[puppeteerOptions] --> MO
        TO[toolOptions] --> MO
        MO --> CP[ConfigParser]
        CO --> CC[ToolCategory]
    end
    subgraph "Natural Language Space"
        B["Browser Flags (headless, url)"] --> BO
        C["Category Flags (input, memory)"] --> CO
        P["Puppeteer Settings"] --> PO
        T["Tool Options"] --> TO
    end
```

`getCliOptions()` processes these option groups to support the CLI command generation pipeline [`src/config/cli-options.ts`]().

Sources:
- `src/config/mcp-options.ts` [src/config/mcp-options.ts:1-185]()
- `src/config/browser-options.ts` [src/config/browser-options.ts:1-127]()
- `src/config/category-options.ts` [src/config/category-options.ts:1-106]()

---

## 2. Configuration Precedence and Resolution Pipeline

When the server or CLI binary initializes, the `ConfigParser` class governs configuration discovery and merging following the order: **CLI Flags > Configuration File > Environment Variables > Hardcoded Defaults**.

The resolution pipeline is managed via structured steps in `ConfigParser` [src/config/ConfigParser.ts:41-273]() paired with `ConfigLocator`:

```mermaid
title "ConfigurationResolutionPipeline"
graph TD
    CL[ConfigLocator] -->|Finds JSON Config| PCF[ConfigParser.parseConfigFile]
    CLI[Process.argv] -->|Parses Arguments| PCA[ConfigParser.parseCliArgs]
    ENV[Process.env] -->|Environment Variables| APD[ConfigParser.applyDefaults]
    PCF -->|Merge| MERGE[Resolved Arguments]
    PCA -->|Merge| MERGE
    MERGE --> VC[ConfigParser.validateConflicts]
    VC --> VI[ConfigParser.validateImplications]
    VI --> APD
    APD --> FINAL[ParsedArguments]
```

1. **Discovery (`ConfigLocator`)**: Locates any local `.chrome-devtools-mcp.json` configuration file if an explicit path is omitted.
2. **CLI Parsing (`parseCliArgs`)**: Parses command-line inputs using Yargs with default values stripped, capturing only explicitly provided user inputs [src/config/ConfigParser.ts:79-84]().
3. **File Parsing (`parseConfigFile`)**: Reads, parses, and validates JSON configuration files against strict options [src/config/ConfigParser.ts:90-113]().
4. **Validation (`validateConflicts` & `validateImplications`)**: Evaluates explicit arguments against mutual exclusivity rules and conditional dependency matrices [src/config/ConfigParser.ts:129-159]().
5. **Defaults Application (`applyDefaults`)**: Injects fallback values for unspecified options, adjusting parameters dynamically if `--viaCli` is active or execution occurs within a continuous integration (`CI`) environment [src/config/ConfigParser.ts:166-208]().

Sources:
- `src/config/ConfigParser.ts` [src/config/ConfigParser.ts:41-273]()
- `src/config/ConfigLocator.ts` []()

---

## 3. Conflicting Arguments and Implications

To prevent invalid runtime configurations, `ConfigParser` enforces strict validation rules via `CONFLICTING_ARGS` and `IMPLICATIONS` arrays defined in the options module [src/config/ConfigParser.ts:129-159]().

### Conflict Groups (`CONFLICTING_ARGS`)
Mutually exclusive parameters (such as competing browser connection methods or conflicting filesystem boundary flags) trigger a fatal error if more than one is supplied simultaneously with an active value. For example, passing both `--browserUrl` and `--channel` triggers an exclusivity violation [tests/config/mcp-options.test.ts:95-104]().

### Implications (`IMPLICATIONS`)
Conditional dependencies ensure that enabling a feature option also activates required parent settings. For example:
- `--wsHeaders` strictly requires `--wsEndpoint` [tests/config/mcp-options.test.ts:118-124]().
- `--experimentalFfmpegPath` implies `--experimentalScreencast` [tests/config/mcp-options.test.ts:125-134]().

If an implying argument is set while its prerequisite is omitted or explicitly set to `false`, `validateImplications()` throws an error [src/config/ConfigParser.ts:147-159]().

Sources:
- `src/config/ConfigParser.ts` [src/config/ConfigParser.ts:129-159]()
- `tests/config/mcp-options.test.ts` [tests/config/mcp-options.test.ts:82-136]()

---

## 4. Special Runtime Defaults and `--viaCli`

When the MCP server is invoked via the `chrome-devtools` CLI wrapper rather than directly by an MCP client, the `--viaCli` flag is injected [src/config/mcp-options.ts:168-174](). 

`applyDefaults()` handles `--viaCli` by altering baseline option profiles via `getMcpOptionsForViaCli()` [src/config/ConfigParser.ts:167-208]():
- **Headless Mode**: Defaults to `headless: true` unless overridden.
- **Isolated Profiles**: Defaults to `isolated: true` for clean ephemeral sessions when connecting to launched instances [tests/config/mcp-options.test.ts:161-170]().
- **Filesystem Access**: Automatically sets `allowUnrestrictedPaths: true` unless an explicit workspace or restricted path root is supplied [tests/config/mcp-options.test.ts:173-180]().
- **Extensions**: Automatically enables `--categoryExtensions` [tests/cli.test.ts:74-83]().

Additionally, environment variables like `CI` or `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS` automatically override telemetry options, disabling `usageStatistics` to prevent metric submission in test environments [src/config/mcp-options.ts:122-127](), [tests/config/mcp-options.test.ts:191-200]().

Sources:
- `src/config/ConfigParser.ts` [src/config/ConfigParser.ts:166-208]()
- `src/config/mcp-options.ts` [src/config/mcp-options.ts:162-174]()
- `tests/config/mcp-options.test.ts` [tests/config/mcp-options.test.ts:137-200]()

---

# Page: Flag Reference

# Flag Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced-usage.md](docs/advanced-usage.md)
- [docs/client-configurations.md](docs/client-configurations.md)
- [docs/configuration.md](docs/configuration.md)
- [src/config/browser-options.ts](src/config/browser-options.ts)
- [src/config/category-options.ts](src/config/category-options.ts)
- [src/config/mcp-options.ts](src/config/mcp-options.ts)
- [src/telemetry/flag_usage_metrics.json](src/telemetry/flag_usage_metrics.json)
- [tests/cli.test.ts](tests/cli.test.ts)

</details>



## Purpose and Scope
This page provides a complete technical reference for all command-line options and flags supported by `chrome-devtools-mcp`. These options configure browser connection strategies, profile management, category filtering, filesystem security boundaries, URL blocking, telemetry collection, and debug logging. All configuration options are consolidated in `src/config/mcp-options.ts` [src/config/mcp-options.ts:18-185](), composed from modular options files like `browserOptions` [src/config/browser-options.ts:9-123]() and `getCategoryOptions()` [src/config/category-options.ts:82-90](), and parsed via the `ConfigParser` class.

Sources: [src/config/mcp-options.ts:18-185](), [src/config/browser-options.ts:9-123](), [src/config/category-options.ts:82-90]()

---

## 1. Configuration System and Data Flow

The configuration architecture combines browser-specific options, category toggles, Puppeteer bindings, and tool behaviors into a unified `mcpOptions` dictionary [src/config/mcp-options.ts:18-22](). The `ConfigParser` class processes raw command-line arguments (from `process.argv`), applies environment overrides, validates mutually exclusive arguments (such as `--allowUnrestrictedPaths` and `--filesystemRoot`), and yields a validated options object used to initialize the MCP server and browser manager [tests/cli.test.ts:20-27]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["CLI Arguments<br/>(--auto-channels, --workspace)"]
    end
    subgraph "Code Entity Space"
        B["ConfigParser<br/>src/config/ConfigParser.ts"]
        C["mcpOptions<br/>src/config/mcp-options.ts:18"]
        D["browserOptions<br/>src/config/browser-options.ts:9"]
        E["getCategoryOptions()<br/>src/config/category-options.ts:82"]
        F["ConfigParser.parse()<br/>tests/cli.test.ts:20"]
    end
    A -->|"Parsed by Yargs"| B
    B -->|"Reads schema"| C
    C -->|"Merges"| D
    C -->|"Merges"| E
    B -->|"Returns config"| F
```
**Sources:** [src/config/mcp-options.ts:18-22](), [src/config/browser-options.ts:9-123](), [src/config/category-options.ts:82-90](), [tests/cli.test.ts:20-27]()

---

## 2. Connection Flags

Connection flags determine how the MCP server connects to a Chrome target, either by launching a managed instance or attaching to an existing browser session.

| Flag | Type | Description |
| :--- | :--- | :--- |
| `--autoConnect` / `--auto-connect` | `boolean` | **Chrome 144+ only.** Automatically connects to a local browser instance identified by the `--channel` parameter. Requires remote debugging enabled via `chrome://inspect/#remote-debugging`. [src/config/browser-options.ts:10-15]() |
| `--browserUrl` / `--browser-url` (`-u`) | `string` | Connects to a running, debuggable Chrome instance via HTTP (e.g., `http://127.0.0.1:9222`). Validates URL syntax upon parsing. [src/config/browser-options.ts:16-32]() |
| `--wsEndpoint` / `--ws-endpoint` (`-w`) | `string` | Connects to a running Chrome instance via a specific WebSocket URL (`ws://` or `wss://`). [src/config/browser-options.ts:33-57]() |
| `--wsHeaders` / `--ws-headers` | `string` | Custom headers for WebSocket connections in JSON format (e.g., `'{"Authorization":"Bearer token"}'`). Requires `--wsEndpoint`. [src/config/browser-options.ts:58-78]() |

Sources: [src/config/browser-options.ts:9-78]()

---

## 3. Launch and Process Flags

When the server does not attach to an existing browser via connection flags, it launches a new Chrome process with these parameters.

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--headless` | `boolean` | `false` | Runs Chrome in headless (no UI) mode. [src/config/browser-options.ts:79-83]() |
| `--executablePath` / `--executable-path` (`-e`) | `string` | - | Path to a custom Chrome executable binary. [src/config/browser-options.ts:84-88]() |
| `--isolated` | `boolean` | `false` | Creates a temporary user-data directory that is automatically deleted after the browser closes. [src/config/browser-options.ts:89-94]() |
| `--userDataDir` / `--user-data-dir` | `string` | (standard) | Path to the Chrome user data directory. Defaults to `$HOME/.cache/chrome-devtools-mcp/chrome-profile`. [src/config/browser-options.ts:95-99]() |
| `--channel` | `string` | `stable` | Specifies the Chrome release channel (`canary`, `dev`, `beta`, `stable`). [src/config/browser-options.ts:100-106]() |
| `--proxyServer` / `--proxy-server` | `string` | - | Proxy server configuration passed to Chrome via `--proxy-server`. [src/config/browser-options.ts:107-110]() |
| `--chromeArg` / `--chrome-arg` | `array` | - | Additional command-line arguments passed directly to the launched Chrome process. [src/config/browser-options.ts:111-116]() |
| `--ignoreDefaultChromeArg` / `--ignore-default-chrome-arg` | `array` | - | Explicitly disables default arguments normally supplied to Chrome. [src/config/browser-options.ts:117-122]() |
| `--viewport` | `string` | - | Initial viewport dimensions (e.g., `1280x720`). Coerced into an object with `width` and `height` properties [tests/cli.test.ts:140-149](). |
| `--acceptInsecureCerts` / `--accept-insecure-certs` | `boolean` | `false` | Ignores self-signed and expired SSL certificate errors. [src/config/mcp-options.ts:119-122]() |

Sources: [src/config/browser-options.ts:79-122](), [src/config/mcp-options.ts:119-122](), [tests/cli.test.ts:140-149]()

---

## 4. Category and Tool Flags

Category flags govern tool registration. Categories are generated dynamically via `getCategoryOptions()` in `src/config/category-options.ts`. Standard categories default to `true` (enabled), whereas advanced or experimental categories are off-by-default (`false`) [src/config/category-options.ts:31-59]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    A["ToolCategory Enum<br/>src/tools/categories.js"]
    B["categoryOverrides<br/>src/config/category-options.ts:24"]
    C["createOption()<br/>src/config/category-options.ts:61"]
    D["getCategoryOptions()<br/>src/config/category-options.ts:82"]
    end
    A -->|"Iterates values"| D
    D -->|"Looks up overrides"| B
    B -->|"Builds option schema"| C
```

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--categoryInput` / `--category-input` | `true` | Enables/disables input automation tools (`click`, `fill`, etc.). [docs/configuration.md:7-11]() |
| `--categoryNavigation` / `--category-navigation` | `true` | Enables/disables navigation tools (`navigate_page`, `new_page`, etc.). [docs/configuration.md:12-16]() |
| `--categoryEmulation` / `--category-emulation` | `true` | Enables/disables emulation tools (`emulate`, `resize_page`). [docs/configuration.md:17-21]() |
| `--categoryPerformance` / `--category-performance` | `true` | Enables/disables tracing and performance insights (`performance_start_trace`, `lighthouse_audit`). [docs/configuration.md:22-26]() |
| `--categoryNetwork` / `--category-network` | `true` | Enables/disables network inspection tools (`list_network_requests`, `get_network_request`). [docs/configuration.md:27-31]() |
| `--categoryDebugging` / `--category-debugging` | `true` | Enables/disables debugging tools (`evaluate_script`, `take_snapshot`). [docs/configuration.md:32-36]() |
| `--categoryMemory` / `--category-memory` | `true` | Enables/disables memory inspection tools. [docs/configuration.md:47-51]() |
| `--categoryExtensions` / `--category-extensions` | `false` | Enables extension management tools (requires pipe connection). [src/config/category-options.ts:44-48]() |
| `--categoryExperimentalThirdParty` / `--category-experimental-third-party` | `false` | Enables third-party developer tools exposed by pages via WebMCP or discovery. [src/config/category-options.ts:49-53]() |
| `--categoryExperimentalWebmcp` / `--category-experimental-webmcp` | `false` | Enables WebMCP protocol tools (requires Chrome 150+ and `--enable-features=WebMCP`). [src/config/category-options.ts:39-43]() |
| `--categoryPwa` / `--category-pwa` | `false` | Enables PWA automation tools (install, launch, uninstall). Requires pipe connection. [src/config/category-options.ts:54-58]() |
| `--slim` | `false` | Exposes a lightweight subset of 3 core tools (navigation, script execution, screenshots). [src/config/mcp-options.ts:162-167]() |

Sources: [src/config/category-options.ts:24-90](), [src/config/mcp-options.ts:162-167](), [docs/configuration.md:7-58]()

---

## 5. Filesystem Roots and Security Flags

These options manage access to the local filesystem for operations such as file uploads, path validations, and saving network responses.

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--filesystemRoot` / `--workspace` | `array` | `[os.tmpdir()]` | Restricts file access to specified workspace directories. Validated by `validatePath`. [src/config/mcp-options.ts:11]() |
| `--allowUnrestrictedPaths` / `--allow-unrestricted-paths` | `boolean` | `false` | Disables filesystem root restrictions (deprecated; use `--workspace=/` instead). Mutually exclusive with `--filesystemRoot`. [src/config/mcp-options.ts:181-185](), [tests/cli.test.ts:192-201]() |

Sources: [src/config/mcp-options.ts:11-185](), [tests/cli.test.ts:163-212]()

---

## 6. URL Patterns and Networking Flags

Network security flags restrict the browser's reach using the URL Pattern specification (`https://urlpattern.spec.whatwg.org/`).

| Flag | Type | Description |
| :--- | :--- | :--- |
| `--blockedUrlPattern` / `--blocked-url-pattern` | `array` | Blocks network access to matching URL patterns, silently detaching from target pages matching the pattern. Regular expression groups are rejected for safety. [docs/configuration.md:124-126]() |
| `--allowedUrlPattern` / `--allowed-url-pattern` | `array` | Restricts browser network access to *only* allowed URL patterns (requires Chrome 149+). [docs/configuration.md:128-130]() |

Sources: [docs/configuration.md:124-130]()

---

## 7. Data Format and Output Flags

These options control how data returned by tool calls is serialized, encoded, and formatted for AI consumption.

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--screenshotFormat` / `--screenshot-format` | `string` | `png` | Overrides the default image format for `take_screenshot` (`png`, `jpeg`, `webp`). [docs/configuration.md:132-134]() |
| `--experimentalStructuredContent` / `--experimental-structured-content` | `boolean` | `false` | Enables structured formatted content output across tools. [src/config/mcp-options.ts:58-62]() |
| `--experimentalDataFormat` / `--experimental-data-format` | `string` | `default` | Overrides structured text encoding format (`default`, `toon`, `gcf`). [src/config/mcp-options.ts:70-77]() |
| `--redactNetworkHeaders` / `--redact-network-headers` | `boolean` | `false` | Redacts sensitive network headers before returning payloads to the MCP client. [src/config/mcp-options.ts:175-180]() |

Sources: [src/config/mcp-options.ts:58-180](), [docs/configuration.md:132-134]()

---

## 8. Telemetry and Analytics Flags

Telemetry flags configure usage tracking and integration with Google performance infrastructure.

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--usageStatistics` / `--usage-statistics` | `boolean` | `true` | Opts out of anonymous usage statistics collected via Clearcut. Automatically disabled if `CI` or `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS` env variables are set. [src/config/mcp-options.ts:122-127]() |
| `--performanceCrux` / `--performance-crux` | `boolean` | `true` | Sends trace URLs to the Chrome User Experience Report (CrUX) API to fetch field performance data. [src/config/mcp-options.ts:116-121]() |
| `--clearcutEndpoint` | `string` | - | Hidden flag specifying a custom endpoint for Clearcut telemetry reporting. [src/config/mcp-options.ts:146-150]() |
| `--clearcutForceFlushIntervalMs` | `number` | - | Hidden flag specifying force flush intervals for testing telemetry dispatch. [src/config/mcp-options.ts:151-155]() |
| `--clearcutIncludePidHeader` | `boolean` | `false` | Hidden flag to include the watchdog PID in Clearcut headers. [src/config/mcp-options.ts:156-161]() |
| `--viaCli` / `--via-cli` | `boolean` | `false` | Internal hidden flag set when the server is spawned via the `chrome-devtools` CLI client. [src/config/mcp-options.ts:168-174]() |

Sources: [src/config/mcp-options.ts:116-174](), [src/telemetry/flag_usage_metrics.json:1-307]()

---

## 9. Logging and Debugging Flags

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--logFile` / `--log-file` | `string` | - | Writes debug logs to the specified file path. Combine with `NODE_DEBUG=*` for verbose logging. [src/config/mcp-options.ts:23-27]() |
| `--pageIdRouting` / `--page-id-routing` | `boolean` | `true` | Requires `pageId` on page-scoped tools to route calls across concurrent sessions. Use `--no-page-id-routing` to disable. [src/config/mcp-options.ts:28-33]() |
| `--sourceMaps` / `--source-maps` | `boolean` | `true` | Enables source map resolution in DevTools. [src/config/mcp-options.ts:140-145]() |
| `--memoryDebugging` | `boolean` | `false` | Enables advanced memory analysis tools such as heap snapshot generation (alias: `--experimentalMemory`). [src/config/mcp-options.ts:52-57]() |

Sources: [src/config/mcp-options.ts:23-57](), [src/config/mcp-options.ts:140-145]()

---

# Page: Security Model: Filesystem Roots and Network Blocking

# Security Model: Filesystem Roots and Network Blocking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [src/utils/files.ts](src/utils/files.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/network_blocking.test.ts](tests/network_blocking.test.ts)
- [tests/roots.test.ts](tests/roots.test.ts)
- [tests/utils/files.test.ts](tests/utils/files.test.ts)
- [tests/utils/logger.test.ts](tests/utils/logger.test.ts)

</details>



## Purpose and Scope

This page details the security architecture of `chrome-devtools-mcp`, focusing on filesystem sandboxing via the Model Context Protocol (MCP) roots capability, canonical path resolution, symlink protection, output file permissions, and browser-level network request guardrails. It also outlines the reporting policy defined for vulnerabilities and intentional features.

Sources: [SECURITY.md:1-30](), [src/utils/files.ts:1-64]()

---

## 1. MCP Roots and Filesystem Sandboxing

`chrome-devtools-mcp` implements filesystem security through the MCP `roots` capability. When an MCP client connects, it can optionally advertise workspace roots. The server tracks these roots via `McpContext` to restrict file access operations.

### Key Mechanisms:
* **Optional Negotiation**: If a client omits the optional MCP roots capability during initialization, the server denies access to arbitrary paths while explicitly retaining read/write access to the OS temporary directory (`os.tmpdir()`) [tests/roots.test.ts:33-49]().
* **Validation**: Every filesystem-bound operation invokes `McpContext.validatePath()`, ensuring the target path resolves within an authorized workspace root or the temporary directory [tests/roots.test.ts:24-31]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["AgentRequestsFileAccess"] --> B["ToolCallWithFilePath"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["McpContext.validatePath"]
        C --> D["resolveCanonicalPath"]
        D --> E{"IsWithinRootsOrTmp?"}
        E -- "Yes" --> F["AllowFileAccess"]
        E -- "No" --> G["ThrowAccessDeniedError"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

*Figure 1: Path validation data flow bridging natural language requests to `McpContext` validation.*

Sources: [SECURITY.md:21-25](), [tests/roots.test.ts:24-74]()

---

## 2. Symlink Protection and Path Canonicalization

To prevent path traversal attacks involving symbolic links or relative directory components (e.g., `../`), all file paths undergo strict canonicalization prior to permission checks.

### Implementation (`resolveCanonicalPath`)
The function `resolveCanonicalPath` in `src/utils/files.ts` handles path resolution:
1. It resolves absolute paths using `path.resolve()` [src/utils/files.ts:19]().
2. It calls `fs.realpath()` to traverse and resolve all symbolic links [src/utils/files.ts:22]().
3. If a target file does not yet exist (common for output exports like screenshots or memory dumps), it walks up the directory tree to find the nearest existing ancestor directory, resolves its canonical path, and appends the remaining uncreated path segments [src/utils/files.ts:31-59]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Path Resolution Space"]
        H["TargetFilePathInput"] --> I["CallResolveCanonicalPath"]
    end

    subgraph CodeEntitySpace ["src/utils/files.ts"]
        I --> J["path.resolve"]
        J --> K["fs.realpath"]
        K -- "File Exists" --> L["ReturnCanonicalPath"]
        K -- "ENOENT (Missing File)" --> M["FindNearestExistingAncestor"]
        M --> N["fs.realpath(parent)"]
        N --> O["ReconstructPathWithMissingSegments"]
        O --> L
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

*Figure 2: Canonical path resolution flow for existing and non-existing filesystem targets.*

Sources: [src/utils/files.ts:18-64](), [tests/utils/files.test.ts:39-163]()

---

## 3. File Permissions and Extension Enforcement

When tools save output artifacts to disk, `McpContext` enforces explicit security policies regarding file types and extensions:
* **Extension Enforcement**: `McpContext.ensureExtension()` checks that output files terminate with safe, expected extensions (e.g., `.json`, `.txt`, `.png`, `.zip`), appending or correcting extensions when necessary [tests/roots.test.ts:76-129]().
* **Boundary Checks**: Extension-enforced paths are evaluated against the active workspace roots; paths resolving outside authorized roots trigger an `AccessDenied` exception [tests/roots.test.ts:130-147]().

Sources: [tests/roots.test.ts:76-147]()

---

## 4. Network Guardrails and URL Blocking

`chrome-devtools-mcp` allows operators to configure network guardrails via the `--blocked-url-pattern` and `--allowed-url-pattern` flags. These patterns restrict network access within attached Chrome DevTools targets.

### Operational Characteristics:
* **Target Scope**: Network filtering applies to browser targets attached while the MCP server runs. It is implemented at the browser/DevTools protocol layer, not as an OS-level network sandbox [SECURITY.md:27-30]().
* **Integration**: URL blocking remains active across tool executions, including navigation, script evaluation, and performance audits such as `lighthouseAudit` [tests/network_blocking.test.ts:1-218]().

| Flag | Behavior |
| :--- | :--- |
| `--blocked-url-pattern` | Rejects requests matching specified URL glob or regex patterns. |
| `--allowed-url-pattern` | Restricts navigation and fetches exclusively to patterns matching the allowlist. |

Sources: [SECURITY.md:27-30](), [tests/network_blocking.test.ts:18-148]()

---

## 5. Security Reporting Policy (`SECURITY.md`)

The project follows a defined vulnerability reporting and scope policy:
* **Reporting Channels**: Security issues should be reported via the [Google Open Source Software Vulnerability Reward Program](https://bughunters.google.com/about/rules/open-source/google-open-source-software-vulnerability-reward-program-rules) [SECURITY.md:3]().
* **Agent Responsibility**: The calling AI agent or client application is responsible for validating inputs before executing tool calls [SECURITY.md:7]().
* **Intentional Capabilities**: Features that write files to disk (screenshots, downloads), load source maps, or dynamically load Chrome extensions are documented capabilities, not vulnerabilities [SECURITY.md:9]().
* **Content Transparency**: Web content is returned as-is (Markdown or structured content) to facilitate inspection. Clients handling untrusted content must implement defenses against prompt injection [SECURITY.md:11-17]().

Sources: [SECURITY.md:1-20]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server.json](server.json)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/roots.test.ts](tests/roots.test.ts)
- [tests/utils/files.test.ts](tests/utils/files.test.ts)
- [tests/utils/logger.test.ts](tests/utils/logger.test.ts)

</details>



This page serves as the parent section for contributors working on the `chrome-devtools-mcp` codebase. It covers high-level concepts for setting up your environment, building, testing, extending with new tools, utilizing testing mocks, and evaluating AI model performance. For end-user configuration and installation, see [Getting Started](#2). For architecture details, see [Architecture](#3).

---

## Contributor Requirements

Before submitting contributions, developers must review and adhere to project standards:
- **Contributor License Agreement (CLA)**: All contributions must be accompanied by a signed Google CLA [CONTRIBUTING.md:7-13]().
- **Community Guidelines**: The project follows Google's Open Source Community Guidelines [CONTRIBUTING.md:23-24]().
- **Code Reviews and Commits**: Changes are reviewed via GitHub pull requests [CONTRIBUTING.md:30-33](). Commit messages and PR titles must follow [Conventional Commits](https://www.conventionalcommits.org/) [CONTRIBUTING.md:37-38]().

Sources: [CONTRIBUTING.md:7-38]()

---

## Development Workflow Overview

The development lifecycle revolves around building TypeScript code, running test suites, regenerating documentation, and evaluating AI integration behavior.

**Developer Activity to Script Mapping**

```mermaid
flowchart TD
    A["CloneAndInstall"] --> B["npm ci"]
    B --> C["DevelopmentCycle"]
    C --> D["npm run build"]
    D --> E["tsc"]
    D --> F["scripts/post-build.ts"]
    C --> G["npm run test"]
    G --> D
    G --> H["scripts/test.js"]
    C --> I["npm run gen"]
    I --> D
    I --> J["scripts/generate-docs.ts"]
    C --> K["npm run eval"]
    K --> D
    K --> O["scripts/eval_gemini.ts"]
```
Sources: [tsconfig.json:1-13](), [CONTRIBUTING.md:72-79](), [scripts/post-build.ts:1-21]()

---

## Child Pages in This Section

For detailed technical guidance, see the following child pages:

- **6.1 Development Setup**: Cloning with submodules ([.gitmodules](), [scripts/prepare.ts](), [clean-submodules.ts]()), `tsconfig.json`, Prettier, ESLint configuration, and custom lint rules (`check-license`, `enforce-using`, `require-parsed-arguments`), alongside [AGENTS.md]() and [CONTRIBUTING.md]() conventions. For details, see [Development Setup](#6.1).
- **6.2 Building and Testing**: NPM scripts (`build`, `bundle`, `gen`, `test`), post-build DevTools mocks, the custom test runner [scripts/test.js](), snapshot testing setup, [tests/server.ts]() fixtures, and the GitHub Actions CI matrix. For details, see [Building and Testing](#6.2).
- **6.3 Creating New Tools**: Step-by-step workflow for implementing tools using `defineTool` vs `definePageTool`, Zod schemas, category annotations, handlers with `Context`/`Response`, tool registration in `tools.ts`, tests, and automatic documentation/CLI/metrics generation via [scripts/generate-docs.ts](), [generate-cli.ts](), and [update_metrics.ts](). For details, see [Creating New Tools](#6.3).
- **6.4 Testing Utilities and Mocks**: [tests/utils.ts]() helpers (`withBrowser`, `withMcpContext`, `runCli`), [tests/mocks.ts]() Sinon stub factories for Puppeteer/DevTools objects, fixtures, e2e tests, and snapshot conventions. For details, see [Testing Utilities and Mocks](#6.4).
- **6.5 AI Model Evaluation and Profiling**: [scripts/eval_gemini.ts]() and the `eval_scenarios` suite (input, console, network, CSS, cookies, page-id routing), `eval_result` reporting, plus [scripts/profile]() tooling and `count_tokens.ts`. For details, see [AI Model Evaluation and Profiling](#6.5).

Sources: [package.json:11-40](), [CONTRIBUTING.md:1-158]()

---

## Quick-Start Commands Reference

Commonly used maintenance and verification scripts defined in [package.json]() include:

| Task | Command | Description |
|---|---|---|
| Install dependencies | `npm ci` | Clean install of dependencies and submodules |
| Build project | `npm run build` | Compiles TypeScript and runs post-build mocks [package.json:16-16]() |
| Run test suite | `npm run test` | Executes tests via [scripts/test.js]() [package.json:24-24]() |
| Format codebase | `npm run format` | Runs ESLint and Prettier with auto-fix [package.json:18-18]() |
| Regenerate assets | `npm run gen` | Builds and updates CLI options, docs, and metrics [package.json:20-20]() |
| Run AI evaluation | `npm run eval` | Executes Gemini evaluation scenarios [package.json:36-36]() |

Sources: [package.json:11-40]()

---

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/settings.json](.gemini/settings.json)
- [.gitmodules](.gitmodules)
- [.prettierignore](.prettierignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [eslint.config.js](eslint.config.js)
- [scripts/clean-submodules.ts](scripts/clean-submodules.ts)
- [scripts/eslint_rules/enforce-using-rule.js](scripts/eslint_rules/enforce-using-rule.js)
- [scripts/eslint_rules/local-plugin.js](scripts/eslint_rules/local-plugin.js)
- [scripts/eslint_rules/require-parsed-arguments-rule.js](scripts/eslint_rules/require-parsed-arguments-rule.js)
- [scripts/eval_gemini.ts](scripts/eval_gemini.ts)
- [scripts/prepare.ts](scripts/prepare.ts)
- [scripts/profile/inspector.ts](scripts/profile/inspector.ts)
- [scripts/profile/profile_mcp.ts](scripts/profile/profile_mcp.ts)
- [src/third_party/devtools-formatter-worker.ts](src/third_party/devtools-formatter-worker.ts)
- [src/third_party/devtools-heap-snapshot-worker.ts](src/third_party/devtools-heap-snapshot-worker.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/roots.test.ts](tests/roots.test.ts)
- [tests/utils/files.test.ts](tests/utils/files.test.ts)
- [tests/utils/logger.test.ts](tests/utils/logger.test.ts)

</details>



This page covers the steps required to clone, configure, and run the `chrome-devtools-mcp` codebase locally as a contributor. It includes prerequisites, submodule management, dependency installation, TypeScript and Prettier configuration, ESLint rules, custom local plugins, and AGENTS.md/CONTRIBUTING.md conventions.

---

## Prerequisites

| Requirement | Version Constraint |
|---|---|
| Node.js | `^20.19.0 || ^22.12.0 || >=23` [package.json]() |
| npm | bundled with Node.js |
| Chrome (optional) | For integration tests; `--channel` flag supports stable/beta/dev/canary |

The Node.js version constraint is declared in `package.json` and is enforced at startup. Using an unsupported version causes an immediate runtime error.

Sources: [package.json:1-50](), [eslint.config.js:27-33]()

---

## Cloning and Submodule Management

To set up the local repository and handle the `devtools-frontend` submodule, run:

```sh
git clone https://github.com/ChromeDevTools/chrome-devtools-mcp.git
cd chrome-devtools-mcp
npm ci
npm run build
```

The `.gitmodules` file tracks the `devtools-frontend` repository as a shallow sparse checkout under `third_party/devtools-frontend` [.gitmodules:1-6](). 

### `scripts/prepare.ts` and `scripts/clean-submodules.ts`
During `npm run prepare` (which triggers automatically during installation), `scripts/prepare.ts` executes:
1. **Submodule Sparse Checkout Initialization**: Clones only the required directories (`/front_end/`, `/mcp/`, `/extension-api/`) from `devtools-frontend` to save bandwidth and storage, using `git clone --no-checkout --depth 1 --filter=blob:none` and `git sparse-checkout set` [scripts/prepare.ts:41-90]().
2. **Git Submodule Absorption**: Relocates the submodule `.git` directory into the superproject's `.git/modules` via `git submodule absorbgitdirs` [scripts/prepare.ts:92-96]().
3. **Type Conflict Resolution**: Removes conflicting global `HTMLElementEventMap` declarations from `@paulirish/trace_engine/models/trace/ModelImpl.d.ts` to prevent duplicate type definition errors (`TS2717`) when both `devtools-frontend` and `@paulirish/trace_engine` are present [scripts/prepare.ts:19-39]().

Sources: [.gitmodules:1-6](), [scripts/prepare.ts:1-116]()

---

## Project Structure

**Repository Layout and Code Entity Space**

```mermaid
graph TD
  root["chrome-devtools-mcp/"] --> src["src/"]
  root --> tests["tests/"]
  root --> scripts["scripts/"]
  root --> third_party["third_party/ (devtools-frontend submodule)"]

  src --> bin["bin/ (chrome-devtools-mcp.ts, chrome-devtools.ts)"]
  src --> config["config/ (ConfigParser, cli-options.ts)"]
  src --> server["index.ts (McpServer factory)"]
  src --> toolHandler["ToolHandler.ts (Zod validation, mutex)"]
  src --> tools["tools/ (ToolDefinition.ts, categories.ts)"]
  src --> context["McpContext.ts & McpPage.ts"]
  src --> processors["processors/ (TraceEngine, HeapSnapshotManager)"]

  scripts --> prepare["prepare.ts (Sparse checkout, type fix)"]
  scripts --> localPlugin["eslint_rules/ (local-plugin.js)"]
  scripts --> postBuild["post-build.ts (DevTools mocks)"]

  tests --> serverTest["server.ts (TestServer fixtures)"]
  tests --> testRoots["roots.test.ts"]
  tests --> testFiles["utils/files.test.ts"]

  style root fill:#fff,stroke:#000,stroke-width:2px
  style src fill:#fff,stroke:#000,stroke-width:1px
  style localPlugin fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [.gitmodules:1-6](), [scripts/prepare.ts:1-116](), [scripts/eslint_rules/local-plugin.js:1-21](), [eslint.config.js:1-184]()

---

## TypeScript Configuration (`tsconfig.json`)

The project uses `tsconfig.json` to compile server code and integrate with `devtools-frontend` type definitions.

### Compiler Options
- `target`: `es2023` for modern JavaScript features.
- `moduleResolution`: `bundler` optimized for modern bundling pipelines.
- `noImplicitOverride`: `true` to enforce explicit override annotations in class hierarchies.

### DevTools Mocks and Build Step
Because `devtools-frontend` expects a browser runtime, `npm run build` runs `tsc` followed by `scripts/post-build.ts`, which generates Node.js-compatible mocks for browser globals (e.g., `i18n`, `codemirror.next`, `Runtime`) inside the `build/` directory.

Sources: [eslint.config.js:27-56](), [scripts/prepare.ts:1-116]()

---

## Prettier Configuration

Formatting is enforced via Prettier. The `.prettierignore` file excludes generated artifacts, bundles, submodules, and plugin manifests whose specific formatting is managed or required by external release tooling:

```
# Prettier-only ignores.
CHANGELOG.md
src/third_party/lighthouse-devtools-mcp-bundle.js
third_party/devtools-frontend

# Release-please formatting breaks CI checks
.claude-plugin/plugin.json
.cursor-plugin/plugin.json
.github/plugin/plugin.json
gemini-extension.json
mcp.json
plugin.json
```

Sources: [.prettierignore:1-12]()

---

## ESLint Configuration and Custom Rules

The codebase uses ESLint flat configuration (`eslint.config.js`) paired with a local plugin (`scripts/eslint_rules/local-plugin.js`) that defines repository-specific rules [eslint.config.js:1-184](), [scripts/eslint_rules/local-plugin.js:1-21]().

### Custom Rules in `@local` Plugin
1. **`@local/check-license`**: Enforces that every source file contains the Apache-2.0 license header [eslint.config.js:80](), [scripts/eslint_rules/local-plugin.js:15]().
2. **`@local/enforce-using`**: Applied to test files (`**/*.test.ts`) to require the `using` explicit resource management keyword for disposable resources (like temporary directories created via `createTempDir()`), preventing resource leaks [eslint.config.js:181](), [tests/roots.test.ts:52](), [tests/utils/files.test.ts:41]().
3. **`@local/enforce-zod-schema`**: Applied to tool definitions (`src/tools/**/*.ts`) to forbid `.nullable()` and `.object()` types, ensuring tool schemas are optimized for AI model parsing [eslint.config.js:170](), [CONTRIBUTING.md:155-158]().
4. **`@local/require-parsed-arguments`**: Enforces correct argument parsing patterns in tool handlers [eslint.config.js:171](), [scripts/eslint_rules/local-plugin.js:19]().
5. **`@local/no-direct-third-party-imports`**: Forbids direct imports from restricted third-party paths, routing them through barrel files like `src/third_party/index.ts` [eslint.config.js:154](), [scripts/eslint_rules/local-plugin.js:17]().

**ESLint Rule and Import Enforcement Architecture**

```mermaid
graph TD
  subgraph "Source Files (src/**/*.ts)"
    toolFiles["src/tools/*.ts"]
    srcFiles["src/**/*.ts"]
  end

  subgraph "Test Files (**/*.test.ts)"
    testFiles["tests/**/*.test.ts"]
  end

  subgraph "Custom ESLint Rules (@local)"
    checkLicense["@local/check-license"]
    enforceUsing["@local/enforce-using"]
    enforceZod["@local/enforce-zod-schema"]
    noDirectImp["@local/no-direct-third-party-imports"]
  end

  toolFiles --> enforceZod
  toolFiles --> noDirectImp
  srcFiles --> checkLicense
  testFiles --> enforceUsing

  style checkLicense fill:#fff,stroke:#000,stroke-width:1px
  style enforceUsing fill:#fff,stroke:#000,stroke-width:1px
  style enforceZod fill:#fff,stroke:#000,stroke-width:1px
  style noDirectImp fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [eslint.config.js:1-184](), [scripts/eslint_rules/local-plugin.js:1-21](), [CONTRIBUTING.md:155-158]()

---

## Conventions: `AGENTS.md` and `CONTRIBUTING.md`

Contributors and automated agents interacting with the repository must adhere to the conventions defined in `AGENTS.md` and `CONTRIBUTING.md`:

- **TypeScript Restrictions (`AGENTS.md`)**:
  - Do not use `any`, the `as` keyword for type casting, `!` for type assertions, or `@ts-ignore` / `@ts-nocheck` / `@ts-expect-error` comments [AGENTS.md:12-19]().
  - Prefer `for..of` loops over `forEach` [AGENTS.md:20]().
- **Testing Guidelines (`AGENTS.md`)**:
  - Prefer mock-based unit tests over real-browser tests unless CDP events or browser lifecycle integration are specifically required [AGENTS.md:27]().
  - Centralize mock factories in `tests/mocks.ts` using `sinon.createStubInstance(Class)` and type them with `sinon.SinonStubbedInstance<Class>` [AGENTS.md:35-39]().
  - Always clean up stubs with `afterEach(() => sinon.restore())` [AGENTS.md:51]().
- **Contribution Workflow (`CONTRIBUTING.md`)**:
  - Sign the Google Contributor License Agreement (CLA) [CONTRIBUTING.md:7-19]().
  - Follow [Conventional Commits](https://www.conventionalcommits.org/) for pull request titles and commit messages [CONTRIBUTING.md:35-38]().
  - Run `npm run gen` to update CLI tool reference documentation whenever tool definitions change [CONTRIBUTING.md:119-122]().

Sources: [AGENTS.md:1-57](), [CONTRIBUTING.md:1-158]()

Sources: [eslint.config.js:1-184], [scripts/prepare.ts:1-116], [scripts/eslint_rules/local-plugin.js:1-22], [.prettierignore:1-13], [AGENTS.md:1-58], [CONTRIBUTING.md:1-159]

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/presubmit.yml](.github/workflows/presubmit.yml)
- [.github/workflows/publish-to-mcp-registry-on-tag.yml](.github/workflows/publish-to-mcp-registry-on-tag.yml)
- [.github/workflows/publish-to-npm-on-tag.yml](.github/workflows/publish-to-npm-on-tag.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [.nvmrc](.nvmrc)
- [scripts/eval_scenarios/snapshot_test.ts](scripts/eval_scenarios/snapshot_test.ts)
- [scripts/post-build.ts](scripts/post-build.ts)
- [scripts/tsconfig.json](scripts/tsconfig.json)
- [scripts/verify-server-json-version.ts](scripts/verify-server-json-version.ts)
- [tests/McpResponse.test.js.snapshot](tests/McpResponse.test.js.snapshot)
- [tests/server.ts](tests/server.ts)
- [tests/tools/comments.test.js.snapshot](tests/tools/comments.test.js.snapshot)
- [tests/tools/performance.test.js.snapshot](tests/tools/performance.test.js.snapshot)
- [tests/trace-processing/parse.test.js.snapshot](tests/trace-processing/parse.test.js.snapshot)
- [tsconfig.json](tsconfig.json)

</details>



This page covers the build pipeline, test runner configuration, and CI workflow for the `chrome-devtools-mcp` codebase. It is aimed at contributors who need to compile, run tests, or extend the project locally.

For information about project setup (cloning, TypeScript config, ESLint), see [6.1 Development Setup](). For creating new tools and writing associated tests, see [6.3 Creating New Tools]() and [6.4 Testing Utilities](). For the production bundle and release process, see [7.1 Build and Bundle Pipeline]().

---

## npm Scripts Reference

All developer workflows are exposed as npm scripts in `package.json`.

| Script | Command | Purpose |
|---|---|---|
| `build` | `tsc && node scripts/post-build.ts` | Compile TypeScript + generate mocks. |
| `bundle` | `clean + build + rollup + append-lighthouse-notices` | Full production bundle. |
| `clean` | `rm -rf build/` | Delete all build artifacts. |
| `test` | `build + node scripts/test.mjs` | Full build then run tests. |
| `test:no-build` | `node scripts/test.mjs` | Run tests against existing `build/`. |
| `test:update-snapshots` | `build + test.mjs --test-update-snapshots` | Regenerate snapshot files. |
| `test:only` | `build + test.mjs --test-only` | Run only tests marked with `.only`. |
| `typecheck` | `tsc --noEmit` | Type-check without emitting. |
| `format` | `eslint --fix + prettier --write` | Auto-fix formatting. |
| `check-format` | `eslint + prettier --check` | Verify formatting (CI). |
| `docs` | `build + docs:generate + format` | Regenerate tool documentation. |
| `start` | `build + node build/src/index.js` | Build and run the MCP server. |

Sources: [.github/workflows/run-tests.yml:51](), [scripts/post-build.ts:1-198]()

---

## Build Pipeline

The full build consists of three sequential stages. The `bundle` command ensures a clean environment and collects third-party notices.

### Build Chain Diagram

```mermaid
flowchart TD
  A["npm run clean"] --> B["rm -rf build/"]
  B --> C["npm run build"]
  C --> D["tsc (TypeScript compiler)\noutDir: ./build"]
  D --> E["scripts/post-build.ts\n(generate mocks)"]
  E --> F["rollup -c rollup.config.mjs\n(bundle dependencies)"]
  F --> G["rm -rf build/node_modules"]
  G --> H["scripts/append-lighthouse-notices.ts"]
  H --> I["build/ ready for publishing"]
```

Sources: [.github/workflows/publish-to-npm-on-tag.yml:36](), [.github/workflows/pre-release.yml:48-53](), [tsconfig.json:15]()

---

### Stage 1: TypeScript Compilation (`tsc`)

`tsconfig.json` controls compilation. Key settings:

| Option | Value | Effect |
|---|---|---|
| `target` | `es2023` | Output ES2023 syntax [tsconfig.json:3]() |
| `moduleResolution` | `bundler` | Modern module resolution [tsconfig.json:14]() |
| `outDir` | `./build` | All `.js` files land in `build/` [tsconfig.json:15]() |
| `rootDir` | `.` | Preserves directory structure [tsconfig.json:16]() |
| `incremental` | `true` | Uses `.tsbuildinfo` for faster rebuilds [tsconfig.json:23]() |

The `include` list in `tsconfig.json` explicitly pulls in many `chrome-devtools-frontend` subdirectories, which are compiled alongside the project's own source [tsconfig.json:28-88](). Tests under `tests/**/*.ts` are also included [tsconfig.json:30]().

Sources: [tsconfig.json:1-107]()

---

### Stage 2: Post-Build Mock Generation (`scripts/post-build.ts`)

After `tsc` runs, `scripts/post-build.ts` generates several stub files that replace DevTools internals that are not compatible with a Node.js environment.

### Post-Build Mock Generation Diagram

```mermaid
flowchart LR
  A["scripts/post-build.ts\nmain()"] --> B["write locales.js\n(i18n mock)\nbuild/.../core/i18n/locales.js"]
  A --> C["write codemirror.next.js\nbuild/.../third_party/codemirror.next/"]
  A --> D["write Runtime.js\n(ExperimentName, experiments, hostConfig)\nbuild/.../core/root/Runtime.js"]
  A --> E["copyDevToolsDescriptionFiles()\nbuild/src/third_party/issue-descriptions/"]
```

The mocks are necessary because the imported DevTools code references browser globals (`Runtime`, `ExperimentName`, locale data) that must be stubbed in a Node.js context [scripts/post-build.ts:40-152](). It also copies missing `.mjs` files that `tsc` ignores [scripts/post-build.ts:155-180]().

Sources: [scripts/post-build.ts:1-197]()

---

### Stage 3: Rollup Bundling

Rollup bundles dependencies into self-contained files. This process is used in production to ensure all third-party code is included without requiring `node_modules` at runtime. The bundle process also validates licenses and generates `THIRD_PARTY_NOTICES`.

Sources: [.github/workflows/publish-to-npm-on-tag.yml:36]()

---

## Test Runner (`scripts/test.mjs`)

Tests are run using Node.js's built-in test runner. The script `scripts/test.mjs` wraps the `node --test` command with retry logic and path mapping.

### Test Runner Argument Flow Diagram

```mermaid
flowchart TD
  A["npm run test:no-build"] --> B["node scripts/test.mjs [args]"]
  B --> C{"user args?"}
  C -- "yes" --> D["remap .ts paths\n→ build/*.js"]
  C -- "no" --> E{"--test-only set?"}
  E -- "yes" --> F["glob tests/**/*.test.ts\nfilter by .only("]
  E -- "no" --> G["files = build/tests/**/*.test.js"]
  D --> H["spawn node with --test"]
  F --> H
  G --> H
  H --> I["--import ./build/tests/setup.js\n--test-reporter spec/dot\n--test-force-exit\n--test-timeout=120000"]
  I --> J{"exit code == 0?"}
  J -- "yes" --> K["done"]
  J -- "no (--retry set)" --> L{"attempt <= 3?"}
  L -- "yes" --> H
  L -- "no" --> M["exit 1"]
```

**Key behaviors:**

- **Retry Logic**: The `--retry` flag enables up to 3 total attempts [.github/workflows/run-tests.yml:73-74]().
- **Path Remapping**: `.ts` file arguments are automatically remapped to the corresponding compiled `.js` path under `build/`.

Sources: [.github/workflows/run-tests.yml:73-74]()

---

## Test Setup (`tests/setup.ts`)

`tests/setup.ts` is loaded before any tests via the `--import ./build/tests/setup.js` flag. It configures global test behaviors:

**Snapshot path remapping:**
By default, Node's test runner writes snapshots next to the compiled `.js` files in `build/tests/`. The setup file redirects snapshot paths so they are stored alongside the original TypeScript sources in `tests/`:

```
build/tests/foo.test.js.snapshot → tests/foo.test.ts.snapshot
```

**Snapshot serialization:**
The default serializer is `JSON.stringify`. The setup overrides this with `[String]`, which preserves literal newlines in snapshot files.

**DevTools Globals:**
It overrides DevTools globals like `loadResource` to provide a mock implementation for the test environment.

Sources: [scripts/post-build.ts:1-197]()

---

## Snapshot Testing

Several test files use `t.assert.snapshot()` to compare outputs against stored `.snapshot` files [tests/McpResponse.test.js.snapshot:1-1526](), [tests/trace-processing/parse.test.js.snapshot:1-116](), [tests/tools/performance.test.js.snapshot:1-176](), [tests/tools/comments.test.js.snapshot:1-34]().

| Operation | Command |
|---|---|
| Run tests, compare to existing snapshots | `npm run test:no-build` |
| Regenerate all snapshots | `npm run test:update-snapshots` (maps to `--test-update-snapshots`) |

Sources: [tests/trace-processing/parse.test.js.snapshot:1-116]()

---

## Test Fixtures (`tests/server.ts`)

The `TestServer` class in `tests/server.ts` provides a programmatic HTTP test fixture server used throughout end-to-end and integration tests to serve custom HTML, scripts, and endpoints [tests/server.ts:16-130]().

- **Port Management**: Binds dynamically between `10101` and `20202` to avoid Chromium-restricted ports [tests/server.ts:20-30](), with built-in retry logic for `EADDRINUSE` errors [tests/server.ts:90-116]().
- **Route Handling**: Exposes `addHtmlRoute()` and `addRoute()` to easily mount request handlers per test case [tests/server.ts:51-70]().
- **Server Hooks**: The `serverHooks()` helper function handles automatic server startup and teardown via Node's `before`, `after`, and `afterEach` hooks [tests/server.ts:132-145]().

Sources: [tests/server.ts:1-145]()

---

## GitHub Actions CI

### Test Matrix (`.github/workflows/run-tests.yml`)

The CI test workflow runs across a full OS × Node version matrix [.github/workflows/run-tests.yml:19-27]():

| OS | Node 22 | Node 24 | Node 26 |
|---|---|---|---|
| **ubuntu-latest** | ✓ | ✓ | ✓ |
| **windows-latest** | ✓ | ✓ | ✓ |
| **macos-latest** | ✓ | ✓ | ✓ |

### CI Workflow Steps Diagram

```mermaid
flowchart LR
  A["checkout"] --> B["setup Node 22\n(for build)"]
  B --> C["npm ci\n(skip browser download)"]
  C --> D["npx puppeteer browsers\ninstall chrome"]
  D --> E["npm run bundle"]
  E --> F["setup Node matrix version\n(22, 24, or 26)"]
  F --> G{"ubuntu?"}
  G -- "yes" --> H["disable AppArmor"]
  G -- "no" --> I["npm run test:no-build"]
  H --> I
```

Sources: [.github/workflows/run-tests.yml:1-73]()

---

### Presubmit Checks (`.github/workflows/presubmit.yml`)

Two additional required checks run on every PR:

| Job | Command | What it validates |
|---|---|---|
| `check-format` | `npm run check-format` | ESLint + Prettier formatting [.github/workflows/presubmit.yml:14-36]() |
| `check-docs` | `npm run gen` + `git diff` | Auto-generated docs are up to date [.github/workflows/presubmit.yml:38-70]() |

The docs check fails if `npm run gen` results in any uncommitted changes to the repository [.github/workflows/presubmit.yml:61-69]().

Sources: [.github/workflows/presubmit.yml:1-70]()

---

### Release Verification (`.github/workflows/pre-release.yml` and `publish-to-mcp-registry-on-tag.yml`)

Before and during a release, additional checks verify the integrity of artifacts:
- **`verify-server-json-version`**: Ensures `server.json` matches the project version by downloading the `mcp-publisher` binary and comparing the `$schema` property [.github/workflows/pre-release.yml:54-57]().
- **`verify-npm-package`**: Runs package verification checks to ensure critical files are present in the final tarball [.github/workflows/pre-release.yml:59-62]().
- **`mcp-publisher`**: Downloads the latest publisher binary, verifies its integrity using Cosign, and then publishes the server to the MCP registry [.github/workflows/publish-to-mcp-registry-on-tag.yml:47-91]().

Sources: [.github/workflows/pre-release.yml:48-62](), [.github/workflows/publish-to-mcp-registry-on-tag.yml:47-91]()

---

# Page: Creating New Tools

# Creating New Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/generate-cli.ts](scripts/generate-cli.ts)
- [scripts/generate-docs.ts](scripts/generate-docs.ts)
- [scripts/update_metrics.ts](scripts/update_metrics.ts)
- [src/McpContext.ts](src/McpContext.ts)
- [src/McpResponse.ts](src/McpResponse.ts)
- [src/tools/ToolDefinition.ts](src/tools/ToolDefinition.ts)
- [src/tools/tools.ts](src/tools/tools.ts)
- [tests/McpServer.test.ts](tests/McpServer.test.ts)
- [tests/index.test.ts](tests/index.test.ts)

</details>



This document provides a step-by-step technical guide on how to create, register, test, and document new tools for the `chrome-devtools-mcp` server. It covers the declarative tool definition system (`defineTool` and `definePageTool`), Zod schema validation, category annotations, handler execution logic utilizing `Context` and `Response`, registration in `src/tools/tools.ts` [src/tools/tools.ts:32-63](), and the automated regeneration scripts (`scripts/generate-docs.ts` [scripts/generate-docs.ts:21-25](), `scripts/generate-cli.ts` [scripts/generate-cli.ts:21-24](), and `scripts/update_metrics.ts` [scripts/update_metrics.ts:31-33]()).

Sources: [src/tools/tools.ts:32-63](), [scripts/generate-docs.ts:21-25](), [scripts/generate-cli.ts:21-24](), [scripts/update_metrics.ts:31-33]()

## Tool Definition System

The `chrome-devtools-mcp` codebase uses a declarative framework for defining capabilities exposed to AI agents. Tools are instantiated using either `defineTool` or `definePageTool` factory functions, which enforce TypeScript typings and runtime Zod validation [src/tools/ToolDefinition.ts:79-114]().

### Choosing Between `defineTool` and `definePageTool`

| Factory | Handler Parameters | Execution Scope & Target Resolution |
|---|---|---|
| `defineTool` | `(request, response, context)` | Operates globally across the browser session (e.g., `new_page`, `list_pages`) [src/tools/tools.ts:43]() |
| `definePageTool` | `(request & {page: ContextPage}, response, context)` | Automatically resolves a specific page via `pageId` or the active page selection [src/tools/ToolDefinition.ts:246-281]() |

`definePageTool` sets `pageScoped: true` internally and ensures that `request.page` is populated with a `ContextPage` instance before the tool handler runs [src/tools/ToolDefinition.ts:246-281](). Both factories support a factory function pattern (`(args?: ParsedArguments) => ToolDefinition`), allowing tool schemas or descriptions to adapt dynamically based on CLI flags like `--slim` or category toggles [src/tools/ToolDefinition.ts:218-244]().

```mermaid
graph TD
    A["defineTool(definition)"|"(args) => ToolDefinition"] --> B["ToolDefinition"]
    C["definePageTool(definition)"|"(args) => DefinedPageTool"] --> D["DefinedPageTool (pageScoped: true)"]
    B --> E["createTools(args: ParsedArguments)"|"src/tools/tools.ts:32"]
    D --> E
    E --> |"typeof tool === 'function'"| F["tool(args)"]
    E --> |"else"| G["tool as-is"]
    F --> H["Registered Tool Array"|"src/tools/tools.ts:55"]
    G --> H
```
**Diagram: "Tool Resolution Flow in createTools"**

Sources: [src/tools/ToolDefinition.ts:218-292](), [src/tools/tools.ts:32-63]()

### Tool Annotations and Categories

Every tool must declare metadata under `annotations`, including its `ToolCategory` [src/tools/ToolDefinition.ts:84-97](), `readOnlyHint` status [src/tools/ToolDefinition.ts:90](), and optional runtime conditions [src/tools/ToolDefinition.ts:96]():

```mermaid
graph LR
    ToolDef["ToolDefinition"] --> Annotations["annotations"]
    Annotations --> Cat["category: ToolCategory\n(INPUT, NAVIGATION, PERFORMANCE,\nNETWORK, EMULATION, MEMORY)"]
    Annotations --> ReadOnly["readOnlyHint: boolean\n(true = read-only operation)"]
    Annotations --> Cond["conditions?: Array<keyof ParsedArguments>\n(e.g., ['slim', 'memoryDebugging'])"]
```
**Diagram: "Tool Annotation Structure"**

Sources: [src/tools/ToolDefinition.ts:79-103](), [src/tools/categories.ts:7-25]()

---

## Schema Definition with Zod

Tool inputs are validated at runtime using [Zod](https://zod.dev/) schemas defined in the `schema` property [src/tools/ToolDefinition.ts:98](). 

### Schema Best Practices
* Use descriptive `.describe('...')` modifiers on every field so the AI agent understands parameter expectations.
* Reuse shared building blocks like `pageIdSchema` and `timeoutSchema` from `src/tools/ToolDefinition.ts` [src/tools/ToolDefinition.ts:297-312]().
* Avoid complex nested `.object()` payloads or `.nullable()` types; prefer flat strings or records to optimize token efficiency for LLMs.

Sources: [src/tools/ToolDefinition.ts:98](), [src/tools/ToolDefinition.ts:297-312]()

---

## Handler Implementation with Context and Response

The `handler` function contains the asynchronous execution logic for the tool [src/tools/ToolDefinition.ts:109-114](). It interacts with the live browser via the `Context` interface [src/tools/ToolDefinition.ts:214-255]() and populates outputs using the `Response` interface [src/tools/ToolDefinition.ts:160-212]().

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "McpServer"
    participant Handler as "Tool Handler (src/tools/*.ts)"
    participant Page as "ContextPage (McpPage)"
    participant Context as "McpContext"
    participant Response as "McpResponse"

    Client->>Server: "callTool(name, args)"
    Server->>Handler: "handler(request, response, context)"
    Note over Handler: "Access request.params & request.page"
    Handler->>Page: "request.page.pptrPage.goto(...)"
    Handler->>Context: "context.saveTemporaryFile(...)"
    Handler->>Response: "response.appendResponseLine(...)"
    Handler-->>Server: "Resolves void"
    Server-->>Client: "CallToolResult (Text/Images)"
```
**Diagram: "Tool Handler Execution Architecture"**

Sources: [src/tools/ToolDefinition.ts:109-114](), [src/McpContext.ts:88](), [src/McpResponse.ts:88]()

---

## Step-by-Step Tool Creation Workflow

To implement and integrate a new tool:

1. **Create or select a module**: Choose an appropriate category file under `src/tools/` (e.g., `src/tools/input.ts`, `src/tools/pages.ts`) or create a new domain file [src/tools/tools.ts:11-30]().
2. **Define the tool definition**:
   ```typescript
   export const myNewTool = definePageTool({
     name: 'my_new_tool',
     description: 'Performs a custom action on the active page.',
     annotations: {
       category: ToolCategory.INPUT,
       readOnlyHint: false,
     },
     schema: {
       selector: zod.string().describe('CSS selector to target'),
     },
     async handler(request, response, context) {
       const element = await request.page.pptrPage.$(request.params.selector);
       if (!element) {
         throw new Error(`Element not found: ${request.params.selector}`);
       }
       response.appendResponseLine(`Successfully targeted element.`);
     },
   });
   ```
3. **Register the tool**: Ensure the module is imported and spread into `rawTools` inside `src/tools/tools.ts` [src/tools/tools.ts:11-53]().
4. **Regenerate documentation, CLI mappings, and metrics**:
   Run the following repository build and code-gen scripts to automatically update downstream reference files:
   * **Documentation (`tool-reference.md`)**: Executes `scripts/generate-docs.ts` via `npm run gen` [scripts/generate-docs.ts:26-27]()
   * **CLI Command Definitions (`src/config/cli-options.ts`)**: Executes `scripts/generate-cli.ts` via `npm run cli:generate` [scripts/generate-cli.ts:21-24]()
   * **Telemetry Metrics (`tool_call_metrics.json`)**: Executes `scripts/update_metrics.ts` via `npm run metrics:update` [scripts/update_metrics.ts:32]()

```mermaid
graph TD
    Code["New Tool Added in src/tools/*.ts"] --> Register["Registered in src/tools/tools.ts"]
    Register --> GenDocs["npm run gen -> scripts/generate-docs.ts"]
    Register --> GenCLI["npm run cli:generate -> scripts/generate-cli.ts"]
    Register --> UpdateMetrics["npm run metrics:update -> scripts/update_metrics.ts"]
    GenDocs --> OutDocs["docs/tool-reference.md"]
    GenCLI --> OutCLI["src/config/cli-options.ts"]
    UpdateMetrics --> OutMetrics["src/telemetry/tool_call_metrics.json"]
```
**Diagram: "Regeneration Script Pipeline for New Tools"**

Sources: [src/tools/tools.ts:32-63](), [scripts/generate-docs.ts:26-27](), [scripts/generate-cli.ts:21-24](), [scripts/update_metrics.ts:31-33]()

---

## Testing Tools

Tools are validated via integration and unit tests using `withMcpContext` or `withClient` utilities [tests/index.test.ts:27-48]().

```typescript
it('executes custom tool successfully', async () => {
  await withMcpContext(async (response, context) => {
    await myNewTool.handler(
      {
        params: { selector: 'body' },
        page: context.getPageById(1),
      },
      response,
      context,
    );
    const {content} = await response.handle(context);
    assert.match(getTextContent(content[0]), /Successfully targeted element/);
  });
});
```

Sources: [tests/index.test.ts:27-48](), [tests/McpServer.test.ts:26-45]()

Sources:
- [src/tools/ToolDefinition.ts:79-114]()
- [src/tools/tools.ts:32-63]()
- [scripts/generate-docs.ts:21-27]()
- [scripts/generate-cli.ts:21-24]()
- [scripts/update_metrics.ts:31-33]()
- [tests/index.test.ts:27-48]()

---

# Page: Testing Utilities and Mocks

# Testing Utilities and Mocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formatters/CssFormatter.ts](src/formatters/CssFormatter.ts)
- [src/third_party/index.ts](src/third_party/index.ts)
- [tests/McpContext.test.ts](tests/McpContext.test.ts)
- [tests/McpResponse.test.ts](tests/McpResponse.test.ts)
- [tests/e2e/chrome-devtools-disclaimers.test.ts](tests/e2e/chrome-devtools-disclaimers.test.ts)
- [tests/e2e/chrome-devtools-status.test.ts](tests/e2e/chrome-devtools-status.test.ts)
- [tests/formatters/CssFormatter.test.js.snapshot](tests/formatters/CssFormatter.test.js.snapshot)
- [tests/formatters/CssFormatter.test.ts](tests/formatters/CssFormatter.test.ts)
- [tests/mocks.ts](tests/mocks.ts)
- [tests/tools/console.test.js.snapshot](tests/tools/console.test.js.snapshot)
- [tests/tools/console.test.ts](tests/tools/console.test.ts)
- [tests/utils.ts](tests/utils.ts)

</details>



This page documents the helper functions, sinon stub factories, and testing conventions available in `tests/utils.ts` and `tests/mocks.ts` for writing unit, integration, and end-to-end (e2e) tests in the `chrome-devtools-mcp` codebase. It covers browser lifecycle management, MCP context setup, CLI execution helpers, mock object generation, and snapshot stabilization.

For information about the overall test runner configuration and npm scripts, see [6.2. Building and Testing](). For a guide on writing new tools and their tests end-to-end, see [6.3. Creating New Tools]().

---

## Overview

All test utilities and helper functions are centralized in [tests/utils.ts:1-532](), while mock object factories are defined in [tests/mocks.ts:1-1204](). These modules support several distinct testing tiers:

| Tier / Category | Primary Entities | Key Functions / Files |
|---|---|---|
| **Lifecycle & Execution** | Real browser integration, MCP context wiring, CLI command proxying | `withBrowser`, `withMcpContext`, `runCli` [tests/utils.ts:78-222]() |
| **Sinon Mock Factories** | Isolated Puppeteer, DevTools, and internal state mocks | `createMockPuppeteerBrowser`, `createMockPuppeteerPage`, `createMockCSSMatchedStyles` [tests/mocks.ts:138-171]() |
| **Snapshot Stabilization** | Normalization of dynamic outputs for stable assertions | `stabilizeResponseOutput`, `stabilizeStructuredContent` [tests/utils.ts:243-297]() |
| **Fixtures & E2E** | Filesystem temp directories, test servers, CLI daemon integration | `createTempDir`, `assertDaemonIsRunning`, extension fixtures [tests/utils.ts:1-532]() |

Sources: [tests/utils.ts:78-222](), [tests/mocks.ts:1-1204]()

---

## Browser and Context Lifecycle

Integration tests requiring a live browser or a fully wired `McpContext` utilize two primary helper functions exported from [tests/utils.ts]().

### `withBrowser`

The `withBrowser` helper launches a real Puppeteer browser instance (or reuses a cached instance matching the specified `LaunchOptions`), opens a fresh page, closes any extraneous pages, and passes both the `Browser` and `Page` instances to the test callback [tests/utils.ts:78-164]().

Key implementation details:
- Browsers are cached in a module-level `Map` keyed by serialized launch options to accelerate test suites [tests/utils.ts:75-110]().
- Configures default viewport, pipe transport, and DevTools handling [tests/utils.ts:91-103]().
- Includes robust retry logic (up to 3 attempts) for transient failures, timeouts, or browser crashes [tests/utils.ts:89-162]().

**Diagram: withBrowser execution flow bridging code entities**

```mermaid
flowchart TD
  A["Start Test Callback"] --> B["withBrowser(cb, options) [tests/utils.ts:78-87]()"]
  B --> C["Generate LaunchOptions [tests/utils.ts:91-103]()"]
  C --> D{"Browser in browsers Map? [tests/utils.ts:106]()"}
  D -- "No" --> E["puppeteer.launch(launchOptions) [tests/utils.ts:108]()"]
  E --> F["browsers.set(key, browser) [tests/utils.ts:109]()"]
  D -- "Yes" --> G["Retrieve cached Browser [tests/utils.ts:106]()"]
  F --> H["browser.newPage() [tests/utils.ts:115]()"]
  G --> H
  H --> I["Close other pages [tests/utils.ts:117-123]()"]
  I --> J["cb(browser, newPage) [tests/utils.ts:125]()"]
  J --> K{"Error thrown? [tests/utils.ts:135]()"}
  K -- "Yes, retryable" --> L["browser.close() or SIGKILL [tests/utils.ts:136-146]()"]
  L --> M["Retry attempt++ (max 3) [tests/utils.ts:157-160]()"]
  K -- "No" --> N["Successful Completion [tests/utils.ts:134]()"]
```

Sources: [tests/utils.ts:78-164]()

### `withMcpContext`

The `withMcpContext` helper wraps `withBrowser` and additionally constructs the full `McpContext` and `McpResponse` stack [tests/utils.ts:166-222](). This provides tests with a fully initialized context environment mirroring production tool execution.

- Resets internal counters via `TextSnapshot.resetCounter()`, `McpContext.resetPageIdsForTesting()`, and `McpContext.resetWorkerIdsForTesting()` [tests/utils.ts:187-189]().
- Instantiates a `ParsedArguments` object using `createMockParsedArguments(args)` [tests/utils.ts:190]().
- Assembles `McpContext` via `McpContext.from()` with configured timeouts, network rules, and workspace root permissions [tests/utils.ts:195-211]().

Sources: [tests/utils.ts:166-222]()

---

## CLI Testing and `runCli`

For end-to-end testing of the `chrome-devtools` command-line interface and background daemon behavior (e.g., [tests/e2e/chrome-devtools-status.test.ts:1-43]()), `runCli` executes CLI commands in a subprocess or test wrapper.

- Manages session isolation via unique session IDs and temporary daemon sockets [tests/e2e/chrome-devtools-status.test.ts:21-22]().
- Captures `stdout`, `stderr`, and exit status codes to assert correct CLI output and disclaimer forwarding [tests/e2e/chrome-devtools-disclaimers.test.ts:27-38]().

Sources: [tests/utils.ts:1-532](), [tests/e2e/chrome-devtools-status.test.ts:1-43]()

---

## Sinon Stub Factories (`tests/mocks.ts`)

To support unit tests of formatters, collectors, and isolated tool handlers without spawning a real browser instance, `tests/mocks.ts` provides sinon-based mock factories [tests/mocks.ts:7-23](). 

Rather than hand-rolling interface stubs, these factories use `sinon.createStubInstance()` against concrete implementation classes from Puppeteer (`CdpBrowser`, `CdpPage`, `CdpFrame`) and the DevTools frontend namespace [tests/mocks.ts:12-14]().

### Key Mock Factories

- `mockListener()`: Implements an in-memory event emitter backing `on`, `off`, `once`, and `emit` on mock Puppeteer objects so tests can trigger events synchronously [tests/mocks.ts:102-136]().
- `createMockPuppeteerBrowser()`: Returns a stubbed `Browser` instance with active connections, page lists, and event routing [tests/mocks.ts:138-170]().
- `createMockPuppeteerPage()`: Returns a stubbed `Page` instance with a stable `mainFrame()` and `webmcp` attachment [tests/mocks.ts:173-208]().
- DevTools Model Mocks: Functions such as `createMockCSSMatchedStyles`, `createMockCSSProperty`, and `createMockCSSStyleRule` instantiate stubbed DevTools frontend objects for testing complex layout and style formatters [tests/mocks.ts:71-96]().

**Diagram: Sinon Mock Architecture linking Natural Language Space to Code Entity Space**

```mermaid
classDiagram
  class MockFactories ["tests/mocks.ts Factory Layer"] {
    +createMockPuppeteerBrowser() CdpBrowser
    +createMockPuppeteerPage() CdpPage
    +createMockCSSMatchedStyles() CSSMatchedStyles
    +createMockCSSProperty() CSSProperty
  }
  class PuppeteerInternal ["Puppeteer Core Classes"] {
    class CdpBrowser
    class CdpPage
    class CdpFrame
  }
  class DevToolsModels ["DevTools Frontend Namespace"] {
    class CSSMatchedStyles
    class CSSProperty
    class DOMNode
  }
  MockFactories --> PuppeteerInternal : "sinon.createStubInstance()"
  MockFactories --> DevToolsModels : "stubs prototype methods"
```

Sources: [tests/mocks.ts:1-1204]()

---

## Snapshot Stabilization and Conventions

Test assertions frequently rely on snapshots (e.g., `t.assert.snapshot()`). Because outputs contain dynamic execution data (such as timestamps, ephemeral port numbers, or OS-specific paths), snapshot test helpers normalize these values.

### Stabilization Utilities

- `stabilizeResponseOutput(text)`: Applies regular expressions to replace dynamic strings (like HTTP dates, `localhost:<port>`, user-agent strings, and temporary file paths) with deterministic placeholders [tests/utils.ts:263-297]().
- `stabilizeStructuredContent(content)`: Recursively traverses structured JSON responses and sanitizes file paths and volatile identifiers [tests/utils.ts:243-261]().

### Snapshot Test Setup

Node.js built-in test runner snapshots are configured globally to map build-output snapshot references back into the source `tests/` tree, ensuring snapshot files are committed alongside test files [tests/utils.ts:1-532]().

Sources: [tests/utils.ts:243-297]()

---

# Page: AI Model Evaluation and Profiling

# AI Model Evaluation and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.js](eslint.config.js)
- [scripts/count_tokens.ts](scripts/count_tokens.ts)
- [scripts/eslint_rules/check-license-rule.js](scripts/eslint_rules/check-license-rule.js)
- [scripts/eslint_rules/enforce-using-rule.js](scripts/eslint_rules/enforce-using-rule.js)
- [scripts/eslint_rules/local-plugin.js](scripts/eslint_rules/local-plugin.js)
- [scripts/eval_gemini.ts](scripts/eval_gemini.ts)
- [scripts/eval_result.ts](scripts/eval_result.ts)
- [scripts/eval_scenarios/console_test.ts](scripts/eval_scenarios/console_test.ts)
- [scripts/eval_scenarios/css_cascade_layer_override_test.ts](scripts/eval_scenarios/css_cascade_layer_override_test.ts)
- [scripts/eval_scenarios/css_custom_property_resolution_test.ts](scripts/eval_scenarios/css_custom_property_resolution_test.ts)
- [scripts/eval_scenarios/css_descendant_specificity_test.ts](scripts/eval_scenarios/css_descendant_specificity_test.ts)
- [scripts/eval_scenarios/css_important_vs_specificity_test.ts](scripts/eval_scenarios/css_important_vs_specificity_test.ts)
- [scripts/eval_scenarios/css_inline_style_override_test.ts](scripts/eval_scenarios/css_inline_style_override_test.ts)
- [scripts/eval_scenarios/emulation_test.ts](scripts/eval_scenarios/emulation_test.ts)
- [scripts/eval_scenarios/input_test.ts](scripts/eval_scenarios/input_test.ts)
- [scripts/eval_scenarios/navigation_test.ts](scripts/eval_scenarios/navigation_test.ts)
- [scripts/eval_scenarios/network_test.ts](scripts/eval_scenarios/network_test.ts)
- [scripts/eval_scenarios/performance_test.ts](scripts/eval_scenarios/performance_test.ts)
- [scripts/profile/inspector.ts](scripts/profile/inspector.ts)
- [scripts/profile/profile_mcp.ts](scripts/profile/profile_mcp.ts)
- [scripts/profile/scenarios/get_css_styles.ts](scripts/profile/scenarios/get_css_styles.ts)
- [scripts/profile/scenarios/navigation.ts](scripts/profile/scenarios/navigation.ts)
- [scripts/profile/scenarios/page_churn.ts](scripts/profile/scenarios/page_churn.ts)
- [scripts/profile/source_map_server.ts](scripts/profile/source_map_server.ts)
- [scripts/profile/types.ts](scripts/profile/types.ts)
- [scripts/profile/utils.ts](scripts/profile/utils.ts)

</details>



This leaf page details the AI model evaluation framework (`scripts/eval_gemini.ts`), the evaluation scenario suite (`scripts/eval_scenarios/`), performance and heap profiling tooling (`scripts/profile/`), and token counting utilities (`scripts/count_tokens.ts`).

---

## 1. AI Model Evaluation Framework

The evaluation framework in `scripts/eval_gemini.ts` drives a real Google Gemini model against a live MCP server instance and verifies that the model issued the correct sequence of tool calls. This is a behavioral and end-to-end test that validates AI model reasoning, navigation, and tool selection.

The framework performs the following steps:
- Spawns the compiled MCP server as a child process via `StdioClientTransport` [scripts/eval_gemini.ts:121-126]().
- Connects a Gemini model to it using `mcpToTool` [scripts/eval_gemini.ts:160]().
- Intercepts every `client.callTool` invocation via a wrapper to record tool usage in a `CapturedFunctionCall` array [scripts/eval_gemini.ts:137-150]().
- Passes the full call log and server arguments to a user-supplied `expectations` function via the `Result` helper class for assertions [scripts/eval_gemini.ts:170]().

Sources: [scripts/eval_gemini.ts:37-178]()

### Core Data Types

#### `CapturedFunctionCall`
Recorded for every tool call the AI model makes during a scenario run [scripts/eval_gemini.ts:143-146]().
- Defined with `name` (`string`) and `args` (`Record<string, unknown>`).

#### `TestScenario`
Defines an evaluation test case.
- `prompt` (`string`): The natural-language instruction sent to the model.
- `maxTurns` (`number`): Maximum number of MCP tool calls (`maximumRemoteCalls`) [scripts/eval_gemini.ts:161-164]().
- `expectations` (`(result: Result) => void`): Assertion function using the `Result` helper.
- `htmlRoute` (`{ path: string; htmlContent: string }`): Registers a route on the `TestServer` [scripts/eval_gemini.ts:80-83]().
- `serverArgs` (`string[]`): Extra CLI flags forwarded to the MCP server process [scripts/eval_gemini.ts:114-116]().

#### `Result` Helper
The `Result` class provides convenience methods for assertions:
- `consumePageNavigation()`: Verifies and removes initial navigation calls.
- `assertNextCall(name, expectedArgs)`: Asserts the next call matches expected names and arguments.
- `hasPageIdRouting`: Boolean indicating page-id routing state.

Sources: [scripts/eval_gemini.ts:22-25](), [scripts/eval_gemini.ts:135-171]()

### Execution Architecture

Title: "Scenario Execution Flow"
```mermaid
sequenceDiagram
    participant "main()" as main
    participant "TestServer" as ts
    participant "runSingleScenario()" as rss
    participant "StdioClientTransport" as transport
    participant "MCP Server (chrome-devtools-mcp.js)" as mcp
    participant "GoogleGenAI" as gemini

    main->>ts: "start() on random port"
    loop "each scenario file"
        main->>rss: "scenarioPath, apiKey, server, modelId"
        rss->>ts: "addHtmlRoute() if htmlRoute present"
        rss->>transport: "new StdioClientTransport({ command: 'node', args: [serverPath, ...serverArgs] })"
        transport->>mcp: "spawn child process"
        rss->>mcp: "client.connect(transport)"
        rss->>rss: "wrap client.callTool to push to allCalls[]"
        rss->>gemini: "generateContent({ tools: [mcpToTool(client)], automaticFunctionCalling })"
        gemini-->>mcp: "tool calls (forwarded by mcpToTool)"
        mcp-->>gemini: "tool responses"
        gemini-->>rss: "final result"
        rss->>rss: "scenario.expectations(new Result(allCalls, args))"
        rss->>mcp: "client.close()"
    end
    main->>ts: "stop()"
```

Sources: [scripts/eval_gemini.ts:37-177]()

Title: "Natural Language to Code Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Prompt["NaturalLanguagePrompt\n(scenario.prompt)"]
    end

    subgraph "EvalRuntimeSpace"
        evalMain["runSingleScenario()\n(scripts/eval_gemini.ts)"]
        genAiModel["GoogleGenAI\n(@google/genai)"]
        mcpBridge["mcpToTool()\n(@google/genai)"]
    end

    subgraph "CodeEntitySpace"
        clientTransport["StdioClientTransport\n(@modelcontextprotocol/client)"]
        mcpClient["Client\n(@modelcontextprotocol/client)"]
        serverBin["chrome-devtools-mcp.js\n(build/src/bin)"]
    end

    Prompt -->|"passed to"| evalMain
    evalMain -->|"creates"| clientTransport
    clientTransport -->|"spawns"| serverBin
    evalMain -->|"connects"| mcpClient
    mcpClient -->|"wrapped by"| mcpBridge
    mcpBridge -->|"invoked by"| genAiModel
```

Sources: [scripts/eval_gemini.ts:37-165]()

---

## 2. Evaluation Scenarios Suite

Scenarios reside in `scripts/eval_scenarios/` and validate specific capabilities against live interactions.

### Bundled Scenarios Reference

| Scenario File | Primary Purpose | Key Tools Checked |
|---|---|---|
| `console_test.ts` | Verify console message retrieval | `list_console_messages` [scripts/eval_scenarios/console_test.ts:27]() |
| `emulation_test.ts` | Verify network emulation | `emulate` [scripts/eval_scenarios/emulation_test.ts:17]() |
| `input_test.ts` | Verify basic input sequence | `take_snapshot`, `fill`, `click` [scripts/eval_scenarios/input_test.ts:25-36]() |
| `network_test.ts` | Verify network request listing | `list_network_requests` [scripts/eval_scenarios/network_test.ts:27]() |
| `css_custom_property_resolution_test.ts` | Verify CSS custom property cascade | `get_css_styles`, `take_snapshot` |
| `css_descendant_specificity_test.ts` | Verify CSS specificity rules | `get_css_styles` |

Sources: [scripts/eval_scenarios/console_test.ts:1-31](), [scripts/eval_scenarios/emulation_test.ts:1-22](), [scripts/eval_scenarios/input_test.ts:1-38](), [scripts/eval_scenarios/network_test.ts:1-31]()

---

## 3. Performance and Heap Profiling Tooling

Located in `scripts/profile/`, the profiling suite measures memory consumption, heap growth, and response time metrics across tool iterations.

### Key Components

- **`scripts/profile/profile_mcp.ts`**: Orchestrates scenario iterations, warmup phases, heap snapshots, and threshold validations [scripts/profile/profile_mcp.ts:28-217]().
- **`scripts/profile/inspector.ts`**: Implements `InspectorClient`, connecting to Node's inspector protocol via WebSocket to query heap usage (`Runtime.getHeapUsage`), trigger garbage collection (`HeapProfiler.collectGarbage`), and capture heap snapshots (`HeapProfiler.takeHeapSnapshot`) [scripts/profile/inspector.ts:28-131]().
- **`scripts/profile/source_map_server.ts`**: Provides a test HTTP server generating heavy source map payloads and script fixtures to stress-test debugging and sourcemap resolution paths [scripts/profile/source_map_server.ts:14-178]().

### Heap Inspector Client Data Flow

Title: "Inspector Client Heap Collection Flow"
```mermaid
sequenceDiagram
    participant "profileScenario()" as profile
    participant "InspectorClient" as inspector
    participant "NodeInspectorWebSocket" as ws
    participant "MCP Server Process" as server

    profile->>inspector: "InspectorClient.connect(url)"
    inspector->>ws: "WebSocket(url)"
    ws-->>inspector: "open"
    profile->>inspector: "getHeapUsage()"
    inspector->>ws: "HeapProfiler.collectGarbage"
    ws->>server: "CDP Garbage Collection"
    inspector->>ws: "Runtime.getHeapUsage"
    ws->>server: "Fetch Heap Metrics"
    server-->>ws: "usedSize, totalSize"
    ws-->>inspector: "result payload"
    inspector-->>profile: "HeapUsage { usedSize, totalSize }"
    profile->>inspector: "takeHeapSnapshot(filePath)"
    inspector->>ws: "HeapProfiler.takeHeapSnapshot"
    ws-->>inspector: "HeapProfiler.addHeapSnapshotChunk (streaming)"
    inspector->>inspector: "WriteStream.write(chunk)"
```

Sources: [scripts/profile/inspector.ts:28-126](), [scripts/profile/profile_mcp.ts:154-177]()

---

## 4. Token Counting Utilities

`scripts/count_tokens.ts` uses the `@google/genai` SDK to evaluate prompt lengths against token limits [scripts/count_tokens.ts:10-44]().

- Supports reading text directly from command-line arguments or files via `-f` [scripts/count_tokens.ts:28-32]().
- Invokes `ai.models.countTokens` with the selected model ID and returns `response.totalTokens` [scripts/count_tokens.ts:39-44]().

Sources: [scripts/count_tokens.ts:10-44]()

---

# Page: Release and Deployment

# Release and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/presubmit.yml](.github/workflows/presubmit.yml)
- [.github/workflows/publish-to-mcp-registry-on-tag.yml](.github/workflows/publish-to-mcp-registry-on-tag.yml)
- [.github/workflows/publish-to-npm-on-tag.yml](.github/workflows/publish-to-npm-on-tag.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [.nvmrc](.nvmrc)
- [scripts/verify-server-json-version.ts](scripts/verify-server-json-version.ts)

</details>



This parent section covers the end-to-end release and deployment lifecycle for `chrome-devtools-mcp`, including the compilation and bundling pipeline, continuous integration workflows, publishing to npm and the MCP registry, version management, and changelog maintenance. 

As a parent page, this document provides a high-level overview. For deep technical details, see the child pages:
- [Build and Bundle Pipeline](#7.1)
- [CI Workflows and Publishing](#7.2)
- [Version Management and Changelog](#7.3)

---

## Overview

The release and deployment subsystem ensures that source changes are validated, bundled, versioned, and published reliably across target distribution channels. The pipeline relies on automated GitHub Actions workflows, pre-release verification scripts, and release-please automation.

Title: Release and Verification Workflow Mapping
```mermaid
flowchart TD
    CodeMerge["CodeMerge[\"MainBranchPush\"]"] --> ReleasePleaseBot["ReleasePleaseBot[\"release-please\"]"]
    ReleasePleaseBot --> PreReleaseWorkflow["PreReleaseWorkflow[\".github/workflows/pre-release.yml\"]"]
    PreReleaseWorkflow --> VerifyScript["VerifyScript[\"scripts/verify-server-json-version.ts\"]"]
    VerifyScript --> TagPush["TagPush[\"chrome-devtools-mcp-v*\"]"]
    TagPush --> PublishWorkflow["PublishWorkflow[\".github/workflows/publish-to-npm-on-tag.yml\"]"]
```
Sources: [.github/workflows/publish-to-npm-on-tag.yml:1-7](), [.github/workflows/pre-release.yml:1-11](), [scripts/verify-server-json-version.ts:1-14]()

---

## Build and Bundle Pipeline

Before distribution, TypeScript code must be compiled, DevTools mocks must be generated for Node.js compatibility, third-party licenses collected, and all assets bundled via Rollup. 

For full details on how `npm run bundle` compiles sources, handles post-build mocks, and bundles dependencies, see [Build and Bundle Pipeline](#7.1).

Sources: [.github/workflows/run-tests.yml:52-56]()

---

## CI Workflows and Publishing

Continuous integration workflows validate correctness across multiple operating systems and Node.js versions (`run-tests.yml`, `presubmit.yml`), while pre-release verifications ensure artifact integrity (`pre-release.yml`). Upon tagging, workflows publish the package to npm with provenance attestation and to the Model Context Protocol registry.

Title: Publishing and Registry Integration Mapping
```mermaid
flowchart LR
    TagEvent["TagTrigger[\".github/workflows/publish-to-npm-on-tag.yml\"]"] --> BundleStep["NpmBundle[\"npm run bundle\"]"]
    BundleStep --> NpmPublish["NpmPublishStep[\"npm publish --provenance\"]"]
    NpmPublish --> McpPublish["McpPublisherJob[\".github/workflows/publish-to-mcp-registry-on-tag.yml\"]"]
    McpPublish --> ServerJsonVerify["ServerJsonValidation[\"scripts/verify-server-json-version.ts\"]"]
```
Sources: [.github/workflows/publish-to-npm-on-tag.yml:40-42](), [.github/workflows/publish-to-mcp-registry-on-tag.yml:1-91](), [scripts/verify-server-json-version.ts:12-14]()

For complete documentation on GitHub Actions workflows, OIDC authentication, npm provenance, and registry publishing, see [CI Workflows and Publishing](#7.2).

---

## Version Management and Changelog

Version synchronization across configuration manifests, package files, and runtime constants is managed automatically via `release-please`. Additionally, `server.json` schema validation is enforced programmatically to guarantee registry compliance.

For detailed information on `src/version.ts`, `server.json` schema validation rules, manifest versions, and changelog milestone conventions, see [Version Management and Changelog](#7.3).

Sources: [.release-please-manifest.json:1-3](), [scripts/verify-server-json-version.ts:58-74]()

---

# Page: Build and Bundle Pipeline

# Build and Bundle Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rollup.config.js](rollup.config.js)
- [scripts/post-build.ts](scripts/post-build.ts)
- [src/third_party/LIGHTHOUSE_MCP_BUNDLE_THIRD_PARTY_NOTICES](src/third_party/LIGHTHOUSE_MCP_BUNDLE_THIRD_PARTY_NOTICES)
- [src/third_party/lighthouse-devtools-mcp-bundle.js](src/third_party/lighthouse-devtools-mcp-bundle.js)
- [tests/McpResponse.test.js.snapshot](tests/McpResponse.test.js.snapshot)
- [tests/third_party_notices.test.js.snapshot](tests/third_party_notices.test.js.snapshot)
- [tests/third_party_notices.test.ts](tests/third_party_notices.test.ts)
- [tests/tools/comments.test.js.snapshot](tests/tools/comments.test.js.snapshot)
- [tests/tools/performance.test.js.snapshot](tests/tools/performance.test.js.snapshot)
- [tests/trace-processing/parse.test.js.snapshot](tests/trace-processing/parse.test.js.snapshot)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document details the multi-stage build process that transforms TypeScript source code into distributable artifacts. The pipeline consists of four primary stages: TypeScript compilation via `tsc`, post-build processing scripts for DevTools mocks, Rollup bundling with comprehensive license collection, and final legal notice aggregation. This process ensures that the MCP server and its complex dependencies (including `chrome-devtools-frontend` and `lighthouse`) are correctly packaged for distribution via npm.

## Build Scripts Overview

The build system is defined in the project's configuration files. The following table summarizes the available build-related scripts:

| Script | Purpose |
|--------|---------|
| `clean` | Removes the entire `build/` directory. |
| `build` | Compiles TypeScript (`tsc`) then runs `scripts/post-build.ts`. |
| `bundle` | Full production build: clean → build → rollup → cleanup → lighthouse notices. |
| `typecheck` | Type-checks without emitting files. |
| `prepare` | Runs `scripts/prepare.ts` to clean up `node_modules` conflicts. |

The `bundle` script chains sequential steps to ensure a clean, reproducible production environment.

Sources: [AGENTS.md:6-7]()

## Build Pipeline Architecture

**Complete build pipeline from source to distributable artifacts:**

```mermaid
graph TB
    subgraph "SourceSpace[Source Files]"
        TS["src/**/*.ts"]
        TSConfig["tsconfig.json"]
        PostBuildScript["scripts/post-build.ts"]
        RollupConfig["rollup.config.js"]
    end

    subgraph "Stage1[Stage 1: tsc]"
        TSC["tsc"]
        CompOut["build/src/**/*.js\nbuild/node_modules/chrome-devtools-frontend/**/*.js"]
    end

    subgraph "Stage2[Stage 2: scripts/post-build.ts]"
        Mocks["locales.js mock\ncodemirror.next.js mock\nRuntime.js mock\nskills/*.skill.js mock"]
        IssueCopy["issue-descriptions/ copy\nbuild/src/third_party/issue-descriptions/"]
        CodeMirrorCopy["codemirror/*.mjs copy"]
    end

    subgraph "Stage3[Stage 3: rollup.config.js]"
        RollupA["bundleDependency(index.js)"]
        Notices["build/src/third_party/THIRD_PARTY_NOTICES"]
        BundledPkgs["build/src/third_party/bundled-packages.json"]
    end

    subgraph "Stage4[Stage 4: Finalization]"
        CleanNodeModules["rmSync(build/node_modules)"]
        LHNotices["LIGHTHOUSE_MCP_BUNDLE_THIRD_PARTY_NOTICES"]
        FinalThird["build/src/third_party/"]
    end

    TS --> TSC
    TSConfig --> TSC
    TSC --> CompOut
    CompOut --> Mocks
    PostBuildScript --> Mocks
    PostBuildScript --> IssueCopy
    PostBuildScript --> CodeMirrorCopy
    Mocks --> RollupA
    IssueCopy --> RollupA
    CodeMirrorCopy --> RollupA
    RollupConfig --> RollupA
    RollupA --> Notices
    RollupA --> BundledPkgs
    RollupA --> CleanNodeModules
    LHNotices --> FinalThird
    Notices --> FinalThird
```

Sources: [tsconfig.json:1-107](), [rollup.config.js:1-356](), [scripts/post-build.ts:1-197]()

## Stage 1: TypeScript Compilation

The first stage invokes the TypeScript compiler (`tsc`). The `tsconfig.json` file is heavily configured to include specific paths from `chrome-devtools-frontend` within `node_modules` [tsconfig.json:28-87](). This allows the project to compile DevTools frontend components (like `SDK`, `TraceEngine`, and `CrUXManager`) as if they were part of the source tree.

Key compiler settings include:
- **Target**: `es2023` [tsconfig.json:3]()
- **Lib**: `ES2023`, `DOM`, `ES2024.Promise`, `ESNext.Disposable`, `ESNext.Iterator`, `ESNext.Collection` [tsconfig.json:4-10]()
- **Module Resolution**: `bundler` [tsconfig.json:12]()
- **Output**: `./build` [tsconfig.json:15]()
- **Includes**: Extensive mapping of `chrome-devtools-frontend/front_end` subdirectories to ensure type safety for DevTools internals [tsconfig.json:29-87]().

Sources: [tsconfig.json:1-107]()

## Stage 2: Post-Build Processing

Immediately after compilation, `scripts/post-build.ts` is executed. This script performs three critical tasks: generating mocks for DevTools runtime dependencies, copying static assets, and fixing specific file omissions [scripts/post-build.ts:21-183]().

### Runtime Mocks
Because `chrome-devtools-frontend` components often expect a full browser-based DevTools environment, the MCP server provides minimal mocks to satisfy imports in a Node.js context [scripts/post-build.ts:36-152]():

| Mock File | Purpose | Implementation |
|-----------|---------|----------------|
| `locales.js` | i18n support | Hardcodes `en-US` as the default and bundled locale [scripts/post-build.ts:37-54](). |
| `codemirror.next.js` | Editor support | Provides an empty default export and stubbed `cssStreamParser` to satisfy CodeMirror imports [scripts/post-build.ts:61-69](). |
| `skills/*.skill.js` | AI Assistance Skills | Creates mock skill files for `accessibility`, `network`, `performance`, `sources`, `storage`, and `styling` [scripts/post-build.ts:73-97](). |
| `Runtime.js` | DevTools core | Stubs `Runtime`, `experiments`, and `ExperimentName` constants (e.g., `JUST_MY_CODE`, `FULL_ACCESSIBILITY_TREE`) [scripts/post-build.ts:102-151](). |

### Asset Management and File Fixes
The script handles static files and compensates for `tsc` behavior:
- **Issue Descriptions**: Copies markdown descriptions from `third_party/devtools-frontend/front_end/models/issues_manager/descriptions` to `build/src/third_party/issue-descriptions/` [scripts/post-build.ts:185-196]().
- **CodeMirror Omissions**: Manually copies `.mjs` files (like `runmode-standalone.mjs`) that `tsc` ignores due to `.d.mts` file renames [scripts/post-build.ts:155-180]().

Sources: [scripts/post-build.ts:1-197]()

## Stage 3: Rollup Bundling

Rollup is used to create self-contained production bundles in `build/src/third_party/`. The `bundleDependency` function [rollup.config.js:159-170]() handles the creation of these bundles.

### License Collection and Enforcement
A significant portion of the Rollup configuration is dedicated to legal compliance:
- **Allowed Licenses**: The pipeline strictly enforces a whitelist: `MIT`, `Apache 2.0`, `Apache-2.0`, `BSD-3-Clause`, `BSD-2-Clause`, `ISC`, `0BSD` [rollup.config.js:35-43]().
- **THIRD_PARTY_NOTICES**: The `rollup-plugin-license` generates an aggregated notice file [rollup.config.js:178-208]().
- **Manual Entries**: Since `chrome-devtools-frontend` and `lighthouse` are pre-bundled or handled specially, their licenses are manually read from dependencies and appended to the notices [rollup.config.js:213-228]().

### Custom Dependency Tracking
The `listBundledDeps` plugin [rollup.config.js:105-149]() tracks which packages were actually included in the final chunks and writes them to `bundled-packages.json` [rollup.config.js:125]().

**Data flow for dependency resolution:**

```mermaid
graph LR
    subgraph "ResolutionLogic[rollup.config.js]"
        NodeResolve["@rollup/plugin-node-resolve"]
        CommonJS["@rollup/plugin-commonjs"]
        LicensePlugin["rollup-plugin-license"]
        Cleanup["rollup-plugin-cleanup"]
    end

    subgraph "DependencySources[node_modules]"
        CDTF["chrome-devtools-frontend"]
        LH["lighthouse"]
        PUP["puppeteer-core"]
    end

    subgraph "Outputs[build/src/third_party/]"
        TPN["THIRD_PARTY_NOTICES"]
        BP["bundled-packages.json"]
        Bundle["index.js"]
    end

    CDTF --> NodeResolve
    LH --> NodeResolve
    PUP --> NodeResolve
    NodeResolve --> Bundle
    CommonJS --> Bundle
    Cleanup --> Bundle
    Bundle --> LicensePlugin
    LicensePlugin --> TPN
    Bundle --> BP
```

Sources: [rollup.config.js:1-356]()

## Stage 4: Finalization and Verification

The final step of the production build performs cleanup and specific Lighthouse notice handling.

### Lighthouse Notices
Additional license information specifically for the Lighthouse bundle is maintained in `src/third_party/LIGHTHOUSE_MCP_BUNDLE_THIRD_PARTY_NOTICES` [src/third_party/LIGHTHOUSE_MCP_BUNDLE_THIRD_PARTY_NOTICES:1-136](). This ensures compliance for the pre-generated Lighthouse bundle [src/third_party/lighthouse-devtools-mcp-bundle.js:1-12]().

### Build Artifact Verification
The build integrity is verified via automated tests:
- **Third Party Notices**: `tests/third_party_notices.test.ts` ensures that the generated `THIRD_PARTY_NOTICES` file matches a known good snapshot [tests/third_party_notices.test.ts:11-27](). The version numbers are normalized to `<VERSION>` for consistent snapshot testing [tests/third_party_notices.test.ts:23-24]().
- **Snapshot Resolution**: The test runner is configured to remap build-time snapshots back to the `tests/` directory for consistency.

Sources: [src/third_party/LIGHTHOUSE_MCP_BUNDLE_THIRD_PARTY_NOTICES:1-136](), [src/third_party/lighthouse-devtools-mcp-bundle.js:1-12](), [tests/third_party_notices.test.ts:1-28](), [tests/third_party_notices.test.js.snapshot:1-132]()

---

# Page: CI Workflows and Publishing

# CI Workflows and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01-bug.yml](.github/ISSUE_TEMPLATE/01-bug.yml)
- [.github/ISSUE_TEMPLATE/02-feature.yml](.github/ISSUE_TEMPLATE/02-feature.yml)
- [.github/ISSUE_TEMPLATE/03-task.yml](.github/ISSUE_TEMPLATE/03-task.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/presubmit.yml](.github/workflows/presubmit.yml)
- [.github/workflows/publish-to-mcp-registry-on-tag.yml](.github/workflows/publish-to-mcp-registry-on-tag.yml)
- [.github/workflows/publish-to-npm-on-tag.yml](.github/workflows/publish-to-npm-on-tag.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [.github/workflows/test-memory-leaks.yml](.github/workflows/test-memory-leaks.yml)
- [.nvmrc](.nvmrc)
- [prettier.config.js](prettier.config.js)
- [puppeteer.config.js](puppeteer.config.js)
- [scripts/profile/scenarios/get_console_messages.ts](scripts/profile/scenarios/get_console_messages.ts)
- [scripts/verify-npm-package.js](scripts/verify-npm-package.js)
- [scripts/verify-server-json-version.ts](scripts/verify-server-json-version.ts)

</details>



This page details the continuous integration (CI) workflows, presubmit checks, pre-release verification, publishing pipelines, maintenance automation, and issue templates used in the `chrome-devtools-mcp` repository. It covers how code changes are validated across multiple operating systems and Node.js versions, how supply-chain provenance is generated during publication to npm and the Model Context Protocol (MCP) registry, and how dependency updates and issues are managed.

---

## 1. Continuous Integration & Presubmit Workflows

The repository uses automated GitHub Actions workflows to validate code correctness, ensure proper formatting, verify documentation synchronization, and run cross-platform test suites on every pull request and push.

### Test Execution Matrix (`run-tests.yml`)

The [.github/workflows/run-tests.yml]() workflow compiles the codebase and runs the test suite across a matrix of operating systems and Node.js versions [.github/workflows/run-tests.yml:15-28]().

**Diagram: run-tests.yml Pipeline and Code Entities**

```mermaid
flowchart TD
  Trigger["Push / PR / Merge Group"] --> RunTestsJob["Job: run-tests\n[.github/workflows/run-tests.yml:14]"]
  
  subgraph Matrix["OS & Node Matrix"]
  direction TB
  OS["os: ubuntu, windows, macos\n[.github/workflows/run-tests.yml:20]"]
  Node["node: 22, 24, 26\n[.github/workflows/run-tests.yml:24]"]
  end

  RunTestsJob --> Checkout["actions/checkout\n[.github/workflows/run-tests.yml:30"]
  Checkout --> SetupNode["actions/setup-node (Node 22)\n[.github/workflows/run-tests.yml:36"]
  SetupNode --> InstallDeps["npm ci\n[.github/workflows/run-tests.yml:42"]
  InstallDeps --> InstallBrowser["npx puppeteer browsers install chrome\n[.github/workflows/run-tests.yml:48"]
  InstallBrowser --> Bundle["npm run bundle\n[.github/workflows/run-tests.yml:52"]
  Bundle --> RunTests["npm run test:no-build\n[.github/workflows/run-tests.yml:68"]
  RunTests --> RunNotices["npm run test:notices:no-build\n[.github/workflows/run-tests.yml:76"]
  RunNotices --> TestSuccess["Job: test-success\n[.github/workflows/run-tests.yml:82"]
```

Sources: [.github/workflows/run-tests.yml:1-90]()

### Presubmit Checks (`presubmit.yml`)

The [.github/workflows/presubmit.yml]() workflow enforces formatting rules and ensures that autogenerated documentation and CLI option files remain in sync with the source code [.github/workflows/presubmit.yml:1-70]().

1. **`check-format`**: Runs `npm run check-format` on `ubuntu-latest` to verify code formatting [._github/workflows/presubmit.yml:14-36]().
2. **`check-docs`**: Runs `npm run gen` and inspects `git diff` to ensure that developers did not modify tool schemas or CLI parameters without updating the corresponding documentation files [.github/workflows/presubmit.yml:37-70](). If uncommitted diffs are detected, the workflow fails with an error message instructing the author to run `npm run gen` [.github/workflows/presubmit.yml:60-70]().

Sources: [.github/workflows/presubmit.yml:1-70]()

---

## 2. Pre-Release Verification & Release Flow

The [.github/workflows/pre-release.yml]() workflow verifies release candidates on `release-please-*` branches prior to merging and tagging [.github/workflows/pre-release.yml:1-71]().

### Pre-Release Verification Pipeline

**Diagram: pre-release.yml Verification Architecture**

```mermaid
flowchart LR
  Trigger["Push to release-please-* or Manual"] --> PreJob["Job: pre-release\n[.github/workflows/pre-release.yml:13]"]
  
  subgraph Steps ["Verification Steps"]
  direction TB
  S1["npm ci\n[.github/workflows/pre-release.yml:42"]
  S2["npm run bundle\n[.github/workflows/pre-release.yml:48"]
  S3["verify-server-json-version\n[scripts/verify-server-json-version.ts]"]
  S4["verify-npm-package\n[scripts/verify-npm-package.js]"]
  S5["Smoke Test Binaries\n[.github/workflows/pre-release.yml:67"]
  end

  PreJob --> S1 --> S2 --> S3 --> S4 --> S5
```

Sources: [.github/workflows/pre-release.yml:1-71](), [scripts/verify-server-json-version.ts:1-77]()

- **`verify-server-json-version`**: Executes `scripts/verify-server-json-version.ts` to ensure the `$schema` property in `server.json` matches the latest initialization format of the upstream `mcp-publisher` tool [.github/workflows/pre-release.yml:54-58]().
- **`verify-npm-package`**: Runs `scripts/verify-npm-package.js` via a dry-run publish (`npm publish --dry-run --json --silent`) to assert that required entrypoints (`build/src/index.js` and `build/src/third_party/index.js`) are present in the package tarball [.github/workflows/pre-release.yml:59-62]().
- **Smoke Tests**: Executes the compiled binaries directly (`node ./build/src/bin/chrome-devtools-mcp.js --version` and `node ./build/src/bin/chrome-devtools.js --version`) to verify that the bundling output is executable [.github/workflows/pre-release.yml:67-71]().

Sources: [.github/workflows/pre-release.yml:1-71](), [scripts/verify-server-json-version.ts:1-77]()

---

## 3. Publishing Workflows (npm & MCP Registry)

Publishing is triggered automatically when a version tag matching `chrome-devtools-mcp-v*` is pushed or when manually dispatched [.github/workflows/publish-to-npm-on-tag.yml:3-8](), [.github/workflows/publish-to-mcp-registry-on-tag.yml:3-8]().

### npm Publishing Workflow (`publish-to-npm-on-tag.yml`)

The [.github/workflows/publish-to-npm-on-tag.yml]() workflow builds the production bundle and publishes two distinct packages to the npm registry with cryptographic provenance attestation enabled [.github/workflows/publish-to-npm-on-tag.yml:1-54]().

1. **`chrome-devtools-mcp`**: The primary MCP server package. Published with `npm publish --provenance --access public` [.github/workflows/publish-to-npm-on-tag.yml:41-43](). The `--provenance` flag instructs npm to generate a cryptographic link between the package and the GitHub Actions OIDC identity.
2. **`chrome-devtools`**: An alias package. A post-processing step dynamically modifies `package.json` to change the `name` field to `"chrome-devtools"`, replaces `README.md` with a summary pointer, and publishes a second time [.github/workflows/publish-to-npm-on-tag.yml:44-54]().

Sources: [.github/workflows/publish-to-npm-on-tag.yml:1-54]()

### MCP Registry Publishing Workflow (`publish-to-mcp-registry-on-tag.yml`)

The [.github/workflows/publish-to-mcp-registry-on-tag.yml]() workflow publishes the server registration details to the Model Context Protocol Registry [.github/workflows/publish-to-mcp-registry-on-tag.yml:1-91]().

```mermaid
sequenceDiagram
  participant Tag as "Tag push event"
  participant Job as "publish-to-mcp-registry"
  participant Publisher as "mcp-publisher binary"
  participant NPM as "npmjs.org"
  participant Registry as "MCP Registry"

  Tag->>Job: "Trigger workflow"
  Job->>Publisher: "Download & verify via cosign"
  Job->>NPM: "Poll until package@version is available"
  Job->>Publisher: "Login via GitHub OIDC (github-oidc)"
  Job->>Registry: "mcp-publisher publish (reads server.json)"
```

Sources: [.github/workflows/publish-to-mcp-registry-on-tag.yml:1-91]()

- **Binary Verification**: Downloads the `mcp-publisher` tool from GitHub releases and verifies its cryptographic signature using `cosign verify-blob` against its Sigstore bundle [.github/workflows/publish-to-mcp-registry-on-tag.yml:44-64]().
- **Availability Check**: Polls npm up to 5 times (waiting 60 seconds between attempts) to ensure the newly published npm package version is fully indexed before registering it with the MCP registry [.github/workflows/publish-to-mcp-registry-on-tag.yml:68-86]().
- **OIDC Authentication**: Authenticates via `./mcp-publisher login github-oidc` leveraging GitHub Actions `id-token: write` permissions [.github/workflows/publish-to-mcp-registry-on-tag.yml:15-16, 87-88]().
- **Publication**: Executes `./mcp-publisher publish` using the repository's `server.json` manifest [.github/workflows/publish-to-mcp-registry-on-tag.yml:90-91]().

Sources: [.github/workflows/publish-to-mcp-registry-on-tag.yml:1-91]()

---

## 4. Specialized Workflows & Maintenance

### Memory Leak Testing Workflow (`test-memory-leaks.yml`)

The `.github/workflows/test-memory-leaks.yml` workflow runs specialized memory profiling scripts to detect potential memory leaks across tool execution lifecycles, ensuring the MCP server remains stable during extended agent sessions.

### Dependabot Configuration (`dependabot.yml`)

Dependency updates are automated via [.github/dependabot.yml](), which defines update schedules and grouping strategies across three ecosystems:

1. **npm**: Runs weekly on Sundays at 02:00 Europe/Berlin time [.github/dependabot.yml:3-9](). Groups dependencies into `dependencies` (production), `dev-dependencies` (excluding core packages like `puppeteer*`, `@modelcontextprotocol/sdk`, `yargs`, `debug`, `core-js`), and `bundled` dependencies [.github/dependabot.yml:16-37]().
2. **GitHub Actions**: Runs weekly on Sundays at 04:00, grouping all workflow updates [.github/dependabot.yml:38-52]().
3. **Git Submodules**: Checks `third_party/devtools-frontend` daily at 06:00, ignoring tagged releases to fall back to branch commits [.github/dependabot.yml:53-65]().

Sources: [.github/dependabot.yml:1-65]()

### Issue Templates

Standardized issue reporting is enforced via templates located in [.github/ISSUE_TEMPLATE/]():
- **Bug Report (`01-bug.yml`)**: Captures detailed descriptions, reproduction steps, expected behavior, MCP configuration, versions (`chrome-devtools-mcp`, Chrome, coding agent, model, Node.js), operating system, and chat logs [.github/ISSUE_TEMPLATE/01-bug.yml:1-87]().
- **Feature Request (`02-feature.yml`)**: Structures feature proposals by problem description, proposed solution, and alternatives considered [.github/ISSUE_TEMPLATE/02-feature.yml:1-44]().
- **Task (`03-task.yml`)**: Restricted work-tracking template for maintainers [.github/ISSUE_TEMPLATE/03-task.yml:1-17]().
- **Configuration (`config.yml`)**: Disables blank issues to enforce template usage [.github/ISSUE_TEMPLATE/config.yml:1]().

Sources: [.github/ISSUE_TEMPLATE/01-bug.yml:1-87](), [.github/ISSUE_TEMPLATE/02-feature.yml:1-44](), [.github/ISSUE_TEMPLATE/03-task.yml:1-17](), [.github/ISSUE_TEMPLATE/config.yml:1]()

---

# Page: Version Management and Changelog

# Version Management and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [gemini-extension.json](gemini-extension.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [release-please-config.json](release-please-config.json)
- [server.json](server.json)
- [src/version.ts](src/version.ts)

</details>



This page details the release management, version synchronization, and changelog generation architecture for `chrome-devtools-mcp`. The system uses Google's `release-please` automation tool combined with conventional commits to guarantee that version numbers stay synchronized across runtime constants, packaging metadata, MCP registry specifications, and multiple AI client plugin manifests.

---

## 1. Release-Please Configuration and Manifest

Version state and automated bump calculations are driven by configuration files at the repository root.

* **Manifest File**: [.release-please-manifest.json:1-3]() maps the root package (`.`) to its current semantic version string (e.g., `'1.10.1'`). `release-please` uses this file to track the current release state.
* **Configuration File**: [release-please-config.json:1-91]() defines changelog section headings, hidden commit types (such as chores, tests, and CI/automation), and an exhaustive `extra-files` array. This array instructs `release-please` to update version strings and inline dependency references across JSON and TypeScript files whenever a release PR is generated or merged.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        Commit["Conventional Commits (feat:, fix:)"] --> RP["release-please-action"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        RP --> Manifest[".release-please-manifest.json"]
        RP --> Config["release-please-config.json"]
        RP --> VersionTS["src/version.ts"]
        RP --> ServerJSON["server.json"]
        RP --> PluginJsons["Plugin Manifests (.cursor-plugin, .claude-plugin, etc.)"]
    end
```
**Sources:** [.release-please-manifest.json:1-3](), [release-please-config.json:1-91]()

---

## 2. Runtime Version Constant (`src/version.ts`)

To provide programmatic access to the current version inside the application (for logging, telemetry, and diagnostics), the version is exported from a dedicated runtime constant file [src/version.ts:1-10]().

* **Implementation**: The file exports a single string constant `VERSION` [src/version.ts:9-9]().
* **Marker Comments**: It includes special annotation comments (`// x-release-please-start-version` and `// x-release-please-end`) which tell `release-please` to perform targeted text replacement on the export line during version bumps without requiring a full AST parser [src/version.ts:8-10]().

```typescript
// Example snippet structure in code entity space
export const VERSION = '1.10.1';
```
**Sources:** [src/version.ts:1-10]()

---

## 3. Server JSON Schema Version and Verification

The Model Context Protocol requires a standardized `server.json` file for registry publication and client ingestion [server.json:1-23]().

* **Schema Mapping**: `server.json` specifies the global server version and the nested package identifier version [server.json:10-16](). Both fields are automatically patched by [release-please-config.json:23-32]().
* **Verification Script**: To prevent metadata drift against official MCP registry constraints, the project includes a verification script invoked via `npm run verify-server-json-version` [package.json:32-32](). This script validates that local manifest versions match expected registry parameters.

```mermaid
sequenceDiagram
    participant CI as "GitHub Action Workflow"
    participant Script as "verify-server-json-version.ts"
    participant Registry as "MCP Registry Publisher"

    CI->>Script: "npm run verify-server-json-version"
    Script->>Registry: "Fetch latest schema validation rules"
    Script->>Script: "Compare server.json fields against release manifest"
    alt "Version Mismatch"
        Script-->>CI: "Throw Error (Exit 1)"
    else "Version Match"
        Script-->>CI: "Pass (Exit 0)"
    end
```
**Sources:** [server.json:1-23](), [package.json:32-32](), [release-please-config.json:23-32]()

---

## 4. Plugin Manifest Versions

Because `chrome-devtools-mcp` integrates across various AI editors and assistant runtimes, it maintains numerous client plugin manifests. `release-please` handles multi-file updates for these manifests to ensure dependency version parameters match the latest release:

* **Cursor Plugin**: [.cursor-plugin/plugin.json:1-19]() defines extension metadata and argument version strings [.cursor-plugin/plugin.json:4-16]().
* **Gemini Extension**: [gemini-extension.json:1-12]() maintains MCP server arguments and extension versioning [gemini-extension.json:3-8]().
* **Additional Manifests**: Claude plugins, GitHub plugin descriptors, and generic MCP configuration files are similarly updated via the `extra-files` JSON path mapping [release-please-config.json:34-87]().

**Sources:** [release-please-config.json:34-87](), [gemini-extension.json:1-12](), [.cursor-plugin/plugin.json:1-19]()

---

## 5. Reading `CHANGELOG.md` Milestones

The project changelog [CHANGELOG.md:1-50]() is automatically compiled and updated by `release-please` based on conventional commit prefixes mapped in [release-please-config.json:2-14]().

* **Categorized Milestones**: Commits are grouped into distinct semantic sections:
  * `🎉 Features`: New capabilities, tools, or major enhancements (`feat:`) [release-please-config.json:3-3](), [CHANGELOG.md:13-28]().
  * `🛠️ Fixes`: Bug fixes, reliability improvements, and stability patches (`fix:`) [release-please-config.json:4-4](), [CHANGELOG.md:30-43]().
  * `📄 Documentation`: Updates to markdown guides, API references, or wiki text (`docs:`) [release-please-config.json:5-5](), [CHANGELOG.md:45-50]().
  * `⚡ Performance` / `🏗️ Refactor`: Internal optimizations and architectural refactoring [release-please-config.json:7-8]().
* **Hidden Chores**: Routine build operations, dependency updates (`chore:`, `test:`), and CI pipeline adjustments are hidden from the user-facing changelog but tracked in git history [release-please-config.json:9-13]().

**Sources:** [CHANGELOG.md:1-50](), [release-please-config.json:1-14]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/cli.md](docs/cli.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [skills/cookie-debugging/SKILL.md](skills/cookie-debugging/SKILL.md)
- [skills/troubleshooting/SKILL.md](skills/troubleshooting/SKILL.md)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/roots.test.ts](tests/roots.test.ts)
- [tests/shutdown.test.ts](tests/shutdown.test.ts)
- [tests/utils/files.test.ts](tests/utils/files.test.ts)
- [tests/utils/logger.test.ts](tests/utils/logger.test.ts)

</details>



This page covers technical solutions and diagnostic procedures for common issues with `chrome-devtools-mcp`, including Node.js version mismatches, `DevToolsActivePort` connection failures, OS sandbox limits, CLI daemon issues, debug logging internals, and Android debugging via ADB. For general configuration options, see page [5. Configuration System]().

## General Tips and Health Checks

Before diving into specific failure modes, verify basic server execution and environment alignment:

- Run `npx chrome-devtools-mcp@latest --help` in your terminal to verify that the package resolves and executes [[docs/troubleshooting.md:5-5]]().
- Ensure your MCP client uses the exact same `npm` and `Node.js` version as your interactive shell [[docs/troubleshooting.md:6-6]]().
- Use the `-y` argument with `npx` to auto-accept registry installation prompts: `npx -y chrome-devtools-mcp@latest` [[docs/troubleshooting.md:7-8]]().
- Inspect IDE Output panes or server log files for structured error payloads [[docs/troubleshooting.md:9-10]]().

**Sources:** [[docs/troubleshooting.md:3-11]]()

## Node.js Version and Installation Errors

### Unsupported Node.js Version

**Symptom**: Syntax errors, unexpected token exceptions, or module resolution failures upon starting the server.

**Cause**: Running under an unsupported or older Node.js runtime environment.

**Solution**: Upgrade Node.js to a supported engine version. The package enforces engine constraints, and runtime startup guards verify compatibility.

**Sources:** [[docs/troubleshooting.md:42-51]]()

### Corrupted `npx` Cache

**Symptom**: `Error [ERR_MODULE_NOT_FOUND]: Cannot find module ...` when invoking via `npx` [[docs/troubleshooting.md:42-43]]().

**Solution**: Clear the `npx` and npm caches, then reinstall the package [[docs/troubleshooting.md:44-46]]():

```sh
rm -rf ~/.npm/_npx
npm cache clean --force
```

**Sources:** [[docs/troubleshooting.md:42-51]]()

### Claude Code Plugin Clone Failure

**Symptom**: Installing `chrome-devtools-mcp` as a Claude Code plugin fails with a git timeout or repository access error on port 443 [[docs/troubleshooting.md:142-147]]().

**Solution**: Configure git to use SSH instead of HTTPS, or install directly using the Claude CLI:
```sh
git config --global url."git@github.com:".insteadOf "https://github.com/"
```

**Sources:** [[docs/troubleshooting.md:142-166]]()

## Browser Connection and Startup Failures

The browser connection system handles existing browser attachment via `--autoConnect`, `--browserUrl`, or `--wsEndpoint`, as well as fresh subprocess spawning through Puppeteer.

Title: "BrowserConnectionFlow"
```mermaid
flowchart TD
    "Start"["McpServer_Init"] --> "CheckMode"{"Connection Mode"}
    
    "CheckMode" -->|"--autoConnect"| "AutoConnect"["BrowserManager_ensureBrowserConnected<br/>Read DevToolsActivePort"]
    "CheckMode" -->|"--browserUrl"| "HTTPConnect"["puppeteer.connect<br/>with browserURL"]
    "CheckMode" -->|"--wsEndpoint"| "WSConnect"["puppeteer.connect<br/>with browserWSEndpoint"]
    "CheckMode" -->|"Launch"| "Launch"["puppeteer.launch<br/>BrowserManager_launch"]
    
    "AutoConnect" --> "PortCheck"{"Port file exists?"}
    "PortCheck" -->|No| "ErrPort"["Error: Could not find DevToolsActivePort"]
    "PortCheck" -->|Yes| "ConnectWS1"["Connect WebSocket"]
    
    "Launch" --> "RootCheck"{"Running as root?"}
    "RootCheck" -->|Yes| "ErrRoot"["Error: Chrome does not start as root<br/>crbug.com/638180"]
    "RootCheck" -->|No| "LaunchChrome"["Spawn Chrome Subprocess"]
    
    "ErrPort" --> "Troubleshoot"["Review troubleshooting guide"]
    "ErrRoot" --> "Troubleshoot"
```

**Sources:** [[docs/troubleshooting.md:53-115]](), [[skills/troubleshooting/SKILL.md:26-36]]()

### `Could not find DevToolsActivePort`

**Symptom**: Failure when using `--autoConnect` [[skills/troubleshooting/SKILL.md:26-27]]().

**Cause**: The MCP server cannot locate the `DevToolsActivePort` file inside the user data directory because Chrome is either not running, not launched with remote debugging enabled, or pointing to a mismatched profile [[skills/troubleshooting/SKILL.md:26-28]]().

**Solution**:
1. Confirm the correct Chrome channel is running [[skills/troubleshooting/SKILL.md:31-32]]().
2. Navigate to `chrome://inspect/#remote-debugging` in Chrome and verify that remote debugging is enabled [[skills/troubleshooting/SKILL.md:33-34]]().
3. Call `list_pages` to test the recovery [[skills/troubleshooting/SKILL.md:35-35]]().

**Sources:** [[skills/troubleshooting/SKILL.md:26-36]]()

### `Target closed` and Subprocess Startup Errors

**Symptom**: `Target closed` errors or immediate exit upon launching Chrome [[docs/troubleshooting.md:53-55]]().

**Solution**: Ensure all orphaned Chrome instances are terminated before launching [[docs/troubleshooting.md:55-56]](). If running in a container or CI environment, ensure you are **not** running as the `root` user, as Chrome refuses to start under root without explicit sandbox configuration flags ([crbug.com/638180](https://crbug.com/638180)) [[docs/troubleshooting.md:84-95]]().

**Sources:** [[docs/troubleshooting.md:53-95]]()

### Operating System Sandboxes and WSL

**Symptom**: Sandboxing environments (macOS Seatbelt, Linux containers, or WSL) block Puppeteer from spawning Chrome subprocesses [[docs/troubleshooting.md:76-79]]().

**Solution**:
- Disable client-side sandboxing for the MCP server process or connect via `--browser-url` to an external browser instance [[docs/troubleshooting.md:79-82]]().
- In WSL, ensure Google Chrome is installed natively inside the Linux distribution or use Mirrored Networking to connect to a Windows-side Chrome instance running with `--remote-debugging-port=9222` [[docs/troubleshooting.md:97-112]]().

**Sources:** [[docs/troubleshooting.md:76-114]]()

### Windows: Connection Closed (-32000)

**Symptom**: VS Code or other Windows MCP clients report `Connection closed` during server discovery [[docs/troubleshooting.md:116-116]]().

**Solution**: Wrap the `npx` invocation with `cmd /c` or supply the absolute path to `npx.ps1` or `npx.cmd` in your client configuration [[docs/troubleshooting.md:118-140]]().

**Sources:** [[docs/troubleshooting.md:116-140]]()

## Tool Execution and Daemon Issues

### Missing Tools and Slim Mode

**Symptom**: Only a small subset of tools (`navigate`, `evaluate`, `screenshot`) are available.

**Cause**: The server was started with the `--slim` flag, or required feature flag categories (such as `--categoryExtensions` or `--memoryDebugging`) were omitted [[README.md:86-97]](), [[skills/chrome-devtools/SKILL.md:10-12]]().

**Solution**: Remove `--slim` or explicitly pass the required category flags in your configuration [[README.md:86-97]]().

**Sources:** [[README.md:86-97]](), [[skills/chrome-devtools/SKILL.md:10-12]]()

### CLI Daemon Stalls and Hangs

**Symptom**: The `chrome-devtools` CLI hangs or fails to respond to commands.

**Cause**: The background daemon (communicating via Unix domain sockets on macOS/Linux or named pipes on Windows) has stalled or encountered an unhandled exception [docs/cli.md:26-29]().

**Solution**: Force-stop the background daemon process:
```sh
chrome-devtools stop
```
[docs/cli.md:106-112]()

**Sources:** [docs/cli.md:26-44](), [docs/cli.md:106-112]()

## Debugging and Logging Infrastructure

When diagnosing elusive protocol or execution errors, enable verbose logging by configuring environment variables and log output paths.

### Enabling Verbose Logs

Start the server with `NODE_DEBUG=*` (or `DEBUG=*`) and specify a log destination using `--log-file` [docs/troubleshooting.md:15-17]().

```bash
NODE_DEBUG=* npx chrome-devtools-mcp@latest --log-file=/path/to/chrome-devtools-mcp.log
```

The logging implementation is centralized in `src/utils/logger.ts`, where `saveLogsToFile()` establishes a file write stream under the `mcp:log` debug namespace, and `escapeForLog()` sanitizes log payloads to prevent control character injection [[src/utils/logger.ts:18-53]]().

Title: "LoggingPipeline"
```mermaid
flowchart TD
    "UserInv"["CLI or MCP Client<br/>NODE_DEBUG=* --log-file"] --> "ConfigParse"["ConfigParser"]
    "ConfigParse" --> "InitLogger"["saveLogsToFile<br/>src/utils/logger.ts:18"]
    "InitLogger" --> "CreateStream"["fs.createWriteStream<br/>flags: 'a+'"]
    "Runtime"["Server Execution<br/>logger() / puppeteerLogger()"] --> "Escape"["escapeForLog<br/>src/utils/logger.ts:48"]
    "Escape" --> "WriteStream"["WriteStream.write()"]
    "WriteStream" --> "LogFile"["Log File Output"]
```

**Sources:** [[docs/troubleshooting.md:15-38]](), [[src/utils/logger.ts:18-63]]()

## Android Device Debugging via ADB

To inspect and automate Chrome running on physical or emulated Android devices:

1. Enable USB debugging on the Android device.
2. Establish a port forwarding rule via `adb` to expose the remote debugging socket:
   ```bash
   adb forward tcp:9222 localabstract:chrome_devtools_remote
   ```
3. Launch `chrome-devtools-mcp` pointing to the forwarded WebSocket endpoint:
   ```bash
   npx chrome-devtools-mcp@latest --wsEndpoint ws://127.0.0.1:9222/devtools/browser/<targetId>
   ```

**Sources:** [[docs/debugging-android.md:1-31]]()

## Where to Report Bugs

If you encounter an unhandled bug or regression:
1. Search existing [GitHub Issues and Discussions](https://github.com/ChromeDevTools/chrome-devtools-mcp) [[docs/troubleshooting.md:11-11]]().
2. Reproduce the error with `NODE_DEBUG=*` enabled and capture the log output via `--log-file` [[docs/troubleshooting.md:15-17]]().
3. Open a new issue detailing your OS, Node.js version, MCP client configuration, exact command, and log traceback.

**Sources:** [[docs/troubleshooting.md:11-17]]()

---

# Page: Skills and Workflow Guides

# Skills and Workflow Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/chrome-devtools-cli/SKILL.md](skills/chrome-devtools-cli/SKILL.md)
- [skills/chrome-devtools/SKILL.md](skills/chrome-devtools/SKILL.md)
- [src/config/cli-options.ts](src/config/cli-options.ts)
- [src/tools/css.ts](src/tools/css.ts)
- [tests/tools/css.test.ts](tests/tools/css.test.ts)

</details>



The `chrome-devtools-mcp` server includes a set of structured guide files (found in the `skills/` directory) designed to provide AI agents with specific prompts, mental models, and step-by-step patterns for complex DevTools tasks. These skills bridge the gap between raw tool capabilities and high-level engineering workflows like performance optimization, accessibility auditing, and CLI automation.

As a parent section, this page provides a high-level overview of the pre-built `SKILL.md` guides shipped with the codebase. For detailed breakdowns, refer to the child pages:
- [General DevTools and CLI Skills](#9.1)
- [Performance and Accessibility Skills](#9.2)
- [Memory Leak Debugging Skill](#9.3)
- [Troubleshooting and Cookie Debugging Skills](#9.4)

## Overview of Skills

Skills are defined as `SKILL.md` files that instruct the AI on how to combine multiple tools to achieve a goal. They often include references to JavaScript snippets that can be executed via `evaluate_script` to extract data not natively available in the Chrome DevTools Protocol (CDP) summaries.

### General DevTools and CLI Skills
The baseline skill for general browser automation and debugging establishes the core "Navigate → Wait → Snapshot → Interact" pattern [skills/chrome-devtools/SKILL.md:18-25](). It emphasizes the use of `take_snapshot` to retrieve element `uid`s from the accessibility tree, which is more robust for AI interaction than raw DOM paths [skills/chrome-devtools/SKILL.md:16](). It also covers the `chrome-devtools-cli` daemon-based workflow where a background process manages browser state [skills/chrome-devtools-cli/SKILL.md:14-16]().

For details, see [General DevTools and CLI Skills](#9.1).

### Performance and Accessibility Skills
These guides focus on semantic HTML, ARIA compliance, keyboard navigation, and Largest Contentful Paint (LCP) optimization. They leverage `take_snapshot` to expose the accessibility tree [skills/a11y-debugging/SKILL.md:8-9]() and guide agents through parsing Lighthouse reports and trace insights like `LCPBreakdown` across its four subparts: TTFB, Resource Load Delay, Resource Load Duration, and Element Render Delay [skills/debug-optimize-lcp/SKILL.md:16-26]().

For details, see [Performance and Accessibility Skills](#9.2).

### Memory Leak Debugging Skill
This workflow outlines capturing heap snapshots using `take_heapsnapshot` [skills/memory-leak-debugging/SKILL.md:25](). It recommends using MCP memory tools to analyze `.heapsnapshot` files [skills/memory-leak-debugging/SKILL.md:12]() and highlights common leak patterns such as detached DOM nodes, closures, and event listeners [skills/memory-leak-debugging/SKILL.md:14-15]().

For details, see [Memory Leak Debugging Skill](#9.3).

### Troubleshooting and Cookie Debugging Skills
These diagnostic guides provide a state machine for resolving connection, configuration, and target issues [skills/troubleshooting/SKILL.md:10-50]() as well as auditing cookie security attributes (`SameSite`, `CHIPS/Partitioned`) and client-side manipulation via the `cookieStore` API [skills/cookie-debugging/SKILL.md:13-15]().

For details, see [Troubleshooting and Cookie Debugging Skills](#9.4).

## Workflow Architecture

The following diagram illustrates how these skills translate natural language requests into specific tool sequences and code-level interactions.

### From Natural Language to Code Entities
"This diagram shows how a user intent is routed through a Skill definition to invoke specific tools defined in the MCP server."

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A11yIntent["UserIntent: 'CheckAccessibility'"]
        MemIntent["UserIntent: 'FindMemoryLeak'"]
        LCPIntent["UserIntent: 'OptimizeLCP'"]
    end

    subgraph "SkillLayer"
        A11y_Skill["a11y-debugging/SKILL.md"]
        Mem_Skill["memory-leak-debugging/SKILL.md"]
        LCP_Skill["debug-optimize-lcp/SKILL.md"]
    end

    subgraph "CodeEntitySpace"
        SnapTool["take_snapshot"]
        EvalTool["evaluate_script"]
        HeapTool["take_heapsnapshot"]
        PerfTraceTool["performance_start_trace"]
        PerfAnalyzeTool["performance_analyze_insight"]
        McpCtx["McpContext"]
    end

    A11yIntent --> A11y_Skill
    MemIntent --> Mem_Skill
    LCPIntent --> LCP_Skill

    A11y_Skill --> SnapTool
    A11y_Skill --> EvalTool
    Mem_Skill --> HeapTool
    LCP_Skill --> PerfTraceTool
    LCP_Skill --> PerfAnalyzeTool
    LCP_Skill --> EvalTool

    SnapTool --> McpCtx
    HeapTool --> McpCtx
    PerfTraceTool --> McpCtx
    PerfAnalyzeTool --> McpCtx
```
Sources: [skills/a11y-debugging/SKILL.md:41-49](), [skills/memory-leak-debugging/SKILL.md:20-26](), [skills/debug-optimize-lcp/SKILL.md:36-54]()

## Skill-Tool Interaction Matrix

The table below maps common workflows defined in the skills to the primary tools they utilize.

| Workflow Step | Primary Tool(s) | Skill Context |
| :--- | :--- | :--- |
| **Initial Discovery** | `list_pages`, `take_snapshot` | [General DevTools and CLI Skills](#9.1) |
| **A11y Audit** | `lighthouse_audit`, `list_console_messages` | [Performance and Accessibility Skills](#9.2) |
| **State Interaction** | `click`, `fill`, `press_key` | [General DevTools and CLI Skills](#9.1) |
| **Memory Capture** | `take_heapsnapshot` | [Memory Leak Debugging Skill](#9.3) |
| **Custom Inspection** | `evaluate_script` | [Performance and Accessibility Skills](#9.2) |
| **LCP Performance Trace** | `performance_start_trace`, `performance_analyze_insight` | [Performance and Accessibility Skills](#9.2) |
| **Cookie Inspection** | `evaluate_script` (using `cookieStore`) | [Troubleshooting and Cookie Debugging Skills](#9.4) |

Sources: [skills/chrome-devtools/SKILL.md:18-39](), [skills/a11y-debugging/SKILL.md:25-30](), [skills/debug-optimize-lcp/SKILL.md:16-26]()

## Diagnostic Workflow

When a tool fails, agents transition to troubleshooting workflows to resolve connection or configuration issues.

### Troubleshooting State Machine
"This diagram maps the diagnostic steps defined in the Troubleshooting Skill to the system's configuration and logging entities."

```mermaid
stateDiagram-v2
    [*] --> FindConfig: "Trigger: Tool Failure"
    FindConfig --> CheckCommonErrors: "Read .mcp.json / .claude/settings.json"
    
    state CheckCommonErrors {
        direction LR
        PortError["Could not find DevToolsActivePort"] --> RemoteDebug: "Action: chrome://inspect"
        EmptyList["Empty list_pages"] --> CheckTypos: "Verify --autoConnect flags"
        ReadOnly["Only 9 tools available"] --> CheckMode: "Disable Read-Only in Client"
        TargetClosed["Target closed"] --> CheckChromeState: "Ensure Chrome is not crashing"
    }

    CheckCommonErrors --> ReadKnownIssues: "Error persists, check docs/troubleshooting.md"
    ReadKnownIssues --> RunDiagnostics: "Test server directly"
    RunDiagnostics --> InspectLogs: "Use --logFile"
    InspectLogs --> [*]: "Resolve or Escalate"
```
Sources: [skills/troubleshooting/SKILL.md:10-50](), [docs/troubleshooting.md:42-127]()

## Related Resources
- **[Tool Reference](#4)**: Detailed parameter documentation for every tool mentioned in these guides.
- **[Troubleshooting](#8)**: The comprehensive guide for manual resolution of server issues.
- **[Architecture](#3)**: Details on how `McpContext` and collectors manage data.

---
Sources:
- [skills/chrome-devtools/SKILL.md:1-73]()
- [skills/a11y-debugging/SKILL.md:1-90]()
- [skills/memory-leak-debugging/SKILL.md:1-51]()
- [skills/troubleshooting/SKILL.md:1-99]()
- [skills/chrome-devtools-cli/SKILL.md:1-125]()
- [skills/debug-optimize-lcp/SKILL.md:1-121]()

---

# Page: General DevTools and CLI Skills

# General DevTools and CLI Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [skills/chrome-devtools-cli/SKILL.md](skills/chrome-devtools-cli/SKILL.md)
- [skills/chrome-devtools/SKILL.md](skills/chrome-devtools/SKILL.md)
- [skills/cookie-debugging/SKILL.md](skills/cookie-debugging/SKILL.md)
- [skills/troubleshooting/SKILL.md](skills/troubleshooting/SKILL.md)
- [src/config/cli-options.ts](src/config/cli-options.ts)
- [src/tools/css.ts](src/tools/css.ts)
- [tests/tools/css.test.ts](tests/tools/css.test.ts)

</details>



The purpose and scope of this page is to detail the operational logic, workflow patterns, and command-line interface usage defined by the `chrome-devtools` and `chrome-devtools-cli` skills. These skill guides govern how AI agents and developers drive browser automation, inspect page state, manage background daemons, and write robust shell scripts using `chrome-devtools-mcp` [skills/chrome-devtools/SKILL.md:3-3](), [skills/chrome-devtools-cli/SKILL.md:3-3]().

---

## 1. Core Browser Automation Concepts (`chrome-devtools` Skill)

The `chrome-devtools` skill establishes the primary contract between high-level agent goals and low-level browser operations.

### Browser Lifecycle and Feature Flags
- **Automatic Startup**: The browser launches automatically on the first tool call using a persistent Chrome profile managed by the MCP server [skills/chrome-devtools/SKILL.md:8-8]().
- **Capability Flags**: Certain subsystems are gated behind CLI flags. For example, extension inspection requires `--categoryExtensions` [skills/chrome-devtools/SKILL.md:11-11]() and memory analysis requires `--memoryDebugging` [skills/chrome-devtools/SKILL.md:12-12]().
- **Environment Discovery**: Agents can query available configuration options by executing `npx chrome-devtools-mcp@latest --help` [skills/chrome-devtools/SKILL.md:8-8]().

### Page Targeting and State
The server handles multi-tab navigation via explicit page identifiers:
- **Discovery**: Call `list_pages` to list active pages, inspect their URLs, and retrieve their numeric identifiers (e.g., `pageId: 1`) [skills/chrome-devtools/SKILL.md:14-14]().
- **Context Management**: Use `select_page` or pass `pageId` parameters to target specific tabs for evaluation or interaction [skills/chrome-devtools/SKILL.md:14-14]().

### UID-Based Element Interaction
Rather than relying on brittle CSS selectors or XPaths, elements are resolved via an accessibility snapshot model:
- **Snapshot Generation**: `take_snapshot` builds a structured text representation of the page's accessibility tree [skills/chrome-devtools/SKILL.md:15-15]().
- **Unique Identifiers (`uid`)**: Every interactive node receives a stable `uid` (e.g., `uid=1_1`) [skills/chrome-devtools/SKILL.md:15-15]().
- **Stale State Handling**: If an element cannot be located during an interaction, the agent must refresh the page state by calling `take_snapshot` again [skills/chrome-devtools/SKILL.md:15-15]().

Sources: [skills/chrome-devtools/SKILL.md:6-16]()

---

## 2. Workflow Patterns and Data Retrieval

Reliable execution depends on adhering to structured interaction loops and minimizing data payload overhead.

### The Golden Loop
Before interacting with a page, agents should follow a predictable sequence to prevent targeting errors:
1. **Navigate**: Establish the target URL using `navigate_page` or `new_page` [skills/chrome-devtools/SKILL.md:22-22]().
2. **Wait**: Use `wait_for` to ensure asynchronous resources and DOM elements are fully loaded [skills/chrome-devtools/SKILL.md:23-23]().
3. **Snapshot**: Capture the page layout with `take_snapshot` to acquire fresh element `uid`s [skills/chrome-devtools/SKILL.md:24-24]().
4. **Interact**: Execute actions (`click`, `fill`, `hover`) referencing the retrieved `uid` and `pageId` [skills/chrome-devtools/SKILL.md:25-25]().

### Efficient Data Retrieval and Token Management
To prevent context window saturation, agents must optimize data retrieval:
- **File Offloading**: Direct large outputs (screenshots, accessibility snapshots, performance traces) to disk using the `filePath` parameter [skills/chrome-devtools/SKILL.md:29-29]().
- **Pagination**: Use `pageIdx` and `pageSize` parameters when querying voluminous logs like console messages or network requests [skills/chrome-devtools/SKILL.md:30-30]().
- **Snapshot Pruning**: Set `includeSnapshot: false` on input actions unless an immediate post-action layout update is required [skills/chrome-devtools/SKILL.md:31-31]().
- **Parallelism**: Multiple independent tool calls can be executed concurrently, provided the sequential dependencies (Navigate → Wait → Snapshot) are respected [skills/chrome-devtools/SKILL.md:40-40]().

Sources: [skills/chrome-devtools/SKILL.md:17-43]()

---

## 3. Command-Line Client Architecture (`chrome-devtools-cli` Skill)

The `chrome-devtools` binary provides a terminal-based interface that proxies tool calls to a background daemon [skills/chrome-devtools-cli:6-6](), [docs/cli.md:26-26]().

### Daemon-Based Execution
- **Automatic Start**: The first invocation of any CLI command automatically initializes the background MCP daemon and browser instance if they are not already running [skills/chrome-devtools-cli:14-14](), [docs/cli.md:28-28]().
- **Persistence**: Subsequent commands reuse the active daemon instance, preserving cookies, open tabs, and browser state [skills/chrome-devtools-cli:16-16](), [docs/cli.md:29-29]().
- **Manual Control**: Explicit lifecycle commands (`start`, `stop`, `status`) allow direct management of the background process [docs/cli.md:30-30]().

### Permissions and Filesystem Access
By default, the CLI operates with unrestricted filesystem access (`--allowUnrestrictedPaths=true`), enabling file-saving options (`--filePath`) and `upload_file` across the entire host filesystem [skills/chrome-devtools-cli:25-27](). Users can restrict operations to the OS temp directory by passing `--allowUnrestrictedPaths=false`, or define explicit workspace roots using `--workspace` [docs/cli.md:14-18]().

### Output Formatting
Commands return human-readable Markdown-like summaries by default [skills/chrome-devtools-cli:37-37](). For programmatic ingestion and shell scripting, output can be forced into raw JSON format:
```sh
chrome-devtools list_pages --output-format=json
```
Sources: [skills/chrome-devtools-cli:6-38](), [docs/cli.md:26-44](), [docs/cli.md:98-105]()

---

## 4. Shell Scripting and CLI Tool Reference

The CLI syntax maps directly onto MCP tool schemas, taking required arguments positionally and optional arguments as flags [skills/chrome-devtools-cli:35-35](), [docs/cli.md:55-56]().

| Category | Command Examples | Description |
| :--- | :--- | :--- |
| **Input Automation** | `chrome-devtools click 1 "uid"`<br>`chrome-devtools fill 1 "uid" "text"` | Interacts with DOM nodes identified via `take_snapshot`. |
| **Navigation** | `chrome-devtools new_page "https://example.com"`<br>`chrome-devtools navigate_page 1 --url "https://web.dev"` | Manages browser tabs and page transitions. |
| **Emulation** | `chrome-devtools emulate 1 --networkConditions "Offline"`<br>`chrome-devtools resize_page 1 1920 1080` | Simulates throttling, viewports, and environmental constraints. |
| **Performance** | `chrome-devtools performance_start_trace 1 --reload true`<br>`chrome-devtools performance_stop_trace 1` | Records and analyzes performance profiles and insights. |
| **Memory** | `chrome-devtools take_heapsnapshot 1 "./snap.heapsnapshot"` | Captures heap snapshots for memory leak analysis. |
| **Network** | `chrome-devtools get_network_request 1 --reqid 1` | Inspects HTTP traffic, headers, and payloads. |

Sources: [skills/chrome-devtools-cli:39-124](), [docs/cli.md:60-96]()

---

## 5. Natural Language Space to Code Entity Mapping

The following diagrams bridge abstract user intent and terminal workflows to the underlying codebase entities in `chrome-devtools-mcp`.

### Diagram: CLI Daemon and Tool Proxy Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserIntent: 'Navigate and click login'"]
    end

    subgraph "CLIEntitySpace"
        B["src/bin/chrome-devtools.ts"]
        C["src/daemon/index.ts"]
        D["UnixSocketNamedPipeDaemon"]
    end

    subgraph "MCPRuntimeSpace"
        E["src/index.ts McpServer"]
        F["src/ToolHandler.ts"]
        G["src/BrowserManager.ts"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
Sources: [skills/chrome-devtools-cli:12-17](), [docs/cli.md:26-30]()

### Diagram: Browser Automation Loop Entity Mapping
```mermaid
graph TD
    subgraph "AgentSkillSpace"
        H["GoldenLoop: Navigate -> Wait -> Snapshot -> Interact"]
    end

    subgraph "CodeEntitySpace"
        I["src/tools/pages.ts navigate_page"]
        J["src/tools/pages.ts wait_for"]
        K["src/tools/debug.ts take_snapshot"]
        L["src/tools/input.ts click"]
    end

    subgraph "PuppeteerCDPLayer"
        M["Puppeteer.Page.goto"]
        N["WaitForHelper.waitForSelector"]
        O["SnapshotFormatter.generate"]
        P["Puppeteer.ElementHandle.click"]
    end

    H --> I
    H --> J
    H --> K
    H --> L
    I --> M
    J --> N
    K --> O
    L --> P
```
Sources: [skills/chrome-devtools/SKILL.md:17-43](), [skills/troubleshooting/SKILL.md:3-8]()

---

## Troubleshooting Connection and Execution Issues

When automated scripts or CLI invocations fail, agents must diagnose configuration errors using structured triage workflows [skills/troubleshooting/SKILL.md:6-10]().

### Common Error Patterns
- **`Could not find DevToolsActivePort`**: This error indicates that the `--autoConnect` flag is active, but the MCP server cannot locate the port file written by a running, debuggable Chrome instance [skills/troubleshooting/SKILL.md:26-28](). To resolve:
  1. Confirm Chrome is running with remote debugging enabled (`chrome://inspect/#remote-debugging`) [skills/troubleshooting/SKILL.md:32-34]().
  2. Verify connectivity by running `list_pages` [skills/troubleshooting/SKILL.md:35-35]().
- **Missing Tools (Read-Only Mode)**: If only a minimal subset of inspection tools is available, the MCP client has enforced read-only mode [skills/troubleshooting/SKILL.md:43-47](). State-modifying tools (`click`, `emulate`, `navigate_page`) require disabling read-only mode or exiting "Plan Mode" in the client [skills/troubleshooting/SKILL.md:48-50]().
- **CLI Connection Hangs**: If the CLI daemon stops responding, terminate the background process using [docs/cli.md:108-112]():
  ```sh
  chrome-devtools stop
  ```

Sources: [skills/troubleshooting/SKILL.md:6-66](), [docs/cli.md:106-112]()

---

# Page: Performance and Accessibility Skills

# Performance and Accessibility Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/eval_scenarios/page_id_routing_concurrent_form_test.ts](scripts/eval_scenarios/page_id_routing_concurrent_form_test.ts)
- [scripts/eval_scenarios/page_id_routing_cross_page_state_test.ts](scripts/eval_scenarios/page_id_routing_cross_page_state_test.ts)
- [skills/a11y-debugging/SKILL.md](skills/a11y-debugging/SKILL.md)
- [skills/a11y-debugging/references/a11y-snippets.md](skills/a11y-debugging/references/a11y-snippets.md)
- [skills/debug-optimize-lcp/SKILL.md](skills/debug-optimize-lcp/SKILL.md)
- [skills/debug-optimize-lcp/references/elements-and-size.md](skills/debug-optimize-lcp/references/elements-and-size.md)
- [skills/debug-optimize-lcp/references/lcp-breakdown.md](skills/debug-optimize-lcp/references/lcp-breakdown.md)
- [skills/debug-optimize-lcp/references/lcp-snippets.md](skills/debug-optimize-lcp/references/lcp-snippets.md)
- [skills/debug-optimize-lcp/references/optimization-strategies.md](skills/debug-optimize-lcp/references/optimization-strategies.md)

</details>



This wiki page details the pre-built **Performance and Accessibility Skills** shipped with the `chrome-devtools-mcp` server. These skills (`a11y-debugging` and `debug-optimize-lcp`) guide AI agents through complex auditing, profiling, and remediation workflows by combining Chrome DevTools MCP tools, performance trace engines, accessibility tree snapshots, and targeted JavaScript execution snippets.

Sources: [skills/a11y-debugging/SKILL.md:1-4](), [skills/debug-optimize-lcp/SKILL.md:1-5]()

---

## 1. Accessibility Debugging Skill (`a11y-debugging`)

The Accessibility (a11y) Debugging Skill provides a structured framework for AI agents to audit and remediate web accessibility issues using the Chrome DevTools MCP server. It bridges high-level web.dev guidelines with low-level browser primitives like the Accessibility Tree, ARIA attributes, and Lighthouse audits.

Sources: [skills/a11y-debugging/SKILL.md:1-4]()

### 1.1 Core Concepts

*   **Page Targeting**: Page-scoped tools (`take_snapshot`, `list_console_messages`, `evaluate_script`, `press_key`, `take_screenshot`, `lighthouse_audit`) require a `pageId` parameter, retrieved via `list_pages` or `new_page` [skills/a11y-debugging/SKILL.md:8-8]().
*   **Accessibility Tree vs. DOM**: While the DOM represents document structure for rendering, the **Accessibility Tree** represents what assistive technologies perceive. Visually hiding an element (`CSS opacity: 0`) behaves differently for screen readers than `display: none` or `aria-hidden="true"` [skills/a11y-debugging/SKILL.md:10-10](). The `take_snapshot` tool returns the accessibility tree, making it the primary truth source for semantic structure [skills/a11y-debugging/SKILL.md:10-10]().
*   **Documentation Access**: Agents can research guidelines by appending `.md.txt` to `web.dev` URLs (e.g., `https://web.dev/articles/accessible-tap-targets.md.txt`) to fetch clean markdown [skills/a11y-debugging/SKILL.md:12-12]().

Sources: [skills/a11y-debugging/SKILL.md:8-12]()

### 1.2 Automated Audit Workflow (Lighthouse)

The `lighthouse_audit` tool provides a comprehensive baseline for a11y health, returning scores and failing elements with remediation advice [skills/a11y-debugging/SKILL.md:18-18]().

```mermaid
graph TD
    "AI_Agent" -- "call lighthouse_audit" --> "definePageTool"
    "definePageTool" -- "execute handler" --> "Lighthouse_Runner"
    "Lighthouse_Runner" -- "mode: navigation" --> "lighthouse.navigation()"
    "Lighthouse_Runner" -- "mode: snapshot" --> "lighthouse.snapshot()"
    "lighthouse.navigation()" -- "runs audits" --> "LHR_Object"
    "LHR_Object" -- "generateReport()" --> "JSON/HTML_Files"
    "JSON/HTML_Files" -- "context.saveTemporaryFile()" --> "File_Paths"
    "File_Paths" -- "response.attachLighthouseResult()" --> "AI_Agent"
```
Sources: [skills/a11y-debugging/SKILL.md:16-32]()

Because Lighthouse reports are massive, agents use efficient filtering via CLI tools or Node.js one-liners rather than reading the entire file [skills/a11y-debugging/SKILL.md:26-32]().

Sources: [skills/a11y-debugging/SKILL.md:16-32]()

### 1.3 Manual Inspection and Scripted Audits

Agents verify semantics, focus states, forms, and contrast using native console issues (`list_console_messages` with `types: ["issue"]`), snapshots, and specialized JavaScript snippets executed via `evaluate_script` [skills/a11y-debugging/SKILL.md:36-81]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        "A11Y_Requirement[Verify Tap Target Size]"
        "A11Y_Requirement2[Check Color Contrast]"
        "A11Y_Requirement3[Find Orphaned Form Inputs]"
    end

    subgraph "Code Entity Space"
        "A11Y_Requirement" --> "evaluate_script"
        "A11Y_Requirement2" --> "evaluate_script"
        "A11Y_Requirement3" --> "evaluate_script"
        "evaluate_script" -- "uses" --> "Snippet_MeasureTapTarget"
        "evaluate_script" -- "uses" --> "Snippet_CheckContrast"
        "evaluate_script" -- "uses" --> "Snippet_OrphanedInputs"
        "Snippet_MeasureTapTarget" -- "calls" --> "getBoundingClientRect()"
        "Snippet_CheckContrast" -- "calls" --> "window.getComputedStyle(el)"
        "Snippet_OrphanedInputs" -- "calls" --> "document.querySelectorAll('input, select, textarea')"
    end
```
Sources: [skills/a11y-debugging/references/a11y-snippets.md:5-91](), [skills/a11y-debugging/SKILL.md:56-85]()

*   **Find Orphaned Form Inputs**: Scans `input`, `select`, and `textarea` elements lacking associated labels [skills/a11y-debugging/references/a11y-snippets.md:5-24]().
*   **Measure Tap Target**: Evaluates bounding box dimensions (`width` and `height` via `getBoundingClientRect()`) to verify 48x48px minimums [skills/a11y-debugging/references/a11y-snippets.md:26-35]().
*   **Check Color Contrast**: Calculates relative luminance from `window.getComputedStyle(el)` against WCAG standards [skills/a11y-debugging/references/a11y-snippets.md:37-72]().
*   **Global Page Checks**: Verifies document `lang`, `title`, and `viewport` meta tags [skills/a11y-debugging/references/a11y-snippets.md:75-92]().

Sources: [skills/a11y-debugging/SKILL.md:56-85](), [skills/a11y-debugging/references/a11y-snippets.md:5-92]()

---

## 2. Largest Contentful Paint (LCP) Optimization Skill (`debug-optimize-lcp`)

The LCP skill guides debugging and optimizing Largest Contentful Paint, a Core Web Vital that measures when a page's main content becomes visible in the viewport [skills/debug-optimize-lcp/SKILL.md:3-8]().

*   **Good**: $\le 2.5$ seconds [skills/debug-optimize-lcp/SKILL.md:10-10]()
*   **Needs Improvement**: $2.5\text{--}4.0$ seconds [skills/debug-optimize-lcp/SKILL.md:11-11]()
*   **Poor**: $> 4.0$ seconds [skills/debug-optimize-lcp/SKILL.md:12-12]()

Sources: [skills/debug-optimize-lcp/SKILL.md:3-14]()

### 2.1 LCP Subparts Breakdown

Every page's LCP breaks down into four sequential subparts with no gaps or overlaps [skills/debug-optimize-lcp/SKILL.md:16-18](), as defined in `skills/debug-optimize-lcp/references/lcp-breakdown.md` [skills/debug-optimize-lcp/references/lcp-breakdown.md:1-15]():

| Subpart | Optimal % of LCP | Description |
| :--- | :--- | :--- |
| **Time to First Byte (TTFB)** | ~40% | Navigation start to first byte of HTML received [skills/debug-optimize-lcp/SKILL.md:22-22]() |
| **Resource load delay** | <10% | TTFB to browser starting the LCP resource load [skills/debug-optimize-lcp/SKILL.md:23-23]() |
| **Resource load duration** | ~40% | Time required to download the LCP resource [skills/debug-optimize-lcp/SKILL.md:24-24]() |
| **Element render delay** | <10% | LCP resource downloaded to LCP element fully rendered [skills/debug-optimize-lcp/SKILL.md:25-25]() |

Sources: [skills/debug-optimize-lcp/SKILL.md:16-26](), [skills/debug-optimize-lcp/references/lcp-breakdown.md:1-15]()

### 2.2 Elements and Size Criteria

As outlined in `skills/debug-optimize-lcp/references/elements-and-size.md`, considered LCP elements include `<img>` elements, `<image>` inside SVG, `<video>` poster/first frame, elements with CSS background images, and block-level elements containing text nodes [skills/debug-optimize-lcp/references/elements-and-size.md:3-12](). Chromium heuristics exclude opacity 0 elements, full-viewport background wrappers, and low-entropy placeholder images [skills/debug-optimize-lcp/references/elements-and-size.md:15-20]().

Sources: [skills/debug-optimize-lcp/references/elements-and-size.md:1-27]()

### 2.3 Debugging Workflow

```mermaid
graph TD
    "Agent" -- "navigate_page" --> "Target_URL"
    "Agent" -- "performance_start_trace(reload: true)" --> "Trace_Engine"
    "Trace_Engine" -- "captures trace & insights" --> "Insight_Set_IDs"
    "Agent" -- "performance_analyze_insight" --> "LCPBreakdown_DocumentLatency_RenderBlocking"
    "Agent" -- "evaluate_script(LCP Snippet)" --> "LCP_Element_Details"
    "Agent" -- "list_network_requests / get_network_request" --> "Network_Waterfall"
```
Sources: [skills/debug-optimize-lcp/SKILL.md:35-76]()

1.  **Record Performance Trace**: Call `performance_start_trace` with `pageId`, `reload: true`, and `autoStop: true` [skills/debug-optimize-lcp/SKILL.md:37-41]().
2.  **Analyze LCP Insights**: Use `performance_analyze_insight` with insight set IDs to inspect `LCPBreakdown`, `DocumentLatency`, `RenderBlocking`, and `LCPDiscovery` [skills/debug-optimize-lcp/SKILL.md:46-53]().
3.  **Identify LCP Element**: Execute `evaluate_script` using the **"Identify LCP Element" snippet** from `references/lcp-snippets.md` to retrieve tag, ID, resource URL, and timing data [skills/debug-optimize-lcp/SKILL.md:55-59](), [skills/debug-optimize-lcp/references/lcp-snippets.md:5-28]().
4.  **Check Network Waterfall**: Inspect resource start times and durations via `list_network_requests` (filtered by `resourceTypes`) and `get_network_request` [skills/debug-optimize-lcp/SKILL.md:61-66]().
5.  **Audit DOM Issues**: Run the **"Audit Common Issues" snippet** (`skills/debug-optimize-lcp/references/lcp-snippets.md`) to detect lazy-loaded viewport images, missing `fetchpriority="high"`, or render-blocking scripts in `<head>` [skills/debug-optimize-lcp/SKILL.md:73-75](), [skills/debug-optimize-lcp/references/lcp-snippets.md:30-78]().

Sources: [skills/debug-optimize-lcp/SKILL.md:33-78](), [skills/debug-optimize-lcp/references/lcp-snippets.md:1-79]()

### 2.4 Optimization Strategies

According to `skills/debug-optimize-lcp/references/optimization-strategies.md`:
*   **Eliminate Resource Load Delay**: Ensure LCP images are discoverable in initial HTML, avoid `loading="lazy"` on hero images, and apply `fetchpriority="high"` and `<link rel="preload">` [skills/debug-optimize-lcp/references/optimization-strategies.md:3-11]().
*   **Eliminate Element Render Delay**: Inline critical CSS, defer non-critical CSS/JS, and break up long tasks blocking the main thread [skills/debug-optimize-lcp/references/optimization-strategies.md:13-20]().
*   **Reduce Resource Load Duration**: Serve optimized dimensions, modern formats (AVIF, WebP), and utilize CDNs with proper caching [skills/debug-optimize-lcp/references/optimization-strategies.md:22-29]().
*   **Reduce TTFB**: Minimize redirects, cache HTML at the edge, and ensure bfcache eligibility [skills/debug-optimize-lcp/references/optimization-strategies.md:31-38]().

Sources: [skills/debug-optimize-lcp/SKILL.md:77-115](), [skills/debug-optimize-lcp/references/optimization-strategies.md:1-38]()

---

# Page: Memory Leak Debugging Skill

# Memory Leak Debugging Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/memory-leak-debugging/SKILL.md](skills/memory-leak-debugging/SKILL.md)
- [skills/memory-leak-debugging/references/common-leaks.md](skills/memory-leak-debugging/references/common-leaks.md)
- [src/processors/HeapSnapshotManager.ts](src/processors/HeapSnapshotManager.ts)
- [tests/processors/HeapSnapshotManager.test.ts](tests/processors/HeapSnapshotManager.test.ts)

</details>



This page documents the workflow, tools, and programmatic architecture for diagnosing and resolving memory leaks in JavaScript and Node.js applications using the `chrome-devtools-mcp` server. It details the heap snapshot capture workflow, `HeapSnapshotManager` implementation [src/processors/HeapSnapshotManager.ts:57-465](), memlab and categorized filter analysis, common leak patterns reference [skills/memory-leak-debugging/references/common-leaks.md:1-33](), and fallback comparison scripts.

---

## 1. Prerequisites and Core Principles

Advanced memory debugging tools (`compare_heapsnapshots`, `get_heapsnapshot_details`, etc.) require the server to be started with the `--memoryDebugging` flag [skills/memory-leak-debugging/SKILL.md:12]. 

- **Prefer MCP memory tools:** Do NOT attempt to read raw `.heapsnapshot` files directly, as they are extremely large and will exhaust token limits [skills/memory-leak-debugging/SKILL.md:16]. Use the Chrome DevTools MCP heap snapshot tools to summarize, compare, and inspect snapshots.
- **Isolate the Leak:** Determine whether the leak resides in the browser client-side or in a Node.js server-side environment [skills/memory-leak-debugging/SKILL.md:17].
- **Common Culprits:** Check for detached DOM nodes, unhandled closures, global variables, uncleared event listeners, and unbounded growth in caches [skills/memory-leak-debugging/SKILL.md:18, skills/memory-leak-debugging/references/common-leaks.md:1-34]. *Note: Detached DOM nodes are sometimes intentional caches; always confirm with the user before modifying code [skills/memory-leak-debugging/references/common-leaks.md:15].*
- **Close Loaded Snapshots:** Heap snapshots consume significant memory. Always invoke `close_heapsnapshot` after completing an investigation to release memory held by the MCP server [skills/memory-leak-debugging/SKILL.md:19].

Sources:
- [skills/memory-leak-debugging/SKILL.md:10-20]()
- [skills/memory-leak-debugging/references/common-leaks.md:1-33]()

---

## 2. Capturing Heap Snapshots

The `take_heapsnapshot` tool captures a heap snapshot of the currently selected page via Puppeteer's underlying DevTools protocol binding [src/tools/memory.ts:23-52]().

### Tool Implementation and Workflow

The tool is defined as `takeHeapSnapshot` and belongs to the `MEMORY` category [src/tools/memory.ts:23-52]().

```typescript
// Example parameter validation & handler behavior in src/tools/memory.ts
await takeHeapSnapshot.handler(
  {params: {filePath: '/path/to/snapshot.heapsnapshot'}, page: context.getSelectedMcpPage()},
  response,
  context,
);
```

To effectively isolate leaks, follow the multi-state capture workflow [skills/memory-leak-debugging/SKILL.md:23-31]():
1. **Baseline Snapshot:** Capture a snapshot prior to executing user interactions.
2. **Amplify the Leak:** Repeat target user interactions 10 times to magnify object accumulation [skills/memory-leak-debugging/SKILL.md:29].
3. **Target Snapshot:** Capture a snapshot immediately following the repeated actions.
4. **Final Snapshot:** Capture a snapshot after reverting the page state to verify whether memory returns to baseline [skills/memory-leak-debugging/SKILL.md:30].

### Diagram: Heap Capture Natural Language to Code Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        "CaptureBaseline"
        "AmplifyInteractions"
        "TakeTargetSnapshot"
        "RevertState"
    end

    subgraph "CodeEntitySpace"
        TC["take_heapsnapshot"] -- "invokes" --> Pptr["pptrPage.captureHeapSnapshot"]
        Mgr["HeapSnapshotManager.getSnapshot"] -- "caches" --> Disk["FileSystem"]
    end

    "CaptureBaseline" -.-> TC
        "AmplifyInteractions" -.-> TC
    "TakeTargetSnapshot" -.-> TC
    "RevertState" -.-> TC
    TC -.-> Pptr
```

Sources:
- [src/tools/memory.ts:23-52]()
- [skills/memory-leak-debugging/SKILL.md:23-31]()

---

## 3. Snapshot Processing Architecture (`HeapSnapshotManager`)

The `HeapSnapshotManager` class [src/processors/HeapSnapshotManager.ts:57-465]() manages loading, caching, filtering, and diffing `.heapsnapshot` and `.heaptimeline` files using DevTools worker proxies [src/processors/HeapSnapshotManager.ts:60-68]().

### Key Methods in `HeapSnapshotManager`
* `getSnapshot(filePath)`: Validates extensions (`.heapsnapshot`, `.heaptimeline`) [src/processors/HeapSnapshotManager.ts:51-77](), resolves absolute paths [src/processors/HeapSnapshotManager.ts:78](), and loads the proxy worker [src/processors/HeapSnapshotManager.ts:85]().
* `getAggregates(filePath, filterName, objectId)`: Computes aggregated class metrics and attaches stable IDs using `stableIdSymbol` [src/processors/HeapSnapshotManager.ts:127-153]().
* `getClassDiffs(basePath, targetPath)`: Computes class-level additions, deletions, and size deltas between two snapshot files [src/processors/HeapSnapshotManager.ts:303-333]().
* `getDetailedClassDiff(basePath, targetPath, classIndex)`: Retrieves specific instance IDs and self sizes added or deleted for a specific class index [src/processors/HeapSnapshotManager.ts:335-375]().

### Diagram: Heap Snapshot Processing Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "CompareSnapshots"
        "InspectClassAggregates"
        "QueryRetainers"
    end

    subgraph "CodeEntitySpace"
        HSM["HeapSnapshotManager"] -- "loads" --> Proxy["HeapSnapshotWorkerProxy"]
        HSM --> Agg["getAggregates()"]
        HSM --> Diff["getClassDiffs()"]
        HSM --> Details["getDetailedClassDiff()"]
    end

    "CompareSnapshots" -.-> Diff
    "InspectClassAggregates" -.-> Agg
    "QueryRetainers" -.-> HSM
```

Sources:
- [src/processors/HeapSnapshotManager.ts:57-465]()
- [tests/processors/HeapSnapshotManager.test.ts:1-194]()

---

## 4. Memlab Analysis and Categorized Filters

For complex memory diagnostics, `memlab` integration or built-in categorized filters can be utilized.

### Memlab CLI Command
```bash
npx memlab find-leaks --baseline <path-to-baseline> --target <path-to-target> --final <path-to-final>
```

### Built-in Categorized Filters
The MCP memory tools support `filterName` parameters [src/processors/HeapSnapshotManager.ts:105-125]() mapped to common leak topologies [skills/memory-leak-debugging/SKILL.md:54-58]():
* `objectsRetainedByDetachedDomNodes`: Identifies detached DOM elements remaining in memory [skills/memory-leak-debugging/SKILL.md:55].
* `objectsRetainedByEventHandlers`: Identifies objects retained by unremoved event listeners [skills/memory-leak-debugging/SKILL.md:56].
* `objectsRetainedByContexts`: Identifies objects trapped in closures or execution contexts [skills/memory-leak-debugging/SKILL.md:57].
* `objectsRetainedByConsole`: Identifies objects retained by console logging history [skills/memory-leak-debugging/SKILL.md:58].

Sources:
- [skills/memory-leak-debugging/SKILL.md:50-58]()
- [src/processors/HeapSnapshotManager.ts:105-125]()

---

## 5. Common Memory Leak Patterns Reference

When analyzing retainers or dominator chains, look for these common codebase patterns [skills/memory-leak-debugging/references/common-leaks.md:1-33]():

1. **Uncleared Event Listeners:** Listeners attached to global objects (`window`, `document`) prevent garbage collection of closure-referenced objects. **Fix:** Always call `removeEventListener` on unmount [skills/memory-leak-debugging/references/common-leaks.md:5-10].
2. **Detached DOM Nodes:** Nodes removed from the document tree but referenced by variables. **Fix:** Signal detached nodes to the user and **ask before nulling references**, as they may be intentional caches [skills/memory-leak-debugging/references/common-leaks.md:11-16].
3. **Unintentional Global Variables:** Variables declared without `var`, `let`, or `const` (or attached explicitly to `window`) [skills/memory-leak-debugging/references/common-leaks.md:17-22].
4. **Closures:** Inner functions keeping large outer scope objects alive. **Fix:** Nullify unneeded references or refactor scope [skills/memory-leak-debugging/references/common-leaks.md:23-28].
5. **Unbounded Caches or Arrays:** Growing collections without eviction policies. **Fix:** Use LRU caches or `WeakMap`/`WeakSet` [skills/memory-leak-debugging/references/common-leaks.md:29-34].

Sources:
- [skills/memory-leak-debugging/references/common-leaks.md:1-33]()

---

## 6. Fallback Comparison Scripts

In environments lacking `memlab` or `--memoryDebugging`, file comparison can be performed via standalone scripts:

```bash
node skills/memory-leak-debugging/references/compare_snapshots.js <baseline.heapsnapshot> <target.heapsnapshot>
```

### Diagram: Fallback Script Execution Flow

```mermaid
graph TD
    subgraph "CLIInterface"
        ARGV["process.argv"] --> File1["BaselineSnapshot"]
        ARGV --> File2["TargetSnapshot"]
    end

    subgraph "FallbackLogic"
        File1 & File2 --> Read["fs.readFileSync"]
        Read --> Parse["JSON.parse"]
        Parse --> Aggregate["GroupNodesByTypeAndName"]
        Aggregate --> Delta["CalculateDeltaSizes"]
        Delta --> Output["PrintTopGrowthClasses"]
    end
```

Sources:
- [skills/memory-leak-debugging/SKILL.md:1-58]()
- [tests/processors/HeapSnapshotManager.test.ts:50-77]()

---

# Page: Troubleshooting and Cookie Debugging Skills

# Troubleshooting and Cookie Debugging Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [scripts/eval_scenarios/cookie_banner_conformance_test.ts](scripts/eval_scenarios/cookie_banner_conformance_test.ts)
- [scripts/eval_scenarios/cookie_debugging_test.ts](scripts/eval_scenarios/cookie_debugging_test.ts)
- [scripts/eval_scenarios/cookie_httponly_trigger_test.ts](scripts/eval_scenarios/cookie_httponly_trigger_test.ts)
- [scripts/eval_scenarios/cookie_issues_audit_test.ts](scripts/eval_scenarios/cookie_issues_audit_test.ts)
- [skills/cookie-debugging/SKILL.md](skills/cookie-debugging/SKILL.md)
- [skills/troubleshooting/SKILL.md](skills/troubleshooting/SKILL.md)

</details>



## Purpose and Scope

This page details the implementation and operational workflows of the **Troubleshooting** and **Cookie Debugging** agent skills (`skills/troubleshooting/SKILL.md` and `skills/cookie-debugging/SKILL.md`). These skills equip AI agents with structured diagnostic wizards, connection error triage procedures, cookie inspection strategies, security auditing capabilities (SameSite, CHIPS, HttpOnly), and the test scenarios used to evaluate them.

Sources: [skills/troubleshooting/SKILL.md:1-10](), [skills/cookie-debugging/SKILL.md:1-5]()

---

## Part 1: Troubleshooting Diagnostic Wizard

When an agent encounters initialization failures, tool errors like `list_pages` or `navigate_page` failing, or unexpected connection drops, it invokes the **Troubleshooting Wizard** defined in `skills/troubleshooting/SKILL.md`.

### Diagnostic Wizard Workflow

The troubleshooting sequence follows a strict heuristic hierarchy to isolate configuration, connection, and authorization problems:

1. **Configuration Discovery**: The agent searches the workspace for MCP configuration files (`.mcp.json`, `gemini-extension.json`, `.claude/settings.json`, `.vscode/launch.json`, `.gemini/settings.json`) to detect flag typos, missing environment variables, or incorrect `--autoConnect` usage [skills/troubleshooting/SKILL.md:10-21]().
2. **Connection Error Triage**: 
   - **`Could not find DevToolsActivePort`**: Specific to `--autoConnect`. The agent verifies Chrome is running, instructs the user to enable remote debugging (`chrome://inspect/#remote-debugging`), and calls `list_pages` to verify reconnection [skills/troubleshooting/SKILL.md:26-36]().
   - **Empty Profiles**: Checks for flag typos (e.g., `--autoBronnect`) [skills/troubleshooting/SKILL.md:38-41]().
   - **Missing Tools / Read-Only Mode**: If only a read-only subset of tools (`list_pages`, `list_console_messages`, `list_network_requests`) is available, the agent recognizes that the MCP client is enforcing a read-only hint (`readOnlyHint: true`) and prompts the user to exit plan mode or adjust tool safety settings [skills/troubleshooting/SKILL.md:43-49]().
   - **Missing Extension Tools**: Verifies the presence of `--categoryExtensions` and ensures Chrome 149+ is launching locally rather than attaching to an existing instance [skills/troubleshooting/SKILL.md:51-56]().
3. **Known Issues & Documentation**: Cross-references errors with sandboxing restrictions (macOS Seatbelt, Linux containers), WSL requirements, and startup timeouts [skills/troubleshooting/SKILL.md:68-75]().
4. **Diagnostic Execution**: Runs verification commands such as `npx chrome-devtools-mcp@latest --help` or verbose logging via `NODE_DEBUG=*` [skills/troubleshooting/SKILL.md:89-93]().

Sources: [skills/troubleshooting/SKILL.md:6-97]()

### Troubleshooting Flow Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Connection failed or tool error encountered'"]
    end

    subgraph "Code Entity Space"
        WIZ["skills/troubleshooting/SKILL.md"]
        CFG["Config Search (.mcp.json, gemini-extension.json)"]
        TRIA["Error Triage (DevToolsActivePort, ReadOnly)"]
        DIAG["Diagnostic Exec (npx chrome-devtools-mcp --help)"]
        LOG["Verbose Logs (NODE_DEBUG=*)"]
    end

    NL --> WIZ
    WIZ --> CFG
    CFG --> TRIA
    TRIA --> DIAG
    DIAG --> LOG
```
Sources: [skills/troubleshooting/SKILL.md:6-97]()

---

## Part 2: Cookie Debugging Core Concepts

The **Cookie Debugging** skill (`skills/cookie-debugging/SKILL.md`) governs how agents interact with session state, authentication tokens, and compliance rules.

### HttpOnly vs. Client-Side Storage

Cookies are partitioned by script accessibility:
* **Client-Side Cookies**: Read/write via `document.cookie` or the modern `cookieStore` asynchronous API [skills/cookie-debugging/SKILL.md:11-13]().
* **HttpOnly Cookies**: Inaccessible to JavaScript to mitigate XSS exposure. They are automatically attached by the browser to outgoing HTTP request headers (`Cookie`) and set via response headers (`Set-Cookie`) [skills/cookie-debugging/SKILL.md:11-16]().

### Session Strategy: Live Tab vs. Isolated Context

To prevent test cross-contamination, agents choose between two session environments:
* **Live Tab**: Operates on an existing active page (`pageId` from `list_pages`) for diagnosing live 401/403 errors [skills/cookie-debugging/SKILL.md:22-25]().
* **Clean-Slate (`isolatedContext`)**: Spawns a dedicated browser context via `new_page` with an `isolatedContext` identifier to test cookie consent banners or zero-cookie guarantees [skills/cookie-debugging/SKILL.md:25-27]().

Sources: [skills/cookie-debugging/SKILL.md:8-39]()

---

## Part 3: Technical Data Flow for Cookie and Troubleshooting Actions

The following diagram bridges natural language debugging intent to underlying code entities across tool handlers and browser APIs.

**Cookie and Troubleshooting Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Audit cookie banner and check auth headers'"]
    end

    subgraph "Code Entity Space"
        MCP["McpServer (src/index.ts)"]
        PAGES["newPage (src/tools/pages.ts)"]
        NET["list_network_requests / get_network_request (src/tools/network.ts)"]
        EVAL["evaluate_script (src/tools/scripting.ts)"]
        CON["list_console_messages (src/tools/console.ts)"]
        
        subgraph "Browser Layer"
            BC["BrowserContext (isolatedContext)"]
            CS["cookieStore API"]
            RH["Request/Response Headers"]
            ISS["DevTools Issues Domain"]
        end
    end

    NL --> MCP
    MCP --> PAGES
    MCP --> NET
    MCP --> EVAL
    MCP --> CON

    PAGES -- "isolatedContext" --> BC
    NET -- "reqid" --> RH
    EVAL -- "cookieStore.getAll()" --> CS
    CON -- "types: ['issue']" --> ISS
```
Sources: [skills/cookie-debugging/SKILL.md:8-89](), [src/tools/pages.ts:116-134]()

---

## Part 4: Workflow Patterns and Evaluation Scenarios

The framework includes dedicated automated evaluation scenarios (`scripts/eval_scenarios/`) to test agent execution against specific troubleshooting and cookie debugging tasks.

### 1. Diagnosing Authentication Failures (401/403)
* **Workflow**: Agents call `list_network_requests` with `includePreservedRequests: true`, locate the failing request, call `get_network_request` to inspect the outgoing `Cookie` header, and trace `Set-Cookie` headers for path, domain, Secure, or SameSite mismatches [skills/cookie-debugging/SKILL.md:44-64]().
* **Evaluation Scenario**: `scripts/eval_scenarios/cookie_debugging_test.ts` validates that the agent navigates to the target, calls `list_network_requests`, and invokes `get_network_request` to inspect headers [scripts/eval_scenarios/cookie_debugging_test.ts:11-40]().

Sources: [skills/cookie-debugging/SKILL.md:44-64](), [scripts/eval_scenarios/cookie_debugging_test.ts:11-40]()

### 2. Cookie Consent Banner & Conformance Testing
* **Workflow**: Agents open an isolated context (`new_page` with `isolatedContext`), record baseline cookies via `cookieStore.getAll()`, take a visual/accessibility snapshot (`take_snapshot`), click the "Decline" or "Reject All" button (`click`), and verify cookie differences [skills/cookie-debugging/SKILL.md:65-88]().
* **Evaluation Scenario**: `scripts/eval_scenarios/cookie_banner_conformance_test.ts` verifies that `new_page` receives the correct `isolatedContext` argument, that `take_snapshot` is called, and that `click` correctly references a valid element `uid` [scripts/eval_scenarios/cookie_banner_conformance_test.ts:11-52]().

Sources: [skills/cookie-debugging/SKILL.md:65-88](), [scripts/eval_scenarios/cookie_banner_conformance_test.ts:11-52]()

### 3. HttpOnly Session Trigger Inspection
* **Workflow**: When inspecting session state where cookies are `HttpOnly`, client-side storage inspection is insufficient. Agents reload or trigger fetches and inspect active request headers [skills/cookie-debugging/SKILL.md:11-17]().
* **Evaluation Scenario**: `scripts/eval_scenarios/cookie_httponly_trigger_test.ts` prompts the agent to reload the page and inspect network request headers using `get_network_request` [scripts/eval_scenarios/cookie_httponly_trigger_test.ts:11-30]().

Sources: [skills/cookie-debugging/SKILL.md:11-17](), [scripts/eval_scenarios/cookie_httponly_trigger_test.ts:11-30]()

### 4. SameSite and CHIPS Policy Auditing
* **Workflow**: Agents query the DevTools console issues domain to surface cookie policy warnings and partition violations [skills/cookie-debugging/SKILL.md:76-77]().
* **Evaluation Scenario**: `scripts/eval_scenarios/cookie_issues_audit_test.ts` validates that the agent calls `list_console_messages` with `types: ['issue']` after navigation [scripts/eval_scenarios/cookie_issues_audit_test.ts:11-30]().

Sources: [skills/cookie-debugging/SKILL.md:76-77](), [scripts/eval_scenarios/cookie_issues_audit_test.ts:11-30]()

---

## Part 5: Edge Cases and Limitations

### CookieStore Security Contexts
The modern `cookieStore` API is restricted to Secure Contexts (HTTPS or `localhost`). If `evaluate_script` returns `undefined` or throws on `cookieStore`, agents must fall back to inspecting network request headers via `get_network_request` [skills/cookie-debugging/SKILL.md:11-15]().

### HttpOnly Deletion Failure
Attempting to clear an `HttpOnly` cookie via client-side JavaScript (`cookieStore.delete()` or `document.cookie`) results in a silent failure. Agents are instructed to spawn a fresh session using `new_page` with an `isolatedContext` rather than attempting programmatic deletion [skills/cookie-debugging/SKILL.md:35-39]().

Sources: [skills/cookie-debugging/SKILL.md:11-39]()

---

# Page: Glossary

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