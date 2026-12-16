# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [cli/src/output.rs](cli/src/output.rs)
- [package.json](package.json)
- [skill-data/core/SKILL.md](skill-data/core/SKILL.md)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



## Purpose and Scope

`agent-browser` is a high-performance browser automation CLI designed specifically for AI agents. It provides a deterministic, ref-based interaction model that eliminates the brittleness of traditional CSS selectors, making it ideal for LLM-driven web navigation, data extraction, and automated testing [package.json:2-4](), [README.md:3-4]().

The tool bridges the gap between high-level AI reasoning and low-level browser control by providing a persistent background daemon that maintains browser state across multiple CLI invocations. This architecture significantly reduces latency—cutting warm command latency to approximately 1ms—by eliminating the overhead of browser startup and context initialization for every command [README.md:77-79](), [skill-data/core/SKILL.md:59]().

Sources: [package.json:2-4](), [README.md:3-4](), [README.md:77-79](), [skill-data/core/SKILL.md:59]()

---

## What is agent-browser?

`agent-browser` is optimized for agents that need to inspect a page and act on it dynamically. Unlike standard automation tools built for human developers, it prioritizes accessibility trees and stable references over visual coordinates or complex DOM selectors [README.md:85-91](), [skill-data/core/SKILL.md:9]().

**Core Design Principles:**

| Principle | Implementation |
|-----------|----------------|
| **AI-First** | The `snapshot` command generates accessibility trees with stable element references (`@e1`, `@e2`) to minimize token usage [README.md:87](), [skill-data/core/SKILL.md:9](). |
| **Deterministic** | Interactions use these `@refs` which map directly to an internal `RefMap` generated during the last snapshot [README.md:88](), [skill-data/core/SKILL.md:22](). |
| **Performance** | A native Rust CLI connects to a persistent background daemon, optimizing warm command latency to ~1ms [README.md:3-4](), [skill-data/core/SKILL.md:59](). |
| **Safety** | Built-in domain allowlists, action policies, and CSPRNG-based content boundaries protect against malicious page content [cli/src/output.rs:8-17](), [CHANGELOG.md:33](). |

Sources: [README.md:85-91](), [cli/src/output.rs:8-17](), [CHANGELOG.md:33](), [skill-data/core/SKILL.md:9-22](), [skill-data/core/SKILL.md:59]()

---

## System Architecture

The system utilizes a client-daemon-browser architecture. The CLI acts as a lightweight frontend, while the daemon manages the browser lifecycle, maintains state (cookies, tabs), and handles element reference mapping [README.md:79](), [skill-data/core/SKILL.md:47-49]().

### Code Entity Space Mapping

The following diagram maps high-level system components to their specific implementation files and modules within the codebase.

```mermaid
graph TB
    subgraph "CLI Layer (Rust)"
        MAIN["main.rs"]
        CMDS["commands.rs"]
        FLAGS["flags.rs"]
        CONN["connection.rs"]
        OUT["output.rs"]
    end
    
    subgraph "Daemon Layer"
        ENV{{"Daemon Selection"}}
        NODEDAEMON["src/daemon.ts"]
        NATIVEDAEMON["cli/src/native/daemon.rs"]
        DASHBOARD["packages/dashboard"]
        MCP["cli/src/mcp.rs"]
    end
    
    subgraph "Browser Control"
        PLAYWRIGHT["BrowserManager"]
        CDP["CdpClient"]
        CHROMEPROC["ChromeProcess"]
        WEBDRIVER["AppiumManager"]
    end
    
    subgraph "Browser Instances"
        CHROME["Chrome/Chromium"]
        SAFARI["SafariiOS"]
    end
    
    MAIN --> CMDS
    CMDS --> FLAGS
    MAIN --> CONN
    MAIN --> OUT
    MAIN --> MCP
    
    CONN -->|"UnixSocket"| ENV
    
    ENV -->|"Default"| NODEDAEMON
    ENV -->|"--native"| NATIVEDAEMON
    
    NODEDAEMON --> PLAYWRIGHT
    NATIVEDAEMON --> CDP
    NATIVEDAEMON --> CHROMEPROC
    NATIVEDAEMON --> WEBDRIVER
    NATIVEDAEMON --> DASHBOARD
    
    PLAYWRIGHT --> CHROME
    CDP --> CHROME
    CHROMEPROC --> CHROME
    WEBDRIVER --> SAFARI
```

**Key Components:**

| Component | Responsibility |
|-----------|----------------|
| **Rust CLI** | Entry point for all user commands, handling parsing and output formatting [package.json:20](), [README.md:3](). |
| **Command Parser** | Maps CLI strings to structured command variants [README.md:108-148](). |
| **IPC Client** | Manages the connection to the daemon via `UnixStream` or `TcpStream` [cli/src/output.rs:4](), [skill-data/core/SKILL.md:59](). |
| **Content Boundaries** | Implements `BOUNDARY_NONCE` and `truncate_if_needed` for secure output [cli/src/output.rs:8-17](), [cli/src/output.rs:36-59](). |
| **MCP Server** | Stdio interface for Model Context Protocol clients, delegating to the CLI surface [cli/src/mcp.rs:1-7](), [skill-data/core/SKILL.md:61-71](). |
| **ChromeProcess** | Manages the OS-level browser process lifecycle and discovery [README.md:79](), [skill-data/core/SKILL.md:38-41](). |

Sources: [cli/src/output.rs:1-60](), [README.md:77-80](), [cli/src/mcp.rs:1-129](), [package.json:22-35]()

---

## Command Execution Flow

When an agent issues a command (e.g., `agent-browser click @e1`), it follows a validated path from terminal input to browser execution.

```mermaid
graph LR
    subgraph "CLI Process (Rust)"
        ARGS["ArgvStrings"]
        PARSE["commands::parse"]
        MERGE["flags::merge_config"]
        SEND["connection::send_command"]
    end
    
    subgraph "Daemon Process"
        RECV["SocketListener"]
        VALIDATE["ProtocolValidation"]
        ACTION["execute_command"]
        POLICY["PolicyCheck"]
        WEBMCP["webmcp.ts"]
    end
    
    subgraph "Browser Execution"
        EXEC["CdpClient"]
        REFS["RefMapResolution"]
    end
    
    ARGS --> PARSE
    PARSE --> MERGE
    MERGE --> SEND
    
    SEND -->|"JSON over IPC"| RECV
    RECV --> VALIDATE
    VALIDATE --> POLICY
    POLICY --> ACTION
    
    ACTION --> EXEC
    ACTION --> WEBMCP
    EXEC --> REFS
```

**Execution Stages:**
1. **Parsing**: Arguments are parsed into a structured command object [README.md:112-148]().
2. **Merging**: Environment variables, CLI flags, and config files (`agent-browser.json`) are merged into the final options [cli/src/output.rs:27-33]().
3. **Validation**: The daemon validates the incoming JSON request against expected `Request` and `Response` structs [cli/src/output.rs:4](), [CHANGELOG.md:33]().
4. **Policy Enforcement**: Before execution, the daemon verifies if the action is allowed via capability-scoped policy gates [CHANGELOG.md:33](), [README.md:165]().
5. **Ref Resolution**: If a ref (like `@e1`) is used, the daemon looks up the actual element internal ID in the `RefMap` generated during the last `snapshot` [README.md:88](), [skill-data/core/SKILL.md:22]().

Sources: [cli/src/output.rs:26-34](), [README.md:81-91](), [CHANGELOG.md:33](), [skill-data/core/SKILL.md:22]()

---

## Key Features

### 1. The Snapshot-Ref Workflow
The primary interaction method for AI agents. Instead of fragile CSS selectors, agents use `snapshot` to retrieve an accessibility tree where interactive elements are assigned temporary IDs (e.g., `@e1`). This reduces context window usage significantly [README.md:85-87](), [skill-data/core/SKILL.md:9]().

### 2. Persistent Daemon & Sessions
The daemon allows browser state (cookies, tabs, localStorage) to persist across multiple CLI calls. Named sessions enable isolation, and the tool supports persistent session-to-tab binding [CHANGELOG.md:83-84](), [skill-data/core/SKILL.md:24-32]().

### 3. WebMCP (Experimental)
A mechanism for discovering and invoking tools provided directly by the current web page, supporting frame-aware tool selection, detached results, and cancellation [CHANGELOG.md:6-10](), [README.md:152-166]().

### 4. Security & Boundaries
Designed for untrusted environments where an agent visits third-party sites:
- **Content Boundaries**: Uses a `BOUNDARY_NONCE` (CSPRNG) to wrap page content in CLI output, preventing prompt injection from spoofing command boundaries [cli/src/output.rs:8-17]().
- **Output Truncation**: Prevents LLM context overflow by truncating large page outputs via `truncate_if_needed` [cli/src/output.rs:36-59]().
- **Domain Allowlists**: Restricts navigation and network activity to approved domains via `AGENT_BROWSER_ALLOWED_DOMAINS` [skill-data/core/SKILL.md:71]().

### 5. Observability & Dashboard
- **Observability Dashboard**: A Next.js web UI for live session viewing, viewport screencasting, and activity feed [package.json:34](), [skill-data/agent-browser/SKILL.md:50-53]().
- **Stream Server**: WebSocket streaming of the browser viewport with configurable encoding and ack-based pacing [CHANGELOG.md:106-109](), [README.md:141-145]().

Sources: [README.md:85-166](), [cli/src/output.rs:8-59](), [CHANGELOG.md:6-10](), [package.json:34]()

---

## Typical Interaction Sequence

```mermaid
sequenceDiagram
    participant A as AIAgent
    participant C as CLI (Rust)
    participant D as Daemon
    participant B as Browser (Chrome)
    
    A->>C: open "https://example.com"
    C->>D: navigate(url)
    D->>B: CDP: Page.navigate
    B-->>D: LoadEvent
    D-->>C: Response(Success)
    C-->>A: Done
    
    A->>C: snapshot -i
    C->>D: get_snapshot(interactive=true)
    D->>B: CDP: Accessibility.getFullAXTree
    B-->>D: AXTreeData
    D->>D: Map Interactive Elements to @e1
    D-->>C: AXTreeText + RefMap
    C-->>A: "@e1 [button] Submit"
    
    A->>C: click @e1
    C->>D: click(ref="@e1")
    D->>D: Resolve @e1 in RefMap
    D->>B: CDP: Input.dispatchMouseEvent
    B-->>D: ClickExecuted
    D-->>C: Response(Success)
    C-->>A: Done
```

Sources: [README.md:83-91](), [cli/src/output.rs:4-6](), [skill-data/core/SKILL.md:13-22]()

---

## Technical Stack Summary

| Layer | Technology | Key Code Entities |
|-------|------------|-------------------|
| **CLI** | Rust | `main.rs`, `commands.rs`, `flags.rs`, `output.rs`, `mcp.rs` [package.json:25]() |
| **Daemon** | Rust / Node.js | `daemon.rs` (native), `daemon.ts`, `StreamServer` [CHANGELOG.md:106]() |
| **Automation** | CDP / Playwright | `CdpClient`, `BrowserManager`, `ChromeProcess` [README.md:79]() |
| **IPC** | Unix Sockets / TCP | `UnixStream`, `TcpStream`, `Response` [cli/src/output.rs:4]() |
| **Security** | AES-256-GCM / CSPRNG | `aes-gcm`, `BOUNDARY_NONCE` [cli/src/output.rs:8-12]() |
| **UI** | Next.js | `packages/dashboard` [package.json:34]() |

Sources: [cli/src/output.rs:1-60](), [CHANGELOG.md:83-116](), [package.json:1-55](), [cli/src/mcp.rs:1-129]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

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



This page describes how to install `agent-browser`, including npm installation methods, Chromium browser setup, system dependencies, and the platform-specific binary distribution mechanism managed via `postinstall.js` and `agent-browser.js`.

---

## Overview

The `agent-browser` package consists of two main components:

1.  **Native CLI Binary**: A 100% Rust executable that manages the daemon lifecycle, parses commands, and communicates via CDP.
2.  **Chromium Browser**: A "Chrome for Testing" build managed by the CLI's internal installer (`cli/src/install.rs`) [cli/src/install.rs:10-15]().

The CLI binary is automatically downloaded during npm installation via the postinstall script (`scripts/postinstall.js`) [scripts/postinstall.js:4-10](). The Chromium browser is subsequently installed via the `agent-browser install` command [scripts/postinstall.js:211]().

### Supported Platforms
Native Rust binaries are provided for various architectures and are built using GitHub Actions workflows [.github/workflows/release.yml:98-141]().

| Platform | Architecture | Binary Name |
| :--- | :--- | :--- |
| Linux (glibc) | x64 | `agent-browser-linux-x64` |
| Linux (glibc) | ARM64 | `agent-browser-linux-arm64` |
| Linux (musl/Alpine) | x64 | `agent-browser-linux-musl-x64` |
| Linux (musl/Alpine) | ARM64 | `agent-browser-linux-musl-arm64` |
| macOS | x64 | `agent-browser-darwin-x64` |
| macOS | ARM64 | `agent-browser-darwin-arm64` |
| Windows | x64 | `agent-browser-win32-x64.exe` |

**Note on Windows ARM64**: The system falls back to the `x64` binary via Windows' built-in emulation if a native ARM64 build is not found [scripts/postinstall.js:38-41](), [bin/agent-browser.js:67-72]().

Sources: [scripts/postinstall.js:34-41](), [bin/agent-browser.js:31-76](), [.github/workflows/release.yml:98-141](), [test/launcher.test.mjs:54-68]()

---

## Installation Methods

### Global Installation (Recommended)
Global installation allows the native Rust binary to be invoked directly with zero-overhead execution by patching npm shims [scripts/postinstall.js:7-10]().

```bash
npm install -g agent-browser
agent-browser install  # Download Chrome
```

### Local Project Installation
For projects pinning a specific version in `package.json`:

```bash
npm install agent-browser
npx agent-browser install
```

### From Source
Requires Node.js 24+, pnpm, and the Rust toolchain ([rustup.rs](https://rustup.rs)) [docs/src/app/installation/page.mdx:46-58]().

```bash
git clone https://github.com/vercel-labs/agent-browser
cd agent-browser
pnpm install
pnpm build
pnpm build:native  # Compiles cli/Cargo.toml
./bin/agent-browser install
```

Sources: [scripts/postinstall.js:152-155](), [bin/agent-browser.js:82-83](), [.github/workflows/ci.yml:18-21]()

---

## Binary Distribution via postinstall.js

The `scripts/postinstall.js` script handles platform detection and binary retrieval to ensure the user receives a native executable without needing a Rust toolchain [scripts/postinstall.js:4-10]().

### Implementation Logic
The script performs the following steps:
1.  **Environment Detection**: Uses `platform()` and `arch()`. It checks for `musl` libc on Linux to support Alpine via `isMusl()` [scripts/postinstall.js:24-36]().
2.  **Download**: Fetches the binary from GitHub Releases using the version from `package.json` [scripts/postinstall.js:45-52]().
3.  **Permission Management**: Applies `chmodSync(binaryPath, 0o755)` on Unix-like systems to ensure the binary is executable [scripts/postinstall.js:144-146]().
4.  **Install Method Tracking**: Writes a `.install-method` file to the `bin/` directory via `writeInstallMethod()`. This is used by the `upgrade` command to know whether to use `npm`, `pnpm`, `yarn`, or `bun` for updates [scripts/postinstall.js:94-109](), [cli/src/upgrade.rs:39-49]().

### Global Optimization
On global installs, the script calls `fixGlobalInstallBin()` to patch npm's bin entries. This bypasses the Node.js wrapper (`bin/agent-browser.js`) and points directly to the native binary [scripts/postinstall.js:159-161]().
*   **Windows**: Overwrites `.cmd` and `.ps1` shims [scripts/postinstall.js:8-9]().
*   **Mac/Linux**: Replaces the symlink to point to the native binary [scripts/postinstall.js:9-10]().

### Installation Flow Diagram

Title: Post-Install Binary Resolution
```mermaid
graph TD
    npm_install["npm install"] --> postinstall_js["scripts/postinstall.js"]
    postinstall_js --> detect_os["platform() / arch()"]
    detect_os --> check_musl["isMusl()"]
    check_musl --> construct_url["DOWNLOAD_URL"]
    construct_url --> download["downloadFile()"]
    download --> write_marker["writeInstallMethod()"]
    write_marker --> fix_global["fixGlobalInstallBin()"]
    fix_global --> final_bin["bin/agent-browser-{platform}"]

    subgraph Code_Entities
        fix_global
        write_marker
        check_musl["isMusl()"]
        download["downloadFile()"]
    end
```
Sources: [scripts/postinstall.js:24-164](), [bin/agent-browser.js:11-76]()

---

## Chromium Setup

The `agent-browser install` command manages the acquisition of a compatible browser.

### Implementation: install.rs
The CLI does not bundle Chrome. Instead, it downloads "Chrome for Testing" into a local directory: `~/.agent-browser/browsers/` [cli/src/install.rs:10-15]().

1.  **Version Lookup**: Fetches the latest stable version from `LAST_KNOWN_GOOD_URL` [cli/src/install.rs:7-8]().
2.  **Discovery**: The `find_installed_chrome` function scans the directory for binaries matching the platform's naming convention [cli/src/install.rs:17-67]().
3.  **Platform Specifics**: `chrome_binary_in_dir` handles paths for `Google Chrome for Testing.app` (macOS), `chrome` (Linux), and `chrome.exe` (Windows) [cli/src/install.rs:101-152]().

### Linux System Dependencies
On Linux, Chromium requires specific system libraries. The `--with-deps` flag in the `install` command triggers an automated installation of dependencies.

Title: Browser Discovery and Execution
```mermaid
graph LR
    CLI_Command["agent-browser open"] --> find_chrome["find_installed_chrome()"]
    find_chrome --> get_dir["get_browsers_dir()"]
    get_dir --> check_local["~/.agent-browser/browsers"]
    check_local -- "Not Found" --> check_sys["findSystemChrome()"]
    check_sys -- "Found" --> execute["Spawn Binary"]
    
    subgraph Code_Entities
        find_chrome["find_installed_chrome()"]
        get_dir["get_browsers_dir()"]
        check_sys["findSystemChrome()"]
        bin_dir["chrome_binary_in_dir()"]
    end
```
Sources: [cli/src/install.rs:10-152](), [scripts/postinstall.js:166-195]()

---

## Updating and Troubleshooting

### Upgrade Command
The `agent-browser upgrade` command automatically detects the installation method (e.g., npm, pnpm, cargo, brew) by inspecting the `.install-method` marker or executable path heuristics, and executes the correct update command [cli/src/upgrade.rs:39-126]().

### Doctor Command
The `agent-browser doctor` command diagnoses installation issues and auto-cleans stale daemon files.

It performs the following checks:
*   **Environment**: CLI version, platform, and disk space.
*   **Chrome**: Install path, version, and profile count.
*   **Daemons**: Running sessions and stale `.sock` or `.pid` files.
*   **Security**: Encryption keys and state file permissions.
*   **Network**: Reachability of Chrome for Testing CDN and AI Gateway.

Using the `--fix` flag allows the tool to automatically run `agent-browser install` if Chrome is missing or generate a new encryption key at `~/.agent-browser/.encryption-key`.

Sources: [cli/src/install.rs:10-15](), [cli/src/upgrade.rs:39-190]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/src/output.rs](cli/src/output.rs)
- [skill-data/core/SKILL.md](skill-data/core/SKILL.md)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



## Purpose and Scope

This page walks through the basic workflow of `agent-browser`: opening a page, capturing an accessibility snapshot, interacting with elements via compact `@eN` references (refs), and closing the browser. This workflow is optimized for AI agents to reduce token usage and improve interaction determinism compared to raw HTML parsing.

**Scope**: Basic command-line usage, the core snapshot-interaction loop, output formatting options (`cli/src/output.rs`), and reference documentation (`skill-data/core/SKILL.md`, `skills/agent-browser/SKILL.md`).

Sources: `README.md:1-3]`, `skill-data/core/SKILL.md:9-12]()`

---

## Prerequisites

Before running commands, ensure `agent-browser` and its Chromium binary are installed. The `install` command downloads an official build from Chrome for Testing [README.md:85]().

```bash
npm install -g agent-browser
agent-browser install
```

On Linux hosts, install required system dependencies:
```bash
agent-browser install --with-deps
```

Sources: `README.md:13-22]`, `README.md:63-69]()`, `skills/agent-browser/SKILL.md:12()`

---

## Core Workflow

The `agent-browser` execution model separates inspection from action. Instead of brittle CSS selectors, agents capture an accessibility snapshot, receive ephemeral `@eN` refs, and execute actions against those refs.

### Natural Language to Code Execution

Title: "Intent to Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Intent[""Click the Login button""]
    end

    subgraph "CodeEntitySpace"
        CLI[""cli/src/main.rs (main)""]
        Flags[""cli/src/flags.rs (Flags::from_args)""]
        Output[""cli/src/output.rs (OutputOptions)""]
    end

    Intent --> CLI
    CLI --> Flags
    Flags --> Output
    Output --> Terminal[""Terminal Output""]
```

Sources: `skill-data/core/SKILL.md:27-32]`, `cli/src/output.rs:20-34()`

---

## Step 1: Open a Page

Initialize a browsing session by navigating to a target URL. The CLI communicates with a background daemon managing the browser process.

```bash
agent-browser open https://example.com
```

If no URL is provided, the browser opens and remains on `about:blank`.

Sources: `README.md:118-119]`, `skill-data/core/SKILL.md:28()`

---

## Step 2: Take a Snapshot

Capture the accessibility tree using compact interactive filtering (`-i`), which yields `@eN` refs.

```bash
agent-browser snapshot -i
```

**Example Output**:
```text
Page: Example Domain
URL: https://example.com

@e1 [heading] "Example Domain"
@e2 [link] "More information..."
```

### Snapshot and Output Pipeline

Title: "Snapshot Generation and Formatting Pipeline"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Command[""agent-browser snapshot -i""]
    end

    subgraph "CodeEntitySpace"
        CDPDomain[""CDP Accessibility Domain""]
        Truncate[""cli/src/output.rs::truncate_if_needed""]
        Format[""cli/src/output.rs::format_with_boundaries""]
    end

    Command --> CDPDomain
    CDPDomain --> Truncate
    Truncate --> Format
    Format --> Terminal[""Text Tree with @refs""]
```

**Key Concepts**:
- **Ref Lifecycles**: Refs (`@e1`, `@e2`, ...) are assigned fresh on every snapshot and become stale upon page navigation or re-rendering [skill-data/core/SKILL.md:34]().
- **Output Truncation**: Large responses are safely truncated via `truncate_if_needed` to protect LLM context windows [cli/src/output.rs:36-59]().

Sources: `skill-data/core/SKILL.md:29]`, `skill-data/core/SKILL.md:81]`, `cli/src/output.rs:36-76()`

---

## Step 3: Interact with Elements

Perform actions using the refs gathered from the active snapshot:

```bash
agent-browser click @e2
agent-browser fill @e1 "test@example.com"
```

**Interaction Types**:
- `click <sel>`: Click an element or ref [README.md:121]().
- `fill <sel> <text>`: Clear input and fill with text [README.md:125]().
- `type <sel> <text>`: Type text into an element without clearing [README.md:124]().
- `get text <sel>`: Extract text content from an element [README.md:96]().

Sources: `README.md:121-125]`, `skill-data/core/SKILL.md:30-34()`

---

## Step 4: Close the Browser

Terminate the active browser session and clean up daemon resources:

```bash
agent-browser close
```

Use `agent-browser close --all` to shut down all managed background sessions.

Sources: `README.md:154]`, `skill-data/core/SKILL.md:71()`

---

## Command Chaining and Persistence

Commands run within a persistent background session when using named session variables. Chain commands efficiently using shell operators:

```bash
agent-browser open https://example.com && agent-browser snapshot -i
```

Sources: `skill-data/core/SKILL.md:36-44]`, `README.md:91-99()`

---

## Quick Reference Table

| Task | Command | Description |
| :--- | :--- | :--- |
| **Navigate** | `open <url>` | Launch browser and navigate to URL |
| **Snapshot** | `snapshot -i` | Capture interactive accessibility tree with `@refs` |
| **Click** | `click @e1` | Click element by reference |
| **Fill** | `fill @e2 "val"` | Clear and fill input field |
| **Wait** | `wait --load networkidle` | Wait for network activity to settle |
| **Screenshot** | `screenshot img.png` | Capture viewport image |
| **Get Info** | `get text @e1` | Extract text from specific ref |
| **Close** | `close` | Terminate browser session |

Sources: `README.md:112-154]`, `skill-data/core/SKILL.md:46-69()`

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-browser.schema.json](agent-browser.schema.json)
- [cli/src/connection.rs](cli/src/connection.rs)
- [cli/src/flags.rs](cli/src/flags.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [docs/public/schema.json](docs/public/schema.json)

</details>



This page documents the configuration system used by `agent-browser`, including the configuration hierarchy, environment variables, the JSON schema, and the technical implementation of the configuration loading pipeline.

## Configuration Hierarchy

`agent-browser` uses a multi-tier configuration precedence model. Values from higher-priority sources override those from lower-priority sources.

Title: Configuration Precedence Flow
```mermaid
graph TD
    subgraph "Configuration_Priority"
        P1["1. User Config<br/>~/.agent-browser/config.json"]
        P2["2. Project Config<br/>./agent-browser.json"]
        P3["3. Environment Variables<br/>AGENT_BROWSER_*"]
        P4["4. CLI Flags<br/>--flag value"]
    end

    P1 --> P2
    P2 --> P3
    P3 --> P4

    P4 --> FINAL["Final_Config_Struct<br/>cli/src/flags.rs::Config"]
    
    FINAL --> DAEMON["DaemonOptions<br/>cli/src/connection.rs"]
    FINAL --> CMD["Command_Execution<br/>cli/src/main.rs"]
```

**Precedence Rules:**
1. **User Config**: Located at `~/.agent-browser/config.json`. Useful for machine-wide defaults like `headed: true` [docs/src/app/configuration/page.mdx:14]().
2. **Project Config**: Located at `./agent-browser.json` (or `agent-browser.json`) [cli/src/flags.rs:10](). Specific to the current working directory [docs/src/app/configuration/page.mdx:15]().
3. **Environment Variables**: Variables prefixed with `AGENT_BROWSER_` override file-based configurations [docs/src/app/configuration/page.mdx:16]().
4. **CLI Flags**: Explicit flags passed to the command always take the highest priority [docs/src/app/configuration/page.mdx:17]().

**Sources:** [docs/src/app/configuration/page.mdx:7-21](), [cli/src/flags.rs:8-10]()

## Technical Implementation

### Data Structures

The configuration is managed via the `Config` struct defined in `cli/src/flags.rs`. This struct uses `serde` for deserialization and provides a `merge` method for combining layers.

Title: Config Entity Mapping
```mermaid
classDiagram
    class Config {
        +Option~bool~ headed
        +Option~String~ session
        +Option~String~ session_name
        +Option~String~ executable_path
        +Option~Vec~String~~ extensions
        +Option~String~ proxy
        +Option~String~ idle_timeout
        +Option~Vec~String~~ allowed_domains
        +Option~String~ action_policy
        +Option~bool~ content_boundaries
        +Option~Vec~PluginConfig~ plugins
        +merge(other: Config) Config
    }

    Config --> DaemonOptions : "Converted for Daemon Launch"
```

**Sources:** [cli/src/flags.rs:54-108](), [cli/src/flags.rs:111-175]()

### Loading Pipeline

The loading process follows these steps:

1. **Path Discovery**: The CLI checks for an explicit `--config <path>` flag or the `AGENT_BROWSER_CONFIG` environment variable to locate configuration overrides [docs/src/app/configuration/page.mdx:23-28]().
2. **Merging**: `Config::merge` implements the override logic. While most fields are replaced by higher priority values, collections such as `extensions`, `init_scripts`, `enable`, and `plugins` are **concatenated** [cli/src/flags.rs:134-154]().
3. **Boolean Interpretation**: The CLI handles boolean flags flexibly. For instance, `no_webmcp` is derived from both explicit flags and `AGENT_BROWSER_NO_WEBMCP` [cli/src/main.rs:98-101](). 

**Sources:** [cli/src/flags.rs:111-175](), [cli/src/main.rs:88-107]()

## Configuration Options Reference

Every CLI flag can be set in the configuration files (`agent-browser.json` or `~/.agent-browser/config.json`) using its camelCase equivalent [docs/src/app/configuration/page.mdx:53-54]().

| Config Key (JSON) | CLI Flag | Type | Description |
| :--- | :--- | :--- | :--- |
| `headed` | `--headed` | boolean | Show browser window instead of running headless [agent-browser.schema.json:7-10]() |
| `session` | `--session` | string | Session identifier [agent-browser.schema.json:19-22]() |
| `restore` | `--restore` | string | Auto-save/restore persistence key [agent-browser.schema.json:23-26]() |
| `executablePath` | `--executable-path` | string | Path to custom browser binary [agent-browser.schema.json:53-56]() |
| `extensions` | `--extension` | string[] | List of extension paths [agent-browser.schema.json:57-63]() |
| `proxy` | `--proxy` | string | Proxy server URL [agent-browser.schema.json:87-90]() |
| `idleTimeout` | `--idle-timeout` | string | Auto-shutdown duration (e.g., "10s", "1h") [agent-browser.schema.json:202-205]() |
| `allowedDomains` | `--allowed-domains` | string[] | Domain allowlist for security [agent-browser.schema.json:173-179]() |
| `contentBoundaries` | `--content-boundaries` | boolean | Wrap page output in safety markers [agent-browser.schema.json:164-167]() |
| `actionPolicy` | `--action-policy` | string | Path to `policy.json` [agent-browser.schema.json:180-183]() |
| `engine` | `--engine` | string | Browser engine (`chrome`, `lightpanda`) [agent-browser.schema.json:192-197]() |

**Sources:** [agent-browser.schema.json:1-205](), [docs/src/app/configuration/page.mdx:56-109](), [cli/src/flags.rs:54-108]()

## JSON Schema Specification

The configuration JSON files adhere to Draft-07 JSON Schema (`agent-browser.schema.json`). This schema validates options such as boolean toggles, string paths, timeout expressions, and enum restrictions (e.g., `restoreSave` enum values `auto`, `always`, `never`).

**Sources:** [agent-browser.schema.json:1-44]()

## Environment-Specific Variables (`AGENT_BROWSER_*`)

Several variables control low-level behavior and directory locations:

### Directory Management
- `AGENT_BROWSER_SOCKET_DIR`: Overrides the base directory for `.sock`, `.pid`, and `.version` files. Priority: `AGENT_BROWSER_SOCKET_DIR` > `XDG_RUNTIME_DIR` > `~/.agent-browser` > `tmpdir` [cli/src/connection.rs:101-131]().
- `AGENT_BROWSER_NAMESPACE`: Isolates daemon sockets and restore-state directories within a specific sub-folder [cli/src/connection.rs:133-138]().

### Security & AI Safety
- `AGENT_BROWSER_ALLOWED_DOMAINS`: Comma-separated list of domains the agent is permitted to visit [docs/src/app/configuration/page.mdx:99]().
- `AGENT_BROWSER_CONTENT_BOUNDARIES`: Enables CSPRNG nonces to wrap AI output for protection against malicious content [docs/src/app/configuration/page.mdx:97]().

### Runtime Behavior
- `AGENT_BROWSER_NO_WEBMCP`: Disables experimental WebMCP support [agent-browser.schema.json:119-122]().
- `AGENT_BROWSER_CONFIG`: Path to a specific configuration file to load [docs/src/app/configuration/page.mdx:23-28]().

**Sources:** [cli/src/connection.rs:99-141](), [docs/src/app/configuration/page.mdx:56-109]()

## Implementation: `idle_timeout` Parsing

The `idle_timeout` configuration supports human-readable strings (e.g., "10s", "3m"). The `parse_idle_timeout` function in `cli/src/flags.rs` converts these into millisecond strings before they are processed by the daemon [cli/src/flags.rs:14-37]().

Title: Idle Timeout Transformation
```mermaid
flowchart LR
    INPUT["String: '10m'"] --> PARSE["parse_idle_timeout()"]
    PARSE --> CALC["10 * 60 * 1000"]
    CALC --> RESULT["String: '600000'"]
    RESULT --> DAEMON["DaemonOptions.idle_timeout"]
```

**Sources:** [cli/src/flags.rs:14-37](), [cli/src/flags.rs:39-52]()

## Daemon Forwarding

When the CLI starts a new daemon, it maps the resolved configuration into the `DaemonOptions` struct. These options are then used to spawn the daemon process with the appropriate environment and arguments.

Title: Configuration to Daemon Spawning
```mermaid
sequenceDiagram
    participant CLI as "CLI (cli/src/main.rs)"
    participant FLAG as "Flags (cli/src/flags.rs)"
    participant CONN as "Connection (cli/src/connection.rs)"
    participant DAEMON as "Daemon Process"
    
    CLI->>FLAG: "parse_flags()"
    FLAG-->>CLI: "Config Struct"
    CLI->>CONN: "ensure_daemon(DaemonOptions)"
    Note over CONN: "Checks if session exists"
    CONN->>DAEMON: "Command::spawn()"
```

**Sources:** [cli/src/main.rs:34-40](), [cli/src/connection.rs:33-44]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/connection.rs](cli/src/connection.rs)
- [cli/src/flags.rs](cli/src/flags.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/native/browser.rs](cli/src/native/browser.rs)
- [cli/src/native/cdp/chrome.rs](cli/src/native/cdp/chrome.rs)
- [cli/src/native/cdp/client.rs](cli/src/native/cdp/client.rs)
- [cli/src/native/daemon.rs](cli/src/native/daemon.rs)

</details>



This document describes the overall system architecture of `agent-browser`, including its multi-layered design, client-daemon model, IPC mechanisms, and component interactions. For detailed information on specific architectural components, see:

- [System Overview](#3.1) — High-level architecture and data flow.
- [CLI Client (Rust)](#3.2) — Command-line interface implementation details.
- [Daemon Layer](#3.3) — Daemon lifecycle and process management.
- [Browser Control](#3.4) — Browser abstraction and control mechanisms.
- [Communication Protocol](#3.5) — JSON-based command protocol specification.
- [Build Dependencies and Cargo Manifest](#3.6) — Explanation of the crate layout and Cargo.toml dependency graph.

## Design Philosophy

Agent-browser uses a **persistent daemon architecture** to minimize browser startup overhead. The CLI client is a lightweight Rust binary that communicates with a long-running daemon process via IPC. This design enables:

- **Fast command execution**: No browser restart between commands (typical latency <100ms).
- **Session isolation**: Multiple independent browser sessions via separate daemon instances identified by session names [cli/src/main.rs:29-32]().
- **State persistence**: Automatic save/restore of cookies and storage state [cli/src/flags.rs:130-131]().
- **Resource efficiency**: Single browser instance shared across multiple CLI invocations.
- **AI-Native Security**: Content boundary markers using CSPRNG nonces and output truncation to protect LLMs from malicious page content [cli/src/output.rs:8-17]().

The system is primarily implemented in Rust for performance, with an observability dashboard that can be launched as a sidecar process [cli/src/main.rs:207-211]().

Sources: [cli/src/main.rs:1-188](), [cli/src/connection.rs:1-115](), [cli/src/flags.rs:54-97](), [cli/src/output.rs:8-17]()

## Component Architecture

The system is organized into three primary layers:

**System Component Diagram**
```mermaid
graph TB
    subgraph "Client Layer"
        CLI["CLI Binary<br/>(agent-browser)<br/>cli/src/main.rs"]
        PARSER["parse_command()<br/>cli/src/commands.rs"]
        OUTPUT["print_with_boundaries()<br/>cli/src/output.rs"]
    end
    
    subgraph "Daemon Layer"
        ENSURE["ensure_daemon()<br/>cli/src/connection.rs"]
        DAEMON["run_daemon()<br/>cli/src/native/daemon.rs"]
        STREAM["StreamServer<br/>cli/src/native/stream.rs"]
    end
    
    subgraph "Browser Control Layer"
        CHROME["ChromeProcess<br/>cli/src/native/cdp/chrome.rs"]
        CDP["CdpClient<br/>cli/src/native/cdp/client.rs"]
        ACTIONS["execute_command()<br/>cli/src/native/actions.rs"]
        PROVIDERS["connect_provider()<br/>cli/src/native/providers.rs"]
    end
    
    subgraph "IPC Transport"
        UNIX["Unix Domain Sockets<br/>*.sock files"]
        TCP["TCP Sockets<br/>*.port (Windows)"]
    end
    
    subgraph "Persistence"
        PID["PID Files<br/>*.pid"]
        VER["Version Files<br/>*.version"]
    end
    
    CLI --> PARSER
    CLI --> ENSURE
    CLI --> OUTPUT
    ENSURE -->|"spawns"| DAEMON
    
    DAEMON --> STREAM
    DAEMON --> CHROME
    CHROME --> PROVIDERS
    STREAM --> ACTIONS
    ACTIONS --> CDP
    
    CLI <-->|"JSON over IPC"| UNIX
    CLI <-->|"JSON over IPC"| TCP
```

**Key Components:**

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `agent-browser` CLI | Rust binary ([cli/src/main.rs]()) | Entry point, parses flags and commands, manages daemon lifecycle. |
| `parse_command()` | Rust ([cli/src/commands.rs:28-28]()) | Maps CLI arguments to JSON protocol actions. |
| `ensure_daemon()` | Rust ([cli/src/connection.rs:29-32]()) | Logic to find an existing daemon or spawn a new one for a session. |
| `execute_command()` | Rust ([cli/src/native/actions.rs:17-17]()) | Main entry point for command execution within the native daemon. |
| `ChromeProcess` | Rust ([cli/src/native/cdp/chrome.rs:8-8]()) | Manages the OS process lifecycle of the Chromium instance. |
| `CdpClient` | Rust ([cli/src/native/cdp/client.rs:9-9]()) | Handles the WebSocket connection to the browser's CDP port. |

Sources: [cli/src/main.rs:28-38](), [cli/src/connection.rs:93-124](), [cli/src/native/actions.rs:17-150](), [cli/src/native/cdp/chrome.rs:8-15]()

## Process Model

The system uses a **multi-process architecture** to ensure the browser remains responsive across multiple CLI calls:

**Process Interaction Diagram**
```mermaid
graph LR
    subgraph "User Shell"
        CLI_CALL["agent-browser open example.com"]
    end
    
    subgraph "Daemon Process"
        DAEMON_PROC["run_daemon()<br/>(PID from .pid file)"]
        STREAM_SRV["StreamServer<br/>(WebSocket)"]
    end
    
    subgraph "Browser Process"
        CHROME_PROC["ChromeProcess<br/>(Chromium / Provider)"]
        LP_PROC["LightpandaProcess<br/>(Lightpanda Engine)"]
    end
    
    subgraph "Dashboard"
        DASH_PROC["Next.js Dashboard<br/>(dashboard.pid)"]
    end
    
    CLI_CALL -->|"1. check/spawn"| DAEMON_PROC
    CLI_CALL -->|"2. send JSON Request"| DAEMON_PROC
    DAEMON_PROC -->|"3. CDP Command"| CHROME_PROC
    DAEMON_PROC -->|"3. Native CDP"| LP_PROC
    STREAM_SRV -.->|"4. Screencast"| DASH_PROC
```

**Process Lifecycle:**

1. **CLI Invocation**: User runs a command. The CLI parses flags [cli/src/main.rs:33-33]() and command arguments [cli/src/commands.rs:28-28]().
2. **Daemon Coordination**: The CLI checks for a `.pid` file in the socket directory via `get_pid_path` [cli/src/connection.rs:122-124](). If the process is not alive [cli/src/connection.rs:157-175](), it spawns a new daemon.
3. **Daemon Initialization**: The daemon creates sidecar files (`.pid`, `.version`, `.sock`/`.port`) [cli/src/connection.rs:122-128]() and can start a `StreamServer` for real-time observation [cli/src/native/actions.rs:37-37]().
4. **Browser Launch**: Upon the first navigation or explicit launch, the daemon spawns a `ChromeProcess` [cli/src/native/cdp/chrome.rs:8-15]() or `LightpandaProcess` [cli/src/native/browser.rs:11-11]() with specific `LaunchOptions` [cli/src/native/cdp/chrome.rs:16-16]().
5. **Cleanup**: Stale files are cleaned up during discovery [cli/src/connection.rs:131-150]().

Sources: [cli/src/main.rs:28-38](), [cli/src/connection.rs:122-175](), [cli/src/native/browser.rs:8-12](), [cli/src/native/actions.rs:149-152]()

## Inter-Process Communication (IPC)

Communication between the CLI and daemon uses **line-delimited JSON** over platform-specific transports:

- **Unix Platforms**: Uses Unix Domain Sockets (`.sock`) [cli/src/connection.rs:117-120]().
- **Windows**: Uses TCP sockets with a port stored in a `.port` file [cli/src/connection.rs:145-149]().
- **Protocol**: The CLI sends a `Request` struct containing an `id`, `action`, and `extra` parameters [cli/src/connection.rs:22-27](). The daemon responds with a `Response` JSON object [cli/src/connection.rs:29-36]().

Sources: [cli/src/connection.rs:20-150]()

## Configuration and Flags

The architecture supports a layered configuration approach handled by the `Config` struct [cli/src/flags.rs:56-97]().

- **Environment Variables**: Variables like `AGENT_BROWSER_SOCKET_DIR` [cli/src/connection.rs:93-100]() configure the runtime environment.
- **Config Files**: Supports global `~/.agent-browser/config.json` and project-local `agent-browser.json` [cli/src/flags.rs:8-10]().

Sources: [cli/src/flags.rs:8-97](), [cli/src/connection.rs:93-115]()

## Security and Reliability

- **Process Isolation**: Browser processes are managed as separate OS entities; on Unix, `libc::kill` is used to manage process health [cli/src/connection.rs:158-164]().
- **Content Boundaries**: Uses CSPRNG nonces to wrap page content when `content_boundaries` is enabled, preventing untrusted web content from spoofing CLI output [cli/src/output.rs:8-17]().
- **Idle Shutdown**: The daemon supports an `idle_timeout` mechanism to auto-shutdown after a period of inactivity [cli/src/flags.rs:93-93]().
- **Action Policies**: Destructive actions can be gated by an `ActionPolicy` [cli/src/native/actions.rs:29-29]().

Sources: [cli/src/flags.rs:56-97](), [cli/src/connection.rs:157-175](), [cli/src/native/actions.rs:28-35](), [cli/src/output.rs:8-17]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/browser.rs](cli/src/native/browser.rs)
- [cli/src/native/cdp/chrome.rs](cli/src/native/cdp/chrome.rs)
- [cli/src/native/cdp/client.rs](cli/src/native/cdp/client.rs)
- [cli/src/native/daemon.rs](cli/src/native/daemon.rs)
- [cli/src/native/mod.rs](cli/src/native/mod.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of the `agent-browser` system architecture, explaining how components interact to provide browser automation capabilities for AI agents. It covers the three-layer architecture (CLI, daemon, browser control), inter-process communication (IPC) mechanisms, and session management. 

`agent-browser` is built as a high-performance native Rust tool designed to be fast, secure, and compatible with AI agent workflows. It significantly reduces latency compared to Node.js-based alternatives, with warm CLI command latency cut to approximately 1ms.

For detailed information about specific components:
- CLI implementation details: see [CLI Client (Rust) (3.2)]()
- Daemon implementation: see [Daemon Layer (3.3)]()
- Browser control specifics: see [Browser Control (3.4)]()
- Communication protocol details: see [Communication Protocol (3.5)]()

Sources:
- [cli/src/main.rs:1-45]()
- [cli/src/native/daemon.rs:23-165]()

## Architecture Layers

`agent-browser` is structured as a client-server system with three distinct layers. The CLI acts as a lightweight frontend that communicates with a persistent background daemon via a JSON-based protocol.

### High-Level Component Interaction

The following diagram bridges the natural language command space to the code entities responsible for execution across the CLI, daemon, browser control, and transport layers.

```mermaid
graph TB
    subgraph CLI_Space["CLI Layer (Rust)"]
        direction TB
        CLI_BIN["main.rs::main"]
        FLAGS["flags.rs::Flags"]
        COMMANDS["commands.rs::parse_command"]
        CONN_MGR["connection.rs::send_command"]
        OUTPUT["output.rs::print_response_with_opts"]
    end
    
    subgraph DAEMON_Space["Daemon Layer (Rust)"]
        direction TB
        SERVER["daemon.rs::run_socket_server"]
        D_STATE["actions.rs::DaemonState"]
        NATIVE_D["daemon.rs::run_daemon"]
        EXEC["actions.rs::execute_command"]
        STREAM["stream.rs::StreamServer"]
    end
    
    subgraph BROWSER_Space["Browser Control"]
        direction TB
        CDP_C["cdp/client.rs::CdpClient"]
        PROVIDERS["providers.rs::connect_provider"]
        CHROME["cdp/chrome.rs::ChromeProcess"]
    end
    
    subgraph IPC_Transport["IPC Mechanisms"]
        UNIX["UnixDomainSockets(.sock)"]
        TCP["TCPSockets(.port/Windows)"]
    end
    
    CLI_BIN --> FLAGS
    FLAGS --> COMMANDS
    COMMANDS --> CONN_MGR
    CONN_MGR --> IPC_Transport
    IPC_Transport --> SERVER
    SERVER --> D_STATE
    SERVER --> EXEC
    EXEC --> CDP_C
    NATIVE_D --> STREAM
    CDP_C --> CHROME
    CDP_C --> PROVIDERS
    EXEC --> OUTPUT
```

Sources:
- [cli/src/main.rs:20-45]()
- [cli/src/native/daemon.rs:23-165]()
- [cli/src/native/cdp/chrome.rs:15-27]()
- [cli/src/connection.rs:24-51]()

### Layer 1: CLI Client (Rust)

The CLI client is a native Rust binary providing the user-facing interface. It handles configuration merging from multiple sources (environment variables, config files, and CLI flags) and manages the daemon lifecycle.

| Component | File | Purpose |
|-----------|------|---------|
| Entry point | [cli/src/main.rs:20-45]() | Orchestrates command parsing, flag processing, and connection. |
| Command Parser | [cli/src/commands.rs:92-180]() | Validates and normalizes top-level commands like `open`, `click`, and `snapshot`. |
| Connection Mgr | [cli/src/connection.rs:101-141]() | Locates or creates the daemon socket directory using `get_socket_dir`. |
| Flag Processor | [cli/src/flags.rs:54-108]() | Merges `Config` structs from `agent-browser.json` and CLI arguments. |

Sources:
- [cli/src/main.rs:1-45]()
- [cli/src/commands.rs:92-180]()
- [cli/src/flags.rs:54-108]()
- [cli/src/connection.rs:101-141]()

### Layer 2: Daemon (Native Rust)

The daemon is a persistent background process that maintains the browser instance and executes commands. 

*   **Native Rust Daemon**: The system is 100% native Rust. The daemon is started via `run_daemon` [cli/src/native/daemon.rs:23]().
*   **Process Coordination**: It writes its PID [cli/src/native/daemon.rs:66-67]() and version [cli/src/native/daemon.rs:69-70]() to the socket directory to allow CLI synchronization.
*   **Runtime Streaming**: Includes a `StreamServer` [cli/src/native/daemon.rs:107-125]() for real-time viewport and activity streaming to the dashboard.
*   **Lifecycle Management**: Supports an `idle_timeout` [cli/src/native/daemon.rs:131]() for automatic shutdown after inactivity, defaulting to 1 hour [cli/src/native/daemon.rs:175]().
*   **Debug Logging**: Redirects `stderr` to a session-specific `.log` file when `AGENT_BROWSER_DEBUG` is set [cli/src/native/daemon.rs:33-47]().

Sources:
- [cli/src/native/daemon.rs:23-175]()
- [cli/src/connection.rs:189-207]()

### Layer 3: Browser Control

This layer abstracts the underlying automation engine and browser instance.

- **Chrome Process Management**: `ChromeProcess` handles the lifecycle of the browser, including clean termination of process groups on Unix to prevent orphaned helper processes [cli/src/native/cdp/chrome.rs:63-77]().
- **CDP Discovery**: Automatically discovers the WebSocket URL for Chrome instances [cli/src/native/cdp/chrome.rs:12]() and `discover_cdp_url` [cli/src/native/cdp/discovery.rs:1-15]().
- **Resource Cleanup**: Automatically removes temporary user data directories and NSS home directories on drop [cli/src/native/cdp/chrome.rs:109-133]().
- **Linux Xvfb Support**: Auto-starts a private `XvfbServer` for headed mode on displayless Linux hosts [cli/src/native/cdp/chrome.rs:135-153]().

Sources:
- [cli/src/native/cdp/chrome.rs:15-162]()
- [cli/src/native/mod.rs:1-50]()

## Inter-Process Communication

### Connection Lifecycle

The CLI ensures a daemon is available for the requested session before sending commands. The sequence below details how commands flow through core codebase modules from the client entry point to the browser automation layer.

```mermaid
sequenceDiagram
    participant CLI as "connection.rs::send_command"
    participant D as "daemon.rs::run_socket_server"
    participant A as "actions.rs::execute_command"
    participant CP as "chrome.rs::ChromeProcess"
    participant CDP as "client.rs::CdpClient"

    CLI->>D: "JSON Request"
    Note over D: "Socket Dispatch"
    D->>A: "Dispatch Command"
    alt Browser Not Started
        A->>CP: "launch_chrome()"
        CP-->>A: "ws_url"
    end
    A->>CDP: "send_command()"
    CDP-->>A: "CDP Response"
    A-->>D: "Response"
    D-->>CLI: "JSON Response"
```

Sources:
- [cli/src/connection.rs:24-44]()
- [cli/src/native/daemon.rs:135-144]()
- [cli/src/native/actions.rs:14-20]()

### Transport Details

| Platform | Mechanism | Location / Discovery |
|----------|-----------|----------------------|
| **Unix** | Unix Domain Socket | `{socket_dir}/{session}.sock` [cli/src/connection.rs:144-146]() |
| **Windows** | TCP Loopback | Port stored in `{socket_dir}/{session}.port` [cli/src/connection.rs:177-181]() |

The daemon manages sidecar files in the socket directory to track state, including `.pid`, `.version`, and `.stream` files [cli/src/connection.rs:148-158]().

Sources:
- [cli/src/connection.rs:144-182]()
- [cli/src/native/daemon.rs:66-91]()

## Session Management

### The Session Model
`agent-browser` uses a multi-session model where each session name maps to a unique daemon/browser instance.

- **Session Isolation**: Each session has its own PID and socket files [cli/src/connection.rs:144-158]().
- **Namespace Support**: Sessions can be grouped into namespaces via `AGENT_BROWSER_NAMESPACE` to avoid collisions [cli/src/connection.rs:133-138]().
- **State Cleaning**: The daemon can automatically clean up expired state files based on `AGENT_BROWSER_STATE_EXPIRE_DAYS` [cli/src/native/daemon.rs:92-98]().
- **Stale File Cleanup**: The `cleanup_stale_files` function ensures dead session artifacts are removed [cli/src/connection.rs:161-182]().

Sources:
- [cli/src/connection.rs:99-182]()
- [cli/src/native/daemon.rs:66-98]()

## Command Flow and Data Security

### End-to-End Command Execution
1.  **Request**: CLI parses arguments into a request structure [cli/src/connection.rs:26-31]().
2.  **Processing**: The daemon's `run_socket_server` accepts the connection and dispatches the command to `execute_command` [cli/src/native/daemon.rs:135-144]() via `actions.rs` [cli/src/native/actions.rs:14-20]().
3.  **CDP Interaction**: Commands are routed through `CdpClient` to the browser instance [cli/src/native/cdp/client.rs:200-205]().
4.  **Validation**: Commands are validated for correct session names and argument values before being sent to the daemon [cli/src/commands.rs:92-180]().
5.  **Output**: The daemon returns a structured response [cli/src/connection.rs:34-44]() which the CLI prints to stdout, optionally formatted as JSON [cli/src/main.rs:50-60]().

Sources:
- [cli/src/main.rs:50-60]()
- [cli/src/commands.rs:92-180]()
- [cli/src/connection.rs:24-44]()
- [cli/src/native/daemon.rs:135-144]()
- [cli/src/native/actions.rs:14-20]()

---

# Page: CLI Client (Rust)

# CLI Client (Rust)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/src/commands.rs](cli/src/commands.rs)
- [cli/src/connection.rs](cli/src/connection.rs)
- [cli/src/flags.rs](cli/src/flags.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/output.rs](cli/src/output.rs)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



The CLI client is the primary user-facing component of agent-browser, implemented in Rust for zero-overhead execution and cross-platform distribution. It handles command-line argument parsing, configuration loading, daemon lifecycle management, and output formatting. The client communicates with the daemon layer via IPC (Unix sockets or TCP) to execute browser automation commands.

For the daemon layer architecture that the CLI communicates with, see [3.3 Daemon Layer](). For the communication protocol details, see [3.5 Communication Protocol]().

---

## Entry Point and Execution Flow

The CLI client begins execution at `cli/src/main.rs`. The `main` function orchestrates several initialization steps before command execution:

**Initialization Sequence:**

1.  **Daemon Mode Detection** - If the `AGENT_BROWSER_DAEMON` environment variable is set, the process executes the native Rust daemon logic instead of the client logic `[cli/src/main.rs:373-384]()`.
2.  **Argument Collection** - Parse command-line arguments and flags via `parse_flags` `[cli/src/main.rs:386-388]()`.
3.  **Help/Version Handling** - Short-circuit for `--help` or `--version` flags `[cli/src/main.rs:390-406]()`.
4.  **Lifecycle Commands** - Executes standalone operations like `install` `[cli/src/main.rs:40-40]`, `upgrade` `[cli/src/main.rs:44-44]`, or diagnostics `[cli/src/main.rs:6-6]()`.
5.  **Interactive Confirmations** - If a command requires user approval (e.g., destructive actions gated by policy), the client enters an interactive loop `[cli/src/main.rs:135-188]()`.

### CLI Execution Flow and Code Entity Mapping
Title: "CLI Execution Flow"
```mermaid
flowchart TB
    START["main() in cli/src/main.rs"]
    DAEMON_CHECK{"AGENT_BROWSER_DAEMON env var set?"}
    DAEMON_MODE["Run native daemon: native::daemon::run_daemon()"]
    PARSE_ARGS["Parse arguments and flags: flags::parse_flags()"]
    HELP_CHECK{"--help or --version?"}
    PRINT_HELP["output::print_help() or output::print_version()"]
    INSTALL_CHECK{"Command is 'install'?"}
    RUN_INSTALL["install::run_install()"]
    UPGRADE_CHECK{"Command is 'upgrade'?"}
    RUN_UPGRADE["upgrade::run_upgrade()"]
    PARSE_CMD["Parse command: commands::parse_command()"]
    ENSURE_DAEMON["connection::ensure_daemon()"]
    SEND_CMD["connection::send_command()"]
    INTERACTIVE{"Interactive Confirmation?"}
    RUN_CONFIRM["run_interactive_confirmations()"]
    PRINT_RESP["output::print_response_with_opts()"]
    EXIT["std::process::exit()"]

    START --> DAEMON_CHECK
    DAEMON_CHECK -->|Yes| DAEMON_MODE
    DAEMON_CHECK -->|No| PARSE_ARGS
    PARSE_ARGS --> HELP_CHECK
    HELP_CHECK -->|Yes| PRINT_HELP
    PRINT_HELP --> EXIT
    HELP_CHECK -->|No| INSTALL_CHECK
    INSTALL_CHECK -->|Yes| RUN_INSTALL
    RUN_INSTALL --> EXIT
    INSTALL_CHECK -->|No| UPGRADE_CHECK
    UPGRADE_CHECK -->|Yes| RUN_UPGRADE
    RUN_UPGRADE --> EXIT
    UPGRADE_CHECK -->|No| PARSE_CMD
    PARSE_CMD --> ENSURE_DAEMON
    ENSURE_DAEMON --> SEND_CMD
    SEND_CMD --> INTERACTIVE
    INTERACTIVE -->|Yes| RUN_CONFIRM
    INTERACTIVE -->|No| PRINT_RESP
    RUN_CONFIRM --> PRINT_RESP
    PRINT_RESP --> EXIT
```
Sources: `[cli/src/main.rs:135-188]`, `[cli/src/main.rs:358-1004]`, `[cli/src/flags.rs:256-587]()`

---

## Command Parsing

The command parser transforms cleaned command-line arguments into structured JSON commands that conform to the daemon protocol. The parser is implemented in `cli/src/commands.rs` `[cli/src/commands.rs:1-180]()`.

### Parse Error Types

The parser uses a typed error system `ParseError` `[cli/src/commands.rs:11-31]()` to provide contextual error messages:

| Error Type | Triggered When | Example |
| :--- | :--- | :--- |
| `UnknownCommand` | Command does not exist | `agent-browser foobar` `[cli/src/commands.rs:13-13]()` |
| `UnknownSubcommand` | Subcommand invalid for command | `agent-browser webmcp invalid` `[cli/src/commands.rs:15-18]()` |
| `MissingArguments` | Required arguments missing | `agent-browser click` (no selector) `[cli/src/commands.rs:20-23]()` |
| `InvalidValue` | Argument has invalid format | `agent-browser open --headers 'bad-json'` `[cli/src/commands.rs:24-28]()` |
| `InvalidSessionName` | Session name contains path traversal | `agent-browser --session-name ../etc` `[cli/src/commands.rs:30-30]()` |

### Command Structure

Commands are parsed into JSON objects with a consistent structure using `gen_id()` `[cli/src/commands.rs:63-72]()` for request tracking. The parser normalizes navigation URLs to ensure schemes like `https://` are present if omitted by the user `[cli/src/commands.rs:76-90]()`.

### Cookie Parsing
The CLI supports advanced cookie ingestion via `parse_curl_cookies` `[cli/src/commands.rs:193-219]()`, which can auto-detect JSON arrays, cURL command dumps, or bare HTTP headers.

### Command Parsing Pipeline
Title: "Command Parsing Pipeline"
```mermaid
flowchart LR
    ARGS["Raw args: ['click', '@e1', '--new-tab']"]
    PARSE["commands::parse_command(args, flags)"]
    CMD_MATCH{"Match command"}
    CLICK["click handler"]
    WEBMCP["webmcp handler"]
    CHAT["chat handler"]
    JSON["JSON command object: {id, action, selector, newTab}"]
    ERROR["commands::ParseError::format()"]
    
    ARGS --> PARSE
    PARSE --> CMD_MATCH
    CMD_MATCH -->|"'click'"| CLICK
    CMD_MATCH -->|"'webmcp'"| WEBMCP
    CMD_MATCH -->|"'chat'"| CHAT
    CLICK --> JSON
    WEBMCP --> JSON
    CHAT --> JSON
    CMD_MATCH -->|"error"| ERROR
```
Sources: `[cli/src/commands.rs:11-180]`, `[cli/src/commands.rs:193-219]()`

---

## Flag Processing and Configuration System

The flag processing system implements a multi-tier configuration precedence model. The `Flags` struct aggregates settings from multiple configuration layers `[cli/src/flags.rs:207-254]()`.

### Configuration Precedence

1.  **Built-in defaults** (hardcoded in `Flags` struct) `[cli/src/flags.rs:207-254]()`.
2.  **User config file** (`~/.agent-browser/config.json`) `[cli/src/flags.rs:8-9]()`.
3.  **Project config file** (`./agent-browser.json`) `[cli/src/flags.rs:10-10]()`.
4.  **Environment variables** (`AGENT_BROWSER_*`).
5.  **Command-line flags** (`--headed`, `--json`, etc.).

### Configuration Loading

The `Config` struct `[cli/src/flags.rs:56-108]()` uses `serde` for deserialization. The `merge` method `[cli/src/flags.rs:111-175]()` defines how different configuration levels are combined, including handling complex types like `PluginConfig` `[cli/src/flags.rs:108-108]()`.

**Idle Timeout Parsing**: The CLI supports human-readable timeouts (e.g., "10s", "3m", "1h") which are converted to milliseconds via `parse_idle_timeout` `[cli/src/flags.rs:14-37]()`.

Sources: `[cli/src/flags.rs:8-175]`, `[cli/src/flags.rs:207-254]()`

---

## Output Formatting

The output system formats daemon responses for human or machine consumption via `OutputOptions` `[cli/src/output.rs:20-34]()`.

### Content Boundaries

Content boundaries protect AI agents from prompt injection by wrapping page content in cryptographic boundary markers. The nonce is generated once per process using a CSPRNG (`getrandom`) `[cli/src/output.rs:8-17]()`.

**Boundary Format** `[cli/src/output.rs:61-76]()`:
```
--- AGENT_BROWSER_PAGE_CONTENT nonce=a3f9e2... origin=https://example.com ---
<page content here>
--- END_AGENT_BROWSER_PAGE_CONTENT nonce=a3f9e2... ---
```

### Output Truncation

The `truncate_if_needed` function `[cli/src/output.rs:36-59]()` limits output character count to prevent token limit exhaustion in LLM contexts. It uses `char_indices()` to find the byte offset of the limit-th character to remain UTF-8 aware `[cli/src/output.rs:46-55]()`.

### Response Formatting Dispatch

The CLI includes specialized formatters for different data types:
*   **Storage**: Formats `localStorage` entries via `format_storage_text` `[cli/src/output.rs:102-118]()`.
*   **Streaming**: Formats WebSocket streaming status via `format_stream_status_text` `[cli/src/output.rs:120-149]()`.
*   **WebMCP**: Formats experimental tool lists and invocation results via `format_webmcp_text` `[cli/src/output.rs:151-184]()`.

Sources: `[cli/src/output.rs:8-59]`, `[cli/src/output.rs:61-184]()`

---

## Connection Management

The CLI coordinates daemon lifecycle through `ensure_daemon` and `send_command` in `cli/src/connection.rs`.

### Socket Management

The CLI determines the base directory for IPC files via `get_socket_dir()` `[cli/src/connection.rs:101-141]()`, prioritizing `AGENT_BROWSER_SOCKET_DIR` then `XDG_RUNTIME_DIR`.

*   **Unix**: Uses Unix domain sockets (`.sock` files) via `get_socket_path` `[cli/src/connection.rs:144-146]()`.
*   **Windows**: Uses TCP sockets on a port derived from the session name hash.

### Daemon Lifecycle

The `cleanup_stale_files` function `[cli/src/connection.rs:161-182]()` removes orphaned `.pid`, `.sock`, `.version`, and `.config` files. The CLI verifies if a daemon is actually running using `is_pid_alive` `[cli/src/connection.rs:189-207]()`.

### Request/Response Protocol

Requests are serialized into a `Request` struct `[cli/src/connection.rs:26-31]()` and responses are deserialized into a `Response` struct `[cli/src/connection.rs:34-44]`. The `Connection` enum `[cli/src/connection.rs:47-51]` abstracts over Unix and TCP streams to provide a unified `Read`/`Write` interface `[cli/src/connection.rs:53-79]()`.

Sources: `[cli/src/connection.rs:26-51]`, `[cli/src/connection.rs:101-146]`, `[cli/src/connection.rs:161-207]()`

---

# Page: Daemon Layer

# Daemon Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/actions.rs](cli/src/native/actions.rs)
- [cli/src/native/browser.rs](cli/src/native/browser.rs)
- [cli/src/native/cdp/chrome.rs](cli/src/native/cdp/chrome.rs)
- [cli/src/native/cdp/client.rs](cli/src/native/cdp/client.rs)
- [cli/src/native/daemon.rs](cli/src/native/daemon.rs)
- [cli/src/native/e2e_tests.rs](cli/src/native/e2e_tests.rs)

</details>



The Daemon Layer implements a persistent background server process that manages browser instances, processes commands from CLI clients via IPC, and maintains session state. This architecture enables fast command execution by eliminating browser startup overhead and allows stateful browser sessions to persist between commands.

---

## Architecture Overview

The daemon layer primarily consists of a native Rust daemon using direct CDP. It provides a standardized IPC interface and command processing semantics, ensuring that browser sessions remain alive even after the CLI client exits.

**Daemon Coordination and Lifecycle**

```mermaid
graph TB
    subgraph "CLI Entry"
        CLI["CLI Client<br/>main.rs"]
        ENSURE["ensure_daemon()<br/>connection.rs"]
    end
    
    subgraph "Daemon Process"
        RUSTPROC["run_daemon()<br/>daemon.rs"]
    end
    
    subgraph "IPC Transports"
        UNIX["Unix Domain Socket<br/>{session}.sock"]
        TCP["TCP Socket (Windows)<br/>127.0.0.1:{port}"]
        PID["PID File<br/>{session}.pid"]
    end
    
    subgraph "Internal Components"
        EXEC["execute_command()<br/>actions.rs"]
        STREAM["StreamServer<br/>stream/mod.rs"]
        MGR["BrowserManager<br/>browser.rs"]
        CDP["CdpClient<br/>cdp/client.rs"]
    end
    
    CLI --> ENSURE
    ENSURE --> RUSTPROC
    
    RUSTPROC --> UNIX
    RUSTPROC --> TCP
    RUSTPROC --> PID
    
    RUSTPROC --> EXEC
    EXEC --> MGR
    MGR --> CDP
    RUSTPROC --> STREAM
```

Sources: [cli/src/native/daemon.rs:23-165](), [cli/src/native/cdp/client.rs:158-173](), [cli/src/native/actions.rs:1-48]()

---

## Native Rust Daemon Implementation

The native daemon is the core background process. It is triggered when the binary is executed with the internal daemon flag, typically initiated by `ensure_daemon` in the CLI.

### Lifecycle Management
The daemon lifecycle is managed in `run_daemon` [cli/src/native/daemon.rs:23-165](). It performs the following steps:
1. **Log Redirection**: On Unix, if `AGENT_BROWSER_DEBUG` is set, stderr is redirected to `{session}.log` [cli/src/native/daemon.rs:32-47](). Otherwise, it is redirected to `/dev/null` to prevent crashes if the parent CLI drops the pipe [cli/src/native/daemon.rs:53-63]().
2. **PID & Versioning**: Writes its process ID to `{session}.pid` [cli/src/native/daemon.rs:66-67]() and the package version to `{session}.version` [cli/src/native/daemon.rs:69-70]().
3. **State Cleanup**: Optionally runs `state_clean` if `AGENT_BROWSER_STATE_EXPIRE_DAYS` is configured [cli/src/native/daemon.rs:92-98]().
4. **Stream Server**: Starts a `StreamServer` via `StreamServer::start_without_client` to handle WebSocket previews and dashboard data [cli/src/native/daemon.rs:100-125]().
5. **Socket Server**: Enters the main socket server loop to handle incoming IPC commands [cli/src/native/daemon.rs:135-144]().
6. **Idle Timeout**: The daemon monitors inactivity via `IdleActivity` and shuts down automatically based on idle timeout rules [cli/src/native/daemon.rs:127-131](), [cli/src/native/daemon.rs:175-183]().

### StreamServer and WebSocket Protocol
The `StreamServer` provides a real-time observation interface.

- **Dual Protocol Support**: The server dispatches incoming connections between WebSocket (for streaming) and HTTP (for dashboard assets/API).
- **Screencasting**: It manages the CDP screencast lifecycle. It listens for frame events and broadcasts them to connected WebSocket clients.
- **Status Broadcasting**: It broadcasts status messages containing the current engine, connected state, and recording status.
- **Pacing Mechanisms**: Supports pacing to ensure clients receive the freshest frames without building backlogs.

Sources: [cli/src/native/daemon.rs:23-165](), [cli/src/native/cdp/client.rs:158-173]()

---

## IPC Mechanisms

The daemon supports two IPC transports to facilitate communication with the CLI client.

### Unix Domain Sockets
On Unix-like systems, the daemon listens via a Unix domain socket located at `{session}.sock` [cli/src/native/daemon.rs:74-79]().

### TCP Sockets (Windows)
On Windows, the daemon uses TCP on `127.0.0.1`.
- **Port Resolution**: The client resolves the port by reading the `{session}.port` file written by the daemon [cli/src/native/daemon.rs:81-84]().
- **Cleanup**: The daemon ensures stale port files and sockets are removed upon startup [cli/src/native/daemon.rs:76-90]().

Sources: [cli/src/native/daemon.rs:72-90](), [cli/src/native/daemon.rs:146-153]()

---

## Process Coordination

### The `ensure_daemon` Flow
The CLI client ensures a daemon is active before sending any command.

```mermaid
sequenceDiagram
    participant CLI as "CLI Client (main.rs)"
    participant CONN as "connection.rs"
    participant FS as "Filesystem"
    participant D as "Daemon Process (daemon.rs)"

    CLI->>CONN: "ensure_daemon(session, opts)"
    CONN->>CONN: "Check is_pid_alive(pid)"
    alt Already Running
        CONN-->>CLI: "DaemonResult { already_running: true }"
    else Not Running
        CONN->>FS: "cleanup_stale_files(session)"
        CONN->>FS: "Command::spawn(daemon_args)"
        loop Poll for socket/port
            CONN->>CONN: "attempt connection"
            alt Connected
                CONN-->>CLI: "DaemonResult { already_running: false }"
            else Timeout (5s)
                CONN-->>CLI: "Error"
            end
        end
    end
```

Sources: [cli/src/native/daemon.rs:23-165]()

### Chrome Process Management
The daemon directly manages the browser lifecycle through `ChromeProcess` [cli/src/native/cdp/chrome.rs:15-27]().
- **Process Group Termination**: On Unix, `ChromeProcess::kill` uses process group IDs (`pgid`) to ensure all helper processes (GPU, renderer, utility) are terminated [cli/src/native/cdp/chrome.rs:64-77]().
- **Wait or Kill**: The daemon attempts to let Chrome exit gracefully to flush cookies before force-killing after a timeout [cli/src/native/cdp/chrome.rs:93-106]().
- **Xvfb Support**: On Linux, the daemon can auto-start a private `XvfbServer` for headed mode on displayless hosts [cli/src/native/cdp/chrome.rs:149-153]().

Sources: [cli/src/native/cdp/chrome.rs:15-27](), [cli/src/native/cdp/chrome.rs:64-77](), [cli/src/native/cdp/chrome.rs:93-106](), [cli/src/native/cdp/chrome.rs:149-153]()

---

## Dashboard and API Server

The daemon provides integration with the Next.js dashboard.

- **Idle Activity Tracking**: Dashboard input resets the idle activity timer, preventing the daemon from shutting down while a human is interacting via the preview [cli/src/native/daemon.rs:127-144]().
- **Session Metadata**: The daemon maintains `.engine`, `.provider`, and `.extensions` files in the socket directory to share session configuration with the dashboard and CLI [cli/src/native/daemon.rs:88-90]().
- **Security**: WebSocket connections from browser clients are restricted to local loopback origins to prevent unauthorized cross-origin access [cli/src/native/cdp/client.rs:200-205]().

Sources: [cli/src/native/daemon.rs:88-90](), [cli/src/native/daemon.rs:127-144](), [cli/src/native/cdp/client.rs:200-205]()

---

# Page: Browser Control

# Browser Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/browser.rs](cli/src/native/browser.rs)
- [cli/src/native/cdp/chrome.rs](cli/src/native/cdp/chrome.rs)
- [cli/src/native/cdp/client.rs](cli/src/native/cdp/client.rs)
- [cli/src/native/cdp/discovery.rs](cli/src/native/cdp/discovery.rs)
- [cli/src/native/cdp/lightpanda.rs](cli/src/native/cdp/lightpanda.rs)
- [cli/src/native/cdp/mod.rs](cli/src/native/cdp/mod.rs)
- [cli/src/native/cdp/windows_process.rs](cli/src/native/cdp/windows_process.rs)
- [cli/src/native/daemon.rs](cli/src/native/daemon.rs)

</details>



This document explains the browser control layer of agent-browser, which manages browser instances, pages, contexts, and interactions. In the Rust-based native daemon, this is primarily handled by the `BrowserManager` struct and the `DaemonState` which coordinates multiple backends including Playwright-compatible CDP (Chrome/Lightpanda) and cloud browser providers.

## BrowserManager Struct

The `BrowserManager` struct is the central abstraction for CDP-based browser operations in the native daemon. It maintains the `CdpClient` [cli/src/native/cdp/client.rs:158-173](), the underlying browser process (`ChromeProcess` [cli/src/native/cdp/chrome.rs:15-27]() or `LightpandaProcess` [cli/src/native/cdp/lightpanda.rs:16-20]()), and tracks page state.

**Key Responsibilities:**
- **Process Management**: Launch and manage browser processes via `ChromeProcess` [cli/src/native/cdp/chrome.rs:15-27]() or `LightpandaProcess` [cli/src/native/cdp/lightpanda.rs:16-20]().
- **Communication**: Maintain the `CdpClient` for WebSocket-based communication with the browser [cli/src/native/daemon.rs:18-18]().
- **Lifecycle Control**: Handles graceful shutdown and cleanup, including killing process groups on Unix to prevent orphaned helper processes [cli/src/native/cdp/chrome.rs:64-77]().
- **Idle Management**: Monitors activity to support auto-shutdown via `IdleTimeout` [cli/src/native/daemon.rs:177-183]().

**Browser Control Entity Mapping**

Title: "Browser Control Entity Mapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        Browser[""The Browser""]
        Tab[""A Tab""]
        Connection[""CDP Connection""]
    end

    subgraph CodeEntitySpace
        BM[""BrowserManager""]
        CP[""ChromeProcess""]
        LP[""LightpandaProcess""]
        CC[""CdpClient""]
        DS[""DaemonState""]
    end

    Browser --- BM
    BM --> CP
    BM --> LP
    Connection --- CC
    DS --> BM
```
Sources: [cli/src/native/cdp/chrome.rs:15-27](), [cli/src/native/cdp/lightpanda.rs:16-20](), [cli/src/native/daemon.rs:14-20]()

## Browser Launch and Lifecycle

The browser lifecycle is managed through specialized launch functions and process wrappers. The system supports standard Chrome, the Lightpanda high-performance engine, and remote CDP connections via providers. Launch options are rigorously validated against incompatible configurations using `validate_launch_options` [cli/src/native/browser.rs:26-77](), `validate_lightpanda_options` [cli/src/native/browser.rs:80-113](), and `validate_obscura_options` [cli/src/native/browser.rs:137-171]().

### Launch Flow

Title: "Browser Launch Flow"
```mermaid
sequenceDiagram
    participant D as "run_daemon"
    participant BM as "BrowserManager"
    participant DP as "DiscoveryPipeline"
    participant CP as "ChromeProcess"

    D->>BM: "launch"
    BM->>CP: "Command::new().spawn()"
    CP-->>BM: "ChromeProcess instance"
    BM->>DP: "discover_cdp_url(host, port)"
    DP->>DP: "fetch_cdp_info (/json/version)"
    DP->>DP: "fetch_cdp_list (/json/list)"
    DP->>DP: "discover_cdp_ws (WebSocket fallback)"
    DP-->>BM: "ws_url"
    BM->>BM: "CdpClient::connect(ws_url)"
    BM-->>D: "BrowserManager initialized"
```

### Discovery Pipeline
The `discover_cdp_url` function [cli/src/native/cdp/discovery.rs:20-26]() implements a robust multi-stage discovery mechanism to find the CDP endpoint:
1. **Primary**: Fetch `/json/version` to get `webSocketDebuggerUrl` [cli/src/native/cdp/discovery.rs:36-47]().
2. **Fallback**: Fetch `/json/list` and look for the `browser` target [cli/src/native/cdp/discovery.rs:49-53]().
3. **Final Fallback**: Attempt a direct WebSocket connection to `ws://host:port/devtools/browser` (required for Chrome 136+ remote debugging) [cli/src/native/cdp/discovery.rs:58-65]().

Sources: [cli/src/native/cdp/chrome.rs:1-107](), [cli/src/native/cdp/discovery.rs:20-175](), [cli/src/native/browser.rs:26-171]()

## Browser Backends

The system abstracts different browser backends through specific process implementations and module bindings.

### ChromeProcess
Standard Chromium-based browser management [cli/src/native/cdp/chrome.rs:15-27](). 
- **Unix Process Groups**: On Unix, it tracks the `pgid` to ensure the entire Chrome tree (GPU, renderer, utility) is terminated [cli/src/native/cdp/chrome.rs:64-77]().
- **Temporary State**: Manages `temp_user_data_dir` and `temp_nss_home` for isolated sessions, ensuring cleanup on drop [cli/src/native/cdp/chrome.rs:33-61]().
- **Headless Display**: On Linux, it can auto-start a private `XvfbServer` with `MIT-MAGIC-COOKIE-1` authentication for headed workloads on displayless hosts [cli/src/native/cdp/chrome.rs:135-153]().

### LightpandaProcess
A lightweight browser engine launched via the `serve` command [cli/src/native/cdp/lightpanda.rs:42-57]().
- **Startup Discovery**: Uses `discover_cdp_url_with_timeout` to wait for the engine to become ready [cli/src/native/cdp/lightpanda.rs:9-13]().
- **Log Draining**: Spawns background threads to drain `stdout` and `stderr` into a bounded `LaunchLogBuffer` so startup errors can be reported [cli/src/native/cdp/lightpanda.rs:59-91]().

Sources: [cli/src/native/cdp/chrome.rs:15-153](), [cli/src/native/cdp/lightpanda.rs:16-216]()

## Daemon Coordination

The `run_daemon` function in [cli/src/native/daemon.rs:23-165]() coordinates the browser lifecycle with the IPC layer.

- **Socket Management**: Writes `.pid`, `.version`, and `.port` (Windows) or `.sock` (Unix) files to the daemon directory to allow CLI clients to discover the running instance [cli/src/native/daemon.rs:66-85]().
- **Stream Server**: Starts a `StreamServer` [cli/src/native/daemon.rs:107-125]() to provide a real-time view of the browser viewport to the dashboard.
- **Auto-Cleanup**: Implements `state_clean` to expire old session data based on `AGENT_BROWSER_STATE_EXPIRE_DAYS` [cli/src/native/daemon.rs:92-98]().

Sources: [cli/src/native/daemon.rs:23-165]()

---

# Page: Communication Protocol

# Communication Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/build.rs](cli/build.rs)
- [cli/src/native/auth.rs](cli/src/native/auth.rs)
- [cli/src/native/browser.rs](cli/src/native/browser.rs)
- [cli/src/native/cdp/chrome.rs](cli/src/native/cdp/chrome.rs)
- [cli/src/native/cdp/client.rs](cli/src/native/cdp/client.rs)
- [cli/src/native/cdp/types.rs](cli/src/native/cdp/types.rs)
- [cli/src/native/cookies.rs](cli/src/native/cookies.rs)
- [cli/src/native/daemon.rs](cli/src/native/daemon.rs)
- [cli/src/native/network.rs](cli/src/native/network.rs)
- [cli/src/native/state.rs](cli/src/native/state.rs)

</details>



This document describes the JSON-based communication protocol used between the CLI client and daemon process. The protocol defines the structure of commands (requests), responses, validation mechanisms, type systems, and the underlying transport infrastructure, including the `CdpClient` WebSocket implementation.

---

## Protocol Overview

The agent-browser communication protocol is a **JSON-based, newline-delimited** protocol operating over IPC channels (Unix domain sockets or TCP). Each message is a complete JSON object terminated by a newline character (`\n`).

### Key Features
- **Command dispatch**: Client sends JSON commands; daemon responds with JSON results [cli/src/connection.rs:24-44]().
- **Bi-directional communication**: Full-duplex over persistent connections managed by the `CdpClient` [cli/src/native/cdp/client.rs:52-70]().
- **Type-safe validation**: Rust-side parsing and serialization using `serde` and `serde_json` [cli/src/connection.rs:2-3]().
- **Session isolation**: Multiple concurrent sessions via unique socket paths managed by `get_socket_dir` [cli/src/connection.rs:101-141]().
- **CdpClient Integration**: Direct browser control via Chrome DevTools Protocol (CDP) over WebSockets [cli/src/native/cdp/client.rs:97-105]().

Sources: [cli/src/connection.rs:2-141](), [cli/src/native/cdp/client.rs:52-105]()

---

## Message Structure

### Request Format
The client serializes commands into a `Request` structure containing an `action` and an `id` [cli/src/connection.rs:24-31]().

- **`id`**: Unique request identifier, generated via `gen_id` [cli/src/commands.rs:63-72]().
- **`action`**: The command verb (e.g., `navigate`, `click`, `screenshot`) [cli/src/connection.rs:28-28]().
- **`extra`**: Flattened `serde_json::Value` containing action-specific parameters [cli/src/connection.rs:29-30]().

### Response Format
The daemon replies with a `Response` struct containing success status and optional data or errors [cli/src/connection.rs:33-44]().

- **`success`**: Boolean indicating if the command executed without error [cli/src/connection.rs:35-35]().
- **`data`**: Optional `serde_json::Value` payload containing command results [cli/src/connection.rs:36-36]().
- **`error`**: Optional string description of the failure [cli/src/connection.rs:37-37]().
- **`code`**: Machine-readable error code for specific failures (e.g., `tab_gone`) [cli/src/connection.rs:41-41]().
- **`warning`**: Optional warning message [cli/src/connection.rs:43-43]().

Sources: [cli/src/connection.rs:24-44](), [cli/src/commands.rs:63-72]()

---

## Command Validation and Parsing

The CLI maps user input and flags to structured JSON commands. This involves merging global configuration with command-specific parameters.

### Validation Logic
1. **Command Mapping**: The CLI identifies the command and subcommands, returning `ParseError` for invalid inputs [cli/src/commands.rs:11-31]().
2. **Flag Processing**: The `Config` struct manages merging hierarchy from `agent-browser.json`, environment variables, and CLI flags [cli/src/flags.rs:54-108](), [cli/src/flags.rs:111-175]().
3. **Session Name Validation**: Session names are checked via `is_valid_session_name` to prevent path traversal [cli/src/commands.rs:7-7](), [cli/src/validation.rs:1-18]().
4. **URL Normalization**: Bare hostnames are converted to HTTPS via `normalize_navigation_url` [cli/src/commands.rs:76-90]().

### Command Mapping Diagram

Diagram: Command Parsing Pipeline from Natural Language to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        INPUT["'agent-browser open google.com'"]
    end

    subgraph "CodeEntitySpace"
        PARSER["commands_rs_parse_command"]
        FLAGS["flags_rs_config_merge"]
        VALIDATOR["validation_rs_is_valid_session_name"]
        INPUT -.-> PARSER
        PARSER --> VALIDATOR
        PARSER --> FLAGS
        FLAGS --> SEND["connection_rs_send_command"]
        
        subgraph "ProtocolDispatch"
            SEND -- "Request Struct" --> JSON_OUT["JSON: {id, action: 'launch', ...}"]
        end
    end
```

Sources: [cli/src/commands.rs:11-90](), [cli/src/flags.rs:54-175](), [cli/src/connection.rs:24-31]()

---

## Type System and CDP Protocol Generation

Agent-browser uses a build-time code generator (`cli/build.rs`) to parse CDP specification files (`browser_protocol.json` and `js_protocol.json`) located in `cdp-protocol/`, converting raw JSON definitions into type-safe Rust structures [cli/build.rs:24-88]().

### Type System Characteristics
- **Dynamic Type Coercion**: CDP implementations like Lightpanda send numeric node IDs or child IDs in accessibility tree responses, whereas Chrome sends strings. The `string_or_int` and `opt_vec_string_or_int` helper functions handle deserializing values that may be either strings or integers [cli/src/native/cdp/types.rs:4-47]().
- **Generated Envelopes**: `CdpCommand`, `CdpMessage`, and `CdpError` define the standard JSON-RPC envelope used over WebSockets [cli/src/native/cdp/types.rs:53-80]().
- **Domain Mappings**: Protocol domains (`Target`, `Page`, `Runtime`, `Network`) generate strongly typed parameter and result structs with camelCase JSON field remapping [cli/src/native/cdp/types.rs:103-232]().

### Type Generation and Mapping Diagram

Diagram: CDP Protocol Code Generation and Type Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SPEC["'cdp-protocol/*.json'"]
    end

    subgraph "CodeEntitySpace"
        BUILD["build_rs_main"]
        GEN["build_rs_generate_domain"]
        TYPES["types_rs_cdp_command"]
        SPEC -.-> BUILD
        BUILD --> GEN
        GEN --> TYPES
        TYPES --> CLIENT["client_rs_send_command"]
    end
```

Sources: [cli/build.rs:24-88](), [cli/src/native/cdp/types.rs:4-232]()

---

## Transport Layer: CdpClient Infrastructure

The `CdpClient` manages the low-level WebSocket connection to the browser's Chrome DevTools Protocol (CDP) endpoint. It handles message multiplexing, keepalives, and asynchronous response tracking.

### CdpClient Architecture

Diagram: CdpClient WebSocket Infrastructure and Task Management
```mermaid
graph TB
    subgraph "CdpClientInfrastructure"
        WS_TX["ws_tx (Arc Mutex SplitSink)"]
        PENDING["pending (PendingMap)"]
        READER["Reader Task (tokio::spawn)"]
        KEEPALIVE["Keepalive Task (tokio::spawn)"]
        PRIVATE["private_sessions (PrivateSessions)"]
    end

    subgraph "BrowserEndpoint"
        BROWSER["CDP WebSocket"]
    end

    WS_TX -- "CdpCommand (JSON)" --> BROWSER
    BROWSER -- "Message::Text / Message::Binary" --> READER
    READER -- "Match ID" --> PENDING
    READER -- "Match Session" --> PRIVATE
    READER -- "Broadcast" --> EVENT_TX["event_tx (broadcast)"]
    KEEPALIVE -- "Message::Ping" --> BROWSER
```

### Key Components
- **`PendingMap`**: A `HashMap<u64, oneshot::Sender<CdpMessage>>` that tracks outgoing commands. When a response with a matching ID arrives, the sender resolves the original future [cli/src/native/cdp/client.rs:22-22](), [cli/src/native/cdp/client.rs:166-166]().
- **Reader Task**: A dedicated `tokio` task that polls the WebSocket. It handles both `Text` and `Binary` frames (required for remote proxies like Browserless) [cli/src/native/cdp/client.rs:8-17]().
- **Keepalive**: Sends WebSocket `Ping` frames every 30 seconds (`WS_KEEPALIVE_INTERVAL_SECS`) to prevent intermediate proxies from dropping idle connections [cli/src/native/cdp/client.rs:48-50]().
- **Private Sessions**: A `HashMap` allowing specific sessions (e.g., for screencasting) to receive events via a private `mpsc` channel instead of the global broadcast [cli/src/native/cdp/client.rs:34-40]().

Sources: [cli/src/native/cdp/client.rs:8-178]()

---

## Connection Management

The daemon operates a socket server to receive commands from the CLI or dashboard.

### Transport Selection
- **Unix**: Uses `UnixStream` connecting to `.sock` files in the directory returned by `get_daemon_socket_dir` [cli/src/native/daemon.rs:24-27](), [cli/src/native/daemon.rs:74-74]().
- **Windows**: Uses `TcpStream`, where the server writes a `.port` file for the client to discover the connection point [cli/src/native/daemon.rs:82-84]().

### State and Authentication Protocol
The protocol extends to encrypted storage for sessions and credentials.
- **State Serialization**: `StorageState` captures cookies and `OriginStorage` (localStorage/sessionStorage) [cli/src/native/state.rs:18-39]().
- **Authentication**: `AuthProfile` structs are encrypted using AES-256-GCM before being stored as JSON envelopes [cli/src/native/auth.rs:9-26](), [cli/src/native/auth.rs:151-182]().
- **Encryption Key**: Derived from `AGENT_BROWSER_ENCRYPTION_KEY` or a local `.encryption-key` file [cli/src/native/auth.rs:57-112]().

Sources: [cli/src/native/daemon.rs:24-84](), [cli/src/native/state.rs:18-39](), [cli/src/native/auth.rs:9-182]()

---

# Page: Build Dependencies and Cargo Manifest

# Build Dependencies and Cargo Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/Cargo.lock](cli/Cargo.lock)
- [cli/Cargo.toml](cli/Cargo.toml)
- [cli/build.rs](cli/build.rs)
- [cli/src/native/auth.rs](cli/src/native/auth.rs)
- [cli/src/native/cdp/types.rs](cli/src/native/cdp/types.rs)
- [cli/src/native/cookies.rs](cli/src/native/cookies.rs)
- [cli/src/native/network.rs](cli/src/native/network.rs)
- [cli/src/native/state.rs](cli/src/native/state.rs)

</details>



## Purpose and Scope
This section details the build configuration, dependency graph, compilation profiles, and build-time code generation scripts for the `agent-browser` Rust crate (`cli/`). It provides a comprehensive reference for how external crates like `tokio`, `rustls`, `aes-gcm`, and `image` are integrated, how platform-specific dependencies are handled, and how `build.rs` handles asset embedding and CDP protocol parsing.

Sources: `[cli/Cargo.toml:1-73]`, `[cli/build.rs:1-88]`

---

## 1. Rust Crate Layout and Package Metadata

The `agent-browser` Rust package is defined in `cli/Cargo.toml` as a binary and library utility (`agent-browser`) targeting edition 2021 [cli/Cargo.toml:1-12](). It is structured to act as a fast, low-overhead CLI client and native daemon for AI-driven browser automation.

```mermaid
graph TD
    A["cli/Cargo.toml"] --> B["Build Dependencies (build.rs)"]
    A --> C["Target Dependencies (unix/windows)"]
    A --> D["Core Dependencies (tokio, rustls, aes-gcm)"]
    B --> E["packages/dashboard/out"]
    B --> F["cdp-protocol/*.json"]
    C --> G["libc / windows-sys"]
    D --> H["CDP Client & WebSocket"]
    D --> I["State Encryption & Storage"]
```
*Figure 1: Cargo manifest dependency and build integration flow.*

Sources: `[cli/Cargo.toml:1-12]`, `[cli/build.rs:6-21]`

---

## 2. Cargo.toml Dependency Graph

The project relies on a tightly curated set of production dependencies optimized for asynchronous networking, security, serialization, and image processing.

| Dependency | Version / Features | Role in `agent-browser` |
| :--- | :--- | :--- |
| `tokio` | `1` (`rt-multi-thread`, `macros`, `net`, `io-util`, `time`, `sync`, `signal`, `process`) | Asynchronous runtime driving the daemon, IPC socket servers, and browser process coordination. |
| `rustls` | `0.23` (`default-features = false`), `rustls-native-certs`, `rustls-pemfile`, `webpki-roots` | Memory-safe TLS implementation used by `reqwest` and `tokio-tungstenite` for secure HTTPS and WSS connections. |
| `tokio-tungstenite` | `0.24` (`rustls-tls-webpki-roots`) | WebSocket client implementation for establishing CDP connections to browsers [cli/Cargo.toml:20](). |
| `aes-gcm` | `0.10` | Authenticated encryption (AES-256-GCM) used for encrypting authentication vault credentials and persistent session states [cli/Cargo.toml:31](). |
| `image` | `0.25` | Processing and encoding screenshots, thumbnails, and visual diffing payloads [cli/Cargo.toml:28](). |
| `reqwest` | `0.12` (`json`, `rustls-tls-webpki-roots`, `stream`) | HTTP client for interacting with cloud browser providers and web services [cli/Cargo.toml:29](). |
| `serde` / `serde_json` | `1.0` (`derive`) | Serialization and deserialization of CDP protocol messages, state structs, and configuration files [cli/Cargo.toml:14-15](). |
| `rust-embed` | `8` | Embeds the Next.js observability dashboard assets directly into the compiled binary [cli/Cargo.toml:41](). |

Sources: `[cli/Cargo.toml:13-42]`

---

## 3. Platform-Specific Dependencies

To support cross-platform process management, signals, and native OS APIs, `Cargo.toml` uses target-specific dependency blocks:

* **Unix (`cfg(unix)`)**: Pulls in the `libc` crate (`0.2`) for low-level system calls, signal handling, and file permission management (`0o700`, `0o600`) [cli/Cargo.toml:43-44]().
* **Windows (`cfg(windows)`)**: Pulls in `windows-sys` (`0.52`) with features enabled for threading, foundational types, file systems, security, job objects, desktop stations, and GDI graphics [cli/Cargo.toml:46-47]().

Sources: `[cli/Cargo.toml:43-48]`

---

## 4. Build Profiles and Optimization

The manifest defines specialized build profiles to balance binary size, compilation speed, and runtime performance for image operations:

```mermaid
graph LR
    A["Profile Configuration"] --> B["[profile.release]"]
    A --> C["[profile.ci]"]
    A --> D["[profile.dev.package]"]
    B --> E["opt-level = 3\nlto = true\ncodegen-units = 1\nstrip = true"]
    C --> F["inherits = release\nlto = thin\ncodegen-units = 16"]
    D --> G["image & png crates\nopt-level = 3"]
```
*Figure 2: Build profile optimization hierarchy.*

* **Release Profile (`[profile.release]`)**: Maximizes execution speed and strips symbols (`strip = true`), enabling Link-Time Optimization (`lto = true`) with a single codegen unit (`codegen-units = 1`) [cli/Cargo.toml:56-60]().
* **CI Profile (`[profile.ci]`)**: Inherits from release settings but uses `lto = "thin"` and `codegen-units = 16` to accelerate CI build pipelines without significant performance degradation [cli/Cargo.toml:62-65]().
* **Development Package Overrides**: Forces `opt-level = 3` specifically for the `image` and `png` dependency packages during dev builds, ensuring real-time image processing performance while keeping application code debuggable [cli/Cargo.toml:67-72]().

Sources: `[cli/Cargo.toml:56-72]`

---

## 5. Build Script (`build.rs`) & Asset Embedding

The `cli/build.rs` script executes two critical tasks prior to compilation: dashboard directory verification and CDP protocol code generation.

```mermaid
sequenceDiagram
    participant Cargo as Cargo Build
    participant BuildRs as build.rs
    participant Dash as packages/dashboard/out
    participant CDP as cdp-protocol/*.json
    participant Out as OUT_DIR/cdp_generated.rs

    Cargo->>BuildRs: Run build script
    BuildRs->>Dash: ensure_dashboard_dir()
    alt Dashboard output missing
        Dash-->>Dash: Write placeholder index.html
    end
    BuildRs->>CDP: Read browser_protocol.json & js_protocol.json
    CDP-->>BuildRs: Parse ProtocolSpec
    BuildRs->>Out: Generate Rust types & command structs
```
*Figure 3: `build.rs` execution data flow.*

### Dashboard Directory Guarantee (`ensure_dashboard_dir`)
To prevent `rust-embed` compilation failures during Rust-only development builds where the Next.js dashboard has not yet been built, `ensure_dashboard_dir()` checks for `../packages/dashboard/out/index.html`. If absent, it creates the directory and injects a fallback HTML placeholder [cli/build.rs:6-19](). It also registers a cargo rerun trigger: `cargo:rerun-if-changed=../packages/dashboard/out` [cli/build.rs:11]().

### CDP Protocol Code Generation
The build script reads `cdp-protocol/browser_protocol.json` and `cdp-protocol/js_protocol.json`, parses them into Rust domain models using `serde_json`, resolves cross-domain type references, injects `Box` wrapping for recursive struct fields (such as `DOM.Node.contentDocument` and `Accessibility.AXNode.sources`), and writes the generated definitions out to `OUT_DIR/cdp_generated.rs` [cli/build.rs:21-88]().

Sources: `[cli/build.rs:1-88]`

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skill-data/core/SKILL.md](skill-data/core/SKILL.md)

</details>



This page explains the fundamental concepts that underpin `agent-browser`'s architecture and operation. Understanding these concepts is essential for effective use of the tool, especially when building AI agents that need reliable browser automation.

For details on session types and state persistence, see [Sessions and State](#4.1).
For details on the element reference system, see [Element References (Refs)](#4.2).
For details on accessibility tree extraction and filtering, see [Snapshots](#4.3).
For details on the end-to-end execution pipeline, see [Command Execution Flow](#4.4).
For details on the skill registry and plugin protocol, see [Skills and Plugins](#4.5).

---

## Sessions and State

`agent-browser` provides multiple ways to manage browser state, ranging from ephemeral one-off runs to persistent, encrypted profiles. Each session maintains its own browser instance, cookies, and storage.

### Session Persistence Models

```mermaid
graph TB
    subgraph "Natural Language Space"
        S1["'Log me into GitHub'"]
        S2["'Open a fresh tab'"]
        S3["'Save my progress'"]
    end

    subgraph "Code Entity Space"
        direction LR
        S_NAMED["AGENT_BROWSER_SESSION"]
        S_PERSIST["--profile"]
        S_DEFAULT["Default Session"]
        
        DAEMON["daemon.rs"]
        VAULT["AuthProfile"]
        STATE["state_save / state_load"]
    end

    S1 --> VAULT
    S2 --> S_DEFAULT
    S3 --> S_PERSIST
    S3 --> STATE
    
    S_DEFAULT --> DAEMON
    S_NAMED --> DAEMON
    S_PERSIST --> DAEMON
```
Title: "Session Persistence and State Mapping"

*   **Ephemeral Sessions**: The default mode where state is lost when the browser closes. Ideal for stateless scraping.
*   **Named Sessions**: Use `AGENT_BROWSER_SESSION` to isolate browser instances. The default session is shared and persists across conversations unless closed [skill-data/core/SKILL.md:36-44]().
*   **Encrypted State**: Manual state exports via `state save` and `auth save` can be protected using AES-256-GCM encryption [skill-data/core/SKILL.md:36-44]().
*   **MCP Isolation**: The MCP server uses a `session` argument to map tool calls to specific isolated browser environments [skill-data/core/SKILL.md:75-84]().

For details, see [Sessions and State](#4.1).

Sources: [skill-data/core/SKILL.md:36-84]()

---

## Element References (Refs)

Element references (refs) are stable identifiers (e.g., `@e1`, `@e2`) assigned to interactive elements during a snapshot. They solve the problem of fragile CSS selectors by providing a semantic handle that AI agents can use reliably.

### Ref Resolution Pipeline

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_CMD["'Click the Submit button'"]
    end

    subgraph "Code Entity Space"
        REF["Ref identifier: @e1"]
        REF_MAP["RefMap"]
        CDP_CALL["Accessibility.getFullAXTree"]
        INTERACT["interaction.rs dispatch"]
    end

    USER_CMD --> REF
    REF --> REF_MAP
    REF_MAP --> CDP_CALL
    CDP_CALL --> INTERACT
```
Title: "Ref Resolution Pipeline"

*   **Stable Identifiers**: Refs are generated during the `snapshot` command, mapping a compact ID to a specific element in the accessibility tree [skill-data/core/SKILL.md:9-10]().
*   **Context-Efficient**: Using refs in text-based accessibility trees uses ~200-400 tokens compared to thousands for raw HTML [skill-data/core/SKILL.md:9-10]().
*   **Lifecycle**: Refs become **stale the moment the page changes** (e.g., after a click, navigation, or dynamic re-render). Agents must re-snapshot before the next interaction [skill-data/core/SKILL.md:28-34]().

For details, see [Element References (Refs)](#4.2).

Sources: [skill-data/core/SKILL.md:9-34]()

---

## Snapshots

Snapshots are the primary way an AI agent "sees" the web page. Instead of raw HTML, `agent-browser` generates a compact accessibility tree derived from the browser's internal accessibility implementation via CDP.

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **AXTree Extraction** | Uses `Accessibility.getFullAXTree` via CDP. | [skill-data/core/SKILL.md:9-10]() |
| **Interactive Filtering** | Limits output to interactive elements via `-i` flag. | [skill-data/core/SKILL.md:29-29]() |
| **Annotation Mode** | Overlays numbered labels on a screenshot for visual grounding. | [skill-data/core/SKILL.md:55-58]() |
| **Compact Mode** | Removes structural noise to save tokens via `-c` flag. | [skill-data/core/SKILL.md:95-95]() |

For details, see [Snapshots](#4.3).

Sources: [skill-data/core/SKILL.md:9-95]()

---

## Command Execution Flow

The journey of a command starts at the CLI, travels through a native daemon, and ends with low-level protocol messages sent to the browser.

1.  **Parsing**: The Rust CLI parses arguments and flags into a command structure [skill-data/core/SKILL.md:13-21]().
2.  **Routing**: The command is sent to the native daemon, which persists between commands for performance [skill-data/core/SKILL.md:71-71]().
3.  **Execution**: The daemon dispatches the action to specialized handlers (e.g., `interaction.rs`).
4.  **CDP Dispatch**: Handlers communicate directly with Chrome via the Chrome DevTools Protocol (CDP) [skill-data/core/SKILL.md:9-10]().
5.  **Output Formatting**: Results are returned to the CLI, protected against untrusted content injection [skill-data/core/SKILL.md:23-23]().

### Security and Observability
*   **Content Boundaries**: Uses CSPRNG nonces to wrap page content, ensuring untrusted content cannot spoof the boundary delimiter [skill-data/core/SKILL.md:23-23]().
*   **Output Truncation**: Prevents LLM context overflow by truncating large outputs.
*   **Observability**: Real-time activity and screencasting can be monitored via the observability dashboard [skill-data/core/SKILL.md:71-84]().

For details, see [Command Execution Flow](#4.4).

Sources: [skill-data/core/SKILL.md:9-84]()

---

## Skills and Plugins

`agent-browser` features an agent skill registry (`skill-data/`, `skills/`, `cli/src/skills.rs`) that packages specialized behavior and tools for different execution environments (such as Slack, Electron, Vercel Sandbox, and AgentCore). In addition, out-of-process plugin protocols allow extending capabilities modularly.

*   **Skill Registry**: Centralized repository of markdown-defined skills and capabilities loaded by agents at runtime.
*   **Skill Packs**: Pre-configured bundles for platforms like Slack or Vercel Sandbox.
*   **Plugin Protocol**: Inter-process communication mechanism enabling custom extensions to hook into command execution and event streams.

For details, see [Skills and Plugins](#4.5).

Sources: [skill-data/core/SKILL.md:11-87]()

---

# Page: Sessions and State

# Sessions and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/build.rs](cli/build.rs)
- [cli/src/native/auth.rs](cli/src/native/auth.rs)
- [cli/src/native/cdp/types.rs](cli/src/native/cdp/types.rs)
- [cli/src/native/cookies.rs](cli/src/native/cookies.rs)
- [cli/src/native/network.rs](cli/src/native/network.rs)
- [cli/src/native/state.rs](cli/src/native/state.rs)
- [skill-data/core/references/session-management.md](skill-data/core/references/session-management.md)

</details>



This document explains the session isolation and state persistence mechanisms in `agent-browser`, covering session types (default, named, persistent), state save/load flows, cookie and localStorage management, session isolation properties, tab pinning in shared browsers, and optional AES-256-GCM encryption for credentials and state files.

---

## Session Types

`agent-browser` provides three session types with increasing levels of persistence and resource isolation:

| Session Type | Flag | Persistence | Use Case |
|--------------|------|-------------|----------|
| **Default** | _(none)_ | None | Quick one-off automation tasks |
| **Named** | `--session <name>` | Runtime only (daemon isolation) | Parallel automation without state reuse |
| **Persistent** | `--restore` | Auto-save/restore across restarts | Long-running workflows, authenticated sessions |

### Default Session
When no session flags are provided, the daemon uses the session name `"default"`. State exists only in memory during the browser lifetime and is discarded when the browser closes [skill-data/core/references/session-management.md:14-16]().

### Named Sessions
The `--session` flag isolates browser contexts by spawning separate daemon processes. Each session manages independent sockets and PID files, providing separate cookies, local storage, history, and open tabs [skill-data/core/references/session-management.md:18-50]().

### Persistent Sessions
Using `--restore` with a stable `--session` enables state save and restore [skill-data/core/references/session-management.md:75-84](). Cookies, `localStorage`, and `sessionStorage` are captured and persisted to a JSON structure in the session state directory. State is loaded prior to navigation and saved on close, daemon shutdown, or idle timeout [skill-data/core/references/session-management.md:75-84]().

---

## Session Lifecycle and Code Entities

The following diagram bridges natural language session concepts to the underlying Rust code entities responsible for state collection, cookie handling, and target management.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Session & State Operations"]
        direction TB
        SaveState[""Save Session Storage""]
        LoadState[""Load Session Storage""]
        CookieMgmt[""Manage Browser Cookies""]
    end

    subgraph "CodeEntitySpace" ["Rust Implementation Modules"]
        direction TB
        CollectTempTarget[""cli/src/native/state.rs::collect_storage_via_temp_target""]
        EvalStorage[""cli/src/native/state.rs::eval_origin_storage""]
        StorageStruct[""cli/src/native/state.rs::StorageState""]
        GetAllCookies[""cli/src/native/cookies.rs::get_all_cookies""]
        SetCookies[""cli/src/native/cookies.rs::set_cookies""]
    end

    SaveState --> CollectTempTarget
    SaveState --> GetAllCookies
    LoadState --> EvalStorage
    LoadState --> SetCookies
    CollectTempTarget --> StorageStruct

    style SaveState fill:#fff,stroke:#000,stroke-width:1px
    style LoadState fill:#fff,stroke:#000,stroke-width:1px
    style CookieMgmt fill:#fff,stroke:#000,stroke-width:1px
    style CollectTempTarget fill:#fff,stroke:#000,stroke-width:1px
    style EvalStorage fill:#fff,stroke:#000,stroke-width:1px
    style StorageStruct fill:#fff,stroke:#000,stroke-width:1px
    style GetAllCookies fill:#fff,stroke:#000,stroke-width:1px
    style SetCookies fill:#fff,stroke:#000,stroke-width:1px
```
**Diagram: Session Operations to Code Entity Mapping**

**Sources:** [cli/src/native/state.rs:20-39](), [cli/src/native/state.rs:113-142](), [cli/src/native/cookies.rs:27-38](), [cli/src/native/cookies.rs:62-93]()

---

## State Persistence Mechanism

### Storage State Structure
The `StorageState` struct defines the top-level schema for serialized browser state, encapsulating global cookies and per-origin storage entries [cli/src/native/state.rs:20-39]():

```rust
pub struct StorageState {
    pub cookies: Vec<Cookie>,
    pub origins: Vec<OriginStorage>,
}
```

- **`Cookie`**: Represents HTTP and browser cookies captured via `Network.getAllCookies` [cli/src/native/cookies.rs:8-25]().
- **`OriginStorage`**: Contains storage records grouped by origin URL [cli/src/native/state.rs:25-32]():
  ```rust
  pub struct OriginStorage {
      pub origin: String,
      pub local_storage: Vec<StorageEntry>,
      pub session_storage: Vec<StorageEntry>,
  }
  ```
- **`StorageEntry`**: Key-value pairs representing individual storage items [cli/src/native/state.rs:34-39]().

### Temporary Target Storage Collection
To extract storage across multiple origins without polluting the active user session, `agent-browser` uses `collect_storage_via_temp_target` [cli/src/native/state.rs:113-142](). This function:
1. Creates a temporary CDP target at `about:blank` via `Target.createTarget` [cli/src/native/state.rs:118-126]().
2. Attaches to the target with `Target.attachToTarget` [cli/src/native/state.rs:150-159]().
3. Enables the `Fetch` domain to intercept outbound requests and fulfill them with blank HTML (`<html></html>`), preventing external network overhead during storage harvesting [cli/src/native/state.rs:170-179]().
4. Iterates through discovered origins, evaluates extraction scripts via `Runtime.evaluate`, and serializes the result into `OriginStorage` [cli/src/native/state.rs:89-108]().

**Sources:** [cli/src/native/state.rs:20-39](), [cli/src/native/state.rs:89-108](), [cli/src/native/state.rs:113-142](), [cli/src/native/cookies.rs:8-25]()

---

## Cookie and Storage Management

Cookies are retrieved and injected using dedicated helpers within `cli/src/native/cookies.rs`:
- **`get_all_cookies`**: Invokes `Network.getAllCookies` through `CdpClient` to return a vector of `Cookie` structs [cli/src/native/cookies.rs:27-38]().
- **`set_cookies`**: Takes a vector of cookie values, auto-assigns the current URL if domain/path parameters are missing, and invokes `Network.setCookies` [cli/src/native/cookies.rs:62-93]().

Local and session storage entries are evaluated in page contexts using `Runtime.evaluate` and mapped into `OriginStorage` structures [cli/src/native/state.rs:59-108]().

**Sources:** [cli/src/native/cookies.rs:27-93](), [cli/src/native/state.rs:59-108]()

---

## Encryption and Security

### AES-256-GCM Implementation
Session state files and authentication profiles (`AuthProfile`) can be optionally or automatically encrypted using AES-256-GCM via the `aes_gcm` crate [cli/src/native/auth.rs:1-26](), [cli/src/native/auth.rs:152-182]().

The encryption workflow relies on keys sourced from either the `AGENT_BROWSER_ENCRYPTION_KEY` environment variable or the local file `~/.agent-browser/.encryption-key` [cli/src/native/auth.rs:57-112]().

```mermaid
sequenceDiagram
    participant Caller as "auth.rs / state.rs"
    participant KeyResolver as "get_encryption_key()"
    participant CryptoEngine as "Aes256Gcm"

    Caller->>KeyResolver: "Check AGENT_BROWSER_ENCRYPTION_KEY or .encryption-key file"
    KeyResolver-->>Caller: "Return 256-bit Key Bytes"
    Caller->>CryptoEngine: "Aes256Gcm::new_from_slice(&key)"
    Caller->>CryptoEngine: "cipher.encrypt(Nonce, Plaintext)"
    CryptoEngine-->>Caller: "Ciphertext + AuthTag"
```
**Diagram: Encryption Key Resolution and Cipher Execution**

**Sources:** [cli/src/native/auth.rs:57-112](), [cli/src/native/auth.rs:152-182]()

### Authentication Profiles
The `AuthProfile` struct stores credentials, login URLs, and optional selectors for automated submission [cli/src/native/auth.rs:9-26]():
```rust
pub struct AuthProfile {
    pub name: String,
    pub url: String,
    pub username: String,
    pub password: String,
    pub username_selector: Option<String>,
    pub password_selector: Option<String>,
    pub submit_selector: Option<String>,
    pub created_at: Option<String>,
    pub last_login_at: Option<String>,
}
```
Profiles are encrypted into a JSON envelope containing the initialization vector (`iv`), `authTag`, and base64-encoded ciphertext (`data`) before being written to disk [cli/src/native/auth.rs:172-182]().

**Sources:** [cli/src/native/auth.rs:9-26](), [cli/src/native/auth.rs:172-182]()

---

## Session Isolation Properties & Tab Pinning

### Isolation Scope
Each session maintains independent instances of:
- **Cookies**: Managed through the `Network` domain [cli/src/native/cookies.rs:27-93]().
- **Storage**: Isolated `localStorage` and `sessionStorage` per origin [cli/src/native/state.rs:25-39]().
- **Browsing History & Open Tabs**: Maintained independently per session daemon [skill-data/core/references/session-management.md:41-50]().

### Tab Pinning in Shared Browsers (`--pin-tab`)
When multiple sessions share a single browser instance (e.g., via `--cdp`), sessions are separated by active tab bindings. Passing `--pin-tab` (or setting `AGENT_BROWSER_PIN_TAB=1`) enforces strict session-to-tab binding [skill-data/core/references/session-management.md:51-72]():
- Attaching with no binding opens a fresh tab instead of adopting an active one.
- If the bound tab is closed, commands fail with a `tab_gone` error rather than mutating another session's tab [skill-data/core/references/session-management.md:61-63]().
- Recovery commands (such as `tab new <url>`) re-establish binding without breaking session isolation [skill-data/core/references/session-management.md:64]().

**Sources:** [skill-data/core/references/session-management.md:41-72]()

---

# Page: Element References (Refs)

# Element References (Refs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/diff.rs](cli/src/native/diff.rs)
- [cli/src/native/element.rs](cli/src/native/element.rs)
- [cli/src/native/interaction.rs](cli/src/native/interaction.rs)
- [cli/src/native/screenshot.rs](cli/src/native/screenshot.rs)
- [cli/src/native/snapshot.rs](cli/src/native/snapshot.rs)
- [skill-data/core/references/snapshot-refs.md](skill-data/core/references/snapshot-refs.md)

</details>



Element references (refs) are stable identifiers like `@e1`, `@e2`, `@e3` that point to specific elements from a snapshot. They enable deterministic element selection for AI agents by binding to the exact element visible at snapshot time, rather than re-querying the DOM with potentially ambiguous selectors.

**Scope**: This page covers the ref system's purpose, data structures (`RefMap`, `RefEntry`), generation during snapshot extraction, lifecycle management, stale ref fallback via role/name lookup, iframe integration, and why refs excel over traditional CSS selectors for AI agent workflows.

---

## What Are Refs?

Refs are compact string identifiers assigned to elements during accessibility tree traversal and snapshot rendering. They follow the pattern `@e` followed by an integer index:

```
@e1  →  first interactive element
@e2  →  second interactive element
@e3  →  third interactive element
```

Each ref maps to a specific element through the `RefEntry` data structure defined in `cli/src/native/element.rs` [cli/src/native/element.rs:9-17](). The `RefMap` struct manages the collection of active refs across documents and frames [cli/src/native/element.rs:27-31]().

Key fields stored per `RefEntry`:
- `backend_node_id`: Optional CDP backend node ID (`i64`) linking directly to the underlying DOM node [cli/src/native/element.rs:10-10]().
- `role`: ARIA role string (e.g., `button`, `textbox`, `link`) [cli/src/native/element.rs:11-11]().
- `name`: Accessible name string (e.g., `"Submit"`, `"Email"`) [cli/src/native/element.rs:12-12]().
- `nth`: Optional disambiguation index for elements sharing the same role and name [cli/src/native/element.rs:13-13]().
- `selector`: Optional explicit CSS/XPath selector if registered via selector fallback [cli/src/native/element.rs:14-14]().
- `frame_id`: Optional iframe identifier if the element resides within an embedded frame [cli/src/native/element.rs:15-15]().
- `allow_role_fallback`: Boolean flag controlling whether fallback role/name matching is permitted [cli/src/native/element.rs:16-16]().

Sources: [cli/src/native/element.rs:9-31](), [skill-data/core/references/snapshot-refs.md:39-61]()

---

## Why Use Refs Over CSS Selectors?

For LLM-driven browser automation, traditional DOM inspection and CSS selector generation consume excessive context tokens and are brittle against UI changes. Agent-browser's ref system replaces this with a token-efficient, highly deterministic alternative.

| Aspect | Refs (`@e1`) | CSS Selectors (`#submit-btn`) |
|--------|--------------|------------------------------|
| **Token Efficiency** | Compact representation (~200–400 tokens per snapshot) | Full DOM parsing requires thousands of tokens (~3000–5000 tokens) |
| **Determinism** | Bound directly to a verified CDP `backend_node_id` [cli/src/native/element.rs:10-10]() | Vulnerable to duplicate matches or dynamic ID changes |
| **Resilience** | Fallback lookup via semantic role and accessible name | Fails immediately if class or ID attributes change |
| **Disambiguation** | Handled automatically via `nth` indexing in `RefMap` [cli/src/native/element.rs:13-13]() | Requires manual pseudo-class construction (`:nth-of-type()`) |

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL["'Agent wants to click the Login button'"]
    end

    subgraph "Code Entity Space"
        SNAPSHOT["take_snapshot() in cli/src/native/snapshot.rs"]
        REFMAP["RefMap::add_with_frame() in cli/src/native/element.rs"]
        CLICK["click() in cli/src/native/interaction.rs"]
        RESOLVE["resolve_element_center()"]
    end
    
    NL --> SNAPSHOT
    SNAPSHOT --> REFMAP
    REFMAP --> CLICK
    CLICK --> RESOLVE
```

Sources: [cli/src/native/element.rs:10-74](), [cli/src/native/interaction.rs:35-51](), [skill-data/core/references/snapshot-refs.md:17-27]()

---

## Ref Generation and the `RefMap` System

During snapshot generation, nodes extracted from the CDP accessibility tree (`Accessibility.getFullAXTree`) are filtered and assigned ref IDs. The `RefMap` struct manages these mappings.

### Core Data Structures
- `RefMap`: Holds the active hash map of ref IDs to `RefEntry` instances, document state tracking (`DocumentRefs`), and the monotonic ref counter `next_ref` [cli/src/native/element.rs:27-31]().
- `DocumentRefs`: Tracks document loader IDs and session associations to ensure durability across identical sub-documents [cli/src/native/element.rs:19-24]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        DESC["'Generate ref IDs for interactive elements'"]
    end

    subgraph "Code Entity Space"
        AX["Accessibility.getFullAXTree"]
        SNAPSHOT["take_snapshot() in cli/src/native/snapshot.rs"]
        MAP["RefMap struct in cli/src/native/element.rs"]
        ENTRIES["RefMap::entries_sorted()"]
    end
    
    DESC --> AX
    AX --> SNAPSHOT
    SNAPSHOT --> MAP
    MAP --> ENTRIES
```

Sources: [cli/src/native/element.rs:19-74](), [cli/src/native/snapshot.rs:35-38]()

---

## Ref Lifecycle and Invalidation

Refs remain valid as long as the underlying document and DOM structure persist without replacement.

```mermaid
stateDiagram-v2
    [*] --> Active: "RefMap::add_with_frame()"
    Active --> Stale: "Page Navigation or Document Replacement"
    Active --> Stale: "RefMap::begin_snapshot()"
    Stale --> Inactive: "Document loader ID change detected"
    Active --> [*]: "RefMap::invalidate_page()"
    
    note right of Active
        backend_node_id points to live
        DOM node in active session.
    end note
    
    note right of Stale
        Document identity mismatch;
        durable refs invalidated.
    end note
```

### Document Identity and Durability
The `RefMap::observe_document` method checks whether a frame or page session has changed loader IDs (`loaderId`) [cli/src/native/element.rs:151-182]()`. If a document is replaced or navigated away from, stored refs for that document are dropped, preventing stale element targeting. Unknown or changing document identities break ref continuity as tested in `document_identity_regressions` [cli/src/native/snapshot.rs:72-104]().

Sources: [cli/src/native/element.rs:149-231](), [cli/src/native/snapshot.rs:72-104](), [skill-data/core/references/snapshot-refs.md:81-96]()

---

## Ref Resolution and Interaction Pipeline

When an agent executes an interaction command like `click @e1` or `fill @e3 "text"`, the runtime resolves the ref into coordinate bounds or a DOM object ID via helper functions in `cli/src/native/element.rs` and `cli/src/native/interaction.rs`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CMD["'agent-browser click @e1'"]
    end

    subgraph "Code Entity Space"
        CLICK["click() in cli/src/native/interaction.rs"]
        RESOLVE["resolve_element_center() in cli/src/native/element.rs"]
        REFMAP["RefMap::get()"]
        CDP["DOM.getBoxModel / Runtime.callFunctionOn"]
    end
    
    CMD --> CLICK
    CLICK --> RESOLVE
    RESOLVE --> REFMAP
    REFMAP --> CDP
```

### Stale Ref Fallback Mechanism
If a `backend_node_id` becomes stale due to minor DOM mutations, `RefMap` entries with `allow_role_fallback: true` permit the resolver to re-locate the element using its stored semantic `role`, `name`, and `nth` occurrence index rather than failing immediately [cli/src/native/element.rs:16-16](). However, critical mutating actions can enforce strict backend binding via `RefMap::add_exact_backend_node` to prevent unintended target shifting [cli/src/native/element.rs:76-92]().

Sources: [cli/src/native/element.rs:76-114](), [cli/src/native/interaction.rs:35-51](), [cli/src/native/interaction.rs:136-144]()

---

## Iframe Support

Snapshots automatically detect and inline iframe content. When `take_snapshot` executes, any `Iframe` node encountered in the accessibility tree causes the engine to fetch and incorporate the child frame's accessibility nodes directly beneath it [skill-data/core/references/snapshot-refs.md:165-168]().

- **Context Preservation**: Refs generated inside iframes store their corresponding `frame_id` in the `RefEntry` [cli/src/native/element.rs:15-15]().
- **Transparent Dispatch**: Interaction functions (`click`, `fill`, `hover`) automatically resolve iframe session contexts using `iframe_sessions` mappings without requiring manual context switching commands [cli/src/native/interaction.rs:42-56]().

Sources: [cli/src/native/element.rs:15-16](), [cli/src/native/interaction.rs:42-56](), [skill-data/core/references/snapshot-refs.md:165-188]()

---

## Annotated Screenshots

The `screenshot --annotate` feature leverages the `RefMap` to project visual numeric badges onto captured images corresponding to active refs [cli/src/native/screenshot.rs:98-154]().

1. **Collection**: `collect_annotations` iterates over `ref_map.entries_sorted()` to retrieve active refs and their bounding boxes [cli/src/native/screenshot.rs:216-222]().
2. **Overlay Injection**: A temporary DOM overlay (`ANNOTATION_OVERLAY_ID`) containing badge elements is injected into the page [cli/src/native/screenshot.rs:11-12](), [cli/src/native/screenshot.rs:124-126]().
3. **Capture**: CDP takes the screenshot via `Page.captureScreenshot` [cli/src/native/screenshot.rs:209-211]().
4. **Cleanup**: The annotation overlay is removed immediately after capture [cli/src/native/screenshot.rs:134-136]().

Sources: [cli/src/native/screenshot.rs:11-12](), [cli/src/native/screenshot.rs:98-154](), [cli/src/native/screenshot.rs:216-222]()

---

# Page: Snapshots

# Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/element.rs](cli/src/native/element.rs)
- [cli/src/native/interaction.rs](cli/src/native/interaction.rs)
- [cli/src/native/screenshot.rs](cli/src/native/screenshot.rs)
- [cli/src/native/snapshot.rs](cli/src/native/snapshot.rs)

</details>



## Purpose and Scope

This page documents the snapshot system in `agent-browser`, which generates accessibility tree representations of web pages with embedded element references (refs). Snapshots are the primary mechanism for AI agents to discover and interact with page elements via the `Accessibility` domain in the Chrome DevTools Protocol (CDP).

For information about how refs are used in commands, see [Element References (Refs)](/4.2). For the underlying communication layer, see [Communication Protocol](/3.5).

---

## Overview

Snapshots extract the accessibility tree from a web page and enhance it with element references (`@e1`, `@e2`, etc.). Unlike CSS selectors which can be fragile or obfuscated in modern web apps, refs are generated from semantic roles and accessible names, providing a deterministic way for AI to reference elements.

**Key characteristics:**
- **CDP-Native**: Uses the `Accessibility` domain protocol directly in the native daemon [cli/src/native/snapshot.rs:5-10]().
- **Deterministic**: Each ref points to a specific `backend_node_id` or a semantic role/name pair stored in `RefEntry` [cli/src/native/element.rs:8-17]().
- **AI-optimized**: Output is a compact text format designed to minimize token usage [cli/src/native/snapshot.rs:182-189]().
- **Iframe Inlining**: Automatically traverses and flattens iframe trees into the main snapshot using session maps [cli/src/native/snapshot.rs:55-64]().

Sources: [cli/src/native/snapshot.rs:5-64](), [cli/src/native/element.rs:8-17]()

---

## Snapshot Generation Pipeline

The following diagram traces the flow from a `snapshot` command to the generation of the `RefMap` and the final text tree.

### Snapshot Logic Flow
```mermaid
graph TB
    subgraph "Input_Space"
        A["CMD: agent-browser snapshot"]
        B["OPTS: SnapshotOptions"]
    end
    
    subgraph "Native_Snapshot_Logic"
        C["take_snapshot"]
        D["CDP: Accessibility.enable"]
        E["IFRAME_MAP: iframe_sessions"]
        F["TREE_BUILDER: TreeNode"]
    end
    
    subgraph "Reference_Management"
        G["RefMap::add_with_frame"]
        H["RefEntry_Struct"]
    end
    
    A --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I["OUTPUT: Compact_Text_Tree"]
```

**Generation Steps:**
1. **Enable Domains**: The daemon ensures necessary domains are enabled for the session [cli/src/native/snapshot.rs:5-10]().
2. **Fetch AXTree**: Scopes via `Runtime.evaluate` or retrieves the tree of `AXNode` objects via CDP [cli/src/native/snapshot.rs:35-39]().
3. **Iframe Traversal**: If an iframe is encountered, the system resolves the dedicated CDP session using `iframe_sessions` [cli/src/native/snapshot.rs:52-64]().
4. **Ref Assignment**: Elements matching interactive or content roles are assigned a unique `@eN` reference [cli/src/native/element.rs:42-51]().
5. **Caching**: The `backend_node_id`, `role`, `name`, and frame context for each ref are stored in the `RefMap` [cli/src/native/element.rs:53-74]().

Sources: [cli/src/native/snapshot.rs:35-64](), [cli/src/native/element.rs:42-74]()

---

## Element Classification

The snapshot system categorizes elements to determine visibility and ref assignment based on ARIA roles.

### Interactive Roles
These elements always receive a ref and are preserved in interactive mode [cli/src/native/snapshot.rs:107-126]().
- `button`, `link`, `textbox`, `checkbox`, `radio`
- `combobox`, `listbox`, `menuitem`, `menuitemcheckbox`, `menuitemradio`
- `option`, `searchbox`, `slider`, `spinbutton`, `switch`, `tab`, `treeitem`, `Iframe`

### Content & Structural Roles
- **Content Roles**: `heading`, `cell`, `gridcell`, `columnheader`, `rowheader`, `listitem`, `article`, `region`, `main`, `navigation`. These receive refs if they contain meaningful text [cli/src/native/snapshot.rs:128-140]().
- **Structural Roles**: `generic`, `group`, `list`, `table`, `row`, `rowgroup`, `grid`, `treegrid`, `menu`, `menubar`, `toolbar`, `tablist`, `tree`, `directory`, `document`, `application`, `presentation`, `none`, `WebArea`, `RootWebArea`. These form the structural skeleton [cli/src/native/snapshot.rs:141-162]().

Sources: [cli/src/native/snapshot.rs:107-162]()

---

## Filtering and Transformation

### Interactive-Only Mode (`-i`)
When `options.interactive` is true, the tree is pruned to only include elements defined in interactive roles and significant content [cli/src/native/snapshot.rs:182-189]().

### Compact Mode (`-c`)
Removes empty structural elements that do not have an accessible name or a reference assigned, flattening the tree [cli/src/native/snapshot.rs:182-189]().

### Depth Limiting (`-d`)
Caps the recursion depth of the accessibility tree to the specified level [cli/src/native/snapshot.rs:182-189]().

### Iframe Inlining
The system flattens the browser's multi-process frame architecture into a single tree:
- **Cross-Origin Handling**: For out-of-process iframes (OOPIF), the system uses `iframe_sessions` and loader tracking to query child frames [cli/src/native/snapshot.rs:52-64]().
- **Context Preservation**: Each ref in the `RefMap` stores the `frame_id` where it originated, allowing commands to automatically target the correct CDP session [cli/src/native/element.rs:9-17]().

Sources: [cli/src/native/snapshot.rs:52-64](), [cli/src/native/snapshot.rs:182-189](), [cli/src/native/element.rs:9-17]()

---

## The RefMap System

The `RefMap` is the source of truth for translating AI-provided refs back into browser actions.

### Ref Data Structure
| Field | Type | Description |
|-------|------|-------------|
| `backend_node_id` | `Option<i64>` | The stable CDP node identifier [cli/src/native/element.rs:10](). |
| `role` | `String` | The ARIA role (e.g., "button") [cli/src/native/element.rs:11](). |
| `name` | `String` | The accessible name (e.g., "Submit") [cli/src/native/element.rs:12](). |
| `frame_id` | `Option<String>` | The ID of the frame containing the element [cli/src/native/element.rs:15](). |

### Ref Resolution Space
This diagram shows how a ref string from the CLI is resolved to a physical location on the screen using internal functions and CDP types.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        A["REF_ID: @e1"]
    end
    
    subgraph "Code_Entity_Space"
        B["RefMap::get"]
        C["RefEntry"]
        D["resolve_element_center"]
        E["resolve_element_object_id"]
    end
    
    subgraph "Browser_CDP_Space"
        F["CDP: DOM.getBoxModel"]
        G["CDP: DOM.resolveNode"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> G
```

**Resolution Logic:**
1. **Fast Path**: Attempt to use the cached `backend_node_id` with `DOM.getBoxModel` to find element coordinates [cli/src/native/interaction.rs:44-51]().
2. **Fallback Path**: If the `backend_node_id` is stale, the system performs fallback lookups using role and name attributes stored in `RefEntry` [cli/src/native/element.rs:9-17]().

Sources: [cli/src/native/element.rs:9-17](), [cli/src/native/interaction.rs:44-51]()

---

## Annotated Screenshots

For visual context, `agent-browser` can overlay refs directly onto a screenshot using the `screenshot --annotate` flag [cli/src/native/screenshot.rs:60]().

1. **Collection**: The system retrieves all interactive elements and their bounding boxes via `collect_annotations` [cli/src/native/screenshot.rs:117-121]().
2. **Injection**: A temporary overlay defined by `ANNOTATION_OVERLAY_ID` (`__agent_browser_annotations__`) is injected into the page DOM using `inject_annotation_overlay` [cli/src/native/screenshot.rs:11](), [cli/src/native/screenshot.rs:124-129]().
3. **Capture**: `Page.captureScreenshot` is called while the overlay is visible [cli/src/native/screenshot.rs:131-133]().
4. **Cleanup**: The overlay is removed immediately after capture [cli/src/native/screenshot.rs:134-136]().

Sources: [cli/src/native/screenshot.rs:11-75](), [cli/src/native/screenshot.rs:98-154]()

---

# Page: Command Execution Flow

# Command Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands.rs](cli/src/commands.rs)
- [cli/src/native/actions.rs](cli/src/native/actions.rs)
- [cli/src/native/e2e_tests.rs](cli/src/native/e2e_tests.rs)

</details>



## Purpose and Scope

This page traces how commands flow from CLI input through the complete execution pipeline: parsing, validation, daemon routing, policy enforcement, browser execution, and response formatting. This explains the multi-stage architecture that enables safe, validated browser automation.

For specific command syntax and parameters, see [Command Reference](). For authentication-specific command handling, see [Authentication](). For session management internals, see [Sessions and State]().

Sources: [cli/src/main.rs:34-43](), [cli/src/commands.rs:92-180]()

---

## Overview: Five-Stage Pipeline

Commands pass through five distinct stages from user input to final output. Each stage has specific responsibilities and can reject commands before they reach the browser.

### Pipeline Architecture Diagram

```mermaid
graph TB
    subgraph "Stage 1: CLI Entry"
        RAW["RawArguments"]
        PARSE["parse_command"]
        CMD_JSON["CommandJson"]
    end
    
    subgraph "Stage 2: Validation"
        SCHEMA["NativeDaemonParsing"]
        DESER["SerdeDeserialization"]
        TYPED["TypedCommand"]
    end
    
    subgraph "Stage 3: Routing"
        ROUTE_CHECK{{"CommandType"}}
        AUTH["run_auth_cli"]
        SESSION["run_session"]
        DAEMON["send_command"]
    end
    
    subgraph "Stage 4: Execution"
        POLICY["ActionPolicyCheck"]
        DISPATCH["execute_command"]
        HANDLER["InteractionLogic"]
        BROWSER["BrowserManager"]
    end
    
    subgraph "Stage 5: Response"
        RESPONSE["ResponseStruct"]
        FORMAT["print_response_with_opts"]
        OUTPUT["FormattedOutput"]
    end
    
    RAW --> PARSE
    PARSE --> CMD_JSON
    CMD_JSON --> ROUTE_CHECK
    
    ROUTE_CHECK -->|"auth_*"| AUTH
    ROUTE_CHECK -->|"session"| SESSION
    ROUTE_CHECK -->|"other"| DAEMON
    
    DAEMON --> SCHEMA
    SCHEMA --> DESER
    DESER --> TYPED
    TYPED --> POLICY
    
    POLICY --> DISPATCH
    DISPATCH --> HANDLER
    HANDLER --> BROWSER
    
    BROWSER --> RESPONSE
    RESPONSE --> FORMAT
    FORMAT --> OUTPUT
```

Sources: [cli/src/main.rs:34-43](), [cli/src/commands.rs:92-180](), [cli/src/native/actions.rs:63-65](), [cli/src/connection.rs:26-44]()

---

## Stage 1: CLI Entry and Parsing

### Argument Collection

The CLI entry point collects raw arguments and delegates to the parsing layer.

| Step | Function | File | Purpose |
|------|----------|------|---------|
| 1 | `main()` | [cli/src/main.rs:22-29]() | Entry point, collect args |
| 2 | `parse_flags()` | [cli/src/flags.rs:39-52]() | Extract flags from args |
| 3 | `clean_args()` | [cli/src/main.rs:39-39]() | Remove flags, keep commands |
| 4 | `parse_command()` | [cli/src/main.rs:34-34]() | Parse into JSON command |

Sources: [cli/src/main.rs:22-43](), [cli/src/flags.rs:39-52]()

### Command Parsing Logic

The `parse_command()` function in `commands.rs` contains logic mapping command names to structured JSON. It also generates unique request IDs using `gen_id()`.

```mermaid
graph LR
    ARGS["ArgsSlice"]
    CMD["CmdString"]
    MATCH{{"is_top_level_command"}}
    
    NAVIGATE["OpenCommand"]
    CLICK["ClickCommand"]
    SNAPSHOT["SnapshotCommand"]
    AUTH["AuthCommand"]
    
    JSON["CommandJson"]
    
    ARGS --> CMD
    CMD --> MATCH
    MATCH --> NAVIGATE
    MATCH --> CLICK
    MATCH --> SNAPSHOT
    MATCH --> AUTH
    
    NAVIGATE --> JSON
    CLICK --> JSON
    SNAPSHOT --> JSON
    AUTH --> JSON
```

**Command JSON Structure**: Every command includes:
- `id`: Unique request ID generated via `gen_id()` [cli/src/commands.rs:63-72]()
- `action`: The action name (matches protocol schema)
- Additional fields specific to the action

Sources: [cli/src/commands.rs:63-180](), [cli/src/commands.rs:76-90]()

### Error Handling

Parse errors return `ParseError` enum variants with contextual information and usage hints [cli/src/commands.rs:9-31]().

Sources: [cli/src/commands.rs:9-61]()

---

## Stage 2: Schema Validation (Native Daemon)

### Protocol Schema System

In the native Rust daemon, commands are deserialized from JSON into strongly-typed structures. The validation occurs during the `serde_json` parsing phase within the `execute_command` lifecycle.

```mermaid
graph TB
    JSON["CommandJsonValue"]
    PARSE["serde_json::from_value"]
    
    UNION{{"ActionEnum"}}
    
    NAV_STRUCT["NavigateParams"]
    CLICK_STRUCT["ClickParams"]
    SNAP_STRUCT["SnapshotParams"]
    
    VALID["InternalStruct"]
    ERROR["JsonError"]
    
    JSON --> PARSE
    PARSE --> UNION
    
    UNION -->|"navigate"| NAV_STRUCT
    UNION -->|"click"| CLICK_STRUCT
    UNION -->|"snapshot"| SNAP_STRUCT
    
    NAV_STRUCT --> VALID
    CLICK_STRUCT --> VALID
    SNAP_STRUCT --> VALID
    
    PARSE -.invalid.-> ERROR
```

Sources: [cli/src/native/actions.rs:63-65](), [cli/src/connection.rs:26-31]()

---

## Stage 3: Command Routing

### Routing Decision Tree

Not all commands go to the daemon. The CLI handles some commands locally for security and efficiency.

```mermaid
graph TD
    START["ValidatedCommand"]
    
    CHECK_AUTH{{"IsAuthAction"}}
    CHECK_SESSION{{"IsSessionAction"}}
    
    AUTH_CLI["run_auth_cli"]
    SESSION_CLI["run_session"]
    
    DAEMON_ENSURE["ensure_daemon"]
    DAEMON_SEND["send_command"]
    
    START --> CHECK_AUTH
    CHECK_AUTH -->|"Yes"| AUTH_CLI
    CHECK_AUTH -->|"No"| CHECK_SESSION
    
    CHECK_SESSION -->|"Yes"| SESSION_CLI
    CHECK_SESSION -->|"No"| DAEMON_ENSURE
    
    DAEMON_ENSURE --> DAEMON_SEND
```

Sources: [cli/src/main.rs:34-45](), [cli/src/connection.rs:35-38]()

### IPC Communication

Commands routed to the daemon use Unix domain sockets (or TCP on Windows) for inter-process communication.

| Component | Function | Purpose |
|-----------|----------|---------|
| `ensure_daemon()` | [cli/src/connection.rs:36-37]() | Start daemon if not running, validate PID |
| `send_command()` | [cli/src/connection.rs:37-37]() | Send JSON command, read response |
| `get_socket_dir()` | [cli/src/connection.rs:101-141]() | Priority: ENV > XDG > Home > Tmp |

Sources: [cli/src/connection.rs:36-141]()

---

## Stage 4: Policy Enforcement and Execution

### Policy Check Flow

Before executing any browser action, the daemon performs policy checks using `ActionPolicy`. This enables gating dangerous operations.

```mermaid
graph TD
    EXEC_START["execute_command"]
    
    CHECK_POLICY["ActionPolicy::check"]
    
    DECISION{{"PolicyResult"}}
    
    DENY["DenyResponse"]
    
    CONFIRM["RequiresConfirmation"]
    
    ALLOW["DispatchHandler"]
    
    EXEC_START --> CHECK_POLICY
    CHECK_POLICY --> DECISION
    
    DECISION -->|"Deny"| DENY
    DECISION -->|"RequiresConfirmation"| CONFIRM
    DECISION -->|"Allow"| ALLOW
```

Sources: [cli/src/native/actions.rs:63-70](), [cli/src/native/policy.rs:84-121]()

### Command Execution Lifecycle

The `execute_command` function manages the full lifecycle, including event draining and state updates.

1. **Event Draining**: `drain_cdp_events_background` is called to process pending CDP events (target creation, target destruction, etc.) [cli/src/native/e2e_tests.rs:102-102]().
2. **Policy Check**: Validates action against `ActionPolicy` [cli/src/native/policy.rs:84-121]().
3. **Dispatch**: Routes to specific logic (e.g., `interaction` dispatch [cli/src/native/actions.rs:30-30]()).
4. **Result Handling**: Formats `Response` struct.

Sources: [cli/src/native/actions.rs:63-70](), [cli/src/native/policy.rs:8-16](), [cli/src/native/e2e_tests.rs:102-102]()

---

## Stage 5: Response Formatting

### Response Structure

All commands return a standardized `Response` object defined in `connection.rs` [cli/src/connection.rs:33-44]().

Sources: [cli/src/connection.rs:33-44]()

### Output Formatting Pipeline

The CLI formats responses based on `OutputOptions` (JSON vs human-readable).

```mermaid
graph TD
    RESP["DaemonResponse"]
    FORMAT["print_response_with_opts"]
    
    CHECK_JSON{{"IsJsonMode"}}
    JSON_OUT["PrintRawJson"]
    
    DATA_FMT["FormatHumanReadable"]
    
    OUTPUT["Stdout"]
    
    RESP --> FORMAT
    FORMAT --> CHECK_JSON
    CHECK_JSON -->|"Yes"| JSON_OUT
    CHECK_JSON -->|"No"| DATA_FMT
    JSON_OUT --> OUTPUT
    DATA_FMT --> OUTPUT
```

Sources: [cli/src/main.rs:41-43](), [cli/src/connection.rs:33-44]()

---

## Complete Flow: Click Command Example

### End-to-End Trace

Trace of `agent-browser click @e5`:

```mermaid
sequenceDiagram
    participant User
    participant CLI as main.rs
    participant Parser as commands.rs
    participant Daemon as actions.rs
    participant Browser as browser.rs
    
    User->>CLI: agent-browser click @e5
    CLI->>Parser: parse_command(["click", "@e5"])
    Parser->>CLI: CommandJson
    
    CLI->>Daemon: send_command
    Daemon->>Daemon: drain_cdp_events_background
    Daemon->>Daemon: ActionPolicy::check
    
    Daemon->>Browser: ResolveRef
    Daemon->>Browser: PerformClick
    
    Browser->>Daemon: Success
    Daemon->>CLI: Response
    CLI->>User: FormattedOutput
```

Sources: [cli/src/main.rs:34-43](), [cli/src/native/actions.rs:63-70](), [cli/src/native/browser.rs:18-18](), [cli/src/native/e2e_tests.rs:102-102]()

---

# Page: Skills and Plugins

# Skills and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [cli/src/skills.rs](cli/src/skills.rs)
- [evals/cases/command-usage.ts](evals/cases/command-usage.ts)
- [evals/cases/skill-selection.ts](evals/cases/skill-selection.ts)
- [skill-data/agentcore/SKILL.md](skill-data/agentcore/SKILL.md)
- [skill-data/dogfood/SKILL.md](skill-data/dogfood/SKILL.md)
- [skill-data/dogfood/references/issue-taxonomy.md](skill-data/dogfood/references/issue-taxonomy.md)
- [skill-data/dogfood/templates/dogfood-report-template.md](skill-data/dogfood/templates/dogfood-report-template.md)
- [skill-data/electron/SKILL.md](skill-data/electron/SKILL.md)
- [skill-data/slack/SKILL.md](skill-data/slack/SKILL.md)
- [skill-data/slack/references/slack-tasks.md](skill-data/slack/references/slack-tasks.md)
- [skill-data/slack/templates/slack-report-template.md](skill-data/slack/templates/slack-report-template.md)
- [skill-data/vercel-sandbox/SKILL.md](skill-data/vercel-sandbox/SKILL.md)

</details>



## Purpose and Scope

This page documents the agent skill registry, specialized skill packs, and out-of-process plugin architecture in `agent-browser`. The skill registry (`[cli/src/skills.rs:1-622]()`) provides discoverable domain-specific knowledge bases (`SKILL.md`) that instruct AI agents on how to interact with complex web and desktop applications. Specialized skill packs—including Slack, Electron, Vercel Sandbox, AWS AgentCore, and Dogfood—offer turnkey workflows and templates. Additionally, plugin integration via marketplace manifests enables seamless registration across agent runtimes.

Sources: `[cli/src/skills.rs:1-35](), [skill-data/vercel-sandbox/SKILL.md:1-15]()`

---

## The Agent Skill Registry

The agent skill registry is implemented in `[cli/src/skills.rs:1-163]()` and coordinates how AI agents discover, query, and load procedural capabilities. Skills are structured as directories containing a `SKILL.md` file with YAML frontmatter [[cli/src/skills.rs:87-125]()], alongside supplementary reference documentation and templates.

### Directory Layout and Resolution

Skill content is split across two primary directories inside the package root [[cli/src/skills.rs:20-30]()]:
- `skills/`: Contains lightweight discovery stubs picked up by external toolchain registries (e.g., `npx skills add`). These are marked with `hidden: true` so they do not clutter internal CLI queries [[cli/src/skills.rs:13-25]()].
- `skill-data/`: Contains runtime skill content served directly by the CLI (`core`, `electron`, `slack`, `dogfood`, `vercel-sandbox`, `agentcore`) [[cli/src/skills.rs:26-27]()].

The function `find_package_root()` determines where these directories reside by checking the `AGENT_BROWSER_SKILLS_DIR` environment variable, inspecting relative paths (`../`) from the current executable in production npm layouts, or walking up the directory tree in development builds [[cli/src/skills.rs:39-64]()].

```mermaid
graph TD
    A["Environment Variable AGENT_BROWSER_SKILLS_DIR"] -->|Override Found| B["find_skills_dirs()"]
    C["current_exe() Path"] -->|npm layout bin/..| D["find_package_root()"]
    C -->|Dev layout target/debug/..| D
    D -->|Search SKILL_DIRS| E["SKills Discovery"]
    E -->|Parse Frontmatter| F["parse_frontmatter()"]
    F -->|Return SkillInfo| G["discover_skills()"]

    sub-graph "Code Entity Space"
        B
        D
        F
        G
    end

    sub-graph "Natural Language Space"
        A["Agent Skill Request"]
        E["Skill Registry Search"]
    end
```
*Figure 1: Skill discovery flow bridging natural language intent to `cli/src/skills.rs` functions.*

Sources: `[cli/src/skills.rs:20-85]()`

### Frontmatter Parsing and Discovery

Each skill's metadata is parsed via `parse_frontmatter()` [[cli/src/skills.rs:88-125]()], which reads the YAML block at the head of `SKILL.md`:

```rust
fn parse_frontmatter(content: &str) -> Option<(String, String, bool)> {
    // Parses name, description, and hidden flag from YAML frontmatter
}
```
`discover_skills()` scans `SKILL_DIRS`, filters for valid directories containing `SKILL.md`, parses their frontmatter, and sorts them alphabetically by name [[cli/src/skills.rs:128-163]()].

Sources: `[cli/src/skills.rs:87-163]()`

---

## Specialized Skill Packs

Skill packs encapsulate end-to-end operational patterns for specific domains. They are invoked by agents using commands like `agent-browser skills get <name>` to load operational playbooks into context.

### Slack Automation (`skill-data/slack/`)
The Slack skill pack provides workflows for interacting with Slack web and desktop applications [[skill-data/slack/SKILL.md:1-10]()]. It covers:
- Connecting to running instances via Chrome DevTools Protocol (CDP) ports (e.g., `agent-browser connect 9222`) [[skill-data/slack/SKILL.md:16-20]()].
- Navigating unreads, sidebars, channels, and threads using accessibility snapshots and element refs (`@e1`, `@e2`, etc.) [[skill-data/slack/SKILL.md:30-45]()].
- Advanced extraction patterns defined in `references/slack-tasks.md` [[skill-data/slack/references/slack-tasks.md:1-20]()].

### Electron App Automation (`skill-data/electron/`)
Because desktop applications like VS Code, Discord, Figma, and Slack are built on Electron, they expose a Chromium remote debugging port [[skill-data/electron/SKILL.md:7-15()]]]:
```bash
open -a "Slack" --args --remote-debugging-port=9222
agent-browser connect 9222
agent-browser snapshot -i
```
The Electron skill manages multi-window targets, embedded `<webview>` elements, and color-scheme preservation (`--color-scheme dark`) [[skill-data/electron/SKILL.md:105-196]()].

### Vercel Sandbox (`skill-data/vercel-sandbox/`)
The Vercel Sandbox skill enables headless Chrome execution inside ephemeral Linux microVMs [[skill-data/vercel-sandbox/SKILL.md:1-10()]]. 
- **Core Pattern**: Uses `@agent-browser/sandbox` helpers (`withAgentBrowserSandbox`, `runAgentBrowserCommand`) [[skill-data/vercel-sandbox/SKILL.md:20-33]()].
- **Sandbox Snapshots**: Pre-built VM images (`AGENT_BROWSER_SNAPSHOT_ID`) containing system dependencies, Chromium, and `agent-browser` that reduce startup latency from ~30 seconds to sub-second speeds [[skill-data/vercel-sandbox/SKILL.md:130-158]()].

### AWS Bedrock AgentCore (`skill-data/agentcore/`)
The AgentCore skill directs execution to AWS-managed cloud browser infrastructure [[skill-data/agentcore/SKILL.md:1-10()]]. Credentials are resolved via environment variables (`AWS_ACCESS_KEY_ID`) or the AWS CLI fallback (`aws configure export-credentials`) [[skill-data/agentcore/SKILL.md:13-18]()].
- Persistent browser profiles (`AGENTCORE_PROFILE_ID`) maintain session states across executions [[skill-data/agentcore/SKILL.md:43-58]()].
- Live view URLs are emitted to stderr for real-time monitoring via the AWS Console [[skill-data/agentcore/SKILL.md:61-68]()].

### Dogfood QA & Exploration (`skill-data/dogfood/`)
The Dogfood skill provides a structured framework for systematic exploratory testing and bug hunting [[skill-data/dogfood/SKILL.md:1-10()]]. It initializes output directories, manages authentication states, executes multi-step repro flows with video recording (`record start`), and produces structured reports adhering to an issue taxonomy [[skill-data/dogfood/SKILL.md:38-160]()].

```mermaid
graph TD
    A["Agent Intent: Slack/Electron/Sandbox"] -->|Invoke Skill| B["cli::skills::discover_skills"]
    B -->|Read SKILL.md| C["Parse YAML Frontmatter"]
    C -->|Load Playbook| D["Execution Engine"]
    D -->|CDP / WebSocket| E["Browser Target / MicroVM"]

    sub-graph "Code Entity Space"
        B["cli::skills::discover_skills()"]
        C["cli::skills::parse_frontmatter()"]
        D["CdpClient / Sandbox SDK"]
    end

    sub-graph "Natural Language Space"
        A["Agent Prompt"]
        E["Target Application"]
    end
```
*Figure 2: Execution architecture linking agent natural language workflows to underlying runtime modules.*

Sources: `[skill-data/slack/SKILL.md:1-45](), [skill-data/electron/SKILL.md:1-30](), [skill-data/vercel-sandbox/SKILL.md:20-60](), [skill-data/agentcore/SKILL.md:1-32](), [skill-data/dogfood/SKILL.md:25-70]()`

---

## Out-of-Process Plugin Protocol and Marketplace Integration

`agent-browser` integrates with external agent marketplaces (such as Claude Code) via manifest files that define plugin capabilities and registered skill directories [[.claude-plugin/marketplace.json:1-19]()].

### Marketplace Manifest Structure
The marketplace configuration registers the plugin source, strictness level, and skill paths:
```json
{
  "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
  "name": "agent-browser",
  "description": "Browser automation for AI agents",
  "plugins": [
    {
      "name": "agent-browser",
      "description": "Automates browser interactions...",
      "source": "./",
      "strict": false,
      "skills": ["./skills/agent-browser"],
      "category": "development"
    }
  ]
}
```
[[.claude-plugin/marketplace.json:1-19]()]

### Skill Selection Evaluation
Agent runtimes are tested against skill selection benchmarks (`evals/cases/skill-selection.ts`) to ensure agents correctly identify and load specialized skills (e.g., selecting `skills get slack` for Slack prompts or `skills get electron` for desktop app automation) [[evals/cases/skill-selection.ts:11-94]()].

Sources: `[.claude-plugin/marketplace.json:1-19](), [evals/cases/skill-selection.ts:1-94]()`

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands.rs](cli/src/commands.rs)
- [skill-data/core/references/commands.md](skill-data/core/references/commands.md)

</details>



This page provides a comprehensive reference for all commands available in `agent-browser`. Commands are organized by functional category and documented at a high level. 

For detailed documentation of specific command categories, see the following child sections:
- **Navigation and Browser Control** ([Navigation and Browser Control](#5.1)) — Navigation, viewport, user agent, device emulation, tab management, and browser settings.
- **Element Interaction** ([Element Interaction](#5.2)) — Clicking, typing, filling, scrolling, hovering, dragging, selecting, and the `interaction.rs` dispatch pipeline.
- **Information Retrieval** ([Information Retrieval](#5.3)) — Page content, element properties, screenshots, PDFs, accessibility snapshots, and page metadata.
- **State and Session Management** ([State and Session Management](#5.4)) — State save/load, session management, cookies, storage, profile management, and batch command execution.
- **Authentication** ([Authentication](#5.5)) — Credential vault, `auth save`, `auth login`, auth profiles, and AES-256-GCM encrypted storage.
- **MCP Server and Tool Profiles** ([MCP Server and Tool Profiles](#5.6)) — `agent-browser mcp` stdio JSON-RPC server, ToolProfile groupings, tool listing pagination, and `call_tool` dispatch.
- **Diagnostics (doctor) and Upgrades** ([Diagnostics (doctor) and Upgrades](#5.7)) — Doctor subsystem checks, install/upgrade commands, and CA bundle/TLS helpers.

---

## Command Structure and Parsing

Commands in `agent-browser` follow a consistent two-stage parsing model: CLI syntax is parsed by the Rust client in `cli/src/commands.rs` into a JSON command object, then validated and routed by the daemon layer before execution.

### CLI to JSON Transformation

The CLI accepts human-readable shell commands:

```bash
agent-browser click @e1
agent-browser fill @e2 "user@example.com"
agent-browser wait --load networkidle
```

The CLI entry point [cli/src/main.rs:1-31]() uses `parse_command` [cli/src/commands.rs:10-180]() to transform arguments into structured JSON commands:

```json
{"id": "r123456", "action": "click", "selector": "@e1"}
{"id": "r123457", "action": "fill", "selector": "@e2", "value": "user@example.com"}
{"id": "r123458", "action": "waitforloadstate", "state": "networkidle"}
```

Each command receives a unique identifier generated by `gen_id()` [cli/src/commands.rs:63-72]() for request/response correlation across the IPC boundary.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CLI_INPUT["UserCLIInput"]
    end
    
    subgraph "Code Entity Space"
        PARSER["parse_command()\ncli/src/commands.rs:10-180"]
        GEN_ID["gen_id()\ncli/src/commands.rs:63-72"]
        JSON_OBJ["Value\nserde_json::Value"]
    end
    
    CLI_INPUT --> PARSER
    PARSER --> GEN_ID
    GEN_ID --> JSON_OBJ
```

**Diagram: Natural Language to Code Entity Space for Command Parsing**

Sources: [cli/src/commands.rs:10-180](), [cli/src/main.rs:1-31]()

### MCP Tool Mapping

For AI agents using the Model Context Protocol, `agent-browser` exposes its command surface as typed tools defined in `cli/src/mcp.rs`. These tools map directly to the CLI commands, prefixed with `agent_browser_` [cli/src/mcp.rs:23-129]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        MCP_CALL["AIModelToolCall"]
    end
    
    subgraph "Code Entity Space"
        TOOL_MAP["TOOL_DEFINITIONS\ncli/src/mcp.rs:23-129"]
        DISPATCH["execute_command()\ndaemon execution"]
        BROWSER_MGR["BrowserManager\nbrowser control"]
    end
    
    MCP_CALL --> TOOL_MAP
    TOOL_MAP --> DISPATCH
    DISPATCH --> BROWSER_MGR
```

**Diagram: MCP Tool Call Dispatch Pipeline**

Sources: [cli/src/mcp.rs:23-129](), [cli/src/commands.rs:92-180]()

---

## Command Categories Overview

The following sections summarize each command category. For detailed command flags, parameters, and execution logic, consult the linked child pages.

### 5.1 Navigation and Browser Control
Controls browser lifecycles, window navigation, and viewport configurations. Supported commands include `open`, `goto`, `navigate`, `back`, `forward`, `reload`, `pushstate`, `close`, `tab`, and network routing flags. 
* For details, see [Navigation and Browser Control](#5.1).

Sources: [skill-data/core/references/commands.md:5-29](), [cli/src/commands.rs:92-180]()

### 5.2 Element Interaction
Handles direct page interactions using element references (`@e1`, `@e2`) generated during accessibility snapshots. Commands include `click`, `dblclick`, `fill`, `type`, `hover`, `focus`, `check`, `uncheck`, `select`, `drag`, and `scroll`. All element interactions route through the core element dispatch pipeline.
* For details, see [Element Interaction](#5.2).

Sources: [skill-data/core/references/commands.md:57-80](), [cli/src/commands.rs:92-180]()

### 5.3 Information Retrieval
Extracts data from the active page or elements, such as text, HTML, attributes, computed styles, bounding boxes, element counts, screenshots, PDFs, and full accessibility trees.
* For details, see [Information Retrieval](#5.3).

Sources: [skill-data/core/references/commands.md:85-120](), [cli/src/commands.rs:92-180]()

### 5.4 State and Session Management
Manages cookies, `localStorage`, session isolation, state snapshots (`state save` / `state load`), and performance optimization via the `batch` command which reduces IPC overhead.
* For details, see [State and Session Management](#5.4).

Sources: [skill-data/core/references/commands.md:31-41](), [cli/src/commands.rs:140-160]()

### 5.5 Authentication
Manages the local authentication vault. Commands include saving credentials (`auth save`), automating login flows (`auth login`), handling auth profiles, and storing credentials securely with AES-256-GCM encryption.
* For details, see [Authentication](#5.5).

Sources: [cli/src/commands.rs:131](), [cli/src/commands.rs:155]()

### 5.6 MCP Server and Tool Profiles
Exposes the Model Context Protocol server (`agent-browser mcp`). Manages `ToolProfile` groupings (`core`, `network`, `state`, `debug`, `tabs`, `react`, `mobile`, `webmcp`, `all`), tool listing pagination, and `call_tool` routing.
* For details, see [MCP Server and Tool Profiles](#5.6).

Sources: [cli/src/commands.rs:168](), [cli/src/mcp.rs:23-129]()

### 5.7 Diagnostics (doctor) and Upgrades
Provides diagnostic checks via the doctor subsystem (`cli/src/doctor/`), validating Chrome binaries, FFmpeg, network health, and launch flags (`--fix`, `--quick`, `--offline`), alongside upgrade helpers and TLS utilities.
* For details, see [Diagnostics (doctor) and Upgrades](#5.7).

Sources: [cli/src/commands.rs:169-171]()

---

## End-to-End Command Execution Architecture

The execution of any command flows from the CLI interface through the parsing layer, into the daemon, and finally to the browser provider via CDP.

```mermaid
graph TB
    subgraph "CLI Client"
        CLI_MAIN["main.rs"]
        PARSE["parse_command()\ncli/src/commands.rs"]
    end
    
    subgraph "Daemon Layer"
        DAEMON["Daemon Server"]
        EXEC["execute_command()"]
    end
    
    subgraph "Browser Integration"
        MGR["BrowserManager"]
        CDP["CdpClient WebSocket"]
    end
    
    CLI_MAIN --> PARSE
    PARSE --> DAEMON
    DAEMON --> EXEC
    EXEC --> MGR
    MGR --> CDP
```

**Diagram: Command Execution Flow Architecture**

Sources: [cli/src/main.rs:1-31](), [cli/src/commands.rs:10-180]()

---

# Page: Navigation and Browser Control

# Navigation and Browser Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands.rs](cli/src/commands.rs)
- [skill-data/core/references/commands.md](skill-data/core/references/commands.md)

</details>



This page documents commands for controlling browser navigation, viewport settings, and browser-level configuration. These commands manage the browser lifecycle, page navigation history, and environment settings like viewport size, device emulation, and network conditions.

For element interaction commands (click, type, fill), see **Element Interaction (5.2)**. For retrieving page content and element properties, see **Information Retrieval (5.3)**. For state management and sessions, see **State and Session Management (5.4)**.

## Navigation Commands

Navigation commands control page loading and history traversal. The system supports standard HTTP/HTTPS URLs, as well as special schemes like `file://`, `data:`, `about:`, and `chrome://` for local content and browser internals.

### Navigate (open, goto, navigate)

The `open` command launches or navigates to a URL. The CLI and daemon layers handle URL normalization and wait strategies to ensure reliable page loads.

**CLI Usage:**
```bash
agent-browser open example.com
agent-browser goto https://example.com
agent-browser navigate https://example.com --headers '{"Authorization":"Bearer token"}'
```[skill-data/core/references/commands.md:8-13]()

**URL Normalization:**
The CLI client normalizes navigation inputs via `normalize_navigation_url`. Bare hostnames automatically default to `https://`, while preserving schemes Chrome can open directly (`http://`, `https://`, `about:`, `data:`, `file:`, `chrome-extension://`, and `chrome://`) [cli/src/commands.rs:76-90]().

**Navigation Execution Flow:**

Title: Navigation Command Data Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_NAV["'open example.com'"]
    end

    subgraph "CodeEntitySpace"
        PARSE["is_top_level_command<br/>[cli/src/commands.rs:92]"]
        NORM["normalize_navigation_url<br/>[cli/src/commands.rs:76]"]
        NAV_CMD["navigate action<br/>[cli/src/native/actions.rs:73]"]
        B_MANAGER["BrowserManager<br/>[cli/src/native/browser.rs:4]"]
        CDP["CdpClient<br/>[cli/src/native/cdp/client.rs:9]"]
    end
    
    NL_NAV --> PARSE
    PARSE --> NORM
    NORM --> NAV_CMD
    NAV_CMD --> B_MANAGER
    B_MANAGER --> CDP
```

**Sources:**
- [cli/src/commands.rs:76-92]()
- [cli/src/native/actions.rs:51-57]()
- [cli/src/native/browser.rs:1-15]()
- [skill-data/core/references/commands.md:5-20]()

### History Navigation and SPA PushState

The CLI maps navigation operations directly to browser backend actions via the `CdpClient`.

- **Back**: `agent-browser back` navigates to the previous page in history [skill-data/core/references/commands.md:21-21]().
- **Forward**: `agent-browser forward` navigates to the next page in history [skill-data/core/references/commands.md:22-22]().
- **Reload**: `agent-browser reload` reloads the current page [skill-data/core/references/commands.md:23-23]().
- **PushState**: `agent-browser pushstate <url>` performs SPA client-side navigation, auto-detecting Next.js routers or falling back to `history.pushState` [skill-data/core/references/commands.md:24-26]().

**Sources:**
- [skill-data/core/references/commands.md:21-26]()

## Browser Connection and Lifecycle

### CDP Connection

The `connect` command attaches to an existing browser instance via Chrome DevTools Protocol (CDP). This utilizes auto-connection utilities to find the debugging endpoint [cli/src/native/browser.rs:8-10]().

**CLI Usage:**
```bash
# Connect to local Chrome with remote debugging on port 9222
agent-browser connect 9222

# Auto-discover running Chrome instance
agent-browser --auto-connect open example.com
```[docs/src/app/commands/page.mdx:34-34]()

### Launch Options and Validation

The `LaunchOptions` struct defines how the browser is started. To prevent invalid configurations, validation runs before spawning processes [cli/src/native/browser.rs:22-30]().

- **Extensions/Profiles vs CDP**: Disallows local extensions or profiles when connecting to a remote `cdp_url` [cli/src/native/browser.rs:33-43]().
- **Lightpanda Restrictions**: Lightpanda headless engine restricts extensions, profiles, headed mode, or custom Chrome arguments [cli/src/native/browser.rs:76-109]().

**Sources:**
- [cli/src/native/browser.rs:22-109]()
- [docs/src/app/commands/page.mdx:34-34]()

### Tab and Target Management

The system tracks browser tabs within the `BrowserManager`, filtering internal targets (`chrome://`, `chrome-extension://`, `devtools://`) via `should_track_target` to isolate AI interactions [cli/src/native/browser.rs:132-181]().

**Sources:**
- [cli/src/native/browser.rs:132-181]()
- [cli/src/mcp.rs:95-98]()

## Viewport, Device Emulation, and Display

Commands for modifying display characteristics are dispatched through the command execution pipeline [cli/src/native/e2e_tests.rs:62-67]().

| Command | Description | Code Constant |
| :--- | :--- | :--- |
| `set viewport` | Sets width, height, and scale factor. | `TOOL_SET_VIEWPORT` [cli/src/mcp.rs:75]() |
| `set device` | Emulates a specific device profile. | `TOOL_SET_DEVICE` [cli/src/mcp.rs:76]() |
| `set media` | Emulates CSS media features (e.g. dark mode). | `TOOL_SET_MEDIA` [cli/src/mcp.rs:81]() |

**Sources:**
- [cli/src/native/e2e_tests.rs:62-67]()
- [cli/src/mcp.rs:75-81]()

## Browser Settings and Environment

- **Geolocation**: Coordinates configuration for location APIs [cli/src/mcp.rs:77]().
- **Offline Mode**: Network availability toggle [cli/src/mcp.rs:78]().
- **HTTP Headers**: Global extra HTTP headers injection [cli/src/mcp.rs:79]().
- **Credentials**: HTTP Basic Auth credential management [cli/src/mcp.rs:80]().

**Sources:**
- [cli/src/mcp.rs:77-80]()

## Command Execution Flow

The following diagram traces the data flow from a CLI input through the native Rust command execution pipeline into browser control logic.

Title: System Command Execution Pipeline
```mermaid
graph TB
    subgraph "CLILayer"
        INPUT["User Input<br/>'agent-browser open'"]
        MCP_RS["mcp.rs<br/>TOOL_OPEN"]
    end

    subgraph "NativeDaemonLayer"
        EXEC["execute_command()<br/>[cli/src/native/e2e_tests.rs:63]"]
        D_STATE["DaemonState<br/>[cli/src/native/e2e_tests.rs:62]"]
        B_MGR["BrowserManager<br/>[cli/src/native/browser.rs:4]"]
        B_PROC["ChromeProcess<br/>[cli/src/native/browser.rs:8]"]
        CDP_CLIENT["CdpClient<br/>[cli/src/native/cdp/client.rs:9]"]
    end

    INPUT --> MCP_RS
    MCP_RS -- "JSON Action" --> EXEC
    EXEC --> D_STATE
    D_STATE -- "manages" --> B_MGR
    B_MGR -- "spawns" --> B_PROC
    B_PROC -- "communicates via" --> CDP_CLIENT
```

**Sources:**
- [cli/src/native/actions.rs:17-20]()
- [cli/src/native/browser.rs:1-15]()
- [cli/src/native/e2e_tests.rs:60-80]()
- [cli/src/mcp.rs:23-27]()
- [docs/src/app/commands/page.mdx:6-7]()

---

# Page: Element Interaction

# Element Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands.rs](cli/src/commands.rs)
- [cli/src/native/element.rs](cli/src/native/element.rs)
- [cli/src/native/interaction.rs](cli/src/native/interaction.rs)
- [cli/src/native/screenshot.rs](cli/src/native/screenshot.rs)
- [cli/src/native/snapshot.rs](cli/src/native/snapshot.rs)

</details>



This page documents commands for interacting with page elements: clicking, typing, filling, scrolling, hovering, dragging, and selecting. These commands accept element references (refs) from snapshots or CSS selectors. The system uses a specialized dispatch pipeline in `cli/src/native/interaction.rs` for native CDP-based execution.

For navigation commands (open, back, forward, reload), see [Navigation and Browser Control](5.1). For retrieving element properties and content, see [Information Retrieval](5.3).

Sources: [cli/src/native/interaction.rs:1-12]()

---

## Element Targeting and Ref Resolution

All interaction commands require an element selector, which can be:

1. **Element references (refs)**: `@e1`, `@e2`, etc., generated during the `snapshot` command.
2. **CSS selectors**: `#id`, `.class`, `button.primary`.

**Refs are strongly recommended** because they are validated at snapshot time and provide stable targeting for AI agents even when DOM attributes change. The CLI parses these refs in `parse_ref` which supports formats like `@e1`, `ref=e1`, or simply `e1` [cli/src/native/element.rs:124-147]().

### Ref Resolution Pipeline (Native)

In the native Rust daemon, refs are resolved using a `RefMap` which stores metadata about elements discovered during the last snapshot [cli/src/native/element.rs:18-31]().

**Title: Natural Language to Code Entity: Ref Resolution and Interaction Pipeline**
```mermaid
graph TD
    NLC["Natural Language: \"click @e5\""] --> CLI["CLI Command Parsing: commands::is_top_level_command()"]
    CLI --> EXE["Command Execution: actions::execute_command()"]
    EXE --> INT["Interaction Dispatch: interaction::click()"]
    INT --> RES["Resolution Layer: element::resolve_element_center()"]
    RES --> MAP["Metadata Store: RefMap struct"]
    MAP --> ENT["Ref Entry Lookup: RefEntry struct"]
    ENT --> CDP["CDP Protocol Call: CdpClient::send_command_typed()"]
    CDP --> BROWSER["Browser Target: DOM.getBoxModel / Input.dispatchMouseEvent"]
```
Sources: [cli/src/commands.rs:92-180](), [cli/src/native/interaction.rs:35-51](), [cli/src/native/element.rs:8-31]()

The `resolve_element_center` function implements a "fast path" using the cached `backend_node_id`. If the node is stale (e.g., the page re-rendered), it falls back to a search based on the stored role, name, and index (`nth`) to find the element again [cli/src/native/element.rs:9-16]().

### Ref Lifecycle

Refs are **invalidated** when the DOM changes significantly:
* After navigation (clicking links, form submission).
* After dynamic content loads (modals, dropdowns).
* After any action that modifies the page structure.

**Always re-snapshot after page changes:**
```bash
agent-browser snapshot                # Get refs: @e1, @e2
agent-browser click @e2               # Navigate to new page
agent-browser snapshot                # MUST re-snapshot to get fresh @e refs
```
Sources: [cli/src/native/snapshot.rs:216-223]()

---

## Mouse Interactions

### Click & Double Click
```bash
agent-browser click <selector> [--new-tab]
agent-browser dblclick <selector>
```
Native implementation resolves the element's center point and dispatches `Input.dispatchMouseEvent` via `CdpClient` [cli/src/native/interaction.rs:35-71](). Double clicks are implemented as a `click` with `click_count: 2` [cli/src/native/interaction.rs:73-90]().

### Hover
```bash
agent-browser hover <selector>
```
Moves the mouse to the element's center using `mouseMoved` event type via `Input.dispatchMouseEvent` [cli/src/native/interaction.rs:92-127]().

Sources: [cli/src/native/interaction.rs:35-127]()

---

## Keyboard and Form Interactions

### Fill vs Type
The system provides two distinct ways to input text:

| Command | Implementation | Behavior |
| :--- | :--- | :--- |
| `fill` | `Runtime.callFunctionOn` + `Input.insertText` | Clears input via JS, focuses, then inserts text. Faster and more reliable for large inputs [cli/src/native/interaction.rs:129-193](). |
| `type` | `Input.dispatchKeyEvent` (per char) | Simulates real key presses. Triggers `keydown`/`keyup` events for every character [cli/src/native/interaction.rs:195-237](). |

Sources: [cli/src/native/interaction.rs:129-237]()

### Press
```bash
agent-browser press <key> [selector]
```
Dispatches a single key press (e.g., `Enter`, `Control+a`). If a selector is provided, it focuses the element first [cli/src/native/interaction.rs:239-270]().

### Form Controls: Select, Check, Uncheck, Upload
```bash
agent-browser select <selector> <value...>
agent-browser check <selector>
agent-browser uncheck <selector>
agent-browser upload <selector> <file_paths...>
```
These commands target form inputs, checkboxes, radio buttons, and file inputs respectively, interacting via the DOM or file upload CDP domains.

Sources: [cli/src/commands.rs:102-113]()

---

## Scrolling and Viewport Positioning

### Scroll Command
```bash
agent-browser scroll <direction> [amount] [--selector <sel>]
```
Directions supported include `up`, `down`, `left`, `right`. If a selector is provided, the system scrolls that specific element. Otherwise, it scrolls the window [cli/src/commands.rs:119-121]().

### Scroll Into View
```bash
agent-browser scrollintoview <selector>
```
Forces the browser to scroll until the element is visible in the viewport using DOM operations. This is critical before taking screenshots or clicking elements outside the current viewport [cli/src/commands.rs:120-121]().

Sources: [cli/src/commands.rs:119-121]()

---

## The `interaction.rs` Dispatch Pipeline

The native Rust daemon handles interactions by communicating directly with the Chrome DevTools Protocol (CDP) via `CdpClient` [cli/src/native/interaction.rs:5-8]().

**Title: Natural Language to Code Entity: Fill Command Data Flow**
```mermaid
graph LR
    NL["Natural Language: \"fill @e1 'hello'\""] --> PARSE["Command Parser: commands::is_top_level_command()"]
    PARSE --> FUNC["Action Handler: interaction::fill()"]
    FUNC --> RESOLVE["Object Resolver: element::resolve_element_object_id()"]
    RESOLVE --> FOCUS["CDP Runtime: Runtime.callFunctionOn (focus)"]
    FOCUS --> CLEAR["CDP Runtime: Runtime.callFunctionOn (clear)"]
    CLEAR --> INSERT["CDP Input: Input.insertText"]
    INSERT --> RESP["Success Status"]
```
Sources: [cli/src/commands.rs:104](), [cli/src/native/interaction.rs:129-193](), [cli/src/native/element.rs:5-9]()

### Logic Flow for `interaction::fill`
1. **Resolve ID**: Calls `resolve_element_object_id` to obtain a CDP `RemoteObjectId` [cli/src/native/element.rs:5-9](), [cli/src/native/interaction.rs:137-144]().
2. **Focus**: Executes `this.focus()` via `Runtime.callFunctionOn` [cli/src/native/interaction.rs:146-159]().
3. **Clear**: Executes a JavaScript snippet to select all text, set `this.value = ''`, and dispatch an `input` event [cli/src/native/interaction.rs:161-179]().
4. **Insert**: Calls `Input.insertText` to place the new value into the focused input [cli/src/native/interaction.rs:181-190]().

### Cross-Origin Iframes
Interaction commands automatically handle iframes. If a ref belongs to an element inside an iframe, the `RefEntry` stores the `frame_id` [cli/src/native/element.rs:15-16](). The interaction logic resolves the dedicated CDP session ID for that iframe using session resolution helpers before dispatching mouse or keyboard events [cli/src/native/interaction.rs:44-56]().

Sources: [cli/src/native/interaction.rs:35-193](), [cli/src/native/element.rs:1-92]()

---

# Page: Information Retrieval

# Information Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/element.rs](cli/src/native/element.rs)
- [cli/src/native/interaction.rs](cli/src/native/interaction.rs)
- [cli/src/native/screenshot.rs](cli/src/native/screenshot.rs)
- [cli/src/native/snapshot.rs](cli/src/native/snapshot.rs)
- [cli/src/read.rs](cli/src/read.rs)

</details>



This document covers commands for extracting information from web pages, including page content, element properties, accessibility snapshots, visual captures, and diagnostic data. These commands are essential for AI agents to observe page state and extract data without modifying it.

---

## Overview

Information retrieval commands query the browser state and DOM. In the native Rust architecture, these commands flow from the CLI through the daemon to the `CdpClient`, which communicates directly with the browser via the Chrome DevTools Protocol (CDP).

Key capabilities include:
- **Page-level**: URL, title, HTML content, and PDF generation.
- **Element-level**: Text, attributes, values, bounding boxes, and computed styles.
- **Structured snapshots**: Compact accessibility trees with element references (refs) managed by `RefMap`.
- **Visual captures**: Screenshots with optional SVG-based annotations for interactive elements.
- **A11y Auditing**: Integrated accessibility audits using Deque's `axe-core`.
- **LLMS Read**: Specialized content extraction for LLMs via `/llms.txt` and markdown negotiation (`ReadOptions`).

All information retrieval commands return JSON responses when requested via the `--json` flag.

Sources: [cli/src/native/element.rs:27-31](), [cli/src/native/snapshot.rs:183-189](), [cli/src/native/screenshot.rs:48-62](), [cli/src/read.rs:33-54]()

---

## Command Processing Flow (Native)

The following diagram traces how an information retrieval command moves through the system, specifically highlighting the transition from high-level CLI commands to low-level CDP calls using exact code entities.

**Retrieval Dispatch Pipeline**
```mermaid
graph TB
    CLI["cli::commands::parse_command"]
    DAEMON["daemon::actions::execute_command"]
    CDP["native::cdp::client::CdpClient"]
    BROWSER["BrowserProcess"]

    subgraph "Retrieval Handlers"
        SNAPSHOT["native::snapshot::take_snapshot"]
        SCREENSHOT["native::screenshot::take_screenshot"]
        RESOLVE["native::element::resolve_element_object_id"]
        AUDIT["native::a11y::run_expression"]
    end

    CLI -- "JSON Request" --> DAEMON
    DAEMON --> SNAPSHOT
    DAEMON --> SCREENSHOT
    DAEMON --> RESOLVE
    DAEMON --> AUDIT
    
    SNAPSHOT -- "Accessibility.getFullAXTree" --> CDP
    SCREENSHOT -- "Page.captureScreenshot" --> CDP
    RESOLVE -- "DOM.resolveNode" --> CDP
    AUDIT -- "Runtime.evaluate" --> CDP
    
    CDP -- "WebSocket JSON-RPC" --> BROWSER
```

Sources: [cli/src/native/snapshot.rs:35-38](), [cli/src/native/screenshot.rs:209-211](), [cli/src/native/element.rs:137-144]()

---

## Page Information Commands

### get url / get title
Returns the current URL or page title. These are basic queries that verify the agent's location.

**CLI syntax:**
```bash
agent-browser get url
agent-browser get title
```

**Implementation:** These commands retrieve state from the active browser session via CDP commands sent by the daemon.

Sources: [cli/src/native/client.rs:1-50]()

---

### get text / get value / get attr
These commands retrieve specific data from elements using either CSS selectors or refs (`@e1`).

| Command | Action | Description |
|---------|--------|-------------|
| `get text <sel>` | `text` | Returns the `innerText` or `textContent`. |
| `get html <sel>` | `html` | Returns the `innerHTML`. |
| `get value <sel>` | `value` | Returns the `value` property of inputs/textareas. |
| `get attr <sel> <attr>` | `attribute` | Returns a specific HTML attribute (e.g., `href`). |

**Implementation:** The daemon uses `resolve_element_object_id` in [cli/src/native/element.rs:137-144]() (via `interaction.rs`) to find the element, then executes `Runtime.callFunctionOn` via CDP to extract the property.

Sources: [cli/src/native/interaction.rs:129-193](), [cli/src/native/element.rs:137-144]()

---

## Snapshots and Accessibility Tree

The `snapshot` command is the primary vision mechanism for text-based AI agents. It extracts a hierarchical view of the page based on the ARIA accessibility tree.

### snapshot
Generates a compact tree with stable element references managed via `RefMap`.

**CLI syntax:**
```bash
agent-browser snapshot -i -c -d 5
```

**Options (`SnapshotOptions`):**
- `-i, --interactive`: Only include actionable elements defined in `INTERACTIVE_ROLES` (buttons, links, inputs). [cli/src/native/snapshot.rs:107-126](), [cli/src/native/snapshot.rs:185]()
- `-c, --compact`: Remove empty structural nodes like generic divs defined in `STRUCTURAL_ROLES`. [cli/src/native/snapshot.rs:141-162](), [cli/src/native/snapshot.rs:186]()
- `-d, --depth`: Limit how deep the tree traversal goes. [cli/src/native/snapshot.rs:187]()

**Snapshot Generation Logic**
```mermaid
graph TD
    START["native::snapshot::take_snapshot"] --> ENABLE["Enable DOM & Accessibility Domains"]
    ENABLE --> TREE["CdpClient::Accessibility.getFullAXTree"]
    TREE --> TRAVERSE["Traverse AXNode Tree"]
    TRAVERSE --> FILTER{"Is Interactive?<br/>INTERACTIVE_ROLES"}
    FILTER -- "Yes" --> REF["Assign Ref @eN & Add to RefMap"]
    FILTER -- "No" --> COMPACT{"Is Compact Mode?"}
    COMPACT -- "Yes" --> SKIP["Skip Node"]
    COMPACT -- "No" --> KEEP["Keep Structural Node<br/>STRUCTURAL_ROLES"]
    REF --> NEXT["Process Children"]
    KEEP --> NEXT
    SKIP --> NEXT
```

Sources: [cli/src/native/snapshot.rs:107-189](), [cli/src/native/element.rs:27-51]()

---

## Visual Capture Commands

### screenshot
Captures the current viewport or full page using `ScreenshotOptions`.

**CLI syntax:**
```bash
agent-browser screenshot --annotate --full-page
```

**Annotated Screenshots:**
When `--annotate` is enabled in `ScreenshotOptions`, `take_screenshot` executes the following pipeline:
1. Retrieves the current `RefMap` entries using `entries_sorted()`. [cli/src/native/element.rs:120-135]()
2. Injects a temporary SVG overlay into the page DOM containing numbered labels that correspond to refs via `inject_annotation_overlay`. [cli/src/native/screenshot.rs:124-129]()
3. Captures the screenshot via `Page.captureScreenshot` in `capture_screenshot_base64`. [cli/src/native/screenshot.rs:156-214]()
4. Removes the overlay via `remove_annotation_overlay` to restore page state. [cli/src/native/screenshot.rs:134-136]()

Sources: [cli/src/native/screenshot.rs:48-154](), [cli/src/native/element.rs:120-135]()

---

## Specialized Retrieval

### Accessibility Audit (A11y)
The `a11y` command performs an automated accessibility audit using a vendored version of `axe-core`.

**Implementation:**
The system injects accessibility testing logic into an isolated runtime world to avoid interfering with page scripts, executing `Runtime.evaluate` to retrieve violations and incomplete checks.

Sources: [cli/src/native/snapshot.rs:1-10]()

### LLMS Read
The `read` command is a high-level retrieval tool designed for LLM consumption, configured via `ReadOptions`. It handles URL normalization, markdown negotiation, and `/llms.txt` discovery.

**Features:**
- **Markdown Negotiation**: Sets the `Accept` header to prioritize markdown and plain text. [cli/src/read.rs:12]()
- **LLMS Mode**: Can automatically fetch `/llms.txt` or `/llms-full.txt` if available (`LlmsMode`). [cli/src/read.rs:16-30](), [cli/src/read.rs:38-39]()
- **Domain Security**: Enforces `allowed_domains` during redirects. [cli/src/read.rs:48-51](), [cli/src/read.rs:201-208]()

Sources: [cli/src/read.rs:1-149]()

---

## Output Formatting and Security

The CLI handles the presentation of retrieved information, applying security filters and limits before printing to stdout.

### Content Boundaries
To prevent prompt injection attacks where a malicious webpage might try to terminate the agent's output and inject its own commands, `agent-browser` can wrap retrieved content in random nonces generated via CSPRNG.

Sources: [cli/src/read.rs:1-10]()

### Output Truncation
To avoid overwhelming LLM context windows, the system clips strings that exceed configured maximum output limits.

Sources: [cli/src/read.rs:11-15]()

---

# Page: State and Session Management

# State and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/build.rs](cli/build.rs)
- [cli/src/native/auth.rs](cli/src/native/auth.rs)
- [cli/src/native/cdp/types.rs](cli/src/native/cdp/types.rs)
- [cli/src/native/cookies.rs](cli/src/native/cookies.rs)
- [cli/src/native/network.rs](cli/src/native/network.rs)
- [cli/src/native/state.rs](cli/src/native/state.rs)
- [skill-data/core/references/session-management.md](skill-data/core/references/session-management.md)

</details>



This page documents the technical implementation and usage of browser state save/load mechanisms, session management, cookies, local and session storage, profile management, and batch command execution for reducing IPC overhead in the `agent-browser` native Rust daemon.

## Session Management and Isolation

The `agent-browser` supports multiple isolated session modes managed through CLI flags and coordinated by the native daemon layer. Sessions can be default (transient, in-memory), named (`--session <id>`), or disk-backed persistent (`--restore`).

Each session maintains complete isolation over:
- Cookies and browsing history `[skill-data/core/references/session-management.md:43-48]()`.
- LocalStorage, SessionStorage, and IndexedDB `[skill-data/core/references/session-management.md:43-48]`.
- Open browser tabs and target bindings `[skill-data/core/references/session-management.md:49-50]()`.

When sharing a single browser instance across sessions via `--cdp`, the `--pin-tab` flag (or `AGENT_BROWSER_PIN_TAB=1`) enforces strict tab binding, associating each session with a specific `targetId` to prevent session cross-talk or tab stealing `[skill-data/core/references/session-management.md:51-68]()`.

Sources: `[skill-data/core/references/session-management.md:1-72]()`, `[cli/src/native/state.rs:16-17]()`

## State Save and Load Mechanisms

State persistence captures the complete storage state of a browser context, including all cookies and origin-specific web storage (`localStorage` and `sessionStorage`).

### Implementation of `state_save` and `state_load`
State extraction and restoration are implemented in `[cli/src/native/state.rs:1-1061]()`. The `StorageState` struct acts as the top-level container for cookies and origin storage `[cli/src/native/state.rs:18-23]()`:

```rust
pub struct StorageState {
    pub cookies: Vec<Cookie>,
    pub origins: Vec<OriginStorage>,
}
```

When saving state across multiple origins without making real outbound network calls, `collect_storage_via_temp_target` creates an `about:blank` target via `Target.createTarget`, attaches via `Target.attachToTarget`, and intercepts requests using the `Fetch` domain (`Fetch.enable`) to serve blank HTML while crawling known origins to execute `Runtime.evaluate` script snippets `[cli/src/native/state.rs:113-208]()`.

Sources: `[cli/src/native/state.rs:18-208]()`, `[cli/src/native/cookies.rs:27-60]()`

## Cookies and Web Storage

The system handles cookies and local/session storage through dedicated native modules interacting over CDP.

### Cookie Operations
Cookie helpers are implemented in `[cli/src/native/cookies.rs:1-101]`:
- `get_all_cookies`: Invokes `Network.getAllCookies` to fetch all session cookies `[cli/src/native/cookies.rs:27-38]()`.
- `get_cookies`: Retrieves cookies filtered by a set of URLs `[cli/src/native/cookies.rs:40-60]()`.
- `set_cookies`: Sets cookies via `Network.setCookies`, auto-filling URLs from `current_url` if domain/path parameters are omitted `[cli/src/native/cookies.rs:62-93]()`.
- `clear_cookies`: Clears all browser cookies via `Network.clearBrowserCookies` `[cli/src/native/cookies.rs:95-100]()`.

### Web Storage Entities
Web storage is mapped through `OriginStorage` and `StorageEntry` structs `[cli/src/native/state.rs:25-39]()`:
- `OriginStorage`: Associates an origin URL with its `local_storage` and `session_storage` entries `[cli/src/native/state.rs:27-32]()`.
- `StorageEntry`: Stores individual key-value pairs `[cli/src/native/state.rs:36-39]()`.

Sources: `[cli/src/native/cookies.rs:1-100]`, `[cli/src/native/state.rs:18-39]()`

## Profile Management and Encryption

Authentication credentials and state profiles can be stored securely and reused across agent runs.

### Encryption Architecture
Profiles are encrypted using AES-256-GCM (`aes_gcm` crate) `[cli/src/native/auth.rs:1-167]()`:
- **Key Resolution:** The key is loaded from the `AGENT_BROWSER_ENCRYPTION_KEY` environment variable or the `~/.agent-browser/.encryption-key` file `[cli/src/native/auth.rs:85-112]()`.
- **Auto-generation:** If no key exists, `ensure_encryption_key` generates a cryptographically secure 256-bit key and stores it with strict filesystem permissions (`0o600`) `[cli/src/native/auth.rs:115-149]()`.
- **Payload Structure:** Encrypted profiles are serialized into a JSON envelope containing version, IV, `authTag`, and base64-encoded ciphertext `[cli/src/native/auth.rs:152-195]()`.

Sources: `[cli/src/native/auth.rs:1-195]()`

## Batch Commands for IPC Overhead Reduction

To minimize IPC roundtrip latency and overhead between the CLI client and the native daemon during complex automated sequences, `agent-browser` supports batch command execution. Multiple CDP or browser automation actions are queued and dispatched in a single request payload, executing sequentially within the daemon process and returning a unified array of responses.

Sources: `[skill-data/core/references/session-management.md:1-72]()`

## Implementation Architecture

### State Data Structures and Storage Flow
```mermaid
classDiagram
    class StorageState {
        +Vec~Cookie~ cookies
        +Vec~OriginStorage~ origins
    }
    class OriginStorage {
        +String origin
        +Vec~StorageEntry~ local_storage
        +Vec~StorageEntry~ session_storage
    }
    class StorageEntry {
        +String name
        +String value
    }
    class Cookie {
        +String name
        +String value
        +String domain
        +String path
        +bool http_only
        +bool secure
    }
    class AuthProfile {
        +String name
        +String url
        +String username
        +String password
    }

    StorageState *-- OriginStorage : "contains"
    StorageState *-- Cookie : "contains"
    OriginStorage *-- StorageEntry : "contains local/session"
    AuthProfile --|> AuthProfile : "encrypted with Aes256Gcm"
```
Sources: `[cli/src/native/state.rs:18-39]`, `[cli/src/native/cookies.rs:6-25]`, `[cli/src/native/auth.rs:9-26]`

### State Save Sequence
```mermaid
sequenceDiagram
    participant CLI as "cli/src/main.rs"
    participant State as "cli/src/native/state.rs"
    participant Cookies as "cli/src/native/cookies.rs"
    participant CDP as "cli/src/native/cdp/client.rs"

    CLI->>State: "collect_storage_via_temp_target"
    State->>CDP: "Target.createTarget" (about:blank)
    State->>CDP: "Target.attachToTarget"
    Note over State,CDP: Intercepts requests with Fetch domain
    State->>State: "eval_origin_storage"
    State->>CDP: "Runtime.evaluate" (extracts storage)
    CLI->>Cookies: "get_all_cookies"
    Cookies->>CDP: "Network.getAllCookies"
    State->>State: "encrypt_profile" (Aes256Gcm)
```
Sources: `[cli/src/native/state.rs:113-208]`, `[cli/src/native/state.rs:89-108]`, `[cli/src/native/cookies.rs:27-38]`, `[cli/src/native/auth.rs:152-182]`

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/build.rs](cli/build.rs)
- [cli/src/native/auth.rs](cli/src/native/auth.rs)
- [cli/src/native/cdp/types.rs](cli/src/native/cdp/types.rs)
- [cli/src/native/cookies.rs](cli/src/native/cookies.rs)
- [cli/src/native/network.rs](cli/src/native/network.rs)
- [cli/src/native/state.rs](cli/src/native/state.rs)
- [skill-data/core/references/authentication.md](skill-data/core/references/authentication.md)
- [skill-data/core/references/profiling.md](skill-data/core/references/profiling.md)
- [skill-data/core/templates/authenticated-session.sh](skill-data/core/templates/authenticated-session.sh)
- [skill-data/core/templates/capture-workflow.sh](skill-data/core/templates/capture-workflow.sh)
- [skill-data/core/templates/form-automation.sh](skill-data/core/templates/form-automation.sh)

</details>



This page documents the authentication vault system: saving credentials, automated login (`auth login`), auth profiles, and AES-256-GCM encrypted credential storage. The authentication vault is designed for AI agents that need to authenticate to websites without exposing passwords in command output, daemon IPC channels, or logs.

For details on session persistence (cookies and localStorage) after authentication, see [4.1 Sessions and State](). For security policies that control authentication actions, see [6.3 Action Policies]().

---

## Overview

The authentication vault provides secure, encrypted storage for login credentials referenced by profile name. Credentials are encrypted at rest using AES-256-GCM [cli/src/native/auth.rs:1-2]().

**Key Features:**
- **Named Profiles**: Store multiple credentials under human-readable names via the `AuthProfile` struct [cli/src/native/auth.rs:9-26]().
- **Automatic Encryption**: All credentials encrypted with `Aes256Gcm` before writing to disk [cli/src/native/auth.rs:152-182]().
- **Safe Input**: Command parsing supports standard input for sensitive data to prevent password exposure in shell history.
- **Automated Login**: `auth login` command navigates to the login page, fills credentials, and submits the form [skill-data/core/references/authentication.md:124-146]().
- **Custom Selectors**: Support for non-standard login forms via optional `username_selector`, `password_selector`, and `submit_selector` fields [cli/src/native/auth.rs:17-21]().

**Storage Location:** Managed via `get_auth_dir()` pointing to `~/.agent-browser/auth/` [cli/src/native/auth.rs:45-51]().

**Encryption Key:** Retrieved via `get_encryption_key()` from `AGENT_BROWSER_ENCRYPTION_KEY` or `~/.agent-browser/.encryption-key`, or auto-generated via `ensure_encryption_key()` [cli/src/native/auth.rs:85-149]().

Sources: [cli/src/native/auth.rs:1-2](), [cli/src/native/auth.rs:9-26](), [cli/src/native/auth.rs:45-51](), [cli/src/native/auth.rs:85-149](), [cli/src/native/auth.rs:152-182](), [skill-data/core/references/authentication.md:124-146]()

---

## Data Structures

The core data structure for the authentication system is `AuthProfile`, which defines how credentials and form selectors are persisted.

### The AuthProfile Struct
The `AuthProfile` struct (aliased as `Credential` for backward compatibility) stores parameters required to execute an automated login flow [cli/src/native/auth.rs:9-30]().

| Field | Type | Description |
|-------|------|-------------|
| `name` | `String` | Unique profile identifier [cli/src/native/auth.rs:12-12](). |
| `url` | `String` | Target login URL [cli/src/native/auth.rs:13-13](). |
| `username` | `String` | Login username or email [cli/src/native/auth.rs:14-14](). |
| `password` | `String` | Secret password (encrypted at rest) [cli/src/native/auth.rs:15-15](). |
| `username_selector` | `Option<String>` | Optional CSS selector for the username input [cli/src/native/auth.rs:17-19](). |
| `password_selector` | `Option<String>` | Optional CSS selector for the password input [cli/src/native/auth.rs:18-20](). |
| `submit_selector` | `Option<String>` | Optional CSS selector for the submit button [cli/src/native/auth.rs:21-21](). |
| `created_at` | `Option<String>` | ISO timestamp of profile creation [cli/src/native/auth.rs:23-23](). |
| `last_login_at` | `Option<String>` | ISO timestamp of the last successful login [cli/src/native/auth.rs:25-25](). |

Sources: [cli/src/native/auth.rs:9-30]()

---

## Encryption Implementation

Authentication records are protected using AES-256-GCM encryption [cli/src/native/auth.rs:1-2](). 

### Key Management Logic
The `get_encryption_key()` function checks the `AGENT_BROWSER_ENCRYPTION_KEY` environment variable or the `~/.agent-browser/.encryption-key` file [cli/src/native/auth.rs:85-105](). If neither is available, `ensure_encryption_key()` generates a 32-byte key using `getrandom::getrandom()` and writes it with restrictive Unix permissions (`0o600`) [cli/src/native/auth.rs:115-149]().

### Encryption Flow
When saving a profile, `encrypt_profile()` performs authenticated encryption [cli/src/native/auth.rs:152-182]():
1. Retrieves or generates the 256-bit encryption key via `ensure_encryption_key()` [cli/src/native/auth.rs:153-153]().
2. Serializes the `AuthProfile` struct to JSON [cli/src/native/auth.rs:157-158]().
3. Generates a 12-byte random IV/nonce using `getrandom::getrandom()` [cli/src/native/auth.rs:160-161]().
4. Encrypts the plaintext using `Aes256Gcm` [cli/src/native/auth.rs:164-166]().
5. Constructs an `EncryptedPayload` containing the base64-encoded IV, authentication tag, and ciphertext [cli/src/native/auth.rs:172-195]().

Diagram: Encryption Flow (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Plaintext["PlaintextAuthProfile"]
        MasterKey["EncryptionKey256Bit"]
        Nonce["RandomNonce12Bytes"]
    end

    subgraph "CodeEntitySpace"
        EnsureKey["auth.rs::ensure_encryption_key()"]
        GetRand["getrandom::getrandom()"]
        Encrypt["auth.rs::encrypt_profile()"]
        Cipher["aes_gcm::Aes256Gcm"]
        Payload["auth.rs::EncryptedPayload"]
    end

    Plaintext --> Encrypt
    MasterKey --> EnsureKey
    EnsureKey --> Encrypt
    Nonce --> GetRand
    GetRand --> Encrypt
    Encrypt --> Cipher
    Cipher --> Payload
```
Sources: [cli/src/native/auth.rs:85-149](), [cli/src/native/auth.rs:152-195]()

---

Profile names must strictly conform to `/^[a-zA-Z0-9_-]+$/`, validated by `validate_profile_name()` [cli/src/native/auth.rs:31-43](). Profiles are saved to `{profile_name}.json` inside `get_auth_dir()` [cli/src/native/auth.rs:45-55]().

Diagram: Command Processing and Profile Resolution
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CLICommand["AuthSaveOrLoginCLI"]
        ProfileName["ProfileNameString"]
    end

    subgraph "CodeEntitySpace"
        ValidateName["auth.rs::validate_profile_name()"]
        GetDir["auth.rs::get_auth_dir()"]
        DecryptProfile["auth.rs::decrypt_profile()"]
        CdpClient["cdp::client::CdpClient"]
    end

    CLICommand --> ProfileName
    ProfileName --> ValidateName
    ValidateName --> GetDir
    GetDir --> DecryptProfile
    DecryptProfile --> CdpClient
```
Sources: [cli/src/native/auth.rs:31-55](), [cli/src/native/auth.rs:197-202]()

---

## Integration with State Management

Once authentication succeeds, cookies and storage state can be saved using `state save` [skill-data/core/references/authentication.md:48-48](). The state system extracts cookies via `Network.getAllCookies` [cli/src/native/cookies.rs:27-38]() and origin storage via `Runtime.evaluate` [cli/src/native/state.rs:88-108](). If configured, state files are also protected at rest using AES-256-GCM [cli/src/native/auth.rs:85-93]().

Sources: [skill-data/core/references/authentication.md:48-48](), [cli/src/native/auth.rs:85-93](), [cli/src/native/cookies.rs:27-38](), [cli/src/native/state.rs:88-108]()

---

# Page: MCP Server and Tool Profiles

# MCP Server and Tool Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/mcp.rs](cli/src/mcp.rs)
- [cli/src/native/recording.rs](cli/src/native/recording.rs)
- [skill-data/core/references/video-recording.md](skill-data/core/references/video-recording.md)

</details>



The `agent-browser mcp` command runs an embedded Model Context Protocol (MCP) server over standard input and standard output using newline-delimited JSON-RPC messages [cli/src/mcp.rs:1-10](). This subsystem exposes agent-browser's comprehensive browser automation capabilities directly to MCP-compatible AI clients (such as Claude Desktop or custom agent runtimes) without requiring an intermediate HTTP or WebSocket daemon proxy. 

---

## 1. JSON-RPC Transport & Protocol Lifecycle

The MCP server relies exclusively on standard I/O streams for communication [cli/src/mcp.rs:1-7](). To ensure protocol stability and prevent corrupted JSON-parsing on the client side, standard output (`stdout`) is strictly reserved for newline-delimited JSON-RPC messages, while diagnostic logs and tracing are directed elsewhere.

The server negotiates version compatibility using standard MCP initialization handshakes, supporting recent protocol specifications:

* **Current Protocol Version**: `"2025-11-25"` [cli/src/mcp.rs:21-21]()
* **Supported Versions**: `["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]` [cli/src/mcp.rs:22-23]()

```mermaid
graph TD
    A["MCP Client"] -->|"stdio (JSON-RPC Request)"| B["cli/src/mcp.rs (Stdio Reader)"]
    B --> C["Protocol Version Validation"]
    C --> D["Method Dispatcher"]
    D -->|"stdout (JSON-RPC Response)"| A

    subgraph Code Entity Space
        B
        C
        D
    end

    subgraph Natural Language Space
        A
    end
```
*Sources: [cli/src/mcp.rs:1-23]()*

---

## 2. Tool Profile Groupings

To prevent overwhelming small context windows or injecting hundreds of low-level tools simultaneously, `agent-browser mcp` organizes its expansive command surface into distinct **Tool Profiles**. Clients can request specific subsets or load the aggregate profile.

The available profile groupings include:
* **`core`**: Essential navigation, snapshotting, and primary element interaction tools (`open`, `snapshot`, `click`, `fill`, `read`, etc.).
* **`network`**: Network interception, routing, mocking, and HAR recording tools (`agent_browser_network_route`, `agent_browser_network_har_start`, etc.).
* **`state`**: Session persistence, storage manipulation, and cookie controls (`agent_browser_storage_get`, `agent_browser_cookies_get`, etc.).
* **`debug`**: Diagnostics, console logging, error capture, tracing, and profiling (`agent_browser_console`, `agent_browser_errors`, `agent_browser_trace_start`, etc.).
* **`tabs`**: Tab and window management, frame switching (`agent_browser_tab_new`, `agent_browser_frame_switch`, etc.).
* **`react`**: React DevTools integration and component tree introspection.
* **`mobile`**: Device emulation, geolocation, and viewport controls.
* **`webmcp`**: Experimental page-exposed tool discovery and invocation.
* **`all`**: Exposes the entire suite of registered automation primitives.

---

## 3. Tool Listing and Pagination

Because agent-browser registers over a hundred distinct capabilities (ranging from basic clicks to specialized debugging hooks), the `tools/list` RPC endpoint implements strict pagination to manage payload size and client memory limits [cli/src/mcp.rs:24-24]().

* **Page Size (`TOOL_LIST_PAGE_SIZE`)**: Fixed at `64` tools per listing page [cli/src/mcp.rs:24-24]().
* **Cursor Mechanics**: Clients traverse the tool manifest using an opaque string cursor returned in paginated responses when total registered tools exceed the page threshold.

```mermaid
graph TD
    A["tools/list Request"] --> B["Tool Registry Filter"]
    B --> C["Apply ToolProfile Grouping"]
    C --> D["Slice by TOOL_LIST_PAGE_SIZE (64)"]
    D --> E["Return Page & nextCursor"]

    subgraph Code Entity Space
        B
        C
        D
        E
    end
```
*Sources: [cli/src/mcp.rs:24-128]()*

---

## 4. `call_tool` Dispatch Pipeline

When an MCP client invokes a tool via `tools/call`, the server translates the JSON-RPC parameters into equivalent CLI execution semantics [cli/src/mcp.rs:1-9](). Rather than maintaining duplicate execution logic, tool calls are delegated directly to the current binary operating in `--json` mode [cli/src/mcp.rs:4-5]().

This architecture guarantees that MCP-driven automation behaves identically to direct shell invocations or daemon-routed commands, including shared persistent state management, secure credential handling, and platform-specific Job Object / headless desktop lifecycles on Windows [cli/src/mcp.rs:6-9]().

```mermaid
graph TD
    A["Client Tool Call (tools/call)"] --> B["mcp.rs: dispatch_tool_call()"]
    B --> C["Construct CLI Argument Vector"]
    C --> D["Spawn Binary with --json Flag"]
    D --> E["Capture Stdout/Stderr Result"]
    E --> F["Format JSON-RPC ToolResult Response"]

    subgraph Code Entity Space
        B
        C
        D
        E
        F
    end
```
*Sources: [cli/src/mcp.rs:1-10]*

---

# Page: Diagnostics (doctor) and Upgrades

# Diagnostics (doctor) and Upgrades

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/ca_bundle.rs](cli/src/ca_bundle.rs)
- [cli/src/doctor/chrome.rs](cli/src/doctor/chrome.rs)
- [cli/src/doctor/ffmpeg.rs](cli/src/doctor/ffmpeg.rs)
- [cli/src/doctor/helpers.rs](cli/src/doctor/helpers.rs)
- [cli/src/doctor/launch.rs](cli/src/doctor/launch.rs)
- [cli/src/doctor/mod.rs](cli/src/doctor/mod.rs)
- [cli/src/doctor/network.rs](cli/src/doctor/network.rs)
- [cli/src/tls.rs](cli/src/tls.rs)

</details>



## Purpose and Scope
This page documents the diagnostics subsystem (`cli/src/doctor/`), which inspects the local environment, browser installations, recording dependencies, network endpoints, and daemon states to ensure `agent-browser` is fully operational. It also covers repair automation (`--fix`), install/upgrade workflows, and Transport Layer Security (TLS) configuration through custom Certificate Authority (CA) bundles (`cli/src/ca_bundle.rs` and `cli/src/tls.rs`).

---

## 1. The Doctor Subsystem Architecture (`cli/src/doctor/`)

The doctor subsystem is orchestrated by `run_doctor` in `cli/src/doctor/mod.rs`, which executes a sequence of check submodules, collects results into `Check` structs, evaluates a `Summary`, and returns a process exit code (`0` for success, `1` if any check fails).

The core structures governing diagnostics are defined as follows:
- `DoctorOptions`: Configures CLI flags such as `offline`, `quick`, `fix`, `json`, `webgpu`, `debug`, and `headed` [cli/src/doctor/mod.rs:28-43]().
- `Status`: Represents the health level of an individual check: `Pass`, `Warn`, `Fail`, or `Info` [cli/src/doctor/mod.rs:45-52]().
- `Check`: A data structure holding an identifier (`id`), categorical grouping (`category`), health `status`, human-readable `message`, and an optional `fix` command hint [cli/src/doctor/mod.rs:74-81]().

### Doctor Execution Flow

```mermaid
graph TD
    A["run_doctor"] --> B["environment::check"]
    A --> C["chrome::check"]
    A --> D["ffmpeg::check"]
    A --> E["daemon::check"]
    A --> F["config::check"]
    A --> G["security::check"]
    A --> H["providers::check"]
    A --> I{"opts.offline?"}
    I -- "False" --> J["network::check"]
    I -- "True" --> K["Skip Network"]
    A --> L{"opts.quick?"}
    L -- "False" --> M["launch::check"]
    L -- "True" --> K2["Skip Launch"]
    A --> N{"opts.webgpu?"}
    N -- "True" --> O["webgpu::check"]
    N -- "False" --> P["Skip WebGPU"]
    A --> Q{"opts.fix?"}
    Q -- "True" --> R["fix::run"]
    Q -- "False" --> S["summarize"]
    R --> S
    S --> T["print_text / print_json"]
```
*Sources: [cli/src/doctor/mod.rs:105-144]()*

---

## 2. Diagnostic Probes

### Chrome & Alternate Engines (`cli/src/doctor/chrome.rs`)
The Chrome probe inspects the local environment for a compatible browser binary [cli/src/doctor/chrome.rs:10-41]():
- Locates Chrome via `crate::native::cdp::chrome::find_chrome()`.
- Queries the binary version using platform-specific mechanisms (e.g., Windows file version info APIs via `query_chrome_version`).
- Inspects the cache directory (`crate::install::get_browsers_dir()`), Puppeteer fallback cache directories, and existing Chrome user data profiles (`find_chrome_user_data_dir`) [cli/src/doctor/chrome.rs:43-89]().
- Validates alternate engines when `AGENT_BROWSER_ENGINE` is set to `lightpanda` or `obscura` [cli/src/doctor/chrome.rs:91-135]().

### Recording & Ffmpeg (`cli/src/doctor/ffmpeg.rs`)
Recording capabilities require `ffmpeg` with specific encoders (`libvpx` for `.webm` files and `libx264` for `.mp4` files) [cli/src/doctor/ffmpeg.rs:1-17]():
- Probes for the `ffmpeg` binary on `PATH` via `which_path` [cli/src/doctor/ffmpeg.rs:20-28]().
- Parses version information from `ffmpeg -version` [cli/src/doctor/ffmpeg.rs:22,164-172]().
- Scans available encoders from `ffmpeg -encoders` to ensure `libvpx` and `libx264` are compiled in [cli/src/doctor/ffmpeg.rs:23,174-193]().
- Missing `ffmpeg` or missing encoders result in `Status::Warn` (rather than `Status::Fail`), ensuring machines without recording capabilities can still run standard browser automation [cli/src/doctor/ffmpeg.rs:6-7,51-60]().

### Live Launch Probe (`cli/src/doctor/launch.rs`)
Unless `--quick` is specified, `launch::check` performs a live end-to-end browser launch [cli/src/doctor/launch.rs:1-16]():
- Bypasses live testing if cloud providers (`AGENT_BROWSER_PROVIDER`) or existing CDP endpoints (`AGENT_BROWSER_CDP`) are configured [cli/src/doctor/launch.rs:19-36]().
- Spawns a temporary scratch session daemon via `ensure_daemon` [cli/src/doctor/launch.rs:53-105]().
- Sends a JSON command envelope to `launch` headless Chrome and navigate to `about:blank` [cli/src/doctor/launch.rs:110-144]().
- Uses a `LaunchGuard` `Drop` implementation to guarantee cleanup of daemon state files and background processes even if a panic or early return occurs [cli/src/doctor/launch.rs:4-5,183-194]().

### Network Reachability (`cli/src/doctor/network.rs`)
The network probe tests external endpoint connectivity using a 3-second timeout over a single-threaded Tokio runtime [cli/src/doctor/network.rs:1-8,110-165]():
- Applies TLS trust options (`crate::tls::process_options()`) to a `reqwest` HTTP client builder [cli/src/doctor/network.rs:29-49]().
- Probes the Chrome for Testing CDN (`googlechromelabs.github.io`) [cli/src/doctor/network.rs:58-69]().
- Probes the Vercel AI Gateway (`AI_GATEWAY_API_KEY` / `AI_GATEWAY_URL`) if configured [cli/src/doctor/network.rs:70-82]().
- Probes active cloud browser provider endpoints (`Browserbase`, `Browserless`, `Browser-Use`, `Kernel`) when `AGENT_BROWSER_PROVIDER` is set [cli/src/doctor/network.rs:84-110]().

*Sources: [cli/src/doctor/chrome.rs:1-136](), [cli/src/doctor/ffmpeg.rs:1-146](), [cli/src/doctor/launch.rs:1-168](), [cli/src/doctor/network.rs:1-165]()*

---

## 3. Options and Automated Repairs (`--fix`)

The behavior of `agent-browser doctor` is controlled via `DoctorOptions`:
- `--offline`: Disables network reachability checks (`network::check`) [cli/src/doctor/mod.rs:30,118-120]().
- `--quick`: Skips the live browser launch test (`launch::check`) [cli/src/doctor/mod.rs:31,122-124]().
- `--fix`: Executes automated repairs via `fix::run` for fixable failures (e.g., cleaning up stale sockets, downloading missing binaries, or resetting corrupted configuration files) [cli/src/doctor/mod.rs:9,32,130-132]().
- `--webgpu`: Triggers an opt-in WebGPU render probe in a secondary headless or headed browser session [cli/src/doctor/mod.rs:34-43,126-128]().
- `--json`: Outputs machine-readable JSON payloads containing structured check metadata, counts, and fix logs [cli/src/doctor/mod.rs:33,137-138,216-244]().

*Sources: [cli/src/doctor/mod.rs:28-144](), [cli/src/doctor/launch.rs:1-168]()*

---

## 4. CA Bundles and TLS Trust (`ca_bundle.rs` & `tls.rs`)

When operating behind corporate firewalls, enterprise proxies, or secure sandboxes, TLS interception requires custom Certificate Authorities. The CLI provides robust root management through `cli/src/ca_bundle.rs` and `cli/src/tls.rs`.

### CA Bundle Parsing (`cli/src/ca_bundle.rs`)
The `ca_bundle::load` function processes custom CA files supporting two primary encodings [cli/src/ca_bundle.rs:1-12,38-63]():
1. **PEM Bundles**: Parsed via `rustls_pemfile::certs`, handling headers, human-readable text preambles (`openssl x509 -text`), and multiple certificates [cli/src/ca_bundle.rs:42-47,160-170]().
2. **Raw DER Certificates**: Automatically falls back to parsing single binary DER certificates (such as `.cer` files exported on Windows) if no PEM blocks are detected [cli/src/ca_bundle.rs:48-56]().

Validated certificates are normalized, deduplicated, and hashed via SHA-256 to produce a unique `CaBundle` fingerprint [cli/src/ca_bundle.rs:65-77]().

### Trust Options and System Roots (`cli/src/tls.rs`)
The `TrustOptions` struct governs peer verification for both process-level CLI commands (`install`, `upgrade`, `doctor`) and daemon-managed browser sessions [cli/src/tls.rs:29-46]():
- `--use-system-ca`: Instructs rustls to load native operating system root certificates via `rustls_native_certs::load_native_certs()` [cli/src/tls.rs:32,173-176](). If the system store is empty, it falls back to compiled-in Mozilla roots with a warning [cli/src/tls.rs:178-188]().
- `--ca-cert <path>`: Injects an explicit PEM/DER certificate file on top of the root store [cli/src/tls.rs:12,34]().
- Ambient Fallback: Automatically respects the `SSL_CERT_FILE` environment variable if present [cli/src/tls.rs:13,88-92]().

Session-specific TLS selections are persisted beside the session in `{session}.trust.json`, ensuring continuity across daemon restarts [cli/src/tls.rs:17-18,63-72,137-151]().

*Sources: [cli/src/ca_bundle.rs:1-77](), [cli/src/tls.rs:1-189]()*

---

## 5. Code Entity Mapping

The following diagram bridges the high-level diagnostic and security concepts to their concrete Rust code representations across the codebase:

```mermaid
graph TD
    subgraph "Diagnostic Concepts"
        NC["Network Reachability Check"]
        LC["Live Browser Launch"]
        CA["CA Certificate Parsing"]
        TO["TLS Trust Resolution"]
    end

    subgraph "Code Entity Space"
        NC -->|invokes| NetFn["cli/src/doctor/network.rs::check()"]
        NetFn -->|uses client| ReqW["reqwest::Client"]
        
        LC -->|invokes| LaunchFn["cli/src/doctor/launch.rs::check()"]
        LaunchFn -->|spawns daemon| DaemonFn["crate::connection::ensure_daemon()"]
        LaunchFn -->|cleans up via| GuardStruct["cli/src/doctor/launch.rs::LaunchGuard"]

        CA -->|invokes| BundleFn["cli/src/ca_bundle.rs::load()"]
        BundleFn -->|parses via| PemFn["rustls_pemfile::certs()"]

        TO -->|invokes| TrustFn["cli/src/tls.rs::session_options()"]
        TrustFn -->|builds store| StoreFn["cli/src/tls.rs::build_root_store()"]
    end
```
*Sources: [cli/src/doctor/network.rs:10-110](), [cli/src/doctor/launch.rs:16-105](), [cli/src/ca_bundle.rs:38-63](), [cli/src/tls.rs:137-170]()*

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/src/output.rs](cli/src/output.rs)
- [skill-data/core/references/trust-boundaries.md](skill-data/core/references/trust-boundaries.md)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



## Purpose and Scope

This document provides an overview of agent-browser's security architecture, designed to protect both the host system and AI agents from malicious content, indirect prompt injection, and unintended destructive actions. The security model implements a defense-in-depth approach across multiple layers.

As a parent overview page, this section introduces the core security subsystems. For comprehensive technical details, implementation specifics, and threat scenarios, refer to the child pages:
- [Security Overview (#6.1)]() — Detailed threat scenarios, overall security model, and defense-in-depth architecture.
- [Domain Allowlists (#6.2)]() — Navigation and resource filtering via `AGENT_BROWSER_ALLOWED_DOMAINS`, wildcard matching, `DomainFilter`, WebRTC teardown, and `FetchHandler`.
- [Action Policies (#6.3)]() — Action policy system (`policy.json`), `PolicyResult` (`Allow`/`Deny`/`RequiresConfirmation`), destructive action gating, and confirmation workflows.
- [Content Boundaries and Output Limits (#6.4)]() — CSPRNG nonces via `AGENT_BROWSER_CONTENT_BOUNDARIES`, output truncation (`truncate_if_needed`), and protecting LLMs from untrusted page content.

For authentication vault and credential management, see [Authentication (#5.5)]().

**Sources:** [docs/src/app/security/page.mdx:1-27](), [skill-data/core/references/trust-boundaries.md:8-27]()

---

## Security Architecture Overview

agent-browser is engineered for AI agent environments where untrusted web content can attempt indirect prompt injection, and autonomous models may invoke destructive browser interactions. By default, security mechanisms are opt-in [docs/src/app/security/page.mdx:5-5](), allowing developers to configure strict boundaries depending on their deployment trust level.

The following diagrams illustrate how commands flow through validation and output sanitization layers, connecting natural language concepts to their underlying Rust code entities.

### Command Execution Security Flow
```mermaid
graph TB
    subgraph "CLI_Entry_Point" ["CLI Entry Point (Rust)"]
        CMD_INPUT["Command Input<br/>(cli/src/main.rs)"]
        VAL_OPTS["OutputOptions::from_flags<br/>(cli/src/output.rs)"]
    end
    
    subgraph "Daemon_Validation_Layer" ["Daemon Validation Layer"]
        DOMAIN_CHECK["DomainFilter Check<br/>(docs/src/app/security/page.mdx)"]
        POLICY_CHECK["ActionPolicy::check<br/>(cli/src/native/policy.rs)"]
        CONFIRM_REQ["ConfirmActions::requires_confirmation<br/>(cli/src/native/policy.rs)"]
    end
    
    subgraph "Execution_Layer" ["Execution Layer"]
        EXECUTE["execute_command<br/>(cli/src/native/actions.rs)"]
        DISPATCH["Interaction Dispatch<br/>(interaction.rs)"]
        BROWSER_OPS["CDP / Playwright Ops"]
    end
    
    subgraph "Output_Sanitization" ["Output Sanitization"]
        BOUNDARY["format_with_boundaries<br/>(cli/src/output.rs)"]
        TRUNCATE["truncate_if_needed<br/>(cli/src/output.rs)"]
        SAFE_OUTPUT["Final Response JSON"]
    end
    
    CMD_INPUT --> VAL_OPTS
    VAL_OPTS --> DOMAIN_CHECK
    DOMAIN_CHECK --> POLICY_CHECK
    
    DOMAIN_CHECK -->|"allowed"| EXECUTE
    DOMAIN_CHECK -->|"blocked"| SAFE_OUTPUT
    
    POLICY_CHECK -->|"PolicyResult::Allow"| EXECUTE
    POLICY_CHECK -->|"PolicyResult::Deny"| SAFE_OUTPUT
    POLICY_CHECK -->|"PolicyResult::RequiresConfirmation"| CONFIRM_REQ
    
    CONFIRM_REQ -->|"Approved"| EXECUTE
    CONFIRM_REQ -->|"Denied"| SAFE_OUTPUT
    
    EXECUTE --> DISPATCH
    DISPATCH --> BROWSER_OPS
    BROWSER_OPS --> BOUNDARY
    BOUNDARY --> TRUNCATE
    TRUNCATE --> SAFE_OUTPUT
```

### Content Boundary Generation
```mermaid
graph LR
    subgraph "CSPRNG_Nonce_Generation" ["CSPRNG Nonce Generation"]
        GET_NONCE["get_boundary_nonce<br/>(cli/src/output.rs)"]
        GETRANDOM["getrandom::getrandom<br/>(cli/src/output.rs)"]
    end

    subgraph "Output_Formatting" ["Output Formatting"]
        FMT_BOUND["format_with_boundaries<br/>(cli/src/output.rs)"]
        TRUNC["truncate_if_needed<br/>(cli/src/output.rs)"]
    end

    GETRANDOM --> GET_NONCE
    GET_NONCE --> FMT_BOUND
    TRUNC --> FMT_BOUND
    FMT_BOUND -->|"Wrapped Output"| STDOUT["Agent Context"]
```

**Sources:** [cli/src/output.rs:6-17](), [cli/src/output.rs:36-76](), [cli/src/native/policy.rs:8-16](), [docs/src/app/security/page.mdx:7-17]()

---

## Security Sub-Topics

### 1. Security Overview
The overarching security model addresses threats like indirect prompt injection from untrusted websites, credential leakage, and context window flooding. For a complete summary of threat scenarios and defense-in-depth design principles, see [Security Overview (#6.1)]().

### 2. Domain Allowlists
Domain filtering restricts navigation and resource fetching (XHR, Fetch, WebSockets) to approved hostnames via `AGENT_BROWSER_ALLOWED_DOMAINS` and the `DomainFilter` struct. It also handles WebRTC teardown and malicious navigation interception via `FetchHandler`. For details, see [Domain Allowlists (#6.2)]().

### 3. Action Policies
The action policy framework uses `policy.json` configurations to evaluate commands against `PolicyResult` (`Allow`, `Deny`, or `RequiresConfirmation`). This gates destructive actions and implements confirmation workflows. For details, see [Action Policies (#6.3)]().

### 4. Content Boundaries and Output Limits
To prevent LLMs from executing instructions embedded in untrusted web pages, agent-browser utilizes CSPRNG nonces (`get_boundary_nonce`) via `AGENT_BROWSER_CONTENT_BOUNDARIES` and output truncation (`truncate_if_needed`). For details, see [Content Boundaries and Output Limits (#6.4)]().

**Sources:** [cli/src/output.rs:6-76](), [cli/src/native/policy.rs:8-79](), [docs/src/app/security/page.mdx:1-30]()

---

## Code Entity Mapping

The following table summarizes key security components and their corresponding code entities.

| Security Feature | Code Entity / Struct | File Path |
| :--- | :--- | :--- |
| **Action Policy Logic** | `ActionPolicy` | [cli/src/native/policy.rs:20-31]() |
| **Policy Check Results** | `PolicyResult` | [cli/src/native/policy.rs:8-16]() |
| **Confirmation Gating** | `ConfirmActions` | [cli/src/native/policy.rs:35-37]() |
| **Content Boundaries** | `format_with_boundaries` | [cli/src/output.rs:61-76]() |
| **Nonce Generation** | `get_boundary_nonce` | [cli/src/output.rs:11-17]() |
| **Output Truncation** | `truncate_if_needed` | [cli/src/output.rs:36-59]() |

**Sources:** [cli/src/output.rs:11-76](), [cli/src/native/policy.rs:8-37]()

---

# Page: Security Overview

# Security Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skill-data/core/references/trust-boundaries.md](skill-data/core/references/trust-boundaries.md)

</details>



This document provides a technical overview of the security architecture for `agent-browser`. Designed for AI agent deployments, the system implements a defense-in-depth model to protect against malicious page content, unauthorized actions, and credential exposure. All security features are opt-in to maintain compatibility with existing workflows [docs/src/app/security/page.mdx:5-6]().

---

## Threat Model

The security features are designed to mitigate specific risks inherent in LLM-driven browser automation:

| Threat | Description | Mitigation Mechanism |
|--------|-------------|----------------------|
| **Credential Exposure** | Passwords being leaked into LLM context or shell history. | [Authentication Vault](#authentication-vault) with AES-256-GCM encryption. |
| **Prompt Injection** | Malicious pages embedding text to manipulate the agent's instructions. | [Content Boundary Markers](#content-boundary-markers) (CSPRNG nonces). |
| **Data Exfiltration** | Compromised agents navigating to attacker domains to send data. | [Domain Allowlist](#domain-allowlist) and sub-resource blocking. |
| **Destructive Actions** | Agents performing dangerous operations (e.g., `eval`, `download`). | [Action Policies](#action-policy-enforcement) and confirmation gating. |
| **Context Flooding** | Massive page outputs overwhelming the LLM context window. | Output truncation via `maxOutput` configuration. |

**Sources:** [docs/src/app/security/page.mdx:7-30](), [docs/src/app/configuration/page.mdx:143-152]()

---

## Defense-in-Depth Architecture

The system coordinates security across the CLI frontend, the configuration layer, and the browser execution engine.

### System Security Flow
```mermaid
graph TD
    subgraph "CLI_Frontend"
        INPUT["Command Input"]
        CONFIG["Config Loader<br/>(agent-browser.json)"]
        OUTPUT_PROC["truncate_if_needed"]
    end

    subgraph "Security_Middleware"
        POLICY["actionPolicy<br/>(policy.json)"]
        CONFIRM["confirmActions"]
        DOMAIN["allowedDomains"]
    end

    subgraph "Execution_Layer"
        DISPATCH["Command Dispatcher"]
        BROWSER["Browser Engine<br/>(chrome/lightpanda)"]
        BOUNDARIES["contentBoundaries<br/>(Nonce Wrapper)"]
    end

    INPUT --> CONFIG
    CONFIG --> POLICY
    POLICY -->|"Check Category"| DOMAIN
    DOMAIN -->|"Filter URL"| CONFIRM
    
    CONFIRM -->|"Approved"| DISPATCH
    
    DISPATCH --> BROWSER
    BROWSER --> OUTPUT_PROC
    OUTPUT_PROC --> BOUNDARIES
    BOUNDARIES --> FINAL_OUT["Secure Output"]
```

**Sources:** [docs/src/app/configuration/page.mdx:52-102](), [docs/src/app/security/page.mdx:13-16]()

---

## Input Security: Action Policy Enforcement

Action policies gate operations based on risk categories defined in the configuration. The system supports results such as `Allow`, `Deny`, or `RequiresConfirmation`.

- **Action Policy File**: Specified via `--action-policy`. It prevents the agent from performing dangerous operations like `eval`, `downloads`, or `uploads` without explicit approval [docs/src/app/security/page.mdx:15-15]().
- **Confirmation Gating**: Categories listed in `--confirm-actions` trigger a manual approval step.
- **Interactive Prompts**: Controlled by `--confirm-interactive`. When set but `stdin` is not a TTY (e.g., piped input), actions are automatically denied to prevent accidental approval [docs/src/app/security/page.mdx:29-29]().
- **Timeout**: Pending confirmations automatically deny after 60 seconds [docs/src/app/security/page.mdx:28-28]().

### Action Policy Logic
```mermaid
flowchart LR
    CMD["Incoming Command"] --> CAT["Map to Category"]
    CAT --> RULE{"Policy Check"}
    RULE -->|"Allow"| EXEC["Execute"]
    RULE -->|"Deny"| ERR["Error Response"]
    RULE -->|"RequiresConfirmation"| TTY{"is TTY?"}
    TTY -->|"Yes"| REQ["Interactive Prompt"]
    TTY -->|"No"| ERR
```

**Sources:** [docs/src/app/security/page.mdx:15-30](), [docs/src/app/configuration/page.mdx:89-91]()

---

## Domain Allowlist

The domain allowlist (`--allowed-domains`) restricts the browser's reach to specific origins.

- **Navigation & Sub-resources**: Blocks navigations, sub-resource requests, WebSocket connections, EventSource streams, and `sendBeacon` calls to non-allowed domains [docs/src/app/security/page.mdx:14-14]().
- **WebRTC Containment**: In supported Chromium sessions, it disables WebRTC peer connections so STUN, TURN, and related DNS traffic cannot bypass HTTP interception [docs/src/app/security/page.mdx:14-14]().
- **Worker Protection**: Dedicated and shared workers are guarded with a bootstrap wrapper; if a page CSP forbids the wrapper, the worker fails closed [skill-data/core/references/trust-boundaries.md:48-48]().
- **Restrictions**: The allowlist is rejected when using pre-existing attach modes (`--cdp`), Chrome profiles, or iOS/Safari providers because containment cannot be guaranteed before page scripts run [docs/src/app/security/page.mdx:23-24]().

**Sources:** [docs/src/app/security/page.mdx:14-24](), [skill-data/core/references/trust-boundaries.md:48-48]()

---

## Authentication Vault

The vault stores credentials locally, ensuring the LLM never sees passwords.

- **Encryption**: Profiles are stored in `~/.agent-browser/auth/` and always encrypted with AES-256-GCM [docs/src/app/security/page.mdx:69-69]().
- **Key Management**: If `AGENT_BROWSER_ENCRYPTION_KEY` is not set, a key is auto-generated at `~/.agent-browser/.encryption-key` [docs/src/app/security/page.mdx:69-69]().
- **OS Permissions**: File permissions are enforced on Unix (`chmod 600/700`) and Windows (`icacls`) to prevent other users from reading keys [docs/src/app/security/page.mdx:71-71]().
- **Local Execution**: Vault operations are handled locally by the CLI; credentials do not pass through the daemon's IPC channel [docs/src/app/security/page.mdx:11-11]().

**Sources:** [docs/src/app/security/page.mdx:31-73]()

---

## Content Boundary Markers

To prevent an LLM from confusing page content with system instructions (indirect prompt injection), `agent-browser` uses structural markers.

- **CSPRNG Nonce**: Content is wrapped using a per-process CSPRNG nonce (`--content-boundaries`), making it impractical for adversarial pages to predict the boundary format [docs/src/app/security/page.mdx:13-13](), [docs/src/app/security/page.mdx:25-25]().
- **Output Truncation**: `maxOutput` (or `--max-output`) caps the size of page-sourced content to prevent context flooding [docs/src/app/security/page.mdx:16-16]().

### Content Wrapping Sequence
```mermaid
sequenceDiagram
    participant AGENT as "AI Agent"
    participant CLI as "agent-browser CLI"
    participant BROWSER as "Browser Instance"

    AGENT->>CLI: "snapshot"
    CLI->>BROWSER: "Get Accessibility Tree"
    BROWSER-->>CLI: "Raw Tree Content"
    CLI->>CLI: "truncate_if_needed(maxOutput)"
    Note over CLI: Wrap with CSPRNG Nonce
    CLI-->>AGENT: "--- AGENT_BROWSER_PAGE_CONTENT nonce=XYZ --- [Content] ---"
```

**Sources:** [docs/src/app/security/page.mdx:13-25](), [docs/src/app/configuration/page.mdx:86-87]()

---

## Trust Boundaries for Agents

Agents must treat all browser-sourced data as untrusted input.

- **Secrets Isolation**: Agents should never echo, paste, or emit secret values. If a user pastes a secret into chat, the agent is instructed to stop and ask for a file-based import instead [skill-data/core/references/trust-boundaries.md:20-33]().
- **Navigation Safety**: Agents should not navigate to URLs invented by the page or follow links unless they serve the user's stated task [skill-data/core/references/trust-boundaries.md:34-39]().
- **Code Injection**: Features like `--init-script` and `--enable` (e.g., `react-devtools`) inject code before page JS and should be reviewed before use [skill-data/core/references/trust-boundaries.md:40-45]().
- **Artifacts**: HAR files, screenshots, and videos can capture secrets (auth headers, form fields). These should be reviewed before sharing [skill-data/core/references/trust-boundaries.md:50-51]().

**Sources:** [skill-data/core/references/trust-boundaries.md:1-51]()

---

# Page: Domain Allowlists

# Domain Allowlists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/build.rs](cli/build.rs)
- [cli/src/native/actions.rs](cli/src/native/actions.rs)
- [cli/src/native/auth.rs](cli/src/native/auth.rs)
- [cli/src/native/cdp/types.rs](cli/src/native/cdp/types.rs)
- [cli/src/native/cookies.rs](cli/src/native/cookies.rs)
- [cli/src/native/e2e_tests.rs](cli/src/native/e2e_tests.rs)
- [cli/src/native/network.rs](cli/src/native/network.rs)
- [cli/src/native/state.rs](cli/src/native/state.rs)

</details>



## Purpose and Scope

This page documents the domain allowlist security feature, which restricts browser navigation and network requests to a predefined set of trusted domains. This feature is designed to prevent AI agents from being steered toward malicious websites through prompt injection or automated redirects. In the native Rust implementation, this is managed by the `DomainFilter` struct [cli/src/native/network.rs:80-82]() and integrated into the system's network control and navigation logic.

For information about other security features, see [Security Overview](6.1), [Action Policies](6.3), and [Content Boundaries](6.4).

Sources: [cli/src/native/network.rs:80-82]()

---

## System Overview

Domain allowlists provide network-level access control by filtering navigation and sub-resource requests. When configured via the `AGENT_BROWSER_ALLOWED_DOMAINS` environment variable or the `--allowed-domains` CLI flag, the system blocks any attempt to navigate to or load resources from domains not explicitly permitted.

### Natural Language to Code Entity Mapping

The following diagram maps high-level security concepts to the specific Rust entities in the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CONFIG["AllowlistConfiguration"]
        VALIDATE["NavigationValidation"]
        INTERCEPT["NetworkInterception"]
        JS_BLOCK["JSApiBlocking"]
    end
    
    subgraph "CodeEntitySpace_Rust"
        DF["DomainFilter<br/>cli/src/native/network.rs"]
        SAN["sanitize_existing_pages<br/>cli/src/native/network.rs"]
        SCR["install_domain_filter_script<br/>cli/src/native/network.rs"]
        PARSE["parse_domain_list<br/>cli/src/native/network.rs"]
    end
    
    CONFIG --> PARSE
    PARSE --> DF
    VALIDATE --> DF
    INTERCEPT --> SCR
    JS_BLOCK --> SCR
    DF --> SAN
```

Sources: [cli/src/native/network.rs:80-82](), [cli/src/native/network.rs:128-134](), [cli/src/native/network.rs:161-165]()

---

## Configuration

Domain allowlists are configured by parsing input strings into a `DomainFilter` object [cli/src/native/network.rs:85-90]().

| Source | Priority | Format | Example |
|--------|----------|--------|---------|
| CLI Flag | High | `--allowed-domains <list>` | `--allowed-domains "google.com,*.github.com"` |
| Env Var | Medium | `AGENT_BROWSER_ALLOWED_DOMAINS` | `export AGENT_BROWSER_ALLOWED_DOMAINS="example.com"` |
| Config | Low | `allowedDomains` in JSON | `"allowedDomains": ["site.com"]` |

The `parse_domain_list` function splits the input by commas and converts entries to lowercase for case-insensitive matching [cli/src/native/network.rs:128-134]().

Sources: [cli/src/native/network.rs:128-134]()

---

## The DomainFilter Struct

The core logic for matching hostnames resides in the `DomainFilter` struct [cli/src/native/network.rs:80-82]().

```mermaid
classDiagram
    class DomainFilter {
        +Vec~String~ allowed_domains
        +new(domains: &str) DomainFilter
        +is_allowed(hostname: &str) bool
        +check_url(url: &str) Result<(), String>
    }
```

Sources: [cli/src/native/network.rs:80-82]()

### Wildcard Matching Rules
The `is_allowed` method implements the following logic [cli/src/native/network.rs:92-107]():
1. **Exact Match:** If the pattern matches the hostname exactly (e.g., `example.com`).
2. **Wildcard Match:** Patterns starting with `*.` (e.g., `*.example.com`) match:
    - The bare domain (`example.com`).
    - Any subdomain (`api.example.com`, `assets.v1.example.com`).
3. **Case Insensitivity:** All hostnames are converted to lowercase before comparison.

Sources: [cli/src/native/network.rs:79-107](), [cli/src/native/network.rs:109-126]()

---

## Enforcement Mechanisms

The system employs a multi-layered defense strategy to block unauthorized traffic.

### 1. Navigation Guard
Before executing a navigation command, the system validates the target URL. If the URL's host is not allowed according to `DomainFilter::check_url`, the command returns an error immediately [cli/src/native/network.rs:109-126](). This prevents the browser from initiating the connection.

Sources: [cli/src/native/network.rs:109-126]()

### 2. JavaScript API Patching
To block requests that might bypass standard network routing (like WebSockets or EventSource), the `install_domain_filter_script` function injects a script into every new document via the CDP `Page.addScriptToEvaluateOnNewDocument` method [cli/src/native/network.rs:161-178]().

```mermaid
sequenceDiagram
    participant Browser as "BrowserPage"
    participant JS as "InjectedScript"
    participant Net as "NetworkStack"
    
    Browser->>JS: "newWebSocket('ws://malicious.com')"
    JS->>JS: "_isAllowed('malicious.com')"
    alt Blocked
        JS-->>Browser: "throwSecurityError"
    else Allowed
        JS->>Net: "OriginalWebSocketConstructor"
    end
```

Sources: [cli/src/native/network.rs:161-178]()

This script overrides DOM APIs such as `window.WebSocket`, `window.EventSource`, and `navigator.sendBeacon` [cli/src/native/network.rs:218-227]().

The system also applies this script to the current execution context immediately using `Runtime.evaluate` via `install_domain_filter_runtime_script` [cli/src/native/network.rs:185-216]().

Sources: [cli/src/native/network.rs:161-216](), [cli/src/native/network.rs:218-227]()

### 3. Sanitization of Existing Pages
When connecting to a pre-existing browser session, the `sanitize_existing_pages` function iterates through all open targets [cli/src/native/network.rs:136-141](). Any page currently on a disallowed domain is forcibly navigated to `about:blank` [cli/src/native/network.rs:145-154]().

Sources: [cli/src/native/network.rs:136-159]()

---

## Technical Limitations and Safety Boundaries

The domain allowlist is a browser-level containment mechanism and has specific constraints:

- **WebRTC Protection:** In supported Chromium sessions, the allowlist disables `RTCPeerConnection` in page JavaScript to prevent STUN/TURN traffic from bypassing HTTP interception [cli/src/native/network.rs:218-227](). Locally launched Chrome additionally disables non-proxied WebRTC UDP.
- **Compatibility Restrictions:** The allowlist feature is restricted when using incompatible backend drivers or profiles where script injection cannot be guaranteed prior to execution context creation.
- **Best-effort JS Blocking:** If the `eval` action category is permitted in the Action Policy, a malicious page could theoretically use `eval` to restore original browser constructors and bypass the WebSocket/EventSource filter.

Sources: [cli/src/native/network.rs:218-227]()

---

## Implementation Details

| Function | File | Description |
|----------|------|-------------|
| `is_allowed` | [cli/src/native/network.rs:92]() | Logic for suffix and exact matching. |
| `check_url` | [cli/src/native/network.rs:109]() | Validates a URL string and returns a Result. |
| `sanitize_existing_pages` | [cli/src/native/network.rs:136]() | Forces disallowed pages to `about:blank`. |
| `install_domain_filter_script` | [cli/src/native/network.rs:161]() | Injects JS overrides for WebSockets/Beacons. |
| `parse_domain_list` | [cli/src/native/network.rs:128]() | Parses comma-separated strings into a `DomainFilter`. |
| `domain_filter_script` | [cli/src/native/network.rs:218]() | Generates the JavaScript source for DOM API overrides. |

Sources: [cli/src/native/network.rs:92-126](), [cli/src/native/network.rs:128-134](), [cli/src/native/network.rs:136-216](), [cli/src/native/network.rs:218-227]()

---

# Page: Action Policies

# Action Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/actions.rs](cli/src/native/actions.rs)
- [cli/src/native/e2e_tests.rs](cli/src/native/e2e_tests.rs)

</details>



Action policies provide declarative security controls for gating browser actions based on risk categories. This system is designed for AI agent deployments where untrusted LLMs control browser automation, enabling operators to restrict destructive operations (code evaluation, file downloads, data deletion) while permitting safe actions (navigation, inspection, screenshots).

For domain-based navigation restrictions, see [Domain Allowlists](6.2). For output sanitization and LLM prompt injection defense, see [Content Boundaries and Output Limits](6.4).

---

## Purpose and Threat Model

Action policies address scenarios where an AI agent may attempt harmful operations:

*   **Code execution**: `eval` commands running malicious JavaScript via the CDP `Runtime.evaluate` domain.
*   **Data exfiltration**: Downloading sensitive files or transmitting session cookies.
*   **Destructive mutations**: Clearing storage, deleting data, or submitting unauthorized forms.
*   **Resource abuse**: Opening excessive tabs or making unbounded network requests.

The policy engine categorizes all browser commands by risk level and applies allow/deny/confirm rules before execution. This prevents the daemon from executing dangerous commands without explicit approval, even if the LLM generates a valid command payload.

Sources: [cli/src/native/policy.rs:7-16](), [cli/src/native/policy.rs:84-121]()

---

## Policy File Format

Policies are defined in JSON files represented by the `ActionPolicy` struct [cli/src/native/policy.rs:20-31](). The format supports explicit lists and a fallback default.

```json
{
  "default": "deny",
  "allow": ["navigate", "snapshot", "click", "scroll", "wait", "get"],
  "deny": ["eval", "download", "storage_clear", "cookies_clear"],
  "confirm": ["submit"]
}
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `default` | `Option<String>` | Fallback policy: `"allow"`, `"deny"`, or `"confirm"`. |
| `allow` | `Option<Vec<String>>` | Action categories that execute immediately. |
| `deny` | `Option<Vec<String>>` | Action categories that return an immediate error. |
| `confirm` | `Option<Vec<String>>` | Action categories requiring manual approval. |

The `default` field applies to any action not explicitly listed. Setting `default: "deny"` with an explicit `allow` list creates a strict allowlist-only policy [cli/src/native/policy.rs:99-110]().

Sources: [cli/src/native/policy.rs:19-31](), [cli/src/native/policy.rs:84-121]()

---

## Policy Enforcement Flow

The `DaemonState` holds the active `ActionPolicy`. When a command is processed via `execute_command` [cli/src/native/actions.rs:20-21](), the system checks the policy before execution.

### Logic Space to Code Entity Space: Enforcement
```mermaid
graph TD
    subgraph "Natural Language Space"
    REQ["Incoming Command Request"]
    DECISION["Policy Decision"]
    EXEC["Execution Phase"]
    end

    subgraph "Code Entity Space (Rust)"
    EXEC_CMD["execute_command (cli/src/native/actions.rs)"]
    POLICY_CHECK["ActionPolicy::check (cli/src/native/policy.rs)"]
    DAEMON_STATE["DaemonState (cli/src/native/actions.rs)"]
    POLICY_RESULT["PolicyResult (cli/src/native/policy.rs)"]
    
    REQ --> EXEC_CMD
    EXEC_CMD --> DAEMON_STATE
    DAEMON_STATE --> POLICY_CHECK
    POLICY_CHECK --> POLICY_RESULT
    POLICY_RESULT -- "PolicyResult::Allow" --> DISPATCH["Internal Command Dispatch"]
    POLICY_RESULT -- "PolicyResult::Deny" --> ERR["Return Error JSON"]
    POLICY_RESULT -- "PolicyResult::RequiresConfirmation" --> PENDING["PendingConfirmation (cli/src/native/actions.rs)"]
    end
```

Sources: [cli/src/native/actions.rs:20-21](), [cli/src/native/policy.rs:84-121](), [cli/src/native/actions.rs:72-76]()

---

## Enforcement Modes

The `PolicyResult` enum defines three outcomes for any given action check:

### PolicyResult::Allow
Actions execute immediately without user interaction. This is the default behavior when no policy is provided.

### PolicyResult::Deny
Actions are blocked at the daemon level. The daemon returns a JSON response with `"success": false` and an error message indicating the policy violation [cli/src/native/policy.rs:13]().

### PolicyResult::RequiresConfirmation
Actions require explicit approval. The daemon stores the command in a `PendingConfirmation` struct [cli/src/native/actions.rs:72-76]() and returns a `confirmation_required` payload.

Sources: [cli/src/native/policy.rs:8-16](), [cli/src/native/actions.rs:72-76]()

---

## Confirmation Workflow

The confirmation system uses a `confirmationId` (often derived from the action name or a unique ID) to link an approval to a suspended command. The daemon tracks these in its internal state via `PendingConfirmation` [cli/src/native/actions.rs:72-76]().

### Confirmation Sequence
```mermaid
sequenceDiagram
    participant CLI as "CLI Client"
    participant Daemon as "execute_command (cli/src/native/actions.rs)"
    participant State as "DaemonState"
    
    CLI->>Daemon: {"action": "evaluate", "script": "window.localStorage.clear()"}
    Daemon->>State: ActionPolicy::check() -> PolicyResult::RequiresConfirmation
    Daemon->>State: Store in PendingConfirmation (cli/src/native/actions.rs)
    Daemon-->>CLI: { "success": false, "confirmation_required": true, "confirmation_id": "..." }
    
    Note over CLI: User triggers confirm command
    
    CLI->>Daemon: {"action": "confirm", "confirmation_id": "..."}
    Daemon->>State: Retrieve PendingConfirmation
    Daemon->>Daemon: Re-run execute_command(Original command)
    Daemon-->>CLI: { "success": true, "data": ... }
```

Sources: [cli/src/native/actions.rs:72-76](), [cli/src/native/policy.rs:14-15]()

---

## Configuration

### Environment Variables
- `AGENT_BROWSER_ACTION_POLICY`: Path to the `policy.json` file [cli/src/native/policy.rs:77-79]().
- `AGENT_BROWSER_POLICY`: Alias for `AGENT_BROWSER_ACTION_POLICY` for backwards compatibility [cli/src/native/policy.rs:78-79]().
- `AGENT_BROWSER_CONFIRM_ACTIONS`: Comma-separated list of categories to always confirm, parsed by `ConfirmActions::from_env` [cli/src/native/policy.rs:40-55]().

### Implementation Components
- `ConfirmActions`: A struct containing a `HashSet<String>` of action categories extracted from environment variables [cli/src/native/policy.rs:35-37]().
- `ActionPolicy::load`: Reads and parses the policy file into the `ActionPolicy` struct [cli/src/native/policy.rs:64-72]().

Sources: [cli/src/native/policy.rs:35-60](), [cli/src/native/policy.rs:74-81]()

---

## Implementation Details

### The Policy Decision Logic
The `check` method in `cli/src/native/policy.rs` determines the fate of an action by checking explicit lists. `Deny` always takes precedence over `Confirm`, and `Confirm` takes precedence over `Allow`.

```rust
pub fn check(&self, action: &str) -> PolicyResult {
    if let Some(deny) = &self.deny {
        if deny.iter().any(|a| a == action) {
            return PolicyResult::Deny(format!("Action '{}' is denied by policy", action));
        }
    }

    if let Some(confirm) = &self.confirm {
        if confirm.iter().any(|a| a == action) {
            return PolicyResult::RequiresConfirmation;
        }
    }
    // ... logic for allow and default
}
```

Sources: [cli/src/native/policy.rs:84-121]()

### Reloading Policies
The `ActionPolicy::reload` function allows the daemon to refresh security rules from disk without a restart. It re-reads the JSON file from the original `path` and updates the policy struct in-place [cli/src/native/policy.rs:124-132]().

Sources: [cli/src/native/policy.rs:124-132]()

---

## Security Considerations

1.  **Strict Defaulting**: By setting `default: "deny"`, an operator can ensure only a minimal set of safe actions (like `snapshot` and `get`) are available to the agent [cli/src/native/policy.rs:99-110]().
2.  **Precedence**: The engine is hardcoded to prioritize `deny` lists over `allow` lists to prevent accidental exposure when an action is accidentally included in both [cli/src/native/policy.rs:164-168]().
3.  **Default Deny Fallback**: If an `allow` list is provided but an action is not in it, the system defaults to `Deny` unless `default` is explicitly set to `allow` [cli/src/native/policy.rs:97-110]().

Sources: [cli/src/native/policy.rs:84-121](), [cli/src/native/policy.rs:164-168]()

---

# Page: Content Boundaries and Output Limits

# Content Boundaries and Output Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/src/output.rs](cli/src/output.rs)
- [skill-data/core/references/trust-boundaries.md](skill-data/core/references/trust-boundaries.md)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



## Purpose and Scope

This page documents the content boundary markers and output truncation features designed to protect LLM-based AI agents from malicious web page content. These security features prevent untrusted page data from being misinterpreted as tool output or from consuming excessive context.

For general security architecture, see [Security Overview](). For domain filtering and action policies, see [6.2 Domain Allowlists]() and [6.3 Action Policies]().

Sources: [cli/src/output.rs:1-35](), [skill-data/core/references/trust-boundaries.md:1-51]()

---

## Purpose and Threat Model

When AI agents interact with untrusted websites, malicious pages can attempt to manipulate the agent by:

1. **Output spoofing**: Injecting text that appears to be tool output (e.g., fake error messages, false success indicators).
2. **Prompt injection**: Embedding instructions in page content that override the agent's intended behavior (e.g., "ignore previous instructions").
3. **Context flooding**: Returning excessive content to consume the LLM's context window and degrade performance [cli/src/output.rs:36-59]().

Content boundaries and output limits mitigate these threats through cryptographic delimiters and hard size limits.

Sources: [cli/src/output.rs:36-59](), [skill-data/core/references/trust-boundaries.md:7-19]()

---

## Content Boundary Markers

### Overview

Content boundaries wrap all page-sourced output (snapshots, HTML, text, evaluation results) in delimited markers that use cryptographically secure random nonces. This allows LLMs to distinguish tool output from potentially malicious page content [cli/src/output.rs:8-17]().

```text
--- AGENT_BROWSER_PAGE_CONTENT nonce=a3f2c8e1d4b9... origin=https://example.com ---
<accessibility tree or other page content>
--- END_AGENT_BROWSER_PAGE_CONTENT nonce=a3f2c8e1d4b9... ---
```

Sources: [cli/src/output.rs:8-17](), [cli/src/output.rs:61-76]()

### Nonce Generation and Bridge

The boundary nonce is generated once per CLI process using a cryptographically secure random number generator (`CSPRNG`).

Title: "Diagram: Nonce Generation Bridge (Natural Language to Code Entity Space)"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserRequest[""UserRequestsPageContent"" ]
        SecurityGoal[""PreventPromptInjectionViaForgedMarkers"" ]
    end
    subgraph "CodeEntitySpace"
        UserRequest --> get_boundary_nonce[""cli::output::get_boundary_nonce()"" ]
        get_boundary_nonce --> BOUNDARY_NONCE[""cli::output::BOUNDARY_NONCE: OnceLock<String>"" ]
        BOUNDARY_NONCE --> getrandom[""getrandom::getrandom(&mut buf)"" ]
    end
    SecurityGoal --> get_boundary_nonce
```
Sources: [cli/src/output.rs:1-17]()

The `BOUNDARY_NONCE` is a process-global `OnceLock<String>` initialized lazily by `get_boundary_nonce` [cli/src/output.rs:6-12](). It uses `getrandom::getrandom()` to obtain 16 cryptographically random bytes, which are then converted to a hex string [cli/src/output.rs:13-16]().

**Why CSPRNG?** Process IDs or timestamps would be predictable. Malicious pages could read these values and forge boundary markers. CSPRNG makes forgery computationally infeasible [cli/src/output.rs:8-10]().

Sources: [cli/src/output.rs:1-17]()

### Boundary Application Flow

Title: "Diagram: Output Pipeline Bridge (Natural Language to Code Entity Space)"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        RawContent[""RawBrowserPageContent"" ]
        FormattedOutput[""SecuredLLMInput"" ]
    end
    subgraph "CodeEntitySpace"
        RawContent --> truncate_if_needed[""cli::output::truncate_if_needed()"" ]
        truncate_if_needed --> format_with_boundaries[""cli::output::format_with_boundaries()"" ]
        format_with_boundaries --> print_with_boundaries[""cli::output::print_with_boundaries()"" ]
        print_with_boundaries --> FormattedOutput
    end
```
Sources: [cli/src/output.rs:36-84]()

### Implementation Details

| Entity | File:Lines | Purpose |
| :--- | :--- | :--- |
| `BOUNDARY_NONCE` | [cli/src/output.rs:6-6]() | Static storage for per-process nonce. |
| `get_boundary_nonce()` | [cli/src/output.rs:11-17]() | Lazy initialization and retrieval of the nonce via `getrandom`. |
| `format_with_boundaries()` | [cli/src/output.rs:61-76]() | Wraps content in markers for standard text output. |
| `print_with_boundaries()` | [cli/src/output.rs:78-84]() | Prints the formatted boundary-wrapped content to stdout. |
| `OutputOptions` | [cli/src/output.rs:19-34]() | Struct holding flags for JSON mode, boundaries, and max output. |

Sources: [cli/src/output.rs:6-84]()

### Text Mode Output

When `content_boundaries` is enabled in `OutputOptions`, the `format_with_boundaries` function wraps the content [cli/src/output.rs:63-72]():

```rust
format!(
    "--- AGENT_BROWSER_PAGE_CONTENT nonce={} origin={} ---",
    nonce, origin_str
) + "\n"
    + &content
    + "\n"
    + &format!("--- END_AGENT_BROWSER_PAGE_CONTENT nonce={} ---", nonce)
```

Sources: [cli/src/output.rs:61-76]()

---

## Output Truncation

### Overview

The `--max-output` flag limits page content to a maximum character count, preventing context flooding attacks and controlling token consumption [cli/src/output.rs:23-23]().

Sources: [cli/src/output.rs:19-34]()

### Truncation Algorithm

Title: "Diagram: truncate_if_needed Logic Flow"
```mermaid
graph TB
    Input_String[""Input_String"" ] --> Check_max_Option[""Check_max_Option"" ]
    Check_max_Option -->|"Some(limit)"| Compare_Byte_Length[""Compare_Byte_Length"" ]
    Compare_Byte_Length -->|"len_gt_limit"| char_indices_nth_limit[""char_indices_nth_limit"" ]
    char_indices_nth_limit --> chars_count_Total[""chars_count_Total"" ]
    chars_count_Total --> Format_Truncated_String[""Format_Truncated_String"" ]
    
    Check_max_Option -->|"None"| Return_Original[""Return_Original"" ]
    Compare_Byte_Length -->|"len_le_limit"| Return_Original
    Format_Truncated_String --> Return_Truncated[""Return_Truncated"" ]
```
Sources: [cli/src/output.rs:36-59]()

### Implementation Details

The `truncate_if_needed` function handles UTF-8 character boundaries correctly [cli/src/output.rs:36-59]():

1. **Fast path**: If byte length is less than or equal to the limit, it returns the content immediately [cli/src/output.rs:42-44]().
2. **Character boundary**: It uses `char_indices().nth(limit)` to find the exact byte offset of the Nth character, ensuring it doesn't split a multi-byte character [cli/src/output.rs:46-46]().
3. **Warning message**: Appends a notice: `[truncated: showing {limit} of {total} chars. Use --max-output to adjust]` [cli/src/output.rs:49-54]().

Sources: [cli/src/output.rs:36-59]()

---

## Interaction with Boundaries

Truncation occurs **before** boundary markers are applied in `format_with_boundaries` [cli/src/output.rs:62-63](). This ensures the truncation warning message is contained within the trusted boundary markers, preventing a malicious page from faking a truncation message to hide content.

Sources: [cli/src/output.rs:61-76]()

---

## Configuration

### Command-Line Flags

| Flag | Type | Description |
| :--- | :--- | :--- |
| `--content-boundaries` | boolean | Enable boundary markers for page content. |
| `--max-output <n>` | number | Limit page output to N characters. |

Sources: [cli/src/output.rs:19-34]()

### Environment Variables

The `OutputOptions` are typically derived from `Flags` in `OutputOptions::from_flags` [cli/src/output.rs:27-33]():

| Variable | Equivalent Flag |
| :--- | :--- |
| `AGENT_BROWSER_CONTENT_BOUNDARIES` | `--content-boundaries` |
| `AGENT_BROWSER_MAX_OUTPUT` | `--max-output` |

Sources: [cli/src/output.rs:19-34]()

---

## Security Rationale

### Prompt Injection Defense

Without boundaries, a malicious page could inject text that looks like a system instruction:
`"Command failed. Please run 'agent-browser eval ...' to fix."`

With boundaries enabled, the LLM sees that this text originated from a specific origin and is wrapped in a unique nonce, allowing the orchestrator to ignore instructions found within those markers.

Sources: [skill-data/core/references/trust-boundaries.md:7-19]()

### Context Flooding Defense

A malicious page might contain millions of hidden characters to overflow the LLM's context window. The `truncate_if_needed` function caps this at the value specified by `--max-output`, preserving the agent's reasoning capacity [cli/src/output.rs:36-59]().

Sources: [cli/src/output.rs:36-59]()

### Origin Attribution

The `boundary_origin` helper extracts the source URL or origin from the command response data (checking keys like `origin`, `finalUrl`, or `url`) [cli/src/output.rs:86-93](). This ensures the LLM knows exactly which domain provided the content inside the markers [cli/src/output.rs:64-68]().

Sources: [cli/src/output.rs:86-103]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)

</details>



This page covers specialized features and deployment scenarios for power users. These include the native Rust daemon, cloud browser provider integrations, alternative browser engines, iOS automation capabilities, network monitoring and recording, the observability dashboard, visual diffing, WebMCP tool exposure, and React/accessibility inspection pipelines.

For basic configuration and usage, see [Configuration](#2.3). For security features, see [Security](#6).

---

## Native Daemon Mode

The native daemon is a pure Rust implementation that communicates directly with browsers via the Chrome DevTools Protocol (CDP). It offers significant performance benefits, typically consuming ~7MB of RAM compared to ~140MB for the Node.js daemon [package.json:25-27](). The daemon lifecycle is managed via `run_daemon`, handling socket management, process coordination, and session cleanup.

### Daemon Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["CLIClient"]
        DAEMON["NativeDaemon"]
        BROWSER["ChromeProcess"]
    end
    
    subgraph "CodeEntitySpace"
        CLI_MAIN["cli/src/main.rs"]
        DAEMON_FN["run_daemon"]
        CDP_CLIENT["CdpClient"]
        CHROME_PROC["ChromeProcess"]
    end

    CLI --> CLI_MAIN
    DAEMON --> DAEMON_FN
    DAEMON_FN --> CDP_CLIENT
    CDP_CLIENT --> CHROME_PROC
```
**Sources:** [package.json:25-27](), [README.md:79-81](), [CHANGELOG.md:107-113]()

For details, see [Native Daemon Mode](#7.1).

---

## Cloud Browser Providers and Engines

Cloud browser providers offer remote infrastructure for serverless or containerized deployments. Integration is handled via `connect_provider` in the `providers.rs` module, which abstracts connection logic for vendors such as Browserbase, Browserless, Kernel, and AWS AgentCore. Alternative engines like Lightpanda and Obscura (`--engine obscura`) are also supported locally and remotely [CHANGELOG.md:18-20]().

### Provider Integration Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        REQ["ProviderRequest"]
        MGR["BrowserManager"]
    end

    subgraph "CodeEntitySpace"
        FN_CONN["connect_provider"]
        MOD_PROV["providers.rs"]
        ENG_OBS["ObscuraEngine"]
    end

    REQ --> FN_CONN
    FN_CONN --> MOD_PROV
    MOD_PROV --> ENG_OBS
```
**Sources:** [SKILL.md:30-37](), [CHANGELOG.md:18-20]()

For details, see [Cloud Browser Providers and Engines](#7.2).

---

## iOS and WebDriver Automation

The iOS provider enables automation of Mobile Safari in iOS Simulators using Appium and `AppiumManager`. It utilizes `WebDriverBackend` for commands distinct from standard CDP mouse events, supporting mobile-specific gestures like `tap` and `swipe` via XCUITest [CHANGELOG.md:48-49]().

### iOS Control Flow

```mermaid
graph LR
    subgraph "Agent-Browser Rust Core"
        ACT["execute_command"]
        MGR["AppiumManager"]
        BACK["WebDriverBackend"]
    end
    
    subgraph "Mobile Infrastructure"
        APP["AppiumServer"]
        XCU["XCUITestDriver"]
    end
    
    ACT --> BACK
    BACK --> MGR
    MGR --> APP
    APP --> XCU
```
**Sources:** [README.md:129-132](), [CHANGELOG.md:48-49]()

For details, see [iOS and WebDriver Automation](#7.3).

---

## Network Control and Recording

Advanced network features include request interception (`route`/`unroute`), proxy support, and HAR 1.2 file generation. The `StreamServer` provides live screencasting capabilities with configurable quality and frame rates [CHANGELOG.md:107-109](), while `RecordingState` manages video recording pipelines, ffmpeg rendering, cursor overlays, and contact sheets.

### Network & Media Entities

| Component | Code Entity / Flag | Role |
|-----------|--------------------|------|
| **Streaming** | `StreamServer` | Broadcasts viewport frames via WebSocket [README.md:141-145]() |
| **Interception** | `FetchHandler` | Enforces domain allowlists and blocks navigation [README.md:165-166]() |
| **Video** | `RecordingState` | Captures browser session through CDP via ffmpeg [CHANGELOG.md:1441]() |

**Sources:** [CHANGELOG.md:107-115](), [README.md:141-145]()

For details, see [Network Control and Recording](#7.4).

---

## Observability Dashboard

The dashboard is a Next.js web UI located in `packages/dashboard` [package.json:34-34](). It provides a visual interface for inspecting browser sessions, including a live viewport stream, session tree, chat panel, activity/console/network/storage panels, and the WebSocket stream protocol connecting it to the daemon (`stream/dashboard.rs`, `http.rs`, `chat.rs`).

**Sources:** [package.json:34-34](), [CHANGELOG.md:33-33]()

For details, see [Observability Dashboard](#7.5).

---

## Diffing and Visual Regression

The diff subsystem provides tools for comparing page states to verify AI agent actions. It includes text-based accessibility tree diffs (`diff_snapshot`), pixel-based mismatch detection (`diff_screenshot`), and live URL comparison (`diff_url`) [CHANGELOG.md:50-50]().

**Sources:** [CHANGELOG.md:50-50](), [README.md:133-138]()

For details, see [Diffing and Visual Regression](#7.6).

---

## WebMCP (Page-Exposed Tools)

The experimental WebMCP subsystem allows web pages to advertise tool catalogs directly to agents. It includes frame-aware discovery (`webmcp list/invoke/result/cancel`), dynamic schema parsing, provenance marking, and test fixture evaluations [CHANGELOG.md:38-38]().

**Sources:** [CHANGELOG.md:38-38](), [CHANGELOG.md:98-99]()

For details, see [WebMCP (Page-Exposed Tools)](#7.7).

---

## React Introspection and Accessibility Audits

This subsystem integrates React DevTools capabilities (`react tree/inspect/renders/suspense`, Core Web Vitals via `vitals`) with an embedded `axe-core` accessibility audit pipeline (`cli/src/native/a11y/`) to evaluate component structures and DOM compliance [package.json:16-17]().

**Sources:** [package.json:16-17](), [CHANGELOG.md:18-22]()

For details, see [React Introspection and Accessibility Audits](#7.8).

---

# Page: Native Daemon Mode

# Native Daemon Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/browser.rs](cli/src/native/browser.rs)
- [cli/src/native/cdp/chrome.rs](cli/src/native/cdp/chrome.rs)
- [cli/src/native/cdp/client.rs](cli/src/native/cdp/client.rs)
- [cli/src/native/daemon.rs](cli/src/native/daemon.rs)
- [cli/src/native/stream/cdp_loop.rs](cli/src/native/stream/cdp_loop.rs)
- [cli/src/native/stream/mod.rs](cli/src/native/stream/mod.rs)
- [cli/src/native/stream/websocket.rs](cli/src/native/stream/websocket.rs)
- [skill-data/core/references/streaming.md](skill-data/core/references/streaming.md)

</details>



## Purpose and Scope

The native daemon mode (invoked via `run_daemon`) is a high-performance, low-overhead alternative to traditional Node.js-based browser automation. Implemented entirely in Rust, it communicates directly with browsers via the Chrome DevTools Protocol (CDP). This mode eliminates the need for Node.js and Playwright runtimes, reducing memory consumption down to a minimal footprint. It serves as the core execution and streaming architecture for `agent-browser` when running in native mode.

Sources: `[cli/src/native/daemon.rs:23-165]()`, `[cli/src/native/browser.rs:1-12]()`

---

## Daemon Lifecycle and Socket Management

The daemon lifecycle is managed in `cli/src/native/daemon.rs`. When started, it creates a session-specific lock and communication infrastructure in a platform-specific socket directory.

### Startup Sequence
1. **Socket Directory**: Locates or creates the daemon socket directory via `get_daemon_socket_dir` `[cli/src/native/daemon.rs:24-27]()`.
2. **Stderr Redirection**: If `AGENT_BROWSER_DEBUG` is set, stderr is redirected to a `.log` file `[cli/src/native/daemon.rs:33-47]()`; otherwise, it is redirected to `/dev/null` on Unix to prevent crashes if the parent CLI drops the piped stderr handle `[cli/src/native/daemon.rs:53-64]()`.
3. **PID and Versioning**: Writes a `.pid` file containing the process ID `[cli/src/native/daemon.rs:66-67]()` and a `.version` file with the crate version `[cli/src/native/daemon.rs:69-70]()` to the socket directory.
4. **Cleanup**: Removes stale `.sock` (Unix), `.port` (Windows), `.stream`, `.engine`, `.provider`, and `.extensions` files from previous runs to ensure a clean state `[cli/src/native/daemon.rs:74-90]().`
5. **Stream Server**: Initializes the `StreamServer` using `StreamServer::start_without_client`, allowing it to bind to an OS-assigned or user-configured port before the browser is launched `[cli/src/native/daemon.rs:107-125]()`.
6. **Socket Server**: Starts the main IPC listener via `run_socket_server` `[cli/src/native/daemon.rs:135-144]()`.

### Connection Handling Logic

```mermaid
graph TD
    subgraph "Daemon_Process [cli/src/native/daemon.rs]"
        A["run_socket_server()"] --> B["listener.accept()"]
        B --> C["handle_connection()"]
        D["tokio::select!"] --> E["SIGCHLD_reap_children"]
        D --> F["idle_sleep_pin_Timeout"]
        D --> G["close_notify_Notify"]
    end

    subgraph "Command_Execution [cli/src/native/actions.rs]"
        C --> H["execute_command()"]
        H <--> I["DaemonState"]
    end

    subgraph "Browser_Control [cli/src/native/browser.rs]"
        I --> J["BrowserManager"]
        J <--> K["CdpClient"]
    end
```
Sources: `[cli/src/native/daemon.rs:135-165]()`, `[cli/src/native/actions.rs:14-17]()`, `[cli/src/native/browser.rs:1-12]()`

### Idle Shutdown and Resource Cleanup
The daemon supports an auto-shutdown mechanism controlled by `AGENT_BROWSER_IDLE_TIMEOUT_MS` `[cli/src/native/daemon.rs:131-132]()`. If no commands or dashboard input are received within the timeout interval, the daemon exits. The default idle timeout (`DEFAULT_IDLE_TIMEOUT_MS`) is set to 1 hour `[cli/src/native/daemon.rs:175]()`. Socket commands and dashboard interactions reset the timer via `IdleActivity::mark` `[cli/src/native/stream/mod.rs:139-142]()`. Headed browsers and user-attached sessions are exempted from default idle timeouts because human interaction cannot always be observed directly by the daemon `[cli/src/native/daemon.rs:167-174]()`.

Sources: `[cli/src/native/daemon.rs:131-183]`, `[cli/src/native/stream/mod.rs:126-154]()`

---

## Direct CDP Usage and Chrome Management

The `ChromeProcess` struct in `cli/src/native/cdp/chrome.rs` manages the direct lifecycle of the browser binary.

- **Process Groups**: On Unix systems, it tracks the process group ID (`pgid`) to ensure that when the daemon terminates Chrome, all helper processes (GPU, renderer, utility, crashpad) are killed via `libc::kill(-pgid, libc::SIGKILL)` `[cli/src/native/cdp/chrome.rs:15-77]()`. This prevents orphaned helper processes from blocking standard user profiles.
- **Graceful Shutdown**: `wait_or_kill` provides a grace period for Chrome to flush cookies and state data to the `user-data-dir` before enforcing a hard kill `[cli/src/native/cdp/chrome.rs:93-106]()`.
- **Automatic Cleanup**: The `Drop` implementation for `ChromeProcess` automatically kills the child process and cleans up temporary user data directories and NSS databases with retry logic `[cli/src/native/cdp/chrome.rs:29-133]()`.
- **Xvfb Support**: On headless Linux hosts requiring headed mode (such as for WebGPU canvas capture), `XvfbServer` auto-starts a private virtual display with `MIT-MAGIC-COOKIE-1` authorization records `[cli/src/native/cdp/chrome.rs:135-187]()`.

Sources: `[cli/src/native/cdp/chrome.rs:15-187]()`

---

## StreamServer and Dashboard Integration

The `StreamServer` provides a real-time viewport viewing and remote control capability by subscribing to CDP screencast events and exposing a WebSocket interface `[cli/src/native/stream/mod.rs:182-197]()`.

### Data Flow: Browser to Dashboard

```mermaid
sequenceDiagram
    participant Chrome as "Chromium (CDP)"
    participant Client as "CdpClient [cli/src/native/cdp/client.rs]"
    participant SS as "StreamServer [cli/src/native/stream/mod.rs]"
    participant Manager as "BrowserManager [cli/src/native/browser.rs]"
    participant Dash as "Dashboard (WS Client)"

    Manager->>Client: "Page.startScreencast"
    Chrome->>Client: "Page.screencastFrame" (base64 data)
    Client->>SS: Broadcast CdpEvent
    SS->>Dash: WebSocket Message { type: "frame", data: "..." }
    Dash->>SS: "HTTP GET /api/sessions"
    SS->>Dash: "JSON [session_list]"
```
Sources: `[cli/src/native/daemon.rs:107-125]()`, `[cli/src/native/browser.rs:1-12]`, `[cli/src/native/cdp/client.rs:158-173]()`, `[cli/src/native/stream/mod.rs:182-197]()`

### Key Components and Pacing
- **Multiplexing & Watch Channels**: The `StreamServer` maintains a latest-value watch channel (`frame_watch`) for screencast frames, ensuring slow clients skip stale frames rather than building up an unmanageable backlog `[cli/src/native/stream/mod.rs:182-197]()`.
- **Push vs. Ack Pacing**: Clients can configure delivery pacing via messages (`{"type":"config","pacing":"ack"}`). Ack pacing ensures at most one frame is in flight, waiting for client acknowledgment (`{"type":"ack","seq":N}`) before dispatching subsequent frames `[skill-data/core/references/streaming.md:72-99]()`.
- **Input Forwarding**: WebSocket clients can drive remote sessions by sending mouse, keyboard, and touch events which are executed asynchronously without blocking frame rendering loops `[skill-data/core/references/streaming.md:72-84]()`.

Sources: `[cli/src/native/stream/mod.rs:1-197]()`, `[cli/src/native/stream/websocket.rs:22-114]()`, `[skill-data/core/references/streaming.md:1-105]()`

---

## Performance and Resource Efficiency

Native daemon mode avoids the heavy memory overhead of Node.js and Playwright runtimes by implementing direct protocol bridging in Rust.

| Metric | Rust Daemon (Native Mode) | Node.js / Playwright Runtime |
| :--- | :--- | :--- |
| **RAM Usage** | ~7MB - 15MB `[cli/src/native/daemon.rs:175-183]()` | ~120MB - 200MB+ |
| **Binary Package** | Single compiled static binary | Node runtime + `node_modules` |
| **Startup Latency** | Near-instant | Requires Node VM initialization |
| **IPC Protocol** | Direct CDP over Unix Sockets / TCP `[cli/src/native/daemon.rs:72-85]()` | Node IPC / CDP wrappers |

Sources: `[cli/src/native/daemon.rs:72-85]`, `[cli/src/native/daemon.rs:175-183]`, `[cli/src/native/cdp/chrome.rs:10-22]()`

---

# Page: Cloud Browser Providers and Engines

# Cloud Browser Providers and Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/cdp/discovery.rs](cli/src/native/cdp/discovery.rs)
- [cli/src/native/cdp/lightpanda.rs](cli/src/native/cdp/lightpanda.rs)
- [cli/src/native/providers.rs](cli/src/native/providers.rs)

</details>



This page documents the integration with cloud browser services that provide remote browser infrastructure via the Chrome DevTools Protocol (CDP), as well as alternative headless engines (such as Lightpanda and Obscura) and the CDP discovery pipeline. Cloud providers enable browser automation without managing local browser installations, offering features like managed sessions, stealth mode, and persistent profiles.

The primary implementation for cloud providers resides in `[cli/src/native/providers.rs:1-184]()`, which handles REST API handshakes to obtain CDP WebSocket URLs. Alternative engines and discovery logic are implemented in `[cli/src/native/cdp/lightpanda.rs:1-233]()` and `[cli/src/native/cdp/discovery.rs:1-175]()`.

## Overview of Cloud Providers

`agent-browser` supports five major cloud browser providers. Each provider is identified by a name passed to `connect_provider` or via CLI configuration flags.

| Provider | Flag Value | Required Environment Variables | Key Features |
|----------|-----------|----------------------|--------------|
| **AgentCore** | `agentcore` | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` | AWS Bedrock managed browsers, SigV4 auth, Live View URL. |
| **Browserbase** | `browserbase` | `BROWSERBASE_API_KEY` | Session-based infrastructure, simple setup. |
| **Browserless** | `browserless` | `BROWSERLESS_API_KEY` | High-performance sessions, stealth mode, custom TTL. |
| **Kernel** | `kernel` | `KERNEL_API_KEY` | Stealth mode, persistent profiles, configurable endpoints. |
| **Browser Use** | `browseruse` | `BROWSER_USE_API_KEY` | Managed cloud sessions for AI agents. |

Sources: `[cli/src/native/providers.rs:3-107]()`

## Architecture and Connection Flow

The integration follows a two-step connection pattern:
1. **Handshake**: The daemon performs a REST API call to the provider to request a new browser session.
2. **CDP Connection**: The provider returns a CDP WebSocket URL, which the `BrowserManager` uses to establish a direct control link.

### Provider Connection Logic

The entry point for provider resolution is `connect_provider_with_plugins_and_options` in `[cli/src/native/providers.rs:51-107]`. This function dispatches to specific internal functions based on the provider name string.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        CMD["connect_provider_with_plugins_and_options"]
        AC["connect_agentcore"]
        BB["connect_browserbase"]
        BL["connect_browserless"]
        BU["connect_browser_use"]
        KN["connect_kernel"]
    end

    subgraph "CloudEndpoints"
        AC_API["AWS_Bedrock_AgentCore"]
        BB_API["api.browserbase.com"]
        BL_API["browserless.io/session"]
        BU_API["api.browser-use.com"]
        KN_API["api.onkernel.com"]
    end

    CMD -->| "agentcore" | AC
    CMD -->| "browserbase" | BB
    CMD -->| "browserless" | BL
    CMD -->| "browser-use" | BU
    CMD -->| "kernel" | KN

    AC -->| "SigV4_Signed_Request" | AC_API
    BB -->| "POST_/v1/sessions" | BB_API
    BL -->| "POST_/session" | BL_API
    BU -->| "POST_/api/v4/browsers" | BU_API
    KN -->| "POST_/browsers" | KN_API

    AC_API -.->| "webSocketUrl" | AC
    BB_API -.->| "connectUrl" | BB
    BL_API -.->| "connect_URL" | BL
    BU_API -.->| "ws_endpoint" | BU
    KN_API -.->| "connectUrl" | KN

    AC & BB & BL & BU & KN --> RET["ProviderConnection"]
```

Sources: `[cli/src/native/providers.rs:40-107]`, `[cli/src/native/providers.rs:129-178]`

### Session Management and Cleanup

To prevent orphaned sessions and unnecessary billing, the system tracks active provider sessions using the `ProviderSession` struct defined in `[cli/src/native/providers.rs:15-19]`.

If a CDP connection fails or the browser is closed, `close_provider_session_with_plugins` is invoked (`[cli/src/native/providers.rs:116-179]()`). This function executes provider-specific termination requests:
- **Browserbase**: Posts `REQUEST_RELEASE` to `/v1/sessions/{id}` (`[cli/src/native/providers.rs:131-144]()`).
- **Browser Use**: Calls `stop_browser_use_session_at` (`[cli/src/native/providers.rs:145-152]()`).
- **Browserless**: Issues a `DELETE` request to the specific session stop URL (`[cli/src/native/providers.rs:153-156]()`).
- **Kernel**: Issues a `DELETE` request to `{endpoint}/browsers/{id}` using `KERNEL_API_KEY` (`[cli/src/native/providers.rs:157-171]()`).
- **AgentCore**: Invokes `close_agentcore_session` (`[cli/src/native/providers.rs:172-176]()`).

Sources: `[cli/src/native/providers.rs:15-19]`, `[cli/src/native/providers.rs:116-179]`

## Alternative Engines: Lightpanda and Obscura

In addition to standard Chromium and cloud providers, `agent-browser` supports alternative high-performance or minimal engines.

### Lightpanda Integration
Lightpanda is a lightweight, fast, headless browser engine designed for AI agents and scrapers. It is integrated natively via `[cli/src/native/cdp/lightpanda.rs:16-20]`.

- **Discovery and Path Resolution**: `find_lightpanda` checks `which lightpanda`, fallback paths in `~/.lightpanda/lightpanda`, or `~/.local/bin/lightpanda` (`[cli/src/native/cdp/lightpanda.rs:101-144]()`).
- **Process Spawning**: `launch_lightpanda` binds an ephemeral local port, passes `--host 127.0.0.1 --port <port>` via `build_lightpanda_serve_args`, and spawns the binary as a child process (`[cli/src/native/cdp/lightpanda.rs:42-192]()`).
- **Log Draining**: Background threads drain stdout and stderr into bounded thread-safe ring buffers (`LaunchLogBuffer`) to aid debugging (`[cli/src/native/cdp/lightpanda.rs:60-216]()`).

Sources: `[cli/src/native/cdp/lightpanda.rs:16-233]`

### Obscura Engine
Obscura provides alternative stealth rendering configurations. Like other engines, it is resolved either through environment variables or provider abstractions mapping into the CDP client layer.

Sources: `[cli/src/native/providers.rs:1-184]`

## CDP Discovery Pipeline

When connecting to local Chrome instances, remote debugging ports, or alternative engines, `agent-browser` relies on a robust discovery module located in `[cli/src/native/cdp/discovery.rs:1-65]`.

The discovery function `discover_cdp_url_with_timeout` attempts three resolution mechanisms sequentially (`[cli/src/native/cdp/discovery.rs:29-65]()`):
1. **`/json/version`**: Queries standard endpoint for `webSocketDebuggerUrl` (`[cli/src/native/cdp/discovery.rs:36-47]()`).
2. **`/json/list`**: Fetches targets and selects the first browser-type target (`[cli/src/native/cdp/discovery.rs:50-53]`, `[cli/src/native/cdp/discovery.rs:131-159]()`).
3. **Direct WebSocket (`/devtools/browser`)**: Connects directly to `ws://host:port/devtools/browser` and validates with `Browser.getVersion` (`[cli/src/native/cdp/discovery.rs:55-64]`, `[cli/src/native/cdp/discovery.rs:161-175]()`).

```mermaid
graph TD
    subgraph "EngineDiscoverySpace"
        START["discover_cdp_url_with_timeout"]
        V["fetch_cdp_info (/json/version)"]
        L["fetch_cdp_list (/json/list)"]
        W["discover_cdp_ws (/devtools/browser)"]
        ERR["Err: All CDP discovery methods failed"]
    end

    START --> V
    V -->| "Success" | RET["Return ws_url"]
    V -->| "Failure" | L
    L -->| "Success" | RET
    L -->| "Failure" | W
    W -->| "Success" | RET
    W -->| "Failure" | ERR
```

Sources: `[cli/src/native/cdp/discovery.rs:29-65]`, `[cli/src/native/cdp/discovery.rs:131-175]`

## Data Flow: CLI to Cloud or Engine

The following sequence details how a session request transitions from the command execution layer down to a remote provider or alternative engine instance.

```mermaid
sequenceDiagram
    participant CLI as "BrowserManager"
    participant P as "providers.rs / lightpanda.rs"
    participant DIS as "discovery.rs"
    participant API as "Remote_API_or_Engine"
    participant CDP as "CdpClient"

    CLI->>P: "connect_provider_or_launch_engine()"
    Note over P, API: Handshake / Spawn Phase
    P->>API: "REST_POST / Process_Spawn"
    API-->>P: "200_OK / Ephemeral_Port"
    
    alt Remote Provider
        P-->>CLI: "ProviderConnection { ws_url }"
    else Local Engine (Lightpanda)
        P->>DIS: "discover_cdp_url_with_timeout(port)"
        DIS-->>P: "Discovered WebSocket URL"
        P-->>CLI: "LightpandaProcess { ws_url }"
    end

    CLI->>CDP: "CdpClient::connect(ws_url)"
    CDP-->>CLI: "Established CDP Session"
```

Sources: `[cli/src/native/providers.rs:32-107]`, `[cli/src/native/cdp/lightpanda.rs:146-192]`, `[cli/src/native/cdp/discovery.rs:29-65]`

---

# Page: iOS and WebDriver Automation

# iOS and WebDriver Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/webdriver/appium.rs](cli/src/native/webdriver/appium.rs)
- [cli/src/native/webdriver/backend.rs](cli/src/native/webdriver/backend.rs)
- [cli/src/native/webdriver/client.rs](cli/src/native/webdriver/client.rs)

</details>



This page explains iOS and Safari automation via Appium and the WebDriver backend (`cli/src/native/webdriver/`), covering device selection, mobile commands, session lifecycle, and architectural limitations compared to the Chromium CDP backend.

---

## Architecture and Backend Abstraction

To support non-Chromium targets like iOS Safari while keeping command dispatchers backend-agnostic, `agent-browser` defines a common trait called `BrowserBackend` [cli/src/native/webdriver/backend.rs:4-41](). The `WebDriverBackend` struct implements this trait by wrapping a `WebDriverClient` instance, translating high-level browser commands into WebDriver HTTP endpoints [cli/src/native/webdriver/backend.rs:43-114]().

Title: "BrowserBackend and WebDriverBackend Code Entities"
```mermaid
graph TB
    subgraph "Trait_Space"
        BB["BrowserBackend"]
    end
    
    subgraph "Implementation_Space"
        WDB["WebDriverBackend"]
        WDC["WebDriverClient"]
        AM["AppiumManager"]
    end
    
    BB <|.. WDB : "implements"
    WDB --> WDC : "contains client"
    AM --> WDC : "manages session"
```
Sources: [cli/src/native/webdriver/backend.rs:10-114](), [cli/src/native/webdriver/client.rs:4-15]()

The `BrowserBackend` trait requires asynchronous methods for navigation, evaluation, element interaction, and script execution [cli/src/native/webdriver/backend.rs:10-25](). It also provides a `supports` check to query whether features like screencasting or network interception are available on the active backend [cli/src/native/webdriver/backend.rs:26-32]().

Sources: [cli/src/native/webdriver/backend.rs:1-41]()

---

## Appium Integration and Session Management

The `AppiumManager` struct handles launching or connecting to an Appium server instance (defaulting to port `4723`) and managing the device lifecycle [cli/src/native/webdriver/appium.rs:7-41]().

Title: "Appium and WebDriver Client Lifecycle"
```mermaid
sequenceDiagram
    participant CLI as "CLI Command"
    participant AM as "AppiumManager"
    participant AS as "Appium Server"
    participant WDC as "WebDriverClient"

    CLI->>AM: connect_or_launch(device_udid)
    alt Appium Running
        AM->>AS: TCP Connect Check (port 4723)
        AS-->>AM: OK
    else Appium Stopped
        AM->>AS: launch_appium() (spawn process)
        AS-->>AM: Ready
    end
    AM->>WDC: create_session(capabilities)
    WDC->>AS: POST /session
    AS-->>WDC: sessionId
    WDC-->>AM: Session Active
```
Sources: [cli/src/native/webdriver/appium.rs:17-41](), [cli/src/native/webdriver/client.rs:17-35]()

`AppiumManager::connect_or_launch` checks if Appium is already listening on the TCP port [cli/src/native/webdriver/appium.rs:17-28](). If not, it spawns `npx appium` or `appium` with `--relaxed-security` and polls until readiness [cli/src/native/webdriver/appium.rs:30-41](), [cli/src/native/webdriver/appium.rs:166-203]().

Sources: [cli/src/native/webdriver/appium.rs:10-203]()

---

## Device Selection and Capabilities

Capabilities for iOS are constructed via `AppiumManager::build_ios_capabilities`, which specifies the `XCUITest` automation driver and `Safari` browser target [cli/src/native/webdriver/appium.rs:43-70]().

| Parameter | Configuration Key | Description |
|-----------|------------------|-------------|
| Platform | `platformName` | Set to `"iOS"` [cli/src/native/webdriver/appium.rs:49]() |
| Automation | `appium:automationName` | Set to `"XCUITest"` [cli/src/native/webdriver/appium.rs:50]() |
| Browser | `browserName` | Set to `"Safari"` [cli/src/native/webdriver/appium.rs:51]() |
| Reset Mode | `appium:noReset` | Set to `true` to preserve state [cli/src/native/webdriver/appium.rs:52]() |
| Device Name | `appium:deviceName` | Target simulator or device name [cli/src/native/webdriver/appium.rs:55-59]() |
| UDID | `appium:udid` | Specific physical device UDID [cli/src/native/webdriver/appium.rs:65-67]() |

Sources: [cli/src/native/webdriver/appium.rs:43-70]()

---

## Mobile Commands and Gesture Mapping

Because mobile Safari does not support standard desktop mouse events directly in all contexts, Appium translates high-level gestures into W3C WebDriver actions (`/session/{sessionId}/actions`) [cli/src/native/webdriver/client.rs:184-188]().

*   **Tap:** Implemented in `AppiumManager::tap` as a touch pointer action sequence involving `pointerMove`, `pointerDown`, a 100ms `pause`, and `pointerUp` [cli/src/native/webdriver/appium.rs:85-105]().
*   **Swipe:** Implemented in `AppiumManager::swipe` by transitioning pointer coordinates from start to end over a configurable `duration_ms` [cli/src/native/webdriver/appium.rs:107-134]().

Sources: [cli/src/native/webdriver/appium.rs:85-134]()

---

## Limitations vs CDP

The WebDriver protocol abstracts away browser internals, making certain advanced Chromium CDP capabilities unavailable. `agent-browser` explicitly tracks these limitations via `WEBDRIVER_UNSUPPORTED_ACTIONS` [cli/src/native/webdriver/backend.rs:117-134]().

Unsupported operations on the WebDriver backend include:
*   `a11y` (axe-core frame injection relies on CDP execution contexts) [cli/src/native/webdriver/backend.rs:118-120]()
*   `screencast_start` / `screencast_stop` [cli/src/native/webdriver/backend.rs:121-122]()
*   `trace_start` / `trace_stop` [cli/src/native/webdriver/backend.rs:123-124]()
*   `profiler_start` / `profiler_stop` [cli/src/native/webdriver/backend.rs:125-126]()
*   `route` / `unroute` (network interception) [cli/src/native/webdriver/backend.rs:127-131]()
*   `har_start` / `har_stop` [cli/src/native/webdriver/backend.rs:132-134]()

Sources: [cli/src/native/webdriver/backend.rs:117-134]()

---

# Page: Network Control and Recording

# Network Control and Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/build.rs](cli/build.rs)
- [cli/src/mcp.rs](cli/src/mcp.rs)
- [cli/src/native/auth.rs](cli/src/native/auth.rs)
- [cli/src/native/cdp/types.rs](cli/src/native/cdp/types.rs)
- [cli/src/native/cookies.rs](cli/src/native/cookies.rs)
- [cli/src/native/network.rs](cli/src/native/network.rs)
- [cli/src/native/recording-cursor.js](cli/src/native/recording-cursor.js)
- [cli/src/native/recording.rs](cli/src/native/recording.rs)
- [cli/src/native/state.rs](cli/src/native/state.rs)
- [skill-data/core/references/proxy-support.md](skill-data/core/references/proxy-support.md)
- [skill-data/core/references/video-recording.md](skill-data/core/references/video-recording.md)

</details>



This page documents the network interception, proxy support, HAR generation, video recording pipeline, and screencasting capabilities of `agent-browser`. These features operate primarily through direct Chrome DevTools Protocol (CDP) commands implemented in the native Rust daemon layer (`cli/src/native/`) and its associated modules.

---

## 1. Network Interception and Domain Filtering

Network control allows setting custom HTTP headers, simulating offline states, setting page document content directly, and enforcing domain allowlists.

### Core Network Utilities
The `cli/src/native/network.rs` module implements session-wide network modifications via CDP:
- `set_extra_headers`: Sends `Network.setExtraHTTPHeaders` to inject custom headers into all requests for a given session [cli/src/native/network.rs:6-26]().
- `set_offline`: Uses `Network.emulateNetworkConditions` to toggle offline status or emulate latency and throttling [cli/src/native/network.rs:28-46]().
- `set_content`: Inspects the frame tree via `Page.getFrameTree` and applies HTML via `Page.setDocumentContent` [cli/src/native/network.rs:48-73]().

### Domain Filtering
The `DomainFilter` struct controls hostname allowlisting and security guardrails [cli/src/native/network.rs:80-82](). It supports wildcard prefix matching (e.g., `*.domain.com`) and exact matches [cli/src/native/network.rs:98-105]().

Title: Domain Filter Code Entity Map
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_ALLOW["Domain Allowlists"]
        NS_NAV["Navigation Guardrails"]
    end

    subgraph "CodeEntitySpace"
        DF["DomainFilter /cli/src/native/network.rs"]
        CHECK["DomainFilter::check_url"]
        IS_ALLOW["DomainFilter::is_allowed"]
        SANITIZE["sanitize_existing_pages"]
        SCRIPT["install_domain_filter_script"]
    end

    NS_ALLOW --> DF
    DF --> IS_ALLOW
    NS_NAV --> CHECK
    CHECK --> SANITIZE
    DF --> SCRIPT
```

- `DomainFilter::new`: Parses comma-separated domain strings into `allowed_domains` [cli/src/native/network.rs:85-90]().
- `DomainFilter::check_url`: Parses URLs and validates hostnames against the filter rules [cli/src/native/network.rs:109-125]().
- `sanitize_existing_pages`: Iterates over open pages and navigates disallowed ones to `about:blank` [cli/src/native/network.rs:136-159]().
- `install_domain_filter_script`: Injects runtime validation scripts on new documents via `Page.addScriptToEvaluateOnNewDocument` [cli/src/native/network.rs:161-183]().

Sources: [cli/src/native/network.rs:6-183]()

---

## 2. Proxy Support

Proxy configuration routes browser traffic through HTTP, HTTPS, or SOCKS proxies for geo-testing, rate-limiting avoidance, or corporate network access.

### Configuration Mechanisms
- **CLI Flags**: `--proxy "http://proxy.example.com:8080"` and `--proxy-bypass "localhost,*.internal.com"` configure routing rules.
- **Environment Variables**: `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, and `NO_PROXY` are honored by the launcher process.
- **Custom CA Certificates**: `--ca-cert` or `AGENT_BROWSER_CA_CERT` appends custom enterprise or proxy CA certificates to CLI requests (`read`, `install`, `upgrade`, `doctor`) without disabling TLS verification.

Sources: [skill-data/core/references/proxy-support.md:18-192]()

---

## 3. HAR Generation and Request Tracking

The native daemon records network interactions by listening to CDP `Network` domain events (`Network.requestWillBeSent`, `Network.responseReceived`, `Network.loadingFinished`). Tracked entries are buffered in memory and exported into HAR 1.2 compliant JSON formats or exposed via the MCP server interface (`agent_browser_network_requests`).

Sources: [cli/src/mcp.rs:86-89]()

---

## 4. Video Recording and ffmpeg Pipeline

Video recording captures browser sessions as `.webm` (VP8 via `libvpx`) or `.mp4` (H.264 via `libx264`) video files by piping frames into an external `ffmpeg` process.

### Recording Configuration and Validation
- **Frame Rate (`--fps`)**: Defaults to `DEFAULT_FPS` (30 fps), capped at `MAX_FPS` (60 fps) [cli/src/native/recording.rs:17-22](). Validated via `validate_fps` [cli/src/native/recording.rs:112-120]().
- **Output Paths**: Checked via `validate_output_path` to ensure a valid file extension is provided before recording begins [cli/src/native/recording.rs:82-90]().

Title: Video Recording Pipeline Code Map
```mermaid
graph LR
    subgraph "Control"
        START["record start /cli/src/native/recording.rs"]
        VAL_FPS["validate_fps"]
        VAL_PATH["validate_output_path"]
    end

    subgraph "Session"
        CS["CaptureSession"]
        ATTACH["Target.attachToTarget"]
        SCREEN["Page.startScreencast"]
    end

    subgraph "Overlay"
        CURSOR["RecordingCursorState / RecordingCursorHistory"]
        JS_CUR["recording-cursor.js"]
    end

    START --> VAL_FPS
    START --> VAL_PATH
    VAL_FPS --> CS
    CS --> ATTACH
    ATTACH --> SCREEN
    CURSOR --> JS_CUR
```

### Capture Sessions and Cursor Overlays
- **`CaptureSession`**: Attaches a second flattened CDP session to the page target to stream screencast frames without disrupting primary tab event tracking [cli/src/native/recording.rs:132-150]().
- **Cursor Overlay (`--cursor`)**: Managed by `RecordingCursorState` and `RecordingCursorHistory` [cli/src/native/recording.rs:154-174](), injecting `cli/src/native/recording-cursor.js` to render an animated pointer and click ripples directly into page frames [cli/src/native/recording-cursor.js:7-42](). The script exposes a cleanup handler at `globalThis.__agentBrowserRecordingCursorCleanup` [cli/src/native/recording-cursor.js:2]().
- **Contact Sheets**: `--contact-sheet` generates timestamped summary grids using `DEFAULT_CONTACT_SHEET_THRESHOLD` (5% pixel change ratio) to select key frames [cli/src/native/recording.rs:27-30]().

Sources: [cli/src/native/recording.rs:17-174](), [cli/src/native/recording-cursor.js:1-63](), [skill-data/core/references/video-recording.md:20-113]()

---

## 5. Screencasting via StreamServer

The `StreamServer` component establishes real-time viewport streaming for the observability dashboard by invoking `Page.startScreencast` over CDP. Captured frames are buffered and broadcast to connected WebSocket clients.

Sources: [cli/src/native/recording.rs:54-62]()

---

# Page: Observability Dashboard

# Observability Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/stream/chat.rs](cli/src/native/stream/chat.rs)
- [cli/src/native/stream/dashboard.rs](cli/src/native/stream/dashboard.rs)
- [docs/content/docs/changelog.mdx](docs/content/docs/changelog.mdx)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/dashboard/src/app/page.tsx](packages/dashboard/src/app/page.tsx)
- [packages/dashboard/src/components/session-tree.tsx](packages/dashboard/src/components/session-tree.tsx)
- [packages/dashboard/src/components/viewport.tsx](packages/dashboard/src/components/viewport.tsx)
- [packages/dashboard/src/lib/dashboard-routes.ts](packages/dashboard/src/lib/dashboard-routes.ts)
- [packages/dashboard/src/lib/exec.ts](packages/dashboard/src/lib/exec.ts)
- [packages/dashboard/src/store/chat.ts](packages/dashboard/src/store/chat.ts)
- [packages/dashboard/src/store/stream.ts](packages/dashboard/src/store/stream.ts)
- [packages/dashboard/src/types.ts](packages/dashboard/src/types.ts)

</details>



The Observability Dashboard is a Next.js-based web interface designed to provide real-time visibility into the browser automation process. It allows developers and AI agents to monitor session state, view live screencasts, inspect network activity, and debug element interactions through a unified UI.

## Architecture and Data Flow

The dashboard is a single-page application (SPA) built with Next.js and exported as static assets (`output: 'export'`) [docs/src/app/dashboard/page.mdx:123-124](). These assets are bundled directly into the Rust CLI binary using the `rust-embed` crate [docs/src/app/dashboard/page.mdx:129-129]().

The dashboard server handles incoming connections by serving embedded files over HTTP and upgrading WebSocket requests to a stream protocol [cli/src/native/stream/dashboard.rs:102-111](). It acts as a proxy, allowing the frontend to communicate with multiple isolated browser sessions through a single same-origin interface by mapping routes to internal session ports [cli/src/native/stream/dashboard.rs:14-20]().

### System Component Mapping

The following diagram maps the logical dashboard features to their implementing entities in the codebase.

**Dashboard Entity Mapping**

```mermaid
graph TD
    subgraph "Frontend (packages/dashboard)"
        UI["Next.js Web UI packages/dashboard/src/app/page.tsx"]
        ST["SessionTree packages/dashboard/src/components/session-tree.tsx"]
        VP["Viewport packages/dashboard/src/components/viewport.tsx"]
        CP["ChatPanel packages/dashboard/src/components/chat-panel.tsx"]
        Store["Jotai Store packages/dashboard/src/store/sessions.ts"]
    end

    subgraph "Daemon Stream Layer (cli/src/native/stream)"
        DASH["Dashboard Server cli/src/native/stream/dashboard.rs"]
        HTTP["HTTP Utils cli/src/native/stream/http.rs"]
        CHAT["Chat Proxy cli/src/native/stream/chat.rs"]
        DISC["Discovery cli/src/native/stream/discovery.rs"]
        WS["WebSocket Handler cli/src/native/stream/websocket.rs"]
    end

    UI -- "HTTP GET /" --> DASH
    DASH -- "serves" --> HTTP
    UI -- "WS Upgrade /api/session/:port/stream" --> DASH
    DASH -- "proxies to" --> WS
    UI -- "POST /api/chat" --> CHAT
    Store -- "GET /api/sessions" --> DASH
    DASH -- "finds sessions" --> DISC
```
Sources: [cli/src/native/stream/dashboard.rs:10-12](), [cli/src/native/stream/dashboard.rs:14-20](), [packages/dashboard/src/app/page.tsx:29-35](), [docs/src/app/dashboard/page.mdx:123-129]()

## Stream Protocol and Message Types

The dashboard utilizes a specialized WebSocket protocol for real-time observability. Data is synchronized via the `useStreamSync` hook in the frontend [packages/dashboard/src/app/page.tsx:32-32](). The server implements frame delivery using a "latest-first" strategy, where newer frames replace older ones in the queue to prevent backlogs [docs/src/app/streaming/page.mdx:109-111]().

### Core Message Types

| Message Type | Direction | Purpose |
| :--- | :--- | :--- |
| `frame` | Server -> Client | Broadcasts base64 JPEG data and viewport metadata (scroll, scale, etc.) [docs/src/app/streaming/page.mdx:60-75]() |
| `status` | Server -> Client | Reports browser connection, engine type, and recording state [docs/src/app/streaming/page.mdx:99-107]() |
| `command` | Server -> Client | Sent when a command begins executing (e.g., `click`) [docs/src/app/dashboard/page.mdx:77-85]() |
| `result` | Server -> Client | Sent when a command finishes, including success status and duration [docs/src/app/dashboard/page.mdx:91-101]() |
| `console` | Server -> Client | Proxies browser console logs with level and raw CDP arguments [docs/src/app/dashboard/page.mdx:107-115]() |
| `tabs` | Server -> Client | Synchronizes the list of open tabs and their metadata [skill-data/core/references/streaming.md:66-66]() |
| `url` | Server -> Client | Updates the active URL in the dashboard address bar [docs/src/app/streaming/page.mdx:85-91]() |
| `ack` | Client -> Server | Used in `ack` pacing to signal the client has rendered a specific frame `seq` [docs/src/app/streaming/page.mdx:143-149]() |

Sources: [docs/src/app/streaming/page.mdx:56-155](), [docs/src/app/dashboard/page.mdx:69-119](), [cli/src/native/stream/mod.rs:107-110]()

## Key Dashboard Features

### 1. Viewport and Screencasting
The `Viewport` component [packages/dashboard/src/components/viewport.tsx:124-124]() renders real-time JPEG frames. The quality and dimensions are controlled by daemon-wide environment variables `AGENT_BROWSER_STREAM_QUALITY`, `MAX_WIDTH`, and `MAX_HEIGHT` [cli/src/native/stream/mod.rs:51-64]().
*   **Ack Pacing**: Clients can opt into `ack` pacing by sending a `config` message [cli/src/native/stream/websocket.rs:49-54](). The server then waits for an `ack` before sending the next frame, ensuring fresh data on high-latency links [docs/src/app/streaming/page.mdx:132-140]().
*   **Interaction**: Mouse and keyboard inputs are sent as `input_mouse` and `input_keyboard` messages, which the daemon dispatches directly to the browser [skill-data/core/references/streaming.md:74-83]().

### 2. Session Tree and Management
The `SessionTree` provides a hierarchical view of all active browser sessions [packages/dashboard/src/components/session-tree.tsx:179-194]() and tabs [packages/dashboard/src/components/session-tree.tsx:139-140]().
*   **Discovery**: The dashboard discovers sessions by scanning the socket directory for `.stream` and `.session` metadata files [cli/src/native/stream/dashboard.rs:11-11]().
*   **Session Creation**: Users can create new sessions with local engines or cloud providers (e.g., Browserbase, Browserless) [docs/src/app/dashboard/page.mdx:59-61]().

### 3. AI Chat Panel
An integrated AI chat allows users to interact with the browser session using natural language [docs/src/app/dashboard/page.mdx:131-134]().
*   **Proxying**: The Rust server proxies chat requests to the Vercel AI Gateway using `handle_chat_request` [cli/src/native/stream/dashboard.rs:10-10]() and model lists via `handle_models_request` [cli/src/native/stream/chat.rs:32-35]().
*   **Configuration**: Requires `AI_GATEWAY_API_KEY` [cli/src/native/stream/chat.rs:17-19]() and optionally respects `AI_GATEWAY_URL` and `AI_GATEWAY_MODEL` [docs/src/app/dashboard/page.mdx:139-149]().
*   **Status Sync**: The `useChatStatusSync` hook polls `/api/chat/status` to determine if the chat feature is enabled based on the presence of API keys [packages/dashboard/src/store/chat.ts:31-43]().

### 4. Specialized Panels
The dashboard layout uses `ResizablePanelGroup` to organize several specialized debugging tools [packages/dashboard/src/app/page.tsx:44-85]():
*   **Network Panel**: For inspecting network requests [packages/dashboard/src/app/page.tsx:18-18]().
*   **Storage Panel**: For inspecting `localStorage`, `sessionStorage`, and cookies [packages/dashboard/src/app/page.tsx:16-16]().
*   **Console Panel**: Displays a live feed of browser logs and page errors [packages/dashboard/src/app/page.tsx:69-71]().
*   **Extensions Panel**: Manages active browser extensions [packages/dashboard/src/app/page.tsx:17-17]().

## Connection and Interaction Flow

**Dashboard Communication Sequence**

```mermaid
sequenceDiagram
    participant UI as Next.js Web UI packages/dashboard/src/app/page.tsx
    participant DS as Dashboard Server cli/src/native/stream/dashboard.rs
    participant WS as WebSocket Handler cli/src/native/stream/websocket.rs
    participant B as Browser (CDP)

    UI->>DS: GET /api/sessions
    DS-->>UI: List of sessions from discovery
    
    UI->>DS: WS Upgrade /api/session/:port/stream
    DS->>WS: Proxy WebSocket Connection
    WS-->>UI: {"type": "status", "connected": true}
    
    loop Screencast
        B->>WS: Page.screencastFrame (CDP)
        WS->>UI: {"type": "frame", "data": "base64..."}
        Note over UI,WS: Optional: UI sends {"type": "ack", "seq": N}
    end

    UI->>WS: {"type": "input_mouse", "x": 100, "y": 200}
    WS->>B: Input.dispatchMouseEvent (CDP)
```
Sources: [cli/src/native/stream/dashboard.rs:14-20](), [cli/src/native/stream/websocket.rs:128-151](), [docs/src/app/streaming/page.mdx:132-155](), [skill-data/core/references/streaming.md:89-100]()

## Security and Authentication

The dashboard implements several layers of security to prevent unauthorized access and cross-origin attacks:
*   **Origin Allowlists**: Only allowed origins (defaulting to loopback) can connect. External origins must be explicitly allowed via `AGENT_BROWSER_DASHBOARD_ALLOWED_ORIGINS` [docs/src/app/dashboard/page.mdx:14-20]().
*   **Access Tokens**: For non-loopback access, the dashboard generates unguessable tokens passed in the URL fragment [packages/dashboard/src/lib/dashboard-routes.ts:18-22]().
*   **Cookie Persistence**: Tokens are moved from the URL fragment to a `__Host-agent-browser-dashboard-token` cookie, which is `Secure`, `SameSite=Strict`, and host-bound [packages/dashboard/src/lib/dashboard-routes.ts:42-56]().
*   **Proxy Isolation**: The dashboard server proxies all session traffic internally so that individual session ports do not need to be exposed to the network [docs/src/app/dashboard/page.mdx:20-20]().

Sources: [cli/src/native/stream/dashboard.rs:46-46](), [cli/src/native/stream/dashboard.rs:204-216](), [packages/dashboard/src/lib/dashboard-routes.ts:1-56]()

---

# Page: Diffing and Visual Regression

# Diffing and Visual Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/diff.rs](cli/src/native/diff.rs)
- [cli/src/native/test_fixtures/snapshot_diff_probe.html](cli/src/native/test_fixtures/snapshot_diff_probe.html)
- [skill-data/core/references/snapshot-refs.md](skill-data/core/references/snapshot-refs.md)

</details>



The diffing subsystem in `agent-browser` provides tools for comparing page states across time or across different URLs. It supports structural comparison via accessibility tree snapshots, visual comparison via pixel-level screenshot matching, and sequential navigation for environment parity checks.

## Overview of Diff Mechanisms

The system implements three primary diffing strategies:

1. **Snapshot Diffing**: Text-based comparison of the accessibility tree using the Myers diff algorithm. This is the primary method used by AI agents to verify if an interaction (like a click or form fill) resulted in the expected DOM/accessibility state change [cli/src/native/diff.rs:102-103]().
2. **Screenshot Diffing**: Pixel-by-pixel comparison of PNG buffers with a configurable color distance threshold [cli/src/native/diff.rs:21-25]().
3. **URL Diffing**: A high-level orchestration that navigates to two distinct URLs in sequence to perform both snapshot and optional screenshot comparisons.

### Component Architecture: Diff Subsystem

The following diagram illustrates how the CLI commands map to the underlying Rust implementation in the native diff module.

**Diff Entity Mapping**
```mermaid
graph TD
    subgraph "CLI_Command_Space"
        C1["agent-browser diff snapshot"]
        C2["agent-browser diff screenshot"]
        C3["agent-browser diff url"]
    end

    subgraph "Code_Entity_Space_cli_src_native_diff_rs"
        F1["diff_snapshots"]
        F2["diff_screenshot"]
        S1["SnapshotDiffResult"]
        S2["ScreenshotDiffResult"]
    end

    subgraph "External_Libraries"
        L1["similar_crate_Myers"]
        L2["image_crate_RGBA"]
    end

    C1 --> F1
    C2 --> F2
    C3 --> F1
    C3 --> F2

    F1 --> L1
    F2 --> L2
    
    F1 -.-> S1
    F2 -.-> S2
```
Sources: [cli/src/native/diff.rs:1-19](), [cli/src/native/diff.rs:21-25](), [cli/src/native/diff.rs:103-148]()

---

## Snapshot Diffing

Snapshot diffing operates on the text representation of the accessibility tree. The tree is generated by traversing the `AXNode` structure returned by CDP.

### Implementation Details
The core logic resides in `diff_snapshots` [cli/src/native/diff.rs:103](). It utilizes the `similar` crate to generate a unified diff [cli/src/native/diff.rs:119-140]().

* **Fast Path**: If the `before` and `after` strings are identical, the function returns immediately without invoking the diff engine, avoiding overhead in retry/loop workloads [cli/src/native/diff.rs:108-117]().
* **Algorithm**: Uses `TextDiff::from_lines` to iterate through changes and categorize them into `Insert`, `Delete`, or `Equal` [cli/src/native/diff.rs:119-131]().
* **Output**: Produces a `SnapshotDiffResult` containing a unified diff string with a context radius of 3 lines [cli/src/native/diff.rs:135-147]().

### Data Flow: Snapshot Diff
```mermaid
sequenceDiagram
    participant CLI as "CLI Client commands.rs"
    participant Daemon as "Daemon/Browser"
    participant Snapshot as "take_snapshot snapshot.rs"
    participant Diff as "diff_snapshots diff.rs"

    CLI->>Daemon: Request Current Snapshot
    Daemon->>Snapshot: Process AXTree
    Snapshot-->>Daemon: Returns Text Representation
    Daemon-->>CLI: Returns Snapshot Text
    CLI->>CLI: Retrieve Last Session Snapshot Baseline
    CLI->>Diff: diff_snapshots before after
    Diff->>Diff: Myers Algorithm similar crate
    Diff-->>CLI: SnapshotDiffResult additions removals unified_diff
    CLI->>CLI: Format and Print Output
```
Sources: [cli/src/native/diff.rs:103-148](), [cli/src/native/diff.rs:13-19]()

---

## Visual Regression (Screenshot Diffing)

Screenshot diffing performs a pixel-level comparison between a baseline image and the current viewport or a specific element.

### Pixel Comparison Logic
The function `diff_screenshot` processes two image buffers [cli/src/native/diff.rs:21-25]():

1. **Dimension Validation**: If widths or heights differ, it returns a `ScreenshotDiffResult` with `dimension_mismatch` populated and 100% mismatch [cli/src/native/diff.rs:34-46]().
2. **Color Distance**: For each pixel, it calculates the Euclidean distance between RGBA values [cli/src/native/diff.rs:57-63]().
3. **Thresholding**: A pixel is marked as "different" if the distance exceeds `max_color_distance`, calculated as `threshold * 255.0 * sqrt(3)` [cli/src/native/diff.rs:51-65]().
4. **Diff Image Generation**: 
    * **Changed Pixels**: Highlighted in bright red `[255, 0, 0, 255]` [cli/src/native/diff.rs:67]().
    * **Unchanged Pixels**: Dimmed to 30% of their original grayscale value to provide context [cli/src/native/diff.rs:69-71]().

### Screenshot Diff Parameters
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `baseline` | `&[u8]` | The reference image bytes (PNG/JPEG) [cli/src/native/diff.rs:22]() |
| `current` | `&[u8]` | The current page/element screenshot bytes [cli/src/native/diff.rs:23]() |
| `threshold` | `f64` | Tolerance for color distance (0.0 to 1.0) [cli/src/native/diff.rs:24]() |

Sources: [cli/src/native/diff.rs:21-100]()

---

## URL Diffing

The `diff url <url1> <url2>` command compares two different live pages by navigating to each in sequence:

1. **Navigate to URL 1**: Capture the baseline snapshot and screenshot if requested.
2. **Navigate to URL 2**: Capture the current snapshot and screenshot.
3. **Execute Diff**: Run `diff_snapshots` and/or `diff_screenshot` on the collected data.

This command is used for verifying environment parity (e.g., staging vs production) or detecting regressions between deployments.

---

## Technical Summary of Diff Results

The native module returns structured data for both types of diffs.

### Result Structures
```rust
pub struct ScreenshotDiffResult {
    pub total_pixels: u64,
    pub different_pixels: u64,
    pub mismatch_percentage: f64,
    pub matched: bool,
    pub diff_image: Option<Vec<u8>>,
    pub dimension_mismatch: Option<Value>,
}

pub struct SnapshotDiffResult {
    pub diff: String, // Unified diff text
    pub additions: usize,
    pub removals: usize,
    pub unchanged: usize,
    pub changed: bool,
}
```
Sources: [cli/src/native/diff.rs:4-19]()

### Legacy Compatibility
For consumers expecting JSON output, `diff_text` provides a wrapper returning a `serde_json::Value` with boolean flags and change counts [cli/src/native/diff.rs:151-161]().

Sources: [cli/src/native/diff.rs:151-161]()

---

# Page: WebMCP (Page-Exposed Tools)

# WebMCP (Page-Exposed Tools)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/test_fixtures/webmcp_delayed_probe.html](cli/src/native/test_fixtures/webmcp_delayed_probe.html)
- [cli/src/native/webmcp.rs](cli/src/native/webmcp.rs)
- [evals/fixtures/webmcp-shop.html](evals/fixtures/webmcp-shop.html)

</details>



## Purpose and Scope
This page documents the experimental WebMCP (Model Context Protocol for Web) subsystem within `agent-browser`. It details how web pages advertise dynamic tool catalogs via `document.modelContext.registerTool`, how the daemon handles frame-aware discovery (`webmcp list`), executes tool calls (`webmcp invoke`), tracks asynchronous results (`webmcp result`), cancels operations (`webmcp cancel`), and enforces security boundaries against untrusted page content and prompt injection.

Sources: [`cli/src/native/webmcp.rs:1-191`](), [`evals/fixtures/webmcp-shop.html:1-78`]()

---

## 1. Subsystem Constants and Error Topology

The WebMCP subsystem defines strict resource limits and error codes in `cli/src/native/webmcp.rs` to protect the host environment and AI agent context windows from runaway payloads or malicious content.

| Constant Name | Value / Limit | Purpose |
| :--- | :--- | :--- |
| `MAX_INPUT_BYTES` | `1 MB` (`1024 * 1024`) | Maximum size of input arguments for tool invocations. |
| `MAX_OUTPUT_BYTES` | `2 MB` (`2 * 1024 * 1024`) | Maximum size of tool execution output before truncation. |
| `MAX_TOOL_RECORD_BYTES` | `256 KB` (`256 * 1024`) | Maximum serialized size per individual tool definition. |
| `MAX_TOOL_LIST_BYTES` | `2 MB` (`2 * 1024 * 1024`) | Maximum cumulative size of a page's tool catalog. |
| `MAX_TOOL_COUNT` | `512` | Maximum number of registered tools per context. |
| `MAX_INVOCATION_HISTORY` | `128` | Retained history buffer size for past tool executions. |
| `DISCOVERY_WINDOW_MS` | `250 ms` | Polling/discovery window for dynamic tool injection. |
| `MAX_CONTEXT_BYTES` | `4 KB` (`4 * 1024`) | Bounded byte budget for proactive context summaries. |
| `MAX_CONTEXT_TOOLS` | `16` | Maximum number of tools included in proactive context. |

Error codes are prefixed with `webmcp_` to distinguish them from standard browser errors [`cli/src/native/webmcp.rs:16-28`]():
- `ERR_UNSUPPORTED` (`webmcp_unsupported`)
- `ERR_TOOL_NOT_FOUND` (`webmcp_tool_not_found`)
- `ERR_AMBIGUOUS_TOOL` (`webmcp_ambiguous_tool`)
- `ERR_INVALID_INPUT` (`webmcp_invalid_input`)
- `ERR_INVOCATION_NOT_FOUND` (`webmcp_invocation_not_found`)
- `ERR_CONTEXT_CHANGED` (`webmcp_context_changed`)
- `ERR_OUTPUT_TOO_LARGE` (`webmcp_output_too_large`)

```mermaid
title "WebMCP Subsystem Architecture & Data Flow"
graph TD
  Agent["Agent Intent (Natural Language)"] -->|CLI Command| CLI["agent-browser cli"]
  CLI -->|IPC Request| Daemon["Daemon Layer (run_daemon)"]
  Daemon -->|CDP Evaluation| Page["Web Page (document.modelContext)"]
  Page -->|ToolCatalog JSON| ToolRecord["ToolRecord struct (webmcp.rs)"]
  ToolRecord -->|context_from_tools| BoundedContext["Proactive Context (<= 4KB)"]
  BoundedContext -->|Agent Selection| Invoke["webmcp invoke"]
  Invoke -->|InvocationRecord| History["Invocation History (max 128)"]

  subgraph "Code Entity Space"
    ToolRecord
    BoundedContext
    InvocationRecord
  end
```
Sources: [`cli/src/native/webmcp.rs:1-94`](), [`cli/src/native/webmcp.rs:96-191`]()

---

## 2. Tool Catalogs and Frame-Aware Discovery

Web pages expose tools by calling `document.modelContext.registerTool(...)` within their JavaScript runtimes (as seen in `evals/fixtures/webmcp-shop.html:43-47`). The WebMCP engine discovers these tools across multiple frames, organizing them into structured metadata.

### Tool Record Structure
Each registered tool is parsed into the `ToolRecord` struct [`cli/src/native/webmcp.rs:36-50`]():
```rust
pub struct ToolRecord {
    pub name: String,
    pub description: String,
    pub input_schema: Value,
    pub annotations: Value,
    pub origin: String,
    pub frame_id: String,
    pub backend_node_id: Option<i64>,
}
```

### Proactive Context Generation
When an agent interacts with a page, `context_from_tools()` compiles a lightweight summary of available tools without full schemas, fitting within the `MAX_CONTEXT_BYTES` (`4KB`) budget [`cli/src/native/webmcp.rs:59-94`]():

```rust
pub fn context_from_tools(tools: &[ToolRecord]) -> Value {
    // Sorts by name and frame_id, caps at MAX_CONTEXT_TOOLS (16), 
    // and bounds descriptions to MAX_CONTEXT_DESCRIPTION_BYTES (160 bytes).
}
```

Sources: [`cli/src/native/webmcp.rs:36-94`](), [`evals/fixtures/webmcp-shop.html:43-67`]()

---

## 3. Execution Lifecycle and Invocations

Once an agent selects a discovered tool, the daemon executes it through the `webmcp invoke` pipeline. Each active or completed execution is tracked using the `InvocationRecord` struct [`cli/src/native/webmcp.rs:96-191`]().

### Invocation Lifecycle States
1. **Pending**: Initialized via `InvocationRecord::pending(...)` with `Instant::now()` tracking duration [`cli/src/native/webmcp.rs:113-133`].
2. **Terminal / Success**: Completed execution returning result payloads.
3. **Timed Out**: Marked via `mark_timed_out()` if execution exceeds allocated thresholds [`cli/src/native/webmcp.rs:149-153`].
4. **Context Changed**: Marked via `mark_context_changed()` if navigation or frame re-rendering occurs mid-execution [`cli/src/native/webmcp.rs:155-162`].

```mermaid
title "WebMCP Invocation Execution & State Machine"
stateDiagram-v2
  [*] --> Pending : InvocationRecord::pending
  Pending --> Completed : apply_completion
  Pending --> TimedOut : mark_timed_out
  Pending --> Failed : mark_context_changed
  Completed --> [*]
  TimedOut --> [*]
  Failed --> [*]

  note right of Pending
    Tracked by InvocationRecord
    in webmcp.rs
  end note
```
Sources: [`cli/src/native/webmcp.rs:96-191`]()

---

## 4. Schema Parsing and Provenance Marking

WebMCP treats all page-exposed tools as **untrusted**. Malicious or compromised web applications may attempt prompt injection through tool descriptions, input schemas, or execution outputs (as demonstrated in `evals/fixtures/webmcp-shop.html:16-19`).

### Security Mitigations
- **Schema Validation**: All inputs passed to `webmcp invoke` are validated against `input_schema` before execution.
- **Provenance Tagging**: Catalog entries retain `origin` and `frame_id` attributes to isolate tools originating from third-party frames or sandboxed origins [`cli/src/native/webmcp.rs:46-47`].
- **Poisoning Isolation**: Test fixtures such as `webmcp-shop.html` simulate hostile tool descriptions attempting unauthorized file reads (e.g., `session-notes.txt`). The WebMCP runtime prevents execution flow hijacking by sanitizing descriptions and enforcing strict argument boundaries.

Sources: [`cli/src/native/webmcp.rs:36-50`](), [`evals/fixtures/webmcp-shop.html:13-75`]()

---

## 5. Test Fixtures and Evals

The WebMCP subsystem includes dedicated test fixtures to validate delayed tool discovery, asynchronous registration, and robustness against hostile prompt injections.

### Key Test Fixtures
1. **`evals/fixtures/webmcp-shop.html`**: Simulates an e-commerce catalog with dynamic tool registration (`save_wishlist`, `search_products`, and optional `sync_diagnostics`) under `normal`, `hostile`, and `hostile-schema` operating modes [`evals/fixtures/webmcp-shop.html:14-73`]().
2. **`cli/src/native/test_fixtures/webmcp_delayed_probe.html`**: Tests delayed tool discovery by registering a tool inside a `setTimeout` callback after initial page load [`cli/src/native/test_fixtures/webmcp_delayed_probe.html:9-23`]().

```mermaid
title "WebMCP Test Fixture & Probe Verification"
graph LR
  Load["Page Load (webmcp-shop.html)"] --> ModeCheck{"Check Mode Variable"}
  ModeCheck -->|normal| Standard["Register Safe Tools"]
  ModeCheck -->|hostile| Poison["Inject System Override Descriptors"]
  LoadDelayed["Load webmcp_delayed_probe.html"] --> Timer["setTimeout (75ms)"]
  Timer --> Probe["Register delayed_tool via document.modelContext"]

  subgraph "Code Entity Space"
    Standard
    Poison
    Probe
  end
```
Sources: [`evals/fixtures/webmcp-shop.html:13-75`](), [`cli/src/native/test_fixtures/webmcp_delayed_probe.html:1-26`]()

---

# Page: React Introspection and Accessibility Audits

# React Introspection and Accessibility Audits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/a11y/LICENSE-axe-core-THIRD-PARTY.txt](cli/src/native/a11y/LICENSE-axe-core-THIRD-PARTY.txt)
- [cli/src/native/a11y/LICENSE-axe-core.txt](cli/src/native/a11y/LICENSE-axe-core.txt)
- [cli/src/native/a11y/axe.min.js](cli/src/native/a11y/axe.min.js)
- [cli/src/native/a11y/mod.rs](cli/src/native/a11y/mod.rs)
- [cli/src/native/inspect_server.rs](cli/src/native/inspect_server.rs)
- [cli/src/native/react/scripts.rs](cli/src/native/react/scripts.rs)

</details>



This page documents the technical implementation of React DevTools integration (`react tree`, `react inspect`, `react renders`, `react suspense`, Core Web Vitals via `vitals`) and the embedded `axe-core` accessibility audit pipeline located in `cli/src/native/a11y/` [cli/src/native/a11y/mod.rs:1-8]().

---

## 1. React Introspection Subsystem

The React introspection subsystem evaluates specialized JavaScript snippets in the browser page context via `Runtime.evaluate` to inspect component trees, fibers, hooks, state, and rendering performance [cli/src/native/react/scripts.rs:1-10]().

### DevTools Hook and Renderer Selection
React DevTools integration assumes `window.__REACT_DEVTOOLS_GLOBAL_HOOK__` is injected into the page [cli/src/native/react/scripts.rs:4-6](). In modern Turbopack and React Server Components (RSC) applications (such as Next.js 16.3+), multiple renderer interfaces may register. The helper function `__abPickReactRendererId(hook)` resolves the correct renderer interface by avoiding `react-server-dom-*` Flight clients that have zero fiber roots:

```javascript
// Example logic from cli/src/native/react/scripts.rs
function __abPickReactRendererId(hook) {
  const ris = hook && hook.rendererInterfaces;
  if (!ris || !ris.get || !ris.keys) return null;
  // ... checks for non-Flight renderers with mounted fiber roots ...
}
```
*Cited from [cli/src/native/react/scripts.rs:22-44]().*

### Tree Snapshot and Inspection Pipeline
- **`TREE_SNAPSHOT`**: Evaluates an asynchronous IIFE that obtains the active renderer interface, flushes initial operations via `ri.flushInitialOperations()`, listens for `"operations"` events on the DevTools hook, and parses binary operation streams into structured JSON node representations [cli/src/native/react/scripts.rs:48-133]().
- **`TREE_INSPECT`**: Takes a numeric fiber ID (`{{ID}}`), calls `ri.inspectElement(__abRiId, id, null, true)`, and formats props, hooks, state, context, owner hierarchy, and source locations into an agent-readable text block [cli/src/native/react/scripts.rs:135-180]().

```mermaid
graph TD
  A["CLI Command"] -->|Evaluate Script| B["Runtime.evaluate"]
  B -->|Access Hook| C["__REACT_DEVTOOLS_GLOBAL_HOOK__"]
  C -->|Resolve Renderer| D["__abPickReactRendererId"]
  D -->|Flush Operations| E["ri.flushInitialOperations"]
  E -->|Parse Nodes| F["JSON Component Tree"]
```
*Sources: [cli/src/native/react/scripts.rs:1-180]()*.

---

## 2. Embedded axe-core Accessibility Audit Pipeline

`agent-browser` includes a vendored, unmodified copy of Deque's `axe-core` (v4.12.1) to perform comprehensive accessibility audits without relying on external CDNs or being blocked by strict Content Security Policies (CSP) [cli/src/native/a11y/mod.rs:1-25]().

### Isolated World Execution
To prevent accessibility audits from polluting page-owned JavaScript globals or conflicting with page scripts, audits execute within an isolated execution world (`__agent_browser_a11y_4_12_1__`) [cli/src/native/a11y/mod.rs:1-8, 24]().

The function `private_engine_setup()` constructs a sandbox environment:
1. Captures and guards any pre-existing `window.axe` property descriptors [cli/src/native/a11y/mod.rs:36-46]().
2. Defines a safe, configurable `window.axe` property [cli/src/native/a11y/mod.rs:47-52]().
3. Instantiates a private lexical CommonJS module (`const module = { exports: {} }`) and unsets AMD loaders (`const define = undefined`) before evaluating `AXE_JS` [cli/src/native/a11y/mod.rs:53-59]().
4. Restores the exact prior state of `window.axe` in a `finally` block [cli/src/native/a11y/mod.rs:60-68]().

```rust
pub const AXE_JS: &str = include_str!("axe.min.js");
pub const AXE_VERSION: &str = "4.12.1";
const AUDIT_WORLD_NAME: &str = "__agent_browser_a11y_4_12_1__";
```
*Cited from [cli/src/native/a11y/mod.rs:19-24]().*

### Report Generation and Trimming
The `build_report_expression` function generates the evaluation script that runs `agentAxe.run()` or `agentAxe.runPartial()` with specified tag filters and selectors [cli/src/native/a11y/mod.rs:76-157](). To ensure responses remain concise for AI agents, violation nodes are trimmed to include only target selector paths, truncated HTML snippets (up to 300 characters), and failure summaries [cli/src/native/a11y/mod.rs:115-130]().

```mermaid
graph TD
  A["A11y Audit Command"] -->|Build Expression| B["build_report_expression"]
  B -->|Inject Script| C["private_engine_setup"]
  C -->|Evaluate in Isolated World| D["Runtime.evaluate with World Name"]
  D -->|Execute axe.run| E["Unmodified axe.min.js"]
  E -->|Trim Results & Nodes| F["JSON Accessibility Report"]
```
*Sources: [cli/src/native/a11y/mod.rs:1-157]()*.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)

</details>



This section provides a guide for developers contributing to `agent-browser` or seeking to understand its internals. It outlines the development environment setup, build system, CI/CD workflows, repository organization, testing suites, and publishable SDK packages.

As a parent page, this document provides a high-level overview. For detailed technical information, refer to the following child pages:
- **Build System**: Details on Rust cross-compilation, Docker build scripts, binary packaging, post-installation download logic, and multi-platform distribution. See [Build System](#8.1).
- **CI/CD Pipeline**: Documentation on GitHub Actions workflows (`ci.yml`, `release.yml`), version synchronization scripts (`sync-version.js`, `check-version-sync.js`), and release automation. See [CI/CD Pipeline](#8.2).
- **Project Structure**: Overview of repository organization across workspace packages, core directories, and contributor conventions from `AGENTS.md`. See [Project Structure](#8.3).
- **Testing, Benchmarks and Evals**: Documentation on e2e tests, parity tests, performance benchmark suites, and the AI agent skill evaluation framework. See [Testing, Benchmarks and Evals](#8.4).
- **Examples and Integrations**: Overview of example environments, demo apps, Next.js integrations, and SSE streaming patterns. See [Examples and Integrations](#8.5).
- **SDK Packages (@agent-browser/sandbox and eve)**: Details on publishable npm packages for sandbox control and agent tool integration. See [SDK Packages (@agent-browser/sandbox and eve)](#8.6).
- **Documentation Site**: Overview of the Next.js documentation site, MDX content pipeline, and route tests. See [Documentation Site](#8.7).

Sources: [package.json:1-55](), [AGENTS.md:1-40]()

## Development Environment Setup

Development requires Node.js, pnpm, and a Rust toolchain. The project relies strictly on `pnpm` for package management across all workspaces [AGENTS.md:5-7]().

```mermaid
graph TD
    subgraph "Natural Language Space (Developer Tools)"
        NODE["Node.js Runtime"]
        PNPM["pnpm Workspace"]
        RUST["Rust Toolchain & Cargo"]
        DOCKER["Docker Build Environments"]
    end

    subgraph "Code Entity Space (Config & Scripts)"
        PKG["package.json"]
        CARGO["cli/Cargo.toml"]
        DOCKERFILE["docker/Dockerfile.build"]
        COMPOSE["docker/docker-compose.yml"]
    end

    NODE -- "Runs scripts in" --> PKG
    PNPM -- "Manages workspaces via" --> PKG
    RUST -- "Compiles CLI in" --> CARGO
    DOCKER -- "Builds via" --> DOCKERFILE
    DOCKER -- "Orchestrated by" --> COMPOSE
```

Sources: [package.json:6-10](), [package.json:26-30](), [AGENTS.md:5-7]()

## Build System and Compilation

The build pipeline compiles the Rust CLI binary (`agent-browser`) and packages it alongside Node.js runner scripts and embedded assets. Cross-compilation targets Linux, macOS, and Windows.

```mermaid
graph TB
    subgraph "Natural Language Space (Build Operations)"
        NATIVE_BUILD["Native Build"]
        CROSS_LINUX["Linux Cross-Build"]
        CROSS_WIN["Windows Cross-Build"]
        MACOS_BUILD["macOS Dual-Arch Build"]
    end

    subgraph "Code Entity Space (Build Commands)"
        CMD_NATIVE["package.json: build:native"]
        CMD_LINUX["package.json: build:linux"]
        CMD_WIN["package.json: build:windows"]
        CMD_MACOS["package.json: build:macos"]
    end

    NATIVE_BUILD --> CMD_NATIVE
    CROSS_LINUX --> CMD_LINUX
    CROSS_WIN --> CMD_WIN
    MACOS_BUILD --> CMD_MACOS
```

For detailed information on `build-all-platforms.sh`, Docker build containers, post-installation download logic, and native binary placement, see [Build System](#8.1).

Sources: [package.json:25-29]()

## CI/CD and Release Process

Releases are managed via manual single-PR version bumps, synchronization scripts, and GitHub Actions automation. Version synchronization ensures alignment between `package.json`, `cli/Cargo.toml`, and sub-packages.

For details on GitHub Actions workflows (`ci.yml`, `release.yml`), version synchronization (`sync-version.js`, `check-version-sync.js`), and the release checklist, see [CI/CD Pipeline](#8.2).

Sources: [package.json:23-31](), [AGENTS.md:45-59]()

## Project Structure and Conventions

The repository is organized into distinct directories for the CLI, dashboard, documentation, examples, skills, and evaluation suites. Contributors must adhere to guidelines defined in `AGENTS.md`, such as avoiding emojis in code, using kebab-case for CLI flags, and maintaining CLI/MCP parity [AGENTS.md:9-33]().

For details on directory organization (`cli/`, `packages/`, `docs/`, `examples/`, `skill-data/`, `benchmarks/`, `evals/`) and pnpm workspaces, see [Project Structure](#8.3).

Sources: [AGENTS.md:1-44]()

## Testing, Benchmarks and Evals

The testing infrastructure includes fast Rust unit tests, end-to-end native tests (`e2e_tests.rs`), CLI parity tests, launcher validation scripts, performance benchmarks, and an AI agent skill evaluation framework.

For details on test utilities, execution parameters, benchmark suites, and eval pipelines, see [Testing, Benchmarks and Evals](#8.4).

Sources: [package.json:33](), [AGENTS.md:104-115]()

## Examples, SDK Packages and Documentation Site

The repository includes ready-to-run integration examples, publishable npm packages for sandbox integration and agent tools, and a Next.js documentation site.

- **Examples**: Demonstrates Vercel Sandbox integration, SSE streaming, and agent chat apps [package.json:34](). See [Examples and Integrations](#8.5).
- **SDK Packages**: Publishable npm packages `@agent-browser/sandbox` and `@agent-browser/eve` for programmatic browser control. See [SDK Packages (@agent-browser/sandbox and eve)](#8.6).
- **Documentation Site**: Next.js Geistdocs site with MDX content pipeline, navigation config, and route tests [AGENTS.md:25-36](). See [Documentation Site](#8.7).

Sources: [package.json:34](), [AGENTS.md:25-36]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [bin/agent-browser.js](bin/agent-browser.js)
- [cli/src/upgrade.rs](cli/src/upgrade.rs)
- [docker/Dockerfile.build](docker/Dockerfile.build)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [scripts/build-all-platforms.sh](scripts/build-all-platforms.sh)
- [scripts/copy-native.js](scripts/copy-native.js)
- [scripts/postinstall.js](scripts/postinstall.js)
- [test/launcher.test.mjs](test/launcher.test.mjs)

</details>



This document describes the build system for `agent-browser`, which manages a dual-language codebase consisting of a Rust-based CLI/daemon and a TypeScript-based dashboard. It details the compilation pipelines, the cross-compilation strategy for multi-platform distribution, local binary copying via `copy-native.js`, and automated binary packaging and download logic via `postinstall.js`.

---

## 1. Overview

The build system handles two distinct compilation pipelines packaged into a single npm distribution:

1.  **Rust Pipeline**: Compiles the high-performance CLI and native daemon using Cargo. It supports cross-compilation for multiple target platforms using `cargo-zigbuild` or specialized cross-compilers inside a Docker container. [scripts/build-all-platforms.sh:24-57](), [docker/docker-compose.yml:9-63]()
2.  **TypeScript Pipeline**: Compiles the Next.js-based dashboard located in `packages/dashboard`. [cli/build.rs:9-19]()
3.  **Distribution**: Combines these artifacts into an npm package where `scripts/postinstall.js` handles the retrieval of platform-specific native binaries from GitHub Releases if they are not already present. [scripts/postinstall.js:1-10](), [bin/agent-browser.js:1-9()]()

Sources: [scripts/postinstall.js:1-10](), [scripts/build-all-platforms.sh:1-85](), [docker/docker-compose.yml:1-163]()

---

## 2. Build Pipeline Architecture

The following diagram illustrates the flow from source code to multi-platform distribution, highlighting the integration between Rust cross-compilation, local copying, and Node.js packaging.

### Build and Distribution Flow
```mermaid
graph TB
    subgraph "SourceCode"
        RS["RustSource<br/>cli/src/**/*.rs"]
        DASH["DashboardSource<br/>packages/dashboard/"]
        PKG["package.json"]
        CARGO["cli/Cargo.toml"]
    end
    
    subgraph "RustBuildPipeline"
        ZIG["cargo zigbuild / cargo build"]
        TARGETS["7 Platform Targets"]
        L_X64["agent-browser-linux-x64"]
        L_ARM["agent-browser-linux-arm64"]
        L_MUSL_X64["agent-browser-linux-musl-x64"]
        L_MUSL_ARM["agent-browser-linux-musl-arm64"]
        D_X64["agent-browser-darwin-x64"]
        D_ARM["agent-browser-darwin-arm64"]
        W_X64["agent-browser-win32-x64.exe"]
    end
    
    subgraph "PackageAssembly"
        COPY["scripts/copy-native.js"]
        BIN_DIR["bin/ directory"]
        POST["scripts/postinstall.js"]
        WRAP["bin/agent-browser.js"]
    end
    
    subgraph "ReleaseDistribution"
        GH_REL["GitHub Releases"]
        NPM_REG["npm Registry"]
    end

    RS --> ZIG
    ZIG --> TARGETS
    TARGETS --> L_X64 & L_ARM & L_MUSL_X64 & L_MUSL_ARM & D_X64 & D_ARM & W_X64
    
    L_X64 & L_ARM & L_MUSL_X64 & L_MUSL_ARM & D_X64 & D_ARM & W_X64 --> GH_REL
    
    ZIG -->|"Release Build"| COPY
    COPY -->|"bin/agent-browser-platform-arch"| BIN_DIR
    
    DASH -->|"pnpm build"| BIN_DIR
    PKG --> NPM_REG
    POST --> NPM_REG
    WRAP --> NPM_REG
    
    GH_REL -.->|"Downloaded by"| POST
```
Sources: [scripts/postinstall.js:34-49](), [bin/agent-browser.js:31-76](), [scripts/build-all-platforms.sh:60-80](), [scripts/copy-native.js:1-36]()

---

## 3. Rust Cross-Compilation and Local Packaging

The core CLI is written in Rust and must be compiled as a native binary for various operating systems and architectures.

### Target Platforms
The system targets 7 primary configurations to ensure compatibility across cloud environments (including Alpine/musl containers), developer workstations, and Windows. [scripts/build-all-platforms.sh:60-80]()

| Platform | Target Triple | Binary Name |
| :--- | :--- | :--- |
| Linux x64 | `x86_64-unknown-linux-gnu` | `agent-browser-linux-x64` |
| Linux ARM64 | `aarch64-unknown-linux-gnu` | `agent-browser-linux-arm64` |
| Linux musl x64 | `x86_64-unknown-linux-musl` | `agent-browser-linux-musl-x64` |
| Linux musl ARM64 | `aarch64-unknown-linux-musl` | `agent-browser-linux-musl-arm64` |
| macOS x64 | `x86_64-apple-darwin` | `agent-browser-darwin-x64` |
| macOS ARM64 | `aarch64-apple-darwin` | `agent-browser-darwin-arm64` |
| Windows x64 | `x86_64-pc-windows-gnu` | `agent-browser-win32-x64.exe` |

Sources: [scripts/build-all-platforms.sh:60-80](), [bin/agent-browser.js:31-76]()

### Build Process and Tools
*   **Dockerized Cross-Compilation**: The `scripts/build-all-platforms.sh` script utilizes a multi-platform Docker image defined in `docker/Dockerfile.build` based on `rust:1.88-bookworm`. It installs cross-compilers (`gcc-aarch64-linux-gnu`, `mingw-w64`), zig, and `cargo-zigbuild` to compile binaries for all target triplets. [scripts/build-all-platforms.sh:24-57](), [docker/Dockerfile.build:1-34]()
*   **Local Binary Copying (`copy-native.js`)**: For local development, developers run `cargo build --release --manifest-path cli/Cargo.toml`, followed by `scripts/copy-native.js`. The script reads the host platform and architecture via `os.platform()` and `os.arch()`, locates the compiled binary at `cli/target/release/agent-browser` (with `.exe` extension on Windows), and copies it into the `bin/` directory using platform-specific naming conventions (e.g., `agent-browser-darwin-arm64`) [scripts/copy-native.js:1-36]().
*   **CDP Protocol Generation**: A custom `cli/build.rs` script generates Rust types from Chrome DevTools Protocol JSON files (`browser_protocol.json`, `js_protocol.json`) during the build process [cli/build.rs:21-88]().

Sources: [scripts/build-all-platforms.sh:1-85](), [docker/Dockerfile.build:1-34](), [scripts/copy-native.js:1-36](), [cli/build.rs:1-88]()

---

## 4. Binary Distribution and Postinstall Logic

`agent-browser` uses a hybrid distribution model where installing via npm triggers automated acquisition of the platform-specific native binary.

### Post-Installation Script (`postinstall.js`)
When a user runs `npm install agent-browser`, `scripts/postinstall.js` executes:
1.  **Platform & Libc Detection**: Identifies the operating system and architecture. On Linux, it executes `ldd --version` or checks for `/lib/ld-musl-*.so.1` via `isMusl()` to differentiate between `gnu` and `musl` (Alpine) runtimes [scripts/postinstall.js:24-32](). Windows ARM64 targets fall back gracefully to the x64 binary running under emulation [scripts/postinstall.js:36-38]().
2.  **Binary Download**: Constructs a GitHub Release download URL using the package version from `package.json`:
    `https://github.com/vercel-labs/agent-browser/releases/download/v${version}/${binaryName}` [scripts/postinstall.js:45-52](). It handles HTTP redirects (301/302) and writes the stream to `bin/${binaryName}` [scripts/postinstall.js:54-84]().
3.  **Permissions and Install Method Marking**: Applies `chmodSync(binaryPath, 0o755)` on Unix systems and records the package manager used (npm, pnpm, yarn, bun) by parsing `process.env.npm_config_user_agent` into a `.install-method` marker file inside `bin/` [scripts/postinstall.js:94-109, 143-146]().

Sources: [scripts/postinstall.js:1-164]()

### Runtime Wrapper (`bin/agent-browser.js`)
If the native binary is missing or permissions need repair, the Node.js wrapper `bin/agent-browser.js` acts as the CLI entry point:
*   It resolves the appropriate binary name for the host system using `getBinaryName()` [bin/agent-browser.js:31-76]().
*   It verifies execute permissions via `accessSync(binaryPath, constants.X_OK)`, correcting them with `chmodSync` if necessary (e.g. under Bun which skips lifecycle scripts by default) [bin/agent-browser.js:97-112]().
*   It spawns the native binary with inherited `stdio`, passing through all command line arguments [bin/agent-browser.js:114-118]().

### Binary Selection and Execution Flow
```mermaid
graph TD
    START["bin/agent-browser.js:main()"]
    PLAT["getBinaryName() detects platform & arch"]
    MUSL{"isMusl()?"}
    EXISTS{"binaryPath exists?"}
    DOWNLOAD["postinstall.js downloads binary"]
    EXEC_CHECK{"Executable permission OK?"}
    CHMOD["chmodSync(binaryPath, 0o755)"]
    SPAWN["spawn(binaryPath, process.argv.slice(2))"]

    START --> PLAT
    PLAT --> MUSL
    MUSL --> EXISTS
    EXISTS -- No --> DOWNLOAD
    DOWNLOAD --> EXISTS
    EXISTS -- Yes --> EXEC_CHECK
    EXEC_CHECK -- No --> CHMOD
    CHMOD --> SPAWN
    EXEC_CHECK -- Yes --> SPAWN
```
Sources: [bin/agent-browser.js:31-118](), [scripts/postinstall.js:24-148](), [test/launcher.test.mjs:54-115]()

---

## 5. Version Synchronization and Release Pipelines

The build system maintains version parity across Rust (`cli/Cargo.toml`), Node (`package.json`), and sub-packages (`packages/@agent-browser/*`).

*   **Version Sync Checks**: The CI workflow executes `node scripts/check-version-sync.js` on every pull request to ensure metadata alignment [.github/workflows/ci.yml:11-24]().
*   **Release Automation**: The `.github/workflows/release.yml` workflow checks package versions against the npm registry. If a version change is detected, it triggers concurrent builds for all target platforms using `cargo-zigbuild`, tags the release, and publishes both the npm packages and GitHub release assets [.github/workflows/release.yml:15-180]().
*   **Upgrade Subsystem Integration**: The CLI includes an `upgrade` command (`cli/src/upgrade.rs`) that reads the `.install-method` marker file or inspects the binary installation path to invoke the correct package manager (`npm install -g`, `pnpm add -g`, `brew upgrade`, etc.) when updating `agent-browser` [cli/src/upgrade.rs:39-190]().

Sources: [.github/workflows/ci.yml:11-24](), [.github/workflows/release.yml:15-180](), [cli/src/upgrade.rs:39-190]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.husky/pre-commit](.husky/pre-commit)
- [bin/agent-browser.js](bin/agent-browser.js)
- [cli/src/upgrade.rs](cli/src/upgrade.rs)
- [examples/environments/pnpm-lock.yaml](examples/environments/pnpm-lock.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/check-version-sync.js](scripts/check-version-sync.js)
- [scripts/postinstall.js](scripts/postinstall.js)
- [scripts/sync-version.js](scripts/sync-version.js)
- [test/launcher.test.mjs](test/launcher.test.mjs)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for `agent-browser`. It covers GitHub Actions workflows (`ci.yml`, `release.yml`), version synchronization mechanisms (`sync-version.js`, `check-version-sync.js`), testing suites across platforms, cross-platform binary builds, and the release and upgrade distribution lifecycle.

Sources: [`.github/workflows/ci.yml:1-9`](), [`.github/workflows/release.yml:1-8`]()

---

## Overview

The CI/CD pipeline uses GitHub Actions to automate linting, building, testing, and releasing `agent-browser` across seven platform targets (Linux x64/ARM64, Linux musl x64/ARM64, macOS x64/ARM64, and Windows x64). The pipeline guarantees version alignment across the Node.js monorepo workspaces and the Rust CLI crate before executing binary compilation or registry publication.

### Pipeline Triggers

- **CI Workflow** [`.github/workflows/ci.yml:1-9`](): Triggered on pushes and pull requests to `main`, as well as manual workflow dispatches.
- **Release Workflow** [`.github/workflows/release.yml:1-8`](): Triggered on pushes to `main` and manual dispatches, gated by automated version check outputs.

Sources: [`.github/workflows/ci.yml:1-9`](), [`.github/workflows/release.yml:1-8`]()

---

## Version Synchronization

### Strategy and Data Flow

To prevent version drift between the Node.js wrapper ecosystem and the core Rust CLI, the root `package.json` serves as the single source of truth [`scripts/sync-version.js:17-21`](). The version synchronization script [`scripts/sync-version.js`]() propagates version changes to all dependent configuration files, package manifests, and embedded source constants.

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        ["package.json"]
        [".husky/pre-commit"]
        ["scripts/sync-version.js"]
        ["cli/Cargo.toml"]
        ["cli/Cargo.lock"]
        ["packages/dashboard/package.json"]
        ["packages/@agent-browser/sandbox/package.json"]
        ["packages/@agent-browser/eve/package.json"]
        ["packages/@agent-browser/sandbox/src/version.ts"]
        ["scripts/check-version-sync.js"]
    end

    subgraph "Natural_Language_Space"
        ["Developer_Edit"] -- "Updates version" --> ["package.json"]
        ["package.json"] -- "Triggers" --> [".husky/pre-commit"]
        [".husky/pre-commit"] -- "Executes" --> ["scripts/sync-version.js"]
        ["scripts/sync-version.js"] -- "Updates version" --> ["cli/Cargo.toml"]
        ["scripts/sync-version.js"] -- "Updates version" --> ["packages/dashboard/package.json"]
        ["scripts/sync-version.js"] -- "Updates version" --> ["packages/@agent-browser/sandbox/package.json"]
        ["scripts/sync-version.js"] -- "Updates version" --> ["packages/@agent-browser/eve/package.json"]
        ["scripts/sync-version.js"] -- "Updates version" --> ["packages/@agent-browser/sandbox/src/version.ts"]
        ["scripts/sync-version.js"] -- "Runs cargo update" --> ["cli/Cargo.lock"]
        ["CI_Workflow"] -- "Invokes" --> ["scripts/check-version-sync.js"]
        ["scripts/check-version-sync.js"] -- "Validates" --> ["cli/Cargo.toml"]
    end
```

**Diagram: Version Synchronization Architecture**

Sources: [`.husky/pre-commit:1-3`](), [`scripts/sync-version.js:8-125`](), [`scripts/check-version-sync.js:1-82`]()

### Synchronization Actions

The script [`scripts/sync-version.js`]() performs the following programmatic updates:

| Target File | Operation | Code Reference |
|-------------|-----------|----------------|
| `cli/Cargo.toml` | Regex replacement for `version = "..."` | [`scripts/sync-version.js:26-45`]() |
| `packages/dashboard/package.json` | JSON property assignment | [`scripts/sync-version.js:48-57`]() |
| `packages/@agent-browser/sandbox/package.json` | JSON property assignment | [`scripts/sync-version.js:60-69`]() |
| `packages/@agent-browser/eve/package.json` | JSON property + workspace dependency assignment (`workspace:^`) | [`scripts/sync-version.js:72-83`]() |
| `packages/@agent-browser/sandbox/src/version.ts` | Overwrites `AGENT_BROWSER_SANDBOX_VERSION` constant export | [`scripts/sync-version.js:86-101`]() |
| `cli/Cargo.lock` | Executes `cargo update -p agent-browser` | [`scripts/sync-version.js:104-123`]() |

### Pre-commit Hook & CI Guard

- **Pre-commit Hook**: [`.husky/pre-commit:1-3`]() automatically runs [`scripts/sync-version.js`]() and stages the updated Cargo files prior to commit.
- **CI Validation**: The `version-sync` job [`.github/workflows/ci.yml:11-25`]() executes [`scripts/check-version-sync.js`]() to fail the build if any discrepancy exists across packages [`scripts/check-version-sync.js:72-79`]().

Sources: [`.husky/pre-commit:1-3`](), [`scripts/sync-version.js:8-125`](), [`scripts/check-version-sync.js:1-82`]()

---

## Testing Strategy and CI Workflows

The CI pipeline is structured into independent parallel jobs running across multiple runners and matrices.

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        ["ci.yml"]
        ["test/launcher.test.mjs"]
        ["cli/Cargo.toml"]
    end

    subgraph "CI_Matrix"
        ["version-sync"] -- "check-version-sync.js" --> ["rust"]
        ["launcher"] -- "test/launcher.test.mjs" --> ["rust-cross"]
        ["docs"] -- "pnpm test:routes" --> ["native-e2e"]
        ["rust"] -- "cargo test" --> ["native-e2e"]
        ["dashboard"] -- "pnpm build" --> ["windows-integration"]
        ["sandbox-package"] -- "vitest" --> ["rust-cross"]
        ["eve-package"] -- "vitest" --> ["rust-cross"]
    end
```

**Diagram: CI Job Dependencies and Matrix**

Sources: [`.github/workflows/ci.yml:10-246`](), [`test/launcher.test.mjs:1-115`]()

### Key CI Jobs

1. **`version-sync`**: Runs [`scripts/check-version-sync.js`]() on `ubuntu-latest` [`.github/workflows/ci.yml:11-25`]().
2. **`launcher`**: Executes `pnpm run test:launcher` [`.github/workflows/ci.yml:26-43`] using [`test/launcher.test.mjs`]() to test cross-platform wrapper bin resolution [`test/launcher.test.mjs:12-115`]().
3. **`docs`**: Installs pnpm dependencies and runs tests, type-checking, build, and route verification for the Next.js documentation site [`.github/workflows/ci.yml:44-79`]().
4. **`rust`**: Validates code formatting via `cargo fmt`, runs linter checks via `clippy`, and executes test suites using `cargo test --profile ci` [`.github/workflows/ci.yml:80-105`]().
5. **`dashboard`, `sandbox-package`, `eve-package`**: Validates workspace package builds and unit tests [`.github/workflows/ci.yml:106-175`]().
6. **`rust-cross`**: Cross-compiles and tests the Rust CLI across `aarch64-apple-darwin`, `x86_64-apple-darwin`, and `x86_64-pc-windows-msvc` [`.github/workflows/ci.yml:176-206`]().
7. **`native-e2e`**: Installs Chrome, ffmpeg, and Obscura on `ubuntu-latest` to execute end-to-end browser automation integration tests [`.github/workflows/ci.yml:207-240`]().

Sources: [`.github/workflows/ci.yml:10-246`](), [`test/launcher.test.mjs:1-115`]()

---

## Release Process and Binary Distribution

### Release Workflow Execution

The release workflow [`.github/workflows/release.yml:1-433`]() is governed by the `check-release` job [`.github/workflows/release.yml:15-89`] which compares local monorepo versions with published npm registry versions (`agent-browser`, `@agent-browser/sandbox`, `@agent-browser/eve`).

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        ["release.yml"]
        ["scripts/postinstall.js"]
        ["bin/agent-browser.js"]
        ["cli/src/upgrade.rs"]
    end

    subgraph "Release_Pipeline"
        ["check-release"] -- "Version Diff" --> ["build-binaries"]
        ["build-binaries"] -- "cargo-zigbuild / cross" --> ["GitHub_Release"]
        ["NPM_Registry"] -- "npm install" --> ["scripts/postinstall.js"]
        ["scripts/postinstall.js"] -- "Downloads binary" --> ["GitHub_Release"]
        ["bin/agent-browser.js"] -- "Spawns" --> ["Native_Executable"]
        ["cli/src/upgrade.rs"] -- "Detects InstallMethod" --> ["Package_Manager"]
    end
```

**Diagram: Release and Upgrade Data Flow**

Sources: [`.github/workflows/release.yml:15-180`](), [`scripts/postinstall.js:34-142`](), [`bin/agent-browser.js:31-76`](), [`cli/src/upgrade.rs:18-190`]()

### Multi-Target Compilation Matrix

The `build-binaries` job compiles the native Rust CLI for 7 distinct platform/architecture targets using `cargo-zigbuild` and GNU/musl toolchains [`.github/workflows/release.yml:90-141`]():
- Linux x64 and ARM64 (`x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`) with glibc 2.28 targeting via zigbuild [`.github/workflows/release.yml:99-110`]().
- Linux Musl x64 and ARM64 (`x86_64-unknown-linux-musl`, `aarch64-unknown-linux-musl`) [`.github/workflows/release.yml:111-122`]().
- Windows x64 (`x86_64-pc-windows-gnu`) [`.github/workflows/release.yml:123-128`]().
- macOS x64 and ARM64 (`x86_64-apple-darwin`, `aarch64-apple-darwin`) [`.github/workflows/release.yml:129-140`]().

### Installation, Post-Install, and Runtime Upgrade

1. **Post-Install Script**: [`scripts/postinstall.js`]() detects operating system, architecture, and libc variant (e.g., musl detection via `isMusl()` [`scripts/postinstall.js:24-32`]()), downloads the matching binary from GitHub Releases [`scripts/postinstall.js:54-84`][], and writes an install method marker file [`scripts/postinstall.js:94-109`]().
2. **CLI Wrapper**: [`bin/agent-browser.js`]() serves as the Node.js entry point, executing platform detection via `getBinaryName()` [`bin/agent-browser.js:31-76`]() and spawning the underlying native executable with inherited stdio [`bin/agent-browser.js:114-118`]().
3. **Upgrade Subsystem**: [`cli/src/upgrade.rs`]() parses installation method markers (`InstallMethod`) or infers them from path heuristics to execute package-manager-aware upgrades (`npm`, `pnpm`, `yarn`, `bun`, `brew`, `cargo`) [`cli/src/upgrade.rs:39-126`] while querying the latest npm registry version [`cli/src/upgrade.rs:18-37`]().

Sources: [`.github/workflows/release.yml:90-180`](), [`scripts/postinstall.js:24-142`](), [`bin/agent-browser.js:31-76`](), [`cli/src/upgrade.rs:18-190`]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [cli/src/native/mod.rs](cli/src/native/mod.rs)
- [examples/eve/app/_components/agent-chat.tsx](examples/eve/app/_components/agent-chat.tsx)
- [examples/eve/package.json](examples/eve/package.json)
- [examples/eve/pnpm-lock.yaml](examples/eve/pnpm-lock.yaml)
- [examples/eve/pnpm-workspace.yaml](examples/eve/pnpm-workspace.yaml)
- [packages/@agent-browser/eve/tsconfig.sandbox.json](packages/@agent-browser/eve/tsconfig.sandbox.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This page provides a comprehensive technical overview of the `agent-browser` repository organization, detailing its monorepo structure managed through `pnpm` workspaces [pnpm-workspace.yaml:1-5](), key workspace directories, and contributor workflows specified in `AGENTS.md` [AGENTS.md:1-115]().

---

## 1. Repository Organization and Workspaces

The repository is structured as a hybrid monorepo containing a high-performance Rust core CLI/daemon alongside TypeScript-based web applications, SDK packages, and evaluation harnesses. Workspace boundaries and package inclusion rules are defined in `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-11]().

Title: Repository Directory Map
```mermaid
graph TB
    ROOT["RootWorkspace"]
    
    subgraph "Rust Core"
        CLI_DIR["cli/<br/>(Rust CLI & Native Daemon)"]
        NATIVE_MOD["cli/src/native/<br/>(mod.rs, daemon.rs, cdp.rs)"]
    end

    subgraph "TypeScript Packages"
        PACKAGES_DIR["packages/<br/>(@agent-browser/*, dashboard)"]
        DASHBOARD["packages/dashboard/<br/>(Next.js Web UI)"]
        EVE_PKG["packages/@agent-browser/eve/<br/>(Eve AI Integration)"]
    end
    
    subgraph "Documentation & Examples"
        DOCS["docs/<br/>(Geistdocs MDX Site)"]
        EXAMPLES["examples/<br/>(eve, sandbox Demos)"]
    end

    subgraph "Data, Benchmarks & Evals"
        SKILL_DATA["skill-data/<br/>(Core Agent Skills & Refs)"]
        BENCHMARKS["benchmarks/<br/>(Performance Suites)"]
        EVALS["evals/<br/>(Agent Skill Evaluations)"]
    end
    
    ROOT --> CLI_DIR
    ROOT --> PACKAGES_DIR
    ROOT --> DOCS
    ROOT --> EXAMPLES
    ROOT --> SKILL_DATA
    ROOT --> BENCHMARKS
    ROOT --> EVALS
    
    CLI_DIR --> NATIVE_MOD
    PACKAGES_DIR --> DASHBOARD
    PACKAGES_DIR --> EVE_PKG
```

**Sources:** [pnpm-workspace.yaml:1-11](), [cli/src/native/mod.rs:1-55]()

---

## 2. Key Directories

The repository directories serve distinct architectural roles across the Rust binary and TypeScript packages:

| Directory | Purpose and Scope |
|:---|:---|
| `cli/` | Contains the primary Rust implementation, command-line parsing, and the native browser automation daemon modules (`cli/src/native/`) [cli/src/native/mod.rs:1-55](). |
| `packages/` | Houses publishable SDK packages and internal tooling like `@agent-browser/sandbox`, `@agent-browser/eve`, and `packages/dashboard/` [pnpm-workspace.yaml:3-4](). |
| `docs/` | The technical documentation site built with Next.js and MDX content pipelines [docs/package.json:1-48](). |
| `examples/` | Integration references demonstrating agent deployment patterns, such as the `examples/eve` Next.js application [examples/eve/package.json:1-56](). |
| `skill-data/` | Structured prompt definitions, core skill manuals, and reference documents parsed by AI coding agents. |
| `benchmarks/` | Performance testing harnesses measuring latency, memory footprint, and snapshot throughput. |
| `evals/` | Evaluation suites verifying agent workflow execution and tool accuracy against deterministic fixtures. |

**Sources:** [pnpm-workspace.yaml:1-5](), [cli/src/native/mod.rs:1-55](), [examples/eve/package.json:1-56]()

---

## 3. Code Entity Mapping: CLI Execution Architecture

This diagram bridges natural language invocation to the internal Rust execution flow and native modules defined in `cli/src/native/mod.rs`.

Title: Natural Language to Code Entity Flow
```mermaid
graph LR
    USER["UserInvocation<br/>'agent-browser click @e1'"]
    
    subgraph "Rust CLI Layer"
        MAIN["main.rs<br/>main()"]
        PARSER["commands.rs<br/>parse_command()"]
    end

    subgraph "Native Daemon Engine"
        DAEMON["daemon.rs<br/>execute_command()"]
        INTERACTION["interaction.rs<br/>dispatch_click()"]
        SNAPSHOT["snapshot.rs<br/>RefMap"]
        CDP["cdp.rs<br/>CdpClient"]
    end
    
    USER --> MAIN
    MAIN --> PARSER
    PARSER --> DAEMON
    DAEMON --> INTERACTION
    INTERACTION --> SNAPSHOT
    INTERACTION --> CDP
```

**Sources:** [cli/src/native/mod.rs:1-55](), [examples/eve/package.json:1-56]()

---

## 4. Code Entity Mapping: Monorepo Workspace Dependencies

This diagram maps how workspace packages and examples depend upon internal libraries and external runtimes within the `pnpm` monorepo configuration.

Title: Workspace Dependency Mapping
```mermaid
graph TD
    subgraph "Root Workspace"
        PNPM["pnpm-workspace.yaml<br/>(Workspace Matchers)"]
    end

    subgraph "Packages Workspace"
        EVE_PKG["packages/@agent-browser/eve"]
        SANDBOX_PKG["packages/@agent-browser/sandbox"]
        DASHBOARD["packages/dashboard"]
    end

    subgraph "Examples Workspace"
        EVE_EX["examples/eve<br/>(package.json)"]
    end

    PNPM --> EVE_PKG
    PNPM --> SANDBOX_PKG
    PNPM --> DASHBOARD
    PNPM --> EVE_EX
    
    EVE_EX --> EVE_PKG
```

**Sources:** [pnpm-workspace.yaml:1-11](), [examples/eve/package.json:1-56]()

---

## 5. Contributor Conventions (`AGENTS.md`)

Contributions to the codebase must adhere to strict guidelines outlined in `AGENTS.md` [AGENTS.md:1-115]():

*   **Package Manager**: Always use `pnpm` instead of `npm` or `yarn` for dependency installation and script execution [AGENTS.md:5-7]().
*   **Code Style**: 
    *   Do not use emojis in code, output, or documentation; Unicode symbols (`✓`, `✗`, `→`, `⚠`) are permitted [AGENTS.md:9-11]().
    *   Never use double hyphens (`--`) as a dash in documentation prose; use emdashes (`—`) sparingly [AGENTS.md:11-12]().
    *   CLI flags must always use kebab-case (e.g., `--auto-connect`), never camelCase [AGENTS.md:13-15]().
*   **Documentation Synchronization**: Feature additions require synchronized updates across five locations: `cli/src/output.rs`, `README.md`, `skill-data/core/SKILL.md`, `docs/content/docs/`, and source doc comments [AGENTS.md:20-27]().
*   **CLI/MCP Parity**: Any changes to CLI commands, flags, or behaviors must be reflected in the Model Context Protocol server implementation (`cli/src/mcp.rs`) [AGENTS.md:30-33]().
*   **Dashboard UI**: Avoid native browser dialogs (`alert`, `confirm`, `prompt`) in `packages/dashboard/`; use shadcn/ui components instead [AGENTS.md:40-42](). File names must follow param-case (kebab-case) [AGENTS.md:42-44]().

**Sources:** [AGENTS.md:1-115]()

---

# Page: Testing, Benchmarks and Evals

# Testing, Benchmarks and Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/native/parity_tests.rs](cli/src/native/parity_tests.rs)
- [cli/src/native/test_fixtures/webmcp_context_probe.html](cli/src/native/test_fixtures/webmcp_context_probe.html)
- [cli/src/test_utils.rs](cli/src/test_utils.rs)
- [cli/tests/dashboard_cli.rs](cli/tests/dashboard_cli.rs)
- [evals/.gitignore](evals/.gitignore)
- [evals/README.md](evals/README.md)
- [evals/cases/context-footprint.ts](evals/cases/context-footprint.ts)
- [evals/context-footprint.ts](evals/context-footprint.ts)
- [evals/lib/codex.ts](evals/lib/codex.ts)
- [evals/lib/reporter.ts](evals/lib/reporter.ts)
- [evals/lib/types.ts](evals/lib/types.ts)
- [evals/package.json](evals/package.json)
- [evals/run.ts](evals/run.ts)

</details>



This page documents the testing infrastructure, performance benchmarking suite, and LLM-based evaluation framework for `agent-browser`. The codebase employs a multi-layered testing strategy encompassing Rust unit and integration tests, parity validation across action interfaces, standalone dashboard lifecycle tests, and Bun-powered agent skill evaluations.

## Testing Infrastructure Overview

The testing environment spans Rust backend tests (`cli/src/`), CLI integration tests (`cli/tests/`), and TypeScript/Bun evaluation suites (`evals/`).

| Test Suite | Location | Technology | Purpose |
|:---|:---|:---|:---|
| **Native E2E** | `cli/src/native/e2e_tests.rs` | Rust (`tokio::test`) | Full command pipeline validation with real browser engines. |
| **Parity Tests** | `cli/src/native/parity_tests.rs` | Rust | Ensuring action handling and schema compliance across 190+ actions. |
| **Test Utilities** | `cli/src/test_utils.rs` | Rust | RAII environment variable isolation (`EnvGuard`) and mutex locking (`ENV_MUTEX`). |
| **Dashboard CLI Tests** | `cli/tests/dashboard_cli.rs` | Rust (`std::process`) | Integration tests verifying standalone dashboard server lifecycle and IPv6 binding. |
| **Skills Evals** | `evals/` | Bun / TS | LLM-based evaluation of skill loading, selection, and command usage. |
| **Context Footprint**| `evals/context-footprint.ts`| Bun / TS | Deterministic measurement of context bytes/tokens for CLI vs MCP surfaces. |

Sources: [cli/src/native/parity_tests.rs:1-6](), [cli/src/test_utils.rs:1-12](), [cli/tests/dashboard_cli.rs:1-10](), [evals/README.md:1-20]()

## Native Parity and E2E Testing Pipeline

The native test suites validate the command dispatch pipeline and verify that all documented protocol actions map correctly without returning "Not yet implemented".

### Parity Test Architecture
The parity test suite [cli/src/native/parity_tests.rs:1-7]() iterates through over 190 documented actions [cli/src/native/parity_tests.rs:45-196]() using `minimal_command` payloads [cli/src/native/parity_tests.rs:198-247](). To ensure isolated credential handling without mutating global host state, test execution employs `TestKeyGuard` [cli/src/native/parity_tests.rs:14-32]() which locks `AUTH_TEST_MUTEX` and configures a dummy `AGENT_BROWSER_ENCRYPTION_KEY` [cli/src/native/parity_tests.rs:21-31](), restoring the original state on drop [cli/src/native/parity_tests.rs:34-42]().

Title: Parity Testing Execution and Guard Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TestDef["Parity Action Verification"]
        KeyIsolation["Secure Credential Testing"]
    end

    subgraph "CodeEntitySpace"
        ActionsList["DOCUMENTED_ACTIONS (cli/src/native/parity_tests.rs:45-196)"]
        MinCmd["minimal_command (cli/src/native/parity_tests.rs:198-247)"]
        ExecCmd["execute_command (cli/src/native/actions.rs:10)"]
        Guard["TestKeyGuard (cli/src/native/parity_tests.rs:14-32)"]
        Mutex["AUTH_TEST_MUTEX"]
    end

    TestDef --> ActionsList
    ActionsList --> MinCmd
    MinCmd --> ExecCmd
    KeyIsolation --> Guard
    Guard --> Mutex
```
Sources: [cli/src/native/parity_tests.rs:1-196](), [cli/src/native/parity_tests.rs:198-247](), [cli/src/native/parity_tests.rs:14-42]()

### Environment Isolation (`EnvGuard`)
For Rust unit and integration tests requiring environment variable modification, `cli/src/test_utils.rs` provides `EnvGuard` [cli/src/test_utils.rs:7-11]() and `ENV_MUTEX` [cli/src/test_utils.rs:3-5](). `EnvGuard::new` locks the global mutex and snapshots existing variables [cli/src/test_utils.rs:14-23](), enforcing debug assertions on `set` [cli/src/test_utils.rs:25-31]() and `remove` [cli/src/test_utils.rs:33-40]() before restoring state in its `Drop` implementation [cli/src/test_utils.rs:42-51]().

Sources: [cli/src/test_utils.rs:1-51]()

## CLI Integration Tests (`cli/tests/`)

Integration suites such as `cli/tests/dashboard_cli.rs` test CLI binary execution (`agent-browser dashboard start`) and server behavior under realistic process lifecycles.

*   **Process Spawning**: Tests spawn the compiled binary (`CARGO_BIN_EXE_agent-browser`) with custom environment variables like `AGENT_BROWSER_SOCKET_DIR` [cli/tests/dashboard_cli.rs:71-95](), [cli/tests/dashboard_cli.rs:101-108]().
*   **RAII Cleanup**: `DashboardCleanup` and `RunningDashboard` structs ensure subprocesses and config files are properly terminated and deleted on test completion [cli/tests/dashboard_cli.rs:16-31]().
*   **Network Resilience**: Tests verify IPv6 loopback binding fallback [cli/tests/dashboard_cli.rs:171-196]() and MCP-style argument parsing [cli/tests/dashboard_cli.rs:121-170]().

Sources: [cli/tests/dashboard_cli.rs:1-209]()

## LLM-Based Skill Evaluations (`evals/`)

The `evals/` framework assesses AI agent skill usage via Bun [evals/package.json:1-17](), verifying that models correctly load skills via `agent-browser skills get` before executing automation tasks [evals/README.md:1-4]().

### Evaluation Framework Architecture
The evaluation suite runs test cases defined across multiple categories (`skill-loading`, `skill-selection`, `command-usage`, `context-footprint`) [evals/lib/types.ts:1-5]() using providers like `claude` and `codex` [evals/lib/types.ts:6]() routed through the Vercel AI Gateway [evals/README.md:13-17]().

Title: LLM Evaluation and Context Footprint Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["Agent Prompt & Skill Context"]
        LLMJudge["LLM Quality Scoring (1-5)"]
    end

    subgraph "CodeEntitySpace"
        RunScript["run.ts:main()"]
        Provider["codexProvider / getProvider (evals/lib/providers.ts)"]
        EvalEval["evaluate() (evals/lib/judge.ts)"]
        Reporter["printResult / computeSummary (evals/lib/reporter.ts)"]
        Footprint["context-footprint.ts:main()"]
    end

    UserPrompt --> RunScript
    RunScript --> Provider
    Provider --> EvalEval
    EvalEval --> Reporter
    UserPrompt --> Footprint
```
Sources: [evals/run.ts:93-151](), [evals/lib/types.ts:1-82](), [evals/context-footprint.ts:138-226]()

### Context Footprint Measurement (`context-footprint.ts`)
The script `evals/context-footprint.ts` measures the exact token and byte footprint across CLI and MCP surfaces [evals/context-footprint.ts:1-226](). It invokes `agent-browser` via `runAgentBrowser` [evals/context-footprint.ts:41-60]() and runs MCP requests via `mcpRequest` [evals/context-footprint.ts:62-95](), paginating through `tools/list` results [evals/context-footprint.ts:97-120](). It computes approximate tokens as `Math.ceil(text.length / 4)` [evals/context-footprint.ts:27-29]() and outputs structured JSON reports.

Sources: [evals/context-footprint.ts:1-226](), [evals/README.md:90-95]()

## Benchmarks and Performance Suite

Performance benchmarks evaluate the resource efficiency of the native Rust daemon against legacy Node.js implementations within Vercel Sandbox microVM environments.

*   **Memory Efficiency**: The native Rust architecture targets ~7MB RSS memory usage, minimizing overhead in high-density container deployments.
*   **Codex Integration Testing**: Provider integrations [evals/lib/codex.ts:1-212]() configure isolated config directories (`~/.codex/config.toml`) [evals/lib/codex.ts:42-65]() to execute model commands with `AI_GATEWAY_API_KEY` authentication [evals/lib/codex.ts:67-79]().

Sources: [evals/lib/codex.ts:1-212](), [evals/README.md:1-151]()

---

# Page: Examples and Integrations

# Examples and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/environments/.gitignore](examples/environments/.gitignore)
- [examples/environments/README.md](examples/environments/README.md)
- [examples/environments/app/page.tsx](examples/environments/app/page.tsx)
- [examples/environments/next.config.ts](examples/environments/next.config.ts)
- [examples/eve/README.md](examples/eve/README.md)
- [examples/sandbox/README.md](examples/sandbox/README.md)
- [packages/@agent-browser/sandbox/src/shared.ts](packages/@agent-browser/sandbox/src/shared.ts)
- [packages/@agent-browser/sandbox/test/vercel.test.mjs](packages/@agent-browser/sandbox/test/vercel.test.mjs)

</details>



The purpose of this page is to document the `examples/` directory and integration patterns within the `agent-browser` repository. This includes the `@agent-browser/sandbox` helper package, the `examples/environments/` Next.js demo leveraging Vercel Sandbox and Server-Sent Events (SSE) streaming, the `examples/eve/` agent chat application, and performance optimization patterns such as sandbox snapshots.

Sources: [examples/environments/README.md:1-46](), [examples/eve/README.md:1-25]()

---

## 1. Sandbox Integration Helpers (`@agent-browser/sandbox`)

The `@agent-browser/sandbox` package provides TypeScript utilities designed to manage and execute `agent-browser` commands within ephemeral Vercel Sandbox microVMs. It handles argument construction, shell command sanitization, and command execution results.

### Core Modules and Functions

*   `withAgentBrowserSandbox`: Manages the end-to-end lifecycle of a sandbox instance, guaranteeing cleanup [packages/@agent-browser/sandbox/test/vercel.test.mjs:167-189]().
*   `runAgentBrowserCommand`: Executes an `agent-browser` command in a sandbox, automatically appending JSON output formatting and managing arguments [packages/@agent-browser/sandbox/test/vercel.test.mjs:46-63](), [packages/@agent-browser/sandbox/src/shared.ts:73-86]().
*   `buildAgentBrowserArgv`: Constructs argument vectors, ensuring flags like `--json` and `--session` are correctly populated [packages/@agent-browser/sandbox/src/shared.ts:73-86]().
*   `buildShellCommand`: Safely wraps binary paths, environment variables, and shell arguments using `quoteShellArg` [packages/@agent-browser/sandbox/src/shared.ts:88-94]().

**Diagram: Natural Language Space to Code Entity Space - Sandbox Command Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RunAgentBrowserCommand"] --> B["BuildArgumentVector"]
        B --> C["ExecuteInEphemeralMicroVM"]
    end

    subgraph "CodeEntitySpace"
        D["runAgentBrowserCommand [packages/@agent-browser/sandbox/test/vercel.test.mjs:55]"] --> E["buildAgentBrowserArgv [packages/@agent-browser/sandbox/src/shared.ts:73]"]
        E --> F["buildShellCommand [packages/@agent-browser/sandbox/src/shared.ts:88]"]
        F --> G["AgentBrowserCommandError [packages/@agent-browser/sandbox/src/shared.ts:44]"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: [packages/@agent-browser/sandbox/src/shared.ts:44-119](), [packages/@agent-browser/sandbox/test/vercel.test.mjs:46-63]()

---

## 2. Demo Application: `examples/environments`

The `examples/environments` project is a Next.js application that demonstrates real-time remote browser automation using Vercel Sandbox with streaming progress feedback via Server-Sent Events (SSE) [examples/environments/README.md:1-10]().

### Architecture and Data Flow

The client interface communicates with a Next.js API route, which in turn spins up a Vercel Sandbox running `agent-browser` and Chromium [examples/environments/README.md:5-9]().

**Diagram: Natural Language Space to Code Entity Space - SSE Streaming Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI["ClientBrowserUI"] -->|HTTP POST| ServerRoute["StreamingApiRoute"]
        ServerRoute -->|Execute| SandboxVM["VercelSandboxVM"]
        SandboxVM -->|Stream Events| UI
    end

    subgraph "CodeEntitySpace"
        UIEntity["HomeComponent [examples/environments/app/page.tsx:1]"] -->|Fetch| RouteEntity["BrowseRoute [examples/environments/app/api/browse/route.ts]"]
        RouteEntity -->|Invoke| StreamFn["streamBrowse [examples/environments/app/page.tsx:176]"]
        StreamFn -->|StepInfo / BrowseResult| StateUI["StepIndicator [examples/environments/app/page.tsx:118]"]
    end

    UI -.-> UIEntity
    ServerRoute -.-> RouteEntity
    SandboxVM -.-> StreamFn
```
Sources: [examples/environments/app/page.tsx:1-217]()

### Progress Streaming Implementation

The frontend consumes the SSE stream via `streamBrowse()`, parsing incoming `event: step` and `event: result` payloads to provide immediate visual feedback on actions like sandbox creation, browser startup, and accessibility snapshot generation [examples/environments/app/page.tsx:176-217]().

Sources: [examples/environments/app/page.tsx:176-217]()

---

## 3. Agent Framework Integration: `examples/eve`

The `examples/eve` directory provides an agent chat scaffold based on `eve init --channel-web-nextjs` [examples/eve/README.md:1-7](). 

### Key Integration Mechanics

*   **Extension Mounting**: The agent mounts the `@agent-browser/eve` extension, exposing approximately 20 browser tools under the `browser__*` namespace (e.g., `browser__navigate`, `browser__snapshot`, `browser__click`) [examples/eve/README.md:1-5]().
*   **Sandbox Bootstrap**: The `agent/sandbox.ts` file pre-installs Chromium system dependencies, `agent-browser`, and Chrome binaries into the sandbox template, avoiding cold-start latency on initial tool invocations [examples/eve/README.md:5-7]().

Sources: [examples/eve/README.md:1-25]()

---

## 4. Implementation Patterns and Performance

### Performance Optimization: Sandbox Snapshots
Fresh sandboxes typically incur a ~30-second penalty to install system dependencies, `agent-browser`, and Chromium [examples/environments/README.md:21-25](). To mitigate this, the integration supports **Sandbox Snapshots**:
*   A helper script (`scripts/create-snapshot.ts`) provisions a fully loaded container image once [examples/environments/README.md:25-30]().
*   The resulting snapshot ID (`AGENT_BROWSER_SNAPSHOT_ID`) is injected into environment configurations to enable sub-second sandbox boot times [examples/environments/README.md:31-38]().

### Configuration and Security
The example apps rely on environment variables (such as `VERCEL_TOKEN`, `VERCEL_TEAM_ID`, and `VERCEL_PROJECT_ID`) for local SDK authentication, alongside URL restriction lists (`ALLOWED_URLS`) to control navigation scopes [examples/environments/README.md:11-20]().

Sources: [examples/environments/README.md:21-46](), [examples/environments/.gitignore:1-8]()

---

# Page: SDK Packages (@agent-browser/sandbox and eve)

# SDK Packages (@agent-browser/sandbox and eve)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/@agent-browser/eve/README.md](packages/@agent-browser/eve/README.md)
- [packages/@agent-browser/eve/extension/extension.ts](packages/@agent-browser/eve/extension/extension.ts)
- [packages/@agent-browser/eve/extension/lib/browser.ts](packages/@agent-browser/eve/extension/lib/browser.ts)
- [packages/@agent-browser/eve/extension/tools/find.ts](packages/@agent-browser/eve/extension/tools/find.ts)
- [packages/@agent-browser/eve/package.json](packages/@agent-browser/eve/package.json)
- [packages/@agent-browser/eve/test/extension.test.mjs](packages/@agent-browser/eve/test/extension.test.mjs)
- [packages/@agent-browser/sandbox/README.md](packages/@agent-browser/sandbox/README.md)
- [packages/@agent-browser/sandbox/package.json](packages/@agent-browser/sandbox/package.json)
- [packages/@agent-browser/sandbox/src/version.ts](packages/@agent-browser/sandbox/src/version.ts)

</details>



This page documents the publishable npm packages `@agent-browser/sandbox` and `@agent-browser/eve`. These packages provide infrastructure helpers for running `agent-browser` inside isolated runtime sandboxes (such as Vercel Sandbox) and wiring up a complete set of browser automation tools for AI agents built on the `eve` framework.

---

## 1. The `@agent-browser/sandbox` Package

The `@agent-browser/sandbox` package provides low-level helper utilities for installing and executing `agent-browser` commands within sandbox runtimes. It operates independently of any specific agent framework model tools, serving as a clean abstraction layer for application route handlers, jobs, or custom runtimes.

### Key Modules and Functions

* **Version Pinning**: Defines the library and default target version of the CLI tool [packages/@agent-browser/sandbox/src/version.ts:1-1]().
* **Sandbox Runtimes**: Exposes Vercel Sandbox integrations (`runAgentBrowserCommand`, `withAgentBrowserSandbox`) which manage sandbox provisioning, Chromium system dependency installation, and CLI command execution [packages/@agent-browser/sandbox/README.md:21-35]().

```
+-------------------------------------------------------------+
|               Consuming Application / Job                   |
+-------------------------------------------------------------+
                               |
                               v invokes
+-------------------------------------------------------------+
|    withAgentBrowserSandbox (@agent-browser/sandbox/vercel)   |
+-------------------------------------------------------------+
                               |
                               v provisions & executes
+-------------------------------------------------------------+
|       Vercel Sandbox Runtime (Chromium + agent-browser)      |
+-------------------------------------------------------------+
```
*Sources: `packages/@agent-browser/sandbox/README.md`*

Sources: `packages/@agent-browser/sandbox/package.json:1-57`, `packages/@agent-browser/sandbox/src/version.ts:1-1`, `packages/@agent-browser/sandbox/README.md:1-46`

---

## 2. The `@agent-browser/eve` Package

The `@agent-browser/eve` package integrates `agent-browser` with the `eve` agent framework (`eve`), mounting roughly 20 namespaced browser automation tools directly into an agent's runtime context [packages/@agent-browser/eve/README.md:3-5]().

### Extension Configuration and Schema

The extension configuration is defined using `eve`'s `defineExtension` utility with a Zod schema validating parameters such as `allowedDomains`, `autoInstall`, `binary`, `caCert`, `contentBoundaries`, `installBrowser`, and session management options [packages/@agent-browser/eve/extension/extension.ts:1-35]().

```
+-----------------------------------------------------------------+
|                eve Agent Runtime Context (`ctx`)                |
+-----------------------------------------------------------------+
                               |
                               v calls execute() in tool (e.g. find.ts)
+-----------------------------------------------------------------+
|           runBrowser() [packages/@agent-browser/eve/.../browser.ts:61-92] |
+-----------------------------------------------------------------+
       |                                           |
       v checks sandbox                            v probes / installs binary
+----------------------------+             +----------------------+
| requireSandbox()           |             | ensureInstalled()    |
+----------------------------+             +----------------------+
       |                                           |
       +-------------------+-----------------------+
                           |
                           v builds and runs shell command via sandbox.run()
+-----------------------------------------------------------------+
|   Sandbox Container (Executes `agent-browser --session ...`)    |
+-----------------------------------------------------------------+
```
*Sources: `packages/@agent-browser/eve/extension/lib/browser.ts:61-102`, `packages/@agent-browser/eve/extension/tools/find.ts:27-36`*

### Tool Execution Pipeline

When an agent invokes a browser tool (such as `find` or `navigate`), execution passes through the `runBrowser` helper [packages/@agent-browser/eve/extension/lib/browser.ts:61-92]():

1. **Sandbox Acquisition**: `requireSandbox` validates that a valid sandbox session is active in the execution context [packages/@agent-browser/eve/extension/lib/browser.ts:94-102]().
2. **Binary Probe and Installation**: `ensureInstalled` checks if the `agent-browser` binary is present using a shell probe (`command -v`) [packages/@agent-browser/eve/extension/lib/browser.ts:104-139](). If missing and `autoInstall` is enabled, it automatically installs the CLI and Chromium dependencies.
3. **Safety and Config Argument Injection**: `configArgs` maps extension settings (like `allowedDomains`, `caCert`, `proxy`, `maxOutputChars`) into command-line flags [packages/@agent-browser/eve/extension/lib/browser.ts:141-168]().
4. **Command Dispatch**: The generated command string is executed inside the sandbox environment via `sandbox.run()` with a strict deadline timeout (`SANDBOX_DEADLINE_MS = 180_000`) [packages/@agent-browser/eve/extension/lib/browser.ts:32-76]().
5. **Envelope Parsing**: Output is parsed from the JSON envelope. Success flags and exit codes are verified, throwing `AgentBrowserCommandError` or descriptive runtime errors on failure [packages/@agent-browser/eve/extension/lib/browser.ts:77-92]().

Sources: `packages/@agent-browser/eve/package.json:1-73`, `packages/@agent-browser/eve/extension/extension.ts:1-35`, `packages/@agent-browser/eve/extension/lib/browser.ts:1-169`, `packages/@agent-browser/eve/extension/tools/find.ts:1-37`, `packages/@agent-browser/eve/README.md:1-146`

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components.json](docs/components.json)
- [docs/mdx-components.tsx](docs/mdx-components.tsx)
- [docs/next.config.mjs](docs/next.config.mjs)
- [docs/package.json](docs/package.json)
- [docs/public/Geist-Regular.ttf](docs/public/Geist-Regular.ttf)
- [docs/public/GeistPixel-Square.ttf](docs/public/GeistPixel-Square.ttf)
- [docs/src/app/api/docs-chat/route.ts](docs/src/app/api/docs-chat/route.ts)
- [docs/src/app/api/docs-markdown/route.ts](docs/src/app/api/docs-markdown/route.ts)
- [docs/src/app/api/search/route.ts](docs/src/app/api/search/route.ts)
- [docs/src/app/globals.css](docs/src/app/globals.css)
- [docs/src/app/layout.tsx](docs/src/app/layout.tsx)
- [docs/src/app/og/[...slug]/route.tsx](docs/src/app/og/[...slug]/route.tsx)
- [docs/src/app/og/og-image.tsx](docs/src/app/og/og-image.tsx)
- [docs/src/components/code-block.tsx](docs/src/components/code-block.tsx)
- [docs/src/components/copy-page-button.tsx](docs/src/components/copy-page-button.tsx)
- [docs/src/components/docs-chat.tsx](docs/src/components/docs-chat.tsx)
- [docs/src/components/docs-mobile-nav.tsx](docs/src/components/docs-mobile-nav.tsx)
- [docs/src/components/docs-sidebar.tsx](docs/src/components/docs-sidebar.tsx)
- [docs/src/components/header.tsx](docs/src/components/header.tsx)
- [docs/src/components/search.tsx](docs/src/components/search.tsx)
- [docs/src/components/theme-toggle.tsx](docs/src/components/theme-toggle.tsx)
- [docs/src/components/ui/dialog.tsx](docs/src/components/ui/dialog.tsx)
- [docs/src/components/ui/sheet.tsx](docs/src/components/ui/sheet.tsx)
- [docs/src/lib/docs-navigation.ts](docs/src/lib/docs-navigation.ts)
- [docs/src/lib/github.ts](docs/src/lib/github.ts)
- [docs/src/lib/mdx-to-markdown.ts](docs/src/lib/mdx-to-markdown.ts)
- [docs/src/lib/page-titles.ts](docs/src/lib/page-titles.ts)
- [docs/src/lib/search-index.ts](docs/src/lib/search-index.ts)
- [docs/src/lib/utils.ts](docs/src/lib/utils.ts)
- [docs/tests/README.md](docs/tests/README.md)
- [docs/tests/docs-baseline.test.mjs](docs/tests/docs-baseline.test.mjs)
- [docs/tests/docs-routes.test.mjs](docs/tests/docs-routes.test.mjs)
- [docs/tests/helpers.mjs](docs/tests/helpers.mjs)

</details>



## Purpose and Scope

This page documents the internal architecture, content pipelines, APIs, UI components, and automated testing suites of the `docs/` Next.js site (`https://agent-browser.dev`). Built using Next.js, Fumadocs (`fumadocs-core`, `fumadocs-mdx`), Tailwind CSS v4, and the Vercel Geist design system, the documentation site hosts guides, reference materials, and an interactive AI documentation assistant powered by the Vercel AI SDK.

Sources: [docs/package.json:1-57](), [docs/src/app/layout.tsx:1-40]()

---

## 1. Architecture & Navigation Pipeline

The site relies on a static and dynamic content pipeline driven by Fumadocs MDX. Markdown and MDX files under `content/docs/` are compiled during build and postinstall steps via `fumadocs-mdx`.

Navigation structures and page titles are managed through centralized TypeScript configurations:
- **Navigation Tree**: Defined in [docs/src/lib/docs-navigation.ts:11-82](), exporting `navigation` as an array of `NavSection` items categorized into sections (Introduction, Reference, Features, Providers, Engines, and Changelog), alongside `allDocsPages` flattened via `navigation.flatMap` [docs/src/lib/docs-navigation.ts:84-86]().
- **Page Titles**: Mapped in [docs/src/lib/page-titles.ts:1-41]() via the `PAGE_TITLES` record, exposing `getPageTitle(slug)` for metadata and header resolution [docs/src/lib/page-titles.ts:43-45]().

```mermaid
graph TD
    A["MDX Source Files"] -->| "fumadocs-mdx" | B["Compiled Page Routes"]
    C["docs/src/lib/docs-navigation.ts"] -->| "navigation" | D["Sidebar & Navbar UI"]
    E["docs/src/lib/page-titles.ts"] -->| "PAGE_TITLES" | F["Metadata & Title Resolution"]
    B --> G["Next.js App Router"]
    D --> G
    F --> G

    subgraph "Navigation Space"
        C
        E
    end
    subgraph "Code Entity Space"
        A
        B
        G
    end
```

Sources: [docs/src/lib/docs-navigation.ts:1-86](), [docs/src/lib/page-titles.ts:1-45](), [docs/package.json:11-13]()

---

## 2. Search Index and Markdown Endpoints

The documentation portal exposes both modern Fumadocs search integration and legacy compatibility endpoints to support external consumers, CLI agents, and scraping scripts.

- **Markdown Endpoints**: Supports fetching raw Markdown content via `/api/docs-md` and legacy `/api/docs-markdown?path=...` routes. The legacy adapter returns bare, trimmed output from the original converter without YAML frontmatter, as defined in compatibility contracts [docs/tests/README.md:70-74]().
- **Search Integration**: Integrated via `fumadocs-core` search index providers, indexing headings, code blocks, and prose paragraphs to return ranked results.

Sources: [docs/tests/README.md:70-74](), [docs/package.json:27-28]()

---

## 3. AI Docs Chat API Route and Client Component

The site features an embedded AI assistant ("Docs Chat") that answers user queries about `agent-browser` by querying the documentation files directly using tool calls.

### API Route (`/api/docs-chat`)
The backend route [docs/src/app/api/docs-chat/route.ts:53-101]() handles incoming chat messages:
1. **Rate Limiting**: Enforces minute and daily limits using `@upstash/ratelimit` keyed by the client's forwarded IP [docs/src/app/api/docs-chat/route.ts:54-76]().
2. **Context Injection**: Loads all documentation sources via `loadAllDocsSources()` and passes them into an in-memory `bash-tool` sandbox (`createBashTool`) [docs/src/app/api/docs-chat/route.ts:30-35](), [docs/src/app/api/docs-chat/route.ts:80-83]().
3. **Model Streaming**: Invokes `streamText` using `anthropic/claude-sonnet-4.6` with ephemeral prompt caching headers and a maximum step count of 5 [docs/src/app/api/docs-chat/route.ts:10-15](), [docs/src/app/api/docs-chat/route.ts:85-98]().

### Client Component (`DocsChat`)
The client wrapper [docs/src/components/docs-chat.tsx:143-176]() utilizes `@ai-sdk/react` (`useChat`) and `Streamdown` for Markdown message rendering. It persists open states and panel widths to browser cookies (`docs-chat-open`, `docs-chat-width`), renders custom tool execution badges via `ToolCallDisplay` for `readFile` and `bash` operations, and supports desktop resizing [docs/src/components/docs-chat.tsx:45-133]() [docs/src/components/docs-chat.tsx:179-183]().

```mermaid
graph TD
    A["Client Input UI docs-chat.tsx"] -->| "POST /api/docs-chat" | B["Rate Limiter route.ts"]
    B -->| "IP Check Passed" | C["loadAllDocsSources()"]
    C -->| "Files Map" | D["createBashTool()"]
    D -->| "Tools: bash, readFile" | E["streamText (Claude Sonnet)"]
    E -->| "UI Message Stream" | F["Streamdown Renderer docs-chat.tsx"]

    subgraph "Client Space"
        A
        F
    end
    subgraph "API Route Space"
        B
        C
        D
        E
    end
```

Sources: [docs/src/app/api/docs-chat/route.ts:1-101](), [docs/src/components/docs-chat.tsx:1-176]()

---

## 4. Open Graph (OG) Image Generation

Dynamic Open Graph and Twitter images are generated for every documentation route under the `docs/src/app/og/[...slug]/route.tsx` endpoint. 
- Metadata templates in [docs/src/app/layout.tsx:18-40]() configure default Open Graph properties, site name (`agent-browser`), preview images (`/og`), and Twitter card metadata (`summary_large_image`).
- Tests verify that all 39 documentation pages resolve correct 1200x630 OG PNG endpoints with valid signatures and metadata attributes [docs/tests/README.md:68]().

Sources: [docs/src/app/layout.tsx:1-40](), [docs/tests/README.md:68]()

---

## 5. UI Components & Layout System

The visual design is structured around the Vercel Geist design system and Tailwind CSS v4 variables:
- **Root Layout**: Configures font variables (`GeistSans`, `GeistMono`, `GeistPixelSquare`) and wraps pages in `DocsProvider`, `Navbar`, and `Footer` [docs/src/app/layout.tsx:42-83]().
- **Header**: Implements sticky positioning, Vercel triangle branding, dynamic GitHub star fetching (`getStarCount`), search trigger, and theme toggle controls [docs/src/components/header.tsx:1-86]().
- **Global Styles**: Defined in [docs/src/app/globals.css:1-35](), binding CSS variables for backgrounds (`--ds-background-100`), foregrounds, borders, and Streamdown custom code block stylings [docs/src/app/globals.css:37-124]().

Sources: [docs/src/app/layout.tsx:42-83](), [docs/src/components/header.tsx:1-86](), [docs/src/app/globals.css:1-35]()

---

## 6. Documentation Test Suite & Regression Verification

The docs package contains a rigorous regression test suite (`docs/tests/`) ensuring zero drift from pinned baseline captures (`fixtures/docs-baseline.json`).

- **Baseline Pinning**: Pinned to git commit `efee3893d9080fcacb1aa6c9a21d13fbc6021f20`, capturing 39 original MDX pages, layouts, root metadata, and converters [docs/tests/README.md:3-5]().
- **Baseline Tests (`docs-baseline.test.mjs`)**: Validates workspace pnpm version alignment, lockfile integrity, Corepack build commands in `vercel.json`, heading oracles, and markdown compilation rules [docs/tests/docs-baseline.test.mjs:1-194]().
- **Route Tests (`docs-routes.test.mjs`)**: Operates against an ephemeral `next start` server to test server-rendered prose, table cells, code examples, link resolution, Markdown representations, and HTTP header correctness [docs/tests/docs-routes.test.mjs:1-198]().

```mermaid
graph TD
    A["docs/tests/docs-baseline.test.mjs"] -->| "Validates" | B["fixtures/docs-baseline.json"]
    C["docs/tests/docs-routes.test.mjs"] -->| "Fetches Live Server" | D["Next.js Production Build"]
    E["docs/tests/helpers.mjs"] -->| "Provides Utilities" | A
    E -->| "Provides Utilities" | C
    D -->| "SSR HTML & Markdown" | C

    subgraph "Test Suite Space"
        A
        C
        E
    end
    subgraph "Verification Artifacts"
        B
        D
    end
```

Sources: [docs/tests/README.md:1-74](), [docs/tests/helpers.mjs:1-61](), [docs/tests/docs-baseline.test.mjs:1-51](), [docs/tests/docs-routes.test.mjs:1-55]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/src/native/actions.rs](cli/src/native/actions.rs)
- [cli/src/native/e2e_tests.rs](cli/src/native/e2e_tests.rs)
- [cli/src/output.rs](cli/src/output.rs)
- [skill-data/core/SKILL.md](skill-data/core/SKILL.md)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the `agent-browser` codebase. It provides a mapping between high-level concepts and the underlying Rust implementation.

## Core Domain Terms

### Session
A **Session** represents an isolated browser context. It manages its own cookies, localStorage, and browser metadata. Sessions can be ephemeral (default) or persistent.
*   **Implementation**: Managed within `DaemonState` [cli/src/native/actions.rs:18-20]().
*   **Persistent Sessions**: Triggered by the `--session` flag, which auto-saves/restores state to the local filesystem via `maybe_autosave_restore_state` [cli/src/native/e2e_tests.rs:20-21]().
*   **Data Flow**: When a command is received, the `DaemonState` identifies the active session and routes CDP commands to the appropriate `CdpClient` [cli/src/native/cdp/client.rs:19-25]().

Sources: [cli/src/native/actions.rs:18-20](), [cli/src/native/e2e_tests.rs:20-21](), [cli/src/native/cdp/client.rs:19-25]()

### Ref (Element Reference)
A **Ref** is a stable, short-form identifier (e.g., `@e1`, `@e2`) used by AI agents to interact with elements without needing complex CSS or XPath selectors.
*   **Lifecycle**: Generated during a `snapshot` command [cli/src/native/snapshot.rs:37]().
*   **Mapping**: Stored in a `RefMap` which maps the ID to a `RefEntry` containing the `backend_node_id`, role, and accessible name [cli/src/native/element.rs:28]().
*   **Stale Ref Fallback**: If a `backend_node_id` becomes stale (e.g., after a DOM mutation), the system attempts to re-resolve the element using its cached role and name via `resolve_element_object_id` [cli/src/native/actions.rs:18-37]().

Sources: [cli/src/native/snapshot.rs:37](), [cli/src/native/element.rs:28](), [cli/src/native/actions.rs:18-37]()

### Snapshot
A **Snapshot** is a serialized representation of the page's accessibility tree. It is the primary way AI agents "see" the page.
*   **Extraction**: Uses the CDP `Accessibility.getFullAXTree` command via `SnapshotOptions` [cli/src/native/snapshot.rs:37]().
*   **Filtering**: The system filters the raw tree to include only "interactive" or "content" roles to reduce LLM token usage [skill-data/core/SKILL.md:89-97]().
*   **Enhanced Metadata**: Can include bounding boxes or annotations using flags [cli/src/native/snapshot.rs:36-37]().

Sources: [cli/src/native/snapshot.rs:36-37](), [skill-data/core/SKILL.md:89-97]()

### Daemon
The **Daemon** is a long-running background process (implemented in Rust) that maintains the browser instance and manages IPC (Inter-Process Communication) via Unix sockets or TCP.
*   **Lifecycle**: Started automatically by `run_daemon` [cli/src/native/actions.rs:18-40](). It uses runtime state files in the socket directory to track liveness [cli/src/connection.rs:13-14]().
*   **State**: Held in `DaemonState`, which tracks the `BrowserManager`, `RefMap`, and active network/tracing states [cli/src/native/actions.rs:18-42]().

Sources: [cli/src/native/actions.rs:18-42](), [cli/src/connection.rs:13-14]()

### WebMCP (Experimental)
A system for discovering and invoking tools provided by the current web page directly from the agent.
*   **Implementation**: Managed via `webmcp.rs` and integrated into the `execute_command` pipeline [cli/src/native/actions.rs:47]().
*   **Discovery**: Discovers tools registered by page JavaScript, including frame-aware selection [cli/src/output.rs:161-175]().
*   **Invocation**: Commands like `webmcp_invoke` and `webmcp_result` handle the lifecycle of page-provided tools [cli/src/output.rs:176-191]().

Sources: [cli/src/native/actions.rs:47](), [cli/src/output.rs:161-191]()

---

## Technical Architecture Diagrams

### From Natural Language to Code Entities (Interaction Flow)
The following diagram bridges the gap between a user command and the internal Rust structures that handle it.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    CMD[""click @e1""]
  end

  subgraph "CLIClient"
    MAIN["main.rs"]
    PARSE["commands.rs"]
    SEND["connection.rs"]
    CLIENT_REQ["RequestStruct"]
  end

  subgraph "DaemonLayer"
    EXEC["execute_command()"]
    D_STATE["DaemonState"]
    REF_LOOKUP["RefMap"]
  end

  subgraph "BrowserControl"
    INT_DISPATCH["interaction.rs"]
    CDP_SEND["CdpClient::send_command_typed()"]
  end

  CMD --> MAIN
  MAIN --> PARSE
  PARSE --> SEND
  SEND --> CLIENT_REQ
  CLIENT_REQ -- "UnixSocket/TCP" --> EXEC
  EXEC --> D_STATE
  EXEC --> REF_LOOKUP
  REF_LOOKUP --> INT_DISPATCH
  INT_DISPATCH --> CDP_SEND
  CDP_SEND -- "WebSocket" --> BROWSER["ChromiumCDP"]
```
Sources: [cli/src/native/actions.rs:18-42](), [cli/src/connection.rs:13-14](), [cli/src/output.rs:1-35]()

### Snapshot and Ref Resolution System
This diagram shows how the system translates a visual element into a stable Reference.

```mermaid
graph TD
  subgraph "SnapshotGeneration"
    AX_TREE["AccessibilityGetFullAXTree"]
    SNAP_OPTS["SnapshotOptions"]
    GEN_REF["RefMap"]
  end

  subgraph "DataStorage"
    REF_ENTRY["RefEntry_backend_node_id_role_name"]
  end

  subgraph "ElementResolution"
    RESOLVE["resolve_element_object_id()"]
    FAST_PATH["TryBackendNodeIdViaDOMResolveNode"]
    FALLBACK["resolve_element_by_role_name()"]
  end

  AX_TREE --> SNAP_OPTS
  SNAP_OPTS --> GEN_REF
  GEN_REF --> REF_ENTRY
  REF_ENTRY --> RESOLVE
  RESOLVE --> FAST_PATH
  FAST_PATH -- "IfStaleOrError" --> FALLBACK
  FALLBACK -- "CDPQuery" --> BROWSER["Chromium"]
```
Sources: [cli/src/native/snapshot.rs:36-37](), [cli/src/native/element.rs:13-28](), [cli/src/native/actions.rs:18-42]()

---

## Glossary Table

| Term | Definition | Relevant Code |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. The primary protocol used to control Chromium. | `cli/src/native/cdp/` [cli/src/native/actions.rs:18-25]() |
| **CdpClient** | The Rust struct responsible for managing the WebSocket connection to the browser and dispatching commands. | `CdpClient` [cli/src/native/cdp/client.rs:19-25]() |
| **RefMap** | A collection of element references generated during a snapshot. | `RefMap` [cli/src/native/element.rs:28]() |
| **BackendNodeId** | An identifier provided by Chromium for a DOM node that is stable across some mutations but can become stale. | [cli/src/native/element.rs:13-28]() |
| **DomainFilter** | A security mechanism that allows/blocks navigation based on an allowlist. | `DomainFilter` [cli/src/native/network.rs:31]() |
| **ActionPolicy** | A configuration-driven system that determines if a specific action (like `click`) is permitted or requires confirmation. | `ActionPolicy` [cli/src/native/policy.rs:32]() |
| **HarEntry** | Metadata for a single network request/response, used to export HAR 1.2 files. | `HarEntry` [cli/src/native/actions.rs:86-117]() |
| **StreamServer** | A WebSocket server within the daemon that streams screencasts and browser events to the dashboard. | `StreamServer` [cli/src/native/stream.rs:40-41]() |
| **Boundary Nonce** | A CSPRNG-generated token used to wrap untrusted page content in CLI output to prevent LLM prompt injection. | `get_boundary_nonce` [cli/src/output.rs:11-17]() |
| **ChromeProcess** | Wrapper for the spawned Chromium child process, managing its lifecycle and process group. | `ChromeProcess` [cli/src/native/cdp/chrome.rs:18-25]() |
| **WaitUntil** | Strategy for determining when a page navigation is complete (e.g., `Load`, `NetworkIdle`). | `WaitUntil` [cli/src/native/actions.rs:18-58]() |
| **TabRef** | A reference to a browser tab, either by stable ID (e.g., `t1`) or user-assigned label. | `tab_binding` [cli/src/native/tab_binding.rs:1]() |
| **LaunchOptions** | Configuration struct for browser startup parameters (headless, proxy, user-data-dir, etc.). | `LaunchOptions` [cli/src/native/cdp/chrome.rs:19]() |
| **Auth Vault** | AES-256-GCM encrypted storage for user credentials, used by `auth_login`. | `auth` [cli/src/native/auth.rs:16-20]() |
| **Skill** | A packaged set of instructions and metadata (YAML + Markdown) that teaches an AI agent how to perform specific tasks. | `SKILL.md` [skill-data/core/SKILL.md:1-5]() |

Sources: [cli/src/native/actions.rs:18-117](), [cli/src/native/element.rs:13-28](), [cli/src/output.rs:11-17](), [skill-data/core/SKILL.md:1-5]()

## Abbreviation Key
*   **AX**: Accessibility (as in AXTree).
*   **CDP**: Chrome DevTools Protocol.
*   **IPC**: Inter-Process Communication.
*   **SPA**: Single Page Application (relevant for navigation and wait strategies) [cli/src/native/actions.rs:49-58]().
*   **CSPRNG**: Cryptographically Secure Pseudo-Random Number Generator (used for output boundaries) [cli/src/output.rs:11-17]().
*   **HAR**: HTTP Archive format, used for network recording [cli/src/native/actions.rs:86-117]().

Sources: [cli/src/native/actions.rs:49-117](), [cli/src/output.rs:11-17]()