<!-- source: DeepWiki mcp.deepwiki.com · repo max-sixty/worktrunk · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/content/worktrunk.md](docs/content/worktrunk.md)
- [docs/static/.well-known/agent-skills/index.json](docs/static/.well-known/agent-skills/index.json)
- [skills/worktrunk/SKILL.md](skills/worktrunk/SKILL.md)
- [skills/worktrunk/reference/worktrunk.md](skills/worktrunk/reference/worktrunk.md)
- [src/lib.rs](src/lib.rs)
- [tests/helpers/wt-perf/Cargo.toml](tests/helpers/wt-perf/Cargo.toml)
- [tests/integration_tests/readme_sync.rs](tests/integration_tests/readme_sync.rs)

</details>



Worktrunk is a CLI for Git worktree management, designed to make parallel development workflows—particularly with AI agents—as simple as working with branches. This page introduces Worktrunk's purpose, architecture, and major subsystems.

## Purpose and Problem Space

Git worktrees allow multiple working directories for a single repository, enabling parallel development without context switching. However, native `git worktree` commands are verbose and require manual path management. Worktrunk addresses this by:

1.  **Addressing worktrees by branch name** instead of filesystem paths. [README.md:38-43]()
2.  **Enabling directory changes** from child processes via shell integration. [README.md:113-114]()
3.  **Automating workflows** through a hook system (e.g., `pre-start`, `pre-merge`, `post-merge`). [README.md:84-89](), [skills/worktrunk/SKILL.md:45-54]()
4.  **Integrating CI status** from forges like GitHub or GitLab. [README.md:94-95]()
5.  **Providing rich status visualization** across all worktrees via progressive rendering. [README.md:78-83]()

Sources: [README.md:15-101](), [docs/content/worktrunk.md:10-45](), [skills/worktrunk/SKILL.md:45-54]()

## Core Architecture

Worktrunk follows a layered architecture where commands dispatch to handler functions that use shared services for Git operations, hook execution, and output formatting.

**High-Level System Layers**

```mermaid
graph TB
    subgraph "CLI [Natural Language Space]"
        BIN["wt binary (src/main.rs)"]
        SHELL["Shell wrapper (src/shell.rs)"]
    end
    
    subgraph "Command Layer [Code Entity Space]"
        SWITCH["handle_switch (src/main.rs)"]
        LIST["handle_list (src/main.rs)"]
        MERGE["handle_merge (src/commands/merge.rs)"]
        REMOVE["handle_remove (src/output/handlers.rs)"]
        CONFIG["handle_config_* (src/main.rs)"]
    end
    
    subgraph "Core Services"
        REPO["Repository (src/git/mod.rs)"]
        HOOKS["HookPlanBuilder (src/commands/hook_plan.rs)"]
        OUT["Output Handling (src/output/mod.rs)"]
    end
    
    subgraph "External Systems"
        GIT["git CLI"]
        LLM["LLM Integration (src/llm.rs)"]
    end
    
    subgraph "Storage"
        GITCFG[".git/config (worktrunk.*)"]
        CACHE[".git/wt/cache/"]
        LOGS[".git/wt/logs/"]
    end
    
    BIN --> SWITCH
    BIN --> LIST
    BIN --> MERGE
    BIN --> REMOVE
    BIN --> CONFIG
    
    SHELL -.directory changes.-> BIN
    
    SWITCH --> REPO
    SWITCH --> HOOKS
    LIST --> REPO
    MERGE --> REPO
    MERGE --> HOOKS
    MERGE --> LLM
    REMOVE --> REPO
    
    REPO --> GIT
    HOOKS --> GIT
    
    SWITCH --> OUT
    LIST --> OUT
    MERGE --> OUT
    REMOVE --> OUT
    
    REPO -.reads/writes.-> GITCFG
    REPO -.reads/writes.-> CACHE
    HOOKS -.writes.-> LOGS
```

Sources: [src/main.rs:1-118](), [src/lib.rs:10-27](), [skills/worktrunk/SKILL.md:27-36]()

## Primary Entry Points

### Binary Entry Points

Worktrunk provides two primary binaries:
*   `wt`: The standard entry point. [Cargo.toml:60-61](), [Cargo.toml:116-118]()
*   `git-wt`: Installed as a Git subcommand (useful on Windows where `wt` conflicts with Windows Terminal). [Cargo.toml:108-110](), [Cargo.toml:125-127]()

