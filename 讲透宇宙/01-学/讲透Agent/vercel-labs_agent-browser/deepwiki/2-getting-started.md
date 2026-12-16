<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-browser · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [bin/agent-browser.js](bin/agent-browser.js)
- [cli/src/install.rs](cli/src/install.rs)
- [cli/src/upgrade.rs](cli/src/upgrade.rs)
- [scripts/postinstall.js](scripts/postinstall.js)
- [test/launcher.test.mjs](test/launcher.test.mjs)

</details>



This guide walks you through installing `agent-browser`, understanding its high-level architecture, and executing your first commands. You will learn the core workflow pattern (open → snapshot → interact) and how configuration options govern runtime behavior.

For detailed installation instructions including platform-specific dependencies, system prerequisites, and the binary download pipeline via `scripts/postinstall.js`, see [Installation](#2.1). For an in-depth walkthrough of the recommended interaction pattern and skill integration, see [Quick Start](#2.2). For configuration file syntax (`agent-browser.json`), environment variables (`AGENT_BROWSER_*`), and precedence rules, see [Configuration](#2.3).

Sources: [scripts/postinstall.js:1-12](), [bin/agent-browser.js:1-15]()

---

## Installation Overview

`agent-browser` is distributed as an npm package containing a lightweight Node.js wrapper (`bin/agent-browser.js`) and platform-specific native Rust binaries downloaded automatically via `scripts/postinstall.js` [scripts/postinstall.js:4-10]().

### Installation Architecture and Code Entities

```mermaid
graph TB
    subgraph "Node_Ecosystem"
        NPX["npx_or_npm_install"] --> POSTINSTALL["scripts/postinstall.js"]
        WRAPPER["bin/agent-browser.js"] --> SPAWN["spawn_native_binary"]
    end
    
    subgraph "Native_Rust_Layer"
        POSTINSTALL -->|"downloads"| BINARY["agent-browser_Platform_Binary"]
        SPAWN --> BINARY
        BINARY --> INSTALL["cli/src/install.rs"]
    end
    
    subgraph "Browser_Management"
        INSTALL --> CHROME["Chrome_for_Testing_Cache"]
    end
```
Sources: [scripts/postinstall.js:34-52](), [bin/agent-browser.js:114-118](), [cli/src/install.rs:10-15]()

For complete installation instructions including Chromium setup via `cli/src/install.rs` and system dependencies, see [Installation](#2.1).

Sources: [cli/src/install.rs:10-99](), [scripts/postinstall.js:34-52]()

---

## Architecture: CLI, Daemon, and Browser

`agent-browser` implements a client-daemon architecture. The CLI wrapper delegates execution to a native Rust binary, which communicates with a persistent background daemon responsible for browser lifecycle control via CDP.

### System Interaction Pipeline

```mermaid
graph TB
    subgraph "Client_Side"
        CLI_WRAPPER["bin/agent-browser.js"] --> NATIVE_BIN["agent-browser_Binary"]
    end
    
    subgraph "Daemon_Layer"
        NATIVE_BIN -->|"IPC_or_TCP"| DAEMON_CORE["cli/src/daemon.rs"]
    end
    
    subgraph "Control_Plane"
        DAEMON_CORE --> CDP_CLIENT["CdpClient_WebSocket"]
        CDP_CLIENT --> CHROME_PROC["ChromeProcess"]
    end
```
Sources: [bin/agent-browser.js:114-118](), [cli/src/install.rs:17-35]()

For details on the client-daemon architecture and communication protocols, see [Architecture](#3).

Sources: [bin/agent-browser.js:114-118](), [cli/src/install.rs:17-35]()

---

## The Snapshot-Ref Workflow

The tool uses a **snapshot-ref pattern** designed for LLMs and AI agents. Instead of dealing with fragile DOM selectors, agents capture the accessibility tree with interactive element annotations (`@e1`, `@e2`), enabling deterministic interactions.

### Workflow Sequence

```mermaid
sequenceDiagram
    participant Agent as "AI_Agent"
    participant CLI as "bin/agent-browser.js"
    participant Daemon as "daemon.rs"
    participant Browser as "ChromeProcess"
    
    Agent->>CLI: "open https://example.com"
    CLI->>Daemon: "Dispatch Command"
    Daemon->>Browser: "CDP Navigation"
    CLI-->>Agent: "Success"
    
    Agent->>CLI: "snapshot -i"
    CLI->>Daemon: "Request Accessibility Tree"
    Daemon->>Browser: "CDP Accessibility Domain"
    Browser-->>Daemon: "AXTree_Node_Map"
    Daemon-->>CLI: "RefMap (@e1, @e2)"
    CLI-->>Agent: "Rendered Snapshot"
```
Sources: [bin/agent-browser.js:114-128](), [cli/src/install.rs:17-48]()

For detailed documentation on element reference lifecycle and snapshot generation, see [Quick Start](#2.2) and [Core Concepts](#4).

Sources: [bin/agent-browser.js:114-128](), [cli/src/install.rs:17-48]()

---

## Your First Session

1. **Open a Page:**
   ```bash
   agent-browser open https://example.com
   ```
2. **Take an Interactive Snapshot:**
   ```bash
   agent-browser snapshot -i
   ```
   Inspect the returned element references (e.g., `@e1`).
3. **Interact via References:**
   ```bash
   agent-browser click @e1
   ```
4. **Terminate Session:**
   ```bash
   agent-browser close
   ```

Sources: [bin/agent-browser.js:114-128](), [cli/src/install.rs:17-35]()

---

## Configuration and Environment

`agent-browser` supports layered configuration via command-line flags, environment variables prefixed with `AGENT_BROWSER_`, and configuration files like `agent-browser.json`.

| Precedence Layer | Description | Example Code / Flag |
|------------------|-------------|---------------------|
| 1 (Highest) | CLI Flags | `--headed`, `--session` |
| 2 | Environment Variables | `AGENT_BROWSER_SESSION=my-session` |
| 3 | Local Project Config | `agent-browser.json` |
| 4 (Lowest) | Global User Config | `~/.agent-browser/config.json` |

Sources: [cli/src/upgrade.rs:51-126](), [cli/src/install.rs:10-15]()

For comprehensive details on environment variable bindings, schema enforcement, and precedence rules, see [Configuration](#2.3).

Sources: [cli/src/upgrade.rs:51-126](), [cli/src/install.rs:10-15]()

---

## Next Steps

- **[Installation](#2.1)** — Detailed setup instructions, platform matrix, and postinstall hooks.
- **[Quick Start](#2.2)** — Walkthrough of basic navigation, element interaction, and skill files.
- **[Configuration](#2.3)** — Configuration schema hierarchy and `AGENT_BROWSER_*` environment options.

Sources: [scripts/postinstall.js:1-52](), [bin/agent-browser.js:1-130]()

---

