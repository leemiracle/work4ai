# Page: Overview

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

# Page: Installation

# Installation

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
- [README.md](README.md)
- [foundryup/README.md](foundryup/README.md)
- [foundryup/foundryup](foundryup/foundryup)
- [foundryup/install](foundryup/install)
- [foundryup/test.sh](foundryup/test.sh)

</details>



This page covers how Foundry is installed via the `foundryup` version manager: the bootstrap install script, the `foundryup` script itself, its command-line flags, platform detection, directory layout, and version management. For configuration of Foundry's tools after installation, see [Configuration](#1.2). For building Foundry from source as a contributor, see [Building & Release Process](#5.1).

---

## Overview

Foundry is distributed through `foundryup`, a Bash version manager script that manages multiple installed Foundry versions and automates downloading or building the tools. The installation process has two stages:

1. **Bootstrap**: Download and install the `foundryup` script itself.
2. **Tool install**: Run `foundryup` to download and activate the four Foundry binaries (`forge`, `cast`, `anvil`, `chisel`).

**Installation Flow Diagram**

```mermaid
flowchart TD
    A["curl -L https://foundry.paradigm.xyz | bash"] --> B["foundryup/install"]
    B --> C["Download foundryup script to ~/.foundry/bin/foundryup"]
    B --> D["Add ~/.foundry/bin to PATH in shell profile"]
    C --> E["User runs: foundryup"]
    E --> F{"Install mode?"}
    F --> G["Pre-built binaries\n(default, foundry-rs/foundry)"]
    F --> H["Source build\n(--branch / --pr / --commit / --repo)"]
    F --> I["Local path\n(--path)"]
    G --> J["Download tarball/zip from GitHub Releases"]
    J --> K["Verify SHA256 against attestation"]
    K --> L["Extract to ~/.foundry/versions/<tag>/"]
    H --> M["git clone + cargo build --bins --release"]
    M --> L
    I --> N["cargo build --bins --release in local repo"]
    N --> O["Symlink target/release/* to ~/.foundry/bin/"]
    L --> P["Copy binaries to ~/.foundry/bin/"]
    P --> Q["forge, cast, anvil, chisel active"]
    O --> Q
```

Sources: [foundryup/install:1-64](), [foundryup/foundryup:1-103](), [foundryup/foundryup:113-431]()

---

## Stage 1: Bootstrap Install Script

The bootstrap entry point is the script located at [foundryup/install]() which is run via:

```sh
curl -L https://foundry.paradigm.xyz | bash
```

This bootstrap script performs the following steps:

1. Creates the necessary directories `~/.foundry/bin/` and `~/.foundry/share/man/man1/`.  
2. Downloads the `foundryup` installation script from the Foundry GitHub repository raw URL and saves it as `~/.foundry/bin/foundryup`.  
3. Makes the `foundryup` script executable.  
4. Detects the user’s current shell and appends the `~/.foundry/bin` directory to the `PATH` environment variable in the appropriate shell profile file. This depends on the shell:  

| Shell  | Profile File Modified                         |
|--------|----------------------------------------------|
| `zsh`  | `${ZDOTDIR:-$HOME}/.zshenv`                   |
| `bash` | `~/.bashrc`                                   |
| `fish` | `~/.config/fish/config.fish`                   |
| `ash`  | `~/.profile`                                  |

If the shell cannot be detected, it prints a warning and requests manual PATH modification.

5. For macOS users, it warns if `libusb` is missing at common Homebrew install paths, a dependency needed for Ledger hardware wallet support.

After running this bootstrap, users must either source their updated profile file or start a new shell session to have `foundryup` available in their PATH.

After that, running `foundryup` installs the four Foundry binaries.

Sources: [foundryup/install:1-65]()

---

## Stage 2: The `foundryup` Script

The `foundryup` script (located at [foundryup/foundryup]()) is the command-line interface for managing Foundry versions and installations. It is a Bash script with versioning through the `FOUNDRYUP_INSTALLER_VERSION` variable.

The script provides the following core features:

- Install Foundry binaries from official releases or from source.
- Manage multiple installed versions of Foundry.
- Switch active Foundry version (`--use`).
- List installed versions.
- Update or self-update the `foundryup` manager itself.
- Support install from local paths for development.

The four main Foundry binaries managed are:

```bash
BINS=(forge cast anvil chisel)
```

### Directory Layout

The installation follows a directory structure under a root directory, which can be overridden by environment variables but defaults to `~/.foundry` (or `$XDG_CONFIG_HOME/.foundry`):

| Variable         | Default                | Purpose                                               |
|------------------|------------------------|------------------------------------------------------|
| `FOUNDRY_DIR`    | `~/.foundry`           | Root directory for all Foundry files                  |
| `FOUNDRY_BIN_DIR`| `~/.foundry/bin`       | Stores active binary symlinks and the `foundryup` script |
| `FOUNDRY_VERSIONS_DIR` | `~/.foundry/versions` | Stores installed versions of Foundry in subdirs       |
| `FOUNDRY_MAN_DIR`| `~/.foundry/share/man/man1` | Manual pages directory                                 |

**Directory Structure Diagram**

```mermaid
graph TD
    root["~/.foundry/\n(FOUNDRY_DIR)"]
    bin["bin/\n(FOUNDRY_BIN_DIR)"]
    versions["versions/\n(FOUNDRY_VERSIONS_DIR)"]
    man["share/man/man1/\n(FOUNDRY_MAN_DIR)"]

    root --> bin
    root --> versions
    root --> man

    bin --> foundryup_bin["foundryup"]
    bin --> forge_active["forge  (active)"]
    bin --> cast_active["cast   (active)"]
    bin --> anvil_active["anvil  (active)"]
    bin --> chisel_active["chisel (active)"]

    versions --> v_stable["latest/"]
    versions --> v_nightly["nightly/"]
    versions --> v_custom["foundry-rs-branch-foo/"]

    man --> forge_man["forge.1"]
    man --> cast_man["cast.1"]
    man --> anvil_man["anvil.1"]
    man --> chisel_man["chisel.1"]
```

The installed versions reside under the `versions/` directory named by their respective version tags (for example, `v1.7.0`, `nightly-<sha>`, or branch-based tags). Each version has its own folder containing all Foundry binaries for that release. The `bin` directory contains symlinks or copies of the active version’s binaries and the `foundryup` script itself.

Sources: [foundryup/foundryup:8-14](), [foundryup/foundryup:525-556]()

---

## Command-Line Flags

`foundryup` supports a variety of CLI flags, each with a single-character short option equivalent (unless noted).

| Flag              | Short | Description                                                                     |
|-------------------|--------|---------------------------------------------------------------------------------|
| `--help`          | `-h`   | Prints usage information                                                        |
| `--version`       | `-v`   | Prints the installer script version                                             |
| `--update`        | `-U`   | Updates `foundryup` itself to the latest version                               |
| `--install <ver>` | `-i`   | Installs a specific Foundry version (e.g., `latest`, `nightly`, `v1.7.0`)       |
| `--use <ver>`     | `-u`   | Switches active Foundry version to an already installed one                      |
| `--list`          | `-l`   | Lists all installed Foundry versions                                            |
| `--branch <name>` | `-b`   | Clone the git repository and build Foundry from the specified branch            |
| `--pr <number>`   | `-P`   | Clone and build from a GitHub pull request by number                            |
| `--commit <hash>` | `-C`   | Clone and build from a specific git commit                                      |
| `--repo <owner/repo>` | `-r` | Use a forked repository instead of the official one                            |
| `--path <dir>`    | `-p`   | Build and install Foundry from a local repository path                          |
| `--jobs <n>`      | `-j`   | Sets number of parallel jobs for the `cargo build` command                      |
| `--force`         | `-f`   | Skip SHA256 verification of downloaded binaries                                |
| `--arch <arch>`   | —      | Override detected architecture (e.g. `amd64`, `arm64`)                          |
| `--platform <plat>` | —     | Override detected platform (e.g. `linux`, `windows`, `darwin`)                  |

Sources: [foundryup/foundryup:35-63](), [foundryup/foundryup:434-463]()

---

## Install Modes

When running `foundryup` without `--path`, the install mode depends on flags:

**Install Mode Decision Diagram**

```mermaid
flowchart TD
    start["foundryup called"] --> check_path{"--path set?"}
    check_path -- yes --> local_build["Local path build mode\n(need_cmd cargo)\ncargo build --bins --release\nsymlink target/release/* to FOUNDRY_BIN_DIR"]
    check_path -- no --> check_repo{"FOUNDRYUP_REPO == foundry-rs/foundry\nAND no --branch/--commit?"}
    check_repo -- yes --> prebuilt["Pre-built binary mode\ndetect_platform_arch()\nDownload from GitHub Releases"]
    check_repo -- no --> source_build["Source build mode\n(need_cmd cargo)\ngit clone / checkout\ncargo build --bins --release\nMove to FOUNDRY_VERSIONS_DIR/<version>/\nuse()"]
    prebuilt --> attest["Download attestation.txt\nVerify SHA256 of each binary\n(skip if --force or no attestation)"]
    attest --> extract["Extract to FOUNDRY_VERSIONS_DIR/<tag>/"]
    extract --> use_fn["use()\ncp FOUNDRY_VERSIONS_DIR/<ver>/* to FOUNDRY_BIN_DIR/"]
```

Sources: [foundryup/foundryup:88-431]()

### Mode 1: Pre-built Binaries (Default)

If neither `--branch`, `--pr`, `--commit`, nor `--path` flags are set, `foundryup` downloads pre-built binaries from the Foundry GitHub releases associated with the specified or latest version tag.

- The function `detect_platform_arch()` detects the user’s OS and CPU architecture using `uname`. It sets `PLATFORM` (linux, darwin, windows) and `ARCHITECTURE` (amd64, arm64) accordingly. [foundryup/foundryup:594-626]()

- It constructs download URLs for the tarball or zip archive and an attestation text file used to verify package integrity.

- If the flag `--force` is not set, the script downloads an attestation file containing SHA256 hashes for each binary (`forge`, `cast`, `anvil`, `chisel`). It verifies these hashes against the downloaded binaries using Sigstore's transparency logs referenced in JSON metadata attached in the attestation. [foundryup/foundryup:137-244]()

- Upon successful verification, it extracts the archive into `~/.foundry/versions/<tag>/`, then copies or symlinks the binaries into `~/.foundry/bin/`, activating this version for use.

- The installer also downloads a tarball containing manual pages and extracts it to `~/.foundry/share/man/man1`.

Sources: [foundryup/foundryup:118-312]()

### Mode 2: Source Build (Branch/PR/Commit)

If the user passes `--branch`, `--pr`, or `--commit` flags, `foundryup` builds Foundry from source:

1. Requires both `cargo` (the Rust toolchain's build system) and `git`.  
2. Sets the environment variable `RUSTFLAGS="-C target-cpu=native"` for optimized compilation.  
3. Clones the specified GitHub repository and checks out the branch, pull request ref, or commit hash.  
4. Runs `cargo build --bins --release` to compile the four binaries.  
5. Installs the build output to a versioned subdirectory in `~/.foundry/versions/`.  
6. Updates the `~/.foundry/bin/` directory to point to this freshly built version.  

This mode allows developers and users to install bleeding-edge or customized versions of Foundry.

Sources: [foundryup/foundryup:372-431]()

### Mode 3: Local Path Build

If the `--path <dir>` flag is passed, `foundryup` builds Foundry directly out of a local source directory (e.g., your git clone):

- Requires `cargo` installed.  
- It ignores repository, branch, and version flags to avoid modifying the local repository checked out.  
- Changes directory into the given path and runs `cargo build --bins --release`.  
- Removes any existing binaries in `~/.foundry/bin/` and replaces them with symbolic links pointing into the local repository’s `target/release` folder.  
- This mode is primarily used during development or when testing local changes.  

Sources: [foundryup/foundryup:88-110](), [CONTRIBUTING.md:134-134]()

---

## Platform and Architecture Support

`foundryup` uses `uname`-based detection of the platform and architecture for installing the correct binaries or building with the correct targets.

- **Platforms supported**: Linux, macOS (Darwin), Windows (via MSYS/Cygwin).

- **Architectures supported**: `amd64` (x86_64), `arm64` (Apple Silicon/M1+).

- Users can override detection with `--platform`  and `--arch` flags if automatic detection fails.

These values are used to select the appropriate GitHub release assets from Foundry’s published binary archives.

Sources: [foundryup/foundryup:594-626]()

---

## NPM Distribution Channel

Foundry’s tooling is also distributed via NPM packages. The CI/CD pipeline publishes multi-platform binary packages named like `@foundry-rs/forge-linux-amd64`.

This distribution method is typically suitable for JavaScript/Node.js-centric environments or continuous integration setups preferring `npm install` for toolchains.

While this wiki page primarily covers the canonical Bash-based installer method, the NPM channel offers an alternative installation path.

Sources: [README.md:1-21](), [foundryup/foundryup:1-13]()

---

## Versioning in the Codebase

Foundry provides version information internally and through cheatcodes for Solidity tests:

- The internal version constant named `SEMVER_VERSION` within the Rust code tracks the semantic version string.  
- The cheatcode system exposes methods like `vm.getFoundryVersion()`, `vm.foundryVersionCmp(string)`, and `vm.foundryVersionAtLeast(string)` in Solidity tests to query and compare Foundry versions.  
- Version strings are normalized by stripping pre-release suffixes and build metadata to reliably compare only major.minor.patch components.

These mechanisms help test compatibility and allow tooling to adjust behavior based on Foundry’s version.

Sources: [crates/cheatcodes/src/version.rs:1-51](), [testdata/default/cheats/GetFoundryVersion.t.sol:6-64]()

---

## Uninstalling

To uninstall Foundry, the entire `.foundry` directory (default: `~/.foundry`) can be deleted:

```sh
rm -rf ~/.foundry
```

**Warning:** This directory can contain important persisted files, such as keystores and configurations. Back up any needed data before deleting.

Finally, remove `~/.foundry/bin` from your shell’s `PATH` by editing the relevant profile file (`~/.bashrc`, `~/.zshrc`, or others) and removing the line that appends it.

Sources: [foundryup/README.md:95-110]()

---

# Summary Diagram Connecting Natural Language to Code Entities

```mermaid
graph TD
   NL_Install["Natural Language: Install Foundry"]
   BS_Entry["Bootstrap Script\n(foundryup/install)"]
   FU_Script["foundryup Script\n(foundryup/foundryup)"]
   Dir_Struct["Directory Layout\n(~/.foundry/bin, versions/, man/)"]
   CLI_Flags["CLI Flags\n--install, --branch, --pr, --path, etc."]
   Builds["Build Modes\nLocal build, source build, pre-built binaries"]
   Platform["Platform Detection\nuname, arch detection"]
   Verify["Verification\nSHA256 attestation checking"]
   Npm_Channel["NPM Package Distribution"]
   Versioning["Versioning\nSEMVER_VERSION, cheatcodes"]

   NL_Install --> BS_Entry
   BS_Entry --> FU_Script
   FU_Script --> CLI_Flags
   FU_Script --> Dir_Struct
   FU_Script --> Builds
   FU_Script --> Platform
   FU_Script --> Verify
   NL_Install --> Npm_Channel
   NL_Install --> Versioning
```

Sources: All cited above.

---

# Detailed `foundryup` Installation Flow

```mermaid
flowchart TD
  start["User runs bootstrap script\ncurl ... | bash"]
  mkdir_bin["Create ~/.foundry/bin and ~/.foundry/share/man/man1"]
  dl_foundryup["Download foundryup script\nfrom GitHub raw URL"]
  set_exec["Set executable permission to foundryup"]
  update_path["Append ~/.foundry/bin to PATH\nin shell profile"]
  user_source["User reloads shell or sources profile"]
  user_runs_fu["User runs 'foundryup'"]
  parse_flags["Parse CLI flags in foundryup/foundryup"]
  check_mode{"Does --path flag exist?"}
  path_build["Local path build:\ncargo build --bins release\nsymlink to ~/.foundry/bin"]
  no_path_check_repo{"FOUNDRYUP_REPO==foundry-rs/foundry\nAND no --branch/--commit?"}
  prebuilt_mode["Pre-built binaries mode:\nDetect platform/arch\nDownload & verify release"]
  source_build_mode["Source build mode:\ngit clone + cargo build\ninstall to versions dir"]
  verify_attestation["Download and verify SHA256 attestation file"]
  extract_binaries["Extract archive to ~/.foundry/versions/<tag>/"]
  activate_ver["Copy binaries to ~/.foundry/bin"]
  finished["Foundry installed and active"]

  start --> mkdir_bin --> dl_foundryup --> set_exec --> update_path --> user_source --> user_runs_fu
  user_runs_fu --> parse_flags --> check_mode
  check_mode -- yes --> path_build --> activate_ver --> finished
  check_mode -- no --> no_path_check_repo
  no_path_check_repo -- yes --> prebuilt_mode --> verify_attestation --> extract_binaries --> activate_ver --> finished
  no_path_check_repo -- no --> source_build_mode --> activate_ver --> finished
```

Sources: [foundryup/install:1-64](), [foundryup/foundryup:1-431]()

---

This completes the full technical detail and code-oriented explanation for installing Foundry using `foundryup`, covering the install script, version manager script, directory layout, supported flags, platform detection, build modes, and distribution methods.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/anvil/Cargo.toml](crates/anvil/Cargo.toml)
- [crates/cast/Cargo.toml](crates/cast/Cargo.toml)
- [crates/cheatcodes/spec/Cargo.toml](crates/cheatcodes/spec/Cargo.toml)
- [crates/cheatcodes/src/config.rs](crates/cheatcodes/src/config.rs)
- [crates/chisel/Cargo.toml](crates/chisel/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/cli/src/opts/build/core.rs](crates/cli/src/opts/build/core.rs)
- [crates/cli/src/opts/build/mod.rs](crates/cli/src/opts/build/mod.rs)
- [crates/cli/src/opts/dependency.rs](crates/cli/src/opts/dependency.rs)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/common/src/lib.rs](crates/common/src/lib.rs)
- [crates/common/src/transactions/builder.rs](crates/common/src/transactions/builder.rs)
- [crates/config/Cargo.toml](crates/config/Cargo.toml)
- [crates/config/src/endpoints.rs](crates/config/src/endpoints.rs)
- [crates/config/src/etherscan.rs](crates/config/src/etherscan.rs)
- [crates/config/src/fix.rs](crates/config/src/fix.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/providers/mod.rs](crates/config/src/providers/mod.rs)
- [crates/config/src/providers/remappings.rs](crates/config/src/providers/remappings.rs)
- [crates/config/src/providers/warnings.rs](crates/config/src/providers/warnings.rs)
- [crates/config/src/utils.rs](crates/config/src/utils.rs)
- [crates/config/src/vyper.rs](crates/config/src/vyper.rs)
- [crates/config/src/warning.rs](crates/config/src/warning.rs)
- [crates/forge/Cargo.toml](crates/forge/Cargo.toml)
- [crates/forge/src/cmd/compiler.rs](crates/forge/src/cmd/compiler.rs)
- [crates/forge/tests/cli/cmd.rs](crates/forge/tests/cli/cmd.rs)
- [crates/forge/tests/cli/config.rs](crates/forge/tests/cli/config.rs)
- [crates/forge/tests/cli/main.rs](crates/forge/tests/cli/main.rs)
- [crates/forge/tests/cli/script.rs](crates/forge/tests/cli/script.rs)
- [docs/dev/output-channels.md](docs/dev/output-channels.md)

</details>



Foundry's configuration system provides a comprehensive and flexible mechanism for managing settings across its suite of Ethereum development tools. The `Config` struct represents the core configuration, assembled by merging multiple Figment providers with a defined precedence order including TOML configuration files, environment variables, and CLI arguments. This system supports profiles for environment-specific setups, RPC endpoint aliases, Etherscan verification configuration, and security controls such as filesystem access permissions. This page provides a full technical overview of the `foundry.toml` configuration system, the data flow, key structs and methods, and how configuration is integrated across all Foundry tools.

---

## Configuration Hierarchy and Loading Process

Foundry's configuration uses the [`figment`](https://docs.rs/figment) library as its backbone, enabling layered configuration sources to be composed into a single unified `Config` instance. The merging order is crucial because it determines which values override others.

The main sources of configuration, in order of increasing precedence, are:

1. **Built-in Defaults** — established by [`Config::default()`].
2. **Global Config File** — `~/.foundry/foundry.toml`.
3. **Local Config File** — `./foundry.toml` in the project root directory or one found by upward directory walking.
4. **Environment Variables** — variables prefixed with `FOUNDRY_` or `DAPP_`.
5. **CLI Arguments** — flags passed to the command-line tools with highest priority.

---

### Configuration Loading Data Flow

```mermaid
graph TD
    A["Config::load()"] --> B["Config::figment_with_root()"]
    B --> C["GlobalConfigProvider (DappHardhatDirProvider)"]
    C --> D["~/.foundry/foundry.toml (Global)"]
    B --> E["LocalConfigProvider (Search from root upwards)"]
    E --> F["./foundry.toml (Local)"]
    B --> G["Environment Variables Provider (FOUNDRY_*, DAPP_*)"]
    B --> H["CLI Arguments Provider"]
    B --> I["Merged Config Figment"]
    I --> J["Extracted Config Struct"]
```

- `Config::load()` triggers the setup of a Figment instance via `Config::figment_with_root()`.
- Default values are first wrapped by the global provider `DappHardhatDirProvider` that loads the global config under the home directory.
- The project root is resolved and searched for a local `foundry.toml` to add on top.
- Environment variables with `FOUNDRY_` and `DAPP_` prefixes are merged.
- Command-line argument providers have the final override.
- The resulting Figment instance is extracted into the strongly-typed `Config` struct.

This ensures seamless layering of configuration as users override project defaults with environment or CLI args.

Sources: [crates/config/src/lib.rs:710-750](), [crates/config/src/lib.rs:145-164]()

---

### Provider Precedence Chain Details

| Priority | Source               | Description                                         |
|----------|----------------------|-----------------------------------------------------|
| 1 (lowest) | `Config::default()`    | Hardcoded default values of all Config fields       |
| 2        | Global `foundry.toml` | User-wide config at `~/.foundry/foundry.toml`        |
| 3        | Local `foundry.toml`  | Project-specific config file, discovered hierarchically upwards from root |
| 4        | Env Variables        | Variables prefixed with `FOUNDRY_` and `DAPP_`         |
| 5 (highest) | CLI Arguments        | Command-line flags and options                         |

Sources: [crates/config/src/lib.rs:145-164](), [crates/config/src/utils.rs:58-71](), [crates/config/src/lib.rs:825-853]()

---

## foundry.toml Configuration File Structure

The `foundry.toml` file is the primary configuration file, written in TOML format with hierarchical profiles and standalone sections.

### Profile-based Structure

Profiles allow independent configurations for different development modes or environments. The main profiles include `default`, `hardhat`, and any user-defined ones.

```toml
[profile.default]
src = "src"
evm_version = "osaka"
optimizer = true

[profile.hardhat]
src = "contracts"
evm_version = "cancun"
optimizer = false
```

Profiles are defined under `[profile.<name>]` sections and support all config keys nesting.

---

### Standalone Sections

Certain sections are global and not tied to any profile, such as:

- `[rpc_endpoints]` — User-defined aliases for RPC URLs.
- `[etherscan]` — API keys and URLs for Etherscan-compatible explorers.
- `[fmt]`, `[lint]`, `[doc]`, `[fuzz]`, `[invariant]`, `[labels]`, `[soldeer]`, `[vyper]`, `[bind_json]` — Various subsystem configurations.

These are recognized as standalone sections via `Config::is_standalone_section` to be merged separately from profile data.

---

#### foundry.toml Logical Sections Diagram

```mermaid
graph TD
    A["foundry.toml"] --> B["Profile Sections"]
    A --> C["Standalone Sections"]
    B --> B1["[profile.default]"]
    B --> B2["[profile.hardhat]"]
    B --> B3["[profile.custom]"]
    C --> C1["[rpc_endpoints]"]
    C --> C2["[etherscan]"]
    C --> C3["[fmt]"]
    C --> C4["[lint]"]
    C --> C5["[doc]"]
    C --> C6["[fuzz]"]
    C --> C7["[invariant]"]
    C --> C8["[labels]"]
    C --> C9["[soldeer]"]
    C --> C10["[vyper]"]
    C --> C11["[bind_json]"]
```

Sources: [crates/config/src/lib.rs:686-700](), [crates/forge/tests/cli/config.rs:32-255]()

---

## Core Configuration Structure — `Config`

The `Config` struct represents the fully resolved configuration after merging providers. It uses `serde` for TOML (de)serialization and supports profiles and overrides.

### Key Fields in `Config`
- `profile: Profile` — The active profile being used (not serialized).
- `profiles: Vec<Profile>` — List of all declared profiles.
- Paths:
  - `src: PathBuf`
  - `test: PathBuf`
  - `script: PathBuf`
  - `out: PathBuf`
  - `libs: Vec<PathBuf>`
- Compilation Settings:
  - `solc: Option<SolcReq>` — Optional Solc version or path requirement.
  - `auto_detect_solc: bool` — Whether to auto-detect Solc version from pragma.
  - `optimizer: bool` — Enable/disable optimizer.
  - `optimizer_runs: usize` — Runs parameter for optimizer.
  - `evm_version: EvmVersion` — EVM version target.
  - `remappings: Vec<RelativeRemapping>` — Import path remappings.
  - `via_ir: bool` — Use incremental compilation pipeline (via Yul IR).
- Security and Access Control:
  - `ffi: bool` — Enables FFI cheatcode (allows unsafe host calls).
  - `fs_permissions: FsPermissions` — File system access control on permitted paths.
  - `script_execution_protection: bool` — Adds safety protections when running scripts.
- Testing & Runtime:
  - `fuzz: FuzzConfig` — Config for fuzzing.
  - `invariant: InvariantConfig` — Settings for invariant testing.
  - `symbolic: SymbolicConfig` — Symbolic execution parameters.
- RPC and Network:
  - `rpc_endpoints: RpcEndpoints` — Aliased RPC URLs.
- Verification:
  - `etherscan: EtherscanConfigs` — Chain-specific API keys and URLs.
- Output & Formatting:
  - `fmt: FormatterConfig` — Code formatting options.
  - `lint: LinterConfig` — Linting severities and exclusions.
  - `doc: DocConfig` — Documentation output settings.
- Misc:
  - `verbosity: u8` — Logging verbosity.
  - `broadcast: String` — Directory for broadcasting transaction artifacts.
  - Many more nuanced options for gas reporting, caching, snapshots, and experimental features.

---

### Config Struct Entity Mapping Diagram

```mermaid
graph TD
    subgraph "Code Entity Space"
        ConfigStruct["struct Config"]
        FuzzCfg["struct FuzzConfig"]
        InvCfg["struct InvariantConfig"]
        RpcEndpointsMap["struct RpcEndpoints"]
        FsPerms["struct FsPermissions"]
        EtherscanMap["struct EtherscanConfigs"]
    end

    subgraph "Natural Language / TOML Space"
        Paths["Path Settings (src, test, out, libs)"]
        Compiler["Compilation Settings (solc, optimizer, remappings)"]
        Testing["Testing (fuzz, invariant, symbolic)"]
        Net["Network (rpc_endpoints)"]
        Verif["Verification (etherscan API keys)"]
        Sec["Security (fs_permissions, ffi, script_execution_protection)"]
        OutputCaps["Output & Formatting (fmt, lint, doc)"]
    end

    Paths --- ConfigStruct
    Compiler --- ConfigStruct
    Testing --- FuzzCfg
    Testing --- InvCfg
    Testing --- ConfigStruct
    Net --- RpcEndpointsMap
    Verif --- EtherscanMap
    Sec --- FsPerms
    Sec --- ConfigStruct
    OutputCaps --- ConfigStruct

    ConfigStruct --> FuzzCfg
    ConfigStruct --> InvCfg
    ConfigStruct --> RpcEndpointsMap
    ConfigStruct --> EtherscanMap
    ConfigStruct --> FsPerms
```

Sources: [crates/config/src/lib.rs:175-567](), [crates/config/src/fuzz.rs:17-80](), [crates/config/src/invariant.rs:13-75](), [crates/config/src/etherscan.rs:64-68]()

---

### Example Minimal `foundry.toml`

```toml
[profile.default]
src = "src"
test = "test"
out = "out"
libs = ["lib"]
evm_version = "osaka"

[fuzz]
runs = 256
fail_on_revert = true

[rpc_endpoints]
mainnet = "https://eth-mainnet.g.alchemy.com/v2/${API_KEY}"

[fmt]
line_length = 120
tab_width = 4
```

Sources: [crates/forge/tests/cli/config.rs:32-255]()

---

## Configuration Categories (Selected Fields)

### Path Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `src` | `PathBuf` | `"src"` | Source Solidity contracts directory |
| `test` | `PathBuf` | `"test"` | Test contract directory |
| `script` | `PathBuf` | `"script"` | Scripts directory |
| `out` | `PathBuf` | `"out"` | Build artifacts output directory |
| `libs` | `Vec<PathBuf>` | `["lib"]` | Library import path directories |

Sources: [crates/config/src/lib.rs:204-215]()

---

### Compilation Settings

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `solc` | `Option<SolcReq>` | `None` | Solc version/path requirement (e.g., `0.8.19`) |
| `auto_detect_solc` | `bool` | `true` | Detect Solc version from source pragma by default |
| `optimizer` | `bool` | `false` | Enable Solidity optimizer |
| `optimizer_runs` | `usize` | `200` | Optimizer runs setting |
| `evm_version` | `EvmVersion` | `Osaka` | Target Ethereum Virtual Machine version |
| `via_ir` | `bool` | `false` | Use intermediate representation for compilation pipeline |
| `remappings` | `Vec<RelativeRemapping>` | `[]` | Import remappings for `forge` |

Sources: [crates/config/src/lib.rs:217-260](), [crates/forge/tests/cli/config.rs:52-59]()

---

### Security and Permissions

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `ffi` | `bool` | `false` | Enable FFI cheatcode execution (dangerous) |
| `fs_permissions` | `FsPermissions` | Allows reading `out/` by default | Controls host filesystem access to paths for cheatcodes |
| `script_execution_protection` | `bool` | `true` | Protect scripts from unsafe commands by default |

The `FsPermissions` struct defines fine-grained per-path access policies, such as read or write access for folders. This enforces sandboxing for cheatcodes that interact with the local filesystem to prevent unintended access or modification.

Sources: [crates/config/src/lib.rs:487-567](), [crates/cheatcodes/src/config.rs:132-156]()

---

## Profiles System

Profiles enable multiple configurations within one `foundry.toml`, useful for different environments (e.g., development, CI, production).

- The active profile is selected by the `profile` field or the environment variable `FOUNDRY_PROFILE`.
- Profiles are merged by the Figment framework on extraction.
- Profiles are discovered as `[profile.<name>]` sections.
  
### Profile Extraction Logic

```mermaid
graph TD
    A["Figment::from(Config)"] --> B["Figment::select(active_profile)"]
    B --> C["Data Merge from selected profile"]
    C --> D["Figment::extract::<Config>()"]
    
    subgraph "Key Functions"
        B1["Config::selected_profile()"]
        C1["Figment::select()"]
        D1["Figment::extract::<Config>()"]
    end
    
    B --- B1
    C --- C1
    D --- D1
```

Sources: [crates/config/src/lib.rs:674-678](), [crates/config/src/lib.rs:768-791]()

---

### Extends (Base Config)

Foundry supports configuration inheritance with the `extends` field.

- Can extend from another `foundry.toml` config file acting as a base.
- Supports either a string path or an object specifying path and merge strategy.
- Base files are not allowed to extend further (no recursive extends).

This mechanism enables modular and reusable configuration setups across projects.

Sources: [crates/config/src/lib.rs:198-202](), [crates/extend.rs:11-30]()

---

## RPC Endpoint Aliases

RPC endpoints are aliased in the standalone `[rpc_endpoints]` section.

- Allows defining friendly names for RPC URLs.
- Supports environment variable interpolation like `${API_KEY}`.
- Examples:

```toml
[rpc_endpoints]
mainnet = "https://eth-mainnet.alchemyapi.io/v2/${API_KEY}"
optimism = "${OPTIMISM_RPC_URL}"
```

These endpoints are parsed into `RpcEndpoints` and resolved with fallback using `interpolate()` utilities.

Sources: [crates/config/src/endpoints.rs:61-65](), [crates/config/src/resolve.rs]()

---

## Etherscan Configuration

The `[etherscan]` section maps Etherscan-compatible API keys and optionally custom URLs for supported chains.

- Supports specifying keys per-chain.
- Can override default explorer endpoints.
- Example:

```toml
[etherscan]
mainnet = { key = "${ETHERSCAN_API_KEY}" }
optimism = { key = "${OPTIMISM_ETHERSCAN_API_KEY}", url = "https://api-optimistic.etherscan.io/api" }
```

The keys and URLs are encapsulated in `EtherscanConfigs` and resolved accordingly.

Sources: [crates/config/src/etherscan.rs:168-179]()

---

## How Config is Used Across Tools

### Forge

- Loads `Config` for project compilation.
- Configures the build process, compiler versions, optimizer settings.
- Uses config-based RPC endpoints for testing and scripting.
- Uses caching and fuzz/invariant/symbolic execution configurations.

### Cast

- Uses `Config` to resolve RPC aliases and parameters.
- Reads profile-based configurations for RPC call defaults.
- Supports environment overrides.

### Cheatcodes

- Derives `CheatsConfig` from `Config`.
- Uses `fs_permissions` and `ffi` settings to restrict cheatcode capabilities.
- Ensures runtime safety bounds based on user config.

---

### Config and Tool Integration Diagram

```mermaid
graph TD
    Config["foundry_config::Config"]
    Forge["forge CLI"]
    Cast["cast CLI"]
    Cheatcodes["cheatcodes crate"]

    Config -->|Project compilation, EVM options| Forge
    Config -->|RPC endpoint resolution| Cast
    Config -->|Security boundaries (FS, FFI)| Cheatcodes
```

Sources: [crates/cheatcodes/src/config.rs:67-104](), [crates/config/src/endpoints.rs:62-65](), [crates/config/src/lib.rs:145-750]()

---

# Summary

Foundry’s configuration system centers around the `Config` struct, built by merging default values, global and local `foundry.toml` files, environment variables, and command-line arguments using the Figment provider composition technique. It supports profile-based configurations for different workflows, RPC endpoint aliasing, and Etherscan API management. Extensive security options restrict filesystem and external process access during testing and scripting. The unified `Config` is consumed by all Foundry CLI tools and core crates for consistent, predictable environment setup.

---

# References

- Source: [crates/config/src/lib.rs:145-164, 175-567, 686-700, 710-791]()
- Source: [crates/config/src/utils.rs:58-71]()
- Source: [crates/config/src/etherscan.rs:64-179]()
- Source: [crates/config/src/endpoints.rs:61-65]()
- Source: [crates/config/src/resolve.rs]()
- Source: [crates/forge/tests/cli/config.rs:32-255]()
- Source: [crates/cheatcodes/src/config.rs:67-104]()

---

# Page: Core Tools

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

# Page: Forge

# Forge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/anvil/src/args.rs](crates/anvil/src/args.rs)
- [crates/anvil/src/opts.rs](crates/anvil/src/opts.rs)
- [crates/cast/src/cmd/artifact.rs](crates/cast/src/cmd/artifact.rs)
- [crates/cast/src/cmd/constructor_args.rs](crates/cast/src/cmd/constructor_args.rs)
- [crates/cast/src/cmd/creation_code.rs](crates/cast/src/cmd/creation_code.rs)
- [crates/cast/src/cmd/interface.rs](crates/cast/src/cmd/interface.rs)
- [crates/cast/src/cmd/storage.rs](crates/cast/src/cmd/storage.rs)
- [crates/cast/tests/fixtures/interface_inherited_struct.json](crates/cast/tests/fixtures/interface_inherited_struct.json)
- [crates/chisel/src/args.rs](crates/chisel/src/args.rs)
- [crates/chisel/tests/it/repl/session.rs](crates/chisel/tests/it/repl/session.rs)
- [crates/cli/src/json.rs](crates/cli/src/json.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/cli/src/opts/build/utils.rs](crates/cli/src/opts/build/utils.rs)
- [crates/cli/src/opts/global.rs](crates/cli/src/opts/global.rs)
- [crates/cli/src/utils/abi.rs](crates/cli/src/utils/abi.rs)
- [crates/common/src/abi.rs](crates/common/src/abi.rs)
- [crates/common/src/calc.rs](crates/common/src/calc.rs)
- [crates/common/src/compile.rs](crates/common/src/compile.rs)
- [crates/config/src/fmt.rs](crates/config/src/fmt.rs)
- [crates/config/src/inline/natspec.rs](crates/config/src/inline/natspec.rs)
- [crates/doc/README.md](crates/doc/README.md)
- [crates/doc/src/builder.rs](crates/doc/src/builder.rs)
- [crates/doc/src/hir_ext.rs](crates/doc/src/hir_ext.rs)
- [crates/doc/src/render.rs](crates/doc/src/render.rs)
- [crates/fmt/README.md](crates/fmt/README.md)
- [crates/fmt/src/state/common.rs](crates/fmt/src/state/common.rs)
- [crates/fmt/src/state/mod.rs](crates/fmt/src/state/mod.rs)
- [crates/fmt/src/state/sol.rs](crates/fmt/src/state/sol.rs)
- [crates/fmt/testdata/EmitStatement/120.fmt.sol](crates/fmt/testdata/EmitStatement/120.fmt.sol)
- [crates/fmt/testdata/EmitStatement/fmt.sol](crates/fmt/testdata/EmitStatement/fmt.sol)
- [crates/fmt/testdata/EmitStatement/original.sol](crates/fmt/testdata/EmitStatement/original.sol)
- [crates/fmt/testdata/FunctionDefinition/all-params.fmt.sol](crates/fmt/testdata/FunctionDefinition/all-params.fmt.sol)
- [crates/fmt/testdata/ImportDirective/namespace-import-prefer-glob.fmt.sol](crates/fmt/testdata/ImportDirective/namespace-import-prefer-glob.fmt.sol)
- [crates/fmt/testdata/ImportDirective/namespace-import-prefer-plain.fmt.sol](crates/fmt/testdata/ImportDirective/namespace-import-prefer-plain.fmt.sol)
- [crates/fmt/testdata/ImportDirective/namespace-import-preserve.fmt.sol](crates/fmt/testdata/ImportDirective/namespace-import-preserve.fmt.sol)
- [crates/fmt/testdata/RevertNamedArgsStatement/bracket-spacing.fmt.sol](crates/fmt/testdata/RevertNamedArgsStatement/bracket-spacing.fmt.sol)
- [crates/fmt/testdata/RevertNamedArgsStatement/fmt.sol](crates/fmt/testdata/RevertNamedArgsStatement/fmt.sol)
- [crates/fmt/testdata/TryStatement/fmt.sol](crates/fmt/testdata/TryStatement/fmt.sol)
- [crates/fmt/testdata/TryStatement/original.sol](crates/fmt/testdata/TryStatement/original.sol)
- [crates/forge/src/args.rs](crates/forge/src/args.rs)
- [crates/forge/src/cmd/bind.rs](crates/forge/src/cmd/bind.rs)
- [crates/forge/src/cmd/bind_json.rs](crates/forge/src/cmd/bind_json.rs)
- [crates/forge/src/cmd/build.rs](crates/forge/src/cmd/build.rs)
- [crates/forge/src/cmd/clone.rs](crates/forge/src/cmd/clone.rs)
- [crates/forge/src/cmd/eip712.rs](crates/forge/src/cmd/eip712.rs)
- [crates/forge/src/cmd/geiger.rs](crates/forge/src/cmd/geiger.rs)
- [crates/forge/src/cmd/init.rs](crates/forge/src/cmd/init.rs)
- [crates/forge/src/cmd/install.rs](crates/forge/src/cmd/install.rs)
- [crates/forge/src/cmd/lint.rs](crates/forge/src/cmd/lint.rs)
- [crates/forge/src/cmd/remove.rs](crates/forge/src/cmd/remove.rs)
- [crates/forge/src/cmd/snapshot.rs](crates/forge/src/cmd/snapshot.rs)
- [crates/forge/src/cmd/test/summary.rs](crates/forge/src/cmd/test/summary.rs)
- [crates/forge/src/cmd/update.rs](crates/forge/src/cmd/update.rs)
- [crates/forge/src/gas_report.rs](crates/forge/src/gas_report.rs)
- [crates/forge/src/lib.rs](crates/forge/src/lib.rs)
- [crates/forge/src/lockfile.rs](crates/forge/src/lockfile.rs)
- [crates/forge/src/mutation/orchestrator.rs](crates/forge/src/mutation/orchestrator.rs)
- [crates/forge/src/opts.rs](crates/forge/src/opts.rs)
- [crates/forge/tests/cli/bind.rs](crates/forge/tests/cli/bind.rs)
- [crates/forge/tests/cli/bind_json.rs](crates/forge/tests/cli/bind_json.rs)
- [crates/forge/tests/cli/build.rs](crates/forge/tests/cli/build.rs)
- [crates/forge/tests/cli/debug.rs](crates/forge/tests/cli/debug.rs)
- [crates/forge/tests/cli/doc.rs](crates/forge/tests/cli/doc.rs)
- [crates/forge/tests/cli/eip712.rs](crates/forge/tests/cli/eip712.rs)
- [crates/forge/tests/cli/inline_config.rs](crates/forge/tests/cli/inline_config.rs)
- [crates/forge/tests/cli/install.rs](crates/forge/tests/cli/install.rs)
- [crates/forge/tests/cli/json.rs](crates/forge/tests/cli/json.rs)
- [crates/forge/tests/cli/lint.rs](crates/forge/tests/cli/lint.rs)
- [crates/forge/tests/cli/test_cmd/mutation.rs](crates/forge/tests/cli/test_cmd/mutation.rs)
- [crates/linking/src/lib.rs](crates/linking/src/lib.rs)
- [crates/lint/src/linter/mod.rs](crates/lint/src/linter/mod.rs)
- [crates/lint/src/sol/mod.rs](crates/lint/src/sol/mod.rs)
- [crates/sol-macro-gen/Cargo.toml](crates/sol-macro-gen/Cargo.toml)
- [crates/sol-macro-gen/src/sol_macro_gen.rs](crates/sol-macro-gen/src/sol_macro_gen.rs)

</details>



## Purpose and Scope

This page covers the `forge` CLI binary, detailing its subcommand catalog, the compilation pipeline powered by `ProjectCompiler` and `BuildOpts`, contract size reporting with `SizeReport` and compliance with EIP-170/EIP-3860 bytecode size limits. It includes the typical flows for `forge build` and `forge test`, highlighting the role of the `DynamicTestLinkingPreprocessor`. Additionally, this page documents several ancillary commands: `forge lint`, `forge doc`, `forge fmt`, `forge inspect`, `forge snapshot`, and gas reporting.

For detailed information on Foundry's testing subsystem—test running, fuzzing, coverage, scripting, and contract verification—refer to the dedicated pages listed in the overview.

---

## CLI Entrypoint

The `forge` executable's main is located in [crates/forge/bin/main.rs:1-15](), where it performs essential environment setup and dispatches CLI commands. It follows this sequence:

1. **Common Setup**: Initializes the environment by installing cryptographic providers, loading `.env` files, and enabling colorized output using `common_setup()` ([crates/cli/src/utils/mod.rs:170-176]()).

2. **Logging**: Installs a tracing subscriber with the `subscriber()` function ([crates/cli/src/utils/mod.rs:86-91]()).

3. **Argument Parsing & Dispatch**: Parses arguments into the `Forge` struct which contains `GlobalArgs` and subcommand variants. Dispatch logic executes the corresponding subcommand's `run()` method.

The CLI framework uses `GlobalArgs` ([crates/cli/src/opts/global.rs]()) to provide flags like verbosity, JSON output, and quiet mode, shared across all Foundry CLI tools.

Sources: [crates/forge/bin/main.rs:1-15](), [crates/cli/src/utils/mod.rs:86-176](), [crates/cli/src/opts/global.rs]()

---

## ForgeSubcommand Catalog

The subcommands of `forge` are grouped in the `ForgeSubcommand` enum, mapping directly to CLI functions:

| Variant     | Arg Type       | Purpose                                               | File Reference                                      |
|-------------|----------------|-----------------------------------------------------|-----------------------------------------------------|
| `Build` / `Compile` | `BuildArgs`    | Compile contracts                                  | [crates/forge/src/cmd/build.rs:38-151]()            |
| `Test`       | `TestArgs`     | Run the full test suite (unit, fuzz, invariant)      | [crates/forge/src/cmd/test.rs]()                     |
| `Script`     | `ScriptArgs`   | Execute deployment and interaction scripts          | [crates/forge/src/cmd/script.rs]()                   |
| `Coverage`   | `CoverageArgs` | Measure test coverage                                | [crates/forge/src/cmd/coverage.rs]()                 |
| `Snapshot`   | `GasSnapshotArgs` | Capture and compare gas snapshots                 | [crates/forge/src/cmd/snapshot.rs:28-143]()          |
| `Fmt`        | `FmtArgs`      | Formatting solidity source files                     | [crates/forge/src/cmd/fmt.rs]()                       |
| `Lint`       | `LintArgs`     | Lint solidity code with static analysis              | [crates/forge/src/cmd/lint.rs:1-260]()                |
| `Doc`        | `DocArgs`      | Generate NatSpec documentation                        | [crates/doc/src/builder.rs:18-144]()                  |
| `Inspect`    | `InspectArgs`  | Inspect a contract's artifact fields                  | [crates/forge/src/cmd/inspect.rs]()                   |
| `Bind`       | `BindArgs`     | Generate Rust bindings from Solidity ABI              | [crates/sol-macro-gen/src/sol_macro_gen.rs:25-70]()  |
| `Selectors`  | `SelectorsArgs`| Manage function selectors (upload/fetch)             | [crates/forge/src/cmd/selectors.rs]()                 |

### Forge CLI Dispatch (Code Entity Space)

```mermaid
graph TD
    A["Forge::parse()"]
    A --> B{"ForgeSubcommand"}
    B -- "BuildArgs" --> C["build.rs::BuildArgs::run()"]
    B -- "TestArgs" --> T["test.rs::TestArgs::run()"]
    B -- "LintArgs" --> D["lint.rs::LintArgs::run()"]
    B -- "FmtArgs" --> E["fmt.rs::FmtArgs::run()"]
    B -- "BindArgs" --> F["bind.rs::BindArgs::run()"]
    B -- "SnapshotArgs" --> S["snapshot.rs::GasSnapshotArgs::run()"]
    
    C --> PC["ProjectCompiler::compile()"]
    PC --> DTP["DynamicTestLinkingPreprocessor"]
    D --> L["SolidityLinter::run()"]
    F --> M["MultiSolMacroGen::generate_bindings()"]
```

Sources: [crates/forge/src/cmd/build.rs:38-151](), [crates/forge/src/cmd/test.rs](), [crates/sol-macro-gen/src/sol_macro_gen.rs:25-70](), [crates/forge/src/cmd/lint.rs:1-260](), [crates/forge/src/cmd/snapshot.rs:28-143]()

---

## Compilation System

### BuildOpts

`BuildOpts` is the primary configuration structure for compilation arguments and options. It merges data from config files (`foundry.toml`), environment variables, and CLI flags using `figment::Provider`. It controls compiler versions, optimization, caching, remappings, and filtering of source files [crates/cli/src/opts/build/core.rs:23-163]().

Key aspects:

- **Cache control**: `--force` clears the build cache, `--no-cache` disables cache usage.
- **Compiler settings**: Supports setting solc version (`--use`), enabling intermediate representation (`--via-ir`), and severity levels (`--deny`).
- **Filtering**: `--skip` option excludes specific files or directories from builds.

### ProjectCompiler

`ProjectCompiler` ([crates/common/src/compile.rs:41-220]()) wraps the underlying `foundry_compilers::Project` compiler. It manages compilation settings such as printing contract names and sizes, respecting size limits, handling quiet output, and enabling dynamic test linking.

Primary workflow of `ProjectCompiler::compile()`:

1. **Input Gathering**: Collects source files from project paths or supplied file lists [lines 176-181].
2. **Dynamic Test Linking**: If enabled, applies `DynamicTestLinkingPreprocessor` to preprocess tests for linker-compatible builds [lines 185-187].
3. **Compilation Execution**: Runs compilation inside a reporter UI providing spinners and progress output [lines 203-211].
4. **Output Handling**: Processes compilation results and conditionally prints contract names or size reports [lines 218-221].

### DynamicTestLinkingPreprocessor

This preprocessor dynamically resolves and links test contracts at compile time, enabling complex test setups involving separate linked libraries.

### Compilation and Size Reporting (Natural Language to Code)

```mermaid
graph LR
    subgraph "Compilation Pipeline"
        A["BuildArgs"] --> B["ProjectCompiler"]
        B --> C["DynamicTestLinkingPreprocessor"]
        C --> D["foundry_compilers::ProjectCompiler"]
    end
    subgraph "Reporting"
        D --> E["ProjectCompileOutput"]
        E --> F["SizeReport::from_module()"]
        F --> G["ContractSizeLimits"]
    end
```

Sources: [crates/common/src/compile.rs:41-220](), [crates/cli/src/opts/build/core.rs:23-163](), [crates/forge/src/cmd/build.rs:88-151]()

---

## SizeReport and EIP Size Limits

Forge enforces Ethereum protocol size limits on contract bytecode as defined by:

- **EIP-170 (Runtime Code Size Limit)**: Caps runtime bytecode at 24,576 bytes.
- **EIP-3860 (Initcode Size Limit)**: Caps creation/init code at 49,152 bytes.

The size limits are encapsulated by `ContractSizeLimits` [crates/common/src/compile.rs:502-530](). Forge computes the runtime and initcode sizes during compilation, and generates a `SizeReport` with margins and compliance status [crates/common/src/compile.rs:418-475]().

If a contract exceeds these limits, and the `--ignore-eip-3860` flag is not active, the compilation fails with an error referring to the violating contract.

### Size Report Output Sample

Forge prints a table reporting:

| Contract      | Runtime Size (B) | Initcode Size (B) | Runtime Margin (B) | Initcode Margin (B) |
|---------------|------------------|-------------------|--------------------|---------------------|
| LargeContract | 62               | 50,125            | 24,514             | -973                |

Negative margin values indicate limit violations.

Sources: [crates/common/src/compile.rs:418-530](), [crates/forge/tests/cli/build.rs:74-160]()

---

## Command Flows: forge build and forge test

### forge build

- The `build` subcommand parses `BuildArgs` to form a `BuildOpts` config.
- It loads the Foundry project configuration, installs any missing dependencies, and verifies lock file consistency.
- Sources are filtered by provided paths or filters.
- Compilation is executed using the `ProjectCompiler` pipeline configured by the `BuildOpts` and filtering flags.
- Post-compilation, contract selectors are cached for downstream commands.
- If enabled and there are no compiler errors, `forge lint` is run automatically as a post-build step using the `SolidityLinter`.
- Output can be rendered in JSON or human-readable format depending on environment flags.

### forge test

- Runs the test command which internally uses the `ProjectCompiler` to compile contracts with dynamic linking enabled if configured.
- The compilation includes preprocessing to support linked test contracts.
- Following compilation, tests are discovered and executed (see testing framework pages for detail).
- Test runs may generate gas usage outputs or test coverage results integrated into the flow.

Sources: [crates/forge/src/cmd/build.rs:88-151](), [crates/forge/tests/cli/build.rs:6-159]()

---

## DynamicTestLinkingPreprocessor

`DynamicTestLinkingPreprocessor` is a key component of the compilation phase that enables dynamic detection and linking of test contracts during project compilation [crates/common/src/compile.rs:153-190](). When enabled, it preprocesses Solidity sources to handle internal references and linkage for testing, ensuring modular test contracts are properly compiled and linked.

---

## Forge Lint

The `forge lint` command provides robust static analysis for Solidity code using `SolidityLinter` [crates/lint/src/sol/mod.rs:67-183]().

Features:

- **Severity Levels**: Supports rule severities High, Medium, Low, Info, Gas, and CodeSize.
- **Lint Passes**: Divided into early passes (operating on syntax and AST) and late passes (operating on semantic or HIR).
- **Configuration**: Users can include/exclude specific lint rules, and disable lints via inline comments (`// forge-lint: disable-next-line`).
- **File Filtering**: Applies linting only to specified or non-skipped files.

### Lint Command Flow

1. Resolves configuration including severity filters and ignore globs.
2. Applies the linter across project source files and optionally external tests.
3. Outputs lint findings in human-readable or JSON format.

The linter integration is also invoked automatically during `forge build` post-compilation unless skipped.

Sources: [crates/forge/src/cmd/lint.rs:1-260](), [crates/lint/src/sol/mod.rs:67-183](), [crates/forge/tests/cli/lint.rs:1-275]()

---

## Forge Fmt

The `forge fmt` command formats Solidity source files uniformly. It uses a pretty-printer state machine:

- Uses the `State` struct ([crates/fmt/src/state/mod.rs:99-225]()) to track formatting context.
- Supports sorting import statements, canonicalizing spacing, indentation, and other stylistic rules.
- Respects configurable formatting styles from `foundry.toml`.

`forge fmt` is implemented in [crates/forge/src/cmd/fmt.rs]() and is integrated with reading and rewriting source files based on the formatting state.

Sources: [crates/forge/src/cmd/fmt.rs](), [crates/fmt/src/state/mod.rs:20-200]()

---

## Forge Doc

`forge doc` generates NatSpec-based documentation pages, with sources annotated from Solidity comments.

- Uses the `DocBuilder` struct ([crates/doc/src/builder.rs:18-144]()) which collects source files from project and optional external libraries.
- Supports configuration of output directory, repository URLs for git source links, and deployment directory information.
- Employs parallel rendering for source files using Rayon.
- It handles errors gracefully and logs warnings for sources missing ASTs or compilation steps.

Sources: [crates/doc/src/builder.rs:18-144](), [crates/forge/src/cmd/doc.rs]()

---

## Forge Inspect

`forge inspect` extracts specific fields from a compiled contract's artifact, such as the ABI, storage layout, or metadata.

- Implemented in [crates/forge/src/cmd/inspect.rs]() 
- Allows querying for individual contracts or all in the project.
- Outputs results in JSON or text formats for developer inspection or tooling.

Sources: [crates/forge/src/cmd/inspect.rs]()

---

## Forge Snapshot

`forge snapshot` captures a stable gas usage snapshot of test runs to track gas usage regressions.

- Ensures a deterministic fuzz seed (defaults to a static one if unset).
- Runs tests and collects gas usage statistics for functions and transactions.
- Supports comparing or diffing snapshots against a baseline file (`.gas-snapshot` by default).
- Can output in table or JSON formats, and supports filtering and sorting options.

The snapshot command implementation is in [crates/forge/src/cmd/snapshot.rs:28-143]().

Sources: [crates/forge/src/cmd/snapshot.rs:28-143](), [crates/cli/src/utils/mod.rs:43-46]()

---

## Gas Reporting

Forge's gas reporting aggregates execution traces to produce detailed gas cost tables per contract function.

- `GasReport` ([crates/forge/src/gas_report.rs:20-144]()) collects gas metrics from transaction traces.
- Filters contracts and functions based on config options and user filters.
- Calculates min, max, mean, and median gas values per function.
- Handles contracts created in calls separately for initialization cost.
- Outputs data as formatted tables or JSON, adhering to shell environment output preferences.

Gas reports include integration with function signature decoders and OpenChain selector mechanisms.

### Gas Reporting Flow (Natural Language to Code)

```mermaid
graph LR
    A["Test Outcome (CallTraceArena)"] --> B["GasReport::analyze()"]
    B --> C["CallTraceDecoder::decode_function()"]
    C --> D["ContractInfo Update"]
    D --> E["GasReport::finalize()"]
    E --> F["Output (Table or JSON)"]
```

Sources: [crates/forge/src/gas_report.rs:1-170](), [crates/forge/src/cmd/build.rs:90-150](), [crates/common/src/selectors.rs:35-200]()

---

# Summary Diagram: Forge Components (Natural Language to Code Entities)

```mermaid
graph TD
    Forge_CLI["forge CLI"]
    Forge_Subcommands["ForgeSubcommand Enum"]

    # Compilation System
    BuildArgs["BuildArgs / BuildOpts"]
    ProjectCompiler["ProjectCompiler"]
    DynamicTestLinker["DynamicTestLinkingPreprocessor"]

    # Auxiliary Commands
    SolidityLinter["SolidityLinter (forge lint)"]
    DocBuilder["DocBuilder (forge doc)"]
    FmtState["State (forge fmt)"]
    InspectCmd["InspectArgs (forge inspect)"]
    GasSnapshot["GasSnapshotArgs (forge snapshot)"]
    GasReport["GasReport"]

    # Execution Flows
    Forge_CLI --> Forge_Subcommands
    Forge_Subcommands --> BuildArgs
    BuildArgs --> ProjectCompiler
    ProjectCompiler --> DynamicTestLinker

    Forge_Subcommands --> SolidityLinter
    Forge_Subcommands --> DocBuilder
    Forge_Subcommands --> FmtState
    Forge_Subcommands --> InspectCmd
    Forge_Subcommands --> GasSnapshot
    GasSnapshot --> GasReport
```

---

# Conclusion

`forge` is a rich and versatile CLI tool integrating a robust Solidity compilation pipeline, dynamic linking, testing, linting, formatting, documentation generation, artifact inspection, and sophisticated gas reporting. The underlying architecture leverages `ProjectCompiler` and the `foundry_compilers` suite, enriched with Foundry's custom preprocessors and analysis tools to provide a seamless Solidity development environment.

For advanced usage and extensibility, users are encouraged to explore the linked detailed pages on testing, fuzzing, coverage, and verification.

---

**Sources:**  
- [crates/forge/src/cmd/build.rs:38-151]()  
- [crates/common/src/compile.rs:41-220]()  
- [crates/forge/src/cmd/lint.rs:1-260]()  
- [crates/lint/src/sol/mod.rs:67-183]()  
- [crates/forge/src/gas_report.rs:1-170]()  
- [crates/forge/src/cmd/snapshot.rs:28-143]()  
- [crates/sol-macro-gen/src/sol_macro_gen.rs:25-70]()  
- [crates/forge/bin/main.rs:1-15]()  
- [crates/cli/src/utils/mod.rs:86-176]()  
- [crates/doc/src/builder.rs:18-144]()  
- [crates/fmt/src/state/mod.rs:20-200]()

---

# Page: Cast

# Cast

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/anvil/bin/main.rs](crates/anvil/bin/main.rs)
- [crates/cast/bin/main.rs](crates/cast/bin/main.rs)
- [crates/cast/src/args.rs](crates/cast/src/args.rs)
- [crates/cast/src/cmd/batch_mktx.rs](crates/cast/src/cmd/batch_mktx.rs)
- [crates/cast/src/cmd/batch_send.rs](crates/cast/src/cmd/batch_send.rs)
- [crates/cast/src/cmd/create2.rs](crates/cast/src/cmd/create2.rs)
- [crates/cast/src/cmd/erc20.rs](crates/cast/src/cmd/erc20.rs)
- [crates/cast/src/cmd/keychain.rs](crates/cast/src/cmd/keychain.rs)
- [crates/cast/src/cmd/mktx.rs](crates/cast/src/cmd/mktx.rs)
- [crates/cast/src/cmd/mod.rs](crates/cast/src/cmd/mod.rs)
- [crates/cast/src/cmd/receive_policy.rs](crates/cast/src/cmd/receive_policy.rs)
- [crates/cast/src/cmd/send.rs](crates/cast/src/cmd/send.rs)
- [crates/cast/src/cmd/tempo.rs](crates/cast/src/cmd/tempo.rs)
- [crates/cast/src/cmd/tempo_policy_args.rs](crates/cast/src/cmd/tempo_policy_args.rs)
- [crates/cast/src/cmd/tip20/create.rs](crates/cast/src/cmd/tip20/create.rs)
- [crates/cast/src/cmd/tip20/logo.rs](crates/cast/src/cmd/tip20/logo.rs)
- [crates/cast/src/cmd/tip20/mine.rs](crates/cast/src/cmd/tip20/mine.rs)
- [crates/cast/src/cmd/tip20/mod.rs](crates/cast/src/cmd/tip20/mod.rs)
- [crates/cast/src/cmd/tip403.rs](crates/cast/src/cmd/tip403.rs)
- [crates/cast/src/cmd/vaddr/create.rs](crates/cast/src/cmd/vaddr/create.rs)
- [crates/cast/src/cmd/wallet/mod.rs](crates/cast/src/cmd/wallet/mod.rs)
- [crates/cast/src/cmd/wallet/session.rs](crates/cast/src/cmd/wallet/session.rs)
- [crates/cast/src/lib.rs](crates/cast/src/lib.rs)
- [crates/cast/src/opts.rs](crates/cast/src/opts.rs)
- [crates/cast/src/tempo.rs](crates/cast/src/tempo.rs)
- [crates/cast/src/tx.rs](crates/cast/src/tx.rs)
- [crates/cast/tests/cli/keychain.rs](crates/cast/tests/cli/keychain.rs)
- [crates/cast/tests/cli/main.rs](crates/cast/tests/cli/main.rs)
- [crates/cast/tests/cli/tempo.rs](crates/cast/tests/cli/tempo.rs)
- [crates/chisel/bin/main.rs](crates/chisel/bin/main.rs)
- [crates/cli/src/opts/tempo.rs](crates/cli/src/opts/tempo.rs)
- [crates/cli/src/utils/tempo.rs](crates/cli/src/utils/tempo.rs)
- [crates/common/fmt/Cargo.toml](crates/common/fmt/Cargo.toml)
- [crates/common/fmt/src/dynamic.rs](crates/common/fmt/src/dynamic.rs)
- [crates/common/fmt/src/lib.rs](crates/common/fmt/src/lib.rs)
- [crates/common/fmt/src/ui.rs](crates/common/fmt/src/ui.rs)
- [crates/common/src/constants.rs](crates/common/src/constants.rs)
- [crates/common/src/provider/mpp/keys.rs](crates/common/src/provider/mpp/keys.rs)
- [crates/common/src/provider/mpp/ws.rs](crates/common/src/provider/mpp/ws.rs)
- [crates/common/src/tempo/auth.rs](crates/common/src/tempo/auth.rs)
- [crates/common/src/tempo/keystore.rs](crates/common/src/tempo/keystore.rs)
- [crates/common/src/tempo/mod.rs](crates/common/src/tempo/mod.rs)
- [crates/common/src/tempo/registry.rs](crates/common/src/tempo/registry.rs)
- [crates/common/src/tempo/session.rs](crates/common/src/tempo/session.rs)
- [crates/common/src/tempo/session_policy.rs](crates/common/src/tempo/session_policy.rs)
- [crates/common/src/tempo/test_utils.rs](crates/common/src/tempo/test_utils.rs)
- [crates/common/src/tempo/tests.rs](crates/common/src/tempo/tests.rs)
- [crates/evm/networks/Cargo.toml](crates/evm/networks/Cargo.toml)
- [crates/evm/networks/src/lib.rs](crates/evm/networks/src/lib.rs)
- [crates/forge/bin/main.rs](crates/forge/bin/main.rs)
- [crates/forge/src/cmd/create.rs](crates/forge/src/cmd/create.rs)
- [crates/forge/tests/cli/create.rs](crates/forge/tests/cli/create.rs)

</details>



Cast is Foundry's command-line tool designed as a versatile "Swiss Army knife" for Ethereum interactions. It provides facilities to query blockchain data, perform ABI encoding/decoding, construct and send various kinds of transactions (including Ethereum and Tempo networks), manage wallets, and interact with ENS and other utilities.

This page documents Cast's CLI architecture, core library, subcommands with categories, its transaction builder and sender components (`CastTxBuilder` and `CastTxSender`), the provider construction layer (`ProviderBuilder`), and wallet subcommands. Cast's functionality spans from single Ethereum RPC calls to multiplexed transaction workflows supporting multiple network variants.

For details on other Foundry CLI tools, see pages on [Forge](#2.1), [Anvil](#2.3), and [Chisel](#2.4).

---

## Binary Entrypoint and CLI Architecture

The Cast binary's entrypoint is located in `crates/cast/bin/main.rs`. It sets up a global allocator and dispatches control to the asynchronous `run()` function in `crates/cast/src/args.rs`.

- `main()` (crates/cast/bin/main.rs): Initializes the allocator and calls `run()`. If an error occurs, it prints JSON structured errors if JSON mode is active, else stderr. [crates/cast/bin/main.rs:1-32]()

- `run()` (crates/cast/src/args.rs): Parses CLI arguments (via `CastArgs`), initializes global settings (logging, threading), and performs the asynchronous command dispatch through `run_command()`. [crates/cast/src/args.rs:42-63]()

### CLI Argument Flow Overview

```mermaid
flowchart TD
    main["main()
    crates/cast/bin/main.rs"]
    run["run()
    crates/cast/src/args.rs"]
    setup["setup()
    crates/cast/src/args.rs"]
    parse["parse_or_exit~CastArgs~()
    crates/cast/src/args.rs"]
    init["GlobalArgs::init()
    crates/cast/src/args.rs"]
    rt["tokio_runtime().block_on(run_command)
    crates/cast/src/args.rs"]
    dispatch["run_command(args)
    crates/cast/src/args.rs"]
    sub["CastSubcommand variants
    crates/cast/src/opts.rs"]

    main --> run
    run --> setup
    run --> parse
    parse --> init
    init --> rt
    rt --> dispatch
    dispatch --> sub
```

The `CastArgs` struct (root parser) includes global arguments (e.g., verbosity, JSON output) and the subcommand enum `CastSubcommand` which enumerates all commands supported by Cast.

Sources: [crates/cast/bin/main.rs:1-32](), [crates/cast/src/args.rs:40-64](), [crates/cast/src/opts.rs:43-62]()

---

## Subcommand Catalog

The `CastSubcommand` enum in `crates/cast/src/opts.rs` classifies Cast functionality into several main categories:

### 1. Constants

| Subcommand | Aliases | Description |
|------------|---------|-------------|
| `MaxInt`   | `--max-int`, `maxi` | Prints the maximum value of a signed integer type. |
| `MinInt`   | `--min-int`, `mini` | Prints the minimum value of a signed integer type. |
| `MaxUint`  | `--max-uint`, `maxu` | Prints the maximum value of an unsigned integer type. |
| `AddressZero` | `--address-zero`, `az` | Prints the zero Ethereum address (`0x000...000`). |
| `HashZero` | `--hash-zero`, `hz` | Prints zero hash (32 bytes of zeros). |

These simply provide constant values without network interaction.

Sources: [crates/cast/src/opts.rs:63-94](), [crates/cast/src/args.rs:44-88]()

### 2. Conversions & Transformations

These commands convert data across common Ethereum and ABI-related formats:

- UTF-8 / ASCII encoding and decoding
- Hex concatenation and normalization
- Fixed-point number conversion (to/from integers)
- RLP encoding and decoding
- Integer conversions (to uint256/int256)
- Unit conversions (wei, gwei, ether)
- Padding hex strings
- Left-shifting operations

These are implemented via functions on the static helper `SimpleCast` and invoked from `run_command()` in `crates/cast/src/args.rs`.

Examples:

- `FromUtf8`: Converts UTF-8 text to hex string. [crates/cast/src/args.rs:85-90]()
- `ToAscii`: Converts hex data to ASCII string. [crates/cast/src/args.rs:91-95]()
- `ToCheckSumAddress`: Converts an address to EIP-55 checksum format. [crates/cast/src/args.rs:134-138]()

Sources: [crates/cast/src/opts.rs:90-225](), [crates/cast/src/args.rs:85-188]()

### 3. ABI Encoding & Decoding

Commands to encode/decode Ethereum contract function calls or event logs:

| Subcommand       | Description |
|------------------|-------------|
| `AbiEncode`      | ABI encodes function call with raw parameters. |
| `DecodeAbi`      | Decodes ABI encoded data by function signature. |
| `CalldataEncode` | Encodes function arguments to calldata. |
| `DecodeCalldata` | Decodes calldata to readable arguments. |
| `PrettyCalldata` | Formats calldata in a pretty, human-readable way. |
| `Sig`            | Computes 4-byte selector from a function signature. |

These operate over `alloy_dyn_abi` and `alloy_json_abi` types, parsing and formatting Solidity ABI types and binary data.

Sources: [crates/cast/src/opts.rs:270-370]()

### 4. Blockchain Queries

Includes commands like:

- `block`: Query block info by number or hash.
- `tx`: Fetch transaction data, receipt.
- `ens`: ENS name resolution, reverse lookup.
- `balance`: Fetch address balance.
- `nonce`: Get account nonce.
- `storage`: Read contract storage at key.
- `logs`: Query logs with filters.

These commands perform RPC calls through Cast's provider interface.

Sources: [crates/cast/src/opts.rs:400-550]()

### 5. Transactions

Commands include:

- `send`: Compose and send transactions.
- `mktx`: Create raw unsigned transactions.
- `batch-send`: Batch send transactions.
- `batch-mktx`: Batch create-many transactions.
- `create2`: Deploy contracts via CREATE2 opcode.
- `receive-policy`: Manipulate contract receive policies.

These commands use Cast's transaction builder (`CastTxBuilder`) and sender (`CastTxSender`) pipelines, supporting advanced features like EIP-1559 fees, EIP-7702 authorizations, and Tempo sponsored transactions.

Sources: [crates/cast/src/opts.rs:560-620](), [crates/cast/src/cmd/send.rs]()

### 6. ENS Subcommands

Cast supports ENS name resolution (forward and reverse) and related utilities.

Sources: [crates/cast/src/opts.rs:630-650]()

### 7. Utilities

Miscellaneous helper commands like:

- `wallet`: Wallet and key management CLI.
- `rpc`: Helper RPC calls.
- `trace`: Transaction tracing.
- `keychain`: (Tempo only) keychain management.

Sources: [crates/cast/src/opts.rs:655-700]()

---

## Core Library: `Cast<P, N>`

The `Cast` struct is the core API entrypoint of the library layer. It wraps a generic provider `P` which implements `Provider<N>` for network `N`. This pattern enables Cast to support Ethereum, Tempo, Optimism, and other EVM-compatible networks generically.

```mermaid
classDiagram
    class "Cast~P, N~" {
        +provider: P
        +new(provider: P) Cast~P, N~
        +call(req: &N::TransactionRequest, func: Option<&Function>, block: Option<BlockId>,
              state_override: Option<StateOverride>, block_override: Option<BlockOverrides>) Result<String>
        +other_read_only_methods() ...
    }
    class "Provider~N~" {
        <<trait>>
    }
    "Cast~P, N~" --> "Provider~N~" : wraps provider of type P
```

The core method illustrated:

- `call()` — Makes a read-only `eth_call`, optionally decoding the ABI return data using a `Function` ABI definition. It supports advanced block state override parameters and block overrides (`StateOverride`, `BlockOverrides`). If decoding fails due to empty return data, it checks if the contract code is present at the target address, returning an error if absent. [crates/cast/src/lib.rs:80-103, 145-200]()

This abstraction is the base for readonly blockchain queries and underpins CLI commands such as `cast call`.

Sources: [crates/cast/src/lib.rs:80-103](), [crates/cast/src/lib.rs:145-200]()

---

## Transaction System

Cast provides a stateful builder and sender system to construct, sign, and dispatch transactions tailored for multiple EVM-compatible networks.

### CastTxBuilder and State Machine

`CastTxBuilder` is a builder struct supporting staged setting of transaction parameters.

Key states:

```mermaid
stateDiagram-v2
    [*] --> InitState
    InitState --> ToState : with_to(address)
    ToState --> InputState : with_code_sig_and_args(code, sig, args)
    InputState --> TransactionRequest : build(sender)
```

- `InitState` — Initial builder state.
- `ToState` — The target address is set.
- `InputState` — Transaction data (bytecode, function signature, arguments) is set.
- Finally, `build(sender)` produces a `TransactionRequest` for sending.

This state machine ensures required parameters are set before building the transaction.

`CastTxBuilder` additionally applies gas fee parameters from `TxParams`, handles EIP-7702 authorization lists, blob transactions (EIP-4844), and other fee-related configuration. [crates/cast/src/tx.rs:195-210, 29-110]()

### SenderKind

`SenderKind<'a>` abstracts who is sending the transaction:

```mermaid
classDiagram
    class "SenderKind~a~" {
        <<enum>>
        Address(Address)
        Signer(&a WalletSigner)
        OwnedSigner(Box~WalletSigner~)
        +address() Address
        +as_signer() Option<&WalletSigner>
        +from_wallet_opts(opts: WalletOpts) SenderKind
    }
    class "WalletSigner" {
        <<enum>>
        PrivateKeySigner
        Ledger
        Trezor
        AWS/GCP KMS
    }
    "SenderKind~a~" --> "WalletSigner" : wraps
```

- Implementations for converting from address or signer references are provided.
- `from_wallet_opts` prefers an explicit `--from` CLI argument if given; otherwise uses the configured wallet signer; else defaults to `Address::ZERO`. [crates/cast/src/tx.rs:105-172]()

### CastTxSender

`CastTxSender<N, P>` handles the actual submission of transactions:

- Wraps a provider `P`.
- Sends transactions signed by `CastTxBuilder`.
- Waits for and formats transaction receipts.
- Supports multiple network types (`Ethereum`, `Tempo`, `Optimism`) through generics.
- Integrates with native wallets, hardware wallets, Tempo sessions, and browser wallets. [crates/cast/src/tx.rs:212-273]()

### `cast send` Command Flow

```mermaid
flowchart TD
    A["SendTxArgs::run()
    crates/cast/src/cmd/send.rs"]
    B["CastTxBuilder::new + with_to + with_code_sig_and_args
    crates/cast/src/tx.rs"]
    C{"unlocked flag?
    crates/cast/src/cmd/send.rs"}
    D["eth_sendTransaction
    crates/cast/src/tx.rs"]
    E{"browser wallet?
    crates/cast/src/cmd/send.rs"}
    F["browser_signer
    crates/cast/src/cmd/send.rs"]
    G["CastTxSender::send
    crates/cast/src/tx.rs"]

    A --> B --> C
    C -- yes --> D
    C -- no --> E
    E -- yes --> F
    E -- no --> G
```

- `SendTxArgs::run()` orchestrates sending using logic depending on flags like `--unlocked` (send via `eth_sendTransaction`), browser wallets, or standard `CastTxSender` flow.
- `CastTxBuilder` prepares transaction parameters, ABI-encodes data.
- `CastTxSender` submits and optionally waits for receipt.
- Includes network-specific enhancers for Tempo sponsored transactions and fee tokens. [crates/cast/src/cmd/send.rs:104-190](), [crates/cast/src/tx.rs:210-280]()

Sources: [crates/cast/src/tx.rs](), [crates/cast/src/cmd/send.rs]()

---

## RPC Connectivity: ProviderBuilder

Foundry offers `ProviderBuilder<N>` as an abstraction to construct network providers that handle RPC connectivity, middleware, retries, and optionally attach signing capabilities.

```mermaid
flowchart LR
    Config["Cast or Foundry Config
    (rpc_url, chain, wallet, options)"]
    PB["ProviderBuilder::from_config(&config)
    crates/common/src/provider/mod.rs"]
    Root["RootProvider (implements Provider)
    alloy_provider crate"]

    Config --> PB
    PB --> Root
```

- `ProviderBuilder` wraps alloy-rs provider stacks and manages configuration from Foundry's config files (e.g., `foundry.toml`).
- Builds provider layers supporting Ethereum and Tempo networks.
- For commands requiring signing, an `EthereumWallet` or other signers wrap the provider.
- `build_provider_with_signer` in `cast/src/cmd/erc20.rs` demonstrates constructing a provider with a signer for ERC20 transfers. [crates/cast/src/cmd/erc20.rs:52-70](), [crates/cast/src/cmd/send.rs:8-9]()

Sources: [crates/cast/src/cmd/erc20.rs:50-70](), [crates/cast/src/cmd/send.rs:8-20]()

---

## Wallet Subcommands

Cast includes dedicated wallet management subcommands under `WalletSubcommands` enum in `crates/cast/src/opts.rs`. These cover:

| Subcommand   | Description                                  |
|--------------|----------------------------------------------|
| `New`        | Generate new random keypair, optionally saved as encrypted JSON keystore. |
| `NewMnemonic`| Generate BIP39 mnemonic phrase with customizable word count and entropy. |
| `Vanity`     | Generate vanity Ethereum addresses matching text patterns. |
| `Address`    | Derive address from a provided private key. |
| `Derive`     | Derive multiple accounts from mnemonic. |
| `Sign`       | Sign messages or typed data per EIP-191 and EIP-712. |
| `Verify`     | Verify signatures. |
| `SignAuth`   | EIP-7702 authorized other-signature signing. |

The implementation is in `crates/cast/src/cmd/wallet/mod.rs`. Wallet options integrate with Foundry's JSON keystore system, hardware wallets, and browser signing.

Example usage includes signing typed data or generating multiple accounts from seed phrases. Password prompts and encryption options support secure key storage.

Sources: [crates/cast/src/opts.rs:30-70](), [crates/cast/src/cmd/wallet/mod.rs:20-210]()

---

## ERC20 Subcommand

The `erc20` subcommand implements interaction with the standard ERC20 interface through generated Rust bindings from Solidity interfaces (`alloy_sol_types::sol!` macro).

Typical commands:

| Command    | Purpose                        |
|------------|--------------------------------|
| `balance`  | Query token balance for an owner. |
| `transfer` | Transfer tokens to an address.    |
| `approve`  | Approve spender allowance.        |
| `allowance`| Query allowance given an owner and spender. |
| `name`     | Query token name.                 |
| `symbol`   | Query token symbol.               |
| `decimals` | Query token decimals.             |
| `total-supply` | Query total token supply.      |
| `mint`     | Mint tokens (if supported).       |
| `burn`     | Burn tokens (if supported).       |

`erc20` handles the provider construction, signer injection, and transaction fee filling logic seamlessly.

Sources: [crates/cast/src/cmd/erc20.rs:30-230]()

---

## Tempo Network Integration

Cast fully supports the Tempo Layer-2 network and its advanced transaction semantics:

- **Session-Based Signing:** via sessions managed in wallet subcommands, or via `--tempo.session` flags. [crates/cli/src/opts/tempo.rs]()

- **Fee Tokens:** pay gas fees in alternative tokens (TIP-20 tokens) controlled via `--tempo.fee-token`.

- **Sponsored Transactions:** Cast supports sponsoring fee payments via remote relay nodes and including sponsor signatures automatically.

- **Extended Transaction Fields:** Tempo-specific fields (nonce keys, authorization keys) are passed through Cast's transaction options and builders.

- Specific commands and flags:

| Option / Command        | Description                                             |
|------------------------|---------------------------------------------------------|
| `--tempo.session`      | Use stored session key from `sessions.toml`.           |
| `--tempo.fee-token`    | Select token used to pay gas fees.                      |
| `--tempo.expires`      | Expiring nonce mode (TIP-1009).                         |
| `--sponsor-url`        | Endpoint for remote sponsor fee payer service.          |

These features are implemented in Cast’s command and transaction layers with specializations for `TempoNetwork` types, as seen in `cast/src/cmd/send.rs` and relevant helper crates.

Sources: [crates/cli/src/opts/tempo.rs](), [crates/cast/src/cmd/send.rs:105-155]()

---

# Summary Diagram: Cast CLI Natural Language Space to Code Entities

```mermaid
flowchart TD
    CLI["CLI: cast <command> [args]"] --> Parser["Parser: CastArgs (crates/cast/src/opts.rs)"]
    Parser --> Subcommands["CastSubcommand enum"]
    Subcommands --> Constants["Constants Commands"]
    Subcommands --> Conversions["Conversions & ABI Commands"]
    Subcommands --> Queries["Blockchain Queries (block, tx, ens, logs)"]
    Subcommands --> Transactions["Transactions (send, mktx, batch-send)"]
    Subcommands --> Wallets["Wallet Commands (wallet new, sign, verify)"]
    Subcommands --> ERC20["ERC20 Commands (balance, transfer)"]
    CLI --> Runtime["Async Tokio Runtime (crates/cast/src/args.rs)"]
```

Sources: [crates/cast/src/args.rs:40-64](), [crates/cast/src/opts.rs:40-70]()

---

# Summary Diagram: Cast Tool Runtime and Data Flow Components

```mermaid
flowchart LR
    RootProvider["ProviderLayer (alloy_provider::RootProvider)"]
    ProviderBuilder["ProviderBuilder (crates/common/src/provider)"]
    Cast["Cast<P, N> (crates/cast/src/lib.rs)"] --> RootProvider
    CastTxBuilder["CastTxBuilder (crates/cast/src/tx.rs)"] --> Cast
    CastTxSender["CastTxSender<N,P> (crates/cast/src/tx.rs)"] --> RootProvider

    CLI_Run["cast run_command() (crates/cast/src/args.rs)"] --> CastTxBuilder
    CLI_Run --> CastTxSender
    CLI_Run --> Cast
    ProviderBuilder --> RootProvider
    CLI_Run --> ProviderBuilder
```

This diagram illustrates the relationships and flows through:

- Command dispatch (`run_command`),
- Transaction construction and sending (`CastTxBuilder`/`CastTxSender`),
- RPC provider stack setup (`ProviderBuilder` wrapping alloy's `RootProvider`),
- Core read-only invocations through `Cast` wrapping the provider.

Sources: [crates/cast/src/lib.rs:80-104](), [crates/cast/src/args.rs:60-90](), [crates/cast/src/tx.rs:210-270](), [crates/cast/src/cmd/erc20.rs:50-70]()

---

# Detailed Sections

### Cast Core Library (`Cast<P, N>`)

- Generic over provider type `P` and network `N`.
- Uses `Provider` trait from `alloy_provider`.
- Provides async methods for blockchain queries and calls.
- Supports state override arguments for rich simulation.
- Wraps around `Provider` instance to execute calls.

[crates/cast/src/lib.rs:80-104]()

### Subcommand Categories

- Each subcommand groups related operations.
- Commands delegate into handler subsystems in `crates/cast/src/cmd/*`.
- Complex commands like `send` and `wallet` use dedicated modules.

[crates/cast/src/opts.rs:40-400]()

### CastTxBuilder and CastTxSender

- `CastTxBuilder` builds transactions incrementally enforcing state correctness.
- Wraps `TransactionRequest` builder traits customized for Foundry's networks and extensions.
- `CastTxSender` handles the signing and broadcasting process to the network.
- Supports alternative signers, including hardware wallets and Tempo sessions.
- Handles synchronous and asynchronous polling for transaction receipts.

[crates/cast/src/tx.rs:195-270]()

### ProviderBuilder

- Uses Foundry-configured RPC URLs and credentials.
- Supports retry middleware.
- Builds network-compatible providers for Ethereum, Tempo.
- Bundles optional wallet signer for signing RPC calls.

[crates/cast/src/cmd/erc20.rs:50-70](), [crates/cast/src/cmd/send.rs:8-20]()

### Wallet Subcommands

- Support for key generation, mnemonic creation, vanity address generation.
- Signing messages with EIP-191 or EIP-712 typed data.
- Signature verification.
- Multi-account derivation from mnemonic.
- Store keys securely using encrypted keystores.

[crates/cast/src/cmd/wallet/mod.rs:40-205]()

### ERC20 Subcommands

- Provides type-safe bindings for the complete ERC20 interface.
- Queries token info (name, symbol, decimals).
- Query balances, allowances.
- Approve, transfer, mint, burn tokens.
- Handles provider and signer plumbing automatically.

[crates/cast/src/cmd/erc20.rs:30-230]()

### Tempo Network Integration

- Supports Tempo’s session key system for signing.
- Handles TIP-20 tokens for paying gas fees (fee tokens).
- Supports sponsored transaction workflows with sponsor delegation.
- Integrates deeply into transaction building and provider layers.

[crates/cast/src/cmd/send.rs:100-150](), [crates/cli/src/opts/tempo.rs]()

---

# References and Sources

- [crates/cast/bin/main.rs:1-32]()
- [crates/cast/src/args.rs:40-64]()
- [crates/cast/src/opts.rs:40-400]()
- [crates/cast/src/lib.rs:80-104]()
- [crates/cast/src/lib.rs:145-200]()
- [crates/cast/src/tx.rs:105-270]()
- [crates/cast/src/cmd/send.rs:100-190]()
- [crates/cast/src/cmd/erc20.rs:50-70]()
- [crates/cast/src/cmd/wallet/mod.rs:40-205]()
- [crates/cli/src/opts/tempo.rs:1-181]()

---

# Page: Anvil

# Anvil

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/anvil/core/Cargo.toml](crates/anvil/core/Cargo.toml)
- [crates/anvil/core/src/eth/block.rs](crates/anvil/core/src/eth/block.rs)
- [crates/anvil/core/src/eth/mod.rs](crates/anvil/core/src/eth/mod.rs)
- [crates/anvil/core/src/eth/serde_helpers.rs](crates/anvil/core/src/eth/serde_helpers.rs)
- [crates/anvil/core/src/eth/transaction/mod.rs](crates/anvil/core/src/eth/transaction/mod.rs)
- [crates/anvil/core/src/types.rs](crates/anvil/core/src/types.rs)
- [crates/anvil/src/cmd.rs](crates/anvil/src/cmd.rs)
- [crates/anvil/src/config.rs](crates/anvil/src/config.rs)
- [crates/anvil/src/eth/api.rs](crates/anvil/src/eth/api.rs)
- [crates/anvil/src/eth/backend/db.rs](crates/anvil/src/eth/backend/db.rs)
- [crates/anvil/src/eth/backend/executor.rs](crates/anvil/src/eth/backend/executor.rs)
- [crates/anvil/src/eth/backend/fork.rs](crates/anvil/src/eth/backend/fork.rs)
- [crates/anvil/src/eth/backend/genesis.rs](crates/anvil/src/eth/backend/genesis.rs)
- [crates/anvil/src/eth/backend/info.rs](crates/anvil/src/eth/backend/info.rs)
- [crates/anvil/src/eth/backend/mem/fork_db.rs](crates/anvil/src/eth/backend/mem/fork_db.rs)
- [crates/anvil/src/eth/backend/mem/in_memory_db.rs](crates/anvil/src/eth/backend/mem/in_memory_db.rs)
- [crates/anvil/src/eth/backend/mem/inspector.rs](crates/anvil/src/eth/backend/mem/inspector.rs)
- [crates/anvil/src/eth/backend/mem/mod.rs](crates/anvil/src/eth/backend/mem/mod.rs)
- [crates/anvil/src/eth/backend/mem/state.rs](crates/anvil/src/eth/backend/mem/state.rs)
- [crates/anvil/src/eth/backend/mem/storage.rs](crates/anvil/src/eth/backend/mem/storage.rs)
- [crates/anvil/src/eth/fees.rs](crates/anvil/src/eth/fees.rs)
- [crates/anvil/src/eth/miner.rs](crates/anvil/src/eth/miner.rs)
- [crates/anvil/src/eth/otterscan/api.rs](crates/anvil/src/eth/otterscan/api.rs)
- [crates/anvil/src/eth/pool/mod.rs](crates/anvil/src/eth/pool/mod.rs)
- [crates/anvil/src/eth/pool/transactions.rs](crates/anvil/src/eth/pool/transactions.rs)
- [crates/anvil/src/eth/sign.rs](crates/anvil/src/eth/sign.rs)
- [crates/anvil/src/filter.rs](crates/anvil/src/filter.rs)
- [crates/anvil/src/lib.rs](crates/anvil/src/lib.rs)
- [crates/anvil/src/logging.rs](crates/anvil/src/logging.rs)
- [crates/anvil/src/pubsub.rs](crates/anvil/src/pubsub.rs)
- [crates/anvil/src/service.rs](crates/anvil/src/service.rs)
- [crates/anvil/test-data/state-dump-legacy-stress.json](crates/anvil/test-data/state-dump-legacy-stress.json)
- [crates/anvil/test-data/state-dump-legacy.json](crates/anvil/test-data/state-dump-legacy.json)
- [crates/anvil/test-data/state-dump.json](crates/anvil/test-data/state-dump.json)
- [crates/anvil/tests/it/anvil_api.rs](crates/anvil/tests/it/anvil_api.rs)
- [crates/anvil/tests/it/api.rs](crates/anvil/tests/it/api.rs)
- [crates/anvil/tests/it/eip4844.rs](crates/anvil/tests/it/eip4844.rs)
- [crates/anvil/tests/it/fork.rs](crates/anvil/tests/it/fork.rs)
- [crates/anvil/tests/it/gas.rs](crates/anvil/tests/it/gas.rs)
- [crates/anvil/tests/it/optimism.rs](crates/anvil/tests/it/optimism.rs)
- [crates/anvil/tests/it/otterscan.rs](crates/anvil/tests/it/otterscan.rs)
- [crates/anvil/tests/it/proof.rs](crates/anvil/tests/it/proof.rs)
- [crates/anvil/tests/it/state.rs](crates/anvil/tests/it/state.rs)
- [crates/anvil/tests/it/traces.rs](crates/anvil/tests/it/traces.rs)
- [crates/anvil/tests/it/transaction.rs](crates/anvil/tests/it/transaction.rs)
- [crates/anvil/tests/it/txpool.rs](crates/anvil/tests/it/txpool.rs)
- [crates/evm/evm/src/inspectors/chisel_state.rs](crates/evm/evm/src/inspectors/chisel_state.rs)
- [crates/evm/evm/src/inspectors/logs.rs](crates/evm/evm/src/inspectors/logs.rs)

</details>



Anvil is a fast local Ethereum development node that provides a complete, JSON-RPC-compatible blockchain environment designed for testing and development purposes. It is a crucial component of the Foundry toolkit, enabling flexible local blockchain simulation with features such as account impersonation, state manipulation, chain forking, and configurable mining modes.

---

## Architecture Overview

Anvil's architecture is designed for modularity and concurrency, primarily consisting of the following components:

- **Backend**: The in-memory blockchain manager handling EVM state and block storage.
- **EthApi**: The JSON-RPC interface dispatcher that routes Ethereum RPC calls.
- **Pool**: Transaction pool managing pending transactions.
- **Miner**: Responsible for block production following the selected mining mode.
- **TimeManager**: Tracks blockchain time and timestamps.
- **CheatsManager**: Manages cheat codes and custom behaviors.

These components interact within a layered architecture, exposed over standard interfaces for HTTP, WebSocket, and IPC.

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "Server Layer"
        AnvilServer["anvil-server<br/>ServerConfig"]
        JsonRpcRouter["JSON-RPC Router"]
        HTTP["axum HTTP"]
        WS["WebSocket"]
        IPC["IPC"]
    end
    
    subgraph "API Layer"
        EthApi["EthApi<br/>execute()"]
        Filters["Filters"]
        NewBlockNotifications["NewBlockNotifications"]
    end
    
    subgraph "Core Orchestration"
        Backend["Backend<br/>Arc&lt;backend::mem::Backend&gt;"]
        Pool["Pool<br/>Arc&lt;Pool&gt;"]
        Miner["Miner"]
        FeeManager["FeeManager"]
        TimeManager["TimeManager"]
    end
    
    subgraph "State & Execution"
        Db["db: Arc&lt;AsyncRwLock&lt;Box&lt;dyn Db&gt;&gt;&gt;"]
        InMemoryBlockStates["states:<br/>Arc&lt;RwLock&lt;InMemoryBlockStates&gt;&gt;"]
        Blockchain["blockchain: Blockchain"]
        AnvilBlockExecutor["AnvilBlockExecutor"]
        AnvilInspector["AnvilInspector"]
    end
    
    HTTP --> JsonRpcRouter
    WS --> JsonRpcRouter
    IPC --> JsonRpcRouter
    JsonRpcRouter --> EthApi
    
    EthApi --> Backend
    EthApi --> Pool
    EthApi --> Filters
    EthApi --> Miner
    
    Backend --> Db
    Backend --> InMemoryBlockStates
    Backend --> Blockchain
    Backend --> AnvilBlockExecutor
    Backend --> TimeManager
    
    Miner --> Pool
    Pool --> Backend
    AnvilBlockExecutor --> AnvilInspector
```

- `Backend` runs on shared states protected by asynchronous locks (e.g., `AsyncRwLock`) allowing concurrent database queries and writes.
- Mining modes interact with `Miner` and `Pool` to mine new blocks and include transactions.
- `EthApi` acts as the gateway for JSON-RPC requests and orchestrates logic involving the blockchain state, miner, and transaction pool.

Sources: [crates/anvil/src/eth/api.rs:116-162](), [crates/anvil/src/eth/backend/mem/mod.rs:188-252](), [crates/anvil/src/lib.rs:116-240]()

---

## Core Components

### NodeConfig Parameters

`NodeConfig` encapsulates all configuration parameters controlling Anvil's behavior:

- **Network & Chain Parameters:** `chain_id`, `hardfork` (Ethereum hardfork version), optional genesis config.
- **Gas and Fee Settings:** `gas_limit`, `gas_price`, `base_fee`, ability to disable block gas limits, enforce priority fees.
- **Mining Configuration:** 
  - `block_time`: Optional auto-block interval (for interval mining).
  - `no_mining`: Disable mining, requires manual trigger.
  - `mixed_mining`: Mines on both interval and immediately upon transaction submission.
- **Forking:** Configures forking from remote JSON-RPC endpoints with URL(s), block number, headers, etc.
- **State Management:** options for pruning states, loading/saving snapshots.
- **Accounts and Signers:** initial dev accounts with balances and private keys.
- **Server:** host addresses, port, IPC path.
- **Transaction Order:** how transactions are prioritized in the mempool.

```mermaid
graph TB
    subgraph "NodeConfig Structure"
        NodeConfig["NodeConfig"]
    end
    
    subgraph "Network Configuration"
        chain_id["chain_id: Option<u64>"]
        hardfork["hardfork: Option<FoundryHardfork>"]
    end
    
    subgraph "Gas & Fee Settings"
        gas_limit["gas_limit: Option<u64>"]
        disable_block_gas_limit["disable_block_gas_limit: bool"]
        gas_price["gas_price: Option<u128>"]
        base_fee["base_fee: Option<u64>"]
    end
    
    subgraph "Mining Configuration"
        block_time["block_time: Option<Duration>"]
        no_mining["no_mining: bool"]
        mixed_mining["mixed_mining: bool"]
    end
    
    subgraph "State Management"
        prune_history["prune_history: PruneStateHistoryConfig"]
        init_state["init_state: Option<SerializableState>"]
    end
    
    NodeConfig --> chain_id
    NodeConfig --> hardfork
    NodeConfig --> gas_limit
    NodeConfig --> block_time
    NodeConfig --> prune_history
```

Sources: [crates/anvil/src/config.rs:103-208]()

---

### Spawn Entrypoint

The `spawn()` async function is the primary entrypoint to create and run an Anvil node. It returns the main `EthApi` instance (used to interact programmatically) and a `NodeHandle` responsible for the server lifecycle.

Internally `spawn()` calls `try_spawn()` which:

1. Initializes the `Backend` (either fresh or from a loaded snapshot).
2. Sets up the `Pool` (transaction pool).
3. Determines the mining mode based on `NodeConfig` parameters:
   - Instant mining (mine when transactions are ready),
   - Interval mining (mine every `block_time` duration),
   - Mixed mining (instant + interval),
   - Or None (manual mining only).
4. Creates the `Miner` with the selected mining mode.
5. Initializes signer accounts and plugins like `FeeHistoryService`.
6. Spawns the asynchronous JSON-RPC server (`anvil_server`).
7. Returns the API handle and server control handle.

```mermaid
graph LR
    spawn["spawn(NodeConfig)"]
    try_spawn["try_spawn(NodeConfig)"]
    Backend["Backend"]
    Pool["Pool"]
    Miner["Miner"]
    EthApi["EthApi"]
    NodeService["NodeService (async server)"]
    NodeHandle["NodeHandle"]

    spawn --> try_spawn
    try_spawn --> Backend
    try_spawn --> Pool
    try_spawn --> Miner
    try_spawn --> EthApi
    try_spawn --> NodeService
    try_spawn --> NodeHandle
```

Sources: [crates/anvil/src/lib.rs:116-240](), [crates/anvil/src/config.rs:103-208]()

---

### EthApi: JSON-RPC Dispatcher and EthRequest Enum

`EthApi<N: Network>` is the main hub for JSON-RPC request handling. It holds references to the core components:

- `pool`: transaction pool managing pending transactions.
- `backend`: the blockchain state manager.
- `signers`: list of available signers.
- `miner`: mining control instance.
- `filters`: filter manager for logs enquiring.
- Others: fee history cache, logging, transaction order.

When `EthApi` receives a JSON-RPC request, it deserializes it into an `EthRequest` enum variant declared in the `anvil-core` crate. It then dispatches it to the appropriate handler function.

The `EthRequest` enum covers:

- Standard Ethereum JSON-RPC methods (e.g., `eth_getBalance`, `eth_sendRawTransaction`, `eth_call`).
- Extended Anvil-specific RPC methods (e.g., `anvil_impersonateAccount`).
- Various `hardhat_*` and `evm_*` extensions.
- Debug and trace APIs.

```mermaid
graph TB
    subgraph "EthApi Fields"
        EthApi["EthApi"]
        pool["pool: Arc<Pool>"]
        backend["backend: Arc<backend::mem::Backend>"]
        signers["signers: Arc<Vec<Box<dyn Signer>>>"]
        fee_history_cache["fee_history_cache: FeeHistoryCache"]
        miner["miner: Miner"]
        logger["logger: LoggingManager"]
        filters["filters: Filters"]
        transaction_order["transaction_order: Arc<RwLock<TransactionOrder>>"]
    end
    
    subgraph "Request Processing"
        execute["execute() async fn"]
        EthRequest["EthRequest enum"]
        EthGetBalance["EthGetBalance(Address, BlockId)"]
        EthSendTransaction["EthSendTransaction(TransactionRequest)"]
        EthCall["EthCall(...)"]
        AnvilExt["Anvil-specific methods"]
    end
    
    EthApi --> pool
    EthApi --> backend
    EthApi --> signers
    EthApi --> fee_history_cache
    EthApi --> miner
    EthApi --> logger
    EthApi --> filters
    EthApi --> transaction_order
    
    execute --> EthRequest
    EthRequest --> EthGetBalance
    EthRequest --> EthSendTransaction
    EthRequest --> EthCall
    EthRequest --> AnvilExt
```

Sources: [crates/anvil/src/eth/api.rs:116-162](), [crates/anvil/core/src/eth/mod.rs:44-518]()

---

### Backend: In-Memory Blockchain

`Backend` is the core blockchain state container managing:

- The database interface (via async locks over a boxed `Db` trait object).
- The `Blockchain` struct containing blocks, receipts, and transaction history.
- The `InMemoryBlockStates`: snapshot states at past blocks for pruning and chain history.
- `TimeManager`: for timestamp control in mining.
- `CheatsManager`: for cheatcode interception and transaction alterations.
- `FeeManager`: managing fee parameters like base fee and priority fees.
- The `ClientFork` for optional forking from remote chains.

In the in-memory mode, `Backend` uses `MemDb` as the database implementation. It also supports forked databases when in fork mode.

```mermaid
graph TB
    subgraph "Backend Core Fields"
        Backend["Backend"]
        db["db: Arc<AsyncRwLock<Box<dyn Db>>>"]
        blockchain["blockchain: Blockchain"]
        states["states: Arc<RwLock<InMemoryBlockStates>>"]
        env["env: Arc<RwLock<Env>>"]
        fork["fork: Arc<RwLock<Option<ClientFork>>>"]
        time["time: TimeManager"]
        cheats["cheats: CheatsManager"]
        fees["fees: FeeManager"]
        genesis["genesis: GenesisConfig"]
        mining["mining: Arc<tokio::sync::Mutex<()>>"]
    end
    
    subgraph "Database Trait Implementations"
        MemDb["MemDb (in-memory)"]
        ForkedDatabase["ForkedDatabase (fork mode)"]
    end
    
    subgraph "State Storage"
        InMemoryBlockStates["InMemoryBlockStates"]
        DiskStateCache["DiskStateCache"]
        BlockchainStorage["Blockchain (blocks, receipts, txs)"]
    end
    
    Backend --> db
    Backend --> blockchain
    Backend --> states
    Backend --> env
    Backend --> fork
    Backend --> time
    Backend --> cheats
    Backend --> fees
    Backend --> genesis
    Backend --> mining
    
    db -.->|"implements"| MemDb
    db -.->|"implements"| ForkedDatabase
    
    states --> InMemoryBlockStates
    InMemoryBlockStates --> DiskStateCache
    blockchain --> BlockchainStorage
```

The `Backend` defines various functions for mining, state snapshotting, and transaction execution. It uses an `AnvilBlockExecutor` to run transactions within blocks and produces Ethereum-compatible receipts.

Sources: [crates/anvil/src/eth/backend/mem/mod.rs:188-252](), [crates/anvil/src/eth/backend/mem/storage.rs:51-70]()

---

### Anvil Mining Modes

Mining in Anvil is flexible and configurable, supporting:

- **Instant Mining**: Mines blocks immediately when transactions are ready in the pool.
- **Interval Mining**: Mines blocks at fixed intervals defined by a block time duration.
- **Mixed Mining**: Combines instant and interval mining modes.
- **None**: Mining is disabled; blocks must be mined manually (e.g., via the `anvil_mine` RPC).

Mining behavior is encapsulated in the `MiningMode` enum, which controls how the miner listens to transaction readiness or timers.

```mermaid
graph LR
    MiningMode((MiningMode))
    Instant["Instant Mining"]
    Interval["Interval Mining"]
    Mixed["Mixed Mining"]
    None["No Mining"]
    
    MiningMode --> Instant
    MiningMode --> Interval
    MiningMode --> Mixed
    MiningMode --> None
```

The `Miner` interacts with the `Pool` to get ready transactions and calls `Backend` to mine blocks containing those transactions.

Sources: [crates/anvil/src/eth/miner.rs:150-242](), [crates/anvil/src/eth/api.rs:2226-2230]()

---

## Anvil-specific RPC Extensions

Anvil extends the Ethereum JSON-RPC API with custom methods that expose local development conveniences. Notable extensions include:

| Method                         | Description                                                                                              |
|-------------------------------|----------------------------------------------------------------------------------------------------------|
| `anvil_impersonateAccount`    | Allows sending transactions from an arbitrary address without owning the private key.                    |
| `anvil_stopImpersonatingAccount` | Stops impersonating a given address.                                                                  |
| `anvil_setBalance`             | Sets the native Ether balance of an account immediately.                                                |
| `anvil_setCode`                | Sets the bytecode at an account address (inject contract code).                                         |
| `anvil_setStorageAt`           | Modify storage key-value pairs of a contract's storage.                                                |
| `evm_snapshot`                 | Creates a snapshot ID of the current state for later reversion.                                        |
| `evm_revert`                  | Reverts to a previously created snapshot state.                                                        |

These methods provide powerful tools to alter the blockchain state on the fly, facilitating testing scenarios like flash loans, reentrancy, and state rewinding.

Sources: [crates/anvil/src/eth/api.rs:2188-2330](), [crates/anvil/core/src/eth/mod.rs:44-518]()

---

## State Dump and Load

Anvil supports dumping and loading the entire blockchain state and environment, useful for snapshot persistence and fast startup.

- **State Dump**:

  On exit or at configured intervals, the full state is serialized (block headers, transactions, receipts, and account states) and written to disk. This is configured through `--dump-state` or `--state` CLI flags.

- **State Load**:

  A previously dumped state can be loaded on node startup to restore the blockchain to that snapshot, bypassing full block replay.

The underlying implementation uses:

- `SerializableState` for serializing the entire state snapshot.
- `InMemoryBlockStates` to hold historical snapshots with intelligent memory and disk caching.
- `DiskStateCache` offloads older rare-access state snapshots to disk to prevent memory bloat.

```mermaid
graph LR
    SerializedState["SerializableState (JSON)"]
    DiskStateCache["DiskStateCache"]
    InMemoryBlockStates["InMemoryBlockStates"]
    Backend["Backend"]

    SerializedState --> Backend
    Backend --> InMemoryBlockStates
    InMemoryBlockStates --> DiskStateCache
    Backend --> SerializedState
```

Sources: [crates/anvil/src/cmd.rs:152-174](), [crates/anvil/src/eth/backend/mem/storage.rs:51-91](), [crates/anvil/src/eth/backend/mem/storage.rs:143-180]()

---

# Summary

Anvil forms a complex yet efficient local Ethereum development node with full control over mining, state management, and RPC extensibility. It achieves high flexibility by decomposing into:

- `NodeConfig` controlling runtime behavior.
- `Backend` managing blockchain state with in-memory and persistent layers.
- `EthApi` serving as the JSON-RPC entry point.
- `Miner` implementing multiple mining modes.
- `Pool` for transaction lifecycle.
- State dump/load for fast recovery.

This setup supports advanced developer tools such as cheatcodes, account impersonation, and forked chain testing while retaining compatibility with Ethereum JSON-RPC standards.

---

# References

- `NodeConfig` definition and parameters: [crates/anvil/src/config.rs:103-208]()
- `spawn()` async node startup: [crates/anvil/src/lib.rs:116-240]()
- `EthApi` dispatch implementation and state: [crates/anvil/src/eth/api.rs:116-162]()
- `EthRequest` enum variants (anvil-core): [crates/anvil/core/src/eth/mod.rs:44-518]()
- `Backend` in-memory blockchain internal modules: [crates/anvil/src/eth/backend/mem/mod.rs:188-252](), [crates/anvil/src/eth/backend/mem/storage.rs:51-70]()
- Mining modes overview: [crates/anvil/src/eth/miner.rs:150-242](), [crates/anvil/src/eth/api.rs:2226-2230]()
- Anvil-specific RPC extensions: [crates/anvil/src/eth/api.rs:2188-2330]()
- State dump/load management: [crates/anvil/src/cmd.rs:152-174](), [crates/anvil/src/eth/backend/mem/storage.rs:51-91](), [crates/anvil/src/eth/backend/mem/storage.rs:143-180]()

---

# Page: Chisel

# Chisel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/chisel/src/dispatcher.rs](crates/chisel/src/dispatcher.rs)
- [crates/chisel/src/executor.rs](crates/chisel/src/executor.rs)
- [crates/chisel/src/runner.rs](crates/chisel/src/runner.rs)
- [crates/chisel/src/session.rs](crates/chisel/src/session.rs)
- [crates/chisel/src/source.rs](crates/chisel/src/source.rs)
- [crates/chisel/tests/it/repl/mod.rs](crates/chisel/tests/it/repl/mod.rs)

</details>



Chisel is Foundry's interactive Solidity REPL (Read-Eval-Print Loop). It provides a command-line interface for executing Solidity statements, inspecting variables, and experimenting with smart contract logic incrementally, without requiring full project scaffolding or explicit deployment steps.

This page documents the core implementation and components of Chisel, including the command dispatcher (`ChiselDispatcher`), source management (`SessionSource`), the REPL execution loop (dispatching inputs to build, inspect, or execute actions), built-in commands (like fork, save, load, fetch, and traces), the EVM integration via `ChiselRunner`, and type inference logic used for displaying evaluated expressions.

For other Foundry CLI tools, see page 2 (Core Tools). For the underlying EVM execution system, see page 4 (EVM Architecture).

---

## Architecture Overview

Chisel’s architecture revolves around a source session that accumulates user Solidity inputs, compiles them into a special REPL contract, and executes them in an isolated EVM environment. The state is persisted between inputs allowing progressive interaction.

This diagram illustrates how core Chisel components relate from user input parsing to execution and output rendering:

```mermaid
graph TB
    subgraph "Entry Point (args.rs)"
        run["run()"]
        run_command["run_command()"]
        evaluate_prelude["evaluate_prelude()"]
        Editor["rustyline::Editor"]
    end

    subgraph "Dispatch Layer (dispatcher.rs)"
        ChiselDispatcher["ChiselDispatcher"]
        preprocess["preprocess()"]
        dispatch["ChiselDispatcher::dispatch()"]
        dispatch_command["dispatch_command_impl()"]
    end

    subgraph "Session & Source (session.rs, source.rs)"
        ChiselSession["ChiselSession"]
        SessionSource["SessionSource"]
        SessionSourceConfig["SessionSourceConfig"]
        GeneratedOutput["GeneratedOutput"]
        GeneratedOutputRef["GeneratedOutputRef"]
    end

    subgraph "Execution (executor.rs, runner.rs)"
        execute["SessionSource::execute()"]
        inspect["SessionSource::inspect()"]
        build_runner["SessionSource::build_runner()"]
        ChiselRunner["ChiselRunner"]
        ChiselResult["ChiselResult"]
    end

    subgraph "EVM Layer"
        ExecutorBuilder["ExecutorBuilder"]
        Backend["Backend::spawn()"]
        InspectorStack["InspectorStack (chisel_state)"]
    end

    run --> run_command
    run_command --> evaluate_prelude
    run_command --> Editor
    Editor --> dispatch
    dispatch --> preprocess
    dispatch --> dispatch_command
    dispatch --> inspect
    inspect --> execute
    ChiselDispatcher --> ChiselSession
    ChiselSession --> SessionSource
    SessionSource --> SessionSourceConfig
    execute --> build_runner
    build_runner --> ExecutorBuilder
    ExecutorBuilder --> Backend
    ExecutorBuilder --> InspectorStack
    execute --> ChiselRunner
    ChiselRunner --> ChiselResult
    SessionSource --> GeneratedOutput
    GeneratedOutput --> GeneratedOutputRef
```

Sources: [crates/chisel/src/dispatcher.rs:52-56](), [crates/chisel/src/runner.rs:21-31](), [crates/chisel/src/executor.rs:30-49]()

---

## Entry Point and REPL Loop

The `chisel` command-line binary initializes the REPL environment and runs the interactive loop:

- The REPL reads user inputs line-by-line using the `rustyline::Editor`.
- Inputs are passed to `ChiselDispatcher::dispatch()` which routes them to built-in commands or Solidity code processing.
- The loop continues until the user issues a break command or EOF/double-interrupt is received.
- The prompt dynamically reflects the current session state, including an optional session ID.

This flow is managed mainly inside `ChiselDispatcher::dispatch` [crates/chisel/src/dispatcher.rs:94-108](), [111-154]().

Sources: [crates/chisel/src/dispatcher.rs:94-108](), [crates/chisel/src/dispatcher.rs:111-154]()

---

## Core Components

### Session Source & Execution Model

`SessionSource` is the main container for the Solidity code accumulated during a REPL session. It supports incremental updates, compilation, and execution helpers.

The core execution routine is `SessionSource::execute()` which:

1. Recompiles the project (`self.build()`) producing compile artifacts.
2. Extracts the REPL contract artifact (`REPL`) and its runtime bytecode.
3. Retrieves the program counter for the last statement to enable correct state snapshots.
4. Builds a `ChiselRunner` and executes the REPL contract bytecode, returning detailed output including gas, logs, and state.

```rust
pub async fn execute(&mut self) -> Result<ChiselResult> {
    let output = self.build()?;

    let (bytecode, final_pc) = output.enter(|output| -> Result<_> {
        let contract = output.repl_contract()
            .ok_or_else(|| eyre::eyre!("failed to find REPL contract"))?;
        let bytecode = contract.get_bytecode_bytes()
            .ok_or_else(|| eyre::eyre!("No bytecode found for REPL contract"))?;
        Ok((bytecode.into_owned(), output.final_pc(contract)?))
    })?;

    let final_pc = final_pc.unwrap_or_default();

    let mut runner = self.build_runner(final_pc).await?;
    runner.run(bytecode)
}
```

`GeneratedOutput` and `GeneratedOutputRef` provide scoped compiler context and syntactic/semantic query facilities necessary for type inference and diagnostics [crates/chisel/src/source.rs:41-83]().

Sources: [crates/chisel/src/source.rs:1-83](), [crates/chisel/src/executor.rs:30-49]()

---

### ChiselDispatcher: Command Routing and REPL Logic

`ChiselDispatcher` is responsible for accepting raw user input and dispatching either built-in commands or Solidity code for compilation and execution.

- Holds the current `ChiselSession` which wraps `SessionSource`.
- Holds a `SolidityHelper` for syntax highlighting and code deduplication.
- Processes command-prefixed inputs (starting with `!`, defined by `COMMAND_LEADER`) through `dispatch_command`.
- For non-command inputs, handles trivial inputs (comments, whitespace) by storing them as code trivia.
- For Solidity code lines, attempts to inspect expressions to show preview results without modifying session state.
- If inspection passes and indicates execution, increments the source and recompiles/runs.
- Otherwise, rebuilds source incrementally without execution (e.g., type or import declarations).

The input routing logic is:

```mermaid
graph TB
    UserInput["User input string"]
    dispatch["ChiselDispatcher::dispatch()"]
    IsCommand{"Starts with '!'?"}
    ParseCommand["ChiselCommand::parse(command)"]
    dispatch_command["dispatch_command()"]
    preprocess["preprocess(input) -> (only_trivia, new_input)"]
    IsTrivia{"only_trivia?"}
    add_trivia["source.add_run_code(input)"]
    clone_with_new_line["source.clone_with_new_line(input)"]
    inspect["source.inspect(input)"]
    InspectControlFlow{"ControlFlow::Break?"}
    ShouldExecute{"do_execute?"}
    execute_replace["execute_and_replace(new_source)"]
    build_source["new_source.build()"]

    UserInput --> dispatch
    dispatch --> IsCommand
    IsCommand -->|"Yes"| ParseCommand
    ParseCommand --> dispatch_command
    IsCommand -->|"No"| preprocess
    preprocess --> IsTrivia
    IsTrivia -->|"Yes"| add_trivia
    IsTrivia -->|"No"| clone_with_new_line
    clone_with_new_line --> inspect
    inspect --> InspectControlFlow
    InspectControlFlow -->|"Break"| dispatch
    InspectControlFlow -->|"Continue"| ShouldExecute
    ShouldExecute -->|"Yes"| execute_replace
    ShouldExecute -->|"No"| build_source
```

This design balances speedy inspection for user feedback and controlled execution to preserve session state correctness.

Sources: [crates/chisel/src/dispatcher.rs:111-154]()

---

### ChiselRunner: REPL Contract Deployment and EVM Integration

`ChiselRunner` wraps a Foundry EVM `Executor` to deploy and call the REPL contract within an ephemeral, in-memory EVM instance.

Key details:

- Deploys the REPL contract bytecode with an effectively unlimited initial balance for deployment gas.
- Resets sender balance to a configured initial balance post-deployment for execution context.
- Calls the `run()` entrypoint of the REPL contract, whose selector is statically defined (`0xc0406226`).
- Includes optional calldata appended for user expressions or commands.
- Captures transaction logs, call traces, gas usage, returned data, and the EVM state at the final program counter.

Execution flow:

```mermaid
sequenceDiagram
    participant SR as SessionSource
    participant Runner as ChiselRunner
    participant Executor as foundry-evm Executor

    SR->>Runner: run(bytecode)
    Note over Runner: Sets sender balance to max (U256::MAX)
    Runner->>Executor: deploy(sender, bytecode, 0, None)
    Executor-->>Runner: DeployResult{address}
    Note over Runner: Reset sender balance to initial balance
    Runner->>Runner: build calldata = RUN_SELECTOR + input
    Runner->>Executor: transact_raw(sender, address, calldata, 0)
    Executor-->>Runner: RawCallResult {return data, logs, traces, labels, chisel_state, gas_used}
    Runner-->>SR: ChiselResult
```

`ChiselRunner::run()` returns a comprehensive `ChiselResult` struct representing the execution outcome [crates/chisel/src/runner.rs:22-112]().

Sources: [crates/chisel/src/runner.rs:1-112]()

---

### Expression Inspection and Type Inference

Chisel supports an inspection mode to evaluate and show the result of expressions without altering the session state — useful for quick evaluations and debugging.

The inspection mechanism works by:

1. Wrapping the user input expression inside an `abi.encode(...)` call assigned to a Solidity local variable named `inspectoor`.

2. Creating a temporary session source including this wrapped snippet and attempting to execute/compile it.

3. If encoding fails but the input looks like an event declaration, attempts to format and display the event definition instead.

4. Upon successful execution, the method recovers the expression's `DynSolType` via the Solar compiler’s semantic information.

5. Using the EVM stack and memory snapshots captured in the REPL run, it ABI-decodes the data returned by the encoded expression.

6. Formats and displays the decoded value with inferred type information and smart formatting for Solidity types.

The core inspection function (simplified):

```rust
pub async fn inspect(&self, input: &str) -> Result<(ControlFlow<()>, Option<String>)> {
    // Wrap input in abi.encode call assigned to 'inspectoor'
    let line = format!("bytes memory inspectoor = abi.encode({input});");
    let mut source = self.clone_with_new_line(line)?;

    let res = source.execute().await;

    if ABI encoding fails and input is event:
        format event definition and return as output

    let (stack, memory) = res.state.ok_or("no state")?;
    let (continue, ty) = infer_type_from_compiler_context();

    // Extract raw ABI-encoded bytes from memory based on stack pointer
    let data = extract_bytes_from_memory(stack, memory)?;

    let decoded = ty.abi_decode(data)?;

    Ok((control_flow, Some(format_token(decoded))))
}
```

This in-depth procedure leverages the `solar` compiler HIR and type system for improved REPL UX [crates/chisel/src/executor.rs:62-173]().

Sources: [crates/chisel/src/executor.rs:62-173]()

---

## Built-in Commands and Session Persistence

Chisel supports built-in commands prefixed with `!` for various management tasks:

- `!fork` to create a mainnet fork context.
- `!save` and `!load` for saving and restoring REPL sessions.
- `!fetch` to import contracts or artifacts.
- `!traces` to display detailed EVM execution traces.
- Other commands handle editing, resetting, importing, and debugging.

Command parsing and dispatching is handled by `ChiselCommand` and `ChiselDispatcher::dispatch_command`.

### Session Persistence via ChiselSession

The `ChiselSession` struct wraps the current `SessionSource` and maintains an optional session ID. It provides serialization/deserialization support to persist REPL sessions to disk under the standard Foundry cache directory (`~/.foundry/cache/chisel/`).

Key operations implemented:

| Method            | Purpose                                             |
| ----------------- | ---------------------------------------------------|
| `write()`         | Serializes and writes the session JSON to disk.   |
| `load(id)`        | Loads a previously saved session by ID.            |
| `clear_cache()`   | Deletes all saved REPL sessions.                    |
| `get_sessions()`  | Lists all saved sessions with timestamps.          |
| `next_cached_session()` | Provides the next available session filename.  |

Cache files follow the pattern `chisel-{id}.json`. The session management facilitates workflow continuity across Chisel invocations [crates/chisel/src/session.rs:1-203]().

Sources: [crates/chisel/src/session.rs:1-203]()

---

## Trace and Debug Integration

Chisel integrates with Foundry’s powerful tracing system to provide detailed execution insights post run.

- After execution, `ChiselDispatcher::decode_traces` initializes a `CallTraceDecoder` using session config and labeled addresses.
- It configures signature identifiers for external and loaded contracts.
- Traces are identified and annotated using `TraceIdentifiers`.
- The decoded traces are then rendered via `ChiselDispatcher::show_traces` which prints rich call and event flow information.

Trace decoding flow:

```mermaid
graph TB
    ChiselResult["ChiselResult {traces, logs}"]
    decode_traces["ChiselDispatcher::decode_traces(session_config, result)"]
    CallTraceDecoderBuilder["CallTraceDecoderBuilder::new()..."]
    TraceIdentifiers["TraceIdentifiers::new().with_external(config, chain_id)"]
    decode_identify["decoder.identify(trace, identifier)"]
    show_traces["ChiselDispatcher::show_traces(decoder, result)"]
    decode_trace_arena["decode_trace_arena(trace, decoder)"]
    render_trace_arena["render_trace_arena(trace) -> String"]

    ChiselResult --> decode_traces
    decode_traces --> CallTraceDecoderBuilder
    decode_traces --> TraceIdentifiers
    TraceIdentifiers --> decode_identify
    CallTraceDecoderBuilder --> show_traces
    show_traces --> decode_trace_arena
    decode_trace_arena --> render_trace_arena
```

These tracing features aid in debugging and understanding contract behavior inline within the REPL environment [crates/chisel/src/dispatcher.rs:156-206](), [crates/chisel/src/runner.rs:35-52]().

Sources: [crates/chisel/src/dispatcher.rs:156-206](), [crates/chisel/src/runner.rs:35-52]()

---

# Summary Table of Key Chisel Components

| Component           | Role and Description                                 | Primary File(s)                     |
|---------------------|-----------------------------------------------------|-----------------------------------|
| `ChiselDispatcher`  | REPL input parser and router, handles commands and code dispatch | crates/chisel/src/dispatcher.rs  |
| `SessionSource`     | Holds current Solidity code session, compiles/executes REPL contract | crates/chisel/src/source.rs      |
| `ChiselSession`     | Serializable REPL session state persisted on disk    | crates/chisel/src/session.rs      |
| `ChiselRunner`      | EVM runner deploying and invoking REPL contract      | crates/chisel/src/runner.rs       |
| `SessionSource::execute` | Core REPL compile and run execution logic           | crates/chisel/src/executor.rs     |
| `SessionSource::inspect` | Expression inspection, ABI encoding + decoding pipeline | crates/chisel/src/executor.rs     |
| `ChiselCommand`     | Defines REPL builtin commands and parsing             | crates/chisel/src/dispatcher.rs  |

This architecture cleanly separates session state, user input handling, compilation, execution, and debugging, providing a robust foundation for an interactive Solidity development experience in Foundry.

---

# References by File

- `crates/chisel/src/dispatcher.rs`: Core dispatch logic, command handling, trace decode and display, formatting.
- `crates/chisel/src/executor.rs`: Execute/inspect implementations for `SessionSource`.
- `crates/chisel/src/runner.rs`: EVM `ChiselRunner` for deployment and transaction execution.
- `crates/chisel/src/session.rs`: Storing and loading persisted REPL sessions.
- `crates/chisel/src/source.rs`: Source code accumulation, compiler integration, type info extraction.

---

This completes the detailed technical documentation of the Chisel Solidity REPL subsystem in Foundry.

# Further Reading

See related pages for details on:

- Foundry EVM architecture (page 4) for deep dive into the execution engines.
- REPL usage and commands in the user manual.
- Contract tracing and debugging features (page 3.8).

---

# License

Foundry is open source under MIT license. The Chisel REPL source and design is part of the overall Foundry codebase.

---

# End of 2.4 — Chisel documentation page

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/config/src/fuzz.rs](crates/config/src/fuzz.rs)
- [crates/config/src/invariant.rs](crates/config/src/invariant.rs)
- [crates/evm/evm/src/executors/corpus.rs](crates/evm/evm/src/executors/corpus.rs)
- [crates/evm/evm/src/executors/fuzz/mod.rs](crates/evm/evm/src/executors/fuzz/mod.rs)
- [crates/evm/evm/src/executors/invariant/error.rs](crates/evm/evm/src/executors/invariant/error.rs)
- [crates/evm/evm/src/executors/invariant/mod.rs](crates/evm/evm/src/executors/invariant/mod.rs)
- [crates/evm/evm/src/executors/invariant/replay.rs](crates/evm/evm/src/executors/invariant/replay.rs)
- [crates/evm/evm/src/executors/invariant/result.rs](crates/evm/evm/src/executors/invariant/result.rs)
- [crates/evm/evm/src/executors/invariant/shrink.rs](crates/evm/evm/src/executors/invariant/shrink.rs)
- [crates/evm/evm/src/executors/mod.rs](crates/evm/evm/src/executors/mod.rs)
- [crates/evm/fuzz/src/lib.rs](crates/evm/fuzz/src/lib.rs)
- [crates/forge/src/cmd/test/mod.rs](crates/forge/src/cmd/test/mod.rs)
- [crates/forge/src/multi_runner.rs](crates/forge/src/multi_runner.rs)
- [crates/forge/src/result.rs](crates/forge/src/result.rs)
- [crates/forge/src/runner.rs](crates/forge/src/runner.rs)
- [crates/forge/tests/cli/test_cmd/invariant/common.rs](crates/forge/tests/cli/test_cmd/invariant/common.rs)
- [crates/forge/tests/cli/test_cmd/invariant/handler.rs](crates/forge/tests/cli/test_cmd/invariant/handler.rs)
- [crates/forge/tests/cli/test_cmd/invariant/mod.rs](crates/forge/tests/cli/test_cmd/invariant/mod.rs)
- [crates/forge/tests/cli/test_cmd/invariant/storage.rs](crates/forge/tests/cli/test_cmd/invariant/storage.rs)
- [crates/forge/tests/cli/test_cmd/invariant/target.rs](crates/forge/tests/cli/test_cmd/invariant/target.rs)
- [crates/forge/tests/cli/test_cmd/mod.rs](crates/forge/tests/cli/test_cmd/mod.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_invariant.rs](crates/forge/tests/cli/test_cmd/symbolic_invariant.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_parity/crytic.rs](crates/forge/tests/cli/test_cmd/symbolic_parity/crytic.rs)
- [crates/forge/tests/fixtures/invariant_traces.svg](crates/forge/tests/fixtures/invariant_traces.svg)

</details>



This page provides a conceptual overview of Foundry's testing framework: how `forge test` discovers contracts, deploys them, and runs test functions — including unit tests, fuzz tests, invariant tests, symbolic tests, and mutation tests — and how cheatcodes, tracing, and coverage integrate into that execution flow.

For details on specific subsystems, see these child pages:
- [Test Runner](#3.1) — `MultiContractRunner` and `ContractRunner` internals, test discovery, filtering, and parallel execution.
- [Cheatcodes](#3.2) — the `Vm` interface, `CHEATCODE_ADDRESS` interception, cheatcode dispatch, and major cheatcode categories.
- [Fuzzing & Invariant Testing](#3.3) — `FuzzedExecutor`, `InvariantExecutor`, corpus management, parallel fuzzing workers, shrinking and replay.
- [Symbolic Testing](#3.4) — `forge test --symbolic`, symbolic execution engine, SMT solver integration, path exploration strategies.
- [Mutation Testing](#3.5) — `forge test --mutate`, mutation orchestrator and handlers, parallel runners, caching and reporting.
- [Coverage Analysis](#3.6) — end-to-end source AST analysis, coverage item kinds, bytecode mapping, and reports (LCOV, summary).
- [Scripting](#3.7) — `forge script` execution pipeline, broadcastable transactions, multi-chain support, and deployment verification.
- [Tracing & Debugging](#3.8) — trace decoding, call trace arenas, trace identifiers, interactive TUI debugger.

---

## Overview

Foundry's testing framework primarily lives in Rust crates `forge` and `evm`. It treats Solidity test contracts like standard contracts, discovered from compiled project output. Tests are Solidity functions whose names follow conventions (e.g., prefixed with `test`, `fuzz`, `invariant`, or `check`).

At runtime, Forge:

- Deploys contracts into an in-process EVM implemented by `revm`.
- Executes each test function according to its test kind:
  - Unit tests: simple calls that should pass or fail.
  - Fuzz tests: parameterized calls executed repeatedly with randomized inputs.
  - Invariant tests: sequences of random calls to stress check invariant functions.
  - Symbolic tests: SMT-based analysis to prove properties or find counterexamples.
  - Mutation tests: systematic source mutations to verify test robustness.

Special executors wrap the EVM to enable fuzzing, invariant testing, symbolic execution, or mutation analysis, incorporating cheatcodes for enhanced test control and intercepting state changes or logging events.

---

## Test Discovery and Contract Filtering

Forge collects all compiled contracts as `DeployableContracts` — a mapping from artifact IDs to contracts with their ABIs and bytecode. The `MultiContractRunner` is responsible for discovering, filtering, and running tests from these contracts.

Filtering criteria:

| Filter Type                  | Config Field        | CLI Flag                          |
|------------------------------|---------------------|----------------------------------|
| Test function name regex      | `test_pattern`      | `--match-test` / `--no-match-test` |
| Contract name regex           | `contract_pattern`  | `--match-contract` / `--no-match-contract` |
| Source file glob pattern      | `path_pattern`      | `--match-path` / `--no-match-path` |

Matching contracts are those that have test functions by name and signature conventions recognized via `TestFunctionExt`.

Test function kinds:

| Naming prefix               | Test kind                    |
|----------------------------|------------------------------|
| `test`                     | Unit test (should succeed)    |
| `testFail`                 | Unit test (expected to revert)|
| `fuzz` or other parametric | Fuzz test                    |
| `invariant` or `statefulFuzz` | Invariant test               |
| `check` or `prove`         | Symbolic test                |

---

## High-Level Execution Flow

```mermaid
flowchart TD
    CLI["forge test (CLI)"]
    MCR["MultiContractRunner::test()"]
    SPAWN["Backend::spawn()"]
    FILTER["matching_contracts() filter"]
    PARALLEL["par_iter (rayon)"]
    CRUN["ContractRunner::run_tests()"]
    SETUP["ContractRunner::setup()"]
    DEPLOY["Executor::deploy()"]
    KIND_CHECK{"Test kind?"}
    UNIT["run_unit_test()"]
    FUZZ["run_fuzz_test()"]
    INV["run_invariant_test()"]
    SYMBOLIC["run_symbolic_test()"]
    MUTATE["run_mutation_test()"]
    SUITE_RES["SuiteResult"]
    OUTCOME["TestOutcome"]

    CLI --> MCR
    MCR --> SPAWN
    MCR --> FILTER
    FILTER --> PARALLEL
    PARALLEL --> CRUN
    CRUN --> SETUP
    SETUP --> DEPLOY
    CRUN --> KIND_CHECK
    KIND_CHECK -->|unit| UNIT
    KIND_CHECK -->|fuzz| FUZZ
    KIND_CHECK -->|invariant| INV
    KIND_CHECK -->|symbolic| SYMBOLIC
    KIND_CHECK -->|mutation| MUTATE
    UNIT --> SUITE_RES
    FUZZ --> SUITE_RES
    INV --> SUITE_RES
    SYMBOLIC --> SUITE_RES
    MUTATE --> SUITE_RES
    SUITE_RES --> OUTCOME
```

The `MultiContractRunner` initializes the environment and backend EVM, filters contracts and tests, and executes tests concurrently. Each test kind branches to specialized executors that implement the test logic. Results are aggregated in `SuiteResult` collections and finally into the `TestOutcome` that the CLI formats.

---

## The `setUp()` Function

Before running any individual test function in a contract, the testing framework attempts to call a special `setUp()` function if it exists. This function allows tests to prepare shared state once per contract.

Steps during setup:

1. **Backend Spawn**: `Backend::spawn()` creates an in-memory EVM state for testing [crates/forge/src/multi_runner.rs:189-200]().

2. **Library Deployment**: External libraries are deployed at deterministic addresses using a special deployer `LIBRARY_DEPLOYER` to avoid nonce conflicts [crates/forge/src/runner.rs:71-76]().

3. **Contract Deployment**: The test contract is deployed in this backend.

4. **Execute `setUp()`**: If the contract ABI contains a `setUp()` function, it is called via a transaction. If it fails or reverts, the entire contract test suite will fail immediately.

5. **Fuzz Fixtures Collection**: If fuzzing or invariant tests are present, the setup gathers fixtures (e.g., literals, enums) from the contract to guide input generation.

```mermaid
sequenceDiagram
    participant MCR as "MultiContractRunner"
    participant CRUN as "ContractRunner"
    participant EX as "Executor"
    participant EVM as "revm Backend"

    MCR->>CRUN: "build ExecutorBuilder"
    CRUN->>EX: "deploy LIBRARY_DEPLOYER for libs"
    EX->>EVM: "CREATE for libs"
    CRUN->>EX: "deploy test contract"
    EX->>EVM: "CREATE"
    CRUN->>EX: "call setUp() if exists"
    EX->>EVM: "CALL for setUp()"
    CRUN->>MCR: "collect FuzzFixtures"
```

---

## Unit Tests

Unit tests are simple Solidity functions with no parameters beginning with `test`, or prefixed with `testFail` to indicate expected failure (revert).

The test runner calls these functions and considers the test:

- **Passed** if it completes without reverting (or if it reverts for `testFail`).
- **Failed** otherwise.

Tests run in isolation after `setUp()`. Outcomes are collected into `SuiteResult` and detailed `TestResult` records [crates/forge/src/result.rs:40-70]().

---

## Fuzz Tests

Fuzz tests declare one or more typed input parameters. The fuzzing system generates random inputs guided by a literals dictionary and type-aware strategies, driving many iterations until a failure is found or a timeout occurs.

Key components:

- Uses Rust [`proptest::TestRunner`](https://docs.rs/proptest/latest/proptest/test_runner/struct.TestRunner.html) internally for input generation and test repetition [crates/evm/evm/src/executors/fuzz/mod.rs:180-196]().

- A `LiteralsDictionary` seeded from source code literals biases input towards likely valid values [crates/forge/src/multi_runner.rs:73-75]().

- Multiple fuzz workers run in parallel, syncing corpus entries for coverage-guided mutation and exploration.

- Failures record counterexamples that can be replayed with `--rerun` [crates/forge/src/cmd/test/mod.rs:135-145]().

---

## Invariant Tests

Invariant testing executes long sequences of random calls to check that certain properties (invariants) always hold after every call or after the sequence.

Features:

- Invariant depth controls the sequence length; each iteration executes many calls to stress-test the contract state [crates/evm/evm/src/executors/invariant/mod.rs:180-203]().

- Handler contracts implement invariant conditions, with assertion failures tracked and minimized via shrinking [crates/evm/evm/src/executors/invariant/error.rs:20-58](), [crates/evm/evm/src/executors/invariant/shrink.rs:23-114]().

- AfterInvariant functions can run after each sequence to confirm global conditions.

- Multiple workers run campaigns in parallel to find invariant violations efficiently.

If failures are detected, the framework attempts to revert to the smallest failing input sequence.

---

## Symbolic and Mutation Testing

- **Symbolic Testing** leverages symbolic execution engines integrated into Forge to automatically check properties or find counterexamples by exploring program paths symbolically. It's invoked by `forge test --symbolic`. It includes SMT solver integration with portfolio scheduling and supports replaying counterexamples.

- **Mutation Testing** (`forge test --mutate`) automatically generates mutants (source modifications) and runs tests against them to evaluate test effectiveness. It uses mutation handlers and parallel runners, caching results by source fingerprints.

For full details, see the respective child pages.

---

## Cheatcodes Integration

Cheatcodes provide enhanced test control by intercepting calls to a special `CHEATCODE_ADDRESS` contract implemented as an EVM inspector.

- The `Cheatcodes` inspector listens for calls to `CHEATCODE_ADDRESS` and dispatches handlers implementing cheats such as `warp`, `roll`, `prank`, `deal`, mocked calls, expected reverts, filesystem access, and cryptography operations [crates/forge/src/multi_runner.rs:30-33](), [crates/evm/evm/src/executors/mod.rs:135-146]().

- Cheatcode permissions are managed via `CheatsConfig`. They grant fine-grained access controls in the testing environment.

- These cheatcodes augment the EVM during execution but do not persist beyond the test runtime.

---

## Traces and Coverage

The framework supports rich tracing and coverage features integrated into test execution:

- **Tracing**: On demand, the `TracingExecutor` collects call traces (via `CallTraceArena`), recording function calls, opcode details, and logs. Traces help debug failing tests and reveal execution flow [crates/forge/src/multi_runner.rs:33-34](), [crates/forge/src/result.rs:45-50]().

- **Coverage**: Running under `forge coverage` enables collecting structured coverage data mapping bytecode execution to source lines, branches, functions. This data produces LCOV and other reports showing test coverage metrics [crates/forge/src/multi_runner.rs:60-67]().

- Traces are decoded with `CallTraceDecoder` and enriched by `RevertDecoder` for human-readable fault reasons.

Together, these tools assist in diagnosing test failures and improving test quality.

---

## Summary

The Foundry testing framework is a sophisticated system blending contract compilation, layered executors, and specialized test engines for unit, fuzz, invariant, symbolic, and mutation testing. It orchestrates parallel execution, introduces cheatcodes for test control, and integrates powerful tracing and coverage mechanisms for comprehensive analysis, all accessible via the `forge test` command.

---

Sources:  
- `crates/forge/src/multi_runner.rs:50-200, 129-210`  
- `crates/forge/src/runner.rs:60-90, 70-80`  
- `crates/evm/evm/src/executors/mod.rs:81-88, 125-180`  
- `crates/evm/evm/src/executors/fuzz/mod.rs:180-196`  
- `crates/evm/evm/src/executors/invariant/mod.rs:180-205`  
- `crates/evm/evm/src/executors/invariant/error.rs:20-60`  
- `crates/evm/evm/src/executors/invariant/shrink.rs:23-114`  
- `crates/forge/src/cmd/test/mod.rs:120-140`  
- `crates/forge/src/result.rs:40-70`

---

# Page: Test Runner

# Test Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/common/src/traits.rs](crates/common/src/traits.rs)
- [crates/config/src/fuzz.rs](crates/config/src/fuzz.rs)
- [crates/config/src/invariant.rs](crates/config/src/invariant.rs)
- [crates/evm/evm/src/executors/corpus.rs](crates/evm/evm/src/executors/corpus.rs)
- [crates/evm/evm/src/executors/fuzz/mod.rs](crates/evm/evm/src/executors/fuzz/mod.rs)
- [crates/evm/evm/src/executors/invariant/error.rs](crates/evm/evm/src/executors/invariant/error.rs)
- [crates/evm/evm/src/executors/invariant/mod.rs](crates/evm/evm/src/executors/invariant/mod.rs)
- [crates/evm/evm/src/executors/invariant/replay.rs](crates/evm/evm/src/executors/invariant/replay.rs)
- [crates/evm/evm/src/executors/invariant/result.rs](crates/evm/evm/src/executors/invariant/result.rs)
- [crates/evm/evm/src/executors/invariant/shrink.rs](crates/evm/evm/src/executors/invariant/shrink.rs)
- [crates/evm/evm/src/executors/mod.rs](crates/evm/evm/src/executors/mod.rs)
- [crates/evm/fuzz/src/lib.rs](crates/evm/fuzz/src/lib.rs)
- [crates/forge/src/cmd/test/filter.rs](crates/forge/src/cmd/test/filter.rs)
- [crates/forge/src/cmd/test/mod.rs](crates/forge/src/cmd/test/mod.rs)
- [crates/forge/src/multi_runner.rs](crates/forge/src/multi_runner.rs)
- [crates/forge/src/result.rs](crates/forge/src/result.rs)
- [crates/forge/src/runner.rs](crates/forge/src/runner.rs)
- [crates/forge/tests/cli/test_cmd/invariant/common.rs](crates/forge/tests/cli/test_cmd/invariant/common.rs)
- [crates/forge/tests/cli/test_cmd/invariant/handler.rs](crates/forge/tests/cli/test_cmd/invariant/handler.rs)
- [crates/forge/tests/cli/test_cmd/invariant/mod.rs](crates/forge/tests/cli/test_cmd/invariant/mod.rs)
- [crates/forge/tests/cli/test_cmd/invariant/storage.rs](crates/forge/tests/cli/test_cmd/invariant/storage.rs)
- [crates/forge/tests/cli/test_cmd/invariant/target.rs](crates/forge/tests/cli/test_cmd/invariant/target.rs)
- [crates/forge/tests/cli/test_cmd/mod.rs](crates/forge/tests/cli/test_cmd/mod.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_invariant.rs](crates/forge/tests/cli/test_cmd/symbolic_invariant.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_parity/crytic.rs](crates/forge/tests/cli/test_cmd/symbolic_parity/crytic.rs)
- [crates/forge/tests/fixtures/invariant_traces.svg](crates/forge/tests/fixtures/invariant_traces.svg)
- [crates/test-utils/src/filter.rs](crates/test-utils/src/filter.rs)

</details>



This page documents the test runner layer of the `forge test` pipeline, covering the `MultiContractRunner`, `ContractRunner`, `TestRunnerConfig`, test discovery and filtering, parallel execution via Rayon, and the result types (`SuiteResult`, `TestOutcome`). For how tests are discovered and compiled from source, see [Forge (2.1)](). For the underlying EVM execution layer (`Executor`, `Backend`), see [Executor & Backend (4.1)](). For fuzz and invariant-specific logic, see [Fuzzing & Invariant Testing (3.3)](). For cheatcode behavior during test execution, see [Cheatcodes (3.2)]().

---

## Architecture Overview

The test runner is split into two layers: a top-level orchestrator that manages all contracts (the `MultiContractRunner`), and a per-contract runner that handles setup and test dispatch (the `ContractRunner`).

### Test Runner Type Hierarchy

```mermaid
graph TD
    A["forge test command"] --> B["MultiContractRunner\n(crates/forge/src/multi_runner.rs)"]
    B --> C["TestRunnerConfig\n(crates/forge/src/multi_runner.rs)"]
    B --> D["DeployableContracts\nBTreeMap<ArtifactId, TestContract>"]
    B --> E["Backend (shared)"]
    B -->|parallel via Rayon par_iter| F["ContractRunner\n(crates/forge/src/runner.rs)"]
    F --> G["Executor (per-contract cloned)"]
    F --> H["SuiteResult\n(crates/forge/src/result.rs)"]
    H --> I["BTreeMap<String, TestResult>"]
    B --> J["TestOutcome\n(crates/forge/src/result.rs)"]
    J --> K["BTreeMap<String, SuiteResult>"]
```

- The `forge test` command is dispatched to `MultiContractRunner`.
- `MultiContractRunner` holds all compiled contract artifacts, a shared EVM backend, and the test runner configuration.
- Contracts are run in parallel using Rayon (`par_iter`), delegating to `ContractRunner` instances.
- Each `ContractRunner` manages execution via a configured `Executor` and produces a `SuiteResult`.
- The overall results are aggregated in a `TestOutcome`.

Sources: [crates/forge/src/multi_runner.rs:59-98](), [crates/forge/src/runner.rs:59-74](), [crates/forge/src/result.rs:38-57]()

---

## Core Types

| Type                    | File                              | Role                                                    |
|-------------------------|---------------------------------|---------------------------------------------------------|
| `MultiContractRunner`   | `crates/forge/src/multi_runner.rs` | Orchestrates all test contracts                         |
| `TestRunnerConfig`      | `crates/forge/src/multi_runner.rs` | Shared configuration for the runner                     |
| `TestContract`          | `crates/forge/src/multi_runner.rs` | Holds ABI and creation bytecode                          |
| `ContractRunner<'a>`    | `crates/forge/src/runner.rs`       | Runs all tests in a single contract                      |
| `TestSetup`             | `crates/forge/src/result.rs`       | Outcome of contract deployment and `setUp()` invocation |
| `SuiteResult`           | `crates/forge/src/result.rs`       | All test results for one contract suite                  |
| `TestResult`            | `crates/forge/src/result.rs`       | Result of a single test function                         |
| `TestOutcome`           | `crates/forge/src/result.rs`       | Aggregated results across all suites                     |
| `TestFilter`            | `crates/forge/src/multi_runner.rs` | Trait for contract and function filtering                |

Sources: [crates/forge/src/multi_runner.rs:49-59](), [crates/forge/src/runner.rs:59-74](), [crates/forge/src/result.rs:38-57]()

---

## MultiContractRunner

`MultiContractRunner<FEN>` is the top-level orchestrator for `forge test`. It holds:

- Compiled contracts as `DeployableContracts` (a `BTreeMap<ArtifactId, TestContract>`),
- `known_contracts` for linked contracts by artifact,
- a `RevertDecoder` for error decoding,
- library bytecodes and addresses for deployment,
- a Solar compiler instance for semantic analysis,
- fuzzing literals and enum bounds for fuzz inputs,
- an optional EVM state fork (`CreateFork`),
- and the shared `TestRunnerConfig`.

It derefs to `TestRunnerConfig`, so its config fields are accessible transparently through `MultiContractRunner`.

```rust
pub struct MultiContractRunner<FEN: FoundryEvmNetwork> {
    pub contracts: DeployableContracts,
    pub known_contracts: ContractsByArtifact,
    pub revert_decoder: RevertDecoder,
    pub libs_to_deploy: Vec<Bytes>,
    pub libraries: Libraries,
    pub analysis: Arc<solar::sema::Compiler>,
    pub fuzz_literals: LiteralsDictionary,
    pub invariant_literals: LiteralsDictionary,
    pub enum_bounds: EnumBounds,
    pub fork: Option<CreateFork>,
    pub tcfg: TestRunnerConfig<FEN>,
}
```

### Key Methods

| Method                       | Signature                                                                        | Description                                                            |
|------------------------------|---------------------------------------------------------------------------------|------------------------------------------------------------------------|
| `test`                       | `(&mut self, filter: &dyn TestFilter, tx: mpsc::Sender<(String, SuiteResult)>, show_progress: bool) -> Result<()>` | Executes tests in parallel over contracts and streams results via channel [multi_runner.rs:184-282]() |
| `test_collect`               | `(&mut self, filter: &dyn TestFilter) -> Result<BTreeMap<String, SuiteResult>>` | Runs all tests, waits for completion, returns map of SuiteResults [multi_runner.rs:157-162]() |
| `test_iter`                  | `(&mut self, filter: &dyn TestFilter) -> Result<impl Iterator<Item = (String, SuiteResult)>>` | Returns lazy iterator over test results [multi_runner.rs:169-176]()     |
| `matching_contracts`         | `(&self, filter: &dyn TestFilter) -> impl Iterator<Item = (&ArtifactId, &TestContract)>` | Returns contracts matching path and contract name filters [multi_runner.rs:99-104]() |
| `list`                       | `(&self, filter: &dyn TestFilter) -> BTreeMap<String, BTreeMap<String, Vec<String>>>` | Lists test function names by source file and contract name [multi_runner.rs:132-150]() |

### Filtering Tests

`MultiContractRunner` filters contracts and test functions using complex filters implementing `TestFilter`. It supports filtering by:

- file path,
- contract name,
- test function name, and
- inverted filters.

The filtering applies both at the artifact (contract) level and at the function level using the appropriate ABI and function selectors.

Sources: [crates/forge/src/multi_runner.rs:98-282]()

---

## TestRunnerConfig

`TestRunnerConfig<FEN>` holds the shared runtime configuration for test execution, including:

- EVM backend and runtime options,
- network and fork settings,
- fuzzing and invariant test options,
- coverage and tracing configuration,
- gas and debug options.

`MultiContractRunner` and `ContractRunner` both hold (or deref to) a `TestRunnerConfig`.

The key `executor()` method on `TestRunnerConfig` instantiates a fully configured `Executor` clone with its own EVM backend snapshot.

Inline configuration annotations (e.g. `/// forge-config: ...` in Solidity source) are applied per contract by `ContractRunner` to override base config at runtime.

Sources: [crates/forge/src/multi_runner.rs:83-95](), [crates/forge/src/runner.rs:144-152]()

---

## Test Discovery and Filtering

Test discovery is driven by the `TestFilter` trait and ABI function introspection.

- At the contract level, contracts are filtered by path and name: the source path and contract name of deployments are matched against the filter's patterns.
- At the function level, ABI functions are filtered based on the filter's test function matchers and the function kind (`test`, `testFuzz`, `invariant`, `symbolic`).

The internal matchers provide minor adjustments for symbolic testing flag and replay modes.

### Filtering Flow Diagram

```mermaid
flowchart LR
    A["DeployableContracts (contracts: BTreeMap)"] -->|"filter by path + contract name"| B["MultiContractRunner::matching_contracts(filter)"]
    B -->|"filter ABI functions"| C["matching test functions in contract"]
    C --> D["filter.matches_test_function_in_contract(contract_id, func)"]
    D --> E["collected test functions"]
```

The filter pruning ensures only relevant contracts and test functions are run, optimizing test execution.

Sources: [crates/forge/src/multi_runner.rs:99-150]()

---

## Parallel Execution Using Rayon

`MultiContractRunner::test()` executes the test suites of each matching contract in parallel using Rayon:

- A shared EVM backend is spawned initially.
- A Rayon parallel iterator (`par_iter()`) is created over matching contracts.
- Each Rayon worker clones the shared backend to get an independent snapshot to avoid mutable state race conditions.
- Per-contract a new `Executor` instance is configured with its cloned backend.
- Test suite execution is delegated to a `ContractRunner`.
- Test results (`SuiteResult`) are streamed asynchronously via an `mpsc::Sender` channel.

### Parallel Execution Sequence Diagram

```mermaid
sequenceDiagram
    participant MCR as MultiContractRunner::test()
    participant BE as Backend::spawn()
    participant RP as Rayon Parallel Iterator
    participant CR as ContractRunner::run_tests()
    participant CH as mpsc::Sender<(String, SuiteResult)>

    MCR->>BE: spawn shared backend snapshot
    MCR->>RP: iterate contracts.par_iter()
    RP->>CR: per-contract
    CR->>CR: clone backend snapshot
    CR->>CR: instantiate Executor with cloned backend
    CR->>CR: run test setup and tests
    CR->>CH: send SuiteResult
```

The number of Rayon workers defaults to the number of CPU threads available, optimizing resource usage.

Sources: [crates/forge/src/multi_runner.rs:184-282]()

---

## ContractRunner

`ContractRunner<'a, FEN>` manages the execution lifecycle of all tests in a single contract.

```rust
pub(crate) struct ContractRunnerContext<'a, FEN: FoundryEvmNetwork> {
    pub name: &'a str,
    pub contract: &'a TestContract,
    pub executor: Executor<FEN>,
    pub progress: Option<&'a TestsProgress>,
    pub tokio_handle: &'a tokio::runtime::Handle,
    pub tcfg: Cow<'a, TestRunnerConfig<FEN>>,
    pub mcr: &'a MultiContractRunner<FEN>,
}
```

### Setup Phase

The `setup()` method is called once per contract prior to test execution. It performs:

1. Set the sender and `CALLER` account balances to `U256::MAX` to avoid out-of-gas in balance checks.
2. Initializes the deployer nonce to 1 for deterministic contract address deployment.
3. Deploys all external libraries via the pre-determined `LIBRARY_DEPLOYER` address (to avoid nonce conflicts).
4. Deploys the test contract bytecode.
5. Calls the `setUp()` function (if present) on the deployed contract (see `ITest` interface).
6. Collects fuzz fixtures from the deployed contract for fuzz testing preparation.

This procedure ensures that each contract is fully deployed and prepared before any tests run.

Sources: [crates/forge/src/runner.rs:59-74](), [crates/evm/evm/src/executors/mod.rs:80-88]()

---

## Test Execution Flow in ContractRunner

`ContractRunner::run_tests()` executes all ABI functions matching the filter for the specific contract and dispatches them to the proper execution path:

### Test Dispatch Pipeline

```mermaid
flowchart TD
    A["ContractRunner::run_tests(filter)"] --> B["setup()"]
    B -->|setup failed| C["return SuiteResult with setup failure"]
    B -->|setup succeeded| D["iterate over matching ABI functions"]
    D --> E{"TestFunctionKind"}
    E -->|Unit test| F["Executor.call() for unit test"]
    E -->|Fuzz test| G["FuzzedExecutor::fuzz() for fuzz test"]
    E -->|Invariant test| H["InvariantExecutor::invariant_fuzz()"]
    F --> I["Single TestResult"]
    G --> I
    H --> I
    I --> J["Accumulate into SuiteResult"]
    J --> K["Return SuiteResult"]
```

- **Unit Tests**: Functions without parameters, or named with `test` prefix; executed via direct `Executor.call()`.
- **Fuzz Tests**: Functions with parameters or `testFuzz` prefix; executed via `FuzzedExecutor::fuzz()`.
- **Invariant Tests**: Functions with prefix `invariant`; executed via `InvariantExecutor` campaigns, possibly split into multiple workers.

Sources: [crates/forge/src/runner.rs:3-13](), [crates/forge/src/multi_runner.rs:126-129]()

---

## Fuzz and Invariant Test Execution

- Fuzz tests are run using `FuzzedExecutor`, which utilizes the `proptest` test framework. Inputs are generated and minimized on failure.
- Invariant tests run in campaigns using `InvariantExecutor` and can shard invariant test runs across multiple workers based on config (`InvariantWorkers`).
- Both executors collect coverage, traces, and counterexamples for detailed reporting.

Sources: [crates/evm/evm/src/executors/fuzz/mod.rs:184-204](), [crates/evm/evm/src/executors/invariant/mod.rs:303-310](), [crates/config/src/invariant.rs:12-17]()

---

## Result Types

### Hierarchy Overview

```mermaid
graph TD
    A["TestOutcome"] --> B["BTreeMap<String, SuiteResult> (key: artifact id)"]
    B --> C["SuiteResult"]
    C --> D["BTreeMap<String, TestResult> (key: function signature)"]
    C --> E["duration: Duration"]
    C --> F["warnings: Vec<String>"]
    D --> G["TestResult"]
    G --> H["status: TestStatus (Success / Failure / Skipped)"]
    G --> I["kind: TestKind (Unit / Fuzz / Invariant)"]
    G --> J["traces: Traces"]
    G --> K["logs: Vec<Log>"]
    G --> L["gas_used: u64"]
    G --> M["counterexample: Option<CounterExample>"]
```

- `SuiteResult` holds the aggregate result for one contract's tests.
- `TestResult` records the outcome of a single test function.
- `TestOutcome` aggregates results across all test suites (contracts).
- `TestOutcome` reports counts of passed, failed, and skipped tests and can produce human-readable summaries.

Sources: [crates/forge/src/result.rs:38-132]()

---

## Progress Reporting

Test progress is reported through the `TestsProgress` struct which uses the `indicatif` crate to render rich, multi-line progress bars on the terminal.

- `MultiContractRunner::test()` starts progress reporting if enabled.
- For fuzz tests, `start_fuzz_progress()` attaches a fuzz-specific progress bar during fuzz runs.
- Progress bars are updated concurrently with Rayon parallel tests.

Sources: [crates/forge/src/multi_runner.rs:197-236](), [crates/forge/src/runner.rs:3-13]()

---

## Early Exit on Failure

Tests can signal early termination using an `EarlyExit` handle which instructs parallel fuzz workers to stop immediately upon detecting failures or timeout.

- `SharedFuzzState` holds global and local early exit tokens to coordinate worker stopping.
- Early exit is respected across all parallel threads in `fuzz` and `invariant` executors.

Sources: [crates/evm/evm/src/executors/fuzz/mod.rs:112-164]()

---

## Library Deployment Handling

Foundry deploys external library contracts through a special deployer account to normalize their addresses and avoid affecting contract nonces.

- The `LIBRARY_DEPLOYER` constant address (`0x1F95D37F27EA0dEA9C252FC09D5A6eaA97647353`) is dedicated for library deployment.
- Library bytecode is deployed once per test run under this address.
- Subsequently, test contracts are linked against these predeployed libraries at deterministic addresses.

This design prevents library deployments from interfering with transactional nonces in test runs.

Sources: [crates/forge/src/runner.rs:64-64](), [crates/forge/src/multi_runner.rs:67-70]()

---

# Summary

The `forge test` runner leverages `MultiContractRunner` to orchestrate running tests in multiple contracts in parallel. Each contract is handled by a `ContractRunner` which deploys the contract, applies inline config overrides, sets up the environment, then dispatches individual tests (unit, fuzz, invariant) to their appropriate executors.

Test discovery is done by filtering the compiled artifacts and ABI functions according to complex user filters. Tests run in parallel Rayon threads, each with their own `Executor` (holding cloned EVM state) to ensure isolation. Test results are collected into `SuiteResult`s and aggregated in a final `TestOutcome` returned to the CLI.

Progress is reported live via terminal progress bars, and early exit ensures fast termination on failures. Library deployments use a fixed deployer address to keep state consistent.

This modular design balances flexibility, scalability, and performance for Foundry's extensive testing workflows.

Sources:  
- [crates/forge/src/multi_runner.rs:49-282]()  
- [crates/forge/src/runner.rs:59-120]()  
- [crates/forge/src/result.rs:38-191]()  
- [crates/evm/evm/src/executors/fuzz/mod.rs:184-204]()  
- [crates/evm/evm/src/executors/invariant/mod.rs:303-310]()  
- [crates/config/src/invariant.rs:12-17]()

---

# Page: Cheatcodes

# Cheatcodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [crates/cast/src/rlp_converter.rs](crates/cast/src/rlp_converter.rs)
- [crates/cast/tests/cli/selectors.rs](crates/cast/tests/cli/selectors.rs)
- [crates/cheatcodes/Cargo.toml](crates/cheatcodes/Cargo.toml)
- [crates/cheatcodes/assets/cheatcodes.json](crates/cheatcodes/assets/cheatcodes.json)
- [crates/cheatcodes/assets/cheatcodes.schema.json](crates/cheatcodes/assets/cheatcodes.schema.json)
- [crates/cheatcodes/spec/src/cheatcode.rs](crates/cheatcodes/spec/src/cheatcode.rs)
- [crates/cheatcodes/spec/src/symbolic.rs](crates/cheatcodes/spec/src/symbolic.rs)
- [crates/cheatcodes/spec/src/vm.rs](crates/cheatcodes/spec/src/vm.rs)
- [crates/cheatcodes/src/crypto.rs](crates/cheatcodes/src/crypto.rs)
- [crates/cheatcodes/src/evm.rs](crates/cheatcodes/src/evm.rs)
- [crates/cheatcodes/src/evm/fork.rs](crates/cheatcodes/src/evm/fork.rs)
- [crates/cheatcodes/src/evm/mapping.rs](crates/cheatcodes/src/evm/mapping.rs)
- [crates/cheatcodes/src/evm/mock.rs](crates/cheatcodes/src/evm/mock.rs)
- [crates/cheatcodes/src/evm/prank.rs](crates/cheatcodes/src/evm/prank.rs)
- [crates/cheatcodes/src/fs.rs](crates/cheatcodes/src/fs.rs)
- [crates/cheatcodes/src/inspector.rs](crates/cheatcodes/src/inspector.rs)
- [crates/cheatcodes/src/json.rs](crates/cheatcodes/src/json.rs)
- [crates/cheatcodes/src/lib.rs](crates/cheatcodes/src/lib.rs)
- [crates/cheatcodes/src/script.rs](crates/cheatcodes/src/script.rs)
- [crates/cheatcodes/src/string.rs](crates/cheatcodes/src/string.rs)
- [crates/cheatcodes/src/test.rs](crates/cheatcodes/src/test.rs)
- [crates/cheatcodes/src/test/assert.rs](crates/cheatcodes/src/test/assert.rs)
- [crates/cheatcodes/src/test/assume.rs](crates/cheatcodes/src/test/assume.rs)
- [crates/cheatcodes/src/test/expect.rs](crates/cheatcodes/src/test/expect.rs)
- [crates/cheatcodes/src/test/revert_handlers.rs](crates/cheatcodes/src/test/revert_handlers.rs)
- [crates/cheatcodes/src/toml.rs](crates/cheatcodes/src/toml.rs)
- [crates/cheatcodes/src/utils.rs](crates/cheatcodes/src/utils.rs)
- [crates/common/src/mapping_slots.rs](crates/common/src/mapping_slots.rs)
- [crates/common/src/selectors.rs](crates/common/src/selectors.rs)
- [crates/common/src/slot_identifier.rs](crates/common/src/slot_identifier.rs)
- [crates/config/src/filter.rs](crates/config/src/filter.rs)
- [crates/evm/core/src/backend/cow.rs](crates/evm/core/src/backend/cow.rs)
- [crates/evm/core/src/backend/mod.rs](crates/evm/core/src/backend/mod.rs)
- [crates/evm/core/src/backend/snapshot.rs](crates/evm/core/src/backend/snapshot.rs)
- [crates/evm/core/src/decode.rs](crates/evm/core/src/decode.rs)
- [crates/evm/core/src/env.rs](crates/evm/core/src/env.rs)
- [crates/evm/core/src/fork/database.rs](crates/evm/core/src/fork/database.rs)
- [crates/evm/core/src/utils.rs](crates/evm/core/src/utils.rs)
- [crates/evm/evm/src/inspectors/stack.rs](crates/evm/evm/src/inspectors/stack.rs)
- [crates/evm/networks/README.md](crates/evm/networks/README.md)
- [crates/evm/traces/src/identifier/signatures.rs](crates/evm/traces/src/identifier/signatures.rs)
- [crates/forge/src/cmd/inspect.rs](crates/forge/src/cmd/inspect.rs)
- [crates/forge/src/cmd/selectors.rs](crates/forge/src/cmd/selectors.rs)
- [crates/forge/tests/cli/failure_assertions.rs](crates/forge/tests/cli/failure_assertions.rs)
- [crates/forge/tests/cli/test_cmd/repros.rs](crates/forge/tests/cli/test_cmd/repros.rs)
- [crates/forge/tests/fixtures/ExpectRevertFailures.t.sol](crates/forge/tests/fixtures/ExpectRevertFailures.t.sol)
- [crates/verify/Cargo.toml](crates/verify/Cargo.toml)
- [crates/verify/src/bytecode.rs](crates/verify/src/bytecode.rs)
- [crates/verify/src/utils.rs](crates/verify/src/utils.rs)
- [docs/dev/README.md](docs/dev/README.md)
- [docs/dev/architecture.md](docs/dev/architecture.md)
- [docs/dev/cheatcodes.md](docs/dev/cheatcodes.md)
- [docs/dev/debugging.md](docs/dev/debugging.md)
- [docs/dev/networks.md](docs/dev/networks.md)
- [testdata/default/cheats/Assert.t.sol](testdata/default/cheats/Assert.t.sol)
- [testdata/default/cheats/ExpectRevert.t.sol](testdata/default/cheats/ExpectRevert.t.sol)
- [testdata/default/cheats/Fork2.t.sol](testdata/default/cheats/Fork2.t.sol)
- [testdata/default/cheats/Json.t.sol](testdata/default/cheats/Json.t.sol)
- [testdata/default/cheats/StateDiffBytesString.t.sol](testdata/default/cheats/StateDiffBytesString.t.sol)
- [testdata/default/cheats/Toml.t.sol](testdata/default/cheats/Toml.t.sol)
- [testdata/fixtures/Toml/nested_toml_struct.toml](testdata/fixtures/Toml/nested_toml_struct.toml)
- [testdata/fixtures/Toml/test.toml](testdata/fixtures/Toml/test.toml)
- [testdata/utils/Vm.sol](testdata/utils/Vm.sol)

</details>



Cheatcodes are Solidity interface functions callable from test and script contracts that enable extensive manipulation of the Ethereum Virtual Machine (EVM) environment, blockchain state, and the host filesystem beyond standard smart contract capabilities. They allow tests and scripts to modify block parameters, fork blockchain state, mock calls, expect reverts, manipulate storage, and interact with external systems—effectively bridging Solidity code and Foundry’s test environment internals.

Test contracts invoke cheatcodes by calling functions on the global `vm` interface, targeting the special address `CHEATCODE_ADDRESS` (`0x7109709ECfa91a80626fF3989D68f67F5b1DD12D`). The cheatcode system detects calls to this address via the `Cheatcodes` inspector, decodes the calls against a generated Solidity interface spec, dispatches to Rust-implemented cheatcode traits, mutates the EVM state or external state, and returns results directly to the contract call.

This page documents the full cheatcode system from the Solidity interface spec, the inspector that intercepts calls to `CHEATCODE_ADDRESS`, the dispatch and trait system, the cheatcode context (`CheatsCtxt`), and major cheatcode categories: EVM state manipulation, pranks and broadcasting, mocked calls, expected reverts, filesystem interactions, and cryptography capabilities.

---

## Cheatcode Solidity Interface Specification

The cheatcodes conform to a Solidity interface spec named `Vm`, defined in Solidity-compatible syntax and annotated for Foundry’s ABI generation and macro processing. This interface is used for ABI encoding/decoding of the cheatcode calls to/from Solidity.

```solidity
interface Vm {
    error CheatcodeError(string message);

    enum CallerMode {
        None,
        Broadcast,
        RecurrentBroadcast,
        Prank,
        RecurrentPrank
    }

    enum AccountAccessKind {
        Call,
        DelegateCall,
        CallCode,
        StaticCall,
        Create,
        SelfDestruct,
        Resume,
        Balance,
        Extcodesize,
        Extcodehash,
        Extcodecopy
    }

    enum ForgeContext {
        TestGroup,
        Test,
        Coverage,
        Snapshot,
        ScriptGroup,
        ScriptDryRun,
        ScriptBroadcast,
        ScriptResume,
        Unknown
    }

    struct Log {
        bytes32[] topics;
        bytes data;
        address emitter;
    }

    // More structs and functions follow...
}
```

- The full specification is annotated with multiple enums (e.g., `CallerMode` for prank/broadcast modes), structs (logs, RPC info), and numerous functions corresponding to cheatcodes grouped by functionality (EVM manipulation, mocking, expectations, filesystem access, etc.).

- This interface is the basis for generating encoding/decoding Rust code via the `foundry_macros::Cheatcode` derive macro and alloy_sol_types binding, ensuring type safety and Solidity ABI compliance between Solidity test code and Rust implementation.

Sources: [crates/cheatcodes/spec/src/vm.rs:10-190](), [crates/cheatcodes/assets/cheatcodes.json]().

---

## Cheatcodes Inspector and CHEATCODE_ADDRESS Interception

Cheatcode invocations appear as calls to the fixed address `CHEATCODE_ADDRESS` inside the EVM. The core cheatcode logic integrates into the EVM execution environment as a revm `Inspector` implementation called `Cheatcodes`, defined in `crates/cheatcodes/src/inspector.rs`.

- The `Cheatcodes` inspector hooks into key EVM execution points such as calls (`call_with_executor`), opcode stepping (`step`), and contract creation (`create_end`).

- When a transaction attempts a call to `CHEATCODE_ADDRESS`, the inspector intercepts the call and decodes the calldata into a typed cheatcode call enum using the Solidity interface ABI.

- After decoding, it dispatches the call to Rust implementations of each cheatcode, which may modify EVM state, fork state, or external state.

- The inspector also tracks prank conditions (caller/origin overrides), mocked calls (returning canned responses), expected calls and reverts, storage access recording, and other behaviors as part of its hook logic.

### Typical Control Flow for Cheatcode Calls

```mermaid
graph TB
    Contract["Test Contract"]
    CallVm["vm.someCheatcode()"]
    CallCheatcode["Cheatcodes Inspector\ncall_with_executor()"]
    CheckAddress["Is target == CHEATCODE_ADDRESS?"]
    DecodeCall["Decode calldata via Vm::VmCalls ABI"]
    Dispatch["Dispatch call with Cheatcode::apply()/apply_stateful()/apply_full()"]
    ModifyState["Modify EVM or external state"]
    ReturnResult["Return ABI-encoded result or revert error"]
    
    Contract --> CallVm
    CallVm --> CallCheatcode
    CallCheatcode --> CheckAddress
    CheckAddress -- Yes --> DecodeCall
    CheckAddress -- No --> ReturnResult
    DecodeCall --> Dispatch
    Dispatch --> ModifyState
    ModifyState --> ReturnResult
```

- If target address is not `CHEATCODE_ADDRESS`, the call proceeds normally.
- Otherwise, the inspector decodes the call and runs the Rust implementation.

Sources: [crates/cheatcodes/src/inspector.rs:695-760](), [crates/cheatcodes/src/evm.rs:118-130](), [crates/evm/core/src/backend/mod.rs:5](), [crates/cheatcodes/spec/src/vm.rs:21-120]().

---

## The Cheatcode Trait and Multiple `apply` Variants

The core Rust interface for implementing cheatcodes is the `Cheatcode` trait. Each cheatcode call type implements this trait to handle the call execution.

```rust
pub trait Cheatcode {
    fn apply<FEN: FoundryEvmNetwork>(&self, state: &mut Cheatcodes<FEN>) -> Result {
        Ok(Default::default()) // default do nothing
    }

    fn apply_stateful<FEN: FoundryEvmNetwork>(&self, ccx: &mut CheatsCtxt<'_, '_, FEN>) -> Result {
        self.apply(ccx.state)
    }

    fn apply_full<FEN: FoundryEvmNetwork>(
        &self,
        ccx: &mut CheatsCtxt<'_, '_, FEN>,
        executor: &mut dyn CheatcodesExecutor<FEN>
    ) -> Result {
        self.apply_stateful(ccx)
    }
}
```

- `apply()`: Receives only the cheatcode inspector state (`Cheatcodes`). Suitable for read-only or simple state cheatcodes, like label management or filesystem read helpers.

- `apply_stateful()`: Receives the combined cheatcode and EVM execution context wrapper (`CheatsCtxt`). Allows cheatcodes to interact with live EVM state, chains, and forks.

- `apply_full()`: Receives above + an executor handle (`CheatcodesExecutor`) for nested EVM executions, transaction replay, or advanced behaviors requiring nested calls.

### Cheatcode Dispatch Flow

When `Cheatcodes::apply_cheatcode()` receives a decoded cheatcode call enum, it uses the `apply_dispatch()` helper to call the appropriate trait method for that type:

```mermaid
flowchart TD
    ApplyCheatcode["Cheatcodes::apply_cheatcode()"]
    Dispatch["apply_dispatch()"]
    -+-|call|-> PC[Cheatcode::apply(), Cheatcode::apply_stateful(), or Cheatcode::apply_full()]
    PC --> Result[ABI encode return or error]

    ApplyCheatcode -.-> Dispatch
```

Sources: [crates/cheatcodes/src/lib.rs:70-101](), [crates/cheatcodes/src/inspector.rs:608-640](), [crates/cheatcodes/spec/src/vm.rs:21-190]().

---

## CheatsCtxt: The Cheatcode Execution Context Wrapper

`CheatsCtxt` is a struct wrapping references to the cheatcode state and the current EVM execution context (`FoundryContextFor`) in Rust generics:

```rust
pub struct CheatsCtxt<'a, 'b, FEN: FoundryEvmNetwork> {
    /// Reference to mutable cheatcode state.
    pub state: &'a mut Cheatcodes<FEN>,
    /// Reference to mutable EVM execution context.
    pub ecx: &'b mut FoundryContextFor<'b, FEN>,
}
```

It provides a compact execution context to cheatcode implementations that require read/write access to both cheatcodes and the live EVM state (e.g., to snapshot state, manipulate account balances, call nested transactions).

For cheatcodes requiring nested EVM operations (e.g., `transact` cheatcode that replays historical txs), an executor implementing `CheatcodesExecutor` is passed which provides methods to spawn fresh nested EVM instances from current context:

- `with_nested_evm()`: Clones current state and runs nested execution.
- `transact_on_db()`: Replays past transactions on the forked database.
- `with_fresh_nested_evm()`: Runs a nested execution on a fresh database/environment without state merging.

Sources: [crates/cheatcodes/src/lib.rs:103-135](), [crates/cheatcodes/src/inspector.rs:80-150](), [crates/cheatcodes/src/inspector.rs:138-165]().

---

## Cheatcode Categories

Cheatcodes group naturally into several major categories based on their intent and effects.

### 1. EVM State Manipulation

These cheatcodes modify block environment parameters, account state, or EVM internals.

| Cheatcode         | Effect                                          | Key Implementation / File                 |
| ----------------- | ----------------------------------------------- | ---------------------------------------- |
| `roll(uint256)`   | Changes `block.number`                          | Changes block env using setters [evm/core/src/env.rs:66-102]() |
| `warp(uint256)`   | Changes `block.timestamp`                       | Same as above                            |
| `fee(uint256)`    | Sets `block.basefee`                            | Same as above                            |
| `chainId(uint256)`| Changes EVM config chain ID                     | Same as above                            |
| `deal(address,uint256)` | Sets account balance                     | Directly modifies `JournaledState` or `AccountInfo` in state [cheatcodes/src/evm.rs:120-130]() |
| `etch(address,bytes)`    | Sets account bytecode                          | [cheatcodes/src/evm.rs:39-66]()         |
| `store(address,bytes32,bytes32)` | Writes to contract storage slot          | [cheatcodes/src/evm.rs:630-670]()       |
| `record()`        | Records storage slot reads and writes for tracking accesses | Uses `RecordAccess` struct [cheatcodes/src/evm.rs:75-105]() |

### Storage Access Tracking

The `record()` cheatcode enables tracking of specific storage slot reads and writes, stored inside the `RecordAccess` struct which records per-address slot accesses.

Sources: [crates/cheatcodes/src/evm.rs:70-110](), [crates/evm/core/src/env.rs:66-102]().

---

### 2. Pranks and Broadcast Control

Pranks allow overriding the `msg.sender` and `tx.origin` for calls to simulate different caller scenarios.

- Pranks are managed via the `Prank` struct, stored in the cheatcode state `pranks` hashmap.

- When prank mode is active, `Cheatcodes::call_with_executor` modifies the current call context caller and origin accordingly.

- Broadcast cheatcodes accumulate calls for later on-chain broadcast during scripting.

Sources: [crates/cheatcodes/src/evm/prank.rs:1-65](), [crates/cheatcodes/src/inspector.rs:695-860]().

---

### 3. Mocked Calls

Mocked calls enable intercepting calls to specific addresses and replacing them with user-provided return data.

- `mocked_calls` is a mapping inside `Cheatcodes` from target address and calldata prefix to mock data.

- The inspector's call hook checks if the current call matches a mocked call, and returns the mocked value instead of executing the real call.

Sources: [crates/cheatcodes/src/evm/mock.rs:4-40](), [crates/cheatcodes/src/inspector.rs:695-860]().

---

### 4. Expected Reverts and Call Expectations

The expectation framework lets tests specify that certain calls or contract events must happen or revert.

- Internally tracked via `expected_revert`, `expected_calls`, `expected_emits` in the cheatcode state.

- On call or emit events, expectations are checked and actual counts updated.

- If expectations are not met, the system fails the test.

Sources: [crates/cheatcodes/src/test/expect.rs:1-200](), [crates/cheatcodes/src/inspector.rs:695-880]().

---

### 5. Filesystem Access Cheatcodes

Cheatcodes interacting with the filesystem perform host file reads, writes, directory listings, and metadata queries.

- All paths are validated against the `FsAccessKind` permission model before access.

- Cheatcodes include `readFile`, `writeFile`, `readDir`, `exists`, `isDir`, `isFile`, `projectRoot`, `currentFilePath`, `unixTime`, etc.

- These are implemented in the `fs.rs` module and interact with Rust `std::fs` and `walkdir`.

Sources: [crates/cheatcodes/src/fs.rs:1-200](), [crates/cheatcodes/src/inspector.rs:540-600]().

---

### 6. Cryptographic Operations

Crypto cheatcodes provide access to common cryptographic utilities, such as ECDSA signing and key derivation.

- Implemented in `crypto.rs`.

- Examples include `ecdsaSign`, `deriveKey`, and potentially hashing or signature verification helpers.

Sources: [crates/cheatcodes/src/crypto.rs:1-20]().

---

## Cheatcodes Dispatcher & Execution Flow

### Incoming Cheatcode Call Handling

1. The EVM executes a call; if the target address is `CHEATCODE_ADDRESS` the `Cheatcodes` inspector intercepts.

2. The calldata is ABI-decoded into the generated Rust enum binding of the cheatcode calls (`Vm::VmCalls`).

3. Permissions are checked to ensure cheatcodes can be accessed from the current caller (forking restrictions apply).

4. Dispatch via `apply_dispatch()` calls the corresponding implementation method for the cheatcode.

5. The cheatcode mutates EVM or external state through references in `Cheatcodes` or `CheatsCtxt`.

6. The output is ABI-encoded and returned to the calling contract.

### Cheatcode Inspector Hook Summary

| Hook Method                   | Role                                      | Examples of Cheatcodes / Features                 |
|------------------------------|-------------------------------------------|--------------------------------------------------|
| `call_with_executor()`        | Intercepts calls to `CHEATCODE_ADDRESS`  | Dispatch, apply pranks, mocked calls, expect calls |
| `step()`                     | Records storage access and PC for breakpoints | Record storage reads/writes, gas metering         |
| `create_end()`               | Allows cheatcode access for created contract | `allowCheatcodes()`, intercept creation initcode |

Sources: [crates/cheatcodes/src/inspector.rs:695-900](), [crates/evm/evm/src/inspectors/stack.rs:50-140]().

---

## Mermaid Diagrams

### Cheatcode System Overview (Code & Contract Interaction)

```mermaid
graph TB
    TestContract["Solidity Test Contract"]
    VmCall["Call vm.<cheatcode>()"]
    CheatcodeAddr["0x7109709ECfa91a80626fF3989D68f67F5b1DD12D\n(CHEATCODE_ADDRESS)"]
    CheatcodesInspector["Cheatcodes Inspector\n(call_with_executor hook)"]
    CallDecode["Decode calldata via Vm::VmCalls ABI"]
    DispatchApply["Dispatch to Cheatcode::apply*()"]
    EVMState["Modify EVM / external state"]
    ReturnVal["ABI encode and return result"]

    TestContract -->|Calls| VmCall
    VmCall -->|To| CheatcodeAddr
    CheatcodeAddr --> CheatcodesInspector
    CheatcodesInspector --> CallDecode
    CallDecode --> DispatchApply
    DispatchApply --> EVMState
    EVMState --> ReturnVal
    ReturnVal --> TestContract
```

---

### Cheatcode Entity Relationships to Code Entities

```mermaid
graph TD
    Cheatcodes["Cheatcodes (struct)"]
    CheatsConfig["CheatsConfig (config)"]
    CheatsCtxt["CheatsCtxt (wrapper for Cheatcodes + FoundryContext)"]
    Executor["CheatcodesExecutor (trait)"]

    Pranks["pranks: BTreeMap<usize, Prank>"]
    Mocks["mocked_calls: HashMap<Address, ...>"]
    Expects["expected_revert: Option<ExpectedRevert>"]
    Forks["active_fork_id: Option<LocalForkId>"]

    Cheatcodes --> CheatsConfig
    Cheatcodes --> Pranks
    Cheatcodes --> Mocks
    Cheatcodes --> Expects
    Cheatcodes --> Forks
    CheatsCtxt --> Cheatcodes
    CheatsCtxt --> FoundryContext["FoundryContextFor<'_, FEN>"]
    Executor --runs on--> Cheatcodes

    FoundryContext --represents--> EVMState["EVM state / backend"]
```

---

### Nested EVM Execution in Cheatcodes

```mermaid
sequenceDiagram
    participant CC as Cheatcode Impl
    participant EXEC as CheatcodesExecutor
    participant NEVM as NestedEVM instance

    CC->>EXEC: with_nested_evm(cheats, ecx, closure)
    EXEC->>NEVM: Run nested EVM frame (call or create)
    NEVM->>NEVM: Execute EVM instructions
    NEVM-->>EXEC: Return FrameResult (success/fail)
    EXEC-->>CC: Return Result
```

This mechanism enables cheatcodes to spawn nested EVM executions for features like replaying historical transactions, creating contracts inside a cheatcode, or nested call logic.

Sources: [crates/cheatcodes/src/inspector.rs:80-160](), [crates/cheatcodes/src/inspector.rs:134-165]().

---

## Summary

The Foundry cheatcode system offers a powerful interface bridging Solidity test contracts and host test runtime effects. Its architecture:

- Defines a detailed Solidity ABI interface `Vm` for cheatcodes.
- Uses an inspector (`Cheatcodes`) that intercepts calls to `CHEATCODE_ADDRESS`.
- Decodes calls and dispatches to Rust implementations via the `Cheatcode` trait.
- Organizes cheatcodes into categories handling EVM environment, mock and prank, forks, filesystem, crypto, and test expectations.
- Uses `CheatsCtxt` and `CheatcodesExecutor` to provide flexible access to EVM state and nested execution.
- Integrates deeply with the revm EVM and backend abstractions to provide mutable blockchain state and fork control.

This design simplifies creating sophisticated test scenarios, mocking, state manipulation, and scripting features with native type safety and extensibility.

---

# References and Sources

- `crates/cheatcodes/src/inspector.rs:1-180,600-900,1200-1360`  
- `crates/cheatcodes/spec/src/vm.rs:10-190`  
- `crates/cheatcodes/src/lib.rs:60-110`  
- `crates/cheatcodes/src/evm.rs:1-130,600-670`  
- `crates/evm/core/src/backend/mod.rs:1-140`  
- `crates/evm/core/src/env.rs:60-102`  
- `crates/cheatcodes/src/evm/prank.rs:1-65`  
- `crates/cheatcodes/src/evm/mock.rs:1-50`  
- `crates/cheatcodes/src/test/expect.rs:1-200`  
- `crates/cheatcodes/src/fs.rs:1-200`  
- `crates/cheatcodes/src/crypto.rs:1-20`  
- `crates/evm/evm/src/inspectors/stack.rs:45-135`

---

# Page: Fuzzing & Invariant Testing

# Fuzzing & Invariant Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/config/src/fuzz.rs](crates/config/src/fuzz.rs)
- [crates/config/src/invariant.rs](crates/config/src/invariant.rs)
- [crates/evm/evm/src/executors/corpus.rs](crates/evm/evm/src/executors/corpus.rs)
- [crates/evm/evm/src/executors/fuzz/mod.rs](crates/evm/evm/src/executors/fuzz/mod.rs)
- [crates/evm/evm/src/executors/invariant/error.rs](crates/evm/evm/src/executors/invariant/error.rs)
- [crates/evm/evm/src/executors/invariant/mod.rs](crates/evm/evm/src/executors/invariant/mod.rs)
- [crates/evm/evm/src/executors/invariant/replay.rs](crates/evm/evm/src/executors/invariant/replay.rs)
- [crates/evm/evm/src/executors/invariant/result.rs](crates/evm/evm/src/executors/invariant/result.rs)
- [crates/evm/evm/src/executors/invariant/shrink.rs](crates/evm/evm/src/executors/invariant/shrink.rs)
- [crates/evm/evm/src/executors/mod.rs](crates/evm/evm/src/executors/mod.rs)
- [crates/evm/fuzz/Cargo.toml](crates/evm/fuzz/Cargo.toml)
- [crates/evm/fuzz/src/inspector.rs](crates/evm/fuzz/src/inspector.rs)
- [crates/evm/fuzz/src/invariant/mod.rs](crates/evm/fuzz/src/invariant/mod.rs)
- [crates/evm/fuzz/src/lib.rs](crates/evm/fuzz/src/lib.rs)
- [crates/evm/fuzz/src/strategies/calldata.rs](crates/evm/fuzz/src/strategies/calldata.rs)
- [crates/evm/fuzz/src/strategies/invariants.rs](crates/evm/fuzz/src/strategies/invariants.rs)
- [crates/evm/fuzz/src/strategies/literals.rs](crates/evm/fuzz/src/strategies/literals.rs)
- [crates/evm/fuzz/src/strategies/mod.rs](crates/evm/fuzz/src/strategies/mod.rs)
- [crates/evm/fuzz/src/strategies/param.rs](crates/evm/fuzz/src/strategies/param.rs)
- [crates/evm/fuzz/src/strategies/state.rs](crates/evm/fuzz/src/strategies/state.rs)
- [crates/forge/src/cmd/test/mod.rs](crates/forge/src/cmd/test/mod.rs)
- [crates/forge/src/multi_runner.rs](crates/forge/src/multi_runner.rs)
- [crates/forge/src/result.rs](crates/forge/src/result.rs)
- [crates/forge/src/runner.rs](crates/forge/src/runner.rs)
- [crates/forge/tests/cli/test_cmd/fuzz.rs](crates/forge/tests/cli/test_cmd/fuzz.rs)
- [crates/forge/tests/cli/test_cmd/invariant/common.rs](crates/forge/tests/cli/test_cmd/invariant/common.rs)
- [crates/forge/tests/cli/test_cmd/invariant/handler.rs](crates/forge/tests/cli/test_cmd/invariant/handler.rs)
- [crates/forge/tests/cli/test_cmd/invariant/mod.rs](crates/forge/tests/cli/test_cmd/invariant/mod.rs)
- [crates/forge/tests/cli/test_cmd/invariant/storage.rs](crates/forge/tests/cli/test_cmd/invariant/storage.rs)
- [crates/forge/tests/cli/test_cmd/invariant/target.rs](crates/forge/tests/cli/test_cmd/invariant/target.rs)
- [crates/forge/tests/cli/test_cmd/mod.rs](crates/forge/tests/cli/test_cmd/mod.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_invariant.rs](crates/forge/tests/cli/test_cmd/symbolic_invariant.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_parity/crytic.rs](crates/forge/tests/cli/test_cmd/symbolic_parity/crytic.rs)
- [crates/forge/tests/fixtures/invariant_traces.svg](crates/forge/tests/fixtures/invariant_traces.svg)

</details>



This page documents Foundry's fuzzing and invariant testing capabilities, focusing on the `FuzzedExecutor` and `InvariantExecutor` implementations. It covers the configurable inputs via `FuzzConfig` and `InvariantConfig`, integration with `proptest`'s `TestRunner`, the `EvmFuzzState` and `FuzzFixtures` fuzzing states, coverage-guided corpus management with `WorkerCorpus`, parallel fuzzing workers, counterexample shrinking, as well as failure persistence and replay mechanisms. For broader context on test orchestration and cheatcodes, see these linked pages: [Test Runner](#3.1) and [Cheatcodes](#3.2).

---

## Overview

Foundry implements two main property-based testing engines integrated into its testing framework:

- **Fuzz Testing**: Targets single function calls with random arguments to detect failures or unexpected behavior. Implemented by the `FuzzedExecutor` which utilizes the `proptest` property testing library to generate and shrink inputs based on the `FuzzConfig` parameters. 

- **Invariant Testing**: Targets multi-call sequences across one or multiple contracts, checking that user-defined invariants (specified as Solidity functions) hold after sequences of calls. Implemented by the `InvariantExecutor` which runs call sequences guided by `InvariantConfig` and employs more complex state and failure handling including shrinking entire call sequences.

Both fuzz and invariant executors leverage a coverage-guided corpus system (`WorkerCorpus`) that retains sequences with interesting code paths, facilitating mutation and discovery of new coverage points. The system supports parallel fuzz workers using Rayon and integrates failure replay and shrinking to improve debugging and reduce failure cases to minimal reproducing inputs.

---

## Fuzz Testing Architecture

### FuzzedExecutor Workflow

The `FuzzedExecutor` wraps an `Executor` configured for fuzzing a single contract function and drives input generation, execution, and failure detection:

```mermaid
graph TB
  subgraph "Test Function"
    FUNC["test_fuzz(uint256 x, address y)"]
  end

  subgraph "FuzzedExecutor"
    RUNNER["FuzzedExecutor<br/>{executor_f, runner, config}"]
    FUZZ_METHOD["fuzz()"]
    SINGLE["single_fuzz(FuzzCase)"]
  end

  subgraph "Input Generation"
    STRATEGY["proptest Strategy"]
    DICT_STRAT["fuzz_calldata_from_state()"]
    PARAM_STRAT["fuzz_calldata()"]
    STATE["EvmFuzzState<br/>{inner: FuzzDictionary}"]
    CORPUS["WorkerCorpus"]
  end

  subgraph "Parallel Execution"
    WORKER["WorkerState"]
    SHARED["SharedFuzzState"]
    RAYON["Rayon Parallel Iterator"]
  end

  subgraph "Execution"
    CALL["executor.call_raw()"]
    RESULT["RawCallResult"]
  end

  subgraph "Outcome"
    CASE["CaseOutcome<br/>{gas, traces, coverage}"]
    COUNTER["CounterExampleOutcome<br/>{calldata, result}"]
    SHRINK["Input Shrinking<br/>(proptest)"]
  end

  FUNC --> RUNNER
  RUNNER --> FUZZ_METHOD
  FUZZ_METHOD --> RAYON
  RAYON --> WORKER

  WORKER --> STRATEGY
  STRATEGY --> DICT_STRAT
  STRATEGY --> PARAM_STRAT
  DICT_STRAT --> STATE
  PARAM_STRAT -.-> STATE

  STATE --> CORPUS
  CORPUS --> SINGLE
  SINGLE --> CALL
  CALL --> RESULT

  RESULT --> CASE
  RESULT --> COUNTER

  COUNTER --> SHRINK
```

**Key Points:**

- **Initialization**: `FuzzedExecutor::new` creates a `TestRunner` with the desired random seed and config, sets the target caller address, and determines `num_workers` based on CPU threads or config [crates/evm/evm/src/executors/fuzz/mod.rs:201-210]().
  
- **Parallel Fuzz Workers**: Runs are parallelized with Rayon. Each worker runs fuzz iterations, generates inputs using a combined strategy, and executes transactions until early exit or timeout [crates/evm/evm/src/executors/fuzz/mod.rs:160-164]().

- **Input Strategy**: Uses a combination of two Proptest strategies: 
  - `fuzz_calldata_from_state()` generates arguments seeded by the `EvmFuzzState` dictionary derived from contract storage and other sources [crates/evm/fuzz/src/strategies/state.rs:30-42]().
  - `fuzz_calldata()` generates arbitrary arguments from the function parameter types [crates/evm/fuzz/src/strategies/calldata.rs]().

- **Corpus & Coverage**: `WorkerCorpus` tracks input sequences that yield new coverage, supporting mutation and prioritization during fuzzing [crates/evm/evm/src/executors/corpus.rs]().

- **Failure & Shrinking**: Upon finding a failing input, it is shrunk by proptest's built-in shrinking to minimize the input required to reproduce the failure [crates/evm/fuzz/src/lib.rs:1-10]().

**WorkerState and SharedFuzzState** synchronize fuzzing statistics, detect failures globally, and coordinate early exits and timing [crates/evm/evm/src/executors/fuzz/mod.rs:50-147]().

---

### EvmFuzzState and FuzzFixtures

`EvmFuzzState` represents an immutable fuzz dictionary of interesting values extracted from the EVM backend state (e.g., values in storage, addresses, literals from bytecode) that seed fuzz input generation. It is shared among parallel fuzz workers to enable coverage-guided generation.

- Derived from the initial test setup state snapshot.
- Supports collecting values from returned logs, return data, and state mutations after each fuzz call to enrich the dictionary dynamically.
- Can be converted into a mutable `InvariantFuzzState` for use in invariant testing [crates/evm/fuzz/src/strategies/state.rs:33-197]().

`FuzzFixtures` gather initial values from contract storage and view functions before fuzzing starts, providing more targeted initial inputs extracted from the tested contract [crates/forge/src/runner.rs:34-38]().

---

## Invariant Testing Architecture

### InvariantExecutor Workflow

Invariant testing in Foundry uses `InvariantExecutor` to fuzz sequences of transactions, continuously checking user-defined Solidity invariants amid multi-call sequences:

```mermaid
graph TB
  subgraph "InvariantExecutor Entities"
    INV_EXEC["InvariantExecutor"]
    INV_TEST["IInvariantTest Interface"]
    INV_CAMPAIGN["InvariantCampaignSpec & InvariantCampaignState"]
    INV_FAIL["InvariantFailures"]
  end
  
  subgraph "Execution Components"
    STRAT["invariant_strat()"]
    RUNNER["proptest::TestRunner"]
    CORPUS["WorkerCorpus"]
  end
  
  subgraph "Sequence Logic"
    DEPTH["for depth in 0..config.depth"]
    EXEC_TX["execute_tx()"]
    COMMIT["executor.commit()"]
    CHECK_INV["assert_invariants()"]
  end
  
  subgraph "Post-Failure"
    SHRINK["check_sequence() / shrink_sequence_by_removing()"]
    REPLAY["replay_error()"]
  end
  
  INV_EXEC --> INV_TEST
  INV_TEST --> INV_CAMPAIGN
  INV_CAMPAIGN --> INV_FAIL

  INV_EXEC --> RUNNER
  RUNNER --> STRAT
  STRAT --> CORPUS

  INV_EXEC --> DEPTH
  DEPTH --> EXEC_TX
  EXEC_TX --> COMMIT
  COMMIT --> CHECK_INV
  
  CHECK_INV -->|failure| SHRINK
  SHRINK --> REPLAY
```

**Key Points:**

- **Target Contracts and Selectors**: The contracts, functions, senders, and artifacts to fuzz are dynamically determined via the `IInvariantTest` Solidity interface methods [`targetContracts()`, `excludeContracts()`, `targetSelectors()`, `excludeSenders()`, etc.] which allow fine-grained targeting or exclusion during fuzzing [crates/evm/evm/src/executors/invariant/mod.rs:90-145]().

- **Campaign Execution**: An invariant campaign executes several sequences ("runs"), each executing a series of calls up to `InvariantConfig.depth`. After each call or batch (depending on `check_interval`), the invariant functions are checked for assertion success [crates/evm/evm/src/executors/invariant/mod.rs:170-205]().

- **Worker Management**: Foundry shards the campaign workload across multiple Rayon workers. The number of workers is automatically calculated based on available CPU threads and target run counts to optimize throughput [crates/evm/evm/src/executors/invariant/mod.rs:178-191]().

- **Invariant Checks**: Various assertion checks are performed after transactions to detect failures. Any assertion failure or unexpected revert triggers failure recording.

- **Shrinking Call Sequences**: Upon failure, `InvariantExecutor` attempts to shrink the failing call sequence using `check_sequence` and `shrink_sequence_by_removing` to find a minimal reproducing failure sequence.

- **Failure Persistence and Replay**: Failures can be persisted for later debugging or regression testing. Replay functions re-execute failure cases deterministically to collect detailed traces and logs without full fuzzing [crates/evm/evm/src/executors/invariant/replay.rs](). 

---

### Target Selection and Filtering

The `IInvariantTest` Solidity interface can be implemented by a contract to customize which parts of the system get fuzzed during invariant testing:

| Function               | Description                                      |
|------------------------|------------------------------------------------|
| `targetContracts()`    | Return addresses of contracts to fuzz           |
| `excludeContracts()`   | Contracts to exclude from fuzzing                |
| `targetSelectors()`    | Function selectors to fuzz                        |
| `excludeSelectors()`   | Function selectors to exclude                     |
| `targetArtifacts()`    | Contract artifacts (by name) to target           |
| `excludeArtifacts()`   | Contract artifacts to exclude                     |
| `targetSenders()`      | Addresses of transaction senders to fuzz         |
| `excludeSenders()`     | Addresses of senders to exclude                    |
| `targetInterfaces()`   | Target contracts implementing specified interfaces |

This enables dynamic filtering at runtime to ensure efficient and focused invocations during invariant fuzzing campaigns [crates/evm/evm/src/executors/invariant/mod.rs:90-142]().

---

## Configuration

### FuzzConfig

The fuzzing configuration (`FuzzConfig`) governs parameters like number of runs, max input size, maximum depth for call sequences, and controls parallelism [crates/config/src/fuzz.rs]. It is integrated into the `TestRunner` which manages random seeding and shrinking strategies.

### InvariantConfig

The invariant testing configuration struct controls parameters including:

- `runs`: Number of call sequences to fuzz.
- `depth`: Maximum length per call sequence.
- `fail_on_revert`: Whether to fail immediately on revert.
- `shrink_run_limit`: Maximum shrinking iterations.
- `check_interval`: Frequency of invariant checks during sequence execution.
- `workers`: Number of parallel workers (or auto-calculated).
- `persist_fails_path`: Directory where failures are persisted for replay.

This config is specified in `foundry.toml` or via CLI options and passed through the `InvariantExecutor` [crates/config/src/invariant.rs:101-150]().

---

## Counterexamples and Shrinking

### Counterexample Types

Foundry represents fuzz failures via `CounterExample`:

- `Single(BaseCounterExample)`: For standard fuzz tests, represents a single transaction call detail.
- `Sequence(usize, Vec<BaseCounterExample>)`: For invariant tests, representing a sequence of calls including the failing one.

The inner `BaseCounterExample` includes fields like sender, address, calldata, and optionally cheatcode-related context such as `warp`, `roll` for time-related adjustments [crates/evm/fuzz/src/lib.rs:65-120]().

### Invariant Shrinking Algorithm

Invariant test shrinking attempts to reduce the failing call sequence to minimize reproducing inputs:

1. **SequenceShrinker**: Maintains a bitset marking which calls in the sequence are included.
2. **Greedy Removal**: Iteratively tries removing each call and checks if the failure still occurs.
3. **Replay Verification**: Uses `check_sequence` to verify post-removal reproducibility.
4. **Handler-side Assertions**: Uses coverage-based fingerprints to deduplicate failures and ensure minimal failing sequences for each unique assertion site.
5. **Edge Coverage Fingerprinting**: Builds stable hashes using either saved edge fingerprints or fallback hashing of `(target address || selector)` to identify unique failure sites [crates/evm/evm/src/executors/invariant/shrink.rs:20-98](), [crates/evm/evm/src/executors/invariant/error.rs:120-170]().

---

## Failure Persistence and Replay

Failures discovered during fuzzing or invariant testing can be persisted on disk for regression or debugging:

- Failures are saved under a designated directory (default: `cache/fuzz` for fuzz tests, `cache/invariant` for invariant tests) configurable via `persist_fails_path` in the config.
- Replay enables deterministic re-execution of failing sequences without fuzzing randomness interference. This supports collecting detailed traces, coverage, and state for inspection.
- The replay logic supports special handling for handler assertion failures with dedicated `replay_handler_failure_sequence` [crates/evm/evm/src/executors/invariant/replay.rs:45-70]().

---

## Corpus & Coverage-Guided Fuzzing

Foundry manages a coverage-guided shared corpus for efficient fuzzing:

- **WorkerCorpus** stores call sequences that have produced new coverage or interesting behavior.
- **GlobalCorpusMetrics** tracks coverage statistics aggregated across all workers.
- Periodic syncing across workers and a master thread ensures corpus consistency.
- Corpus entries record per-call mutation stats, coverage maps, and comparison operand logs for mutation strategies [crates/evm/evm/src/executors/corpus.rs:1-80]().

Coverage is recorded via `HitMaps` which keep track of executed program counters and edges [crates/evm/evm/src/executors/fuzz/mod.rs:69-70]().

---

# Summary Diagram: From Natural Language to Core Code Entities

```mermaid
graph LR
  id1["Fuzz Testing"] -->|Implemented by| FEX["FuzzedExecutor (crates/evm/evm/src/executors/fuzz/mod.rs:184-197)"]
  id1 -->|Uses config| FCFG["FuzzConfig (crates/config/src/fuzz.rs)"]
  id1 -->|Uses library| PT["proptest::TestRunner"]
  FEX -->|Uses| EFS["EvmFuzzState (crates/evm/fuzz/src/strategies/state.rs:33-197)"]
  FEX -->|Runs| RS["Rayon Parallel Workers"]
  FEX -->|Uses corpus| WC["WorkerCorpus (crates/evm/evm/src/executors/corpus.rs)"]

  id2["Invariant Testing"] -->|Implemented by| IEX["InvariantExecutor (crates/evm/evm/src/executors/invariant/mod.rs)"]
  id2 -->|Uses config| ICFG["InvariantConfig (crates/config/src/invariant.rs)"]
  IEX -->|Uses library| PT
  IEX -->|Calls| INV_IFACE["IInvariantTest Solidity interface (crates/evm/evm/src/executors/invariant/mod.rs:90-145)"]
  IEX -->|Uses| WC
  IEX -->|Uses fuzz state| IFS["InvariantFuzzState (crates/evm/fuzz/src/strategies/state.rs)"]
  IEX -->|Manages| CAMPAIGN["InvariantCampaignSpec & State"]
  IEX -->|Handles| SHRINK["Sequence shrinking (crates/evm/evm/src/executors/invariant/shrink.rs)"]
  IEX -->|Supports| REPLAY["Failure replay (crates/evm/evm/src/executors/invariant/replay.rs)"]
```

---

# Summary Diagram: Core Classes and Data Flow in Fuzzing & Invariant Executors

```mermaid
flowchart TD
  subgraph FuzzedExecutorFlow
    FE[FuzzedExecutor] --> EX[Executor]
    EX --> BE[Backend (Arc)]
    FE --> PT[proptest TestRunner]
    PT --> STRAT[fuzz_strategies (calldata_from_state, param_strat)]
    FE --> WS[WorkerState]
    WS --> SHS[SharedFuzzState]
    SHS --> WC[WorkerCorpus]
    WS --> CALL[executor.call_raw()]
    CALL --> RESULT[RawCallResult]
  end

  subgraph InvariantExecutorFlow
    IE[InvariantExecutor] --> EX2[Executor]
    EX2 --> BE2[Backend (Arc)]
    IE --> PT2[proptest TestRunner]
    IE --> INV_IFACE2[IInvariantTest Interface]
    IE --> CAMPAIGN2[InvariantCampaignSpec & State]
    CAMPAIGN2 --> FAILS[InvariantFailures]
    IE --> SHRINK2[SequenceShrink]
    IE --> REPLAY2[Replay functions]
    IE --> WC2[WorkerCorpus]
  end

  FE -.-> IFS[EvmFuzzState]
  IE -.-> IFS2[InvariantFuzzState]
```

---

# Code References

- `FuzzedExecutor` and parallel fuzz workers [crates/evm/evm/src/executors/fuzz/mod.rs:180-388]()
- `InvariantExecutor` main execution loop and campaign management [crates/evm/evm/src/executors/invariant/mod.rs:60-250]()
- `EvmFuzzState` and `InvariantFuzzState` fuzzing dictionaries [crates/evm/fuzz/src/strategies/state.rs:33-197]()
- `WorkerCorpus` coverage-guided corpus management [crates/evm/evm/src/executors/corpus.rs]()
- `InvariantConfig` configuration [crates/config/src/invariant.rs:101-150]()
- `HandlerAssertionFailure` and error reporting [crates/evm/evm/src/executors/invariant/error.rs:20-160]()
- Shrinking invariant call sequences [crates/evm/evm/src/executors/invariant/shrink.rs]()
- Failure persistence and replay [crates/evm/evm/src/executors/invariant/replay.rs:40-85]()

---

Sources:  
[crates/evm/evm/src/executors/fuzz/mod.rs:180-388](),  
[crates/evm/fuzz/src/strategies/state.rs:20-197](),  
[crates/forge/src/runner.rs:34-38](),  
[crates/evm/evm/src/executors/invariant/mod.rs:50-250](),  
[crates/evm/evm/src/executors/corpus.rs:1-80](),  
[crates/config/src/invariant.rs:101-150](),  
[crates/evm/evm/src/executors/invariant/error.rs:20-160](),  
[crates/evm/evm/src/executors/invariant/shrink.rs](),  
[crates/evm/evm/src/executors/invariant/replay.rs:40-85]().

---

# Page: Symbolic Testing

# Symbolic Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/evm/symbolic/README.md](crates/evm/symbolic/README.md)
- [crates/evm/symbolic/assets/symbolic-result.schema.json](crates/evm/symbolic/assets/symbolic-result.schema.json)
- [crates/evm/symbolic/src/executor/calls.rs](crates/evm/symbolic/src/executor/calls.rs)
- [crates/evm/symbolic/src/executor/cheatcodes.rs](crates/evm/symbolic/src/executor/cheatcodes.rs)
- [crates/evm/symbolic/src/executor/create.rs](crates/evm/symbolic/src/executor/create.rs)
- [crates/evm/symbolic/src/executor/invariant.rs](crates/evm/symbolic/src/executor/invariant.rs)
- [crates/evm/symbolic/src/executor/opcodes.rs](crates/evm/symbolic/src/executor/opcodes.rs)
- [crates/evm/symbolic/src/executor/run.rs](crates/evm/symbolic/src/executor/run.rs)
- [crates/evm/symbolic/src/lib.rs](crates/evm/symbolic/src/lib.rs)
- [crates/evm/symbolic/src/runtime/address.rs](crates/evm/symbolic/src/runtime/address.rs)
- [crates/evm/symbolic/src/runtime/cheatcodes.rs](crates/evm/symbolic/src/runtime/cheatcodes.rs)
- [crates/evm/symbolic/src/runtime/evm.rs](crates/evm/symbolic/src/runtime/evm.rs)
- [crates/evm/symbolic/src/runtime/expressions.rs](crates/evm/symbolic/src/runtime/expressions.rs)
- [crates/evm/symbolic/src/runtime/precompiles.rs](crates/evm/symbolic/src/runtime/precompiles.rs)
- [crates/evm/symbolic/src/runtime/solver.rs](crates/evm/symbolic/src/runtime/solver.rs)
- [crates/evm/symbolic/src/runtime/solver/hard_arith_fallback.rs](crates/evm/symbolic/src/runtime/solver/hard_arith_fallback.rs)
- [crates/evm/symbolic/src/runtime/solver/normalize.rs](crates/evm/symbolic/src/runtime/solver/normalize.rs)
- [crates/evm/symbolic/src/runtime/state.rs](crates/evm/symbolic/src/runtime/state.rs)
- [crates/evm/symbolic/src/tests.rs](crates/evm/symbolic/src/tests.rs)
- [crates/forge/src/symbolic_minimizer.rs](crates/forge/src/symbolic_minimizer.rs)
- [crates/forge/tests/cli/test_cmd/symbolic.rs](crates/forge/tests/cli/test_cmd/symbolic.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_cheatcodes.rs](crates/forge/tests/cli/test_cmd/symbolic_cheatcodes.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_false_pass_prevention.rs](crates/forge/tests/cli/test_cmd/symbolic_false_pass_prevention.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_helpers.rs](crates/forge/tests/cli/test_cmd/symbolic_helpers.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_parity/echidna.rs](crates/forge/tests/cli/test_cmd/symbolic_parity/echidna.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_parity/mod.rs](crates/forge/tests/cli/test_cmd/symbolic_parity/mod.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_precompiles.rs](crates/forge/tests/cli/test_cmd/symbolic_precompiles.rs)

</details>



Symbolic testing in Foundry, invoked via `forge test --symbolic`, provides a native symbolic EVM execution engine. It allows developers to write Solidity tests that are formally verified across all possible input values within configured bounds, rather than relying on random sampling (fuzzing).

The system is powered by the `foundry-evm-symbolic` crate, which implements a symbolic EVM interpreter capable of generating SMT (Satisfiability Modulo Theories) queries to find counterexamples for assertion failures or prove properties [crates/evm/symbolic/README.md:1-12]().

## SymbolicExecutor Engine

The `SymbolicExecutor` is the central component that manages symbolic state exploration. Unlike the concrete `Executor`, which uses `revm` for direct execution, the `SymbolicExecutor` maintains a worklist of `PathState` objects and interprets EVM opcodes symbolically [crates/evm/symbolic/src/executor/run.rs:11-14]().

### Data Flow: Natural Language to Code Entities

The following diagram maps the high-level symbolic testing concepts to the specific Rust structures and functions that implement them.

**Symbolic Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Discovery["Test Discovery"]
        Exploration["Path Exploration"]
        Solving["SMT Solving"]
        Replay["Counterexample Replay"]
    end

    subgraph "Code Entity Space"
        Discovery -->|finds check*/prove*| MultiContractRunner["MultiContractRunner"]
        MultiContractRunner -->|calls| SymbolicExecutor_run["SymbolicExecutor::run()"]
        SymbolicExecutor_run -->|manages| PathState["PathState"]
        PathState -->|contains| SymExpr["SymExpr / SymBoolExpr"]
        
        SymbolicExecutor_run -->|queries| SmtLibSubprocessSolver["SmtLibSubprocessSolver"]
        SmtLibSubprocessSolver -->|executes| Z3["z3 / cvc5 / yices2"]
        
        Z3 -->|returns model| SymbolicModel["SymbolicModel"]
        SymbolicModel -->|materializes| SymbolicCounterexample["SymbolicCounterexample"]
        SymbolicCounterexample -->|replayed by| ContractRunner["ContractRunner (Concrete)"]
    end
```
Sources: [crates/evm/symbolic/src/executor/run.rs:88-109](), [crates/evm/symbolic/src/runtime/state.rs:4-31](), [crates/evm/symbolic/src/runtime/solver.rs:164-183]()

## Test Discovery and Execution Modes

Foundry distinguishes symbolic tests from unit/fuzz tests by function naming conventions.

### Stateless Symbolic Testing
Tests named `check*` or `prove*` are identified as symbolic tests [crates/evm/symbolic/README.md:15-17](). The executor generates `SymbolicCalldata` based on the function signature, treating every ABI parameter as a symbolic variable (`SymExpr::var`) [crates/evm/symbolic/src/executor/run.rs:157-165]().

### Stateful (Invariant) Symbolic Testing
Stateful symbolic testing explores sequences of calls. The `run_invariant` method executes a bounded sequence where each step chooses from a set of target functions and senders [crates/evm/symbolic/src/executor/run.rs:120-141](). The `SymbolicWorld` state (storage and balances) is preserved across these steps.

| Feature | Stateless (`check*`) | Stateful (`run_invariant`) |
| :--- | :--- | :--- |
| **Input** | Function Arguments | Sequence of Calls |
| **State** | Fresh per test | Persistent across calls |
| **Bound** | `max_depth` | `invariant_depth` |

Sources: [crates/evm/symbolic/src/executor/run.rs:111-141](), [crates/evm/symbolic/README.md:132-158]()

## Path Exploration and SMT Integration

The executor uses a worklist-based approach to explore EVM execution paths.

### Exploration Strategies
Foundry supports two primary exploration orders configured via `symbolic.exploration_order`:
1.  **BFS (Breadth-First Search):** Explores all shallow paths before going deeper.
2.  **DFS (Depth-First Search):** Explores a single path to its maximum depth before backtracking [crates/evm/symbolic/src/tests.rs:48-68]().

### SMT Solver Integration
The `SmtLibSubprocessSolver` communicates with external solvers via the SMT-LIB2 protocol [crates/evm/symbolic/src/runtime/solver.rs:164-183]().
*   **Supported Solvers:** `z3` (default), `cvc5`, `yices2`, and `bitwuzla`.
*   **Portfolio Scheduling:** Multiple solvers can be run in parallel or sequence using a `PortfolioScheduler` to increase the likelihood of finding a result within the timeout [crates/evm/symbolic/src/runtime/solver.rs:171-172]().
*   **Caching:** Satisfiability results (`sat_cache`) and models (`model_cache`) are cached to avoid redundant solver invocations [crates/evm/symbolic/src/runtime/solver.rs:175-180]().

**Opcode Interpretation Logic**
```mermaid
graph TD
    Step["SymbolicExecutor::step()"] --> OpcodeMatch{"match op"}
    OpcodeMatch -->|PUSH/DUP/SWAP| StackOps["Modify PathState.stack"]
    OpcodeMatch -->|ADD/SUB/MUL| ArithOps["state.bin_word(SymExprOp)"]
    OpcodeMatch -->|JUMPI| Branching["Check Feasibility (is_sat)"]
    OpcodeMatch -->|KECCAK256| Hashing["Symbolic Keccak Model"]
    
    Branching -->|Feasible| Worklist["Add sibling to worklist"]
    Branching -->|Infeasible| Prune["Prune Path"]
```
Sources: [crates/evm/symbolic/src/executor/opcodes.rs:5-133](), [crates/evm/symbolic/src/executor/run.rs:27-39]()

## Configuration and Bounds

Symbolic execution is inherently computationally expensive and must be bounded to ensure termination. Configuration is handled via `foundry.toml` under the `[profile.default.symbolic]` section [crates/evm/symbolic/assets/symbolic-result.schema.json:258-278]().

| Field | Description |
| :--- | :--- |
| `max_depth` | Maximum number of EVM steps per path. |
| `max_paths` | Maximum number of total paths to explore. |
| `timeout_seconds` | Wall-clock timeout for the entire test. |
| `loop_bound` | Maximum number of times a symbolic jump can be taken (unrolling). |
| `array_lengths` | Fixed or bounded lengths for dynamic ABI types (bytes, arrays). |
| `solver` | The SMT solver command (e.g., `"z3"`, `"cvc5"`). |

Sources: [crates/evm/symbolic/assets/symbolic-result.schema.json:258-300](), [crates/evm/symbolic/README.md:102-104]()

## Counterexample Replay and Minimization

When a solver finds a model that satisfies an assertion failure (a "witness"), Foundry does not report it immediately.

1.  **Materialization:** The `SymbolicModel` is used to turn `SymExpr` variables into concrete `U256` or `Bytes` values [crates/evm/symbolic/src/runtime/solver.rs:118-122]().
2.  **Replay:** The concrete values are passed to the standard `ContractRunner`. The failure is only reported if the concrete execution actually reverts/fails [crates/evm/symbolic/README.md:46-47]().
3.  **Minimization:** For stateful sequences, the `SequenceMinimizer` attempts to remove unnecessary calls or simplify calldata while preserving the failure [crates/forge/src/symbolic_minimizer.rs:83-104]().

## Known Limitations

*   **Keccak Modeling:** Foundry uses a heuristic model for `KECCAK256`. It assumes collision resistance and only equates hashes if their preimages are symbolically identical [crates/evm/symbolic/README.md:96-100]().
*   **Cheatcodes:** Only a subset of Forge cheatcodes are supported symbolically (e.g., `warp`, `roll`, `deal`, `assume`). Unsupported cheatcodes result in an `Incomplete` result [crates/evm/symbolic/src/executor/cheatcodes.rs:5-121]().
*   **External Calls:** Calls to unknown addresses (not in the current project) are treated as "unknown" and may lead to path explosion or incomplete results unless mocked [crates/evm/symbolic/README.md:65-68]().

Sources: [crates/evm/symbolic/README.md:59-80](), [crates/evm/symbolic/src/executor/run.rs:82-83]()

---

# Page: Mutation Testing

# Mutation Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/config/src/fuzz.rs](crates/config/src/fuzz.rs)
- [crates/config/src/invariant.rs](crates/config/src/invariant.rs)
- [crates/evm/evm/src/executors/corpus.rs](crates/evm/evm/src/executors/corpus.rs)
- [crates/evm/evm/src/executors/fuzz/mod.rs](crates/evm/evm/src/executors/fuzz/mod.rs)
- [crates/evm/evm/src/executors/invariant/error.rs](crates/evm/evm/src/executors/invariant/error.rs)
- [crates/evm/evm/src/executors/invariant/mod.rs](crates/evm/evm/src/executors/invariant/mod.rs)
- [crates/evm/evm/src/executors/invariant/replay.rs](crates/evm/evm/src/executors/invariant/replay.rs)
- [crates/evm/evm/src/executors/invariant/result.rs](crates/evm/evm/src/executors/invariant/result.rs)
- [crates/evm/evm/src/executors/invariant/shrink.rs](crates/evm/evm/src/executors/invariant/shrink.rs)
- [crates/evm/evm/src/executors/mod.rs](crates/evm/evm/src/executors/mod.rs)
- [crates/evm/fuzz/src/lib.rs](crates/evm/fuzz/src/lib.rs)
- [crates/forge/src/cmd/test/mod.rs](crates/forge/src/cmd/test/mod.rs)
- [crates/forge/src/multi_runner.rs](crates/forge/src/multi_runner.rs)
- [crates/forge/src/mutation/orchestrator.rs](crates/forge/src/mutation/orchestrator.rs)
- [crates/forge/src/result.rs](crates/forge/src/result.rs)
- [crates/forge/src/runner.rs](crates/forge/src/runner.rs)
- [crates/forge/tests/cli/test_cmd/mutation.rs](crates/forge/tests/cli/test_cmd/mutation.rs)
- [crates/linking/src/lib.rs](crates/linking/src/lib.rs)

</details>



Mutation testing in Foundry is an advanced testing technique that evaluates the quality of a test suite by introducing small, intentional changes (mutants) into the smart contract source code. If the existing test suite fails to detect these changes (i.e., the tests still pass), the mutant is considered "survived," indicating a potential gap in test coverage or assertion logic.

The mutation testing engine is invoked via the `forge test --mutate` command [crates/forge/src/cmd/test/mod.rs:9]().

## System Architecture

The mutation testing subsystem is built around three core components: the `MutationOrchestrator`, the `MutationHandler`, and parallel mutation runners.

### Mutation Orchestrator
The `MutationOrchestrator` acts as the central controller. It manages the lifecycle of a mutation testing campaign, including project compilation, mutant generation, and the scheduling of test runs across available computational resources.

### Mutation Handler
The `MutationHandler` is responsible for the low-level manipulation of the source code or intermediate representation to create mutants. It applies specific mutation operators (e.g., swapping operators, changing constants) to generate diverse variations of the original contract.

### Data Flow and Execution
1.  **Compilation & Analysis**: The project is compiled, and the orchestrator identifies target contracts and functions for mutation.
2.  **Mutant Generation**: The `MutationHandler` generates a set of mutants. Each mutant represents a single logical change to the codebase.
3.  **Parallel Execution**: Mutants are distributed across parallel runners. Each runner executes the relevant test suite against a mutated version of the contract.
4.  **Result Aggregation**: Results (Killed, Survived, or Incompetent) are collected and processed by the `MutationReporter`.

### Logic Flow: Mutation Testing Campaign

The following diagram illustrates the high-level flow of the mutation testing process from CLI invocation to final reporting.

Title: Mutation Testing Flow
```mermaid
graph TD
    subgraph "CLI Entry"
        START["forge test --mutate"] -->|calls| RMT["run_mutation_testing"]
    end

    subgraph "Orchestration"
        RMT --> MO["MutationOrchestrator"]
        MO -->|identifies| TARGETS["Mutation Targets"]
        MO -->|initializes| MH["MutationHandler"]
    end

    subgraph "Mutant Generation"
        MH -->|applies operators| GEN["Mutant Generation"]
        GEN -->|produces| MUTANTS["Mutant Collection"]
    end

    subgraph "Execution Loop"
        MUTANTS --> PMR["Parallel Mutation Runners"]
        PMR -->|executes| TEST["Test Suite"]
        TEST -->|result| COLL["Result Collector"]
    end

    subgraph "Reporting"
        COLL --> MR["MutationReporter"]
        MR -->|displays| FINAL["Final Summary Report"]
    end
```
**Sources:** [crates/forge/src/cmd/test/mod.rs:9-13](), [crates/forge/src/mutation/orchestrator.rs:1-50]()

## Implementation Details

### Mutant Generation and Caching
Foundry utilizes a fingerprinting system to optimize mutation testing. Before running tests on a mutant, the system calculates a fingerprint (hash) of the mutation. If a result for this fingerprint already exists in the cache, the system skips execution and reuses the cached result.

### Parallel Mutation Runners
To handle the high computational cost of mutation testing, Foundry employs `rayon` to run mutation tests in parallel [crates/forge/src/runner.rs:57](). Each worker in the thread pool takes a mutant, applies the patch to the environment, and runs the `MultiContractRunner` [crates/forge/src/multi_runner.rs:59-85]().

### MutationProgress and MutationReporter
Progress is tracked in real-time using the `MutationProgress` struct, which provides updates to the terminal via `indicatif` progress bars. Once the campaign is complete, the `MutationReporter` aggregates the results into a summary table, showing:
*   **Total Mutants**: Total number of generated mutations.
*   **Killed**: Mutants that caused at least one test failure.
*   **Survived**: Mutants that did not cause any test failures.
*   **Incompetent**: Mutants that resulted in compilation errors or environmental failures.
*   **Mutation Score**: The percentage of mutants killed.

### Code Entity Mapping: Mutation Components

This diagram bridges the conceptual "Mutation Space" with the specific Rust entities in the Foundry codebase.

Title: Mutation Code Entity Map
```mermaid
classDiagram
    class MutationOrchestrator {
        +run_mutation_testing()
        +compile_and_analyze()
    }
    class MutationHandler {
        +generate_mutants()
        +apply_mutation()
    }
    class MutationRunConfig {
        +filter: TestFilter
        +config: Config
    }
    class MutationReporter {
        +report_summary()
        +print_survived_mutants()
    }
    class Mutant {
        +id: Uuid
        +file: PathBuf
        +patch: String
        +fingerprint: B256
    }

    MutationOrchestrator --> MutationHandler : uses
    MutationOrchestrator --> MutationRunConfig : configured by
    MutationHandler ..> Mutant : generates
    MutationOrchestrator --> MutationReporter : feeds results
```
**Sources:** [crates/forge/src/cmd/test/mod.rs:9-13](), [crates/forge/src/mutation/orchestrator.rs:1-100]()

## Result Aggregation

Mutation results are aggregated using a mapping system where each mutant is associated with its outcome. The `MutationReporter` uses the `SuiteResult` and `TestOutcome` structures [crates/forge/src/result.rs:45-51]() to determine if a mutant was "Killed."

| Outcome | Description | Result Handling |
| :--- | :--- | :--- |
| **Killed** | A test failed on the mutated code. | `TestStatus::Failure` detected. |
| **Survived** | All tests passed despite the mutation. | `TestStatus::Success` for all relevant tests. |
| **Incompetent** | The mutation caused a crash or infinite loop. | Handled via timeouts or `EvmError`. |

**Sources:** [crates/forge/src/result.rs:10-15](), [crates/forge/src/runner.rs:9-15](), [crates/evm/evm/src/executors/mod.rs:125-157]()

## Configuration

Mutation testing behavior is influenced by standard `foundry.toml` settings, particularly those affecting the `Executor` and `TestRunnerConfig` [crates/forge/src/multi_runner.rs:84-85]().

*   **Gas Limits**: Mutation runs respect the `gas_limit` configured in the `Executor` [crates/evm/evm/src/executors/mod.rs:120]().
*   **Fuzzing/Invariants**: If mutation testing is run against fuzz or invariant tests, the `FuzzedExecutor` [crates/evm/evm/src/executors/fuzz/mod.rs:184]() or `InvariantExecutor` [crates/evm/evm/src/executors/invariant/mod.rs:67]() logic is utilized to attempt to kill the mutant.

**Sources:** [crates/config/src/invariant.rs:128-184](), [crates/forge/src/multi_runner.rs:23-34]()

---

# Page: Coverage Analysis

# Coverage Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/evm/core/src/ic.rs](crates/evm/core/src/ic.rs)
- [crates/evm/coverage/Cargo.toml](crates/evm/coverage/Cargo.toml)
- [crates/evm/coverage/src/analysis.rs](crates/evm/coverage/src/analysis.rs)
- [crates/evm/coverage/src/anchors.rs](crates/evm/coverage/src/anchors.rs)
- [crates/evm/coverage/src/inspector.rs](crates/evm/coverage/src/inspector.rs)
- [crates/evm/coverage/src/lib.rs](crates/evm/coverage/src/lib.rs)
- [crates/evm/evm/src/inspectors/edge_cov.rs](crates/evm/evm/src/inspectors/edge_cov.rs)
- [crates/evm/evm/src/inspectors/mod.rs](crates/evm/evm/src/inspectors/mod.rs)
- [crates/evm/evm/src/inspectors/revert_diagnostic.rs](crates/evm/evm/src/inspectors/revert_diagnostic.rs)
- [crates/evm/evm/src/inspectors/script.rs](crates/evm/evm/src/inspectors/script.rs)
- [crates/forge/src/cmd/coverage.rs](crates/forge/src/cmd/coverage.rs)
- [crates/forge/src/coverage.rs](crates/forge/src/coverage.rs)
- [crates/forge/tests/cli/coverage.rs](crates/forge/tests/cli/coverage.rs)

</details>



This page documents the `forge coverage` command end-to-end: how Foundry analyzes Solidity source ASTs to produce coverage items, how those items are mapped to bytecode, how hits are collected during test execution, and how the final report is generated. For general test execution mechanics, see [Test Runner (3.1)](). For the inspector system that plugs into revm, see [Inspector System (4.3)]().

---

## Overview

Coverage analysis in Foundry answers: *which lines, statements, branches, and functions were exercised by the test suite?* The system operates in three distinct phases:

1. **Static analysis** — Walk the Solar-parsed AST of each Solidity source file to enumerate all coverable code items.
2. **Anchor computation** — Map each coverage item to the program counter(s) in the compiled bytecode that mark it as "covered".
3. **Runtime collection** — Run tests with a `revm` inspector active that records every program counter hit, then join that data back to the static items.

The primary crate is `foundry-evm-coverage` (`crates/evm/coverage/`), with the CLI entry point in `crates/forge/src/cmd/coverage.rs`.

---

## End-to-End Pipeline

**Diagram: `forge coverage` pipeline**

```mermaid
flowchart TD
    A["forge coverage (CoverageArgs::run)"] --> B["build: ProjectCompiler compiles project\n(optimizations disabled)"]
    B --> C["prepare: collect SourceFiles\nper compiler version"]
    C --> D["SourceAnalysis::new\n(AST walk per source)"]
    D --> E["find_anchors per artifact\n(bytecode + source_map + IcPcMap)"]
    E --> F["CoverageReport assembled\n(analyses + anchors)"]
    F --> G["collect: run tests via TestArgs::run_tests\n(LineCoverageCollector active)"]
    G --> H["HitMaps returned per test result"]
    H --> I["CoverageReport::add_hit_map\n(join hits to items via anchors)"]
    I --> J["reporters: Summary / LCOV / Debug / Bytecode"]
```

Sources: [crates/forge/src/cmd/coverage.rs:104-135]()

---

## Phase 1 — Static Source Analysis

### Source Collection

`CoverageArgs::prepare` iterates `output.output().sources` to build a `SourceFiles` map (source ID → absolute path) keyed by compiler version. Vyper sources are excluded as they use a different source map format. Library paths and test paths can be excluded via CLI flags (`--include-libs`, `--exclude-tests`).

Sources: [crates/forge/src/cmd/coverage.rs:158-163](), [crates/forge/src/cmd/coverage.rs:205-239]()

### SourceAnalysis and SourceVisitor

`SourceAnalysis::new` runs in parallel over all sources using `rayon`. For each source file, it creates a `SourceVisitor` and walks the Solar AST.

`SourceVisitor` in `crates/evm/coverage/src/analysis.rs` implements both `ast::Visit` and `hir::Visit`:

- `ast::Visit` walks the raw parse tree to collect items and record which call-expression spans need type resolution.
- `hir::Visit` resolves call expressions to determine whether they are regular calls (which count as statements) vs. type conversions or struct constructors (which do not).

**Diagram: SourceVisitor fields and visitor dispatch**

```mermaid
classDiagram
    class "SourceVisitor" {
        +source_id: u32
        +gcx: Gcx
        +contract_name: Arc~str~
        +branch_id: u32
        +items: Vec~CoverageItem~
        +all_lines: Vec~u32~
        +function_calls: Vec~Span~
        +function_calls_set: FxHashSet~Span~
        +visit_contract(contract)
        +visit_item(item)
        +visit_stmt(stmt)
        +visit_expr(expr)
        +resolve_function_calls(hir_source_id)
        +push_lines()
        +disambiguate_functions()
    }
    class "SourceAnalysis" {
        +all_items: Vec~CoverageItem~
        +map: Vec~(u32,u32)~
        +new(version, sources, output) SourceAnalysis
        +items_for_source(source_id) &[CoverageItem]
        +all_items() &[CoverageItem]
    }
    "SourceVisitor" --> "SourceAnalysis" : "items merged into"
```

Sources: [crates/evm/coverage/src/analysis.rs:20-38](), [crates/evm/coverage/src/analysis.rs:191-200](), [crates/evm/coverage/src/analysis.rs:454-573]()

### What the Visitor Records

The visitor produces `CoverageItem` values. The rules are summarized below:

| AST Node | Item Kind(s) Produced | Notes |
|---|---|---|
| `ItemKind::Function` | `Function { name }` | Skipped if virtual with no implementation; excluded if contract has test functions [crates/evm/coverage/src/analysis.rs:205-219]() |
| `StmtKind::Return`, `DeclSingle`, `DeclMulti` | `Statement` | Plus one `Line` entry [crates/evm/coverage/src/analysis.rs:245-257]() |
| `StmtKind::Emit`, `Revert`, `Break`, `Continue` | `Statement` | Not walked further [crates/evm/coverage/src/analysis.rs:258-266]() |
| `StmtKind::If` | `Branch { path_id: 0 }` (true) + `Branch { path_id: 1 }` (else) | Only when at least one body has statements [crates/evm/coverage/src/analysis.rs:271-300]() |
| `StmtKind::Try` | `Branch` per clause with body | Clauses with empty body but typed args get `Statement` [crates/evm/coverage/src/analysis.rs:311-336]() |
| `ExprKind::Assign`, `Unary`, `Binary`, `Ternary` | `Statement` | [crates/evm/coverage/src/analysis.rs:365-385]() |
| `ExprKind::Call` (regular function call) | `Statement` (deferred to HIR pass) | Type conversions and struct constructors excluded [crates/evm/coverage/src/analysis.rs:386-410]() |
| `ExprKind::Call` where callee is `require` | Two `Branch` items (path 0 and 1) | `assert` is explicitly *not* branched [crates/evm/coverage/src/analysis.rs:389-405]() |
| Yul `VarDecl`, `AssignSingle`, `AssignMulti`, `Leave`, `Break`, `Continue` | `Statement` | [crates/evm/coverage/src/analysis.rs:414-428]() |
| Yul `If` | `Branch { path_id: 0 }` | [crates/evm/coverage/src/analysis.rs:431-438]() |

After the per-contract walk completes, `SourceVisitor` calls:
- `resolve_function_calls` — HIR pass to classify deferred call spans [crates/evm/coverage/src/analysis.rs:111-114]().
- `disambiguate_functions` — appends `.N` suffix to duplicate function names [crates/evm/coverage/src/analysis.rs:91-109]().
- `push_lines` — synthesizes one `Line` item per unique source line that has at least one statement [crates/evm/coverage/src/analysis.rs:120-136]().
- `sort` — orders all items by `(source_id, line_start, line_end, kind, byte_start, byte_end)` [crates/evm/coverage/src/analysis.rs:116-118]().

---

## Coverage Item Data Model

**Diagram: CoverageItem structure**

```mermaid
classDiagram
    class "CoverageItem" {
        +kind: CoverageItemKind
        +loc: SourceLocation
        +hits: u32
    }
    class "CoverageItemKind" {
        <<enumeration>>
        Line
        Statement
        Branch { branch_id, path_id, is_first_opcode }
        Function { name }
    }
    class "SourceLocation" {
        +source_id: usize
        +contract_name: Arc~str~
        +bytes: Range~u32~
        +lines: Range~u32~
    }
    "CoverageItem" --> "CoverageItemKind"
    "CoverageItem" --> "SourceLocation"
```

Sources: [crates/evm/coverage/src/lib.rs:316-496]()

`hits` starts at 0. It is incremented by `CoverageReport::add_hit_map` after tests run. `Branch` items have an `is_first_opcode` flag that controls which anchor-finding strategy is used.

---

## Phase 2 — Anchor Computation

### IcPcMap and PcIcMap

Solidity source maps are indexed by **instruction counter (IC)** — the zero-based index of each opcode ignoring PUSH immediates. The `revm` inspector records hits by **program counter (PC)** — the raw byte offset into bytecode.

Two complementary maps bridge this gap:

| Type | Key | Value | File |
|---|---|---|---|
| `IcPcMap` | IC (instruction index) | PC (byte offset) | [crates/evm/core/src/ic.rs:39-68]() |
| `PcIcMap` | PC (byte offset) | IC (instruction index) | [crates/evm/core/src/ic.rs:10-34]() |

Both are built by `make_map` which iterates `InstIter::new(code)`.

Sources: [crates/evm/core/src/ic.rs:70-82]()

### find_anchors

`find_anchors` in `crates/evm/coverage/src/anchors.rs` is called per artifact for both creation bytecode and deployed bytecode. It returns a `Vec<ItemAnchor>` where each anchor links a source-level item ID to a bytecode PC.

**Diagram: find_anchors dispatch**

```mermaid
flowchart LR
    FA["find_anchors(bytecode, source_map, ic_pc_map, analysis)"]
    FA --> IterSources["iterate unique source IDs\nfrom source_map"]
    IterSources --> IterItems["items_for_source_enumerated(source_id)"]
    IterItems --> CheckKind{"item.kind?"}
    CheckKind -->|"Branch is_first_opcode=false"| AB["find_anchor_branch\n(scan for JUMPI pattern)"]
    CheckKind -->|"all others"| AS["find_anchor_simple\n(first IC in byte range → PC via IcPcMap)"]
    AB --> Out["ItemAnchor { instruction: PC, item_id }"]
    AS --> Out
```

Sources: [crates/evm/coverage/src/anchors.rs:10-39]()

#### find_anchor_simple

Iterates the source map to find the first IC whose element falls within the item's byte range, then translates that IC to a PC via `ic_pc_map.get(ic)`.

Sources: [crates/evm/coverage/src/anchors.rs:42-59]()

#### find_anchor_branch

For branch items where detection relies on the JUMPI opcode pattern, this function iterates `InstIter` looking for `PUSH` instructions within the item's byte range whose next opcode is `JUMPI`. The two anchors returned are:
- **path 0** (true/first branch): the PC immediately after `JUMPI` [crates/evm/coverage/src/anchors.rs:126]().
- **path 1** (false/second branch): the PC encoded in the PUSH immediate (the jump destination) [crates/evm/coverage/src/anchors.rs:128]().

Sources: [crates/evm/coverage/src/anchors.rs:89-135]()

---

## Phase 3 — Runtime Hit Collection

### LineCoverageCollector

`LineCoverageCollector` is a `revm` `Inspector` that records which PCs were executed. It lives in `crates/evm/coverage/src/inspector.rs`.

**Diagram: LineCoverageCollector data flow**

```mermaid
flowchart LR
    subgraph "revm execution"
        I["Interpreter step()"]
    end
    I -->|"bytecode.hash()"| LCC["LineCoverageCollector"]
    LCC -->|"current_hash != hash"| InsertMap["insert_map: HitMaps.entry(hash)"]
    LCC -->|"map.hit(pc)"| HM["HitMap { hits: FxHashMap~u32,u32~ }"]
    LCC -->|"finish()"| HitMaps["HitMaps: B256HashMap~HitMap~"]
```

Sources: [crates/evm/coverage/src/inspector.rs:9-46](), [crates/evm/coverage/src/inspector.rs:70-79]()

`HitMaps` is keyed by `B256` (the contract code hash). A separate `HitMap` exists per unique contract bytecode. Each `HitMap` stores hits mapping PC → hit count. The `initialize_interp` hook pre-allocates capacity [crates/evm/coverage/src/inspector.rs:36-40]().

### Joining Hits to the CoverageReport

After all tests complete, `CoverageArgs::collect` iterates test results:

1. For each `HitMap` in the result's `line_coverage`, look up the contract by deployed or creation code hash.
2. Call `CoverageReport::add_hit_map(contract_id, hit_map, is_deployed_code)`.

Inside `add_hit_map`:
- Bytecode-level hits are merged into `report.bytecode_hits` for the `BytecodeReporter` [crates/evm/coverage/src/lib.rs:128-131]().
- For each `ItemAnchor` matching this contract, check `hit_map.get(anchor.instruction)`. If non-zero, add hits to `analysis.all_items_mut()[anchor.item_id].hits` [crates/evm/coverage/src/lib.rs:134-145]().

Sources: [crates/evm/coverage/src/lib.rs:121-148]()

---

## CoverageReport

`CoverageReport` is the central data structure that accumulates everything:

| Field | Type | Purpose |
|---|---|---|
| `source_paths` | `HashMap<(Version, usize), PathBuf>` | Source ID → file path |
| `analyses` | `HashMap<Version, SourceAnalysis>` | All coverage items keyed by compiler version |
| `anchors` | `HashMap<ContractId, (Vec<ItemAnchor>, Vec<ItemAnchor>)>` | Creation + runtime anchors |
| `bytecode_hits` | `HashMap<ContractId, HitMap>` | Raw PC-level hit data |
| `source_maps` | `HashMap<ContractId, (SourceMap, SourceMap)>` | Bytecode source maps |

Sources: [crates/evm/coverage/src/lib.rs:38-54]()

`ContractId` is a key identifying a specific contract's version and location [crates/evm/coverage/src/lib.rs:240-247]().

---

## Reporters

The `CoverageReporter` trait is defined in `crates/forge/src/coverage.rs`:

```rust
pub trait CoverageReporter {
    fn name(&self) -> &'static str;
    fn needs_source_maps(&self) -> bool { false }
    fn report(&mut self, report: &CoverageReport) -> eyre::Result<()>;
}
```

Sources: [crates/forge/src/coverage.rs:19-30]()

Four implementations exist:

| Reporter | `--report` flag | Output | Notes |
|---|---|---|---|
| `CoverageSummaryReporter` | `summary` (default) | Terminal table | Uses `comfy_table` [crates/forge/src/coverage.rs:33-88]() |
| `LcovReporter` | `lcov` | `lcov.info` tracefile | Supports LCOV versions 1.x, 2.0, 2.2 [crates/forge/src/coverage.rs:111-128]() |
| `DebugReporter` | `debug` | Terminal dump | For debugging coverage itself |
| `BytecodeReporter` | `bytecode` | `.asm` files | Annotates disassembled instructions with hit counts |

### LCOV Format Versioning

`LcovReporter` adapts its output based on the selected version:

| Version | `FN` line format | `FNL`/`FNA` |
|---|---|---|
| `1.x` (default) | `FN:<line>,<name>` | Not used [crates/forge/src/coverage.rs:171-172]() |
| `2.0` | `FN:<line>,<end_line>,<name>` | Not used [crates/forge/src/coverage.rs:167-168]() |
| `2.2` | Not used | `FNL:<index>,<line>,<end_line>` + `FNA:<index>,<hits>,<name>` [crates/forge/src/coverage.rs:161-165]() |

Sources: [crates/forge/src/coverage.rs:159-174]()

---

## Build-time Constraints

Coverage compilation differs from a regular `forge build`:

- **Optimizations are disabled** — optimizations are typically disabled to ensure source maps are accurate.
- `--ir-minimum` re-enables `viaIR` with minimal optimization as a workaround for "stack too deep" errors [crates/forge/src/cmd/coverage.rs:68-69]().
- The project is compiled, and reporters are populated based on CLI flags [crates/forge/src/cmd/coverage.rs:129-130]().

Sources: [crates/forge/src/cmd/coverage.rs:104-135]()

---

# Page: Scripting

# Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/forge/tests/cli/utils.rs](crates/forge/tests/cli/utils.rs)
- [crates/forge/tests/cli/verify.rs](crates/forge/tests/cli/verify.rs)
- [crates/script-sequence/Cargo.toml](crates/script-sequence/Cargo.toml)
- [crates/script-sequence/src/reader.rs](crates/script-sequence/src/reader.rs)
- [crates/script-sequence/src/sequence.rs](crates/script-sequence/src/sequence.rs)
- [crates/script-sequence/src/transaction.rs](crates/script-sequence/src/transaction.rs)
- [crates/script/Cargo.toml](crates/script/Cargo.toml)
- [crates/script/src/broadcast.rs](crates/script/src/broadcast.rs)
- [crates/script/src/build.rs](crates/script/src/build.rs)
- [crates/script/src/execute.rs](crates/script/src/execute.rs)
- [crates/script/src/lib.rs](crates/script/src/lib.rs)
- [crates/script/src/multi_sequence.rs](crates/script/src/multi_sequence.rs)
- [crates/script/src/progress.rs](crates/script/src/progress.rs)
- [crates/script/src/receipts.rs](crates/script/src/receipts.rs)
- [crates/script/src/runner.rs](crates/script/src/runner.rs)
- [crates/script/src/sequence.rs](crates/script/src/sequence.rs)
- [crates/script/src/simulate.rs](crates/script/src/simulate.rs)
- [crates/script/src/transaction.rs](crates/script/src/transaction.rs)
- [crates/script/src/verify.rs](crates/script/src/verify.rs)
- [crates/verify/src/etherscan/flatten.rs](crates/verify/src/etherscan/flatten.rs)
- [crates/verify/src/etherscan/mod.rs](crates/verify/src/etherscan/mod.rs)
- [crates/verify/src/etherscan/standard_json.rs](crates/verify/src/etherscan/standard_json.rs)
- [crates/verify/src/lib.rs](crates/verify/src/lib.rs)
- [crates/verify/src/provider.rs](crates/verify/src/provider.rs)
- [crates/verify/src/sourcify.rs](crates/verify/src/sourcify.rs)
- [crates/verify/src/verify.rs](crates/verify/src/verify.rs)

</details>



Foundry's scripting system enables developers to automate smart contract deployments and interactions with EVM-compatible blockchains. Unlike regular Solidity tests, scripts are designed to facilitate reproducible deployments and contract interactions, allowing you to execute logic on a local EVM instance and optionally broadcast generated transactions to real networks.

This document covers the Forge scripting system, its architecture, and how to use it effectively. For information about writing tests, see [Testing Framework](#3).

## Overview of the Script System

The Foundry script system allows you to write deployment scripts in Solidity, providing capabilities for:

1. Simulating transactions locally before broadcasting.
2. Supporting multi-chain deployments in a single script.
3. Broadcasting transactions with precise control over sequencing.
4. Verifying deployed contracts automatically.
5. Resuming failed broadcasts using persistent sequence files.

Scripting capabilities are accessed through the `forge script` command, implemented via `ScriptArgs`.

### Key `ScriptArgs` Fields

| Field | Type | Description |
|-------|------|-------------|
| `path` | `String` | Target contract file path or name. [crates/script/src/lib.rs:103]() |
| `args` | `Vec<String>` | Arguments to pass to the script function. [crates/script/src/lib.rs:106]() |
| `target_contract` | `Option<String>` | Contract name if multiple exist in the file (`--target-contract`). [crates/script/src/lib.rs:110]() |
| `sig` | `String` | Function signature or calldata to call (default: `"run"`). [crates/script/src/lib.rs:114]() |
| `broadcast` | `bool` | Whether to broadcast transactions. [crates/script/src/lib.rs:143]() |
| `batch` | `bool` | Batch all broadcast transactions into a single Tempo batch transaction. [crates/script/src/lib.rs:151]() |
| `skip_simulation` | `bool` | Skip on-chain simulation before broadcasting. [crates/script/src/lib.rs:163]() |
| `gas_estimate_multiplier` | `u64` | Gas estimate multiplier percentage (default: `130`). [crates/script/src/lib.rs:167]() |
| `unlocked` | `bool` | Send via `eth_sendTransaction` using `--sender`. [crates/script/src/lib.rs:174]() |
| `resume` | `bool` | Resume previously failed or timed-out broadcast. [crates/script/src/lib.rs:183]() |
| `multi` | `bool` | Treat resume/verify as multi-chain deployment. [crates/script/src/lib.rs:187]() |
| `slow` | `bool` | Send transactions sequentially, waiting for each confirmation. [crates/script/src/lib.rs:211]() |
| `verify` | `bool` | Verify contracts after broadcast (requires `--broadcast`). [crates/script/src/lib.rs:232]() |
| `debug` | `bool` | Open the script in the interactive debugger. [crates/script/src/lib.rs:193]() |

Sources: [crates/script/src/lib.rs:92-235]()

## Script Execution Architecture

The script execution follows a state machine pipeline. Each state is represented by a struct that consumes the previous state to advance the pipeline.

### State Machine Transitions

```mermaid
graph TD
    A["ScriptArgs"] --> B["PreprocessedState"]
    B --> C["CompiledState"]
    
    C -->|"args.resume"| R["BundledState (Resume)"]
    C -->|"Normal"| D["LinkedState"]
    
    D --> E["PreExecutionState"]
    E --> F["ExecutedState"]
    F --> G["PreSimulationState"]
    
    G -->|"args.debug"| DB["Debugger"]
    G --> H["FilledTransactionsState"]
    H --> I["BundledState"]
    
    R --> J["BroadcastedState"]
    I --> J
```

### State Definitions

| State Type | Source File | Responsibility |
|------------|------------|----------------|
| `PreprocessedState` | `crates/script/src/build.rs` | Initial inputs, project config, and script arguments. [crates/script/src/build.rs:193]() |
| `CompiledState` | `crates/script/src/build.rs` | Contains the `ProjectCompileOutput` after compilation. [crates/script/src/build.rs:216]() |
| `LinkedState` | `crates/script/src/execute.rs` | Artifacts with resolved library addresses. [crates/script/src/execute.rs:45]() |
| `PreExecutionState` | `crates/script/src/execute.rs` | Ready for EVM execution with calldata and target bytecode. [crates/script/src/execute.rs:98]() |
| `ExecutedState` | `crates/script/src/execute.rs` | Result of local execution, containing captured transactions. [crates/script/src/execute.rs:207]() |
| `PreSimulationState` | `crates/script/src/simulate.rs` | Ready for on-chain simulation/gas estimation. [crates/script/src/simulate.rs:41]() |
| `FilledTransactionsState` | `crates/script/src/simulate.rs` | Transactions with metadata and estimated gas. [crates/script/src/simulate.rs:213]() |
| `BundledState` | `crates/script/src/broadcast.rs` | Transactions grouped into sequences for broadcasting. [crates/script/src/broadcast.rs:328]() |

Sources: [crates/script/src/build.rs:193-216](), [crates/script/src/execute.rs:45-207](), [crates/script/src/simulate.rs:41-213](), [crates/script/src/broadcast.rs:328]()

## Script Runner & Execution

The `ScriptRunner` is the core engine that drives EVM execution. It manages the `Executor` and handles the deployment of libraries and the script contract itself.

### Setup and Execution Flow

1.  **Setup Phase**: `ScriptRunner::setup` deploys required libraries (using CREATE2 if available) and the script contract. [crates/script/src/runner.rs:60-176]()
2.  **Execution Phase**: `ScriptRunner::script` executes the target function (e.g., `run()`) with the provided calldata. [crates/script/src/runner.rs:216]()
3.  **Cheatcode Capture**: During execution, the `Cheatcodes` inspector captures calls to `vm.broadcast()` and `vm.startBroadcast()`, storing them in `BroadcastableTransactions`. [crates/script/src/execute.rs:30]()

```mermaid
sequenceDiagram
    participant PES as PreExecutionState
    participant SR as ScriptRunner
    participant EX as Executor
    participant CC as Cheatcodes

    PES->>SR: execute_with_runner()
    SR->>EX: setup()
    Note over SR,EX: Deploy PredeployLibraries
    SR->>EX: deploy(ScriptContract)
    SR->>EX: script(target_address, calldata)
    EX->>CC: Intercept vm.broadcast()
    CC->>CC: Record BroadcastableTransaction
    SR-->>PES: ScriptResult
```

Sources: [crates/script/src/runner.rs:60-220](), [crates/script/src/execute.rs:151-188]()

## Broadcasting and Persistence

### Transaction Simulation

Before broadcasting, Foundry performs an on-chain simulation in `PreSimulationState::simulate_and_fill`. This step executes the captured transactions against the target RPC provider to ensure they will succeed and to estimate gas usage accurately. [crates/script/src/simulate.rs:110-171]()

### Sequence Persistence

Every script run generates a `ScriptSequence` (or `MultiChainSequence` for multi-chain runs). These are persisted to disk to allow for auditing and resuming.

-   **Broadcast Path**: The sequence is typically stored in the `broadcast` directory of the project. [crates/script-sequence/src/sequence.rs:192-205]()
-   **Sensitive Path**: Sensitive metadata like RPC URLs are stored in the `cache` directory. [crates/script-sequence/src/sequence.rs:192-205]()

```mermaid
classDiagram
    class ScriptSequence {
        +VecDeque~TransactionWithMetadata~ transactions
        +Vec~ReceiptResponse~ receipts
        +Vec~TxHash~ pending
        +HashMap~String, NestedValue~ returns
        +u64 chain
        +save(silent, save_ts)
        +load(config, sig, target, chain_id, dry_run)
    }
    class TransactionWithMetadata {
        +TransactionMaybeSigned transaction
        +Option~TxHash~ hash
        +String rpc
        +CallKind call_kind
        +Option~String~ contract_name
    }
    ScriptSequence "1" *-- "many" TransactionWithMetadata
```

Sources: [crates/script-sequence/src/sequence.rs:42-167](), [crates/script/src/multi_sequence.rs:13-30]()

### Multi-Chain Broadcasting

For multi-chain scripts, Foundry manages multiple `ScriptSequence` objects via `MultiChainSequence`. The `BundledState::broadcast` method iterates through these sequences, sending transactions to their respective networks. [crates/script/src/broadcast.rs:438]()

The broadcasting logic handles:
-   **Nonce Synchronization**: Ensuring the EOA nonce matches the expected transaction nonce when doing sequential broadcast. [crates/script/src/broadcast.rs:141-170]()
-   **Gas Estimation**: Re-estimating gas via RPC right before broadcasting for chains that require it. [crates/script/src/broadcast.rs:108-124]()
-   **Receipt Polling**: Using `check_tx_status` to wait for transaction confirmation. [crates/script/src/receipts.rs:36-94]()

## Post-Deployment Verification

If the `--verify` flag is provided, Foundry enters the `BroadcastedState::verify` phase. It traverses the receipts in the `ScriptSequence` and submits the source code of any newly deployed contracts to the configured verification provider (e.g., Etherscan or Sourcify). [crates/script/src/verify.rs:29-46]()

Foundry supports multiple `VerificationProvider` implementations:
- `EtherscanVerificationProvider`: Supports standard-JSON and flattened source verification. [crates/verify/src/etherscan/mod.rs:52]()
- `SourcifyVerificationProvider`: Supports decentralized source verification. [crates/verify/src/sourcify.rs:26]()

Sources: [crates/script/src/verify.rs:28-46](), [crates/verify/src/provider.rs:109-150](), [crates/script/src/receipts.rs:97-145]()

---

# Page: Tracing & Debugging

# Tracing & Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cast/src/cmd/access_list.rs](crates/cast/src/cmd/access_list.rs)
- [crates/cast/src/cmd/call.rs](crates/cast/src/cmd/call.rs)
- [crates/cast/src/cmd/estimate.rs](crates/cast/src/cmd/estimate.rs)
- [crates/cast/src/cmd/logs.rs](crates/cast/src/cmd/logs.rs)
- [crates/cast/src/cmd/run.rs](crates/cast/src/cmd/run.rs)
- [crates/cast/src/debug.rs](crates/cast/src/debug.rs)
- [crates/cli/src/opts/evm.rs](crates/cli/src/opts/evm.rs)
- [crates/cli/src/opts/mod.rs](crates/cli/src/opts/mod.rs)
- [crates/cli/src/opts/rpc.rs](crates/cli/src/opts/rpc.rs)
- [crates/cli/src/opts/rpc_common.rs](crates/cli/src/opts/rpc_common.rs)
- [crates/cli/src/opts/transaction.rs](crates/cli/src/opts/transaction.rs)
- [crates/cli/src/utils/cmd.rs](crates/cli/src/utils/cmd.rs)
- [crates/common/src/contracts.rs](crates/common/src/contracts.rs)
- [crates/common/src/preprocessor/data.rs](crates/common/src/preprocessor/data.rs)
- [crates/common/src/preprocessor/deps.rs](crates/common/src/preprocessor/deps.rs)
- [crates/common/src/preprocessor/mod.rs](crates/common/src/preprocessor/mod.rs)
- [crates/debugger/Cargo.toml](crates/debugger/Cargo.toml)
- [crates/debugger/src/builder.rs](crates/debugger/src/builder.rs)
- [crates/debugger/src/debugger.rs](crates/debugger/src/debugger.rs)
- [crates/debugger/src/lib.rs](crates/debugger/src/lib.rs)
- [crates/debugger/src/node.rs](crates/debugger/src/node.rs)
- [crates/debugger/src/tui/context.rs](crates/debugger/src/tui/context.rs)
- [crates/debugger/src/tui/draw.rs](crates/debugger/src/tui/draw.rs)
- [crates/debugger/src/tui/mod.rs](crates/debugger/src/tui/mod.rs)
- [crates/evm/core/src/precompiles.rs](crates/evm/core/src/precompiles.rs)
- [crates/evm/evm/src/executors/trace.rs](crates/evm/evm/src/executors/trace.rs)
- [crates/evm/traces/Cargo.toml](crates/evm/traces/Cargo.toml)
- [crates/evm/traces/src/debug/mod.rs](crates/evm/traces/src/debug/mod.rs)
- [crates/evm/traces/src/debug/sources.rs](crates/evm/traces/src/debug/sources.rs)
- [crates/evm/traces/src/decoder/mod.rs](crates/evm/traces/src/decoder/mod.rs)
- [crates/evm/traces/src/decoder/precompiles.rs](crates/evm/traces/src/decoder/precompiles.rs)
- [crates/evm/traces/src/folded_stack_trace.rs](crates/evm/traces/src/folded_stack_trace.rs)
- [crates/evm/traces/src/identifier/local.rs](crates/evm/traces/src/identifier/local.rs)
- [crates/evm/traces/src/identifier/mod.rs](crates/evm/traces/src/identifier/mod.rs)
- [crates/evm/traces/src/lib.rs](crates/evm/traces/src/lib.rs)
- [crates/forge/tests/cli/backtrace.rs](crates/forge/tests/cli/backtrace.rs)
- [crates/forge/tests/cli/test_cmd/trace.rs](crates/forge/tests/cli/test_cmd/trace.rs)
- [crates/forge/tests/cli/test_optimizer.rs](crates/forge/tests/cli/test_optimizer.rs)
- [crates/forge/tests/fixtures/SimpleContractTestNonVerbose.json](crates/forge/tests/fixtures/SimpleContractTestNonVerbose.json)
- [crates/forge/tests/fixtures/SimpleContractTestVerbose.json](crates/forge/tests/fixtures/SimpleContractTestVerbose.json)
- [crates/forge/tests/fixtures/colored_traces.svg](crates/forge/tests/fixtures/colored_traces.svg)
- [crates/tui/Cargo.toml](crates/tui/Cargo.toml)
- [crates/tui/src/lib.rs](crates/tui/src/lib.rs)

</details>



This document covers Foundry's comprehensive execution tracing and debugging infrastructure, including trace collection, address identification, call trace decoding, and interactive debugging capabilities. The system enables developers to understand EVM execution at multiple levels of detail.

## Trace Collection and Data Structures

Foundry utilizes a hierarchical structure to represent EVM execution. The core data structure is the `CallTraceArena`, which stores a tree of `CallTraceNode` objects representing nested calls.

### SparsedTraceArena

The `SparsedTraceArena` wraps the standard `CallTraceArena` to support "ignored" trace ranges. This is primarily used by cheatcodes to hide internal setup or management logic from user-facing output [crates/evm/traces/src/lib.rs:62-70]().

```mermaid
classDiagram
    class SparsedTraceArena {
        +CallTraceArena arena
        +HashMap ignored
        +resolve_arena()
    }
    class CallTraceArena {
        +Vec~CallTraceNode~ nodes
    }
    class CallTraceNode {
        +usize parent
        +Vec~usize~ children
        +CallTrace trace
        +Vec~CallLog~ logs
        +Vec~TraceMemberOrder~ ordering
    }
    SparsedTraceArena *-- CallTraceArena
    CallTraceArena *-- CallTraceNode
```

Sources: [crates/evm/traces/src/lib.rs:62-70](), [crates/evm/traces/src/lib.rs:33-40]()

### Trace Rendering and Pruning

Traces can be pruned by depth using `prune_trace_depth` to simplify output [crates/evm/traces/src/lib.rs:192-197](). The rendering logic in `render_trace_arena` converts the arena into a human-readable string based on verbosity levels [crates/evm/traces/src/lib.rs:187-189]().

Sources: [crates/evm/traces/src/lib.rs:187-197]()

## Address Identification System

The address identification system determines what contracts exist at various addresses encountered during trace execution. It uses the `TraceIdentifier` trait to map addresses to metadata [crates/evm/traces/src/identifier/mod.rs:45]().

### Identification Architecture

```mermaid
graph TD
    TraceIdentifier["TraceIdentifier (Trait)"]
    LocalTraceIdentifier["LocalTraceIdentifier<br/>crates/evm/traces/src/identifier/local.rs"]
    ExternalIdentifier["ExternalIdentifier<br/>crates/evm/traces/src/identifier/external.rs"]
    
    TraceIdentifier --> LocalTraceIdentifier
    TraceIdentifier --> ExternalIdentifier
    
    LocalTraceIdentifier --> identify_code["identify_code()"]
    ExternalIdentifier --> get_compiled_contracts["get_compiled_contracts()"]
```

Sources: [crates/evm/traces/src/identifier/mod.rs:4-46](), [crates/evm/traces/src/identifier/local.rs:11-18]()

### LocalTraceIdentifier

The `LocalTraceIdentifier` matches addresses against compiled artifacts using bytecode similarity scores. It compares both creation and runtime code, handling constructor arguments by attempting to decode them using the contract's ABI [crates/evm/traces/src/identifier/local.rs:44-88]().

| Method | Role |
|--------|------|
| `identify_addresses` | Orchestrates identification for a set of trace nodes [crates/evm/traces/src/identifier/local.rs:146-153](). |
| `identify_code` | Performs core fuzzy matching logic against known bytecodes using `bytecode_diff_score` [crates/evm/traces/src/identifier/local.rs:44-129](). |
| `find_index` | Optimized binary search through artifacts sorted by code length [crates/evm/traces/src/identifier/local.rs:133-143](). |

Sources: [crates/evm/traces/src/identifier/local.rs:44-153](), [crates/common/src/contracts.rs:5-6]()

## Trace Decoding System

The `CallTraceDecoder` converts raw EVM data (selectors, logs, reverts) into human-readable types using ABIs collected from identifiers [crates/evm/traces/src/decoder/mod.rs:150-157]().

### CallTraceDecoder Architecture

```mermaid
graph TD
    CallTraceDecoder["CallTraceDecoder"]
    CallTraceDecoderBuilder["CallTraceDecoderBuilder"]
    
    CallTraceDecoder --> functions["HashMap&lt;Selector, Vec&lt;Function&gt;&gt;"]
    CallTraceDecoder --> events["BTreeMap&lt;(B256, usize), Vec&lt;Event&gt;&gt;"]
    CallTraceDecoder --> revert_decoder["RevertDecoder"]
    CallTraceDecoder --> signature_identifier["SignaturesIdentifier"]
    
    CallTraceDecoderBuilder -->|"with_abi()"| CallTraceDecoder
    CallTraceDecoderBuilder -->|"with_local_identifier_abis()"| CallTraceDecoder
```

Sources: [crates/evm/traces/src/decoder/mod.rs:158-190](), [crates/evm/traces/src/decoder/mod.rs:46-148]()

### Decoding Process Flow

The decoding process involves fetching missing signatures and populating the arena with decoded data.

1.  **Prefetching**: `prefetch_signatures` looks up unknown selectors via `SignaturesIdentifier` [crates/evm/traces/src/lib.rs:182]().
2.  **Population**: `populate_traces` iterates through the arena, applying `DecodedCallTrace` and `DecodedCallLog` to nodes [crates/evm/traces/src/lib.rs:183]().
3.  **Precompile Handling**: Specialized logic in `decode_precompile` handles built-ins like `ecRecover` or `modexp`, as well as Tempo-specific precompiles [crates/evm/traces/src/decoder/mod.rs:21-41]().

Sources: [crates/evm/traces/src/lib.rs:181-184](), [crates/evm/traces/src/decoder/mod.rs:20-41]()

## Interactive TUI Debugger

Foundry includes a terminal-based interactive debugger that maps execution steps to Solidity source code [crates/debugger/src/tui/mod.rs:1-8]().

### Debugger Context and Data Flow

The `Debugger` maintains execution state and provides an interface for the TUI to render the current EVM state.

```mermaid
graph TD
    TUI["TUI<br/>crates/debugger/src/tui/mod.rs"]
    TUIContext["TUIContext<br/>crates/debugger/src/tui/context.rs"]
    DebuggerContext["DebuggerContext<br/>crates/debugger/src/debugger.rs"]
    
    TUI --> TUIContext
    TUIContext --> DebuggerContext
    
    TUIContext --> handle_event["handle_event()"]
    TUIContext --> draw_layout["draw_layout()"]
```

Sources: [crates/debugger/src/tui/mod.rs:20-38](), [crates/debugger/src/tui/context.rs:64-91](), [crates/debugger/src/tui/draw.rs:27-50]()

### TUI Layout and Drawing

The TUI provides several "panes" for inspection, rendered via `ratatui` [crates/debugger/src/tui/draw.rs:13-19]().

| Pane | Function |
|------|----------|
| **Source (src)** | Displays Solidity code with the current line highlighted [crates/debugger/src/tui/draw.rs:130](). |
| **Opcode (op)** | Lists EVM opcodes and the current Program Counter (PC) [crates/debugger/src/tui/draw.rs:131](). |
| **Stack** | Shows the current EVM stack values [crates/debugger/src/tui/draw.rs:133](). |
| **Buffer (buf)** | Cycles between Memory, Calldata, and Returndata [crates/debugger/src/tui/draw.rs:134](). |

Sources: [crates/debugger/src/tui/draw.rs:96-135](), [crates/debugger/src/tui/draw.rs:150-194](), [crates/debugger/src/tui/context.rs:168-183]()

### Navigation and Input

The debugger supports various keyboard shortcuts for navigating through the execution trace.

- **Step Navigation**: Move forward/backward by single steps or until the next call [crates/debugger/src/tui/context.rs:197-211]().
- **Search**: Search for specific opcodes or jump to a specific PC [crates/debugger/src/tui/context.rs:198-206]().
- **Buffer Switching**: Toggle between memory, calldata, and returndata views [crates/debugger/src/tui/context.rs:89-91]().

Sources: [crates/debugger/src/tui/context.rs:186-211]()

---

# Page: EVM Architecture

# EVM Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cheatcodes/Cargo.toml](crates/cheatcodes/Cargo.toml)
- [crates/cheatcodes/assets/cheatcodes.json](crates/cheatcodes/assets/cheatcodes.json)
- [crates/cheatcodes/assets/cheatcodes.schema.json](crates/cheatcodes/assets/cheatcodes.schema.json)
- [crates/cheatcodes/spec/src/cheatcode.rs](crates/cheatcodes/spec/src/cheatcode.rs)
- [crates/cheatcodes/spec/src/vm.rs](crates/cheatcodes/spec/src/vm.rs)
- [crates/cheatcodes/src/crypto.rs](crates/cheatcodes/src/crypto.rs)
- [crates/cheatcodes/src/evm.rs](crates/cheatcodes/src/evm.rs)
- [crates/cheatcodes/src/evm/mock.rs](crates/cheatcodes/src/evm/mock.rs)
- [crates/cheatcodes/src/evm/prank.rs](crates/cheatcodes/src/evm/prank.rs)
- [crates/cheatcodes/src/fs.rs](crates/cheatcodes/src/fs.rs)
- [crates/cheatcodes/src/inspector.rs](crates/cheatcodes/src/inspector.rs)
- [crates/cheatcodes/src/script.rs](crates/cheatcodes/src/script.rs)
- [crates/cheatcodes/src/utils.rs](crates/cheatcodes/src/utils.rs)
- [crates/evm/core/Cargo.toml](crates/evm/core/Cargo.toml)
- [crates/evm/core/src/backend/cow.rs](crates/evm/core/src/backend/cow.rs)
- [crates/evm/core/src/backend/mod.rs](crates/evm/core/src/backend/mod.rs)
- [crates/evm/core/src/backend/snapshot.rs](crates/evm/core/src/backend/snapshot.rs)
- [crates/evm/core/src/fork/database.rs](crates/evm/core/src/fork/database.rs)
- [crates/evm/core/src/fork/multi.rs](crates/evm/core/src/fork/multi.rs)
- [crates/evm/core/src/lib.rs](crates/evm/core/src/lib.rs)
- [crates/evm/core/src/opts.rs](crates/evm/core/src/opts.rs)
- [crates/evm/evm/Cargo.toml](crates/evm/evm/Cargo.toml)
- [crates/evm/evm/src/inspectors/stack.rs](crates/evm/evm/src/inspectors/stack.rs)
- [crates/evm/evm/src/lib.rs](crates/evm/evm/src/lib.rs)
- [testdata/utils/Vm.sol](testdata/utils/Vm.sol)

</details>



Foundry's EVM architecture is built on **revm**, a high-performance Rust implementation of the Ethereum Virtual Machine. The architecture consists of three primary components: the **Backend** (state management), the **Executor** (transaction orchestration), and the **InspectorStack** (observation and modification). These components work together to provide a complete EVM simulation environment for testing, scripting, and local node services.

## Architecture Overview

Foundry abstracts the standard REVM execution flow to support advanced features like forking, cheatcodes, and persistent state across test runs. It leverages the `alloy-evm` and `revm` ecosystems to provide a flexible, network-agnostic execution layer through the `FoundryEvmNetwork` trait.

**Component Interaction Diagram**
```mermaid
graph TB
    Executor["Executor<br/>(crates/evm/evm/src/executors/mod.rs)"]
    Backend["Backend<br/>(crates/evm/core/src/backend/mod.rs)"]
    InspectorStack["InspectorStack<br/>(crates/evm/evm/src/inspectors/stack.rs)"]
    REVM["revm Engine"]
    
    Executor -->|"backend: Backend"| Backend
    Executor -->|"inspector: InspectorStack"| InspectorStack
    Executor -->|"calls transact"| REVM
    REVM -->|"queries state"| Backend
    REVM -->|"triggers hooks"| InspectorStack
    
    Backend -->|"implements"| DatabaseExt["DatabaseExt trait"]
    InspectorStack -->|"implements"| Inspector["revm::Inspector trait"]
```

Sources: [crates/evm/evm/src/executors/mod.rs:92-139](), [crates/evm/core/src/backend/mod.rs:82-115](), [crates/evm/evm/src/inspectors/stack.rs:27-41]()

## Core Components

The architecture is composed of these primary entities:

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Executor** | `Executor` | Orchestrates transaction calls, deployments, and test setups. |
| **Backend** | `Backend` | Manages the underlying database, forking state, and snapshots. |
| **InspectorStack** | `InspectorStack` | A collection of `revm::Inspector` implementations (Cheatcodes, Tracing, etc.). |
| **FoundryEvm** | `FoundryEvm` | A wrapper around the `revm::Evm` instance configured with Foundry's stack. |
| **FoundryEvmNetwork** | `FoundryEvmNetwork` | Trait defining network-specific types (Spec, Block, Tx) and factories. |

Sources: [crates/evm/evm/src/executors/mod.rs:92-108](), [crates/evm/core/src/backend/mod.rs:1-15](), [crates/evm/evm/src/inspectors/stack.rs:27-41](), [crates/evm/core/src/backend/in_memory_db.rs:51-51](), [crates/evm/core/src/backend/mod.rs:7-9]()

## Executor: Transaction Orchestration

The `Executor` is the high-level entry point for all EVM interactions. It wraps a `Backend` and an `InspectorStack` to execute transactions against a specific `EvmEnv` (block and configuration environment).

- **Deployment**: Uses `deploy()` to put contracts on chain, handling constructor arguments and salt for CREATE2.
- **Testing**: Uses `setup()` to initialize test contracts and `transact()` to execute test functions.
- **Raw Execution**: `call_raw()` and `transact_raw()` allow executing arbitrary calldata without high-level ABI encoding.

For details, see [Executor & Backend](#4.1).

Sources: [crates/evm/evm/src/executors/mod.rs:441-453](), [crates/evm/evm/src/executors/mod.rs:538-559]()

## Backend: State & Forking

The `Backend` acts as the `revm::Database`. It manages state transitions and provides the `DatabaseExt` interface for Foundry-specific state manipulations.

- **Forking**: Supports multiple remote RPC forks via `MultiFork`. It can swap between forks mid-execution using `select_fork` [crates/evm/core/src/backend/mod.rs:177-183]().
- **Snapshots**: Captures the entire state of the DB and `JournaledState` to allow reverting to a previous point in time via `snapshot_state` and `revert_state` [crates/evm/core/src/backend/mod.rs:91-116]().
- **Persistence**: Tracks "persistent accounts" that survive fork swaps, essential for shared state in multi-chain tests [crates/evm/core/src/backend/mod.rs:68-70]().
- **Optimization**: Uses `CowBackend` (Clone-on-Write) during fuzzing to share a base state across thousands of iterations without expensive re-allocations [crates/evm/core/src/backend/cow.rs:39-47]().

For details, see [Forking System](#4.2).

Sources: [crates/evm/core/src/backend/mod.rs:82-135](), [crates/evm/core/src/backend/cow.rs:48-56](), [crates/evm/core/src/backend/snapshot.rs:1-15]()

## Inspector System

Foundry uses an `InspectorStack` to hook into the EVM's execution loop. This allows for observation (tracing, logging) and modification (cheatcodes).

- **Cheatcodes**: The `Cheatcodes` inspector intercepts calls to the `CHEATCODE_ADDRESS` (`0x7109...`) to perform environment surgery (e.g., `warp`, `roll`, `prank`) [crates/cheatcodes/src/inspector.rs:35-45]().
- **Tracing**: The `TracingInspector` records every opcode execution and call frame into a `CallTraceArena` [crates/evm/evm/src/inspectors/stack.rs:26-26]().
- **Coverage**: The `LineCoverageCollector` tracks program counter (PC) hits to map execution back to source code lines [crates/evm/evm/src/inspectors/stack.rs:73-74]().
- **Fuzzer**: Integrated into the stack to provide randomness and state validation during property-based tests [crates/evm/evm/src/inspectors/stack.rs:64-65]().

For details, see [Inspector System](#4.3).

Sources: [crates/evm/evm/src/inspectors/stack.rs:47-89](), [crates/evm/evm/src/inspectors/stack.rs:112-212]()

## Transaction Processing

Transactions enter the system through builders that resolve senders, gas prices, and chain-specific requirements (like EIP-1559 or EIP-4844 blobs).

- **Transaction Construction**: `CastTxBuilder` constructs transaction envelopes based on specified types (legacy, EIP-1559, blob) [crates/cheatcodes/src/inspector.rs:23-29]().
- **Authorization**: Supports EIP-7702 delegation through `attachDelegation` and `signDelegation` cheatcodes [crates/cheatcodes/src/script.rs:42-96]().

For details, see [Transaction Processing](#4.4).

Sources: [crates/cheatcodes/src/evm.rs:1-12](), [crates/cheatcodes/src/script.rs:98-165]()

## EVM Construction Pipeline

The following diagram bridges the high-level logic to the specific code entities used to build a functional EVM instance.

**Foundry EVM Construction**
```mermaid
flowchart TD
    Init["Executor::new(backend, env)"]
    BuildStack["InspectorStackBuilder::build()"]
    
    subgraph Construction ["FoundryEvmFactory::create_foundry_evm"]
        CreateFactory["FEN::EvmFactory::create_foundry_evm_with_inspector"]
        WrapContext["FoundryContextFor<'db, FEN>"]
        Inject["NetworkConfigs::inject_precompiles"]
    end
    
    Init --> BuildStack
    BuildStack --> Construction
    Construction --> FinalEvm["revm::Evm&lt;'db, I, DB&gt;"]
```

Sources: [crates/evm/evm/src/inspectors/stack.rs:112-212](), [crates/cheatcodes/src/inspector.rs:170-185](), [crates/evm/core/src/backend/mod.rs:82-85]()

## Sub-pages
- [Executor & Backend](#4.1) — Backend state management, snapshots, and Executor execution methods.
- [Forking System](#4.2) — Multi-forking, `ForkedDatabase`, and remote RPC state management.
- [Inspector System](#4.3) — `InspectorStack`, cheatcode interception, and tracing.
- [Transaction Processing](#4.4) — Transaction flow, EIP-7702 delegations, and Anvil mining.
- [Custom Networks & Hardforks](#4.5) — `FoundryEvmNetwork` trait and network-specific precompiles.

---

# Page: Executor & Backend

# Executor & Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cheatcodes/Cargo.toml](crates/cheatcodes/Cargo.toml)
- [crates/cheatcodes/assets/cheatcodes.json](crates/cheatcodes/assets/cheatcodes.json)
- [crates/cheatcodes/assets/cheatcodes.schema.json](crates/cheatcodes/assets/cheatcodes.schema.json)
- [crates/cheatcodes/spec/src/cheatcode.rs](crates/cheatcodes/spec/src/cheatcode.rs)
- [crates/cheatcodes/spec/src/vm.rs](crates/cheatcodes/spec/src/vm.rs)
- [crates/cheatcodes/src/crypto.rs](crates/cheatcodes/src/crypto.rs)
- [crates/cheatcodes/src/evm.rs](crates/cheatcodes/src/evm.rs)
- [crates/cheatcodes/src/evm/mock.rs](crates/cheatcodes/src/evm/mock.rs)
- [crates/cheatcodes/src/evm/prank.rs](crates/cheatcodes/src/evm/prank.rs)
- [crates/cheatcodes/src/fs.rs](crates/cheatcodes/src/fs.rs)
- [crates/cheatcodes/src/inspector.rs](crates/cheatcodes/src/inspector.rs)
- [crates/cheatcodes/src/script.rs](crates/cheatcodes/src/script.rs)
- [crates/cheatcodes/src/utils.rs](crates/cheatcodes/src/utils.rs)
- [crates/evm/core/Cargo.toml](crates/evm/core/Cargo.toml)
- [crates/evm/core/src/backend/cow.rs](crates/evm/core/src/backend/cow.rs)
- [crates/evm/core/src/backend/mod.rs](crates/evm/core/src/backend/mod.rs)
- [crates/evm/core/src/backend/snapshot.rs](crates/evm/core/src/backend/snapshot.rs)
- [crates/evm/core/src/fork/database.rs](crates/evm/core/src/fork/database.rs)
- [crates/evm/core/src/fork/multi.rs](crates/evm/core/src/fork/multi.rs)
- [crates/evm/core/src/lib.rs](crates/evm/core/src/lib.rs)
- [crates/evm/core/src/opts.rs](crates/evm/core/src/opts.rs)
- [crates/evm/evm/Cargo.toml](crates/evm/evm/Cargo.toml)
- [crates/evm/evm/src/executors/builder.rs](crates/evm/evm/src/executors/builder.rs)
- [crates/evm/evm/src/inspectors/stack.rs](crates/evm/evm/src/inspectors/stack.rs)
- [crates/evm/evm/src/lib.rs](crates/evm/evm/src/lib.rs)
- [testdata/utils/Vm.sol](testdata/utils/Vm.sol)

</details>



This page documents the `Backend` and `Executor` types, which together form the EVM execution layer that all test, script, and REPL workflows run on top of. The `Backend` implements the stateful `revm::Database` interface; the `Executor` wraps a `Backend` to expose higher-level operations such as deploying contracts, running `setUp`, and executing calls.

For the forking subsystem that `Backend` delegates to (`MultiFork`, `SharedBackend`, `ForkId`), see [4.2](). For the inspector pipeline (`InspectorStack`, `Cheatcodes`, `TracingInspector`) that `Executor` passes into every call, see [4.3]().

---

## Architecture Overview

**Diagram: Runtime relationships between Backend, Executor, and revm**

```mermaid
graph TD
    Executor["Executor\n(crates/evm/evm/src/executors/mod.rs)"] -->|"owns Arc<Backend>"| Backend["Backend\n(crates/evm/core/src/backend/mod.rs)"]
    Executor -->|"owns"| InspectorStack["InspectorStack\n(crates/evm/evm/src/inspectors/stack.rs)"]
    Executor -->|"owns"| Env["Env\n(revm CfgEnv + BlockEnv + TxEnv)"]

    Backend -->|"implements"| DatabaseExt["DatabaseExt trait"]
    Backend -->|"in-memory mode"| FoundryEvmInMemoryDB["FoundryEvmInMemoryDB\n(CacheDB<EmptyDBWrapper>)"]
    Backend -->|"fork mode"| ForkDB["ForkDB\n(CacheDB<SharedBackend>)"]
    Backend -->|"manages"| MultiFork["MultiFork\n(crates/evm/core/src/fork/multi.rs)"]
    Backend -->|"tracks"| StateSnapshots["StateSnapshots<BackendStateSnapshot>"]

    Executor -->|"call_with_env uses"| CowBackend["CowBackend\n(crates/evm/core/src/backend/cow.rs)"]
    CowBackend -->|"wraps Cow<Backend>"| Backend
```

Sources: [crates/evm/core/src/backend/mod.rs:439-467](), [crates/evm/core/src/backend/cow.rs:48-56](), [crates/evm/evm/src/inspectors/stack.rs:49-89]()

---

## The `Backend` Struct

`Backend` is defined in [crates/evm/core/src/backend/mod.rs:439-467]() and implements `revm::Database`, `revm::DatabaseCommit`, and the `DatabaseExt` extension trait.

### Fields

| Field | Type | Purpose |
|---|---|---|
| `forks` | `MultiFork<AnyNetwork>` | Channel handle to the background fork manager [crates/evm/core/src/backend/mod.rs:441]() |
| `mem_db` | `FoundryEvmInMemoryDB` | In-memory DB used when not in fork mode [crates/evm/core/src/backend/mod.rs:443]() |
| `fork_init_journaled_state` | `JournaledState` | Journaled state saved before the first `select_fork` [crates/evm/core/src/backend/mod.rs:448]() |
| `active_fork_ids` | `Option<(LocalForkId, ForkLookupIndex)>` | Currently active fork, if any [crates/evm/core/src/backend/mod.rs:452]() |
| `inner` | `BackendInner` | Persistent accounts set, snapshot registry, caller, spec ID [crates/evm/core/src/backend/mod.rs:454]() |

### Construction

`Backend::spawn` and `Backend::new` are the two entry points:

```rust
Backend::spawn(fork: Option<CreateFork>) -> eyre::Result<Self>
  → calls Backend::new(MultiFork::spawn(), fork)
```

`MultiFork::spawn()` launches a background thread (or task) that manages connections to remote RPC endpoints. `Backend::new` then optionally registers an initial fork with that handler via `backend.forks.create_fork(fork)`.

[crates/evm/core/src/backend/mod.rs:474-515]()

**Diagram: Backend initialization flow**

```mermaid
sequenceDiagram
    participant Caller
    participant Backend
    participant MultiFork
    participant MultiForkHandler

    Caller->>Backend: "Backend::spawn(fork)"
    Backend->>MultiFork: "MultiFork::spawn()"
    MultiFork->>MultiForkHandler: "spawns background thread"
    Backend->>Backend: "Backend::new(forks, fork)"
    alt "fork is Some"
        Backend->>MultiFork: "forks.create_fork(fork)"
        MultiFork->>MultiForkHandler: "Request::CreateFork"
        MultiForkHandler-->>MultiFork: "(ForkId, SharedBackend, Env)"
        MultiFork-->>Backend: "(ForkId, SharedBackend, Env)"
        Backend->>Backend: "inner.insert_new_fork(...)"
        Backend->>Backend: "active_fork_ids = Some(fork_ids)"
    end
    Backend-->>Caller: "Backend"
```

Sources: [crates/evm/core/src/backend/mod.rs:474-515](), [crates/evm/core/src/fork/multi.rs:1-20]()

---

## The `DatabaseExt` Trait

`DatabaseExt` extends `revm::Database + DatabaseCommit` with Foundry-specific operations. It is defined at [crates/evm/core/src/backend/mod.rs:83-381]().

**Diagram: DatabaseExt method categories**

```mermaid
graph LR
    DatabaseExt["DatabaseExt"] --> Snaps["State Snapshots"]
    DatabaseExt --> Forks["Fork Management"]
    DatabaseExt --> Persistent["Persistent Accounts"]
    DatabaseExt --> Cheatcodes["Cheatcode Access"]
    DatabaseExt --> Misc["Misc"]

    Snaps --> ss1["snapshot_state()"]
    Snaps --> ss2["revert_state()"]
    Snaps --> ss3["delete_state_snapshot()"]
    Snaps --> ss4["delete_state_snapshots()"]

    Forks --> f1["create_fork()"]
    Forks --> f2["create_select_fork()"]
    Forks --> f3["select_fork()"]
    Forks --> f4["roll_fork()"]
    Forks --> f5["roll_fork_to_transaction()"]
    Forks --> f6["transact()"]
    Forks --> f7["active_fork_id()"]

    Persistent --> p1["is_persistent()"]
    Persistent --> p2["add_persistent_account()"]
    Persistent --> p3["remove_persistent_account()"]

    Cheatcodes --> c1["allow_cheatcode_access()"]
    Cheatcodes --> c2["revoke_cheatcode_access()"]
    Cheatcodes --> c3["has_cheatcode_access()"]
    Cheatcodes --> c4["ensure_cheatcode_access()"]

    Misc --> m1["load_allocs()"]
    Misc --> m2["diagnose_revert()"]
    Misc --> m3["set_blockhash()"]
```

Sources: [crates/evm/core/src/backend/mod.rs:83-381]()

---

## State Snapshots

A state snapshot captures the complete EVM state at a point in time and assigns it a numeric `U256` id.

### Creating a Snapshot

`Backend::snapshot_state` [crates/evm/core/src/backend/mod.rs:91-95]() creates a new unique id for the snapshot. It clones either the in-memory DB or the current fork, wraps it in a `BackendStateSnapshot` together with the `JournaledState` and `EvmEnv`, then inserts it into the registry.

### Reverting a Snapshot

`Backend::revert_state` [crates/evm/core/src/backend/mod.rs:109-116]() restores the database and replaces the `EvmEnv` and `TxEnv` with captured values. Depending on the `RevertStateSnapshotAction` [crates/evm/core/src/backend/snapshot.rs:53](), it will either keep the snapshot alive or delete it.

### Key types

| Type | Location | Role |
|---|---|---|
| `BackendStateSnapshot` | `crates/evm/core/src/backend/snapshot.rs` | Snapshot container: `db + journaled_state + env` [crates/evm/core/src/backend/snapshot.rs:24-34]() |
| `StateSnapshots<T>` | `crates/evm/core/src/state_snapshot.rs` | `U256`-keyed map for snapshot management |
| `RevertStateSnapshotAction` | `crates/evm/core/src/backend/snapshot.rs` | `RevertAndDelete` or `RevertAndKeep` [crates/evm/core/src/backend/snapshot.rs:53]() |

Sources: [crates/evm/core/src/backend/mod.rs:11-13](), [crates/evm/core/src/backend/snapshot.rs:24-53]()

---

## Persistent Accounts

When switching forks, all per-fork storage is swapped. However, some accounts must survive fork transitions. These are tracked in `BackendInner::persistent_accounts`.

**Default persistent accounts** are initialized on construction [crates/evm/core/src/backend/mod.rs:69-70]():

| Address constant | Reason |
|---|---|
| `CHEATCODE_ADDRESS` | Cheatcode state (e.g., `GLOBAL_FAIL_SLOT`) must be visible across forks |
| `DEFAULT_CREATE2_DEPLOYER` | Deterministic CREATE2 deployer must be available everywhere |
| `CALLER` | Test sender |

When a fork swap happens (`select_fork`), the `Backend` copies persistent accounts from the current database into the incoming fork's state [crates/evm/core/src/backend/mod.rs:177-183]().

Sources: [crates/evm/core/src/backend/mod.rs:69-70](), [crates/evm/core/src/backend/mod.rs:177-183]()

---

## Cheatcode Access Control

In fork mode, only certain addresses are allowed to execute cheatcodes, preventing arbitrary contracts from manipulating EVM state via the `CHEATCODE_ADDRESS`. The relevant methods on `DatabaseExt` are `allow_cheatcode_access`, `revoke_cheatcode_access`, and `has_cheatcode_access`.

Cheatcodes like `allowCheatcodes(address)` and `makePersistent(address)` interact directly with these `DatabaseExt` methods.

Sources: [crates/evm/core/src/backend/mod.rs:83-381](), [crates/cheatcodes/src/evm/fork.rs:1-100]()

---

## `CowBackend` — Clone-On-Write Optimization

`CowBackend` is defined in [crates/evm/core/src/backend/cow.rs:48]() and implements `DatabaseExt` by wrapping a `Cow<'a, Backend>`.

**Purpose:** During fuzzing, the same `Backend` is shared across many iterations. To avoid cloning the entire `Backend` for each fuzz call, `CowBackend` starts as a `Cow::Borrowed` reference. It only calls `.to_mut()` (triggering a clone) if a state-mutating operation is actually invoked [crates/evm/core/src/backend/cow.rs:118-125]().

The `Executor` path for calls often uses a `CowBackend` so that read-only calls leave the shared backend untouched [crates/evm/core/src/backend/cow.rs:84-106]().

Sources: [crates/evm/core/src/backend/cow.rs:32-56](), [crates/evm/core/src/backend/cow.rs:84-134]()

---

## The `Executor` Struct

`Executor` is the primary interface through which tests and scripts execute EVM transactions.

### Fields

| Field | Type | Purpose |
|---|---|---|
| `backend` | `Arc<Backend>` | Shared, cloneable EVM database |
| `env` | `EvmEnv` | Reusable EVM environment (cfg + block) |
| `inspector` | `InspectorStack` | Composed inspector (cheatcodes, tracing, fuzzer, coverage, …) |

The `backend` is wrapped in `Arc` so that parallel fuzzer workers can cheaply clone the `Executor` without copying the database. Mutation goes through `Arc::make_mut`, which copies the `Backend` only when multiple handles exist.

### Construction: `ExecutorBuilder`

`ExecutorBuilder` applies the builder pattern. The minimal required inputs are a `Backend` and an `EvmEnv`; everything else defaults to sensible values.

Sources: [crates/evm/evm/src/inspectors/stack.rs:49-89]()

---

## Key `Executor` Methods

**Diagram: Executor method categories and call chains**

```mermaid
graph TD
    subgraph "Executor public API"
        deploy["deploy(from, code, value, rd)"]
        setup["setup(from, to, rd)"]
        call["call(from, to, func, args, value, rd)"]
        transact["transact(from, to, func, args, value, rd)"]
        call_raw["call_raw(from, to, calldata, value)"]
        transact_raw["transact_raw(from, to, calldata, value)"]
    end

    deploy -->|"transact_with_env"| transact_with_env["transact_with_env(env)"]
    setup -->|"transact_raw"| transact_raw
    transact_raw -->|"transact_with_env"| transact_with_env
    call -->|"call_raw"| call_raw
    call_raw -->|"call_with_env"| call_with_env["call_with_env(env)"]
    transact -->|"transact_raw"| transact_raw

    call_with_env -->|"CowBackend::inspect"| Backend
    transact_with_env -->|"Backend::inspect then commit"| Backend
```

Sources: [crates/evm/core/src/backend/cow.rs:84-106](), [crates/cheatcodes/src/inspector.rs:84-136]()

### `deploy`

Executes a `TxKind::Create` transaction via `transact_with_env`, then adds the deployed address to persistent accounts so it survives fork swaps.

### `setup`

Calls the `setUp()` function on a contract. After success, it ensures the environment is correctly updated for subsequent test calls.

### `call` vs. `transact`

| Method | State changes | Backend used |
|---|---|---|
| `call_raw` | **Not** persisted | `CowBackend` (borrowed) |
| `transact_raw` | **Persisted** | `&mut Backend` directly |

Sources: [crates/evm/core/src/backend/cow.rs:84-106]()

---

## Database Mode Selection

`Backend` transparently switches between two database implementations based on whether a fork is active:

```mermaid
flowchart LR
    Backend -->|"active_fork_ids == None"| mem_db["mem_db: FoundryEvmInMemoryDB\n= CacheDB<EmptyDBWrapper>"]
    Backend -->|"active_fork_ids == Some(id, idx)"| fork_db["ForkDB = CacheDB<SharedBackend>"]
    fork_db -->|"remote reads via"| SharedBackend["SharedBackend\n(foundry-fork-db)"]
    SharedBackend -->|"HTTP/WS RPC"| Remote["Remote Node"]
```

Sources: [crates/evm/core/src/backend/mod.rs:439-467](), [crates/evm/core/src/backend/mod.rs:56-57]()

---

## Fork Lifecycle Within the Backend

When `select_fork` is called on `Backend` [crates/evm/core/src/backend/mod.rs:177-183]():

1. Persistent accounts are copied from the currently active DB into the target fork.
2. `active_fork_ids` is updated to point at the new fork.
3. The `EvmEnv` and `TxEnv` are updated to reflect the fork's environment.

When `create_fork` is called [crates/evm/core/src/backend/mod.rs:159](), `Backend` sends a request to the `MultiFork` handler, which returns a `LocalForkId`.

Sources: [crates/evm/core/src/backend/mod.rs:159-183](), [crates/cheatcodes/src/evm/fork.rs:1-100]()

For full fork management API details, see [4.2]().

---

## Summary: Roles at a Glance

| Type | Crate | Primary Role |
|---|---|---|
| `Backend` | `foundry-evm-core` | `revm::Database` implementation; manages in-memory and forked state, snapshots, persistent accounts |
| `CowBackend` | `foundry-evm-core` | Clone-on-write wrapper over `Backend`; used for zero-copy read-only execution |
| `DatabaseExt` | `foundry-evm-core` | Extension trait: snapshots, fork CRUD, persistent accounts, cheatcode access |
| `Executor` | `foundry-evm` | High-level EVM runner: `deploy`, `setup`, `call`, `transact` |
| `MultiFork` | `foundry-evm-core` | Channel handle to the background fork creation and management thread |

Sources: [crates/evm/core/src/backend/mod.rs:439-467](), [crates/evm/core/src/backend/cow.rs:48-56]()

---

# Page: Forking System

# Forking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cheatcodes/Cargo.toml](crates/cheatcodes/Cargo.toml)
- [crates/cheatcodes/assets/cheatcodes.json](crates/cheatcodes/assets/cheatcodes.json)
- [crates/cheatcodes/assets/cheatcodes.schema.json](crates/cheatcodes/assets/cheatcodes.schema.json)
- [crates/cheatcodes/spec/src/cheatcode.rs](crates/cheatcodes/spec/src/cheatcode.rs)
- [crates/cheatcodes/spec/src/vm.rs](crates/cheatcodes/spec/src/vm.rs)
- [crates/cheatcodes/src/crypto.rs](crates/cheatcodes/src/crypto.rs)
- [crates/cheatcodes/src/evm.rs](crates/cheatcodes/src/evm.rs)
- [crates/cheatcodes/src/evm/mock.rs](crates/cheatcodes/src/evm/mock.rs)
- [crates/cheatcodes/src/evm/prank.rs](crates/cheatcodes/src/evm/prank.rs)
- [crates/cheatcodes/src/fs.rs](crates/cheatcodes/src/fs.rs)
- [crates/cheatcodes/src/inspector.rs](crates/cheatcodes/src/inspector.rs)
- [crates/cheatcodes/src/script.rs](crates/cheatcodes/src/script.rs)
- [crates/cheatcodes/src/utils.rs](crates/cheatcodes/src/utils.rs)
- [crates/config/src/resolve.rs](crates/config/src/resolve.rs)
- [crates/evm/core/Cargo.toml](crates/evm/core/Cargo.toml)
- [crates/evm/core/src/backend/cow.rs](crates/evm/core/src/backend/cow.rs)
- [crates/evm/core/src/backend/mod.rs](crates/evm/core/src/backend/mod.rs)
- [crates/evm/core/src/backend/snapshot.rs](crates/evm/core/src/backend/snapshot.rs)
- [crates/evm/core/src/fork/database.rs](crates/evm/core/src/fork/database.rs)
- [crates/evm/core/src/fork/multi.rs](crates/evm/core/src/fork/multi.rs)
- [crates/evm/core/src/lib.rs](crates/evm/core/src/lib.rs)
- [crates/evm/core/src/opts.rs](crates/evm/core/src/opts.rs)
- [crates/evm/evm/Cargo.toml](crates/evm/evm/Cargo.toml)
- [crates/evm/evm/src/inspectors/stack.rs](crates/evm/evm/src/inspectors/stack.rs)
- [crates/evm/evm/src/lib.rs](crates/evm/evm/src/lib.rs)
- [crates/test-utils/src/rpc.rs](crates/test-utils/src/rpc.rs)
- [testdata/default/cheats/RpcUrls.t.sol](testdata/default/cheats/RpcUrls.t.sol)
- [testdata/default/repros/Issue2956.t.sol](testdata/default/repros/Issue2956.t.sol)
- [testdata/default/repros/Issue3221.t.sol](testdata/default/repros/Issue3221.t.sol)
- [testdata/default/repros/Issue3223.t.sol](testdata/default/repros/Issue3223.t.sol)
- [testdata/default/repros/Issue3674.t.sol](testdata/default/repros/Issue3674.t.sol)
- [testdata/utils/Vm.sol](testdata/utils/Vm.sol)

</details>



## Purpose and Scope

The Forking System enables Foundry to mirror the state of remote Ethereum networks (or other EVM chains) at a specific block height. This allows developers to test contracts against real mainnet state without needing to download the entire blockchain. The system implements on-demand data fetching with local caching, supports multiple concurrent forks, and allows dynamic fork switching during test execution.

The forking subsystem is used extensively in:
- **Forge**: For mainnet forking tests and script execution via `EvmOpts` [crates/evm/core/src/opts.rs:23-33]().
- **Anvil**: To provide a local development node that behaves like a remote network.
- **Cheatcodes**: To allow Solidity-level control over fork creation and selection via the `Vm` interface [crates/cheatcodes/spec/src/vm.rs:201-204]().

## Core Architecture

The forking system is built on components that bridge the gap between a local EVM and a remote JSON-RPC endpoint.

### System Overview

```mermaid
graph TB
    subgraph "foundry-evm-core [Code Space]"
        Backend["Backend"]
        MultiFork["MultiFork<br/>(fork manager)"]
        DatabaseExt["DatabaseExt trait"]
    end
    
    subgraph "foundry-fork-db [Data Space]"
        ForkDB["ForkDB (CacheDB)"]
        SharedBackend["SharedBackend<br/>(Arc-wrapped)"]
        BlockchainDb["BlockchainDb<br/>(Persistent)"]
    end
    
    subgraph "Remote Network [Network Space]"
        Provider["RootProvider"]
        RemoteNode["Remote RPC Node"]
    end
    
    Backend --> MultiFork
    Backend -- "implements" --> DatabaseExt
    
    MultiFork --> SharedBackend
    SharedBackend --> BlockchainDb
    BlockchainDb -- "uses" --> Provider
    
    ForkDB -- "wraps" --> SharedBackend
    Provider -- "JSON-RPC" --> RemoteNode
```

**Sources:** [crates/evm/core/src/backend/mod.rs:54-65](), [crates/evm/core/src/backend/mod.rs:21-24](), [crates/evm/core/src/fork/multi.rs](), [crates/evm/core/src/opts.rs:121-131]()

### MultiFork and Background Handler

The `MultiFork` struct manages multiple fork instances. It communicates with a background handler that processes requests for data not found in the local cache.

- **ForkId**: A unique identifier for a fork, typically derived from the RPC endpoint and block number [crates/evm/core/src/backend/mod.rs:10-10]().
- **LocalForkId**: A numeric identifier valid only for the existence of the `Backend`, unique within a specific test context [crates/evm/core/src/backend/mod.rs:61-63]().
- **CreateFork**: A configuration struct used to initialize a new fork, containing the URL, block number, and optional environment overrides [crates/evm/core/src/backend/mod.rs:131-135]().

**Sources:** [crates/evm/core/src/backend/mod.rs:7-10](), [crates/evm/core/src/backend/mod.rs:59-65]()

## Database Abstractions

The system uses a layered database approach to ensure performance and data consistency.

### ForkedDatabase and CacheDB

The system uses `revm::CacheDB` to store modifications locally while delegating misses to a `SharedBackend`.

| Component | Role |
|-----------|------|
| `ForkDB` | A `CacheDB` wrapping a `SharedBackend` [crates/evm/core/src/backend/mod.rs:57-57](). |
| `SharedBackend` | A thread-safe wrapper around the `BlockchainDb` that allows multiple EVM instances to share the same remote data cache [crates/evm/core/src/backend/mod.rs:24-24](). |
| `BlockchainDb` | Manages the actual caching logic and interaction with the remote provider [crates/evm/core/src/backend/mod.rs:24-24](). |

**Sources:** [crates/evm/core/src/backend/mod.rs:24-24](), [crates/evm/core/src/backend/mod.rs:54-58]()

### DatabaseExt Trait

The `DatabaseExt` trait extends the standard `revm::Database` with fork-management APIs. This allows the `Executor` and `Cheatcodes` to manipulate forks programmatically.

Key functions in `DatabaseExt`:
- `create_fork(fork: CreateFork)`: Initializes a new fork but does not select it [crates/evm/core/src/backend/mod.rs:159-159]().
- `select_fork(id: LocalForkId, ...)`: Switches the current execution context to use the specified fork, updating the `EvmEnv`, `TxEnv`, and `JournaledState` [crates/evm/core/src/backend/mod.rs:177-183]().
- `roll_fork(id: Option<LocalForkId>, block_number: U256, ...)`: Updates the fork to a different block height [crates/evm/core/src/backend/mod.rs:191-196]().
- `active_fork_id()`: Returns the identifier of the currently active fork [crates/evm/core/src/backend/mod.rs:215-215]().

**Sources:** [crates/evm/core/src/backend/mod.rs:83-215]()

## Forking Data Flow

When the EVM requests data (e.g., `SLOAD`) that is not present in the local state:

```mermaid
sequenceDiagram
    participant EVM as REVM Interpreter
    participant CDB as ForkDB (CacheDB)
    participant SB as SharedBackend
    participant BDB as BlockchainDb
    participant RP as Remote Provider

    EVM->>CDB: SLOAD (address, slot)
    CDB->>SB: DatabaseRef::storage_ref(address, slot)
    SB->>BDB: get_storage(address, slot)
    Note over BDB: Check Disk Cache
    BDB->>RP: eth_getStorageAt
    RP-->>BDB: value
    BDB-->>SB: value
    SB-->>CDB: value
    CDB-->>EVM: value
```

**Sources:** [crates/evm/core/src/backend/mod.rs:54-58](), [crates/evm/core/src/opts.rs:121-131]()

## Cheatcode Integration

The `Cheatcodes` inspector interacts with the forking system via the `Vm` interface. This allows Solidity tests to perform complex multi-chain simulations.

- `vm.createFork(string url)`: Dispatched via `Cheatcode::apply` to the underlying backend's `create_fork` [crates/cheatcodes/src/inspector.rs:84-92]().
- `vm.selectFork(uint256 forkId)`: Executes `DatabaseExt::select_fork` to swap the remote state and update environment [crates/evm/core/src/backend/mod.rs:177-183]().
- `vm.rollFork(uint256 blockNumber)`: Executes `DatabaseExt::roll_fork` to update the pinned block of a fork [crates/evm/core/src/backend/mod.rs:191-196]().
- `vm.makePersistent(address account)`: Marks an account as persistent so its state is carried over when switching forks [crates/evm/core/src/backend/mod.rs:68-70]().

**Sources:** [crates/cheatcodes/src/inspector.rs:84-110](), [crates/evm/core/src/backend/mod.rs:127-183](), [crates/cheatcodes/spec/src/vm.rs:201-204]()

## Configuration Parameters

Forking behavior is tuned via `EvmOpts`:

| Parameter | Description |
|-----------|-------------|
| `fork_url` | The RPC endpoint to fork from [crates/evm/core/src/opts.rs:29-30](). |
| `fork_block_number` | The block height at which to pin the fork [crates/evm/core/src/opts.rs:32-33](). |
| `fork_retries` | The number of retries for RPC requests [crates/evm/core/src/opts.rs:35-36](). |
| `no_storage_caching` | Disables storage caching entirely [crates/evm/core/src/opts.rs:52-53](). |
| `compute_units_per_second` | Available CUPS for rate limiting [crates/evm/core/src/opts.rs:44-47](). |

**Sources:** [crates/evm/core/src/opts.rs:23-89]()

---

# Page: Inspector System

# Inspector System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/anvil/src/eth/backend/mem/inspector.rs](crates/anvil/src/eth/backend/mem/inspector.rs)
- [crates/anvil/src/logging.rs](crates/anvil/src/logging.rs)
- [crates/cheatcodes/Cargo.toml](crates/cheatcodes/Cargo.toml)
- [crates/cheatcodes/assets/cheatcodes.json](crates/cheatcodes/assets/cheatcodes.json)
- [crates/cheatcodes/assets/cheatcodes.schema.json](crates/cheatcodes/assets/cheatcodes.schema.json)
- [crates/cheatcodes/spec/src/cheatcode.rs](crates/cheatcodes/spec/src/cheatcode.rs)
- [crates/cheatcodes/spec/src/vm.rs](crates/cheatcodes/spec/src/vm.rs)
- [crates/cheatcodes/src/crypto.rs](crates/cheatcodes/src/crypto.rs)
- [crates/cheatcodes/src/evm.rs](crates/cheatcodes/src/evm.rs)
- [crates/cheatcodes/src/evm/mock.rs](crates/cheatcodes/src/evm/mock.rs)
- [crates/cheatcodes/src/evm/prank.rs](crates/cheatcodes/src/evm/prank.rs)
- [crates/cheatcodes/src/fs.rs](crates/cheatcodes/src/fs.rs)
- [crates/cheatcodes/src/inspector.rs](crates/cheatcodes/src/inspector.rs)
- [crates/cheatcodes/src/script.rs](crates/cheatcodes/src/script.rs)
- [crates/cheatcodes/src/utils.rs](crates/cheatcodes/src/utils.rs)
- [crates/evm/core/src/backend/cow.rs](crates/evm/core/src/backend/cow.rs)
- [crates/evm/core/src/backend/mod.rs](crates/evm/core/src/backend/mod.rs)
- [crates/evm/core/src/backend/snapshot.rs](crates/evm/core/src/backend/snapshot.rs)
- [crates/evm/core/src/fork/database.rs](crates/evm/core/src/fork/database.rs)
- [crates/evm/evm/src/inspectors/chisel_state.rs](crates/evm/evm/src/inspectors/chisel_state.rs)
- [crates/evm/evm/src/inspectors/edge_cov.rs](crates/evm/evm/src/inspectors/edge_cov.rs)
- [crates/evm/evm/src/inspectors/logs.rs](crates/evm/evm/src/inspectors/logs.rs)
- [crates/evm/evm/src/inspectors/mod.rs](crates/evm/evm/src/inspectors/mod.rs)
- [crates/evm/evm/src/inspectors/stack.rs](crates/evm/evm/src/inspectors/stack.rs)
- [testdata/utils/Vm.sol](testdata/utils/Vm.sol)

</details>



The Inspector System provides an instrumentation layer for observing and modifying EVM execution in Foundry. Built on REVM's `Inspector` trait, it enables cheatcodes, tracing, coverage collection, and other testing features through composable inspector implementations.

## Architecture Overview

The inspector system is structured around `InspectorStack`, which composes multiple inspector implementations and dispatches lifecycle hooks to them during EVM execution. The core trait is `revm::Inspector`, which defines hooks called at key points in EVM execution (call start/end, instruction execution, etc.).

Sources: [crates/evm/evm/src/inspectors/stack.rs:27-41](), [crates/cheatcodes/src/inspector.rs:53-65]()

### InspectorStack Composition

The `InspectorStack` acts as a container for various specialized inspectors. It is typically constructed using the `InspectorStackBuilder`, which allows conditional enabling of features like fuzzed execution, tracing, or coverage collection.

Title: InspectorStack Component Hierarchy
```mermaid
graph TB
    subgraph "InspectorStack"
        Stack["InspectorStack"]
        Inner["InspectorStackInner"]
        Cheats["cheatcodes: Option<Cheatcodes>"]
    end
    
    subgraph "InspectorStackInner Fields"
        Tracer["tracer: Option<TracingInspector>"]
        LogColl["log_collector: Option<LogCollector>"]
        LineCov["line_coverage: Option<LineCoverageCollector>"]
        EdgeCov["edge_coverage: Option<EdgeCovInspector>"]
        Fuzz["fuzzer: Option<Fuzzer>"]
        Chisel["chisel_state: Option<usize>"]
        Printer["printer: Option<CustomPrintTracer>"]
        ScriptExec["script_execution_inspector: Option<ScriptExecutionInspector>"]
        RevertDiag["revert_diag: Option<RevertDiagnostic>"]
        Isolation["enable_isolation: bool"]
    end
    
    Stack --> Cheats
    Stack --> Inner
    Inner --> Tracer
    Inner --> LogColl
    Inner --> LineCov
    Inner --> EdgeCov
    Inner --> Fuzz
    Inner --> Chisel
    Inner --> Printer
    Inner --> ScriptExec
    Inner --> RevertDiag
    Inner --> Isolation
```

Sources: [crates/evm/evm/src/inspectors/stack.rs:49-89](), [crates/evm/evm/src/inspectors/stack.rs:214-239]()

## Inspector Lifecycle Hooks

The `revm::Inspector` trait defines hooks called during EVM execution. `InspectorStack` implements these hooks and dispatches them to all active inspectors using the `call_inspectors!` macro.

### Core Inspector Trait Hooks

Title: Hook Dispatch Mechanism
```mermaid
graph TD
    subgraph "Inspector Lifecycle"
        Init["initialize_interp()"]
        Step["step()"]
        StepEnd["step_end()"]
        CallStart["call()"]
        CallEnd["call_end()"]
        CreateStart["create()"]
        CreateEnd["create_end()"]
        SelfDestruct["selfdestruct()"]
        Log["log()"]
    end
    
    subgraph "Hook Dispatch Pattern"
        Stack["InspectorStack"]
        Macro["call_inspectors! macro"]
        Inspector1["Cheatcodes"]
        Inspector2["TracingInspector"]
        InspectorN["Fuzzer"]
    end
    
    Init --> Stack
    Step --> Stack
    StepEnd --> Stack
    CallStart --> Stack
    CallEnd --> Stack
    CreateStart --> Stack
    CreateEnd --> Stack
    SelfDestruct --> Stack
    Log --> Stack
    
    Stack --> Macro
    Macro --> Inspector1
    Macro --> Inspector2
    Macro --> InspectorN
```

Sources: [crates/evm/evm/src/inspectors/stack.rs:400-649](), [crates/anvil/src/eth/backend/mem/inspector.rs:161-205]()

### Hook Call Pattern

If any inspector returns `Some(outcome)` (e.g., `CallOutcome` or `CreateOutcome`), execution for that frame is intercepted, and remaining inspectors in the stack are typically bypassed for that specific hook. This is crucial for cheatcodes like `vm.mockCall` which must override the standard EVM call logic by returning a pre-determined `CallOutcome`.

Sources: [crates/evm/evm/src/inspectors/stack.rs:468-510](), [crates/cheatcodes/src/inspector.rs:576-606]()

## Cheatcodes Inspector

`Cheatcodes` is the primary inspector for test manipulation. It intercepts calls to `CHEATCODE_ADDRESS` (`0x7109709ECfa91a80626fF3989D68f67F5b1DD12D`) and executes corresponding logic via the `Cheatcode` trait's `apply` methods.

### Cheatcode State Management

The `Cheatcodes` struct maintains the state of all active environmental overrides, such as pranks, mocked calls, and recorded logs.

Title: Cheatcodes Internal State Mapping
```mermaid
graph TB
    subgraph "Cheatcodes Entity"
        Config["config: Arc<CheatsConfig>"]
        Pranks["pranks: HashMap<Address, Prank>"]
        ExpectedRevert["expected_revert: Option<ExpectedRevert>"]
        MockedCalls["mocked_calls: HashMap<Address, MockCallReturnData>"]
        Accesses["accesses: Option<RecordAccess>"]
        RecordedLogs["recorded_logs: Option<Vec<Log>>"]
    end
    
    subgraph "State Records"
        Prank["Prank { caller, origin, ... }"]
        RecordAccess["RecordAccess { reads, writes }"]
    end
    
    Pranks --> Prank
    Accesses --> RecordAccess
```

Sources: [crates/cheatcodes/src/inspector.rs:371-515](), [crates/cheatcodes/src/evm.rs:76-82]()

### Cheatcode Dispatch Process

When a call is made to the cheatcode address, the `InspectorStack` passes the call to the `Cheatcodes` inspector, which decodes the Solidity function selector and dispatches to the internal implementation using `CheatsCtxt`.

Sources: [crates/cheatcodes/src/inspector.rs:576-606](), [crates/cheatcodes/src/lib.rs:104-113]()

## CheatcodesExecutor Trait

The `CheatcodesExecutor` trait bridges the `foundry-cheatcodes` crate with the EVM runner. It allows cheatcodes to perform "nested" EVM operations, such as replaying a transaction on a database or executing a sub-call during `vm.broadcast()`.

Title: CheatcodesExecutor Bridge
```mermaid
graph LR
    subgraph "Executor Interface"
        Trait["CheatcodesExecutor"]
        WithNested["with_nested_evm()"]
        TransactDB["transact_on_db()"]
    end
    
    subgraph "Implementations"
        Stack["InspectorStack (foundry-evm)"]
        Transparent["TransparentCheatcodesExecutor"]
    end
    
    Trait --- WithNested
    Trait --- TransactDB
    WithNested -.-> Stack
    WithNested -.-> Transparent
```

Sources: [crates/cheatcodes/src/inspector.rs:83-136](), [crates/evm/evm/src/inspectors/stack.rs:349-357]()

## Tracing Inspector

`TracingInspector` (from `foundry-evm-traces`) records the call tree and individual opcode steps. It is responsible for generating the visual traces seen in `forge test -vvv`.

- **CallTraceArena**: A tree structure storing `CallTraceNode` entities. [crates/evm/evm/src/inspectors/stack.rs:26]()
- **TracingInspectorConfig**: Controls whether to record individual steps, logs, or state diffs. [crates/anvil/src/eth/backend/mem/inspector.rs:64-68]()
- **Anvil Integration**: Anvil uses `AnvilInspector` to wrap `TracingInspector` for RPC-level tracing and console log collection. [crates/anvil/src/eth/backend/mem/inspector.rs:27-35]()

## Coverage Collection

Coverage is handled by two distinct inspectors:
1. **LineCoverageCollector**: Records hits for specific source code lines by tracking the Program Counter (PC) and mapping it back to source items. [crates/evm/evm/src/inspectors/stack.rs:73-74]()
2. **EdgeCovInspector**: Tracks edge transitions in the control flow graph for advanced coverage analysis. [crates/evm/evm/src/inspectors/stack.rs:2-3]()

## InspectorExt and Backend Bridge

Foundry uses the `InspectorExt` trait to extend the base REVM inspector with Foundry-specific capabilities, such as interacting with the `DatabaseExt` backend for state snapshots and fork management.

- **InspectorExt**: Defines methods for `console.log` and `create2_deployer` configuration. [crates/evm/core/src/lib.rs:57-80]()
- **DatabaseExt**: An extension trait for the REVM Database that adds support for snapshots, forking, and persistent accounts. [crates/evm/core/src/backend/mod.rs:83-117]()

Title: EVM Stack Connectivity
```mermaid
graph TD
    subgraph "Foundry EVM Stack"
        EVM["FoundryEvm"]
        IStack["InspectorStack"]
        DB["DatabaseExt (Backend)"]
    end
    
    EVM --> IStack
    EVM --> DB
    IStack -- "Uses for vm.roll/warp via ecx.db()" --> DB
```

Sources: [crates/evm/core/src/backend/mod.rs:83-117](), [crates/cheatcodes/src/evm/fork.rs:18-27]()

## Call Isolation

When `enable_isolation` is set, the `InspectorStack` ensures that top-level calls are treated as distinct transactions. This is achieved by the `CheatcodesExecutor` marking the context as "inner" via `set_in_inner_context` to prevent redundant transaction processing logic during nested execution.

Sources: [crates/evm/evm/src/inspectors/stack.rs:79-82](), [crates/cheatcodes/src/inspector.rs:135-136]()

---

# Page: Transaction Processing

# Transaction Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/anvil/src/eth/miner.rs](crates/anvil/src/eth/miner.rs)
- [crates/anvil/src/eth/pool/mod.rs](crates/anvil/src/eth/pool/mod.rs)
- [crates/anvil/src/eth/pool/transactions.rs](crates/anvil/src/eth/pool/transactions.rs)
- [crates/anvil/src/service.rs](crates/anvil/src/service.rs)
- [crates/cast/src/cmd/batch_mktx.rs](crates/cast/src/cmd/batch_mktx.rs)
- [crates/cast/src/cmd/batch_send.rs](crates/cast/src/cmd/batch_send.rs)
- [crates/cast/src/cmd/erc20.rs](crates/cast/src/cmd/erc20.rs)
- [crates/cast/src/cmd/keychain.rs](crates/cast/src/cmd/keychain.rs)
- [crates/cast/src/cmd/mktx.rs](crates/cast/src/cmd/mktx.rs)
- [crates/cast/src/cmd/send.rs](crates/cast/src/cmd/send.rs)
- [crates/cast/src/cmd/tip20/mine.rs](crates/cast/src/cmd/tip20/mine.rs)
- [crates/cast/src/cmd/tip20/mod.rs](crates/cast/src/cmd/tip20/mod.rs)
- [crates/cast/src/cmd/vaddr/create.rs](crates/cast/src/cmd/vaddr/create.rs)
- [crates/cast/src/tx.rs](crates/cast/src/tx.rs)
- [crates/cli/src/opts/tempo.rs](crates/cli/src/opts/tempo.rs)
- [crates/common/src/tempo/mod.rs](crates/common/src/tempo/mod.rs)
- [crates/common/src/tempo/tests.rs](crates/common/src/tempo/tests.rs)
- [crates/forge/src/cmd/create.rs](crates/forge/src/cmd/create.rs)
- [crates/forge/tests/cli/create.rs](crates/forge/tests/cli/create.rs)
- [crates/primitives/Cargo.toml](crates/primitives/Cargo.toml)
- [crates/primitives/src/network/mod.rs](crates/primitives/src/network/mod.rs)
- [crates/primitives/src/network/receipt.rs](crates/primitives/src/network/receipt.rs)
- [crates/primitives/src/transaction/envelope.rs](crates/primitives/src/transaction/envelope.rs)
- [crates/primitives/src/transaction/mod.rs](crates/primitives/src/transaction/mod.rs)
- [crates/primitives/src/transaction/receipt.rs](crates/primitives/src/transaction/receipt.rs)
- [crates/primitives/src/transaction/request.rs](crates/primitives/src/transaction/request.rs)

</details>



This page documents how transactions are constructed, signed, submitted, and executed in Foundry. It covers two distinct subsystems: the **Cast** toolchain (which builds and broadcasts transactions to any JSON-RPC endpoint) and the **Anvil** local node (which pools, mines, and executes transactions against its in-memory EVM).

---

## Cast: Transaction Construction

### CastTxBuilder

`CastTxBuilder` in [crates/cast/src/tx.rs:132-132]() is the central entry point for all transaction construction in Cast. It wraps a `TransactionRequest`, an RPC provider, and a set of `TransactionOpts`/`EthereumOpts` to progressively fill transaction fields.

`TransactionOpts` carries the user-facing flags:

| Field | Description |
|---|---|
| `value` | ETH value to send (parsed as ether) |
| `gas_limit` | Explicit gas limit override [crates/cast/src/tx.rs:66-66]() |
| `gas_price` | Gas price for legacy transactions, or max fee per gas for EIP-1559 [crates/cast/src/tx.rs:68-70]() |
| `priority_gas_price` | Max priority fee per gas for EIP-1559 transactions [crates/cast/src/tx.rs:72-74]() |
| `nonce` | Explicit nonce override [crates/cast/src/tx.rs:77-78]() |

**Transaction Type Selection**

Foundry supports a wide range of transaction envelopes, encapsulated in the `FoundryTxEnvelope` enum [crates/primitives/src/transaction/envelope.rs:31-70](). The type is determined automatically based on provided arguments:

| Type | EIP | When Used |
|---|---|---|
| Legacy (`0x00`) | pre-1559 | Network does not support EIP-1559 or `--legacy` flag is set. |
| EIP-2930 (`0x01`) | Access List | Legacy + non-empty access list. |
| EIP-1559 (`0x02`) | Dynamic Fee | Default on post-London networks. |
| EIP-4844 (`0x03`) | Blob | When blob data is provided via `--path` [crates/cast/src/cmd/send.rs:153-153](). |
| EIP-7702 (`0x04`) | Auth List | When EIP-7702 authorization list is provided [crates/cast/src/cmd/send.rs:167-171](). |
| Tempo (`0x76`) | AA | When Tempo session or fee token is provided [crates/cast/src/cmd/send.rs:107-118](). |

Sources: [crates/cast/src/tx.rs:63-107](), [crates/cast/src/cmd/send.rs:104-183](), [crates/primitives/src/transaction/envelope.rs:31-70]()

---

**Cast Transaction Construction — Code Entity Map**

```mermaid
flowchart TD
    CLI["cast send / cast mktx"]
    SendTxArgs["SendTxArgs / MakeTxArgs\n(clap::Parser)"]
    TransactionOpts["TransactionOpts\n(gas,value,nonce)"]
    CastTxBuilder["CastTxBuilder\n(crates/cast/src/tx.rs)"]
    SenderKind["SenderKind enum\n(Address, Signer, OwnedSigner)"]
    FoundryTxReq["FoundryTransactionBuilder trait\n(Ethereum, TempoNetwork)"]
    CastTxSender["CastTxSender"]
    Provider["alloy_provider::Provider"]
    Receipt["TransactionReceiptWithRevertReason"]

    CLI --> SendTxArgs
    SendTxArgs --> CastTxBuilder
    SendTxArgs --> TransactionOpts
    TransactionOpts --> CastTxBuilder
    CastTxBuilder --> SenderKind
    CastTxBuilder --> FoundryTxReq
    FoundryTxReq --> CastTxSender
    CastTxSender --> Provider
    Provider --> Receipt
```

Sources: [crates/cast/src/tx.rs:109-155](), [crates/cast/src/cmd/send.rs:37-130](), [crates/cast/src/cmd/mktx.rs:27-70]()

---

### SenderKind and Wallet Resolution

`SenderKind` is an enum in [crates/cast/src/tx.rs:110-118]() used to abstract over different sender identities:

- **`Address(Address)`**: An address without a signer. Used for read-only calls and transactions sent through unlocked accounts [crates/cast/src/tx.rs:111-113]().
- **`Signer(&'a WalletSigner)`**: A reference to a `WalletSigner` [crates/cast/src/tx.rs:115-115]().
- **`OwnedSigner(Box<WalletSigner>)`**: An owned signer [crates/cast/src/tx.rs:117-117]().

`SenderKind` is resolved via `from_wallet_opts` [crates/cast/src/tx.rs:137-145](). If a signer is configured in `WalletOpts`, it is returned as `OwnedSigner`. Otherwise, if a `from` address is specified, it returns `Address(from)`.

Foundry performs a safety check via `validate_from_address` to ensure that a CLI-specified `--from` address matches the address derived from a hardware wallet's HD path [crates/cast/src/tx.rs:176-192]().

Sources: [crates/cast/src/tx.rs:110-155](), [crates/cast/src/tx.rs:176-192]()

---

### CastTxSender and Submission

`CastTxSender` ([crates/cast/src/tx.rs:212-215]()) manages the submission and polling lifecycle:

1. **Gas Estimation**: If not provided, gas is estimated via the provider.
2. **Fee Filling**: For EIP-1559 or Legacy, fees are filled using `fill_transaction_gas_fees` [crates/cast/src/tx.rs:6-6]().
3. **Signing**: The transaction is signed using the resolved `WalletSigner` within an `EthereumWallet` [crates/cast/src/cmd/send.rs:205-215]().
4. **Broadcast**: The signed envelope is sent to the network.
5. **Receipt Handling**: Based on `SendTxOpts`, Cast either exits immediately (`--async`), uses synchronous submission (`--sync`), or polls for a receipt with a specific number of `confirmations` [crates/cast/src/tx.rs:29-58]().

Sources: [crates/cast/src/tx.rs:29-58](), [crates/cast/src/cmd/send.rs:104-215]()

---

## Anvil: Transaction Processing Pipeline

Anvil processes transactions through a multi-layered pipeline driven by its backend and mining services.

**Anvil Transaction Pipeline — Code Entity Map**

```mermaid
flowchart TD
    RPC["JSON-RPC Request\n(eth_sendTransaction)"]
    EthApi["EthApi Dispatcher\n(crates/anvil/src/eth/api.rs)"]
    Pool["Pool\n(crates/anvil/src/eth/pool/mod.rs)"]
    PoolTx["PoolTransaction\n(crates/anvil/src/eth/pool/transactions.rs)"]
    Miner["Miner\n(crates/anvil/src/eth/miner.rs)"]
    TxExecutor["TransactionExecutor\n(crates/anvil/src/eth/backend/executor.rs)"]
    Backend["Backend\n(crates/anvil/src/eth/backend/mod.rs)"]

    RPC --> EthApi
    EthApi --> Pool
    Pool --> PoolTx
    PoolTx --> Miner
    Miner --> TxExecutor
    TxExecutor --> Backend
```

Sources: [crates/anvil/src/eth/pool/mod.rs:50-55](), [crates/anvil/src/eth/pool/transactions.rs:79-89]()

---

### Transaction Pool and Ordering

The `Pool` manages pending transactions using `PoolTransaction` wrappers [crates/anvil/src/eth/pool/transactions.rs:79-89](). It tracks:
- **Markers**: `requires` and `provides` markers (nonce + sender) to ensure transactions are executed in the correct order. `to_marker` creates this unique identifier [crates/anvil/src/eth/pool/transactions.rs:25-30]().
- **Priority**: Determined by `TransactionOrder` [crates/anvil/src/eth/pool/transactions.rs:35-45]().

`TransactionOrder` modes:
- **`Fees` (Default)**: Prioritizes transactions based on the fees paid to the miner (`max_fee_per_gas`) [crates/anvil/src/eth/pool/transactions.rs:52-52]().
- **`Fifo`**: Transactions are sorted in the order they arrive [crates/anvil/src/eth/pool/transactions.rs:51-51]().

Sources: [crates/anvil/src/eth/pool/transactions.rs:1-152](), [crates/anvil/src/eth/pool/mod.rs:1-45]()

---

### Tempo Network Extensions

Foundry provides deep integration for the Tempo network, which introduces Account Abstraction (AA) and sponsored transactions.

- **Fee Token Resolution**: `resolve_and_set_fee_token` automatically detects the required TIP-20 fee token by inspecting call targets (e.g., `transfer` calls to known tokens) or querying the `FeeManager` precompile [crates/common/src/tempo/mod.rs:77-120]().
- **Sponsorship**: Users can specify a sponsor via `--tempo.sponsor`. The `CastTxBuilder` then computes a `fee_payer_signature_hash` for the sponsor to sign [crates/cast/src/cmd/mktx.rs:162-164]().
- **Parallelizable Nonces**: Tempo transactions (type `0x76`) support 2D nonces. Users can specify a `nonce_key` or a named `lane` which is resolved via `tempo.lanes.toml` [crates/cli/src/opts/tempo.rs:56-80]().

Sources: [crates/common/src/tempo/mod.rs:77-120](), [crates/cast/src/cmd/mktx.rs:147-167](), [crates/cli/src/opts/tempo.rs:26-172]()

---

# Page: Custom Networks & Hardforks

# Custom Networks & Hardforks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/anvil/src/eth/backend/tempo.rs](crates/anvil/src/eth/backend/tempo.rs)
- [crates/anvil/tests/it/tempo.rs](crates/anvil/tests/it/tempo.rs)
- [crates/cast/src/cmd/mod.rs](crates/cast/src/cmd/mod.rs)
- [crates/cast/src/cmd/receive_policy.rs](crates/cast/src/cmd/receive_policy.rs)
- [crates/cast/src/cmd/tip20/create.rs](crates/cast/src/cmd/tip20/create.rs)
- [crates/cast/src/cmd/tip20/logo.rs](crates/cast/src/cmd/tip20/logo.rs)
- [crates/cast/src/cmd/tip403.rs](crates/cast/src/cmd/tip403.rs)
- [crates/cast/src/tempo.rs](crates/cast/src/tempo.rs)
- [crates/cast/tests/cli/tempo.rs](crates/cast/tests/cli/tempo.rs)
- [crates/cheatcodes/src/tempo.rs](crates/cheatcodes/src/tempo.rs)
- [crates/evm/core/src/bytecode.rs](crates/evm/core/src/bytecode.rs)
- [crates/evm/core/src/evm/eth.rs](crates/evm/core/src/evm/eth.rs)
- [crates/evm/core/src/evm/mod.rs](crates/evm/core/src/evm/mod.rs)
- [crates/evm/core/src/evm/op.rs](crates/evm/core/src/evm/op.rs)
- [crates/evm/core/src/evm/tempo.rs](crates/evm/core/src/evm/tempo.rs)
- [crates/evm/core/src/tempo.rs](crates/evm/core/src/tempo.rs)
- [crates/evm/hardforks/Cargo.toml](crates/evm/hardforks/Cargo.toml)
- [crates/evm/hardforks/src/lib.rs](crates/evm/hardforks/src/lib.rs)
- [crates/evm/networks/Cargo.toml](crates/evm/networks/Cargo.toml)
- [crates/evm/networks/src/lib.rs](crates/evm/networks/src/lib.rs)
- [crates/forge/tests/cli/test_cmd/spec.rs](crates/forge/tests/cli/test_cmd/spec.rs)
- [crates/forge/tests/fixtures/TempoImplicitApproval.t.sol](crates/forge/tests/fixtures/TempoImplicitApproval.t.sol)
- [crates/primitives/Cargo.toml](crates/primitives/Cargo.toml)
- [crates/primitives/src/network/mod.rs](crates/primitives/src/network/mod.rs)
- [crates/primitives/src/network/receipt.rs](crates/primitives/src/network/receipt.rs)
- [crates/primitives/src/transaction/envelope.rs](crates/primitives/src/transaction/envelope.rs)
- [crates/primitives/src/transaction/mod.rs](crates/primitives/src/transaction/mod.rs)
- [crates/primitives/src/transaction/receipt.rs](crates/primitives/src/transaction/receipt.rs)
- [crates/primitives/src/transaction/request.rs](crates/primitives/src/transaction/request.rs)

</details>



Foundry provides an extensible architecture for supporting non-standard Ethereum networks and their specific hardfork schedules. This is achieved through a unified hardfork abstraction, network-specific EVM factories, and configuration structures that enable custom precompiles and transaction types.

## FoundryHardfork

The `FoundryHardfork` enum is the central abstraction for EVM compatibility across different network families. It wraps network-specific hardfork definitions and provides mapping to `revm` `SpecId` [crates/evm/hardforks/src/lib.rs:26-31]().

### Hardfork Hierarchies
Foundry categorizes hardforks into three primary namespaces:
1.  **Ethereum**: Standard Ethereum Mainnet hardforks (Frontier through Prague) [crates/evm/hardforks/src/lib.rs:210-230]().
2.  **Optimism**: OP Stack specific hardforks (Bedrock, Canyon, Ecotone, Fjord) [crates/evm/hardforks/src/lib.rs:15-21]().
3.  **Tempo**: A custom Layer-2 network family with unique activation timestamps [crates/evm/hardforks/src/lib.rs:22-30]().

### Auto-Detection Logic
Foundry can automatically resolve the active hardfork based on the `chain_id` and the block `timestamp` [crates/evm/hardforks/src/lib.rs:128-139](). This is used extensively in `anvil` and `forge` when forking from a remote RPC to ensure the local EVM environment matches the source network's rules.

## Network Configuration & Variants

The `NetworkConfigs` struct manages the activation of network-specific features within the tools. It supports a `NetworkVariant` enum to toggle between execution environments [crates/evm/networks/src/lib.rs:104-110]().

| Network Variant | Description | Key Features |
| :--- | :--- | :--- |
| `Ethereum` | Standard EVM | Default behavior, EIP-1559, EIP-4844 support. |
| `Optimism` | OP Stack | L1 fee calculation, deposit transactions [crates/primitives/src/transaction/envelope.rs:55-60](). |
| `Tempo` | Tempo L2 | Native Account Abstraction, TIP-20 fee tokens, custom precompiles [crates/evm/networks/src/lib.rs:32-46](). |
| `Celo` | Celo Network | Celo-specific transfer precompiles [crates/evm/networks/src/lib.rs:5-7](). |

### Custom Precompile Injection
Network variants inject their specific precompiles into the EVM's `PrecompilesMap`. For example, Tempo activates a suite of precompiles (Nonce, StablecoinDex, FeeManager) based on the specific `TempoHardfork` active [crates/evm/networks/src/lib.rs:66-86]().

Sources: [crates/evm/networks/src/lib.rs:158-186](), [crates/evm/networks/src/lib.rs:32-46]().

## EVM Factory Architecture

Foundry uses the `FoundryEvmFactory` trait to create network-aware EVM instances. This allows the tools to swap the entire execution logic (including transaction validation and gas calculation) based on the target network.

### Implementation Flow: Tempo Example
The `TempoEvmFactory` handles the initialization of the Tempo execution environment [crates/evm/core/src/evm/tempo.rs:80-85]().

Title: Tempo EVM Initialization Data Flow
```mermaid
graph TD
    A["FoundryEvmFactory::create_foundry_evm_with_inspector"] --> B["TempoEvmFactory"]
    B --> C["Set Tempo Gas Params"]
    B --> D["Inject Tempo Precompiles"]
    D --> E["initialize_tempo_evm"]
    E --> F{Is Forked?}
    F -- "Yes" --> G["Warm up precompile accounts with sentinel bytecode"]
    F -- "No" --> H["initialize_tempo_test_genesis_inner"]
    H --> I["Deploy TIP-20 Tokens & Standard Contracts"]
```
Sources: [crates/evm/core/src/evm/tempo.rs:86-115](), [crates/evm/core/src/evm/tempo.rs:44-78]().

## Custom Transaction Envelopes

To support non-standard transaction types (like Optimism Deposits or Tempo AA transactions), Foundry uses the `FoundryTxEnvelope` enum [crates/primitives/src/transaction/envelope.rs:31-70]().

### Transaction Flow
1.  **Request Construction**: `FoundryTransactionRequest` acts as a union of `TransactionRequest` (Eth), `Op` (Optimism), and `TempoTransactionRequest` [crates/primitives/src/transaction/request.rs:34-39]().
2.  **Type Resolution**: The request is converted into a `FoundryTypedTx` based on the presence of specific fields like `feeToken` or `sourceHash` [crates/primitives/src/transaction/request.rs:25-31]().
3.  **Execution**: The `FoundryEvmFactory` consumes the typed transaction. For instance, `TempoRevmEvm` implements `NestedEvm` to handle `TempoTxEnv` specifically [crates/evm/core/src/evm/tempo.rs:147-153]().

Title: Transaction Type Resolution
```mermaid
graph LR
    subgraph "Request Space"
        TR["TransactionRequest"]
        TTR["TempoTransactionRequest"]
    end

    subgraph "Logic Space"
        P["preferred_type()"]
    end

    subgraph "Entity Space"
        FTT["FoundryTxType"]
        FTE["FoundryTxEnvelope"]
    end

    TR --> P
    TTR --> P
    P --> FTT
    FTT -- "0x76" --> FTE["FoundryTxEnvelope::Tempo"]
    FTT -- "0x7E" --> FTE["FoundryTxEnvelope::Deposit"]
```
Sources: [crates/primitives/src/transaction/request.rs:77-88](), [crates/primitives/src/transaction/envelope.rs:31-70]().

## Integration in Tools

### Anvil
Anvil supports custom networks via the `--network` or `--chain-id` flags. When in Tempo mode, it uses `initialize_tempo_genesis` to set up the state with native fee tokens (e.g., `PathUSD`) and pre-deployed standard contracts like `Multicall3` and `Permit2` [crates/evm/core/src/tempo.rs:181-193]().

### Forge
Forge tests can be run against specific hardforks using the `--hardfork` flag. In Tempo mode, forge automatically warms up precompile addresses with "sentinel" bytecode (`0xef`) to ensure they are recognized as system contracts during execution [crates/evm/core/src/evm/tempo.rs:125]().

### Cast
Cast subcommands like `cast send` and `cast call` utilize `FoundryTransactionRequest` to transparently handle network-specific fields. Subcommands under `cast tempo` and `cast tip20` provide direct access to custom network features [crates/cast/src/cmd/mod.rs:33-35]().

Sources: [crates/anvil/tests/it/tempo.rs:88-104](), [crates/evm/core/src/evm/tempo.rs:44-78](), [crates/cast/src/cmd/receive_policy.rs:32-112]().

---

# Page: Development & Contribution

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/BUG-FORM.yml](.github/ISSUE_TEMPLATE/BUG-FORM.yml)
- [.github/ISSUE_TEMPLATE/FEATURE-FORM.yml](.github/ISSUE_TEMPLATE/FEATURE-FORM.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/changelog.json](.github/changelog.json)
- [.github/scripts/create-tag.js](.github/scripts/create-tag.js)
- [.github/scripts/shellcheck.sh](.github/scripts/shellcheck.sh)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/crate-checks.yml](.github/workflows/crate-checks.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale-prs.yml](.github/workflows/stale-prs.yml)
- [.github/workflows/test-flaky.yml](.github/workflows/test-flaky.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [deny.toml](deny.toml)
- [foundryup/README.md](foundryup/README.md)
- [foundryup/foundryup](foundryup/foundryup)
- [foundryup/install](foundryup/install)
- [foundryup/test.sh](foundryup/test.sh)

</details>



This page provides an overview of Foundry's workspace structure and development workflows for contributors. Foundry is a Rust-based project built as a Cargo workspace containing multiple crates that compile into four main binaries: `forge`, `cast`, `anvil`, and `chisel`.

For detailed information about the CI/CD pipeline, multi-platform builds, and release processes, see [Building & Release Process](#5.1). For contract verification capabilities, see [Contract Verification](#5.2). For details on the Solidity linting subsystem, see [Forge Lint](#5.3).

## Workspace Structure

Foundry is organized as a Cargo workspace with the following crate hierarchy:

```mermaid
graph TB
    subgraph "User-Facing Binaries"
        ForgeBin["forge (crates/forge)"]
        CastBin["cast (crates/cast)"]
        AnvilBin["anvil (crates/anvil)"]
        ChiselBin["chisel (crates/chisel)"]
    end
    
    subgraph "Core Infrastructure"
        FoundryCli["foundry-cli"]
        FoundryCommon["foundry-common"]
        FoundryConfig["foundry-config"]
        FoundryEvm["foundry-evm"]
    end
    
    subgraph "EVM Components"
        EvmCore["foundry-evm-core"]
        EvmCoverage["foundry-evm-coverage"]
        EvmFuzz["foundry-evm-fuzz"]
        EvmTraces["foundry-evm-traces"]
    end
    
    subgraph "Testing & Scripting"
        Cheatcodes["foundry-cheatcodes"]
        CheatcodesSpec["foundry-cheatcodes-spec"]
        ForgeScript["forge-script"]
        ScriptSequence["forge-script-sequence"]
    end
    
    subgraph "Utilities"
        ForgeDoc["forge-doc"]
        ForgeFmt["forge-fmt"]
        ForgeLint["forge-lint"]
        ForgeVerify["forge-verify"]
        Debugger["foundry-debugger"]
    end
    
    subgraph "Anvil Components"
        AnvilCore["anvil-core"]
        AnvilRpc["anvil-rpc"]
        AnvilServer["anvil-server"]
    end
    
    ForgeBin --> FoundryCommon
    ForgeBin --> FoundryConfig
    ForgeBin --> FoundryEvm
    ForgeBin --> ForgeScript
    ForgeBin --> ForgeDoc
    ForgeBin --> ForgeFmt
    
    CastBin --> FoundryCommon
    CastBin --> FoundryConfig
    CastBin --> FoundryEvm
    
    AnvilBin --> AnvilCore
    AnvilBin --> AnvilRpc
    AnvilBin --> AnvilServer
    AnvilBin --> FoundryEvm
    
    ChiselBin --> FoundryCommon
    ChiselBin --> FoundryConfig
    ChiselBin --> FoundryEvm
    
    FoundryEvm --> EvmCore
    FoundryEvm --> EvmCoverage
    FoundryEvm --> EvmFuzz
    FoundryEvm --> EvmTraces
    FoundryEvm --> Cheatcodes
```

**Workspace Structure Diagram**: Foundry's crate organization showing how the four binaries depend on shared infrastructure.

The workspace members and shared metadata (version, edition, rust-version) are defined in the root `Cargo.toml`. Version information is injected into binaries during build via `crates/common/build.rs` [crates/common/build.rs:14-77]().

| Category | Crates | Purpose |
|----------|--------|---------|
| Binaries | `forge`, `cast`, `anvil`, `chisel` | User-facing CLI tools |
| Core | `foundry-cli`, `foundry-common`, `foundry-config`, `foundry-evm` | Shared infrastructure |
| EVM | `foundry-evm-core`, `foundry-evm-coverage`, `foundry-evm-fuzz`, `foundry-evm-traces` | EVM execution and analysis |
| Testing | `foundry-cheatcodes`, `foundry-cheatcodes-spec` | Test cheatcodes implementation |
| Scripting | `forge-script`, `forge-script-sequence` | Deployment scripting |
| Utilities | `forge-doc`, `forge-fmt`, `forge-lint`, `forge-verify`, `foundry-debugger` | Development tools |
| Anvil | `anvil-core`, `anvil-rpc`, `anvil-server` | Local node implementation |

Sources: [crates/common/build.rs:1-79]()

## Development Environment

### Prerequisites

Foundry requires:
- Rust toolchain (stable and nightly for specific tasks like `cargo doc` or `rustfmt`) [.github/workflows/ci.yml:107-110]()
- System dependencies for building (pkg-config, build tools, `mold` linker in CI) [.github/workflows/ci.yml:50-51]()
- Python 3.14+ for matrix generation and scripts [.github/workflows/test.yml:43-45]()
- Node.js and Bun for external integration tests [.github/workflows/test.yml:81-90]()
- Vyper 0.4.3 for specific test suites [.github/workflows/test.yml:95-97]()

### Building from Source

The build process uses `vergen` to embed git and build metadata [crates/common/build.rs:9-12](). A `Makefile` is provided for common development tasks [Makefile:1-166]().

```bash
# Build the project locally with all features
make build

# Run unit tests
make test-unit

# Run all formatters and linters
make lint
```

The repository includes a specialized benchmarking suite `foundry-bench` used to track performance across versions for key repositories like `solady` and `Uniswap/v4-core` [.github/workflows/benchmarks.yml:84-104]().

Sources: [crates/common/build.rs:9-50](), [Makefile:31-34](), [.github/workflows/benchmarks.yml:1-160]()

## Development Workflows

### Local Testing

```mermaid
graph LR
    subgraph "Test Categories"
        UnitTests["Unit tests"]
        DocTests["Doc tests"]
        IntegrationTests["Integration tests"]
        ExternalTests["External integration tests"]
    end
    
    subgraph "Test Runners"
        Nextest["cargo nextest"]
        CargoTest["cargo test --doc"]
    end
    
    subgraph "Configuration"
        MatricesPy[".github/scripts/matrices.py"]
        CiYml[".github/workflows/ci.yml"]
    end
    
    UnitTests --> Nextest
    IntegrationTests --> Nextest
    ExternalTests --> Nextest
    DocTests --> CargoTest
    
    MatricesPy --> Nextest
    CiYml --> CargoTest
```

**Test Execution Workflow**: Foundry uses `cargo nextest` for high-performance parallel test execution [.github/workflows/test.yml:124]().

Specialized test runs include:
- **Flaky Tests**: Daily runs for tests excluded from regular CI via the `flaky` profile [.github/workflows/test-flaky.yml:47-53]().
- **Documentation Tests**: Verified via `cargo test --workspace --doc` [.github/workflows/ci.yml:53]().
- **Matrix Generation**: The `matrices.py` script dynamically generates test targets for different OS/architecture combinations [.github/workflows/test.yml:53-55]().

Sources: [.github/workflows/test.yml:57-124](), [.github/workflows/test-flaky.yml:1-76](), [.github/workflows/ci.yml:38-54]()

### Code Quality Checks

The CI pipeline enforces strict quality gates in `ci.yml`:
- **Clippy**: Runs on nightly with all features enabled [.github/workflows/ci.yml:98-117]().
- **Rustfmt**: Enforces formatting using nightly `rustfmt` [.github/workflows/ci.yml:118-132]().
- **Forge Fmt**: Validates Solidity formatting using Foundry's own formatter script [.github/workflows/ci.yml:133-151]().
- **Typos**: Automated spell checking [.github/workflows/ci.yml:71-81]().
- **Shellcheck**: Validates repository scripts [.github/workflows/ci.yml:82-97]().
- **Cargo Deny**: Checks for advisory vulnerabilities and license compliance [.github/workflows/ci.yml:152-156](), [deny.toml:1-120]().

Sources: [.github/workflows/ci.yml:71-156](), [Makefile:67-107](), [deny.toml:1-120]()

## Contribution Conventions

Foundry follows specific repository conventions for issue reporting and pull requests.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'I want to report a bug or add a feature'"]
    end

    subgraph "Code Entity Space"
        BugForm[".github/ISSUE_TEMPLATE/BUG-FORM.yml"]
        FeatForm[".github/ISSUE_TEMPLATE/FEATURE-FORM.yml"]
        PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
        CodeOwners[".github/CODEOWNERS"]
    end

    UserIntent --> BugForm
    UserIntent --> FeatForm
    UserIntent --> PRTemplate
    PRTemplate --> CodeOwners
```

**Contribution Flow**: Mapping user intentions to repository management entities.

- **Issue Templates**: Contributors should use the structured Bug or Feature forms to ensure all necessary technical context is provided [.github/ISSUE_TEMPLATE/BUG-FORM.yml:1-100]().
- **Pull Requests**: The PR template requires descriptions of changes and links to related issues [.github/PULL_REQUEST_TEMPLATE.md:1-25]().
- **foundryup**: Contribution to the installation manager should be tested via `foundryup/test.sh` [.github/workflows/ci.yml:94-96]().

Sources: [.github/ISSUE_TEMPLATE/BUG-FORM.yml:1-10](), [.github/PULL_REQUEST_TEMPLATE.md:1-10](), [.github/workflows/ci.yml:94-96]()

## Continuous Integration Overview

The CI system uses a reusable `test.yml` workflow [.github/workflows/test.yml:1-124]() called by the main `ci.yml` [.github/workflows/ci.yml:20-30]().

### Security & Compliance
- **CodeQL**: Automated security analysis for the codebase [.github/workflows/ci.yml:157-184]().
- **Docker**: Images are built with multi-platform support (`linux/amd64`, `linux/arm64`) and signed via `cosign` [.github/workflows/docker-publish.yml:109-131]().
- **Provenance**: Build provenance attestations are pushed to the registry [.github/workflows/docker-publish.yml:133-139]().

### Failure Management
If daily flaky tests fail, the system automatically opens or updates GitHub issues using templates like `.github/FLAKY_TEST_FAILURE_TEMPLATE.md` to signal regressions to maintainers [.github/workflows/test-flaky.yml:56-76]().

Sources: [.github/workflows/ci.yml:1-206](), [.github/workflows/docker-publish.yml:1-139](), [.github/workflows/test-flaky.yml:56-76]()

---

# Page: Building & Release Process

# Building & Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.dockerignore](.dockerignore)
- [.github/TEMPO_NIGHTLY_FAILURE_TEMPLATE.md](.github/TEMPO_NIGHTLY_FAILURE_TEMPLATE.md)
- [.github/scripts/bump-tempo.sh](.github/scripts/bump-tempo.sh)
- [.github/scripts/combine-benchmarks.sh](.github/scripts/combine-benchmarks.sh)
- [.github/scripts/commit-benchmark-results.sh](.github/scripts/commit-benchmark-results.sh)
- [.github/scripts/compare-nightly.sh](.github/scripts/compare-nightly.sh)
- [.github/scripts/format.sh](.github/scripts/format.sh)
- [.github/scripts/read-benchmark-results.sh](.github/scripts/read-benchmark-results.sh)
- [.github/workflows/benchmarks-nightly.yml](.github/workflows/benchmarks-nightly.yml)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/bump-tempo.yml](.github/workflows/bump-tempo.yml)
- [.github/workflows/ci-mpp.yml](.github/workflows/ci-mpp.yml)
- [.github/workflows/ci-tempo.yml](.github/workflows/ci-tempo.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/crate-checks.yml](.github/workflows/crate-checks.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale-prs.yml](.github/workflows/stale-prs.yml)
- [.github/workflows/test-flaky.yml](.github/workflows/test-flaky.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [benches/Cargo.toml](benches/Cargo.toml)
- [benches/LATEST.md](benches/LATEST.md)
- [benches/README.md](benches/README.md)
- [benches/src/lib.rs](benches/src/lib.rs)
- [benches/src/main.rs](benches/src/main.rs)
- [benches/src/results.rs](benches/src/results.rs)
- [benches/src/scfuzzbench.rs](benches/src/scfuzzbench.rs)
- [benchmark.sh](benchmark.sh)
- [crates/common/build.rs](crates/common/build.rs)
- [crates/common/src/version.rs](crates/common/src/version.rs)
- [crates/evm/abi/src/console/ds.rs](crates/evm/abi/src/console/ds.rs)
- [crates/evm/abi/src/console/hh.rs](crates/evm/abi/src/console/hh.rs)
- [crates/script/src/wallet_session.rs](crates/script/src/wallet_session.rs)

</details>



This page documents Foundry's CI/CD pipeline, including GitHub Actions workflows, test matrix generation, quality gates, multi-platform binary compilation, Docker image building, attestation generation, and release management. It covers the automated build pipeline, testing infrastructure, and release processes.

## CI/CD Pipeline Overview

Foundry uses GitHub Actions for continuous integration and deployment. The pipeline consists of three main workflows: testing (`ci.yml` calling `test.yml`), releases (`release.yml`), and Docker image publishing (`docker-publish.yml`).

**CI/CD Workflow Architecture**

```mermaid
flowchart TB
    subgraph "Triggers"
        PushMaster["Push to master"]
        PullRequest["Pull Request"]
        TagPush["Tag Push\n(v*.*.*)"]
        Schedule["Schedule\n(Daily 6:00 UTC)"]
        Manual["Workflow Dispatch"]
    end
    
    subgraph "CI Workflow (ci.yml)"
        Nextest["test.yml\n(reusable workflow)"]
        Docs["docs.yml\n(reusable workflow)"]
        Doctest["doctest\n(cargo test --doc)"]
        Typos["typos"]
        Clippy["clippy"]
        Rustfmt["rustfmt"]
        ForgeFmt["forge-fmt\n(format.sh)"]
        Deny["deny.yml\n(dependency audit)"]
        CodeQL["codeql\n(security analysis)"]
        CISuccess["ci-success\n(merge gate)"]
    end
    
    subgraph "Release Workflow (release.yml)"
        Prepare["prepare\n(tag/changelog)"]
        ReleaseBinaries["release matrix\n(7 platform builds)"]
        ReleaseDocker["release-docker\n(docker-publish.yml)"]
        PublishNightly["publish-nightly\n(auto-publish)"]
    end
    
    PushMaster --> Nextest
    PullRequest --> Nextest
    
    Nextest --> CISuccess
    Docs --> CISuccess
    Doctest --> CISuccess
    Typos --> CISuccess
    Clippy --> CISuccess
    Rustfmt --> CISuccess
    ForgeFmt --> CISuccess
    Deny --> CISuccess
    CodeQL --> CISuccess
    
    TagPush --> Prepare
    Schedule --> Prepare
    Manual --> Prepare
    
    Prepare --> ReleaseBinaries
    Prepare --> ReleaseDocker
    ReleaseBinaries --> PublishNightly
```

Sources: [.github/workflows/ci.yml:1-205](), [.github/workflows/release.yml:1-143](), [.github/workflows/docker-publish.yml:1-30]()

## Test Infrastructure

### Test Workflow and Quality Gates

The `ci.yml` workflow runs on every push to master and every pull request [.github/workflows/ci.yml:5-9](). It orchestrates multiple jobs that must all pass before code can be merged.

**Quality Gate Jobs**

| Job | Purpose | Tool |
|-----|---------|------|
| `test` | Run test suite via `test.yml` | `cargo nextest` |
| `docs` | Build and check documentation | `docs.yml` |
| `doctest` | Run documentation tests | `cargo test --workspace --doc` |
| `typos` | Check for typos | `crate-ci/typos` |
| `clippy` | Lint Rust code | `cargo clippy` |
| `rustfmt` | Check code formatting | `cargo fmt --check` |
| `forge-fmt` | Check Solidity formatting | `./.github/scripts/format.sh --check` |
| `deny` | Audit licenses and advisories | `tempoxyz/ci/.github/workflows/deny.yml` |
| `codeql` | Static security analysis | `github/codeql-action` |
| `ci-success` | Final merge gate | `re-actors/alls-green` |

The `ci-success` job acts as the merge gate by depending on all other jobs and using the `alls-green` action to verify they all passed [.github/workflows/ci.yml:183-204]().

Sources: [.github/workflows/ci.yml:20-205]()

### Test Matrix Generation

Tests are run across multiple platforms and partitioned for faster execution. The test matrix is dynamically generated by a Python script based on the GitHub event type and the requested profile.

**Test Matrix Strategy**

```mermaid
flowchart TD
    subgraph "Input Space"
        EVENT_NAME["EVENT_NAME\n(push/pull_request)"]
        PROFILE["PROFILE\n(default/isolate)"]
    end
    
    subgraph "Logic (matrices.py)"
        DetermineTargets["Determine Targets\nPR: Linux x86_64\nPush: All platforms"]
        DetermineFlags["Determine Test Flags\n(partitioning, filters)"]
        GenerateMatrix["Generate Matrix JSON\n(runner_label, target, flags)"]
    end
    
    subgraph "Code Entity Space (test.yml)"
        MatrixRun["Strategy: matrix\n${{ fromJson(needs.matrices.outputs.test-matrix) }}"]
        NextestCmd["cargo nextest run\n--locked ${{ matrix.flags }}"]
    end
    
    EVENT_NAME --> DetermineTargets
    PROFILE --> DetermineFlags
    DetermineTargets --> GenerateMatrix
    DetermineFlags --> GenerateMatrix
    GenerateMatrix --> MatrixRun
    MatrixRun --> NextestCmd
```

The matrix generation logic in `.github/scripts/matrices.py` handles PR builds (usually restricted for speed) and full push builds (testing all supported platforms) [.github/workflows/test.yml:46-56]().

Sources: [.github/workflows/test.yml:32-66](), [.github/scripts/matrices.py:1-55]()

### Nextest Workflow

The `test.yml` workflow is a reusable workflow that handles test execution.

- **Linker**: Uses `rui314/setup-mold` for faster linking on Linux [.github/workflows/test.yml:75]().
- **Caching**: Uses `mozilla-actions/sccache-action` and `Swatinem/rust-cache` to reduce build times [.github/workflows/test.yml:111-112]().
- **External Dependencies**:
    - **Node.js 24** and **Bun**: Required for external integration tests [.github/workflows/test.yml:81-90]().
    - **Vyper 0.4.3**: Required for Vyper contract tests [.github/workflows/test.yml:91-97]().
- **Test Runner**: Uses `cargo nextest` for parallel execution and better reporting [.github/workflows/test.yml:124]().

Foundry also runs a daily `test-flaky.yml` workflow at 01:00 UTC to monitor tests that are excluded from regular CI via the `not test(/flaky_/)` filter in `.config/nextest.toml` [.github/workflows/test-flaky.yml:1-9](), [.config/nextest.toml:7]().

Sources: [.github/workflows/test.yml:67-124](), [.github/workflows/test-flaky.yml:1-76](), [.config/nextest.toml:1-37]()

## Build System and Compilation

### Multi-Platform Build Process

Foundry's release workflow compiles binaries for 7 platform/architecture combinations using a build matrix in `release.yml`.

**Build Matrix Configuration**

| Runner | Target Triple | Platform | Arch | SVM Target |
|--------|---------------|----------|------|------------|
| `depot-ubuntu-22.04-16` | `x86_64-unknown-linux-gnu` | linux | amd64 | linux-amd64 |
| `depot-ubuntu-22.04-16` | `x86_64-unknown-linux-musl` | alpine | amd64 | linux-amd64 |
| `depot-ubuntu-22.04-arm-16` | `aarch64-unknown-linux-gnu` | linux | arm64 | linux-aarch64 |
| `depot-ubuntu-22.04-16` | `aarch64-unknown-linux-musl` | alpine | arm64 | linux-aarch64 |
| `macos-14-large` | `x86_64-apple-darwin` | darwin | amd64 | macosx-amd64 |
| `macos-latest-large` | `aarch64-apple-darwin` | darwin | arm64 | macosx-aarch64 |
| `depot-windows-latest-16` | `x86_64-pc-windows-msvc` | win32 | amd64 | windows-amd64 |

Sources: [.github/workflows/release.yml:144-180]()

### Build Flags and Features

Release builds use a specific profile and feature set:
- **Profile**: `dist` [.github/workflows/release.yml:18]().
- **Features**: `aws-kms,gcp-kms,turnkey,cli,asm-keccak,js-tracer` [.github/workflows/release.yml:19]().
- **Memory Allocator**: `jemalloc` is used on non-Windows platforms via the `Makefile` configuration [Makefile:15-21]().

Sources: [.github/workflows/release.yml:13-20](), [Makefile:15-21]()

## Release Management

### Nightly vs Stable Releases

The release workflow handles both daily nightlies and stable version tags.

- **Stable**: Triggered by `v*.*.*` tags [.github/workflows/release.yml:7-8](). Creates a draft release for manual publication.
- **Nightly**: Triggered by cron (06:00 UTC) or manual dispatch [.github/workflows/release.yml:9-11]().
    - Computes a `nightly-SHA` tag [.github/workflows/release.yml:43]().
    - Automatically publishes the release via the `publish-nightly` job [.github/workflows/release.yml:335-346]().

Foundry also performs specialized Tempo network checks daily at 02:00 UTC to ensure compatibility with Tempo fork schedules [.github/workflows/ci-tempo.yml:9-10]().

Sources: [.github/workflows/release.yml:1-114](), [.github/workflows/release.yml:335-346](), [.github/workflows/ci-tempo.yml:1-159]()

### Docker Image Publishing

The `docker-publish.yml` workflow builds multi-platform images (`linux/amd64`, `linux/arm64`) [.github/workflows/docker-publish.yml:109]().

- **Tooling**: Uses [Depot](https://depot.dev) for high-performance builds [.github/workflows/docker-publish.yml:93-114]().
- **Security**: Images are signed with `cosign` (keyless) and include build provenance attestations [.github/workflows/docker-publish.yml:115-139]().
- **Dockerfile**: Uses a multi-stage build starting from `rust:1-bookworm` with `cargo-chef` to optimize dependency caching [Dockerfile:3-25]().

Sources: [.github/workflows/docker-publish.yml:1-140](), [Dockerfile:1-89]()

## Benchmark Infrastructure

Foundry maintains a benchmarking suite to track performance regressions across versions using a dedicated `foundry-bench` binary.

**Benchmark Pipeline**

```mermaid
flowchart LR
    subgraph "Execution (foundry-bench)"
        TestBench["forge_test"]
        FuzzBench["forge_fuzz_test"]
        BuildBench["forge_build"]
        CovBench["forge_coverage"]
    end
    
    subgraph "Reporting"
        Combine["combine-benchmarks.sh"]
        Artifacts["Upload MD results"]
        Publish["Commit to benches/"]
    end
    
    TestBench --> Combine
    FuzzBench --> Combine
    BuildBench --> Combine
    CovBench --> Combine
    Combine --> Artifacts
    Artifacts --> Publish
```

The `benchmarks.yml` workflow runs on `depot-ubuntu-24.04-32` and compares the current branch (`local`) against the `stable` version by default [.github/workflows/benchmarks.yml:18-53](). It uses `hyperfine` for statistical execution timing [.github/workflows/benchmarks.yml:87-90]().

Sources: [.github/workflows/benchmarks.yml:1-185](), [Makefile:48-52]()

---

# Page: Contract Verification

# Contract Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cheatcodes/src/evm/fork.rs](crates/cheatcodes/src/evm/fork.rs)
- [crates/cheatcodes/src/lib.rs](crates/cheatcodes/src/lib.rs)
- [crates/cheatcodes/src/test.rs](crates/cheatcodes/src/test.rs)
- [crates/cheatcodes/src/test/assert.rs](crates/cheatcodes/src/test/assert.rs)
- [crates/cheatcodes/src/test/assume.rs](crates/cheatcodes/src/test/assume.rs)
- [crates/evm/core/src/env.rs](crates/evm/core/src/env.rs)
- [crates/evm/core/src/utils.rs](crates/evm/core/src/utils.rs)
- [crates/forge/tests/cli/utils.rs](crates/forge/tests/cli/utils.rs)
- [crates/forge/tests/cli/verify.rs](crates/forge/tests/cli/verify.rs)
- [crates/forge/tests/cli/verify_bytecode.rs](crates/forge/tests/cli/verify_bytecode.rs)
- [crates/lint/src/sol/high/reentrancy.rs](crates/lint/src/sol/high/reentrancy.rs)
- [crates/lint/testdata/ReentrancyEth.sol](crates/lint/testdata/ReentrancyEth.sol)
- [crates/lint/testdata/ReentrancyEth.stderr](crates/lint/testdata/ReentrancyEth.stderr)
- [crates/lint/testdata/ReentrancyNoEth.sol](crates/lint/testdata/ReentrancyNoEth.sol)
- [crates/lint/testdata/ReentrancyNoEth.stderr](crates/lint/testdata/ReentrancyNoEth.stderr)
- [crates/script/src/verify.rs](crates/script/src/verify.rs)
- [crates/verify/Cargo.toml](crates/verify/Cargo.toml)
- [crates/verify/src/bytecode.rs](crates/verify/src/bytecode.rs)
- [crates/verify/src/etherscan/flatten.rs](crates/verify/src/etherscan/flatten.rs)
- [crates/verify/src/etherscan/mod.rs](crates/verify/src/etherscan/mod.rs)
- [crates/verify/src/etherscan/standard_json.rs](crates/verify/src/etherscan/standard_json.rs)
- [crates/verify/src/lib.rs](crates/verify/src/lib.rs)
- [crates/verify/src/provider.rs](crates/verify/src/provider.rs)
- [crates/verify/src/sourcify.rs](crates/verify/src/sourcify.rs)
- [crates/verify/src/utils.rs](crates/verify/src/utils.rs)
- [crates/verify/src/verify.rs](crates/verify/src/verify.rs)
- [testdata/default/cheats/Assert.t.sol](testdata/default/cheats/Assert.t.sol)
- [testdata/default/cheats/Fork2.t.sol](testdata/default/cheats/Fork2.t.sol)

</details>



This page documents the contract verification subsystem of Foundry: the `forge verify-contract`, `forge verify-check`, and `forge verify-bytecode` commands. It covers the `VerificationProvider` trait architecture, `EtherscanVerificationProvider` (flatten and standard-JSON modes), `SourcifyVerificationProvider`, the `forge verify-bytecode` bytecode comparison flow, and how verification is triggered automatically from `forge create` and `forge script`.

For the scripting pipeline that invokes post-broadcast verification, see [Scripting (3.5)](). For Etherscan API key and chain alias configuration in `foundry.toml`, see [Configuration (1.2)]().

---

## Overview

All verification logic resides in the `forge-verify` crate ([crates/verify/Cargo.toml]()), structured around a `VerificationProvider` trait with concrete backend implementations.

| Command | Entry-point struct | Purpose |
|---|---|---|
| `forge verify-contract` | `VerifyArgs` | Submit source code for verification |
| `forge verify-check` | `VerifyCheckArgs` | Poll verification status by GUID |
| `forge verify-bytecode` | `VerifyBytecodeArgs` | Compare local vs on-chain bytecode locally |

**Provider architecture: trait, implementations, and context**

```mermaid
classDiagram
    class VerificationProvider {
        <<trait>>
        +preflight_verify_check(VerifyArgs, VerificationContext) Result
        +submit(VerifyArgs, VerificationContext) Result
        +verify(VerifyArgs, VerificationContext) Result
        +check(VerifyCheckArgs) Result
    }
    class VerificationProviderType {
        <<enum>>
        Etherscan
        Sourcify
        Blockscout
        Oklink
        Custom
    }
    class EtherscanVerificationProvider {
        +submit(VerifyArgs, VerificationContext) Result
        +check(VerifyCheckArgs) Result
        +prepare_verify_request(VerifyArgs, VerificationContext)
    }
    class SourcifyVerificationProvider {
        +submit(VerifyArgs, VerificationContext) Result
        +check(VerifyCheckArgs) Result
    }
    class VerificationContext {
        +config Config
        +project Project
        +target_path PathBuf
        +target_name String
        +compiler_version Version
        +compiler_settings MultiCompilerSettings
        +get_solc_standard_json_input() Result
        +get_vyper_standard_json_input() Result
        +get_target_abi() JsonAbi
    }
    VerificationProvider <|.. EtherscanVerificationProvider
    VerificationProvider <|.. SourcifyVerificationProvider
    VerificationProviderType ..> VerificationProvider : "resolves via resolve()"
    EtherscanVerificationProvider ..> VerificationContext : "reads"
    SourcifyVerificationProvider ..> VerificationContext : "reads"
```

Sources: [crates/verify/src/provider.rs:29-36](), [crates/verify/src/provider.rs:109-150](), [crates/verify/src/provider.rs:191-199](), [crates/verify/src/etherscan/mod.rs:52-157](), [crates/verify/src/sourcify.rs:23-187]()

---

## forge verify-contract

### VerifyArgs

`VerifyArgs` is the parsed CLI argument struct for `forge verify-contract` ([crates/verify/src/verify.rs:147-159]()).

| Field | Type | Description |
|---|---|---|
| `address` | `Address` | On-chain contract address |
| `contract` | `Option<ContractInfo>` | `<path>:<contractname>` identifier |
| `constructor_args` | `Option<String>` | ABI-encoded constructor args (hex) |
| `compiler_version` | `Option<String>` | Solc version override |
| `num_of_optimizations` | `Option<usize>` | Optimizer runs |
| `watch` | `bool` | Block until verified (polls status) |
| `skip_is_verified_check` | `bool` | Skip pre-check for already-verified state |
| `flatten` | `bool` | Force flatten source mode |
| `via_ir` | `bool` | Use Yul intermediate representation |
| `etherscan` | `EtherscanOpts` | API key + chain for the explorer |
| `verifier` | `VerifierArgs` | Provider type + API key + URL |
| `retry` | `RetryArgs` | Submission retry settings |

`VerifierArgs` ([crates/verify/src/verify.rs:147-159]()) allows selecting the backend:

| Field | Default | Description |
|---|---|---|
| `verifier` | `VerificationProviderType::Sourcify` | Which backend to use |
| `verifier_api_key` | `None` | API key for custom verifiers |
| `verifier_url` | `None` | Custom verifier base URL |

### VerificationContext

`VerificationContext` ([crates/verify/src/provider.rs:29-36]()) bundles compiled project state needed by providers. It ensures the correct compiler version is pinned via `Solc::find_or_install(&compiler_version)` ([crates/verify/src/provider.rs:49]()) and creates a `Project` instance with `no_artifacts = true` ([crates/verify/src/provider.rs:47]()). It provides helpers for generating standard JSON inputs for both Solidity ([crates/verify/src/provider.rs:55-78]()) and Vyper ([crates/verify/src/provider.rs:81-85]()).

### VerificationProvider Trait

The trait defines the lifecycle of a verification request ([crates/verify/src/provider.rs:109-150]()):
1. `preflight_verify_check`: Validates arguments and ensures the request can be prepared successfully without sending it ([crates/verify/src/provider.rs:120-124]()).
2. `submit`: Submits the verification request to the provider ([crates/verify/src/provider.rs:131-135]()).
3. `verify`: Convenience wrapper that calls `submit` and optionally polls `check` ([crates/verify/src/provider.rs:139-146]()).
4. `check`: Polls for the result using a `VerifyCheckArgs` (containing a GUID or Job ID) ([crates/verify/src/provider.rs:149]()).

### forge verify-contract Pipeline

```mermaid
flowchart TD
    A["VerifyArgs::run()"] --> B["VerificationContext::new()"]
    B --> C["VerificationProviderType::resolve()"]
    C --> D["VerificationProvider::verify()"]
    D --> E["submit()"]
    E --> F["prepare_verify_request()"]
    F --> G{"Source Mode?"}
    G -->|"flatten"| H["EtherscanFlattenedSource::source()"]
    G -->|"standard-json"| I["EtherscanStandardJsonSource::source()"]
    H --> J["Submit to Provider API"]
    I --> J
    J --> K{"--watch?"}
    K -->|"yes"| L["VerificationProvider::check() loop"]
    K -->|"no"| M["Print GUID/Job ID"]
    L --> N{"Status?"}
    N -->|"Pass"| O["Success"]
    N -->|"Pending"| L
```

Sources: [crates/verify/src/etherscan/mod.rs:66-157](), [crates/verify/src/sourcify.rs:37-126](), [crates/verify/src/provider.rs:139-146]()

---

## EtherscanVerificationProvider

`EtherscanVerificationProvider` ([crates/verify/src/etherscan/mod.rs:38]()) uses the `EtherscanSourceProvider` trait to format code for different Etherscan-compatible backends ([crates/verify/src/etherscan/mod.rs:43-49]()).

### Source Modes

| Struct | Module | `CodeFormat` | Trigger |
|---|---|---|---|
| `EtherscanFlattenedSource` | `flatten.rs` | `SingleFile` | Default or `--flatten` |
| `EtherscanStandardJsonSource` | `standard_json.rs` | `StandardJsonInput` | Default (if not flattened) |

`EtherscanStandardJsonSource` ([crates/verify/src/etherscan/standard_json.rs]()) generates the standard JSON input via `context.get_solc_standard_json_input()` ([crates/verify/src/provider.rs:55-78]()). This is the preferred method as it preserves the exact project structure and remappings.

### Status Polling

The `check` function ([crates/verify/src/etherscan/mod.rs:157-200]()) uses `Retry` utilities to poll `check_contract_verification_status`. It handles Etherscan-specific responses like `"Pending in queue"` (retry) and `"Already Verified"` (success) ([crates/verify/src/etherscan/mod.rs:177-189]()).

---

## SourcifyVerificationProvider

`SourcifyVerificationProvider` ([crates/verify/src/sourcify.rs:20]()) interacts with the Sourcify server API ([crates/verify/src/sourcify.rs:15]()).

Verification is based on the standard JSON input or a map of source files. The provider uses `reqwest` to POST to the `/server/verify` endpoint ([crates/verify/src/sourcify.rs:57-103]()). If the contract is already verified, it returns `StatusCode::CONFLICT` ([crates/verify/src/sourcify.rs:80]()).

If `--watch` is enabled, it polls the Job ID via `check` ([crates/verify/src/sourcify.rs:128-186]()) until `is_job_completed` is true ([crates/verify/src/sourcify.rs:159]()).

---

## Automatic Verification

### From forge create

`forge create` triggers verification post-deployment if the `--verify` flag is provided. After a successful transaction receipt is received, it constructs a `VerifyArgs` instance using the deployment's artifact data and constructor arguments, then executes `VerifyArgs::run()`.

### From forge script

`forge script` handles verification post-broadcast via `BroadcastedState::verify` ([crates/script/src/verify.rs:29-46]()).

1. It creates a `VerifyBundle` containing known contracts and project paths ([crates/script/src/verify.rs:50-95]()).
2. It iterates through all sequences in the broadcast ([crates/script/src/verify.rs:40-42]()).
3. For every transaction that resulted in a contract deployment, `get_verify_args` matches the transaction data against local bytecodes ([crates/script/src/verify.rs:108-180]()).
4. If a match is found, it generates `VerifyArgs` and submits it to the selected provider ([crates/script/src/verify.rs:147-174]()).

Sources: [crates/script/src/verify.rs:21-46](), [crates/script/src/verify.rs:108-180]()

---

## Bytecode Comparison (verify-bytecode)

The `forge verify-bytecode` command ([crates/verify/src/bytecode.rs:54-117]()) verifies contracts by comparing local artifacts against on-chain data, providing match types (Full or Partial).

### Verification Flow

```mermaid
flowchart TD
    A["VerifyBytecodeArgs::run()"] --> B["Fetch On-chain Bytecode"]
    B --> C["build_project()"]
    C --> D["Local Artifact Compilation"]
    D --> E["match_bytecodes()"]
    E --> F{"Full Match?"}
    F -->|"Yes"| G["VerificationType::Full"]
    F -->|"No"| H["is_partial_match()"]
    H --> I{"Match ignoring metadata?"}
    I -->|"Yes"| J["VerificationType::Partial"]
    I -->|"No"| K["find_mismatch_in_settings()"]
    K --> L["Report Mismatches (EVM Version, Optimizer)"]
```

1. **Fetch On-Chain Code**: Retrieves the runtime or creation bytecode from the RPC provider ([crates/verify/src/bytecode.rs:61-63]()).
2. **Local Compilation**: `build_project` compiles the local source code to get the expected bytecode artifact ([crates/verify/src/utils.rs:91-114]()).
3. **Normalization**: `try_extract_and_compare_bytecode` uses `ignore_metadata_hash` to strip compiler-specific metadata from the end of the bytecode ([crates/verify/src/utils.rs:173-179]()).
4. **Comparison**:
   - **Full Match**: Byte-for-byte identical ([crates/verify/src/utils.rs:77-84]()).
   - **Partial Match**: Identical after stripping the metadata hash or constructor arguments ([crates/verify/src/utils.rs:86-88](), [crates/verify/src/utils.rs:154-171]()).

If comparison fails, `find_mismatch_in_settings` checks for discrepancies in EVM version, optimizer usage, or runs between local configuration and on-chain metadata ([crates/verify/src/utils.rs:181-202]()).

Sources: [crates/verify/src/bytecode.rs:154-186](), [crates/verify/src/utils.rs:69-89](), [crates/verify/src/utils.rs:91-114](), [crates/verify/src/utils.rs:181-202]()

---

# Page: Forge Lint

# Forge Lint

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [crates/cheatcodes/README.md](crates/cheatcodes/README.md)
- [crates/common/src/compile.rs](crates/common/src/compile.rs)
- [crates/config/src/lint.rs](crates/config/src/lint.rs)
- [crates/forge/src/cmd/build.rs](crates/forge/src/cmd/build.rs)
- [crates/forge/src/cmd/lint.rs](crates/forge/src/cmd/lint.rs)
- [crates/forge/tests/cli/build.rs](crates/forge/tests/cli/build.rs)
- [crates/forge/tests/cli/lint.rs](crates/forge/tests/cli/lint.rs)
- [crates/forge/tests/cli/lint/geiger.rs](crates/forge/tests/cli/lint/geiger.rs)
- [crates/lint/README.md](crates/lint/README.md)
- [crates/lint/docs/cache-array-length.md](crates/lint/docs/cache-array-length.md)
- [crates/lint/docs/calls-loop.md](crates/lint/docs/calls-loop.md)
- [crates/lint/docs/could-be-constant.md](crates/lint/docs/could-be-constant.md)
- [crates/lint/docs/delegatecall-loop.md](crates/lint/docs/delegatecall-loop.md)
- [crates/lint/docs/event-fields.md](crates/lint/docs/event-fields.md)
- [crates/lint/docs/incorrect-modifier.md](crates/lint/docs/incorrect-modifier.md)
- [crates/lint/docs/msg-value-loop.md](crates/lint/docs/msg-value-loop.md)
- [crates/lint/docs/non-reentrant-not-first.md](crates/lint/docs/non-reentrant-not-first.md)
- [crates/lint/docs/require-revert-in-loop.md](crates/lint/docs/require-revert-in-loop.md)
- [crates/lint/docs/tautological-compare.md](crates/lint/docs/tautological-compare.md)
- [crates/lint/src/linter/early.rs](crates/lint/src/linter/early.rs)
- [crates/lint/src/linter/late.rs](crates/lint/src/linter/late.rs)
- [crates/lint/src/linter/mod.rs](crates/lint/src/linter/mod.rs)
- [crates/lint/src/sol/analysis/helper_cache.rs](crates/lint/src/sol/analysis/helper_cache.rs)
- [crates/lint/src/sol/analysis/mod.rs](crates/lint/src/sol/analysis/mod.rs)
- [crates/lint/src/sol/codesize/unwrapped_modifier_logic.rs](crates/lint/src/sol/codesize/unwrapped_modifier_logic.rs)
- [crates/lint/src/sol/gas/cache_array_length.rs](crates/lint/src/sol/gas/cache_array_length.rs)
- [crates/lint/src/sol/gas/immutable.rs](crates/lint/src/sol/gas/immutable.rs)
- [crates/lint/src/sol/gas/keccak.rs](crates/lint/src/sol/gas/keccak.rs)
- [crates/lint/src/sol/gas/mod.rs](crates/lint/src/sol/gas/mod.rs)
- [crates/lint/src/sol/high/arbitrary_send_erc20.rs](crates/lint/src/sol/high/arbitrary_send_erc20.rs)
- [crates/lint/src/sol/high/incorrect_shift.rs](crates/lint/src/sol/high/incorrect_shift.rs)
- [crates/lint/src/sol/high/mod.rs](crates/lint/src/sol/high/mod.rs)
- [crates/lint/src/sol/high/unchecked_calls.rs](crates/lint/src/sol/high/unchecked_calls.rs)
- [crates/lint/src/sol/info/event_fields.rs](crates/lint/src/sol/info/event_fields.rs)
- [crates/lint/src/sol/info/imports.rs](crates/lint/src/sol/info/imports.rs)
- [crates/lint/src/sol/info/mixed_case.rs](crates/lint/src/sol/info/mixed_case.rs)
- [crates/lint/src/sol/info/mod.rs](crates/lint/src/sol/info/mod.rs)
- [crates/lint/src/sol/info/pascal_case.rs](crates/lint/src/sol/info/pascal_case.rs)
- [crates/lint/src/sol/info/screaming_snake_case.rs](crates/lint/src/sol/info/screaming_snake_case.rs)
- [crates/lint/src/sol/low/calls_loop.rs](crates/lint/src/sol/low/calls_loop.rs)
- [crates/lint/src/sol/low/delegatecall_loop.rs](crates/lint/src/sol/low/delegatecall_loop.rs)
- [crates/lint/src/sol/low/incorrect_modifier.rs](crates/lint/src/sol/low/incorrect_modifier.rs)
- [crates/lint/src/sol/low/mod.rs](crates/lint/src/sol/low/mod.rs)
- [crates/lint/src/sol/low/msg_value_loop.rs](crates/lint/src/sol/low/msg_value_loop.rs)
- [crates/lint/src/sol/low/payable_loop.rs](crates/lint/src/sol/low/payable_loop.rs)
- [crates/lint/src/sol/low/reentrancy_events.rs](crates/lint/src/sol/low/reentrancy_events.rs)
- [crates/lint/src/sol/low/require_revert_in_loop.rs](crates/lint/src/sol/low/require_revert_in_loop.rs)
- [crates/lint/src/sol/macros.rs](crates/lint/src/sol/macros.rs)
- [crates/lint/src/sol/med/div_mul.rs](crates/lint/src/sol/med/div_mul.rs)
- [crates/lint/src/sol/med/mod.rs](crates/lint/src/sol/med/mod.rs)
- [crates/lint/src/sol/med/non_reentrant_not_first.rs](crates/lint/src/sol/med/non_reentrant_not_first.rs)
- [crates/lint/src/sol/med/tautological_compare.rs](crates/lint/src/sol/med/tautological_compare.rs)
- [crates/lint/src/sol/mod.rs](crates/lint/src/sol/mod.rs)
- [crates/lint/testdata/ArbitrarySendErc20.sol](crates/lint/testdata/ArbitrarySendErc20.sol)
- [crates/lint/testdata/ArbitrarySendErc20.stderr](crates/lint/testdata/ArbitrarySendErc20.stderr)
- [crates/lint/testdata/CacheArrayLength.sol](crates/lint/testdata/CacheArrayLength.sol)
- [crates/lint/testdata/CacheArrayLength.stderr](crates/lint/testdata/CacheArrayLength.stderr)
- [crates/lint/testdata/CallsLoop.sol](crates/lint/testdata/CallsLoop.sol)
- [crates/lint/testdata/CallsLoop.stderr](crates/lint/testdata/CallsLoop.stderr)
- [crates/lint/testdata/CouldBeConstant.sol](crates/lint/testdata/CouldBeConstant.sol)
- [crates/lint/testdata/CouldBeConstant.stderr](crates/lint/testdata/CouldBeConstant.stderr)
- [crates/lint/testdata/CouldBeImmutable.sol](crates/lint/testdata/CouldBeImmutable.sol)
- [crates/lint/testdata/CouldBeImmutable.stderr](crates/lint/testdata/CouldBeImmutable.stderr)
- [crates/lint/testdata/DelegatecallLoop.sol](crates/lint/testdata/DelegatecallLoop.sol)
- [crates/lint/testdata/DelegatecallLoop.stderr](crates/lint/testdata/DelegatecallLoop.stderr)
- [crates/lint/testdata/DivideBeforeMultiply.stderr](crates/lint/testdata/DivideBeforeMultiply.stderr)
- [crates/lint/testdata/EventFields.sol](crates/lint/testdata/EventFields.sol)
- [crates/lint/testdata/EventFields.stderr](crates/lint/testdata/EventFields.stderr)
- [crates/lint/testdata/Imports.sol](crates/lint/testdata/Imports.sol)
- [crates/lint/testdata/Imports.stderr](crates/lint/testdata/Imports.stderr)
- [crates/lint/testdata/IncorrectModifier.sol](crates/lint/testdata/IncorrectModifier.sol)
- [crates/lint/testdata/IncorrectModifier.stderr](crates/lint/testdata/IncorrectModifier.stderr)
- [crates/lint/testdata/IncorrectShift.stderr](crates/lint/testdata/IncorrectShift.stderr)
- [crates/lint/testdata/MixedCase.sol](crates/lint/testdata/MixedCase.sol)
- [crates/lint/testdata/MsgValueLoop.sol](crates/lint/testdata/MsgValueLoop.sol)
- [crates/lint/testdata/MsgValueLoop.stderr](crates/lint/testdata/MsgValueLoop.stderr)
- [crates/lint/testdata/NonReentrantNotFirst.sol](crates/lint/testdata/NonReentrantNotFirst.sol)
- [crates/lint/testdata/NonReentrantNotFirst.stderr](crates/lint/testdata/NonReentrantNotFirst.stderr)
- [crates/lint/testdata/ReentrancyEvents.sol](crates/lint/testdata/ReentrancyEvents.sol)
- [crates/lint/testdata/ReentrancyEvents.stderr](crates/lint/testdata/ReentrancyEvents.stderr)
- [crates/lint/testdata/RequireRevertInLoop.sol](crates/lint/testdata/RequireRevertInLoop.sol)
- [crates/lint/testdata/RequireRevertInLoop.stderr](crates/lint/testdata/RequireRevertInLoop.stderr)
- [crates/lint/testdata/Rtlo.stderr](crates/lint/testdata/Rtlo.stderr)
- [crates/lint/testdata/ScreamingSnakeCase.sol](crates/lint/testdata/ScreamingSnakeCase.sol)
- [crates/lint/testdata/SoloInterfaces.stderr](crates/lint/testdata/SoloInterfaces.stderr)
- [crates/lint/testdata/StructPascalCase.sol](crates/lint/testdata/StructPascalCase.sol)
- [crates/lint/testdata/TautologicalCompare.sol](crates/lint/testdata/TautologicalCompare.sol)
- [crates/lint/testdata/TautologicalCompare.stderr](crates/lint/testdata/TautologicalCompare.stderr)
- [crates/lint/testdata/UncheckedCall.sol](crates/lint/testdata/UncheckedCall.sol)
- [crates/lint/testdata/UncheckedCall.stderr](crates/lint/testdata/UncheckedCall.stderr)
- [crates/lint/testdata/UncheckedTransferERC20.sol](crates/lint/testdata/UncheckedTransferERC20.sol)
- [crates/lint/testdata/UncheckedTransferERC20.stderr](crates/lint/testdata/UncheckedTransferERC20.stderr)
- [crates/lint/testdata/UnsafeCheatcodes.sol](crates/lint/testdata/UnsafeCheatcodes.sol)
- [crates/lint/testdata/UnwrappedModifierLogic.sol](crates/lint/testdata/UnwrappedModifierLogic.sol)
- [crates/lint/testdata/UnwrappedModifierLogic.stderr](crates/lint/testdata/UnwrappedModifierLogic.stderr)
- [docs/dev/lintrules.md](docs/dev/lintrules.md)
- [typos.toml](typos.toml)

</details>



The `forge lint` command and the `foundry-lint` crate provide a Solidity linter designed to identify potential errors, security vulnerabilities, gas inefficiencies, and style guide violations within Foundry projects [crates/lint/README.md:1-5](). It leverages the `solar` compiler for high-performance syntactic and semantic analysis of Solidity source code [crates/lint/src/sol/mod.rs:33-34]().

## Architecture

The linting system is built around the `SolidityLinter` struct, which implements the core `Linter` trait [crates/lint/src/linter/mod.rs:31-45](). It coordinates different "passes" that traverse the source code at various stages of the compilation pipeline.

### Linter Pass System

Foundry Lint employs a multi-pass architecture to balance performance and depth of analysis:

1.  **Early Lint Pass**: Operates on the Abstract Syntax Tree (AST) immediately after parsing. It is used for syntax-heavy checks like naming conventions and simple patterns [crates/lint/src/linter/early.rs:1-10]().
2.  **Late Lint Pass**: Operates on the High-level Intermediate Representation (HIR) after type checking and semantic analysis. This allows for complex rules that require type information, such as checking for unchecked ERC20 transfers or unsafe typecasts [crates/lint/src/linter/late.rs:1-10]().
3.  **Project Lint Pass**: Analyzes the project as a whole rather than individual files. This is used for cross-file consistency checks like inconsistent pragma versions [crates/lint/src/linter/project.rs:1-10]().

### Data Flow and Execution

The `SolidityLinter` receives input files and uses a `solar::sema::Compiler` instance to perform analysis [crates/lint/src/sol/mod.rs:119-132]().

```mermaid
graph TD
    subgraph "CLI Layer"
        LA["LintArgs"] -- "load_config()" --> LC["Config"]
        LA -- "run()" --> SL["SolidityLinter"]
    end

    subgraph "Linter Core (foundry-lint)"
        SL -- "lint()" --> SC["solar::sema::Compiler"]
        SC -- "AST" --> EV["EarlyLintVisitor"]
        SC -- "HIR" --> LV["LateLintVisitor"]
        EV -- "Visit" --> EP["EarlyLintPasses"]
        LV -- "Visit" --> LP["LateLintPasses"]
    end

    subgraph "Output"
        EP & LP -- "emit()" --> CX["LintContext"]
        CX -- "Human/JSON" --> OUT["Diagnostics Output"]
    end
```
Sources: [crates/forge/src/cmd/lint.rs:41-135](), [crates/lint/src/sol/mod.rs:131-210](), [crates/lint/src/linter/mod.rs:54-63]()

## Severity Categories

Lints are categorized into six severity levels, allowing developers to filter results based on impact [crates/lint/README.md:8-81]():

| Category | Description |
| :--- | :--- |
| **High** | Critical vulnerabilities (e.g., `controlled-delegatecall`, `reentrancy-eth`) |
| **Medium** | Potential bugs and security risks (e.g., `divide-before-multiply`, `tx-origin`) |
| **Low** | Minor issues or validator-influenced behavior (e.g., `block-timestamp`, `missing-zero-check`) |
| **Info** | Style guide violations and naming conventions (e.g., `mixed-case-function`, `unused-import`) |
| **Gas** | Optimization recommendations (e.g., `could-be-immutable`, `cache-array-length`) |
| **CodeSize** | Contract size reduction tips (e.g., `unwrapped-modifier-logic`) |

Sources: [crates/lint/README.md:10-80](), [crates/config/src/lint.rs:13-17]()

## Catalog of Lint Rules

The linter includes an extensive catalog of rules registered across different severity modules [crates/lint/src/sol/mod.rs:50-59]().

### High Severity
*   `incorrect-exp`: Bitwise XOR `^` used instead of exponentiation `**` [crates/lint/src/sol/high/mod.rs:18-18]().
*   `incorrect-shift`: Assembly `shr`/`shl` with potentially swapped arguments [crates/lint/src/sol/high/incorrect_shift.rs:1-10]().
*   `unchecked-call`: Return value of low-level calls not checked [crates/lint/src/sol/high/unchecked_calls.rs:1-15]().
*   `erc20-unchecked-transfer`: ERC20 `transfer` calls missing return value checks [crates/lint/src/sol/high/unchecked_calls.rs:22-22]().

### Medium Severity
*   `divide-before-multiply`: Division performed before multiplication causing precision loss [crates/lint/src/sol/med/div_mul.rs:1-10]().
*   `tx-origin`: Use of `tx.origin` for authorization [crates/lint/src/sol/med/mod.rs:21-22]().
*   `uninitialized-state`: State variables read but never written [crates/lint/src/sol/med/mod.rs:27-28]().

### Gas & Code Size
*   `cache-array-length`: Caching storage array length in loops [crates/lint/src/sol/gas/cache_array_length.rs:1-5]().
*   `unwrapped-modifier-logic`: Recommends internal functions for modifier logic to save bytecode [crates/lint/src/sol/codesize/unwrapped_modifier_logic.rs:1-10]().

## Configuration and Usage

### Inline Disable Comments
Developers can suppress specific lint warnings using inline comments [crates/lint/src/linter/mod.rs:114-115]().
*   `// forge-lint: disable-next-line <LINT_ID>`: Disables the rule for the following line [crates/forge/tests/cli/lint.rs:39-40]().
*   `// forge-lint: disable-line <LINT_ID>`: Disables the rule on the current line.

### CLI Options
The `forge lint` command supports several flags to override `foundry.toml` settings:
*   `--severity <LEVEL>`: Run only lints of specific severities (e.g., `high`, `gas`) [crates/forge/src/cmd/lint.rs:26-27]().
*   `--only-lint <ID>`: Run only specific lint rules by ID [crates/forge/src/cmd/lint.rs:31-32]().
*   `--json`: Output results in JSON format for CI/CD integration [crates/forge/src/cmd/lint.rs:103-103]().

### Configuration in `foundry.toml`
Linter behavior is primarily controlled via the `[lint]` section [crates/lint/README.md:84-100]():
```toml
[lint]
severity = ["high", "med"]
exclude_lints = ["mixed-case-function"]
ignore = ["test/**/*"]
lint_on_build = true
```
Sources: [crates/forge/src/cmd/build.rs:165-182](), [crates/forge/tests/cli/lint.rs:211-219]()

## Implementation Details

### Diagnostic Emission
Lints are reported via the `LintContext::emit` or `emit_with_suggestion` methods [crates/lint/src/linter/mod.rs:113-195](). These methods check if the lint is enabled and not suppressed by an inline comment before sending the diagnostic to the `solar` diagnostic handler (`dcx`) [crates/lint/src/linter/mod.rs:124-127]().

```mermaid
sequenceDiagram
    participant P as LintPass
    participant C as LintContext
    participant IC as InlineConfig
    participant D as DiagnosticsHandler

    P->>C: emit(lint, span)
    C->>IC: is_id_disabled(span, id)
    IC-->>C: false
    C->>C: is_lint_enabled(id)
    C->>D: diag(severity, description)
    D->>D: emit()
```
Sources: [crates/lint/src/linter/mod.rs:113-132](), [crates/lint/src/sol/mod.rs:170-177]()

### Adding New Lint Rules
To add a new rule:
1.  Define the lint metadata using the `declare_lint!` macro, specifying its ID, severity, and help message [crates/lint/src/sol/macros.rs:1-10]().
2.  Implement either `EarlyLintPass` or `LateLintPass` [crates/lint/src/linter/early.rs:1-5]().
3.  Register the pass in the corresponding severity module (e.g., `crates/lint/src/sol/high/mod.rs`) using the `register_lints!` macro [crates/lint/src/sol/high/mod.rs:25-37]().

Sources: [crates/lint/src/sol/mod.rs:50-58](), [crates/lint/src/sol/high/mod.rs:25-37]()

---

# Page: Wallet & Signer Infrastructure

# Wallet & Signer Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cast/src/cmd/batch_mktx.rs](crates/cast/src/cmd/batch_mktx.rs)
- [crates/cast/src/cmd/batch_send.rs](crates/cast/src/cmd/batch_send.rs)
- [crates/cast/src/cmd/erc20.rs](crates/cast/src/cmd/erc20.rs)
- [crates/cast/src/cmd/keychain.rs](crates/cast/src/cmd/keychain.rs)
- [crates/cast/src/cmd/mktx.rs](crates/cast/src/cmd/mktx.rs)
- [crates/cast/src/cmd/send.rs](crates/cast/src/cmd/send.rs)
- [crates/cast/src/cmd/tempo.rs](crates/cast/src/cmd/tempo.rs)
- [crates/cast/src/cmd/tempo_policy_args.rs](crates/cast/src/cmd/tempo_policy_args.rs)
- [crates/cast/src/cmd/tip20/mine.rs](crates/cast/src/cmd/tip20/mine.rs)
- [crates/cast/src/cmd/tip20/mod.rs](crates/cast/src/cmd/tip20/mod.rs)
- [crates/cast/src/cmd/vaddr/create.rs](crates/cast/src/cmd/vaddr/create.rs)
- [crates/cast/src/cmd/wallet/mod.rs](crates/cast/src/cmd/wallet/mod.rs)
- [crates/cast/src/cmd/wallet/session.rs](crates/cast/src/cmd/wallet/session.rs)
- [crates/cast/src/tx.rs](crates/cast/src/tx.rs)
- [crates/cast/tests/cli/keychain.rs](crates/cast/tests/cli/keychain.rs)
- [crates/cli/src/opts/tempo.rs](crates/cli/src/opts/tempo.rs)
- [crates/cli/src/utils/tempo.rs](crates/cli/src/utils/tempo.rs)
- [crates/common/src/provider/mpp/keys.rs](crates/common/src/provider/mpp/keys.rs)
- [crates/common/src/provider/mpp/ws.rs](crates/common/src/provider/mpp/ws.rs)
- [crates/common/src/tempo/auth.rs](crates/common/src/tempo/auth.rs)
- [crates/common/src/tempo/keystore.rs](crates/common/src/tempo/keystore.rs)
- [crates/common/src/tempo/mod.rs](crates/common/src/tempo/mod.rs)
- [crates/common/src/tempo/registry.rs](crates/common/src/tempo/registry.rs)
- [crates/common/src/tempo/session.rs](crates/common/src/tempo/session.rs)
- [crates/common/src/tempo/session_policy.rs](crates/common/src/tempo/session_policy.rs)
- [crates/common/src/tempo/test_utils.rs](crates/common/src/tempo/test_utils.rs)
- [crates/common/src/tempo/tests.rs](crates/common/src/tempo/tests.rs)
- [crates/forge/src/cmd/create.rs](crates/forge/src/cmd/create.rs)
- [crates/forge/tests/cli/create.rs](crates/forge/tests/cli/create.rs)

</details>



Foundry provides a robust and unified infrastructure for managing Ethereum accounts and signing transactions. This subsystem abstracts the complexities of interacting with diverse key management solutions—ranging from local private keys and encrypted keystores to hardware wallets, cloud-based Key Management Services (KMS), and specialized smart account systems like Tempo.

The infrastructure is designed to be highly flexible, supporting single-signer workflows (typical of `cast send`) and complex multi-signer scenarios (common in `forge script` broadcasts).

## System Architecture

The core of the infrastructure is the `WalletSigner` enum, which acts as a universal interface for all supported signing methods. For operations requiring multiple distinct accounts, the `MultiWallet` container aggregates these signers, allowing the system to resolve the correct signer based on a transaction's `from` address.

### Core Entity Mapping

The following diagram illustrates how high-level wallet concepts map to specific code entities within the Foundry workspace.

**Wallet Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PK["Private Key"]
        KS["Keystore File"]
        HW["Hardware Wallet"]
        Cloud["Cloud KMS"]
        Web["Browser Wallet"]
        Tempo["Tempo Smart Account"]
    end

    subgraph "Code Entity Space"
        WS["WalletSigner (Enum)"]
        MW["MultiWallet (Struct)"]
        WOpts["WalletOpts (Struct)"]
        BWO["BrowserWalletOpts (Struct)"]
        KE["KeyEntry (Tempo Struct)"]
        SE["SessionEntry (Tempo Struct)"]
        
        WS -- "variant" --> PKS["PrivateKeySigner"]
        WS -- "variant" --> LS["LedgerSigner"]
        WS -- "variant" --> TS["TrezorSigner"]
        WS -- "variant" --> AS["AwsSigner"]
        
        MW -- "contains" --> WS
        WOpts -- "produces" --> WS
        BWO -- "produces" --> BWS["BrowserSigner"]
        KE -- "maps to" --> WS
        SE -- "contains" --> SKM["SessionKeyMaterial"]
    end

    PK -.-> PKS
    KS -.-> PKS
    HW -.-> LS
    HW -.-> TS
    Cloud -.-> AS
    Web -.-> BWS
    Tempo -.-> KE
    Tempo -.-> SE
```
Sources: [crates/cast/src/cmd/wallet/mod.rs:21-21](), [crates/common/src/tempo/keystore.rs:56-85](), [crates/common/src/tempo/session.rs:117-141](), [crates/cast/src/tx.rs:23-23]()

## Wallet Types & Signers

Foundry supports a wide array of signing backends. These are unified under the `WalletSigner` enum, which implements the `alloy_signer::Signer` trait.

*   **Local Signers**: Includes raw private keys, BIP39 mnemonics, and encrypted JSON keystores. The `cast wallet` command provides utilities for creating new keys [crates/cast/src/cmd/wallet/mod.rs:43-71](), deriving accounts from mnemonics [crates/cast/src/cmd/wallet/mod.rs:106-118](), and generating vanity addresses [crates/cast/src/cmd/wallet/mod.rs:89-91]().
*   **Hardware Wallets**: Native support for Ledger and Trezor devices via HID, often configured via `WalletOpts` [crates/cast/src/tx.rs:23-23]().
*   **Cloud KMS**: Support for AWS KMS, Google Cloud KMS, and Turnkey for enterprise-grade key management.
*   **Tempo Signers**: Specialized support for the Tempo network, including `KeyEntry` for smart account access keys [crates/common/src/tempo/keystore.rs:56-85]() and temporary session keys managed via `SessionEntry` [crates/common/src/tempo/session.rs:117-141]().

Configuration for these signers is typically handled via `WalletOpts`, which parses CLI arguments into the appropriate signer configuration [crates/cast/src/cmd/wallet/mod.rs:101-101]().

For details, see [Wallet Types & Signers](#6.1).

Sources: [crates/cast/src/cmd/wallet/mod.rs:39-152](), [crates/common/src/tempo/keystore.rs:26-42](), [crates/common/src/tempo/session.rs:23-31](), [crates/cast/src/tx.rs:28-58]()

## Multi-Wallet & Broadcast Signing

In complex scenarios, such as `forge script`, multiple signers may be required to execute different parts of a script. The `MultiWallet` struct serves as a registry for these signers.

### Signing Flow

When a transaction needs to be signed (e.g., during a `broadcast` or `cast send`), the system resolves the sender using `SenderKind` [crates/cast/src/tx.rs:110-118](). If a signer is available, it is used to sign the transaction request before submission via `CastTxSender` [crates/cast/src/tx.rs:212-220]().

For Tempo-specific transactions, the system can also resolve signers from a local `keys.toml` file [crates/common/src/tempo/keystore.rs:140-149]() or use a live session identified by a `session_id` [crates/cli/src/opts/tempo.rs:26-32]().

**Multi-Wallet Resolution Flow**
```mermaid
sequenceDiagram
    participant B as Broadcast/Send Logic
    participant MW as MultiWallet
    participant TR as TempoRegistry
    participant WS as WalletSigner
    
    B->>MW: resolve_signer(from_address)
    Note over MW: Check CLI-provided signers
    MW-->>B: Option<WalletSigner>
    
    alt Signer Not Found in MultiWallet
        B->>TR: read_tempo_keys_file()
        TR-->>B: KeysFile
        B->>B: Find KeyEntry for address
        B->>WS: create_from_key_entry()
    end
    
    B->>WS: sign_transaction(tx)
    WS-->>B: Signature
```

For details, see [Multi-Wallet & Broadcast Signing](#6.2).

Sources: [crates/cast/src/tx.rs:121-155](), [crates/common/src/tempo/keystore.rs:168-180](), [crates/cast/src/cmd/send.rs:112-119](), [crates/cli/src/opts/tempo.rs:26-32]()

## Implementation Details

The wallet infrastructure heavily leverages the `alloy-rs` ecosystem for low-level cryptographic operations and trait definitions, such as `EthereumWallet` [crates/cast/src/cmd/send.rs:6-6]().

| Component | Responsibility | Key Files |
| :--- | :--- | :--- |
| **WalletSigner** | Unified enum for all signing backends. | `foundry-wallets` crate |
| **MultiWallet** | Manages a collection of signers for multi-account scripts. | `foundry-wallets` crate |
| **WalletOpts** | CLI argument parsing for single-signer commands. | `crates/foundry-wallets/src/opts.rs` |
| **Tempo Keystore** | Manages smart account access keys in `keys.toml`. | [crates/common/src/tempo/keystore.rs]() |
| **Session Registry** | Lifecycle management for temporary session keys in `sessions.toml`. | [crates/common/src/tempo/session.rs]() |
| **CastTxBuilder** | Orchestrates transaction construction and sender resolution. | [crates/cast/src/tx.rs]() |

Sources: [crates/cast/src/cmd/wallet/mod.rs:38-40](), [crates/common/src/tempo/mod.rs:21-32](), [crates/cast/src/tx.rs:195-210](), [crates/common/src/tempo/session.rs:15-18]()

---

# Page: Wallet Types & Signers

# Wallet Types & Signers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/tempo-check.sh](.github/scripts/tempo-check.sh)
- [.github/scripts/tempo-deploy.sh](.github/scripts/tempo-deploy.sh)
- [.github/scripts/tempo-wallet.sh](.github/scripts/tempo-wallet.sh)
- [crates/cast/src/cmd/tempo.rs](crates/cast/src/cmd/tempo.rs)
- [crates/cast/src/cmd/tempo_policy_args.rs](crates/cast/src/cmd/tempo_policy_args.rs)
- [crates/cast/src/cmd/wallet/list.rs](crates/cast/src/cmd/wallet/list.rs)
- [crates/cast/src/cmd/wallet/mod.rs](crates/cast/src/cmd/wallet/mod.rs)
- [crates/cast/src/cmd/wallet/session.rs](crates/cast/src/cmd/wallet/session.rs)
- [crates/cast/src/cmd/wallet/vanity.rs](crates/cast/src/cmd/wallet/vanity.rs)
- [crates/cast/tests/cli/keychain.rs](crates/cast/tests/cli/keychain.rs)
- [crates/cli/src/utils/tempo.rs](crates/cli/src/utils/tempo.rs)
- [crates/common/src/provider/mpp/keys.rs](crates/common/src/provider/mpp/keys.rs)
- [crates/common/src/provider/mpp/ws.rs](crates/common/src/provider/mpp/ws.rs)
- [crates/common/src/tempo/auth.rs](crates/common/src/tempo/auth.rs)
- [crates/common/src/tempo/keystore.rs](crates/common/src/tempo/keystore.rs)
- [crates/common/src/tempo/registry.rs](crates/common/src/tempo/registry.rs)
- [crates/common/src/tempo/session.rs](crates/common/src/tempo/session.rs)
- [crates/common/src/tempo/session_policy.rs](crates/common/src/tempo/session_policy.rs)
- [crates/common/src/tempo/test_utils.rs](crates/common/src/tempo/test_utils.rs)

</details>



Foundry provides a unified infrastructure for Ethereum signing through the `foundry-wallets` crate. This system abstracts away the complexities of different signing methods—ranging from local private keys and encrypted keystores to hardware wallets, cloud-based Key Management Services (KMS), and the Tempo network—into a single `WalletSigner` interface.

## WalletSigner Enum

The core of the signing infrastructure is the `WalletSigner` enum. It acts as a polymorphic wrapper around various specialized signer implementations from the `alloy-rs` ecosystem.

| Variant | Underlying Type | Description |
| :--- | :--- | :--- |
| `Local` | `PrivateKeySigner` | Raw private keys, mnemonics, or decrypted keystores. |
| `Ledger` | `LedgerSigner` | Integration with Ledger hardware wallets via HID. |
| `Trezor` | `TrezorSigner` | Integration with Trezor hardware wallets. |
| `Aws` | `AwsSigner` | Remote signing via AWS Key Management Service. |
| `Gcp` | `GcpSigner` | Remote signing via Google Cloud Key Management Service. |
| `Turnkey` | `TurnkeySigner` | Remote signing via Turnkey API. |
| `TempoAccessKey` | `TempoAccessKeyConfig` | Specialized signer for Tempo Layer-2 access keys. |

### Implementation Details
The `WalletSigner` implementation leverages `async-trait` to provide a unified signing interface. It includes factory methods for each variant, such as `from_ledger_path`, `from_aws`, and `from_private_key` [crates/wallets/src/signer.rs:52-155]().

The `available_senders` function is a critical utility that allows Foundry to discover which addresses a signer can control. For hardware wallets like Ledger and Trezor, it iterates through both "Live" and "Legacy" derivation paths up to a specified maximum index to find active accounts [crates/wallets/src/signer.rs:165-204]().

**Sources:** [crates/wallets/src/signer.rs:34-50](), [crates/wallets/src/signer.rs:165-204](), [crates/common/src/tempo/session.rs:7-7]()

---

## Wallet Configuration & CLI Options

Foundry uses two primary structures to handle wallet configuration from the CLI: `WalletOpts` for single-signer operations (like `cast send`) and `MultiWalletOpts` for multi-signer scenarios (like `forge script`).

### WalletOpts
`WalletOpts` defines the standard CLI flags for specifying a signer. It includes logic to resolve the final `WalletSigner` by checking flags in a specific priority order:
1. Hardware Wallets (`--ledger`, `--trezor`)
2. Cloud KMS (`--aws`, `--gcp`, `--turnkey`)
3. Raw Private Keys or Mnemonics (`--private-key`, `--mnemonic-path`)
4. Keystores (`--keystore`, `--account`)

### Tempo Wallet Integration
For the Tempo network, `WalletOpts` includes a `TempoOpts` field which manages specific L2 features like `--tempo.fee-token`, `--tempo.nonce-key` (for 2D nonces), and `--tempo.lane` (aliased nonce keys) [crates/cli/src/utils/tempo.rs:20-43]().

**Sources:** [crates/wallets/src/opts.rs:18-105](), [crates/wallets/src/opts.rs:116-185](), [crates/cli/src/utils/tempo.rs:1-30]()

---

## Signer Initialization Flow

The following diagram illustrates how CLI options are transformed into active `WalletSigner` instances.

### Logic Flow: CLI to Signer
```mermaid
graph TD
    subgraph "CLI Inputs"
        A["WalletOpts / MultiWalletOpts"]
    end

    subgraph "Resolution Logic (WalletOpts::signer)"
        B{Which Flag?}
        C["utils::create_ledger_signer"]
        D["utils::create_trezor_signer"]
        E["WalletSigner::from_aws"]
        F["utils::create_keystore_signer"]
        G["RawWalletOpts::signer"]
        T["tempo::ensure_access_key"]
    end

    subgraph "Entity Space: WalletSigner"
        H["WalletSigner::Ledger"]
        I["WalletSigner::Trezor"]
        J["WalletSigner::Aws"]
        K["WalletSigner::Local"]
        L["WalletSigner::TempoAccessKey"]
    end

    A --> B
    B -- "--ledger" --> C
    B -- "--trezor" --> D
    B -- "--aws" --> E
    B -- "--keystore" --> F
    B -- "--private-key" --> G
    B -- "cast tempo login" --> T

    C --> H
    D --> I
    E --> J
    F --> K
    G --> K
    T --> L
```
**Sources:** [crates/wallets/src/opts.rs:108-189](), [crates/common/src/tempo/auth.rs:102-174]()

---

## Private Keys & Keystores

### RawWallet & Mnemonics
`RawWalletOpts` handles direct cryptographic material. It supports:
- **Private Keys**: Provided as hex strings or via interactive prompts.
- **Mnemonics**: Derived using BIP39 standards. Users can specify a `mnemonic_path`, `mnemonic_index`, and `hd_path` (derivation path) [crates/wallets/src/wallet_multi/mod.rs:121-153]().
- **New Mnemonics**: `cast wallet new-mnemonic` generates random BIP39 phrases using `MnemonicBuilder` [crates/cast/src/cmd/wallet/mod.rs:75-87]().

### Keystore Management
Foundry follows the standard Ethereum keystore (Web3 secret storage) format.
- **Location**: Default keystores are stored in `~/.foundry/keystores/` [crates/cast/src/cmd/wallet/list.rs:132]().
- **Interactive Decryption**: If a password is not provided via `--password` or `--password-file`, Foundry triggers a secure interactive prompt [crates/wallets/src/opts.rs:148-159]().
- **Creation**: `cast wallet new` creates a random keypair and can write it to an encrypted JSON keystore file [crates/cast/src/cmd/wallet/mod.rs:43-71]().

**Sources:** [crates/wallets/src/opts.rs:32-72](), [crates/cast/src/cmd/wallet/list.rs:128-163](), [crates/cast/src/cmd/wallet/mod.rs:43-87]()

---

## Tempo Session Management

Tempo introduces a temporary session-based signing mechanism where a root account authorizes a session key for a specific duration and scope.

### Session Lifecycle
- **Creation**: `cast wallet session create` generates a temporary `SessionEntry` with an expiration timestamp and a `CallScope` (restricting which targets/selectors the key can call) [crates/cast/src/cmd/wallet/session.rs:152-176]().
- **Storage**: Sessions are persisted in `$TEMPO_HOME/wallet/sessions.toml` [crates/common/src/tempo/session.rs:15]().
- **Revocation**: Sessions can be revoked on-chain or cleared locally using `cast wallet session revoke` [crates/cast/src/cmd/wallet/session.rs:179-194]().

### Session State Machine
```mermaid
stateDiagram-v2
    [*] --> Pending: session create
    Pending --> Active: On-chain provision
    Active --> Revoking: session revoke
    Revoking --> Revoked: Chain confirmation
    Active --> Expired: Time > expiry
    Active --> Failed: Provision error
    Revoked --> [*]
    Expired --> [*]
```
**Sources:** [crates/common/src/tempo/session.rs:23-33](), [crates/cast/src/cmd/wallet/session.rs:101-146]()

---

## Vanity Address Generation

The `cast wallet vanity` command allows generating private keys that derive to addresses matching a specific pattern [crates/cast/src/cmd/wallet/vanity.rs:24-49]().

### Technical Flow
1. **Pattern Parsing**: Supports exact hex prefixes/suffixes or regex patterns [crates/cast/src/cmd/wallet/vanity.rs:77-93]().
2. **Parallel Search**: Uses `rayon` to perform high-performance CPU-based generation across multiple threads [crates/cast/src/cmd/wallet/vanity.rs:9-10]().
3. **Matcher Logic**: Different matchers like `HexMatcher`, `RegexMatcher`, and `LeftExactRightRegexMatcher` are used to validate generated addresses [crates/cast/src/cmd/wallet/vanity.rs:108-142]().
4. **Contract Addresses**: Can also search for vanity contract addresses by specifying a `nonce` [crates/cast/src/cmd/wallet/vanity.rs:37]().

**Sources:** [crates/cast/src/cmd/wallet/vanity.rs:73-173](), [crates/cast/src/cmd/wallet/vanity.rs:193-195]()

---

## Error Handling

The `WalletSignerError` enum unifies errors from all underlying alloy signers. This ensures that hardware wallet disconnects, KMS permission issues, and incorrect keystore passwords are all handled gracefully by the Foundry CLI tools.

**Sources:** [crates/wallets/src/error.rs:29-57]()

---

# Page: Multi-Wallet & Broadcast Signing

# Multi-Wallet & Broadcast Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cast/src/cmd/batch_mktx.rs](crates/cast/src/cmd/batch_mktx.rs)
- [crates/cast/src/cmd/batch_send.rs](crates/cast/src/cmd/batch_send.rs)
- [crates/cast/src/cmd/erc20.rs](crates/cast/src/cmd/erc20.rs)
- [crates/cast/src/cmd/keychain.rs](crates/cast/src/cmd/keychain.rs)
- [crates/cast/src/cmd/mktx.rs](crates/cast/src/cmd/mktx.rs)
- [crates/cast/src/cmd/send.rs](crates/cast/src/cmd/send.rs)
- [crates/cast/src/cmd/tip20/mine.rs](crates/cast/src/cmd/tip20/mine.rs)
- [crates/cast/src/cmd/tip20/mod.rs](crates/cast/src/cmd/tip20/mod.rs)
- [crates/cast/src/cmd/vaddr/create.rs](crates/cast/src/cmd/vaddr/create.rs)
- [crates/cast/src/tx.rs](crates/cast/src/tx.rs)
- [crates/cli/src/opts/tempo.rs](crates/cli/src/opts/tempo.rs)
- [crates/common/src/tempo/mod.rs](crates/common/src/tempo/mod.rs)
- [crates/common/src/tempo/tests.rs](crates/common/src/tempo/tests.rs)
- [crates/forge/src/cmd/create.rs](crates/forge/src/cmd/create.rs)
- [crates/forge/tests/cli/create.rs](crates/forge/tests/cli/create.rs)
- [crates/script-sequence/src/transaction.rs](crates/script-sequence/src/transaction.rs)
- [crates/script/Cargo.toml](crates/script/Cargo.toml)
- [crates/script/src/broadcast.rs](crates/script/src/broadcast.rs)
- [crates/script/src/build.rs](crates/script/src/build.rs)
- [crates/script/src/execute.rs](crates/script/src/execute.rs)
- [crates/script/src/lib.rs](crates/script/src/lib.rs)
- [crates/script/src/runner.rs](crates/script/src/runner.rs)
- [crates/script/src/simulate.rs](crates/script/src/simulate.rs)
- [crates/script/src/transaction.rs](crates/script/src/transaction.rs)

</details>



Multi-Wallet and Broadcast Signing infrastructure in Foundry enables `forge script` to manage multiple signers simultaneously. This system allows a single script to orchestrate transactions from different accounts (e.g., a deployer and a governance multisig) across multiple chains while providing a unified interface for signing, whether via local keys, hardware wallets, cloud KMS, or browser-based providers.

## MultiWallet Architecture

The signing infrastructure aggregates various `WalletSigner` implementations. It handles the lookup mechanism to resolve the correct signer for a given Ethereum address during script execution and broadcasting.

### Signer Resolution

When a script emits a broadcastable transaction (via `vm.broadcast()` or `vm.startBroadcast()`), the system identifies which signer owns the `from` address. The system maintains a map of addresses to signers via the `Wallets` struct.

| Component | Responsibility |
| --- | --- |
| `Wallets` | A container for active signers used by the EVM cheatcode inspector. [crates/script/src/lib.rs:58-61]() |
| `WalletSigner` | An enum wrapping `PrivateKeySigner`, `Ledger`, `Trezor`, `Aws`, `Gcp`, and `Turnkey` signers. [crates/script/src/broadcast.rs:51-53]() |
| `MultiWalletOpts` | CLI options for configuring multiple signers. [crates/script/src/build.rs:30-30]() |

### Multi-Wallet Data Flow

The following diagram illustrates how signers are resolved and transactions are prepared during the broadcast phase.

**Signer Resolution and Preparation Flow**
```mermaid
graph TD
    subgraph "ScriptExecution [crates/script/src/execute.rs]"
        A["BroadcastableTransaction"] -- "from: Address" --> B["Wallets Container"]
    end

    subgraph "MultiWalletResolution [crates/script/src/lib.rs]"
        B -- "find_signer(address)" --> E["WalletSigner"]
    end

    subgraph "BroadcastPreparation [crates/script/src/broadcast.rs]"
        E --> Prep["SendTransactionKind::prepare"]
        Prep -- "Sync Nonce" --> P1["provider.get_transaction_count"]
        Prep -- "Estimate Gas" --> P2["estimate_gas"]
        Prep -- "Tempo Auth" --> P3["prepare_access_key_authorization"]
    end

    subgraph "SignerTypes [foundry_wallets]"
        E -.-> G["PrivateKeySigner"]
        E -.-> H["Hardware (Ledger/Trezor)"]
        E -.-> I["Cloud KMS (AWS/GCP)"]
        E -.-> J["Tempo Access Key"]
    end
```
Sources: [crates/script/src/broadcast.rs:92-133](), [crates/script/src/execute.rs:45-51](), [crates/script/src/lib.rs:58-61](), [crates/script/src/build.rs:38-57]()

## WalletBrowserSigner

The `BrowserSigner` (accessible via `--browser`) allows users to sign script transactions using browser-based wallets (e.g., MetaMask).

### Implementation Details
- **State Management**: The `LinkedState` and `PreExecutionState` structs hold an optional `browser_wallet` for the target network. [crates/script/src/execute.rs:45-51](), [crates/script/src/execute.rs:98-105]()
- **Transaction Kind**: During broadcast, browser-based transactions are wrapped in `SendTransactionKind::Browser`. [crates/script/src/broadcast.rs:97-97]()
- **Execution Integration**: The `PreExecutionState` carries the `BrowserSigner` through the execution pipeline to ensure it is available for simulation and broadcast. [crates/script/src/execute.rs:102-102]()

Sources: [crates/script/src/execute.rs:45-105](), [crates/script/src/broadcast.rs:92-100]()

## Tempo Session & Access Keys

Foundry includes advanced signing infrastructure for the Tempo network, involving `TempoAccessKeyConfig` and session-based signing.

- **Session Signers**: `has_available_script_signers` checks if the required signers for a script resume are available, including Tempo session signers resolved from `$TEMPO_HOME/wallet/sessions.toml`. [crates/script/src/build.rs:38-57]()
- **Access Key Authorization**: Transactions can be sent using an `AccessKey`, which requires preparing authorizations on-chain via the `prepare_access_key_authorization` call within the transaction preparation logic. [crates/script/src/broadcast.rs:99-100](), [crates/script/src/broadcast.rs:172-180]()
- **Keychain Management**: The `cast keychain` command provides tools to authorize, revoke, and inspect these keys via the `AccountKeychain` precompile. [crates/cast/src/cmd/keychain.rs:65-190]()

Sources: [crates/script/src/broadcast.rs:92-180](), [crates/script/src/build.rs:33-57](), [crates/cast/src/cmd/keychain.rs:65-190]()

## EIP-7702 Delegation Flow

Foundry supports EIP-7702, allowing scripts to sign and attach delegation designations.

### Sign-and-Attach
During simulation and broadcast preparation, authorizations are handled within the transaction pipeline.

- **Simulation**: The `simulate` method in `ScriptRunner` accepts an `authorization_list` to reflect EIP-7702 behavior. [crates/script/src/simulate.rs:141-141]()
- **Metadata Filling**: `ScriptTransactionBuilder` populates transaction metadata, ensuring EIP-7702 authorizations are preserved for the broadcast. [crates/script/src/simulate.rs:72-84]()
- **Validation**: Cast ensures EIP-7702 transactions are not used for contract creation (CREATE) as they require a mandatory target. [crates/cast/src/cmd/send.rs:167-171]()

Sources: [crates/script/src/simulate.rs:58-143](), [crates/cast/src/cmd/send.rs:167-171]()

## Broadcast Signing Pipeline

The transition from an executed script to a signed on-chain transaction follows a pipeline: `PreSimulationState` -> `FilledTransactionsState` -> `BundledState`.

### Signing Process

Transactions are prepared and signed just-in-time during the broadcast phase. The `SendTransactionKind` enum determines the signing strategy.

**Transaction Preparation Logic**
```mermaid
graph TD
    subgraph "SendTransactionKindVariants [crates/script/src/broadcast.rs]"
        TK_U["Unlocked"]
        TK_R["Raw (EthereumWallet)"]
        TK_B["Browser (BrowserSigner)"]
        TK_A["AccessKey (WalletSigner + Tempo)"]
        TK_S["Signed (TxEnvelope)"]
    end

    TK_R -- "prepare()" --> P_R["Estimate Gas & Sync Nonce"]
    TK_A -- "prepare()" --> P_A["Attach Key Auth & Sponsor"]
    
    P_R --> SEND["Broadcaster submission"]
    P_A --> SEND
    TK_S --> SEND
```
Sources: [crates/script/src/broadcast.rs:92-188]()

### Key Functions

| Function | File:Lines | Description |
| --- | --- | --- |
| `prepare` | [crates/script/src/broadcast.rs:115-188]() | Synchronizes nonces, re-estimates gas, and attaches Tempo authorizations/sponsors. |
| `fill_metadata` | [crates/script/src/simulate.rs:58-104]() | Converts EVM transactions into `TransactionWithMetadata` with ABI-decoded arguments. |
| `setup` | [crates/script/src/runner.rs:60-176]() | Deploys libraries and creates initial `BroadcastableTransaction` entries. |
| `estimate_gas` | [crates/script/src/broadcast.rs:60-78]() | Re-estimates gas limit via RPC provider with a multiplier. |

### Sequential vs. Batch Signing
- **Sequential**: When `sequential_broadcast` is true (e.g., via `--slow`), Foundry verifies the provider's nonce matches the expected transaction nonce before proceeding, retrying up to 5 times. [crates/script/src/broadcast.rs:141-170]()
- **Tempo Batching**: If `--batch` is enabled, transactions are collected and sent as a single atomic Tempo transaction (type 0x76). [crates/script/src/lib.rs:145-151]()

Sources: [crates/script/src/broadcast.rs:1-188](), [crates/script/src/simulate.rs:1-104](), [crates/script/src/lib.rs:141-151]()

---

# Page: Tempo Network Integration

# 7. Tempo Network Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.github/TEMPO_NIGHTLY_FAILURE_TEMPLATE.md](.github/TEMPO_NIGHTLY_FAILURE_TEMPLATE.md)
- [.github/scripts/bump-tempo.sh](.github/scripts/bump-tempo.sh)
- [.github/workflows/bump-tempo.yml](.github/workflows/bump-tempo.yml)
- [.github/workflows/ci-mpp.yml](.github/workflows/ci-mpp.yml)
- [.github/workflows/ci-tempo.yml](.github/workflows/ci-tempo.yml)
- [crates/anvil/src/eth/backend/tempo.rs](crates/anvil/src/eth/backend/tempo.rs)
- [crates/anvil/tests/it/tempo.rs](crates/anvil/tests/it/tempo.rs)
- [crates/cast/src/cmd/batch_mktx.rs](crates/cast/src/cmd/batch_mktx.rs)
- [crates/cast/src/cmd/batch_send.rs](crates/cast/src/cmd/batch_send.rs)
- [crates/cast/src/cmd/erc20.rs](crates/cast/src/cmd/erc20.rs)
- [crates/cast/src/cmd/keychain.rs](crates/cast/src/cmd/keychain.rs)
- [crates/cast/src/cmd/mktx.rs](crates/cast/src/cmd/mktx.rs)
- [crates/cast/src/cmd/send.rs](crates/cast/src/cmd/send.rs)
- [crates/cast/src/cmd/tempo.rs](crates/cast/src/cmd/tempo.rs)
- [crates/cast/src/cmd/tempo_policy_args.rs](crates/cast/src/cmd/tempo_policy_args.rs)
- [crates/cast/src/cmd/tip20/mine.rs](crates/cast/src/cmd/tip20/mine.rs)
- [crates/cast/src/cmd/tip20/mod.rs](crates/cast/src/cmd/tip20/mod.rs)
- [crates/cast/src/cmd/vaddr/create.rs](crates/cast/src/cmd/vaddr/create.rs)
- [crates/cast/src/cmd/wallet/mod.rs](crates/cast/src/cmd/wallet/mod.rs)
- [crates/cast/src/cmd/wallet/session.rs](crates/cast/src/cmd/wallet/session.rs)
- [crates/cast/src/tx.rs](crates/cast/src/tx.rs)
- [crates/cast/tests/cli/keychain.rs](crates/cast/tests/cli/keychain.rs)
- [crates/cheatcodes/src/tempo.rs](crates/cheatcodes/src/tempo.rs)
- [crates/cli/src/opts/tempo.rs](crates/cli/src/opts/tempo.rs)
- [crates/cli/src/utils/tempo.rs](crates/cli/src/utils/tempo.rs)
- [crates/common/src/provider/mpp/keys.rs](crates/common/src/provider/mpp/keys.rs)
- [crates/common/src/provider/mpp/ws.rs](crates/common/src/provider/mpp/ws.rs)
- [crates/common/src/tempo/auth.rs](crates/common/src/tempo/auth.rs)
- [crates/common/src/tempo/keystore.rs](crates/common/src/tempo/keystore.rs)
- [crates/common/src/tempo/mod.rs](crates/common/src/tempo/mod.rs)
- [crates/common/src/tempo/registry.rs](crates/common/src/tempo/registry.rs)
- [crates/common/src/tempo/session.rs](crates/common/src/tempo/session.rs)
- [crates/common/src/tempo/session_policy.rs](crates/common/src/tempo/session_policy.rs)
- [crates/common/src/tempo/test_utils.rs](crates/common/src/tempo/test_utils.rs)
- [crates/common/src/tempo/tests.rs](crates/common/src/tempo/tests.rs)
- [crates/evm/core/src/bytecode.rs](crates/evm/core/src/bytecode.rs)
- [crates/evm/core/src/evm/eth.rs](crates/evm/core/src/evm/eth.rs)
- [crates/evm/core/src/evm/mod.rs](crates/evm/core/src/evm/mod.rs)
- [crates/evm/core/src/evm/op.rs](crates/evm/core/src/evm/op.rs)
- [crates/evm/core/src/evm/tempo.rs](crates/evm/core/src/evm/tempo.rs)
- [crates/evm/core/src/tempo.rs](crates/evm/core/src/tempo.rs)
- [crates/evm/hardforks/Cargo.toml](crates/evm/hardforks/Cargo.toml)
- [crates/evm/hardforks/src/lib.rs](crates/evm/hardforks/src/lib.rs)
- [crates/forge/src/cmd/create.rs](crates/forge/src/cmd/create.rs)
- [crates/forge/tests/cli/create.rs](crates/forge/tests/cli/create.rs)
- [crates/forge/tests/cli/test_cmd/spec.rs](crates/forge/tests/cli/test_cmd/spec.rs)
- [crates/forge/tests/fixtures/TempoImplicitApproval.t.sol](crates/forge/tests/fixtures/TempoImplicitApproval.t.sol)
- [crates/script/src/wallet_session.rs](crates/script/src/wallet_session.rs)

</details>



Foundry provides first-class support for the **Tempo Layer-2 network**, a payment-native protocol that introduces significant architectural shifts from standard Ethereum. This integration extends across the entire Foundry suite, enabling developers to build, test, and interact with Tempo-specific primitives like Account Abstraction (AA), sponsored transactions, and TIP-20 fee tokens.

## Overview of Tempo Support

Tempo differs from Ethereum by treating accounts as smart contracts by default and introducing a multi-dimensional transaction model. Foundry integrates these features by extending the core transaction builders and providing specialized CLI subcommands.

### Key Architectural Differences
*   **Account Abstraction (AA):** Transactions can be authorized by various key types (secp256k1, P256, WebAuthn) and managed via an on-chain `AccountKeychain` [crates/cast/src/cmd/keychain.rs:35-46]().
*   **TIP-20 Fee Tokens:** Gas fees can be paid in native stablecoins (e.g., PathUSD, AlphaUSD) rather than just a single native gas asset [crates/common/src/tempo/mod.rs:64-71]().
*   **2D Nonces:** Tempo uses parallelizable nonces (nonce keys), allowing a single account to send multiple independent transaction streams [crates/cli/src/opts/tempo.rs:56-62]().
*   **Sponsored Transactions:** Transactions support a separate `fee_payer` signature, allowing third parties to cover gas costs [crates/cli/src/opts/tempo.rs:88-103]().

### System Architecture Diagram
The following diagram illustrates how Tempo-specific logic is injected into the standard Foundry transaction flow.

**Tempo Transaction Flow**
```mermaid
graph TD
    subgraph "CLI Layer (cast/forge)"
        A["SendTxArgs"] -- "detects --tempo" --> B["run_generic<TempoNetwork>"]
        B --> C["CastTxBuilder"]
    end

    subgraph "Common Logic (foundry-common)"
        C --> D["FoundryTransactionBuilder"]
        D --> E["resolve_and_set_fee_token"]
        D --> F["resolve_tempo_sponsor_signer"]
    end

    subgraph "Network Layer (tempo-alloy)"
        E --> G["TempoNetwork (Type 0x76)"]
        F --> G
        G --> H["RelayConnector"]
    end

    subgraph "Execution Layer (anvil/revm)"
        H --> I["Anvil Tempo Mode"]
        I --> J["TempoHardfork"]
        J --> K["Tempo Precompiles"]
    end
```
**Sources:** [crates/cast/src/cmd/send.rs:106-119](), [crates/common/src/tempo/mod.rs:77-86](), [crates/cli/src/opts/tempo.rs:1-9](), [crates/evm/hardforks/src/lib.rs:24-31]()

---

## Tempo Core Concepts

The integration relies on several core primitives defined in `foundry-common` and `foundry-evm`.

### TIP-20 Fee Tokens
Unlike standard chains, Tempo transactions (Type `0x76`) explicitly define a `fee_token` address. Foundry includes logic to automatically infer the correct fee token by inspecting the transaction's target or the user's on-chain settings in the `FeeManager` precompile [crates/common/src/tempo/mod.rs:99-115]().

### 2D Nonces and Lanes
Tempo allows transactions to be executed in parallel by using a `nonce_key`. Foundry supports this via the `--tempo.nonce-key` flag or a more user-friendly `--tempo.lane` system, which maps friendly names (like `deploy` or `swap`) to specific keys using a `tempo.lanes.toml` file [crates/cli/src/opts/tempo.rs:56-86]().

### Account Keychain & Session Keys
Tempo's security model uses an `AccountKeychain` precompile for managing access keys. Foundry implements "Session Keys"—temporary keys with restricted permissions (scopes and spending limits) stored locally in `~/.tempo/wallet/sessions.toml` [crates/cast/src/cmd/keychain.rs:63-67](), [crates/common/src/tempo/session.rs:1-10]().

For details on these primitives, see **[Tempo Core Concepts](#7.1)**.

---

## Tempo Tooling (cast & forge)

Foundry tools are augmented with subcommands and flags to handle Tempo's unique transaction lifecycle.

### Cast Extensions
`cast` includes several Tempo-specific subcommand groups:
*   `cast wallet session`: Manages the lifecycle of temporary access keys, including creation, authorization on-chain, and cleanup [crates/cast/src/cmd/wallet/mod.rs:35-37]().
*   `cast keychain`: Direct interface for the `AccountKeychain` precompile to inspect or modify on-chain key state [crates/cast/src/cmd/keychain.rs:68-80]().
*   `cast tip20`: Utilities for interacting with TIP-20 tokens and the `TIP20Factory` [crates/cast/src/cmd/tip20/mod.rs:1-10]().
*   `cast vaddr`: Support for TIP-1022 Virtual Addresses [crates/cast/src/cmd/vaddr/create.rs:1-10]().

### Forge & Anvil Integration
*   **Forge Script:** Supports Tempo sessions, allowing scripts to broadcast transactions using temporary session keys instead of root private keys [crates/script/src/wallet_session.rs:1-15]().
*   **Anvil:** Includes a specialized Tempo mode (`--tempo`) that initializes the environment with Tempo precompiles, TIP-20 genesis tokens (PathUSD, AlphaUSD, etc.), and enforces Tempo-specific validation rules like native value rejection [crates/anvil/tests/it/tempo.rs:1-8]().

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Command Entities"
        C1["cast wallet session"] --> E1["SessionArgs"]
        C2["cast keychain"] --> E2["KeychainSubcommand"]
        C3["cast send --tempo.*"] --> E3["TempoOpts"]
    end

    subgraph "Core Logic Entities"
        E1 --> L1["crates/common/src/tempo/session.rs"]
        E2 --> L2["crates/cast/src/cmd/keychain.rs"]
        E3 --> L3["crates/cli/src/opts/tempo.rs"]
    end

    subgraph "EVM Entities"
        L3 --> EVM1["TempoHardfork"]
        EVM1 --> EVM2["ACCOUNT_KEYCHAIN_ADDRESS"]
        EVM1 --> EVM3["TIP_FEE_MANAGER_ADDRESS"]
    end
```
**Sources:** [crates/cast/src/cmd/wallet/session.rs:1-10](), [crates/cast/src/cmd/keychain.rs:68-71](), [crates/cli/src/opts/tempo.rs:24-26](), [crates/evm/hardforks/src/lib.rs:188-197](), [crates/anvil/tests/it/tempo.rs:39-45]()

For details on CLI usage and transport layers, see **[Tempo Tooling (cast & forge)](#7.2)**.

---

## Hardfork and Network Support

Foundry treats Tempo as a first-class network type alongside Ethereum and Optimism.

| Entity | Description | Location |
| :--- | :--- | :--- |
| `FoundryHardfork::Tempo` | Enum variant for Tempo-specific hardforks (e.g., T1, T2, T3). | [crates/evm/hardforks/src/lib.rs:30]() |
| `TempoNetwork` | Alloy network implementation for Tempo's Type 0x76 transactions. | [crates/cast/src/cmd/send.rs:25-26]() |
| `TempoHardfork` | Mapping of Tempo hardforks to `revm` Spec IDs. | [crates/evm/hardforks/src/lib.rs:194]() |
| `TEMPO_PRECOMPILE_ADDRESSES` | List of addresses for Tempo's payment and identity precompiles. | [crates/anvil/tests/it/tempo.rs:32-36]() |

**Sources:** [crates/evm/hardforks/src/lib.rs:24-31](), [crates/cast/src/cmd/send.rs:106-119](), [crates/anvil/tests/it/tempo.rs:32-36]()

---

# Page: Tempo Core Concepts

# Tempo Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/anvil/Cargo.toml](crates/anvil/Cargo.toml)
- [crates/anvil/src/eth/backend/tempo.rs](crates/anvil/src/eth/backend/tempo.rs)
- [crates/anvil/tests/it/tempo.rs](crates/anvil/tests/it/tempo.rs)
- [crates/cast/Cargo.toml](crates/cast/Cargo.toml)
- [crates/cast/src/cmd/mod.rs](crates/cast/src/cmd/mod.rs)
- [crates/cast/src/cmd/receive_policy.rs](crates/cast/src/cmd/receive_policy.rs)
- [crates/cast/src/cmd/tip20/create.rs](crates/cast/src/cmd/tip20/create.rs)
- [crates/cast/src/cmd/tip20/logo.rs](crates/cast/src/cmd/tip20/logo.rs)
- [crates/cast/src/cmd/tip403.rs](crates/cast/src/cmd/tip403.rs)
- [crates/cast/src/tempo.rs](crates/cast/src/tempo.rs)
- [crates/cast/tests/cli/tempo.rs](crates/cast/tests/cli/tempo.rs)
- [crates/cheatcodes/src/tempo.rs](crates/cheatcodes/src/tempo.rs)
- [crates/chisel/Cargo.toml](crates/chisel/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/common/src/lib.rs](crates/common/src/lib.rs)
- [crates/common/src/transactions/builder.rs](crates/common/src/transactions/builder.rs)
- [crates/config/Cargo.toml](crates/config/Cargo.toml)
- [crates/config/src/endpoints.rs](crates/config/src/endpoints.rs)
- [crates/config/src/etherscan.rs](crates/config/src/etherscan.rs)
- [crates/evm/core/src/bytecode.rs](crates/evm/core/src/bytecode.rs)
- [crates/evm/core/src/evm/eth.rs](crates/evm/core/src/evm/eth.rs)
- [crates/evm/core/src/evm/mod.rs](crates/evm/core/src/evm/mod.rs)
- [crates/evm/core/src/evm/op.rs](crates/evm/core/src/evm/op.rs)
- [crates/evm/core/src/evm/tempo.rs](crates/evm/core/src/evm/tempo.rs)
- [crates/evm/core/src/tempo.rs](crates/evm/core/src/tempo.rs)
- [crates/evm/hardforks/Cargo.toml](crates/evm/hardforks/Cargo.toml)
- [crates/evm/hardforks/src/lib.rs](crates/evm/hardforks/src/lib.rs)
- [crates/evm/networks/Cargo.toml](crates/evm/networks/Cargo.toml)
- [crates/evm/networks/src/lib.rs](crates/evm/networks/src/lib.rs)
- [crates/forge/Cargo.toml](crates/forge/Cargo.toml)
- [crates/forge/tests/cli/test_cmd/spec.rs](crates/forge/tests/cli/test_cmd/spec.rs)
- [crates/forge/tests/fixtures/TempoImplicitApproval.t.sol](crates/forge/tests/fixtures/TempoImplicitApproval.t.sol)

</details>



Tempo is a Layer-2 network integration within Foundry that introduces payment-native protocol features. Unlike standard Ethereum-based chains, Tempo incorporates account abstraction primitives directly into the network layer, including native stablecoin fee tokens (TIP-20), multi-dimensional nonces, and session-based authorization policies.

## The Tempo Network Type

In Foundry, Tempo is treated as a first-class `NetworkVariant` [crates/evm/networks/src/lib.rs:104-110](). The integration is managed via the `NetworkConfigs` struct, which enables Tempo-specific EVM behavior, such as custom precompiles and transaction validation logic [crates/evm/networks/src/lib.rs:158-181]().

### Hardforks and Precompiles
Tempo utilizes a distinct hardfork schedule (T1 through T7) defined in `TempoHardfork` [crates/evm/hardforks/src/lib.rs:22](). Each hardfork activates specific precompiles at well-known addresses [crates/evm/networks/src/lib.rs:49-63]():

| Precompile | Address | Activation |
| :--- | :--- | :--- |
| `Nonce` | `0x00...01` | Always |
| `TIP20Factory` | `0x00...03` | Always |
| `TIP403Registry` | `0x00...04` | Always |
| `SignatureVerifier` | `0x00...09` | T3 |
| `TIP20ChannelReserve` | `0x00...0b` | T5 |
| `ReceivePolicyGuard` | `0x00...0c` | T6 |

Sources: [crates/evm/networks/src/lib.rs:32-86](), [crates/evm/hardforks/src/lib.rs:24-40]()

## TIP-20 Fee Tokens

Tempo replaces native ETH for gas payments with TIP-20 tokens, which are protocol-level stablecoins. These tokens are handled by the `TIP20Factory` and `FeeManager` precompiles.

*   **Standard Tokens:** PathUSD, AlphaUSD, BetaUSD, and ThetaUSD [crates/anvil/tests/it/tempo.rs:32-36]().
*   **Payment Logic:** Transactions must specify a `fee_token` address. The sequencer (or Anvil in Tempo mode) validates that the sender has sufficient TIP-20 balance rather than native ETH balance [crates/anvil/tests/it/tempo.rs:205-220]().

Sources: [crates/evm/core/src/tempo.rs:32-36](), [crates/anvil/tests/it/tempo.rs:32-45]()

## 2D Nonce Keys

Tempo introduces "2D nonces" to allow for out-of-order transaction execution across different "streams" or "keys". Instead of a single incrementing scalar, a Tempo nonce consists of:
1.  **Key:** A `U256` value representing a specific sequence of transactions.
2.  **Nonce:** The incrementing value within that specific key.

This allows a single account to send multiple independent transactions simultaneously without blocking one another due to nonce gaps, provided they use different keys.

Sources: [crates/evm/networks/src/lib.rs:33](), [crates/anvil/tests/it/tempo.rs:46-49]()

## Access Key Authorization & Session Policies

Tempo supports native account abstraction through `KeyAuthorization` and session policies managed by the `TIP403Registry`.

### Authorization Flow
Transactions can be authorized by an "Access Key" rather than the account's primary owner key. This is facilitated by:
*   **Session Policies:** Rules defined in the `TIP403Registry` that restrict what an authorized key can do (e.g., maximum spend, allowed contract targets, or expiration time) [crates/anvil/tests/it/tempo.rs:40-45]().
*   **Signature Types:** Tempo transactions support multiple signature schemes, including `PrimitiveSignature` and `AASigned` (Account Abstraction Signed) envelopes [crates/anvil/tests/it/tempo.rs:46-49]().

### Transaction Data Flow
The following diagram illustrates how a Tempo transaction is authorized and validated within the Foundry/Anvil stack.

**Tempo Transaction Authorization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User signs session"]
        Policy["Policy defines limits"]
        Execution["EVM Executes Call"]
    end

    subgraph "Code Entity Space"
        Builder["FoundryTransactionBuilder"]
        TxEnv["TempoTxEnvelope"]
        Registry["TIP403_REGISTRY_ADDRESS"]
        Verifier["SIGNATURE_VERIFIER_ADDRESS"]
        REVM["revm::Handler"]
    end

    User --> Builder
    Builder -- "sets fee_token & nonce_key" --> TxEnv
    Policy --> Registry
    TxEnv -- "validate signature" --> Verifier
    Verifier -- "check session policy" --> Registry
    Registry -- "Success" --> REVM
    REVM --> Execution
```
Sources: [crates/common/src/transactions/builder.rs:1-50](), [crates/anvil/tests/it/tempo.rs:32-50](), [crates/evm/networks/src/lib.rs:19-25]()

## FoundryTransactionBuilder Extensions

The `FoundryTransactionBuilder` in `foundry-common` is extended to support Tempo's unique fields. When the network is detected as Tempo, the builder populates the `TempoTransaction` fields [crates/common/src/transactions/builder.rs:1-100]().

### Key Extensions:
*   **Fee Token:** Sets the TIP-20 token address used for gas.
*   **Nonce Key:** Specifies the 2D nonce bucket.
*   **Key Authorization:** Attaches the session key authorization data to the transaction envelope.
*   **Sponsor Signatures:** Supports sponsored transactions where a third party pays the TIP-20 gas fee.

Sources: [crates/common/src/transactions/builder.rs:1-100](), [crates/cast/src/tempo.rs:1-50]()

## Keystore and Session Management

Foundry manages Tempo sessions through the `foundry-wallets` crate, which includes a `tempo` feature [crates/forge/Cargo.toml:55]().

*   **Session Storage:** Local encrypted keystores can store session keys.
*   **Policy Creation:** `cast` provides subcommands to generate and register session policies on-chain via the `TIP403Registry` [crates/cast/src/cmd/tip403.rs:1-50]().
*   **Virtual Addresses:** Tempo supports "Virtual Addresses" (vaddrs) for accounts that haven't been deployed yet but can receive funds and authorize sessions [crates/cast/src/cmd/mod.rs:1-50]().

### Code Mapping: Wallet to Tempo Primitives

**Wallet and Signer Association**
```mermaid
graph LR
    subgraph "Signer Infrastructure"
        WS["WalletSigner"]
        MW["MultiWallet"]
    end

    subgraph "Tempo Core"
        TT["TempoTransaction"]
        KA["KeyAuthorization"]
        TS["TempoSignature"]
    end

    WS -- "signs" --> TS
    MW -- "provides" --> KA
    KA -- "included in" --> TT
    TS -- "validates" --> TT
```
Sources: [crates/foundry-wallets/src/lib.rs:1-100](), [crates/anvil/tests/it/tempo.rs:46-49](), [crates/common/src/transactions/builder.rs:1-50]()

Sources: [crates/forge/Cargo.toml:55-67](), [crates/cast/Cargo.toml:33-62](), [crates/foundry-wallets/Cargo.toml:1-50]()

---

# Page: Tempo Tooling (cast & forge)

# Tempo Tooling (cast & forge)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.github/TEMPO_NIGHTLY_FAILURE_TEMPLATE.md](.github/TEMPO_NIGHTLY_FAILURE_TEMPLATE.md)
- [.github/scripts/bump-tempo.sh](.github/scripts/bump-tempo.sh)
- [.github/scripts/tempo-check.sh](.github/scripts/tempo-check.sh)
- [.github/scripts/tempo-deploy.sh](.github/scripts/tempo-deploy.sh)
- [.github/scripts/tempo-mpp.sh](.github/scripts/tempo-mpp.sh)
- [.github/scripts/tempo-wallet.sh](.github/scripts/tempo-wallet.sh)
- [.github/workflows/bump-tempo.yml](.github/workflows/bump-tempo.yml)
- [.github/workflows/ci-mpp.yml](.github/workflows/ci-mpp.yml)
- [.github/workflows/ci-tempo.yml](.github/workflows/ci-tempo.yml)
- [crates/cast/src/cmd/mod.rs](crates/cast/src/cmd/mod.rs)
- [crates/cast/src/cmd/receive_policy.rs](crates/cast/src/cmd/receive_policy.rs)
- [crates/cast/src/cmd/tempo.rs](crates/cast/src/cmd/tempo.rs)
- [crates/cast/src/cmd/tempo_policy_args.rs](crates/cast/src/cmd/tempo_policy_args.rs)
- [crates/cast/src/cmd/tip20/create.rs](crates/cast/src/cmd/tip20/create.rs)
- [crates/cast/src/cmd/tip20/logo.rs](crates/cast/src/cmd/tip20/logo.rs)
- [crates/cast/src/cmd/tip403.rs](crates/cast/src/cmd/tip403.rs)
- [crates/cast/src/cmd/wallet/list.rs](crates/cast/src/cmd/wallet/list.rs)
- [crates/cast/src/cmd/wallet/mod.rs](crates/cast/src/cmd/wallet/mod.rs)
- [crates/cast/src/cmd/wallet/session.rs](crates/cast/src/cmd/wallet/session.rs)
- [crates/cast/src/cmd/wallet/vanity.rs](crates/cast/src/cmd/wallet/vanity.rs)
- [crates/cast/src/tempo.rs](crates/cast/src/tempo.rs)
- [crates/cast/tests/cli/keychain.rs](crates/cast/tests/cli/keychain.rs)
- [crates/cast/tests/cli/tempo.rs](crates/cast/tests/cli/tempo.rs)
- [crates/cli/src/utils/mod.rs](crates/cli/src/utils/mod.rs)
- [crates/cli/src/utils/tempo.rs](crates/cli/src/utils/tempo.rs)
- [crates/common/src/provider/mod.rs](crates/common/src/provider/mod.rs)
- [crates/common/src/provider/mpp/keys.rs](crates/common/src/provider/mpp/keys.rs)
- [crates/common/src/provider/mpp/persist.rs](crates/common/src/provider/mpp/persist.rs)
- [crates/common/src/provider/mpp/session.rs](crates/common/src/provider/mpp/session.rs)
- [crates/common/src/provider/mpp/transport.rs](crates/common/src/provider/mpp/transport.rs)
- [crates/common/src/provider/mpp/ws.rs](crates/common/src/provider/mpp/ws.rs)
- [crates/common/src/provider/runtime_transport.rs](crates/common/src/provider/runtime_transport.rs)
- [crates/common/src/tempo/auth.rs](crates/common/src/tempo/auth.rs)
- [crates/common/src/tempo/keystore.rs](crates/common/src/tempo/keystore.rs)
- [crates/common/src/tempo/registry.rs](crates/common/src/tempo/registry.rs)
- [crates/common/src/tempo/session.rs](crates/common/src/tempo/session.rs)
- [crates/common/src/tempo/session_policy.rs](crates/common/src/tempo/session_policy.rs)
- [crates/common/src/tempo/test_utils.rs](crates/common/src/tempo/test_utils.rs)
- [crates/evm/networks/Cargo.toml](crates/evm/networks/Cargo.toml)
- [crates/evm/networks/src/lib.rs](crates/evm/networks/src/lib.rs)
- [crates/script/src/wallet_session.rs](crates/script/src/wallet_session.rs)

</details>



This page documents the integration of Tempo Layer-2 specific features within the Foundry toolkit. Tempo introduces primitives such as TIP-20 fee tokens, 2D nonces, and session-based account abstraction that require specialized CLI subcommands and provider-level transport logic.

## Tempo Cast Subcommands

`cast` includes several subcommands tailored for Tempo's unique architecture, specifically focusing on session management, virtual addresses (vaddr), and TIP-20 token operations.

### Wallet Sessions
The `cast wallet session` command manages temporary session keys. These keys allow users to authorize specific actions (scopes) for a limited time without exposing their primary private key for every transaction [crates/cast/src/cmd/wallet/mod.rs:35-36]().

*   **Create**: Generates a new session key and authorizes it via the root account [crates/cast/tests/cli/keychain.rs:55-93]().
*   **List**: Displays active and pending sessions stored in the local registry [crates/cast/src/cmd/wallet/mod.rs:30-31]().
*   **Cleanup**: Revokes sessions on-chain and erases local key material [crates/common/src/tempo/session.rs:27-33]().

### Virtual Addresses (vaddr)
Virtual addresses in Tempo utilize TIP-1022 for deterministic address generation and resolution. The `cast vaddr` command facilitates:
*   **Mining**: Generating a salt via PoW to find a specific vanity virtual address [crates/cast/tests/cli/keychain.rs:36-38]().
*   **Resolution**: Querying the `AddressRegistry` to resolve a virtual address to its current implementation or owner [crates/cast/tests/cli/keychain.rs:23-23]().

### TIP-20 & Batch Operations
*   **`cast tip20`**: Utilities for interacting with TIP-20 tokens, including factory-based creation and metadata management (logos) [crates/cast/src/cmd/mod.rs:35-35]().
*   **`cast batch-send`**: Allows sending multiple transactions in a single batch, leveraging Tempo's native support for multi-call atomicity [crates/cast/src/cmd/mod.rs:12-12]().

**Sources**: [crates/cast/src/cmd/mod.rs:8-40](), [crates/cast/src/cmd/wallet/mod.rs:30-40](), [crates/cast/tests/cli/keychain.rs:1-100]().

---

## Forge Script & Session Integration

`forge script` is integrated with Tempo sessions to allow automated deployments or interactions using session keys. When a script is executed with `--tempo.session-id`, the `ScriptRunner` uses the session's restricted key for broadcasting transactions.

### Session Lifecycle in Scripts
1.  **Pre-requisite**: A session must be created via `cast wallet session create`.
2.  **Execution**: `forge script` reads the session metadata from `~/.tempo/wallet/sessions.toml` [crates/common/src/tempo/session.rs:15-18]().
3.  **Signing**: The `MultiWallet` selects the `SessionKeyMaterial` for signing transactions [crates/common/src/tempo/session.rs:65-75]().

**Sources**: [crates/common/src/tempo/session.rs:1-150](), [crates/cast/tests/cli/keychain.rs:44-53]().

---

## Tempo MPP Transport

The **Machine Payments Protocol (MPP)** transport is a specialized provider layer that handles "402 Payment Required" responses from Tempo RPC nodes [crates/common/src/provider/mpp/transport.rs:1-6]().

### Data Flow: MPP Request Handling

The `LazyMppHttpTransport` wraps a standard HTTP client and intercepts responses to manage on-chain channel funding automatically.

```mermaid
sequenceDiagram
    participant C as Cast/Forge
    participant MPP as LazyMppHttpTransport
    participant RPC as Tempo RPC Node
    participant T as Tempo CLI (Auto-fund)

    C->>MPP: JSON-RPC Request
    MPP->>RPC: POST /
    RPC-->>MPP: 402 Payment Required (Challenge)
    
    alt Local Key Available
        MPP->>MPP: Sign Challenge
    else No Key / No Funds
        MPP->>T: spawn "tempo wallet fund"
        T-->>MPP: Success (Channel Funded)
    end
    
    MPP->>RPC: POST / (with Authorization header)
    RPC-->>MPP: 200 OK (Result)
    MPP-->>C: JSON-RPC Result
```

### Key Components
*   **`LazyMppHttpTransport`**: Implements `tower::Service` to handle the retry logic for paid requests [crates/common/src/provider/mpp/transport.rs:45-50]().
*   **`maybe_auto_fund`**: Checks if the environment allows interactive funding (TTY check) and triggers the `tempo wallet fund` process [crates/common/src/provider/mpp/transport.rs:212-219]().
*   **`FundingContext`**: Carries metadata about the required token and chain for the payment challenge [crates/common/src/provider/mpp/transport.rs:53-58]().

**Sources**: [crates/common/src/provider/mpp/transport.rs:1-220](), [crates/common/src/provider/runtime_transport.rs:39-45]().

---

## Network Configuration & Precompiles

Tempo features are enabled by setting the network variant to `tempo` in the configuration or via CLI flags [crates/evm/networks/src/lib.rs:109-110]().

### Tempo Precompiles
Foundry recognizes a specific set of addresses as Tempo precompiles, which are activated based on the `TempoHardfork` (e.g., T3, T5, T6) [crates/evm/networks/src/lib.rs:32-46]().

| Precompile | Address | Active Since |
| :--- | :--- | :--- |
| `Nonce` | `0x0000...0001` | Always |
| `AccountKeychain` | `0x0000...0008` | Always |
| `AddressRegistry` | `0xFDC0...0000` | T3 |
| `ReceivePolicyGuard` | `0xB10C...0000` | T6 |

**Sources**: [crates/evm/networks/src/lib.rs:32-86](), [crates/evm/networks/src/lib.rs:158-186]().

---

## CI Workflows for Tempo

Foundry maintains dedicated CI pipelines to ensure compatibility with Tempo's evolving hardforks and RPC requirements.

### CI Tempo (`ci-tempo.yml`)
This workflow validates Foundry against live Tempo networks (devnet, testnet, mainnet).
*   **Compatibility Check**: Runs `test_fork_schedule_parses_configured_rpcs` to ensure the internal hardfork logic matches the remote node state [.github/workflows/ci-tempo.yml:74-75]().
*   **Functional Testing**: Executes `tempo-check.sh`, which performs:
    *   `forge test` and `forge script` on devnet [.github/scripts/tempo-check.sh:81-85]().
    *   2D Nonce validation using `cast mktx --tempo.nonce-key` [.github/scripts/tempo-check.sh:142-144]().
    *   TIP-1009 expiring nonce tests [.github/scripts/tempo-check.sh:150-153]().

### CI MPP (`ci-mpp.yml`)
Specifically tests the Machine Payments Protocol transport by simulating 402 challenges and verifying the automatic retry logic [.github/scripts/tempo-mpp.sh]().

### Integration Test Overrides
Due to the PoW requirements of virtual address mining, certain Tempo tests have extended timeouts in the `nextest` configuration [.config/nextest.toml:16-18]().

**Sources**: [.github/workflows/ci-tempo.yml:1-100](), [.github/scripts/tempo-check.sh:1-160](), [.config/nextest.toml:13-19]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/anvil/Cargo.toml](crates/anvil/Cargo.toml)
- [crates/anvil/core/Cargo.toml](crates/anvil/core/Cargo.toml)
- [crates/anvil/core/src/eth/mod.rs](crates/anvil/core/src/eth/mod.rs)
- [crates/anvil/core/src/eth/serde_helpers.rs](crates/anvil/core/src/eth/serde_helpers.rs)
- [crates/anvil/core/src/eth/transaction/mod.rs](crates/anvil/core/src/eth/transaction/mod.rs)
- [crates/anvil/core/src/types.rs](crates/anvil/core/src/types.rs)
- [crates/anvil/src/cmd.rs](crates/anvil/src/cmd.rs)
- [crates/anvil/src/config.rs](crates/anvil/src/config.rs)
- [crates/anvil/src/eth/api.rs](crates/anvil/src/eth/api.rs)
- [crates/anvil/src/eth/backend/executor.rs](crates/anvil/src/eth/backend/executor.rs)
- [crates/anvil/src/eth/backend/fork.rs](crates/anvil/src/eth/backend/fork.rs)
- [crates/anvil/src/eth/backend/mem/mod.rs](crates/anvil/src/eth/backend/mem/mod.rs)
- [crates/anvil/src/eth/backend/mem/storage.rs](crates/anvil/src/eth/backend/mem/storage.rs)
- [crates/anvil/src/eth/sign.rs](crates/anvil/src/eth/sign.rs)
- [crates/anvil/src/lib.rs](crates/anvil/src/lib.rs)
- [crates/anvil/tests/it/anvil_api.rs](crates/anvil/tests/it/anvil_api.rs)
- [crates/anvil/tests/it/api.rs](crates/anvil/tests/it/api.rs)
- [crates/anvil/tests/it/fork.rs](crates/anvil/tests/it/fork.rs)
- [crates/anvil/tests/it/traces.rs](crates/anvil/tests/it/traces.rs)
- [crates/anvil/tests/it/transaction.rs](crates/anvil/tests/it/transaction.rs)
- [crates/cast/Cargo.toml](crates/cast/Cargo.toml)
- [crates/cheatcodes/Cargo.toml](crates/cheatcodes/Cargo.toml)
- [crates/cheatcodes/assets/cheatcodes.json](crates/cheatcodes/assets/cheatcodes.json)
- [crates/cheatcodes/assets/cheatcodes.schema.json](crates/cheatcodes/assets/cheatcodes.schema.json)
- [crates/cheatcodes/spec/src/cheatcode.rs](crates/cheatcodes/spec/src/cheatcode.rs)
- [crates/cheatcodes/spec/src/vm.rs](crates/cheatcodes/spec/src/vm.rs)
- [crates/cheatcodes/src/crypto.rs](crates/cheatcodes/src/crypto.rs)
- [crates/cheatcodes/src/evm.rs](crates/cheatcodes/src/evm.rs)
- [crates/cheatcodes/src/evm/mock.rs](crates/cheatcodes/src/evm/mock.rs)
- [crates/cheatcodes/src/evm/prank.rs](crates/cheatcodes/src/evm/prank.rs)
- [crates/cheatcodes/src/fs.rs](crates/cheatcodes/src/fs.rs)
- [crates/cheatcodes/src/inspector.rs](crates/cheatcodes/src/inspector.rs)
- [crates/cheatcodes/src/script.rs](crates/cheatcodes/src/script.rs)
- [crates/cheatcodes/src/utils.rs](crates/cheatcodes/src/utils.rs)
- [crates/chisel/Cargo.toml](crates/chisel/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/common/src/lib.rs](crates/common/src/lib.rs)
- [crates/common/src/transactions/builder.rs](crates/common/src/transactions/builder.rs)
- [crates/config/Cargo.toml](crates/config/Cargo.toml)
- [crates/config/src/endpoints.rs](crates/config/src/endpoints.rs)
- [crates/config/src/etherscan.rs](crates/config/src/etherscan.rs)
- [crates/config/src/fuzz.rs](crates/config/src/fuzz.rs)
- [crates/config/src/invariant.rs](crates/config/src/invariant.rs)
- [crates/evm/core/src/backend/cow.rs](crates/evm/core/src/backend/cow.rs)
- [crates/evm/core/src/backend/mod.rs](crates/evm/core/src/backend/mod.rs)
- [crates/evm/core/src/backend/snapshot.rs](crates/evm/core/src/backend/snapshot.rs)
- [crates/evm/core/src/fork/database.rs](crates/evm/core/src/fork/database.rs)
- [crates/evm/evm/src/executors/corpus.rs](crates/evm/evm/src/executors/corpus.rs)
- [crates/evm/evm/src/executors/fuzz/mod.rs](crates/evm/evm/src/executors/fuzz/mod.rs)
- [crates/evm/evm/src/executors/invariant/error.rs](crates/evm/evm/src/executors/invariant/error.rs)
- [crates/evm/evm/src/executors/invariant/mod.rs](crates/evm/evm/src/executors/invariant/mod.rs)
- [crates/evm/evm/src/executors/invariant/replay.rs](crates/evm/evm/src/executors/invariant/replay.rs)
- [crates/evm/evm/src/executors/invariant/result.rs](crates/evm/evm/src/executors/invariant/result.rs)
- [crates/evm/evm/src/executors/invariant/shrink.rs](crates/evm/evm/src/executors/invariant/shrink.rs)
- [crates/evm/evm/src/executors/mod.rs](crates/evm/evm/src/executors/mod.rs)
- [crates/evm/evm/src/inspectors/stack.rs](crates/evm/evm/src/inspectors/stack.rs)
- [crates/evm/fuzz/src/lib.rs](crates/evm/fuzz/src/lib.rs)
- [crates/evm/symbolic/README.md](crates/evm/symbolic/README.md)
- [crates/evm/symbolic/src/executor/calls.rs](crates/evm/symbolic/src/executor/calls.rs)
- [crates/evm/symbolic/src/executor/cheatcodes.rs](crates/evm/symbolic/src/executor/cheatcodes.rs)
- [crates/evm/symbolic/src/runtime/cheatcodes.rs](crates/evm/symbolic/src/runtime/cheatcodes.rs)
- [crates/evm/symbolic/src/runtime/expressions.rs](crates/evm/symbolic/src/runtime/expressions.rs)
- [crates/evm/symbolic/src/tests.rs](crates/evm/symbolic/src/tests.rs)
- [crates/forge/Cargo.toml](crates/forge/Cargo.toml)
- [crates/forge/src/cmd/test/mod.rs](crates/forge/src/cmd/test/mod.rs)
- [crates/forge/src/multi_runner.rs](crates/forge/src/multi_runner.rs)
- [crates/forge/src/result.rs](crates/forge/src/result.rs)
- [crates/forge/src/runner.rs](crates/forge/src/runner.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_false_pass_prevention.rs](crates/forge/tests/cli/test_cmd/symbolic_false_pass_prevention.rs)
- [crates/lint/README.md](crates/lint/README.md)
- [crates/lint/docs/non-reentrant-not-first.md](crates/lint/docs/non-reentrant-not-first.md)
- [crates/lint/docs/tautological-compare.md](crates/lint/docs/tautological-compare.md)
- [crates/lint/src/sol/med/mod.rs](crates/lint/src/sol/med/mod.rs)
- [crates/lint/src/sol/med/non_reentrant_not_first.rs](crates/lint/src/sol/med/non_reentrant_not_first.rs)
- [crates/lint/src/sol/med/tautological_compare.rs](crates/lint/src/sol/med/tautological_compare.rs)
- [crates/lint/testdata/NonReentrantNotFirst.sol](crates/lint/testdata/NonReentrantNotFirst.sol)
- [crates/lint/testdata/NonReentrantNotFirst.stderr](crates/lint/testdata/NonReentrantNotFirst.stderr)
- [crates/lint/testdata/TautologicalCompare.sol](crates/lint/testdata/TautologicalCompare.sol)
- [crates/script-sequence/src/transaction.rs](crates/script-sequence/src/transaction.rs)
- [crates/script/Cargo.toml](crates/script/Cargo.toml)
- [crates/script/src/broadcast.rs](crates/script/src/broadcast.rs)
- [crates/script/src/build.rs](crates/script/src/build.rs)
- [crates/script/src/execute.rs](crates/script/src/execute.rs)
- [crates/script/src/lib.rs](crates/script/src/lib.rs)
- [crates/script/src/runner.rs](crates/script/src/runner.rs)
- [crates/script/src/simulate.rs](crates/script/src/simulate.rs)
- [crates/script/src/transaction.rs](crates/script/src/transaction.rs)
- [testdata/utils/Vm.sol](testdata/utils/Vm.sol)

</details>



This page provides definitions and technical implementation details for codebase-specific terms, jargon, and domain concepts used throughout the Foundry repository.

## Core Domain Terms

### Anvil Backend
The core state management and block production engine for the Anvil development node. It implements the `revm::Database` and manages the transition between mined blocks and the pending state.

*   **Implementation**: Located in `crates/anvil/src/eth/backend/mem/mod.rs`.
*   **Key Entity**: `Backend<N: Network>` which holds the `BlockchainStorage` and `Pool`.
*   **Data Flow**: Transactions from the `Pool` are processed by the `Miner`, which interacts with the `Backend` to commit new states to the `Blockchain`.

**Anvil Backend Architecture**
```mermaid
graph TD
    subgraph "Anvil Node"
        API["EthApi (crates/anvil/src/eth/api.rs)"]
        Pool["Pool (crates/anvil/src/eth/pool/mod.rs)"]
        Backend["Backend (crates/anvil/src/eth/backend/mem/mod.rs)"]
        Miner["Miner (crates/anvil/src/eth/miner/mod.rs)"]
        DB["AnvilCacheDB / StateDb"]
    end

    API -->|submit_transaction| Pool
    Miner -->|request_txs| Pool
    Miner -->|execute| Backend
    Backend -->|commit_state| DB
```
Sources: [crates/anvil/src/eth/backend/mem/mod.rs:182-183](), [crates/anvil/src/eth/api.rs:116-145]()

### Cheatcodes
Special instructions intercepted by the Foundry EVM inspectors that allow developers to manipulate the state of the blockchain, environment, or filesystem during tests and scripts.

*   **Address**: All cheatcodes are triggered by calling the magic address `0x7109709ECfa91a80626fF3989D68f67F5b1DD12D`, defined as `CHEATCODE_ADDRESS`.
*   **Dispatcher**: The `Cheatcodes` inspector implements `revm::Inspector`. When a call to the `CHEATCODE_ADDRESS` is detected, it dispatches the call to the appropriate Rust handler in `crates/cheatcodes/src/inspector.rs`.
*   **Context**: Handlers use `CheatsCtxt` to access the EVM environment and database.

Sources: [crates/cheatcodes/src/inspector.rs:1-40](), [crates/cheatcodes/spec/src/vm.rs:18-21](), [crates/evm/core/src/backend/mod.rs:5-5]()

### Inspector Stack
A composite structure that allows multiple `revm::Inspector` implementations to run concurrently during a single EVM execution.

*   **Logic**: The `InspectorStack` iterates through its registered inspectors (Tracing, Cheatcodes, Coverage, Fuzzer, etc.) and calls the corresponding hook (e.g., `step`, `call`) on each.
*   **Builder**: `InspectorStackBuilder` is used to configure which features are active (e.g., `trace_mode`, `line_coverage`).

Sources: [crates/evm/evm/src/inspectors/stack.rs:49-89](), [crates/evm/evm/src/inspectors/stack.rs:112-212]()

### Tempo Network
A specialized Layer-2 network integration within Foundry that supports account abstraction, sponsored transactions, and 2D nonces.

*   **Implementation**: Integration points exist in `AnvilStorageProvider` and `TempoEvmNetwork`.
*   **Key Entity**: `TempoOpts` and `TempoHardfork` manage network-specific behaviors like `TIP-20` fee tokens.

Sources: [crates/anvil/src/eth/backend/mem/mod.rs:22-22](), [crates/script/src/lib.rs:31-31](), [crates/anvil/src/config.rs:63-66]()

## Technical Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BC** | Broadcast. Usually refers to `vm.broadcast()` or the scripting broadcast logic. | [crates/cheatcodes/src/inspector.rs:12-12]() |
| **ForkId** | A unique identifier for a remote RPC state fork. | [crates/evm/core/src/backend/mod.rs:60-61]() |
| **Journal** | The `revm` state journal tracking account changes for reverts. | [crates/evm/core/src/backend/mod.rs:79-79]() |
| **PC** | Program Counter. Used extensively in `Coverage` and `Debugger`. | [crates/evm/evm/src/inspectors/stack.rs:163-165]() |
| **Prank** | Overriding `msg.sender` for the next call. | [crates/cheatcodes/src/evm/prank.rs:1-10]() |
| **REVM** | The Rust EVM implementation used as the execution engine. | [Cargo.toml:199-211]() |
| **Invariant** | A property that must hold true throughout a fuzzing campaign. | [crates/evm/evm/src/executors/invariant/mod.rs:32-37]() |

## Codebase Entities

### `Config`
The central configuration object for all Foundry tools, assembled from `foundry.toml`, environment variables, and CLI arguments using the `Figment` library.

*   **Profiles**: Supports multiple profiles (e.g., `default`, `ci`).
*   **Fields**: Includes `rpc_endpoints`, `etherscan`, and tool-specific settings like `fuzz` or `invariant`.

Sources: [crates/config/Cargo.toml:1-5](), [crates/anvil/src/config.rs:100-185]()

### `DatabaseExt`
An extension trait for `revm::Database` that adds Foundry-specific capabilities like state snapshotting and fork management.

*   **Key Methods**: `snapshot_state`, `revert_state`, `create_fork`, `select_fork`.
*   **Implementations**: `FoundryEvmInMemoryDB`, `ForkDB` (CacheDB over SharedBackend).

Sources: [crates/evm/core/src/backend/mod.rs:83-117](), [crates/evm/core/src/backend/mod.rs:159-185]()

### `ScriptRunner`
The orchestration engine for `forge script`. It handles the transition through preprocessed, compiled, and executed states.

*   **Execution**: Uses `ScriptRunner::run` to execute the script in a configured EVM.
*   **Persistence**: Manages `ScriptSequence` for broadcasting and verification.

Sources: [crates/script/src/lib.rs:15-15](), [crates/script/src/runner.rs:1-10]()

## System Mappings

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        C1["'I want to change the block timestamp'"]
        C2["'I want to see the call trace'"]
        C3["'I want to fork Mainnet'"]
        C4["'I want to run a script'"]
    end

    subgraph "Code Entity Space"
        E1["Vm::warp (crates/cheatcodes/spec/src/vm.rs)"]
        E2["TracingInspector (crates/evm/evm/src/inspectors/stack.rs)"]
        E3["MultiFork (crates/evm/core/src/backend/mod.rs)"]
        E4["ScriptRunner (crates/script/src/runner.rs)"]
    end

    C1 -.->|Implemented by| E1
    C2 -.->|Collected by| E2
    C3 -.->|Managed by| E3
    C4 -.->|Executed by| E4
```
Sources: [crates/cheatcodes/spec/src/vm.rs:21-25](), [crates/evm/evm/src/inspectors/stack.rs:1-5](), [crates/evm/core/src/backend/mod.rs:10-10](), [crates/script/src/runner.rs:1-10]()

**Config Resolution Flow**
```mermaid
graph TD
    subgraph "Provider Layer"
        TOML["foundry.toml (crates/config/Cargo.toml)"]
        ENV["Env Vars (foundry-config)"]
        CLI["CLI Flags (crates/cli/Cargo.toml)"]
    end

    subgraph "Figment Engine"
        Merge["Figment::merge"]
        Extract["Figment::extract::<Config>"]
    end

    subgraph "Resolved Entity"
        ConfigObj["Config Struct (crates/config/src/lib.rs)"]
    end

    TOML --> Merge
    ENV --> Merge
    CLI --> Merge
    Merge --> Extract
    Extract --> ConfigObj
```
Sources: [crates/config/Cargo.toml:1-15](), [crates/anvil/src/config.rs:36-45]()