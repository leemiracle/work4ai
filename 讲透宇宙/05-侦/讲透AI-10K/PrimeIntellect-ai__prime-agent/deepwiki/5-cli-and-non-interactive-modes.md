<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · page 5 CLI and Non-Interactive Modes · fetched 2026-11-19 -->

# CLI and Non-Interactive Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [crates/pa-cli/src/command_registry.rs](crates/pa-cli/src/command_registry.rs)
- [crates/pa-cli/src/installer_update.rs](crates/pa-cli/src/installer_update.rs)
- [crates/pa-cli/src/interactive_mode.rs](crates/pa-cli/src/interactive_mode.rs)
- [crates/pa-cli/src/interactive_mode/onboarding.rs](crates/pa-cli/src/interactive_mode/onboarding.rs)
- [crates/pa-cli/src/interactive_mode/tests.rs](crates/pa-cli/src/interactive_mode/tests.rs)
- [crates/pa-cli/src/public_command.rs](crates/pa-cli/src/public_command.rs)
- [crates/pa-cli/tests/installer_update_e2e.rs](crates/pa-cli/tests/installer_update_e2e.rs)
- [crates/pa-core/src/platform/shell.rs](crates/pa-core/src/platform/shell.rs)
- [crates/pa-core/src/update/installer.rs](crates/pa-core/src/update/installer.rs)
- [crates/pa-daemon/tests/startup_no_auto_resume_e2e.rs](crates/pa-daemon/tests/startup_no_auto_resume_e2e.rs)
- [crates/pa-daemon/tests/supervisor_e2e/create.rs](crates/pa-daemon/tests/supervisor_e2e/create.rs)
- [crates/pa-daemon/tests/supervisor_e2e/main.rs](crates/pa-daemon/tests/supervisor_e2e/main.rs)
- [crates/pa-tui/src/agents_view/delete.rs](crates/pa-tui/src/agents_view/delete.rs)
- [crates/pa-tui/src/agents_view/open_incident.rs](crates/pa-tui/src/agents_view/open_incident.rs)

</details>



This section provides a high-level overview of the `pa-cli` crate's handling of the command-line interface, argument parsing, command registry, client-daemon connection, and multiple headless or non-interactive runtime modes. These capabilities enable users to control Prime Agent via the terminal, automate tasks in scripts or pipelines, and integrate with external tools through standard protocols.

