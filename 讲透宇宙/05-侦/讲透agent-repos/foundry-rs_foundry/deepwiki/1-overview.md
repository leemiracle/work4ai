<!-- source: DeepWiki mcp.deepwiki.com · repo foundry-rs/foundry · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/BUG-FORM.yml](.github/ISSUE_TEMPLATE/BUG-FORM.yml)
- [.github/ISSUE_TEMPLATE/FEATURE-FORM.yml](.github/ISSUE_TEMPLATE/FEATURE-FORM.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/changelog.json](.github/changelog.json)
- [.github/scripts/create-tag.js](.github/scripts/create-tag.js)
- [.github/scripts/shellcheck.sh](.github/scripts/shellcheck.sh)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [README.md](README.md)
- [crates/anvil/Cargo.toml](crates/anvil/Cargo.toml)
- [crates/cast/Cargo.toml](crates/cast/Cargo.toml)
- [crates/chisel/Cargo.toml](crates/chisel/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/common/src/lib.rs](crates/common/src/lib.rs)
- [crates/common/src/transactions/builder.rs](crates/common/src/transactions/builder.rs)
- [crates/config/Cargo.toml](crates/config/Cargo.toml)
- [crates/config/src/endpoints.rs](crates/config/src/endpoints.rs)
- [crates/config/src/etherscan.rs](crates/config/src/etherscan.rs)
- [crates/evm/networks/README.md](crates/evm/networks/README.md)
- [crates/forge/Cargo.toml](crates/forge/Cargo.toml)
- [docs/dev/README.md](docs/dev/README.md)
- [docs/dev/architecture.md](docs/dev/architecture.md)
- [docs/dev/cheatcodes.md](docs/dev/cheatcodes.md)
- [docs/dev/debugging.md](docs/dev/debugging.md)
- [docs/dev/networks.md](docs/dev/networks.md)
- [foundryup/README.md](foundryup/README.md)
- [foundryup/foundryup](foundryup/foundryup)
- [foundryup/install](foundryup/install)
- [foundryup/test.sh](foundryup/test.sh)

</details>



This page introduces the Foundry repository: its purpose, the four primary CLI tools it ships, the Rust workspace structure, and the external dependency ecosystem it builds on.

