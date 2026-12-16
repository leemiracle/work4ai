<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 3 CLI Reference · fetched 2026-11-16 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [crates/smolvm-network/src/dns.rs](crates/smolvm-network/src/dns.rs)
- [docs/docker-in-machine/README.md](docs/docker-in-machine/README.md)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/parsers.rs](src/cli/parsers.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



Overview of the smolvm CLI command structure, global flags, argument parsers, and dispatch architecture. Links to child pages for each major command group.

## Command Structure and Dispatch Architecture

The `smolvm` command-line interface provides a comprehensive command suite built with `clap` for managing microVM lifecycles, packed binaries, and API services [src/main.rs:3-27](). Global flags such as `--error-format` control output styling across all commands, supporting both human-readable text and structured JSON error envelopes [src/main.rs:20-23](). 

Before dispatching standard subcommands, the entry point performs packed binary auto-detection and handles hidden internal subcommands such as `_boot-vm` and `_cuda-daemon` utilized during runtime initialization [src/main.rs:61-116]().

**CLI Command Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        A["smolvm machine"]
        B["smolvm pack"]
        C["smolvm serve"]
        D["smolvm config"]
    end

    subgraph "Code Entity Space (src/cli/)"
        A --> MachineCmd["cli::machine::MachineCmd"]
        B --> PackCmd["cli::pack::PackCmd"]
        C --> ServeCmd["cli::serve::ServeCmd"]
        D --> ConfigCmd["cli::config::ConfigCmd"]
    end

    subgraph "Execution Logic"
        MachineCmd -.-> MachineRun["MachineCmd::run()"]
        PackCmd -.-> PackRun["PackCmd::run()"]
        ServeCmd -.-> ServeRun["ServeCmd::run()"]
        ConfigCmd -.-> ConfigRun["ConfigCmd::run()"]
    end
```
Sources: [src/main.rs:24-52](), [src/cli/machine.rs:1-10](), [src/cli/pack.rs:38-58]()

**CLI Invocation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLIInput["User Command Input"]
        PackedExec["Packed Binary Execution"]
    end

    subgraph "Code Entity Space"
        Main["main::main()"]
        Detect["smolvm_pack::detect_packed_mode()"]
        ClapParser["Cli::parse()"]
        Internal["Commands::_boot-vm / _cuda-daemon"]
    end

    CLIInput --> Main
    Main --> Detect
    Detect -- "Sidecar Found" --> PackRun["pack_run::run_as_packed_binary()"]
    Detect -- "No Sidecar" --> ClapParser
    ClapParser --> Internal
    ClapParser --> Subcommands["MachineCmd / PackCmd / ServeCmd"]
```
Sources: [src/main.rs:135-171](), [src/cli/pack_run.rs:1-14]()

---

## 3.1 Machine Commands

The `machine` (aliased as `vm`) subcommand group manages persistent and ephemeral virtual machines [src/main.rs:39-40](). It handles operations such as creation, starting, stopping, interactive execution (`exec`), file transfer (`cp`), forking, resizing, and exporting.

For details, see [Machine Commands](#3.1).

Sources: [src/main.rs:35-41](), [src/cli/machine.rs:1-10]()

---

## 3.2 Pack Commands

The `pack` subcommand group handles the creation and execution of self-contained, portable VM executables [src/main.rs:46-48](). It packages OCI layers, disk templates, and runtime instructions into `.smolmachine` artifacts with asset caching and signing support.

For details, see [Pack Commands](#3.2).

Sources: [src/main.rs:46-48](), [src/cli/pack.rs:1-48]()

---

## 3.3 Sandbox and MicroVM Commands

`smolvm` provides streamlined workflows for ephemeral microVM execution and persistent configuration management [src/main.rs:50-52](). These commands optimize rapid startup patterns and container-like CLI wrappers without requiring explicit persistent record lifecycles.

For details, see [Sandbox and MicroVM Commands](#3.3).

Sources: [src/main.rs:50-52](), [src/cli/config.rs:1-20]()

---

## 3.4 Serve Command and HTTP API Server Startup

The `serve` subcommand transitions `smolvm` into a background daemon [src/main.rs:42-44](). It initializes an `axum` HTTP server managing REST APIs, TLS/mTLS termination, graceful shutdown sequences, Prometheus metrics, and systemd scope integration.

**API Server Component Relationship**
```mermaid
graph LR
    subgraph "External"
        Client["HTTP Client / SDK"]
    end

    subgraph "smolvm serve [src/cli/serve.rs]"
        ServeCmd["ServeCmd::Start"]
        Router["axum::Router"]
        ApiState["ApiState"]
    end

    subgraph "Resources"
        DB[("SmolvmDb (SQLite)")]
        VMs["Guest VM Processes"]
    end

    Client --> Router
    Router --> ApiState
    ApiState --> DB
    ApiState --> VMs
```
Sources: [src/main.rs:42-44](), [src/cli/serve.rs:1-30]()

For details, see [Serve Command and HTTP API Server Startup](#3.4).

Sources: [src/main.rs:42-44](), [src/cli/serve.rs:1-30]()

---

## Global Flags, Parsers and Configuration

The CLI utilizes shared parsing utilities and robust feedback mechanisms:
*   **Parsers**: Centralized argument validation for durations, GPU VRAM allocations, image references, and network configurations [src/cli/parsers.rs:1-46]().
*   **Progress Feedback**: Throttled byte-transfer progress bars and image pull reporting routed through stderr [src/cli/mod.rs:67-196]().
*   **Error Reporting**: Global `--error-format` flag supporting `text` and `json` outputs for automation integration [src/main.rs:20-33]().

Sources: [src/main.rs:20-33](), [src/cli/mod.rs:67-196](), [src/cli/parsers.rs:1-46]()

---

