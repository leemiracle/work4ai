<!-- source: DeepWiki mcp.deepwiki.com · repo pionxzh/wakaru · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [crates/cli/src/discovery.rs](crates/cli/src/discovery.rs)
- [crates/core/src/driver/unpack/dead_module.rs](crates/core/src/driver/unpack/dead_module.rs)
- [crates/core/src/driver/unpack/filename_recovery.rs](crates/core/src/driver/unpack/filename_recovery.rs)
- [crates/core/src/output_validate.rs](crates/core/src/output_validate.rs)
- [crates/core/tests/dead_module_elimination.rs](crates/core/tests/dead_module_elimination.rs)
- [crates/core/tests/filename_recovery.rs](crates/core/tests/filename_recovery.rs)
- [crates/core/tests/output_validate_check.rs](crates/core/tests/output_validate_check.rs)
- [docs/README.md](docs/README.md)
- [docs/debugging.md](docs/debugging.md)
- [docs/proposals/README.md](docs/proposals/README.md)
- [docs/proposals/public-path-facade.md](docs/proposals/public-path-facade.md)
- [docs/proposals/webpack-namespace-reexport-recovery.md](docs/proposals/webpack-namespace-reexport-recovery.md)
- [docs/reviewing.md](docs/reviewing.md)
- [docs/testing.md](docs/testing.md)

</details>



This page serves as a high-level guide for contributors working on the Wakaru codebase. It outlines repository conventions (`AGENTS.md`/`CLAUDE.md`), AST utilities, debugging tools, testing frameworks, correctness harnesses, and the build/release infrastructure. 

For detailed technical deep dives, refer to the child pages linked throughout this section.

Sources: [AGENTS.md:1-40](), [CLAUDE.md:1-40]()

---

## Workspace Structure and Conventions

Wakaru is a deterministic Rust-based JavaScript decompiler and bundle unpacker written using the SWC AST ecosystem [AGENTS.md:3-5](). The workspace is organized into five distinct crates under the `crates/` directory [AGENTS.md:5](). Repository conventions are documented in [AGENTS.md]() and [CLAUDE.md](), which provide task-specific reading maps and build instructions.

Title: "Workspace Crate Layout"
```mermaid
graph TD
    ROOT["wakaru workspace root"] --> CORE["wakaru-core<br/>crates/core"]
    ROOT --> WAKARU["wakaru (facade)<br/>crates/wakaru"]
    ROOT --> CLI["wakaru-cli<br/>crates/cli"]
    ROOT --> FORMATTER["wakaru-formatter<br/>crates/formatter"]
    ROOT --> WASM["wakaru-wasm<br/>crates/wasm"]

    CORE --> |"Internal Engine"| CLI
    CORE --> |"API Surface"| WAKARU
    CORE --> |"AST Transformations"| FORMATTER
    CORE --> |"Browser Bridge"| WASM
```
Sources: [AGENTS.md:5](), [CONTRIBUTING.md:50-62]()

---

## 6.1 AST Utilities and Analysis

The internal engine (`wakaru-core`) relies on a robust shared analysis infrastructure. This includes `BindingUseIndex` for tracking lexical binding references, binding facts, helper matchers, match context utilities, declaration analysis, evaluation utilities (`eval utils`), SWC safety helpers, and identifier naming utilities (`js_names`). These components ensure that AST transformations preserve variable scopes, references, and semantics across rewriting passes.

For details, see [AST Utilities and Analysis](#6.1).

Sources: [AGENTS.md:3-5](), [CONTRIBUTING.md:107-116]()

---

## 6.2 Testing

The testing infrastructure encompasses test suites under `crates/core/tests`, snapshot testing via `insta`, test fixtures, generated bundles, configuration for `cargo-nextest`, and emitted module validation (`crates/core/src/output_validate.rs`). Contributors must run focused regression tests alongside the full core suite and validation checks before submitting changes [docs/testing.md:61-119]().

Title: "Testing and Validation Pipeline"
```mermaid
graph LR
    INPUT["Source Code / Bundle"] --> CORE["wakaru-core Pipeline"]
    CORE --> OUTPUT["Emitted Modules"]
    OUTPUT --> VALIDATE["validate_output_modules<br/>crates/core/src/output_validate.rs"]
    OUTPUT --> INSTA["Snapshot Testing<br/>cargo insta"]
    OUTPUT --> NEXTEST["Core Suite<br/>cargo nextest"]
    
    VALIDATE --> |"Structural Findings"| REPORT["OutputFindingKind"]
    INSTA --> |"Regression Control"| SNAP[".snap Files"]
```
Sources: [docs/testing.md:16-119](), [crates/core/src/output_validate.rs:102-127](), [crates/core/tests/output_validate_check.rs:7-30]()

For details, see [Testing](#6.2).

---

## 6.3 Correctness Harnesses

Correctness harnesses maintain semantic fidelity across transformations. These include Test262 round-trip validation suites, baseline matrices, reproduction matrices covering specific language features and toolchains (`tslib`, async/await, closure compiler, SWC minifier), automated statistics collection (`scripts/repro/collect-stats.mjs`), and source-map quality verification (`scripts/sourcemap/check.mjs`) [docs/testing.md:99-112](), [docs/debugging.md:28-33]().

For details, see [Correctness Harnesses](#6.3).

Sources: [docs/testing.md:99-112](), [docs/debugging.md:28-33]()

---

## 6.4 Debugging and Diagnostics Tooling

Wakaru provides specialized CLI subcommands under `wakaru debug` (such as `trace`, `cjs-exports`, `interop`, and `validate`) to assist in investigating rule transformations and module graph structures [docs/debugging.md:12-34](). Additionally, profiling flags, diagnostic warning catalogs, documentation on architectural learnings, and example oracles (e.g., `name_capture_oracle`) aid in tracking down snapshot regressions and name capture issues [docs/debugging.md:30-33]().

Title: "Debugging Toolchain Architecture"
```mermaid
graph TD
    CLI_DEBUG["wakaru debug CLI<br/>crates/cli"] --> |"Single-File Analysis"| TRACE["debug trace<br/>ApplyRules / Diffs"]
    CLI_DEBUG --> |"Graph Integrity"| VALIDATE["debug validate<br/>crates/core/src/output_validate.rs"]
    CLI_DEBUG --> |"Identifier Safety"| ORACLE["name_capture_oracle<br/>Example Oracle"]
    
    TRACE --> |"Per-Rule Diff"| RENDER["Unified Output"]
    VALIDATE --> |"Structural Defects"| FINDINGS["OutputFinding"]
```
Sources: [docs/debugging.md:12-34](), [crates/core/src/output_validate.rs:41-84]()

For details, see [Debugging and Diagnostics Tooling](#6.4).

---

## 6.5 Build, Release and CI/CD

The build system utilizes a Cargo workspace configured with pinned toolchains (`rust-toolchain.toml`) [CONTRIBUTING.md:22-24](). GitHub Actions workflows handle continuous integration, auditing, test262 execution, reproduction statistics tracking, and documentation site builds. Publishing follows automated release processes governed by release tooling and npm package publishing guidelines [AGENTS.md:34]().

For details, see [Build, Release and CI/CD](#6.5).

Sources: [AGENTS.md:34](), [CONTRIBUTING.md:21-27]()

---

