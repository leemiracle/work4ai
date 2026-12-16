<!-- source: DeepWiki mcp.deepwiki.com · repo foundry-rs/foundry · page 2 Core Tools · fetched 2026-11-19 -->

# Core Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/tempo-mpp.sh](.github/scripts/tempo-mpp.sh)
- [crates/anvil/bin/main.rs](crates/anvil/bin/main.rs)
- [crates/anvil/src/args.rs](crates/anvil/src/args.rs)
- [crates/anvil/src/opts.rs](crates/anvil/src/opts.rs)
- [crates/cast/bin/main.rs](crates/cast/bin/main.rs)
- [crates/cast/src/args.rs](crates/cast/src/args.rs)
- [crates/cast/src/lib.rs](crates/cast/src/lib.rs)
- [crates/cast/src/opts.rs](crates/cast/src/opts.rs)
- [crates/cast/tests/cli/main.rs](crates/cast/tests/cli/main.rs)
- [crates/chisel/bin/main.rs](crates/chisel/bin/main.rs)
- [crates/chisel/src/args.rs](crates/chisel/src/args.rs)
- [crates/cli/src/handler.rs](crates/cli/src/handler.rs)
- [crates/cli/src/json.rs](crates/cli/src/json.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/cli/src/opts/global.rs](crates/cli/src/opts/global.rs)
- [crates/cli/src/utils/mod.rs](crates/cli/src/utils/mod.rs)
- [crates/common/src/errors/mod.rs](crates/common/src/errors/mod.rs)
- [crates/common/src/provider/mod.rs](crates/common/src/provider/mod.rs)
- [crates/common/src/provider/mpp/persist.rs](crates/common/src/provider/mpp/persist.rs)
- [crates/common/src/provider/mpp/session.rs](crates/common/src/provider/mpp/session.rs)
- [crates/common/src/provider/mpp/transport.rs](crates/common/src/provider/mpp/transport.rs)
- [crates/common/src/provider/runtime_transport.rs](crates/common/src/provider/runtime_transport.rs)
- [crates/forge/bin/main.rs](crates/forge/bin/main.rs)
- [crates/forge/src/args.rs](crates/forge/src/args.rs)
- [crates/forge/src/opts.rs](crates/forge/src/opts.rs)

</details>



This document provides an overview of the four primary command-line interface (CLI) tools that make up the Foundry Ethereum development toolkit: `forge`, `cast`, `anvil`, and `chisel`. It describes their individual responsibilities, their shared CLI infrastructure, the standardized binary entrypoint pattern followed across tools, and links to detailed child pages for each tool.

## Workspace Structure and Tool Responsibilities

Foundry is organized as a Rust Cargo workspace, modularized into separate crates catering to each tool and shared functionality.

| Tool / Infrastructure | Crate Path        | Role Overview                                    |
|-----------------------|-------------------|-------------------------------------------------|
| **forge**             | `crates/forge/`   | Solidity smart contract development: compiling, testing, fuzzing, scripting, deployment. |
| **cast**              | `crates/cast/`    | Swiss army knife for Ethereum RPC calls, ABI encoding, transaction construction and signing. |
| **anvil**             | `crates/anvil/`   | Local Ethereum node for development with JSON-RPC API, forking, mining, and state snapshotting. |
| **chisel**            | `crates/chisel/`  | Interactive Solidity REPL for rapid prototyping and exploration.          |
| **foundry-cli**       | `crates/cli/`     | Shared CLI infrastructure providing argument parsing, global arguments, CLI modes, and output formatting. |
| **foundry-common**    | `crates/common/`  | Common utilities, shell output macros (e.g., `sh_println!`), and shared error handling. |
| **foundry-config**    | `crates/config/`  | Configuration system managing TOML files, environment variables, and CLI argument merging.|

This modular design promotes code reuse and uniform user experience across all Foundry CLI tools.

**Sources:**  
- [crates/forge/src/opts.rs:2-31]()  
- [crates/anvil/src/opts.rs:7-19]()  
- [crates/chisel/src/args.rs:1-21]()  
- [crates/cli/src/opts/global.rs:9-60]()  
- [crates/cli/src/json.rs:1-40]()  

---

## Individual Tools Overview

### Forge  
`forge` is the primary Solidity smart contract development tool. It supports comprehensive features including contract compilation, multi-type testing (unit, fuzz, invariant), contract deployment scripting, code linting, gas reporting, coverage analysis, and source verification. The command structure is defined by the `ForgeSubcommand` enum, enabling commands such as `forge test`, `forge build`, `forge script`, and `forge verify-contract`.

