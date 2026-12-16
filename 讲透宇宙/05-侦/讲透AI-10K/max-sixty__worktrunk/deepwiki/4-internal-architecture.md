<!-- source: DeepWiki mcp.deepwiki.com · repo max-sixty/worktrunk · page 4 Internal Architecture · fetched 2026-11-19 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [flake.nix](flake.nix)
- [src/commands/merge.rs](src/commands/merge.rs)
- [src/commands/mod.rs](src/commands/mod.rs)
- [src/commands/repository_ext.rs](src/commands/repository_ext.rs)
- [src/main.rs](src/main.rs)
- [src/output/handlers.rs](src/output/handlers.rs)
- [src/testing/mock_commands.rs](src/testing/mock_commands.rs)
- [src/testing/mod.rs](src/testing/mod.rs)
- [tests/CLAUDE.md](tests/CLAUDE.md)
- [tests/integration_tests/bare_repository.rs](tests/integration_tests/bare_repository.rs)
- [tests/integration_tests/remove.rs](tests/integration_tests/remove.rs)

</details>



This page provides a deep dive into worktrunk's internal implementation, covering the design decisions, data structures, and control flow that power the CLI.

The architecture emphasizes:
- **Plan-then-execute pattern**: Commands validate and collect approvals before taking action. [src/commands/hook_plan.rs:1-15]()
- **Typed domain errors**: `GitError` and `WorktrunkError` enums provide structured, testable error handling. [src/git/error.rs:55-64]()
- **Lazy evaluation**: Expensive operations short-circuit when cheaper checks succeed. [src/git/mod.rs:93-99]()
- **Progressive rendering**: Interactive output streams results as they become available. [src/commands/list/collect/mod.rs:1-11]()
- **Caching by default**: Repository metadata is cached in `RepoCache` to avoid redundant git calls. [src/git/repository/mod.rs:19-24]()

---

## System Component Overview

The codebase is organized into layers with clear separation of concerns:

**Component Architecture**

```mermaid
graph TB
    subgraph "Entry Point - src/main.rs"
        Main["main()"]
        CLI["Cli struct<br/>(clap derive)"]
        Enhance["enhance_and_exit_error()"]
    end
    
    subgraph "Command Layer - src/commands/"
        Switch["handle_switch_command()"]
        List["handle_list()"]
        Merge["handle_merge()"]
        Remove["handle_remove_command()"]
        Step["step_commit()<br/>handle_squash()<br/>handle_rebase()"]
    end
    
    subgraph "Repository Abstraction - src/git/repository/"
        Repo["Repository"]
        WT["WorktreeInfo"]
        Branch["Branch"]
        Cache["RepoCache<br/>(Arc-wrapped)"]
    end
    
    subgraph "Hook System - src/commands/"
        Plan["ApprovedHookPlan"]
        Announce["HookAnnouncer"]
        Execute["execute_planned_hook()"]
        Template["TemplateVars"]
    end
    
    subgraph "Configuration - src/config.rs + worktrunk/"
        UserCfg["UserConfig::load()"]
        ProjCfg["ProjectConfig::load()"]
        State["git config keys<br/>worktrunk.*"]
    end
    
    subgraph "Output - src/output/"
        Handlers["handle_remove_output()"]
        Context["OUTPUT_STATE<br/>(global singleton)"]
        Directive["DirectivePassthrough"]
    end
    
    Main --> CLI
    Main --> Enhance
    CLI --> Switch
    CLI --> List
    CLI --> Merge
    CLI --> Remove
    CLI --> Step
    
    Switch --> Plan
    Merge --> Plan
    Remove --> Plan
    Plan --> Execute
    Execute --> Template
    
    Switch --> Repo
    List --> Repo
    Merge --> Repo
    Remove --> Repo
    Repo --> WT
    Repo --> Cache
    
    Switch --> UserCfg
    UserCfg --> State
    
    Switch --> Handlers
    Remove --> Handlers
    Handlers --> Context
    Handlers --> Directive
```

Sources: [src/main.rs:102-114](), [src/commands/mod.rs:33-68](), [src/git/repository/mod.rs:7-31](), [src/commands/hook_plan.rs:14-25](), [src/output/handlers.rs:111-128]()

---

## Subsystem Deep Dives

