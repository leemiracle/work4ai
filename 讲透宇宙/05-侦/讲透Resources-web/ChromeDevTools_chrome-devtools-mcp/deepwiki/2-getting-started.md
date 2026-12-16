<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · page 2 Getting Started · fetched 2026-11-16 -->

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

