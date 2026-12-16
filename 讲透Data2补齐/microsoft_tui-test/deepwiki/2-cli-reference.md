<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · page 2 CLI Reference · fetched 2026-11-22 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/src/cli.rs](crates/tui-test-cli/src/cli.rs)
- [crates/tui-test-cli/src/main.rs](crates/tui-test-cli/src/main.rs)
- [references/cli.md](references/cli.md)
- [references/javascript.md](references/javascript.md)
- [references/python.md](references/python.md)

</details>



The `tui-test` command-line interface provides a comprehensive set of tools for controlling headless terminal sessions. The CLI operates on a client-daemon architecture where most commands communicate with a background process via a local socket [crates/tui-test-cli/src/main.rs:166-216](). It is designed for both human use and AI agent integration, featuring a stable exit-code taxonomy and machine-readable JSON outputs [crates/tui-test-cli/src/cli.rs:139-178]().

## Command Architecture

The CLI is structured into several functional groups, all accessible via the primary `tui-test` binary [crates/tui-test-cli/src/cli.rs:139-178](). Global flags such as `--session` allow targeting specific named environments, while `--json` enables machine-readable responses [crates/tui-test-cli/src/cli.rs:139-178]().

### Natural Language to Code Mapping

The following diagram illustrates how high-level CLI commands map to internal `Request` types sent to the daemon through `run_remote` and `build_request`.

"CLI to Daemon Request Mapping"
```mermaid
graph TD
    subgraph "CLI Module (crates/tui-test-cli/src/cli.rs)"
        C_OPEN["Command::Open"]
        C_TYPE["Command::Type"]
        C_WAIT["Command::Wait"]
        C_EXPECT["Command::Expect"]
    end

    subgraph "Protocol Module (crates/tui-test-cli/src/protocol.rs)"
        R_OPEN["Request::Open"]
        R_WRITE["Request::Write"]
        R_WAIT["Request::WaitText"]
        R_ASSERT["Request::ExpectText"]
    end

    C_OPEN -->|build_request| R_OPEN
    C_TYPE -->|build_request| R_WRITE
    C_WAIT -->|map_wait| R_WAIT
    C_EXPECT -->|map_expect| R_ASSERT
```
Sources: [crates/tui-test-cli/src/main.rs:166-216](), [crates/tui-test-cli/src/cli.rs:1-207]()

## Command Groups

### Session and Process Commands
These commands manage the lifecycle of terminal sessions. `open` initializes a shell, while `run` executes a specific program directly [references/cli.md:7-16](). The daemon is automatically started if not already running when a session command is issued [crates/tui-test-cli/src/main.rs:58-119]().
For details, see [Session and Process Commands](#2.1).

### Input Commands
Input is handled through high-level abstractions like `type` for literal strings and `press` for named key combinations (e.g., `Ctrl+C`) [references/cli.md:58-76](). It also supports complex mouse interactions including clicks, drags, and scrolling [references/cli.md:67-73]().
For details, see [Input Commands](#2.2).

### Inspection and Wait Commands
Inspection commands like `state` and `text` retrieve the current status of the terminal emulator [references/cli.md:115-127](). The `wait` family allows scripts to block until specific conditions are met, such as the screen becoming `idle` or specific `text` appearing [references/cli.md:101-112]().
For details, see [Inspection and Wait Commands](#2.3).

### Locator and Assertion Commands
The `expect` group provides testing capabilities by asserting the state of the terminal. It supports regex matching, color-aware assertions (foreground/background), and snapshot-based testing to ensure UI consistency [references/cli.md:24-55]().
For details, see [Locator and Assertion Commands](#2.4).

### Observability Commands
Observability tools facilitate debugging and recording. `monitor` provides a live view of a session [references/cli.md:146](), while `screenshot` can generate full-color SVG or PNG images [references/cli.md:123](). `get-recording` exports the session history in asciinema format [references/cli.md:145]().
For details, see [Observability Commands](#2.5).

Sources: [references/cli.md:1-162](), [crates/tui-test-cli/src/main.rs:58-119]()

## Exit Code Taxonomy

`tui-test` employs a stable exit-code taxonomy to allow callers (especially AI agents) to programmatically distinguish between different types of outcomes [crates/tui-test-cli/src/main.rs:58-119]().

| Code | Meaning | Description |
| :--- | :--- | :--- |
| `0` | Success | Command completed successfully. |
| `1` | Assertion Failure | An `expect` command condition was not met. |
| `2` | Usage Error | Invalid CLI arguments or malformed input. |
| `3` | Session Missing | The target session does not exist or is closed. |
| `4` | IPC Error | Communication with the daemon failed. |
| `5` | Internal Error | An unexpected error occurred within the daemon. |

"Process Lifecycle and Exit Flow"
```mermaid
graph LR
    START["main"] --> PARSE["Cli::parse_from"]
    PARSE --> CMD{Command Type}
    CMD -->|Internal| DAEMON["daemon::run"]
    CMD -->|Remote| REMOTE["run_remote"]
    
    REMOTE --> REQ["build_request"]
    REQ -->|Error| EXIT2["Exit 2 (Usage)"]
    REQ --> SEND["ipc::exchange"]
    
    SEND -->|Success| RESP["print_response"]
    SEND -->|Failure| EXIT4["Exit 4 (IPC)"]
    
    RESP -->|Match Result| EXIT0["Exit 0 (Success)"]
    RESP -->|Assertion Fail| EXIT1["Exit 1 (Fail)"]
```
Sources: [crates/tui-test-cli/src/main.rs:58-119](), [crates/tui-test-cli/src/main.rs:166-216]()

## Global Options

The CLI supports several global flags that modify the behavior of all subcommands [crates/tui-test-cli/src/cli.rs:139-178]():

*   `--session <NAME>`: Targets a specific named session (also settable via `TUI_TEST_SESSION` environment variable) [crates/tui-test-cli/src/cli.rs:139-144](), [crates/tui-test-cli/src/main.rs:60]().
*   `--json`: Formats the output as a JSON object for easier parsing by scripts [crates/tui-test-cli/src/cli.rs:146-148]().
*   `--verbose`: Enables detailed logging of PTY data (`~/.tui-test/<session>.log`), useful for debugging terminal emulation issues [crates/tui-test-cli/src/cli.rs:150-153]().
*   `--failure-artifacts <DIR>`: Specifies a directory for structured failure diagnostics and reports [crates/tui-test-cli/src/cli.rs:155-157]().

Sources: [crates/tui-test-cli/src/cli.rs:139-178](), [crates/tui-test-cli/src/main.rs:58-119]()

---

