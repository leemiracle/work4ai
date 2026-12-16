<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · page 3 CLI Binary and Dispatch · fetched 2026-11-13 -->

# CLI Binary and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/root.rs](src/cli/root.rs)
- [src/cli/wait_for_cli_tests.rs](src/cli/wait_for_cli_tests.rs)
- [src/dispatch/system.rs](src/dispatch/system.rs)
- [src/main.rs](src/main.rs)

</details>



The `src/` directory houses the `agent-desktop` CLI binary. It acts as the primary user-facing orchestration layer, accepting command-line arguments, parsing them via `clap`, enforcing security policies, routing commands through session and batch contexts, communicating with the underlying native platform adapters, and managing auxiliary features like the private command host and visual debugging.

## High-Level Architecture

The following diagram illustrates how user requests flow from natural language command execution through CLI parsing, dispatch routing, policy validation, and core execution:

```mermaid
graph TD
    User[""User / AI Agent Invocation""] --> Cli[""Cli Parser src/cli/root.rs""]
    Cli --> Subcommands[""Commands Enum src/cli/mod.rs""]
    Subcommands --> Dispatch[""run() / execute() src/main.rs""]
    Dispatch --> Policy[""CommandPolicy Preflight src/command_policy.rs""]
    Dispatch --> Host[""command_host Process src/command_host.rs""]
    Dispatch --> Batch[""Batch Engine src/batch.rs""]
    Dispatch --> Core[""agent-desktop-core PlatformAdapter""]
```

Sources: `[src/main.rs:1-190]`, `[src/cli/root.rs:1-43]`, `[src/cli/mod.rs:1-155]()`

---

## CLI Argument Surface and Contracts

The command-line interface is structured around a root `Cli` struct and a comprehensive `Commands` subcommand enum. Argument definitions reside in `src/cli/` and `src/cli_args/`, defining global options (such as `--trace`, `--visual-debug`, and session identities) alongside fine-grained command flags for actions, navigation, system inspection, and waiting semantics. Contract tests ensure that help text formatting, argument constraints, and error summaries remain stable and free of drift.

For details, see [CLI Argument Surface and Contracts](#3.1).

Sources: `[src/cli/root.rs:1-43]`, `[src/cli/mod.rs:1-155]`, `[src/cli/wait_for_cli_tests.rs:1-209]()`

---

## Dispatch, Policy and Batch Execution

Once arguments are successfully parsed, the execution engine routes commands to the active session and platform adapter via `execute()` and `execute_with_deadline()`. Prior to execution, `CommandPolicy` preflight checks evaluate security constraints and state requirements (such as restricting certain physical mouse interactions to headed mode). The batch subsystem processes arrays of commands with transactional stop-on-error semantics, while the cursor overlay lifecycle manages visual feedback during pointer interactions.

For details, see [Dispatch, Policy and Batch Execution](#3.2).

Sources: `[src/main.rs:89-190]`, `[src/dispatch/system.rs:1-75]()`

---

## Command Host and Visual Debug

Operating system accessibility APIs often require process-local reference retention to maintain valid handles to native UI elements. On macOS, the private `command_host` module manages a background process and socket protocol to retain native AX objects across command invocations. In parallel, the `visual_debug` module provides option validation and diagnostic utilities for tracing agent actions visually.

For details, see [Command Host and Visual Debug](#3.3).

Sources: `[src/main.rs:35-72]`, `[src/cli/root.rs:21-22]()`

---

