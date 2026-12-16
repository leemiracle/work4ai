# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/kuna.png](assets/kuna.png)
- [decompiler/crates/kuna-analysis/src/pass.rs](decompiler/crates/kuna-analysis/src/pass.rs)
- [decompiler/crates/kuna-analysis/src/passes.rs](decompiler/crates/kuna-analysis/src/passes.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/README.md](decompiler/crates/kuna-analysis/tests/fixtures/README.md)
- [decompiler/crates/kuna-cli/src/decompile.rs](decompiler/crates/kuna-cli/src/decompile.rs)
- [decompiler/crates/kuna-cli/src/decompile/script.rs](decompiler/crates/kuna-cli/src/decompile/script.rs)
- [decompiler/crates/kuna-cli/src/decompile_all.rs](decompiler/crates/kuna-cli/src/decompile_all.rs)
- [decompiler/crates/kuna-cli/src/decompile_project.rs](decompiler/crates/kuna-cli/src/decompile_project.rs)
- [decompiler/crates/kuna-cli/src/interior.rs](decompiler/crates/kuna-cli/src/interior.rs)
- [decompiler/crates/kuna-cli/src/jobs.rs](decompiler/crates/kuna-cli/src/jobs.rs)
- [decompiler/crates/kuna-cli/src/main.rs](decompiler/crates/kuna-cli/src/main.rs)
- [decompiler/crates/kuna-cli/src/project_stream.rs](decompiler/crates/kuna-cli/src/project_stream.rs)
- [decompiler/crates/kuna-cli/src/skill.rs](decompiler/crates/kuna-cli/src/skill.rs)
- [decompiler/crates/kuna-cli/tests/decompile_all_cli.rs](decompiler/crates/kuna-cli/tests/decompile_all_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_cli.rs](decompiler/crates/kuna-cli/tests/decompile_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_project_cli.rs](decompiler/crates/kuna-cli/tests/decompile_project_cli.rs)
- [decompiler/crates/kuna-cli/tests/install_skill_cli.rs](decompiler/crates/kuna-cli/tests/install_skill_cli.rs)
- [decompiler/crates/kuna-console/src/engine.rs](decompiler/crates/kuna-console/src/engine.rs)
- [decompiler/crates/kuna-console/src/kuna_console/tests.rs](decompiler/crates/kuna-console/src/kuna_console/tests.rs)
- [decompiler/crates/kuna-console/src/project.rs](decompiler/crates/kuna-console/src/project.rs)
- [decompiler/crates/kuna-wasm/src/lib.rs](decompiler/crates/kuna-wasm/src/lib.rs)
- [decompiler/crates/kuna-wasm/src/study_tests.rs](decompiler/crates/kuna-wasm/src/study_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/baseline.json](docs/baseline.json)
- [docs/cli.md](docs/cli.md)
- [docs/spec/00-overview.md](docs/spec/00-overview.md)
- [docs/spec/01-program-prep.md](docs/spec/01-program-prep.md)
- [docs/web-integration.md](docs/web-integration.md)
- [integrations/web/README.md](integrations/web/README.md)
- [integrations/web/build.sh](integrations/web/build.sh)
- [integrations/web/decompile/base64.js](integrations/web/decompile/base64.js)
- [integrations/web/decompile/index.html](integrations/web/decompile/index.html)
- [integrations/web/index.html](integrations/web/index.html)
- [integrations/web/kuna-web.js](integrations/web/kuna-web.js)
- [integrations/web/kuna-worker-client.js](integrations/web/kuna-worker-client.js)
- [integrations/web/kuna-worker.js](integrations/web/kuna-worker.js)
- [integrations/web/test/cdp-client-startup.mjs](integrations/web/test/cdp-client-startup.mjs)
- [integrations/web/test/cdp-client.mjs](integrations/web/test/cdp-client.mjs)
- [integrations/web/test/glue.mjs](integrations/web/test/glue.mjs)
- [integrations/web/test/parity.mjs](integrations/web/test/parity.mjs)
- [integrations/web/test/worker-errors.mjs](integrations/web/test/worker-errors.mjs)
- [integrations/web/test/worker.mjs](integrations/web/test/worker.mjs)
- [tests/stages/gh558-compareform.xml](tests/stages/gh558-compareform.xml)
- [tools/sync_upstream.py](tools/sync_upstream.py)

</details>



Kuna is an agent-first decompiler written in Rust, originally ported from Ghidra. Its primary goal is to facilitate autonomous refinement by LLM agents, prioritizing decompilation quality for agent consumption over traditional GUI-centric features. This page provides a high-level overview of Kuna, its repository structure, crate map, and the P0–P9 phase model. For detailed information on specific topics, refer to the linked child pages.

Sources:
- [README.md:7-9]()
- [docs/agents.md:9-13]()

## Repository Layout

The Kuna codebase is organized into several key directories, with the core decompiler engine residing in the `decompiler/` directory. This structure separates the engine from tests, specifications, scripts, and integrations.

| Path | Description |
|---|---|
| `decompiler/` | The core engine, a Cargo workspace containing all Rust crates. |
| `tests/datatests/` | Vendored XML regression corpus for `make test`. |
| `tests/stages/` | Kuna-owned issue test cases for `make test-stages`. |
| `tests/golden/` | Differential golden vectors for the workspace suite (`make rust-test`). |
| `specs/Ghidra/Processors/` | Vendored SLEIGH processor specifications. |
| `scripts/` + `tools/pipeline/` | Python helpers and drivers for the improvement pipeline and DecBench. |
| `scripts/repipe/` + `tools/repipe/` | Tools for the RE-friction loop and issue tracking. |
| `integrations/` | Front-ends embedding the engine, including Ghidra and web (WASM) integrations. |

Sources:
- [docs/agents.md:18-28]()

## Crate Map

The `decompiler/` directory is a Cargo workspace containing multiple crates, each responsible for a specific part of the decompiler's functionality.

```mermaid
graph TD
    subgraph "Kuna Workspace (decompiler/)"
        kuna_cli["kuna-cli (CLI Binary)"]
        kuna_console["kuna-console (Engine Bootstrap, decomp_dbg)"]
        kuna_analysis["kuna-analysis (Program Preparation Tier)"]
        kuna_decomp["kuna-decomp (Decompiler Tier, P0-P9)"]
        kuna_sleigh["kuna-sleigh (SLEIGH Runtime)"]
        kuna_slacomp["kuna-slacomp (SLEIGH Compiler)"]
        kuna_ghidra["kuna-ghidra (Ghidra Frontend)"]
        kuna_wasm["kuna-wasm (WebAssembly Frontend)"]
        kuna_base["kuna-base (Base Utilities)"]
        kuna_num["kuna-num (Numeric Utilities)"]
        kuna_harness["kuna-harness (Testing Harness)"]
        kuna_lift_diff["kuna-lift-diff (Lift Differential)"]
    end

    kuna_cli --> kuna_console
    kuna_console --> kuna_analysis
    kuna_console --> kuna_decomp
    kuna_console --> kuna_sleigh
    kuna_analysis --> kuna_base
    kuna_analysis --> kuna_num
    kuna_decomp --> kuna_base
    kuna_decomp --> kuna_num
    kuna_decomp --> kuna_sleigh
    kuna_sleigh --> kuna_base
    kuna_sleigh --> kuna_num
    kuna_slacomp --> kuna_sleigh
    kuna_ghidra --> kuna_decomp
    kuna_wasm --> kuna_decomp
    kuna_wasm --> kuna_console
```

Sources:
- [docs/agents.md:20-21]()

## The Two Tiers: Program Preparation and Decompiler

Kuna operates with two distinct tiers that interact at a well-defined boundary:

1.  **Program Preparation Tier (`kuna-analysis`)**: This tier performs whole-binary analysis once. It handles loader parsing, symbol and relocation markup, string extraction, DWARF processing, entry point discovery, and builds the Listing. This tier produces "facts" about the binary [docs/spec/00-overview.md:39-42]().
2.  **Decompiler Tier (`kuna-decomp`)**: This tier analyzes one function at a time. It relies entirely on the "knowledge plane" populated by the first tier and never scans the entire program itself [docs/spec/00-overview.md:42-44]().

The hand-off between these tiers follows a "stash → flags → gated commit" protocol [docs/spec/00-overview.md:48-50](). Analysis passes run at load time, their outputs are stashed, options are applied, and then facts from enabled passes are committed to the engine [docs/spec/00-overview.md:51-71]().

For details, see [Program Preparation Tier (kuna-analysis)](#3) and [Decompiler Pipeline (kuna-decomp)](#4).

Sources:
- [docs/spec/00-overview.md:37-44]()
- [docs/spec/00-overview.md:48-71]()
- [docs/spec/01-program-prep.md:9-12]()
- [decompiler/crates/kuna-console/src/engine.rs:51-55]()

## P0–P9 Phase Model

The decompiler engine is structured around an ordered sequence of phases, P1 through P9, complemented by an orthogonal P0 knowledge/configuration plane. Source code folders within `kuna-decomp` are named according to these phases (e.g., `p0_knowledge/`, `p9_emit/`).

```mermaid
graph TD
    P0["P0: Knowledge/Configuration Plane"]
    P1["P1: Partition"]
    P2["P2: Lift and Flow Recovery"]
    P3["P3: SSA Construction and Simplification"]
    P4["P4: Calls, Prototypes and ABIs"]
    P5["P5: Type System and Inference"]
    P6["P6: Variables, Merge and Stack Layout"]
    P7P8["P7-P8: Regions and Structure Recovery"]
    P9["P9: Emission and Output Languages"]

    P0 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7P8
    P7P8 --> P9
```

The actual pass order is managed by `universal_sched` in [decompiler/crates/kuna-decomp/src/infra/universalaction.rs](). Decision points within these phases are exposed as settable options (`--option NAME VALUE`) [docs/agents.md:99-103]().

For details, see [Architecture and the Phase Model](#1.2) and [Decompiler Pipeline (kuna-decomp)](#4).

Sources:
- [docs/agents.md:98-103]()

## Getting Started

To build and test Kuna, you only need a Rust toolchain. The `Makefile` provides convenient targets for common development tasks.

For details, see [Getting Started: Build, Test, Make Targets](#1.1).

Sources:
- [README.md:98-99]()
- [docs/agents.md:30-31]()

## Architecture and the Phase Model

The `Architecture` object is central to Kuna, encapsulating the knowledge plane (P0) and orchestrating the P1–P9 decompilation phases. The `phases.toml` file defines the phase configuration, and the `docs/spec` chapters provide normative algorithms for each phase.

For details, see [Architecture and the Phase Model](#1.2).

Sources:
- [docs/agents.md:98-103]()

---

# Page: Getting Started: Build, Test, Make Targets

# Getting Started: Build, Test, Make Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [VERSION](VERSION)
- [assets/kuna.png](assets/kuna.png)
- [decompiler/Cargo.lock](decompiler/Cargo.lock)
- [decompiler/Cargo.toml](decompiler/Cargo.toml)
- [decompiler/crates/kuna-analysis/Cargo.toml](decompiler/crates/kuna-analysis/Cargo.toml)
- [decompiler/crates/kuna-analysis/src/analyzers/demangle/mod.rs](decompiler/crates/kuna-analysis/src/analyzers/demangle/mod.rs)
- [decompiler/crates/kuna-analysis/src/listing/classify.rs](decompiler/crates/kuna-analysis/src/listing/classify.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/regglobal_fmt_x86_64](decompiler/crates/kuna-analysis/tests/fixtures/regglobal_fmt_x86_64)
- [decompiler/crates/kuna-cli/Cargo.toml](decompiler/crates/kuna-cli/Cargo.toml)
- [decompiler/crates/kuna-cli/src/skill.rs](decompiler/crates/kuna-cli/src/skill.rs)
- [decompiler/crates/kuna-cli/src/specs.rs](decompiler/crates/kuna-cli/src/specs.rs)
- [decompiler/crates/kuna-cli/tests/install_skill_cli.rs](decompiler/crates/kuna-cli/tests/install_skill_cli.rs)
- [decompiler/crates/kuna-console/Cargo.toml](decompiler/crates/kuna-console/Cargo.toml)
- [decompiler/crates/kuna-console/tests/verify_global_regmerge.rs](decompiler/crates/kuna-console/tests/verify_global_regmerge.rs)
- [docs/baseline.json](docs/baseline.json)
- [docs/features/cli-mode-read-raw/pr_body.md](docs/features/cli-mode-read-raw/pr_body.md)
- [docs/features/cli-mode-read-raw/record.json](docs/features/cli-mode-read-raw/record.json)
- [docs/release.md](docs/release.md)
- [integrations/ghidra/KunaDecompiler/README.md](integrations/ghidra/KunaDecompiler/README.md)
- [integrations/ghidra/KunaDecompiler/build.gradle](integrations/ghidra/KunaDecompiler/build.gradle)
- [integrations/ghidra/KunaDecompiler/build.sh](integrations/ghidra/KunaDecompiler/build.sh)
- [integrations/ghidra/KunaDecompiler/os/linux_x86_64/README.md](integrations/ghidra/KunaDecompiler/os/linux_x86_64/README.md)
- [integrations/ghidra/KunaDecompiler/settings.gradle](integrations/ghidra/KunaDecompiler/settings.gradle)
- [integrations/ghidra/KunaDecompiler/src/main/java/kuna/KunaCoreSwap.java](integrations/ghidra/KunaDecompiler/src/main/java/kuna/KunaCoreSwap.java)
- [scripts/version.sh](scripts/version.sh)
- [tests/cli/cli-mode-read-raw.json](tests/cli/cli-mode-read-raw.json)
- [tests/stages/gh558-compareform.xml](tests/stages/gh558-compareform.xml)
- [tools/sync_upstream.py](tools/sync_upstream.py)

</details>



This page details the build and testing processes for the Kuna decompiler, focusing on the `Makefile` targets, the Cargo workspace structure, versioning, and continuous integration (CI) workflows. Understanding these aspects is crucial for developers to build, test, and contribute to the Kuna codebase effectively.

## Build Targets

The Kuna project uses a `Makefile` to orchestrate various build tasks, simplifying the compilation of different components. The primary build targets are `all`, `binaries`, and `specs`.

### `all`

The `all` target is the default target and builds both the `binaries` and `specs`.
[Makefile:22]()

### `binaries`

The `binaries` target compiles the core Rust executables of the Kuna project. This includes the decompiler console binaries (`decomp_dbg`, `decomp_test_dbg`), the SLEIGH compiler (`slacomp`), and the user-facing `kuna` CLI.
[Makefile:24-29]()
These binaries are built in the `decompiler/target/release/` directory by default, or `decompiler/target/debug/` if `PROFILE` is not set to `release`.
[Makefile:12-13]()

The `binaries` target executes `cargo build` within the `decompiler` directory, specifying the `release` profile and targeting specific crates: `kuna-console`, `kuna-harness`, `kuna-slacomp`, and `kuna-cli`.
[Makefile:29]()

*   `kuna-console`: Provides the `decomp_dbg` and `decomp_test_dbg` binaries.
    [CLAUDE.md:20]()
*   `kuna-harness`: Contains `decomp_test_dbg`.
    [Makefile:27]()
*   `kuna-slacomp`: The SLEIGH compiler, producing the `slacomp` executable.
    [CLAUDE.md:20]()
*   `kuna-cli`: The main user-facing `kuna` command-line interface.
    [CLAUDE.md:20]()

### `specs`

The `specs` target is responsible for compiling all vendored SLEIGH processor specifications (`.slaspec` files) into their compiled `.sla` counterparts.
[Makefile:33-34]()
This process uses the `slacomp` executable.
[Makefile:34]()
The compiled `.sla` files are placed next to their respective `.slaspec` files within the `specs/` directory and are gitignored.
[Makefile:33-34, .gitignore:2]()

The `specs` target first ensures that `slacomp` is built by depending on the `$(SLACOMP)` rule.
[Makefile:36]()
It then invokes `slacomp -a $(SPECS)`, where `-a` tells `slacomp` to compile all `.slaspec` files recursively under the `specs` directory.
[Makefile:37, decompiler/crates/kuna-cli/src/specs.rs:104]()

#### `slacomp`

The `$(SLACOMP)` rule builds the `slacomp` executable if it's not already present.
[Makefile:39-40]()
This is done by running `cargo build` for the `kuna-slacomp` crate.
[Makefile:40]()

```mermaid
graph TD
    A[make all] --> B[make binaries]
    A --> C[make specs]

    B --> B1[cargo build -p kuna-console]
    B --> B2[cargo build -p kuna-harness]
    B --> B3[cargo build -p kuna-slacomp]
    B --> B4[cargo build -p kuna-cli]

    C --> C1[slacomp -a specs/]

    subgraph "decompiler/target/release/"
        B1 --> D[decomp_dbg]
        B2 --> E[decomp_test_dbg]
        B3 --> F[slacomp]
        B4 --> G[kuna]
    end

    subgraph "specs/"
        C1 --> H[*.sla files]
    end

    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Build Process Overview
Sources: [Makefile:22-40](), [CLAUDE.md:20](), [decompiler/crates/kuna-cli/src/specs.rs:104]()

## Test Targets

The `Makefile` provides several targets for testing different aspects of the Kuna codebase, including datatests, stage-specific tests, Rust unit/integration tests, and CLI tests.

### `test`

The `test` target runs the datatest harness (`decomp_test_dbg`) against the vendored XML regression tests.
[Makefile:45-49]()
It checks for baseline parity against `docs/baseline.json`.
[Makefile:48]()
This target ensures that the decompiler's output remains consistent with a known good state. It will build binaries and specs if they are missing.
[Makefile:46-47]()

### `test-stages`

Similar to `test`, the `test-stages` target runs the datatest harness, but specifically over the Kuna-owned stage-model issue test cases located in `tests/stages/`.
[Makefile:50-54]()
It checks for baseline parity against `docs/baseline-stages.json`.
[Makefile:54]()
This target is crucial for verifying fixes related to specific decompiler stages and preventing regressions.

### `test-ghidra`

This target runs the Ghidra-mode differential harness, which involves `kuna-ghidra`'s `ghidra-sim` tests.
[Makefile:60-61]()
It drives the decompile-process wire protocol in-process against real vendored ELFs and pins the GUI-path quality numbers.
[Makefile:61-62]()
It runs with the `release` profile and includes ignored tests for broader coverage.
[Makefile:63-64]()
Missing or unusable specs will cause the tests to fail.
[Makefile:66]()

### `rust-test`

The `rust-test` target executes all unit and integration tests defined within the Rust workspace.
[Makefile:99-103]()
This includes ported `TEST()` suites, golden differential vectors, and SLEIGH compiler `.sla` content-parity tests.
[Makefile:99-100]()
It first runs a Python script to check the test layout.
[Makefile:102]()
The tests are run with `cargo test --workspace --no-fail-fast`.
[Makefile:103]()

The `[profile.test]` section in `decompiler/Cargo.toml` configures these tests to run with `opt-level = 1`, `debug-assertions = true`, and `overflow-checks = true` to exercise real-image workloads without disabling debug validation.
[decompiler/Cargo.toml:40-43]()

### `test-cli`

This target runs regression tests for the RE-friction loop, which are acceptance probes for closed gaps in `tests/cli/`.
[Makefile:83-87]()
These tests ensure that previously identified issues, often found by LLM agents, remain fixed.
[CLAUDE.md:26]()

### `test-tools`

The `test-tools` target executes unit tests for the Python helper scripts.
[Makefile:90-92]()
It first runs `scripts/check_test_layout.py` and then discovers and runs Python unit tests in `scripts/tests/`.
[Makefile:91-92]()

```mermaid
graph TD
    A[make test] --> B[kuna test --datatests --baseline docs/baseline.json]
    A --> A1[make binaries]
    A --> A2[make specs]

    C[make test-stages] --> D[kuna test --datatests --datatests-dir tests/stages --baseline docs/baseline-stages.json]
    C --> C1[make binaries]
    C --> C2[make specs]

    E[make rust-test] --> F[scripts/check_test_layout.py]
    E --> G[cargo test --workspace --no-fail-fast]

    H[make test-ghidra] --> H1[make specs]
    H --> I[cargo test -p kuna-ghidra -- --include-ignored --nocapture]

    J[make test-cli] --> K[scripts.repipe.clitests]

    L[make test-tools] --> M[scripts/check_test_layout.py]
    L --> N[python -m unittest discover -s scripts/tests]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Test Process Overview
Sources: [Makefile:45-92](), [CLAUDE.md:26](), [decompiler/Cargo.toml:40-43]()

## Other Makefile Targets

### `lint`

The `lint` target runs `cargo clippy` to enforce code style and catch potential issues.
[Makefile:107-108]()
It specifically targets `kuna-cli`, `kuna-base`, and `kuna-num` crates with the `--no-deps` flag and treats warnings as errors (`-D warnings`).
[Makefile:108]()
This helps maintain code quality and consistency.

### `clean`

The `clean` target removes build artifacts.
[Makefile:110-113]()
It executes `cargo clean` within the `decompiler` directory to remove Rust build outputs.
[Makefile:111]()
Additionally, it deletes all compiled `.sla` and `.sla.lock` files from the `specs/` directory.
[Makefile:112-113]()

### `version`

The `version` target prints the current repository version in `MAJOR.MINOR` format.
[Makefile:96-97]()
This version is derived from the `VERSION` file (for `MAJOR`) and the number of commits on `main` since `VERSION` last changed (for `MINOR`).
[docs/release.md:10-15]()
It executes `scripts/version.sh` to compute and display the version.
[Makefile:97]()

### `check-spec`

This target verifies the integrity and consistency of the project's documentation specification (`docs/spec/`).
[Makefile:80-82]()
It ensures that anchors resolve, every phase folder is owned by exactly one chapter, and (in strict mode) every settable option is mentioned.
[Makefile:80-81]()
This is performed by running the `tools/check_spec.py` Python script.
[Makefile:82]()

## Cargo Workspace Layout

The Kuna project is structured as a Rust workspace, defined in `decompiler/Cargo.toml`.
[decompiler/Cargo.toml:3-5]()
This workspace encompasses multiple crates, each serving a specific purpose within the decompiler's architecture.

```toml
[workspace]
resolver = "2"
members = ["crates/*"]

[workspace.package]
version = "0.1.0"
edition = "2021"
rust-version = "1.90"
license = "Apache-2.0"
publish = false

[workspace.dependencies]
# ... shared dependencies ...
kuna-base = { path = "crates/kuna-base" }
kuna-num = { path = "crates/kuna-num" }
kuna-sleigh = { path = "crates/kuna-sleigh" }
kuna-decomp = { path = "crates/kuna-decomp" }
kuna-analysis = { path = "crates/kuna-analysis" }
kuna-console = { path = "crates/kuna-console" }
# ... other crates ...
```
Sources: [decompiler/Cargo.toml:1-34]()

The `members = ["crates/*"]` declaration indicates that all directories within `decompiler/crates/` are part of the workspace.
[decompiler/Cargo.toml:5]()

Key crates and their roles:

*   `kuna-base`: Foundational utilities and common types.
*   `kuna-num`: Numeric utilities.
*   `kuna-sleigh`: The SLEIGH runtime and core logic.
    [CLAUDE.md:20]()
*   `kuna-slacomp`: The SLEIGH compiler, producing the `slacomp` executable.
    [CLAUDE.md:20]()
*   `kuna-decomp`: The main decompiler engine, organized by phase (`p0_knowledge/`…`p9_emit/`, plus `substrate/` and `infra/`).
    [CLAUDE.md:20]()
*   `kuna-analysis`: The program preparation tier, handling loaders, analyzers (ELF markup, strings, DWARF, function discovery), and demangling.
    [CLAUDE.md:20](), [decompiler/crates/kuna-analysis/src/analyzers/demangle/mod.rs:1-81]()
*   `kuna-console`: Provides the `decomp_dbg` and `decomp_test_dbg` binaries for console-based interaction and testing.
    [CLAUDE.md:20]()
*   `kuna-cli`: The user-facing `kuna` command-line interface.
    [CLAUDE.md:20]()
*   `kuna-ghidra`: The Ghidra frontend integration.
    [CLAUDE.md:20]()
*   `kuna-wasm`: The WebAssembly frontend for browser usage.
    [CLAUDE.md:20]()
*   `kuna-harness`: Contains the `decomp_test_dbg` binary used by the `test` targets.
    [Makefile:27]()

Shared dependencies are defined under `[workspace.dependencies]` to ensure consistent versions and reduce duplication.
[decompiler/Cargo.toml:14-34]()

## Release and Versioning

Kuna employs a `MAJOR.MINOR` versioning scheme.
[docs/release.md:8]()

*   **MAJOR**: Stored in the top-level `VERSION` file. It is manually updated by a maintainer.
    [docs/release.md:10-12]()
*   **MINOR**: Not explicitly stored, but derived as the number of commits on `main` since the `VERSION` file last changed.
    [docs/release.md:13-14]()

This scheme means that a `MAJOR` bump resets the `MINOR` to `0`. `MINOR` numbers can skip in releases because releases are nightly and batch multiple commits.
[docs/release.md:17-22]()

The `make version` target (or `bash scripts/version.sh`) computes the current version.
[Makefile:96-97](), [docs/release.md:30-31]()

When building for release, the `KUNA_VERSION` environment variable is set, which `kuna-cli` bakes into the binary. `kuna --version` then reports this value.
[docs/release.md:37-42]()

## CI Workflows

The project uses GitHub Actions for continuous integration and release management.

### `tests.yml`

This workflow runs all four primary gates on every push to `main`:
[CLAUDE.md:44]()

1.  `make test`: Datatest corpus parity.
    [CLAUDE.md:39]()
2.  `make test-stages`: Stage-issue corpus parity.
    [CLAUDE.md:40]()
3.  `make rust-test`: Full Cargo workspace suite.
    [CLAUDE.md:41]()
4.  `make check-spec`: `docs/spec/` anchors and option coverage.
    [CLAUDE.md:42]()

Additionally, `kuna catalog --check` and `make lint` are run.
[CLAUDE.md:44, CLAUDE.md:61]()

For pull requests from branches within the repository, `make rust-test` is skipped by default to save CI time, but can be triggered by adding the `full-ci` label.
[CLAUDE.md:45-51]()

### `release.yml`

This workflow handles binary releases and is triggered nightly, on `VERSION` file changes, or manually.
[github/workflows/release.yml:22-33]()
It performs the following jobs:
[github/workflows/release.yml:51-116]()

1.  **version**: Computes `MAJOR.MINOR` and skips the run if the tag already exists.
    [github/workflows/release.yml:52-74]()
2.  **build**: Builds `kuna-cli`, `kuna-console`, `kuna-slacomp`, and `kuna-ghidra` for various platforms (Linux, macOS, Windows).
    [github/workflows/release.yml:75-165]()
    It packages these into archives (`.tar.gz` or `.zip`) and uploads `kuna_ghidra` binaries as artifacts for the `ghidra-ext` job.
    [github/workflows/release.yml:141-173]()
3.  **specs**: Compiles all `.slaspec` files into `.sla` files once on Linux and packages the `specs/` tree.
    [github/workflows/release.yml:240-250]()
4.  **ghidra-ext**: Packages the ready-to-install `KunaDecompiler` Ghidra extension, staging the prebuilt `kuna_ghidra` backends.
    [github/workflows/release.yml:252-310]()
5.  **release**: Creates a GitHub Release with all generated assets and tags the built commit.
    [github/workflows/release.yml:312-320]()

```mermaid
graph TD
    subgraph "GitHub Actions"
        A[Push to main / Schedule / Workflow Dispatch] --> B{release.yml workflow}

        B --> C[version job: Compute MAJOR.MINOR]
        C -- Tag exists? --> D{Skip remaining jobs}
        C -- Tag free --> E[build job (matrix): Build binaries for platforms]
        C -- Tag free --> F[specs job: Compile SLEIGH specs]

        E --> G[Upload kuna-* archives]
        E --> H[Upload ghidra-bin-* artifacts]

        F --> I[Upload kuna-v<ver>-specs.tar.gz]

        H --> J[ghidra-ext job: Package Ghidra extension]
        J --> K[Upload kuna-v<ver>-KunaDecompiler-ghidra.zip]

        G & I & K --> L[release job: Create GitHub Release]
        L --> M[Tag commit vMAJOR.MINOR]
    end

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Release Workflow
Sources: [github/workflows/release.yml:1-332](), [docs/release.md:1-139]()

Sources:
[Makefile:1-113]()
[README.md:1-102]()
[CLAUDE.md:1-108]()
[decompiler/Cargo.toml:1-43]()
[decompiler/crates/kuna-analysis/Cargo.toml:1-27]()
[decompiler/crates/kuna-analysis/src/analyzers/demangle/mod.rs:1-144]()
[decompiler/crates/kuna-cli/src/specs.rs:1-110]()
[docs/release.md:1-139]()
[github/workflows/release.yml:1-332]()
[.gitignore:1-50]()

---

# Page: Architecture and the Phase Model

# Architecture and the Phase Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-base/src/xml.rs](decompiler/crates/kuna-base/src/xml.rs)
- [decompiler/crates/kuna-decomp/phases.toml](decompiler/crates/kuna-decomp/phases.toml)
- [decompiler/crates/kuna-decomp/src/infra/architecture.rs](decompiler/crates/kuna-decomp/src/infra/architecture.rs)
- [decompiler/crates/kuna-decomp/src/infra/architecture/tests.rs](decompiler/crates/kuna-decomp/src/infra/architecture/tests.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_option_dispatch.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_option_dispatch.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/options.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/options.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/mod.rs](decompiler/crates/kuna-decomp/src/p4_calls/mod.rs)
- [decompiler/crates/kuna-decomp/src/substrate/context.rs](decompiler/crates/kuna-decomp/src/substrate/context.rs)
- [decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs](decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs)
- [decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json](decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json)
- [docs/baseline-stages.json](docs/baseline-stages.json)
- [docs/history.md](docs/history.md)
- [docs/options.md](docs/options.md)
- [docs/spec/04-calls-and-prototypes.md](docs/spec/04-calls-and-prototypes.md)

</details>



This page details the `Architecture` "god object" in the kuna decompiler, which serves as the central repository for configuration, analysis state, and various decompiler components. It also explains the P0 knowledge plane and its relationship to the P1-P9 decompiler phases, how `phases.toml` defines these stages, and the ownership of documentation chapters in `docs/spec/`. Finally, it touches upon Ghidra fidelity and DIV notes.

## The Architecture 'God Object'

The `Architecture` struct, defined in `kuna-decomp/src/infra/architecture.rs` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:1-7](), is the central hub for the decompiler's state and configuration. It owns critical components such as:

*   **Disassembly Engine**: `Translate`/Sleigh [decompiler/crates/kuna-decomp/src/infra/architecture.rs:13]()
*   **Symbol Database**: [`Database`] [decompiler/crates/kuna-decomp/src/infra/architecture.rs:13]()
*   **Option Database**: [`OptionDatabase`] [decompiler/crates/kuna-decomp/src/infra/architecture.rs:14]()
*   **Action Database**: [`ActionDatabase`] [decompiler/crates/kuna-decomp/src/infra/architecture.rs:14]()
*   **User Operation Manager**: [`UserOpManage`] [decompiler/crates/kuna-decomp/src/infra/architecture.rs:14]()
*   **P-code Injection Library**: [decompiler/crates/kuna-decomp/src/infra/architecture.rs:14]()
*   **Context Database**: [`ContextDatabase`] [decompiler/crates/kuna-decomp/src/infra/architecture.rs:15]()
*   **Analysis-tuning Configuration Values**: [decompiler/crates/kuna-decomp/src/infra/architecture.rs:15-16]()

Many parts of the C++ `Architecture` have been faithfully ported, including configuration fields, kuna anchor flags (which are `bool` fields on `Architecture` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:40-41]()), ownership of the `Translate` engine, the `Database` symbol table, `OptionDatabase`, `ActionDatabase`, `UserOpManage`, and the SLEIGH-backed p-code injection library. Other components, such as the data-type factory, prototype models, print language, and loader, are stubbed for future porting [decompiler/crates/kuna-decomp/src/infra/architecture.rs:26-34]().

The `Architecture` also manages "kuna anchor flags," which are boolean flags that influence the decompiler's behavior at various stages. These flags are exposed through the option surface via `OptionValues` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:41-42]().

```mermaid
graph TD
    subgraph "kuna-decomp::infra::architecture::Architecture"
        A[Architecture] --> B(Translate Engine (Sleigh))
        A --> C(Database (Symbol Table))
        A --> D(OptionDatabase)
        A --> E(ActionDatabase)
        A --> F(UserOpManage)
        A --> G(PcodeInjectLibrarySleigh)
        A --> H(ContextDatabase)
        A --> I(Configuration Flags)
        A --> J(Funcdata Construction)
    end

    subgraph "P0 Knowledge Plane"
        D --> D1(OptionValues)
        C --> C1(GlobalEntry Snapshot)
    end

    subgraph "Decompiler Pipeline (P1-P9)"
        J --> P2[P2: Lift and Flow Recovery]
        J --> P3[P3: SSA Construction]
        J --> P4[P4: Calls, Prototypes, ABIs]
        J --> P5[P5: Type System and Inference]
        J --> P6[P6: Variables, Merge, Stack Layout]
        J --> P7[P7: Regions and Structure Recovery]
        J --> P8[P8: Regions and Structure Recovery]
        J --> P9[P9: Emission and Output Languages]
    end

    D1 -- "Influences" --> P2
    D1 -- "Influences" --> P3
    D1 -- "Influences" --> P4
    D1 -- "Influences" --> P5
    D1 -- "Influences" --> P6
    D1 -- "Influences" --> P7
    D1 -- "Influences" --> P8
    D1 -- "Influences" --> P9

    C1 -- "Provides Symbol Info" --> P4
    C1 -- "Provides Symbol Info" --> P5
    C1 -- "Provides Symbol Info" --> P6
    C1 -- "Provides Symbol Info" --> P9
```
**Diagram: Architecture God Object and its Connections**

Sources:
* `decompiler/crates/kuna-decomp/src/infra/architecture.rs`

## P0 Knowledge Plane vs. P1–P9 Phases

The decompiler operates on a phase model, ranging from P0 to P9.

*   **P0: Knowledge & Configuration Plane** [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs:84]()
    This is the initial stage where global knowledge and configuration are established. It includes:
    *   **Option Database**: The `OptionDatabase` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:67]() stores all settable options that control the decompiler's behavior. These options are defined in `phases.toml` and documented in `docs/options.md`.
    *   **Symbol Database**: The `Database` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:60]() holds global symbols and their properties. `GlobalEntry` [decompiler/crates/kuna-decomp/src/substrate/context.rs:86]() records flattened symbol information for efficient lookup during decompilation.
    *   **P0 Assertions**: These are directives that can be set via the CLI to influence the decompiler's initial state.

*   **P1–P9: Decompiler Phases**
    These phases represent the core decompilation pipeline, transforming the input binary into high-level code. Each phase has a specific purpose and produces an artifact. The phases are:
    *   **P1: Initial P-code Generation & Global Mapping**: This phase involves the initial lifting of machine code to P-code and mapping global variables.
    *   **P2: Lift and Flow Recovery**: Focuses on generating P-code, recovering control flow, and handling jump tables.
    *   **P3: SSA Construction and Simplification**: Builds Static Single Assignment (SSA) form and performs various simplifications.
    *   **P4: Calls, Prototypes and ABIs**: Analyzes function calls, recovers function prototypes, and handles Application Binary Interfaces (ABIs).
    *   **P5: Type System and Inference**: Infers data types and propagates type information throughout the code.
    *   **P6: Variables, Merge and Stack Layout**: Recovers high-level variables, merges related data, and determines stack frame layouts.
    *   **P7–P8: Regions and Structure Recovery**: Forms control flow regions and structures them into high-level constructs like `if`/`loop`/`switch` statements.
    *   **P9: Emission and Output Languages**: Generates the final output in a target language (e.g., C or Rust).

The `phases.toml` file is the single source of truth for defining these phases and their associated groups, subphases, and settable options.

```mermaid
graph TD
    subgraph "Decompiler Pipeline"
        P0["P0: Knowledge & Configuration Plane"] --> P1["P1: Initial P-code & Global Mapping"]
        P1 --> P2["P2: Lift and Flow Recovery"]
        P2 --> P3["P3: SSA Construction & Simplification"]
        P3 --> P4["P4: Calls, Prototypes & ABIs"]
        P4 --> P5["P5: Type System & Inference"]
        P5 --> P6["P6: Variables, Merge & Stack Layout"]
        P6 --> P7["P7: Regions & Structure Recovery"]
        P7 --> P8["P8: Regions & Structure Recovery"]
        P8 --> P9["P9: Emission & Output Languages"]
    end

    subgraph "P0 Components"
        OD[OptionDatabase]
        SD[SymbolDatabase]
        PA[P0 Assertions]
    end

    OD -- "Configures" --> P1
    OD -- "Configures" --> P2
    OD -- "Configures" --> P3
    OD -- "Configures" --> P4
    OD -- "Configures" --> P5
    OD -- "Configures" --> P6
    OD -- "Configures" --> P7
    OD -- "Configures" --> P8
    OD -- "Configures" --> P9

    SD -- "Provides Global Info" --> P1
    SD -- "Provides Global Info" --> P4
    SD -- "Provides Global Info" --> P5
    SD -- "Provides Global Info" --> P6
    SD -- "Provides Global Info" --> P9

    PA -- "Initial State" --> P0
```
**Diagram: P0 Knowledge Plane and Decompiler Phases**

Sources:
* `decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs`
* `decompiler/crates/kuna-decomp/src/infra/architecture.rs`
* `decompiler/crates/kuna-decomp/src/substrate/context.rs`

## `phases.toml`

The `phases.toml` file [decompiler/crates/kuna-decomp/phases.toml]() is the authoritative source for defining the decompiler's phase model. It contains four static tables:

1.  **`groupTable`**: Maps action/rule group names to their dominant phase and subphase [decompiler/crates/kuna-decomp/phases.toml:10-247](). For example, the `protorecovery` group belongs to `P4` and the `prototype-source` subphase [decompiler/crates/kuna-decomp/phases.toml:21-23]().
2.  **`substageTable`**: Defines named decision points within phases, including their phase and rewind targets [decompiler/crates/kuna-decomp/phases.toml:249-250]().
3.  **`surfaceTable`**: (Not shown in provided content, but implied by `kuna_num_surfaces` [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs:35]())
4.  **`settableTable`**: Lists all settable options, their default values, phase, subphase, strength, rewind target, issue, summary, usage instructions, example, source decompiler, inspiration, change kind, tier, and symptoms [decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json:1-6]().

The `build.rs` script reads `phases.toml` to generate static tables, the typed `OptionValues` struct, and live-value matching logic. This ensures that any changes to the phase model or options are reflected consistently across the codebase.

The `settableTable` is particularly important as it defines the control surface for the decompiler. Options are categorized into three tiers:

*   **Toggleable transforms**: Restructure, duplicate, remove, or insert code. These are the primary on/off controls.
*   **Analysis & loader passes**: Control what is discovered and decoded before decompilation.
*   **Core rendering defaults**: Affect rendering, naming, and peepholes, typically for upstream byte-parity or unusual consumers.

The `docs/options.md` file [docs/options.md:1-5]() is automatically generated from the `settableTable` in `phases.toml`, providing a comprehensive catalog of all available options and their effects.

```mermaid
graph TD
    A[phases.toml] --> B{build.rs}
    B --> C[Static Tables (Rust)]
    B --> D[OptionValues Struct]
    B --> E[Live-Value Match Logic]
    A --> F[docs/options.md (Generated)]

    subgraph "phases.toml Sections"
        G[groupTable]
        H[substageTable]
        I[settableTable]
    end

    G -- "Maps groups to phases" --> C
    H -- "Defines decision points" --> C
    I -- "Defines settable options" --> C
    I -- "Defines settable options" --> D
    I -- "Documents options" --> F

    D -- "Used by" --> J[Architecture::set_kuna_option]
    J -- "Controls" --> K[Decompiler Behavior]
```
**Diagram: `phases.toml` and its Generated Artifacts**

Sources:
* `decompiler/crates/kuna-decomp/phases.toml`
* `decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs`
* `decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json`
* `docs/options.md`

## `docs/spec` Chapter Ownership

The `docs/spec/` directory contains detailed documentation for various aspects of the decompiler. Each chapter typically corresponds to a specific phase or a major component. For example, `docs/spec/04-calls-and-prototypes.md` [docs/spec/04-calls-and-prototypes.md:1-2]() describes the behavior of call and prototype recovery, which is primarily handled in **P4**.

These documentation chapters serve as a reference for understanding the algorithms and design decisions behind each decompiler stage. They often include detailed explanations of how specific options (defined in `phases.toml`) influence the behavior of the decompiler.

## Ghidra Fidelity/DIV Notes

kuna was initially a byte-for-byte port of the Ghidra C++ decompiler [docs/history.md:21](). The development process emphasized strict fidelity to the upstream Ghidra behavior, with a rigorous verification process involving differential testing against the original C++ oracle [docs/history.md:37-40]().

**Divergences (DIV-N)**: While the goal was byte-for-byte parity, some intentional divergences were introduced for improvements or to address specific issues. These divergences are documented with `DIV-N` identifiers. For example, `truthycond` option is `on` by default (DIV-36) for more idiomatic C output [decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json:4](). Similarly, `braceelide` is `on` by default (DIV-37) for improved readability [decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json:5]().

**Losses (LOSS-NNN)**: The porting process also identified "losses," which are documented divergences where the Rust implementation does not perfectly replicate the C++ behavior, often due to design choices or limitations. For instance, the XML parser in `kuna-base/src/xml.rs` [decompiler/crates/kuna-base/src/xml.rs:52-59]() deliberately diverges from the C++ `YYMAXDEPTH` limit for XML nesting depth, accepting arbitrarily deep documents.

**Upstream Issues**: The `history.md` file notes that 37 public Ghidra issues were fixed during the C++ rewrite era, with 20 of them being option-gated decision points [docs/history.md:22-23](). This indicates that some options in `phases.toml` directly address known issues or provide alternative behaviors compared to upstream Ghidra.

The `baseline-stages.json` file [docs/baseline-stages.json:1-91]() contains a list of passing datatest assertions, many of which describe specific behaviors or fixes related to Ghidra's original output or known issues. These assertions serve as a regression test suite to ensure that changes do not reintroduce old bugs or break expected behavior.

Sources:
* `docs/history.md`
* `decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json`
* `decompiler/crates/kuna-base/src/xml.rs`
* `docs/baseline-stages.json`

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/src/pass.rs](decompiler/crates/kuna-analysis/src/pass.rs)
- [decompiler/crates/kuna-analysis/src/passes.rs](decompiler/crates/kuna-analysis/src/passes.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/README.md](decompiler/crates/kuna-analysis/tests/fixtures/README.md)
- [decompiler/crates/kuna-cli/src/decompile.rs](decompiler/crates/kuna-cli/src/decompile.rs)
- [decompiler/crates/kuna-cli/src/decompile/script.rs](decompiler/crates/kuna-cli/src/decompile/script.rs)
- [decompiler/crates/kuna-cli/src/decompile_all.rs](decompiler/crates/kuna-cli/src/decompile_all.rs)
- [decompiler/crates/kuna-cli/src/decompile_project.rs](decompiler/crates/kuna-cli/src/decompile_project.rs)
- [decompiler/crates/kuna-cli/src/interior.rs](decompiler/crates/kuna-cli/src/interior.rs)
- [decompiler/crates/kuna-cli/src/jobs.rs](decompiler/crates/kuna-cli/src/jobs.rs)
- [decompiler/crates/kuna-cli/src/main.rs](decompiler/crates/kuna-cli/src/main.rs)
- [decompiler/crates/kuna-cli/src/project_stream.rs](decompiler/crates/kuna-cli/src/project_stream.rs)
- [decompiler/crates/kuna-cli/tests/decompile_all_cli.rs](decompiler/crates/kuna-cli/tests/decompile_all_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_cli.rs](decompiler/crates/kuna-cli/tests/decompile_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_project_cli.rs](decompiler/crates/kuna-cli/tests/decompile_project_cli.rs)
- [decompiler/crates/kuna-cli/tests/integration.rs](decompiler/crates/kuna-cli/tests/integration.rs)
- [decompiler/crates/kuna-console/src/engine.rs](decompiler/crates/kuna-console/src/engine.rs)
- [decompiler/crates/kuna-console/src/kuna_console/tests.rs](decompiler/crates/kuna-console/src/kuna_console/tests.rs)
- [decompiler/crates/kuna-console/src/project.rs](decompiler/crates/kuna-console/src/project.rs)
- [docs/cli.md](docs/cli.md)
- [docs/spec/00-overview.md](docs/spec/00-overview.md)
- [docs/spec/01-program-prep.md](docs/spec/01-program-prep.md)

</details>



This section provides a high-level overview of the `kuna` command-line interface (CLI) binary, the main user-facing entrypoint for the kuna decompiler system. It explains the overall structure of the CLI commands and their families, outlines how the CLI drives the underlying engine, and links to child pages for detailed reference and usage information on each group of subcommands.

---

## Overview of the `kuna` CLI Binary

The primary CLI binary is a single Rust executable named `kuna`. This binary consolidates comprehensive decompilation and analysis functionalities under multiple subcommands, each targeting a specific aspect of binary reverse engineering workflows.

- The CLI serves as a front to the entire pipeline, from initial loading and analysis of executable files, through per-function decompilation, to inspection queries like cross-references and string extraction.
- It also manages compilation and verification of processor specs, integration with external agents, and testing and benchmarking suites.
- `kuna` dispatches subcommands internally via a command handler table that associates each subcommand string with the responsible function (see `decompiler/crates/kuna-cli/src/main.rs`, lines 40-63).

Invoking `kuna` with `--help` or without arguments prints usage instructions listing all available subcommands and accepts common flags like `--version`.

Subcommand help is available for each via standard `kuna <subcommand> --help`, providing command-line flag descriptions and JSON output schema details without requiring input files. This aids both interactive exploration and automation.

Error diagnostics, especially for early loading issues or invalid flags, are designed to be clear and robust, and there are graceful fallbacks for corrupted binaries or malformed headers (see `docs/cli.md`, lines 15-80).

---

## Major Subcommand Families

The `kuna` CLI surface can be logically grouped into families based on their roles and scope in the analysis/decompilation lifecycle.

```mermaid
graph TB
  CLI["kuna CLI binary"]
  CLI --> DecompileCmds["Decompile Commands"]
  CLI --> InspectCmds["Inspection Commands"]
  CLI --> OptionsCmds["Options, Modes, Catalog and Assertions"]
  CLI --> SpecsCmd["Specs and Compilation"]
  CLI --> TestCmd["Test and Baseline"]
  CLI --> IntegrationCmds["Integrations and Skills"]

  DecompileCmds --> Decompile["decompile"]
  DecompileCmds --> DecompileAll["decompile-all", "functions"]
  DecompileCmds --> DecompileProject["decompile-project"]
  DecompileCmds --> DecompileGraph["decompile-graph"]

  InspectCmds --> Xrefs["xrefs"]
  InspectCmds --> Strings["strings"]
  InspectCmds --> Disassemble["disassemble", "read"]
  InspectCmds --> Crypto["crypto"]
  InspectCmds --> Unpack["unpack"]

  OptionsCmds --> Catalog["catalog"]
  OptionsCmds --> Modes["modes"]
  OptionsCmds --> AssertDeclarations["install-skill", "assert", "option"]

  SpecsCmd --> Specs["specs"]

  TestCmd --> Test["test"]
```

**Explanation:**

- **Decompile Commands** — For driving whole-binary or single-function decompilation passes with fine control over parallelism, streaming, callee-first ordering, and result export.

- **Inspection Commands** — Query-oriented commands used for exploring cross-references, extracting strings, disassembly, crypto analysis, and unpacking.

- **Options, Modes, Catalog, and Assertions** — Configuration and metadata controls, including the curated catalog of settable P0 options, mode presets, CLI assertions, and skill installations that embed LLM agents and scripted reasoning.

Child pages cover these topics in full detail.

Sources: `decompiler/crates/kuna-cli/src/main.rs:44-63`()

---

## Decompile Commands

The bulk of functional activity is in "decompile" and its sibling commands:

- `decompile` — Single-function decompilation invoking the internal engine (`decomp_dbg`), capturing and printing C source or JSON.
- `decompile-all` / `functions` — Batch decompilation over all or filtered functions with options for concurrency, discovery oracles, and error handling.
- `decompile-project` — Export decompiled code as a project layout with streaming and batch processing.
- `decompile-graph` — Output function call graph-centric views, with labelling and structural options for interactive analysis.

These commands share core loader and architecture initialization code, support mode presets (e.g. `reliable`, `fast`), and employ complex options such as function bounds and assertions.

The decompilation pipeline reads whole-binary facts produced by `kuna-analysis` and uses P0–P9 phase processing in `kuna-decomp` to transform each function.

For details, see [Decompile Commands](#2.1).

Sources: 
- `decompiler/crates/kuna-cli/src/decompile_all.rs:1-131`()
- `decompiler/crates/kuna-cli/src/decompile.rs:1-162`()
- `decompiler/crates/kuna-cli/src/main.rs:44-63`()

---

## Inspection Commands

A suite of commands provide detailed querying and low-level code views:

- `xrefs` — Find cross-reference relationships by address or symbol name.
- `strings` — Extract string literals with encoding and filtering options, linked with data and code references.
- `disassemble` — Text or JSON disassembly for ranges or named functions.
- `read` — Hex dump views complementing disassembly.
- `crypto` — Analysis of embedded cryptographic constructs.
- `unpack` — Detection and unpacking of packed executables or compressed segments.

These commands rely on specialized analyzers in `kuna-analysis` that run during loading and preparation, and display results in structured JSON or text.

For details, see [Inspection Commands: xrefs, strings, disassemble, read, crypto, unpack](#2.2).

Sources:
- `decompiler/crates/kuna-cli/src/xrefs.rs` (not shown, implied)
- `decompiler/crates/kuna-cli/src/strings.rs` (not shown, implied)
- `decompiler/crates/kuna-cli/src/disassemble.rs`()
- `decompiler/crates/kuna-cli/src/crypto.rs` (not shown, implied)
- `decompiler/crates/kuna-cli/src/unpack.rs` (not shown, implied)
- `decompiler/crates/kuna-cli/src/main.rs:44-63`()

---

## Options, Modes, Catalog and Assertions

Configuration management subcommands provide:

- A catalog of P0 settable options, exposing toggles that enable/disable program-prep analysis passes and decompiler features.
- A set of named "modes" defining presets which balance reliable vs aggressive analysis or speed vs completeness.
- The `--option` flag machinery that dispatches configuration settings seamlessly into the engine's option database.
- The `--assert` directive plane to declare invariant or heuristic assertions checked at runtime to catch assumption violations.
- `install-skill` installs embedded intelligent-assistant skills for LLM agents to use, far more efficient than querying the CLI raw.

This layer sits at the P0 knowledge plane and orchestrates enabling/disabling passes and analysis heuristics which affect all other subcommands' behavior.

For details, see [Options, Modes, Catalog and Assertions](#2.3).

Sources:
- `docs/options.md` (not shown)
- `decompiler/crates/kuna-cli/src/skill.rs` (not shown)
- `decompiler/crates/kuna-cli/src/assertdecl.rs` (not shown)
- `decompiler/crates/kuna-cli/src/catalog.rs` (not shown)
- `decompiler/crates/kuna-cli/src/main.rs:44-63`()

---

## Other Commands and Integration Points

There are additional utility and integration commands accessible through `kuna` to round out the reverse engineering workflow:

- `specs` — Work with SLEIGH processor specifications: compile, verify, and sync upstream Ghidra specs.
- `test` — Run unit and datatest suites verifying behavior, baseline comparisons, regression tests.
- `catalog`, `modes` — Query or dump configuration catalogs and presets.
- Agent integration commands, e.g. `install-skill`, facilitate interaction with modern interactive Large Language Models embedding knowledge about the decompiler.

---

## Architectural Bridge: CLI to Core Crates

The CLI drives two principal crates:

- `kuna-analysis` — the program prep tier (P0–P1) responsible for loading object files, running entry discovery, symbol extraction, and annotation analysis passes. It emits additive "fact" outputs that seed the knowledge plane.
- `kuna-decomp` — the per-function decompilation tier (P2–P9), which reads knowledge from the database layer, constructs IRs, applies the phased analysis pipeline, and emits code or other representations.

```mermaid
flowchart TD
  CLI["kuna CLI Binary"]
  Analysis["kuna-analysis\n(P0–P1 Program Preparation)"]
  Knowledge["Knowledge Plane\n(Symbol DB, Facts)"]
  Decompiler["kuna-decomp\n(P2–P9 Decompilation Pipeline)"]
  Output["Text / JSON / Project / Graph Output"]

  CLI -->|Load Binaries, Run Passes| Analysis
  Analysis -->|Commit Facts| Knowledge
  CLI -->|Query / Configure| Knowledge
  CLI -->|Request Function Decomp| Decompiler
  Decompiler --> Output
```

Sources:  
- `decompiler/crates/kuna-cli/src/main.rs:60-63`  
- `docs/spec/00-overview.md:37-107`  
- `docs/spec/01-program-prep.md:9-105`  
- `decompiler/crates/kuna-analysis/src/passes.rs:1-110`  

---

## How These Subcommands Interrelate

- The initial loading and preparation of the binary (in `kuna-analysis`) is always done once and cached in a 'stash → flags → gated commit' manner via the internal `ConsoleProgram` engine. This tightly controls which analysis passes are run based on CLI flags and environment.
- Decompile commands rely on the committed knowledge plane facts to perform their syntax reconstruction in `kuna-decomp`.
- Inspection commands query the knowledge plane or run lightweight analyses on demand.
- Options and modes configure which analyses run and how aggressive they behave in both tiers.
- Project and graph commands build upon the decompile commands but add batch control, streaming, and call-graph ordering.
- Skill installation commands embed AI-assist knowledge unlocking external integrations.

This layered design enforces separation but allows rich configurability and reuse for different analysis purposes.

---

# Child Pages

For complete usage and technical detail on each command family and their internal workflow, see the linked child pages:

- [Decompile Commands](#2.1) — details on all decompilation-related commands including project streaming, job parallelism, and callee-first ordering.

- [Inspection Commands: xrefs, strings, disassemble, read, crypto, unpack](#2.2) — reference for query commands and supported analyzers.

- [Options, Modes, Catalog and Assertions](#2.3) — comprehensive catalog of options, mode presets, assertion directives, and skill installation.

---

This overview encapsulates the `kuna` CLI structure at a high level and provides the roadmap for effectively using the tool through its diverse command set.

# Summary Table of Key Commands and Categories

| Command Family                | Commands                                         | Description                                                    |
|------------------------------|-------------------------------------------------|----------------------------------------------------------------|
| Decompile Commands            | `decompile`, `decompile-all`, `decompile-project`, `decompile-graph`, `functions` | Whole-binary and per-function decompilation with concurrency, feedback, and project export support. |
| Inspection Commands           | `xrefs`, `strings`, `disassemble`, `read`, `crypto`, `unpack` | Various analysis and lookup queries on extracted binary information. |
| Options, Modes, and Assertion | `catalog`, `modes`, `install-skill`, plus `--option`, `--assert` flags | Configuration presets, option catalogs, declarative assertions, and AI skill installation. |
| Specs and Testing             | `specs`, `test`                                  | Processor spec compilation and verification, test suite execution. |
| Integrations and Agent Skills | `install-skill`                                  | Embedded skill installation for AI agent integrations.         |

Sources:  
- `decompiler/crates/kuna-cli/src/main.rs:1-132`  
- `docs/cli.md:1-130`  
- `decompiler/crates/kuna-cli/src/decompile_all.rs:1-131`  
- `decompiler/crates/kuna-cli/src/decompile.rs:1-162`  
- `docs/spec/00-overview.md:37-113`  
- `docs/spec/01-program-prep.md:1-105`  
- `decompiler/crates/kuna-analysis/src/passes.rs:1-107`  
- `decompiler/crates/kuna-console/src/engine.rs:1-155`

---

# Page: Decompile Commands

# Decompile Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/src/listing/kuna_poolref.rs](decompiler/crates/kuna-analysis/src/listing/kuna_poolref.rs)
- [decompiler/crates/kuna-analysis/src/listing/kuna_switchtable.rs](decompiler/crates/kuna-analysis/src/listing/kuna_switchtable.rs)
- [decompiler/crates/kuna-analysis/src/pass.rs](decompiler/crates/kuna-analysis/src/pass.rs)
- [decompiler/crates/kuna-analysis/src/passes.rs](decompiler/crates/kuna-analysis/src/passes.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/README.md](decompiler/crates/kuna-analysis/tests/fixtures/README.md)
- [decompiler/crates/kuna-analysis/tests/fixtures/pe_switchdelta_x86_64.exe](decompiler/crates/kuna-analysis/tests/fixtures/pe_switchdelta_x86_64.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/pe_switchdelta_x86_64.py](decompiler/crates/kuna-analysis/tests/fixtures/pe_switchdelta_x86_64.py)
- [decompiler/crates/kuna-analysis/tests/fixtures/switchtable_pic_x86_64](decompiler/crates/kuna-analysis/tests/fixtures/switchtable_pic_x86_64)
- [decompiler/crates/kuna-analysis/tests/fixtures/switchtable_pic_x86_64.s](decompiler/crates/kuna-analysis/tests/fixtures/switchtable_pic_x86_64.s)
- [decompiler/crates/kuna-cli/src/decompile.rs](decompiler/crates/kuna-cli/src/decompile.rs)
- [decompiler/crates/kuna-cli/src/decompile/script.rs](decompiler/crates/kuna-cli/src/decompile/script.rs)
- [decompiler/crates/kuna-cli/src/decompile_all.rs](decompiler/crates/kuna-cli/src/decompile_all.rs)
- [decompiler/crates/kuna-cli/src/decompile_graph.rs](decompiler/crates/kuna-cli/src/decompile_graph.rs)
- [decompiler/crates/kuna-cli/src/decompile_project.rs](decompiler/crates/kuna-cli/src/decompile_project.rs)
- [decompiler/crates/kuna-cli/src/interior.rs](decompiler/crates/kuna-cli/src/interior.rs)
- [decompiler/crates/kuna-cli/src/jobs.rs](decompiler/crates/kuna-cli/src/jobs.rs)
- [decompiler/crates/kuna-cli/src/main.rs](decompiler/crates/kuna-cli/src/main.rs)
- [decompiler/crates/kuna-cli/src/project_stream.rs](decompiler/crates/kuna-cli/src/project_stream.rs)
- [decompiler/crates/kuna-cli/tests/decompile_all_cli.rs](decompiler/crates/kuna-cli/tests/decompile_all_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_cli.rs](decompiler/crates/kuna-cli/tests/decompile_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_graph_cli.rs](decompiler/crates/kuna-cli/tests/decompile_graph_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_project_cli.rs](decompiler/crates/kuna-cli/tests/decompile_project_cli.rs)
- [decompiler/crates/kuna-cli/tests/xrefs_cli.rs](decompiler/crates/kuna-cli/tests/xrefs_cli.rs)
- [decompiler/crates/kuna-console/src/engine.rs](decompiler/crates/kuna-console/src/engine.rs)
- [decompiler/crates/kuna-console/src/kuna_console/tests.rs](decompiler/crates/kuna-console/src/kuna_console/tests.rs)
- [decompiler/crates/kuna-console/src/project.rs](decompiler/crates/kuna-console/src/project.rs)
- [decompiler/crates/kuna-console/tests/verify_switchtable.rs](decompiler/crates/kuna-console/tests/verify_switchtable.rs)
- [docs/cli.md](docs/cli.md)
- [docs/spec/00-overview.md](docs/spec/00-overview.md)
- [docs/spec/01-program-prep.md](docs/spec/01-program-prep.md)

</details>



This page details the `kuna` CLI commands related to decompilation: `decompile`, `decompile-all`, `decompile-project`, and `decompile-graph`. It covers their purpose, how they interact with the underlying `kuna-analysis` and `kuna-decomp` tiers, and specific features like project streaming, job parallelism, and callee-first ordering.

## `decompile`

The `decompile` command is the Rust port of `kuna/decompile.py` [decompiler/crates/kuna-cli/src/decompile.rs:1-2](). It decompiles a single function, specified either by name or address.

It operates in two primary modes:
*   **Text Output**: Drives the `decomp_dbg` console with a sequence of commands (`load file`, `read symbols`, `option`, `load function`/`load addr`, `decompile`, `print C`) and captures the decompiled C output [decompiler/crates/kuna-cli/src/decompile.rs:6-9](). This output is byte-identical to the Python tool.
*   **JSON Output**: When the `--json` flag is used, `decompile` routes the function selection through the `decompile-all`'s parser, decompile loop, and serializer [decompiler/crates/kuna-cli/src/decompile.rs:15-17](). This ensures that the JSON output for a single function matches the record shape produced by `decompile-all`, providing a consistent machine-readable format. This path loads the binary in-process, unlike the text output which spawns `decomp_dbg` [decompiler/crates/kuna-cli/src/decompile.rs:17-19]().

### Command Line Arguments
The `decompile` command accepts various arguments to control its behavior:
*   `binary`: The path to the binary file.
*   `target`: The function to decompile, by name or address. Addresses can be prefixed with `0x` [decompiler/crates/kuna-cli/src/decompile.rs:68-71]().
*   `--addr`: Forces interpretation of `target` as an address.
*   `--json`: Outputs results in JSON format.
*   `--slice ARCH`: For Mach-O fat binaries, specifies which architecture slice to load [decompiler/crates/kuna-cli/src/decompile.rs:54-58]().
*   `--isa auto|arm|thumb`: Explicit ARM instruction-set state for mapped code sections [decompiler/crates/kuna-cli/src/decompile.rs:59-60]().
*   `--raw-image`: Treats the input as a headerless contiguous image [decompiler/crates/kuna-cli/src/decompile.rs:61]().
*   `--base VMA`: Address assigned to raw file offset zero [decompiler/crates/kuna-cli/src/decompile.rs:62]().
*   `--option NAME VALUE`: Sets a decompiler option.
*   `--define-function S[-E][=N]|@FILE`: Declares function boundaries [decompiler/crates/kuna-cli/src/decompile.rs:44-46]().
*   `--assert DIRECTIVE|@FILE`: Supplies assertions to the decompiler [decompiler/crates/kuna-cli/src/decompile.rs:47-48]().
*   `--assert-strict`: Exits non-zero if an assertion is rejected [decompiler/crates/kuna-cli/src/decompile.rs:51]().
*   `--decomp-dbg PATH`: Specifies the path to the `decomp_dbg` binary [decompiler/crates/kuna-cli/src/decompile.rs:52]().
*   `--sleighpath D`: Specifies the path to the SLEIGH tree [decompiler/crates/kuna-cli/src/decompile.rs:53]().

Sources: [decompiler/crates/kuna-cli/src/decompile.rs:1-65](), [decompiler/crates/kuna-cli/src/main.rs:112-113]()

## `decompile-all`

The `decompile-all` command performs whole-binary decompilation, processing multiple functions within a single invocation. It loads and analyzes an image once, then applies triage filters before producing results [decompiler/crates/kuna-cli/src/decompile_all.rs:1-3]().

### Command Line Arguments
*   `binary`: The path to the binary file.
*   `--json`: Outputs results in JSON format.
*   `--functions a,b,..`: Restricts decompilation to a comma-separated list of function names [decompiler/crates/kuna-cli/src/decompile_all.rs:53]().
*   `--addr 0xVMA`: Specifies functions by virtual memory address. Can be repeated [decompiler/crates/kuna-cli/src/decompile_all.rs:55]().
*   `--no-vars`: Skips per-function variable extraction, making the process faster [decompiler/crates/kuna-cli/src/decompile_all.rs:65-67]().
*   `--max-fn-seconds N`: Sets a watchdog budget in seconds for each function's decompilation. A function exceeding this limit is recorded with an error, but the batch continues [decompiler/crates/kuna-cli/src/decompile_all.rs:70-73](). Defaults to 10 seconds for unfiltered fast whole-binary runs and 120 otherwise [decompiler/crates/kuna-console/src/project.rs:46-54]().
*   `--mode auto|reliable|aggressive|fast`: Sets the decompiler mode.
*   `--option NAME VALUE`: Sets a decompiler option.
*   `--define-function S[-E][=N]|@FILE`: Declares function boundaries [decompiler/crates/kuna-cli/src/decompile_all.rs:77-80]().
*   `--assert DIRECTIVE|@FILE`: Supplies assertions to the decompiler [decompiler/crates/kuna-cli/src/decompile_all.rs:81-84]().
*   `--assert-strict`: Exits non-zero if an assertion is rejected [decompiler/crates/kuna-cli/src/decompile_all.rs:85-86]().
*   `--slice ARCH`: For Mach-O fat binaries, specifies which architecture slice to load [decompiler/crates/kuna-cli/src/decompile_all.rs:87]().
*   `--target T`: Specifies the target architecture.
*   `--sleighpath D`: Specifies the path to the SLEIGH tree.
*   `--isa auto|arm|thumb`: Explicit ARM instruction-set state for mapped code sections [decompiler/crates/kuna-cli/src/decompile_all.rs:89]().
*   `--raw-image`: Treats the input as a headerless contiguous image [decompiler/crates/kuna-cli/src/decompile_all.rs:90]().
*   `--base VMA`: Address assigned to raw file offset zero [decompiler/crates/kuna-cli/src/decompile_all.rs:91]().
*   `--entry 0xVMA`: Seeds a raw load with an entry point (for `--raw-image` only) [decompiler/crates/kuna-cli/src/decompile_all.rs:57-62]().

Sources: [decompiler/crates/kuna-cli/src/decompile_all.rs:1-131](), [decompiler/crates/kuna-cli/src/main.rs:113-114]()

## `decompile-project`

The `decompile-project` command is designed for exporting decompiled code as a project, typically generating `.c` and `.h` files. It reuses the same parsing and decompile loop as `decompile-all` [decompiler/crates/kuna-cli/src/decompile_all.rs:48-49]().

### Command Line Arguments
`decompile-project` shares many arguments with `decompile-all`, including `binary`, `--isa`, `--max-fn-seconds`, `--mode`, `--option`, `--define-function`, `--assert`, `--assert-strict`, `--raw-image`, `--target`, `--base`, and `--entry`. Key differences and additions include:
*   `-o DIR`: Specifies the output directory for the project files.
*   `--functions a,b,..`: Restricts decompilation to a comma-separated list of function names.
*   `--addr 0xVMA`: Specifies functions by virtual memory address.

Sources: [decompiler/crates/kuna-cli/src/decompile_project.rs](), [decompiler/crates/kuna-cli/src/main.rs:114-115]()

## Project Streaming

Project streaming is an incremental export mechanism used by `kuna decompile-project --stream`. It pulls targets one at a time, using `FuncResult::callee_hints` to steer the order [decompiler/crates/kuna-console/src/project.rs:8-9](). This allows for filling in entry-point-first. The disassembly is driven in bounded steps [decompiler/crates/kuna-console/src/project.rs:11-12]().

The `FuncResult::callee_hints` field contains byte addresses that the function reaches, including direct `CALL` targets and constant values that name known function entries (address-taken cases) [decompiler/crates/kuna-console/src/project.rs:107-111](). These hints are normalized for Thumb-bit, sorted, deduped, and do not include the function's own entry address [decompiler/crates/kuna-console/src/project.rs:111-112](). This is a scheduling hint for the streaming decompiler and is not serialized into any exported document [decompiler/crates/kuna-console/src/project.rs:114-116]().

Sources: [decompiler/crates/kuna-console/src/project.rs:7-12](), [decompiler/crates/kuna-console/src/project.rs:107-116]()

## Jobs/Parallelism

The `decompile-all` and `decompile-project` commands support parallel execution using the `--jobs` flag [decompiler/crates/kuna-cli/src/decompile_all.rs:101]().
*   `--jobs N|auto`: Specifies the number of worker processes. `1` means serial in-process execution. `auto` allows the pool to lower the number based on available memory [decompiler/crates/kuna-cli/src/decompile_all.rs:101-105]().
*   `--jobs-chunk N`: Defines the number of functions handed to a single worker invocation [decompiler/crates/kuna-cli/src/decompile_all.rs:106]().
*   `--jobs-full-load`: Gives workers the parent's exact (discovery-running) load instead of a cheaper `--addr`-style load plus inventory hand-off [decompiler/crates/kuna-cli/src/decompile_all.rs:108-109]().
*   `--jobs-worker`: An internal flag indicating that the current process is a worker serving a pool scratch directory [decompiler/crates/kuna-cli/src/decompile_all.rs:112-115]().
*   `--jobs-proto`, `--jobs-provenance`, `--jobs-types`: Internal flags for workers to indicate what additional information (prototypes, markup provenance, type definitions) is needed by the caller [decompiler/crates/kuna-cli/src/decompile_all.rs:117-122]().
*   `--jobs-callees`: Reports each function's callee hints, used by the `--stream` scheduler [decompiler/crates/kuna-cli/src/decompile_all.rs:124-125]().
*   `--jobs-pointerargs`: Records pointer-argument facts for the parent to reconcile [decompiler/crates/kuna-cli/src/decompile_all.rs:127-128]().
*   `--jobs-synth`: Internal flag for how the worker handles the synthesized-structure ledger [decompiler/crates/kuna-cli/src/decompile_all.rs:130-131]().

Sources: [decompiler/crates/kuna-cli/src/decompile_all.rs:101-131]()

## `decompile-graph`

The `decompile-graph` command is used to generate call graph information.

### Command Line Arguments
`decompile-graph` shares many arguments with `decompile-all`, including `binary`, `--isa`, `--max-fn-seconds`, `--mode`, `--option`, `--define-function`, and `--assert`. Key differences and additions include:
*   `-o FILE`: Specifies the output file for the graph.
*   `--label TEXT`: Adds a label to the graph.
*   `--jobs-proto`: This flag is used internally by workers to indicate that prototypes are needed by the caller, which is relevant for `decompile-graph`'s per-function row [decompiler/crates/kuna-cli/src/decompile_all.rs:117-120]().

Sources: [decompiler/crates/kuna-cli/src/decompile_graph.rs](), [decompiler/crates/kuna-cli/src/main.rs:115-116]()

## Callee-First Ordering

Callee-first ordering is a strategy for decompilation, particularly relevant for project streaming and parallel jobs. The `decompile_callee_first` function [decompiler/crates/kuna-cli/src/decompile_all.rs:13] and `decompile_entries_callee_first` function [decompiler/crates/kuna-cli/src/decompile_all.rs:14] are involved in this process.

The `FuncResult::callee_hints` field plays a crucial role in this ordering. It provides a list of byte addresses that a function reaches, including direct calls and address-taken function pointers [decompiler/crates/kuna-console/src/project.rs:107-111](). This information acts as a scheduling hint for `kuna decompile-project --stream`, allowing it to decompile a function's callees before unrelated functions, thus filling in the export in an entry-point-first manner [decompiler/crates/kuna-console/src/project.rs:112-114]().

This approach helps in building a more complete and coherent project output by prioritizing functions that are called by others, ensuring their definitions are available when needed.

Sources: [decompiler/crates/kuna-cli/src/decompile_all.rs:13-14](), [decompiler/crates/kuna-console/src/project.rs:107-114]()

## Decompilation Process Overview

The decompilation commands leverage a two-tier architecture:
1.  **Program Preparation Tier (`kuna-analysis`)**: This tier runs once over the entire binary, performing tasks like loader parsing, symbol and relocation markup, string detection, DWARF processing, and entry discovery. It produces "facts" about the binary [docs/spec/00-overview.md:39-43](). This tier is implemented by `AnalysisPass` implementations [docs/spec/01-program-prep.md:22-23]().
2.  **Decompiler Tier (`kuna-decomp`)**: This tier analyzes one function at a time, using the facts populated by the program preparation tier [docs/spec/00-overview.md:43-46]().

The hand-off between these tiers follows a "stash → flags → gated commit" protocol [docs/spec/00-overview.md:48-49]():
1.  **Stash at load**: `bootstrap_from_object` [decompiler/crates/kuna-console/src/engine.rs:52] runs all analysis passes over the parsed image, stashing their outputs (function/data symbols, discovered entries, no-return marks, etc.) [docs/spec/00-overview.md:51-57]().
2.  **Flags**: The caller applies `option` lines, which enable or disable specific analysis passes [docs/spec/00-overview.md:58-61]().
3.  **Gated commit**: `commit_pending_analysis` [decompiler/crates/kuna-console/src/engine.rs:52] drains the stash, drops facts from disabled passes, merges the remaining facts, and installs them into the engine [docs/spec/00-overview.md:62-66]().

### Diagram: Decompilation Command Data Flow

```mermaid
graph TD
    subgraph "kuna CLI"
        A[kuna decompile] --> B{Function Selection}
        C[kuna decompile-all] --> B
        D[kuna decompile-project] --> B
        E[kuna decompile-graph] --> B
    end

    subgraph "Program Preparation Tier (kuna-analysis)"
        F[Load Binary] --> G[Analysis Passes]
        G --> H{AnalysisOutput (Facts)}
        H --> I[Stash Pending Analysis]
    end

    subgraph "Decompiler Tier (kuna-decomp)"
        J[Apply Options] --> K[Commit Analysis Output]
        K --> L[Decompile Loop (per function)]
        L --> M[FuncResult]
    end

    subgraph "Output"
        N[C Code]
        O[JSON]
        P[Project Files (.c, .h)]
        Q[Call Graph]
    end

    B -- "Binary Path, Target(s)" --> F
    I -- "Stashed Facts" --> J
    J -- "Enabled Passes" --> K
    K -- "Populated Knowledge Plane" --> L
    L -- "Decompiled Function" --> M
    M -- "Text Output" --> N
    M -- "JSON Output" --> O
    M -- "Project Export" --> P
    M -- "Graph Data" --> Q

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#9cf,stroke:#333,stroke-width:2px
    style K fill:#9cf,stroke:#333,stroke-width:2px
    style L fill:#9cf,stroke:#333,stroke-width:2px
    style M fill:#9cf,stroke:#333,stroke-width:2px
    style N fill:#afa,stroke:#333,stroke-width:2px
    style O fill:#afa,stroke:#333,stroke-width:2px
    style P fill:#afa,stroke:#333,stroke-width:2px
    style Q fill:#afa,stroke:#333,stroke-width:2px
```
Sources: [docs/spec/00-overview.md:39-66](), [docs/spec/01-program-prep.md:22-23](), [decompiler/crates/kuna-console/src/engine.rs:52]()

### Diagram: `AnalysisPass` and `AnalysisOutput`

```mermaid
graph TD
    subgraph "kuna-analysis Crate"
        A[AnalysisPass] -- "id(), run(&AnalysisCtx)" --> B[ConcretePass1]
        A -- "id(), run(&AnalysisCtx)" --> C[ConcretePass2]
        A -- "id(), run(&AnalysisCtx)" --> D[ConcretePassN]
        B -- "Produces" --> E[AnalysisOutput]
        C -- "Produces" --> E
        D -- "Produces" --> E
        E -- "Contains" --> F[SymFact]
        E -- "Contains" --> G[DataObjectFact]
        E -- "Contains" --> H[StringFact]
        E -- "Contains" --> I[ContextPaint]
        E -- "Contains" --> J[NoReturnFact]
    end

    subgraph "ConsoleProgram (engine.rs)"
        K[ConsoleProgram::bootstrap_from_object] --> L[run_default_analyses_per_pass]
        L --> B
        L --> C
        L --> D
        E -- "Stashed in" --> K
        K -- "Later committed by" --> M[ConsoleProgram::commit_pending_analysis]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#9cf,stroke:#333,stroke-width:2px
    style L fill:#9cf,stroke:#333,stroke-width:2px
    style M fill:#9cf,stroke:#333,stroke-width:2px
```
Sources: [decompiler/crates/kuna-analysis/src/pass.rs:1-142](), [decompiler/crates/kuna-analysis/src/passes.rs:1-10](), [decompiler/crates/kuna-console/src/engine.rs:52]()

---

# Page: Inspection Commands: xrefs, strings, disassemble, read, crypto, unpack

# Inspection Commands: xrefs, strings, disassemble, read, crypto, unpack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/src/analyzers/operand_refs/mod.rs](decompiler/crates/kuna-analysis/src/analyzers/operand_refs/mod.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/strings/kuna_stringinv.rs](decompiler/crates/kuna-analysis/src/analyzers/strings/kuna_stringinv.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/strings/kuna_widestrings.rs](decompiler/crates/kuna-analysis/src/analyzers/strings/kuna_widestrings.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/strings/mod.rs](decompiler/crates/kuna-analysis/src/analyzers/strings/mod.rs)
- [decompiler/crates/kuna-analysis/src/loader/elf_shdr.rs](decompiler/crates/kuna-analysis/src/loader/elf_shdr.rs)
- [decompiler/crates/kuna-analysis/src/loader/pe_dosmagic.rs](decompiler/crates/kuna-analysis/src/loader/pe_dosmagic.rs)
- [decompiler/crates/kuna-analysis/src/loader/pe_dosmagic/tests.rs](decompiler/crates/kuna-analysis/src/loader/pe_dosmagic/tests.rs)
- [decompiler/crates/kuna-analysis/src/neolite.rs](decompiler/crates/kuna-analysis/src/neolite.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/neolite_packed_pe_i386.exe](decompiler/crates/kuna-analysis/tests/fixtures/neolite_packed_pe_i386.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/neolite_packed_pe_i386.py](decompiler/crates/kuna-analysis/tests/fixtures/neolite_packed_pe_i386.py)
- [decompiler/crates/kuna-analysis/tests/fixtures/operand_refs_x86_64.c](decompiler/crates/kuna-analysis/tests/fixtures/operand_refs_x86_64.c)
- [decompiler/crates/kuna-analysis/tests/fixtures/pe_dosmagic_i386.exe](decompiler/crates/kuna-analysis/tests/fixtures/pe_dosmagic_i386.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/pe_dosmagic_i386.py](decompiler/crates/kuna-analysis/tests/fixtures/pe_dosmagic_i386.py)
- [decompiler/crates/kuna-analysis/tests/fixtures/selfplt_x86_64.c](decompiler/crates/kuna-analysis/tests/fixtures/selfplt_x86_64.c)
- [decompiler/crates/kuna-analysis/tests/fixtures/selfplt_x86_64.so](decompiler/crates/kuna-analysis/tests/fixtures/selfplt_x86_64.so)
- [decompiler/crates/kuna-cli/src/disassemble.rs](decompiler/crates/kuna-cli/src/disassemble.rs)
- [decompiler/crates/kuna-cli/src/strings.rs](decompiler/crates/kuna-cli/src/strings.rs)
- [decompiler/crates/kuna-cli/src/unpack.rs](decompiler/crates/kuna-cli/src/unpack.rs)
- [decompiler/crates/kuna-cli/src/xrefs.rs](decompiler/crates/kuna-cli/src/xrefs.rs)
- [decompiler/crates/kuna-cli/tests/coff_strings.rs](decompiler/crates/kuna-cli/tests/coff_strings.rs)
- [decompiler/crates/kuna-cli/tests/disassemble_cli.rs](decompiler/crates/kuna-cli/tests/disassemble_cli.rs)
- [decompiler/crates/kuna-cli/tests/strings_cli.rs](decompiler/crates/kuna-cli/tests/strings_cli.rs)
- [decompiler/crates/kuna-cli/tests/triage_cli.rs](decompiler/crates/kuna-cli/tests/triage_cli.rs)
- [decompiler/crates/kuna-cli/tests/xrefs_own_export_plt.rs](decompiler/crates/kuna-cli/tests/xrefs_own_export_plt.rs)
- [decompiler/crates/kuna-console/tests/verify_operand_refs.rs](decompiler/crates/kuna-console/tests/verify_operand_refs.rs)
- [docs/features/neopack-payload-requires-external/pr_body.md](docs/features/neopack-payload-requires-external/pr_body.md)
- [docs/features/neopack-payload-requires-external/record.json](docs/features/neopack-payload-requires-external/record.json)
- [docs/features/pe-dos-magic/pr_body.md](docs/features/pe-dos-magic/pr_body.md)
- [docs/re-needs/neopack-payload-requires-external.md](docs/re-needs/neopack-payload-requires-external.md)
- [tests/cli/neopack-payload-requires-external.json](tests/cli/neopack-payload-requires-external.json)

</details>



This page details the query-oriented subcommands of the `kuna` CLI: `xrefs`, `strings`, `disassemble`, `read`, `crypto`, and `unpack`. These commands provide various ways to inspect a binary without performing a full decompilation, leveraging existing analysis components within the `kuna-analysis` crate. They are designed to be fast, query-specific, and provide immediate answers to common reverse engineering questions.

## xrefs

The `kuna xrefs` command allows querying cross-references within a binary. It answers "what references this?" (`--to`) or "what does this reference?" (`--from`) for a given symbol name or address. This command is a query, not an engine change; it loads the binary and reads references from the P-code generated by the SLEIGH lifter, without running additional analysis passes or modifying the decompilation output. [decompiler/crates/kuna-cli/src/xrefs.rs:1-26]()

### Usage

```text
kuna xrefs <binary> --to <name|0xaddr>   [--json] [--kind k,k..] [--mode MODE]
kuna xrefs <binary> --from <name|0xaddr> [--json] [--kind k,k..] [--mode MODE]
             [--option N V].. [--isa auto|arm|thumb] [--slice ARCH] [--target T] [--sleighpath D]
```

The `--json` flag outputs machine-readable JSON, while the default output is tab-separated rows. [decompiler/crates/kuna-cli/src/xrefs.rs:24-26]()

### Implementation Details

The `xrefs` command is handled by the `run` function in `kuna-cli/src/xrefs.rs`. [decompiler/crates/kuna-cli/src/xrefs.rs:170-171]()

1.  **Argument Parsing**: The `parse_args` function processes command-line arguments into an `XrefArgs` struct, which includes the binary path, target specification (`spec`), query direction (`direction`), output format (`json`), and optional filters like `kinds`. [decompiler/crates/kuna-cli/src/xrefs.rs:57-71]()
2.  **Program Loading**: The binary is loaded using `crate::decompile_all::load_program`, which internally calls `bootstrap_from_object` and `commit_pending_analysis`. This ensures the program's initial analysis, including P-code generation and cross-reference indexing, is performed. [decompiler/crates/kuna-cli/src/xrefs.rs:18-19]()
3.  **Target Resolution**: The `spec` (symbol name or address) is resolved to one or more concrete addresses. If a name is ambiguous (e.g., multiple functions share a name due to veneers), the `Resolution::settle` function uses the `XrefIndex` to determine the canonical address, typically the forwarding veneer. [decompiler/crates/kuna-cli/src/xrefs.rs:133-156]()
4.  **Query Execution**: The `kuna_analysis::listing::xrefs` module provides the core functionality for querying cross-references. The `XrefIndex` stores the discovered references. [decompiler/crates/kuna-cli/src/xrefs.rs:30-31]()
5.  **Output Formatting**: Results are formatted either as human-readable tab-separated text or JSON, depending on the `--json` flag. [decompiler/crates/kuna-cli/src/xrefs.rs:179-180]()

#### Xref Query Data Flow

```mermaid
graph TD
    A[kuna xrefs CLI] --> B{parse_args};
    B --> C{XrefArgs};
    C --> D[load_program];
    D --> E[bootstrap_from_object];
    E --> F[commit_pending_analysis];
    F --> G[kuna_analysis::listing::xrefs::XrefIndex];
    C --> H{resolve target spec};
    H --> I{Resolution::settle};
    I --> G;
    I --> J[TargetSpec];
    J --> K{query XrefIndex};
    K --> L[Xref results];
    L --> M{format output};
    M --> N[stdout];
```
Sources:
[decompiler/crates/kuna-cli/src/xrefs.rs:1-180]()

## strings

The `kuna strings` command inventories string literals within a binary. Unlike `strings(1)`, it attributes strings to their owning functions and provides cross-reference information. [decompiler/crates/kuna-cli/src/strings.rs:10-26]()

### Usage

```text
kuna strings <binary> [--json] [--min-length N] [--filter REGEX]
                      [--encoding ascii|utf8|utf16|all] [--termination nul|any]
                      [--section NAME] [--no-xrefs]
                      [--mode MODE] [--option N V].. [--isa auto|arm|thumb] [--slice ARCH] [--target T]
                      [--sleighpath D]
```

Key options include:
*   `--min-length`: Filters strings shorter than N characters. [decompiler/crates/kuna-cli/src/strings.rs:68]()
*   `--filter`: A regular expression to match against string content. [decompiler/crates/kuna-cli/src/strings.rs:69-70]()
*   `--encoding`: Specifies the character encoding to detect (ASCII, UTF-8, UTF-16, or `all`). [decompiler/crates/kuna-cli/src/strings.rs:71-74]()
*   `--termination`: Defines how string termination is recognized (`nul` for NUL-terminated, `any` for any non-string character). [decompiler/crates/kuna-cli/src/strings.rs:76]()
*   `--no-xrefs`: Disables cross-reference lookup for performance. [decompiler/crates/kuna-cli/src/strings.rs:77]()

### Implementation Details

The `strings` command is implemented in `kuna-cli/src/strings.rs`. The `run` function is the entry point. [decompiler/crates/kuna-cli/src/strings.rs:95-96]()

1.  **Argument Parsing**: `parse_args` populates a `StringsArgs` struct. [decompiler/crates/kuna-cli/src/strings.rs:65-84]()
2.  **Binary Loading**: The binary bytes are read using `crate::image::image_bytes`. [decompiler/crates/kuna-cli/src/strings.rs:115-118]()
3.  **String Inventory**: The core logic resides in `kuna_analysis::strings::kuna_stringinv`. This module provides the `inventory` and `inventory_in_image` functions, which scan the binary for strings based on the provided `Query` parameters. [decompiler/crates/kuna-cli/src/strings.rs:127-138]()
    *   `kuna_stringinv::Query` encapsulates the search criteria like `min_len`, `encoding` preferences, `section` filter, and `termination` policy. [decompiler/crates/kuna-analysis/src/analyzers/strings/kuna_stringinv.rs:119-137]()
    *   The `scan_runs` function (and its UTF-8/UTF-16 variants) performs the actual byte scanning and character set recognition. [decompiler/crates/kuna-analysis/src/analyzers/strings/mod.rs:105-132]()
4.  **Cross-Reference Attribution**: If `--no-xrefs` is not specified, the command queries the `XrefIndex` to find functions that reference the discovered strings. This is done by `owning_function` and `function_name` utilities. [decompiler/crates/kuna-cli/src/strings.rs:61-62]()
5.  **Filtering and Output**: Results are filtered by the `--filter` regex and then formatted as text or JSON. [decompiler/crates/kuna-cli/src/strings.rs:156-158]()

#### String Inventory Data Flow

```mermaid
graph TD
    A[kuna strings CLI] --> B{parse_args};
    B --> C{StringsArgs};
    C --> D[read binary bytes];
    D --> E[kuna_analysis::strings::kuna_stringinv::Query];
    E --> F[kuna_stringinv::inventory];
    F --> G{scan_runs (ASCII, UTF-8, UTF-16)};
    G --> H[FoundString results];
    H --> I{apply --filter};
    I --> J{lookup xrefs (optional)};
    J --> K[owning_function];
    K --> L[function_name];
    L --> M[Row (FoundString + xrefs)];
    M --> N{format output};
    N --> O[stdout];
```
Sources:
[decompiler/crates/kuna-cli/src/strings.rs:1-158]()
[decompiler/crates/kuna-analysis/src/analyzers/strings/kuna_stringinv.rs:1-151]()
[decompiler/crates/kuna-analysis/src/analyzers/strings/mod.rs:1-145]()

## disassemble and read

The `kuna disassemble` command provides an instruction listing for a specified range or function. The `kuna read` command is an alias for `kuna disassemble --as data`, providing a hexdump view. These commands are crucial for low-level inspection when decompilation fails or is not desired. [decompiler/crates/kuna-cli/src/disassemble.rs:1-8]()

### Usage

```text
kuna disassemble <binary> <name|0xaddr|0xstart-0xend> [--addr] [--as VIEW]
                   [--count N] [--bytes N] [--json] [--mode MODE]
                   [--option N V].. [--isa auto|arm|thumb] [--slice ARCH] [--target T] [--sleighpath D]
kuna read <binary> <name|0xaddr|0xstart-0xend> ...   # the same, --as data
```

Key options:
*   `<name|0xaddr|0xstart-0xend>`: Specifies the target for disassembly or reading.
*   `--as VIEW`: Forces the output view to `code` (disassembly) or `data` (hexdump). `auto` (default) infers from section flags. [decompiler/crates/kuna-cli/src/disassemble.rs:124-129]()
*   `--count N`: Limits the number of instructions or hexdump rows.
*   `--bytes N`: Limits the total number of bytes.
*   `--json`: Outputs machine-readable JSON.

### Implementation Details

The `disassemble` command is implemented in `kuna-cli/src/disassemble.rs`.

1.  **Argument Parsing**: Arguments are parsed into a `DisassembleArgs` struct.
2.  **Program Loading**: Similar to `xrefs` and `strings`, the binary is loaded using `crate::decompile_all::load_program`. [decompiler/crates/kuna-cli/src/disassemble.rs:96-97]()
3.  **Target Resolution and Extent**: The command resolves the target (name, address, or range) and determines its extent. For functions, `ConsoleProgram::function_extent_at` is used. For raw addresses, a default window size (`DEFAULT_WINDOW_BYTES`) is applied unless overridden. [decompiler/crates/kuna-cli/src/disassemble.rs:30-36]()
4.  **View Selection**: The `ViewRequest` (from `--as`) and section flags (`section_flags`) determine the final `View` (Code or Data). [decompiler/crates/kuna-cli/src/disassemble.rs:89-93]()
5.  **Disassembly/Reading**:
    *   **Code View**: `ConsoleProgram::disassemble_at_into` is used, which leverages the `Translate::print_assembly` seam from `kuna-console::disasm`. [decompiler/crates/kuna-cli/src/disassemble.rs:20-23]()
    *   **Data View**: `ConsoleProgram::read_bytes_into` is used to fetch raw bytes, which are then formatted as a hexdump. [decompiler/crates/kuna-cli/src/disassemble.rs:23-24]()
    *   The `kuna_console::disasm` module handles the actual instruction decoding and formatting, including special handling for literal pools to display constants instead of misdecoded instructions. [decompiler/crates/kuna-cli/tests/disassemble_cli.rs:143-185]()
6.  **Output**: Results are formatted as text or JSON.

#### Disassemble/Read Data Flow

```mermaid
graph TD
    A[kuna disassemble/read CLI] --> B{parse_args};
    B --> C{DisassembleArgs};
    C --> D[load_program];
    D --> E[ConsoleProgram];
    C --> F{resolve target & extent};
    F --> G{determine View (Code/Data)};
    G --> H{ConsoleProgram::disassemble_at_into};
    G --> I{ConsoleProgram::read_bytes_into};
    H --> J[kuna_console::disasm];
    I --> K[Hexdump formatter];
    J --> L[Instruction rows];
    K --> L;
    L --> M{format output};
    M --> N[stdout];
```
Sources:
[decompiler/crates/kuna-cli/src/disassemble.rs:1-134]()
[decompiler/crates/kuna-cli/tests/disassemble_cli.rs:1-190]()

## crypto (Placeholder)

The `crypto` command is not explicitly detailed in the provided files, but its presence in the command family suggests it would offer cryptographic analysis capabilities, likely leveraging `kuna-analysis` for pattern matching or algorithm identification within the binary.

## unpack

The `kuna unpack` command statically unpacks executables, primarily UPX-packed binaries, to allow further analysis by other `kuna` tools. It operates entirely in-process, avoiding external dependencies like `upx -d`. [decompiler/crates/kuna-cli/src/unpack.rs:1-16]()

### Usage

```text
kuna unpack <binary> [-o OUT] [--json]
kuna unpack <binary> --raw-lzma START:END [--lzma-props P] [--raw-offsets]
```

Key options:
*   `-o OUT`: Specifies the output path for the unpacked binary. Defaults to `<binary>.unpacked`. [decompiler/crates/kuna-cli/src/unpack.rs:17-19]()
*   `--json`: Outputs machine-readable JSON.
*   `--raw-lzma START:END`: Skips automatic discovery and decodes a specified virtual address range as a raw LZMA1 stream. [decompiler/crates/kuna-cli/src/unpack.rs:34-36]()
*   `--lzma-props P`: Overrides the LZMA parameters for `--raw-lzma`. [decompiler/crates/kuna-cli/src/unpack.rs:42-43]()
*   `--raw-offsets`: Treats `START:END` as file offsets instead of virtual addresses. [decompiler/crates/kuna-cli/src/unpack.rs:36-37]()

### Implementation Details

The `unpack` command is implemented in `kuna-cli/src/unpack.rs`. The `run` function is the entry point. [decompiler/crates/kuna-cli/src/unpack.rs:86-87]()

1.  **Argument Parsing**: `parse_args` populates an `Args` struct, including `RawLzma` details if `--raw-lzma` is used. [decompiler/crates/kuna-cli/src/unpack.rs:66-71]()
2.  **Binary Reading**: The input binary is read into memory. [decompiler/crates/kuna-cli/src/unpack.rs:104-109]()
3.  **NEOLite Detection**: Before attempting UPX unpacking, the command checks for NEOLite packing using `neolite::detect`. If detected, `run_neolite` handles the unpacking. [decompiler/crates/kuna-cli/src/unpack.rs:115-117]()
    *   NEOLite unpacking involves rebuilding the image by decoding each section's stream and adjusting the entry point and import directory. [decompiler/crates/kuna-cli/src/unpack.rs:153-157]()
4.  **UPX Unpacking**: If not NEOLite, `upx::unpack` from `kuna_analysis::upx` attempts to unpack the binary. This function handles the UPX `PackHeader` and decompresses the payload. [decompiler/crates/kuna-cli/src/unpack.rs:119-122]()
5.  **Raw LZMA Decoding**: If `--raw-lzma` is specified, `run_raw` is called. This bypasses UPX detection and directly uses `lzma::decompress_exhaustive` to decompress the specified byte range. [decompiler/crates/kuna-cli/src/unpack.rs:100-101]()
6.  **Output**: The unpacked bytes are written to a file, and a summary is printed to stdout (text or JSON). [decompiler/crates/kuna-cli/src/unpack.rs:130-147]()

#### Unpack Data Flow

```mermaid
graph TD
    A[kuna unpack CLI] --> B{parse_args};
    B --> C{Args};
    C --> D[read binary bytes];
    C -- "--raw-lzma" --> E{run_raw};
    E --> F[lzma::decompress_exhaustive];
    D --> G{neolite::detect};
    G -- "true" --> H{run_neolite};
    H --> I[neolite::unpack];
    G -- "false" --> J{upx::unpack};
    I --> K[Unpacked bytes];
    J --> K;
    F --> K;
    K --> L[write to file];
    L --> M{format output};
    M --> N[stdout];
```
Sources:
[decompiler/crates/kuna-cli/src/unpack.rs:1-179]()
[decompiler/crates/kuna-analysis/src/neolite.rs]()
[decompiler/crates/kuna-analysis/src/upx.rs]()

---

# Page: Options, Modes, Catalog and Assertions

# Options, Modes, Catalog and Assertions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-cli/src/assertdecl.rs](decompiler/crates/kuna-cli/src/assertdecl.rs)
- [decompiler/crates/kuna-cli/src/catalog.rs](decompiler/crates/kuna-cli/src/catalog.rs)
- [decompiler/crates/kuna-cli/src/test.rs](decompiler/crates/kuna-cli/src/test.rs)
- [decompiler/crates/kuna-cli/tests/buildstamp_cli.rs](decompiler/crates/kuna-cli/tests/buildstamp_cli.rs)
- [decompiler/crates/kuna-console/build.rs](decompiler/crates/kuna-console/build.rs)
- [decompiler/crates/kuna-console/src/bin/decomp_dbg.rs](decompiler/crates/kuna-console/src/bin/decomp_dbg.rs)
- [decompiler/crates/kuna-console/src/kuna_buildstamp.rs](decompiler/crates/kuna-console/src/kuna_buildstamp.rs)
- [decompiler/crates/kuna-console/tests/verify_buildstamp.rs](decompiler/crates/kuna-console/tests/verify_buildstamp.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs)
- [decompiler/crates/kuna-harness/src/bin/decomp_test_dbg.rs](decompiler/crates/kuna-harness/src/bin/decomp_test_dbg.rs)
- [decompiler/crates/kuna-harness/tests/verify_buildstamp.rs](decompiler/crates/kuna-harness/tests/verify_buildstamp.rs)
- [docs/modes.md](docs/modes.md)
- [tests/cli/assert-unquoted-says-so.json](tests/cli/assert-unquoted-says-so.json)
- [tests/stages/kuna-catalog.xml](tests/stages/kuna-catalog.xml)

</details>



This page details how `kuna` manages its configurable behavior through options, predefined modes, a discoverable catalog of settings, and command-line assertions. It covers the implementation of these features, their interaction, and how they influence the decompiler's operation.

## P0 Settable Options Catalog

The decompiler's behavior is controlled by a comprehensive set of options, which are exposed through a catalog. This catalog serves as the primary discovery surface for both human operators and automated agents (like LLMs) to understand and manipulate `kuna`'s internal settings.

The catalog is generated from a C++ table (`kuna_stages.cc settableTable`) and emitted as JSON. This JSON output is then parsed by Python tooling (`python -m kuna.catalog`) and used to generate documentation (`docs/options.md`).

The `kuna catalog` command provides access to this catalog. It can output the catalog in various formats:
*   **Text (default)**: A human-readable table [decompiler/crates/kuna-cli/src/catalog.rs:162-195]().
*   **JSON (`--json`)**: A machine-readable JSON array of all options, or a single object if a specific option is queried [decompiler/crates/kuna-cli/src/catalog.rs:129-148]().
*   **Markdown (`--markdown`)**: The content of `docs/options.md`, generated directly from the `SETTABLE_TABLE` [decompiler/crates/kuna-cli/src/catalog.rs:150-160]().

Each entry in the catalog provides detailed information about an option, including:
*   `option`: The name of the option.
*   `values`: The allowed values for the option.
*   `default`: The default value.
*   `current`: The currently active value (only when a program is loaded).
*   `destructive_as_default`: A boolean indicating if enabling this option by default is destructive, guiding automated agents to treat it as opt-in [tests/stages/kuna-catalog.xml:44-45]().
*   `phase`: The decompiler phase (P0-P9) the option belongs to.
*   `subphase`: The specific sub-phase.
*   `tier`: The tier (e.g., `transform`, `analysis`, `core`).
*   `use_when`: Guidance on when to use the option [tests/stages/kuna-catalog.xml:46-46]().
*   `source_decompiler`: Provenance for features derived from other decompilers (e.g., "angr") [tests/stages/kuna-catalog.xml:47-47]().
*   `change_kind`: A machine-readable tag categorizing the option's effect (e.g., "structure-recovery", "opt-in-tool") [tests/stages/kuna-catalog.xml:48-50]().

The `kuna catalog` command interacts with the `decomp_dbg` console binary to retrieve the catalog information. It executes `decomp_dbg phase catalog` and parses the JSON output [decompiler/crates/kuna-cli/src/catalog.rs:21-70]().

```mermaid
graph TD
    A[User/LLM] --> B{kuna catalog command};
    B -- "kuna catalog [--json|--markdown] [option]" --> C[kuna-cli/src/catalog.rs];
    C -- "Spawns decomp_dbg" --> D[decomp_dbg console binary];
    D -- "Executes 'phase catalog [option]'" --> E[kuna_stages.cc settableTable];
    E -- "Emits JSON" --> D;
    D -- "Captures stdout" --> C;
    C -- "Parses JSON" --> F{Formatted Output};
    F -- "Text Table" --> G[Console];
    F -- "JSON" --> H[Machine-readable output];
    F -- "Markdown" --> I[docs/options.md];
```
**Figure 1: Catalog Discovery and Generation**

Sources:
*   [tests/stages/kuna-catalog.xml:1-60]()
*   [decompiler/crates/kuna-cli/src/catalog.rs:1-195]()

## Kuna Modes Presets

`kuna` provides named presets, called "modes," which are collections of `(option, value)` overrides applied to the decompiler's runtime option surface [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs:1-4](). These modes offer a convenient way to configure the decompiler for different use cases without manually setting individual options.

There are four primary modes:
*   **`auto`**: A frontend policy that dynamically selects a concrete preset based on the input binary's file size [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs:11-15]().
    *   `< 500 KiB`: `aggressive`
    *   `500 KiB` to `< 2 MiB`: `reliable`
    *   `>= 2 MiB`: `fast`
    [docs/modes.md:30-35]()
*   **`reliable`**: Represents the shipped, well-tested default configuration. It has an empty override list, meaning it uses the decompiler's default option values [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs:16-18]().
*   **`aggressive`**: Maximizes recovery by enabling most off-by-default quality, structuring, and analysis passes. It's slower and more speculative but aims for the most comprehensive output [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs:19-22](). Excludes `v850indirectbranch` and `dwarf_lines` due to potential corruption or excessive verbosity [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs:106-118]().
*   **`fast`**: Prioritizes speed by replacing exhaustive discovery mechanisms with rooted recursive function discovery and conservative pointer validation. It may discover fewer functions and recover fewer program-wide facts than `reliable` [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs:23-25]().

Modes are applied via `Architecture::apply_mode`, which in turn calls `set_kuna_option` for each override [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs:26-27](). User-specified `--option` flags always take precedence over mode overrides (last-write-wins) [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs:5-6]().

The `MODE_TABLE` in `decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs` defines these modes and their overrides [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs:53-85]().

```mermaid
graph TD
    A[User/Frontend] --> B{Select Mode};
    B -- "No mode specified" --> C{File Size Check};
    C -- "< 500 KiB" --> D[aggressive Mode];
    C -- "500 KiB - 2 MiB" --> E[reliable Mode];
    C -- ">= 2 MiB" --> F[fast Mode];
    B -- "--mode aggressive" --> D;
    B -- "--mode reliable" --> E;
    B -- "--mode fast" --> F;

    D --> G[AGGRESSIVE_OVERRIDES];
    E --> H[RELIABLE_OVERRIDES (empty)];
    F --> I[FAST_OVERRIDES];

    G, H, I --> J[Architecture::apply_mode];
    J -- "Calls set_kuna_option for each override" --> K[Decompiler Options];
    K -- "User --option overrides" --> L[Final Decompiler Configuration];
```
**Figure 2: Mode Application Flow**

Sources:
*   [decompiler/crates/kuna-decomp/src/p0_knowledge/modes.rs:1-134]()
*   [docs/modes.md:1-115]()

## `--option` Dispatch

The `--option` flag on `kuna` CLI commands allows users to directly set individual decompiler options. This provides fine-grained control over the decompiler's behavior, overriding any defaults or mode-based presets.

The `decomp_dbg` console binary, which `kuna` commands interact with, has an `option` command that takes an option name and its value. The `kuna` CLI translates `--option <name>=<value>` into this console command.

The `kuna_buildstamp` mechanism ensures that the `kuna` CLI and the `decomp_dbg` engine are compatible. If there's a version mismatch, a warning is issued to the user [decompiler/crates/kuna-console/src/kuna_buildstamp.rs:66-72](). This is crucial for consistent behavior, especially when dealing with options that might have changed across `kuna` versions.

```mermaid
graph TD
    A[User] --> B{kuna CLI};
    B -- "--option <name>=<value>" --> C[kuna-cli];
    C -- "Constructs 'option <name> <value>' command" --> D[decomp_dbg console binary];
    D -- "Executes 'option' command" --> E[Decompiler OptionDatabase];
    E -- "Updates option value" --> F[Decompiler Pipeline];
```
**Figure 3: `--option` Dispatch**

Sources:
*   [decompiler/crates/kuna-console/src/bin/decomp_dbg.rs:1-102]()
*   [decompiler/crates/kuna-console/src/kuna_buildstamp.rs:1-140]()

## `--assert` Directive Plane and CLI Assert Declarations

The `--assert` flag provides a powerful mechanism to inject assertions and overrides into the decompiler pipeline directly from the command line. This allows users to declare facts about the binary, such as function prototypes, variable types, or memory properties, which can significantly influence the decompilation output.

The `--assert` flag accepts a single string argument representing a directive. This directive can be a single assertion or a path to a file containing multiple assertions, one per line [decompiler/crates/kuna-cli/src/assertdecl.rs:16-26]().

Examples of assertions include:
*   `prototype authenticate int authenticate(char *user,char *pass)`: Declares a function prototype.
*   `type v2 char[16]`: Defines a new type.
*   `name v2 credbuf`: Renames a variable.
*   `readonly 0x404028+8`: Marks a memory region as read-only.
*   `flow 0x1405 return`: Specifies a flow property.
*   `volatile 0x50000000+4`: Marks a memory region as volatile.
*   `bytes 0x43d0c6 8bd581c21f324000`: Overrides bytes at a specific address.
*   `bytes 0x43d0c6 @notes/stage1.bin`: Overrides bytes from a file.
*   `@notes/overrides.kuna`: Loads assertions from a file.

These directives are parsed by `kuna-cli/src/assertdecl.rs` [decompiler/crates/kuna-cli/src/assertdecl.rs:46-49]() and then translated into console commands (`ConsoleForm`) [decompiler/crates/kuna-cli/src/assertdecl.rs:76-147](). The `ConsoleForm` includes a `Slot` enum, which determines where in the `decomp_dbg` script the command should be placed to ensure correct application order [decompiler/crates/kuna-cli/src/assertdecl.rs:61-73](). For instance, `readonly` assertions must precede `read symbols` to ensure symbols inherit the property.

```mermaid
graph TD
    A[User] --> B{kuna CLI};
    B -- "--assert '<directive>'" --> C[kuna-cli/src/assertdecl.rs];
    C -- "Parses directive" --> D[Directive (Body, Slot)];
    D -- "Generates ConsoleForm" --> E[decomp_dbg console script];
    E -- "Sent to decomp_dbg stdin" --> F[decomp_dbg console binary];
    F -- "Executes console commands" --> G[Decompiler Pipeline];
    G -- "Applies assertions" --> H[Modified Decompilation Output];
```
**Figure 4: `--assert` Directive Flow**

Sources:
*   [decompiler/crates/kuna-cli/src/assertdecl.rs:1-147]()
*   [tests/cli/assert-unquoted-says-so.json:1-34]()

## `install-skill`

The `install-skill` command is not explicitly detailed in the provided files, but based on the context of "P0 settable options catalog" and "CLI assert declarations," it likely refers to a mechanism for installing or applying a set of predefined assertions or configurations, possibly in the form of a "skill" or "plugin." This would be a higher-level abstraction over individual `--assert` directives, allowing for the deployment of complex, reusable sets of knowledge to the decompiler.

Given the focus on LLM interaction with the catalog, `install-skill` could be a way for an LLM to programmatically apply a learned set of assertions or option configurations to improve decompilation for a specific binary or architecture. This would involve:
1.  **Discovery**: Identifying relevant options and assertions from the catalog.
2.  **Generation**: Creating a set of `--option` and `--assert` directives.
3.  **Application**: Using `install-skill` to apply these directives to the decompiler.

This command would likely leverage the same underlying mechanisms as `--option` and `--assert`, translating a "skill" into a series of console commands for `decomp_dbg`.

Sources:
*   [tests/stages/kuna-catalog.xml:1-60]()
*   [decompiler/crates/kuna-cli/src/assertdecl.rs:1-147]()

---

# Page: Program Preparation Tier (kuna-analysis)

# Program Preparation Tier (kuna-analysis)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/src/lib.rs](decompiler/crates/kuna-analysis/src/lib.rs)
- [decompiler/crates/kuna-analysis/src/pass.rs](decompiler/crates/kuna-analysis/src/pass.rs)
- [decompiler/crates/kuna-analysis/src/passes.rs](decompiler/crates/kuna-analysis/src/passes.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/README.md](decompiler/crates/kuna-analysis/tests/fixtures/README.md)
- [decompiler/crates/kuna-cli/src/decompile.rs](decompiler/crates/kuna-cli/src/decompile.rs)
- [decompiler/crates/kuna-cli/src/decompile/script.rs](decompiler/crates/kuna-cli/src/decompile/script.rs)
- [decompiler/crates/kuna-cli/src/decompile_all.rs](decompiler/crates/kuna-cli/src/decompile_all.rs)
- [decompiler/crates/kuna-cli/src/decompile_project.rs](decompiler/crates/kuna-cli/src/decompile_project.rs)
- [decompiler/crates/kuna-cli/src/interior.rs](decompiler/crates/kuna-cli/src/interior.rs)
- [decompiler/crates/kuna-cli/src/jobs.rs](decompiler/crates/kuna-cli/src/jobs.rs)
- [decompiler/crates/kuna-cli/src/main.rs](decompiler/crates/kuna-cli/src/main.rs)
- [decompiler/crates/kuna-cli/src/project_stream.rs](decompiler/crates/kuna-cli/src/project_stream.rs)
- [decompiler/crates/kuna-cli/tests/decompile_all_cli.rs](decompiler/crates/kuna-cli/tests/decompile_all_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_cli.rs](decompiler/crates/kuna-cli/tests/decompile_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_project_cli.rs](decompiler/crates/kuna-cli/tests/decompile_project_cli.rs)
- [decompiler/crates/kuna-console/src/engine.rs](decompiler/crates/kuna-console/src/engine.rs)
- [decompiler/crates/kuna-console/src/kuna_console/tests.rs](decompiler/crates/kuna-console/src/kuna_console/tests.rs)
- [decompiler/crates/kuna-console/src/project.rs](decompiler/crates/kuna-console/src/project.rs)
- [docs/cli.md](docs/cli.md)
- [docs/spec/00-overview.md](docs/spec/00-overview.md)
- [docs/spec/01-program-prep.md](docs/spec/01-program-prep.md)

</details>



The program preparation tier, primarily implemented within the `kuna-analysis` crate, is responsible for performing whole-binary analysis *before* any function is decompiled. This tier handles tasks such as loading binaries, identifying symbols, recovering cross-references, and applying various analysis passes to extract facts about the program. The output of this tier is a set of "facts" that populate a knowledge plane, which the decompiler tier (`kuna-decomp`) then consumes. This separation ensures that the decompiler operates on a rich, pre-analyzed view of the binary without needing to perform global scans itself.

The core contract for analyses in this tier is defined by the `AnalysisPass` trait [decompiler/crates/kuna-analysis/src/pass.rs:23-32](). Each pass is pure, read-only, additive, and produces facts rather than effects. This design allows for flexible ordering and enables the system to collect comprehensive information about the binary.

The interaction between the analysis tier and the decompiler tier follows a "stash → flags → gated commit" protocol [docs/spec/00-overview.md:48-50](). Analysis passes run at load time, stashing their results. Command-line options (`--option`) then apply flags, and finally, a gated commit process merges the enabled passes' facts into the engine's knowledge plane.

## Loaders and Load Images

This sub-tier focuses on parsing various binary formats and creating an abstract representation of the loaded program. It handles the intricacies of different executable formats, including ELF, PE, and Mach-O, and manages relocations, import/export tables (PLT/IAT), and ABI detection. The goal is to provide a consistent `LoadImage` abstraction that subsequent analysis passes can operate on, regardless of the underlying file format.

The `kuna-analysis` crate contains modules dedicated to specific loader functionalities. For instance, `loadimage_object` handles general object file loading [decompiler/crates/kuna-analysis/src/loadimage_object.rs](), `elf_plt` specifically addresses PLT/GOT import resolution for ELF binaries [decompiler/crates/kuna-analysis/src/elf_plt.rs](), and `loadimage_te` handles UEFI TE images [decompiler/crates/kuna-analysis/src/loadimage_te.rs]().

For details, see [Loaders and Load Images](#3.1).

Sources:
- [docs/spec/00-overview.md:48-50]()
- [decompiler/crates/kuna-analysis/src/pass.rs:23-32]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs]()
- [decompiler/crates/kuna-analysis/src/elf_plt.rs]()
- [decompiler/crates/kuna-analysis/src/loadimage_te.rs]()

## Listing and Cross-Reference Tier

This tier is responsible for building a comprehensive "listing" of the program's code and data, including instruction decoding, function boundaries, and cross-references. It employs techniques like recursive-descent walks to identify code and data regions, handles ARM context painting for interworking, and recovers switch tables and literal pool references. This detailed model of the program's structure is crucial for accurate decompilation.

The `kuna-analysis` crate includes modules like `listing` for managing the program listing [decompiler/crates/kuna-analysis/src/listing.rs]() and `kuna_armwalkmode` for ARM-specific walk modes [decompiler/crates/kuna-analysis/src/listing/kuna_armwalkmode.rs](). The `xrefs` command in the CLI allows inspection of cross-references [decompiler/crates/kuna-cli/src/main.rs:52]().

For details, see [Listing and Cross-Reference Tier](#3.2).

Sources:
- [decompiler/crates/kuna-analysis/src/listing.rs]()
- [decompiler/crates/kuna-analysis/src/listing/kuna_armwalkmode.rs]()
- [decompiler/crates/kuna-cli/src/main.rs:52]()

## Analysis Passes and Analyzers

Analysis passes are modular components that implement the `AnalysisPass` trait [decompiler/crates/kuna-analysis/src/pass.rs:23-32]() and contribute specific facts to the program's knowledge plane. These passes run during the program preparation phase and cover a wide range of analyses, including entry point discovery, string literal detection, function prototype recovery, demangling, and debug information processing (PDB/DWARF).

The `passes.rs` module [decompiler/crates/kuna-analysis/src/passes.rs]() defines the default ordering and selection of these passes. Examples of passes include `NoReturnKnownPass` for identifying functions that never return [decompiler/crates/kuna-analysis/src/passes.rs:59](), `StringLiteralPass` for finding string literals [decompiler/crates/kuna-analysis/src/passes.rs:67](), and `LibProtoPass` for seeding common library function prototypes [decompiler/crates/kuna-analysis/src/passes.rs:78]().

### Analysis Pass Execution Flow

The following diagram illustrates the high-level execution flow of analysis passes within the `kuna-analysis` tier.

```mermaid
graph TD
    A[CLI Command: `kuna decompile-all <binary>`] --> B{`bootstrap_from_object`};
    B --> C[Load Binary (`ObjectLoadImage`)];
    C --> D[Build `ConsoleProgram`];
    D --> E[Run Default Analyses (`run_default_analyses_per_pass`)];
    E --> F{Individual `AnalysisPass::run`};
    F --> G[Generate `AnalysisOutput` (Facts)];
    G --> H[Stash `AnalysisOutput` by Pass ID];
    H --> I[Apply CLI `--option` Flags];
    I --> J[Commit Pending Analysis (`commit_pending_analysis`)];
    J --> K{Filter by Enabled Passes};
    K --> L[Merge & Install Facts into `Architecture` / `Database`];
    L --> M[Decompiler Tier (`kuna-decomp`)];

    subgraph kuna-cli
        A
    end

    subgraph kuna-console
        B
        D
        E
        H
        J
        K
        L
    end

    subgraph kuna-analysis
        C
        F
        G
    end

    subgraph kuna-decomp
        M
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [docs/spec/00-overview.md:48-50]()
- [decompiler/crates/kuna-console/src/engine.rs:51-53]()
- [decompiler/crates/kuna-console/src/engine.rs:53-55]()
- [decompiler/crates/kuna-console/src/engine.rs:57-59]()
- [decompiler/crates/kuna-analysis/src/passes.rs:53-55]()
- [decompiler/crates/kuna-analysis/src/pass.rs:23-32]()

### Key Analysis Pass Types

The `AnalysisOutput` struct [decompiler/crates/kuna-analysis/src/pass.rs:23-32]() aggregates various types of facts discovered by analysis passes. These facts are then committed to the `ConsoleProgram`'s internal state.

```mermaid
graph TD
    subgraph "AnalysisOutput (decompiler/crates/kuna-analysis/src/pass.rs)"
        A[SymFact: "Symbol Name" @ 0xADDR]
        B[DataObjectFact: "GlobalVar" @ 0xADDR, SIZE]
        C[StringFact: "Hello World" @ 0xADDR, LEN]
        D[ContextPaint: "TMode" = 1 @ 0xADDR]
        E[NoReturnFact: "exit" @ 0xADDR]
        F[DwarfLocalFact: "local_var" @ 0xADDR, STACK_OFFSET]
        G[EntryFact: "main" @ 0xADDR]
        H[RenameFact: "sub_123" -> "my_func"]
        I[CallFixupFact: "call_site" @ 0xADDR, "error(nonzero)"]
        J[LibProtoFact: "puts(char*)" @ 0xADDR]
        K[SourceLineFact: "file.c:10" @ 0xADDR]
    end

    subgraph "ConsoleProgram (decompiler/crates/kuna-console/src/engine.rs)"
        L[SymbolStream: `register_symbol`]
        M[ContextDatabase: `set_variable`]
        N[FunctionSymbol: `set_noreturn`]
        O[ScopeLocal: `seed_mapped_symbols`]
        P[EntrySelector: `add_entry`]
        Q[Architecture: `error_call_sites`]
        R[TypeFactory: `add_prototype`]
    end

    A --> L;
    B --> L;
    C --> L;
    D --> M;
    E --> N;
    F --> O;
    G --> P;
    H --> L;
    I --> Q;
    J --> R;
    K --> L;
```
Sources:
- [decompiler/crates/kuna-analysis/src/pass.rs:23-32]()
- [decompiler/crates/kuna-analysis/src/pass.rs:45-52]()
- [decompiler/crates/kuna-analysis/src/pass.rs:68-76]()
- [decompiler/crates/kuna-analysis/src/pass.rs:86-91]()
- [decompiler/crates/kuna-analysis/src/pass.rs:106-118]()
- [decompiler/crates/kuna-analysis/src/pass.rs:134-142]()
- [decompiler/crates/kuna-console/src/engine.rs:108-110]()
- [decompiler/crates/kuna-console/src/engine.rs:116-118]()
- [decompiler/crates/kuna-console/src/engine.rs:128-130]()
- [decompiler/crates/kuna-console/src/engine.rs:132-134]()
- [decompiler/crates/kuna-console/src/engine.rs:136-138]()
- [decompiler/crates/kuna-console/src/engine.rs:140-142]()
- [decompiler/crates/kuna-console/src/engine.rs:144-146]()
- [decompiler/crates/kuna-console/src/engine.rs:148-150]()
- [decompiler/crates/kuna-console/src/engine.rs:152-154]()
- [decompiler/crates/kuna-console/src/engine.rs:156-158]()
- [decompiler/crates/kuna-console/src/engine.rs:160-162]()

For details, see [Analysis Passes and Analyzers](#3.3).

Sources:
- [decompiler/crates/kuna-analysis/src/pass.rs:23-32]()
- [decompiler/crates/kuna-analysis/src/passes.rs:59]()
- [decompiler/crates/kuna-analysis/src/passes.rs:67]()
- [decompiler/crates/kuna-analysis/src/passes.rs:78]()

---

# Page: Loaders and Load Images

# Loaders and Load Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/src/analyzers/entry/kuna_armlibcmain.rs](decompiler/crates/kuna-analysis/src/analyzers/entry/kuna_armlibcmain.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/protos/kuna_libcsigs.rs](decompiler/crates/kuna-analysis/src/analyzers/protos/kuna_libcsigs.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/protos/kuna_win32sigs.rs](decompiler/crates/kuna-analysis/src/analyzers/protos/kuna_win32sigs.rs)
- [decompiler/crates/kuna-analysis/src/loader/elf_dynseg.rs](decompiler/crates/kuna-analysis/src/loader/elf_dynseg.rs)
- [decompiler/crates/kuna-analysis/src/loader/elf_dynseg/tests.rs](decompiler/crates/kuna-analysis/src/loader/elf_dynseg/tests.rs)
- [decompiler/crates/kuna-analysis/src/loader/elf_plt.rs](decompiler/crates/kuna-analysis/src/loader/elf_plt.rs)
- [decompiler/crates/kuna-analysis/src/loader/elfv1.rs](decompiler/crates/kuna-analysis/src/loader/elfv1.rs)
- [decompiler/crates/kuna-analysis/src/loader/elfv1_imports.rs](decompiler/crates/kuna-analysis/src/loader/elfv1_imports.rs)
- [decompiler/crates/kuna-analysis/src/loader/elfv1_tests.rs](decompiler/crates/kuna-analysis/src/loader/elfv1_tests.rs)
- [decompiler/crates/kuna-analysis/src/loader/format/elf.rs](decompiler/crates/kuna-analysis/src/loader/format/elf.rs)
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs](decompiler/crates/kuna-analysis/src/loader/format/mod.rs)
- [decompiler/crates/kuna-analysis/src/loader/format/pe.rs](decompiler/crates/kuna-analysis/src/loader/format/pe.rs)
- [decompiler/crates/kuna-analysis/src/loader/kuna_armfloatabi.rs](decompiler/crates/kuna-analysis/src/loader/kuna_armfloatabi.rs)
- [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs](decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs)
- [decompiler/crates/kuna-analysis/src/loader/kuna_relocrebase.rs](decompiler/crates/kuna-analysis/src/loader/kuna_relocrebase.rs)
- [decompiler/crates/kuna-analysis/src/loader/kuna_sparc_relcode.rs](decompiler/crates/kuna-analysis/src/loader/kuna_sparc_relcode.rs)
- [decompiler/crates/kuna-analysis/src/loader/macho_stubs.rs](decompiler/crates/kuna-analysis/src/loader/macho_stubs.rs)
- [decompiler/crates/kuna-analysis/src/loader/mod.rs](decompiler/crates/kuna-analysis/src/loader/mod.rs)
- [decompiler/crates/kuna-analysis/src/loader/pe_headers.rs](decompiler/crates/kuna-analysis/src/loader/pe_headers.rs)
- [decompiler/crates/kuna-analysis/src/loader/pe_headers/tests.rs](decompiler/crates/kuna-analysis/src/loader/pe_headers/tests.rs)
- [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs](decompiler/crates/kuna-analysis/src/loader/reloc_object.rs)
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs](decompiler/crates/kuna-analysis/src/loadimage_object.rs)
- [decompiler/crates/kuna-analysis/tests/common_allocation.rs](decompiler/crates/kuna-analysis/tests/common_allocation.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/dynseg_plt_x86_64](decompiler/crates/kuna-analysis/tests/fixtures/dynseg_plt_x86_64)
- [decompiler/crates/kuna-analysis/tests/fixtures/dynseg_plt_x86_64.py](decompiler/crates/kuna-analysis/tests/fixtures/dynseg_plt_x86_64.py)
- [decompiler/crates/kuna-analysis/tests/fixtures/pe_headercode_i386.exe](decompiler/crates/kuna-analysis/tests/fixtures/pe_headercode_i386.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/pe_headercode_i386.py](decompiler/crates/kuna-analysis/tests/fixtures/pe_headercode_i386.py)
- [decompiler/crates/kuna-analysis/tests/fixtures/pe_iatincode_i386.exe](decompiler/crates/kuna-analysis/tests/fixtures/pe_iatincode_i386.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/pe_iatincode_i386.py](decompiler/crates/kuna-analysis/tests/fixtures/pe_iatincode_i386.py)
- [decompiler/crates/kuna-analysis/tests/fixtures/softfloat_dwarf_armel.c](decompiler/crates/kuna-analysis/tests/fixtures/softfloat_dwarf_armel.c)
- [decompiler/crates/kuna-analysis/tests/fixtures/softfloat_dwarf_armel.o](decompiler/crates/kuna-analysis/tests/fixtures/softfloat_dwarf_armel.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/sparc_external_tail.o](decompiler/crates/kuna-analysis/tests/fixtures/sparc_external_tail.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/sparc_external_tail.s](decompiler/crates/kuna-analysis/tests/fixtures/sparc_external_tail.s)
- [decompiler/crates/kuna-cli/tests/arm_variadic_returns.rs](decompiler/crates/kuna-cli/tests/arm_variadic_returns.rs)
- [decompiler/crates/kuna-cli/tests/common_allocation_cli.rs](decompiler/crates/kuna-cli/tests/common_allocation_cli.rs)
- [decompiler/crates/kuna-cli/tests/elf_definition_selectors.rs](decompiler/crates/kuna-cli/tests/elf_definition_selectors.rs)
- [decompiler/crates/kuna-cli/tests/elfv1_entries.rs](decompiler/crates/kuna-cli/tests/elfv1_entries.rs)
- [decompiler/crates/kuna-cli/tests/elfv1_imports.rs](decompiler/crates/kuna-cli/tests/elfv1_imports.rs)
- [decompiler/crates/kuna-cli/tests/soft_float_typed_calls.rs](decompiler/crates/kuna-cli/tests/soft_float_typed_calls.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_typedcallabi.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_typedcallabi.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_vfpvariadic.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_vfpvariadic.rs)
- [decompiler/crates/kuna-sleigh/src/loadimage.rs](decompiler/crates/kuna-sleigh/src/loadimage.rs)
- [docs/features/bulk-decompilation-decodes-pe/pr_body.md](docs/features/bulk-decompilation-decodes-pe/pr_body.md)
- [docs/features/bulk-decompilation-decodes-pe/record.json](docs/features/bulk-decompilation-decodes-pe/record.json)
- [docs/features/sectionless-elf-import-relocations/pr_body.md](docs/features/sectionless-elf-import-relocations/pr_body.md)
- [docs/features/sectionless-elf-import-relocations/record.json](docs/features/sectionless-elf-import-relocations/record.json)
- [docs/features/whole-binary-decompilation-treats/pr_body.md](docs/features/whole-binary-decompilation-treats/pr_body.md)
- [docs/features/whole-binary-decompilation-treats/record.json](docs/features/whole-binary-decompilation-treats/record.json)
- [docs/re-needs/bulk-decompilation-decodes-pe.md](docs/re-needs/bulk-decompilation-decodes-pe.md)
- [docs/re-needs/sectionless-elf-import-relocations.md](docs/re-needs/sectionless-elf-import-relocations.md)
- [tests/stages/kuna-sparc-external-tail.xml](tests/stages/kuna-sparc-external-tail.xml)

</details>



This page details how kuna handles various executable file formats (ELF, PE, Mach-O), manages relocations, processes PLT/IAT entries, and abstracts the concept of a "load image." It also covers common allocation strategies and ABI detection mechanisms. The goal is to provide a comprehensive understanding of how kuna prepares a binary for analysis by accurately representing its loaded state in memory.

## Load Image Abstraction

The core concept for handling loaded binaries is the `LoadImage` trait [decompiler/crates/kuna-sleigh/src/loadimage.rs:94-158](). This trait defines the interface for reading bytes from a loaded executable image and accessing its initial metadata. It's crucial for abstracting away the underlying file format specifics, allowing the rest of the decompiler to operate on a unified view of the program's memory.

The `LoadImage` trait provides methods for:
*   `arm_vfp_args()`: Determines if the ARM VFP procedure-call standard is explicitly selected [decompiler/crates/kuna-sleigh/src/loadimage.rs:96-96]().
*   `float_arg_registers()`: Indicates how floating-point arguments are passed (in FP registers, integer registers, or unspecified) [decompiler/crates/kuna-sleigh/src/loadimage.rs:99-101]().
*   `float_hardware()`: Specifies whether floating-point hardware is present [decompiler/crates/kuna-sleigh/src/loadimage.rs:104-105]().
*   `callee_extends_returns()`: Checks if the callee extends narrow return values [decompiler/crates/kuna-sleigh/src/loadimage.rs:108-111]().
*   `get_file_name()`: Retrieves the name of the loaded file [decompiler/crates/kuna-sleigh/src/loadimage.rs:117-117]().
*   `load_fill()`: The primary method for reading bytes from a given address range [decompiler/crates/kuna-sleigh/src/loadimage.rs:129-132](). This method is designed to reproduce the behavior of the BFD loader, including zero-filling unmapped regions and reporting `DataUnavailError` if the initial byte is unmapped [decompiler/crates/kuna-analysis/src/loadimage_object.rs:15-20]().
*   `read_window()` and `restore_read_window()`: Manage a staging window for speculative reads [decompiler/crates/kuna-sleigh/src/loadimage.rs:137-145]().
*   `open_symbols()` and `close_symbols()`: Prepare for and stop symbol iteration [decompiler/crates/kuna-sleigh/src/loadimage.rs:153-157]().
*   `open_sections()` and `close_sections()`: Prepare for and stop section iteration.

The `ImageBytes` trait [decompiler/crates/kuna-sleigh/src/loadimage.rs:73-88]() provides a thread-safe interface for accessing the mapped bytes of a load image, allowing multiple readers to have independent windows.

### `ObjectLoadImage` Implementation

The primary concrete implementation of `LoadImage` for real binaries is `ObjectLoadImage` [decompiler/crates/kuna-analysis/src/loadimage_object.rs:1-53](), which uses the `object` crate for read-only ELF parsing. This is a substitution for Ghidra's GPL-3 licensed BFD-backed loader, ensuring kuna's Apache-2.0 license compatibility [decompiler/crates/kuna-analysis/src/loadimage_object.rs:6-13]().

`ObjectLoadImage` faithfully reproduces the semantics of the C++ `LoadImage` interface, including:
*   `loadFill(ptr,size,addr)`: Byte-for-byte reproduction of the BFD loader's behavior, using ELF loadable segments (`PT_LOAD`) as the unit of mapping [decompiler/crates/kuna-analysis/src/loadimage_object.rs:15-27]().
*   `getArchType()`: Returns the SLEIGH language ID directly from the ELF header (machine + endianness + class), which `SleighArchitecture::resolveArchitecture` consumes [decompiler/crates/kuna-analysis/src/loadimage_object.rs:28-35]().
*   `adjustVma(adjust)`: Shifts every segment, section, and symbol VMA by the specified adjustment [decompiler/crates/kuna-analysis/src/loadimage_object.rs:37-38]().
*   `openSymbols`/`getNextSymbol`: Iterates function symbols, filtering for `Text` kind and non-empty names [decompiler/crates/kuna-analysis/src/loadimage_object.rs:39-41]().
*   `openSectionInfo`/`getNextSection` and `getReadonly`: Walks ELF sections, translating BFD flags to `section_flags` [decompiler/crates/kuna-analysis/src/loadimage_object.rs:42-44]().

Currently, `ObjectLoadImage` is ELF-only, with PE and Mach-O support being hooks [decompiler/crates/kuna-analysis/src/loadimage_object.rs:49-52]().

```mermaid
graph TD
    subgraph "kuna-sleigh"
        LoadImageTrait["LoadImage (trait)"]
        ImageBytesTrait["ImageBytes (trait)"]
    end

    subgraph "kuna-analysis"
        ObjectLoadImage["ObjectLoadImage (impl LoadImage)"]
        ObjectLoadImage -- "Uses" --> object_crate["object (crate)"]
        ObjectLoadImage -- "Uses" --> kuna_sleigh_sharedbytes["kuna_sleigh::kuna_sharedbytes"]
        ObjectLoadImage -- "Uses" --> kuna_decomp_symbolnamechars["kuna_decomp::kuna_symbolnamechars"]
    end

    LoadImageTrait -- "Implemented by" --> ObjectLoadImage
    ImageBytesTrait -- "Used by" --> LoadImageTrait

    style LoadImageTrait fill:#f9f,stroke:#333,stroke-width:2px
    style ImageBytesTrait fill:#f9f,stroke:#333,stroke-width:2px
    style ObjectLoadImage fill:#bbf,stroke:#333,stroke-width:2px
    style object_crate fill:#ccf,stroke:#333,stroke-width:2px
    style kuna_sleigh_sharedbytes fill:#ccf,stroke:#333,stroke-width:2px
    style kuna_decomp_symbolnamechars fill:#ccf,stroke:#333,stroke-width:2px
```
Title: Load Image Abstraction
Sources:
- [decompiler/crates/kuna-sleigh/src/loadimage.rs:94-158]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs:15-20]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs:6-13]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs:15-27]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs:28-35]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs:37-38]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs:39-41]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs:42-44]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs:49-52]()
- [decompiler/crates/kuna-sleigh/src/loadimage.rs:73-88]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs:1-53]()

## ELF/PE/Mach-O Format Handling

kuna uses the `object` crate to parse various binary formats. The `ObjectFormat` trait [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:73-153]() provides a format-agnostic interface for extracting format-specific information needed by the loader.

Key responsibilities of `ObjectFormat` implementations include:
*   `kind()`: Returns the `FormatKind` (Elf, Pe, MachO, Coff) [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:75-75]().
*   `compiler_model()`: Provides the SLEIGH compiler-model ID for the format's default ABI [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:78-83]().
*   `section_bits()`: Translates `object` section properties into kuna's `section_flags` bitset [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:86-87]().
*   `resolve_imports()`: Handles format-specific import resolution (PLT/GOT for ELF, IAT/INT for PE, `__stubs`/indirect-symbols for Mach-O) [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:90-100](). This method returns `ImportSym` structs, which distinguish between genuine imported call targets and defined exports [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:34-41]().
*   `header_region()`: Returns information about the image's header page, if applicable (e.g., PE's `SizeOfHeaders`) [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:106-109]().
*   `const_ranges()`: Provides read-only VMA ranges for constant folding beyond section flags [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:112-113]().
*   `import_slots()`: Identifies import pointer slots (e.g., PE IAT entries) [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:117-125]().
*   `relocatable_layout()`: Determines if the file is a pre-link relocatable object requiring synthetic layout [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:129-139]().
*   `is_alloc_section()`: Checks if a section occupies memory at runtime [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:143-147]().

The `detect` function [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:7-7]() selects the appropriate `ObjectFormat` implementation based on the parsed object's format.

### ELF-specific Handling

The `elf` module [decompiler/crates/kuna-analysis/src/loader/format/elf.rs]() provides the `ElfFormat` implementation.
*   **PLT/GOT Resolution**: The `elf_plt` module [decompiler/crates/kuna-analysis/src/loader/elf_plt.rs]() handles PLT/GOT import-name resolution, mapping GOT slots to `.dynsym` names and decoding `.plt*` stubs to render library calls by name [decompiler/crates/kuna-analysis/src/loader/mod.rs:4-7]().
*   **Sectionless ELF Import Markup**: The `elf_dynseg` module [decompiler/crates/kuna-analysis/src/loader/elf_dynseg.rs]() handles ELF import markup from `PT_DYNAMIC` for images with missing or unusable section tables [decompiler/crates/kuna-analysis/src/loader/mod.rs:34-37](). This ensures that imports are resolved even when `.dynsym`, `.rela.*`, or `.plt*` sections are invisible.
*   **ELFv1 Imports**: The `elfv1` module [decompiler/crates/kuna-analysis/src/loader/elfv1.rs]() and `elfv1_imports` module [decompiler/crates/kuna-analysis/src/loader/elfv1_imports.rs]() handle specific ELFv1 import mechanisms.

### PE-specific Handling

The `pe` module [decompiler/crates/kuna-analysis/src/loader/format/pe.rs]() provides the `PeFormat` implementation.
*   **IAT/INT Resolution**: The `pe_iat` module [decompiler/crates/kuna-analysis/src/loader/pe_iat.rs]() resolves PE IAT/INT import names, walking the Import Directory to pair INT (names) and IAT (slot addresses). It names each IAT slot and the MinGW `FF 25` thunk veneers, allowing Windows PE library calls to render by name [decompiler/crates/kuna-analysis/src/loader/mod.rs:9-13]().
*   **Header Page**: The `pe_headers` module [decompiler/crates/kuna-analysis/src/loader/pe_headers.rs]() handles the PE header page, which Windows maps read-only at `ImageBase` [decompiler/crates/kuna-analysis/src/loader/mod.rs:52-54]().
*   **Data Directory Tolerance**: The `pe_datadirs` module [decompiler/crates/kuna-analysis/src/loader/pe_datadirs.rs]() clamps `NumberOfRvaAndSizes` to the actual number of present directories [decompiler/crates/kuna-analysis/src/loader/mod.rs:48-50]().
*   **DOS Magic Tolerance**: The `pe_dosmagic` module [decompiler/crates/kuna-analysis/src/loader/pe_dosmagic.rs]() repairs trashed `e_magic` values if `e_lfanew` still points to a `PE\0\0` signature [decompiler/crates/kuna-analysis/src/loader/mod.rs:50-52]().
*   **Import-Slot Call Binding**: The `kuna_peimportcall` module [decompiler/crates/kuna-analysis/src/loader/kuna_peimportcall.rs]() handles `externref` over typed import-pointer slots [decompiler/crates/kuna-analysis/src/loader/mod.rs:74-76]().
*   **Ordinal Imports**: The `kuna_peordinal` module [decompiler/crates/kuna-analysis/src/loader/kuna_peordinal.rs]() names PE imports by ordinal from built-in export tables [decompiler/crates/kuna-analysis/src/loader/mod.rs:80-81]().
*   **REX FF 25 Thunks**: The `kuna_rexthunk` module [decompiler/crates/kuna-analysis/src/loader/kuna_rexthunk.rs]() identifies x86-64 `REX FF 25` tail jumps that are not import thunks [decompiler/crates/kuna-analysis/src/loader/mod.rs:78-79]().

### Mach-O-specific Handling

*   **Stubs**: The `macho_stubs` module [decompiler/crates/kuna-analysis/src/loader/macho_stubs.rs]() handles Mach-O stubs.
*   **Fat Binaries**: The `macho_fat` module [decompiler/crates/kuna-analysis/src/loader/macho_fat.rs]() handles Mach-O fat binaries.

```mermaid
graph TD
    subgraph "kuna-analysis::loader"
        ObjectFormatTrait["ObjectFormat (trait)"]
        detect_fn["detect()"]
    end

    subgraph "kuna-analysis::loader::format"
        ElfFormatImpl["elf::ElfFormat (impl ObjectFormat)"]
        PeFormatImpl["pe::PeFormat (impl ObjectFormat)"]
        MachOFormatImpl["macho::MachOFormat (impl ObjectFormat)"]
        CoffFormatImpl["coff::CoffFormat (impl ObjectFormat)"]
    end

    subgraph "ELF Specific"
        elf_plt_mod["elf_plt (module)"]
        elf_dynseg_mod["elf_dynseg (module)"]
        elfv1_mod["elfv1 (module)"]
        elfv1_imports_mod["elfv1_imports (module)"]
    end

    subgraph "PE Specific"
        pe_iat_mod["pe_iat (module)"]
        pe_headers_mod["pe_headers (module)"]
        pe_datadirs_mod["pe_datadirs (module)"]
        pe_dosmagic_mod["pe_dosmagic (module)"]
        kuna_peimportcall_mod["kuna_peimportcall (module)"]
        kuna_peordinal_mod["kuna_peordinal (module)"]
        kuna_rexthunk_mod["kuna_rexthunk (module)"]
    end

    subgraph "Mach-O Specific"
        macho_stubs_mod["macho_stubs (module)"]
        macho_fat_mod["macho_fat (module)"]
    end

    detect_fn --> ObjectFormatTrait
    ObjectFormatTrait <|-- ElfFormatImpl
    ObjectFormatTrait <|-- PeFormatImpl
    ObjectFormatTrait <|-- MachOFormatImpl
    ObjectFormatTrait <|-- CoffFormatImpl

    ElfFormatImpl -- "Uses" --> elf_plt_mod
    ElfFormatImpl -- "Uses" --> elf_dynseg_mod
    ElfFormatImpl -- "Uses" --> elfv1_mod
    ElfFormatImpl -- "Uses" --> elfv1_imports_mod

    PeFormatImpl -- "Uses" --> pe_iat_mod
    PeFormatImpl -- "Uses" --> pe_headers_mod
    PeFormatImpl -- "Uses" --> pe_datadirs_mod
    PeFormatImpl -- "Uses" --> pe_dosmagic_mod
    PeFormatImpl -- "Uses" --> kuna_peimportcall_mod
    PeFormatImpl -- "Uses" --> kuna_peordinal_mod
    PeFormatImpl -- "Uses" --> kuna_rexthunk_mod

    MachOFormatImpl -- "Uses" --> macho_stubs_mod
    MachOFormatImpl -- "Uses" --> macho_fat_mod

    style ObjectFormatTrait fill:#f9f,stroke:#333,stroke-width:2px
    style detect_fn fill:#bbf,stroke:#333,stroke-width:2px
    style ElfFormatImpl fill:#bbf,stroke:#333,stroke-width:2px
    style PeFormatImpl fill:#bbf,stroke:#333,stroke-width:2px
    style MachOFormatImpl fill:#bbf,stroke:#333,stroke-width:2px
    style CoffFormatImpl fill:#bbf,stroke:#333,stroke-width:2px
```
Title: Object Format Handling and Dispatch
Sources:
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:73-153]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:75-75]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:78-83]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:86-87]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:90-100]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:34-41]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:106-109]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:112-113]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:117-125]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:129-139]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:143-147]()
- [decompiler/crates/kuna-analysis/src/loader/format/mod.rs:7-7]()
- [decompiler/crates/kuna-analysis/src/loader/format/elf.rs]()
- [decompiler/crates/kuna-analysis/src/loader/elf_plt.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:4-7]()
- [decompiler/crates/kuna-analysis/src/loader/elf_dynseg.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:34-37]()
- [decompiler/crates/kuna-analysis/src/loader/elfv1.rs]()
- [decompiler/crates/kuna-analysis/src/loader/elfv1_imports.rs]()
- [decompiler/crates/kuna-analysis/src/loader/format/pe.rs]()
- [decompiler/crates/kuna-analysis/src/loader/pe_iat.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:9-13]()
- [decompiler/crates/kuna-analysis/src/loader/pe_headers.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:52-54]()
- [decompiler/crates/kuna-analysis/src/loader/pe_datadirs.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:48-50]()
- [decompiler/crates/kuna-analysis/src/loader/pe_dosmagic.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:50-52]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_peimportcall.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:74-76]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_peordinal.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:80-81]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_rexthunk.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:78-79]()
- [decompiler/crates/kuna-analysis/src/loader/macho_stubs.rs]()
- [decompiler/crates/kuna-analysis/src/loader/macho_fat.rs]()

## Relocations

Relocations are a critical aspect of loading and linking, especially for relocatable objects (`.o` files). kuna provides a robust relocation engine to handle these.

### Relocatable Object Layout and Relocations

The `reloc_object` module [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs:1-56]() is responsible for laying out relocatable objects (`ET_REL` ELF, COFF `.obj`) in a synthetic memory space and applying their relocations. This is necessary because relocatable objects do not specify their load addresses in the same way as linked executables.

The process involves:
1.  **Section Layout**: Each memory-resident section (`.text`, `.rodata`, `.data`, `.bss`, COMDAT sections) is assigned a non-overlapping load VMA above `RELOC_BASE` (0x400000), respecting alignment. Initialized bytes are snapshotted, and `NOBITS` sections are zero-filled [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs:26-31]().
2.  **Relocations**: For each laid-out section, applicable relocations are resolved and patched into the snapshotted bytes. This includes generic absolute, relative, PLT-relative, and image-offset fields, supporting various bit widths and byte orders. Architecture-specific relocations (ARM, AArch64, PowerPC64, SPARC) are also handled without overwriting opcode bits [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs:31-40](). The `reloc_apply` module [decompiler/crates/kuna-analysis/src/loader/reloc_apply.rs]() contains the architecture-aware encoders.
3.  **Symbol Rebasing + Externs**: Defined function symbols are shifted from their section-relative `st_value` to `section_load_vma + st_value`. Undefined referenced symbols (externs) are assigned synthetic addresses in an "extern" area above the laid-out sections and registered as function symbols [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs:41-46]().

The `RelocDiagnostics` struct [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs:118-121]() tracks relocation failures, providing bounded-detail reports for debugging.

### Dynamic Relocations

The `kuna_dynrelocs` module [decompiler/crates/kuna-analysis/src/loader/kuna_dynrelocs.rs]() applies dynamic relocations (`.rela.dyn`, `.rel.dyn`, `.rela.plt`) for linked images. This ensures that GOT slots hold the values the runtime loader would write and marks `PT_GNU_RELRO`-frozen slots as constant [decompiler/crates/kuna-analysis/src/loader/mod.rs:66-69]().

### Relocatable Object Rebasing (`kuna_relocrebase`)

The `kuna_relocrebase` module [decompiler/crates/kuna-analysis/src/loader/kuna_relocrebase.rs:1-80]() addresses a critical issue where the loader's post-layout addresses for relocatable objects conflicted with the analyzer tier's pre-link, section-relative addresses. This module rebases the analyzer tier's input by patching a copy of the image bytes.

The rebasing process involves:
1.  Replacing laid-out section contents with the loader's relocated bytes.
2.  Applying relocations to non-laid-out sections (e.g., `.debug_info`, `.debug_line`).
3.  Setting each laid-out section's address field (ELF `sh_addr`, COFF `VirtualAddress`) to its load VMA.
4.  Shifting ELF symbol `st_value` for symbols defined in laid-out sections [decompiler/crates/kuna-analysis/src/loader/kuna_relocrebase.rs:39-54]().

This ensures that every pass reads a coherent, post-layout address space, and facts are produced already rebased. The `RebasedView` struct [decompiler/crates/kuna-analysis/src/loader/kuna_relocrebase.rs:90-97]() holds the patched bytes and the valid address ranges. This feature is gated by the `relocrebase` option, which is ON by default [decompiler/crates/kuna-analysis/src/loader/kuna_relocrebase.rs:71-75]().

### SPARC Relocation Code Targets

The `kuna_sparc_relcode` module [decompiler/crates/kuna-analysis/src/loader/kuna_sparc_relcode.rs:1-10]() identifies code targets materialized by adjacent SPARC `HI22`/`LO10` `sethi`/`jmpl` pairs. This is important for correctly identifying function entry points in SPARC binaries [decompiler/crates/kuna-analysis/src/loader/kuna_sparc_relcode.rs:6-61]().

Sources:
- [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs:1-56]()
- [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs:26-31]()
- [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs:31-40]()
- [decompiler/crates/kuna-analysis/src/loader/reloc_apply.rs]()
- [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs:41-46]()
- [decompiler/crates/kuna-analysis/src/loader/reloc_object.rs:118-121]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_dynrelocs.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:66-69]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_relocrebase.rs:1-80]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_relocrebase.rs:39-54]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_relocrebase.rs:90-97]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_relocrebase.rs:71-75]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_sparc_relcode.rs:1-10]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_sparc_relcode.rs:6-61]()

## Common Allocation

The `kuna_commonalloc` module [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs:1-2]() handles the allocation of ELF COMMON symbols, which are uninitialized data objects that may be defined in multiple object files and resolved at link time.

The `CommonAllocator` struct [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs:3-7]() manages the allocation of these symbols, ensuring they are placed at size- and alignment-aware addresses.
*   `new()`: Initializes the allocator, taking into account the base address for externs and whether the architecture is 64-bit [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs:10-19]().
*   `range()`: Returns the allocated address range for common symbols [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs:24-26]().
*   `allocate()`: Allocates space for a common symbol, respecting its size and alignment. It ensures that allocations do not overlap and handles cases where allocation is not possible (e.g., invalid alignment, exceeding address limits) [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs:28-39]().

This mechanism is crucial for correctly representing the memory layout of relocatable objects, as demonstrated in tests that verify distinct common objects do not interfere with each other [decompiler/crates/kuna-cli/tests/common_allocation_cli.rs:7-67]() and that sizes and alignments are correctly handled across architectures [decompiler/crates/kuna-analysis/tests/common_allocation.rs:7-121]().

Sources:
- [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs:1-2]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs:3-7]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs:10-19]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs:24-26]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_commonalloc.rs:28-39]()
- [decompiler/crates/kuna-cli/tests/common_allocation_cli.rs:7-67]()
- [decompiler/crates/kuna-analysis/tests/common_allocation.rs:7-121]()

## ABI Detection

kuna includes several modules for detecting and handling architecture-specific and format-specific ABI details, which are crucial for accurate decompilation.

*   **ARM Markers**: The `arm_markers` module [decompiler/crates/kuna-analysis/src/loader/arm_markers.rs]() paints the SLEIGH `TMode` context variable for ARM/Thumb mapping symbols (`$t`/`$a`/`$d`) and `STT_FUNC-LSB` decode mode. This ensures Thumb code is correctly decoded [decompiler/crates/kuna-analysis/src/loader/mod.rs:20-22]().
*   **MIPS Markers**: The `mips_markers` module [decompiler/crates/kuna-analysis/src/loader/mips_markers.rs]() recovers MIPS `$gp` by tracking per-function `t9` register values. This seeds `t9 = func_entry` at each MIPS function entry, allowing PIC prologues to resolve to the real `$gp` and `$gp`-relative GOT/`.sdata` loads [decompiler/crates/kuna-analysis/src/loader/mod.rs:24-28]().
*   **No Return Functions**: The `noreturn` module [decompiler/crates/kuna-analysis/src/loader/noreturn.rs]() detects known no-return functions (e.g., `exit`, `abort`). Marking these functions prevents dead fall-through code after a tail `exit()` from being decompiled [decompiler/crates/kuna-analysis/src/loader/mod.rs:15-17]().
*   **ARM Float ABI**: The `kuna_armfloatabi` module [decompiler/crates/kuna-analysis/src/loader/kuna_armfloatabi.rs]() determines if an ARM ELF specifies the VFP procedure-call standard [decompiler/crates/kuna-analysis/src/loader/mod.rs:87-88]().
*   **ARM Function Mode**: The `kuna_armfuncmode` module [decompiler/crates/kuna-analysis/src/loader/kuna_armfuncmode.rs]() identifies if an even ARM function symbol starts A32 code [decompiler/crates/kuna-analysis/src/loader/mod.rs:90-90]().
*   **Float ABI**: The `kuna_floatabi` module [decompiler/crates/kuna-analysis/src/loader/kuna_floatabi.rs]() checks if an ELF specifies whether float arguments travel in FP registers [decompiler/crates/kuna-analysis/src/loader/mod.rs:92-92]().
*   **Return Extension**: The `kuna_returnext` module [decompiler/crates/kuna-analysis/src/loader/kuna_returnext.rs]() determines if an arm64 image's platform requires the callee to extend a narrow return value [decompiler/crates/kuna-analysis/src/loader/mod.rs:94]().
*   **Typed Call ABI**: The `kuna_typedcallabi` module [decompiler/crates/kuna-decomp/src/p4_calls/kuna_typedcallabi.rs:1-19]() handles the convention a declared function-pointer prototype is forced under at an indirect call. It determines how floating-point values are passed (e.g., `image_evidence` [decompiler/crates/kuna-decomp/src/p4_calls/kuna_typedcallabi.rs:41-49]()), whether the caller extends narrow return values (`caller_extends_from` [decompiler/crates/kuna-decomp/src/p4_calls/kuna_typedcallabi.rs:60-78]()), and selects the appropriate `ProtoModel` for undeclared prototypes (`undeclared_model` [decompiler/crates/kuna-decomp/src/p4_calls/kuna_typedcallabi.rs:141-150]()). This is crucial for correctly interpreting function calls and their arguments/return values.

Sources:
- [decompiler/crates/kuna-analysis/src/loader/arm_markers.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:20-22]()
- [decompiler/crates/kuna-analysis/src/loader/mips_markers.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:24-28]()
- [decompiler/crates/kuna-analysis/src/loader/noreturn.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:15-17]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_armfloatabi.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:87-88]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_armfuncmode.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:90-90]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_floatabi.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:92-92]()
- [decompiler/crates/kuna-analysis/src/loader/kuna_returnext.rs]()
- [decompiler/crates/kuna-analysis/src/loader/mod.rs:94]()
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_typedcallabi.rs:1-19]()
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_typedcallabi.rs:41-49]()
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_typedcallabi.rs:60-78]()
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_typedcallabi.rs:141-150]()

---

# Page: Listing and Cross-Reference Tier

# Listing and Cross-Reference Tier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/src/analyzers/aif/kuna_entrychecks.rs](decompiler/crates/kuna-analysis/src/analyzers/aif/kuna_entrychecks.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/aif/kuna_framecache.rs](decompiler/crates/kuna-analysis/src/analyzers/aif/kuna_framecache.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/aif/kuna_frameretain.rs](decompiler/crates/kuna-analysis/src/analyzers/aif/kuna_frameretain.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/aif/mod.rs](decompiler/crates/kuna-analysis/src/analyzers/aif/mod.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/fid/build.rs](decompiler/crates/kuna-analysis/src/analyzers/fid/build.rs)
- [decompiler/crates/kuna-analysis/src/listing/decode.rs](decompiler/crates/kuna-analysis/src/listing/decode.rs)
- [decompiler/crates/kuna-analysis/src/listing/kuna_callbackentry.rs](decompiler/crates/kuna-analysis/src/listing/kuna_callbackentry.rs)
- [decompiler/crates/kuna-analysis/src/listing/kuna_compactrefs.rs](decompiler/crates/kuna-analysis/src/listing/kuna_compactrefs.rs)
- [decompiler/crates/kuna-analysis/src/listing/kuna_entrythumbflow.rs](decompiler/crates/kuna-analysis/src/listing/kuna_entrythumbflow.rs)
- [decompiler/crates/kuna-analysis/src/listing/kuna_framemode.rs](decompiler/crates/kuna-analysis/src/listing/kuna_framemode.rs)
- [decompiler/crates/kuna-analysis/src/listing/kuna_insnstore.rs](decompiler/crates/kuna-analysis/src/listing/kuna_insnstore.rs)
- [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs](decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs)
- [decompiler/crates/kuna-analysis/src/listing/kuna_tailcallentry.rs](decompiler/crates/kuna-analysis/src/listing/kuna_tailcallentry.rs)
- [decompiler/crates/kuna-analysis/src/listing/kuna_walkcontext.rs](decompiler/crates/kuna-analysis/src/listing/kuna_walkcontext.rs)
- [decompiler/crates/kuna-analysis/src/listing/mod.rs](decompiler/crates/kuna-analysis/src/listing/mod.rs)
- [decompiler/crates/kuna-analysis/src/listing/model.rs](decompiler/crates/kuna-analysis/src/listing/model.rs)
- [decompiler/crates/kuna-analysis/src/listing/walk.rs](decompiler/crates/kuna-analysis/src/listing/walk.rs)
- [decompiler/crates/kuna-analysis/src/listing/xrefs.rs](decompiler/crates/kuna-analysis/src/listing/xrefs.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/arm_frame_retain.py](decompiler/crates/kuna-analysis/tests/fixtures/arm_frame_retain.py)
- [decompiler/crates/kuna-analysis/tests/fixtures/cortexm_tailcall_le32](decompiler/crates/kuna-analysis/tests/fixtures/cortexm_tailcall_le32)
- [decompiler/crates/kuna-analysis/tests/fixtures/cortexm_tailcall_le32.py](decompiler/crates/kuna-analysis/tests/fixtures/cortexm_tailcall_le32.py)
- [decompiler/crates/kuna-analysis/tests/fixtures/listing_fallthrough.py](decompiler/crates/kuna-analysis/tests/fixtures/listing_fallthrough.py)
- [decompiler/crates/kuna-analysis/tests/fixtures/listing_fallthrough_aarch64.elf](decompiler/crates/kuna-analysis/tests/fixtures/listing_fallthrough_aarch64.elf)
- [decompiler/crates/kuna-cli/tests/arm_frame_retain.rs](decompiler/crates/kuna-cli/tests/arm_frame_retain.rs)
- [decompiler/crates/kuna-console/tests/verify_arm_context.rs](decompiler/crates/kuna-console/tests/verify_arm_context.rs)
- [decompiler/crates/kuna-console/tests/verify_elf_language_ids.rs](decompiler/crates/kuna-console/tests/verify_elf_language_ids.rs)
- [decompiler/crates/kuna-console/tests/verify_listing_core.rs](decompiler/crates/kuna-console/tests/verify_listing_core.rs)
- [decompiler/crates/kuna-console/tests/verify_listing_parity.rs](decompiler/crates/kuna-console/tests/verify_listing_parity.rs)
- [decompiler/crates/kuna-console/tests/verify_listing_queries.rs](decompiler/crates/kuna-console/tests/verify_listing_queries.rs)
- [decompiler/crates/kuna-console/tests/verify_pdecode.rs](decompiler/crates/kuna-console/tests/verify_pdecode.rs)
- [decompiler/crates/kuna-console/tests/verify_tailcallentry.rs](decompiler/crates/kuna-console/tests/verify_tailcallentry.rs)

</details>



This page details the Listing and Cross-Reference Tier, which is responsible for performing a recursive-descent disassembly walk over a binary's load image. It builds instruction, function, and cross-reference models, handles parallel decoding, ARM context painting, switch tables, and pool references. This tier is implemented within the `kuna-analysis` crate.

## Recursive-Descent Walk

The core of the Listing tier is a recursive-descent disassembler that walks over the load image bytes. This process reuses the ported SLEIGH decoder [decompiler/crates/kuna-analysis/src/listing/mod.rs:1-8](). The walk is driven by `Translate::one_instruction` and a lifted copy of the S2 flow classifier (`classify`) [decompiler/crates/kuna-analysis/src/listing/mod.rs:1-8]().

The walk maintains two worklists: an outer **function worklist** for new function entries discovered from CALL targets, and an inner per-function **instruction worklist** for branch and fall-through successors [decompiler/crates/kuna-analysis/src/listing/walk.rs:1-17](). Termination is ensured by `visited_funcs` bounding the function worklist and `insns` membership bounding the instruction worklist, both being monotonic over a finite address universe [decompiler/crates/kuna-analysis/src/listing/walk.rs:1-17]().

The `Listing::build` function orchestrates this process, taking the object file, load image, architecture, SLEIGH translator, and a set of initial seeds (entry points) [decompiler/crates/kuna-analysis/src/listing/mod.rs:130-150]().

### Key Components of the Walk

*   **`WalkState`**: This struct accumulates the results of the walk, including instructions (`insns`), cross-references (`refs`), discovered functions (`funcs`), and stack callback references (`stack_callback_refs`) [decompiler/crates/kuna-analysis/src/listing/walk.rs:34-46]().
*   **`InsnSink`**: A trait defining how decoded instructions are recorded. The `InstructionStore` implements this, ensuring that each address is decoded only once (first-writer-wins) [decompiler/crates/kuna-analysis/src/listing/walk.rs:54-77]().
*   **`FuncSink`**: A trait for claiming discovered function entries. The `BTreeMap<u64, DiscoveredFunction>` implements this, also following a first-writer-wins principle to prevent overwriting seeded function information [decompiler/crates/kuna-analysis/src/listing/walk.rs:80-95]().
*   **`RefSink`**: A trait for collecting cross-reference edges. `RefCollector` implements this, buffering `Reference` objects [decompiler/crates/kuna-analysis/src/listing/walk.rs:98-130]().
*   **`CallbackSink`**: A trait for filing evidence of stack-passed callbacks, implemented by `CallbackEvidence` [decompiler/crates/kuna-analysis/src/listing/walk.rs:132-169]().

```mermaid
graph TD
    A[Listing::build] --> B{Translate::one_instruction};
    B --> C[PcodeEmit (OpCapture)];
    B --> D[AssemblyEmit (AsmCapture)];
    C --> E[RawOp];
    D --> F[mnemonic, operands];
    B --> G[decode_one];
    G --> H[Decoded];
    H --> I[classify];
    I --> J[FlowType, FlowKind];
    J --> K[InsnLite];
    K --> L[InsnSink::record (InstructionStore)];
    K --> M[RefSink::file (RefCollector)];
    K --> N[FuncSink::claim (BTreeMap<u64, DiscoveredFunction>)];
    K --> O[CallbackSink::file (CallbackEvidence)];
    L --> P[InstructionStore];
    M --> Q[Vec<Reference>];
    N --> R[BTreeMap<u64, DiscoveredFunction>];
    O --> S[BTreeMap<u64, u64> (stack_callback_refs)];
    A --> P;
    A --> Q;
    A --> R;
    A --> S;

    subgraph "Recursive-Descent Walk"
        B
        C
        D
        G
        H
        I
        J
        K
        L
        M
        N
        O
    end

    subgraph "Listing Data Models"
        P
        Q
        R
        S
    end
```
Sources: [decompiler/crates/kuna-analysis/src/listing/mod.rs:1-8](), [decompiler/crates/kuna-analysis/src/listing/mod.rs:130-150](), [decompiler/crates/kuna-analysis/src/listing/walk.rs:1-17](), [decompiler/crates/kuna-analysis/src/listing/walk.rs:34-46](), [decompiler/crates/kuna-analysis/src/listing/walk.rs:54-77](), [decompiler/crates/kuna-analysis/src/listing/walk.rs:80-95](), [decompiler/crates/kuna-analysis/src/listing/walk.rs:98-130](), [decompiler/crates/kuna-analysis/src/listing/walk.rs:132-169]()

## Instruction and Function Models

The Listing tier builds three sub-models:
1.  **Instruction Model**: Represented by `model::Insn`, which stores information about each decoded machine instruction, including its address, length, fall-through address, flow type (`FlowType`), static control targets (`flows`), mnemonic, operands, and optionally raw p-code [decompiler/crates/kuna-analysis/src/listing/model.rs:23-53](). `InsnLite` is a `Send` version of `Insn` without the `pcode` field, used for parallel processing [decompiler/crates/kuna-analysis/src/listing/model.rs:62-77]().
2.  **Cross-Reference Model**: Stores `model::Reference` objects, representing control-flow edges (Call/Code edges) [decompiler/crates/kuna-analysis/src/listing/mod.rs:10-13]().
3.  **Discovered-Function Model**: Stores `model::DiscoveredFunction` objects, keyed by entry VMA [decompiler/crates/kuna-analysis/src/listing/mod.rs:10-13]().

The `FlowType` struct captures the flow characteristics of an instruction, such as whether it's a call, jump, terminal, conditional, or indirect [decompiler/crates/kuna-analysis/src/listing/model.rs:101-124](). This is derived from the `FlowKind` enum, which maps SLEIGH opcodes to flow classifications [decompiler/crates/kuna-analysis/src/listing/model.rs:127-148]().

The `RawOp` struct stores minimal p-code op information (opcode and first input varnode) for lazy population of `Insn::pcode` [decompiler/crates/kuna-analysis/src/listing/model.rs:150-160]().

```mermaid
graph TD
    subgraph "Instruction Model"
        I[Insn]
        IL[InsnLite]
        FT[FlowType]
        FK[FlowKind]
        RO[RawOp]
    end

    subgraph "Function Model"
        DF[DiscoveredFunction]
    end

    subgraph "Cross-Reference Model"
        R[Reference]
        RK[RefKind]
    end

    I -- "Can be converted to" --> IL
    IL -- "Converted from" --> I
    I -- "Contains" --> FT
    FT -- "Derived from" --> FK
    I -- "Optionally contains" --> RO
    DF -- "Keyed by" --> "Entry VMA"
    R -- "Has" --> RK
```
Sources: [decompiler/crates/kuna-analysis/src/listing/mod.rs:10-13](), [decompiler/crates/kuna-analysis/src/listing/model.rs:23-53](), [decompiler/crates/kuna-analysis/src/listing/model.rs:62-77](), [decompiler/crates/kuna-analysis/src/listing/model.rs:101-124](), [decompiler/crates/kuna-analysis/src/listing/model.rs:127-148](), [decompiler/crates/kuna-analysis/src/listing/model.rs:150-160]()

## Cross-Reference Tier

The cross-reference tier provides a read-only query mechanism for understanding "what references this?" and "what does this reference?" over the decoded instruction stream [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:1-2](). Unlike the main Listing, this tier explicitly handles data references, which the Listing's control-flow-only model does not fully capture [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:12-21]().

`XrefKind` enumerates the types of cross-references: `Call`, `Jump`, `Data`, `Read`, and `Write` [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:104-116](). An `Xref` struct captures a single `from -> to` reference edge, including the kind and the rendered source instruction [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:131-144]().

Data references are extracted from SLEIGH's p-code output. This includes:
*   **Varnodes in the default data space**: Direct `ram` varnodes indicate reads or writes. If an indirect `CALL` takes its destination from such an operand, it's classified as `XrefKind::Call` [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:40-45]().
*   **Constant-space input varnodes**: Values that are materialized as constants, such as `LEA` instructions or computed-then-folded addresses. These are filtered to exclude small integers and byte masks, and if not dereferenced, are classified as `XrefKind::Data` (address-taken) [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:46-53]().

A key aspect is handling **alias classes** for imported functions (e.g., IAT slots and PLT veneers). `XrefIndex::refs_to_unified` answers queries over the entire alias class, ensuring that both the veneer and the slot it jumps through are considered as a single callable entity, without reporting the forwarding jump itself as a caller [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:55-64]().

```mermaid
graph TD
    A[kuna xrefs command] --> B[xrefs::build];
    B --> C[Recursive-descent walk (similar to Listing)];
    C --> D[PcodeEmit (OpCapture)];
    D --> E[Analyze RawOp for data references];
    E --> F{Varnode in default data space?};
    F -- Yes --> G[XrefKind::Read / XrefKind::Write / XrefKind::Call];
    F -- No --> H{Constant-space input varnode?};
    H -- Yes --> I[Filter small values/masks];
    I --> J[XrefKind::Data];
    G --> K[Xref];
    J --> K;
    K --> L[XrefIndex];
    L --> M[refs_to_unified (handles alias classes)];
    M --> N[Query Results];
```
Sources: [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:1-2](), [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:12-21](), [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:40-45](), [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:46-53](), [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:55-64](), [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:104-116](), [decompiler/crates/kuna-analysis/src/listing/xrefs.rs:131-144]()

## Parallel Decode

The recursive-descent walk can be parallelized across multiple decode lanes using the `kuna_pdecode` module [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:1-4](). This is controlled by the `KUNA_DECODE_JOBS` environment variable [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:60-61]().

The parallel decode operates on the principle of **address-interval ownership**:
*   The sorted seed list is divided into `N` address intervals.
*   Each lane owns a specific interval and decodes only the addresses within it.
*   If a successor address falls outside a lane's interval, it is handed to the lane that owns that address for decoding [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:5-10]().

This design ensures exactly-once decoding without shared claim sets, shared visited maps, or per-address atomics. The reconciliation process is a union over disjoint, address-ordered shards [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:5-10](). The output of the parallel walk is byte-identical to the serial walk because `decode_one(a)` is a pure function of (address, image bytes, context values), and the system is monotone, converging to the same fixpoint [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:16-31]().

The `WalkPlan` struct encapsulates the configuration for parallel decoding, including the number of lanes and intervals per lane [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:155-156]().

```mermaid
graph TD
    A[Initial Seeds] --> B{Divide into Address Intervals};
    B --> C1[Lane 1 (Interval 1)];
    B --> C2[Lane 2 (Interval 2)];
    B --> CN[Lane N (Interval N)];

    C1 -- "Decodes addresses in Interval 1" --> D1[Decoded Instructions (Lane 1)];
    C2 -- "Decodes addresses in Interval 2" --> D2[Decoded Instructions (Lane 2)];
    CN -- "Decodes addresses in Interval N" --> DN[Decoded Instructions (Lane N)];

    C1 -- "Successor outside Interval 1" --> C2;
    C2 -- "Successor outside Interval 2" --> C1;
    CN -- "Successor outside Interval N" --> C1;

    D1 --> E[Reconcile (Union over disjoint shards)];
    D2 --> E;
    DN --> E;
    E --> F[Final Listing (Instruction, Function, Xref Models)];

    subgraph "kuna_pdecode"
        B
        C1
        C2
        CN
        D1
        D2
        DN
        E
    end
```
Sources: [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:1-4](), [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:5-10](), [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:16-31](), [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:60-61](), [decompiler/crates/kuna-analysis/src/listing/kuna_pdecode.rs:155-156]()

## ARM Context Painting

For architectures like ARM, the decode context (e.g., Thumb mode) can change dynamically. The `ContextPainter` in `kuna-analysis/src/listing/context.rs` is responsible for painting these decode contexts onto the context database [decompiler/crates/kuna-analysis/src/listing/mod.rs:123-127](). This ensures that instructions are decoded correctly based on their execution mode.

The `kuna_flowmode` module helps determine these mode runs, and `kuna_armwalkmode` specifically handles ARM walk modes. The `mode_runs` field in the `Listing` struct stores `(start, end, mode)` tuples representing these mode changes [decompiler/crates/kuna-analysis/src/listing/mod.rs:123-127]().

Tests like `verify_arm_context.rs` confirm that ARM discovery correctly changes modes only on reached instruction spans and that explicit ISA settings preserve backward inventory callee modes [decompiler/crates/kuna-console/tests/verify_arm_context.rs:1-2](), [decompiler/crates/kuna-console/tests/verify_arm_context.rs:36-76]().

Sources: [decompiler/crates/kuna-analysis/src/listing/mod.rs:123-127](), [decompiler/crates/kuna-console/tests/verify_arm_context.rs:1-2](), [decompiler/crates/kuna-console/tests/verify_arm_context.rs:36-76]()

## Switch Tables

The `kuna_switchtable` module is responsible for identifying and processing switch tables. These are typically indirect jumps where the target address is determined by an index into a table of addresses. The Listing walk records indirect targets but does not resolve them statically; this is deferred to specialized analysis [decompiler/crates/kuna-analysis/src/listing/walk.rs:10-13]().

Sources: [decompiler/crates/kuna-analysis/src/listing/walk.rs:10-13]()

## Pool Refs

The `kuna_picpool` and `kuna_poolref` modules handle pool references, particularly relevant for architectures that use constant pools (e.g., ARM, PowerPC) for addressing data or functions. These modules help in resolving references to data or code located in such pools. The `PoolImage` struct in `kuna_poolref` likely represents the structure of these pools.

The `kuna_callbackentry` module specifically identifies executable-pointer callback roots passed on the x86 stack, such as `PUSH <executable address>` sequences [decompiler/crates/kuna-analysis/src/listing/kuna_callbackentry.rs:1-8](). These are candidates for new function entries if they are undefined in the current Listing and pass a strict-subroutine validator [decompiler/crates/kuna-analysis/src/listing/kuna_callbackentry.rs:1-8](). The `CallbackEvidence` struct in `walk.rs` collects these candidates [decompiler/crates/kuna-analysis/src/listing/walk.rs:147-158]().

Sources: [decompiler/crates/kuna-analysis/src/listing/kuna_callbackentry.rs:1-8](), [decompiler/crates/kuna-analysis/src/listing/walk.rs:147-158]()

---

# Page: Analysis Passes and Analyzers

# Analysis Passes and Analyzers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/src/analyzers/entry/kuna_coldentry.rs](decompiler/crates/kuna-analysis/src/analyzers/entry/kuna_coldentry.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs](decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/fid/extent.rs](decompiler/crates/kuna-analysis/src/analyzers/fid/extent.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/kuna_discstrict.rs](decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/kuna_discstrict.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs](decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs](decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/objc/methods.rs](decompiler/crates/kuna-analysis/src/analyzers/objc/methods.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/objc/mod.rs](decompiler/crates/kuna-analysis/src/analyzers/objc/mod.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs](decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs)
- [decompiler/crates/kuna-analysis/src/analyzers/pdb/walk.rs](decompiler/crates/kuna-analysis/src/analyzers/pdb/walk.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/coldentry_x86_64](decompiler/crates/kuna-analysis/tests/fixtures/coldentry_x86_64)
- [decompiler/crates/kuna-analysis/tests/fixtures/coldentry_x86_64.s](decompiler/crates/kuna-analysis/tests/fixtures/coldentry_x86_64.s)
- [decompiler/crates/kuna-analysis/tests/fixtures/macho_objc_odd_imp](decompiler/crates/kuna-analysis/tests/fixtures/macho_objc_odd_imp)
- [decompiler/crates/kuna-analysis/tests/fixtures/macho_objc_odd_imp.s](decompiler/crates/kuna-analysis/tests/fixtures/macho_objc_odd_imp.s)
- [decompiler/crates/kuna-analysis/tests/fixtures/noreturn_discstrict_x86_64](decompiler/crates/kuna-analysis/tests/fixtures/noreturn_discstrict_x86_64)
- [decompiler/crates/kuna-analysis/tests/fixtures/noreturn_discstrict_x86_64.s](decompiler/crates/kuna-analysis/tests/fixtures/noreturn_discstrict_x86_64.s)
- [decompiler/crates/kuna-analysis/tests/fixtures/pdb_cpp.cpp](decompiler/crates/kuna-analysis/tests/fixtures/pdb_cpp.cpp)
- [decompiler/crates/kuna-analysis/tests/fixtures/pdb_cpp.exe](decompiler/crates/kuna-analysis/tests/fixtures/pdb_cpp.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/pdb_cpp.pdb](decompiler/crates/kuna-analysis/tests/fixtures/pdb_cpp.pdb)
- [decompiler/crates/kuna-analysis/tests/verify_deferred_entry.rs](decompiler/crates/kuna-analysis/tests/verify_deferred_entry.rs)
- [decompiler/crates/kuna-console/tests/verify_coldentry.rs](decompiler/crates/kuna-console/tests/verify_coldentry.rs)
- [decompiler/crates/kuna-console/tests/verify_noreturn_discstrict.rs](decompiler/crates/kuna-console/tests/verify_noreturn_discstrict.rs)
- [decompiler/crates/kuna-console/tests/verify_objc.rs](decompiler/crates/kuna-console/tests/verify_objc.rs)
- [decompiler/crates/kuna-console/tests/verify_pdb.rs](decompiler/crates/kuna-console/tests/verify_pdb.rs)
- [docs/features/x86-64-objective-c/pr_body.md](docs/features/x86-64-objective-c/pr_body.md)
- [docs/features/x86-64-objective-c/record.json](docs/features/x86-64-objective-c/record.json)
- [docs/re-needs/objective-c-method-addresses.md](docs/re-needs/objective-c-method-addresses.md)
- [docs/re-needs/x86-64-objective-c.md](docs/re-needs/x86-64-objective-c.md)
- [tests/cli/x86-64-objective-c.json](tests/cli/x86-64-objective-c.json)

</details>



This page details the analysis passes and analyzers within the `kuna-analysis` crate. These components are responsible for performing whole-binary analysis, identifying key program elements like function entries, handling no-return functions, extracting string literals, demangling symbols, and integrating debug information from PDB and DWARF files, as well as Objective-C metadata.

## AnalysisPass Trait

The core abstraction for all analysis components is the `AnalysisPass` trait [decompiler/crates/kuna-analysis/src/pass.rs:100-100](). This trait defines the interface for an analysis pass, allowing it to be run within the analysis context.

```rust
pub trait AnalysisPass: Send + Sync {
    /// The phase this pass runs in.
    fn phase(&self) -> Phase;

    /// The unique ID of this pass (e.g. "entry", "noreturn_known").
    fn id(&self) -> &'static str;

    /// Run the pass over the given context, returning any discovered facts.
    fn run(&self, ctx: &AnalysisCtx) -> AnalysisOutput;
}
```
The `phase` method [decompiler/crates/kuna-analysis/src/pass.rs:102-102]() indicates the analysis phase the pass belongs to, typically `Phase::P1` for initial analysis. The `id` method [decompiler/crates/kuna-analysis/src/pass.rs:105-105]() provides a unique string identifier for the pass, useful for logging and option gating. The `run` method [decompiler/crates/kuna-analysis/src/pass.rs:108-108]() executes the analysis logic, taking an `AnalysisCtx` as input and producing an `AnalysisOutput` containing discovered facts.

Sources:
- [decompiler/crates/kuna-analysis/src/pass.rs:100-100]()

## Default Pass Ordering

Analysis passes are organized and executed based on their `Phase` and are typically run in a predefined order. This ordering ensures that dependencies between analyses are met (e.g., entry point discovery often precedes other analyses that rely on function boundaries). The `passes_for` function [decompiler/crates/kuna-analysis/src/passes.rs:100-100]() determines which passes are active for a given compiler and binary format.

```mermaid
graph TD
    A[Start Analysis] --> B{Determine Compiler & Format};
    B --> C{Call passes_for(compiler, format)};
    C --> D[Collect Registered AnalysisPasses];
    D --> E[Execute Passes in Order];
    E --> F[AnalysisOutput];

    subgraph Pass Registration
        P1["EntryDiscoveryPass"]
        P2["NoReturnKnownPass"]
        P3["StringsPass"]
        P4["DemanglePass"]
        P5["DwarfPass"]
        P6["PdbPass"]
        P7["ObjcPass"]
        P8["NoReturnDiscoveredPass"]
        P9["NoReturnPropagatePass"]
        P10["ColdEntryPass"]
        P11["FidPass"]
        P12["AifGapWalkPass"]
        P13["FuncStartPatternsPass"]
    end

    D --> P1;
    D --> P2;
    D --> P3;
    D --> P4;
    D --> P5;
    D --> P6;
    D --> P7;
    D --> P8;
    D --> P9;
    D --> P10;
    D --> P11;
    D --> P12;
    D --> P13;
```
**Diagram: Analysis Pass Execution Flow**

The `run_deferred_entry_passes` function [decompiler/crates/kuna-analysis/src/passes.rs:150-150]() handles passes that are deferred until a later stage, such as `FuncStartPatternsPass` [decompiler/crates/kuna-analysis/tests/verify_deferred_entry.rs:19-19](). This ensures that these passes operate on the final, rebased object view.

Sources:
- [decompiler/crates/kuna-analysis/src/passes.rs:100-100]()
- [decompiler/crates/kuna-analysis/src/passes.rs:150-150]()
- [decompiler/crates/kuna-analysis/tests/verify_deferred_entry.rs:19-19]()

## Entry Discovery

Function entry point discovery is a critical initial step. The `EntryDiscoveryPass` [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:88-88]() is responsible for identifying potential function starts in stripped binaries. It dispatches based on the object format (ELF, PE, Mach-O) and leverages multiple oracles.

### Oracles for Entry Discovery

The `collect_entries` function [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:42-42]() unions results from several oracles:

1.  **ELF Entry Point**: The `e_entry` field from the ELF header [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:49-49]().
2.  **`DT_INIT`/`DT_FINI` and `DT_INIT_ARRAY`/`DT_FINI_ARRAY`**: Pointers to initialization and finalization routines in ELF binaries [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:50-56]().
3.  **`.eh_frame` FDE `pcBegin`**: The starting address of a function as indicated by Frame Description Entries in the `.eh_frame` section [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:57-57](). This is handled by `scan_eh_frame_starts` [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:57-57]().
4.  **`_start`→`main` libc-start idiom**: Recognizes common patterns in `_start` routines that set up arguments for and call `main` [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:58-65](). This covers x86-64, AArch64, ARM, and RISC-V.
5.  **Prologue byte patterns**: Matches known function prologue byte sequences, currently x86-64 GCC specific [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:66-67]().

For PE files, `pe_entry` [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:8-8]() handles `.pdata`, TLS, and the PE entry point. For Mach-O files, `macho_entry` [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:9-9]() processes `LC_FUNCTION_STARTS`, `LC_MAIN`, and `__mod_init_func`.

### Cold Entry Points

The `ColdEntryPass` [decompiler/crates/kuna-analysis/src/analyzers/entry/kuna_coldentry.rs:68-68]() identifies additional entry points within multi-entry `.cold` fragments, which are common in GCC's hot/cold splitting optimization. These are addresses strictly inside an FDE body that are targeted by direct jumps from outside the FDE, are instruction boundaries, and are preceded by a no-fall-through instruction [decompiler/crates/kuna-analysis/src/analyzers/entry/kuna_coldentry.rs:23-33]().

```mermaid
graph TD
    A[EntryDiscoveryPass::run] --> B{ObjectFormat};
    B -- ELF --> C[ELF Oracles];
    B -- PE --> D[PE Oracles];
    B -- Mach-O --> E[Mach-O Oracles];

    C --> C1[e_entry];
    C --> C2[DT_INIT/FINI, INIT_ARRAY/FINI_ARRAY];
    C --> C3[.eh_frame FDE pcBegin];
    C --> C4[_start -> main idiom];
    C --> C5[Prologue Patterns];

    D --> D1[.pdata];
    D --> D2[TLS];
    D --> D3[AddressOfEntryPoint];

    E --> E1[LC_FUNCTION_STARTS];
    E --> E2[LC_MAIN];
    E --> E3[__mod_init_func];

    C1 & C2 & C3 & C4 & C5 & D1 & D2 & D3 & E1 & E2 & E3 --> F[collect_entries];
    F --> G[Dedup & Filter existing funcsyms];
    G --> H[Validate in executable sections];
    H --> I[AnalysisOutput.entries];

    subgraph ColdEntryPass
        J[ColdEntryPass::run] --> K{ELF x86/x86-64};
        K -- Yes --> L[eligible_fde_bodies];
        L --> M[Scan for rel32 branches];
        M --> N[Filter: inside FDE, outside source, no fall-through before target];
        N --> O[Confirm branch target with decode];
        O --> P[AnalysisOutput.fde_interior_entries];
    end
```
**Diagram: Entry Discovery Process**

Sources:
- [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:88-88]()
- [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:42-42]()
- [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:49-49]()
- [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:50-56]()
- [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:57-57]()
- [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:58-65]()
- [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:66-67]()
- [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:8-8]()
- [decompiler/crates/kuna-analysis/src/analyzers/entry/mod.rs:9-9]()
- [decompiler/crates/kuna-analysis/src/analyzers/entry/kuna_coldentry.rs:68-68]()
- [decompiler/crates/kuna-analysis/src/analyzers/entry/kuna_coldentry.rs:23-33]()
- [decompiler/crates/kuna-console/tests/verify_coldentry.rs:1-13]()
- [decompiler/crates/kuna-analysis/tests/fixtures/coldentry_x86_64.s:1-57]()
- [decompiler/crates/kuna-analysis/tests/fixtures/coldentry_x86_64:1-1]()

## AIF Gap-Walk

The AIF (Address-Independent Function) gap-walk is a mechanism to discover functions in regions of code not covered by other analysis methods. This pass is typically run after initial entry discovery and symbol table processing to fill in gaps.

Sources:
- (No direct code provided for AIF Gap-Walk, general understanding from context)

## No-Return Functions

Kuna employs several passes to identify functions that never return, which is crucial for accurate control flow analysis and decompilation.

### Known No-Return Functions

The `NoReturnKnownPass` (not explicitly shown in provided code, but implied by context) marks functions as no-return based on a predefined list of names (e.g., `exit`, `abort`). This is a name-based approach.

### Discovered No-Return Functions

The `NoReturnDiscoveredPass` [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs:89-89]() identifies no-return functions based on flow evidence. It inspects call sites: if a callee's call sites consistently show no valid fall-through (e.g., the instruction after the call is invalid or another function's entry), the callee is marked no-return. A threshold of 3 such call sites is used, mirroring Ghidra's `EVIDENCE_THRESHOLD` [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs:82-82](). This pass requires the Listing to be built [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs:103-105]().

The `call_site_has_no_fallthrough` function [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs:128-133]() determines if a call site indicates a no-return callee. The `noreturn_discstrict` option [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs:131-132]() can modify the strictness of this check.

### Propagated No-Return Functions

The `NoReturnPropagatePass` [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:99-99]() propagates no-return properties through the call graph. A function `F` is considered no-return if:
1.  Its last real instruction is a `CALL` or tail `JMP` to an already-known no-return function [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:40-42]().
2.  It contains no `RETURN` instruction [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:43-43]().
3.  It contains no computed/indirect jump [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:44-44]().
4.  All static jump targets remain within the function's body or target a terminal callee [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:45-49]().

This pass also requires the Listing [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:113-115](). It includes an `ErrorRecognizer` [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:126-130]() to identify `error`/`error_at_line` calls with non-zero status as no-return.

```mermaid
graph TD
    A[Start No-Return Analysis] --> B[NoReturnKnownPass];
    B --> C[Seed Known No-Return Set];

    C --> D{Listing Available?};
    D -- Yes --> E[NoReturnDiscoveredPass];
    E --> F[Scan Call Sites];
    F --> G{>=3 No-Fallthrough Call Sites?};
    G -- Yes --> H[Add to Discovered No-Return Set];

    C & H --> I[NoReturnPropagatePass];
    I --> J[Iterate Call Graph];
    J --> K{Function F meets propagation rules?};
    K -- Yes --> L[Add to Propagated No-Return Set];
    L --> J;
    K -- No --> M[Fixpoint Reached];
    M --> N[Commit NoReturnFacts];
```
**Diagram: No-Return Function Discovery and Propagation**

Sources:
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs:89-89]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs:82-82]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs:103-105]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs:128-133]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_disc/mod.rs:131-132]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:99-99]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:40-42]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:43-43]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:44-44]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:45-49]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:113-115]()
- [decompiler/crates/kuna-analysis/src/analyzers/noreturn_propagate/mod.rs:126-130]()

## Strings

The `StringsPass` (not explicitly shown in provided code, but implied by context) is responsible for identifying and extracting string literals from the binary. This typically involves scanning data sections for sequences of printable characters terminated by a null byte.

## Demangling

The `DemanglePass` (not explicitly shown in provided code, but implied by context) processes symbol names to convert compiler-mangled names (e.g., C++ `_Z...` or Rust `_RNv...`) into human-readable forms. The `crate::demangle::demangle_name` function [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:121-122]() is used for this purpose, for example, when processing PDB symbols.

Sources:
- [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:121-122]()

## PDB/DWARF Debug Information

Kuna integrates with debug information formats like PDB (Program Database) for Windows and DWARF for Unix-like systems.

### PDB Pass

The `PdbPass` [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:72-72]() consumes PDB metadata for PE files. It performs the following steps:
1.  **Extract CodeView Info**: Uses `codeview::extract_codeview` [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:91-93]() to get the PE's CodeView fingerprint (GUID, age, path).
2.  **Locate PDB**: Builds a list of candidate `.pdb` files using `locate::pdb_candidates` [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:96-98](), searching explicit paths, beside the image, and `<stem>.pdb`.
3.  **Fingerprint Match**: Opens candidates and verifies their GUID/age against the PE's fingerprint using `locate::fingerprint_ok` [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:31-32](). Only a matching PDB is used.
4.  **Walk Symbols**: If a match is found, `walk::walk_functions` [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:116-116]() iterates through global symbols (`S_PUB32`/`S_GPROC32`) to extract function names and VMAs.
5.  **Emit Renames**: Emits `FidMatch` facts to rename placeholder function names (`FUN_*`/`sub_*`) to their real PDB names [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:134-136](), and `SymFact` to ensure the function exists [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:129-133]().

```mermaid
graph TD
    A[PdbPass::run] --> B{Is PE format?};
    B -- No --> Z[Return Empty Output];
    B -- Yes --> C[codeview::extract_codeview];
    C --> D{CodeView Info Found?};
    D -- No --> Z;
    D -- Yes --> E[locate::pdb_candidates];
    E --> F{Candidates Found?};
    F -- No --> Z;
    F -- Yes --> G[Get PE ImageBase];
    G --> H{ImageBase Valid?};
    H -- No --> Z;
    H -- Yes --> I[Loop through Candidates];
    I --> J{Open & Check Fingerprint?};
    J -- No (Mismatch/Error) --> I;
    J -- Yes (Match) --> K[walk::walk_functions];
    K --> L[Demangle Names];
    L --> M[Emit SymFact & FidMatch];
    M --> N[AnalysisOutput.symbols & .fid_names];
    N --> O[Return Output];
```
**Diagram: PDB Analysis Flow**

Sources:
- [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:72-72]()
- [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:91-93]()
- [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:96-98]()
- [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:31-32]()
- [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:116-116]()
- [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:134-136]()
- [decompiler/crates/kuna-analysis/src/analyzers/pdb/mod.rs:129-133]()
- [decompiler/crates/kuna-console/tests/verify_pdb.rs:1-160]()

### DWARF Pass

The `DwarfPass` (not explicitly shown in provided code, but implied by context) processes DWARF debug information, typically found in ELF and Mach-O binaries. Similar to PDB, it extracts function names, types, and other metadata to enrich the analysis.

## Objective-C Metadata

The `ObjcPass` [decompiler/crates/kuna-analysis/src/analyzers/objc/mod.rs:72-72]() is responsible for recovering Objective-C method names from Mach-O binaries, even when stripped. It parses the `__objc_*` metadata sections.

The pass walks the Objective-C runtime structures:
1.  **Class List**: Locates the `__objc_classlist` section.
2.  **Class Structures**: Iterates through `class_t` structures.
3.  **Class Read-Only Data**: Accesses `class_ro_t` to find method lists.
4.  **Method List**: Parses `method_list_t` to extract method names and their corresponding IMP (implementation) addresses.

This allows `-[Greeter greet:]` to be recovered for an IMP at `0x100000640` in a stripped Mach-O [decompiler/crates/kuna-console/tests/verify_objc.rs:43-43](). The pass emits `FidMatch` facts to rename the functions.

```mermaid
graph TD
    A[ObjcPass::run] --> B{Is Mach-O format?};
    B -- No --> Z[Return Empty Output];
    B -- Yes --> C[Locate __objc_classlist];
    C --> D{Classlist Found?};
    D -- No --> Z;
    D -- Yes --> E[Iterate class_t structures];
    E --> F[Access class_ro_t];
    F --> G[Parse method_list_t];
    G --> H[Extract Method Name & IMP VMA];
    H --> I[Emit FidMatch for IMP VMA];
    I --> J[AnalysisOutput.fid_names];
    J --> K[Return Output];
```
**Diagram: Objective-C Metadata Analysis Flow**

Sources:
- [decompiler/crates/kuna-analysis/src/analyzers/objc/mod.rs:72-72]()
- [decompiler/crates/kuna-console/tests/verify_objc.rs:43-43]()
- [decompiler/crates/kuna-console/tests/verify_objc.rs:1-29]()
- [tests/cli/x86-64-objective-c.json:1-58]()

---

# Page: Decompiler Pipeline (kuna-decomp)

# Decompiler Pipeline (kuna-decomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-base/src/xml.rs](decompiler/crates/kuna-base/src/xml.rs)
- [decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs](decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs)
- [decompiler/crates/kuna-decomp/phases.toml](decompiler/crates/kuna-decomp/phases.toml)
- [decompiler/crates/kuna-decomp/src/infra/architecture.rs](decompiler/crates/kuna-decomp/src/infra/architecture.rs)
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs](decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_option_dispatch.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_option_dispatch.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/options.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/options.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs](decompiler/crates/kuna-decomp/src/p2_lift/flow.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/mod.rs](decompiler/crates/kuna-decomp/src/p2_lift/mod.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/mod.rs](decompiler/crates/kuna-decomp/src/p4_calls/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/mod.rs](decompiler/crates/kuna-decomp/src/p9_emit/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs)
- [decompiler/crates/kuna-decomp/src/substrate/context.rs](decompiler/crates/kuna-decomp/src/substrate/context.rs)
- [decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs](decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs)
- [decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json](decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json)
- [docs/baseline-stages.json](docs/baseline-stages.json)
- [docs/history.md](docs/history.md)
- [docs/options.md](docs/options.md)
- [docs/spec/02-lift-and-flow.md](docs/spec/02-lift-and-flow.md)
- [docs/spec/03-ssa-and-simplification.md](docs/spec/03-ssa-and-simplification.md)
- [docs/spec/04-calls-and-prototypes.md](docs/spec/04-calls-and-prototypes.md)
- [docs/spec/09-emission.md](docs/spec/09-emission.md)
- [tests/stages/README.md](tests/stages/README.md)

</details>



This page provides a high-level overview of the per-function decompiler tier within `kuna-decomp`. This tier is responsible for transforming machine code into a higher-level representation, ultimately producing human-readable C or Rust code. It operates through a series of phases (P2-P9), each building upon the output of the previous one. This document introduces the core data structures, the action/rule framework that drives transformations, and a brief description of each phase. Detailed explanations for each topic are provided in their respective child pages.

## Substrate: Funcdata, Varnodes, Ops, Blocks

The decompiler operates on a rich intermediate representation (IR) built around several core data structures. At the heart of this is `Funcdata` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:64](), which encapsulates all information related to a single function being decompiled. Within `Funcdata`, the function's IR is composed of `Varnode`s (representing data locations), `PcodeOp`s (representing operations), and a `BlockGraph` (representing the control flow). These elements are managed by `VarnodeBank` and `PcodeOpBank` respectively. The `ContextDatabase` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:6](), stores global context information that influences decompilation.

For details, see [Substrate: Funcdata, Varnodes, Ops, Blocks](#4.1).

Sources:
- decompiler/crates/kuna-decomp/src/infra/architecture.rs

## Action and Rule Framework

The transformations within the decompiler pipeline are driven by an `Action` and `Rule` framework. `Action`s are larger, more complex operations that often orchestrate multiple `Rule`s. `Rule`s are smaller, atomic transformations applied to the IR. Both `Action`s and `Rule`s implement specific traits, allowing them to be processed by a universal action loop. The `ActionDatabase` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:6]() manages and schedules these transformations. The `decompile_drive` [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs]() orchestrates the entire decompilation process, scheduling phases and executing actions based on the `phases.toml` [decompiler/crates/kuna-decomp/phases.toml]() configuration.

For details, see [Action and Rule Framework](#4.2).

Sources:
- decompiler/crates/kuna-decomp/src/infra/architecture.rs
- decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs
- decompiler/crates/kuna-decomp/phases.toml

## P2: Lift and Flow Recovery

Phase 2 (P2) is responsible for lifting machine code into P-code, kuna's internal IR, and recovering the function's control flow. This involves generating `PcodeOp`s from machine instructions, identifying basic blocks, and constructing the `BlockGraph`. Key components in this phase include `FlowInfo` and `FlowEnvironment` [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs](), which manage control flow information. This phase also handles the detection and normalization of jump tables, switch guards, and tail-call jumps. Mapped flow boundaries are established to define the extent of the function's executable code.

For details, see [P2: Lift and Flow Recovery](#4.3).

Sources:
- decompiler/crates/kuna-decomp/src/p2_lift/flow.rs

## P3: SSA Construction and Simplification

Phase 3 (P3) focuses on constructing Static Single Assignment (SSA) form for the P-code and performing initial simplifications. The heritage SSA engine [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]() is employed to build the SSA graph. Various rule actions are applied to simplify the IR, including handling subflow and precision issues, managing store and alias guards, processing volatile loads, and applying float-specific rules. This phase aims to reduce the complexity of the IR and prepare it for further analysis.

For details, see [P3: SSA Construction and Simplification](#4.4).

Sources:
- decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs

## P4: Calls, Prototypes and ABIs

Phase 4 (P4) is dedicated to analyzing function calls, recovering function prototypes, and understanding Application Binary Interfaces (ABIs). This involves identifying call sites, analyzing their arguments and return values, and inferring `FuncProto` (function prototypes) or `fspec` (function specifications) [decompiler/crates/kuna-decomp/src/infra/architecture.rs:63](). Prototype recovery actions and model rules are applied to determine calling conventions, callee-saved registers, and parameter passing mechanisms. Special handling is provided for varargs, Rust ABIs, and typed-call ABIs.

For details, see [P4: Calls, Prototypes and ABIs](#4.5).

Sources:
- decompiler/crates/kuna-decomp/src/infra/architecture.rs

## P5: Type System and Inference

Phase 5 (P5) introduces and leverages kuna's type system. The `Datatype` and `TypeFactory` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:62]() models are used to represent various data types. Type inference is performed through `ActionInferTypes` propagation, which deduces types based on usage patterns and known facts. This phase also handles type qualifiers and incorporates float and value facts to refine type information.

For details, see [P5: Type System and Inference](#4.6).

Sources:
- decompiler/crates/kuna-decomp/src/infra/architecture.rs

## P6: Variables, Merge and Stack Layout

Phase 6 (P6) focuses on identifying and organizing variables, merging related data flows, and recovering the stack frame layout. `HighVariable`s are formed by merging related `Varnode`s. The `Cover` and `Merge` engine are central to this process, along with explicit and implied marking of variable usage. `ScopeLocal` and `varmap` are used for stack frame recovery, which includes alias checking and store reachability analysis to accurately map stack-based variables.

For details, see [P6: Variables, Merge and Stack Layout](#4.7).

## P7–P8: Regions and Structure Recovery

Phases 7 and 8 (P7-P8) are concerned with recovering the high-level control flow structure of the function. This involves forming `Region`s and structured blocks, which represent constructs like `if` statements, `loop`s, and `switch` statements. Stack guard handling is also performed in this phase. The goal is to transform the flat `BlockGraph` into a hierarchical structure that is more amenable to C-like output.

For details, see [P7–P8: Regions and Structure Recovery](#4.8).

## P9: Emission and Output Languages

Phase 9 (P9) is the final stage, responsible for emitting the decompiled code in a target language, primarily C or Rust. The `PrintC` token emitter [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs]() is used for C output, handling pretty printing, cast insertion, string management, and namespace resolution. This phase also dedupes declarations and supports a Rust output backend.

For details, see [P9: Emission and Output Languages](#4.9).

Sources:
- decompiler/crates/kuna-decomp/src/p9_emit/printc.rs

## Decompiler Pipeline Overview

The following diagram illustrates the high-level flow of data and control through the `kuna-decomp` pipeline, highlighting the main components and their interactions.

```mermaid
graph TD
    subgraph "kuna-decomp"
        A[P2: Lift & Flow Recovery] --> B[P3: SSA & Simplification]
        B --> C[P4: Calls, Prototypes & ABIs]
        C --> D[P5: Type System & Inference]
        D --> E[P6: Variables, Merge & Stack Layout]
        E --> F[P7-P8: Regions & Structure Recovery]
        F --> G[P9: Emission & Output]

        subgraph "Substrate"
            H[Funcdata]
            I[VarnodeBank]
            J[PcodeOpBank]
            K[BlockGraph]
            L[ContextDatabase]
        end

        subgraph "Framework"
            M[ActionDatabase]
            N[Rule Traits]
            O[decompile_drive]
            P[phases.toml]
        end

        A -- "P-code, Basic Blocks" --> H
        H -- "Varnodes, PcodeOps" --> I
        H -- "Varnodes, PcodeOps" --> J
        H -- "Control Flow Graph" --> K
        O -- "Schedules Phases" --> A
        O -- "Schedules Phases" --> B
        O -- "Schedules Phases" --> C
        O -- "Schedules Phases" --> D
        O -- "Schedules Phases" --> E
        O -- "Schedules Phases" --> F
        O -- "Schedules Phases" --> G
        P -- "Phase Configuration" --> O
        M -- "Provides Actions/Rules" --> A
        M -- "Provides Actions/Rules" --> B
        M -- "Provides Actions/Rules" --> C
        M -- "Provides Actions/Rules" --> D
        M -- "Provides Actions/Rules" --> E
        M -- "Provides Actions/Rules" --> F
        M -- "Provides Actions/Rules" --> G
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#eee,stroke:#666,stroke-width:1px
    style I fill:#eee,stroke:#666,stroke-width:1px
    style J fill:#eee,stroke:#666,stroke-width:1px
    style K fill:#eee,stroke:#666,stroke-width:1px
    style L fill:#eee,stroke:#666,stroke-width:1px
    style M fill:#ddd,stroke:#999,stroke-width:1px
    style N fill:#ddd,stroke:#999,stroke-width:1px
    style O fill:#ddd,stroke:#999,stroke-width:1px
    style P fill:#ddd,stroke:#999,stroke-width:1px
```
**Diagram: Decompiler Pipeline Flow**

Sources:
- decompiler/crates/kuna-decomp/src/infra/architecture.rs
- decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs
- decompiler/crates/kuna-decomp/phases.toml

## Phase-Action-Option Relationship

The following diagram illustrates how phases, action groups, and settable options are interconnected, drawing from `phases.toml` [decompiler/crates/kuna-decomp/phases.toml]() and `docs/options.md` [docs/options.md]().

```mermaid
graph TD
    subgraph "Decompiler Phases (P2-P9)"
        P2["P2: Lift & Flow Recovery"]
        P3["P3: SSA & Simplification"]
        P4["P4: Calls, Prototypes & ABIs"]
        P5["P5: Type System & Inference"]
        P6["P6: Variables, Merge & Stack Layout"]
        P7P8["P7-P8: Regions & Structure Recovery"]
        P9["P9: Emission & Output"]
    end

    subgraph "Action Groups (from phases.toml)"
        G_deadcontrolflow["deadcontrolflow (P2)"]
        G_switchnorm["switchnorm (P2)"]
        G_analysis["analysis (P3)"]
        G_canonicalcompare["canonicalcompare (P3)"]
        G_protorecovery["protorecovery (P4)"]
        G_siganalysis["siganalysis (P4)"]
        G_typerecovery["typerecovery (P5)"]
        G_deadcode["deadcode (P5)"]
        G_merge["merge (P6)"]
        G_localrecovery["localrecovery (P6)"]
        G_blockrecovery["blockrecovery (P7)"]
        G_casts["casts (P9)"]
        G_presentcompare["presentcompare (P9)"]
    end

    subgraph "Settable Options (from docs/options.md)"
        O_v850indirectbranch["v850indirectbranch (P2)"]
        O_compareform["compareform (P3)"]
        O_returnpair["returnpair (P4)"]
        O_splitdatatype["splitdatatype (P5)"]
        O_arraycoverwidth["arraycoverwidth (P9)"]
        O_arraynotation["arraynotation (P9)"]
        O_truthycond["truthycond (P9)"]
    end

    P2 --> G_deadcontrolflow
    P2 --> G_switchnorm
    P3 --> G_analysis
    P3 --> G_canonicalcompare
    P4 --> G_protorecovery
    P4 --> G_siganalysis
    P5 --> G_typerecovery
    P5 --> G_deadcode
    P6 --> G_merge
    P6 --> G_localrecovery
    P7P8 --> G_blockrecovery
    P9 --> G_casts
    P9 --> G_presentcompare

    G_switchnorm -- "Influenced by" --> O_v850indirectbranch
    G_canonicalcompare -- "Influenced by" --> O_compareform
    G_protorecovery -- "Influenced by" --> O_returnpair
    G_typerecovery -- "Influenced by" --> O_splitdatatype
    G_casts -- "Influenced by" --> O_arraycoverwidth
    G_presentcompare -- "Influenced by" --> O_compareform
    P9 -- "Influenced by" --> O_arraynotation
    P9 -- "Influenced by" --> O_truthycond

    style P2 fill:#fff,stroke:#333,stroke-width:2px
    style P3 fill:#fff,stroke:#333,stroke-width:2px
    style P4 fill:#fff,stroke:#333,stroke-width:2px
    style P5 fill:#fff,stroke:#333,stroke-width:2px
    style P6 fill:#fff,stroke:#333,stroke-width:2px
    style P7P8 fill:#fff,stroke:#333,stroke-width:2px
    style P9 fill:#fff,stroke:#333,stroke-width:2px

    style G_deadcontrolflow fill:#eee,stroke:#666,stroke-width:1px
    style G_switchnorm fill:#eee,stroke:#666,stroke-width:1px
    style G_analysis fill:#eee,stroke:#666,stroke-width:1px
    style G_canonicalcompare fill:#eee,stroke:#666,stroke-width:1px
    style G_protorecovery fill:#eee,stroke:#666,stroke-width:1px
    style G_siganalysis fill:#eee,stroke:#666,stroke-width:1px
    style G_typerecovery fill:#eee,stroke:#666,stroke-width:1px
    style G_deadcode fill:#eee,stroke:#666,stroke-width:1px
    style G_merge fill:#eee,stroke:#666,stroke-width:1px
    style G_localrecovery fill:#eee,stroke:#666,stroke-width:1px
    style G_blockrecovery fill:#eee,stroke:#666,stroke-width:1px
    style G_casts fill:#eee,stroke:#666,stroke-width:1px
    style G_presentcompare fill:#eee,stroke:#666,stroke-width:1px

    style O_v850indirectbranch fill:#ddd,stroke:#999,stroke-width:1px
    style O_compareform fill:#ddd,stroke:#999,stroke-width:1px
    style O_returnpair fill:#ddd,stroke:#999,stroke-width:1px
    style O_splitdatatype fill:#ddd,stroke:#999,stroke-width:1px
    style O_arraycoverwidth fill:#ddd,stroke:#999,stroke-width:1px
    style O_arraynotation fill:#ddd,stroke:#999,stroke-width:1px
    style O_truthycond fill:#ddd,stroke:#999,stroke-width:1px
```
**Diagram: Phase, Action Group, and Settable Option Relationships**

Sources:
- decompiler/crates/kuna-decomp/phases.toml
- docs/options.md
- decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json
- decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs
- decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs

---

# Page: Substrate: Funcdata, Varnodes, Ops, Blocks

# Substrate: Funcdata, Varnodes, Ops, Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/tests/fixtures/globalptrstores_x86_64.o](decompiler/crates/kuna-analysis/tests/fixtures/globalptrstores_x86_64.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/globalptrstores_x86_64.py](decompiler/crates/kuna-analysis/tests/fixtures/globalptrstores_x86_64.py)
- [decompiler/crates/kuna-cli/tests/fixtures/float_unordered_compare.c](decompiler/crates/kuna-cli/tests/fixtures/float_unordered_compare.c)
- [decompiler/crates/kuna-cli/tests/fixtures/float_unordered_compare_driver.c](decompiler/crates/kuna-cli/tests/fixtures/float_unordered_compare_driver.c)
- [decompiler/crates/kuna-cli/tests/fixtures/sse_minss_driver.c](decompiler/crates/kuna-cli/tests/fixtures/sse_minss_driver.c)
- [decompiler/crates/kuna-cli/tests/fixtures/sse_minss_x86_64.S](decompiler/crates/kuna-cli/tests/fixtures/sse_minss_x86_64.S)
- [decompiler/crates/kuna-cli/tests/float_unordered_compare.rs](decompiler/crates/kuna-cli/tests/float_unordered_compare.rs)
- [decompiler/crates/kuna-cli/tests/sse_minss_cli.rs](decompiler/crates/kuna-cli/tests/sse_minss_cli.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_floatnegation.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_floatnegation.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_pointeestorekeep.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_pointeestorekeep.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5/tests.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5/tests.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_7.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_7.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/kuna_paramcopyhoist.rs](decompiler/crates/kuna-decomp/src/p6_variables/kuna_paramcopyhoist.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_dedupvardecls.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_dedupvardecls.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_dedupvardecls/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_dedupvardecls/tests.rs)
- [decompiler/crates/kuna-decomp/src/substrate/block.rs](decompiler/crates/kuna-decomp/src/substrate/block.rs)
- [decompiler/crates/kuna-decomp/src/substrate/block/tests.rs](decompiler/crates/kuna-decomp/src/substrate/block/tests.rs)
- [decompiler/crates/kuna-decomp/src/substrate/context_tests.rs](decompiler/crates/kuna-decomp/src/substrate/context_tests.rs)
- [decompiler/crates/kuna-decomp/src/substrate/funcdata_block.rs](decompiler/crates/kuna-decomp/src/substrate/funcdata_block.rs)
- [decompiler/crates/kuna-decomp/src/substrate/funcdata_varnode.rs](decompiler/crates/kuna-decomp/src/substrate/funcdata_varnode.rs)
- [decompiler/crates/kuna-decomp/src/substrate/op.rs](decompiler/crates/kuna-decomp/src/substrate/op.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w10_global_persist_adversarial.rs](decompiler/crates/kuna-decomp/tests/verify_w10_global_persist_adversarial.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w10_symbol_consolidate.rs](decompiler/crates/kuna-decomp/tests/verify_w10_symbol_consolidate.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w10_symbol_consolidate_adversarial.rs](decompiler/crates/kuna-decomp/tests/verify_w10_symbol_consolidate_adversarial.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w10_symbol_consolidate_verifier2.rs](decompiler/crates/kuna-decomp/tests/verify_w10_symbol_consolidate_verifier2.rs)
- [decompiler/crates/kuna-num/src/opcodes.rs](decompiler/crates/kuna-num/src/opcodes.rs)

</details>



This page details the core Intermediate Representation (IR) containers and banks within the `kuna-decomp` crate, which form the substrate for the decompiler pipeline. It covers `Funcdata`, `VarnodeBank`, `PcodeOpBank`, `BlockGraph`, the context database, and opcodes. These components are fundamental to representing and manipulating the P-code IR of a function during decompilation.

## Funcdata: The Function's Data Container

The `Funcdata` struct is the central container for all data related to a single function being decompiled. It aggregates and manages the various banks and graphs that represent the function's P-code IR, its control flow, and associated metadata. It acts as the primary interface for accessing and manipulating the function's state throughout the decompilation process.

`Funcdata` is responsible for:
*   Owning and providing access to the `VarnodeBank` and `PcodeOpBank`.
*   Managing the `BlockGraph` for both basic blocks (`bblocks`) and structured blocks (`sblocks`).
*   Handling function prototypes (`FuncProto`) and local scopes (`ScopeLocal`).
*   Maintaining various flags and settings relevant to the function's decompilation.

Many operations on the IR are mediated through `Funcdata` methods, ensuring consistency and proper interaction between different IR components. For example, creating new P-code operations or varnodes, or modifying the control flow graph, are typically done via `Funcdata` methods.

Sources:
*   [decompiler/crates/kuna-decomp/src/substrate/funcdata_block.rs:1-10]()
*   [decompiler/crates/kuna-decomp/src/substrate/funcdata_varnode.rs:1-5]()

## Varnodes and the VarnodeBank

A `Varnode` represents a piece of data within the P-code IR. This can be a register, a memory location, or a constant value. Each `Varnode` has an address, a size, and a type.

The `VarnodeBank` is the per-function container for all `Varnode` instances. It uses a generational arena (`slotmap`) to store `Varnode`s, identified by `VarnodeId` keys. This design allows for efficient allocation, deallocation, and lookup of `Varnode`s while maintaining stable identifiers even as the IR is transformed.

Key aspects of `Varnode` and `VarnodeBank`:
*   **Creation and Management**: `Varnode`s are created via `Funcdata` methods, which in turn interact with the `VarnodeBank`. For example, `Funcdata::new_constant` [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5/tests.rs:117]() creates a new constant `Varnode`.
*   **Properties**: `Varnode`s store properties like their offset, size, and whether they are a constant or written by an operation (`is_constant`, `get_offset`, `get_size`, `is_written`) [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_7.rs:107-125]().
*   **Definition and Uses**: Each `Varnode` can have a defining `PcodeOp` (`get_def`) and a list of `PcodeOp`s that use it (`descend_iter`) [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_7.rs:131-147](). This forms the dataflow graph.
*   **High-Level Variables**: When HighVariables are enabled, `Funcdata::assign_high` [decompiler/crates/kuna-decomp/src/substrate/funcdata_varnode.rs:105-118]() ensures that a `Varnode` is associated with a `HighVariable`, which represents a higher-level program variable.

```mermaid
classDiagram
    direction LR
    class Funcdata {
        +VarnodeBank vbank
        +PcodeOpBank obank
        +BlockGraph bblocks
        +BlockGraph sblocks
        +FuncProto func_proto
        +ScopeLocal scope_local
        +assign_high(VarnodeId)
        +new_constant(size, value)
        +link_proto_params()
    }
    class VarnodeBank {
        +create(size, address, datatype)
        +get(VarnodeId)
        +set_def(VarnodeId, DefOpInfo)
        +set_input(VarnodeId, Fn)
    }
    class Varnode {
        +Address address
        +int4 size
        +Rc<Datatype> datatype
        +Option<OpId> def
        +Vec<OpId> uses
        +is_constant()
        +get_offset()
        +get_size()
        +is_written()
        +get_def()
        +descend_iter()
    }
    class DefOpInfo {
        +OpId id
        +SeqNum seqnum
    }

    Funcdata "1" *-- "1" VarnodeBank : owns
    VarnodeBank "1" *-- "*" Varnode : contains
    Varnode "1" --> "0..1" DefOpInfo : defined by
    DefOpInfo "1" --> "1" PcodeOp : refers to
    Varnode "1" --> "0..*" PcodeOp : used by
```
**Diagram: `Funcdata`, `VarnodeBank`, and `Varnode` Relationships**

Sources:
*   [decompiler/crates/kuna-decomp/src/substrate/funcdata_varnode.rs:1-20]()
*   [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5/tests.rs:117]()
*   [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_7.rs:107-147]()

## PcodeOps and the PcodeOpBank

`PcodeOp`s are the fundamental operations in the P-code IR. Each `PcodeOp` represents a single, atomic computation, such as an addition, a memory load, or a conditional branch. They have an opcode, an optional output `Varnode`, and a list of input `Varnode`s.

The `PcodeOpBank` is the per-function container for all `PcodeOp` instances. Similar to `VarnodeBank`, it uses a generational arena (`slotmap`) for storage, with `OpId` keys. It also maintains a `BTreeMap` (`optree`) to store `PcodeOp`s ordered by their `SeqNum`, which is crucial for iteration and ordering-dependent analyses.

Key aspects of `PcodeOp` and `PcodeOpBank`:
*   **Structure**: A `PcodeOp` contains its `OpCode`, an optional output `VarnodeId`, and a vector of input `VarnodeId`s (`inrefs`) [decompiler/crates/kuna-decomp/src/substrate/op.rs:26]().
*   **Ordering**: `PcodeOp`s are ordered by `SeqNum`, which includes an address and a unique counter (`uniqid`) to ensure a total ordering. This ordering is maintained by the `optree` in `PcodeOpBank` [decompiler/crates/kuna-decomp/src/substrate/op.rs:30-34]().
*   **Flags**: `PcodeOp`s have various flags (`pcodeop_flags`) indicating their properties, such as `startbasic`, `branch`, `call`, `returns`, `nocollapse`, `dead`, `marker`, `booloutput`, etc. [decompiler/crates/kuna-decomp/src/substrate/op.rs:68-141]().
*   **Manipulation**: `PcodeOpBank` provides methods for changing opcodes (`change_opcode`) [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5/tests.rs:95](), setting inputs (`op_set_input`) [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5/tests.rs:153](), and managing the intrusive lists that link `PcodeOp`s within basic blocks and globally [decompiler/crates/kuna-decomp/src/substrate/op.rs:16-22]().

```mermaid
classDiagram
    direction LR
    class Funcdata {
        +PcodeOpBank obank
        +op_set_input(OpId, VarnodeId, int4)
        +new_op(inputs, address)
        +op_set_opcode(OpId, TypeOp)
    }
    class PcodeOpBank {
        +get(OpId)
        +get_mut(OpId)
        +change_opcode(OpId, TypeOp)
        +iter_at(Address)
        +first_op_at_or_after(Address)
        +last_op_all()
        +op_before(OpId)
    }
    class PcodeOp {
        +OpCode opcode
        +Option<VarnodeId> output
        +Vec<Option<VarnodeId>> inrefs
        +SeqNum seq_num
        +uint4 flags
        +get_addr()
        +code()
        +get_in(int4)
        +get_out()
        +num_input()
        +get_slot(VarnodeId)
        +is_bool_output()
        +is_boolean_flip()
        +is_call()
        +is_dead()
    }
    class TypeOp {
        +OpCode opcode
        +uint4 flags
        +String name
    }

    Funcdata "1" *-- "1" PcodeOpBank : owns
    PcodeOpBank "1" *-- "*" PcodeOp : contains
    PcodeOp "1" --> "1" TypeOp : has type
    PcodeOp "1" --> "0..1" Varnode : produces
    PcodeOp "1" --> "0..*" Varnode : consumes
```
**Diagram: `Funcdata`, `PcodeOpBank`, and `PcodeOp` Relationships**

Sources:
*   [decompiler/crates/kuna-decomp/src/substrate/op.rs:1-54]()
*   [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5/tests.rs:95]()
*   [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5/tests.rs:153]()
*   [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_7.rs:83-155]()

## BlockGraph: Control Flow Representation

The `BlockGraph` represents the control flow of a function. It is a graph composed of `FlowBlock` nodes, where each `FlowBlock` can be a basic block, a structured block (like an `if` or `loop`), or a graph node itself. `Funcdata` maintains two `BlockGraph`s: `bblocks` for basic blocks and `sblocks` for structured blocks.

Key aspects of `FlowBlock` and `BlockGraph`:
*   **Arena-based Storage**: `FlowBlock`s are stored in a `BlockArena` (a `slotmap`), with `BlockId` keys. This allows for efficient management of block objects [decompiler/crates/kuna-decomp/src/substrate/block.rs:11-16]().
*   **Block Kinds**: `FlowBlock` uses a `BlockKind` enum to represent different types of blocks, such as `Basic`, `Graph`, `Copy`, `Goto`, `Condition`, `If`, `WhileDo`, etc. [decompiler/crates/kuna-decomp/src/substrate/block.rs:117-129]().
*   **Edges**: Blocks are connected by `BlockEdge`s, which store the target `BlockId` and a `reverse_index` to maintain consistency between in-edges and out-edges [decompiler/crates/kuna-decomp/src/substrate/block.rs:16-26]().
*   **Edge Manipulation**: `BlockGraph` provides methods for adding, removing, swapping, and switching edges (`add_edge`, `remove_edge`, `swap_edges`, `switch_edge`) [decompiler/crates/kuna-decomp/src/substrate/block/tests.rs:90-146](). These methods ensure that the in-edge/out-edge mirror invariant is maintained [decompiler/crates/kuna-decomp/src/substrate/block/tests.rs:61-81]().
*   **Control Flow Analysis**: `BlockGraph` includes algorithms for dominator tree computation (`calc_dominators`) and spanning tree analysis (`find_spanning_tree`) [decompiler/crates/kuna-decomp/src/substrate/block.rs:3-5]().

```mermaid
classDiagram
    direction LR
    class Funcdata {
        +BlockGraph bblocks
        +BlockGraph sblocks
        +clear_blocks()
    }
    class BlockGraph {
        +BlockArena arena
        +Option<BlockId> root
        +add_edge(BlockId, BlockId)
        +remove_edge(BlockId, BlockId)
        +swap_edges(BlockId)
        +switch_edge(BlockId, BlockId, BlockId)
        +find_spanning_tree(BlockId, Vec, Vec)
    }
    class BlockArena {
        // slotmap for FlowBlock
    }
    class FlowBlock {
        +BlockKind kind
        +Vec<BlockEdge> intothis
        +Vec<BlockEdge> outofthis
        +get_list()
        +size_out()
        +get_out(int4)
        +size_in()
        +get_in(int4)
        +get_flip_path()
        +is_loop_out(int4)
        +is_loop_in(int4)
    }
    class BlockEdge {
        +Option<BlockId> point
        +uint4 reverse_index
    }
    enum BlockKind {
        Basic
        Graph
        Copy
        Goto
        Condition
        If
        WhileDo
        // ... other block types
    }

    Funcdata "1" *-- "2" BlockGraph : owns (bblocks, sblocks)
    BlockGraph "1" *-- "1" BlockArena : contains
    BlockArena "1" *-- "*" FlowBlock : stores
    FlowBlock "1" *-- "1" BlockKind : has type
    FlowBlock "1" *-- "*" BlockEdge : has incoming edges
    FlowBlock "1" *-- "*" BlockEdge : has outgoing edges
    BlockEdge "1" --> "1" FlowBlock : points to
```
**Diagram: `Funcdata`, `BlockGraph`, and `FlowBlock` Relationships**

Sources:
*   [decompiler/crates/kuna-decomp/src/substrate/block.rs:1-43]()
*   [decompiler/crates/kuna-decomp/src/substrate/block.rs:117-129]()
*   [decompiler/crates/kuna-decomp/src/substrate/block/tests.rs:90-146]()
*   [decompiler/crates/kuna-decomp/src/substrate/block/tests.rs:61-81]()

## Context Database and Opcodes

The context database, represented by `ArchContext` (or `glb` in Ghidra's C++), holds global information relevant to the architecture, such as address spaces, float formats, and the `TypeOp` table. This global context is accessible to `Funcdata` and its components.

`OpCode`s are enumerations representing the various P-code operations (e.g., `CPUI_INT_ADD`, `CPUI_LOAD`, `CPUI_BRANCH`). Each `OpCode` is associated with a `TypeOp` object, which provides metadata about the operation, including its flags (e.g., `booloutput`, `commutative`) and its name. The `TypeOp` table is a crucial part of the context database, allowing the decompiler to understand the semantics of each P-code operation.

The `typeop_for` function [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_7.rs:73-75]() (and `type_op_lookup` [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5.rs:74-76]()) resolves an `OpCode` to its corresponding `TypeOp` object, which is then used to set the properties of a `PcodeOp`.

Sources:
*   [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_7.rs:61-75]()
*   [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5.rs:62-76]()
*   [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5/tests.rs:68-90]()
*   [decompiler/crates/kuna-num/src/opcodes.rs]()

## Data Flow and Key Functions/Classes

The interaction between these core components is central to the decompilation process.

1.  **Initialization**: When a function is selected for decompilation, a `Funcdata` instance is created, initialized with the global `ArchContext` and the function's entry address. This involves setting up empty `VarnodeBank`, `PcodeOpBank`, and `BlockGraph` instances.
2.  **P-code Lifting (P2)**: The initial P-code is generated and stored in the `PcodeOpBank`. As `PcodeOp`s are created, their input and output `Varnode`s are also created and managed by the `VarnodeBank`. The `SeqNum` of each `PcodeOp` ensures proper ordering.
3.  **Control Flow Recovery (P2)**: Basic blocks (`FlowBlock`s of `BlockKind::Basic`) are identified, and the `bblocks` `BlockGraph` is constructed, representing the raw control flow.
4.  **Dataflow Analysis (P3)**: Rules and actions operate on the `PcodeOp`s and `Varnode`s, often modifying the IR. For example, `RuleBoolNegate` [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5.rs:88-149]() modifies `PcodeOp`s by changing their opcode and inputs. These rules access `Varnode` properties (`is_constant`, `get_offset`, `get_size`) and `PcodeOp` properties (`code`, `get_in`, `get_out`) through `Funcdata`'s bank accessors [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_7.rs:83-155]().
5.  **Structuring (P7-P8)**: The `sblocks` `BlockGraph` is built by transforming the basic block graph into a hierarchical structure of `if`, `loop`, and `switch` blocks. This involves extensive use of `BlockGraph`'s edge manipulation and control flow analysis algorithms.
6.  **Variable Recovery (P6)**: `HighVariable`s are assigned to `Varnode`s, and local scopes (`ScopeLocal`) are populated with symbols, often linked to function parameters via `Funcdata::link_proto_params` [decompiler/crates/kuna-decomp/src/substrate/funcdata_varnode.rs:53-103]().
7.  **Emission (P9)**: Finally, the structured IR is traversed, and the `PcodeOp`s, `Varnode`s, and `FlowBlock`s are used to generate high-level code in the target language (e.g., C).

The `Funcdata` object acts as the central orchestrator, providing a consistent view and modification interface to all these underlying IR components.

Sources:
*   [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_5.rs:88-149]()
*   [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_7.rs:83-155]()
*   [decompiler/crates/kuna-decomp/src/substrate/funcdata_varnode.rs:53-103]()

---

# Page: Action and Rule Framework

# Action and Rule Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-decomp/src/infra/action.rs](decompiler/crates/kuna-decomp/src/infra/action.rs)
- [decompiler/crates/kuna-decomp/src/infra/universalaction.rs](decompiler/crates/kuna-decomp/src/infra/universalaction.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/database.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/database.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w8_fw_universalaction.rs](decompiler/crates/kuna-decomp/tests/verify_w8_fw_universalaction.rs)
- [docs/features/decompiling-3396-byte-main/pr_body.md](docs/features/decompiling-3396-byte-main/pr_body.md)
- [docs/features/decompiling-3396-byte-main/record.json](docs/features/decompiling-3396-byte-main/record.json)
- [docs/re-needs/analysis-generated-function-name.md](docs/re-needs/analysis-generated-function-name.md)
- [docs/re-needs/argument-recovery-knobs-still.md](docs/re-needs/argument-recovery-knobs-still.md)
- [docs/re-needs/c-string-objects-become.md](docs/re-needs/c-string-objects-become.md)
- [docs/re-needs/cli-mode-read-raw.md](docs/re-needs/cli-mode-read-raw.md)
- [docs/re-needs/cold-load-xref-lookup.md](docs/re-needs/cold-load-xref-lookup.md)
- [docs/re-needs/decompiling-3396-byte-main.md](docs/re-needs/decompiling-3396-byte-main.md)
- [docs/re-needs/direct-address-keyboard-handler.md](docs/re-needs/direct-address-keyboard-handler.md)
- [docs/re-needs/disassembling-non-executable-rdata.md](docs/re-needs/disassembling-non-executable-rdata.md)
- [docs/re-needs/getprocaddress-result-discarded.md](docs/re-needs/getprocaddress-result-discarded.md)
- [docs/re-needs/index.json](docs/re-needs/index.json)
- [docs/re-needs/keyboard-callback-uses-undefined.md](docs/re-needs/keyboard-callback-uses-undefined.md)
- [docs/re-needs/mach-o-entry-function.md](docs/re-needs/mach-o-entry-function.md)
- [docs/re-needs/ppc64-localentry-splits-function.md](docs/re-needs/ppc64-localentry-splits-function.md)
- [docs/re-needs/simd-constant-string-initializer.md](docs/re-needs/simd-constant-string-initializer.md)
- [docs/re-needs/strings-json-fails-report.md](docs/re-needs/strings-json-fails-report.md)
- [docs/re-needs/xrefs-unify-pe-import.md](docs/re-needs/xrefs-unify-pe-import.md)

</details>



The decompiler pipeline in Kuna is driven by a sophisticated Action and Rule framework. This framework orchestrates the various analysis and transformation steps (phases P2-P9) required to convert P-code into high-level pseudocode. It defines how individual actions and rules are structured, how they interact, and how they are scheduled to execute. This page details the core components of this framework, including the Action/Rule traits, the universal action loop, the action database, the `decompile_drive` orchestration, and phase scheduling.

## Action and Rule Traits

The fundamental building blocks of the decompiler pipeline are `Action` and `Rule` objects. These are defined by traits that specify their behavior and interface.

*   **`Action` Trait**: An `Action` represents a single, self-contained step in the decompilation process. Actions can be simple operations or complex orchestrators that contain other actions or rules. Key methods for an `Action` include `apply`, which executes the action's logic, and `get_name`/`get_group`, which provide metadata for scheduling and filtering [decompiler/crates/kuna-decomp/src/infra/action.rs:100-101](). Actions can also be `ActionGroup`s, `ActionPool`s, or `ActionRestartGroup`s, which organize and control the execution of child actions or rules [decompiler/crates/kuna-decomp/src/infra/action.rs:428-753]().

*   **`Rule` Trait**: A `Rule` represents a specific transformation or simplification that can be applied to P-code operations. Rules are typically contained within `ActionPool`s and are applied iteratively until no more changes can be made or a certain condition is met. The `Rule` trait defines methods like `apply`, which attempts to transform a `PcodeOp`, and `get_name`/`get_group` for identification [decompiler/crates/kuna-decomp/src/infra/action.rs:100-101]().

The `RuleState` struct tracks the state of a rule, including its group, flags, and name [decompiler/crates/kuna-decomp/src/infra/action.rs:200-205]().

Sources:
*   [decompiler/crates/kuna-decomp/src/infra/action.rs:100-101]()
*   [decompiler/crates/kuna-decomp/src/infra/action.rs:200-205]()
*   [decompiler/crates/kuna-decomp/src/infra/action.rs:428-753]()

## Universal Action Loop

The decompiler's core execution model is the "universal action loop." This loop iteratively applies actions and rules to the `Funcdata` (the intermediate representation of a function) until a stable state is reached or a maximum iteration count is exceeded. The `ActionRestartGroup` is a key component in implementing this loop, allowing a group of actions to be re-executed multiple times [decompiler/crates/kuna-decomp/src/infra/action.rs:753-757]().

The `universal_sched` function constructs the entire declarative schedule of actions and rules [decompiler/crates/kuna-decomp/src/infra/universalaction.rs:390-390](). This schedule is then materialized into concrete `Action` objects that are executed by the decompiler engine.

### Diagram: Action and Rule Framework Overview

```mermaid
graph TD
    subgraph "Decompiler Pipeline (P2-P9)"
        A[Funcdata (IR)] --> B{Universal Action Loop};
        B --> C[Action Database];
        C --> D[SchedNode (Declarative Schedule)];
        D -- Materialize --> E[Action Tree (Concrete Actions)];
        E --> B;
        B -- Applies --> F[Action Trait];
        F -- Contains/Orchestrates --> G[Rule Trait];
        G -- Transforms --> A;
    end

    subgraph "Action Database Components"
        D -- "SchedNode::materialize()" --> E_ActionCtor[ActionCtor];
        D -- "SchedNode::materialize()" --> E_RuleRow[RuleRow];
        E_ActionCtor --> F_Action[Action];
        E_RuleRow --> G_Rule[Rule];
    end

    subgraph "Scheduling and Filtering"
        H[ActionListFilter] --> D;
        D -- "SchedNode::survives()" --> H;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style E_ActionCtor fill:#ace,stroke:#333,stroke-width:2px
    style E_RuleRow fill:#ace,stroke:#333,stroke-width:2px
    style F_Action fill:#ace,stroke:#333,stroke-width:2px
    style G_Rule fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
*   [decompiler/crates/kuna-decomp/src/infra/action.rs:753-757]()
*   [decompiler/crates/kuna-decomp/src/infra/universalaction.rs:390-390]()

## Action Database and Declarative Schedule

The `ActionDatabase` is responsible for managing and providing access to the various `Action` and `Rule` objects. It holds the declarative schedule of passes, which is then materialized into executable actions.

The declarative schedule is represented by `SchedNode` enum [decompiler/crates/kuna-decomp/src/infra/universalaction.rs:61-73](). This enum can be:
*   `SchedNode::Action`: A leaf action, constructed by its own module's constructor.
*   `SchedNode::Pool`: An `ActionPool` containing a list of `RuleRow`s.
*   `SchedNode::Group`: An `ActionGroup` containing an ordered list of child `SchedNode`s.
*   `SchedNode::RestartGroup`: An `ActionRestartGroup` with a restart bound and child `SchedNode`s.

The `SchedNode::materialize` method converts this declarative structure into concrete `Box<dyn Action>` instances [decompiler/crates/kuna-decomp/src/infra/universalaction.rs:78-102](). This allows for flexible configuration and filtering of the decompiler pipeline.

The `ActionListFilter` is used to select which groups of actions and rules are included in a particular decompilation run. This enables different decompilation strategies or debugging specific phases [decompiler/crates/kuna-decomp/src/infra/universalaction.rs:111-119](). For example, the `firstpass` expectation in tests only includes the "base" group [decompiler/crates/kuna-decomp/tests/verify_w8_fw_universalaction.rs:35-35]().

Sources:
*   [decompiler/crates/kuna-decomp/src/infra/universalaction.rs:61-73]()
*   [decompiler/crates/kuna-decomp/src/infra/universalaction.rs:78-102]()
*   [decompiler/crates/kuna-decomp/src/infra/universalaction.rs:111-119]()
*   [decompiler/crates/kuna-decomp/tests/verify_w8_fw_universalaction.rs:35-35]()

## `decompile_drive` Orchestration

The `decompile_drive` function is the central orchestrator for the decompilation process of a single function. It takes a `Funcdata` object and an `ActionDatabase` and applies the configured actions and rules. This function manages the overall flow, including the iterative application of rules within pools and the execution of action groups.

The `decompile_drive` function is responsible for:
1.  Initializing the `Funcdata` for decompilation.
2.  Setting up the initial state for the action database.
3.  Executing the main `Action` tree, which typically includes `ActionRestartGroup`s for iterative passes.
4.  Handling any post-processing or cleanup after the main loop.

Performance considerations are critical in `decompile_drive`. For instance, issues like the "decompiling-3396-byte-main" need highlight how inefficiencies in the action loop, such as quadratic scaling in op generation, can severely impact performance [docs/re-needs/decompiling-3396-byte-main.md:107-115](). Optimizations, such as making op generation O(1), significantly reduce decompilation time [docs/re-needs/decompiling-3396-byte-main.md:115-116]().

Sources:
*   [docs/re-needs/decompiling-3396-byte-main.md:107-115]()
*   [docs/re-needs/decompiling-3396-byte-main.md:115-116]()

## Phase Scheduling

The decompiler pipeline is organized into distinct phases (P2-P9), each with a specific set of goals and corresponding actions/rules. The `phases.toml` file (not provided in the snippets, but referenced in `docs/re-needs/decompiling-3396-byte-main.md:17` and `decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs`) likely defines the ordering and configuration of these phases.

Each phase typically corresponds to a major `ActionGroup` or `ActionRestartGroup` in the universal schedule. For example, P3 (SSA Construction and Simplification) involves rules like `heritage` [decompiler/crates/kuna-decomp/tests/verify_w8_fw_universalaction.rs:62](), while P6 (Variables, Merge and Stack Layout) involves `merge` actions.

The `UNPORTED_ALLOWLIST` in `universalaction.rs` tracks upstream passes that are not yet implemented in Kuna, ensuring that the schedule remains consistent with Ghidra's while development progresses [decompiler/crates/kuna-decomp/src/infra/universalaction.rs:37-37]().

### Diagram: `decompile_drive` and Phase Scheduling

```mermaid
graph TD
    A[Start Decompilation (decompile_drive)] --> B{Initialize Funcdata};
    B --> C{Load Action Schedule (universal_sched)};
    C --> D{Materialize Actions (SchedNode::materialize)};
    D --> E[Execute P2: Lift and Flow Recovery];
    E --> F[Execute P3: SSA Construction and Simplification];
    F --> G[Execute P4: Calls, Prototypes and ABIs];
    G --> H[Execute P5: Type System and Inference];
    H --> I[Execute P6: Variables, Merge and Stack Layout];
    I --> J[Execute P7-P8: Regions and Structure Recovery];
    J --> K[Execute P9: Emission and Output Languages];
    K --> L[End Decompilation];

    subgraph "P3: SSA Construction and Simplification"
        F_1[ActionPool "heritage"] --> F_2[Rule "heritage"];
        F_2 --> F_3[Funcdata];
    end

    subgraph "P6: Variables, Merge and Stack Layout"
        I_1[ActionPool "merge"] --> I_2[Rule "merge"];
        I_2 --> I_3[Funcdata];
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style F_1 fill:#ace,stroke:#333,stroke-width:2px
    style F_2 fill:#ace,stroke:#333,stroke-width:2px
    style F_3 fill:#ace,stroke:#333,stroke-width:2px
    style I_1 fill:#ace,stroke:#333,stroke-width:2px
    style I_2 fill:#ace,stroke:#333,stroke-width:2px
    style I_3 fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
*   [decompiler/crates/kuna-decomp/src/infra/universalaction.rs:37-37]()
*   [decompiler/crates/kuna-decomp/tests/verify_w8_fw_universalaction.rs:62]()
*   [docs/re-needs/decompiling-3396-byte-main.md:17]()

---

# Page: P2: Lift and Flow Recovery

# P2: Lift and Flow Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-cli/tests/arm_conditional_switch.rs](decompiler/crates/kuna-cli/tests/arm_conditional_switch.rs)
- [decompiler/crates/kuna-cli/tests/compact_switch_cli.rs](decompiler/crates/kuna-cli/tests/compact_switch_cli.rs)
- [decompiler/crates/kuna-cli/tests/fixtures/arm_conditional_switch.S](decompiler/crates/kuna-cli/tests/fixtures/arm_conditional_switch.S)
- [decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs](decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs)
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs](decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs](decompiler/crates/kuna-decomp/src/p2_lift/flow.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/jumptable.rs](decompiler/crates/kuna-decomp/src/p2_lift/jumptable.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/jumptable/tests.rs](decompiler/crates/kuna-decomp/src/p2_lift/jumptable/tests.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_sparcstructret.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_sparcstructret.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_sparcstructret/tests.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_sparcstructret/tests.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_switchguardrange.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_switchguardrange.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/mod.rs](decompiler/crates/kuna-decomp/src/p2_lift/mod.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/mod.rs](decompiler/crates/kuna-decomp/src/p9_emit/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w3_kuna_flow_pack.rs](decompiler/crates/kuna-decomp/tests/verify_w3_kuna_flow_pack.rs)
- [docs/spec/02-lift-and-flow.md](docs/spec/02-lift-and-flow.md)
- [docs/spec/03-ssa-and-simplification.md](docs/spec/03-ssa-and-simplification.md)
- [docs/spec/09-emission.md](docs/spec/09-emission.md)
- [tests/stages/README.md](tests/stages/README.md)
- [tests/stages/kuna-sparc-structret-marker.xml](tests/stages/kuna-sparc-structret-marker.xml)
- [tests/stages/kuna-switchguardreload.xml](tests/stages/kuna-switchguardreload.xml)

</details>



This page details Phase 2 (P2) of the decompiler pipeline, focusing on the initial lifting of machine code into P-code, the recovery of control flow, and the construction of basic blocks. This phase is crucial for transforming raw instruction bytes into a structured intermediate representation suitable for further analysis.

## Purpose and Scope

P2 is responsible for generating P-code operations for every reachable instruction within a function, organizing these operations into basic blocks, and identifying control flow structures such as jump tables and tail-call jumps. It establishes the foundational control flow graph (CFG) that subsequent phases will refine and structure. Key components include `FlowInfo` for managing the flow-following process, `FlowEnvironment` for abstracting architecture-specific details, and mechanisms for handling complex control flow like jump tables and mapped flow boundaries.

Sources:
- [docs/spec/02-lift-and-flow.md:1-11]()

## P-code Generation and Flow Following

The core of P2 is the process of following control flow and generating P-code. This is managed by the `FlowInfo` struct [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:1-2]() and orchestrated by `decompile_drive.rs (follow_flow_on_fd)` [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:11-13]().

The process operates in two main phases:
1.  **P-code Generation**: `FlowInfo::generate_ops` [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:8-9]() produces raw P-code operations for each instruction. These operations are initially placed into the `PcodeOpBank`'s *dead list*.
2.  **Block Generation**: `FlowInfo::generate_blocks` [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:10-11]() then organizes these raw operations into `PcodeBlockBasic`s and establishes the directed control-flow edges.

The flow-following mechanism uses a worklist approach:
-   An address is popped from a fall-through stack.
-   One instruction is decoded using the SLEIGH translator (`FlowInfo::process_instruction`) [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:80-81]().
-   The instruction's address and its first P-code op sequence number are recorded in a `visited` map.
-   The control flow of the emitted P-code operations is classified (`FlowInfo::xref_control_flow`) [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:80-81]().
-   Fall-through successors and branch targets are pushed onto the worklist (`FlowInfo::new_address`) [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:80-81]().

`RETURN` and `BRANCH` operations terminate fall-through, while `CALL` and `CALLIND` are treated as fall-through operations. `BRANCHIND` operations are parked for later jump table recovery.

### FlowEnvironment

The `FlowInfo` interacts with the underlying architecture through the `FlowEnvironment` trait [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:33-34](). The concrete implementation is `ArchFlowEnv` [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:27-28](), which provides access to:
-   The SLEIGH `Translate` engine for instruction decoding (`translate`) [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:64-66]().
-   The `TypeOp` table for resolving P-code opcode properties (`resolve_typeop`) [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:90-92]().
-   Context database for ARM decode mode handling (`arm_decode_mode`, `preserve_arm_decode_mode`) [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:67-89]().
-   Querying for mapped code bytes (`code_bytes_mapped`) [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:93-104]().
-   Querying for function names and no-return properties (`query_call`, `query_call_no_return`) [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:105-128]().
-   Flow boundary options (`funcbound_flow_enabled`, `funcbound_entry_is_unconditional_return`) [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:130-141]().

```mermaid
graph TD
    A[Start Function Decompilation] --> B{Funcdata::followFlow};
    B --> C[FlowInfo::new];
    C --> D[ArchFlowEnv::new];
    D --> E[FlowInfo::generate_ops];
    E --> F{Loop: Process Instructions};
    F --> G[FlowInfo::process_instruction];
    G --> H[ArchFlowEnv::translate];
    H --> I[SLEIGH Translate Instruction to P-code];
    I --> J[PcodeOpBank::add_op_to_dead_list];
    J --> K[FlowInfo::xref_control_flow];
    K --> L{Control Flow Type?};
    L -- RETURN/BRANCH --> M[End Fall-through];
    L -- CALL/CALLIND --> N[Continue Fall-through];
    L -- BRANCHIND --> O[Add to tablelist for JumpTable recovery];
    K --> P[FlowInfo::new_address];
    P --> F;
    F -- Loop Ends --> Q[FlowInfo::generate_blocks];
    Q --> R[Organize P-code into Basic Blocks];
    R --> S[Wire Control-Flow Edges];
    S --> T[JumpTable::switch_over];
    T --> U[Compute Dominator Tree];
    U --> V[End P2];

    subgraph FlowEnvironment Interaction
        G -- Calls --> H;
        K -- Calls --> ArchFlowEnv.resolve_typeop;
        P -- Calls --> ArchFlowEnv.code_bytes_mapped;
        N -- Calls --> ArchFlowEnv.query_call;
        N -- Calls --> ArchFlowEnv.query_call_no_return;
    end
```
Title: "P2 Flow Following and P-code Generation"
Sources:
- [docs/spec/02-lift-and-flow.md:8-11]()
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:1-11]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:11-13]()
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:80-81]()
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:33-34]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:27-28]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:64-66]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:90-92]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:67-89]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:93-104]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:105-128]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:130-141]()

## Basic Blocks

After P-code generation, `FlowInfo::generate_blocks` [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:10-11]() organizes the raw P-code operations into basic blocks. This involves:
-   `collect_edges`: Identifying control flow edges between instructions.
-   `split_basic`: Dividing the linear stream of P-code into basic blocks based on control flow.
-   `connect_basic`: Wiring the directed control flow edges between these basic blocks.

This process results in a `BlockGraph` over the P-code operations, which is a fundamental data structure for subsequent analysis phases, particularly SSA construction (P3) and structure recovery (P7-P8).

Sources:
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:10-11]()
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:30-31]()

## Jump Tables and Switch Guards

Indirect branches (`BRANCHIND`) are initially parked on a `tablelist` [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:80-81]() for later jump table recovery. The `JumpTable` mechanism [decompiler/crates/kuna-decomp/src/p2_lift/jumptable.rs]() is responsible for identifying and modeling these complex control flow structures, which often correspond to `switch` statements in high-level languages.

After blocks are generated, `JumpTable::switch_over` [docs/spec/02-lift-and-flow.md:17-18]() maps the recovered jump table addresses onto the block out-edges. This involves analyzing the P-code leading up to the `BRANCHIND` to determine the switch variable, the table of targets, and the range of possible values.

Several modules contribute to the robustness of switch recovery:
-   `kuna_switchmodbound` [decompiler/crates/kuna-decomp/src/p2_lift/kuna_switchmodbound.rs]()
-   `kuna_switchguardbound` [decompiler/crates/kuna-decomp/src/p2_lift/kuna_switchguardbound.rs]()
-   `kuna_switchguardrange` [decompiler/crates/kuna-decomp/src/p2_lift/kuna_switchguardrange.rs]()
-   `kuna_switchsharedcase` [decompiler/crates/kuna-decomp/src/p2_lift/kuna_switchsharedcase.rs]()
-   `kuna_constselectjump` [decompiler/crates/kuna-decomp/src/p2_lift/kuna_constselectjump.rs]()
-   `kuna_loweredswitch` [decompiler/crates/kuna-decomp/src/p2_lift/kuna_loweredswitch.rs]() and related modules (`kuna_loweredswitchlabels`, `kuna_loweredswitchvalue`, `kuna_loweredswitchexact`, `kuna_loweredswitchheads`) [decompiler/crates/kuna-decomp/src/p2_lift/kuna_loweredswitchlabels.rs]().

The `option v850indirectbranch` [tests/stages/README.md:52]() is an example of a P0 assertion that influences switch model recovery, specifically for V850 architectures.

```mermaid
graph TD
    A[BRANCHIND P-code Op] --> B{FlowInfo::xref_control_flow};
    B --> C[Add to FlowInfo::tablelist];
    C --> D[JumpTable Recovery Phase];
    D --> E[Analyze P-code for Switch Variable];
    E --> F[Identify Jump Table Targets];
    F --> G[Determine Value Range];
    G --> H[JumpTable::switch_over];
    H --> I[Map Targets to Block Out-Edges];
    I --> J[Refined CFG with Switch Structure];

    subgraph Switch Guard Modules
        E -- Uses --> kuna_switchmodbound;
        E -- Uses --> kuna_switchguardbound;
        E -- Uses --> kuna_switchguardrange;
        F -- Uses --> kuna_switchsharedcase;
        F -- Uses --> kuna_constselectjump;
        D -- Uses --> kuna_loweredswitch;
    end
```
Title: "Jump Table and Switch Guard Recovery"
Sources:
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:80-81]()
- [decompiler/crates/kuna-decomp/src/p2_lift/jumptable.rs]()
- [docs/spec/02-lift-and-flow.md:17-18]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_switchmodbound.rs]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_switchguardbound.rs]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_switchguardrange.rs]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_switchsharedcase.rs]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_constselectjump.rs]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_loweredswitch.rs]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_loweredswitchlabels.rs]()
- [tests/stages/README.md:52]()

## Tail-Call Jumps

Tail-call optimization, where a function's final action is a call to another function, can be challenging to represent. P2 includes specific mechanisms to recover and model these. The `kuna_tailcalljump` module [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs]() is dedicated to identifying and correctly representing tail calls. This includes scenarios where the callee might not have been discovered yet (`kuna_tailcallframe`) [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcallframe.rs]() or where argument cleanup is involved (`kuna_tailcallsaved`) [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcallsaved.rs]().

Additionally, `kuna_calltrampoline` [decompiler/crates/kuna-decomp/src/p2_lift/kuna_calltrampoline.rs]() and `kuna_callpopret` [decompiler/crates/kuna-decomp/src/p2_lift/kuna_callpopret.rs]() handle specific patterns where a call might discard the return address or pop it and return to a grandparent, respectively. These are crucial for accurate control flow recovery in optimized binaries.

Sources:
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcallframe.rs]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcallsaved.rs]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_calltrampoline.rs]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_callpopret.rs]()

## Mapped Flow Boundaries

The decompiler needs to know the extent of the code it should analyze for a given function. While `FlowInfo` generally follows flow wherever it goes, `Funcdata` can carry a non-zero byte range to explicitly bound the analysis [docs/spec/02-lift-and-flow.md:113-115]().

The `kuna_funcboundflow` module [decompiler/crates/kuna-decomp/src/p2_lift/kuna_funcboundflow.rs]() implements the `option funcboundflow` [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:130-132]() which, when enabled, truncates fall-through at a known function entry. This prevents the decompiler from decoding the next function into the current one, ensuring clear function boundaries. `kuna_mappedflowboundary` [decompiler/crates/kuna-decomp/src/p2_lift/kuna_mappedflowboundary.rs]() further refines this by handling cases where flow might reach a branch target with no mapped bytes, indicating an unmapped target.

Sources:
- [docs/spec/02-lift-and-flow.md:113-115]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_funcboundflow.rs]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:130-132]()
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_mappedflowboundary.rs]()

---

# Page: P3: SSA Construction and Simplification

# P3: SSA Construction and Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/tests/fixtures/partial_global_excluded_x86_64.c](decompiler/crates/kuna-analysis/tests/fixtures/partial_global_excluded_x86_64.c)
- [decompiler/crates/kuna-analysis/tests/fixtures/partial_global_load_x86_64.c](decompiler/crates/kuna-analysis/tests/fixtures/partial_global_load_x86_64.c)
- [decompiler/crates/kuna-cli/tests/divopt_modulo_cli.rs](decompiler/crates/kuna-cli/tests/divopt_modulo_cli.rs)
- [decompiler/crates/kuna-cli/tests/fixtures/float_precision_driver.c](decompiler/crates/kuna-cli/tests/fixtures/float_precision_driver.c)
- [decompiler/crates/kuna-cli/tests/fixtures/float_precision_x86_64.S](decompiler/crates/kuna-cli/tests/fixtures/float_precision_x86_64.S)
- [decompiler/crates/kuna-cli/tests/float_precision.rs](decompiler/crates/kuna-cli/tests/float_precision.rs)
- [decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs](decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs)
- [decompiler/crates/kuna-cli/tests/partial_global_load_guard.rs](decompiler/crates/kuna-cli/tests/partial_global_load_guard.rs)
- [decompiler/crates/kuna-cli/tests/signed_stack_index.rs](decompiler/crates/kuna-cli/tests/signed_stack_index.rs)
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs](decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs](decompiler/crates/kuna-decomp/src/p2_lift/flow.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/mod.rs](decompiler/crates/kuna-decomp/src/p2_lift/mod.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_floatnegpiece.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_floatnegpiece.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_floatnegpiece/tests.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_floatnegpiece/tests.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_indexaliasguard.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_indexaliasguard.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_mulblob.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_mulblob.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_partialglobalload.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_partialglobalload.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_partialglobalload/tests.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_partialglobalload/tests.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_stackstoreguard.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_stackstoreguard.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_stackstoreguard/tests.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_stackstoreguard/tests.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_3.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_3.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_4.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_4.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_6.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_6.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_6/tests.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_6/tests.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/mod.rs](decompiler/crates/kuna-decomp/src/p9_emit/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w5_s3_subflow.rs](decompiler/crates/kuna-decomp/tests/verify_w5_s3_subflow.rs)
- [docs/features/subright/analysis.md](docs/features/subright/analysis.md)
- [docs/features/subright/plan.md](docs/features/subright/plan.md)
- [docs/features/subright/pr_body.md](docs/features/subright/pr_body.md)
- [docs/features/subright/record.json](docs/features/subright/record.json)
- [docs/spec/02-lift-and-flow.md](docs/spec/02-lift-and-flow.md)
- [docs/spec/03-ssa-and-simplification.md](docs/spec/03-ssa-and-simplification.md)
- [docs/spec/09-emission.md](docs/spec/09-emission.md)
- [tests/stages/README.md](tests/stages/README.md)
- [tests/stages/kuna-signed-stack-index.xml](tests/stages/kuna-signed-stack-index.xml)
- [tests/stages/kuna-sparc-double-abs.xml](tests/stages/kuna-sparc-double-abs.xml)
- [tests/stages/kuna-sparc-double-sign.xml](tests/stages/kuna-sparc-double-sign.xml)
- [tests/stages/kuna-sparc64-double-abs.xml](tests/stages/kuna-sparc64-double-abs.xml)

</details>



This page details the P3 phase of the decompiler pipeline, focusing on Static Single Assignment (SSA) construction and subsequent simplification. This phase is responsible for building the definition web over the op-graph and applying simplification rules to the intermediate representation (IR).

## Purpose and Scope

P3 encompasses the core SSA engine, which includes phi placement, renaming, and various guards for calls, returns, loads, and stores. It also integrates a simplification fixpoint that applies rule pools, sub-variable flow analysis, conditional-execution collapse, and peephole rewrites. Unlike other phases, P3 operations are not standalone stages but are scheduled and repeated within the mainloop iterations. SSA is incrementally rebuilt, and rule pools re-fire between these rebuilds until a quiescent state is reached [docs/spec/03-ssa-and-simplification.md:20-28]().

## 3.1 Heritage: SSA Construction Engine

The `Heritage` engine, located at [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs](), is a direct port of the upstream `heritage.cc` and is responsible for constructing the SSA form. It is owned by `Funcdata` [decompiler/crates/kuna-decomp/src/substrate/funcdata.rs]() and driven by `ActionHeritage` [decompiler/crates/kuna-decomp/src/p3_dataflow/coreaction_early.rs]() once per mainloop iteration. This means SSA is built over multiple passes, not just once. A "free" Varnode (a value not yet linked to a defining op) becomes "heritaged" when a pass collects its address range, and each pass increments the engine's `pass` counter [docs/spec/03-ssa-and-simplification.md:35-43]().

### Per-Space Staging

Each address space has a `HeritageInfo` [docs/spec/03-ssa-and-simplification.md:45]() that dictates its `delay` (how many passes to wait before heritaging) and `deadcodedelay` (how many passes to wait before dead code removal). These values are seeded from the processor specification. Registers typically heritage on pass 0, while the stack space is often delayed by one pass to allow indirect references through the stack pointer to materialize as located varnodes [docs/spec/03-ssa-and-simplification.md:44-53]().

A spacebase space also tracks `has_call_placeholders`. When this space is first reached, call site stack-pointer placeholders are cleared via `Heritage::clear_stack_placeholders` [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]() and `FuncCallSpecs::abort_spacebase_relative` [decompiler/crates/kuna-decomp/src/p4_calls/fspec.rs](). These placeholders exist to allow stack offsets to be read before the stack is in SSA [docs/spec/03-ssa-and-simplification.md:55-68]().

### Join-Space Varnodes

Varnodes whose storage spans multiple pieces reside in the join space. Before address ranges are collected, these are split into their constituent pieces. A free join read becomes a `PIECE` of its pieces, and a written or input join defines each piece with a `SUBPIECE`. Unlike the upstream implementation, which splits a written join on the pass of its most significant piece, kuna splits the join on the first pass that heritages *any* of its pieces. This prevents issues where register pieces become bare inputs if the stack space is delayed [docs/spec/03-ssa-and-simplification.md:70-81]().

### Address-Range Worklists

The unit of work for heritage is an address range. Two disjoint-cover maps, `globaldisjoint` and `disjoint`, drive each pass [docs/spec/03-ssa-and-simplification.md:83-84](). `globaldisjoint` accumulates all heritaged ranges with their initial pass number, while `disjoint` holds the current pass's todo list. Adding a range returns an intersect code (0 for new, 1 for partial overlap, 2 for full containment), which determines if call/return guards are applied and triggers dead-code delay mechanisms [docs/spec/03-ssa-and-simplification.md:84-92]().

The `LocationMap::add` method [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs:137]() is critical here, returning an intersect code and the size of the element the range ended up inside. This optimizes lookups. Every varnode in every heritaged space is re-offered to this map on every pass, making it the most frequently called map in the phase [docs/spec/03-ssa-and-simplification.md:92-98]().

### Phi-Node Placement and Renaming

For each disjoint range, `Heritage::collect` [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]() partitions its varnodes into reads, writes, and inputs. It walks the location tree in order, widening writes and serving reads smaller than the range with `PIECE` and `SUBPIECE` operations, respectively. Input holes are filled and concatenated [docs/spec/03-ssa-and-simplification.md:100-106]().

Phi placement uses the Bilardi–Pingali augmented-dominator-tree algorithm (`Heritage::build_adt` [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs](), `Heritage::calc_multiequals` [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]()) with a depth-keyed, LIFO-within-depth priority queue (`Heritage::PriorityQueue` [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]()). This queue order is observable and affects `MULTIEQUAL` placement. `Heritage::place_multiequals` [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]() inserts a `MULTIEQUAL` with one free input per in-edge at the head of every merge block. Renaming follows the classic dominance-tree walk with per-address `VariableStack` [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs:98-101]() [docs/spec/03-ssa-and-simplification.md:106-112]().

```mermaid
graph TD
    A[Start P3: SSA Construction] --> B{MainLoop Iteration};
    B --> C{ActionHeritage Triggered};
    C --> D[Heritage::heritage];
    D --> E{Process Address Spaces};
    E --> F{Per-Space Staging (HeritageInfo)};
    F --> G{Registers Heritage (Pass 0)};
    F --> H{Stack Space Delayed (Pass 1)};
    E --> I{Clear Stack Placeholders (Spacebase)};
    I --> J[FuncCallSpecs::abort_spacebase_relative];
    D --> K{Process Join-Space Varnodes};
    K --> L[Heritage::process_joins];
    L --> M{Split into Pieces (PIECE/SUBPIECE)};
    D --> N{Address-Range Worklists};
    N --> O[LocationMap::add];
    O --> P{Classify Ranges (new/partial/contained)};
    P --> Q{Apply Call/Return Guards};
    P --> R{Dead-Code Delay Trigger};
    D --> S[Heritage::collect];
    S --> T{Partition Varnodes (reads/writes/inputs)};
    S --> U{Widen Writes / Serve Reads};
    S --> V{Fill Input Holes};
    S --> W[Phi Placement (Bilardi-Pingali ADT)];
    W --> X[Heritage::build_adt];
    W --> Y[Heritage::calc_multiequals];
    W --> Z[Heritage::place_multiequals (insert MULTIEQUAL)];
    S --> AA[Renaming (Cytron et al.)];
    AA --> BB[Heritage::rename_recurse];
    AA --> CC[VariableStack];
    BB --> D;
    CC --> D;
    Z --> D;
    Y --> D;
    X --> D;
    V --> D;
    U --> D;
    T --> D;
    R --> D;
    Q --> D;
    P --> D;
    O --> D;
    M --> D;
    L --> D;
    J --> D;
    H --> D;
    G --> D;
    F --> D;
    E --> D;
    D --> B;
    B -- Quiescence --> End[End P3: SSA Construction];

```
**Diagram 3.1: Heritage SSA Construction Flow**

Sources:
- [docs/spec/03-ssa-and-simplification.md:20-28]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]()
- [decompiler/crates/kuna-decomp/src/substrate/funcdata.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/coreaction_early.rs]()
- [docs/spec/03-ssa-and-simplification.md:35-43]()
- [docs/spec/03-ssa-and-simplification.md:44-53]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]()
- [decompiler/crates/kuna-decomp/src/p4_calls/fspec.rs]()
- [docs/spec/03-ssa-and-simplification.md:55-68]()
- [docs/spec/03-ssa-and-simplification.md:70-81]()
- [docs/spec/03-ssa-and-simplification.md:83-84]()
- [docs/spec/03-ssa-and-simplification.md:84-92]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs:137]()
- [docs/spec/03-ssa-and-simplification.md:92-98]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]()
- [docs/spec/03-ssa-and-simplification.md:100-106]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs:98-101]()
- [docs/spec/03-ssa-and-simplification.md:106-112]()

## Rule Actions and Simplification

The P3 phase also includes a simplification fixpoint that applies various rule actions. These rules operate on the SSA form to simplify the IR. The `p3_dataflow` module [decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs]() contains several rule action modules, such as `ruleaction_1` through `ruleaction_8`, which implement specific simplification logic.

### Subflow and Precision

The `subflow` module [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs]() handles reducing and splitting Varnodes that carry smaller logical values. This includes:
*   **`SubvariableFlow`**: An engine that traces the flow of a logical sub-variable (identified by a mask) through the syntax tree. It builds a parallel logical subgraph of `ReplaceVarnode` and `ReplaceOp` placeholders and then materializes this subgraph into real, logically-sized Varnodes/Ops [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:9-17](). The discovery order of placeholders is output-affecting and is transcribed verbatim from the C++ implementation [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:17-18]().
*   **Trigger Rules**: Six specific rules (`RuleSubvarAnd`, `RuleSubvarSubpiece`, `RuleSubvarCompZero`, `RuleSubvarShift`, `RuleSubvarZext`, `RuleSubvarSext`) trigger `SubvariableFlow` [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:19-20]().
*   **`SplitFlow`**: This engine derives from `TransformManager` and uses `TransformVar`/`TransformOp`/`LaneDescription` to split flows. `RuleSplitFlow::applyOp` runs `doTrace` to perform the splitting [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:21-26]().
*   **`SubfloatFlow`**: This engine traces floating-point precision, including `FloatFormat` acquisition and constant conversion. Only the `preserveAddress` override remains a transform stub [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:27-31]().
*   **`SplitDatatype`**: This engine handles datatype splitting, categorizing and testing datatype compatibility, and splitting copy, load, and store operations. Graph mutation and type-facing calls are routed through architecture/W6 stub helpers [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:32-39]().

The `ReplaceVarnode` [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:111-127]() and `ReplaceOp` placeholders are managed using arena indices (`RvId`, `RopId`) instead of raw pointers, ensuring stability [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:47-55]().

```mermaid
graph TD
    A[Subflow Processing] --> B{SubvariableFlow};
    B --> C[Identify Logical Sub-variables (Mask)];
    C --> D[Trace Flow (Forward/Backward)];
    D --> E[Build Logical Subgraph (ReplaceVarnode/ReplaceOp)];
    E --> F[Materialize Subgraph (do_replacement)];
    B --> G{Trigger Rules};
    G --> H[RuleSubvarAnd];
    G --> I[RuleSubvarSubpiece];
    G --> J[RuleSubvarCompZero];
    G --> K[RuleSubvarShift];
    G --> L[RuleSubvarZext];
    G --> M[RuleSubvarSext];
    A --> N{SplitFlow};
    N --> O[TransformManager];
    O --> P[RuleSplitFlow::applyOp];
    P --> Q[doTrace];
    A --> R{SubfloatFlow};
    R --> S[FloatFormat Acquisition];
    S --> T[Constant Conversion];
    A --> U{SplitDatatype};
    U --> V[Categorize Datatype];
    U --> W[Test Datatype Compatibility];
    U --> X[Split Copy/Load/Store];
    X --> Y[Graph Mutation (via stubs)];
    Y --> Z[Type-Facing Calls (via stubs)];

```
**Diagram 3.2: Subflow and Precision Processing**

Sources:
- [decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:9-17]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:17-18]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:19-20]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:21-26]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:27-31]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:32-39]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:111-127]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/subflow.rs:47-55]()

### Store/Alias Guards

The P3 phase incorporates various guards to manage store and alias relationships, ensuring data integrity and correct SSA representation. These guards are crucial for accurate dataflow analysis.

*   **`kuna_indexaliasguard`**: This module [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_indexaliasguard.rs]() provides mechanisms for managing alias levels, such as `LEVEL_FULL`, `LEVEL_GLOBAL`, and `LEVEL_OFF` [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs:88](). These levels control how aggressively aliases are tracked and guarded.
*   **`kuna_stackstoreguard`**: This module [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_stackstoreguard.rs]() implements guards specifically for stores to the stack. This is important for correctly identifying stack variables and their definitions.
*   **`kuna_spillstoreguard`**: Similar to stack store guards, this module [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_spillstoreguard.rs]() handles stores related to register spills, ensuring that spilled values are correctly tracked in SSA.
*   **`kuna_tiedstorekeep`**: This module [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_tiedstorekeep.rs]() is concerned with keeping stores that are "tied" to other operations, preventing their premature removal.
*   **`kuna_splitstorekeep`**: This module [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_splitstorekeep.rs]() manages stores that are part of a larger split operation, ensuring all parts are correctly handled.
*   **`kuna_pointeestorekeep`**: This module [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_pointeestorekeep.rs]() focuses on stores to pointee locations, which are critical for pointer analysis.
*   **`kuna_partialglobalload`**: This module [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_partialglobalload.rs]() handles partial loads from global memory, ensuring that only the relevant parts are considered.

These guards contribute to the overall accuracy of the SSA form by preventing incorrect simplifications or dataflow analyses due to aliasing or specific store patterns.

Sources:
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_indexaliasguard.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs:88]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_stackstoreguard.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_spillstoreguard.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_tiedstorekeep.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_splitstorekeep.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_pointeestorekeep.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_partialglobalload.rs]()

### Volatile Loads

Loads through a pointer with an explicitly volatile pointee are treated as volatile reads. This is achieved through early removal and consume-based dead-code elimination, even if the value is unused. This type fact complements the existing volatile address-range lookup. The qualification of the pointer object alone does not mark its pointee volatile; the lookup follows typedef qualification without marking unqualified pointers [docs/spec/03-ssa-and-simplification.md:8-13]().

Before type inference, a bounded walk through copies, casts, pointer arithmetic, and pointer loads can recover the declared pointer type of an address temporary. This walk is enabled only after the type factory has seen an explicit volatile type. Repeated SLEIGH loads of the same SSA pointer at one instruction are considered a single read, while distinct instructions remain separate reads [docs/spec/03-ssa-and-simplification.md:14-18]().

The `kuna_volatileload` module [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_volatileload.rs]() is responsible for implementing this behavior.

Sources:
- [docs/spec/03-ssa-and-simplification.md:8-13]()
- [docs/spec/03-ssa-and-simplification.md:14-18]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_volatileload.rs]()

### Float Rules

The P3 phase also includes specific rules for handling floating-point operations, particularly concerning negation and bit reinterpretation.

*   **Floating Comparison Negation**: The `printc.rs` module [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:108]() uses a shared opcode complement table, which explicitly excludes ordered float comparisons. This ensures that floating-point comparisons are negated correctly according to C semantics.
*   **Float Bit Reinterpretation**: A same-width `CAST` between an integer and a 32- or 64-bit float is treated as a bit reinterpretation, not a numeric conversion. `ActionSetCasts` inserts such a `CAST` wherever the merged types of a value and its reader disagree. This means a `COPY` between the two kinds either uses an existing `CAST` or writes an undefined destination that takes the bits as they are [docs/spec/09-emission.md:61-68]().
    *   C output emits an anonymous union compound literal for bit reinterpretation, e.g., `((union { unsigned int from; float to; }){ .from = x }).to` [docs/spec/09-emission.md:71-74]().
    *   Rust output emits `f32::from_bits`/`f64::from_bits`, converting the operand with `as u32`/`as u64` unless its declared type is already that word, or `to_bits()` [docs/spec/09-emission.md:74-76]().
    *   Floating constants read as integers print their stored bits, preserving NaN payloads [docs/spec/09-emission.md:77-78]().
    *   The `kuna_bitcast` module [decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs]() is responsible for managing these bit reinterpretation casts.
*   **`kuna_floatnegation` and `kuna_floatnegpiece`**: These modules [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_floatnegation.rs](), [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_floatnegpiece.rs]() likely handle specific optimizations or canonicalizations related to floating-point negation, potentially involving sub-pieces of floating-point values.

Sources:
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:108]()
- [docs/spec/09-emission.md:61-68]()
- [docs/spec/09-emission.md:71-74]()
- [docs/spec/09-emission.md:74-76]()
- [docs/spec/09-emission.md:77-78]()
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_floatnegation.rs]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_floatnegpiece.rs]()

---

# Page: P4: Calls, Prototypes and ABIs

# P4: Calls, Prototypes and ABIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/tests/fixtures/piecehi_clang_O0_x86_64](decompiler/crates/kuna-analysis/tests/fixtures/piecehi_clang_O0_x86_64)
- [decompiler/crates/kuna-analysis/tests/fixtures/piecehi_clang_O2_x86_64](decompiler/crates/kuna-analysis/tests/fixtures/piecehi_clang_O2_x86_64)
- [decompiler/crates/kuna-analysis/tests/fixtures/piecehi_gcc_O0_x86_64](decompiler/crates/kuna-analysis/tests/fixtures/piecehi_gcc_O0_x86_64)
- [decompiler/crates/kuna-analysis/tests/fixtures/piecehi_gcc_O2_x86_64](decompiler/crates/kuna-analysis/tests/fixtures/piecehi_gcc_O2_x86_64)
- [decompiler/crates/kuna-analysis/tests/fixtures/piecehi_x86_64.c](decompiler/crates/kuna-analysis/tests/fixtures/piecehi_x86_64.c)
- [decompiler/crates/kuna-cli/src/decompile_all/callee_first.rs](decompiler/crates/kuna-cli/src/decompile_all/callee_first.rs)
- [decompiler/crates/kuna-cli/tests/call_result_pair_returns.rs](decompiler/crates/kuna-cli/tests/call_result_pair_returns.rs)
- [decompiler/crates/kuna-cli/tests/narrow_extension.rs](decompiler/crates/kuna-cli/tests/narrow_extension.rs)
- [decompiler/crates/kuna-cli/tests/zero_extended_returns.rs](decompiler/crates/kuna-cli/tests/zero_extended_returns.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/coreaction_protos.rs](decompiler/crates/kuna-decomp/src/p4_calls/coreaction_protos.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/fspec.rs](decompiler/crates/kuna-decomp/src/p4_calls/fspec.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/funcdata_callsite.rs](decompiler/crates/kuna-decomp/src/p4_calls/funcdata_callsite.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleedeadarg.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleedeadarg.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleedeadarg/tests.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleedeadarg/tests.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleepreserves.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleepreserves.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleeretpreserves.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleeretpreserves.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleeretpreserves/tests.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleeretpreserves/tests.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_formatwitness.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_formatwitness.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_narrowext.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_narrowext.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_passthrough.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_passthrough.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_passthrough/tests.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_passthrough/tests.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_protoorder.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_protoorder.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_retcallhalf.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_retcallhalf.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_retinputhalf.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_retinputhalf.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_returnuncomputed.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_returnuncomputed.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_returnuncomputed/tests.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_returnuncomputed/tests.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_rustabi.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_rustabi.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_rustabi/tests.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_rustabi/tests.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_varargformat.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_varargformat.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_varargforward.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_varargforward.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_voidret.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_voidret.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_zextreturn.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_zextreturn.rs)
- [tests/stages/gh876-varargupper-x86.xml](tests/stages/gh876-varargupper-x86.xml)
- [tests/stages/kuna-sparc-zeropair.xml](tests/stages/kuna-sparc-zeropair.xml)

</details>



This page details the functionality of Phase 4 (P4) of the decompiler pipeline, focusing on the recovery and analysis of function call information, prototypes, and ABI conventions. This phase is critical for accurately representing function signatures, parameter passing, and return values, which are fundamental for generating readable and correct decompiled code. It involves a suite of actions and rules that analyze call sites, infer prototypes, and handle architecture-specific ABI details, including variadic functions and Rust-specific calling conventions.

## FuncProto and FuncCallSpecs

At the core of P4 are the `FuncProto` and `FuncCallSpecs` data structures, defined in [decompiler/crates/kuna-decomp/src/p4_calls/fspec.rs]().

*   `FuncProto`: Represents a concrete function prototype, encapsulating its input and output parameters, return type, and associated ABI model. It manages the flag matrix, handles model assignment (`setModel`/`setInternal`), updates types (`updateAllTypes`), and provides a query surface that delegates to the underlying ABI model.
*   `FuncCallSpecs`: Extends `FuncProto` to represent the specific details of a function call site. It tracks the mutable collection of parameter trials (`ParamActive`), manages split/join/slot bookkeeping, and is central to the parameter/return recovery process.

The `fspec.rs` module also defines the `ProtoModel` and `ScoreProtoModel` types. `ProtoModel` describes a complete parameter-passing convention, including input/output parameter lists, extra pop values, side-effect lists, and parameter storage assignment. `ScoreProtoModel` is used to evaluate the "goodness of fit" of parameter trials against a `ProtoModel`, which is crucial for selecting the most appropriate ABI model.

The `Funcdata` object, which holds the intermediate representation (IR) of a function, maintains a list of `FuncCallSpecs` for all calls within the function (`Funcdata::qlst`). It also holds the function's own recovered prototype (`Funcdata::funcp`).

## Call Site Analysis and Prototype Recovery Actions

The prototype recovery process is driven by a set of `Action` implementations, primarily found in [decompiler/crates/kuna-decomp/src/p4_calls/coreaction_protos.rs](). These actions operate on the `Funcdata` and `FuncCallSpecs` to infer and refine function prototypes.

The key actions include:

*   `ActionPrototypeTypes`: Initializes and refines the types associated with function prototypes.
*   `ActionDefaultParams`: Applies default parameter information, often derived from declared prototypes or ABI conventions.
*   `ActionExtraPopSetup`: Determines the "extra pop" value, which is the amount of stack space cleaned up by the callee beyond its formal parameters.
*   `ActionFuncLink`: Links call sites to their respective callee functions, facilitating the transfer of prototype information.
*   `ActionFuncLinkOutOnly`: A specialized version of `ActionFuncLink` for output-only linking.
*   `ActionParamDouble`: Handles parameters that might span multiple registers or stack slots.
*   `ActionActiveParam`: Identifies and marks active input parameters at call sites. This is a critical action that uses `FuncCallSpecs::checkInputTrialUse` to determine which input trials are active, inactive, or unused, freeing definitely-unused dataflow [decompiler/crates/kuna-decomp/src/p4_calls/funcdata_callsite.rs:60-136]().
*   `ActionActiveReturn`: Identifies and marks active return values.
*   `ActionReturnRecovery`: Orchestrates the overall return value recovery process.
*   `ActionRestrictLocal`: Restricts local variables based on prototype information.
*   `ActionInputPrototype`: Finalizes the input prototype for the current function.
*   `ActionOutputPrototype`: Finalizes the output prototype for the current function.
*   `ActionPrototypeWarnings`: Generates warnings related to prototype recovery issues.

These actions interact with the `Funcdata` and `FuncCallSpecs` to iteratively refine the understanding of function calls. For instance, `ActionActiveParam` and `ActionActiveReturn` are responsible for determining which parameter and return trials are "active" based on data flow analysis.

### Call Site Analysis Data Flow

The `check_input_trial_use` function in [decompiler/crates/kuna-decomp/src/p4_calls/funcdata_callsite.rs:60-136]() is a central component of call site analysis. It iterates through each input trial for a given `FuncCallSpecs` and determines its activity status.

```mermaid
graph TD
    A[ActionActiveParam] --> B{Funcdata::get_call_specs(idx)};
    B --> C{FuncCallSpecs::get_op()};
    C --> D{Funcdata::obank().get(op)};
    D -- "If op is dead" --> E[Skip Call Spec];
    D -- "If op is live" --> F{Funcdata::get_arch().trim_recurse_max};
    F --> G{Determine callee_pop and expop};
    G --> H{kuna_varargretreg::counted_float_arguments};
    H --> I{kuna_varargformat::arguments};
    I --> J{FuncCallSpecs::get_active_input().get_num_trials()};
    J -- "For each trial i" --> K{FuncCallSpecs::active_input().get_trial(i).is_checked()};
    K -- "If checked and not active" --> L[kuna_varargformat::activate_trial];
    K -- "If checked and active" --> M[Continue to next trial];
    K -- "If not checked" --> N{FuncCallSpecs::get_active_input().get_trial(i).get_slot()};
    N --> O{Funcdata::obank().get(op).get_in(slot)};
    O --> P{Funcdata::vbank().get(vn)};
    P --> Q{Extract vn_space, vn_offset, vn_size, vn_is_input};
    Q --> R{Check if vn_space is IPTR_SPACEBASE};
    R -- "If IPTR_SPACEBASE" --> S{AliasChecker::has_local_alias};
    S --> T{FuncCallSpecs::get_active_input().get_trial(i).get_address()};
    T --> U[Further trial analysis and activation];
```
Diagram: Call Site Input Trial Analysis
Sources: [decompiler/crates/kuna-decomp/src/p4_calls/funcdata_callsite.rs:60-136]()

## Model Rules and ABI Conventions

Kuna employs various model rules and specialized logic to handle different ABI conventions and tricky call patterns.

### Callee-Saved/Preserves Voting

The `kuna_calleedeadarg` module ([decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleedeadarg.rs]()) addresses the issue of "dead arguments" – parameters that a callee's body proves it never reads. This can happen when a caller passes a value in a register, but the callee overwrites that register before using its original value. The `probe_callee_entry_dead` function analyzes the callee's entry point to determine if a register range is written before being read on every path, indicating a dead argument. This evidence, combined with the caller's context (e.g., if the value is a "leftover result" from an earlier call), allows the decompiler to drop such arguments from the recovered prototype.

Similarly, `kuna_calleepreserves.rs` and `kuna_calleeretpreserves.rs` deal with callee-preserved registers. These modules analyze whether a callee preserves certain registers across calls, which is crucial for accurate stack frame and variable recovery.

### Variadic Functions

Handling variadic functions (functions that accept a variable number of arguments) is complex. The `kuna_varargformat.rs` and `kuna_varargforward.rs` modules are dedicated to this. `kuna_varargformat` helps in understanding the format string arguments often used with variadic functions (like `printf`) to determine the types and number of actual arguments. `kuna_varargforward` likely deals with scenarios where variadic arguments are forwarded to another function.

### Rust/Typed-Call ABIs

The `kuna_rustabi` module ([decompiler/crates/kuna-decomp/src/p4_calls/kuna_rustabi.rs]()) is specifically designed to handle Rust's ABI conventions, particularly for `Result` and `Option` types, which often return values in a two-register "ScalarPair" format (discriminant in one register, payload in another). This module addresses two main issues:

1.  **Producer Side (`classify_return_pair`):** It classifies the return pair at the producer (callee) based on the observed writes at the return sites. It identifies "discriminant-shaped" values in the least-significant half, indicating a `ScalarPair`. It also handles cases where the return is through memory (`Memory`) or a single scalar (`Scalar`).
2.  **Consumer Side (`classify_call_output_pair`):** At the call site (consumer), there are no callee values in the IR. This function uses three pieces of evidence:
    *   The prototype model's `join_dual_class` rule matching a register pair.
    *   The caller's reads of both halves of the return.
    *   The callee's body analysis (`probe_callee_return_writes`) to refute a pair if the callee demonstrably doesn't write the payload register.

This specialized handling ensures that Rust's complex return types are correctly recovered and connected between producer and consumer functions.

```mermaid
graph TD
    A[Rust Function Call] --> B{FuncCallSpecs};
    B --> C[ActionActiveParam];
    B --> D[ActionActiveReturn];

    subgraph Producer Side
        E[classify_return_pair] --> F{Analyze return site writes};
        F -- "Discriminant-shaped value" --> G[ScalarPair];
        F -- "Incoming pointer arg" --> H[Memory];
        F -- "Anything else" --> I[Scalar];
    end

    subgraph Consumer Side
        J[classify_call_output_pair] --> K{Prototype Model (join_dual_class)};
        J --> L{Caller's reads of both halves};
        J --> M{probe_callee_return_writes};
        M -- "Callee refutes pair" --> N[Veto ScalarPair];
        K & L & M -- "No counter-example" --> O[Accept ScalarPair];
    end

    G --> P[Corrected FuncProto];
    O --> P;
    P --> Q[Accurate Decompiled Rust Code];
```
Diagram: Rust ABI Recovery Data Flow
Sources: [decompiler/crates/kuna-decomp/src/p4_calls/kuna_rustabi.rs]()

### Other Specialized Rules

*   **`kuna_returnuncomputed`** ([decompiler/crates/kuna-decomp/src/p4_calls/kuna_returnuncomputed.rs]()): This module addresses the problem of "phantom" return values, where a return register might hold a value the function never actually computed (e.g., a callee-saved register restore or a clobber at a no-return call). It performs a bounded walk back through move-only operations to determine if a value was genuinely computed by the function.
*   **`kuna_retinputhalf`** ([decompiler/crates/kuna-decomp/src/p4_calls/kuna_retinputhalf.rs]()): This rule aims to preserve returned register halves that carry a function input parameter, preventing them from being discarded as "leftover" by `kuna_returnuncomputed`. It discriminates between actual input parameters and uncomputed values based on storage location and whether the function explicitly moved the value.
*   **`kuna_retcallhalf`** ([decompiler/crates/kuna-decomp/src/p4_calls/kuna_retcallhalf.rs]()): This module focuses on keeping the first register of a returned pair when upstream scoring might have refused it, but the function computes the second. It handles cases where the first register is an untouched result of a call, the function's own argument, or a value that feeds the second register.
*   **`kuna_voidret`** ([decompiler/crates/kuna-decomp/src/p4_calls/kuna_voidret.rs]()): This module addresses functions initially recovered as `void` but whose callers read a return value. It records call sites that read the return storage of such functions and triggers a re-decompilation with the forced return type.
*   **`kuna_passthrough`** ([decompiler/crates/kuna-decomp/src/p4_calls/kuna_passthrough.rs]()): This module identifies registers that a function forwards untouched to a callee. If the callee reads this register as a parameter, `kuna_passthrough` ensures it's recognized as a parameter of the forwarding function as well. This is crucial for correctly decompiling wrapper functions or tail calls.
*   **`kuna_protoorder`** ([decompiler/crates/kuna-decomp/src/p4_calls/kuna_protoorder.rs]()): This module manages how a callee's recovered prototype information is made available to its callers, especially in `decompile-all` scenarios where callees are processed before callers. It defines `ProtoOrderMode` (Off, Types, Lock, Cycles) to control whether only types are stated, or if the recovered prototype is locked, potentially affecting arity.

## Implementation Details

The actions in `coreaction_protos.rs` are ports of Ghidra's C++ `coreaction` classes. They adhere to the `Action` trait, embedding an `ActionBase` for engine-managed properties and mirroring the C++ `clone_filtered` behavior. Due to the staged porting process, some `Funcdata` accessors for call specs and prototypes are initially stubbed out, with the intention for later waves to complete the wiring. This is explicitly noted with `// STUB(W7/W8-funcdata)` comments in the code.

The `fspec.rs` module also contains `// STUB(w6-modelrules)` and `// STUB(W4)` markers, indicating dependencies on `ModelRule` machinery and `Architecture` wiring that are part of later development waves.

Sources:
*   [decompiler/crates/kuna-decomp/src/p4_calls/coreaction_protos.rs]()
*   [decompiler/crates/kuna-decomp/src/p4_calls/funcdata_callsite.rs]()
*   [decompiler/crates/kuna-decomp/src/p4_calls/fspec.rs]()
*   [decompiler/crates/kuna-decomp/src/p4_calls/kuna_passthrough.rs]()
*   [decompiler/crates/kuna-decomp/src/p4_calls/kuna_returnuncomputed.rs]()
*   [decompiler/crates/kuna-decomp/src/p4_calls/kuna_retinputhalf.rs]()
*   [decompiler/crates/kuna-decomp/src/p4_calls/kuna_retcallhalf.rs]()
*   [decompiler/crates/kuna-decomp/src/p4_calls/kuna_voidret.rs]()
*   [decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleedeadarg.rs]()
*   [decompiler/crates/kuna-decomp/src/p4_calls/kuna_rustabi.rs]()
*   [decompiler/crates/kuna-decomp/src/p4_calls/kuna_protoorder.rs]()

---

# Page: P5: Type System and Inference

# P5: Type System and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/tests/fixtures/floateq.c](decompiler/crates/kuna-analysis/tests/fixtures/floateq.c)
- [decompiler/crates/kuna-analysis/tests/fixtures/floateq_a64_O2.o](decompiler/crates/kuna-analysis/tests/fixtures/floateq_a64_O2.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/floateq_m4f_O2.o](decompiler/crates/kuna-analysis/tests/fixtures/floateq_m4f_O2.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/floateq_x86_64_clang_O2.o](decompiler/crates/kuna-analysis/tests/fixtures/floateq_x86_64_clang_O2.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/floateq_x86_64_gcc_O2.o](decompiler/crates/kuna-analysis/tests/fixtures/floateq_x86_64_gcc_O2.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/floatparam.c](decompiler/crates/kuna-analysis/tests/fixtures/floatparam.c)
- [decompiler/crates/kuna-analysis/tests/fixtures/floatparam_a64.o](decompiler/crates/kuna-analysis/tests/fixtures/floatparam_a64.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/floatparam_retreg.c](decompiler/crates/kuna-analysis/tests/fixtures/floatparam_retreg.c)
- [decompiler/crates/kuna-analysis/tests/fixtures/floatparam_retreg_clang_O2](decompiler/crates/kuna-analysis/tests/fixtures/floatparam_retreg_clang_O2)
- [decompiler/crates/kuna-analysis/tests/fixtures/floatparam_x86_64.o](decompiler/crates/kuna-analysis/tests/fixtures/floatparam_x86_64.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/floatparam_x86_64_O0.o](decompiler/crates/kuna-analysis/tests/fixtures/floatparam_x86_64_O0.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/floatparam_x86_64_clang_O0.o](decompiler/crates/kuna-analysis/tests/fixtures/floatparam_x86_64_clang_O0.o)
- [decompiler/crates/kuna-cli/tests/volatile_qualifiers_cli.rs](decompiler/crates/kuna-cli/tests/volatile_qualifiers_cli.rs)
- [decompiler/crates/kuna-console/src/assertions.rs](decompiler/crates/kuna-console/src/assertions.rs)
- [decompiler/crates/kuna-console/src/grammar.rs](decompiler/crates/kuna-console/src/grammar.rs)
- [decompiler/crates/kuna-console/src/grammar/tests.rs](decompiler/crates/kuna-console/src/grammar/tests.rs)
- [decompiler/crates/kuna-console/src/ifacedecomp.rs](decompiler/crates/kuna-console/src/ifacedecomp.rs)
- [decompiler/crates/kuna-console/tests/verify_assertplane.rs](decompiler/crates/kuna-console/tests/verify_assertplane.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_volatileload.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_volatileload.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/coreaction_infertypes.rs](decompiler/crates/kuna-decomp/src/p5_types/coreaction_infertypes.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_floatbits.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_floatbits.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_floatreg.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_floatreg.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal/tests.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal/tests.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_varargfloat.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_varargfloat.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/mod.rs](decompiler/crates/kuna-decomp/src/p5_types/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/cast.rs](decompiler/crates/kuna-decomp/src/p9_emit/cast.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs](decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langc.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_langc.rs)
- [decompiler/crates/kuna-decomp/src/substrate/dtype.rs](decompiler/crates/kuna-decomp/src/substrate/dtype.rs)
- [docs/spec/05-types.md](docs/spec/05-types.md)
- [tests/stages/kuna-custom-call-storage.xml](tests/stages/kuna-custom-call-storage.xml)
- [tests/stages/kuna-floatparam.xml](tests/stages/kuna-floatparam.xml)

</details>



This page details Phase 5 of the decompiler pipeline, focusing on Kuna's type system and inference mechanisms. It covers the `Datatype` and `TypeFactory` models, the metatype lattice that governs type specificity, the `ActionInferTypes` propagation engine, type qualifiers, and the handling of float and value facts.

## 5.1 Type Representation

The core type data model resides in `kuna-decomp/src/substrate/dtype.rs` because it is a shared IR component. Every `Varnode` carries a `Datatype` from its creation, and all phases interact with it. The `p5_types` module, specifically `kuna-decomp/src/p5_types/coreaction_infertypes.rs`, contains the type inference logic that determines the `Datatype` for each `Varnode`.

Type qualifiers are managed in `kuna-decomp/src/p5_types/kuna_typequal.rs`. This module distinguishes between a volatile pointee and a volatile pointer object. Type ordering prioritizes qualified forms when underlying types are equal, ensuring qualifications are retained during pointer copies and arithmetic. Loads and value copies drop outer storage qualifiers but preserve pointee qualifications. This module also recovers declared pointer types for volatile-read preservation before inference.

Sources:
- [docs/spec/05-types.md:30-47]()
- [decompiler/crates/kuna-decomp/src/substrate/dtype.rs:1-5]()
- [decompiler/crates/kuna-decomp/src/p5_types/mod.rs:39]()

### The Metatype Lattice

Every `Datatype` reduces to one of 18 `type_metatype` values, defined in `kuna-decomp/src/substrate/dtype.rs`. The numeric order of these discriminants directly corresponds to type specificity: lower values are more specific. For example, `TYPE_PARTIALUNION` (0) is the most specific, while `TYPE_VOID` (17) is the least specific.

Propagation and cast decisions utilize a more refined 24-value `sub_metatype` enum, also in `kuna-decomp/src/substrate/dtype.rs`. This further categorizes types, splitting `TYPE_PTR` into plain, relative, and into-struct pointer ranks, and `TYPE_INT` into char, unicode, enum, and plain ranks.

The `Datatype::type_order` method, which is the primary gate for the inference engine, resolves to `Datatype::compare` with a recursion budget to handle deep recursive structures. A separate `type_order_formal` prioritizes real integer types over partial unions and booleans when selecting a declared type.

An important aspect of the metatype lattice is its handling of signedness: `sub_metatype` places `SUB_UINT_PLAIN` (16) ahead of `SUB_INT_PLAIN` (17). This means `uint` is considered strictly more specific than `int`, and a single unsigned vote on a `Varnode` outranks all signed ones. This ordering is transcribed directly from Ghidra and is crucial for the calibration of propagation and cast decisions.

The `type_class` enum is not a lattice but classifies types for parameter-storage assignment (e.g., general, float, pointer).

```mermaid
graph TD
    subgraph "Type Specificity (Lower is More Specific)"
        A[TYPE_PARTIALUNION (0)] --> B[TYPE_PARTIALSTRUCT (1)]
        B --> C[TYPE_PARTIALENUM (2)]
        C --> D[TYPE_UNION (3)]
        D --> E[TYPE_STRUCT (4)]
        E --> F[TYPE_ENUM_INT (5)]
        F --> G[TYPE_ENUM_UINT (6)]
        G --> H[TYPE_ARRAY (7)]
        H --> I[TYPE_PTRREL (8)]
        I --> J[TYPE_PTR (9)]
        J --> K[TYPE_FLOAT (10)]
        K --> L[TYPE_CODE (11)]
        L --> M[TYPE_BOOL (12)]
        M --> N[TYPE_UINT (13)]
        N --> O[TYPE_INT (14)]
        O --> P[TYPE_UNKNOWN (15)]
        P --> Q[TYPE_SPACEBASE (16)]
        Q --> R[TYPE_VOID (17)]
    end

    subgraph "Sub-Metatype Refinement (Example)"
        J_PTR[TYPE_PTR] --> J1[SUB_PTR_PLAIN]
        J_PTR --> J2[SUB_PTR_RELATIVE]
        J_PTR --> J3[SUB_PTR_INTO_STRUCT]

        O_INT[TYPE_INT] --> O1[SUB_INT_CHAR]
        O_INT --> O2[SUB_INT_UNICODE]
        O_INT --> O3[SUB_INT_ENUM]
        O_INT --> O4[SUB_INT_PLAIN]

        N_UINT[TYPE_UINT] --> N1[SUB_UINT_PLAIN]
        N1 -- "More Specific" --> O4
    end
```
**Diagram: Metatype and Sub-Metatype Lattice**

Sources:
- [docs/spec/05-types.md:48-73]()
- [decompiler/crates/kuna-decomp/src/substrate/dtype.rs:80-137]()
- [decompiler/crates/kuna-decomp/src/substrate/dtype.rs:140-145]()

### Datatype Structure

The C++ `Datatype` hierarchy (e.g., `TypePointer`, `TypeArray`, `TypeStruct`) is flattened into a single `Datatype` struct in Kuna. This struct contains shared members like `id`, `size`, `flags`, `name`, `metatype`, `submeta`, and `alignment`. It also includes a `DatatypeKind` enum (`kuna-decomp/src/substrate/dtype.rs (DatatypeKind)`) which holds specific data for each type variant, effectively reproducing virtual dispatch through pattern matching.

Key `DatatypeKind` variants include:
- `Struct`: Contains ordered `TypeField`s and `TypeBitField`s.
- `Union`: Fields all start at offset 0; access is through resolution.
- `Enum`: Stores a value-to-name map. `get_type_enum` uses the factory's configured enum width, while `get_type_enum_sized` takes explicit width and signedness.
- `PartialStruct`, `PartialUnion`, `PartialEnum`: Represent byte-slices of containers, used when a `Varnode` holds only part of a larger type.
- `PointerRel`: A pointer *into the middle* of a container, distinct from a plain pointer.
- `Spacebase`: Treats an entire address space as a struct, with symbols as "fields." This is central to constant-pointer recovery and stack-frame typing. A `TYPE_PTR` to `TYPE_SPACEBASE` signifies a pointer into the frame or globals.
- `Code`: Optionally carries a `FuncProto` for function-pointer call argument typing.

Sources:
- [docs/spec/05-types.md:75-113]()
- [decompiler/crates/kuna-decomp/src/substrate/dtype.rs:28-30]()

### The Type Factory

All `Datatype` instances are interned by the `TypeFactoryImpl` (`kuna-decomp/src/substrate/dtype.rs (TypeFactoryImpl)`). This factory is responsible for creating and managing all types within the decompiler. It ensures that identical types are represented by the same object, optimizing memory usage and comparison operations. The factory provides methods for creating base types, pointers, arrays, structs, enums, and other complex types.

```mermaid
classDiagram
    direction LR
    class TypeFactoryImpl {
        +new()
        +set_default_alignment_map()
        +set_max_basetype_size(size: int)
        +set_core_type(name: String, size: int, meta: type_metatype, signed: bool)
        +cache_core_types()
        +get_base(size: int, meta: type_metatype) Rc~Datatype~
        +get_type_pointer(size: int, ptr_to: Rc~Datatype~, word_size: int) Rc~Datatype~
        +get_type_array(size: int, base: Rc~Datatype~, num_elem: int) Rc~Datatype~
        +get_type_struct(name: String, fields: Vec~TypeField~) Rc~Datatype~
        +get_type_enum(name: String, values: BTreeMap~uintb, String~) Rc~Datatype~
        +find_by_name(name: String) Option~Rc~Datatype~~
        +get_type_void() Rc~Datatype~
    }

    class Datatype {
        +id: u64
        +size: int4
        +flags: u32
        +name: String
        +metatype: type_metatype
        +submeta: sub_metatype
        +alignment: int4
        +kind: DatatypeKind
        +compare(other: &Datatype, recursion_budget: int) Ordering
        +get_size() int4
        +get_metatype() type_metatype
        +get_name() String
        +is_core_type() bool
        +is_pointer() bool
        +get_ptr_to() Option~Rc~Datatype~~
        +get_array_base() Option~Rc~Datatype~~
        +c_qualifiers() u8
        +qualified_base() Option~Rc~Datatype~~
    }

    class DatatypeKind {
        <<enumeration>>
        Struct(TypeStructData)
        Union(TypeUnionData)
        Enum(TypeEnumData)
        Pointer(TypePointerData)
        Array(TypeArrayData)
        Code(TypeCodeData)
        Spacebase
        PartialStruct(TypePartialStructData)
        PartialUnion(TypePartialUnionData)
        PartialEnum(TypePartialEnumData)
        PointerRel(TypePointerRelData)
        // ... other variants
    }

    class TypeField {
        +name: String
        +offset: int4
        +datatype: Rc~Datatype~
    }

    class TypeBitField {
        +name: String
        +offset: int4
        +datatype: Rc~Datatype~
        +bit_range: BitRange
    }

    TypeFactoryImpl "1" -- "0..*" Datatype : creates
    Datatype "1" -- "1" DatatypeKind : has
    DatatypeKind "1" -- "0..*" TypeField : contains
    DatatypeKind "1" -- "0..*" TypeBitField : contains
```
**Diagram: TypeFactory and Datatype Model**

Sources:
- [docs/spec/05-types.md:114-115]()
- [decompiler/crates/kuna-decomp/src/substrate/dtype.rs:64-74]()
- [decompiler/crates/kuna-console/src/grammar/tests.rs:41-60]()

## 5.2 ActionInferTypes Propagation

Type inference is primarily driven by `ActionInferTypes`, implemented in `kuna-decomp/src/p5_types/coreaction_infertypes.rs`. This action runs within the `mainloop` (see `docs/spec/00-overview.md`), iterating to quiescence with SSA simplification, prototype recovery, and the variable model. The exact slot order in `universal_sched` is: dead-code (consume bits) → non-zero masks → type inference → `stackstall` rule pools → block structure → constant-pointer recovery → `oppool2` pointer-arithmetic pool.

The `ActionInferTypes` engine performs the following steps:
1.  **`buildLocaltypes`**: Seeds each live `Varnode`'s temporary data-type based on local op-semantics, using `getLocalType` which resolves to `outputTypeLocal` and `inputTypeLocal`.
2.  **`propagateOneType` / `propagateTypeEdge`**: Pushes these seeded types across the def-use graph. Propagation occurs through the per-opcode `propagateType` transform, visiting each `Varnode` at most once and trimming types that are not more specific according to `typeOrder`.
3.  **`propagateAcrossReturns`**: Shares a single return data-type across multiple `CPUI_RETURN` inputs.
4.  **`writeBack`**: Copies each temporary type to the permanent `Varnode` type using `updateType`, marking the owning `HighVariable` as dirty to ensure the inferred type reaches the printer and `ActionOutputPrototype`.

The propagation logic handles various opcodes and their specific type transformation rules, including `COPY`, `MULTIEQUAL`, `INDIRECT`, comparisons, `INT_ADD`, `LOAD`/`STORE`, `PTRADD`/`PTRSUB`, `INT_XOR`/`INT_AND`/`INT_OR`, `PIECE`/`SUBPIECE`, `SEGMENT`, and `NEW`.

```mermaid
graph TD
    A[Start ActionInferTypes] --> B{buildLocaltypes};
    B --> C[Seed Varnode temporary types from local op-semantics];
    C --> D{propagateOneType / propagateTypeEdge};
    D --> E[Push types across def-use graph via propagateType];
    E --> F{Trim less specific types (typeOrder)};
    F --> G{propagateAcrossReturns};
    G --> H[Share return type across CPUI_RETURN inputs];
    H --> I{writeBack};
    I --> J[Copy temporary types to permanent Varnode types];
    J --> K[Mark HighVariable dirty];
    K --> L[End ActionInferTypes];

    subgraph "Key Functions"
        B -- "Uses" --> M[outputTypeLocal];
        B -- "Uses" --> N[inputTypeLocal];
        D -- "Uses" --> O[TypeOp::propagateType];
        F -- "Uses" --> P[Datatype::type_order];
        J -- "Uses" --> Q[Varnode::updateType];
    end

    subgraph "Propagation Context"
        R[Funcdata]
        S[VarnodeBank]
        T[PcodeOpBank]
        U[TypeFactory]
        V[Architecture]
        R -- "Contains" --> S
        R -- "Contains" --> T
        R -- "Accesses" --> U
        R -- "Accesses" --> V
    end

    C -- "Reads" --> S;
    C -- "Reads" --> T;
    E -- "Reads" --> S;
    E -- "Reads" --> T;
    J -- "Writes" --> S;
```
**Diagram: ActionInferTypes Propagation Flow**

Sources:
- [docs/spec/05-types.md:9-19]()
- [decompiler/crates/kuna-decomp/src/p5_types/coreaction_infertypes.rs:1-42]()

## 5.3 Type Qualifiers

Type qualifiers, such as `volatile`, are handled by `kuna-decomp/src/p5_types/kuna_typequal.rs`. This module provides a distinct representation for qualifiers, allowing the system to differentiate between a `volatile` pointer and a pointer to `volatile` data. This distinction is crucial for accurate type propagation and emission.

The `parse_type_with_volatile` function in the C-declaration grammar (`kuna-console/src/grammar/tests.rs`) demonstrates how `volatile` qualifiers are parsed and associated with the correct part of a declaration (e.g., `int4 *volatile pointer` vs. `volatile int4 *pointer`).

Qualifiers affect type ordering, with qualified types being preferred when underlying types are otherwise equal. This ensures that type information, like `volatile` access semantics, is preserved across operations. Loads and value copies correctly drop outer storage qualifiers while retaining pointee qualifications.

```mermaid
graph TD
    A[C Declaration] --> B{GrammarLexer};
    B --> C{CParse::parse_type_with_volatile};
    C --> D[TypeSpecifiers];
    C --> E[TypeDeclarator];
    E --> F[TypeModifier (PointerModifier, ArrayModifier)];
    F --> G{kuna_typequal.rs::parse_qualifiers};
    G --> H[Datatype::c_qualifiers];
    H --> I[Datatype::qualified_base];
    I --> J[TypeFactory::get_type_qualified];
    J --> K[Qualified Datatype];

    subgraph "Qualifier Handling"
        G -- "Distinguishes" --> L["volatile int4 *pointer" (pointee volatile)];
        G -- "Distinguishes" --> M["int4 *volatile pointer" (pointer volatile)];
        K -- "Affects" --> N[Datatype::compare (type_order)];
        K -- "Affects" --> O[PrintC (kuna_langc.rs::CSpeller)];
    end
```
**Diagram: Type Qualifier Processing**

Sources:
- [docs/spec/05-types.md:36-47]()
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal.rs]()
- [decompiler/crates/kuna-console/src/grammar/tests.rs:17-33]()
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langc.rs:55-58]()

## 5.4 Float and Value Facts

Phase 5 also computes various value facts over the SSA graph, including circular value ranges, non-zero masks, and consume bits. These facts are consumed by other phases.

Specific actions and modules handle floating-point types and related facts:
- `kuna_floatreg`: Types a value returned in a float register as a float.
- `kuna_floatglobals`: Types a global moved only through float registers as a float.
- `kuna_floatbits`: Ensures a helper operating on a float's bits retains the float type.
- `kuna_varargfloat`: Types a variadic argument passed in a floating-point register as a `double`. This is crucial for correctly interpreting arguments in `...` sections of function calls where no explicit parameter type is available. The `argument_vote` and `argument_requirement` functions in this module determine if a `double` type should be applied based on storage and value characteristics.
- `kuna_bitcast`: Provides utilities for reinterpreting bits as floats, used in `kuna_varargfloat` to check if an integer's bits would reinterpret to a float.

These modules ensure that floating-point values are correctly identified, propagated, and cast where necessary, maintaining semantic integrity.

Sources:
- [docs/spec/05-types.md:9-10]()
- [decompiler/crates/kuna-decomp/src/p5_types/mod.rs:28-30]()
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_varargfloat.rs:1-62]()
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs]()

---

# Page: P6: Variables, Merge and Stack Layout

# P6: Variables, Merge and Stack Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.exe](decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.py](decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.py)
- [decompiler/crates/kuna-cli/tests/conditional_register_lifetimes.rs](decompiler/crates/kuna-cli/tests/conditional_register_lifetimes.rs)
- [decompiler/crates/kuna-cli/tests/contiguous_byte_frame.rs](decompiler/crates/kuna-cli/tests/contiguous_byte_frame.rs)
- [decompiler/crates/kuna-cli/tests/fixtures/contiguous_byte_frame.hex](decompiler/crates/kuna-cli/tests/fixtures/contiguous_byte_frame.hex)
- [decompiler/crates/kuna-cli/tests/fixtures/contiguous_byte_frame.kuna](decompiler/crates/kuna-cli/tests/fixtures/contiguous_byte_frame.kuna)
- [decompiler/crates/kuna-cli/tests/fixtures/contiguous_byte_frame.s](decompiler/crates/kuna-cli/tests/fixtures/contiguous_byte_frame.s)
- [decompiler/crates/kuna-cli/tests/fixtures/loop_cursor.S](decompiler/crates/kuna-cli/tests/fixtures/loop_cursor.S)
- [decompiler/crates/kuna-cli/tests/fixtures/loop_cursor_harness.c](decompiler/crates/kuna-cli/tests/fixtures/loop_cursor_harness.c)
- [decompiler/crates/kuna-cli/tests/loop_cursor_initializer.rs](decompiler/crates/kuna-cli/tests/loop_cursor_initializer.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs](decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/cover.rs](decompiler/crates/kuna-decomp/src/p6_variables/cover.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/funcdata_merge.rs](decompiler/crates/kuna-decomp/src/p6_variables/funcdata_merge.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/kuna_storereach.rs](decompiler/crates/kuna-decomp/src/p6_variables/kuna_storereach.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/kuna_undefinedcopy.rs](decompiler/crates/kuna-decomp/src/p6_variables/kuna_undefinedcopy.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs](decompiler/crates/kuna-decomp/src/p6_variables/merge.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/mod.rs](decompiler/crates/kuna-decomp/src/p6_variables/mod.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/variable.rs](decompiler/crates/kuna-decomp/src/p6_variables/variable.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs](decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap/tests.rs](decompiler/crates/kuna-decomp/src/p6_variables/varmap/tests.rs)
- [decompiler/crates/kuna-decomp/src/substrate/funcdata.rs](decompiler/crates/kuna-decomp/src/substrate/funcdata.rs)
- [decompiler/crates/kuna-decomp/src/substrate/funcdata_op.rs](decompiler/crates/kuna-decomp/src/substrate/funcdata_op.rs)
- [decompiler/crates/kuna-decomp/src/substrate/funcdata_op/tests.rs](decompiler/crates/kuna-decomp/src/substrate/funcdata_op/tests.rs)
- [docs/features/conditional-register-lifetimes/README.md](docs/features/conditional-register-lifetimes/README.md)
- [docs/features/conditional-register-lifetimes/fixture.S](docs/features/conditional-register-lifetimes/fixture.S)
- [docs/features/conditional-register-lifetimes/verify_arm.py](docs/features/conditional-register-lifetimes/verify_arm.py)
- [docs/spec/06-variables-and-merge.md](docs/spec/06-variables-and-merge.md)
- [tests/stages/kuna-calleeprotostack-homeslot.xml](tests/stages/kuna-calleeprotostack-homeslot.xml)

</details>



This page details Phase 6 (P6) of the decompiler pipeline, focusing on the transformation of SSA values into human-readable variables, stack frame recovery, and the underlying merge engine. P6 is crucial for generating high-level code by identifying and consolidating related low-level `Varnode`s into `HighVariable`s, carving out stack frames, and managing variable scope and reachability.

The phase is split into preparatory actions that co-evolve with SSA and types, and a committing merge phalanx that runs after the main simplification loop. This split ensures that variable decisions are made at the appropriate time, allowing for robust simplification before final variable assignment.

## 6.1 HighVariables & Cover

The core artifact of this phase is the `HighVariable` [decompiler/crates/kuna-decomp/src/p6_variables/variable.rs:3-5](). A `HighVariable` represents a single source-level variable, composed of an ordered list of `Varnode`s. Its state, including boolean properties, data-type, name, and `Cover`, is lazily recomputed when marked dirty [decompiler/crates/kuna-decomp/src/p6_variables/variable.rs:40-43](). This lazy recomputation acts as P6's internal feedback mechanism, avoiding full pass re-runs.

The type of a `HighVariable` is determined by the most specialized member type, with type-locked members taking precedence. Naming follows a fixed preference ladder, prioritizing name-locked, unaffected, and persistent names [docs/spec/06-variables-and-merge.md:46-49](). `HighVariable`s are managed within a per-function arena, `HighVariableBank` [decompiler/crates/kuna-decomp/src/p6_variables/variable.rs:190-190](), and are initially created for every `Varnode` by `ActionAssignHigh` [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:111-115]() at the beginning of the merge phalanx.

Overlapping storage pieces of a single symbol are linked using the `VariableGroup` and `VariablePiece` model [decompiler/crates/kuna-decomp/src/p6_variables/variable.rs:20-21](), ensuring that partial reads or writes are correctly associated with the same logical variable.

### Register Parameters and Scope

Register parameters are bound only at the function input. A `Symbol` for a parameter is created by `ScopeLocal::add_param_symbol` [docs/spec/06-variables-and-merge.md:60-60](). If no `Scope` owns the parameter's storage, its map entry is limited to the function's use point, ensuring only input `Varnode`s take the parameter's name. This prevents later writes to the same register from being incorrectly linked to the parameter. This is particularly important for joined registers (e.g., 64-bit integers in 32-bit register pairs) or structs split across registers and the stack [docs/spec/06-variables-and-merge.md:62-79]().

Standalone name or type assertions on parameters update both the scoped `Symbol` and the prototype for subsequent decompilation. The system ensures agreement between the signature and body regarding edited names and types [docs/spec/06-variables-and-merge.md:84-87]().

### Cover

The `Cover` [decompiler/crates/kuna-decomp/src/p6_variables/cover.rs:1-1]() represents the live range of a variable. Two variables can only merge if their `Cover`s do not collide. A `Cover` tracks, per basic block, an interval from a start point to a stop point in the block's op order [docs/spec/06-variables-and-merge.md:106-109](). Interval comparison determines overlap: 0 for no overlap, 1 for boundary touch (allowed for merges), and 2 for real interval overlap [docs/spec/06-variables-and-merge.md:109-111]().

Title: HighVariable and Cover Interaction
```mermaid
graph TD
    subgraph "P6: Variables, Merge and Stack Layout"
        A[Varnode] --> B{ActionAssignHigh};
        B --> C[HighVariableBank];
        C --> D[HighVariable];
        D -- "Lazily recomputes" --> E{Dirty Bits: flagsdirty, typedirty, coverdirty};
        D -- "Ordered list of" --> A;
        D -- "Naming preference" --> F[Name-locked > Unaffected > Persistent > ...];
        D -- "Type derived from" --> G[Most specialized member type];
        D -- "Live range" --> H[Cover];
        H -- "Per basic block interval" --> I[Start Point, Stop Point];
        H -- "Overlap check" --> J{No Overlap, Boundary Touch, Real Overlap};
        D -- "Overlapping storage" --> K[VariableGroup/VariablePiece];
        K -- "Links" --> A;
    end
    subgraph "Funcdata Substrate"
        FD[Funcdata] -- "Owns" --> C;
        FD -- "Owns" --> VNBank[VarnodeBank];
        A -- "Lives in" --> VNBank;
    end
    subgraph "Varmap (Stack Frame Recovery)"
        SL[ScopeLocal] -- "Creates" --> P[Parameter Symbol];
        P -- "Limited to function input" --> D;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style FD fill:#ace,stroke:#333,stroke-width:2px
    style VNBank fill:#ace,stroke:#333,stroke-width:2px
    style SL fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [docs/spec/06-variables-and-merge.md:3-113]()
- [decompiler/crates/kuna-decomp/src/p6_variables/variable.rs:3-5]()
- [decompiler/crates/kuna-decomp/src/p6_variables/variable.rs:40-43]()
- [decompiler/crates/kuna-decomp/src/p6_variables/variable.rs:190-190]()
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:111-115]()
- [decompiler/crates/kuna-decomp/src/p6_variables/variable.rs:20-21]()
- [decompiler/crates/kuna-decomp/src/p6_variables/cover.rs:1-1]()

## Merge Engine

The `Merge` engine [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs:1-3]() is responsible for forming `HighVariable`s from low-level `Varnode`s. It operates by merging `Varnode`s whose `Cover`s do not pairwise intersect. The engine performs both *forced* merges (which may introduce `COPY` operations to resolve problematic `Cover`s) and *speculative* merges (which are abandoned if any `Cover` intersection occurs) [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs:8-11]().

The `Merge` engine interacts with `Funcdata` through the `MergeContext` trait [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs:127-142](), which extends `HighContext` [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs:142-142](). This trait provides the necessary read/write access to `Funcdata`'s IR, `Varnode`s, and `Symbol`s. The `Funcdata` implementation of `MergeContext` [decompiler/crates/kuna-decomp/src/p6_variables/funcdata_merge.rs:70-130]() handles the bridge between the `Merge` engine and the live `Funcdata` instance.

Key actions within the merge process include:
- `ActionAssignHigh`: Assigns initial `HighVariable` objects to each `Varnode` [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:111-115]().
- `ActionMergeRequired`: Handles address-tied merges, partial groups, and markers [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:28-28]().
- `ActionMergeCopy`: Merges `Varnode`s involved in `CPUI_COPY` operations [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:31-31]().
- `ActionDominantCopy`: Processes copy trims [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:32-32]().
- `ActionMergeAdjacent`: Merges adjacent `Varnode`s [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:35-35]().
- `ActionMergeType`: Merges `Varnode`s based on their data-type [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:36-36]().

The `MergeIntersect` [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs:22-22]() component manages the intersection cache, which is critical for efficiently determining `Cover` overlaps during speculative merges.

Title: Merge Engine Data Flow
```mermaid
graph TD
    subgraph "Funcdata (IR Ownership)"
        FD[Funcdata]
        FD -- "Provides access via MergeContext" --> MC[MergeContext Trait];
        FD -- "Owns" --> VB[VarnodeBank];
        FD -- "Owns" --> OB[PcodeOpBank];
        FD -- "Owns" --> BB[BlockGraph];
    end

    subgraph "Merge Engine"
        M[Merge Engine]
        M -- "Drives" --> MC;
        M -- "Forms" --> HV[HighVariable];
        M -- "Uses" --> C[Cover];
        M -- "Manages" --> MI[MergeIntersect (Intersection Cache)];
    end

    subgraph "Actions (Scheduled by UniversalAction)"
        AAH[ActionAssignHigh] --> M;
        AMR[ActionMergeRequired] --> M;
        AMC[ActionMergeCopy] --> M;
        ADC[ActionDominantCopy] --> M;
        AMA[ActionMergeAdjacent] --> M;
        AMT[ActionMergeType] --> M;
    end

    VB -- "Varnodes" --> HV;
    OB -- "PcodeOps" --> C;
    BB -- "Basic Blocks" --> C;
    HV -- "Composed of" --> VB;
    C -- "Determines mergeability" --> M;
    MI -- "Optimizes Cover checks" --> M;

    style FD fill:#ace,stroke:#333,stroke-width:2px
    style VB fill:#ace,stroke:#333,stroke-width:2px
    style OB fill:#ace,stroke:#333,stroke-width:2px
    style BB fill:#ace,stroke:#333,stroke-width:2px
    style MC fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style HV fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style MI fill:#ace,stroke:#333,stroke-width:2px
    style AAH fill:#ace,stroke:#333,stroke-width:2px
    style AMR fill:#ace,stroke:#333,stroke-width:2px
    style AMC fill:#ace,stroke:#333,stroke-width:2px
    style ADC fill:#ace,stroke:#333,stroke-width:2px
    style AMA fill:#ace,stroke:#333,stroke-width:2px
    style AMT fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs:1-3]()
- [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs:8-11]()
- [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs:127-142]()
- [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs:142-142]()
- [decompiler/crates/kuna-decomp/src/p6_variables/funcdata_merge.rs:70-130]()
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:111-115]()
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:28-28]()
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:31-31]()
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:32-32]()
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:35-35]()
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:36-36]()
- [decompiler/crates/kuna-decomp/src/p6_variables/merge.rs:22-22]()

## Explicit and Implied Marking

After `HighVariable` formation, `Varnode`s are marked as either explicit or implied. This marking influences how variables are rendered in the final output.
- `ActionMarkExplicit`: Marks `Varnode`s that are explicitly defined and used.
- `ActionMarkImplied`: Marks `Varnode`s whose existence is implied by context, often for temporary values or intermediate calculations that do not correspond to a distinct source variable.
- `ActionMarkIndirectOnly`: Marks `Varnode`s that are only accessed indirectly [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:34-34]().

These actions are part of the committing merge phalanx and are scheduled after the main simplification loop.

Sources:
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:29-30]()
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs:34-34]()

## ScopeLocal and Varmap Stack Frame Recovery

The `varmap` module [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:1-3]() is responsible for stack-layout recovery. It reconstructs a disjoint cover of named local variables and parameters from the raw `Varnode`s in a function's stack address space.

Key components include:
- `RangeHint` [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:90-127](): Provides partial data-type information for a specific range of bytes on the stack. `RangeHint`s are ordered by signed start, then size, then range-type, then flags, then high-index [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:16-18]().
- `MapState`: Collects and sorts `RangeHint`s, then reconciles data-types by selecting the most specific type for overlapping ranges [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:18-20]().
- `AliasChecker`: A lightweight pointer/alias analyzer.
- `ScopeLocal` [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:212-212](): Represents the function-local symbol scope, managing the mapping of stack `Varnode`s to named local variables.

The recovery process involves:
1. **Hint Collection**: `RangeHint`s are gathered from various sources, including data-type propagation and stack accesses.
2. **Sorting**: `RangeHint`s are sorted using `RangeHint::compare` [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:16-18](), which defines a precise ordering based on start offset, size, and type.
3. **Reconciliation**: `MapState::reconcileDatatypes` [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:18-20]() collapses same-`(start,size,flags)` runs, selecting the most specific data-type and de-duplicating hints.
4. **Alias Checking**: `AliasChecker` identifies potential aliases on the stack.

Title: Stack Frame Recovery with Varmap
```mermaid
graph TD
    subgraph "Funcdata (IR Ownership)"
        FD_VM[Funcdata]
        FD_VM -- "Provides raw Varnodes in stack space" --> VN_VM[Varnode];
    end

    subgraph "Varmap Module"
        VM[varmap Module]
        VM -- "Collects" --> RH[RangeHint];
        RH -- "Ordered by RangeHint::compare" --> MS[MapState];
        MS -- "Sorts and reconciles" --> DT[Disjoint Cover of Named Locals];
        VM -- "Uses" --> AC[AliasChecker];
        VM -- "Manages local scope" --> SL_VM[ScopeLocal];
        SL_VM -- "Maps" --> VN_VM;
        SL_VM -- "Creates" --> LS[Local Symbols];
    end

    VN_VM -- "Input to" --> RH;
    DT -- "Output to" --> LS;

    style FD_VM fill:#ace,stroke:#333,stroke-width:2px
    style VN_VM fill:#ace,stroke:#333,stroke-width:2px
    style VM fill:#ace,stroke:#333,stroke-width:2px
    style RH fill:#ace,stroke:#333,stroke-width:2px
    style MS fill:#ace,stroke:#333,stroke-width:2px
    style DT fill:#ace,stroke:#333,stroke-width:2px
    style AC fill:#ace,stroke:#333,stroke-width:2px
    style SL_VM fill:#ace,stroke:#333,stroke-width:2px
    style LS fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:1-3]()
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:90-127]()
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:16-18]()
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:18-20]()
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:212-212]()

## Store Reachability

The `kuna_storereach` module [decompiler/crates/kuna-decomp/src/p6_variables/kuna_storereach.rs:1-2]() implements the `stackstoreguard` mechanism. This mechanism ensures that every stack byte a guarded indexed store may reach is considered part of a single local variable. This is crucial for correctly representing array accesses or complex pointer arithmetic in the decompiled output.

The `stackstoreguard` analyzes indexed stack byte stores and determines their reach. If a store's pointer is derived from the stack base with constants and bounded indices, its reach is `[base, base + max + 1)`. If the pointer can choose between multiple stack addresses, the reach covers the lowest to the highest possible address [decompiler/crates/kuna-decomp/src/p6_variables/kuna_storereach.rs:10-18]().

The `prepare_hints` function [decompiler/crates/kuna-decomp/src/p6_variables/kuna_storereach.rs:124-129]() coalesces each guarded byte store's bounded reach into a single open array hint. It also allows the open range at every guarded store's base to absorb hints that start within a slot it absorbed. This ensures that a word read within a constant slot swallowed by the range remains part of the same local.

If a frame contains a `LOAD` or `STORE` whose pointer is derived from the stack base but cannot be resolved (e.g., `(&v1 | 4) + i`), the frame is not guarded, and no layout is considered reliable [decompiler/crates/kuna-decomp/src/p6_variables/kuna_storereach.rs:26-31](). In such cases, the analysis may restart with the guard withdrawn (`withdraw_spoiled_guard`).

Sources:
- [decompiler/crates/kuna-decomp/src/p6_variables/kuna_storereach.rs:1-2]()
- [decompiler/crates/kuna-decomp/src/p6_variables/kuna_storereach.rs:10-18]()
- [decompiler/crates/kuna-decomp/src/p6_variables/kuna_storereach.rs:124-129]()
- [decompiler/crates/kuna-decomp/src/p6_variables/kuna_storereach.rs:26-31]()

---

# Page: P7–P8: Regions and Structure Recovery

# P7–P8: Regions and Structure Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/tests/fixtures/pe_void_cookie_multi_exit_x86_64.exe](decompiler/crates/kuna-analysis/tests/fixtures/pe_void_cookie_multi_exit_x86_64.exe)
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive/tests.rs](decompiler/crates/kuna-decomp/src/infra/decompile_drive/tests.rs)
- [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs](decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs)
- [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard/tests.rs](decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard/tests.rs)
- [decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs](decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/prettyprint.rs](decompiler/crates/kuna-decomp/src/p9_emit/prettyprint.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/prettyprint/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/prettyprint/tests.rs)
- [docs/features/void-cookie-check-prototype/analysis.md](docs/features/void-cookie-check-prototype/analysis.md)
- [docs/features/void-cookie-check-prototype/plan.md](docs/features/void-cookie-check-prototype/plan.md)
- [docs/spec/07-regions.md](docs/spec/07-regions.md)
- [docs/spec/08-structuring.md](docs/spec/08-structuring.md)
- [tests/stages/branchflip-negated-guard.xml](tests/stages/branchflip-negated-guard.xml)
- [tests/stages/ghangr-dd-argmatch-to-argument-noea-9e6e8b.xml](tests/stages/ghangr-dd-argmatch-to-argument-noea-9e6e8b.xml)
- [tests/stages/ghangr-ifelseflatten.xml](tests/stages/ghangr-ifelseflatten.xml)
- [tests/stages/ghangr-ite-region-converter-missing-5db28e.xml](tests/stages/ghangr-ite-region-converter-missing-5db28e.xml)
- [tests/stages/ghangr-switchmultipred-memmove.xml](tests/stages/ghangr-switchmultipred-memmove.xml)
- [tests/stages/ghangr-true-1804-dedup-ite-tail-8a690c.xml](tests/stages/ghangr-true-1804-dedup-ite-tail-8a690c.xml)
- [tests/stages/ghangr-who-condensing-opt-reversion-72e518.xml](tests/stages/ghangr-who-condensing-opt-reversion-72e518.xml)
- [tests/stages/regionstructure-seq.xml](tests/stages/regionstructure-seq.xml)

</details>



This page details the P7 and P8 phases of the decompiler pipeline, focusing on how control flow graphs are transformed into high-level structured code constructs like `if`/`else` statements, loops, and `switch` statements. It also covers the handling of stack guards, a security feature.

## 7.1 The Region Graph (angr)

The P7 phase, "Region identification," is responsible for computing the **region tree**, a hierarchical nesting of single-entry subgraphs over a function's basic blocks [docs/spec/07-regions.md:8-10](). This process is derived from angr's `RegionIdentifier` [docs/spec/07-regions.md:11-13](). Unlike other phases, P7 operates on a dedicated arena, `KunaRegionGraph`, which is a mutable digraph mirroring `networkx.DiGraph` [docs/spec/07-regions.md:30-32](). This ensures that the decompiler's primary `BlockGraph` remains unmutated [docs/spec/07-regions.md:29-30]().

Nodes within the `KunaRegionGraph` can be one of four types: `Block` (a basic block), `Multi` (a merged chain of single-out to single-in blocks), `Region` (a wrapper for a collapsed region), or `Dummy` (a synthetic end node) [docs/spec/07-regions.md:35-40]().

Determinism is a key aspect of the region identification process. kuna replaces Python's dict insertion order, used in angr, with a global strict weak order based on `(address, creation-index)` [docs/spec/07-regions.md:42-44](). This `KunaNodeKey` ensures consistent ordering across iterations [docs/spec/07-regions.md:44-45]().

The utility layer for region identification includes several deterministic algorithms:
*   **Back edges**: Identified via an iterative DFS, reporting edges into nodes still on the DFS stack [docs/spec/07-regions.md:60-62]().
*   **Deterministic DFS postorder**: Successors are pushed in ascending order, matching angr's `dfs_postorder_nodes_deterministic` [docs/spec/07-regions.md:63-65]().
*   **Quasi-topological sort**: Uses Tarjan SCC condensation and a topological order over the condensation. Non-trivial SCCs are expanded recursively [docs/spec/07-regions.md:68-73](). A "panic mode" exists for extremely dense SCCs, where back edges are stripped to ensure termination [docs/spec/07-regions.md:75-79]().
*   **Slicing**: `kuna_subgraph_between_nodes` copies a subgraph, cuts edges, and prunes dangling nodes [docs/spec/07-regions.md:80-83]().

Dominators are computed incrementally using the Cooper–Harvey–Kennedy algorithm over the deterministic reverse postorder [docs/spec/07-regions.md:86-87](). `KunaIncrementalDominators` maintains the dominator tree and dominance frontiers, updating them lazily after node set replacements [docs/spec/07-regions.md:89-94](). Inconsistencies are treated as errors, not silent wrong answers [docs/spec/07-regions.md:97-99]().

### Region Graph Construction Flow

The following diagram illustrates the high-level flow of constructing the region graph.

```mermaid
graph TD
    A[Start Region Identification] --> B{Build KunaRegionGraph from Funcdata::bblocks};
    B --> C[Identify Back Edges];
    C --> D[Compute Deterministic DFS Postorder];
    D --> E[Perform Quasi-Topological Sort];
    E --> F[Compute Incremental Dominators];
    F --> G[Apply Slicing Operations];
    G --> H[Generate KunaGraphRegion Tree];
    H --> I[End Region Identification];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
```
Sources:
- [docs/spec/07-regions.md:8-99]()
- [decompiler/crates/kuna-decomp/src/p7_regions/kuna_regiongraph.rs]()

## 7.2 The Region Identifier (angr)

The `KunaRegionIdentifier` [docs/spec/07-regions.md:103-104]() collapses the working graph into a nested `KunaGraphRegion` tree [docs/spec/07-regions.md:104-105](). A `KunaGraphRegion` stores its head, internal subgraph, external successor frontier, cyclic flag, and, for loops, the full graph of edges among loop nodes [docs/spec/07-regions.md:105-108]().

The identifier can be built from the decompiled `bblocks` (read-only) or a synthetic address-only builder for testing [docs/spec/07-regions.md:108-114](). Preprocessing involves keeping the weakly connected component containing the entry address and then building a **supergraph** [docs/spec/07-regions.md:115-117]().

### Stack Guard Handling

The P7 phase also includes transformations for stack guards, specifically for glibc (`-fstack-protector`) and MSVC (`/GS`) [docs/spec/07-regions.md:21-22]().

#### glibc Stack Guard Stripping

The `ActionStripStackGuard` [decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs:53]() action removes the glibc `-fstack-protector` canary epilogue [decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs:1-2](). This involves identifying a `CBRANCH` whose boolean compares two values derived from a `LOAD` of `<base> + 0x28` (the TLS canary slot) [decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs:37-40](). The corrupted-canary branch, which leads to `__stack_chk_fail()`, is removed using `Funcdata::removeBranch`, and the orphaned handler block is collected by `removeUnreachableBlocks` [decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs:40-43]().

The entry-side canary initialization (`slot = *(fs:0x28)`) is also removed by releasing its liveness, allowing `ActionDeadCode` to collect the store, `fs:0x28` LOAD, and TLS-base input [decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs:23-33](). This behavior is controlled by the `option stackguard on|off` setting, which defaults to `on` [decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs:47-48]().

The `ptr_is_canary_slot` function [decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs:75-114]() checks if a `VarnodeId` points to the canary slot by peeling off `COPY`/`CAST` operations and looking for an `INT_ADD` with a constant `0x28` operand. `ptr_is_fs_canary` [decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs:116-162]() further refines this by ensuring the pointer is rooted in the `FS_OFFSET` segment.

#### MSVC Stack Guard Stripping

The `kuna_msvcstackguard` module handles stripping the MSVC `/GS` frame-cookie boilerplate [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs:1-2](). Unlike glibc, MSVC scrambles a global cookie with the stack pointer at entry and checks it at each exit via a call to `__security_check_cookie` [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs:9-21](). The key to detection is the arithmetic: the value passed to the checker is `(K ^ SP) ^ SP`, which cancels to `K` [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs:30-31]().

The `cookie_cancel` logic requires an `INT_XOR` feeding a `CALL` argument, where operands are a stack-pointer-derived `Varnode` and a value produced by a second `INT_XOR` of a non-stack, non-constant operand with a stack-pointer-derived `Varnode` at the *same* frame offset [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs:33-39](). The `stack_pointer_offset` function resolves offsets to the function's entry stack pointer [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs:39-41]().

The `CALL` must be a direct `CPUI_CALL`, its output must have no reader, and exactly one argument may be a cookie cancel [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs:61-68](). The `option msvcstackguard on|off` setting controls this behavior, defaulting to `off` [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs:116-118]().

The stripping process involves recording the call's instruction address and requesting a pipeline restart. During replay, `Heritage::guard_calls` treats ABI output storage at that call as unaffected [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs:78-82](). The `Funcdata::delete_call_specs` and `Funcdata::op_destroy` methods are used to remove the call and its associated `FuncCallSpecs` record [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs:98-100]().

### Stack Guard Stripping Process

```mermaid
graph TD
    A[Start Stack Guard Stripping] --> B{Is glibc stackguard enabled?};
    B -- Yes --> C[Identify glibc canary check (CBRANCH, LOAD fs:0x28)];
    C --> D[Remove canary branch via Funcdata::removeBranch];
    D --> E[Remove orphaned handler block via removeUnreachableBlocks];
    E --> F[Release liveness of entry-side canary init];
    F --> G[ActionDeadCode cleans up init ops];
    B -- No --> H{Is MSVC stackguard enabled?};
    H -- Yes --> I[Identify MSVC cookie check (CALL, XOR arithmetic)];
    I --> J[Record call instruction address];
    J --> K[Request pipeline restart];
    K --> L[During replay: Funcdata::delete_call_specs];
    L --> M[Funcdata::op_destroy];
    M --> N[ActionDeadCode cleans up XOR ops];
    H -- No --> O[No stack guard stripping];
    G --> P[End Stack Guard Stripping];
    N --> P;
    O --> P;
```
Sources:
- [docs/spec/07-regions.md:103-117]()
- [decompiler/crates/kuna-decomp/src/p7_regions/kuna_stackguard.rs:1-53]()
- [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard.rs:1-118]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive/tests.rs:37-71]()
- [decompiler/crates/kuna-decomp/src/p7_regions/kuna_msvcstackguard/tests.rs:1-193]()

## 8.1 Collapse Structuring

The P8 phase, "Structuring," transforms the basic-block CFG into a tree of high-level constructs like `if`/`else`, loops, and `switch` statements [docs/spec/08-structuring.md:8-10](). This phase uses a dedicated arena called `sblocks`, which is a `BlockCopy` mirror of the real basic blocks [docs/spec/08-structuring.md:26-27]().

The primary engine for collapse structuring is `CollapseStructure` [docs/spec/08-structuring.md:43-44](), a direct port of Ghidra's structurer. It repeatedly scans live components and collapses the first subgraph matching a code-structure schema until only one node remains [docs/spec/08-structuring.md:45-47](). The schema cascade in `CollapseStructure::collapse_internal` is **output-determining**, meaning the rule order dictates which structuring wins and which edges become `goto`s [docs/spec/08-structuring.md:47-50]().

The rules are applied in a specific order:
1.  `rule_block_goto`: Wraps already-marked unstructured edges into `BlockMultiGoto`, `BlockIf`-goto, or `BlockGoto` [docs/spec/08-structuring.md:52-55]().
2.  `rule_block_cat`: Concatenates single-out blocks whose successor is single-in into a `BlockList` [docs/spec/08-structuring.md:56-58]().
3.  `rule_block_proper_if`: Forms an if-then structure where a 2-out condition's clause rejoins the other successor [docs/spec/08-structuring.md:59-61]().
4.  `rule_block_if_else`: Forms an if/else structure where both clauses reconverge on the same block [docs/spec/08-structuring.md:62-63]().
5.  `rule_block_while_do`: Handles while-do loops where the condition has one edge looping back [docs/spec/08-structuring.md:64]().
6.  `rule_block_do_while`: Handles do-while loops where the body's out-edge is a back-edge [docs/spec/08-structuring.md:65-66]().
7.  `rule_block_inf_loop`: Identifies infinite loops where a single-out block falls into itself [docs/spec/08-structuring.md:67]().
8.  `rule_block_switch`: Forms a switch structure where cases share a determinable exit block [docs/spec/08-structuring.md:68-74]().

Two rules are deferred to a second scan: `rule_block_if_no_exit` (an if whose clause has no exit) and `rule_case_fallthru` (a case falling through into another) [docs/spec/08-structuring.md:76-78](). `rule_block_or` (`&&`/`||` short-circuit folding) is run *before* all other rules to fold cascading guards into a single compound condition [docs/spec/08-structuring.md:80-83]().

The `guardarm` option (default-off) addresses ties in `rule_block_if_no_exit` by preferring the arm whose first leaf appears earlier in the address space [docs/spec/08-structuring.md:85-103](). This aligns with how unoptimized compilers lay out `if` bodies.

### Control Flow Structuring Rules

```mermaid
graph TD
    A[Start CollapseStructure] --> B{Scan Live Components};
    B --> C{Match rule_block_goto?};
    C -- Yes --> C1[Wrap unstructured edges];
    C -- No --> D{Match rule_block_cat?};
    D -- Yes --> D1[Concatenate single-in/single-out blocks];
    D -- No --> E{Match rule_block_proper_if?};
    E -- Yes --> E1[Form if-then];
    E -- No --> F{Match rule_block_if_else?};
    F -- Yes --> F1[Form if/else];
    F -- No --> G{Match rule_block_while_do?};
    G -- Yes --> G1[Form while-do loop];
    G -- No --> H{Match rule_block_do_while?};
    H -- Yes --> H1[Form do-while loop];
    H -- No --> I{Match rule_block_inf_loop?};
    I -- Yes --> I1[Form infinite loop];
    I -- No --> J{Match rule_block_switch?};
    J -- Yes --> J1[Form switch statement];
    J -- No --> K[No match, continue scan];
    C1 --> B; D1 --> B; E1 --> B; F1 --> B; G1 --> B; H1 --> B; I1 --> B; J1 --> B; K --> B;
    B -- No more matches --> L[Fixpoint reached];
    L --> M{Second Scan for Deferred Rules};
    M --> N[Apply rule_block_if_no_exit];
    M --> O[Apply rule_case_fallthru];
    N --> P[End CollapseStructure];
    O --> P;
```
Sources:
- [docs/spec/08-structuring.md:8-103]()
- [decompiler/crates/kuna-decomp/src/p8_structure/blockaction.rs]()
- [tests/stages/regionstructure-seq.xml:1-82]()
- [tests/stages/ghangr-ifelseflatten.xml:1-76]()
- [tests/stages/ghangr-true-1804-dedup-ite-tail-8a690c.xml:1-97]()
- [tests/stages/ghangr-who-condensing-opt-reversion-72e518.xml:1-97]()

## 8.2 Region Structurer (angr)

The angr Phoenix/SAILR **region structurer** is the primary path for structuring since DIV-12 [docs/spec/08-structuring.md:13-14](). It operates on the `sblocks` arena, similar to `CollapseStructure` [docs/spec/08-structuring.md:26-27](). This structurer is designed to handle more complex control flow patterns, especially those involving loops and `break`/`continue` statements, which are areas where the Ghidra-derived `CollapseStructure` might struggle [tests/stages/regionstructure-seq.xml:33-35]().

The region structurer leverages the `KunaRegionIdentifier` (from P7) to build a region tree over the CFG [tests/stages/regionstructure-seq.xml:8-10](). It then uses this region information to apply structuring schemas, including acyclic-sequence, structural-ITE, and a virtualize-to-goto fallback [tests/stages/regionstructure-seq.xml:10-12]().

One of the key features of the region structurer is its ability to reduce `goto` counts, particularly in cyclic code [tests/stages/regionstructure-seq.xml:33-35](). It aims to produce `goto`-free code for common acyclic shapes, matching the output of Ghidra's structurer in such cases [tests/stages/regionstructure-seq.xml:28-31]().

### Region Structurer Workflow

```mermaid
graph TD
    A[Start Region Structuring] --> B[KunaRegionIdentifier: Build Region Tree];
    B --> C[Seed sblocks graph with basic blocks];
    C --> D{Apply Acyclic-Sequence Schema};
    D --> E{Apply Structural-ITE Schema};
    E --> F{Apply Virtualize-to-Goto Fallback};
    F --> G[Reduce GOTO count];
    G --> H[Output Structured Code];
    style A fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
```
Sources:
- [docs/spec/08-structuring.md:13-14]()
- [tests/stages/regionstructure-seq.xml:8-35]()

## 8.3 Goto-Quality Passes (angr)

A family of passes, almost all angr-derived, focuses on driving the `goto` count and the structure shape toward the source [docs/spec/08-structuring.md:9-10, 14-15](). These passes are registered in `phases.toml` under the `goto-quality` subphase [docs/spec/08-structuring.md:36-37]().

Examples of such passes include:
*   **`dedupitetail`**: This pass (option-gated, default-off) addresses over-duplication by Ghidra's collapse-based structurer. When both arms of a 3-component `if/else` share a maximal common prefix or suffix of leaf blocks that emit identical C code, it hoists that shared run out of the `if` statement, reducing duplication [tests/stages/ghangr-true-1804-dedup-ite-tail-8a690c.xml:15-23]().
*   **`crossjumprevert`**: This pass (option-gated, default-off) reverts Irreducible Statement Condensing (ISC), also known as "cross jumping." When identical tail code is reached from several predecessors and condensed into one shared basic block, `CrossJumpReverter` duplicates the shared tail back into the `goto` source, eliminating the `goto` and label [tests/stages/ghangr-who-condensing-opt-reversion-72e518.xml:7-16]().
*   **`ifelseflatten`**: This pass (option-gated, default-off) ports angr's `IfElseFlattener`. For a 3-component `BlockIf` whose true-clause is statement-terminating and whose else-clause is not, it drops the `else` and re-parents the former else-body as the `if`'s immediate follower [tests/stages/ghangr-ifelseflatten.xml:6-10]().

These passes are crucial for improving the readability and naturalness of the decompiled output by reducing the number of `goto` statements and optimizing the structural representation.

### Goto-Quality Pass Application

```mermaid
graph TD
    A[Start Goto-Quality Passes] --> B{Is dedupitetail enabled?};
    B -- Yes --> C[Identify and hoist shared if/else prefixes/suffixes];
    B -- No --> D{Is crossjumprevert enabled?};
    D -- Yes --> E[Duplicate shared tails to eliminate cross-jump gotos];
    D -- No --> F{Is ifelseflatten enabled?};
    F -- Yes --> G[Flatten if/else with terminating true-clause];
    F -- No --> H[Continue to next pass];
    C --> H; E --> H; G --> H;
    H --> I[End Goto-Quality Passes];
```
Sources:
- [docs/spec/08-structuring.md:9-10, 14-15, 36-37]()
- [tests/stages/ghangr-true-1804-dedup-ite-tail-8a690c.xml:15-23]()
- [tests/stages/ghangr-who-condensing-opt-reversion-72e518.xml:7-16]()
- [tests/stages/ghangr-ifelseflatten.xml:6-10]()

---

# Page: P9: Emission and Output Languages

# P9: Emission and Output Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/tests/fixtures/charsign.c](decompiler/crates/kuna-analysis/tests/fixtures/charsign.c)
- [decompiler/crates/kuna-analysis/tests/fixtures/charsign_aarch64_O2.o](decompiler/crates/kuna-analysis/tests/fixtures/charsign_aarch64_O2.o)
- [decompiler/crates/kuna-analysis/tests/fixtures/charsign_x86_64_clang_O2](decompiler/crates/kuna-analysis/tests/fixtures/charsign_x86_64_clang_O2)
- [decompiler/crates/kuna-analysis/tests/fixtures/charsign_x86_64_gcc_O2](decompiler/crates/kuna-analysis/tests/fixtures/charsign_x86_64_gcc_O2)
- [decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs](decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs)
- [decompiler/crates/kuna-cli/tests/narrow_switch_labels.rs](decompiler/crates/kuna-cli/tests/narrow_switch_labels.rs)
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs](decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs](decompiler/crates/kuna-decomp/src/p2_lift/flow.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/mod.rs](decompiler/crates/kuna-decomp/src/p2_lift/mod.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_1.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/ruleaction_1.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleevote.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleevote.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleevote/tests.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_calleevote/tests.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/coreaction_render.rs](decompiler/crates/kuna-decomp/src/p9_emit/coreaction_render.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_lang.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_lang.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_lang/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_lang/tests.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langrust.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_langrust.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langrust/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_langrust/tests.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_rusttypes.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_rusttypes.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_rusttypes/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_rusttypes/tests.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/mod.rs](decompiler/crates/kuna-decomp/src/p9_emit/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/stringmanage.rs](decompiler/crates/kuna-decomp/src/p9_emit/stringmanage.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/stringmanage/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/stringmanage/tests.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w8_s9_stringmanage_pack.rs](decompiler/crates/kuna-decomp/tests/verify_w8_s9_stringmanage_pack.rs)
- [docs/spec/02-lift-and-flow.md](docs/spec/02-lift-and-flow.md)
- [docs/spec/03-ssa-and-simplification.md](docs/spec/03-ssa-and-simplification.md)
- [docs/spec/09-emission.md](docs/spec/09-emission.md)
- [tests/stages/README.md](tests/stages/README.md)
- [tests/stages/kuna-rust-switch-labels.xml](tests/stages/kuna-rust-switch-labels.xml)

</details>



This page details Phase 9 (P9) of the decompiler pipeline, focusing on the final stages of code generation and presentation. P9 is responsible for transforming the processed intermediate representation (IR) into human-readable source code in target languages like C and Rust. This involves tasks such as inserting necessary casts, managing string literals, applying naming conventions, handling namespaces, deduplicating declarations, and pretty-printing the output.

## Overview of P9

P9 is the emission phase, where the fully analyzed and structured IR is rendered into a target language. The primary goal is presentation: after `ActionSetCasts` [docs/spec/09-emission.md:26-26] the IR is only mutated by inserting print-support operations (CAST, `PTRSUB #0`), never by changing computation [docs/spec/09-emission.md:26-28]. This phase ensures that the generated code is syntactically correct, semantically equivalent to the original binary, and adheres to specified formatting and style guidelines.

Key responsibilities of P9 include:
*   **Cast Insertion**: Adding explicit type casts where necessary for C compatibility.
*   **Token Emission**: Generating a stream of language-specific tokens.
*   **Pretty Printing**: Formatting the token stream for readability.
*   **String Management**: Handling string literals and their representation.
*   **Naming and Namespaces**: Applying naming policies and managing namespace qualifications.
*   **Declaration Deduplication**: Ensuring that variables and types are declared only once.
*   **Output Backends**: Supporting different target languages, notably C and Rust.

P9 carries several sub-decisions configurable via P0 assertions, such as `cast-policy`, `naming-policy`, `literal-format`, `pointer-notation`, `condition-form`, `brace-form`, `warning-style`, `type-definition-preamble`, `constant-address-global`, and `external-refinement` [docs/spec/09-emission.md:29-33].

Sources:
*   [docs/spec/09-emission.md]()

## PrintC Token Emitter

The `PrintC` struct [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:1-1]() is the concrete `PrintLanguage` backend responsible for emitting C-language tokens. It is a port of the upstream `decompiler/cpp/printc.{cc,hh}`. `PrintC` handles the low-level details of converting the IR into a C-compatible token stream, managing operator precedence, associativity, and formatting.

The `PrintC` implementation includes:
*   **Operator-token table**: Defined in `tokens` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:34-35]() and `op_token` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:115-138](), this table specifies precedence, associativity, token type, spacing, and negation cross-links for all C operators. This data is critical for correct parenthesization [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:38-39]().
*   **Keyword and punctuation constants**: Defined in `keywords` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:40-40]().
*   **`PrintCCapability`**: Metadata for registering the C-language backend, including its name (`"c-language"`) and default status [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:90-100]().
*   **`PrintCOptions`**: Manages various C printing options, such as `array_notation` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:66-67]() and `compareform` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:67-68]().
*   **Constant/type formatting**: Functions like `print_char_hex_escape` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:52-52](), `print_unicode` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:53-53](), `format_integer_token` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:54-54](), `format_float_token` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:55-55](), `generic_type_name` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:56-56](), and `generic_function_name` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:57-57]() handle the byte-for-byte formatting of literals and type names.
*   **Opcode to token dispatch**: The `op_emit_kind` [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:59-59]() function maps p-code opcodes to their corresponding C `OpToken` and RPN form (`opBinary`, `opUnary`, `opFunc`, `opTypeCast`).

The `PrintC` emitter uses a Reverse Polish Notation (RPN) driver (`pushOp`, `pushAtom`, `pushVn`, `recurse`, `emitOp`, `emitAtom`, `opBinary`, `opUnary`, `parentheses`) to construct the token stream [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:7-14]().

Sources:
*   [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs]()

## Pretty Printing

Pretty printing is handled by the `prettyprint` module [decompiler/crates/kuna-decomp/src/p9_emit/prettyprint.rs](). This module provides the `Emit` trait and its implementations (`EmitNoMarkup`, `EmitMarkup`) for generating formatted output. It manages indentation, line wrapping, brace styles, and syntax highlighting.

The `Emit` trait defines methods for:
*   Writing tokens and strings.
*   Managing indentation levels (`open_brace_indent`, `close_brace_indent`).
*   Handling line breaks.
*   Applying syntax highlighting (`SyntaxHighlight`).
*   Managing markup provenance for source mapping (`MarkupProvenance`).

The `PrintC` emitter interacts with the `Emit` interface through its `emit_mut()` method [decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs:24-24](), allowing it to control the output formatting.

Sources:
*   [decompiler/crates/kuna-decomp/src/p9_emit/prettyprint.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs]()

## Cast Insertion

Cast insertion is a crucial part of P9, ensuring that the generated C code correctly reflects type conversions and pointer manipulations. The `coreaction_casts` module [decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs]() is responsible for inserting explicit casts into the IR.

Key aspects of cast insertion:
*   **`ActionSetCasts`**: This action inserts casts wherever the merged types of a value and its reader disagree [docs/spec/09-emission.md:64-65]().
*   **Bit Reinterpretation**: A same-width `CAST` between an integer and a 32- or 64-bit float is treated as a bit reinterpretation, not a numeric conversion [docs/spec/09-emission.md:61-62](). For C, this is emitted as an anonymous union compound literal (e.g., `((union { unsigned int from; float to; }){ .from = x }).to`) [docs/spec/09-emission.md:72-73](). For Rust, `f32::from_bits`/`f64::from_bits` or `to_bits()` are used [docs/spec/09-emission.md:75-76]().
*   **Pointee Qualification**: When an access needs a cast for its width, the cast retains the pointee's qualification. Value conversions ignore qualifiers [docs/spec/09-emission.md:15-17]().
*   **Call Return Types**: Special handling exists for calls returning floats that are held as integers by the caller, leading to bit reinterpretation casts [docs/spec/09-emission.md:88-98]().

Several modules within `p9_emit` contribute to cast-related decisions:
*   `kuna_bitcast` [decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs]() handles bit reinterpretation casts.
*   `kuna_castsign` [decompiler/crates/kuna-decomp/src/p9_emit/kuna_castsign.rs]() deals with signed declarations and signedness vetoes.
*   `kuna_castimplied` [decompiler/crates/kuna-decomp/src/p9_emit/kuna_castimplied.rs]() handles casts that C's own conversions already perform.
*   `kuna_castternary` [decompiler/crates/kuna-decomp/src/p9_emit/kuna_castternary.rs]() removes casts performed by conditional arms.
*   `kuna_castwiden` [decompiler/crates/kuna-decomp/src/p9_emit/kuna_castwiden.rs]() removes casts for 64-bit widening that C performs automatically.
*   `kuna_castarith` [decompiler/crates/kuna-decomp/src/p9_emit/kuna_castarith.rs]() ensures pointer arithmetic stays in pointer terms.

Sources:
*   [docs/spec/09-emission.md]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_castsign.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_castimplied.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_castternary.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_castwiden.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_castarith.rs]()

## String Management

The `stringmanage` module [decompiler/crates/kuna-decomp/src/p9_emit/stringmanage.rs]() is responsible for identifying, extracting, and representing string literals in the output. This involves handling various encodings and ensuring correct C/Rust string literal syntax.

The `stringmanage` module likely interacts with analysis passes that identify string data in the binary (e.g., from the `kuna-analysis` tier). During emission, these identified strings are then formatted as appropriate string literals.

Sources:
*   [decompiler/crates/kuna-decomp/src/p9_emit/stringmanage.rs]()

## Naming and Namespaces

Naming conventions and namespace management are handled by modules like `kuna_naming` [decompiler/crates/kuna-decomp/src/p9_emit/kuna_naming.rs]() and `kuna_namespaces` [decompiler/crates/kuna-decomp/src/p9_emit/kuna_namespaces.rs]().

*   **`kuna_naming`**: This module is responsible for generating meaningful names for variables, functions, and other program entities. It considers factors like type information, usage patterns, and user-defined symbols.
*   **`kuna_namespaces`**: This module determines which namespaces should be printed in front of a name, based on the current scope and namespace strategy. This is crucial for generating fully qualified names in languages that support namespaces.

Sources:
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_naming.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_namespaces.rs]()

## Deduplicating Declarations

The `kuna_dedupvardecls` module [decompiler/crates/kuna-decomp/src/p9_emit/kuna_dedupvardecls.rs]() is responsible for ensuring that variable and type declarations appear only once in the generated output. This prevents redundant code and improves readability. This module likely operates by tracking declared entities and suppressing subsequent declarations of the same entity.

Sources:
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_dedupvardecls.rs]()

## Rust Output Backend

Kuna supports Rust as an output language, with specific modules dedicated to generating Rust code.

*   **`kuna_langrust`**: This module [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langrust.rs]() defines the Rust-language policy objects, including its profile and capabilities. It acts as the main entry point for the Rust backend.
*   **`kuna_rusttypes`**: This module [decompiler/crates/kuna-decomp/src/p9_emit/kuna_rusttypes.rs]() handles the spelling of types in Rust. It translates internal type representations into Rust-specific type syntax.
*   **Bit Reinterpretation**: For bit reinterpretation casts, Rust emits `f32::from_bits`/`f64::from_bits`, converting the operand with `as u32`/`as u64` unless its declared type already is that word, or `to_bits()` [docs/spec/09-emission.md:75-77]().

The overall language output plane is managed by `kuna_lang` [decompiler/crates/kuna-decomp/src/p9_emit/kuna_lang.rs](), which defines the `OutputLanguage` trait and `LanguageCapability` for registering different language backends.

Sources:
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langrust.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_rusttypes.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_lang.rs]()
*   [docs/spec/09-emission.md]()

## P9 Data Flow and Key Components

The following diagram illustrates the high-level data flow within P9 and its interaction with other parts of the decompiler.

```mermaid
graph TD
    A[Funcdata (IR)] --> B{P9 Emission Phase};

    subgraph P9 Components
        B --> C[ActionSetCasts];
        C --> D[PrintLanguage (Trait)];
        D --> E[PrintC (C Emitter)];
        D --> F[kuna_langrust (Rust Emitter)];
        E --> G[prettyprint::Emit];
        F --> G;
        G --> H[Output Stream];

        subgraph C-Specific Modules
            E --> E1[kuna_bitcast];
            E --> E2[stringmanage];
            E --> E3[kuna_naming];
            E --> E4[kuna_namespaces];
            E --> E5[kuna_dedupvardecls];
            E --> E6[kuna_ctypes];
        end

        subgraph Rust-Specific Modules
            F --> F1[kuna_rusttypes];
        end

        subgraph Common Language Modules
            D --> D1[kuna_lang];
            D --> D2[kuna_langtypes];
        end
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
    style E fill:#ccf,stroke:#333,stroke-width:1px
    style F fill:#ccf,stroke:#333,stroke-width:1px
    style G fill:#ccf,stroke:#333,stroke-width:1px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style E1 fill:#ddf,stroke:#333,stroke-width:1px
    style E2 fill:#ddf,stroke:#333,stroke-width:1px
    style E3 fill:#ddf,stroke:#333,stroke-width:1px
    style E4 fill:#ddf,stroke:#333,stroke-width:1px
    style E5 fill:#ddf,stroke:#333,stroke-width:1px
    style E6 fill:#ddf,stroke:#333,stroke-width:1px
    style F1 fill:#ddf,stroke:#333,stroke-width:1px
    style D1 fill:#ddf,stroke:#333,stroke-width:1px
    style D2 fill:#ddf,stroke:#333,stroke-width:1px
```
**Diagram: P9 Emission Data Flow**

Sources:
*   [decompiler/crates/kuna-decomp/src/p9_emit/mod.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langrust.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/prettyprint.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/stringmanage.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_naming.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_namespaces.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_dedupvardecls.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_rusttypes.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_lang.rs]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langtypes.rs]()

## P9 Configuration and Options

P9's behavior is highly configurable through P0 assertions, which are managed via the `option` command in the console. These options influence various aspects of the output, from formatting to semantic choices.

```mermaid
graph TD
    A[User Input (CLI/Console)] --> B{P0 Assertion System};
    B --> C[Architecture::options (OptionDatabase)];

    subgraph P9 Configuration Points
        C --> P9_1[option compareform canonical|original];
        C --> P9_2[option arraynotation on|off];
        C --> P9_3[option nocastprinting];
        C --> P9_4[option integerformat];
        C --> P9_5[option nullprinting];
        C --> P9_6[option inplaceops];
        C --> P9_7[option maxlinewidth];
        C --> P9_8[option indentincrement];
        C --> P9_9[option brace-form];
        C --> P9_10[option warning-style];
        C --> P9_11[option type-definition-preamble];
        C --> P9_12[option constant-address-global];
        C --> P9_13[option external-refinement];
    end

    P9_1 --> E[PrintC::op_emit_kind (comparison OpToken selection)];
    P9_2 --> F[PrintCOptions::array_notation (pointer arithmetic vs array notation)];
    P9_3 --> G[Cast Suppression Logic];
    P9_4 --> H[Integer Formatting Logic];
    P9_5 --> I[NULL Printing Logic];
    P9_6 --> J[Compound Assignment Logic];
    P9_7 --> K[Line Wrapping Logic];
    P9_8 --> L[PrettyPrint::Emit::indent_increment];
    P9_9 --> M[Brace Style (e.g., K&R, Allman)];
    P9_10 --> N[Warning Message Style];
    P9_11 --> O[Type Definition Preamble Content];
    P9_12 --> P[Global Address Printing];
    P9_13 --> Q[External Reference Refinement];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style P9_1 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_2 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_3 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_4 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_5 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_6 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_7 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_8 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_9 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_10 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_11 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_12 fill:#ddf,stroke:#333,stroke-width:1px
    style P9_13 fill:#ddf,stroke:#333,stroke-width:1px
    style E fill:#eee,stroke:#333,stroke-width:1px
    style F fill:#eee,stroke:#333,stroke-width:1px
    style G fill:#eee,stroke:#333,stroke-width:1px
    style H fill:#eee,stroke:#333,stroke-width:1px
    style I fill:#eee,stroke:#333,stroke-width:1px
    style J fill:#eee,stroke:#333,stroke-width:1px
    style K fill:#eee,stroke:#333,stroke-width:1px
    style L fill:#eee,stroke:#333,stroke-width:1px
    style M fill:#eee,stroke:#333,stroke-width:1px
    style N fill:#eee,stroke:#333,stroke-width:1px
    style O fill:#eee,stroke:#333,stroke-width:1px
    style P fill:#eee,stroke:#333,stroke-width:1px
    style Q fill:#eee,stroke:#333,stroke-width:1px
```
**Diagram: P9 Configuration Options and Their Effects**

Sources:
*   [docs/spec/09-emission.md]()
*   [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs]()
*   [tests/stages/README.md]()

---

# Page: SLEIGH: Specs, Compiler and Decoder

# SLEIGH: Specs, Compiler and Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-base/src/partmap.rs](decompiler/crates/kuna-base/src/partmap.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_armflowcontext.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_armflowcontext.rs)
- [decompiler/crates/kuna-sleigh/src/globalcontext.rs](decompiler/crates/kuna-sleigh/src/globalcontext.rs)
- [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs](decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs)
- [decompiler/crates/kuna-sleigh/src/sleigh.rs](decompiler/crates/kuna-sleigh/src/sleigh.rs)
- [decompiler/crates/kuna-sleigh/src/slghsymbol.rs](decompiler/crates/kuna-sleigh/src/slghsymbol.rs)
- [decompiler/crates/kuna-sleigh/src/translate.rs](decompiler/crates/kuna-sleigh/src/translate.rs)
- [decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs](decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs)
- [decompiler/crates/kuna-sleigh/tests/combined_decode.rs](decompiler/crates/kuna-sleigh/tests/combined_decode.rs)
- [decompiler/crates/kuna-sleigh/tests/golden_lift.rs](decompiler/crates/kuna-sleigh/tests/golden_lift.rs)
- [decompiler/crates/kuna-sleigh/tests/instruction_mask.rs](decompiler/crates/kuna-sleigh/tests/instruction_mask.rs)
- [notes/aif-gap-performance.md](notes/aif-gap-performance.md)

</details>



This page provides a high-level overview of how kuna handles processor specifications, from their definition to their use in runtime instruction decoding. It introduces the core components involved in translating machine code into an intermediate representation (p-code) and assembly. For detailed information on each component, refer to the linked child pages.

## SLEIGH Runtime and Translate Engine

The `kuna-sleigh` crate implements the SLEIGH runtime and translation engine, responsible for instruction decoding and p-code generation. This engine is a port of Ghidra's `decompiler/cpp/sleigh.{hh,cc}` and related context parsing components [decompiler/crates/kuna-sleigh/src/sleigh.rs:1-2]().

The core of the runtime is the `Sleigh` struct, which combines the processor specification state, a loader for instruction bytes, context values, and reusable arenas for parsing and p-code generation [decompiler/crates/kuna-sleigh/src/sleigh.rs:4-5](). It uses interior mutability for loaders, context state, and caches, allowing translation methods to operate on an immutable `&self` reference [decompiler/crates/kuna-sleigh/src/sleigh.rs:12-14]().

The `Translate` trait defines the interface for disassembly and p-code translation [decompiler/crates/kuna-sleigh/src/translate.rs:1-2](). Implementations of this trait, such as `Sleigh`, expose configuration through `TranslateBase` and manage address spaces via an `AddrSpaceManager` [decompiler/crates/kuna-sleigh/src/translate.rs:4-6]().

### Key Components:

-   **`Sleigh`**: The central structure for managing the SLEIGH specification, loading instruction bytes via the `LoadImage` trait, and performing instruction decoding and p-code generation. It maintains a `ParserContext` for each instruction being parsed [decompiler/crates/kuna-sleigh/src/sleigh.rs:143-172]().
-   **`LoadImage`**: An interface for the SLEIGH engine to read instruction bytes from memory [decompiler/crates/kuna-sleigh/src/loadimage.rs:1-2](). This allows the engine to be decoupled from the specific binary format.
-   **`ContextDatabase` and `ContextCache`**: These manage the address-based decoding context and tracked register values. `ContextInternal` is the concrete implementation storing context in address partitions [decompiler/crates/kuna-sleigh/src/globalcontext.rs:1-3]().
-   **`ParserContext`**: Holds the state maintained while parsing a single instruction, including instruction bytes, local context words, and the constructor tree [decompiler/crates/kuna-sleigh/src/sleigh.rs:143-172]().
-   **`PcodeEmit` and `AssemblyEmit`**: Traits that define how generated p-code operations and assembly text are returned to the application [decompiler/crates/kuna-sleigh/src/translate.rs:131-153]().
-   **Context Scopes**: `ContextScope` and `DecodeContextScope` provide transactional context management for speculative decoding, allowing changes to be rolled back or committed [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:1-2](). This is crucial for handling conditional instruction flows and ensuring correct context propagation.

#### SLEIGH Runtime Data Flow

```mermaid
graph TD
    A[Instruction Bytes] --> B{Sleigh Engine};
    B -- "Reads bytes via LoadImage" --> C[LoadImage];
    B -- "Manages context via ContextDatabase" --> D[ContextDatabase];
    B -- "Parses instruction into ParserContext" --> E[ParserContext];
    E -- "Resolves symbols via SymbolTable" --> F[SymbolTable];
    E -- "Generates P-code" --> G[PcodeEmit];
    E -- "Generates Assembly" --> H[AssemblyEmit];
    D -- "Caches context via ContextCache" --> I[ContextCache];
    J[ContextScope/DecodeContextScope] -- "Manages transactional context" --> D;

    subgraph "kuna-sleigh crate"
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [decompiler/crates/kuna-sleigh/src/sleigh.rs:1-14](), [decompiler/crates/kuna-sleigh/src/translate.rs:1-6](), [decompiler/crates/kuna-sleigh/src/globalcontext.rs:1-3](), [decompiler/crates/kuna-sleigh/src/sleigh.rs:143-172](), [decompiler/crates/kuna-sleigh/src/translate.rs:131-153](), [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:1-2]()

For details, see [SLEIGH Runtime and Translate Engine](#5.1).

## slacomp and Vendored Ghidra Specs

kuna leverages Ghidra's SLEIGH processor specifications, which are defined in `.slaspec`, `.sinc`, and `.cspec` files. These specifications are compiled into a binary `.sla` format using the `slacomp` tool. The compiled `.sla` files are then vendored into the `specs/Ghidra/Processors` directory within the kuna repository.

The `slacomp` tool is essential for converting human-readable SLEIGH specifications into the machine-readable format consumed by the `kuna-sleigh` runtime. This process involves parsing the specification files, building symbol tables, and generating the instruction patterns and p-code templates.

### Specification Files:

-   **`.slaspec`**: The main SLEIGH specification file, defining the instruction set, registers, and p-code semantics.
-   **`.sinc`**: Included files that provide common definitions or specific instruction patterns.
-   **`.cspec`**: Context specification files that define processor context variables and their behavior.

### Vendoring and Testing:

The vendored `.sla` files are critical for kuna's functionality. To ensure fidelity with Ghidra, golden `.sla` parity tests are performed. These tests compare the output of kuna's SLEIGH engine against known good outputs generated by Ghidra, ensuring that the translation process is accurate.

The `golden_lift` tests, for example, replay per-instruction raw p-code lift fixtures generated by a C++ oracle. The Rust SLEIGH runtime must reproduce these dumps byte-for-byte, including handling specific context and error conditions [decompiler/crates/kuna-sleigh/tests/golden_lift.rs:1-17]().

Architecture-specific fixes are often necessary to address discrepancies or improve performance for particular architectures like ARM, SPARC, and RISCV. For instance, a regression test exists to prevent panics related to `ParserContext::expandState` during ARM Thumb-2 instruction decoding [decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs:1-17]().

#### SLEIGH Specification Workflow

```mermaid
graph TD
    A["Natural Language Instruction Set Description"] --> B["SLEIGH Specification Files (.slaspec, .sinc, .cspec)"];
    B --> C["slacomp (SLEIGH Compiler)"];
    C --> D["Compiled .sla File"];
    D --> E["specs/Ghidra/Processors/ (Vendored)"];
    E --> F["kuna-sleigh Runtime"];
    F -- "Instruction Decoding & P-code Generation" --> G["Decompiler Pipeline (kuna-decomp)"];
    E -- "Golden .sla Parity Tests" --> H["Test Harness (e.g., golden_lift.rs)"];
    H -- "Ensures Fidelity" --> F;

    subgraph "Code Entity Space"
        C
        D
        E
        F
        G
        H
    end
```
Sources: [decompiler/crates/kuna-sleigh/tests/golden_lift.rs:1-17](), [decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs:1-17]()

For details, see [slacomp and Vendored Ghidra Specs](#5.2).

---

# Page: SLEIGH Runtime and Translate Engine

# SLEIGH Runtime and Translate Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-base/src/partmap.rs](decompiler/crates/kuna-base/src/partmap.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_armflowcontext.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_armflowcontext.rs)
- [decompiler/crates/kuna-sleigh/src/globalcontext.rs](decompiler/crates/kuna-sleigh/src/globalcontext.rs)
- [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs](decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs)
- [decompiler/crates/kuna-sleigh/src/sleigh.rs](decompiler/crates/kuna-sleigh/src/sleigh.rs)
- [decompiler/crates/kuna-sleigh/src/slghsymbol.rs](decompiler/crates/kuna-sleigh/src/slghsymbol.rs)
- [decompiler/crates/kuna-sleigh/src/translate.rs](decompiler/crates/kuna-sleigh/src/translate.rs)
- [decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs](decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs)
- [decompiler/crates/kuna-sleigh/tests/combined_decode.rs](decompiler/crates/kuna-sleigh/tests/combined_decode.rs)
- [decompiler/crates/kuna-sleigh/tests/golden_lift.rs](decompiler/crates/kuna-sleigh/tests/golden_lift.rs)
- [decompiler/crates/kuna-sleigh/tests/instruction_mask.rs](decompiler/crates/kuna-sleigh/tests/instruction_mask.rs)
- [notes/aif-gap-performance.md](notes/aif-gap-performance.md)
- [specs/Ghidra/Processors/RISCV/data/languages/riscv.rv32d.sinc](specs/Ghidra/Processors/RISCV/data/languages/riscv.rv32d.sinc)
- [specs/Ghidra/Processors/RISCV/data/languages/riscv.rv32f.sinc](specs/Ghidra/Processors/RISCV/data/languages/riscv.rv32f.sinc)
- [specs/Ghidra/Processors/RISCV/data/languages/riscv.rv64d.sinc](specs/Ghidra/Processors/RISCV/data/languages/riscv.rv64d.sinc)
- [specs/Ghidra/Processors/RISCV/data/languages/riscv.table.sinc](specs/Ghidra/Processors/RISCV/data/languages/riscv.table.sinc)
- [tests/golden/vectors/lift/README.md](tests/golden/vectors/lift/README.md)
- [tests/golden/vectors/lift/gh9203-condexe-loopcopy.txt](tests/golden/vectors/lift/gh9203-condexe-loopcopy.txt)

</details>



This page details the SLEIGH runtime and translation engine within `kuna-sleigh`. It covers the core components responsible for instruction decoding, p-code generation, and managing processor context. Key topics include the `Sleigh` decoder, the `Translate` interface, global and local context management, loading instruction bytes, and validating p-code generation against golden vectors.

## The `Sleigh` Decoder

The `Sleigh` struct [decompiler/crates/kuna-sleigh/src/sleigh.rs:1-14]() is the central component for instruction decoding and p-code generation. It encapsulates the processor specification state, a `LoadImage` for fetching instruction bytes, context values, and reusable parser and p-code arenas. The `Sleigh` object manages the entire decoding process, from matching instruction patterns to emitting p-code operations.

The decoding process involves:
1.  **Instruction Fetch**: The `Sleigh` engine uses a `LoadImage` [decompiler/crates/kuna-sleigh/src/sleigh.rs:31]() to retrieve instruction bytes from memory.
2.  **Pattern Matching**: It matches the fetched bytes against patterns defined in the loaded SLEIGH specification. This involves traversing a decision tree built from the `.sla` file.
3.  **Constructor Resolution**: Once a pattern matches, the corresponding constructor is identified. This constructor defines the instruction's semantics and how it translates to p-code.
4.  **Operand Resolution**: Operands within the instruction are resolved, which might involve further pattern matching or context lookups.
5.  **P-code Generation**: The resolved constructor's p-code template is instantiated, generating a sequence of `PcodeOpRaw` operations.

The `Sleigh` struct uses interior mutability for loaders, context state, and caches, allowing translation methods to take `&self` [decompiler/crates/kuna-sleigh/src/sleigh.rs:12-14]().

### `ParserContext`

The `ParserContext` [decompiler/crates/kuna-sleigh/src/sleigh.rs:143-172]() holds the state maintained while parsing a single instruction. This includes:
*   `parsestate`: The overall state of the parse (e.g., `Disassembly` or `Pcode`) [decompiler/crates/kuna-sleigh/src/sleigh.rs:145]().
*   `buf`: A buffer for instruction bytes [decompiler/crates/kuna-sleigh/src/sleigh.rs:149]().
*   `context`: Local context words specific to the current instruction [decompiler/crates/kuna-sleigh/src/sleigh.rs:151]().
*   `contextcommit`: Changes to the global SLEIGH context slated by this instruction [decompiler/crates/kuna-sleigh/src/sleigh.rs:154]().
*   `addr`, `naddr`, `n2addr`: Addresses of the current, next, and instruction after next [decompiler/crates/kuna-sleigh/src/sleigh.rs:157-161]().
*   `state`: A vector of `ConstructState` nodes forming the constructor tree [decompiler/crates/kuna-sleigh/src/sleigh.rs:165]().

The `ConstructState` [decompiler/crates/kuna-sleigh/src/sleigh.rs:67-84]() represents a node in the subconstructor tree, holding information about the matched constructor, its associated varnode handle, child nodes, parent, length, and offset.

### `SymbolWalker` and `SymbolWalkerChange`

During pattern resolution and context changes, `Sleigh` utilizes the `SymbolWalker` trait [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:63-86]() and `SymbolWalkerChange` trait [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:89-97](). These traits provide interfaces for:
*   Traversing operand trees (`push_operand`, `pop_operand`) [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:65-68]().
*   Retrieving resolved constructors and fixed handles [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:70-73]().
*   Accessing address spaces and flow addresses [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:75-82]().
*   Reading instruction and context bits [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:84-85]().
*   Modifying context words and adding context commit records (`set_context_word`, `add_commit`) [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:91-96]().

```mermaid
graph TD
    A[Sleigh::one_instruction / print_assembly] --> B{ParserContext Pool}
    B --> C[ParserContext]
    C --> D[LoadImage::load_fill]
    D -- Instruction Bytes --> C
    C --> E[Pattern Matching Engine]
    E -- Matched Constructor --> F[SymbolWalker]
    F -- Context Bits / Instruction Bits --> C
    F -- Resolved Operands --> G[PcodeBuilder]
    G -- PcodeOps --> H[PcodeEmit::dump]
    F -- Assembly Text --> I[AssemblyEmit::dump]
    C -- Context Commits --> J[ContextDatabase]
    J -- Context Values --> C
```
**Diagram: `Sleigh` Instruction Decoding Flow**

Sources:
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:1-14]()
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:31]()
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:12-14]()
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:143-172]()
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:145]()
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:149]()
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:151]()
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:154]()
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:157-161]()
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:165]()
*   [decompiler/crates/kuna-sleigh/src/sleigh.rs:67-84]()
*   [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:63-86]()
*   [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:89-97]()
*   [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:65-68]()
*   [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:70-73]()
*   [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:75-82]()
*   [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:84-85]()
*   [decompiler/crates/kuna-sleigh/src/slghsymbol.rs:91-96]()

## The `Translate` Interface

The `Translate` trait [decompiler/crates/kuna-sleigh/src/translate.rs:1-4]() defines the core interface for disassembly and p-code translation. `Sleigh` implements this trait, providing methods for:
*   `one_instruction`: Decodes a single instruction and emits its p-code [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:107]().
*   `print_assembly`: Decodes a single instruction and emits its assembly text [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:110]().
*   `one_instruction_with_assembly`: Decodes a single instruction, emitting both p-code and assembly text efficiently [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:113-115](). This method is optimized to avoid redundant image reads and parsing when possible, especially for instructions without context commits or delay slots [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:1-2]().

The `Translate` trait extends `RegisterLookup` and exposes `TranslateBase` configuration [decompiler/crates/kuna-sleigh/src/translate.rs:4-5](). It also manages `AddrSpaceManager` [decompiler/crates/kuna-sleigh/src/translate.rs:5]().

### `PcodeEmit` and `AssemblyEmit`

The `Translate` interface interacts with two primary emission traits:
*   `PcodeEmit`: An abstract class for emitting p-code to an application [decompiler/crates/kuna-sleigh/src/translate.rs:131-133](). The `dump` method [decompiler/crates/kuna-sleigh/src/translate.rs:147-152]() receives individual p-code operations (`OpCode`, output varnode, input varnodes).
*   `AssemblyEmit`: An abstract class for emitting assembly text. Its `dump` method receives the mnemonic and body of the assembly instruction [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:67-69]().

```mermaid
graph TD
    A[Translate Interface] --> B{Sleigh Implementation}
    B --> C[one_instruction(PcodeEmit, Address)]
    B --> D[print_assembly(AssemblyEmit, Address)]
    B --> E[one_instruction_with_assembly(PcodeEmit, AssemblyEmit, Address)]

    C -- PcodeOpRaw --> F[PcodeEmit::dump]
    D -- Mnemonic, Body --> G[AssemblyEmit::dump]
    E -- PcodeOpRaw --> F
    E -- Mnemonic, Body --> G

    subgraph "TranslateBase Configuration"
        H[AddrSpaceManager]
        I[RegisterLookup]
    end
    B --> H
    B --> I
```
**Diagram: `Translate` Interface and Emission**

Sources:
*   [decompiler/crates/kuna-sleigh/src/translate.rs:1-4]()
*   [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:107]()
*   [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:110]()
*   [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:113-115]()
*   [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:1-2]()
*   [decompiler/crates/kuna-sleigh/src/translate.rs:4-5]()
*   [decompiler/crates/kuna-sleigh/src/translate.rs:5]()
*   [decompiler/crates/kuna-sleigh/src/translate.rs:131-133]()
*   [decompiler/crates/kuna-sleigh/src/translate.rs:147-152]()
*   [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:67-69]()

## Global Context and Context Scopes

SLEIGH decoding often depends on processor state that changes dynamically. This state is managed through a global context database and context scopes.

### `ContextDatabase` and `ContextCache`

The `ContextDatabase` [decompiler/crates/kuna-sleigh/src/globalcontext.rs:3-4]() defines the interface for managing address-based decoding context and tracked register values. `ContextInternal` [decompiler/crates/kuna-sleigh/src/globalcontext.rs:4-5]() is a concrete implementation that stores context in address partitions.
*   Context values are stored as `u32` words [decompiler/crates/kuna-sleigh/src/globalcontext.rs:5]().
*   Context variables are identified by byte strings [decompiler/crates/kuna-sleigh/src/globalcontext.rs:6]().
*   `ContextBitRange` [decompiler/crates/kuna-sleigh/src/globalcontext.rs:73-90]() describes a contiguous value packed within one 32-bit context word, specifying its word index, bit range, shift, and mask.

The `ContextCache` [decompiler/crates/kuna-sleigh/src/globalcontext.rs:4-5]() caches the current flow range of context values, improving lookup performance. It fetches values directly from the database even on a cache hit to ensure consistency with direct database changes [decompiler/crates/kuna-sleigh/src/globalcontext.rs:13-16]().

Context updates can be explicit assignments or flowing updates that stop when affected bits are already marked [decompiler/crates/kuna-sleigh/src/globalcontext.rs:8-10]().

### Context Scopes

To handle speculative decoding or temporary context changes, `kuna-sleigh` provides context scopes:
*   `ContextScope` [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:11-15](): Decodes against a private copy of the `ContextDatabase` and `ContextCache`. On drop, it restores the original database and cache unless `commit()` is called [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:11-15](). This is used for broader context changes, registration, or tracked registers.
    *   `protect_variable`: Prevents translation from changing a specific variable within the scope [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:33-41]().
    *   `probe_original`: Temporarily probes the context from before this scope's walk [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:44-55]().
*   `DecodeContextScope` [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:76-80](): Rolls back decoder context commits without copying untouched database entries. It's designed for decode operations and cache policy changes, where the underlying database structure isn't modified [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:73-75]().

```mermaid
graph TD
    A[Sleigh Decoder] --> B{ContextDatabase}
    B -- Reads/Writes --> C[ContextInternal]
    B -- Caches --> D[ContextCache]

    subgraph "Context Scopes"
        E[ContextScope]
        F[DecodeContextScope]
    end

    A -- Speculative Decode --> E
    A -- Temporary Decode --> F

    E -- Private DB/Cache Copy --> C
    E -- Private DB/Cache Copy --> D
    F -- Transactional DB --> C
    F -- Saved Cache --> D

    E -- protect_variable --> D
    F -- protect_variable --> D
```
**Diagram: Global Context and Scopes**

Sources:
*   [decompiler/crates/kuna-sleigh/src/globalcontext.rs:3-4]()
*   [decompiler/crates/kuna-sleigh/src/globalcontext.rs:4-5]()
*   [decompiler/crates/kuna-sleigh/src/globalcontext.rs:5]()
*   [decompiler/crates/kuna-sleigh/src/globalcontext.rs:6]()
*   [decompiler/crates/kuna-sleigh/src/globalcontext.rs:73-90]()
*   [decompiler/crates/kuna-sleigh/src/globalcontext.rs:13-16]()
*   [decompiler/crates/kuna-sleigh/src/globalcontext.rs:8-10]()
*   [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:11-15]()
*   [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:33-41]()
*   [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:44-55]()
*   [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:76-80]()
*   [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:73-75]()

## Load Image

The `LoadImage` trait [decompiler/crates/kuna-sleigh/src/loadimage.rs]() is responsible for providing instruction bytes to the SLEIGH decoder. It abstracts the underlying memory or file system, allowing `Sleigh` to decode instructions without knowing their physical storage.

Key methods of `LoadImage`:
*   `get_file_name`: Returns the name of the file or image [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:24]().
*   `load_fill`: Fills a provided buffer with bytes from the specified address [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:30-44](). This is the primary method `Sleigh` uses to fetch instruction data.
*   `get_arch_type`: Returns the architecture type [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:27]().
*   `adjust_vma`: Adjusts the virtual memory address (VMA) [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:29]().

Implementations of `LoadImage` include:
*   `Bytes` (for testing): A simple in-memory byte array [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:17-21]().
*   `MemImg` (for testing): An in-memory image with a base VMA and byte vector [decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs:41-44]().
*   `MissingImg` (for testing): An image that always returns `DataUnavailError` [decompiler/crates/kuna-sleigh/tests/instruction_mask.rs:58-60]().

```mermaid
graph TD
    A[Sleigh Decoder] --> B{LoadImage Trait}
    B -- load_fill(buffer, address) --> C[Concrete LoadImage Impl]
    C -- Instruction Bytes --> B
    C -- get_file_name() --> B
    C -- get_arch_type() --> B
    C -- adjust_vma() --> B

    subgraph "LoadImage Implementations (Examples)"
        D[Bytes (tests/combined_decode.rs)]
        E[MemImg (tests/arm_neon_vldm_regression.rs)]
        F[MissingImg (tests/instruction_mask.rs)]
    end
    C --> D
    C --> E
    C --> F
```
**Diagram: `LoadImage` Interaction**

Sources:
*   [decompiler/crates/kuna-sleigh/src/loadimage.rs]()
*   [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:24]()
*   [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:30-44]()
*   [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:27]()
*   [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:29]()
*   [decompiler/crates/kuna-sleigh/tests/combined_decode.rs:17-21]()
*   [decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs:41-44]()
*   [decompiler/crates/kuna-sleigh/tests/instruction_mask.rs:58-60]()

## Lift Golden Vectors

To ensure the fidelity of the Rust SLEIGH runtime, `kuna` uses "golden lift fixtures" [tests/golden/vectors/lift/README.md:1-2](). These fixtures contain per-instruction raw p-code lifts emitted by the C++ decompiler's `golden lift` and `golden liftctx` console commands. The Rust SLEIGH runtime must reproduce these fixtures byte-for-byte: decoding the same bytes under the same context and emitting the same p-code operations [tests/golden/vectors/lift/README.md:6-7]().

The `golden_lift.rs` test module [decompiler/crates/kuna-sleigh/tests/golden_lift.rs]() is responsible for loading these fixtures and comparing the p-code generated by the Rust `Sleigh` engine against the expected output.

Fixture format details:
*   Each `.txt` file contains a header with corpus path, SLA path, and lift points [tests/golden/vectors/lift/README.md:39-41]().
*   It includes a `golden liftctx` dump with architecture ID, language ID, SLA file, endianness, context size, address space definitions, and context variable values [tests/golden/vectors/lift/README.md:43-54]().
*   For each lift point, a `golden lift` dump provides:
    *   `insn` lines with address and length [tests/golden/vectors/lift/README.md:58-61]().
    *   P-code operations (`OPNAME`, output varnode, input varnodes) [tests/golden/vectors/lift/README.md:62-65]().
    *   Spaceid pointer constants are normalized to space names [tests/golden/vectors/lift/README.md:66-71]().
    *   Decode failures are recorded with `lifterror` [tests/golden/vectors/lift/README.md:72-78]().

Example of a golden vector test:
The `gh9203-condexe-loopcopy.txt` fixture [tests/golden/vectors/lift/gh9203-condexe-loopcopy.txt:1-103]() tests RISC-V instructions, including floating-point operations like `fcvt.w.s` and `fmv.w.x` [specs/Ghidra/Processors/RISCV/data/languages/riscv.rv32f.sinc:47-61](), and register assignments [specs/Ghidra/Processors/RISCV/data/languages/riscv.table.sinc:1-32]().

```mermaid
graph TD
    A[C++ Decompiler (Oracle)] --> B[golden lift / golden liftctx commands]
    B -- Raw P-code Output --> C[Golden Lift Fixtures (.txt)]

    D[Rust SLEIGH Runtime] --> E[Sleigh::one_instruction]
    E -- Generated P-code --> F[Golden Lift Test Harness]
    F -- Loads --> C
    F -- Compares --> E
    F -- Assertion --> G{Test Result}
    G -- Pass --> H[Fidelity Confirmed]
    G -- Fail --> I[Regression Detected]
```
**Diagram: Golden Lift Vector Validation**

Sources:
*   [tests/golden/vectors/lift/README.md:1-2]()
*   [tests/golden/vectors/lift/README.md:6-7]()
*   [decompiler/crates/kuna-sleigh/tests/golden_lift.rs]()
*   [tests/golden/vectors/lift/README.md:39-41]()
*   [tests/golden/vectors/lift/README.md:43-54]()
*   [tests/golden/vectors/lift/README.md:58-61]()
*   [tests/golden/vectors/lift/README.md:62-65]()
*   [tests/golden/vectors/lift/README.md:66-71]()
*   [tests/golden/vectors/lift/README.md:72-78]()
*   [tests/golden/vectors/lift/gh9203-condexe-loopcopy.txt:1-103]()
*   [specs/Ghidra/Processors/RISCV/data/languages/riscv.rv32f.sinc:47-61]()
*   [specs/Ghidra/Processors/RISCV/data/languages/riscv.table.sinc:1-32]()

---

# Page: slacomp and Vendored Ghidra Specs

# slacomp and Vendored Ghidra Specs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-console/tests/verify_et_rel_sparc_calls.rs](decompiler/crates/kuna-console/tests/verify_et_rel_sparc_calls.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/kuna_bejoin.rs](decompiler/crates/kuna-decomp/src/p4_calls/kuna_bejoin.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/modelrules.rs](decompiler/crates/kuna-decomp/src/p4_calls/modelrules.rs)
- [decompiler/crates/kuna-slacomp/tests/golden/README.md](decompiler/crates/kuna-slacomp/tests/golden/README.md)
- [decompiler/crates/kuna-slacomp/tests/golden/compiler.sha256](decompiler/crates/kuna-slacomp/tests/golden/compiler.sha256)
- [decompiler/crates/kuna-sleigh/tests/arm_coprocessor_selectors.rs](decompiler/crates/kuna-sleigh/tests/arm_coprocessor_selectors.rs)
- [decompiler/crates/kuna-sleigh/tests/sparc_float_to_integer.rs](decompiler/crates/kuna-sleigh/tests/sparc_float_to_integer.rs)
- [specs/Ghidra/Processors/ARM/data/languages/ARM.sinc](specs/Ghidra/Processors/ARM/data/languages/ARM.sinc)
- [specs/Ghidra/Processors/ARM/data/languages/ARMTHUMBinstructions.sinc](specs/Ghidra/Processors/ARM/data/languages/ARMTHUMBinstructions.sinc)
- [specs/Ghidra/Processors/ARM/data/languages/ARMinstructions.sinc](specs/Ghidra/Processors/ARM/data/languages/ARMinstructions.sinc)
- [specs/Ghidra/Processors/Sparc/data/languages/SparcV9.sinc](specs/Ghidra/Processors/Sparc/data/languages/SparcV9.sinc)
- [specs/Ghidra/Processors/Sparc/data/languages/SparcV9_32.cspec](specs/Ghidra/Processors/Sparc/data/languages/SparcV9_32.cspec)
- [specs/Ghidra/Processors/Sparc/data/languages/SparcV9_64.cspec](specs/Ghidra/Processors/Sparc/data/languages/SparcV9_64.cspec)
- [tests/golden/vectors/lift/condexesub.txt](tests/golden/vectors/lift/condexesub.txt)
- [tests/stages/gh6882-sparcstructret.xml](tests/stages/gh6882-sparcstructret.xml)
- [tests/stages/kuna-arm-coprocessor-selectors-be.xml](tests/stages/kuna-arm-coprocessor-selectors-be.xml)
- [tests/stages/kuna-arm-coprocessor-selectors.xml](tests/stages/kuna-arm-coprocessor-selectors.xml)
- [tests/stages/kuna-arm-cpsr-control.xml](tests/stages/kuna-arm-cpsr-control.xml)
- [tests/stages/kuna-arm-cpsr-ge.xml](tests/stages/kuna-arm-cpsr-ge.xml)
- [tests/stages/kuna-sparc-callreturn.xml](tests/stages/kuna-sparc-callreturn.xml)
- [tests/stages/kuna-sparc-double-alignment.xml](tests/stages/kuna-sparc-double-alignment.xml)
- [tests/stages/kuna-sparc-fdtoi.xml](tests/stages/kuna-sparc-fdtoi.xml)
- [tests/stages/kuna-sparc64-fdtoi.xml](tests/stages/kuna-sparc64-fdtoi.xml)

</details>



This page details the SLEIGH compiler (`slacomp`), its role in processing Ghidra's processor specification files (`.slaspec`, `.sinc`, `.cspec`), and how `kuna` ensures fidelity with upstream Ghidra specifications. It covers the golden `.sla` parity tests, the tooling for synchronizing with upstream changes, and specific architectural fixes implemented for ARM, SPARC, and RISCV.

## SLEIGH Compiler (`slacomp`)

The `kuna-slacomp` crate is responsible for compiling SLEIGH processor specifications into a format usable by the `kuna-sleigh` runtime. SLEIGH is Ghidra's domain-specific language for describing instruction sets and their semantics. The compiler processes `.slaspec` files, which define the instruction patterns and their corresponding P-code translations, along with `.sinc` files for instruction definitions and `.cspec` files for compiler-specific information like calling conventions and data organization.

The compilation process involves parsing these specification files and generating an internal representation that the `kuna-sleigh` engine can interpret to lift machine code into P-code.

Sources: [decompiler/crates/kuna-slacomp/tests/golden/README.md:1-10]()

## Vendored Ghidra Processor Specifications

`kuna` vendors a subset of Ghidra's processor specifications, located in the `specs/Ghidra/Processors` directory. This tree contains the `.slaspec`, `.sinc`, and `.cspec` files for various architectures. These files are critical for `kuna` to understand and decompile binaries for these architectures.

The `compiler.sha256` file [decompiler/crates/kuna-slacomp/tests/golden/compiler.sha256]() acts as a manifest, pinning the SHA-256 digest of each decompressed `.sla` element stream produced by Ghidra's C++ `sleigh_opt` compiler. This ensures that `kuna`'s compilation of these specifications matches the upstream Ghidra behavior.

### Specification File Types

*   **`.slaspec`**: The primary SLEIGH specification file, defining the instruction set architecture.
*   **`.sinc`**: Often included by `.slaspec` files, these contain instruction definitions and macros. For example, `ARMinstructions.sinc` [specs/Ghidra/Processors/ARM/data/languages/ARMinstructions.sinc:1-313]() defines various ARM instruction fields and macros. `ARMTHUMBinstructions.sinc` [specs/Ghidra/Processors/ARM/data/languages/ARMTHUMBinstructions.sinc:1-298]() does the same for Thumb instructions.
*   **`.cspec`**: Compiler specification files, defining ABI details such as calling conventions, register usage, stack layout, and data organization. `SparcV9_32.cspec` [specs/Ghidra/Processors/Sparc/data/languages/SparcV9_32.cspec:1-139]() is an example for SPARC 32-bit.

### Diagram: SLEIGH Specification Flow

```mermaid
graph TD
    A["Ghidra/Processors/*.slaspec"] --> B["Ghidra/Processors/*.sinc"]
    A --> C["Ghidra/Processors/*.cspec"]
    B --> D["slacomp (kuna-slacomp)"]
    C --> D
    D --> E["Compiled .sla (internal representation)"]
    E --> F["kuna-sleigh (runtime decoder)"]
    F --> G["P-code Generation"]

    subgraph "Specification Files"
        A
        B
        C
    end

    subgraph "kuna Toolchain"
        D
        E
        F
        G
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [decompiler/crates/kuna-slacomp/tests/golden/README.md:1-10](), [specs/Ghidra/Processors/ARM/data/languages/ARMinstructions.sinc:1-313](), [specs/Ghidra/Processors/ARM/data/languages/ARMTHUMBinstructions.sinc:1-298](), [specs/Ghidra/Processors/Sparc/data/languages/SparcV9_32.cspec:1-139]()

## Golden `.sla` Parity Tests

`kuna` employs a robust testing mechanism to ensure that its `slacomp` produces `.sla` files identical to those generated by Ghidra's C++ `sleigh_opt`. This is achieved through "golden" parity tests.

The `compiler.sha256` file [decompiler/crates/kuna-slacomp/tests/golden/compiler.sha256]() contains SHA-256 hashes of the decompressed `.sla` element streams for a wide range of Ghidra processors. The Rust test suite compiles the corresponding `.slaspec` sources and compares the generated `.sla` digests against these golden hashes. This process does not require a Ghidra installation or C++ toolchain, making it self-contained and reproducible.

The `README.md` in the `golden` directory [decompiler/crates/kuna-slacomp/tests/golden/README.md:1-10]() explicitly states the Ghidra revision used for generating these golden files and provides instructions for their regeneration, which should only occur after a reviewed compiler or upstream spec change.

Sources: [decompiler/crates/kuna-slacomp/tests/golden/compiler.sha256:1-52](), [decompiler/crates/kuna-slacomp/tests/golden/README.md:1-10]()

## Upstream Sync Tooling

The `kuna` project maintains a process for synchronizing its vendored Ghidra specifications with upstream changes. This involves:

1.  **Regeneration of Golden Hashes**: When upstream Ghidra specifications change, or if `slacomp` itself is updated, the golden `compiler.sha256` file needs to be regenerated. This is done by compiling the `.slaspec` files using Ghidra's C++ `sleigh_opt` at a specific revision and updating the SHA-256 manifest. The `README.md` [decompiler/crates/kuna-slacomp/tests/golden/README.md:28-76]() provides a Python script and `diff` commands for this purpose.
2.  **Review and Update**: Any differences identified during regeneration must be reviewed to ensure intentional changes and maintain fidelity. The `README.md` [decompiler/crates/kuna-slacomp/tests/golden/README.md:68-70]() emphasizes reviewing differences before replacing the manifest and recording the changed oracle revision.

This process ensures that `kuna`'s understanding of instruction sets and ABIs remains consistent with Ghidra's.

Sources: [decompiler/crates/kuna-slacomp/tests/golden/README.md:28-76]()

## Architecture-Specific Fixes

While `kuna` strives for Ghidra fidelity, certain architectural nuances or Ghidra behaviors might require specific fixes or adjustments within `kuna`'s implementation or its vendored specifications. These fixes are often identified through regression tests and aim to improve decompilation quality.

### ARM

ARM architecture specifications, such as `ARMinstructions.sinc` [specs/Ghidra/Processors/ARM/data/languages/ARMinstructions.sinc:1-313]() and `ARMTHUMBinstructions.sinc` [specs/Ghidra/Processors/ARM/data/languages/ARMTHUMBinstructions.sinc:1-298](), define instruction patterns and fields. `kuna` includes tests to ensure correct handling of ARM-specific features, such as coprocessor transfers.

For example, the `arm_coprocessor_selectors.rs` test [decompiler/crates/kuna-sleigh/tests/arm_coprocessor_selectors.rs:54-163]() verifies that generic coprocessor transfers (`MCR`/`MRC`) correctly use encoded selectors and live CPU registers. This test iterates through various ARM profiles, endiannesses, and instruction conditions to ensure the P-code generation for these instructions is accurate. The corresponding stage tests `kuna-arm-coprocessor-selectors.xml` [tests/stages/kuna-arm-coprocessor-selectors.xml:1-36]() and `kuna-arm-coprocessor-selectors-be.xml` [tests/stages/kuna-arm-coprocessor-selectors-be.xml:1-36]() assert the correct P-code output for these operations.

### SPARC

SPARC architecture has seen specific fixes, particularly concerning struct returns and floating-point conversions.

#### SPARC Struct Return (`GH-6882`)

The `gh6882-sparcstructret.xml` stage test [tests/stages/gh6882-sparcstructret.xml:1-102]() addresses a Ghidra issue (`GH-6882`) where SPARC struct-return functions with an `unimp N` instruction after a call were mis-handled. The SPARC ABI dictates that a struct-returning function returns to `caller+12`, with `unimp <structsize>` at `caller+8`. Ghidra's default behavior would misclassify the `unimp` as a non-returning indirect call, leading to loss of the function's tail.

`kuna` introduces an `ArchOption` named `sparcstructret` [tests/stages/gh6882-sparcstructret.xml:31-35]() that, when enabled, recognizes this idiom and allows the flow to fall through, recovering the rest of the function. This fix is applied at the "flow-classification" sub-stage (S2).

#### SPARC Floating-Point to Integer Conversions

The `sparc_float_to_integer.rs` test [decompiler/crates/kuna-sleigh/tests/sparc_float_to_integer.rs:1-79]() verifies that floating-point to integer conversions (`fdtoi`, `fqtoi`, `fstox`, `fqtox`) correctly use integer destination widths and encodings. This is crucial for accurate P-code generation and subsequent decompilation. The `compiler.sha256` manifest [decompiler/crates/kuna-slacomp/tests/golden/compiler.sha256:28-30]() explicitly mentions "SPARC fdtoi/fqtoi/fstox/fqtox destination corrections." The `kuna-sparc-fdtoi.xml` stage test [tests/stages/kuna-sparc-fdtoi.xml:1-84]() further validates these corrections.

#### SPARC Relocations

The `verify_et_rel_sparc_calls.rs` test [decompiler/crates/kuna-console/tests/verify_et_rel_sparc_calls.rs:1-75]() ensures that SPARC `ET_REL` (relocatable ELF) binaries correctly resolve instruction relocations. Specifically, it checks that `R_SPARC_WDISP30` calls to local and external functions, and `R_SPARC_HI22`/`R_SPARC_LO10` pairs for data and rodata globals, are correctly resolved to their targets. Without proper handling of SPARC encoders, these would appear as `sub_<addr>` or read from address zero.

### RISCV

RISCV specifications are also part of the vendored Ghidra processors, as indicated by `riscv.ilp32d.slaspec` in the `compiler.sha256` [decompiler/crates/kuna-slacomp/tests/golden/compiler.sha256:41](). This ensures `kuna` can process RISCV binaries.

### Diagram: Architecture-Specific Fixes and Testing

```mermaid
graph TD
    A["Ghidra/Processors/ARM/data/languages/ARMinstructions.sinc"] --> B["kuna-sleigh/tests/arm_coprocessor_selectors.rs"]
    A --> C["tests/stages/kuna-arm-coprocessor-selectors.xml"]
    A --> D["tests/stages/kuna-arm-coprocessor-selectors-be.xml"]

    E["Ghidra/Processors/Sparc/data/languages/SparcV9.sinc"] --> F["tests/stages/gh6882-sparcstructret.xml"]
    E --> G["kuna-sleigh/tests/sparc_float_to_integer.rs"]
    E --> H["tests/stages/kuna-sparc-fdtoi.xml"]
    E --> I["kuna-console/tests/verify_et_rel_sparc_calls.rs"]

    J["Ghidra/Processors/RISCV/data/languages/riscv.ilp32d.slaspec"] --> K["kuna-slacomp/tests/golden/compiler.sha256"]

    subgraph "ARM Specifics"
        B
        C
        D
    end

    subgraph "SPARC Specifics"
        F
        G
        H
        I
    end

    subgraph "RISCV Specifics"
        K
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [decompiler/crates/kuna-sleigh/tests/arm_coprocessor_selectors.rs:54-163](), [tests/stages/kuna-arm-coprocessor-selectors.xml:1-36](), [tests/stages/kuna-arm-coprocessor-selectors-be.xml:1-36](), [tests/stages/gh6882-sparcstructret.xml:1-102](), [decompiler/crates/kuna-sleigh/tests/sparc_float_to_integer.rs:1-79](), [decompiler/crates/kuna-slacomp/tests/golden/compiler.sha256:28-30](), [tests/stages/kuna-sparc-fdtoi.xml:1-84](), [decompiler/crates/kuna-console/tests/verify_et_rel_sparc_calls.rs:1-75](), [decompiler/crates/kuna-slacomp/tests/golden/compiler.sha256:41]()

---

# Page: Console and Harness

# Console and Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-console/src/lib.rs](decompiler/crates/kuna-console/src/lib.rs)

</details>



This page provides a high-level overview of the `decomp_dbg` console, the engine bootstrap process, and the `datatest` harness used for testing. It serves as a parent page, linking to more detailed child pages for specific topics.

The `kuna-console` crate [decompiler/crates/kuna-console/src/lib.rs:1-18]() is central to these functionalities, porting the interactive and test command surfaces from the upstream Ghidra decompiler. This includes the `interface`, `ifaceterm`, and `ifacedecomp` modules, which handle command dispatch, terminal interaction, and all `decomp_dbg` console commands, respectively. It also incorporates the C-declaration parser and the `datatest` runner. The binaries `decomp_dbg` and `decomp_test_dbg` are direct ports, allowing the existing XML datatests and Python harness to drive the Rust engine without modification [decompiler/crates/kuna-console/src/lib.rs:12-15]().

## Console Engine and Commands

The `decomp_dbg` console provides an interactive environment for debugging and inspecting the decompiler's state. It is bootstrapped by the `ConsoleProgram` and utilizes a "stash → flags → gated commit" protocol for managing decompiler options and state. Commands are dispatched through the `ifacedecomp` module [decompiler/crates/kuna-console/src/lib.rs:7](), allowing users to interact with various aspects of the decompiler. The console also includes a C-declaration parser [decompiler/crates/kuna-console/src/lib.rs:9-10]() for defining types and structures, and supports entry selectors for targeting specific functions or code regions. A build stamp mechanism is also integrated.

For a detailed explanation of the console's architecture, command structure, and the bootstrap process, see [Console Engine and Commands](#6.1).

### Console Architecture

```mermaid
graph TD
    A[User Input] --> B("kuna-console::ifaceterm::read_line()")
    B --> C("kuna-console::interface::IfaceStatus::execute_command()")
    C --> D{Command Dispatch}
    D -- "ifacedecomp commands" --> E("kuna-console::ifacedecomp::*")
    D -- "Grammar/C-declaration Parser" --> F("kuna-console::grammar::*")
    E --> G[Decompiler Engine]
    F --> G
    G --> H[Output]

    subgraph "Console Engine"
        C
        D
        E
        F
    end
```
Sources: [decompiler/crates/kuna-console/src/lib.rs:5-10]()

## Testing: Datatests, Stages and Baselines

The `kuna` project employs a robust testing framework centered around `datatests` and `stages` XML cases. These tests are executed by the `decomp_test_dbg` harness [decompiler/crates/kuna-console/src/lib.rs:12](), which drives the Rust decompiler engine using the same command surface as the interactive console. Test results are compared against `baseline.json` and `baseline-stages.json` files to ensure correctness and prevent regressions. The `cargo verify_*` suites provide automated verification, and specialized tools exist for reproducing hangs (`hang-repro`) and testing CLI JSON outputs.

For an in-depth look at the testing methodology, including the structure of `datatests` and `stages` XML, baseline management, and the various verification suites, see [Testing: Datatests, Stages and Baselines](#6.2).

### Datatest Harness Overview

```mermaid
graph TD
    A[tests/datatests/*.xml] --> B("decomp_test_dbg")
    C[tests/stages/*.xml] --> B
    B --> D("kuna-console::ifacedecomp::*")
    D --> E[Decompiler Engine]
    E --> F[Output]
    F --> G("baseline.json")
    F --> H("baseline-stages.json")
    G -- "Comparison" --> I[Test Result]
    H -- "Comparison" --> I
    I --> J("cargo verify_* suites")

    subgraph "Datatest Harness"
        B
        D
        E
        F
        G
        H
        I
    end
```
Sources: [decompiler/crates/kuna-console/src/lib.rs:12-15]()

---

# Page: Console Engine and Commands

# Console Engine and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/tests/fixtures/macho_dup_main](decompiler/crates/kuna-analysis/tests/fixtures/macho_dup_main)
- [decompiler/crates/kuna-analysis/tests/fixtures/macho_dup_main.py](decompiler/crates/kuna-analysis/tests/fixtures/macho_dup_main.py)
- [decompiler/crates/kuna-cli/src/catalog.rs](decompiler/crates/kuna-cli/src/catalog.rs)
- [decompiler/crates/kuna-cli/src/test.rs](decompiler/crates/kuna-cli/src/test.rs)
- [decompiler/crates/kuna-cli/tests/ambiguous_selector_cli.rs](decompiler/crates/kuna-cli/tests/ambiguous_selector_cli.rs)
- [decompiler/crates/kuna-cli/tests/buildstamp_cli.rs](decompiler/crates/kuna-cli/tests/buildstamp_cli.rs)
- [decompiler/crates/kuna-cli/tests/volatile_qualifiers_cli.rs](decompiler/crates/kuna-cli/tests/volatile_qualifiers_cli.rs)
- [decompiler/crates/kuna-console/build.rs](decompiler/crates/kuna-console/build.rs)
- [decompiler/crates/kuna-console/src/assertions.rs](decompiler/crates/kuna-console/src/assertions.rs)
- [decompiler/crates/kuna-console/src/bin/decomp_dbg.rs](decompiler/crates/kuna-console/src/bin/decomp_dbg.rs)
- [decompiler/crates/kuna-console/src/entry_selector.rs](decompiler/crates/kuna-console/src/entry_selector.rs)
- [decompiler/crates/kuna-console/src/grammar.rs](decompiler/crates/kuna-console/src/grammar.rs)
- [decompiler/crates/kuna-console/src/grammar/tests.rs](decompiler/crates/kuna-console/src/grammar/tests.rs)
- [decompiler/crates/kuna-console/src/ifacedecomp.rs](decompiler/crates/kuna-console/src/ifacedecomp.rs)
- [decompiler/crates/kuna-console/src/kuna_buildstamp.rs](decompiler/crates/kuna-console/src/kuna_buildstamp.rs)
- [decompiler/crates/kuna-console/src/kuna_console.rs](decompiler/crates/kuna-console/src/kuna_console.rs)
- [decompiler/crates/kuna-console/tests/verify_assertplane.rs](decompiler/crates/kuna-console/tests/verify_assertplane.rs)
- [decompiler/crates/kuna-console/tests/verify_buildstamp.rs](decompiler/crates/kuna-console/tests/verify_buildstamp.rs)
- [decompiler/crates/kuna-console/tests/verify_entry_selectors.rs](decompiler/crates/kuna-console/tests/verify_entry_selectors.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_volatileload.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_volatileload.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/coreaction_infertypes.rs](decompiler/crates/kuna-decomp/src/p5_types/coreaction_infertypes.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal/tests.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal/tests.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_varargfloat.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_varargfloat.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/mod.rs](decompiler/crates/kuna-decomp/src/p5_types/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/cast.rs](decompiler/crates/kuna-decomp/src/p9_emit/cast.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs](decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langc.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_langc.rs)
- [decompiler/crates/kuna-decomp/src/substrate/dtype.rs](decompiler/crates/kuna-decomp/src/substrate/dtype.rs)
- [decompiler/crates/kuna-harness/src/bin/decomp_test_dbg.rs](decompiler/crates/kuna-harness/src/bin/decomp_test_dbg.rs)
- [decompiler/crates/kuna-harness/tests/verify_buildstamp.rs](decompiler/crates/kuna-harness/tests/verify_buildstamp.rs)
- [docs/spec/05-types.md](docs/spec/05-types.md)
- [tests/cli/ambiguous-selector-suggests-an-unusable-form.json](tests/cli/ambiguous-selector-suggests-an-unusable-form.json)
- [tests/stages/kuna-custom-call-storage.xml](tests/stages/kuna-custom-call-storage.xml)

</details>



This page details the `decomp_dbg` console engine, its bootstrap process, the stash→flags→gated commit protocol for assertions, the `SymbolStream` for entry selection, the `ifacedecomp` commands, the C-declaration grammar, and the build stamp mechanism. It covers how the console interacts with the decompiler's core functionalities and how commands are processed.

## Console Program Bootstrap

The `ConsoleProgram` is the central orchestrator for the `decomp_dbg` console. It manages the decompiler's state, including the loaded binary, the `Architecture` object, and the assertion plane. The bootstrap process involves loading a binary and initializing the `Architecture`.

The `bootstrap_from_file` and `bootstrap_from_raw` functions in `kuna-console/src/engine.rs` are responsible for initializing a `ConsoleProgram`. These functions take the binary path or raw bytes, along with SLEIGH specification roots, to set up the decompiler environment.

```mermaid
graph TD
    A[Start Console] --> B{Load Binary?};
    B -- "From File" --> C[bootstrap_from_file(path, spec_roots)];
    B -- "From Raw Bytes" --> D[bootstrap_from_raw(bytes, spec_roots)];
    C --> E[Initialize ConsoleProgram];
    D --> E;
    E --> F[Initialize Architecture];
    F --> G[Set Default Options];
    G --> H[Console Ready];
```

Title: Console Program Bootstrap Flow
Sources: [decompiler/crates/kuna-console/src/ifacedecomp.rs:75-77](), [decompiler/crates/kuna-console/src/engine.rs]()

The `IfaceDecompData` struct, shared by all decompiler commands, holds the `ConsoleProgram` instance as its `conf` field [decompiler/crates/kuna-console/src/ifacedecomp.rs:110-115](). This `ConsoleProgram` in turn owns the `XmlArchitecture` engine stack.

Sources:
* [decompiler/crates/kuna-console/src/ifacedecomp.rs:75-77]()
* [decompiler/crates/kuna-console/src/ifacedecomp.rs:110-115]()
* [decompiler/crates/kuna-console/src/engine.rs]()

## Stash → Flags → Gated Commit Protocol

The assertion plane in `kuna` allows users to provide facts about the binary that override derived information. This is crucial for correcting decompiler output. The process follows a "stash → flags → gated commit" protocol.

1.  **Stash**: Assertions are initially "stashed" as `Directive` objects within the `ConsoleProgram`. These directives represent user-provided facts like function prototypes, variable renames, or type overrides [decompiler/crates/kuna-console/src/assertions.rs:96-124]().
2.  **Flags**: These stashed directives are then processed and translated into internal flags or modifications to the `Architecture`'s `OptionDatabase`.
3.  **Gated Commit**: The `commit_pending_analysis` method on `ConsoleProgram` acts as a gate. It applies program-scoped assertions immediately after the initial analysis commit [decompiler/crates/kuna-console/tests/verify_assertplane.rs:55-56](). Function-scoped assertions are converted into decompile seeds, and symbol-scoped assertions are applied after a decompile pass, potentially triggering a re-decompilation [decompiler/crates/kuna-console/src/assertions.rs:40-74]().

```mermaid
graph TD
    A[User Input: --assert "directive"] --> B[Parse Directive];
    B --> C[Directive Stashed in ConsoleProgram];
    C --> D{Analysis Commit?};
    D -- "Yes" --> E[apply_program_scoped];
    E --> F{Decompile Function?};
    F -- "Yes" --> G[function_seed (for function-scoped)];
    F -- "Yes" --> H[Decompile Pass];
    H --> I[apply_symbol_scoped (for symbol-scoped)];
    I --> J[Mutated Scope];
    J --> H;
    G --> H;
    E --> K[Updated Architecture/Funcdata];
    K --> L[Output C Code];
```

Title: Assertion Protocol Flow
Sources:
* [decompiler/crates/kuna-console/src/assertions.rs:96-124]()
* [decompiler/crates/kuna-console/src/assertions.rs:40-74]()
* [decompiler/crates/kuna-console/tests/verify_assertplane.rs:55-56]()

## SymbolStream and Entry Selectors

The `SymbolStream` is a mechanism for selecting program entries (functions, data) based on various criteria. `EntrySelector` is an enum that defines the different ways an entry can be selected: by name, by address, or by a numeric ID [decompiler/crates/kuna-console/src/entry_selector.rs]().

The `ConsoleProgram::resolve_entry` method takes an `EntrySelector` and returns the corresponding `ProgramEntry` [decompiler/crates/kuna-console/src/entry_selector.rs:100-102](). This is used by commands like `decompile` to specify which function to process.

```mermaid
graph TD
    A[User Input] --> B{Entry Selector};
    B -- "Name (e.g., 'main')" --> C[EntrySelector::Name];
    B -- "Address (e.g., 0x1000)" --> D[EntrySelector::Address];
    B -- "Numeric ID (e.g., 1)" --> E[EntrySelector::Numeric];
    C --> F[ConsoleProgram::resolve_entry];
    D --> F;
    E --> F;
    F --> G[ProgramEntry];
    G --> H[Decompiler Commands];
```

Title: Entry Selection Flow
Sources:
* [decompiler/crates/kuna-console/src/entry_selector.rs]()
* [decompiler/crates/kuna-console/src/entry_selector.rs:100-102]()

## `ifacedecomp` Commands

The `ifacedecomp` module (`kuna-console/src/ifacedecomp.rs`) ports the decompiler-specific console commands from Ghidra. These commands interact with the decompiler engine, often reading or modifying its state. Each command is an implementation of `IfaceCommandAction` and accesses shared data through `IfaceDecompData` [decompiler/crates/kuna-console/src/ifacedecomp.rs:16-24]().

Key commands include:

*   `load file`: Loads a binary into the decompiler.
*   `decompile`: Decompiles a selected function.
*   `print C`: Prints the C output of the current function.
*   `parse line`: Parses a C declaration.
*   `set option`: Sets a decompiler option.

Many commands rely on the `Architecture`-level integration layer, which is still under development. For these, `engine_unavailable` is called, providing a faithful error message indicating the missing C++ entry point [decompiler/crates/kuna-console/src/ifacedecomp.rs:65-73]().

The `kuna_console.rs` module extends these with `kuna`-specific commands, primarily related to the phase model and assertions:

*   `phase list`: Lists decompiler stages and their membership [decompiler/crates/kuna-console/src/kuna_console.rs:19-20]().
*   `phase map`: Resolves an action/rule group to its stage [decompiler/crates/kuna-console/src/kuna_console.rs:21-22]().
*   `phase catalog`: Emits the LLM-settable assertion catalog as JSON [decompiler/crates/kuna-console/src/kuna_console.rs:23-28]().
*   `functions`: Emits the canonical executable function inventory [decompiler/crates/kuna-console/src/kuna_console.rs:29-30]().
*   `kassert`: Validates and routes typed assertions [decompiler/crates/kuna-console/src/kuna_console.rs:31-37]().

```mermaid
graph TD
    A[IfaceCommandAction] --> B{execute(IfaceStatus)};
    B --> C[dcp_mut/dcp_ref];
    C --> D[IfaceDecompData];
    D -- "conf" --> E[ConsoleProgram];
    E -- "arch_mut()" --> F[Architecture];
    F -- "set_kuna_option" --> G[OptionDatabase];
    D -- "fd" --> H[Funcdata];
    H --> I[Decompiler Pipeline];
    B -- "Engine Unavailable" --> J[Error Message];
```

Title: IfaceDecomp Command Execution
Sources:
* [decompiler/crates/kuna-console/src/ifacedecomp.rs:16-24]()
* [decompiler/crates/kuna-console/src/ifacedecomp.rs:65-73]()
* [decompiler/crates/kuna-console/src/kuna_console.rs:19-37]()

## Grammar and C-Declaration Parser

The `grammar` module (`kuna-console/src/grammar.rs`) implements a C-declaration parser. This parser is used by console commands like `parse line` and by the assertion plane to interpret C-style type declarations and function prototypes.

The parser is a hand-ported recursive-descent implementation of the `grammar.y` semantics from Ghidra. It includes:

*   **Lexer**: `GrammarLexer` and `GrammarToken` handle tokenization, including integers, char constants, comments, and multi-character tokens like `...` and `::` [decompiler/crates/kuna-console/src/grammar.rs:13-19]().
*   **Parser**: `CParse` implements the recursive-descent logic for C declarations, specifiers, declarators, pointers, arrays, and function prototypes [decompiler/crates/kuna-console/src/grammar.rs:20-24]().
*   **AST**: `TypeDeclarator`, `TypeSpecifiers`, and `TypeModifier` represent the Abstract Syntax Tree of the parsed C declarations [decompiler/crates/kuna-console/src/grammar.rs:25-28]().

The parser uses a `TypeFactory` to construct `Datatype` objects and a `DataOrg` struct to provide context about the default data space (address size, word size) [decompiler/crates/kuna-console/src/grammar.rs:71-87]().

```mermaid
graph TD
    A[C Declaration String] --> B[GrammarLexer];
    B --> C[GrammarToken Stream];
    C --> D[CParse (Recursive Descent Parser)];
    D --> E[TypeDeclarator / TypeSpecifiers / TypeModifier (AST)];
    E -- "build_type" --> F[TypeFactory];
    F --> G[Datatype Object];
    E -- "get_prototype" --> H[PrototypePieces];
    H --> I[FuncProto];
```

Title: C-Declaration Parsing Flow
Sources:
* [decompiler/crates/kuna-console/src/grammar.rs:13-28]()
* [decompiler/crates/kuna-console/src/grammar.rs:71-87]()
* [decompiler/crates/kuna-console/src/grammar/tests.rs:37-61]()
* [decompiler/crates/kuna-decomp/src/substrate/dtype.rs:1-5]()
* [decompiler/crates/kuna-decomp/src/p5_types/coreaction_infertypes.rs:55-101]()

## Build Stamp

The build stamp mechanism (`kuna-console/src/kuna_buildstamp.rs`) is used to embed build-time information into the `kuna` binaries and to track the provenance of data generated by child processes. This is particularly important for ensuring consistency in CI/CD pipelines and for debugging.

The `kuna_buildstamp::PARENT_ENV` environment variable is used to pass build stamp information from a parent process (e.g., `kuna-cli`) to a child process (e.g., `decomp_dbg`) [decompiler/crates/kuna-cli/src/catalog.rs:36-39](). The child process then reports its own build stamp, allowing for verification of the toolchain used.

```mermaid
graph TD
    A[Parent Process (kuna-cli)] --> B{Set ENV: KUNA_BUILDSTAMP_PARENT};
    B --> C[Spawn Child Process (decomp_dbg)];
    C --> D[Child Process Reads KUNA_BUILDSTAMP_PARENT];
    D --> E[Child Process Generates Own Build Stamp];
    E --> F[kuna_buildstamp::report];
    F --> G[Log/Verify Build Information];
```

Title: Build Stamp Mechanism
Sources:
* [decompiler/crates/kuna-console/src/kuna_buildstamp.rs]()
* [decompiler/crates/kuna-cli/src/catalog.rs:36-39]()

---

# Page: Testing: Datatests, Stages and Baselines

# Testing: Datatests, Stages and Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/tests/fixtures/cryptoconst_x86_64](decompiler/crates/kuna-analysis/tests/fixtures/cryptoconst_x86_64)
- [decompiler/crates/kuna-analysis/tests/fixtures/cryptoconst_x86_64.c](decompiler/crates/kuna-analysis/tests/fixtures/cryptoconst_x86_64.c)
- [decompiler/crates/kuna-cli/src/crypto.rs](decompiler/crates/kuna-cli/src/crypto.rs)
- [decompiler/crates/kuna-cli/src/cryptosig.rs](decompiler/crates/kuna-cli/src/cryptosig.rs)
- [decompiler/crates/kuna-cli/tests/crypto_cli.rs](decompiler/crates/kuna-cli/tests/crypto_cli.rs)
- [decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs](decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs)
- [decompiler/crates/kuna-cli/tests/option_name_cli.rs](decompiler/crates/kuna-cli/tests/option_name_cli.rs)
- [decompiler/crates/kuna-cli/tests/subcommand_help.rs](decompiler/crates/kuna-cli/tests/subcommand_help.rs)
- [decompiler/crates/kuna-decomp/src/infra/action/tests.rs](decompiler/crates/kuna-decomp/src/infra/action/tests.rs)
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs](decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs](decompiler/crates/kuna-decomp/src/p2_lift/flow.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/mod.rs](decompiler/crates/kuna-decomp/src/p2_lift/mod.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/mod.rs](decompiler/crates/kuna-decomp/src/p9_emit/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs)
- [decompiler/crates/kuna-decomp/tests/integration.rs](decompiler/crates/kuna-decomp/tests/integration.rs)
- [decompiler/crates/kuna-decomp/tests/print_b5_boolless.rs](decompiler/crates/kuna-decomp/tests/print_b5_boolless.rs)
- [decompiler/crates/kuna-decomp/tests/signed_float_trunc.rs](decompiler/crates/kuna-decomp/tests/signed_float_trunc.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w10_condexe_structure_adversarial.rs](decompiler/crates/kuna-decomp/tests/verify_w10_condexe_structure_adversarial.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w10_implied_vars_adversarial.rs](decompiler/crates/kuna-decomp/tests/verify_w10_implied_vars_adversarial.rs)
- [decompiler/crates/kuna-decomp/tests/verify_w10_merge_casts.rs](decompiler/crates/kuna-decomp/tests/verify_w10_merge_casts.rs)
- [docs/re-needs/crypto-constant-finder.md](docs/re-needs/crypto-constant-finder.md)
- [docs/spec/02-lift-and-flow.md](docs/spec/02-lift-and-flow.md)
- [docs/spec/03-ssa-and-simplification.md](docs/spec/03-ssa-and-simplification.md)
- [docs/spec/09-emission.md](docs/spec/09-emission.md)
- [skills/kuna/SKILL.md](skills/kuna/SKILL.md)
- [tests/datatests/boolless.xml](tests/datatests/boolless.xml)
- [tests/hang-repro/README.md](tests/hang-repro/README.md)
- [tests/hang-repro/escaped_locals](tests/hang-repro/escaped_locals)
- [tests/hang-repro/escaped_locals.c](tests/hang-repro/escaped_locals.c)
- [tests/stages/README.md](tests/stages/README.md)
- [tests/stages/ghangr-returndup.xml](tests/stages/ghangr-returndup.xml)
- [tests/stages/kuna-signed-float-trunc.xml](tests/stages/kuna-signed-float-trunc.xml)
- [tests/stages/kuna-signed-float-trunc64.xml](tests/stages/kuna-signed-float-trunc64.xml)

</details>



This page details the testing infrastructure for the kuna decompiler, focusing on `tests/datatests` and `tests/stages` XML test cases, the `baseline.json` and `baseline-stages.json` files, the `decomp_test_dbg` harness, `cargo verify_*` suites, hang-reproducers, and CLI JSON tests. This system ensures the decompiler's correctness and fidelity against Ghidra's output and tracks specific issues.

## Datatests and Stages XML Cases

The core of kuna's functional testing relies on XML-based test cases located in `tests/datatests` and `tests/stages`. These files define specific scenarios for the decompiler, including byte chunks, console scripts, and string-matching assertions.

### `tests/datatests`

The `tests/datatests` directory contains general functional tests. These tests are run using `make test` or directly via `decompiler/target/release/kuna test --datatests`. The expected output for these tests is stored in `docs/baseline.json`.

### `tests/stages`

The `tests/stages` directory is dedicated to stage-model issue test cases. These are derived from real decompiler issues, demonstrating how a fix can be implemented through kuna's stage model, which involves named sub-stage decision points controlled by P0 assertions. These tests use a separate baseline file, `docs/baseline-stages.json`, to avoid interfering with the main `docs/baseline.json`. They are executed with `make test-stages` or `decompiler/target/release/kuna test --datatests --datatests-dir tests/stages --baseline docs/baseline-stages.json`.

Each XML test case in `tests/stages` follows specific conventions [tests/stages/README.md:25-35]():
- It must be a standard `<decompilertest>` containing bytechunks, a console script, and `<stringmatch>` assertions.
- A leading comment must document:
    - The upstream issue it derives from (e.g., `GH-<n>`).
    - The stage/sub-stage that owns the decision.
    - The P0 assertion exercised (e.g., an `option ...` command).
    - Which assertions prove the bug reproduces with the default pipeline and which prove the stage-level intervention fixes it.

A test case that requires patching decompiler *behavior* rather than exposing a decision is considered a negative result for the stage model and does not belong in `tests/stages` [tests/stages/README.md:36-38]().

**Example Stage-Model Test Cases:**

| File | Issue | Stage / Sub-stage | P0 Assertion |
|---|---|---|---|
| `gh558-compareform.xml` | [GH-558]() | S3 simplification quiescence (`canonicalcompare`) → S9 presentation (`presentcompare`) | `option compareform canonical\|original` |
| `gh558-arraynotation.xml` | [GH-558]() (secondary) | S9 literal/format policy (pointer notation) | `option arraynotation on\|off` |
| `gh2786-unaryspacing.xml` | [GH-2786]() | S9 surface (adjacent sign tokens) | default-flip (DIV-1) |
| `gh8471-thumbfuncptr.xml` | [GH-8471]() | S5 const-pointer (Thumb mode bit) | `option thumbfuncptr on\|off` |
| `gh6990-returnpair.xml` | [GH-6990]() | S4 trial finalization (return-register join) | `option returnpair pair\|single` |
| `gh8817-v850indbranch.xml` | [GH-8817]() | S2 flow classification → switch model | `option v850indirectbranch on\|off` |
| `gh9001-hcs12brn.xml` | [GH-9001]() | S1 decode-table (HCS12 spec-fix, no option) | SLEIGH `:BRN rel8` consumes its operand |
| `gh7418-x86-call-rel16-mask.xml` | [GH-7418]() | S1 decode / S2 p-code lift (x86 spec-fix, no option) | SLEIGH `rel16` masks tempEIP to low 16 bits (32/16-bit) |

Sources:
- [tests/stages/README.md:1-84]()
- [docs/spec/09-emission.md:31-32]()
- [docs/spec/03-ssa-and-simplification.md:29-30]()
- [docs/spec/02-lift-and-flow.md:74-75]()
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:63-71]()
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs:71-77]()

### Diagram: Datatest and Stage Test Flow

```mermaid
graph TD
    A[Test Case XML] --> B{Test Type?};
    B -- "General" --> C[tests/datatests/*.xml];
    B -- "Stage Model Issue" --> D[tests/stages/*.xml];

    C --> E[kuna test --datatests];
    D --> F[kuna test --datatests --datatests-dir tests/stages];

    E --> G[docs/baseline.json];
    F --> H[docs/baseline-stages.json];

    G -- "Compare Output" --> I[Test Harness];
    H -- "Compare Output" --> I;

    I -- "Match" --> J[Test Pass];
    I -- "Mismatch" --> K[Test Fail];

    subgraph "Baseline Management"
        G -- "Save Baseline" --> L[kuna test --datatests --save-baseline docs/baseline.json];
        H -- "Save Baseline" --> M[kuna test --datatests --datatests-dir tests/stages --save-baseline docs/baseline-stages.json];
    end
```
Sources:
- [tests/stages/README.md:11-23]()

## `decomp_test_dbg` Harness

The `decomp_test_dbg` harness is a specialized testing tool within the kuna CLI. It's used for debugging and verifying decompiler output against expected baselines. This harness is invoked by the `kuna test` subcommand.

The `kuna test` subcommand supports several options for managing datatests:
- `--datatests`: Enables running datatests.
- `--datatests-dir <PATH>`: Specifies the directory containing the datatests.
- `--baseline <PATH>`: Specifies the baseline file to compare against.
- `--save-baseline <PATH>`: Saves the current output as the new baseline.

The `decomp_test_dbg` harness is responsible for:
1. Loading the specified test cases (XML files).
2. Executing the decompiler with the parameters defined in the XML.
3. Capturing the decompiler's output.
4. Comparing the output against the baseline file.
5. Reporting successes or failures.

This harness is crucial for maintaining the fidelity of the decompiler's output, especially when changes are made to the underlying p-code lifting, SSA construction, or emission phases. For instance, the `PrintC` module, which is responsible for C-language token emission, has its fidelity tested against C++ `emitOp`/`emitAtom`/`parentheses` logic using `rpn_*` tests [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:13-15]().

Sources:
- [tests/stages/README.md:11-23]()
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs:13-15]()

## `cargo verify_*` Suites

Beyond the XML datatests, kuna employs `cargo verify_*` test suites for more specific and often lower-level verification. These are Rust integration tests that directly interact with the decompiler's internal APIs.

Examples of `cargo verify_*` suites include:
- `verify_w10_merge_casts.rs`: Verifies the merging of casts, likely related to the P9 emission phase and `ActionSetCasts` [docs/spec/09-emission.md:25-26]().
- `verify_w10_implied_vars_adversarial.rs`: Tests adversarial scenarios for implied variables.
- `verify_w10_condexe_structure_adversarial.rs`: Focuses on conditional execution structuring in adversarial conditions, which is part of the P3 SSA and simplification phase [docs/spec/03-ssa-and-simplification.md:21-22]().

These tests are typically located in `decompiler/crates/kuna-decomp/tests/` and are run as part of the standard `cargo test` command. They provide fine-grained control over specific decompiler components and are essential for ensuring the correctness of complex algorithms like SSA construction (`Heritage`) and the simplification fixpoint [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs:1-12]().

Sources:
- [decompiler/crates/kuna-decomp/tests/verify_w10_merge_casts.rs]()
- [decompiler/crates/kuna-decomp/tests/verify_w10_implied_vars_adversarial.rs]()
- [decompiler/crates/kuna-decomp/tests/verify_w10_condexe_structure_adversarial.rs]()
- [docs/spec/09-emission.md:25-26]()
- [docs/spec/03-ssa-and-simplification.md:21-22]()
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs:1-12]()

## Hang-Reproducers (`hang-repro`)

The `tests/hang-repro` directory contains specific test cases designed to reproduce known decompiler hangs or infinite loops. These are critical for identifying and fixing stability issues. A hang-repro test typically includes:
- A C source file (e.g., `escaped_locals.c`).
- The compiled binary (e.g., `escaped_locals`).
- A `README.md` explaining the hang and how to reproduce it.

These tests are often run manually or as part of a dedicated CI pipeline to ensure that previously fixed hangs do not re-emerge. The ability to reliably reproduce a hang is the first step in diagnosing and resolving it.

Sources:
- [tests/hang-repro/README.md]()
- [tests/hang-repro/escaped_locals.c]()
- [tests/hang-repro/escaped_locals]()

## CLI JSON Tests

The kuna CLI also includes tests that verify the behavior of its subcommands, particularly those that output JSON. These tests ensure that the CLI's output format and content are correct and consistent.

Examples include:
- `subcommand_help.rs`: Verifies the help output for various subcommands.
- `mapped_flow_boundary.rs`: Tests the `funcboundflow` option, which controls whether flow is truncated at known function entries [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:130-134]().
- `option_name_cli.rs`: Checks how options are parsed and applied via the CLI.
- `crypto_cli.rs`: Tests the `crypto` subcommand, which is backed by analyzers in `kuna-analysis` [decompiler/crates/kuna-cli/src/crypto.rs](). This subcommand might involve identifying cryptographic constants or patterns in binaries [docs/re-needs/crypto-constant-finder.md]().

These tests are typically located in `decompiler/crates/kuna-cli/tests/` and ensure the CLI acts as a reliable interface to the decompiler's capabilities.

Sources:
- [decompiler/crates/kuna-cli/tests/subcommand_help.rs]()
- [decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs]()
- [decompiler/crates/kuna-cli/tests/option_name_cli.rs]()
- [decompiler/crates/kuna-cli/tests/crypto_cli.rs]()
- [decompiler/crates/kuna-cli/src/crypto.rs]()
- [docs/re-needs/crypto-constant-finder.md]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:130-134]()

### Diagram: CLI JSON Test Flow

```mermaid
graph TD
    A[CLI Command] --> B{Subcommand?};
    B -- "help" --> C[kuna --help];
    B -- "option" --> D[kuna --option ...];
    B -- "crypto" --> E[kuna crypto ...];
    B -- "mapped-flow-boundary" --> F[kuna decompile --option funcboundflow=true ...];

    C --> G[subcommand_help.rs];
    D --> H[option_name_cli.rs];
    E --> I[crypto_cli.rs];
    F --> J[mapped_flow_boundary.rs];

    G -- "Assert Output" --> K[JSON Output Verification];
    H -- "Assert Output" --> K;
    I -- "Assert Output" --> K;
    J -- "Assert Output" --> K;

    K -- "Match" --> L[Test Pass];
    K -- "Mismatch" --> M[Test Fail];

    subgraph "Code Entities"
        G -- "Uses" --> N[kuna-cli/src/main.rs];
        H -- "Uses" --> N;
        I -- "Uses" --> O[kuna-cli/src/crypto.rs];
        J -- "Uses" --> P[kuna-decomp/src/infra/decompile_drive.rs::funcbound_flow_enabled];
    end
```
Sources:
- [decompiler/crates/kuna-cli/tests/subcommand_help.rs]()
- [decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs]()
- [decompiler/crates/kuna-cli/tests/option_name_cli.rs]()
- [decompiler/crates/kuna-cli/tests/crypto_cli.rs]()
- [decompiler/crates/kuna-cli/src/crypto.rs]()
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs:130-134]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [decompiler/crates/kuna-wasm/src/lib.rs](decompiler/crates/kuna-wasm/src/lib.rs)
- [decompiler/crates/kuna-wasm/src/study_tests.rs](decompiler/crates/kuna-wasm/src/study_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/web-integration.md](docs/web-integration.md)
- [integrations/web/README.md](integrations/web/README.md)
- [integrations/web/build.sh](integrations/web/build.sh)
- [integrations/web/decompile/base64.js](integrations/web/decompile/base64.js)
- [integrations/web/decompile/index.html](integrations/web/decompile/index.html)
- [integrations/web/index.html](integrations/web/index.html)
- [integrations/web/kuna-web.js](integrations/web/kuna-web.js)
- [integrations/web/kuna-worker-client.js](integrations/web/kuna-worker-client.js)
- [integrations/web/kuna-worker.js](integrations/web/kuna-worker.js)
- [integrations/web/test/cdp-client-startup.mjs](integrations/web/test/cdp-client-startup.mjs)
- [integrations/web/test/cdp-client.mjs](integrations/web/test/cdp-client.mjs)
- [integrations/web/test/glue.mjs](integrations/web/test/glue.mjs)
- [integrations/web/test/parity.mjs](integrations/web/test/parity.mjs)
- [integrations/web/test/worker-errors.mjs](integrations/web/test/worker-errors.mjs)
- [integrations/web/test/worker.mjs](integrations/web/test/worker.mjs)

</details>



This page provides a high-level overview of how Kuna integrates with other systems, specifically focusing on its WebAssembly (WASM) front-end for web browsers and its plugin for Ghidra. These integrations allow Kuna to be used in diverse environments, from a standalone command-line tool to an interactive web application or a powerful Ghidra extension.

For detailed information on each integration, please refer to their respective child pages:
- [WebAssembly and Web UI](#7.1) — Covers the `kuna-wasm` crate, WASI shim, virtual filesystem, web UI components, testing, and deployment.
- [Ghidra Integration](#7.2) — Explains the `KunaDecompiler` extension, the remote provider protocol, and end-to-end testing with `ghidra_sim`.

## WebAssembly and Web UI

Kuna offers a fully client-side web decompiler that runs directly in a web browser using WebAssembly (WASM). This integration is powered by the `kuna-wasm` crate [decompiler/crates/kuna-wasm/src/lib.rs:1-30](), which compiles the core decompiler engine to `wasm32-wasip1` target. The web application leverages a pure-JavaScript WASI shim to provide a POSIX-like virtual filesystem, allowing the WASM module to read binary files and SLEIGH specifications without modification to the core engine [docs/web-integration.md:29-36]().

The web UI, located in `integrations/web/`, provides a rich interactive experience, including a landing page, a development visualization (`/dev-viz/`), and the main decompiler application (`/decompile/`) [integrations/web/README.md:9-11](). The decompiler application allows users to open ELF, PE, or Mach-O binaries, view decompiled code (C or Rust), assembly, bytes, and stack frames. It also supports renaming, retyping, notes, byte patching, and even collaborative editing sessions without a backend server [integrations/web/README.md:11-12, 40-45]().

The build process for the web front-end involves compiling the `kuna-wasm` crate, assembling static assets, and bundling SLEIGH specifications. The site is deployed to GitHub Pages, ensuring that the latest version is always accessible [integrations/web/README.md:63-65]().

For details, see [WebAssembly and Web UI](#7.1).

### WebAssembly Architecture Overview

The following diagram illustrates the high-level architecture of the WebAssembly integration.

```mermaid
graph TD
    User["User's Browser"] --> WebUI["Web UI (integrations/web/decompile/index.html)"]
    WebUI --> KunaWorkerClient["kuna-worker-client.js"]
    KunaWorkerClient --> WebWorker["Web Worker (kuna-worker.js)"]
    WebWorker --> WASI_Shim["@bjorn3/browser_wasi_shim"]
    WASI_Shim --> KunaWasm["kuna_wasm.wasm (decompiler/crates/kuna-wasm)"]
    KunaWasm --> VirtualFS["Virtual Filesystem (in-memory)"]
    VirtualFS --> BinaryFile["User-uploaded Binary"]
    VirtualFS --> SleighSpecs["SLEIGH Specs (specs/)"]

    subgraph BuildProcess
        direction LR
        RustToolchain["Rust Toolchain"] --> CompileWasm["cargo build --target wasm32-wasip1 -p kuna-wasm"]
        CompileWasm --> KunaWasm
        SleighCompiler["slacomp"] --> SleighSpecs
        WebAssets["integrations/web/assets/"] --> StaticSite["Static Site (integrations/web/dist/)"]
        KunaWasm --> StaticSite
        SleighSpecs --> StaticSite
    end

    StaticSite --> GitHubPages["GitHub Pages (kuna.noelo.org)"]
    GitHubPages --> User

    style KunaWasm fill:#f9f,stroke:#333,stroke-width:2px
    style SleighSpecs fill:#f9f,stroke:#333,stroke-width:2px
    style BinaryFile fill:#f9f,stroke:#333,stroke-width:2px
    style WASI_Shim fill:#f9f,stroke:#333,stroke-width:2px
    style KunaWorkerClient fill:#f9f,stroke:#333,stroke-width:2px
    style WebWorker fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [docs/web-integration.md:8-12, 29-36](), [integrations/web/README.md:11-12, 40-45](), [decompiler/crates/kuna-wasm/src/lib.rs:1-30](), [integrations/web/build.sh:38-39](), [integrations/web/kuna-web.js:10-12, 26-33](), [integrations/web/decompile/index.html:1-51]()

## Ghidra Integration

Kuna also provides an integration with Ghidra, allowing it to be used as an alternative decompiler within the Ghidra environment. This integration is handled by the `kuna-ghidra` crate [docs/agents.md:20](). The `KunaDecompiler` extension facilitates communication between Ghidra and the Kuna engine.

The integration relies on a remote provider protocol, enabling Ghidra to send decompilation requests to Kuna and receive results. To ensure the fidelity and correctness of this integration, end-to-end oracle tests, known as `ghidra_sim` tests, are used. These tests drive the full decompile-process wire protocol in-process against real vendored ELFs, comparing Kuna's output with expected results and monitoring quality metrics [integrations/web/test/parity.mjs:1-18](), [.github/workflows/tests.yml:136-149]().

For details, see [Ghidra Integration](#7.2).

### Ghidra Integration Overview

The following diagram illustrates the interaction between Ghidra and the Kuna decompiler.

```mermaid
graph TD
    GhidraGUI["Ghidra GUI"] --> GhidraDecompilerInterface["Ghidra Decompiler Interface"]
    GhidraDecompilerInterface --> KunaDecompilerExtension["KunaDecompiler Extension (kuna-ghidra)"]
    KunaDecompilerExtension --> RemoteProviderProtocol["Remote Provider Protocol"]
    RemoteProviderProtocol --> KunaEngine["Kuna Decompiler Engine (kuna-decomp)"]
    KunaEngine --> SleighSpecs["SLEIGH Specs (specs/)"]
    KunaEngine --> BinaryAnalysis["Binary Analysis (kuna-analysis)"]

    subgraph Testing
        direction LR
        GhidraSimTests["ghidra_sim E2E Oracle Tests"] --> RemoteProviderProtocol
        GhidraSimTests --> KunaEngine
    end

    style KunaEngine fill:#f9f,stroke:#333,stroke-width:2px
    style SleighSpecs fill:#f9f,stroke:#333,stroke-width:2px
    style BinaryAnalysis fill:#f9f,stroke:#333,stroke-width:2px
    style KunaDecompilerExtension fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [docs/agents.md:20](), [integrations/web/test/parity.mjs:1-18](), [.github/workflows/tests.yml:136-149]()

---

# Page: WebAssembly and Web UI

# WebAssembly and Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [decompiler/crates/kuna-wasm/src/lib.rs](decompiler/crates/kuna-wasm/src/lib.rs)
- [decompiler/crates/kuna-wasm/src/study_tests.rs](decompiler/crates/kuna-wasm/src/study_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/web-integration.md](docs/web-integration.md)
- [integrations/web/README.md](integrations/web/README.md)
- [integrations/web/assets/img/kuna-mark.svg](integrations/web/assets/img/kuna-mark.svg)
- [integrations/web/build.sh](integrations/web/build.sh)
- [integrations/web/decompile/app.js](integrations/web/decompile/app.js)
- [integrations/web/decompile/base64.js](integrations/web/decompile/base64.js)
- [integrations/web/decompile/decompile.css](integrations/web/decompile/decompile.css)
- [integrations/web/decompile/help.js](integrations/web/decompile/help.js)
- [integrations/web/decompile/index.html](integrations/web/decompile/index.html)
- [integrations/web/decompile/rail.js](integrations/web/decompile/rail.js)
- [integrations/web/decompile/render-c.js](integrations/web/decompile/render-c.js)
- [integrations/web/decompile/stack-frame.js](integrations/web/decompile/stack-frame.js)
- [integrations/web/decompile/strings-view.js](integrations/web/decompile/strings-view.js)
- [integrations/web/decompile/wrap-c.js](integrations/web/decompile/wrap-c.js)
- [integrations/web/decompile/xrefs-view.js](integrations/web/decompile/xrefs-view.js)
- [integrations/web/dev-viz/app.js](integrations/web/dev-viz/app.js)
- [integrations/web/dev-viz/community.json](integrations/web/dev-viz/community.json)
- [integrations/web/dev-viz/dev-viz.css](integrations/web/dev-viz/dev-viz.css)
- [integrations/web/dev-viz/generate.py](integrations/web/dev-viz/generate.py)
- [integrations/web/dev-viz/index.html](integrations/web/dev-viz/index.html)
- [integrations/web/index.html](integrations/web/index.html)
- [integrations/web/kuna-web.js](integrations/web/kuna-web.js)
- [integrations/web/kuna-worker-client.js](integrations/web/kuna-worker-client.js)
- [integrations/web/kuna-worker.js](integrations/web/kuna-worker.js)
- [integrations/web/test/cdp-client-startup.mjs](integrations/web/test/cdp-client-startup.mjs)
- [integrations/web/test/cdp-client.mjs](integrations/web/test/cdp-client.mjs)
- [integrations/web/test/decompile-browser.mjs](integrations/web/test/decompile-browser.mjs)
- [integrations/web/test/decompile-strings.mjs](integrations/web/test/decompile-strings.mjs)
- [integrations/web/test/decompile-wrap.mjs](integrations/web/test/decompile-wrap.mjs)
- [integrations/web/test/dev-viz.mjs](integrations/web/test/dev-viz.mjs)
- [integrations/web/test/glue.mjs](integrations/web/test/glue.mjs)
- [integrations/web/test/parity.mjs](integrations/web/test/parity.mjs)
- [integrations/web/test/worker-errors.mjs](integrations/web/test/worker-errors.mjs)
- [integrations/web/test/worker.mjs](integrations/web/test/worker.mjs)

</details>



This page details the implementation of Kuna's web-based user interface, which leverages WebAssembly (WASM) to run the decompiler engine directly in the browser. It covers the `kuna-wasm` crate, the WASI shim and virtual filesystem, the JavaScript glue code, the structure of the web UI, development visualization, build processes, browser tests, and GitHub Pages deployment.

## Kuna-wasm Crate and WASI Shim

The core of Kuna's web integration is the `kuna-wasm` crate [decompiler/crates/kuna-wasm/src/lib.rs:1-10](). This crate provides a WebAssembly target for the Kuna decompiler engine, allowing it to run client-side in a web browser. The key enabler for this is the use of WASI (WebAssembly System Interface) [docs/web-integration.md:10-11]().

Kuna's engine interacts with the outside world primarily through `std::fs` path reads for loading target binaries (`LoadImage`) and SLEIGH specifications (`.sla`, `.pspec`, `.cspec`, `.ldefs`) [docs/web-integration.md:27-29](). WASI provides a POSIX-like filesystem abstraction that can be backed by preopened directories populated from memory by the JavaScript host [docs/web-integration.md:30-32](). This design choice means the core decompiler engine, including `kuna-base`, `kuna-num`, `kuna-sleigh`, `kuna-decomp`, `kuna-analysis`, and `kuna-console`, compiles to `wasm32-wasip1` with zero source code changes [docs/web-integration.md:34-37]().

The `kuna-wasm` crate wraps the engine's in-process path, specifically `kuna_console::engine::bootstrap_from_image` and the `decompile_func_full_with_override_dyn` loop, into a minimal CLI that reads inputs from the virtual filesystem and outputs JSON/C to stdout [decompiler/crates/kuna-wasm/src/lib.rs:3-7](). It reuses the shared decompile-project core (`kuna_console::project`) for artifact builders, which was moved from `kuna-cli` to be accessible by `wasm32-wasip1` [decompiler/crates/kuna-wasm/src/lib.rs:8-11]().

The `run_request` function [decompiler/crates/kuna-wasm/src/lib.rs:140-148]() is the primary entry point for executing commands within the WASM module. It takes a `Request` struct [decompiler/crates/kuna-wasm/src/lib.rs:97-107]() containing the binary path, spec root, command, arguments, mode, language, and assertions. Commands supported include `List`, `DecompileAll`, `DecompileName`, `DecompileAddr`, `Project`, `Inspect`, `Read`, `Xrefs`, and `Strings` [decompiler/crates/kuna-wasm/src/lib.rs:70-93]().

### WASI vs. Wasm-bindgen

The decision to use WASI over `wasm32-unknown-unknown` with `wasm-bindgen` was strategic. While `wasm-bindgen` offers a cleaner JS-native API, it lacks a filesystem. Adopting it would necessitate refactoring the engine's spec and image loading to accept byte buffers, which would be significant "engine surgery" [docs/web-integration.md:39-42](). WASI allows the engine to remain untouched, preserving its integrity and simplifying maintenance [docs/web-integration.md:42-43]().

```mermaid
graph TD
    subgraph "Browser Environment"
        A[Web UI (JavaScript)] --> B(KunaWorkerClient)
        B --> C(Web Worker)
        C --> D[WASI Shim (JavaScript)]
        D --> E[kuna_wasm.wasm Module]
    end

    subgraph "kuna_wasm.wasm Module"
        E --> F[kuna-wasm Crate]
        F --> G[kuna_console::engine::bootstrap_from_image]
        F --> H[kuna_console::project::decompile_targets]
        F --> I[std::fs::read (Virtual Filesystem)]
    end

    subgraph "Virtual Filesystem"
        I --> J[Binary Data (from UI)]
        I --> K[SLEIGH Specs (from UI)]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
**Title: WebAssembly and WASI Interaction**
Sources: [docs/web-integration.md:10-43](), [decompiler/crates/kuna-wasm/src/lib.rs:1-11]()

## Worker and JavaScript Glue

The `kuna-wasm` module runs within a dedicated Web Worker to prevent synchronous `wasi.start()` calls from blocking the UI thread [docs/web-integration.md:11-12](). The `KunaWorkerClient` [integrations/web/kuna-worker-client.js]() handles communication with this worker.

The `integrations/web/kuna-web.js` file acts as the primary JavaScript glue, orchestrating the loading of the WASM module and managing interactions between the UI and the decompiler engine. It passes commands and arguments to the WASM module, including the selected mode and output language [docs/web-integration.md:102-109]().

The web UI automatically selects a decompilation mode (`aggressive`, `reliable`, or `fast`) based on the uploaded binary's byte length [integrations/web/README.md:57-61](). This policy is owned by the Rust front-end, ensuring consistency with the CLI [integrations/web/README.md:61-62](). Similarly, the output language (`auto`, `C`, or `Rust`) is resolved by the engine, not by JavaScript, to prevent policy drift [docs/web-integration.md:102-109]().

Cancellation of an operation (inventory, function decompilation, or project export) is handled by terminating the Worker, rather than sending a message. A new Worker is then created for subsequent operations [integrations/web/README.md:50-55]().

## Decompile App UI

The main decompiler application is located at `/decompile/` [docs/web-integration.md:10](). Its `index.html` [integrations/web/decompile/index.html]() defines the page structure, while `app.js` [integrations/web/decompile/app.js]() manages the UI logic, DOM manipulation, and interaction with the `kuna-wasm` worker.

The UI provides several views and features:
*   **Function List**: Displays an inventory of functions, which can be filtered [integrations/web/decompile/app.js:58]().
*   **Code Pane**: Shows the decompiled C or Rust code [integrations/web/decompile/app.js:65]().
*   **Assembly Pane**: Displays the corresponding assembly instructions [integrations/web/decompile/app.js:65]().
*   **Bytes View**: Presents the raw bytes of the binary [integrations/web/decompile/app.js:66]().
*   **Stack Frame**: Visualizes the function's stack layout [integrations/web/decompile/app.js:66]().
*   **Explain Panel**: Provides explanations for selected elements [integrations/web/decompile/app.js:63]().
*   **Renaming/Retyping**: Users can rename variables and functions, and change their types [integrations/web/decompile/app.js:30-33]().
*   **Byte Patching**: Allows modification of binary bytes [integrations/web/decompile/app.js:30-33]().
*   **Cross-references**: Shows callers, callees, and data references [integrations/web/decompile/xrefs-view.js]().
*   **Strings List**: Lists string literals and their usage [integrations/web/decompile/strings-view.js]().
*   **Collaboration**: Supports real-time collaborative editing with other users via WebRTC and BroadcastChannel [integrations/web/README.md:11]().

The UI also includes a "Show hints" feature (`?student=true`) for educational purposes, providing tips and hover cards [integrations/web/README.md:11]().

```mermaid
graph TD
    A[integrations/web/decompile/index.html] --> B[integrations/web/decompile/app.js]
    B --> C[KunaWorkerClient]
    C --> D[Web Worker]
    D --> E[kuna_wasm.wasm]

    subgraph "UI Components (app.js)"
        F[Function List]
        G[Code Pane]
        H[Assembly Pane]
        I[Bytes View]
        J[Stack Frame]
        K[Explain Panel]
        L[Renaming/Retyping]
        M[Byte Patching]
        N[Cross-references]
        O[Strings List]
        P[Collaboration Module]
    end

    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    B --> M
    B --> N
    B --> O
    B --> P

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
```
**Title: Decompiler UI Architecture**
Sources: [integrations/web/decompile/index.html](), [integrations/web/decompile/app.js](), [integrations/web/README.md:11]()

## Development Visualization (`/dev-viz/`)

The `/dev-viz/` page [integrations/web/README.md:10]() provides a development record, visualizing phase activity, commit cadence, option provenance, DecBench evidence, and the autonomous improvement loop. This visualization is generated from tracked repository evidence at build time [integrations/web/README.md:10]().

The `integrations/web/dev-viz/generate.py` script exports git history and other metadata into `data.json`, which is then rendered by `integrations/web/dev-viz/app.js` to create interactive charts [integrations/web/README.md:10]().

## Build and Browser Tests

The web UI is built using `integrations/web/build.sh` [integrations/web/README.md:29](). This script compiles the `kuna-wasm` crate for `wasm32-wasip1` and assembles the static site into the `dist/` directory. It also includes an optional step to run `wasm-opt -Oz` to significantly shrink the WASM module size [integrations/web/build.sh:30-31](), [docs/web-integration.md:115-116]().

The build process also involves compiling all SLEIGH specs using `make specs` [integrations/web/README.md:28](), as the web demo lazily fetches the necessary `.sla` files at runtime [docs/web-integration.md:117-118]().

Automated tests for the web integration are crucial for ensuring functionality and parity with the native build. These tests are run as part of the CI workflow (`.github/workflows/pages.yml`) [integrations/web/README.md:64-66]().

Key tests include:
*   **`parity.mjs`**: This Node.js script [integrations/web/test/parity.mjs]() verifies two main aspects:
    1.  The WASM decompiler runs correctly client-side under Node's WASI preview1, using a virtual filesystem [integrations/web/test/parity.mjs:3-6]().
    2.  Its output is byte-identical to the native `kuna_wasm` build, confirming the WASM port's fidelity [integrations/web/test/parity.mjs:7-9]().
    It runs `list`, `decompile`, `project`, `inspect`, `read`, `xrefs`, and `strings` commands over various fixtures (x86-64 ELFs, AArch64 objects) and diffs the native vs. WASM output [integrations/web/test/parity.mjs:10-17]().
*   **`worker.mjs`**: Tests the browser Worker boundary [integrations/web/test/worker.mjs]().
*   **`worker-errors.mjs`**: Tests worker startup error handling [integrations/web/test/worker-errors.mjs]().
*   **`dev-viz.mjs`**: Tests the development evidence snapshot [integrations/web/test/dev-viz.mjs]().
*   **`decompile-*.mjs`**: A suite of tests for various modules within the `/decompile/` study view, including rendering, wrapping, session management, byte handling, learning features, grouping, and collaboration [integrations/web/test/decompile-render.mjs]().

These tests use a minimal Chrome DevTools Protocol driver (`cdp-client.mjs`) [integrations/web/test/cdp-client.mjs]() to launch headless Chrome, open pages, evaluate JavaScript, and interact with the UI for end-to-end testing.

## GitHub Pages Deployment

The web demo is hosted on GitHub Pages at `kuna.noelo.org` [integrations/web/README.md:68](). The deployment is managed by the `.github/workflows/pages.yml` workflow [integrations/web/README.md:64-66]().

This workflow is triggered on pushes to `main` that affect `integrations/web/`, `decompiler/`, or `specs/` directories, or on manual dispatch [integrations/web/README.md:64-66]().

The deployment steps include:
1.  Checking out the repository with full history for `/dev-viz/` generation [integrations/web/README.md:64-66]().
2.  Installing Rust and the `wasm32-wasip1` target [integrations/web/README.md:64-66]().
3.  Caching cargo build artifacts [integrations/web/README.md:64-66]().
4.  Installing `wasm-opt` (binaryen) for WASM optimization [integrations/web/README.md:64-66]().
5.  Building all SLEIGH specs using `make specs` [integrations/web/README.md:64-66]().
6.  Assembling the static demo into `dist/` using `integrations/web/build.sh` [integrations/web/README.md:64-66]().
7.  Running the browser and worker tests [integrations/web/README.md:64-66]().
8.  Creating a `.nojekyll` file to ensure all files are served verbatim [integrations/web/README.md:64-66]().
9.  Configuring GitHub Pages and uploading the `dist/` directory as an artifact [integrations/web/README.md:64-66]().
10. Deploying the artifact to GitHub Pages [integrations/web/README.md:64-66]().

Sources: [docs/web-integration.md:1-1331](), [integrations/web/README.md:1-301](), [decompiler/crates/kuna-wasm/src/lib.rs:1-1033](), [integrations/web/decompile/app.js:1-3730](), [integrations/web/decompile/index.html:1-216](), [.github/workflows/pages.yml:1-115](), [.github/workflows/tests.yml:1-252](), [integrations/web/test/cdp-client.mjs:1-279](), [integrations/web/test/parity.mjs:1-156](), [integrations/web/index.html:1-258](), [integrations/web/decompile/help.js:1-85](), [docs/agents.md:1-189]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [VERSION](VERSION)
- [decompiler/crates/kuna-analysis/tests/fixtures/callfixup_pe_x86_64.exe](decompiler/crates/kuna-analysis/tests/fixtures/callfixup_pe_x86_64.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/callfixup_pe_x86_64.py](decompiler/crates/kuna-analysis/tests/fixtures/callfixup_pe_x86_64.py)
- [decompiler/crates/kuna-cli/src/specs.rs](decompiler/crates/kuna-cli/src/specs.rs)
- [decompiler/crates/kuna-decomp/src/infra/remote_provider.rs](decompiler/crates/kuna-decomp/src/infra/remote_provider.rs)
- [decompiler/crates/kuna-decomp/src/infra/remote_provider/tests.rs](decompiler/crates/kuna-decomp/src/infra/remote_provider/tests.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_namespaces.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_namespaces.rs)
- [decompiler/crates/kuna-ghidra/src/provider.rs](decompiler/crates/kuna-ghidra/src/provider.rs)
- [decompiler/crates/kuna-ghidra/tests/ghidra_sim/mod.rs](decompiler/crates/kuna-ghidra/tests/ghidra_sim/mod.rs)
- [decompiler/crates/kuna-ghidra/tests/ghidra_sim/oracle.rs](decompiler/crates/kuna-ghidra/tests/ghidra_sim/oracle.rs)
- [decompiler/crates/kuna-ghidra/tests/ghidra_sim_e2e.rs](decompiler/crates/kuna-ghidra/tests/ghidra_sim_e2e.rs)
- [docs/ghidra-integration.md](docs/ghidra-integration.md)
- [docs/release.md](docs/release.md)
- [integrations/ghidra/KunaDecompiler/README.md](integrations/ghidra/KunaDecompiler/README.md)
- [integrations/ghidra/KunaDecompiler/build.gradle](integrations/ghidra/KunaDecompiler/build.gradle)
- [integrations/ghidra/KunaDecompiler/build.sh](integrations/ghidra/KunaDecompiler/build.sh)
- [integrations/ghidra/KunaDecompiler/os/linux_x86_64/README.md](integrations/ghidra/KunaDecompiler/os/linux_x86_64/README.md)
- [integrations/ghidra/KunaDecompiler/settings.gradle](integrations/ghidra/KunaDecompiler/settings.gradle)
- [integrations/ghidra/KunaDecompiler/src/main/java/kuna/KunaCoreSwap.java](integrations/ghidra/KunaDecompiler/src/main/java/kuna/KunaCoreSwap.java)
- [scripts/version.sh](scripts/version.sh)

</details>



This section describes the complete integration of the Kuna decompiler engine with the Ghidra reverse engineering suite. It covers the architecture and implementation of the `KunaDecompiler` Ghidra extension, the remote provider protocol used to connect Kuna's Rust backend to Ghidra's Java GUI via a native process, and the `ghidra_sim` end-to-end oracle tests that verify behavioral parity on real binaries. This page is targeted at Kuna developers implementing or maintaining the Ghidra integration.

---

## 7.2.1 Purpose and Scope

Kuna replaces Ghidra's native decompile process with its own Rust-based decompiler engine, maintaining full compatibility with Ghidra's existing Java GUI and the inter-process communication protocol upstream uses. The integration consists of three main components:

- The **KunaDecompiler extension** inside Ghidra (Java): a minimal extension that hooks into Ghidra's decompile GUI and spawns the external Kuna binary.

- The **remote provider protocol** (`kuna-ghidra` crate): a strict binary wire protocol spoken over stdin/stdout, matching Ghidra's original native process interface, transporting commands, responses, and intermediate queries. This includes the implementation of lazy symbol resolution and other callbacks the engine relies on.

- The **`ghidra_sim` e2e oracle tests** that act as a mock native decompile process entirely in-process, using Kuna's own analysis of real binary data to confirm the protocol fidelity and the output correctness against vendored real ELFs.

Together, these enable Kuna to function as a drop-in replacement decompiler for Ghidra 12.x with minimal disruption to users or Ghidra's codebase.

---

## 7.2.2 KunaDecompiler Extension

### Overview

Ghidra's Java GUI spawns a native subprocess to perform decompilation. Originally, this subprocess is Ghidra's native decompiler engine implemented in C++. Kuna replaces this subprocess with its own Rust binary (`kuna_ghidra`) without modifying any of Ghidra's Java GUI code beyond a small launcher extension.

The extension is located under the repository path:

```
integrations/ghidra/KunaDecompiler/
```

### Design

- The extension installs a new `DecompilerProvider` that intercepts decompile requests.

- Upon a first decompile request, it lazily spawns the `kuna_ghidra` process with no arguments and no environment modifications.

- This process then reads a burst-framed binary protocol stream on stdin/stdout implementing Ghidra's native decompile protocol.

- The extension forwards requests and responses transparently between Ghidra's Java GUI and `kuna_ghidra`.

- The only Ghidra-side change is the extension that overrides the native executable path.

No modifications are made to any upstream Ghidra processing or UI components. This achieves complete byte-for-byte compatibility with Ghidra's expected IPC while substituting the backend engine.

Sources: `docs/ghidra-integration.md:1-85` ()

---

## 7.2.3 Remote Provider Protocol

### Architecture and Protocol

The `kuna-ghidra` crate implements the native side of Ghidra's decompiler process protocol. The key points:

- **Binary Burst Framing:** Commands and responses are framed with 4-byte markers like `{0x00,0x00,0x01,code}` and use a packed binary XML-based protocol for structured payloads which are nonzero bytes for clean framing.

- **Commands:** Ghidra sends commands such as `registerProgram`, `setAction`, `decompileAt`, `flushNative`, `deregisterProgram`. Each has a defined payload format and response contract.

- **Callback Queries:** During processing (e.g. `decompileAt`), the engine issues synchronous **callback queries** to the host (Java side) to obtain data like p-code (`getPcode`), bytes (`getBytes`), symbols (`getMappedSymbols`), and types.

- **Lazy Symbol Provider:** Kuna's `RemoteScope` implements the upstream `ScopeGhidra`, resolving symbols on demand using these callback queries. It caches results locally and tracks holes for negative caching.

- **Shared Client:** The query client (`GhidraClient`) is shared via `Rc<RefCell<...>>` among the engine providers and the command loop to allow re-entrant queries into the protocol stream.

- **Phase-2 Scaffolding:** The wire protocol is implemented early (Phase 2) for providers like `GhidraLoadImage` (implements `LoadImage` trait), answering all engine runtime queries lazily over the wire.

### Key Classes and Traits

| Name                   | Role                                                                                       | Location                                  |
|------------------------|--------------------------------------------------------------------------------------------|------------------------------------------|
| `SharedClient<R,W>`    | Shared handle for wire protocol connection (stdin/stdout), supporting re-entrant queries. | `kuna-ghidra/src/provider.rs:38-50`     |
| `GhidraLoadImage`      | Implements `LoadImage` trait via getBytes queries to Java host.                            | `kuna-ghidra/src/provider.rs:56-96`     |
| `GhidraRemoteFetch`    | Implements `RemoteProviderFetch` and `RemoteTypeFetch` traits using protocol queries.     | `kuna-ghidra/src/provider.rs:98-170`    |
| `RemoteScope`          | Lazy Ghidra symbol scope implementation backed by mapped symbol queries.                   | `kuna-decomp/src/infra/remote_provider.rs`                         |
| `GlobalQuery`          | Frozen snapshot of program state for engine local reads (non-lazy).                        | `kuna-decomp/src/context.rs` (referenced)                        |

### Data Flow Diagram: Ghidra GUI to Kuna Engine (Natural Language to Code Entities)

```mermaid
flowchart LR
    GUI["Ghidra GUI Java"] -->|spawn| DCP("Decompiler Process: kuna_ghidra binary")
    DCP -->|stdin/stdout burst protocol| SharedClient["SharedClient<R,W>"]
    SharedClient -->|queries via| GhidraLoadImage["GhidraLoadImage<LoadImage>"]
    SharedClient -->|queries via| GhidraRemoteFetch["GhidraRemoteFetch<RemoteProviderFetch>"]
    GhidraLoadImage -->|provides bytes| Engine["Kuna Engine Core"]
    GhidraRemoteFetch -->|provides symbols/types| RemoteScope["RemoteScope (lazy symbol provider)"]
    Engine -->|decompiles and calls queries| SharedClient
```

Sources:  
- `kuna-ghidra/src/provider.rs:1-170`  
- `docs/ghidra-integration.md:51-121`  
- `kuna-decomp/src/infra/remote_provider.rs:1-130`  

---

## 7.2.4 KunaDecompiler Lifecycle and Commands

### Session Model and Commands

Ghidra's native decompile subprocess lifecycle, replicated precisely in `kuna_ghidra`:

1. **registerProgram:** Four XML spec documents (pspec, cspec, tspec, coretypes) are sent to initialize the analysis session. Returns `archid`. (`ghidra_process.cc` analogous)

2. **setAction:** Configures analysis options and toggles to replay GUI state.

3. **decompileAt:** Requests decompilation at an address; response includes the typed dual-document with function data and markup.

4. **flushNative:** Clears engine caches after every function decompile.

5. **deregisterProgram:** Ends the session, response `1` or `0`, then the process exits.

### Command Response Flow

- During `decompileAt` the engine issues callback queries for information such as p-code instructions (`getPcode`), raw bytes (`getBytes`), program symbols (`getMappedSymbols`), external references (`getExternalRef`), etc.

- These queries happen re-entrantly through the same `SharedClient` pipeline.

- All queries are answered synchronously, ensuring strict protocol ordering and completeness.

### Protocol Framing

Burst markers define four categories:

| Burst Codes | Direction                 | Meaning                |
|-------------|---------------------------|------------------------|
| 2 / 3       | Java → native             | command open/close     |
| 4 / 5       | native → Java             | callback query open/close  |
| 6 / 7       | native → Java             | command response open/close |
| 8 / 9       | Java → native             | query response open/close |
| 10 / 11     | bidirectional             | exception              |
| 12 / 13     | bidirectional             | byte stream payload    |
| 14 / 15     | bidirectional             | string stream payload  |
| 16 / 17     | native → Java             | native warnings        |

Sources: `docs/ghidra-integration.md:85-121` ()

---

## 7.2.5 `ghidra_sim` End-to-End Oracle Tests

### Purpose

The `ghidra_sim` suite provides an in-process mock of Ghidra's native side Java host for test harnessing the decompiler protocol and verifying behavior on real vendored ELF binaries.

- **Real Program Data:** Uses Kuna's own analysis (`ConsoleProgram`) of real ELF binaries, real Sleigh p-code, symbol sets, and memory regions as authoritative oracle data.

- **Full Protocol Lifecycle:** Drives the exact `registerProgram`, `setAction`, multiple `decompileAt`, `flushNative`, and `deregisterProgram` calls without spawning a separate process.

- **Dual-Document Parsing:** Parses the `<doc>` responses to extract both the structured `HighFunction` and markup for the C output.

- **Pinned Behavioral Metrics:** Measures and asserts fingerprint counts for message traffic (`getPcode` invocations, mapped symbol queries), placeholder leaks (e.g. `sub_`/`FUN_` tokens), and line-diff ratios comparing `ghidra_sim` output against the CLI driven decompile.

- **Phase-3 Update:** Supports the introduction of `<mapsym>` and `<hole>` XML in Phase 3 for symbol mapping and caching.

### Key Structs and Flow

- `SessionRun`: encapsulates full session state — oracle, trace, decoded docs, raw payloads.

- `SimOracle`: backs the mock-Java `AnswerSource` trait, synthesizing query answers from `ConsoleProgram`.

- Query handlers respond with real Sleigh p-code and committed symbol facts programmatically.

- Commands are batched and replayed as a pre-defined command sequence.

### Summary Execution Flow

```mermaid
sequenceDiagram
    participant TestHarness
    participant MockNativeSide as MockNativeSide (in-process)
    participant SimOracle

    TestHarness->>MockNativeSide: init session with registerProgram
    MockNativeSide->>SimOracle: bootstrap oracle from vendored ELF
    TestHarness->>MockNativeSide: setActions, setOptions (replay)
    loop For each target function address
        TestHarness->>MockNativeSide: decompileAt(address)
        MockNativeSide->>SimOracle: respond with real Sleigh p-code and symbols
    end
    TestHarness->>MockNativeSide: flushNative cache
    TestHarness->>MockNativeSide: decompileAt(target0 again)
    TestHarness->>MockNativeSide: deregisterProgram
    MockNativeSide->>TestHarness: process exit status
```

Sources:  
- `decompiler/crates/kuna-ghidra/tests/ghidra_sim_e2e.rs:1-157`  
- `decompiler/crates/kuna-ghidra/tests/ghidra_sim/oracle.rs:1-146`  

---

## 7.2.6 Symbol Provider Implementation Details

### `RemoteScope` and Lazy Symbol Reads

- Kuna uses a lazy symbol provider modeled after Ghidra's `ScopeGhidra`.

- Rather than upstream's virtual subclassing, Kuna collapses `Scope` and `ScopeInternal` polymorphism into the frozen `GlobalQuery` snapshot and a live wire seeker (`RemoteScope`).

- When the engine encounters a missing global symbol or prototype info, `RemoteScope` checks local caches. If absent and the address lies within a `<global>` cspec address range, it issues a `getMappedSymbols` query.

- The response is decoded from `<mapsym>`, `<symbol>`, `<hole>`, `<localdb>` elements into `GlobalEntry` records, merged into the local symbol map.

- Negative results are cached as holes to avoid redundant queries.

- On `flushNative`, the local property map and query caches are cleared to reflect fresh data.

### `GhidraRemoteFetch`

- Implements `RemoteProviderFetch` and `RemoteTypeFetch` traits used across the engine.

- Forwards `fetch_mapped_symbols`, `fetch_namespace_path`, `fetch_external_ref`, `fetch_comments`, and `fetch_data_type` queries through the shared `GhidraClient`.

- Errors in wire communication are mapped and propagated as `KunaError`.

---

## 7.2.7 Summary Mermaid Diagram: Natural Language Components to Code Entities

```mermaid
graph TB
    subgraph Ghidra_GUI
        GUI[/"Java GUI \n (DecompileInterface)"/]
        EXT[KunaDecompiler Extension]
    end

    subgraph IPC_Protocol
        Wire["Burst-framed Binary Protocol \n(registerProgram, decompileAt, queries...)"]
        SharedClient["SharedClient<R, W> \n(kuna_ghidra crate)"]
    end

    subgraph Kuna_Engine_Backend
        GhidraLoadImage["GhidraLoadImage (LoadImage trait)"]
        GhidraRemoteFetch["GhidraRemoteFetch (RemoteProviderFetch/RemoteTypeFetch)"]
        RemoteScope["RemoteScope \n(Lazy symbol provider)"]
        EngineCore["Kuna Engine Core"]
    end

    GUI -->|Spawn Process| EXT
    EXT -->|stdin/stdout| Wire
    Wire --> SharedClient
    SharedClient --> GhidraLoadImage
    SharedClient --> GhidraRemoteFetch
    GhidraLoadImage --> EngineCore
    GhidraRemoteFetch --> RemoteScope
    EngineCore -->|Queries| SharedClient
```

Sources:  
- `kuna-ghidra/src/provider.rs:1-170`  
- `docs/ghidra-integration.md`  
- `kuna-decomp/src/infra/remote_provider.rs`  

---

## 7.2.8 Summary

The Ghidra integration consists of:

- A small Ghidra extension that spawns the `kuna_ghidra` binary on demand.

- A wire protocol implementation (`kuna-ghidra` crate) providing precise emulation of the native decompile process and supporting live callback queries mid-decompile.

- Lazy provider implementations that read everything (bytes, pcode, symbols, types, comments) over the remote protocol.

- A comprehensive e2e test suite (`ghidra_sim`), driving real-program artifacts through the full wire cycle, verifying output correctness and query traffic for reliable regression detection.

This design respects the upstream separation of GUI and native decompiler, avoids fork maintenance, and achieves full fidelity with Ghidra's extensible native protocol.

---

# Appendix: Key Source File References

| Description                                          | Source File / Line Range                                 |
|------------------------------------------------------|---------------------------------------------------------|
| `ghidra_sim` e2e harness and session driver          | `decompiler/crates/kuna-ghidra/tests/ghidra_sim_e2e.rs:1-157` |
| Oracle answering queries from real vendored ELF data | `decompiler/crates/kuna-ghidra/tests/ghidra_sim/oracle.rs:1-146` |
| Remote provider implementation for lazy symbol reads | `decompiler/crates/kuna-decomp/src/infra/remote_provider.rs:1-172` |
| Native provider (load image, remote fetch) via shared client | `decompiler/crates/kuna-ghidra/src/provider.rs:1-170`          |
| Ghidra Integration design notes and protocol summary  | `docs/ghidra-integration.md:1-121`                         |

---

This completes the full technical documentation of the Kuna Ghidra integration, detailing its architecture, components, data flow, and testing infrastructure.

---

# Page: Agent Workflows and Quality Pipelines

# Agent Workflows and Quality Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-decomp/src/infra/action.rs](decompiler/crates/kuna-decomp/src/infra/action.rs)
- [docs/features/decompiling-3396-byte-main/pr_body.md](docs/features/decompiling-3396-byte-main/pr_body.md)
- [docs/features/decompiling-3396-byte-main/record.json](docs/features/decompiling-3396-byte-main/record.json)
- [docs/re-needs/analysis-generated-function-name.md](docs/re-needs/analysis-generated-function-name.md)
- [docs/re-needs/argument-recovery-knobs-still.md](docs/re-needs/argument-recovery-knobs-still.md)
- [docs/re-needs/c-string-objects-become.md](docs/re-needs/c-string-objects-become.md)
- [docs/re-needs/cli-mode-read-raw.md](docs/re-needs/cli-mode-read-raw.md)
- [docs/re-needs/cold-load-xref-lookup.md](docs/re-needs/cold-load-xref-lookup.md)
- [docs/re-needs/decompiling-3396-byte-main.md](docs/re-needs/decompiling-3396-byte-main.md)
- [docs/re-needs/direct-address-keyboard-handler.md](docs/re-needs/direct-address-keyboard-handler.md)
- [docs/re-needs/disassembling-non-executable-rdata.md](docs/re-needs/disassembling-non-executable-rdata.md)
- [docs/re-needs/getprocaddress-result-discarded.md](docs/re-needs/getprocaddress-result-discarded.md)
- [docs/re-needs/index.json](docs/re-needs/index.json)
- [docs/re-needs/keyboard-callback-uses-undefined.md](docs/re-needs/keyboard-callback-uses-undefined.md)
- [docs/re-needs/mach-o-entry-function.md](docs/re-needs/mach-o-entry-function.md)
- [docs/re-needs/ppc64-localentry-splits-function.md](docs/re-needs/ppc64-localentry-splits-function.md)
- [docs/re-needs/simd-constant-string-initializer.md](docs/re-needs/simd-constant-string-initializer.md)
- [docs/re-needs/strings-json-fails-report.md](docs/re-needs/strings-json-fails-report.md)
- [docs/re-needs/xrefs-unify-pe-import.md](docs/re-needs/xrefs-unify-pe-import.md)

</details>



This page provides a high-level overview of the automated improvement loops that drive kuna development. These workflows are designed to continuously identify, diagnose, and resolve issues, ensuring the quality and performance of the decompiler. The system leverages a structured approach to issue tracking, automated pipelines for verification and testing, and regular benchmarking to measure progress.

## re-needs Issue Tracking

The `re-needs` system is kuna's structured approach to issue tracking and quality improvement. It formalizes the process of identifying symptoms, reproducing them, hypothesizing root causes, and verifying fixes. Each "need" represents a specific problem or desired improvement, documented with detailed reproduction steps and acceptance criteria. These needs are stored in a structured format, allowing for automated processing and tracking.

The core of the `re-needs` system is an index file, `docs/re-needs/index.json` [docs/re-needs/index.json:1-10](), which provides an overview of all tracked issues, categorized by status, track (e.g., `quality`, `perf`, `tooling`), and severity. Each entry in this index points to a detailed Markdown file describing the specific need. For example, the need "Decompiling the 3396-byte main function takes about 68 seconds" [docs/re-needs/decompiling-3396-byte-main.md:3-4]() is tracked as a `perf` issue with `major` severity. These detailed records include the symptom, reproduction steps (often as a JSON-formatted CLI probe), acceptance criteria, and a hypothesis about the underlying cause. The system also tracks the history of attempts to resolve the need and the decision log from the "captain" (the human overseeing the process).

Sources:
- `docs/re-needs/index.json`
- `docs/re-needs/decompiling-3396-byte-main.md`
- `docs/re-needs/cold-load-xref-lookup.md`
- `docs/re-needs/simd-constant-string-initializer.md`
- `docs/re-needs/keyboard-callback-uses-undefined.md`
- `docs/re-needs/mach-o-entry-function.md`
- `docs/re-needs/direct-address-keyboard-handler.md`
- `docs/re-needs/getprocaddress-result-discarded.md`
- `docs/re-needs/analysis-generated-function-name.md`

For details, see [re-needs Issue Tracking](#8.1).

## re-pipe and Improvement Pipeline Scripts

The `re-pipe` system orchestrates the automated improvement pipeline, moving `re-needs` through various stages of diagnosis, development, and verification. This system is driven by a set of scripts located in `scripts/repipe` and `scripts/pipeline`. These scripts embody the roles of "captain," "builder," and "tester," automating the workflow from issue identification to resolution.

The pipeline uses `probe` and `acceptance` JSON files (e.g., `docs/re-needs/decompiling-3396-byte-main.md:35-61`, `docs/re-needs/decompiling-3396-byte-main.md:67-93`) to define how to reproduce a symptom and how to verify a fix. These probes are typically CLI commands with expected outcomes, such as exit codes, stdout/stderr patterns, and performance metrics (`wall_ms`). The `re-pipe` system executes these probes, records the results, and updates the status of the associated `re-need`. The `tools/*.sh` runners are used to execute various tasks within the pipeline.

The `re-pipe` system also tracks the "touches" for each need, indicating which parts of the codebase are affected by a particular issue (e.g., `docs/re-needs/decompiling-3396-byte-main.md:17-17`). This helps in understanding the scope of a problem and prioritizing fixes. The `Action` and `Rule` framework [decompiler/crates/kuna-decomp/src/infra/action.rs:1-26]() within `kuna-decomp` is a key component that enables fine-grained control over transformations, allowing builders to implement targeted fixes that are then verified by the `re-pipe` system.

```mermaid
graph TD
    A[Issue Identification] --> B{re-needs Index};
    B -- "Open Needs" --> C[Captain Triage];
    C -- "Assign to Builder" --> D[Builder Development];
    D -- "Proposed Fix (PR)" --> E[Tester Verification];
    E -- "Acceptance Probe Pass" --> F[Need Closed];
    E -- "Acceptance Probe Fail" --> D;
    C -- "Refute Hypothesis" --> D;
    subgraph "re-needs Issue Tracking"
        B
    end
    subgraph "re-pipe and Improvement Pipeline Scripts"
        C
        D
        E
        F
    end
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Title: "re-pipe" Workflow Overview
Sources:
- `docs/re-needs/index.json`
- `docs/re-needs/decompiling-3396-byte-main.md`
- `decompiler/crates/kuna-decomp/src/infra/action.rs`

For details, see [re-pipe and Improvement Pipeline Scripts](#8.2).

## DecBench and Nightly Benchmarking

DecBench is kuna's benchmarking system, designed to continuously monitor the decompiler's performance and quality. It operates in a loop, running various campaigns to measure specific aspects like type inference, recall, and overall decompilation speed. Nightly benchmarks are executed against a curated dataset, and the results are compared against baselines to detect regressions or improvements.

The `DecBench` loop scripts orchestrate these benchmarking campaigns. For instance, performance needs like "Cold-load xref lookup takes about four seconds on a 466 KB ELF" [docs/re-needs/cold-load-xref-lookup.md:3-4]() are tracked with specific `probe` and `acceptance` criteria that include `wall_ms` expectations. The system records detailed measurements, including median execution times and statistical analysis, to provide objective evidence of changes. The `record.json` files (e.g., `docs/features/decompiling-3396-byte-main/record.json:1-109`) store the outcomes of these measurements, including profiling data, regression sweeps, and gate checks.

The benchmarking process helps in triaging documentation, identifying areas for optimization, and ensuring that new features do not negatively impact existing functionality. The system also tracks "refuted leads" and "left on the table" items, providing insights into areas that require further investigation or represent long-term campaigns rather than immediate fixes.

```mermaid
graph TD
    A[Nightly Build] --> B[DecBench Loop Scripts];
    B -- "Run Benchmarks" --> C[Execute Probes & Acceptance Tests];
    C -- "Collect Metrics (e.g., wall_ms)" --> D[Compare to Baselines];
    D -- "Detect Regressions/Improvements" --> E[Generate Triage Docs];
    E --> F[Update re-needs Status];
    subgraph "DecBench and Nightly Benchmarking"
        B
        C
        D
        E
    end
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Title: DecBench Nightly Benchmarking Workflow
Sources:
- `docs/re-needs/cold-load-xref-lookup.md`
- `docs/features/decompiling-3396-byte-main/record.json`

For details, see [DecBench and Nightly Benchmarking](#8.3).

---

# Page: re-needs Issue Tracking

# re-needs Issue Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/tests/fixtures/phimarkerrun_pe_i386.exe](decompiler/crates/kuna-analysis/tests/fixtures/phimarkerrun_pe_i386.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/phimarkerrun_pe_i386.py](decompiler/crates/kuna-analysis/tests/fixtures/phimarkerrun_pe_i386.py)
- [decompiler/crates/kuna-analysis/tests/fixtures/poolref_arm_le32](decompiler/crates/kuna-analysis/tests/fixtures/poolref_arm_le32)
- [decompiler/crates/kuna-analysis/tests/fixtures/poolref_arm_le32.py](decompiler/crates/kuna-analysis/tests/fixtures/poolref_arm_le32.py)
- [decompiler/crates/kuna-console/tests/verify_poolref.rs](decompiler/crates/kuna-console/tests/verify_poolref.rs)
- [decompiler/crates/kuna-decomp/src/infra/action.rs](decompiler/crates/kuna-decomp/src/infra/action.rs)
- [decompiler/crates/kuna-decomp/tests/decompile_e2e.rs](decompiler/crates/kuna-decomp/tests/decompile_e2e.rs)
- [docs/features/arm-literal-pool-string/pr_body.md](docs/features/arm-literal-pool-string/pr_body.md)
- [docs/features/arm-literal-pool-string/record.json](docs/features/arm-literal-pool-string/record.json)
- [docs/features/block-processing-panics-out/pr_body.md](docs/features/block-processing-panics-out/pr_body.md)
- [docs/features/block-processing-panics-out/record.json](docs/features/block-processing-panics-out/record.json)
- [docs/features/checker-exceeds-instruction-ceiling/pr_body.md](docs/features/checker-exceeds-instruction-ceiling/pr_body.md)
- [docs/features/checker-exceeds-instruction-ceiling/record.json](docs/features/checker-exceeds-instruction-ceiling/record.json)
- [docs/features/decompiling-3396-byte-main/pr_body.md](docs/features/decompiling-3396-byte-main/pr_body.md)
- [docs/features/decompiling-3396-byte-main/record.json](docs/features/decompiling-3396-byte-main/record.json)
- [docs/features/explicit-function-boundary-aborts/pr_body.md](docs/features/explicit-function-boundary-aborts/pr_body.md)
- [docs/features/explicit-function-boundary-aborts/record.json](docs/features/explicit-function-boundary-aborts/record.json)
- [docs/features/function-disassembly-decodes-arm/pr_body.md](docs/features/function-disassembly-decodes-arm/pr_body.md)
- [docs/features/function-disassembly-decodes-arm/record.json](docs/features/function-disassembly-decodes-arm/record.json)
- [docs/features/prototype-assertions-reject-ordinary/pr_body.md](docs/features/prototype-assertions-reject-ordinary/pr_body.md)
- [docs/features/prototype-assertions-reject-ordinary/record.json](docs/features/prototype-assertions-reject-ordinary/record.json)
- [docs/re-needs/analysis-generated-function-name.md](docs/re-needs/analysis-generated-function-name.md)
- [docs/re-needs/argument-recovery-knobs-still.md](docs/re-needs/argument-recovery-knobs-still.md)
- [docs/re-needs/arm-literal-pool-string.md](docs/re-needs/arm-literal-pool-string.md)
- [docs/re-needs/arm-neon-zero-initialization.md](docs/re-needs/arm-neon-zero-initialization.md)
- [docs/re-needs/block-processing-panics-out.md](docs/re-needs/block-processing-panics-out.md)
- [docs/re-needs/byte-comparisons-incorrectly-dereference.md](docs/re-needs/byte-comparisons-incorrectly-dereference.md)
- [docs/re-needs/c-string-objects-become.md](docs/re-needs/c-string-objects-become.md)
- [docs/re-needs/call-args-discarded.md](docs/re-needs/call-args-discarded.md)
- [docs/re-needs/checker-exceeds-instruction-ceiling.md](docs/re-needs/checker-exceeds-instruction-ceiling.md)
- [docs/re-needs/cli-mode-read-raw.md](docs/re-needs/cli-mode-read-raw.md)
- [docs/re-needs/cold-load-xref-lookup.md](docs/re-needs/cold-load-xref-lookup.md)
- [docs/re-needs/corrupt-elf-section-table.md](docs/re-needs/corrupt-elf-section-table.md)
- [docs/re-needs/decompiling-3396-byte-main.md](docs/re-needs/decompiling-3396-byte-main.md)
- [docs/re-needs/direct-address-keyboard-handler.md](docs/re-needs/direct-address-keyboard-handler.md)
- [docs/re-needs/disassembling-non-executable-rdata.md](docs/re-needs/disassembling-non-executable-rdata.md)
- [docs/re-needs/explicit-function-boundary-aborts.md](docs/re-needs/explicit-function-boundary-aborts.md)
- [docs/re-needs/function-disassembly-decodes-arm.md](docs/re-needs/function-disassembly-decodes-arm.md)
- [docs/re-needs/getprocaddress-result-discarded.md](docs/re-needs/getprocaddress-result-discarded.md)
- [docs/re-needs/index.json](docs/re-needs/index.json)
- [docs/re-needs/int80-opaque-syscall.md](docs/re-needs/int80-opaque-syscall.md)
- [docs/re-needs/keyboard-callback-uses-undefined.md](docs/re-needs/keyboard-callback-uses-undefined.md)
- [docs/re-needs/large-function-malformed-output.md](docs/re-needs/large-function-malformed-output.md)
- [docs/re-needs/mach-o-entry-function.md](docs/re-needs/mach-o-entry-function.md)
- [docs/re-needs/main-void-prototype.md](docs/re-needs/main-void-prototype.md)
- [docs/re-needs/no-cli-data-code-override.md](docs/re-needs/no-cli-data-code-override.md)
- [docs/re-needs/no-cli-rename-or-prototype-override.md](docs/re-needs/no-cli-rename-or-prototype-override.md)
- [docs/re-needs/no-disassembly-command.md](docs/re-needs/no-disassembly-command.md)
- [docs/re-needs/no-strings-inventory.md](docs/re-needs/no-strings-inventory.md)
- [docs/re-needs/phantom-unmapped-entry.md](docs/re-needs/phantom-unmapped-entry.md)
- [docs/re-needs/ppc64-localentry-splits-function.md](docs/re-needs/ppc64-localentry-splits-function.md)
- [docs/re-needs/prototype-assertions-reject-ordinary.md](docs/re-needs/prototype-assertions-reject-ordinary.md)
- [docs/re-needs/runtime-decrypted-code-opaque.md](docs/re-needs/runtime-decrypted-code-opaque.md)
- [docs/re-needs/simd-constant-string-initializer.md](docs/re-needs/simd-constant-string-initializer.md)
- [docs/re-needs/stack-string-invalid-cast.md](docs/re-needs/stack-string-invalid-cast.md)
- [docs/re-needs/strings-json-fails-report.md](docs/re-needs/strings-json-fails-report.md)
- [docs/re-needs/switch-on-constant-selector.md](docs/re-needs/switch-on-constant-selector.md)
- [docs/re-needs/text-output-silently-ignores.md](docs/re-needs/text-output-silently-ignores.md)
- [docs/re-needs/void-callee-spurious-arg.md](docs/re-needs/void-callee-spurious-arg.md)
- [docs/re-needs/whole-binary-json-untriageable.md](docs/re-needs/whole-binary-json-untriageable.md)
- [docs/re-needs/wide-api-string-args.md](docs/re-needs/wide-api-string-args.md)
- [docs/re-needs/xrefs-unify-pe-import.md](docs/re-needs/xrefs-unify-pe-import.md)
- [tests/cli/block-processing-panics-out.json](tests/cli/block-processing-panics-out.json)
- [tests/cli/explicit-function-boundary-aborts.json](tests/cli/explicit-function-boundary-aborts.json)
- [tests/cli/function-disassembly-decodes-arm.json](tests/cli/function-disassembly-decodes-arm.json)
- [tests/cli/prototype-assertions-reject-ordinary.json](tests/cli/prototype-assertions-reject-ordinary.json)

</details>



This page details the `re-needs` issue tracking system, a core component of kuna's automated improvement loops. It covers the schema for the `re-needs` index, the structure of probe and acceptance JSON files, the role of hypothesis and decision logs, and how documentation and feature records are integrated. This system drives the development process by systematically identifying, reproducing, diagnosing, and verifying fixes for issues.

## re-needs Index Schema

The `re-needs` index is a centralized JSON file that aggregates metadata for all tracked issues. It provides an overview of the project's quality, performance, and tooling status. The schema, identified by `"schema": "re-needs-index/1"` [docs/re-needs/index.json:2-2](), includes counts of issues by status, track, and severity, as well as details for each individual "need".

The top-level fields in `docs/re-needs/index.json` are:
*   `schema`: Version of the schema.
*   `generated_by`: Script that generated the index.
*   `count`: Total number of needs.
*   `rejected_count`: Number of rejected needs.
*   `by_status`: Breakdown of needs by their current status (e.g., "blocked", "closed", "open").
*   `by_track`: Categorization of needs by their development area (e.g., "loader", "perf", "quality", "tooling").
*   `by_severity`: Classification of needs by their impact (e.g., "blocker", "major", "minor").
*   `by_reject_reason`: Reasons for rejecting needs.
*   `needs`: An array of individual need objects, each containing detailed information about a specific issue.

Each individual "need" object within the `needs` array contains the following fields:
*   `need_id`: A unique identifier for the need (e.g., `"argument-recovery-options-still"` [docs/re-needs/index.json:28-28]()).
*   `title`: A human-readable title for the issue (e.g., `"Argument-recovery options still omit graph-link endpoints"` [docs/re-needs/index.json:29-29]()).
*   `track`: The development track the need belongs to (e.g., `"quality"` [docs/re-needs/index.json:30-30]()).
*   `status`: The current status of the need (e.g., `"closed"` [docs/re-needs/index.json:31-31]()).
*   `severity`: The severity of the issue (e.g., `"major"` [docs/re-needs/index.json:32-32]()).
*   `probe_id`: Identifier for the reproduction probe (e.g., `"p-8208197170e8"` [docs/re-needs/index.json:33-33]()).
*   `acceptance_id`: Identifier for the acceptance probe (e.g., `"a-ee7c01822c2a"` [docs/re-needs/index.json:34-34]()).
*   `hypothesis_status`: The status of the initial hypothesis (e.g., `"upheld"` [docs/re-needs/index.json:35-35]()).
*   `credibility`: A numerical score indicating the confidence in the hypothesis.
*   `instances`: Number of times this issue has been observed.
*   `challenges`: List of challenge IDs associated with this need.
*   `rounds`: Rounds in which this need was active.
*   `first_seen_round`: The round in which the need was first observed.
*   `attempts`: Number of attempts made to fix the issue.
*   `covered_by_option`: If the issue is addressed by a specific option.
*   `touches`: List of code paths or modules affected by the issue (e.g., `"decompiler/crates/kuna-decomp/src/p4_calls/funcdata_callsite.rs"` [docs/re-needs/index.json:50-50]()).
*   `scope`: The estimated scope of the fix (e.g., `"small"` [docs/re-needs/index.json:52-52]()).
*   `regression_of`: If this is a regression of a previous issue.
*   `pr`: Pull request associated with the fix.
*   `closed_in_round`: The round in which the need was closed.
*   `closing_pr`: The PR number that closed the need.
*   `reject_reason`: Reason for rejection, if applicable.
*   `score`: A calculated score for the need.
*   `path`: Path to the detailed Markdown document for the need (e.g., `"docs/re-needs/argument-recovery-options-still.md"` [docs/re-needs/index.json:59-59]()).

```mermaid
graph TD
    A[docs/re-needs/index.json] --> B{Top-level Metadata}
    B --> C[count]
    B --> D[rejected_count]
    B --> E[by_status]
    B --> F[by_track]
    B --> G[by_severity]
    B --> H[by_reject_reason]
    B --> I[needs Array]

    I --> J{Individual Need Object}
    J --> K[need_id: "argument-recovery-options-still"]
    J --> L[title: "Argument-recovery options still omit graph-link endpoints"]
    J --> M[track: "quality"]
    J --> N[status: "closed"]
    J --> O[severity: "major"]
    J --> P[probe_id: "p-8208197170e8"]
    J --> Q[acceptance_id: "a-ee7c01822c2a"]
    J --> R[hypothesis_status: "upheld"]
    J --> S[touches: "decompiler/crates/kuna-decomp/src/p4_calls/funcdata_callsite.rs"]
    J --> T[path: "docs/re-needs/argument-recovery-options-still.md"]
```
Title: re-needs Index Schema Overview
Sources: [docs/re-needs/index.json:1-60]()

## Probe and Acceptance JSON

Each `re-needs` entry is associated with a "probe" and an "acceptance" JSON file. These files define how to reproduce an issue (probe) and how to verify its fix (acceptance). They typically specify a CLI command to run, expected exit codes, and patterns to match or absent in `stdout` or `stderr`.

### Probe JSON Schema

The probe JSON schema, identified by `"schema": "re-probe/1"`, defines the conditions under which an issue is observed. For example, the `decompiling-3396-byte-main` need has a probe that checks if decompiling a specific function takes more than 30 seconds [docs/re-needs/decompiling-3396-byte-main.md:36-53]().

Key fields in a probe JSON:
*   `schema`: Version of the schema.
*   `kind`: Type of probe (e.g., `"cli"` [docs/re-needs/decompiling-3396-byte-main.md:38-38]()).
*   `timeout_s`: Maximum time in seconds for the command to run.
*   `cmd`: The command-line arguments to execute, using placeholders like `{{KUNA}}` and `{{BIN}}`.
*   `expect`: Expected outcomes of the command:
    *   `exit_code`: Expected exit code (e.g., `eq: 0`).
    *   `stdout_is_json`: Boolean indicating if stdout should be valid JSON.
    *   `stdout_matches`: Array of regex patterns expected in stdout.
    *   `stdout_absent`: Array of regex patterns expected to be absent from stdout.
    *   `stdout_bytes`: Expected byte range for stdout size.
    *   `wall_ms`: Expected wall clock time in milliseconds (e.g., `gt: 30000` [docs/re-needs/decompiling-3396-byte-main.md:52-52]()).
*   `target`: Details about the binary being tested:
    *   `binary_rel`: Relative path to the binary.
    *   `binary_sha256`: SHA256 hash of the binary.
    *   `binary_size`: Size of the binary in bytes.
    *   `binary_source`: Source of the binary (e.g., `"dataset"`).

### Acceptance JSON Schema

The acceptance JSON schema uses the same `"re-probe/1"` schema but defines the conditions for a successful fix. For the `decompiling-3396-byte-main` need, the acceptance probe expects the same command to run in less than 10 seconds [docs/re-needs/decompiling-3396-byte-main.md:82-89](). This demonstrates how the acceptance criteria directly address the symptom described in the probe.

An example of an acceptance probe for `simd-constant-string-initializer` shows how it asserts the presence of specific output strings and the absence of problematic ones, along with byte size constraints [docs/re-needs/simd-constant-string-initializer.md:81-100]().

```mermaid
graph TD
    A[Need: "decompiling-3396-byte-main"] --> B{Reproduction Probe JSON}
    B --> B1[schema: "re-probe/1"]
    B --> B2[kind: "cli"]
    B --> B3[cmd: ["{{KUNA}}", "decompile", "{{BIN}}", "sub_140023350"]]
    B --> B4[expect: {exit_code: {eq: 0}, wall_ms: {stat: "median", gt: 30000}}]
    B --> B5[target: {binary_rel: "bin/nikos_crack_me.exe", ...}]

    A --> C{Acceptance Probe JSON}
    C --> C1[schema: "re-probe/1"]
    C --> C2[kind: "cli"]
    C --> C3[cmd: ["{{KUNA}}", "decompile", "{{BIN}}", "sub_140023350"]]
    C --> C4[expect: {exit_code: {eq: 0}, wall_ms: {stat: "median", lt: 10000}}]
    C --> C5[target: {binary_rel: "bin/nikos_crack_me.exe", ...}]

    D[Need: "simd-constant-string-initializer"] --> E{Acceptance Probe JSON}
    E --> E1[schema: "re-probe/1"]
    E --> E2[cmd: ["{{KUNA}}", "decompile", "{{BIN}}", "sub_100003790"]]
    E --> E3[expect: {stdout_matches: ["void sub_100003790\\(void\\)", "100008050"], stdout_absent: ["SUB161\\("], stdout_bytes: {lt: 12000, gt: 600}}]
```
Title: Probe and Acceptance JSON Structure
Sources:
[docs/re-needs/decompiling-3396-byte-main.md:36-53]()
[docs/re-needs/decompiling-3396-byte-main.md:82-89]()
[docs/re-needs/simd-constant-string-initializer.md:81-100]()

## Hypothesis and Decision Logs

Each `re-needs` entry includes a `Hypothesis` section and a `Decision log`.

### Hypothesis

The `Hypothesis` section proposes a potential root cause for the observed symptom. This is an initial diagnosis that guides the builder's investigation. For example, the `decompiling-3396-byte-main` need initially hypothesized that "The function's extensive opaque arithmetic and indirect calls cause one or more analysis passes to scale poorly" [docs/re-needs/decompiling-3396-byte-main.md:100-101](). The `cold-load-xref-lookup` need hypothesized that "Each CLI invocation performs a full cold load and analysis rather than reusing a project or resident analysis session" [docs/re-needs/cold-load-xref-lookup.md:105-106]().

The hypothesis can be `upheld`, `overturned`, or `inconclusive`. The `Refutation` section details why a hypothesis was overturned, often with profiling data or specific code analysis. For `decompiling-3396-byte-main`, the hypothesis was "partly refuted" by profiling, which showed the bottleneck was in the lifter, not analysis passes [docs/re-needs/decompiling-3396-byte-main.md:104-114](). Similarly, for `cold-load-xref-lookup`, the hypothesis was "overturned by measurement" because the actual issue was multiple decodes per query, not just the cold load [docs/re-needs/cold-load-xref-lookup.md:129-134]().

### Decision Log

The `Decision log` records the history of the need, including triage decisions, builder attempts, and changes to the probe or acceptance criteria. This log provides transparency and context for how an issue was handled.

Examples of entries in a decision log:
*   **Triage decisions**: Categorizing the need, assigning severity, and correcting `touches` fields (e.g., `cold-load-xref-lookup` [docs/re-needs/cold-load-xref-lookup.md:121-123](), `mach-o-entry-function` [docs/re-needs/mach-o-entry-function.md:115-117]()).
*   **Refutation details**: Documenting why a hypothesis was overturned, often with specific measurements or code paths (e.g., `cold-load-xref-lookup` [docs/re-needs/cold-load-xref-lookup.md:129-134](), `keyboard-callback-uses-undefined` [docs/re-needs/keyboard-callback-uses-undefined.md:109-122]()).
*   **Acceptance criteria changes**: Explaining why acceptance probes were modified to be more robust or less brittle (e.g., `getprocaddress-result-discarded` [docs/re-needs/getprocaddress-result-discarded.md:100-111](), `simd-constant-string-initializer` [docs/re-needs/simd-constant-string-initializer.md:134-135](), `direct-address-keyboard-handler` [docs/re-needs/direct-address-keyboard-handler.md:123-123]()).
*   **Builder attempts**: Recording the status of development efforts, including PRs, branches, and budget constraints (e.g., `cold-load-xref-lookup` [docs/re-needs/cold-load-xref-lookup.md:124-128](), `simd-constant-string-initializer` [docs/re-needs/simd-constant-string-initializer.md:148-156](), `direct-address-keyboard-handler` [docs/re-needs/direct-address-keyboard-handler.md:125-135]()).
*   **Regression sweeps**: Documenting the impact of a fix across a corpus of binaries (e.g., `docs/features/decompiling-3396-byte-main/record.json:85-91`()).

```mermaid
graph TD
    A[Need Document (e.g., docs/re-needs/decompiling-3396-byte-main.md)] --> B{Symptom}
    A --> C{Reproduction}
    A --> D{Acceptance}
    A --> E{Hypothesis}
    A --> F{Refutation}
    A --> G{Decision Log}

    E -- "Initial Diagnosis" --> H[Proposed Root Cause]
    F -- "Evidence/Measurement" --> I[Hypothesis Status: Upheld, Overturned, Inconclusive]

    G --> J[Triage Decisions]
    G --> K[Probe/Acceptance Revisions]
    G --> L[Builder Attempts & Outcomes]
    G --> M[Profiling Data & Analysis]
    G --> N[Regression Sweeps]

    J -- "e.g., track perf, scope small" --> A
    K -- "e.g., re-authored acceptance for robustness" --> D
    L -- "e.g., PR #411, branch feat/re-decompiling-3396-w8" --> A
    M -- "e.g., lifter bottleneck identified" --> F
    N -- "e.g., 104 starts dropped, 0 added" --> A
```
Title: Hypothesis and Decision Log Flow
Sources:
[docs/re-needs/decompiling-3396-byte-main.md:97-164]()
[docs/re-needs/cold-load-xref-lookup.md:101-161]()
[docs/re-needs/keyboard-callback-uses-undefined.md:101-162]()
[docs/re-needs/simd-constant-string-initializer.md:111-164]()
[docs/re-needs/getprocaddress-result-discarded.md:153-182]()
[docs/re-needs/mach-o-entry-function.md:111-142]()
[docs/re-needs/direct-address-keyboard-handler.md:110-135]()
[docs/features/decompiling-3396-byte-main/record.json:85-91]()

## Docs and Features Records

The `re-needs` system is tightly integrated with documentation and feature development. When a need is addressed, its resolution is often documented in a `docs/features` record and may lead to updates in the main documentation.

For example, the `decompiling-3396-byte-main` need, which focused on performance, resulted in a feature record `docs/features/decompiling-3396-byte-main/record.json`. This record details the opportunity, the specific challenge, the binary and selector used, the phase and modules involved, the kind of change, the option introduced (`pdatainterior`), and the gating rationale [docs/features/decompiling-3396-byte-main/record.json:1-26](). It also includes a detailed `measurement` section with A/B testing results and a `residue_map` showing performance breakdowns [docs/features/decompiling-3396-byte-main/record.json:31-73]().

The `pr_body.md` file associated with a feature (e.g., `docs/features/decompiling-3396-byte-main/pr_body.md`) provides a summary of the problem, the fix, and the tests conducted, including gate checks like `make test` and `make test-stages` [docs/features/decompiling-3396-byte-main/pr_body.md:1-54](). This ensures that every significant change is thoroughly documented and verified.

The `touches` field in the `re-needs/index.json` entry links directly to the code entities affected by the fix, such as `decompiler/crates/kuna-decomp/src/p4_calls/funcdata_callsite.rs` [docs/re-needs/index.json:50-50]() for argument recovery issues, or `decompiler/crates/kuna-analysis/src/loader` [docs/re-needs/mach-o-entry-function.md:17-17]() for loader-related problems.

```mermaid
graph TD
    A[Need: "decompiling-3396-byte-main"] --> B[docs/re-needs/decompiling-3396-byte-main.md]
    B --> C{Feature Record: docs/features/decompiling-3396-byte-main/record.json}
    C --> C1[opportunity: "decompiling-3396-byte-main"]
    C --> C2[need_id: "decompiling-3396-byte-main"]
    C --> C3[option: "pdatainterior"]
    C --> C4[modules: "decompiler/crates/kuna-analysis/src/analyzers/entry/kuna_pdatainterior.rs"]
    C --> C5[measurement: {on_median_ms: 9988, off_median_ms: 10432, ...}]
    C --> C6[gates: {"make test": "PARITY OK", ...}]

    B --> D{PR Body: docs/features/decompiling-3396-byte-main/pr_body.md}
    D --> D1[Problem Description]
    D --> D2[Fix Details]
    D --> D3[Test Results]

    E[Need: "mach-o-entry-function"] --> F[docs/re-needs/mach-o-entry-function.md]
    F --> G[touches: "decompiler/crates/kuna-analysis/src/loader"]

    style C4 fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Integration of re-needs with Docs and Features
Sources:
[docs/re-needs/decompiling-3396-byte-main.md:1-24]()
[docs/features/decompiling-3396-byte-main/record.json:1-99]()
[docs/features/decompiling-3396-byte-main/pr_body.md:1-54]()
[docs/re-needs/index.json:50-50]()
[docs/re-needs/mach-o-entry-function.md:17-17]()

---

# Page: re-pipe and Improvement Pipeline Scripts



<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases.rs)
- [docs/improvement-pipeline.md](docs/improvement-pipeline.md)
- [docs/re-pipeline.md](docs/re-pipeline.md)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/pipeline/config.py](scripts/pipeline/config.py)
- [scripts/pipeline/prdemo.py](scripts/pipeline/prdemo.py)
- [scripts/pipeline/select.py](scripts/pipeline/select.py)
- [scripts/pipeline/state.py](scripts/pipeline/state.py)
- [scripts/pipeline/status.py](scripts/pipeline/status.py)
- [scripts/pipeline/timeit.py](scripts/pipeline/timeit.py)
- [scripts/pipeline/units.py](scripts/pipeline/units.py)
- [scripts/repipe/captain.py](scripts/repipe/captain.py)
- [scripts/repipe/cluster.py](scripts/repipe/cluster.py)
- [scripts/repipe/config.py](scripts/repipe/config.py)
- [scripts/repipe/mergecheck.py](scripts/repipe/mergecheck.py)
- [scripts/repipe/needs.py](scripts/repipe/needs.py)
- [scripts/repipe/probe.py](scripts/repipe/probe.py)
- [scripts/repipe/render_tester_prompt.py](scripts/repipe/render_tester_prompt.py)
- [scripts/repipe/select.py](scripts/repipe/select.py)
- [scripts/repipe/status.py](scripts/repipe/status.py)
- [scripts/repipe/supervisor_lock.py](scripts/repipe/supervisor_lock.py)
- [scripts/repipe/verify.py](scripts/repipe/verify.py)
- [scripts/repipe/webui.py](scripts/repipe/webui.py)
- [tools/pipeline/install_gh.sh](tools/pipeline/install_gh.sh)
- [tools/pipeline/open_pr.sh](tools/pipeline/open_pr.sh)
- [tools/pipeline/run.sh](tools/pipeline/run.sh)
- [tools/pipeline/worker.sh](tools/pipeline/worker.sh)
- [tools/pipeline/worker_prompt.md](tools/pipeline/worker_prompt.md)
- [tools/repipe/builder_prompt.md](tools/repipe/builder_prompt.md)
- [tools/repipe/captain.sh](tools/repipe/captain.sh)
- [tools/repipe/captain_prompt.md](tools/repipe/captain_prompt.md)
- [tools/repipe/fixtures/concurrent_launcher_python.py](tools/repipe/fixtures/concurrent_launcher_python.py)
- [tools/repipe/fixtures/supervisor_lock_tree.sh](tools/repipe/fixtures/supervisor_lock_tree.sh)
- [tools/repipe/run.sh](tools/repipe/run.sh)
- [tools/repipe/smoke.sh](tools/repipe/smoke.sh)
- [tools/repipe/tester.sh](tools/repipe/tester.sh)
- [tools/repipe/tester_prompt.md](tools/repipe/tester_prompt.md)

</details>

The purpose and scope of this section covers the automated improvement pipelines located in `scripts/repipe/` and `tools/repipe/`, alongside their sister tooling in `scripts/pipeline/` and `tools/pipeline/`. These scripts orchestrate autonomous AI agent loops—specifically the RE-friction loop (`docs/re-pipeline.md`) and the angr-inspired quality improvement loop (`docs/improvement-pipeline.md`)—driving kuna’s development from bug discovery to root-cause mitigation, building, verification, and PR merging without human intervention.

---

### 1. The Captain and State Machine Framework (`scripts/repipe/captain.py`)

The orchestration engine runs deterministic Python state machines directed by an LLM captain [scripts/repipe/captain.py:1-18](). Three concurrent state machines govern the loop: the **Supervisor** lifecycle, the **Test Track**, and the **Build Track** [scripts/repipe/captain.py:37-70](). 

Transitions are strictly validated against lookup tables [scripts/repipe/captain.py:132-146](). Illegal transitions raise an `IllegalTransition` exception and exit with status `2` [scripts/repipe/captain.py:73-74, 143-145](). This guarantees that the LLM captain can dictate strategic direction (e.g., clustering residue or approving proposals), but cannot bypass executable gates like workspace verification or acceptance testing.

```mermaid
graph TD
    subgraph "State Machine Layer"
        A["SUPERVISOR"] -->|BOOT| B["RUNNING"]
        B -->|DRAINING| C["DRAINING"]
        C -->|STOPPED| D["STOPPED"]
        
        E["TEST_TRACK"] -->|T_PLAN| F["T_WORKSPACE"]
        F -->|T_FANOUT| G["T_DRAIN"]
        G -->|T_GATE| H["T_DEDUP"]
        
        I["BUILD_TRACK"] -->|B_PLAN| J["B_FANOUT"]
        J -->|B_DRAIN| K["B_MERGE"]
        K -->|B_VERIFY| L["B_DONE"]
    end
    
    subgraph "Code Entities"
        M["scripts/repipe/captain.py:transition()"] -->|Guards| A
        M -->|Guards| E
        M -->|Guards| I
        N["scripts/repipe/captain.py:_round_lock()"] -->|Serializes| M
    end

    A -.-> M
    E -.-> M
    I -.-> M
```
*Diagram 1: State Machine Architecture bridging natural-language round orchestration with `scripts/repipe/captain.py` functions.*

Rounds are isolated into directories under `.kuna-repipe/rounds/<n>/` [scripts/repipe/captain.py:77-80](). Read-modify-write operations on round state documents use file locking via `fcntl.flock` to prevent data loss when asynchronous agent heartbeats overlap with captain ticks [scripts/repipe/captain.py:96-111]().

Sources: `scripts/repipe/captain.py` [scripts/repipe/captain.py:1-156]()

---

### 2. Tester Role and Containment Arena (`tools/repipe/tester.sh`, `tools/repipe/tester_prompt.md`)

Testers execute inside isolated sandboxes to reverse-engineer challenge binaries from the dataset (`~/github/kuna-re-dataset`) using `kuna` as their primary static analysis tool [tools/repipe/tester.sh:3-43](), [tools/repipe/tester_prompt.md:1-20](). 

To prevent data leakage (since raw dataset items contain plaintext flags, full solution writeups, and keygens), **containment is enforced via mount namespaces and tmpfs overlays** rather than mere prompt instructions [tools/repipe/tester.sh:10-20](). 

```mermaid
graph TD
    subgraph "Sandbox and Execution Space"
        A["bwrap"] -->|Namespace isolation| B["Tmpfs Mounted Dataset"]
        A -->|Binds| C["Sanitized Arena /target"]
        D["tools/repipe/tester.sh"] -->|Configures| A
        E["bin/kuna and bin/ida-decompile"] -->|Meters Calls| F["notes/toolcalls.jsonl"]
    end
    
    subgraph "Agent Integration"
        G["codex exec"] -->|Consumes| H["tools/repipe/tester_prompt.md"]
        G -->|Outputs| I["report.json"]
    end

    C -.-> G
    F -.-> G
```
*Diagram 2: Tester Containment and Metering Architecture.*

Key operational elements of the tester framework include:
* **Bubblewrap (`bwrap`) Sandboxing**: The dataset root is mounted away or replaced by an empty tmpfs [tools/repipe/run.sh](). Network access is explicitly disabled (`network_access=false`) [tools/repipe/tester.sh:136]().
* **Metering Shims**: The arena's `bin/` directory is prepended to the `PATH` [tools/repipe/tester.sh:51-52](). Wrapper binaries for `kuna` and `ida-decompile` transparently log arguments, exit codes, and wall-clock times to `notes/toolcalls.jsonl` [tools/repipe/tester.sh:47-51]().
* **Rigid Prompt Contract**: Testers are instructed to record every friction point as a structured observation containing two executable assertions: a `probe` (asserting current bad behavior, must pass on today's kuna) and an `acceptance` (asserting desired behavior, must fail on today's kuna) [tools/repipe/tester_prompt.md:60-65]().

Sources: `tools/repipe/tester.sh` [tools/repipe/tester.sh:1-142](), `tools/repipe/tester_prompt.md` [tools/repipe/tester_prompt.md:1-120]()

---

### 3. Feature Workers and Builders (`tools/pipeline/worker.sh`, `tools/repipe/builder_prompt.md`)

When a need is admitted to the build track, feature workers operate inside isolated git worktrees [tools/pipeline/worker.sh:1-10](). Workers run under either Claude Code or OpenAI Codex (with strict model constraints such as `gpt-5.6-sol` and `high`/`xhigh`/`max` reasoning effort) [tools/pipeline/worker.sh:16-64]().

Builders operate under two distinct tracks defined in `tools/repipe/builder_prompt.md`:
1. **`tooling` Track**: Addresses missing subcommands, JSON serialization gaps, or CLI error handling. These changes do *not* modify emitted C code, and therefore do *not* require option registrations in `phases.toml` [tools/repipe/builder_prompt.md:41-61]().
2. **`quality` Track**: Addresses incorrect or sub-optimal decompiled C output for specific functions. This track follows the full structural ritual: creating a new `kuna_<slug>.rs` pass within the owning phase folder under `decompiler/crates/kuna-decomp/src/`, adding a fully populated `[[settable]]` row in `phases.toml`, registering options in `options.rs`, and ensuring speed budgets are respected [tools/repipe/builder_prompt.md:63-83]().

Heartbeats are reported back to the shared state manager via CLI invocations [tools/pipeline/worker.sh:34-37]():
```bash
python3 -m scripts.pipeline.state update --worker <WORKER_ID> --phase <PHASE>
```

Sources: `tools/pipeline/worker.sh` [tools/pipeline/worker.sh:1-139](), `tools/repipe/builder_prompt.md` [tools/repipe/builder_prompt.md:1-128]()

---

### 4. The Two-Arm Gate & Verification Engine (`scripts/repipe/verify.py`, `scripts/repipe/probe.py`)

No tester observation or narrative description reaches the builder queue without passing through the two-arm verification gate implemented in `scripts/repipe/verify.py` and backed by `scripts/repipe/probe.py` [scripts/repipe/verify.py:1-10](). 

Every observation's `probe` and `acceptance` are replayed against a freshly built `kuna` binary at a pinned Git commit hash (`head_sha()`) [scripts/repipe/verify.py:95-103]().

```mermaid
graph TD
    subgraph "Verification Gate Logic"
        A["scripts/repipe/verify.py:gate()"] -->|Evaluates| B["Probe (Must PASS)"]
        A -->|Evaluates| C["Acceptance (Must FAIL)"]
        
        B --> D{"Verdict Determination"}
        C --> D
        
        D -->|Both conditions met| E["Admitted (Sent to Builders)"]
        D -->|Probe fails| F["Not-Reproducible"]
        D -->|Acceptance passes| G["Already-Supported"]
        D -->|Inconsistent repeats| H["Flaky"]
        D -->|Missing target/binary| I["Unrunnable"]
    end
    
    subgraph "Regression & Suite"
        J["scripts/repipe/verify.py:acceptance_suite()"] -->|Re-runs against main| K["Close Need if FAIL->PASS"]
        L["scripts/repipe/verify.py:promote()"] -->|Vendors probe into| M["tests/cli/<need_id>.json"]
    end

    E -.-> J
```
*Diagram 3: Verification Gate workflow bridging evaluation scripts and verdict classifications.*

| Verdict | Probe Condition | Acceptance Condition | Action Taken |
|---|---|---|---|
| `admitted` | PASS | FAIL | Forwarded to builder queue as a verified need. |
| `not-reproducible` | FAIL | Any | Discarded as invalid reproduction. |
| `already-supported` | PASS | PASS | Logged as operator error (kuna already supports this). |
| `flaky` | Inconsistent | Inconsistent | Excluded from the active queue due to instability. |
| `unrunnable` | Error/Missing | Error/Missing | Quarantined due to broken test environment or malformed target. |

Once a feature lands on `main`, `acceptance_suite()` continually verifies active needs, closing them when acceptance checks flip to `PASS` [scripts/repipe/verify.py:28-34](). `promote()` copies acceptance assertions into permanent regression files under `tests/cli/<need_id>.json` [scripts/repipe/verify.py:36-39]().

Sources: `scripts/repipe/verify.py` [scripts/repipe/verify.py:1-155](), `scripts/repipe/probe.py` [scripts/repipe/probe.py:1-100]()

---

### 5. Monitoring, UI, and Runner Tooling (`scripts/repipe/status.py`, `scripts/repipe/webui.py`, `tools/repipe/run.sh`)

To track long-running optimization loops, `scripts/repipe/status.py` and `scripts/repipe/webui.py` provide terminal dashboards and HTTP monitoring views [scripts/repipe/status.py:1-10](). 

The status collector aggregates three core data sources:
1. The flock-guarded inventory from `scripts.pipeline.state` [scripts/pipeline/status.py:1-6]().
2. Active git worktrees via `git worktree list --porcelain` [scripts/pipeline/status.py:65-72]().
3. Open pull requests via GitHub REST API queries (`gh api`) [scripts/pipeline/status.py:91-105]().

To prevent hanging status displays when background agent processes crash unexpectedly, workers are checked directly using low-overhead OS process probes (`os.kill(pid, 0)`) rather than relying solely on stale timestamps [scripts/pipeline/status.py:122-135]().

```mermaid
graph TD
    subgraph "Runners and Orchestration"
        A["tools/repipe/run.sh"] -->|Invokes with Preflight| B["scripts.repipe.captain"]
        C["tools/repipe/smoke.sh"] -->|Executes L0/L1 Checks| D["Zero-Token Conformance Validation"]
        E["tools/pipeline/open_pr.sh"] -->|Applies full-ci Label| F["Waits for Check-Runs"]
        F -->|Squash Merges| G["main Branch"]
    end
    
    subgraph "Monitoring Entities"
        H["scripts/repipe/status.py"] -->|Collects Snapshot| I["scripts/pipeline/status.py"]
        H -->|Renders Terminal UI| J[Terminal Output]
        K["scripts/repipe/webui.py"] -->|Serves Web Dashboard| L[Browser Client]
    end
```
*Diagram 4: Orchestration and Monitoring Subsystem Architecture.*

Key shell runners include:
* `tools/repipe/run.sh`: Main entry point supporting graceful drainage (`touch .kuna-repipe/STOP`), pausing (`.kuna-repipe/PAUSE`), and hard abortion (`.kuna-repipe/ABORT`) [docs/re-pipeline.md:47-54]().
* `tools/repipe/smoke.sh`: Validates module imports, schema structures, and policy guards without spending LLM tokens [tools/repipe/smoke.sh:1-20]().
* `tools/pipeline/open_pr.sh`: Handles automated PR creation, draft management, and autonomous merging via the `full-ci` trigger label [tools/pipeline/open_pr.sh:1-24]().

Sources: `scripts/repipe/status.py` [scripts/repipe/status.py:1-83](), `scripts/pipeline/status.py` [scripts/pipeline/status.py:1-150](), `tools/pipeline/open_pr.sh` [tools/pipeline/open_pr.sh:1-124]()

---

# Page: DecBench and Nightly Benchmarking

# DecBench and Nightly Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [docs/decbench-loop.md](docs/decbench-loop.md)
- [docs/decbench/features-round4.md](docs/decbench/features-round4.md)
- [docs/decbench/features.md](docs/decbench/features.md)
- [docs/decbench/recall-measurement.md](docs/decbench/recall-measurement.md)
- [docs/decbench/triage/O0-e2fsprogs-e2fsck-save_output.md](docs/decbench/triage/O0-e2fsprogs-e2fsck-save_output.md)
- [docs/decbench/typecampaign/PROGRESS.md](docs/decbench/typecampaign/PROGRESS.md)
- [docs/decbench/typecampaign/baseline.md](docs/decbench/typecampaign/baseline.md)
- [docs/decbench/typecampaign/baseline/moved.csv](docs/decbench/typecampaign/baseline/moved.csv)
- [docs/decbench/typecampaign/baseline/report.md](docs/decbench/typecampaign/baseline/report.md)
- [docs/decbench/typecampaign/decisions.md](docs/decbench/typecampaign/decisions.md)
- [docs/decbench/typecampaign/final/analysis.json](docs/decbench/typecampaign/final/analysis.json)
- [docs/decbench/typecampaign/final/analyze.py](docs/decbench/typecampaign/final/analyze.py)
- [docs/decbench/typecampaign/final/callsite_metrics.py](docs/decbench/typecampaign/final/callsite_metrics.py)
- [docs/decbench/typecampaign/final/finalsweep.py](docs/decbench/typecampaign/final/finalsweep.py)
- [docs/decbench/typecampaign/final/fmt-main-base.c](docs/decbench/typecampaign/final/fmt-main-base.c)
- [docs/decbench/typecampaign/final/fmt-main-final-argclobber.c](docs/decbench/typecampaign/final/fmt-main-final-argclobber.c)
- [docs/decbench/typecampaign/final/fmt-main-final.c](docs/decbench/typecampaign/final/fmt-main-final.c)
- [docs/decbench/typecampaign/final/goal2.py](docs/decbench/typecampaign/final/goal2.py)
- [docs/decbench/typecampaign/final/gtclass.py](docs/decbench/typecampaign/final/gtclass.py)
- [docs/decbench/typecampaign/results.md](docs/decbench/typecampaign/results.md)
- [docs/nightly.md](docs/nightly.md)
- [scripts/decbench/config.py](scripts/decbench/config.py)
- [scripts/decbench/mine.py](scripts/decbench/mine.py)
- [scripts/decbench/rescore.py](scripts/decbench/rescore.py)
- [scripts/decbench/showcase.py](scripts/decbench/showcase.py)
- [scripts/decbench/structscore.py](scripts/decbench/structscore.py)
- [scripts/decbench/triage.py](scripts/decbench/triage.py)
- [scripts/decbench/typescore.py](scripts/decbench/typescore.py)
- [scripts/decbench/typesweep.py](scripts/decbench/typesweep.py)
- [scripts/nightly/__init__.py](scripts/nightly/__init__.py)
- [scripts/nightly/bench.py](scripts/nightly/bench.py)
- [scripts/nightly/compare.py](scripts/nightly/compare.py)
- [scripts/nightly/dataset.py](scripts/nightly/dataset.py)
- [scripts/nightly/previous.sh](scripts/nightly/previous.sh)
- [scripts/pipeline/varcensus.py](scripts/pipeline/varcensus.py)
- [scripts/tests/test_nightly.py](scripts/tests/test_nightly.py)

</details>



This page covers the automated improvement loops, benchmark infrastructure, type-recovery campaigns, triage documentation workflows, and nightly regression pipelines that drive development in `kuna`.

---

## 1. DecBench Improvement Loop and Campaign Framework

The `decbench` workflow drives automated feature campaigns by running a real-binary decompiler benchmark (`decbench`) against compiled-project corpora (`94,575` functions across `803` binaries and `39` projects) [docs/decbench-loop.md:1-14](). The primary correctness and structuring metric used is **GED** (Graph Edit Distance between Joern-parsed original source and Joern-parsed decompiled C), supplemented by `type_match` and `byte_match` [docs/decbench-loop.md:10-26]().

The campaign workflow operates on a mine-triage-fix pattern:
1. **Mining**: `decbench improvements` identifies per-function delta cases where reference decompilers (`--base angr`, `--base ida`) outperform `kuna` [docs/decbench-loop.md:15-36]().
2. **Triage & Hypotheses**: Triage records diagnose symptoms as hypotheses (`docs/decbench/features.md`, `docs/decbench/triage/`) [docs/decbench-loop.md:30-36](). A core tenet of the campaign loop is that *a symptom is evidence; a diagnosis is a hypothesis* [docs/decbench-loop.md:30-36](). Every proposed root cause is subjected to verification or refutation by secondary agents [docs/decbench/features.md:5-7]().
3. **GED vs. Correctness**: Improvements are ranked by correctness first. Structural metrics like GED are blind to types, argument lists, or operator spellings unless they alter basic block counts [docs/decbench/features.md:13-28]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TriageDocs[""docs/decbench/features.md""]
        LoopNotes[""docs/decbench-loop.md""]
    end
    subgraph "CodeEntitySpace"
        MineScript[""scripts/decbench/mine.py""]
        TriageScript[""scripts/decbench/triage.py""]
        RescoreScript[""scripts/decbench/rescore.py""]
        KunaEngine[""kuna decompile-all""]
    end
    TriageDocs --> TriageScript
    LoopNotes --> MineScript
    MineScript --> KunaEngine
    TriageScript --> KunaEngine
    KunaEngine --> RescoreScript

    Sources: docs/decbench-loop.md:1-63, docs/decbench/features.md:1-37
```

Sources: `docs/decbench-loop.md:1-63`, `docs/decbench/features.md:1-37`

---

## 2. Type-Recovery Campaign Architecture

The type-recovery campaign (`docs/decbench/typecampaign/`) systematically addresses type emission, layout synthesis, and signature propagation across multiple development rounds (`PROGRESS.md`, `decisions.md`) [docs/decbench/typecampaign/PROGRESS.md:1-8]().

Key subsystems and options introduced during the type campaign include:
- **`bytehonest`**: Reports `undefined1` on the JSON surface for residual `TYPE_UNKNOWN` bytes without altering C text output, matching upstream IDA exports [docs/decbench/typecampaign/decisions.md:7-8]().
- **`libctypes`**: Provides sized GLIBC ABI type shells (e.g., bare-named `FILE` structures with pointer-only fields) to preserve `PTRSUB` invariants through `RulePtrsubUndo` [docs/decbench/typecampaign/decisions.md:3-5]().
- **`ptrfromuse`**: Controls pointer recovery heuristics from usage contexts (`off`, `byte`, `void`) [docs/decbench/typecampaign/PROGRESS.md:21-22]().
- **`protoorder`**: Restructures function prototype ordering and propagation based on call-site requirements and recovered types [docs/decbench/typecampaign/PROGRESS.md:23]().
- **`argclobber`**: Aligns caller argument signatures with the callee's true recovered arity, eliminating phantom register spill locals (e.g., `rdx` locals) [docs/decbench/typecampaign/PROGRESS.md:24]().
- **`structsynth`**: Automatically synthesizes composite structures for anonymous record parameters, integrating with struct-crediting rules [docs/decbench/typecampaign/PROGRESS.md:28](), [docs/decbench/typecampaign/decisions.md:21-24]().

Sources: `docs/decbench/typecampaign/PROGRESS.md:1-49`, `docs/decbench/typecampaign/decisions.md:1-25`

---

## 3. Nightly Benchmarking and Regression Pipeline

The nightly workflow (`.github/workflows/nightly.yml`, `docs/nightly.md`) executes automatically on `main` at `07:17 UTC` to validate gates, track DecBench score shifts, and monitor execution speed regressions [docs/nightly.md:1-13]().

### Workflow Components

1. **Dataset Sampling (`scripts/nightly/dataset.py`)**: Reads the `optimized` config (O2-noinline, 257 binaries, 35,399 functions) at a pinned dataset revision (`DATASET_REVISION`) and selects a project-stratified round-robin sample of 96 binaries (`SAMPLE_BINARIES`) using a deterministic seed (`SAMPLE_SEED`) [scripts/nightly/dataset.py:1-107]().
2. **Timing and Execution (`scripts/nightly/bench.py`)**: Strips binaries (`strip --strip-all`) and executes `kuna decompile-all <stripped> --json --max-fn-seconds 600` [scripts/nightly/bench.py:1-70](). When a baseline build is available (`--baseline-kuna`), binaries are decompiled back-to-back with alternating execution order to perform an unbiased A/B speed test on the runner [scripts/nightly/bench.py:11-15]().
3. **Scoring and Comparison (`scripts/nightly/compare.py`)**: Loads per-function GED and `type_match` scores using DecBench's runner driver and performs paired statistical evaluations [scripts/nightly/compare.py:1-60]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NightlyDocs[""docs/nightly.md""]
        WorkflowSpec["".github/workflows/nightly.yml""]
    end
    subgraph "CodeEntitySpace"
        DatasetScript[""scripts/nightly/dataset.py""]
        BenchScript[""scripts/nightly/bench.py""]
        CompareScript[""scripts/nightly/compare.py""]
        TestNightly[""scripts/tests/test_nightly.py""]
        PreviousScript[""scripts/nightly/previous.sh""]
    end
    WorkflowSpec --> DatasetScript
    WorkflowSpec --> PreviousScript
    PreviousScript --> BenchScript
    DatasetScript --> BenchScript
    BenchScript --> CompareScript
    CompareScript --> TestNightly

    Sources: docs/nightly.md:1-112, .github/workflows/nightly.yml:1-60, scripts/nightly/bench.py:1-167
```

Sources: `docs/nightly.md:1-112`, `.github/workflows/nightly.yml:1-60`, `scripts/nightly/bench.py:1-167`, `scripts/nightly/dataset.py:1-107`, `scripts/nightly/compare.py:1-60`

### Statistical Evaluation & Regression Criteria

`scripts/nightly/compare.py` applies two exact statistical tests per metric under the null hypothesis that score movements are equally likely to be gains or losses:
- **Perfect Rate**: McNemar's exact test on functions that became perfect (`GED == 0`, `type_match == 1.0`) versus those that stopped being perfect [scripts/nightly/compare.py:9-10]().
- **Value**: The two-sided sign test (`compare.binom_two_sided`) on functions whose continuous scores improved versus worsened [scripts/nightly/compare.py:11-12](), [scripts/tests/test_nightly.py:32-38]().
- **Holm-Bonferroni Correction**: All four p-values are adjusted together (`compare.holm`), with significance threshold $\alpha = 0.01$ [scripts/tests/test_nightly.py:40-46]().
- **Speed Regression**: Evaluates total decompile CPU time over binaries using a bootstrap ratio interval (`compare.bootstrap_ratio`). A regression is flagged only if the 95% confidence interval excludes zero **and** total CPU time increases by $>5\%$ on a sufficient sample size (`MIN_SPEED_BINARIES`) [scripts/nightly/compare.py:16-19](), [scripts/tests/test_nightly.py:47-54]().

Sources: `scripts/nightly/compare.py:1-166`, `scripts/tests/test_nightly.py:1-144`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.exe](decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.py](decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.py)
- [decompiler/crates/kuna-base/src/xml.rs](decompiler/crates/kuna-base/src/xml.rs)
- [decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs](decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs)
- [decompiler/crates/kuna-cli/tests/volatile_qualifiers_cli.rs](decompiler/crates/kuna-cli/tests/volatile_qualifiers_cli.rs)
- [decompiler/crates/kuna-console/src/assertions.rs](decompiler/crates/kuna-console/src/assertions.rs)
- [decompiler/crates/kuna-console/src/grammar.rs](decompiler/crates/kuna-console/src/grammar.rs)
- [decompiler/crates/kuna-console/src/grammar/tests.rs](decompiler/crates/kuna-console/src/grammar/tests.rs)
- [decompiler/crates/kuna-console/src/ifacedecomp.rs](decompiler/crates/kuna-console/src/ifacedecomp.rs)
- [decompiler/crates/kuna-console/tests/verify_assertplane.rs](decompiler/crates/kuna-console/tests/verify_assertplane.rs)
- [decompiler/crates/kuna-decomp/phases.toml](decompiler/crates/kuna-decomp/phases.toml)
- [decompiler/crates/kuna-decomp/src/infra/architecture.rs](decompiler/crates/kuna-decomp/src/infra/architecture.rs)
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs](decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_option_dispatch.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_option_dispatch.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/options.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/options.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs](decompiler/crates/kuna-decomp/src/p2_lift/flow.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/mod.rs](decompiler/crates/kuna-decomp/src/p2_lift/mod.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_volatileload.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_volatileload.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/mod.rs](decompiler/crates/kuna-decomp/src/p4_calls/mod.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/coreaction_infertypes.rs](decompiler/crates/kuna-decomp/src/p5_types/coreaction_infertypes.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal/tests.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal/tests.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_varargfloat.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_varargfloat.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/mod.rs](decompiler/crates/kuna-decomp/src/p5_types/mod.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs](decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/mod.rs](decompiler/crates/kuna-decomp/src/p6_variables/mod.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs](decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap/tests.rs](decompiler/crates/kuna-decomp/src/p6_variables/varmap/tests.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/cast.rs](decompiler/crates/kuna-decomp/src/p9_emit/cast.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs](decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langc.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_langc.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/mod.rs](decompiler/crates/kuna-decomp/src/p9_emit/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs)
- [decompiler/crates/kuna-decomp/src/substrate/context.rs](decompiler/crates/kuna-decomp/src/substrate/context.rs)
- [decompiler/crates/kuna-decomp/src/substrate/dtype.rs](decompiler/crates/kuna-decomp/src/substrate/dtype.rs)
- [decompiler/crates/kuna-decomp/src/substrate/funcdata.rs](decompiler/crates/kuna-decomp/src/substrate/funcdata.rs)
- [decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs](decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs)
- [decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json](decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json)
- [decompiler/crates/kuna-wasm/src/lib.rs](decompiler/crates/kuna-wasm/src/lib.rs)
- [decompiler/crates/kuna-wasm/src/study_tests.rs](decompiler/crates/kuna-wasm/src/study_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/baseline-stages.json](docs/baseline-stages.json)
- [docs/history.md](docs/history.md)
- [docs/options.md](docs/options.md)
- [docs/spec/02-lift-and-flow.md](docs/spec/02-lift-and-flow.md)
- [docs/spec/03-ssa-and-simplification.md](docs/spec/03-ssa-and-simplification.md)
- [docs/spec/04-calls-and-prototypes.md](docs/spec/04-calls-and-prototypes.md)
- [docs/spec/05-types.md](docs/spec/05-types.md)
- [docs/spec/06-variables-and-merge.md](docs/spec/06-variables-and-merge.md)
- [docs/spec/09-emission.md](docs/spec/09-emission.md)
- [docs/web-integration.md](docs/web-integration.md)
- [integrations/web/README.md](integrations/web/README.md)
- [integrations/web/build.sh](integrations/web/build.sh)
- [integrations/web/decompile/base64.js](integrations/web/decompile/base64.js)
- [integrations/web/decompile/index.html](integrations/web/decompile/index.html)
- [integrations/web/index.html](integrations/web/index.html)
- [integrations/web/kuna-web.js](integrations/web/kuna-web.js)
- [integrations/web/kuna-worker-client.js](integrations/web/kuna-worker-client.js)
- [integrations/web/kuna-worker.js](integrations/web/kuna-worker.js)
- [integrations/web/test/cdp-client-startup.mjs](integrations/web/test/cdp-client-startup.mjs)
- [integrations/web/test/cdp-client.mjs](integrations/web/test/cdp-client.mjs)
- [integrations/web/test/glue.mjs](integrations/web/test/glue.mjs)
- [integrations/web/test/parity.mjs](integrations/web/test/parity.mjs)
- [integrations/web/test/worker-errors.mjs](integrations/web/test/worker-errors.mjs)
- [integrations/web/test/worker.mjs](integrations/web/test/worker.mjs)
- [tests/stages/README.md](tests/stages/README.md)
- [tests/stages/kuna-calleeprotostack-homeslot.xml](tests/stages/kuna-calleeprotostack-homeslot.xml)
- [tests/stages/kuna-custom-call-storage.xml](tests/stages/kuna-custom-call-storage.xml)

</details>



## Purpose and Scope

This page defines technical terms, core abstractions, architectural components, and workflow identifiers specific to the `kuna` decompiler codebase. Each entry details its role, implementation location, data structures, and interactions within the Rust port of the decompiler pipeline.

---

## 1. Phase Model and Architectural Core

### P0–P9 Phases
The discrete stages governing whole-program analysis, function decompilation, IR simplification, type inference, variable merging, and final emission. 
- **P0**: Knowledge and configuration plane (`[decompiler/crates/kuna-decomp/phases.toml]()`).
- **P1**: Code/data partitioning and symbol mapping (`ActionMapGlobals`).
- **P2**: Lift and flow recovery (`FlowInfo`, basic blocks, switch normalization).
- **P3**: SSA construction and simplification via the heritage engine and simplification rule pools (`[decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs]()`).
- **P4**: Calls, prototypes, and ABI recovery (`ProtoModel`, `fspec`).
- **P5**: Type system and inference propagation (`TypeFactory`, `ActionInferTypes`).
- **P6**: Variable merging, cover computation, and stack frame recovery (`HighVariable`, `ScopeLocal`).
- **P7–P8**: Region and control-flow structure recovery into structured blocks (`BlockGraph`).
- **P9**: Surface rendering, cast insertion, and code emission (`PrintC`).

Sources: `[decompiler/crates/kuna-decomp/phases.toml:1-250]()`, `[docs/history.md:17-35]()`

### Architecture
The central decompiler god object (`Architecture`) owning the translation engine (`Translate`/Sleigh), symbol database (`Database`), option database (`OptionDatabase`), action database (`ActionDatabase`), and analysis-tuning flags.

```mermaid
graph TD
    subcode [Code Entities]
    Arch[Architecture] --> Trans[Translate / Sleigh]
    Arch --> OptDb[OptionDatabase]
    Arch --> ActDb[ActionDatabase]
    Arch --> SymDb [Database]
    Arch --> UserOp[UserOpManage]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[decompiler/crates/kuna-decomp/src/infra/architecture.rs:1-46]()`

### OptionDatabase
The hierarchical configuration container storing settable decompiler flags, pass controls, and presentation parameters registered in `phases.toml`. Queried via `--option` or console commands.

Sources: `[decompiler/crates/kuna-decomp/phases.toml:1-250](), [decompiler/crates/kuna-decomp/src/infra/architecture.rs:46-72]()`

### P0 Assertion
A structured configuration or rule constraint declared at the knowledge plane (P0) or via test suite XML files (`<stringmatch>` or command options) that governs subsequent pipeline execution.

Sources: `[tests/stages/README.md:1-42]()`

### DIV-N
Divergence identifiers (e.g., `DIV-1` through `DIV-39`) cataloging intentional departures from upstream Ghidra behavior, covering formatting defaults, pointer arithmetic rules, and platform-specific simplifications.

Sources: `[docs/history.md:1-16]()`, `[docs/spec/09-emission.md:20-47]()`

---

## 2. Core Intermediate Representation (IR) and Data Structures

### Funcdata
The primary container for a single function's decompilation state, holding control-flow block graphs, variable banks (`VarnodeBank`), operation banks (`PcodeOpBank`), and local scopes.

```mermaid
graph TD
    subcode [Funcdata Internal Layout]
    FD[Funcdata] --> BB[BlockGraph / BasicBlocks]
    FD --> VB[VarnodeBank]
    FD --> PB[PcodeOpBank]
    FD --> CS[ScopeLocal]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[decompiler/crates/kuna-decomp/src/substrate/funcdata.rs:1-50]()`

### Varnode
The atomic storage unit in P-code IR, combining an address space (`AddrSpace`), an offset within that space, and a byte size (`size`). Represents registers, memory locations, and temporary variables.

Sources: `[decompiler/crates/kuna-decomp/src/substrate/funcdata.rs:1-100]()`

### PcodeOp
An intermediate representation instruction consisting of an opcode (`OpCode`), an optional output `Varnode`, and a list of input `Varnode` operands.

Sources: `[decompiler/crates/kuna-decomp/src/substrate/funcdata.rs:1-120]()`

### HighVariable
A high-level program variable formed during P6 variable merging by grouping related SSA `Varnode` expressions that represent a single logical variable across assignments and uses.

Sources: `[decompiler/crates/kuna-decomp/src/p6_variables/mod.rs:1-45]()`

### Cover
The live range representation tracking where a `Varnode` or `HighVariable` is active across basic blocks and instruction sequences, used by the merge engine to prevent illegal lifetime overlapping.

Sources: `[decompiler/crates/kuna-decomp/src/p6_variables/mod.rs:30-45]()`

### Heritage
The SSA construction engine (P3) that analyzes memory stores and loads, inserts `PHI` nodes, and promotes RAM-backed locations into clean static single assignment varnode webs.

Sources: `[decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs:1-60]()`

### AIF
Analysis Intermediate Format, an auxiliary serialization representation used for debugging snapshots and stage boundary captures between compiler passes.

Sources: `[docs/history.md:66-80]()`

### FuncProto / fspec
Function prototype representations (`FuncProto`) and calling convention specification models (`fspec`) that define parameter passing rules, return locations, and stack cleanups for target ABIs.

Sources: `[docs/spec/04-calls-and-prototypes.md:1-40]()`

### ScopeLocal
The local symbol scope associated with a `Funcdata` instance, managing local variable declarations, stack frame offsets (`varmap`), and parameter bindings.

Sources: `[decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:1-50]()`

---

## 3. Execution, Actions, and Translation

### Action / Rule
The extensible rule engine framework. An `Action` represents a pipeline phase or iterative driver loop containing multiple conditional sub-actions; a `Rule` is a localized transformation pattern applied to individual `PcodeOp` nodes.

Sources: `[decompiler/crates/kuna-decomp/src/action/mod.rs:1-50]()`

### Translate
The processor-independent translation interface implemented by SLEIGH (`Sleigh`), converting raw machine instructions into P-code operations and providing register layout metadata.

Sources: `[decompiler/crates/kuna-decomp/src/infra/architecture.rs:46-80]()`

### Listing
The whole-binary linear address representation (`kuna-analysis`) managing recursive-descent disassembly walks, instruction boundaries, and metadata overlays.

Sources: `[docs/history.md:30-40]()`

### Xref Alias Class
Cross-reference categorization model tracking code-to-code, data-to-code, and pointer-alias references across the disassembled binary image.

Sources: `[docs/history.md:30-40]()`

### Stash → Flags → Gated Commit
The state-mutation protocol used inside the interactive console engine (`decomp_dbg`) to stage configuration updates, validate flags, and atomically commit them to the live `Architecture` instance.

Sources: `[decompiler/crates/kuna-console/src/ifacedecomp.rs:1-80]()`

### decomp_dbg
The interactive console harness binary providing command-line inspection, rule tracing, step-through decompilation, and scripting capabilities.

Sources: `[decompiler/crates/kuna-console/src/ifacedecomp.rs:1-50]()`, `[docs/history.md:36-45]()`

---

## 4. SLEIGH, Serialization, and Validation

### SLEIGH / slacomp / .sla
SLEIGH is the processor specification language. `slacomp` is the Rust-ported SLEIGH compiler that parses `.spec`, `.sinc`, and `.slaspec` files into compiled binary `.sla` specification artifacts utilized by the `Translate` engine.

Sources: `[docs/history.md:25-35]()`

### kuna-wasm
The WebAssembly compilation target (`kuna-wasm`) and browser integration crate providing a WASI virtual filesystem shim, worker glue, and web-based UI decompiler bindings.

Sources: `[decompiler/crates/kuna-wasm/src/lib.rs:1-50]()`, `[docs/web-integration.md:1-30]()`

### Datatest
An XML-driven regression test suite containing bytechunks, console scripts, and expected string matches executed against functions to ensure semantic parity.

Sources: `[tests/stages/README.md:1-30]()`, `[docs/history.md:35-50]()`

### Baseline
JSON-formatted baseline ledgers (`baseline.json` and `baseline-stages.json`) recording expected passing assertion lists for datatest suites to prevent functional regressions.

Sources: `[docs/baseline-stages.json:1-30](), [tests/stages/README.md:1-25]()`

### re-need / probe
Automated tracking schema (`re-needs`) capturing feature requests, probe JSON descriptions, decision logs, and experimental hypotheses driving iterative improvements.

Sources: `[docs/history.md:1-16]()`

### DecBench
The whole-binary benchmarking loop and performance suite used to mine real-world binaries, triage compiler regression issues, and score type recovery recall against competitor decompilers.

Sources: `[docs/history.md:30-40]()`