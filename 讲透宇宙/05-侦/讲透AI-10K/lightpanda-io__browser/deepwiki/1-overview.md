<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install/action.yml](.github/actions/install/action.yml)
- [.github/actions/v8-snapshot/action.yml](.github/actions/v8-snapshot/action.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [build.zig](build.zig)
- [build.zig.zon](build.zig.zon)
- [src/Config.zig](src/Config.zig)
- [src/cli.zig](src/cli.zig)
- [src/completion.zig](src/completion.zig)
- [src/help.zon](src/help.zon)
- [src/lightpanda.zig](src/lightpanda.zig)
- [src/main.zig](src/main.zig)
- [src/string.zig](src/string.zig)

</details>



Lightpanda is an open-source headless browser built from scratch in Zig for AI agents, web scraping, automation, and testing [README.md:4-9](). Unlike traditional headless browsers derived from Chromium or WebKit, Lightpanda provides a lightweight, fast JavaScript execution and Web API environment designed to optimize memory and execution speed [README.md:4-9](). It exposes standard automation interfaces such as the Chrome DevTools Protocol (CDP) [README.md:117-124](), Model Context Protocol (MCP) [src/help.zon:11](), and WebDriver BiDi [README.md:157-164]().

For installation, building, and running instructions across fetch, serve, agent, and mcp modes, see [Getting Started](#1.1). For details on application startup, process initialization, signal handling, and core state management, see [Process Startup and Application State](#1.2).

## Operational Modes

Lightpanda supports multiple operational modes managed by the configuration and CLI command router defined in `src/Config.zig` [src/Config.zig:31-77]() and `src/cli.zig` [src/cli.zig:25-50]():

- **Fetch Mode**: A CLI execution mode that loads one or more URLs and dumps the resulting document or structured output to stdout (`lp.fetch`) [README.md:105-116]().
- **Serve Mode**: Starts a WebSocket server (`lp.Server`) accepting CDP or WebDriver BiDi connections for external automation frameworks like Puppeteer and Playwright [README.md:117-164]().
- **Agent Mode**: Initiates an interactive AI agent loop (`lp.Agent`) that interprets natural language instructions and executes browser actions directly within the process [README.md:166-179]().
- **MCP Mode**: Runs a Model Context Protocol server over stdio or HTTP (`lp.mcp`) to expose browser capabilities and resources to LLM environments [src/help.zon:11]().

**Operational Modes Execution Flow**

```mermaid
graph TB
    subgraph "Natural Language Space: Entrypoint & CLI"
      EntryPoint["main entry point" / "src/main.zig"]
      CliParser["CLI argument parser" / "src/cli.zig"]
    end

    subgraph "Code Entity Space: Operational Modes"
      RunFn["run()" / "src/main.zig"]
      FetchMode["Fetch Mode" / "src/lightpanda.zig"]
      ServeMode["Serve Mode lp.Server" / "src/server/Server.zig"]
      AgentMode["Agent Mode lp.Agent" / "src/agent/Agent.zig"]
      McpMode["MCP Mode lp.mcp" / "src/mcp.zig"]
    end

    EntryPoint --> RunFn
    RunFn --> CliParser
    CliParser --> FetchMode
    CliParser --> ServeMode
    CliParser --> AgentMode
    CliParser --> McpMode
```
Sources: [src/main.zig:33-169](), [src/cli.zig:25-50](), [src/lightpanda.zig:26-81]()

## Technology Stack and Dependencies

Lightpanda relies on external C and Rust libraries declared in `build.zig.zon` [build.zig.zon:6-58]() and linked via `build.zig` [build.zig:132-137]():

| Component | Library / Entity | Version / Source | Purpose |
|-----------|------------------|------------------|---------|
| Core Language | `Zig` | `0.17.0` [build.zig.zon:5]() | System implementation language |
| JavaScript Engine | `v8` | `15.5.35.13` [build.zig.zon:8-10]() | JS execution and V8 isolate/context [src/lightpanda.zig:69]() |
| HTML Parser | `html5ever` | Rust crate [src/rust]() | DOM parsing bridge |
| HTTP Client | `curl` | `8.23.0` [build.zig.zon:34-37]() | Network request execution (`lp.HttpClient`) [src/lightpanda.zig:49]() |
| TLS & Crypto | `boringssl-zig` | Git dependency [build.zig.zon:29-32]() | Secure transport layer |
| HTTP/2 Protocol | `nghttp2` | `1.70.0` [build.zig.zon:25-28]() | Multiplexed HTTP/2 streams |
| Database | `sqlite3` | `3530200` [build.zig.zon:38-41]() | SQLite backend for storage and caches |
| CLI Editing | `isocline` | Git dependency [build.zig.zon:46-49]() | Terminal input REPL rendering |

Sources: [build.zig.zon:6-58](), [build.zig:132-137](), [src/lightpanda.zig:26-81]()

## High-Level Architecture Overview

The application architecture centers around `lp.App` [src/lightpanda.zig:28](), which initializes the global configuration, telemetry (`lp.Metrics`) [src/lightpanda.zig:81](), network stack (`lp.Network`) [src/lightpanda.zig:48](), and browser subsystem (`lp.Browser`) [src/lightpanda.zig:60]().

**High-Level Component Architecture**

```mermaid
graph TB
    subgraph "Natural Language Space: Application Core"
      AppStruct["Application State lp.App" / "src/App.zig"]
      ConfigStruct["Configuration parser Config" / "src/Config.zig"]
    end

    subgraph "Code Entity Space: Subsystems"
      BrowserSub["lp.Browser" / "src/browser/Browser.zig"]
      NetworkSub["lp.Network" / "src/network/Network.zig"]
      ServerSub["lp.Server" / "src/server/Server.zig"]
      AgentSub["lp.Agent" / "src/agent/Agent.zig"]
      ScriptSub["lp.Runtime" / "src/script/Runtime.zig"]
    end

    ConfigStruct --> AppStruct
    AppStruct --> BrowserSub
    AppStruct --> NetworkSub
    AppStruct --> ServerSub
    AppStruct --> AgentSub
    BrowserSub --> ScriptSub
```
Sources: [src/lightpanda.zig:26-81](), [src/Config.zig:31-77]()

## Related Child Pages

- [Getting Started](#1.1) — Install/build quickstart, running fetch/serve/agent/mcp modes, Nix flake and Docker usage
- [Process Startup and Application State](#1.2) — main.zig entrypoint, App state, allocators, ArenaPool, crash handler, signal handling, updater and logging bootstrap

Sources: [src/main.zig:33-169](), [src/lightpanda.zig:26-81]()

---