For installation details, see [Installation](#1.1). For configuration specifics, see [Configuration](#1.2). For documentation of each tool, see [Core Tools](#2).

---

## What Foundry Is

Foundry is an Ethereum development toolkit written in Rust. It compiles Solidity contracts, runs tests (including unit, fuzz, and invariant tests), interacts with live chains via JSON-RPC, runs a local Ethereum development node, and provides an interactive Solidity REPL environment. These capabilities are delivered through four self-contained binaries: `forge`, `cast`, `anvil`, and `chisel`.

Sources: [README.md:26-31]()

---

## The Four Tools

| Binary  | Crate path         | Description                                                      |
|---------|--------------------|------------------------------------------------------------------|
| `forge` | `crates/forge/`    | Build, test, fuzz, script, deploy, and verify Solidity contracts |
| `cast`  | `crates/cast/`     | CLI tool for blockchain queries, ABI encoding/decoding, and transactions |
| `anvil` | `crates/anvil/`    | Local Ethereum development node with JSON-RPC support            |
| `chisel`| `crates/chisel/`   | Interactive Solidity REPL                                        |

Each tool has a `bin/main.rs` that acts as the binary entry point and a corresponding library crate for core logic. For example, `forge` has its main library at `crates/forge/src/lib.rs`, and similarly for the others.

Sources: [README.md:28-31](), [crates/forge/Cargo.toml:16-18](), [crates/cast/Cargo.toml:19-21](), [crates/anvil/Cargo.toml:16-19](), [crates/chisel/Cargo.toml:16-18]()

---

## Rust Workspace Structure

Foundry is organized as a single Cargo workspace, declared at the repository root in `Cargo.toml`. All internal crates share a consistent version (`1.7.2`), the 2024 Rust edition, and require Rust compiler version 1.89 or newer.

The workspace includes the four main binaries (`forge`, `cast`, `anvil`, `chisel`), plus shared infrastructure crates, EVM layer crates, and supporting tooling.

### Workspace Module Diagram

```mermaid
graph TD
    subgraph "CLI_Binaries"
        forge["forge\n(crates/forge/)"]
        cast["cast\n(crates/cast/)"]
        anvil["anvil\n(crates/anvil/)"]
        chisel["chisel\n(crates/chisel/)"]
    end

    subgraph "Shared_Infrastructure"
        cli["foundry-cli\n(crates/cli/)"]
        common["foundry-common\n(crates/common/)"]
        config["foundry-config\n(crates/config/)"]
        primitives["foundry-primitives\n(crates/primitives/)"]
        macros["foundry-macros\n(crates/macros/)"]
    end

    subgraph "EVM_Layer"
        evm["foundry-evm\n(crates/evm/evm/)"]
        evm_core["foundry-evm-core\n(crates/evm/core/)"]
        evm_fuzz["foundry-evm-fuzz\n(crates/evm/fuzz/)"]
        evm_coverage["foundry-evm-coverage\n(crates/evm/coverage/)"]
        evm_traces["foundry-evm-traces\n(crates/evm/traces/)"]
        cheatcodes["foundry-cheatcodes\n(crates/cheatcodes/)"]
    end

    subgraph "Forge_Subsystems"
        fmt["forge-fmt\n(crates/fmt/)"]
        doc["forge-doc\n(crates/doc/)"]
        lint["forge-lint\n(crates/lint/)"]
        verify["forge-verify\n(feature in crates/forge/)"]
        script["forge-script\n(feature in crates/forge/)"]
        linking["foundry-linking\n(dependency in crates/forge/)"]
        debugger["foundry-debugger\n(crates/debugger/)"]
    end

    subgraph "Anvil_Subcrates"
        anvil_core["anvil-core\n(crates/anvil/core/)"]
        anvil_rpc["anvil-rpc\n(crates/anvil/rpc/)"]
        anvil_server["anvil-server\n(crates/anvil/server/)"]
    end

    forge --> cli
    forge --> evm
    forge --> config
    forge --> common
    forge --> fmt
    forge --> doc
    forge --> lint
    forge --> debugger

    cast --> cli
    cast --> evm
    cast --> config
    cast --> common
    cast --> debugger

    anvil --> cli
    anvil --> evm
    anvil --> config
    anvil --> common
    anvil --> anvil_core
    anvil --> anvil_rpc
    anvil --> anvil_server

    chisel --> cli
    chisel --> evm
    chisel --> config
    chisel --> common

    evm --> evm_core
    evm --> evm_fuzz
    evm --> evm_coverage
    evm --> evm_traces
    evm --> cheatcodes

    evm_core --> config
    evm_core --> common
    evm_traces --> common
    cheatcodes --> common
```

Sources: [Cargo.toml:1-33](), [crates/forge/Cargo.toml:25-54](), [crates/cast/Cargo.toml:23-81](), [crates/anvil/Cargo.toml:21-36](), [crates/chisel/Cargo.toml:20-28]()

---

## Shared Infrastructure Crates

Foundry's tools depend on several shared crates which provide stable internal APIs for CLI bootstrapping, configuration, ABI manipulation, and other common functionality:

| Crate               | Package            | Role                                                       |
|---------------------|--------------------|------------------------------------------------------------|
| `crates/cli/`       | `foundry-cli`      | CLI setup utilities, allocator selection, tracing setup using `clap` [crates/cli/Cargo.toml:74-84]() |
| `crates/common/`    | `foundry-common`   | Blockchain provider construction, filesystem utilities, ABI helpers, terminal output macros [crates/common/Cargo.toml:15-76]() |
| `crates/config/`    | `foundry-config`   | Configuration system powered by Figment: layering TOML, env vars, CLI args [crates/config/Cargo.toml:16-51]() |
| `crates/primitives/`| `foundry-primitives`| Primitive types shared across crates [Cargo.toml:28]()           |
| `crates/macros/`    | `foundry-macros`   | Procedural macros for codegen [Cargo.toml:27]()             |

Sources: [Cargo.toml:1-33](), [crates/common/Cargo.toml:1-93](), [crates/config/Cargo.toml:1-51](), [crates/cli/Cargo.toml:1-85]()

---

## EVM Layer Crates

The EVM execution and testing infrastructure is modularized under `crates/evm/` with several specialized subcrates:

| Crate                  | Package             | Description                                                                |
|------------------------|---------------------|----------------------------------------------------------------------------|
| `crates/evm/core/`     | `foundry-evm-core`  | Core EVM components: `Backend`, `Executor`, `InspectorStack`, fork DB management [Cargo.toml:17]() |
| `crates/evm/evm/`      | `foundry-evm`       | Facade crate re-exporting all EVM subcrates, including fuzz, coverage, cheatcodes, and traces [Cargo.toml:19]() |
| `crates/evm/fuzz/`     | `foundry-evm-fuzz`  | Fuzz and invariant testing executor and integration with proptest [Cargo.toml:20]() |
| `crates/evm/coverage/` | `foundry-evm-coverage` | Source code coverage analysis, including `SourceAnalysis` and `LineCoverageCollector` [Cargo.toml:18]() |
| `crates/evm/traces/`   | `foundry-evm-traces`| Call trace decoding, arenas, and trace identifiers [Cargo.toml:23]()       |
| `crates/cheatcodes/`   | `foundry-cheatcodes`| Cheatcode inspection and handlers integrated as an Inspector [Cargo.toml:9]() |

Sources: [Cargo.toml:9-23](), [crates/forge/Cargo.toml:27-33]()

---

## External Dependency Ecosystem

Foundry builds on several notable external Rust ecosystems to provide Ethereum primitives and execution:

- **alloy-rs:** A suite of crates providing Ethereum core types, ABI encoding, providers, signing, RPC clients, precompiles, and networks. Includes crates like `alloy-primitives`, `alloy-provider`, `alloy-signer`, and many others.

- **revm:** The Rust Ethereum Virtual Machine implementation providing bytecode execution, state management, and inspection.

- **foundry-compilers:** For Solidity and Vyper compiler integration, version management (via `svm-rs`), and compilation artifact handling.

- **figment:** Configuration layering framework used by `foundry-config` to merge TOML files, environment variables, and CLI inputs into a unified `Config`.

### Ecosystem Dependency Diagram

```mermaid
graph LR
    subgraph "Foundry_Internal"
        evm_core["foundry-evm-core"]
        config["foundry-config"]
        common["foundry-common"]
    end

    subgraph "alloy-rs"
        primitives["alloy-primitives"]
        sol_types["alloy-sol-types"]
        dyn_abi["alloy-dyn-abi"]
        json_abi["alloy-json-abi"]
        provider["alloy-provider"]
        network["alloy-network"]
        consensus["alloy-consensus"]
        eips["alloy-eips"]
        rpc_types["alloy-rpc-types"]
        signer["alloy-signer"]
        transport["alloy-transport"]
        chains["alloy-chains"]
    end

    subgraph "revm"
        revm_core["revm"]
        revm_inspectors["revm-inspectors"]
    end

    subgraph "Compilation"
        compilers["foundry-compilers"]
        solar["solar-compiler"]
    end

    subgraph "Configuration"
        figment["figment"]
    end

    evm_core --> revm_core
    evm_core --> revm_inspectors
    evm_core --> primitives
    evm_core --> eips
    config --> figment
    config --> compilers
    config --> chains
    config --> solar
    common --> provider
    common --> transport
    common --> network
    common --> compilers
```

Sources: [Cargo.lock:79-284](), [crates/config/Cargo.toml:17-51](), [crates/common/Cargo.toml:16-45](), [crates/forge/Cargo.toml:56-65]()

---

## Binary Entry Points

Each of the four CLI tools follows a consistent pattern:

- A thin executable with a `bin/main.rs` entry point.
- Initial setup through `foundry-cli`'s `common_setup()` function which configures the allocator, error handlers, and terminal output.
- Delegation to a top-level `clap`-based command structure that implements subcommands and argument parsing.

| Binary  | Entrypoint Path                 |
|---------|--------------------------------|
| `forge` | `crates/forge/bin/main.rs`     |
| `cast`  | `crates/cast/bin/main.rs`      |
| `anvil` | `crates/anvil/bin/main.rs`     |
| `chisel`| `crates/chisel/bin/main.rs`    |

Sources: [crates/forge/Cargo.toml:16-18](), [crates/cast/Cargo.toml:19-21](), [crates/anvil/Cargo.toml:16-19](), [crates/chisel/Cargo.toml:16-18]()

---

## Workspace Build Configuration

The root `Cargo.toml` defines several build profiles tailored for different build scenarios:

| Profile    | Purpose                                                  |
|------------|----------------------------------------------------------|
| `dev`      | Fast incremental development builds with line-table-only debug info |
| `release`  | Optimized release with `opt-level=3`, thin LTO, debugging stripped, `panic=abort` |
| `dist`     | Full LTO fat-profile build for official released binaries (single codegen unit) |
| `profiling`| Release build retaining full debug symbols for profiling |
| `bench`    | Profiled build inherited for benchmarking                |

For performance-sensitive internal crates such as `revm`, `alloy-primitives`, `proptest`, and `rayon`, the profiles explicitly set higher optimization levels in dev builds to expedite test runs.

Sources: [Cargo.toml:135-272]()

---

## Navigation

The following child pages provide detailed coverage of Foundry's components and workflows:

- **[Installation](#1.1)** — How to install Foundry using the `foundryup` version manager, with supported flags and environment considerations.
- **[Configuration](#1.2)** — The `foundry.toml` configuration layering system, profiles, RPC endpoint aliases, and CLI integration.
- **[Core Tools](#2)** — Shared CLI infrastructure and detailed documentation for each tool:
  - [Forge](#2.1)
  - [Cast](#2.2)
  - [Anvil](#2.3)
  - [Chisel](#2.4)
- **[Testing Framework](#3)** — Overview and documentation for test running, cheatcodes, fuzzing, symbolic execution, mutation testing, coverage, scripting, and tracing.
- **[EVM Architecture](#4)** — Insights into EVM execution, backend, executor, inspector stacks, forking, and transaction processing.
- **[Development & Contribution](#5)** — Building, CI, release process, linting, and code contribution guidelines.

Sources: Summary based on overall repository structure and README content.

---

