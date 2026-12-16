<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · page 4 Browse Infrastructure · fetched 2026-11-19 -->

# Browse Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



The browse infrastructure is a persistent daemon system that powers the `/browse` skill. It provides sub-second latency for browser automation by maintaining a long-lived Chromium instance controlled via a high-level command API.

**Scope**: This page provides a technical overview of the system architecture and components. For in-depth documentation, see the child pages: [System Architecture](#4.1), [CLI Component](#4.2), [Server Component](#4.3), [Browser Manager](#4.4), [Command Handlers](#4.5), [Snapshot System](#4.6), [State & Persistence](#4.7), [Design Binary](#4.8), [Chrome Extension](#4.9), [iOS QA Daemon](#4.10), and [Remote Access & Pair Agent](#4.11).

## Architecture Overview

The browse infrastructure uses a **client-server architecture** where the CLI acts as a thin client talking to a persistent Bun HTTP server. The daemon manages a Playwright-controlled headless Chromium instance to execute commands efficiently.

### System Components and Data Flow

This diagram bridges the natural language concepts with their code entity implementations:

```mermaid
graph TB
    subgraph "CLI Component [browse/src/cli.ts]"
        CLI_Bin["browse CLI Binary"] --> readState["readState() from .gstack/browse.json"]
        CLI_Bin --> startServer["startServer (spawn server)"]
        CLI_Bin --> isServerHealthy["isServerHealthy (HTTP health probe)"]
        CLI_Bin --> sendCommand["sendCommand (HTTP POST)"]
    end

    subgraph "Server Component [browse/src/server.ts]"
        BunServe["Bun.serve HTTP Server"] --> buildFetchHandler["buildFetchHandler (token validation, routing)"]
        buildFetchHandler --> handleRead["handleReadCommand"]
        buildFetchHandler --> handleWrite["handleWriteCommand"]
        buildFetchHandler --> handleMeta["handleMetaCommand"]
        buildFetchHandler --> activeShutdown["activeShutdown (lifecycle management)"]
        buildFetchHandler --> initRegistry["initRegistry (token-registry.ts)"]
    end

    subgraph "Browser Manager [browse/src/browser-manager.ts]"
        BrowserManagerClass["BrowserManager Class"] --> BrowserProcess["Chromium Playwright Browser"]
        BrowserManagerClass --> tabSessionsMap["tabSessions (TabSession instances)"]
        BrowserManagerClass --> handleDisconnect["handleChromiumDisconnect (crash handling)"]
    end

    subgraph "State & Persistence"
        StateFile["State File: .gstack/browse.json"] --- DiskStorage["Disk"]
        LogFiles["Log files: .gstack/browse-{console,network,dialog}.log"] --- DiskStorage
    end

    sendCommand --> BunServe
    handleWrite --> BrowserManagerClass
    handleRead --> BrowserManagerClass
    handleMeta --> BrowserManagerClass
    BrowserProcess --> ChromiumProcess["Chromium Process"]
    ChromiumProcess --> Buffers["Console/Network/Dialog Buffers"]
    Buffers --> LogFiles
```

**Sources**:
[browse/src/server.ts:1-14]()
[browse/src/cli.ts:1-10]()
[BROWSER.md:144-162]()
[browse/src/browser-manager.ts:1-16]()
[browse/src/server.ts:101-108]()
[browse/src/server.ts:126-128]()

## Core Design Principles

### 1. Persistent Daemon Model

To eliminate the overhead of launching Chromium per command (3–5 seconds), gstack employs a long-lived Chromium daemon managed by Bun.

- **Sub-second Latency**: Subsequent commands after startup take ~100-200ms on average [BROWSER.md:7-7]().
- **State Persistence**: Cookies, localStorage, and open tabs persist across commands and sessions [browse/src/server.ts:10-14](), [BROWSER.md:62-62]().
- **Lifecycle Management**: The daemon auto-starts when the first command is issued and shuts down after an idle timeout (`BROWSE_IDLE_TIMEOUT`, default 30 minutes) [browse/src/server.ts:8-8](). The CLI component handles the `startServer` logic, including health checks and version mismatch detection [browse/src/cli.ts:2-7]().

This model enables fast, interactive browser automation tightly coupled with Claude Code agents.

For implementation details, see [System Architecture](#4.1).

**Sources**:
[browse/src/server.ts:1-14]()
[browse/src/cli.ts:2-7]()
[BROWSER.md:76-84]()

### 2. Ref-Based Element Selection (Snapshot System)

Rather than relying on brittle CSS selectors, the system uses a robust ref-based approach:

- **Accessibility Tree Parsing**: The `snapshot` command triggers Playwright's `ariaSnapshot()` to extract the accessibility tree from the page [browse/src/snapshot.ts:5-11]().
- **Stable Refs**: Elements receive sequential refs like `@e1`, `@e2`, allowing commands like `click @e3` to precisely identify elements [browse/src/snapshot.ts:6-7]() and [browse/src/browser-manager.ts:23-23]().
- **Locator Mapping**: Each `TabSession` stores a map from refs to Playwright Locators, enabling interaction by ref rather than selectors [browse/src/browser-manager.ts:23-23]().
- **Snapshot Flags**: Various flags support filtering (e.g., `-i` for interactive elements), scoping, and annotated screenshots [browse/src/snapshot.ts:36-72]().

This system makes writing automation robust, reproducible, and auditable.

For details, see [Snapshot System](#4.6).

**Sources**:
[browse/src/snapshot.ts:5-11]()
[browse/src/browser-manager.ts:23-23]()
[browse/src/server.ts:29-29]()
[BROWSER.md:49-50]()

### 3. Security and Isolation

The infrastructure enforces strong sandboxing and scoped access:

- **Bearer Token Authentication**: All client commands require bearer tokens validated via a token registry, initialized by `initRegistry` [browse/src/server.ts:32-37](), [browse/src/server.ts:126-128]().
- **Sanitization**: Outputs pass through `stripLoneSurrogates` to strip lone UTF-16 surrogates that cause JSON parsing errors downstream (notably for Anthropic APIs) [browse/src/server.ts:78-95]().
- **File Path Validation**: File writes and reads are restricted to `SAFE_DIRECTORIES` to prevent unauthorized file system access [browse/src/meta-commands.ts:13-13](), [browse/src/read-commands.ts:16-16](), [browse/src/write-commands.ts:13-13]().
- **Multi-Workspace Isolation**: Projects use distinct state files and ports for daemon instances, enabling concurrent isolated sessions [browse/src/server.ts:11-13]().

These measures protect users from data leakage, unauthorized writes, and injection attacks.

For details, see [State & Persistence](#4.7).

**Sources**:
[browse/src/server.ts:78-95]()
[browse/src/meta-commands.ts:13-13]()
[browse/src/read-commands.ts:16-16]()
[browse/src/write-commands.ts:13-13]()
[browse/src/server.ts:11-13]()
[browse/src/server.ts:32-37]()
[browse/src/server.ts:126-128]()

## Component Overview

| Component | Primary Files | Role |
|---|---|---|
| **CLI Component** | `browse/src/cli.ts` | Thin client; manages daemon lifecycle, dispatches commands over HTTP. |
| **Server Component** | `browse/src/server.ts` | Bun HTTP server; handles auth, routes commands, manages logs & shutdown |
| **Browser Manager** | `browse/src/browser-manager.ts` | Controls Playwright lifecycle, contexts, pages, tabs, and sessions. |
| **Command Handlers** | `browse/src/read-commands.ts`, `write-commands.ts`, `meta-commands.ts` | Implements the logic for all reading, writing, and meta commands (~70+). |
| **Snapshot System** | `browse/src/snapshot.ts` | Accessibility-based ref assignment, returning structured snapshots. |
| **State & Persistence** | `browse/src/buffers.ts`, `browse/src/config.ts` | Manages circular buffers for console, network, and dialog capture; persists state files. |
| **Design Binary** | Handled via `$D` design binary | AI-powered UI mockups and design workflows. |
| **Chrome Extension** | Browser extension enabling headed mode side panel UI | Renders overlays, activity feeds, sidebar integration for headed mode. |
| **iOS QA Daemon** | Mac-side UX and USB tunnel for real device bridge | Connects AI agents to real iOS devices over USB CoreDevice tunnels. |
| **Remote Access & Pair Agent** | `browse/src/server.ts`, `browse/src/cli.ts`, `browse/src/token-registry.ts` | Manages secure remote access via tunnels and the `/pair-agent` workflow. |

**Sources**:
[browse/src/server.ts:15-31]()
[browse/src/commands.ts:22-22]()
[browse/src/browser-manager.ts:1-16]()
[browse/src/server.ts:32-37]()
[browse/src/cli.ts:24-24]()

## Command Execution Flow

This sequence diagram illustrates a typical `/browse` command, e.g., `click @e3`, flowing through the system components:

```mermaid
sequenceDiagram
    participant Claude as "Claude (User / Bash Tool)"
    participant CLI as "browse CLI (browse/src/cli.ts)"
    participant Server as "Bun Server (browse/src/server.ts)"
    participant BM as "BrowserManager (browse/src/browser-manager.ts)"
    participant Chromium as "Playwright / Chromium"

    Claude->>CLI: spawn "browse click @e3"
    CLI->>CLI: readState() (.gstack/browse.json)
    CLI->>CLI: ensureServer() (starts server if needed, health checks)
    CLI->>Server: POST /command (with Auth Token)
    Server->>Server: buildFetchHandler (validates token via validateScopedToken)
    Server->>Server: Dispatches to handleWriteCommand (for 'click')
    Server->>BM: getActiveSession()
    BM-->>Server: TabSession
    Server->>Chromium: execute click via Playwright API
    Chromium-->>Server: success response
    Server-->>CLI: 200 OK "Clicked @e3"
    CLI-->>Claude: stdout "Clicked @e3"
```

This flow reflects the thin client → persistent server model optimized for responsiveness and scalable multi-agent control.

**Sources**:
[browse/src/cli.ts:1-10]()
[browse/src/server.ts:15-22]()
[browse/src/server.ts:101-108]()
[browse/src/server.ts:32-37]()
[browse/src/write-commands.ts:132-137]()
[BROWSER.md:144-162]()

---

### Next Steps

- Understand the daemon internals and lifecycle in the [System Architecture](#4.1).
- Explore command categories in detail via [Command Handlers](#4.5).
- Learn about accessibility-based refs in [Snapshot System](#4.6).
- Delve into long-term state, logs, and persistence in [State & Persistence](#4.7).
- See advanced UI workflows with the [Design Binary](#4.8).
- Integrate headed mode with the [Chrome Extension](#4.9).
- For iOS device automation details, see [iOS QA Daemon](#4.10).
- Discover how remote access and agent pairing work in [Remote Access & Pair Agent](#4.11).

**Sources Summary**:
[browse/src/server.ts]()
[browse/src/browser-manager.ts]()
[browse/src/cli.ts]()
[BROWSER.md]()
[browse/src/snapshot.ts]()
[browse/src/meta-commands.ts]()
[browse/src/commands.ts]()
[browse/src/read-commands.ts]()
[browse/src/write-commands.ts]()
[browse/src/token-registry.ts]()

---

