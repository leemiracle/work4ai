<!-- source: DeepWiki mcp.deepwiki.com · repo max-sixty/worktrunk · page 7 Appendices · fetched 2026-11-19 -->

# Appendices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/static/.well-known/agent-skills/index.json](docs/static/.well-known/agent-skills/index.json)
- [skills/worktrunk/SKILL.md](skills/worktrunk/SKILL.md)
- [tests/helpers/wt-perf/Cargo.toml](tests/helpers/wt-perf/Cargo.toml)

</details>



This section contains supplementary reference material and advanced topics that don't fit cleanly into the main documentation flow. These topics are important for understanding worktrunk's behavior across different platforms and for optimizing performance in specific scenarios.

**Child pages:**
- [Cross-Platform Considerations](#7.1) — Windows-specific issues, path handling, shell differences, and platform testing strategies.
- [Performance Optimization](#7.2) — Caching strategies, parallelism, reflink usage, and benchmark results.

## Overview

Worktrunk is designed to work consistently across Unix-like systems (Linux, macOS) and Windows, but platform differences create implementation challenges. Similarly, performance varies significantly based on repository size, network conditions, and git configuration, requiring careful optimization strategies.

## Platform Architecture

The following diagram shows how worktrunk adapts to different platforms and bridges the gap between natural language concepts and code entities.

**Diagram: Platform Adaptation Layer**
```mermaid
graph TB
    subgraph "Binary Names [Code Entity Space]"
        WT["bin/wt (src/main.rs)"]
        GITWT["bin/git-wt (src/git_wt.rs)"]
    end
    
    subgraph "Shell Integration Layer [Natural Language Space]"
        BASH["Bash Integration"]
        ZSH["Zsh Integration"]
        FISH["Fish Integration"]
        PWSH["PowerShell Integration"]
    end
    
    subgraph "Platform-Specific Code [Code Entity Space]"
        UNIX_SELECT["Unix: skim TUI"]
        WIN_NO_SELECT["Windows: No select<br/>Feature unavailable"]
        UNIX_PTY["Unix: PTY handling<br/>(shell-integration-tests)"]
        WIN_CMD["Windows: CREATE_NO_WINDOW<br/>(src/shell_exec.rs)"]
    end
    
    subgraph "Path Handling [Code Entity Space]"
        DUNCE["dunce::canonicalize"]
        NORMALIZE["normalize_path"]
        POSIX["to_posix_path"]
    end
    
    WT --> BASH
    WT --> ZSH
    WT --> FISH
    GITWT --> PWSH
    
    BASH --> UNIX_SELECT
    ZSH --> UNIX_SELECT
    FISH --> UNIX_SELECT
    PWSH --> WIN_NO_SELECT
    
    UNIX_SELECT --> UNIX_PTY
    WIN_NO_SELECT --> WIN_CMD
    
    BASH --> DUNCE
    ZSH --> DUNCE
    FISH --> DUNCE
    PWSH --> DUNCE
    
    DUNCE --> NORMALIZE
    NORMALIZE --> POSIX
```
**Sources:** [Cargo.toml:115-127](), [Cargo.toml:67-71](), [Cargo.toml:99-101]()

## Binary Naming Strategy

Worktrunk provides two binary names to avoid platform-specific conflicts, particularly on Windows where `wt.exe` is the default name for Windows Terminal.

| Binary | Platform | Purpose | Implementation |
|--------|----------|---------|--------------|
| `wt` | Linux, macOS, Windows (opt-in) | Primary command name | [src/main.rs:1-10]() |
| `git-wt` | Windows (default) | Git subcommand fallback (`git wt`) | [src/git_wt.rs:1-3]() |

The `git-wt` binary is controlled by the `git-wt` feature flag in [Cargo.toml:109]() and [Cargo.toml:127]().

**Sources:** [Cargo.toml:108-110](), [Cargo.toml:124-127](), [CHANGELOG.md:25-26]()

## Internal Data Flow and Performance

Worktrunk employs a sophisticated caching and parallelism strategy to maintain high performance even in large monorepos.

**Diagram: Repository Data Flow & Caching**
```mermaid
graph LR
    subgraph "Git Command Execution [Code Entity Space]"
        REPO_AT["Repository::at()"]
        PREWARM["Repository::prewarm()"]
        CMD_EXEC["Cmd::run()"]
    end

    subgraph "Caching Layers [Code Entity Space]"
        R_CACHE["RepoCache"]
        SHA_CACHE["sha_cache"]
        DASHMAP["DashMap Statics"]
    end

    subgraph "Concurrency Control [Natural Language Space]"
        HEAVY_OPS["HEAVY_OPS_SEMAPHORE"]
        CMD_SEM["CMD_SEMAPHORE"]
    end

    REPO_AT --> PREWARM
    PREWARM --> R_CACHE
    PREWARM --> DASHMAP
    
    CMD_EXEC --> HEAVY_OPS
    HEAVY_OPS --> SHA_CACHE
    
    R_CACHE -.->|Uses| DASHMAP
```
**Sources:** [tests/helpers/wt-perf/Cargo.toml:23-25](), [Cargo.toml:102-107](), [CHANGELOG.md:17-19]()

### Caching Strategy
Most repository data is stable for the duration of a command. `RepoCache` exploits this by caching values attached to the `Repository` instance. Process-wide statics store git-discovery data keyed by canonicalized filesystem paths.

### Parallel Operations
Heavy operations like `git rev-list` and `git diff --shortstat` are limited by `HEAVY_OPS_SEMAPHORE` to reduce mmap thrash on shared commit-graph and pack files. Commands like `wt list` further optimize performance by using parallel data collection for branch statuses and integration metadata.

**Sources:** [CHANGELOG.md:17-19](), [CHANGELOG.md:43-44](), [tests/helpers/wt-perf/Cargo.toml:31-32]()

## Path Handling and Normalization

Worktrunk uses the `dunce` crate for cross-platform path canonicalization to avoid Windows verbatim paths (`\\?\`) which external tools like git cannot handle.

| Tool/Crate | Purpose | File Reference |
|------------|---------|------------|
| `dunce` | Avoid verbatim paths | [tests/helpers/wt-perf/Cargo.toml:17]() |
| `fs2` | File locking/allocation | [tests/helpers/wt-perf/Cargo.toml:18]() |
| `tempfile` | Secure temp paths | [tests/helpers/wt-perf/Cargo.toml:16]() |
| `reflink-copy` | COW copies | [CHANGELOG.md:17-19]() |

**Sources:** [tests/helpers/wt-perf/Cargo.toml:16-18](), [CHANGELOG.md:15-16](), [CHANGELOG.md:45-46]()

## Windows Console Management
On Windows, background operations are managed to prevent "console storms" (flashing terminal windows). The `git-wt` binary allows for seamless integration into the Windows Git environment without clashing with the `wt` alias for Windows Terminal.

**Sources:** [Cargo.toml:121-123](), [CHANGELOG.md:25-26]()

---

For detailed coverage of platform-specific implementation details, see [Cross-Platform Considerations](#7.1). For deep dives into the caching and semaphore architecture, see [Performance Optimization](#7.2).

---