For complete details, see the [Forge](#2.1) page.  
**Reference:** [crates/forge/src/opts.rs:33-153](), [crates/forge/src/args.rs:12-144]()

---

### Cast  
`cast` is a versatile CLI utility for Ethereum RPC interaction. It provides a rich command set for querying chain state, performing ABI encoding and decoding, transaction creation and signing, ENS resolution, and various blockchain utilities. It acts as a swiss-army knife for developers needing command-line access to interact with Ethereum nodes and contracts efficiently.

For full documentation, see the [Cast](#2.2) page.  
**Reference:** [crates/cast/src/lib.rs:1-60](), [crates/cast/src/args.rs:1-250](), [crates/cast/src/opts.rs:43-260](), [crates/cast/bin/main.rs:1-33]()

---

### Anvil  
`anvil` is a local Ethereum development node optimized for quick feedback cycles. It implements an in-memory blockchain with support for mining, transaction processing, forking from remote chains, JSON-RPC API dispatching, and state snapshot/load facilities. It also includes custom JSON-RPC extensions for enhanced developer workflows.

For detailed design and usage, see the [Anvil](#2.3) page.  
**Reference:** [crates/anvil/src/opts.rs:7-19](), [crates/anvil/bin/main.rs:1-24]()

---

### Chisel  
`chisel` provides an interactive Solidity REPL environment for fast prototyping and testing of Solidity expressions and contracts. It supports a command dispatcher `ChiselDispatcher` managing a persistent session, rich built-in commands like `fork`, `save`, `load`, and integrates with an EVM backend for execution and inspection.

For comprehensive documentation, see the [Chisel](#2.4) page.  
**Reference:** [crates/chisel/src/args.rs:1-21](), [crates/chisel/bin/main.rs:1-14]()

---

## Shared CLI Infrastructure  

All four Foundry CLI tools leverage a shared CLI architecture provided primarily by the `foundry-cli` crate and supporting infrastructure crates. This unification ensures consistent argument parsing, CLI global flags, output formatting, error handling, and advanced CLI modes like machine-readable output or introspection.

### Global Arguments (`GlobalArgs`)  
Each tool embeds a `GlobalArgs` struct definition which manages flags common to all tools such as `verbosity`, `json` output, `color` modes, and machine-readable output toggles. This struct ensures consistent user experience across all CLIs and ties into the common logging and shell output infrastructure.

### Configuration Loading (`LoadConfig` trait)  
The CLI infrastructure includes a `LoadConfig` trait, implemented by option structs for loading configurations from a combination of TOML files, environment variables, and CLI arguments. This trait facilitates automatic and consistent configuration across all tools.

### Shell Output Macros  
`foundry-common` provides output helper macros such as `sh_println!`, which adapt output formatting based on runtime flags, e.g., JSON output or colored output, ensuring all CLI output is coherent in style and easily machine-parseable when required.

### Binary Entrypoint Pattern  
Each CLI binary defines a standard `run()` function that:  
- Calls an early environment setup function initializing logging and other utilities (`utils::subscriber()`, `utils::common_setup()`).  
- Parses CLI arguments using clap-based parsers tied to each tool's `*_args` structs.  
- Executes the proper subcommand asynchronously or synchronously, handling output and error reporting uniformly.  
- Applies the `GlobalArgs` `init()` method early to activate global flags such as `--json` or `--machine`.  

This pattern is evident in the `main.rs` binaries of each tool that catch top-level errors and emit user-friendly or JSON-formatted error messages accordingly.

**Sources:**  
- [crates/cli/src/opts/global.rs:9-163]()  
- [crates/cli/src/json.rs:5-40]()  
- [crates/cli/src/handler.rs:5-21]()  
- [crates/forge/src/args.rs:12-31]()  
- [crates/cast/src/args.rs:43-51]()  
- [crates/anvil/src/args.rs:7-21]()  
- [crates/chisel/src/args.rs:20-32]()  
- [crates/forge/bin/main.rs:1-14]()  
- [crates/cast/bin/main.rs:1-33]()  
- [crates/anvil/bin/main.rs:1-24]()  
- [crates/chisel/bin/main.rs:1-14]()  

---

## Machine Mode and CLI Introspection  

Foundry CLI supports a specialized **machine mode** designed for automated tooling and IDE integrations where CLI output is wrapped in structured JSON envelopes for easier parsing. Additionally, the binaries support an `--introspect` flag providing machine-readable metadata about commands for tooling introspection.

- **`--machine` flag:** Disables colored output, wraps all CLI output and errors into the `JsonEnvelope` struct hierarchy for structured JSON logging.  
- **`--introspect` flag:** Emits a `foundry:introspect@v1` JSON document describing the entire CLI command tree and capabilities.

An `eyre` Handler (`foundry_cli::handler::Handler`) is implemented for consistent and enriched error formatting, adapted to the CLI's output mode (plain text or JSON).

**Sources:**  
- [crates/cli/src/opts/global.rs:30-60]()  
- [crates/cli/src/json.rs:21-35]()  
- [crates/cli/src/handler.rs:5-21]()  

---

## Dependency Architecture: How Tools Integrate Shared Crates

The following diagram illustrates the relationship between Foundry's user-facing CLI tools and the shared infrastructure crates they consume:

```mermaid
graph TB
    subgraph "User-Facing Tools"
        FORGE["forge binary<br/>(crates/forge/src/args.rs)"]
        CAST["cast binary<br/>(crates/cast/src/args.rs)"]
        ANVIL["anvil binary<br/>(crates/anvil/src/args.rs)"]
        CHISEL["chisel binary<br/>(crates/chisel/src/args.rs)"]
    end
    
    subgraph "Shared Infrastructure"
        CLI["foundry-cli<br/>GlobalArgs & JsonEnvelope (crates/cli)"]
        COMMON["foundry-common<br/>Shell Macros & Errors (crates/common)"]
        CONFIG["foundry-config<br/>Config Loader (crates/config)"]
    end
    
    FORGE --> CLI
    FORGE --> COMMON
    FORGE --> CONFIG
    
    CAST --> CLI
    CAST --> COMMON
    CAST --> CONFIG
    
    ANVIL --> CLI
    ANVIL --> COMMON
    ANVIL --> CONFIG
    
    CHISEL --> CLI
    CHISEL --> COMMON
    CHISEL --> CONFIG
```

Each user-facing tool depends on the `foundry-cli` crate for CLI argument parsing, global argument management, and CLI modes. The `foundry-common` crate supplies shared utilities such as shell output macros and centralized error types. The `foundry-config` crate handles configuration file loading and merging from multiple sources.

---

## Code Entity Mapping for CLI Infrastructure

Below is a class diagram that maps key natural language concepts such as global CLI flags, error handlers, configuration loading, and output formatting to precise code entities within the Foundry codebase:

```mermaid
classDiagram
    class GlobalArgs {
        +verbosity: Verbosity
        +json: bool
        +machine: bool
        +init(): Result
        +shell(): Shell
    }
    class LoadConfig {
        <<trait>>
        +load_config(): Config
    }
    class JsonEnvelope~T~ {
        +schema_version: u32
        +success: bool
        +data: Option~T~
        +errors: Vec~JsonMessage~
    }
    class Handler {
        +new(): Self
        +display(): &str
        +debug(): &str
    }

    GlobalArgs ..> JsonEnvelope : controls output format
    GlobalArgs ..|> LoadConfig : implemented by subcommand args
    Handler --|> EyreHandler : custom error formatting
```

- `GlobalArgs` is defined in [`crates/cli/src/opts/global.rs`](), managing global CLI flags.  
- `LoadConfig` trait is implemented by CLI option structs for config loading [e.g., `crates/chisel/src/args.rs`].  
- `JsonEnvelope` handles structured JSON CLI output wrapping [crates/cli/src/json.rs].  
- `Handler` customizes error reporting for CLI friendly messages [crates/cli/src/handler.rs].

---

## Summary of Key Shared Logic Components

| Component           | Purpose                                                  | Reference                       |
|---------------------|----------------------------------------------------------|--------------------------------|
| `LoadConfig` trait  | Loads and merges config from files, env vars, CLI args   | [crates/chisel/src/args.rs:6]()|
| `GlobalArgs`        | CLI-wide global flags and initialization                  | [crates/cli/src/opts/global.rs:9-60]() |
| Shell output macros | Macros to automatically format terminal output (JSON, colors) | [crates/common/src/bash/macros.rs]() (indirect)    |
| Machine Mode Output | Wrap CLI output in structured JSON envelopes              | [crates/cli/src/json.rs:21-40]() |
| Error Handler       | Consistent, deduplicated error formatting for CLI         | [crates/cli/src/handler.rs:5-21]() |
| Binary Entrypoint   | Standard run function pattern across CLI binaries         | [crates/forge/src/args.rs:12-31](), [crates/cast/src/args.rs:43-51]() |

---

This concludes the high-level overview of Foundry's core CLI tools, their infrastructure, and unified patterns. For in-depth technical details on each individual tool, please refer to their dedicated wiki pages:  
- [Forge](#2.1)  
- [Cast](#2.2)  
- [Anvil](#2.3)  
- [Chisel](#2.4)

---