The execution flow in `src/main.rs`:
1.  **Argument Parsing**: Uses `clap` to parse commands into the `Cli` struct. [Cargo.toml:167-168]()
2.  **Command Dispatch**: Routes to specific handlers for `Switch`, `List`, `Merge`, `Remove`, `Step`, and `Hook`. [src/main.rs:50-64]()

### CLI Structure

Commands are defined via the `clap` derive macro:
- **`Cli`**: Top-level structure for global flags.
- **`Commands`**: Enum for subcommands like `Switch`, `List`, `Merge`, `Remove`, `Step`, and `Hook`.

Sources: [Cargo.toml:60-127](), [src/main.rs:50-64]()

## Command Execution Flow

The system uses a "Plan → Approve → Execute" pattern, particularly for commands involving hooks or complex Git operations like `wt merge`.

**Merge Command Execution Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant Main as "src/main.rs"
    participant Merge as "src/commands/merge.rs"
    participant HookPlan as "HookPlanBuilder"
    participant Repo as "Repository (src/git/mod.rs)"
    participant Git as "git CLI"
    
    User->>Main: wt merge main
    Main->>Merge: handle_merge(opts)
    Merge->>Repo: Load Repository
    Merge->>HookPlan: approve_merge_plan()
    Note over HookPlan: Collects pre-commit, pre-merge, etc.
    HookPlan-->>Merge: ApprovedHookPlan
    
    Merge->>Git: git checkout / git merge
    Merge->>Merge: execute_planned_hook(HookType::PreMerge)
    Merge->>Merge: handle_push() / handle_no_ff_merge()
    Merge->>Merge: finish_after_merge()
    Note over Merge: Removes worktree if configured
    Merge-->>User: Success Message
```

Sources: [src/commands/merge.rs:1-200](), [skills/worktrunk/SKILL.md:110-127]()

## Core Subsystems

### Repository Abstraction

The `Repository` struct in `src/git/mod.rs` is the central hub for Git interactions, providing abstractions for worktrees and branches.

| Component | Purpose |
| :--- | :--- |
| `Repository` | Core abstraction for the Git repo and its linked worktrees. [src/lib.rs:15]() |
| `HookType` | Enum representing different lifecycle hooks (e.g., `PreStart`, `PostMerge`). [src/lib.rs:33]() |
| `RepoCache` | Performance layer for caching Git statuses and metadata. [src/lib.rs:10]() |

Sources: [src/lib.rs:10-33](), [src/git/mod.rs:1-100]()

### Hook and Lifecycle System

Worktrunk features an extensive hook system to automate development environments. [skills/worktrunk/SKILL.md:43-54]()

*   **Blocking Hooks**: `pre-start`, `pre-commit`, `pre-merge`, `pre-remove`. [skills/worktrunk/SKILL.md:47-54]()
*   **Background Hooks**: `post-start`, `post-switch`, `post-commit`, `post-merge`, `post-remove`. [skills/worktrunk/SKILL.md:47-54]()
*   **Approval System**: Project-level hooks require explicit user approval stored in `~/.config/worktrunk/approvals.toml` before execution to prevent arbitrary code execution in new clones. [skills/worktrunk/SKILL.md:110-127]()

Sources: [skills/worktrunk/SKILL.md:43-54](), [skills/worktrunk/SKILL.md:110-127]()

### Shell Integration and Directive Protocol

Because a child process cannot change the directory of its parent shell, Worktrunk uses a directive protocol. [README.md:113-114]()

1.  The `wt` shell function creates a temporary directive file.
2.  The `wt` binary writes shell commands (like `cd`) to this file via the `WORKTRUNK_DIRECTIVE_FILE` environment variable.
3.  Upon exit, the shell function sources the file to apply changes.

Sources: [README.md:113-114](), [tests/integration_tests/readme_sync.rs:72-73]()

## Storage and Configuration

Worktrunk manages state across several locations:

| Type | Location | Purpose |
| :--- | :--- | :--- |
| **User Config** | `~/.config/worktrunk/config.toml` | Global user preferences and LLM settings. [skills/worktrunk/SKILL.md:31]() |
| **Project Config** | `<repo>/.config/wt.toml` | Shared hooks and project-specific workflows. [skills/worktrunk/SKILL.md:33]() |
| **Approvals** | `~/.config/worktrunk/approvals.toml` | Trusted hook command hashes. [skills/worktrunk/SKILL.md:112]() |
| **Git Config** | `.git/config` | Persistence for `worktrunk.default-branch` and state. [CHANGELOG.md:15-17]() |

Sources: [skills/worktrunk/SKILL.md:27-36](), [skills/worktrunk/SKILL.md:110-127](), [CHANGELOG.md:23-25]()

---