The material is scoped as a PARENT page; detailed technical information is elaborated in dedicated child pages:
- For the full command registry and daemon client connection: see [Command Registry and Daemon Client](#5.1)
- For print mode and the goal-driven runtime: see [Print Mode and Goal Runtime](#5.2)
- For ACP and RPC protocol modes with JSON-RPC transport: see [ACP and RPC Modes](#5.3)

---

## Command Registry and Argument Parsing

Prime Agent's CLI commands are systematically defined and managed via a centralized command registry in `pa-cli`. Commands are represented by `CommandSpec` structures [crates/pa-cli/src/command_registry.rs:6-44](), which include metadata such as the command path, usage strings, summaries, options, examples, and detailed descriptions. The `COMMAND_SPECS` constant [crates/pa-cli/src/command_registry.rs:48]() lists all public commands. Argument parsing is implemented in `crates/pa-cli/src/args.rs` via `Args` [crates/pa-cli/src/args.rs:133-183](), supporting custom flag combinations and diagnostics.

Global flags are recognized both before and after subcommands through rotation utilities like `rotate_global_flags_before_command` [crates/pa-cli/src/global_flags.rs:140-176]() to maintain consistent semantics. The parser handles value flags, prompt flags, and boolean switches globally across all invocations.

For details, see the complete command registry and public command routing in [Command Registry and Daemon Client](#5.1).

Sources:
- [crates/pa-cli/src/args.rs:133-183]()
- [crates/pa-cli/src/command_registry.rs:6-44]()
- [crates/pa-cli/src/command_registry.rs:48]()
- [crates/pa-cli/src/global_flags.rs:140-176]()

---

## Client-Daemon Connection

Under the hood, many CLI commands communicate with the background supervisor daemon for status queries, session management, scheduling jobs, and issuing commands like attach or shutdown. The daemon discovery system locates the running daemon's IPC socket, and clients connect to issue requests or attach interactive sessions. The `ensure_daemon_running` function [crates/pa-cli/src/interactive_mode.rs:23, 100]() is responsible for ensuring the daemon is active and accessible.

This client-daemon architecture supports asynchronous and concurrent control of agent instances, fostering responsive CLI commands that can coordinate long-running sessions without blocking UI interactions.

Sources:
- [crates/pa-cli/src/interactive_mode.rs:23, 100]()

---

## Non-Interactive and Headless Runtime Modes

`pa-cli` supports several execution modes represented by the `AppMode` enum (`Interactive`, `Print`, `Json`, `Rpc`, `Acp`, `Daemon`) [crates/pa-cli/src/mode.rs:8-16](). Runtime options are captured in `RuntimeConfig` and `RunOptions` [crates/pa-cli/src/mode.rs:69-129]().

Execution dispatch is abstracted behind the `Runtime` trait [crates/pa-cli/src/mode.rs:169-176](), allowing fallback implementations like `UnavailableRuntime` [crates/pa-cli/src/mode.rs:180-191]() or fully wired execution engines to process requests.

Sources:
- [crates/pa-cli/src/mode.rs:8-191]()

---

## Component Interaction Flow

The diagram below maps key CLI components into the flow from user input through command routing and onto runtime execution or daemon communication:

```mermaid
graph TD
    User["User CLI Input"]
    ArgParser["Args struct (args.rs:133-183)"]
    GlobalFlags["Global Flag Rotation (global_flags.rs:140-176)"]
    PublicCommandRouter["handle_public_command (public_command.rs:101)"]
    AppModeResolution["AppMode Resolution (mode.rs:22-36)"]
    RuntimeExecution["Runtime Trait (mode.rs:169-176)"]

    User --> ArgParser
    ArgParser --> GlobalFlags
    GlobalFlags --> PublicCommandRouter
    PublicCommandRouter --> AppModeResolution
    AppModeResolution --> RuntimeExecution
```

Sources:
- [crates/pa-cli/src/args.rs:133-183]()
- [crates/pa-cli/src/global_flags.rs:140-176]()
- [crates/pa-cli/src/mode.rs:22-176]()
- [crates/pa-cli/src/public_command.rs:101]()

---

## Bridging Natural Language Commands to Code Entities

The following diagram associates CLI execution modes and runtime configurations with code entities in `pa-cli`:

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLInteractive["Interactive Mode"]
        NLPrint["Print Mode"]
        NLJson["JSON Mode"]
        NLRpc["RPC Mode"]
        NLAcp["ACP Mode"]
        NLDaemon["Daemon Mode"]
    end

    subgraph "Code Entity Space"
        AppInteractive["AppMode::Interactive (mode.rs:9)"]
        AppPrint["AppMode::Print (mode.rs:10)"]
        AppJson["AppMode::Json (mode.rs:11)"]
        AppRpc["AppMode::Rpc (mode.rs:12)"]
        AppAcp["AppMode::Acp (mode.rs:13)"]
        AppDaemon["AppMode::Daemon (mode.rs:14)"]
    end

    NLInteractive --> AppInteractive
    NLPrint --> AppPrint
    NLJson --> AppJson
    NLRpc --> AppRpc
    NLAcp --> AppAcp
    NLDaemon --> AppDaemon
```

Sources:
- [crates/pa-cli/src/mode.rs:9-14]()

---

## See Also (Child Pages)

- **5.1 Command Registry and Daemon Client** — In-depth exploration of `CommandSpec`s, help generation, command routing logic, daemon discovery, and daemon commands such as `status`, `doctor`, `shutdown`, `attach`, and `schedule`.
- **5.2 Print Mode and Goal Runtime** — Details of the non-interactive print runtime, including print session commands, the print goal loop with goal driver progress tracking, and boundary handling for exits.
- **5.3 ACP and RPC Modes** — Coverage of the daemon-attached ACP JSON-RPC transport, session management, prompt/cancel/config commands, wire event producers, and the daemon RPC session interface.

---

**Sources:**

- [crates/pa-cli/src/interactive_mode.rs:1-152]()
- [crates/pa-cli/src/mode.rs:8-191]()
- [crates/pa-cli/src/args.rs:133-183]()
- [crates/pa-cli/src/global_flags.rs:140-176]()
- [crates/pa-cli/src/command_registry.rs:6-44]()
- [crates/pa-cli/src/command_registry.rs:48]()
- [crates/pa-cli/src/public_command.rs:101]()

---

