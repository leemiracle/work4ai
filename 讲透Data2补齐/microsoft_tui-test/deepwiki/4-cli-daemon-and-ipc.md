<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · page 4 CLI Daemon and IPC · fetched 2026-11-22 -->

# CLI Daemon and IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/Cargo.toml](crates/tui-test-cli/Cargo.toml)
- [crates/tui-test-cli/src/cli.rs](crates/tui-test-cli/src/cli.rs)
- [crates/tui-test-cli/src/main.rs](crates/tui-test-cli/src/main.rs)

</details>



Overview of the `tui-test-cli` daemon architecture: per-session background daemons, detached spawning, local socket IPC and the request/response protocol. Links to child pages.

For details, see the child pages:
- [Daemon Process Management](#4.1) — Document `daemon.rs`: lazy/detached spawning, file locking, PID and socket/log paths, idle shutdown and cleanup.
- [IPC Protocol](#4.2) — Document `protocol.rs`: the serialized request/response types, error kinds, socket naming conventions and cross-platform transport differences.
- [Monitor, ANSI and Console Input](#4.3) — Document the interactive monitor live view, ANSI rendering helpers, console input handling and `agent_context` generation inside the CLI crate.

## Architecture Overview

The `tui-test` CLI and per-session background daemon manage the execution, monitoring, and IPC communication for terminal testing. Commands issued via the CLI (`crates/tui-test-cli/src/main.rs`) can run locally or connect over local socket IPC to a long-lived background daemon process [`crates/tui-test-cli/src/main.rs:166-216`]().

The following diagram illustrates how the CLI communicates with the background daemon and how it relates to core code structures.

### CLI to Daemon IPC Flow
```mermaid
graph TD
    subgraph "Client Space"
        CLI["Cli [crates/tui-test-cli/src/cli.rs:141]"]
        RUN["run_remote() [crates/tui-test-cli/src/main.rs:166]"]
        CONNECT["connect_to_daemon() [crates/tui-test-cli/src/main.rs:191]"]
    end

    subgraph "IPC & Protocol"
        SOCKET["Socket Name [crates/tui-test-cli/src/config.rs]"]
        IPC["ipc::exchange() [crates/tui-test-cli/src/ipc.rs]"]
        PROTO["Request / Response [crates/tui-test-cli/src/protocol.rs]"]
    end

    subgraph "Daemon Process"
        DAEMON["daemon::run() [crates/tui-test-cli/src/daemon.rs]"]
    end

    CLI --> RUN
    RUN --> CONNECT
    CONNECT --> SOCKET
    CONNECT --> IPC
    IPC --> PROTO
    IPC <--> DAEMON
```
Sources: [crates/tui-test-cli/src/main.rs:141-216](), [crates/tui-test-cli/src/cli.rs:141-178]()

## Core Subsystems

### 1. Daemon Process Management
The daemon handles lazy and detached spawning, file locking, tracking via PID files, socket and log path resolution under platform configuration directories, and idle shutdown and cleanup logic. 

For details, see [Daemon Process Management](#4.1).

Sources: [crates/tui-test-cli/src/main.rs:75-81](), [crates/tui-test-cli/src/daemon.rs:1-50]()

### 2. IPC Protocol
IPC communication relies on serialized request and response types, error definitions, platform-specific socket naming conventions, and transport mechanisms bridging Unix domain sockets and Windows named pipes.

For details, see [IPC Protocol](#4.2).

Sources: [crates/tui-test-cli/src/ipc.rs:1-50](), [crates/tui-test-cli/src/protocol.rs:1-50]()

### 3. Monitor, ANSI and Console Input
The CLI crate also hosts interactive live viewing capabilities via the monitor subsystem, ANSI rendering helpers, platform-specific console input handling (`console_input.rs` on Windows), and agent context self-documentation generators (`agent_context.rs`, `skill.rs`).

For details, see [Monitor, ANSI and Console Input](#4.3).

Sources: [crates/tui-test-cli/src/main.rs:1-12](), [crates/tui-test-cli/src/monitor.rs:1-30]()

---

