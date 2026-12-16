<!-- source: DeepWiki mcp.deepwiki.com · repo brightdata/cli · page 6 Scraping Browser · fetched 2026-11-17 -->

# Scraping Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/banner.gif](assets/banner.gif)
- [src/browser/daemon.ts](src/browser/daemon.ts)
- [src/browser/screenshot.ts](src/browser/screenshot.ts)
- [src/commands/browser.ts](src/commands/browser.ts)

</details>



The Scraping Browser subsystem enables the Bright Data CLI to control a real, remote browser instance via the Chrome DevTools Protocol (CDP). Unlike standard scraping which relies on static HTML extraction, this system allows for full JavaScript execution, complex user interactions (clicking, typing, scrolling), and stateful session management.

The architecture is built on a **daemon-client model** where a background process manages the browser lifecycle and CDP connection, while the CLI communicates with it over a specialized IPC protocol.

### System Architecture

The Scraping Browser operates through three distinct layers: the CLI command surface, the IPC transport, and the Browser Daemon.

Browser Automation Flow:
```mermaid
graph TD
    subgraph "User Space"
        CLI["CLI (brightdata browser)"]
    end

    subgraph "Daemon Space"
        Daemon["BrowserDaemon (src/browser/daemon.ts)"]
        Playwright["Playwright (chromium.connectOverCDP)"]
        Interaction["Interaction Handlers (src/browser/interaction.ts)"]
        Snapshot["Snapshot Engine (src/browser/snapshot.ts)"]
    end

    subgraph "Bright Data Infrastructure"
        CDP["Remote Browser (CDP Endpoint)"]
    end

    CLI -- "Daemon_request (IPC)" --> Daemon
    Daemon -- "Action Router" --> Interaction
    Daemon -- "Action Router" --> Snapshot
    Daemon -- "CDP Protocol" --> Playwright
    Playwright -- "WebSocket" --> CDP
    Daemon -- "Daemon_response (IPC)" --> CLI
```

**Sources:**
- [src/browser/daemon.ts:234-245]() - `BrowserDaemon` class and transport setup.
- [src/commands/browser.ts:326-339]() - CLI to Daemon communication via `send_browser_action`.
- [src/browser/lifecycle.ts:77-105]() - Daemon spawning and connection logic.

### Core Components

#### 1. Browser Daemon Internals
The `BrowserDaemon` is a background process that maintains a persistent connection to the remote browser. It handles session keepalives, manages an idle timer to prevent resource leakage, and routes incoming IPC requests to specific Playwright actions. It tracks network history and maintains a `dom_refs` map for element interaction.

For details, see [Browser Daemon Internals](#6.1).

#### 2. IPC Protocol
The CLI and Daemon communicate using a line-delimited JSON protocol. The transport mechanism is platform-dependent: Unix domain sockets are used on macOS and Linux, while TCP loopback is used on Windows. The protocol ensures that commands like `click` or `snapshot` are executed within the correct session context.

For details, see [IPC Protocol](#6.2).

#### 3. Snapshot and Interaction System
The interaction model is "snapshot-based." Instead of requiring the user to provide complex CSS selectors for every action, the CLI can capture a semantic snapshot of the page. This snapshot maps complex DOM elements to simple reference IDs (`data-bd-ref`), allowing users to interact with the page using natural identifiers.

For details, see [Snapshot and Interaction System](#6.3).

#### 4. Browser CLI Command
The `brightdata browser` command is the primary entry point for users. It provides sub-commands for every stage of the automation lifecycle, from opening a session and navigating to a URL, to extracting cookies and closing the browser.

For details, see [browser CLI Command](#6.4).

### Code Entity Mapping

The following diagram maps high-level system operations to the specific TypeScript classes and functions that implement them.

Entity Mapping:
```mermaid
graph LR
    subgraph "CLI Entry"
        cmd["create_browser_command()"]
        act["send_browser_action()"]
    end

    subgraph "Lifecycle Management"
        ens["ensure_daemon()"]
        alive["is_daemon_alive()"]
    end

    subgraph "Daemon Logic"
        bd["BrowserDaemon class"]
        req["handle_request()"]
        idle["idle_timer"]
    end

    subgraph "Page Operations"
        snap["capture_snapshot()"]
        click["handle_click()"]
        shot["take_screenshot()"]
    end

    cmd --> act
    act --> ens
    ens --> alive
    alive --> bd
    bd --> req
    req --> snap
    req --> click
    req --> shot
```

**Sources:**
- [src/commands/browser.ts:553-650]() - Definition of `create_browser_command`.
- [src/browser/daemon.ts:405-465]() - The `handle_request` router in `BrowserDaemon`.
- [src/browser/lifecycle.ts:77-105]() - `ensure_daemon` implementation.
- [src/browser/snapshot.ts:135-150]() - `capture_snapshot` entry point.

### Summary of Interaction Commands

| Command | Function | File |
| :--- | :--- | :--- |
| `open` | `ensure_connected` | [src/browser/connection.ts:31-60]() |
| `click` | `handle_click` | [src/browser/interaction.ts:60-80]() |
| `type` | `handle_type` | [src/browser/interaction.ts:100-120]() |
| `snapshot` | `capture_snapshot` | [src/browser/snapshot.ts:135-150]() |
| `screenshot` | `take_screenshot` | [src/browser/screenshot.ts:42-60]() |
| `network` | `state.requests` | [src/browser/daemon.ts:446-455]() |

**Sources:**
- [src/browser/daemon.ts:405-465]() - `handle_request` action mapping.
- [src/commands/browser.ts:655-1000]() - CLI sub-command handlers.

---

