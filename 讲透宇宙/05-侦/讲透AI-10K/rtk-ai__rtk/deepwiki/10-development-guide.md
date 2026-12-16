<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 10 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing/ARCHITECTURE.md](docs/contributing/ARCHITECTURE.md)
- [docs/contributing/CODING_PRACTICES.md](docs/contributing/CODING_PRACTICES.md)
- [src/cmds/README.md](src/cmds/README.md)
- [src/cmds/git/README.md](src/cmds/git/README.md)
- [src/core/README.md](src/core/README.md)
- [src/core/arg_tokenizer/differential.rs](src/core/arg_tokenizer/differential.rs)
- [src/core/arg_tokenizer/frozen.rs](src/core/arg_tokenizer/frozen.rs)

</details>



This guide covers the technical aspects of contributing to RTK: project structure, development workflow, testing infrastructure, build system, and release process. It is intended for developers who want to add new commands, fix bugs, or understand RTK's internal architecture.

For architectural concepts and design patterns, see [Architecture Overview](#1.3). For command-specific implementation details, see [Command Reference](#4).

---

## Project Structure

RTK follows a modular architecture where each command is implemented as a separate module. The codebase is organized into command modules (categorized by language/tool), shared infrastructure, and build/release automation.

### Directory Layout

```mermaid
graph TD
    Root["rtk/"]
    
    subgraph "Source Code"
        Src["src/"]
        Main["main.rs"]
        
        subgraph "Modules"
            Cmds["cmds/"]
            Core["core/"]
            Parser["parser/"]
            Filters["filters/"]
            Analytics["analytics/"]
            Hooks["hooks/"]
            Discover["discover/"]
            Learn["learn/"]
        end
        
        Cmds --> JS["js/"]
        Cmds --> Rust["rust/"]
        Cmds --> Python["python/"]
        Cmds --> Go["go/"]
        Cmds --> System["system/"]
        Cmds --> Git["git/"]
        Cmds --> Dotnet["dotnet/"]
        Cmds --> Cloud["cloud/"]
        Cmds --> Ruby["ruby/"]
        
        Core --> Utils["utils.rs"]
        Core --> Filter["filter.rs"]
        Core --> Tracking["tracking.rs"]
        Core --> Runner["runner.rs"]
        Core --> ArgTokenizer["arg_tokenizer/"]
    end
    
    subgraph "Build & Config"
        Cargo["Cargo.toml"]
        BuildRS["build.rs"]
    end
    
    subgraph "Testing"
        Scripts["scripts/"]
        TestAll["test-all.sh"]
        Benchmark["benchmark.sh"]
        TestsDir["tests/"]
    end
    
    subgraph "CI/CD"
        GH[".github/workflows/"]
        Release["release.yml"]
        CI["ci.yml"]
        CD["cd.yml"]
        Transparency["transparency.yml"]
        Stale["stale.yml"]
        PRTargetCheck["pr-target-check.yml"]
        NextRelease["next-release.yml"]
    end

    subgraph "Repo Automation"
        ClaudeDir[".claude/"]
        Agents["agents/"]
        Skills["skills/"]
        Rules["rules/"]
        SlashCommands["slash_commands/"]
    end
    
    Root --> Src
    Root --> Cargo
    Root --> BuildRS
    Root --> Scripts
    Root --> GH
    Root --> ClaudeDir
    
    Scripts --> TestAll
    Scripts --> Benchmark
    
    GH --> Release
    GH --> CI
    GH --> CD
    GH --> Transparency
    GH --> Stale
    GH --> PRTargetCheck
    GH --> NextRelease

    ClaudeDir --> Agents
    ClaudeDir --> Skills
    ClaudeDir --> Rules
    ClaudeDir --> SlashCommands
    
    Core --> ArgTokenizer
    Scripts --> TestsDir
```

Sources: [src/cmds/README.md:1-37](), [src/core/runner.rs:1-15](), [CONTRIBUTING.md:98-106]()

### Module Organization Patterns

RTK uses a structured directory layout to manage its integrations:

| Directory | Purpose | Key Entities |
|-----------|---------|--------------|
| `src/cmds/` | Tool-specific implementations grouped by language | `js/`, `rust/`, `python/`, `go/`, `system/`, `git/`, `dotnet/`, `cloud/`, `ruby/` |
| `src/core/` | Shared infrastructure and low-level utilities | `utils.rs`, `filter.rs`, `tracking.rs`, `runner.rs`, `arg_tokenizer.rs` |
| `src/parser/` | Framework for 3-tier output parsing | `OutputParser` |
| `src/filters/` | Declarative TOML-based filter definitions | `mod.rs`, `*.toml` |
| `src/analytics/` | Economics and usage analysis | `cc_economics.rs`, `ccusage.rs` |
| `src/hooks/` | Shell and agent-specific integration scripts | `rtk-suggest.sh`, `rewrite_cmd.rs` |
| `src/discover/` | History analysis and command rewrite rules | `rules.rs`, `lexer.rs` |
| `src/learn/` | Audit and tracking validation | `mod.rs`, `audit.rs` |

For details, see [Project Structure](#10.1).

Sources: [src/cmds/README.md:24-36](), [src/core/README.md:1-15](), [CONTRIBUTING.md:98-106]()

---

## Adding New Commands

Adding a command involves implementing the execution logic, registering it in the CLI router, and adding discovery rules for the hook system.

### Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Module as "src/cmds/<lang>/tool.rs"
    participant Main as "src/main.rs"
    participant Rules as "src/discover/rules.rs"
    participant Tests as "tests/"
    
    Dev->>Module: "1. Implement `run(args, verbose)`"
    Dev->>Main: "2. Add to `Commands` enum & match"
    Dev->>Rules: "3. Add to `PATTERNS` & `RULES`"
    Dev->>Tests: "4. Add integration test cases"
    Dev->>Dev: "5. Run `./scripts/test-all.sh`"
```

Sources: [src/cmds/README.md:38-61](), [CONTRIBUTING.md:45-64]()

**Implementation Requirements:**
- **Exit Code Preservation**: Commands must return the underlying tool's exit code for CI/CD reliability [src/cmds/README.md:21-22](), [src/cmds/README.md:88-90]().
- **Zero Overhead**: Logic should target <10ms startup and use `LazyLock` for regex [CONTRIBUTING.md:59-64]().
- **Fallback**: If filtering fails, fall back to raw output via `emit_guarded` [CONTRIBUTING.md:53-58](), [src/cmds/README.md:69-73]().
- **Execution Skeleton**: Use `src/core/runner.rs` helpers like `run_filtered` or `run_streamed` [src/cmds/README.md:69-73]().
- **Tee Recovery**: Use `tee_and_hint` to provide recovery paths for LLMs when output is truncated [src/cmds/README.md:69-73](), [src/core/README.md:98-107]().
- **TOML vs. Rust**: Decide whether to use a TOML filter or a Rust module based on complexity (e.g., JSON parsing needs Rust) [CONTRIBUTING.md:98-106]().
- **Argument Tokenization**: Use `src/core/arg_tokenizer.rs` for robust argument parsing, respecting tool-specific dialects [src/core/README.md:138-146]().

For a step-by-step guide, see [Adding New Commands](#10.2).

Sources: [src/cmds/README.md:38-61](), [CONTRIBUTING.md:45-64](), [src/core/README.md:98-107](), [src/core/README.md:138-146]()

---

## Testing

RTK maintains a rigorous testing suite to ensure both correctness and performance (token savings).

- **Integration Tests**: `scripts/test-all.sh` covers major commands using assertion helpers. Integration tests are located in the `tests/` directory.
- **Benchmarks**: `scripts/benchmark.sh` validates that commands meet their token reduction targets.
- **CI Gates**: Every PR must pass `fmt`, `clippy`, and `test` [CONTRIBUTING.md:22-31]().
- **Token Count Validation**: `src/core/tracking.rs` estimates tokens (bytes/4) to track savings [src/core/README.md:67-72]().
- **Snapshot Testing**: Use the `insta` crate for snapshot testing of filtered output.
- **Streaming Logic**: Filters implementing `StreamFilter` are tested for real-time output accuracy [src/cmds/README.md:65-73]().
- **Differential Tests**: `src/core/arg_tokenizer/differential.rs` ensures that argument parsing logic remains consistent with a frozen snapshot, preventing regressions [src/core/arg_tokenizer/differential.rs:1-12]().

For details, see [Testing](#10.3).

Sources: [CONTRIBUTING.md:22-31](), [src/core/README.md:67-72](), [src/cmds/README.md:65-73](), [src/core/arg_tokenizer/differential.rs:1-12]()

---

## Benchmarking and Performance

RTK prioritizes speed and efficiency. Benchmarking is a critical part of the development process.

- **Token Savings Benchmarks**: `scripts/benchmark.sh` runs commands and measures the token reduction achieved by RTK's filters.
- **TypeScript VM Harness**: `scripts/benchmark/` contains a TypeScript VM harness for specific benchmarks.
- **Benchmark Sessions**: Performance data is collected and analyzed in benchmark sessions.
- **Performance Constraints**: RTK aims for <10ms startup time, no async runtime, and minimal config file I/O on the critical path [CONTRIBUTING.md:59-64]().

For details, see [Benchmarking and Performance](#10.4).

Sources: [CONTRIBUTING.md:59-64]()

---

## Build System & Dependencies

RTK is optimized for size and speed using specific Rust compiler features and strict dependency management.

- **Release Profile**: Tuned for maximum optimizations (`opt-level = 3`, `lto = true`, `strip = true`).
- **Key Dependencies**: `clap`, `regex` with `LazyLock`, `rusqlite`, `serde`, `quick-xml`, `ignore`, `ureq`, and `anyhow`.

For details, see [Build System and Dependencies](#10.5).

Sources: [CONTRIBUTING.md:59-64](), [src/core/README.md:67-121](), [src/core/filter.rs:5]()

---

## CI/CD and Release Process

The release process is automated via GitHub Actions and `release-please`.

- **GitHub Workflows**: Includes `ci.yml`, `cd.yml`, `release.yml`, `next-release.yml`, `transparency.yml`, `stale.yml`, and `pr-target-check.yml`.
- **Versioning**: Uses [Conventional Commits](https://www.conventionalcommits.org/) and `release-please` for automated changelogs and releases [CONTRIBUTING.md:114-117]().
- **Distribution**: Multi-target cross-compilation with packaging for DEB/RPM and Homebrew.

For details, see [CI/CD and Release Process](#10.6).

Sources: [CONTRIBUTING.md:114-133]()

---

## Repo Automation and Agent Tooling

RTK leverages custom agents and automation for repository maintenance and development workflows.

- **`.claude/` Directory**: Houses custom agents, `skills/` (`pr-triage`, `issue-triage`, `rtk-tdd`, `ship`), `rules/`, and `slash_commands/`.

For details, see [Repo Automation and Agent Tooling](#10.7).

Sources: [CONTRIBUTING.md:22-31]()

---

## Performance Constraints

RTK enforces strict performance budgets to ensure it remains "invisible" to the developer:
- **Startup**: <10ms target for the binary to begin execution [CONTRIBUTING.md:59-64]().
- **Overhead**: Minimal tracking overhead via SQLite.
- **Efficiency**: `LazyLock` regex compilation is mandatory to avoid recompilation on the hot path [CONTRIBUTING.md:59-64](), [src/core/filter.rs:5]().
- **Async Restriction**: RTK is single-threaded; no async runtime is used to maintain startup speed [CONTRIBUTING.md:59-64]().
- **Memory**: Target <5MB memory footprint.

For details, see [Benchmarking and Performance](#10.4).

Sources: [CONTRIBUTING.md:59-64](), [src/core/filter.rs:5]()

---

