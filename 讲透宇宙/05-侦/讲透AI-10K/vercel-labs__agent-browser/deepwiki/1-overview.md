<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-browser · page 1 Overview · fetched 2026-11-19 -->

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