### 4.1 Command Dispatch System
The entry point in `main.rs` uses `clap` to parse arguments into a `Cli` struct. It handles error enhancement for common typos, such as suggesting `wt step squash` when `wt squash` is typed via `print_enhanced_clap_error`. Commands follow a lifecycle of planning, optional approval, and execution.
For details, see [Command Dispatch System](#4.1).
Sources: [src/main.rs:73-93](), [src/main.rs:102-114]()

### 4.2 Repository Abstraction Layer
The `Repository` struct is the primary interface for Git operations. It utilizes an `Arc<RepoCache>` to memoize expensive operations like `list_worktrees` and `default_branch` detection across the command's lifetime. It is extended by `RepositoryCliExt` for CLI-specific logic.
For details, see [Repository Abstraction Layer](#4.2).
Sources: [src/git/repository/mod.rs:3-34](), [src/commands/repository_ext.rs:33-67]()

### 4.3 Hook Execution Pipeline
Hooks are collected from both user and project configurations. Commands that modify state use an `ApprovedHookPlan` to "freeze" the commands after user approval, preventing TOCTOU vulnerabilities. The `HookAnnouncer` handles UI feedback during execution.
For details, see [Hook Execution Pipeline](#4.3).
Sources: [src/commands/hook_plan.rs:14-25](), [src/commands/merge.rs:99-150]()

### 4.4 State and Configuration Management
Worktrunk manages a hierarchy of configuration files (e.g., `wt.toml`) and stores persistent state directly in the Git config of the repository. This includes CI status caching and shown hints, managed through `handle_state_set` and related functions.
For details, see [State and Configuration Management](#4.4).
Sources: [src/commands/config.rs:43-46](), [src/main.rs:52-54]()

### 4.5 List Command Progressive Rendering
To provide instant feedback, `wt list` renders a "skeleton" table immediately using cached data, then updates rows as slower operations like CI status or integration checks complete in the background via the `ProgressiveTable` architecture.
For details, see [List Command Progressive Rendering](#4.5).
Sources: [src/commands/list/collect/mod.rs:8-11](), [src/commands/list/collect/mod.rs:112-115]()

### 4.6 Integration Detection System
This system determines if a branch's changes are already present in a target branch. It uses a multi-level cascade of checks, ranging from SHA comparisons to `patch-id` matching, often executed in parallel to improve performance.
For details, see [Integration Detection System](#4.6).
Sources: [src/git/mod.rs:84-103](), [src/git/mod.rs:149-163]()

### 4.7 Error Handling System
Errors are categorized into `GitError` for domain-specific failures and `WorktrunkError` for operational issues. The system supports rich diagnostic rendering, including gutter-formatted Git output and actionable hints via `enhance_clap_error`.
For details, see [Error Handling System](#4.7).
Sources: [src/git/error.rs:1-23](), [src/main.rs:110-114]()

### 4.8 LLM Integration
Worktrunk can generate commit messages by piping filtered diffs to external LLM commands. It includes an AI agent plugin architecture for Claude, Codex, and Gemini, and supports one-time setup prompts via `prompt_commit_generation`.
For details, see [LLM Integration](#4.8).
Sources: [src/commands/merge.rs:164-167](), [src/main.rs:46-51]()

---

## Design Patterns

### Plan-Approve-Execute
This pattern is central to safety. For example, `wt merge` first builds a `MergeFlagOverrides` set, creates an `ApprovedHookPlan`, and then proceeds with the actual rebase and push operations only after validation.
Sources: [src/commands/merge.rs:36-59](), [src/commands/merge.rs:99-150]()

### Heavy Operations Semaphore
To prevent system thrash when running many Git commands in parallel (e.g., during `wt list`), Worktrunk uses a `HEAVY_OPS_SEMAPHORE` to limit concurrent mmap-heavy operations like `rev-list` or `diff`.
Sources: [src/git/mod.rs:20-34]()

### Data Safety and Atomic Writes
Worktrunk prioritizes data safety, following the principle of "Prefer failure over silent loss." Destructive operations like `wt remove` require explicit consent, and critical configuration writes use `write_atomically` to prevent file truncation during crashes.
Sources: [CLAUDE.md:53-62]()

### Repository Extension Trait
The `RepositoryCliExt` trait allows the CLI to add high-level, UI-centric logic (like `prepare_worktree_removal` or `ensure_no_target_conflicts`) to the core `Repository` struct without bloating the base library implementation.
Sources: [src/commands/repository_ext.rs:33-99]()

---

