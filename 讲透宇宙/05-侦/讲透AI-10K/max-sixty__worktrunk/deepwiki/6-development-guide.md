<!-- source: DeepWiki mcp.deepwiki.com · repo max-sixty/worktrunk · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/wt.toml](.config/wt.toml)
- [.github/CLAUDE.md](.github/CLAUDE.md)
- [.github/actions/tend-setup/action.yaml](.github/actions/tend-setup/action.yaml)
- [.github/actions/test-setup/action.yaml](.github/actions/test-setup/action.yaml)
- [.github/dependabot.yaml](.github/dependabot.yaml)
- [.github/verify-windows-signature.py](.github/verify-windows-signature.py)
- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/coverage.yaml](.github/workflows/coverage.yaml)
- [.github/workflows/nightly.yaml](.github/workflows/nightly.yaml)
- [.github/workflows/publish-docs.yaml](.github/workflows/publish-docs.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [CLAUDE.md](CLAUDE.md)
- [flake.nix](flake.nix)
- [rust-toolchain.toml](rust-toolchain.toml)
- [src/testing/mock_commands.rs](src/testing/mock_commands.rs)
- [src/testing/mod.rs](src/testing/mod.rs)
- [tests/CLAUDE.md](tests/CLAUDE.md)
- [tests/integration_tests/bare_repository.rs](tests/integration_tests/bare_repository.rs)

</details>



This guide covers the development workflow for contributing to worktrunk, including setting up your environment, running tests, maintaining documentation sync, and understanding the codebase structure. For detailed information about specific subsystems, see the child pages on build configuration ([Build System and Dependencies](#6.1)), testing ([Testing Infrastructure](#6.2)), documentation ([Documentation System](#6.3)), releases ([Release Process](#6.4)), and development workflows ([Development Workflow](#6.5)).

## Prerequisites

| Requirement | Purpose |
|-------------|---------|
| Rust (Stable) | MSRV is latest stable − 1 [CLAUDE.md:19-19]() |
| Git | Core functionality and test harness [flake.nix:171-171]() |
| `cargo-nextest` | Primary test runner for the full suite [tests/CLAUDE.md:8-8]() |
| `cargo-insta` | Snapshot test management [tests/CLAUDE.md:47-47]() |
| `pre-commit` | Linting and style checks [CLAUDE.md:6-6]() |

**Platform notes:**
- **Windows:** Requires Git for Windows. Note that `wt` may conflict with Windows Terminal; the `git-wt` binary is provided as a compatible alternative [nightly.yaml:93-94]().
- **Shells:** PTY tests exercise `bash`, `zsh`, `fish`, and `nushell`. These must be installed to run the `shell-integration-tests` feature [tests/CLAUDE.md:12-12](), [.github/actions/test-setup/action.yaml:56-72]().

## Quick Start

```bash
# Clone and build
git clone https://github.com/max-sixty/worktrunk
cd worktrunk
cargo build

# Run full quality gate (recommended before pushing)
cargo run -- hook pre-merge --yes

# Fast iteration workflows
pre-commit run --all-files           # Lints only
cargo nextest run --all-features     # Full test suite
cargo test --lib --bins              # Unit tests only
```

The `pre-merge` hook is defined in [.config/wt.toml:20-31]() and runs all quality gates enforced by CI, including `lockfile` synchronization, `insta` snapshots, `doctest`, and `doc` generation.

**Sources:** [CLAUDE.md:5-7](), [.config/wt.toml:20-31](), [tests/CLAUDE.md:5-13]()

## Project Structure Overview

The following diagram maps high-level system components to their corresponding code entities.

**Code Entity Map**
```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["src/main.rs<br/>'wt' binary"]
        GITWT["src/git_wt.rs<br/>'git-wt' binary"]
        LIB["src/lib.rs<br/>Library root"]
    end
    
    subgraph "Command Layer"
        CLI["src/cli/mod.rs<br/>Clap definitions"]
        CMDS["src/commands/<br/>Subcommand logic"]
    end
    
    subgraph "Core Abstractions"
        REPO["src/git/mod.rs<br/>'Repository' struct"]
        WT["src/git/mod.rs<br/>'WorkingTree' struct"]
        HOOKS["src/commands/hooks.rs<br/>'Hook' execution"]
        CONFIG["src/config/mod.rs<br/>'Config' & 'UserConfig'"]
    end
    
    subgraph "Support Systems"
        SHELL["src/shell_exec.rs<br/>'Cmd' execution"]
        LLM["src/llm.rs<br/>Commit generation"]
        TRACE["src/trace/emit.rs<br/>'CommandTrace' logic"]
    end

    MAIN --> CLI
    GITWT --> CLI
    CLI --> CMDS
    CMDS --> REPO
    CMDS --> HOOKS
    REPO --> WT
    HOOKS --> CONFIG
    REPO --> SHELL
    SHELL --> TRACE
```

**Key directories:**

| Path | Purpose |
|------|---------|
| `src/commands/` | Implementation of subcommands like `switch`, `list`, `merge`. |
| `src/git/` | Git abstractions and repository management [src/git/mod.rs](). |
| `src/testing/` | Shared fixtures like `TestRepo` and `mock_commands` [src/testing/mod.rs:1-7](). |
| `docs/` | Zola-based documentation source and generated content. |
| `plugins/` | AI agent plugin manifests and skills [CLAUDE.md:49-52](). |

**Sources:** [CLAUDE.md:21-30](), [src/testing/mod.rs:1-7](), [CLAUDE.md:49-52]()

## Development Workflow Patterns

### Standard Iteration Cycle

Developers are encouraged to use `wt` on its own repository. The project's [.config/wt.toml]() includes hooks for copying `target/` to new worktrees via CoW [ .config/wt.toml:1-3]() and serving documentation via `zola` [ .config/wt.toml:9-9]().

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Code as Source Files
    participant Tests as Test Suite
    participant Docs as Documentation
    participant Pre as Pre-merge Hook
    
    Dev->>Code: Edit source
    
    alt Quick iteration
        Dev->>Tests: cargo nextest run
        Tests-->>Dev: Fast feedback
    else Full validation
        Dev->>Pre: wt hook pre-merge --yes
        Pre->>Tests: Run nextest + insta + doctests
        Pre->>Docs: Build & check docs
        Pre-->>Dev: All checks passed
    end
    
    Dev->>Code: Commit changes
```

**Sources:** [.config/wt.toml:1-31](), [tests/CLAUDE.md:5-13]()

## Command Execution Infrastructure

Every external command must use the `shell_exec::Cmd` wrapper for consistent debug logging and `[wt-trace]` timing [CLAUDE.md:73-76]().

**Command Execution Flow**
```mermaid
graph LR
    subgraph "Caller"
        EXEC["Repository::run_command()"]
    end
    
    subgraph "shell_exec.rs"
        CMD_S["'Cmd' struct"]
        TRACE["'CommandTrace' emitter"]
    end
    
    subgraph "System"
        PROC["std::process::Command"]
    end
    
    EXEC -->|New| CMD_S
    CMD_S -->|run/stream| TRACE
    TRACE -->|spawn| PROC
    PROC -->|output| TRACE
    TRACE -->|complete/fail| EXEC
```

**Sources:** [CLAUDE.md:73-82](), [src/testing/mod.rs:64-64]()

## Testing Architecture

Worktrunk uses a multi-tiered testing strategy to ensure data safety and cross-platform compatibility:

- **Unit Tests:** Located within `src/` for logic validation [tests/CLAUDE.md:10-10]().
- **Integration Tests:** Use `TestRepo` to create isolated git repositories in temp directories with deterministic timestamps [src/testing/mod.rs:9-11]().
- **Snapshot Tests:** Powered by `insta` to verify CLI output and help text [tests/CLAUDE.md:47-47](), [.config/wt.toml:28-28]().
- **Shell Integration Tests:** Exercise real shells (`zsh`, `fish`, `nu`) via PTYs [tests/CLAUDE.md:19-19]().
- **CI Matrix:** Runs on Linux, macOS, and Windows to catch platform-specific regressions [ .github/workflows/ci.yaml:74-85]().

**Sources:** [src/testing/mod.rs:9-11](), [tests/CLAUDE.md:10-19](), [.github/workflows/ci.yaml:74-85]()

## Documentation System

The documentation is managed via a sync pipeline:

- **Primary Source:** `src/cli/mod.rs` is the source of truth for command help text [CLAUDE.md:47-47]().
- **Zola Site:** The website in `docs/` is built using Zola [ .github/workflows/publish-docs.yaml:25-29]().
- **Sync Check:** `cargo test --test integration test_docs_are_in_sync` ensures that rendered markdown files match the binary's `--help` output [CLAUDE.md:47-47]().

**Sources:** [CLAUDE.md:47-47](), [.github/workflows/publish-docs.yaml:25-29]()

## Release Process

Releases are automated via `cargo-dist`:

1. **Tagging:** Pushing a SemVer tag triggers the `release.yaml` workflow [ .github/workflows/release.yaml:48-53]().
2. **Artifacts:** `cargo-dist` builds binaries for multiple platforms, generates installers, and creates a GitHub Release [ .github/workflows/release.yaml:8-12]().
3. **Publishing:** The workflow publishes the crate to crates.io using Trusted Publishing [ .github/CLAUDE.md:78-81]().

**Sources:** [.github/workflows/release.yaml:8-53](), [.github/CLAUDE.md:78-81]()

---

## Child Pages

- [Build System and Dependencies](#6.1) — Details on `Cargo.toml`, feature flags, and the vendored `skim-tuikit`.
- [Testing Infrastructure](#6.2) — Details on `TestRepo` fixtures, snapshot testing, and PTY tests.
- [Documentation System](#6.3) — Details on the Zola architecture and help-text sync pipeline.
- [Release Process](#6.4) — Details on `cargo-dist` automation and multi-platform publishing.
- [Development Workflow](#6.5) — Details on `wt hook` usage and contribution guidelines.

---

