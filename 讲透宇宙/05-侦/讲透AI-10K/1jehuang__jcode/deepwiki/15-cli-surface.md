<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 15 CLI Surface · fetched 2026-11-19 -->

# CLI Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-tui-permissions/Cargo.toml](crates/jcode-tui-permissions/Cargo.toml)
- [crates/jcode-tui-permissions/src/lib.rs](crates/jcode-tui-permissions/src/lib.rs)
- [crates/jcode-tui-render/src/chrome.rs](crates/jcode-tui-render/src/chrome.rs)
- [crates/jcode-tui-style/Cargo.toml](crates/jcode-tui-style/Cargo.toml)
- [crates/jcode-tui/src/tui/app/observe.rs](crates/jcode-tui/src/tui/app/observe.rs)
- [src/cli/args.rs](src/cli/args.rs)
- [src/cli/args/tests.rs](src/cli/args/tests.rs)
- [src/cli/commands.rs](src/cli/commands.rs)
- [src/cli/commands_tests.rs](src/cli/commands_tests.rs)
- [src/cli/dispatch.rs](src/cli/dispatch.rs)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/proctitle.rs](src/cli/proctitle.rs)
- [src/cli/selfdev.rs](src/cli/selfdev.rs)
- [src/cli/startup.rs](src/cli/startup.rs)
- [src/cli/terminal.rs](src/cli/terminal.rs)
- [src/cli/tui_launch.rs](src/cli/tui_launch.rs)

</details>



The `jcode` command-line interface serves as the primary entry point for users, background daemons, and automated tooling. It handles argument parsing via `clap` [src/cli/args.rs:29-149](), early startup configuration hardening, component composition, command dispatch routing [src/cli/dispatch.rs:74-152](), and session management.

This is a parent page. For detailed technical references, refer to the child pages:
- [Args, Startup and Dispatch](#15.1) — Argument definitions (`Args`, `Command`), the startup composition root (`startup::run`), provider registration, panic hooks, `rlimits`, dispatch routing (`dispatch::run_main`), process titles (`proctitle`), and TUI launching (`tui_launch::run_tui_client`).
- [Auxiliary Commands and Integrations](#15.2) — Login flows (`login`), account management (`account`), provider configuration (`provider_setup`), `auth-test`, ACP mode (`acp`), API bridge, voice integration (`dictate`), menubar/hotkey helpers (`menubar`), and update tooling.

---

## Command-Line Architecture & Intent Routing

The entry point parses command-line flags into structured argument types (`Args`) before executing side effects [src/cli/startup.rs:18-21](). Global flags like `--provider`, `--cwd`, and `--ssh` apply across subcommands, while specialized subcommands dictate server lifecycles, authentication, and diagnostics in `dispatch::run_main` [src/cli/dispatch.rs:74-152]().

```mermaid
graph TD
    User["User Input"] --> ArgsParse["Args::parse [src/cli/startup.rs:21]"]
    ArgsParse --> MatchCommand{"Args.command [src/cli/args.rs:147-149]"}
    MatchCommand -->|"--ssh"| SshRun["ssh::run [src/cli/dispatch.rs:76-80]"]
    MatchCommand -->|"Auth::Import"| AuthImport["auth_import::run [src/cli/dispatch.rs:83-85]"]
    MatchCommand -->|"Mcp"| McpRun["mcp::run [src/cli/dispatch.rs:88-92]"]
    MatchCommand -->|"Serve"| ServeRun["server::configure_temporary_server [src/cli/dispatch.rs:153-164]"]
    MatchCommand -->|"Default / TUI"| MainDispatch["dispatch::run_main [src/cli/dispatch.rs:74]"]

    subgraph "Code Entity Space"
        ArgsParse
        SshRun
        AuthImport
        McpRun
        ServeRun
        MainDispatch
    end

    Sources: src/cli/args.rs:147-149, src/cli/dispatch.rs:76-152, src/cli/startup.rs:18-21
```

Sources: `src/cli/args.rs:147-149`, `src/cli/dispatch.rs:76-152`, `src/cli/startup.rs:18-21`

---

## Startup Composition Root

Before dispatching execution, `jcode` initializes safety controls, logging, configuration hooks, and external provider runtimes within `startup::run` [src/cli/startup.rs:18-153](). This composition root prevents lower-level modules from taking cyclic dependencies on high-level UI or server frameworks.

```mermaid
graph TD
    Entry["startup::run [src/cli/startup.rs:18]"] --> Parse["Args::parse [src/cli/startup.rs:21]"]
    Parse --> PanicHook["terminal::install_panic_hook [src/cli/startup.rs:42]"]
    PanicHook --> LoggingInit["logging::init [src/cli/startup.rs:45]"]
    LoggingInit --> ConfigHooks["sync_output_style_from_config [src/cli/startup.rs:74-77]"]
    ConfigHooks --> Providers["register_external_provider_runtimes [src/cli/startup.rs:90]"]
    Providers --> Limits["raise_nofile_limit_best_effort [src/cli/startup.rs:137]"]
    Limits --> Hardening["storage::harden_user_config_permissions [src/cli/startup.rs:140]"]
    Hardening --> Telemetry["telemetry::record_install_if_first_run [src/cli/startup.rs:151]"]

    subgraph "Code Entity Space"
        Entry
        Parse
        PanicHook
        LoggingInit
        ConfigHooks
        Providers
        Limits
        Hardening
        Telemetry
    end

    Sources: src/cli/startup.rs:18-153
```

Sources: `src/cli/startup.rs:18-153`

---

## Subcommand Families Overview

The CLI organizes capabilities into distinct operational families mapped via `proctitle::initial_title` [src/cli/proctitle.rs:11-84] and parsed in `Args`/`Command` [src/cli/args.rs:151-168] and `commands.rs`:
1. **Core Runtime Commands**: `serve`, `run`, and interactive TUI sessions. For details, see [Args, Startup and Dispatch](#15.1).
2. **Authentication and Accounts**: `auth login`, `auth import`, `auth-test`, and provider doctor diagnostics. For details, see [Auxiliary Commands and Integrations](#15.2).
3. **Integrations and Bridges**: `acp`, `api-bridge`, voice capture (`dictate`), and menubar/hotkey helpers. For details, see [Auxiliary Commands and Integrations](#15.2).

Sources: `src/cli/args.rs:151-168`, `src/cli/proctitle.rs:11-84`, `src/cli/commands.rs:36-127`

---

