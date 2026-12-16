<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · page 7 Build System and Development Tools · fetched 2026-11-19 -->

# Build System and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/prettyplease/Cargo.toml](dependencies/prettyplease/Cargo.toml)
- [dependencies/syn/Cargo.toml](dependencies/syn/Cargo.toml)
- [source/Cargo.lock](source/Cargo.lock)
- [source/Cargo.toml](source/Cargo.toml)
- [source/builtin/Cargo.toml](source/builtin/Cargo.toml)
- [source/builtin_macros/Cargo.toml](source/builtin_macros/Cargo.toml)
- [source/cargo-verus/src/subcommands.rs](source/cargo-verus/src/subcommands.rs)
- [source/state_machines_macros/Cargo.toml](source/state_machines_macros/Cargo.toml)
- [source/tools/line_count/Cargo.toml](source/tools/line_count/Cargo.toml)
- [source/vstd/Cargo.toml](source/vstd/Cargo.toml)

</details>



The Verus build system and development tooling provide the infrastructure required to compile, verify, and test verified Rust projects. It manages compiler toolchains, workspace crates, custom build wrappers like `vargo` [tools/vargo/src/main.rs]() and `cargo-verus` [source/cargo-verus/src/subcommands.rs](), and continuous integration pipelines.

**Title: Build Infrastructure Overview**
```mermaid
graph TB
    subgraph UserInterface["User Interface"]
        CV["cargo_verus CLI<br/>source/cargo-verus/"]
    end
    
    subgraph Orchestrator["Build Orchestration"]
        VG["vargo Build Tool<br/>tools/vargo/"]
        VB["vstd_build<br/>source/vstd_build/"]
    end
    
    subgraph CompilerDriver["Compiler & Verifier"]
        RV["rust_verify<br/>source/rust_verify/"]
        VIR["vir crate<br/>source/vir/"]
        AIR["air crate<br/>source/air/"]
    end
    
    CV -->|"RUSTC_WRAPPER"| RV
    VG -->|"invokes cargo"| CV
    VG -->|"spawns"| VB
    VB -->|"builds vstd"| RV
    RV -->|"uses"| VIR
    VIR -->|"lowers to"| AIR
```
Sources: [source/cargo-verus/src/subcommands.rs:1-388](), [tools/vargo/src/main.rs:1-137](), [source/vstd_build/src/main.rs:1-161]()

## 7.1. Crate Structure and Dependencies

Verus is organized as a Cargo workspace [source/Cargo.toml:1-24]() containing core compiler crates, procedural macros, runtime libraries, and specific `rustc` forks (`rustc_mir_build` [source/Cargo.toml:90]() and `rustc_hir_analysis` [source/Cargo.toml:91]()). The workspace separates syntax processing (`verus_syn` [dependencies/syn/Cargo.toml](), `verus_prettyplease` [dependencies/prettyplease/Cargo.toml]()), macro expansions (`verus_builtin_macros` [source/builtin_macros/Cargo.toml](), `verus_state_machines_macros` [source/state_machines_macros/Cargo.toml]()), and standard libraries (`vstd` [source/vstd/Cargo.toml]()).

For deep technical details on workspace organization, crate dependencies, and rustc forks, see [Crate Structure and Dependencies](#7.1).

Sources: [source/Cargo.toml:1-97](), [source/vstd/Cargo.toml:1-47]()

## 7.2. vargo Build Tool

`vargo` is the custom build orchestrator for the Verus repository [tools/vargo/src/main.rs]() [tools/vargo/src/main.rs:1-137](). It wraps standard Cargo commands to manage the complex compilation and verification pipeline, coordinates Z3 and CVC5 SMT solver acquisition [tools/vargo/src/smt_solver.rs](), sets up target artifacts in `target-verus/` [tools/vargo/src/context.rs](), and invokes the `vstd_build` utility [source/vstd_build/src/main.rs]() to build the standard library.

For details on the vargo wrapper, its commands, environment setup, and the vstd build process, see [vargo Build Tool](#7.2).

Sources: [tools/vargo/src/main.rs:1-137](), [source/vstd_build/src/main.rs:1-161]()

## 7.3. cargo-verus CLI

`cargo-verus` is the user-facing command-line interface for integrating Verus into standard Cargo projects [source/cargo-verus/src/subcommands.rs]() [source/cargo-verus/src/subcommands.rs:1-388](). It sets up `RUSTC_WRAPPER=verus`, manages toolchain manifests, parses project metadata [source/cargo-verus/src/metadata.rs](), and communicates compilation and verification flags to the Verus driver via a structured environment variable protocol (`VERUS_DRIVER_ARGS` and `VERUS_DRIVER_ARGS_FOR`) [source/cargo-verus/src/subcommands.rs:13-30]().

For details on cargo-verus integration, subcommands, and environment variable protocols, see [cargo-verus CLI](#7.3).

Sources: [source/cargo-verus/src/subcommands.rs:1-388]()

## 7.4. CI/CD Pipeline

The Verus continuous integration pipeline automates building, multi-platform releases, documentation deployment, and regression testing via GitHub Actions. It also integrates with external test harnesses such as Verita to ensure long-term stability across language updates and verifier changes.

For details on GitHub Actions workflows, release processes, and external regression harnesses, see [CI/CD Pipeline](#7.4).

Sources: [source/Cargo.toml:1-24]()

## 7.5. Testing Infrastructure

Verus relies on a comprehensive testing framework centered around the `rust_verify_test` crate [source/Cargo.toml:13]() and the `rust_verify_test_macros` crate [source/Cargo.toml:14](). It includes test harnesses (`common/mod.rs`), custom test macros, example-based verification tests, and automated test runners that validate correct proof checking and error reporting.

For details on the test harness, test macros, and how to write verification tests, see [Testing Infrastructure](#7.5).

Sources: [source/Cargo.toml:13-14]()

## 7.6. Documentation and Auxiliary Tools

The ecosystem includes several auxiliary tools supporting development and documentation, such as `verusdoc` [source/Cargo.toml:16]() for generating documentation with verification specs, `mdbook` guides, and proof-metric utilities like the `line_count` tool [source/Cargo.toml:20]() that measure code size and verification annotation density.

For details on verusdoc, guides, line_count proof metrics, and doc scripts, see [Documentation and Auxiliary Tools](#7.6).

Sources: [source/Cargo.toml:16-20]()

---

