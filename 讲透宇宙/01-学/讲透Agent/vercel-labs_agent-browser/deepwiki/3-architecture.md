<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-browser · page 3 Architecture · fetched 2026-11-13 -->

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

