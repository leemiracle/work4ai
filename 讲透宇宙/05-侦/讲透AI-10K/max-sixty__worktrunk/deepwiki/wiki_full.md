# Page: Overview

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [dev/config.example.toml](dev/config.example.toml)
- [docs/content/config.md](docs/content/config.md)
- [docs/content/hook.md](docs/content/hook.md)
- [docs/static/.well-known/agent-skills/index.json](docs/static/.well-known/agent-skills/index.json)
- [plugins/worktrunk/skills/worktrunk/reference/config.md](plugins/worktrunk/skills/worktrunk/reference/config.md)
- [skills/worktrunk/SKILL.md](skills/worktrunk/SKILL.md)
- [skills/worktrunk/reference/config.md](skills/worktrunk/reference/config.md)
- [skills/worktrunk/reference/hook.md](skills/worktrunk/reference/hook.md)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/llm.rs](src/llm.rs)
- [tests/helpers/wt-perf/Cargo.toml](tests/helpers/wt-perf/Cargo.toml)
- [tests/snapshots/integration__integration_tests__help__help_config_create.snap](tests/snapshots/integration__integration_tests__help__help_config_create.snap)
- [tests/snapshots/integration__integration_tests__help__help_config_long.snap](tests/snapshots/integration__integration_tests__help__help_config_long.snap)

</details>



This page explains the foundational concepts required to understand Worktrunk: the branch-to-worktree model, hook-based automation, and the configuration hierarchy.

---

## 2.1. Worktrees and Branch Model
Worktrunk treats Git worktrees as first-class citizens, enforcing a **one-to-one mapping** between branches and directories. Instead of `cd` and `git checkout`, users address work by branch name (e.g., `wt switch feature-auth`), and Worktrunk manages the underlying filesystem paths [docs/content/config.md:72-86]().

*   **Main vs. Feature**: The "Main" worktree is the original clone root (typically the default branch). "Feature" worktrees are managed by Worktrunk and are often siblings of the main repository [docs/content/config.md:89-95]().
*   **Default Branch**: Worktrunk automatically detects the primary branch (e.g., `main`, `master`) to use as the base for new work and the target for merges [skills/worktrunk/reference/hook.md:134-135]().
*   **Naming Conventions**: Paths are computed via templates, such as `{{ repo_path }}/../{{ repo }}.{{ branch | sanitize }}` [docs/content/config.md:91-95]().

For details, see [Worktrees and Branch Model](#2.1).

```mermaid
graph LR
    subgraph ["Natural Language Space"]
        USER_INTENT["'I want to work on the auth fix'"]
    end

    subgraph ["Code Entity Space (wt)"]
        direction TB
        CMD_SWITCH["wt switch fix-auth"]
        REPO_STRUCT["Repository struct"]
        RESOLVE_FN["resolve_worktree_arg()"]
        COMPUTE_FN["compute_worktree_path()"]
    end

    subgraph ["Git Entity Space"]
        GIT_WT["git worktree add"]
        FS_DIR["/path/to/repo.fix-auth"]
    end

    USER_INTENT --> CMD_SWITCH
    CMD_SWITCH --> REPO_STRUCT
    REPO_STRUCT --> RESOLVE_FN
    RESOLVE_FN --> COMPUTE_FN
    COMPUTE_FN --> GIT_WT
    GIT_WT --> FS_DIR

    style USER_INTENT stroke-dasharray: 5 5
```
Sources: [src/cli/mod.rs:24-37](), [docs/content/config.md:72-132](), [dev/config.example.toml:10-57]()

---

## 2.2. Hooks and Lifecycle
Automation in Worktrunk is driven by a 10-stage hook system (8 standard event hooks plus `pre-commit` and `post-commit`) that triggers during the worktree lifecycle [docs/content/hook.md:16-25]().

*   **Blocking vs. Background**: `pre-` hooks (e.g., `pre-start`) block execution and can abort operations on failure. `post-` hooks (e.g., `post-start`) run in the background for long-running tasks like dev servers or builds [docs/content/hook.md:26-29]().
*   **Approval System**: To prevent accidental execution of malicious code, project-level hooks require explicit user approval, stored in `~/.config/worktrunk/approvals.toml` [docs/content/hook.md:45-68]().

For details, see [Hooks and Lifecycle](#2.2).

| Event | Pre-hook (Blocking) | Post-hook (Background) |
| :--- | :--- | :--- |
| **switch** | `pre-switch` | `post-switch` |
| **create** | `pre-start` | `post-start` |
| **commit** | `pre-commit` | `post-commit` |
| **merge** | `pre-merge` | `post-merge` |
| **remove** | `pre-remove` | `post-remove` |

Sources: [src/cli/hook.rs:13-13](), [docs/content/hook.md:16-43](), [skills/worktrunk/reference/hook.md:7-35]()

---

## 2.3. Shell Integration Overview
Because a standard process cannot change the parent shell's working directory, Worktrunk uses a shell wrapper function (`wt`) to facilitate directory switching [docs/content/config.md:16-18]().

*   **The Wrapper**: The `wt` function calls the `worktrunk` binary. If the command results in a directory change, the binary writes a "directive file" [CHANGELOG.md:25-26]().
*   **Directive Protocol**: The shell wrapper sources this directive file upon the binary's exit, enabling seamless navigation between worktrees [src/cli/mod.rs:125-135]().

For details, see [Shell Integration Overview](#2.3).

```mermaid
graph TD
    subgraph ["Shell Process (Bash/Zsh/Fish/Pwsh)"]
        WRAPPER_FN["wt() function wrapper"]
        SOURCE_CMD["source $WORKTRUNK_DIRECTIVE_FILE"]
    end

    subgraph ["Worktrunk Binary (Rust)"]
        CMD_EXEC["Command Execution"]
        DIR_WRITER["DirectiveWriter::write_cd()"]
    end

    subgraph ["Filesystem"]
        TMP_FILE["/tmp/wt_directive_123"]
    end

    WRAPPER_FN --> CMD_EXEC
    CMD_EXEC --> DIR_WRITER
    DIR_WRITER --> TMP_FILE
    CMD_EXEC -- "Exit" --> WRAPPER_FN
    WRAPPER_FN --> SOURCE_CMD
    SOURCE_CMD -- "Reads" --> TMP_FILE
```
Sources: [src/main.rs:1-60](), [src/cli/mod.rs:120-136](), [Cargo.toml:60-60]()

---

## 2.4. Configuration System
Worktrunk employs a hierarchical configuration system to balance personal preferences with project-specific requirements.

*   **Hierarchy**: Settings are resolved from Environment Variables > `--config-set` flags > Project Config (`.config/wt.toml`) > User Config (`~/.config/worktrunk/config.toml`) [CHANGELOG.md:23-23]().
*   **State Storage**: Internal data, such as per-branch variables (`vars`) or command approvals, are stored in dedicated state files and Git configuration [CHANGELOG.md:7-9](), [src/cli/mod.rs:6-12]().

For details, see [Configuration System](#2.4).

| Config Level | Location | Purpose |
| :--- | :--- | :--- |
| **User** | `~/.config/worktrunk/config.toml` | Global defaults, LLM generation commands, path templates [docs/content/config.md:36-36]() |
| **Project** | `.config/wt.toml` | Shared hooks, dev server settings, project-specific aliases [docs/content/config.md:37-37]() |
| **State** | `.git/config` / `~/.config/worktrunk/approvals.toml` | Local branch state, approved project commands [docs/content/hook.md:62-62]() |

Sources: [docs/content/config.md:32-60](), [dev/config.example.toml:1-131](), [src/cli/mod.rs:6-12]()

---

# Page: Worktrees and Branch Model

# Worktrees and Branch Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [flake.nix](flake.nix)
- [src/commands/list/collect/tasks.rs](src/commands/list/collect/tasks.rs)
- [src/commands/step/prune.rs](src/commands/step/prune.rs)
- [src/commands/worktree/finish.rs](src/commands/worktree/finish.rs)
- [src/commands/worktree/resolve.rs](src/commands/worktree/resolve.rs)
- [src/commands/worktree/types.rs](src/commands/worktree/types.rs)
- [src/git/error.rs](src/git/error.rs)
- [src/git/mod.rs](src/git/mod.rs)
- [src/git/remove.rs](src/git/remove.rs)
- [src/git/repository/config.rs](src/git/repository/config.rs)
- [src/git/repository/diff.rs](src/git/repository/diff.rs)
- [src/git/repository/integration.rs](src/git/repository/integration.rs)
- [src/git/repository/mod.rs](src/git/repository/mod.rs)
- [src/git/repository/sha_cache.rs](src/git/repository/sha_cache.rs)
- [src/git/repository/tests.rs](src/git/repository/tests.rs)
- [src/git/repository/working_tree.rs](src/git/repository/working_tree.rs)
- [src/git/repository/worktrees.rs](src/git/repository/worktrees.rs)
- [src/testing/mock_commands.rs](src/testing/mock_commands.rs)
- [src/testing/mod.rs](src/testing/mod.rs)
- [tests/CLAUDE.md](tests/CLAUDE.md)
- [tests/integration_tests/bare_repository.rs](tests/integration_tests/bare_repository.rs)
- [tests/integration_tests/git_error_display.rs](tests/integration_tests/git_error_display.rs)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap)
- [tests/integration_tests/step_prune.rs](tests/integration_tests/step_prune.rs)

</details>



## Purpose and Scope

This page explains Git worktrees and how worktrunk manages them. It covers:

- Git worktrees fundamentals (what they are, why they're useful)
- Worktrunk's branch-to-path mapping system
- Main worktree vs linked worktrees
- Default branch detection
- Core abstractions: `Repository`, `WorkingTree`, and `Branch`

For shell integration details (how `wt switch` changes directories), see [Shell Integration Overview](2.3). For configuration syntax and template variables, see [Configuration System](2.4).

---

## Git Worktrees Fundamentals

Git worktrees enable multiple working directories for a single repository. Each worktree has its own:

- Working directory with independent file contents
- Index (staging area)
- Branch checkout (HEAD pointer)

All worktrees share:

- Commit history (`.git` directory)
- Configuration (git config values)
- Remote tracking

**Key use case**: Running multiple AI agents or development tasks in parallel without them interfering with each other's file changes.

**Plain git workflow** requires manual lifecycle management:

```bash
git worktree add -b feat ../repo.feat main
cd ../repo.feat
# ...work, commit, push...
cd ../repo
git merge feat
git worktree remove ../repo.feat
git branch -d feat
```

**Worktrunk workflow** automates this:

```bash
wt switch --create feat
# ...work...
wt merge  # Merges, removes worktree, deletes branch
```

Sources: [src/git/repository/mod.rs:1-13](), [src/git/repository/working_tree.rs:1-12]()

---

## Branch-to-Path Mapping

Worktrunk addresses worktrees by branch name. The filesystem path is computed from a configurable template.

### Addressing by Branch

Worktrees are **addressed by branch name**, with the worktree's own path acting as an alias. This is resolved via `Repository::resolve_worktree`, the canonicalizer for all worktree-naming arguments [CLAUDE.md:41-41](). Each worktree maps to **exactly one branch** [CLAUDE.md:42-42]().

### Template System

The `worktree-path` configuration value uses template variables. `UserConfig` provides the logic for formatting these paths [src/commands/worktree/resolve.rs:111-114]().

| Variable | Description | Example |
|----------|-------------|---------|
| `{{ repo }}` | Repository directory name | `myapp` |
| `{{ branch }}` | Branch name | `feature/auth` |
| `{{ branch \| sanitize }}` | Branch name with `/` → `.` | `feature.auth` |

### Path Resolution Flow

The `compute_worktree_path` function handles the logic of determining where a worktree should live based on its branch name and current configuration [src/commands/worktree/resolve.rs:79-114]().

**Natural Language to Code Entity Space: Path Resolution**

```mermaid
graph TB
    subgraph "Natural Language Space"
        USER_INPUT["User runs 'wt switch feature'"]
    end

    subgraph "Code Entity Space"
        REPO_AT["Repository::at()"]
        U_CONFIG["UserConfig"]
        RESOLVE["compute_worktree_path()"]
        EXPAND["config.format_path()"]
        GIT_CMD["Repository::run_command(['worktree', 'add', ...])"]
    end

    USER_INPUT --> REPO_AT
    REPO_AT --> RESOLVE
    U_CONFIG --> EXPAND
    RESOLVE --> EXPAND
    EXPAND --> GIT_CMD
```

Sources: [src/commands/worktree/resolve.rs:79-114](), [src/git/repository/mod.rs:103-104](), [CLAUDE.md:41-43]()

---

## Worktree Types

Git repositories have one **main worktree** and zero or more **linked worktrees**.

### Main Worktree

The original checkout created by `git clone` or `git init`.

**Characteristics**:
- The "original" git directory [CLAUDE.md:25-25]().
- Cannot be removed via standard `wt remove` logic without special handling [src/git/remove.rs:72-76]().
- Typically contains the default branch.

### Linked Worktrees

Additional worktrees created via `git worktree add` (git's term) or `wt switch --create` [CLAUDE.md:26-26]().

**Characteristics**:
- Can be removed via `wt remove`.
- Have a `.git` file (not directory) pointing to the shared git storage [src/git/repository/working_tree.rs:75-82]().
- Independent HEAD and index.

### Primary Worktree

Worktrunk introduces the concept of a **primary worktree** [CLAUDE.md:27-27]():
- For normal repos: The **main worktree**.
- For bare repos: The **default-branch worktree**.

**Worktree Relationship Model**

```mermaid
graph TB
    subgraph "Main Worktree: /myapp"
        MAIN_GIT[".git/<br/>(directory)"]
        MAIN_FILES["Working files"]
    end
    
    subgraph "Linked Worktree: /myapp.feature"
        LINKED_GIT[".git<br/>(file)"]
        LINKED_FILES["Working files"]
    end
    
    subgraph "Shared Git Storage (Common Dir)"
        OBJECTS["objects/"]
        REFS["refs/heads/"]
        WT_META["worktrees/myapp.feature/"]
    end
    
    MAIN_GIT -.->|"contains"| SharedGitStorage
    LINKED_GIT -.->|"gitdir points to"| WT_META
    OBJECTS -->|"shared by"| MAIN_FILES
    OBJECTS -->|"shared by"| LINKED_FILES
```

Sources: [src/git/repository/working_tree.rs:75-98](), [src/git/repository/mod.rs:25-31](), [CLAUDE.md:25-27]()

### Bare Repositories

Bare repositories have no main worktree [CLAUDE.md:25-25]().

**Implications**:
- `Repository::repo_path()` returns the bare directory itself.
- Worktrunk suggests a sibling path template for bare repos: `{{ repo_path }}/../{{ branch | sanitize }}` [src/commands/worktree/resolve.rs:179-184]().
- `wt list` handles bare repos by showing linked worktrees but omitting the bare root itself [tests/integration_tests/bare_repository.rs:39-55]().

Sources: [src/git/repository/mod.rs:31-34](), [src/commands/worktree/resolve.rs:179-184](), [tests/integration_tests/bare_repository.rs:16-36]()

---

## Default Branch Detection

The default branch (e.g., `main`, `master`) is the base for new feature branches and the target for merge operations.

### Detection Hierarchy

Worktrunk resolves the default branch using a prioritized search:
1.  **Git Config**: `worktrunk.default-branch` [src/git/repository/config.rs:62-80]().
2.  **Remote HEAD**: `refs/remotes/<remote>/HEAD` [src/git/repository/config.rs:27-30]().
3.  **Local Inference**: Common names like `main`, `master`.
4.  **LS-Remote**: Querying the remote directly (with a 10s timeout) [src/git/repository/config.rs:16-25]().

### Integration Reasoning

Worktrunk uses `IntegrationReason` to determine if a branch is "merged" into the target. This is used by `wt list` for status symbols and `wt remove` for safety checks [src/git/mod.rs:91-105]().

| Reason | Symbol | Description |
|---|---|---|
| `SameCommit` | `_` / `–` | HEAD is identical to target [src/git/mod.rs:115-115]() |
| `Ancestor` | `⊂` | HEAD is an ancestor of target [src/git/mod.rs:120-120]() |
| `TreesMatch` | `⊂` | History differs, but file trees match [src/git/mod.rs:132-132]() |
| `MergeAddsNothing` | `⊂` | Merging would produce no changes [src/git/mod.rs:140-140]() |
| `PatchIdMatch` | `⊂` | Squashed diff matches a commit on target [src/git/mod.rs:152-152]() |

Sources: [src/git/mod.rs:91-175](), [src/git/repository/integration.rs:86-99]()

---

## Code Architecture

### Core Entities

**Natural Language to Code Entity Space: Repository Model**

```mermaid
graph TB
    subgraph "Natural Language Space"
        REPO["The Repository"]
        WT["A Worktree"]
        BR["A Branch"]
    end

    subgraph "Code Entity Space"
        R_STRUCT["Repository (src/git/repository/mod.rs)"]
        WT_STRUCT["WorkingTree (src/git/repository/working_tree.rs)"]
        BR_STRUCT["Branch (src/git/repository/branch.rs)"]
        R_CACHE["RepoCache (src/git/repository/mod.rs)"]
    end

    REPO --- R_STRUCT
    WT --- WT_STRUCT
    BR --- BR_STRUCT
    R_STRUCT -->|"contains"| R_CACHE
    WT_STRUCT -->|"borrows"| R_STRUCT
    BR_STRUCT -->|"borrows"| R_STRUCT
```

### Caching and Performance

To maintain performance, especially in `wt list`, Worktrunk uses a two-layer cache [src/git/repository/mod.rs:19-41]():
-   **`RepoCache`**: Attached to a `Repository` instance. Caches config, branches, and worktree inventory [src/git/repository/mod.rs:26-27]().
-   **Process-wide Statics**: `WORKTREE_ROOTS`, `GIT_DIRS`, and `CURRENT_BRANCHES` (`DashMap`) are shared across the process to avoid redundant disk I/O [src/git/repository/mod.rs:28-34]().

**Heavy Operations**: Commands like `rev-list --count` and `diff --shortstat` are protected by a global `HEAVY_OPS_SEMAPHORE` (limit 4) to prevent memory thrashing during parallel execution [src/git/mod.rs:22-36]().

Sources: [src/git/repository/mod.rs:19-81](), [src/git/mod.rs:22-36](), [src/git/repository/working_tree.rs:145-166]()

---

# Page: Hooks and Lifecycle

# Hooks and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/command_approval.rs](src/commands/command_approval.rs)
- [src/commands/command_executor.rs](src/commands/command_executor.rs)
- [src/commands/commit.rs](src/commands/commit.rs)
- [src/commands/hook_commands.rs](src/commands/hook_commands.rs)
- [src/commands/hook_plan.rs](src/commands/hook_plan.rs)
- [src/commands/hooks.rs](src/commands/hooks.rs)
- [src/commands/worktree/hooks.rs](src/commands/worktree/hooks.rs)
- [tests/integration_tests/approval_ui.rs](tests/integration_tests/approval_ui.rs)
- [tests/integration_tests/post_start_commands.rs](tests/integration_tests/post_start_commands.rs)
- [tests/integration_tests/user_hooks.rs](tests/integration_tests/user_hooks.rs)
- [tests/snapshots/integration__integration_tests__approval_ui__approval_fails_in_non_tty.snap](tests/snapshots/integration__integration_tests__approval_ui__approval_fails_in_non_tty.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__approval_mixed_approved_unapproved.snap](tests/snapshots/integration__integration_tests__approval_ui__approval_mixed_approved_unapproved.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__approval_multiple_commands.snap](tests/snapshots/integration__integration_tests__approval_ui__approval_multiple_commands.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__approval_named_commands.snap](tests/snapshots/integration__integration_tests__approval_ui__approval_named_commands.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__approval_single_command.snap](tests/snapshots/integration__integration_tests__approval_ui__approval_single_command.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__decline_approval_skips_only_unapproved.snap](tests/snapshots/integration__integration_tests__approval_ui__decline_approval_skips_only_unapproved.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__run_hook_post_merge_requires_approval.snap](tests/snapshots/integration__integration_tests__approval_ui__run_hook_post_merge_requires_approval.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__run_hook_pre_merge_requires_approval.snap](tests/snapshots/integration__integration_tests__approval_ui__run_hook_pre_merge_requires_approval.snap)
- [tests/snapshots/integration__integration_tests__approvals__add_approvals_all_none_approved.snap](tests/snapshots/integration__integration_tests__approvals__add_approvals_all_none_approved.snap)

</details>



This document explains worktrunk's hook system: the 8 lifecycle points where custom commands can execute, how hooks are configured and approved, the template variable system, and the execution pipeline. For configuration file syntax, see [Configuration System](#2.4). For command dispatch and the "Approve at the Gate" pattern, see [Command Dispatch System](#4.1).

## Overview

Hooks are shell commands that run at specific points in the worktree lifecycle. They enable project-specific automation (dependency installation, dev servers, tests) and personal workflows (notifications, editor integration). The system supports 8 hook types with different execution strategies (blocking vs background, fail-fast vs continue-on-error).

**Key characteristics:**
- **User hooks** (`~/.config/worktrunk/config.toml`) run first and require no approval [tests/integration_tests/user_hooks.rs:3-6]().
- **Project hooks** (`.config/wt.toml`) run second and require approval on first execution [tests/integration_tests/user_hooks.rs:65-95]().
- **All hooks** for an operation are collected and approved in a single batch ("Approve at the Gate") [src/commands/command_approval.rs:5-18]().
- **Frozen Plans**: Operation-driven hooks use an `ApprovedHookPlan` to prevent TOCTOU (Time-of-Check to Time-of-Use) attacks where a git operation might mutate the config file between approval and execution [src/commands/hook_plan.rs:9-29]().
- **Template variables** expand at runtime with shell escaping for safety [tests/integration_tests/post_start_commands.rs:154-188]().

Sources: [tests/integration_tests/user_hooks.rs:1-100](), [src/commands/command_approval.rs:1-18](), [src/commands/hook_plan.rs:1-43]()

## Hook Types and Lifecycle

The system defines 8 hook types. Each executes at a specific point in the worktree lifecycle. Note that `pre-create` and `post-create` are legacy aliases for `pre-start` and `post-start` [tests/integration_tests/post_start_commands.rs:58-60]().

### Hook Types Table

| Hook Type | When | Execution | Fail Strategy | Typical Use Cases |
|-----------|------|-----------|---------------|-------------------|
| `pre-start` | Before worktree creation/switch | Blocking | FailFast | Pre-flight checks, env validation |
| `post-start` | After worktree created/switched | Background | Warn | Dev servers, file watchers |
| `post-switch` | After every switch | Background | Warn | Terminal renaming, notifications |
| `pre-commit` | Before commit during merge | Blocking | FailFast | Formatters, linters, type checking |
| `pre-merge` | Before merge to target | Blocking | FailFast | Tests, build verification |
| `post-merge` | After successful merge | Blocking | Warn | Deployment, cleanup |
| `pre-remove` | Before worktree removed | Blocking | FailFast | State backup, archival |
| `post-remove` | After worktree removed | Background | Warn | Server cleanup, container removal |

Sources: [src/commands/command_executor.rs:168-172](), [tests/integration_tests/user_hooks.rs:39-62](), [tests/integration_tests/post_start_commands.rs:145-151]()

### Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> SwitchInitiated: "wt switch --create branch"
    
    SwitchInitiated --> PreStart: "Execute blocking"
    PreStart --> WorktreeCreated: "git worktree add"
    WorktreeCreated --> PostStart: "Spawn background"
    PostStart --> PostSwitch: "Spawn background"
    PostSwitch --> Ready: "Worktree ready"
    
    Ready --> WorkInProgress: "User makes changes"
    
    WorkInProgress --> MergeInitiated: "wt merge"
    MergeInitiated --> PreCommit: "If dirty (blocking)"
    PreCommit --> SquashCommit: "Squash/Rebase"
    SquashCommit --> PreMerge: "Execute blocking"
    PreMerge --> Push: "Tests passed"
    Push --> PostMerge: "Execute blocking"
    PostMerge --> PreRemove: "Execute blocking"
    PreRemove --> WorktreeRemoved: "git worktree remove"
    WorktreeRemoved --> PostRemove: "Spawn background"
    PostRemove --> [*]
```

Sources: [src/commands/command_executor.rs:168-172](), [tests/integration_tests/user_hooks.rs:161-179](), [src/commands/commit.rs:32-40]()

## Execution Strategies

### Execution Mode

**Blocking hooks** execute sequentially and block the CLI until completion. This includes `pre-start`, `pre-merge`, `pre-commit`, and `post-merge` [src/commands/command_executor.rs:168-172]().

**Background hooks** (marked as `post-start`, `post-switch`, `post-remove`) spawn detached processes. The CLI returns immediately to the shell while the task continues. These hooks run via `spawn_detached_exec` [src/commands/hooks.rs:82]().

### Failure Handling

The system employs two `FailureStrategy` variants:
- **FailFast**: A non-zero exit code aborts the entire operation. This is the default for all `pre-*` hooks [src/commands/command_executor.rs:168-170]().
- **Warn**: Failures are reported as warnings but do not stop the pipeline. This is the default for `post-*` hooks [src/commands/command_executor.rs:170-172]().

Sources: [src/commands/command_executor.rs:157-174](), [src/commands/hooks.rs:82](), [tests/integration_tests/user_hooks.rs:161-179]()

## User vs Project Hooks

| Property | User Hooks | Project Hooks |
|----------|------------|---------------|
| **Config File** | `~/.config/worktrunk/config.toml` | `.config/wt.toml` |
| **Approval** | Not required [tests/integration_tests/user_hooks.rs:98-116]() | Required [src/commands/command_approval.rs:5-18]() |
| **Priority** | Runs first [tests/integration_tests/user_hooks.rs:65-95]() | Runs second |
| **Scope** | Global (all repos) | Local (this repo) |

Sources: [tests/integration_tests/user_hooks.rs:1-116](), [src/commands/command_approval.rs:44-61]()

## Approval System ("Approve at the Gate")

Project hooks require user approval to prevent execution of arbitrary code from untrusted repositories.

### The Batch Approval Process
1. **Collection**: When a command starts (e.g., `wt switch`), the system collects all project hooks using `HookPlanBuilder` [src/commands/hook_plan.rs:90-114]().
2. **Filtering**: It checks the `Approvals` store to see which command templates are already approved [src/commands/command_approval.rs:51-61]().
3. **Prompting**: If any are unapproved, `prompt_for_batch_approval` shows a single prompt listing all commands [src/commands/command_approval.rs:141-177]().
4. **Persistence**: If the user selects "y", the approvals are saved to `~/.config/worktrunk/approvals.toml` via `Approvals::approve_commands` [src/commands/command_approval.rs:82-89]().

### Approval Data Flow Diagram

```mermaid
graph TD
    subgraph "Config Files"
        WT[".config/wt.toml"]
        APP["approvals.toml"]
    end

    subgraph "Approval Logic"
        Collect["HookPlanBuilder::add()"]
        Check["Approvals::is_command_approved()"]
        Prompt["prompt_for_batch_approval()"]
        Save["Approvals::approve_commands()"]
    end

    WT --> Collect
    Collect --> Check
    APP --> Check
    Check -- "Not Approved" --> Prompt
    Prompt -- "User Says Yes" --> Save
    Save --> APP
```

Sources: [src/commands/command_approval.rs:49-103](), [src/commands/hook_plan.rs:90-156]()

## Template System

Hooks support dynamic variables using the `{{ variable }}` syntax. Variables are rendered against a `TemplateContext` [src/commands/command_executor.rs:35]().

### Available Variables
- `{{ branch }}`: Current branch name [tests/integration_tests/post_start_commands.rs:159]().
- `{{ repo }}`: Repository name [tests/integration_tests/post_start_commands.rs:158]().
- `{{ worktree_path }}`: Absolute path to the current worktree [tests/integration_tests/post_start_commands.rs:161]().
- `{{ repo_path }}`: Path to the main repository root [tests/integration_tests/post_start_commands.rs:162]().

### Filters
- `| hash_port`: Generates a deterministic port number (10000-19999) based on the input string [tests/integration_tests/post_start_commands.rs:160]().
- `| sanitize`: Converts strings into filesystem-safe names [tests/integration_tests/post_start_commands.rs:170]().

Sources: [tests/integration_tests/post_start_commands.rs:154-188](), [src/commands/command_executor.rs:26-50]()

## Manual Hook Execution

Users can manually trigger hooks using the `wt hook` command.

```bash
# Run all pre-merge hooks
wt hook pre-merge

# Run a specific named hook
wt hook post-start setup
```

### Manual Execution Code Path

```mermaid
graph TD
    subgraph "wt hook <type>"
        RH["run_hook()"]
        BMV["build_manual_hook_template_vars()"]
        PAC["prepare_and_check()"]
        RHF["run_hooks_foreground()"]
    end

    RH --> BMV
    RH --> PAC
    PAC --> RHF
    RHF --> EXEC["execute_pipeline_foreground()"]
```

Sources: [src/commands/hook_commands.rs:35-76](), [src/commands/hook_commands.rs:90-117](), [src/commands/hooks.rs:88-151]()

---

# Page: Shell Integration Overview

# Shell Integration Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nix/home-manager-module.nix](nix/home-manager-module.nix)
- [src/commands/configure_shell.rs](src/commands/configure_shell.rs)
- [src/output/shell_integration.rs](src/output/shell_integration.rs)
- [src/shell/detection.rs](src/shell/detection.rs)
- [src/shell/mod.rs](src/shell/mod.rs)
- [src/shell/paths.rs](src/shell/paths.rs)
- [src/shell/snapshots/worktrunk__shell__tests__init_nu.snap](src/shell/snapshots/worktrunk__shell__tests__init_nu.snap)
- [src/shell/utils.rs](src/shell/utils.rs)
- [templates/bash.sh](templates/bash.sh)
- [templates/fish.fish](templates/fish.fish)
- [templates/nushell.nu](templates/nushell.nu)
- [templates/powershell.ps1](templates/powershell.ps1)
- [templates/zsh.zsh](templates/zsh.zsh)
- [tests/integration_tests/approval_pty.rs](tests/integration_tests/approval_pty.rs)
- [tests/integration_tests/configure_shell.rs](tests/integration_tests/configure_shell.rs)
- [tests/integration_tests/shell_integration_prompt.rs](tests/integration_tests/shell_integration_prompt.rs)
- [tests/snapshots/integration__integration_tests__init__init_bash.snap](tests/snapshots/integration__integration_tests__init__init_bash.snap)
- [tests/snapshots/integration__integration_tests__init__init_fish.snap](tests/snapshots/integration__integration_tests__init__init_fish.snap)
- [tests/snapshots/integration__integration_tests__init__init_zsh.snap](tests/snapshots/integration__integration_tests__init__init_zsh.snap)

</details>



This page explains why worktrunk requires shell integration, how the `wt` wrapper function enables directory changes, and the directive file protocol that makes it work. For detailed implementation specifics across different shells, see [Shell-Specific Implementations](#5.3). For installation procedures, see [Installation System](#5.1).

## The Subprocess Problem

When a CLI binary executes, it runs in a subprocess of the shell. Subprocesses cannot modify the parent shell's environment, including the current working directory. This fundamental limitation means that the `wt` binary cannot directly change the user's directory, even though switching directories is essential for worktree management.

Title: Subprocess Directory Isolation
```mermaid
sequenceDiagram
    participant User as "User Shell (bash/zsh/fish)"
    participant Binary as "wt Binary (subprocess)"
    participant FS as "File System"
    
    User->>Binary: "wt switch feature"
    Binary->>FS: "Create worktree at ../repo.feature"
    FS-->>Binary: "Worktree created"
    Binary->>Binary: "chdir(../repo.feature)"
    Note over Binary: "Directory changes in subprocess only"
    Binary-->>User: "Exit"
    Note over User: "User remains in original directory"
```

**The Problem**: Without shell integration, users would need to manually `cd` after every `wt switch` command, negating the usability benefit of the tool.

Sources: [src/output/shell_integration.rs:5-15](), [src/output/shell_integration.rs:49-59]()

## The Wrapper Function Solution

Shell integration solves this by replacing the `wt` command with a shell function that wraps the binary. The current implementation uses a **split directive protocol** involving two separate temporary files: one for directory changes (`CD_FILE`) and one for arbitrary shell execution (`EXEC_FILE`).

Title: Wrapper Function Logic Flow
```mermaid
graph TB
    User["User types: wt switch feature"]
    Wrapper["wt() shell function"]
    TempFiles["Create 2 temp files:<br/>cd_file, exec_file"]
    SetEnv["Set WORKTRUNK_DIRECTIVE_CD_FILE<br/>Set WORKTRUNK_DIRECTIVE_EXEC_FILE"]
    Binary["Execute wt binary"]
    WriteCD["Binary writes path to CD_FILE"]
    WriteExec["Binary writes shell to EXEC_FILE"]
    SourceCD["builtin cd -- (cat CD_FILE)"]
    SourceExec["source EXEC_FILE<br/>(fish: eval)"]
    Cleanup["rm cd_file exec_file"]
    
    User --> Wrapper
    Wrapper --> TempFiles
    TempFiles --> SetEnv
    SetEnv --> Binary
    Binary --> WriteCD
    Binary --> WriteExec
    WriteCD --> SourceCD
    WriteExec --> SourceExec
    SourceCD --> Cleanup
    SourceExec --> Cleanup
```

**Key Components**:

| Component | Purpose | Shell Variable |
|-----------|---------|----------------|
| **Wrapper function** | Intercepts `wt` command | `wt()` / `function wt` |
| **CD Directive File** | Stores a raw path for directory changing | `$WORKTRUNK_DIRECTIVE_CD_FILE` |
| **Exec Directive File** | Stores arbitrary shell code (e.g. from `--execute`) | `$WORKTRUNK_DIRECTIVE_EXEC_FILE` |
| **Binary Path** | Allows overriding the executable | `$WORKTRUNK_BIN` |

Sources: [templates/bash.sh:9-61](), [templates/zsh.zsh:12-64](), [templates/fish.fish:9-62](), [templates/powershell.ps1:19-83]()

## Directive File Protocol

The protocol relies on environment variables to communicate file paths to the binary. The binary writes to these files, and the shell wrapper processes them after the binary exits.

Title: Protocol Data Flow
```mermaid
sequenceDiagram
    participant Wrapper as "wt() Shell Function"
    participant Env as "Environment Variables"
    participant Binary as "wt binary"
    participant CDFile as "WORKTRUNK_DIRECTIVE_CD_FILE"
    participant ExecFile as "WORKTRUNK_DIRECTIVE_EXEC_FILE"
    
    Wrapper->>CDFile: "mktemp"
    Wrapper->>ExecFile: "mktemp"
    Wrapper->>Env: "Export file paths"
    Wrapper->>Binary: "Execute binary"
    
    Binary->>CDFile: "Write raw path (no escaping)"
    Binary->>ExecFile: "Write shell script"
    Binary-->>Wrapper: "Exit code"
    
    Wrapper->>CDFile: "If not empty: builtin cd -- (cat)"
    Wrapper->>ExecFile: "If not empty: source/eval"
    Wrapper->>CDFile: "rm"
    Wrapper->>ExecFile: "rm"
```

### Directive Types
1.  **CD Directive**: Contains a raw path. The wrapper uses `builtin cd` to bypass user aliases (like `zoxide`) and avoid shell escaping issues [templates/bash.sh:38-48]().
2.  **Exec Directive**: Contains arbitrary shell code. This is used for hooks or the `--execute` flag. In Fish, `WORKTRUNK_SHELL=fish` is set so the binary uses Fish-compatible escaping [templates/fish.fish:25-36]().

Sources: [templates/bash.sh:25-59](), [templates/fish.fish:22-60](), [templates/powershell.ps1:28-74]()

## Shell-Specific Implementations

While the protocol is consistent, the implementation varies to handle shell-specific quirks.

### Bash and Zsh
These use standard POSIX-like function definitions. They utilize `[[ -s "$file" ]]` to check for content before sourcing [templates/bash.sh:42-57](). Zsh specifically configures `zstyle` to ensure completions are displayed in a single column for better readability [templates/zsh.zsh:89-94]().

### Fish
Fish uses `string collect` to read the directive file into a variable before calling `eval` [templates/fish.fish:52-53](). It also explicitly sets `WORKTRUNK_SHELL=fish` so the binary knows to escape backslashes correctly for Fish's `eval` [templates/fish.fish:25-30]().

### Nushell
Nushell integration is complex due to its pipeline architecture. To support progressive rendering in `wt list` while still allowing directive processing in other commands, it uses a conditional path:
- **`list` command**: Direct passthrough so stdout streams to the terminal [templates/nushell.nu:87-91]().
- **Other commands**: Redirects stdout to a temporary file, processes directives, then returns the stdout content as the function's last expression [templates/nushell.nu:92-140]().

### PowerShell
PowerShell uses `Invoke-Expression` for the exec directive and `Set-Location -LiteralPath` for the CD directive [templates/powershell.ps1:53-64](). It specifically avoids "Advanced Functions" (those with `[CmdletBinding()]`) to prevent PowerShell from intercepting short flags like `-V` as `-Verbose` [templates/powershell.ps1:13-18]().

Sources: [templates/nushell.nu:31-142](), [templates/powershell.ps1:1-109](), [templates/zsh.zsh:1-94]()

## Lazy Completion System

To keep shell startup fast, `worktrunk` uses a lazy loading completion system. The shell script registers a small stub function that only generates the full completion script the first time the user hits `TAB`.

Title: Lazy Completion Sequence
```mermaid
sequenceDiagram
    participant Shell as "Shell Process"
    participant Stub as "_wt_lazy_complete"
    participant Binary as "wt Binary"
    
    Shell->>Stub: "Register 'wt' completion"
    Note over Shell: "Startup is fast"
    
    User->>Shell: "wt <TAB>"
    Shell->>Stub: "Invoke stub"
    Stub->>Binary: "COMPLETE=shell wt (direct call)"
    Binary-->>Stub: "Full completion script"
    Stub->>Shell: "eval script"
    Stub->>Shell: "Delegate to _clap_complete_wt"
```

Sources: [templates/bash.sh:64-75](), [templates/zsh.zsh:67-83](), [templates/powershell.ps1:85-107]()

## Detection and Warnings

The system includes a diagnostic layer to warn users when shell integration is missing or broken. The `compute_shell_warning_reason` function identifies why a directory change might have failed, such as:
- Shell integration not installed [src/output/shell_integration.rs:60]().
- Shell requires a restart after installation [src/output/shell_integration.rs:61]().
- The user ran the binary via an explicit path (e.g., `./wt`) instead of the wrapped command [src/output/shell_integration.rs:62]().
- The command was run as a git subcommand (`git wt`), which prevents `cd` [src/output/shell_integration.rs:64]().

The system also tracks how many times the shell-integration hint has been shown via `worktrunk.hints.shell-integration` in git config, escalating the message after 5 displays to suggest `wt config show` for diagnostics [src/output/shell_integration.rs:85-102]().

Sources: [src/output/shell_integration.rs:5-65](), [src/output/shell_integration.rs:85-115](), [src/commands/configure_shell.rs:115-127]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/wt.example.toml](dev/wt.example.toml)
- [src/cli/config.rs](src/cli/config.rs)
- [src/commands/config/mod.rs](src/commands/config/mod.rs)
- [src/commands/config/show.rs](src/commands/config/show.rs)
- [src/commands/config/state.rs](src/commands/config/state.rs)
- [src/commands/config/update.rs](src/commands/config/update.rs)
- [src/commands/process.rs](src/commands/process.rs)
- [src/config/deprecation.rs](src/config/deprecation.rs)
- [src/config/expansion.rs](src/config/expansion.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/config/project.rs](src/config/project.rs)
- [src/config/user/accessors.rs](src/config/user/accessors.rs)
- [src/config/user/mod.rs](src/config/user/mod.rs)
- [src/config/user/mutation.rs](src/config/user/mutation.rs)
- [src/config/user/path.rs](src/config/user/path.rs)
- [src/config/user/persistence.rs](src/config/user/persistence.rs)
- [src/config/user/sections.rs](src/config/user/sections.rs)
- [src/config/user/tests.rs](src/config/user/tests.rs)
- [src/path.rs](src/path.rs)
- [tests/integration_tests/config_show.rs](tests/integration_tests/config_show.rs)
- [tests/integration_tests/config_state.rs](tests/integration_tests/config_state.rs)
- [tests/integration_tests/list_config.rs](tests/integration_tests/list_config.rs)
- [tests/integration_tests/output_system_guard.rs](tests/integration_tests/output_system_guard.rs)
- [tests/integration_tests/select_config.rs](tests/integration_tests/select_config.rs)
- [tests/snapshots/integration__integration_tests__config_state__state_get_comprehensive.snap](tests/snapshots/integration__integration_tests__config_state__state_get_comprehensive.snap)
- [tests/snapshots/integration__integration_tests__config_state__state_get_with_ci_entries.snap](tests/snapshots/integration__integration_tests__config_state__state_get_with_ci_entries.snap)

</details>



The configuration system provides a multi-tier hierarchy for controlling worktrunk's behavior through user preferences, organization-wide defaults, project-specific automation, environment variables, and runtime state.

---

## Configuration Hierarchy

Worktrunk uses a layered configuration model where later sources override earlier ones. The system merges settings from four primary file sources and two runtime sources.

```mermaid
graph TD
    subgraph "Runtime Overrides"
        CLI["CLI --config-set<br/>(Highest Priority)"]
        ENV["Environment Variables<br/>(WORKTRUNK_*)"]
    end

    subgraph "Config Files"
        USER["User Config<br/>(~/.config/worktrunk/config.toml)"]
        SYSTEM["System Config<br/>(/etc/xdg/worktrunk/config.toml)"]
        PROJECT["Project Config<br/>(.config/wt.toml)"]
    end

    DEFAULT["Built-in Defaults<br/>(Lowest Priority)"]

    CLI --> MERGE["Configuration Merger"]
    ENV --> MERGE
    USER --> MERGE
    SYSTEM --> MERGE
    PROJECT --> MERGE
    DEFAULT --> MERGE
    
    MERGE --> RESOLVED["ResolvedConfig Struct"]

    style CLI stroke-dasharray: 5 5
    style ENV stroke-dasharray: 5 5
```

**Sources (highest to lowest priority):**
1. **CLI Overrides**: Inline TOML fragments passed via `--config-set`. [src/config/user/mod.rs:49-51]()
2. **Environment Variables**: Runtime overrides with `WORKTRUNK_` prefix. [src/config/user/mod.rs:148-160]()
3. **User Config**: Personal preferences and per-project overrides. [src/config/mod.rs:7-8]()
4. **System Config**: Organization-wide defaults. [src/config/mod.rs:5-6]()
5. **Project Config**: Shared repository automation, checked into Git. [src/config/mod.rs:8-9]()
6. **Defaults**: Hardcoded fallbacks. [src/config/mod.rs:38]()

Sources: [src/config/mod.rs:1-15](), [src/config/user/mod.rs:7-16]()

---

## User vs. Project Configuration

Worktrunk distinguishes between settings that belong to a **person** (User/System) and settings that belong to a **repository** (Project).

### User & System Config (`UserConfig`)
These share the same schema and are merged together. A `[projects."<id>"]` entry in the user config allows for per-repository personal overrides (e.g., a specific `worktree-path` for one repo). [src/config/user/mod.rs:7-16]()

**Key Entities:**
- `UserConfig`: The top-level container for global preferences. [src/config/user/mod.rs:55-67]()
- `UserProjectOverrides`: Per-project settings stored in the user's global config. [src/config/user/sections.rs:173-178]()
- `approvals.toml`: A sidecar file storing hashes of approved project commands to prevent malicious hook execution. [src/config/mod.rs:143]()

### Project Config (`ProjectConfig`)
Stored at `.config/wt.toml` in the repository. It is intended to be checked into Git and shared by all contributors. [src/config/project.rs:178-182]()

**Key Entities:**
- `ProjectConfig`: Defines lifecycle hooks (`pre-start`, `post-switch`, etc.) and project-wide metadata. [src/config/project.rs:178-190]()
- `HooksConfig`: Common structure for defining hook commands, used by both User and Project configs. [src/config/hooks.rs:140]()

Sources: [src/config/mod.rs:1-15](), [src/config/project.rs:1-15](), [src/config/user/mod.rs:1-16]()

---

## Environment Variable Overrides

Any configuration value can be overridden using environment variables with the `WORKTRUNK_` prefix.

- **Nesting**: Use double underscores `__` to traverse sections.
- **Naming**: Kebab-case keys in TOML become `SCREAMING_SNAKE_CASE` in ENV.
- **Coercion**: The system attempts to parse values as booleans or integers before falling back to strings. [src/config/user/mod.rs:192-200]()

| TOML Key | Environment Variable |
| :--- | :--- |
| `worktree-path` | `WORKTRUNK_WORKTREE_PATH` |
| `list.full` | `WORKTRUNK_LIST__FULL` |
| `commit.generation.command` | `WORKTRUNK_COMMIT__GENERATION__COMMAND` |

**Infrastructure Variables:**
- `WORKTRUNK_CONFIG_PATH`: Path to user `config.toml`. [src/config/user/mod.rs:150]()
- `WORKTRUNK_SYSTEM_CONFIG_PATH`: Path to system-wide `config.toml`. [src/config/user/mod.rs:151]()
- `WORKTRUNK_APPROVALS_PATH`: Path to `approvals.toml`. [src/config/user/mod.rs:152]()

Sources: [src/config/user/mod.rs:139-160](), [src/config/user/mod.rs:192-200]()

---

## State Storage in `.git/`

Worktrunk stores volatile state, caches, and logs within the `.git/wt/` directory of the main repository. This ensures state is shared across all worktrees but remains local to the machine. [src/commands/config/state.rs:3-5]()

### State Hierarchy
| Category | Storage Location | Description |
| :--- | :--- | :--- |
| **Git Config** | `git config worktrunk.*` | Authoritative state like `default-branch`, `history`, and branch `markers`. [src/commands/config/state.rs:18-20]() |
| **Logs** | `.git/wt/logs/` | Output from background hooks and internal operations. [src/commands/process.rs:32-38]() |
| **Caches** | `.git/wt/cache/` | Regenerable data: CI status, commit summaries, and conflict previews. [src/commands/config/state.rs:24-32]() |
| **Trash** | `.git/wt/trash/` | Staging area for worktrees pending background removal. [src/commands/config/state.rs:22]() |

### Code-to-Disk Mapping
The following diagram associates internal state managers with their filesystem counterparts.

```mermaid
graph LR
    subgraph "Code Entity Space"
        REPO["Repository Struct"]
        HM["HookLog Manager"]
        CI["CachedCiStatus"]
        SHA["ShaCache"]
    end

    subgraph "Filesystem (.git/wt/)"
        GCONF[".git/config"]
        LOGS["logs/"]
        CACHE["cache/"]
    end

    REPO -->|"worktrunk.state.*"| GCONF
    HM -->|"writes .log files"| LOGS
    CI -->|"ci-status/*.json"| CACHE
    SHA -->|"merge-tree-conflicts/*"| CACHE
```

Sources: [src/commands/config/state.rs:1-50](), [src/commands/process.rs:27-56](), [src/config/mod.rs:143]()

---

## Template Expansion

Configuration values (specifically `worktree-path`, hooks, and aliases) support **MiniJinja** templates.

### Context Variables
- `{{ repo }}`: The name of the repository. [src/config/expansion.rs:51]()
- `{{ branch }}`: The name of the active branch. [src/config/expansion.rs:41]()
- `{{ repo_path }}`: The absolute path to the primary worktree. [src/config/expansion.rs:52]()
- `{{ worktree_path }}`: The path to the worktree being acted upon. [src/config/expansion.rs:42]()

### Expansion Logic
The `TemplateContext` struct wraps a map of variables and provides `expand` methods. [src/config/expansion.rs:122-125]() It handles different `ShellEscapeMode` variants:
- `Posix`: For `sh`/Bash hooks. [src/config/expansion.rs:5-6]()
- `PowerShell`: For Windows-specific wrappers. [src/config/expansion.rs:7-8]()
- `Literal`: For filesystem paths. [src/config/expansion.rs:9]()

Sources: [src/config/expansion.rs:1-79](), [src/config/expansion.rs:122-158]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/config.example.toml](dev/config.example.toml)
- [docs/content/config.md](docs/content/config.md)
- [docs/content/hook.md](docs/content/hook.md)
- [plugins/worktrunk/skills/worktrunk/reference/config.md](plugins/worktrunk/skills/worktrunk/reference/config.md)
- [skills/worktrunk/reference/config.md](skills/worktrunk/reference/config.md)
- [skills/worktrunk/reference/hook.md](skills/worktrunk/reference/hook.md)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/llm.rs](src/llm.rs)
- [tests/snapshots/integration__integration_tests__help__help_config_create.snap](tests/snapshots/integration__integration_tests__help__help_config_create.snap)
- [tests/snapshots/integration__integration_tests__help__help_config_long.snap](tests/snapshots/integration__integration_tests__help__help_config_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_md_root.snap](tests/snapshots/integration__integration_tests__help__help_md_root.snap)
- [tests/snapshots/integration__integration_tests__help__help_no_args.snap](tests/snapshots/integration__integration_tests__help__help_no_args.snap)
- [tests/snapshots/integration__integration_tests__help__help_root_long.snap](tests/snapshots/integration__integration_tests__help__help_root_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_root_short.snap](tests/snapshots/integration__integration_tests__help__help_root_short.snap)

</details>



This page provides an overview of all `wt` commands with their purposes, common flags, and navigation to detailed documentation. For conceptual background on worktrees and hooks, see [Core Concepts](#2). For detailed usage of individual commands, see the linked pages below.

## Purpose and Scope

This reference covers:
- **Core workflow commands** for creating, navigating, merging, and removing worktrees.
- **Configuration commands** for setup, shell integration, and state management.
- **Hook commands** for lifecycle automation and security approvals.
- **Advanced commands** for granular workflow control and batch operations.

Each command is listed with its primary purpose and common options. Detailed examples, flags, and behavior are documented in the individual command pages.

---

## Command Hierarchy

The CLI command structure maps directly to the `Subcommand` enum and associated command structs in the codebase:

```mermaid
graph TB
    CLI["wt CLI<br/>(Cli struct)"]
    
    CLI --> Switch["switch<br/>Subcommand::Switch"]
    CLI --> List["list<br/>Subcommand::List"]
    CLI --> Merge["merge<br/>Subcommand::Merge"]
    CLI --> Remove["remove<br/>Subcommand::Remove"]
    CLI --> Config["config<br/>Subcommand::Config"]
    CLI --> Hook["hook<br/>Subcommand::Hook"]
    CLI --> Step["step<br/>Subcommand::Step"]
    
    Config --> ConfigShell["shell<br/>ConfigShellCommand"]
    Config --> ConfigCreate["create<br/>ConfigCommand::Create"]
    Config --> ConfigShow["show<br/>ConfigCommand::Show"]
    Config --> ConfigState["state<br/>ConfigCommand::State"]
    Config --> ConfigApprovals["approvals<br/>ConfigCommand::Approvals"]
    Config --> ConfigPlugins["plugins<br/>ConfigPluginsCommand"]
    
    ConfigShell --> ShellInstall["install"]
    ConfigShell --> ShellUninstall["uninstall"]
    ConfigShell --> ShellInit["init"]
    
    ConfigState --> StateVars["vars<br/>VarsAction"]
    ConfigState --> StateLogs["logs<br/>LogsAction"]
    ConfigState --> StateDefaultBranch["default-branch<br/>DefaultBranchAction"]
    
    Hook --> HookType["&lt;type&gt;<br/>(HookCommand::External)"]
    Hook --> HookShow["show"]
    
    Step --> StepCommit["commit"]
    Step --> StepSquash["squash"]
    Step --> StepPush["push"]
    Step --> StepRebase["rebase"]
    Step --> StepCopyIgnored["copy-ignored"]
    Step --> StepForEach["for-each"]
```

**Sources:** [src/cli/mod.rs:138-162](), [src/cli/config.rs:7-12](), [src/cli/hook.rs:13-15](), [src/cli/step.rs:15-15]()

---

## Core Commands

These commands form the primary worktree workflow:

| Command | Purpose | Link |
|---------|---------|------|
| **`wt switch`** | Switch to a worktree, creating if needed | [wt switch](#3.1) |
| **`wt list`** | Show all worktrees with status, commits, CI | [wt list](#3.2) |
| **`wt merge`** | Squash, rebase, merge to target, cleanup | [wt merge](#3.3) |
| **`wt remove`** | Remove worktree and optionally branch | [wt remove](#3.4) |

### wt switch

Change directory to a worktree. Creates the worktree if it doesn't exist. Creating triggers the lifecycle: `pre-switch` → `pre-start` → `post-start`/`post-switch`.

**Common flags:**
- `-c, --create` — Create new branch. [docs/content/hook.md:20-21]()
- `-b, --base <BRANCH>` — Base branch (default: default branch). [docs/content/hook.md:123-125]()
- `-x, --execute <CMD>` — Run command after switch. [docs/content/hook.md:25-25]()
- `--no-hooks` — Skip hook execution. [docs/content/hook.md:66-66]()

→ Full documentation: [wt switch](#3.1)

### wt list

Display all worktrees with status indicators, divergence, and optional CI information. Renders progressively: fast local data appears immediately, network-dependent data (CI status, LLM summaries) fills in as it arrives. [docs/content/config.md:183-195]()

**Common flags:**
- `--branches` — Include branches without worktrees. [docs/content/config.md:187-187]()
- `--remotes` — Include remote branches. [docs/content/config.md:188-188]()
- `--full` — Show CI status and LLM summaries. [docs/content/config.md:186-186]()
- `--format json` — JSON output for scripts. [docs/content/config.md:197-198]()

→ Full documentation: [wt list](#3.2)

### wt merge

Integrates feature branches via a multi-stage pipeline: commit → squash → rebase → hooks → merge → cleanup. [docs/content/hook.md:43-43]()

**Common flags:**
- `--no-squash` — Preserve individual commits.
- `--no-commit` — Skip committing uncommitted changes.
- `--no-rebase` — Skip rebase onto target.
- `--no-remove` — Keep worktree after merge.

→ Full documentation: [wt merge](#3.3)

### wt remove

Remove worktree and branch. Automatically deletes branch when integrated. [docs/content/hook.md:30-32]()

**Common flags:**
- `--no-delete-branch` — Keep branch after removal.
- `-f, --force` — Remove even with untracked files.

→ Full documentation: [wt remove](#3.4)

---

## Configuration & State Commands

Commands for setup, configuration, and internal state management:

### wt config

Manage configuration files and shell integration.

**Subcommands:**
- `create` — Create user (`~/.config/worktrunk/config.toml`) or project (`.config/wt.toml`) config. [docs/content/config.md:20-27]()
- `shell install` — Auto-write integration to shell config files. [docs/content/config.md:16-18]()
- `show` — Display config files and their locations. [docs/content/config.md:28-30]()
- `approvals` — Manage command approvals for project hooks. [docs/content/hook.md:68-68]()
- `state` — Manage internal data and cache. [src/cli/mod.rs:59-59]()
- `plugins` — Manage AI agent plugins (Claude, Codex, OpenCode). [src/cli/mod.rs:58-58]()

→ Full documentation: [wt config](#3.6)

### wt state (via wt config state)

Manage stored state: default branch, previous branch, CI status, and logs.

**Subcommands:**
- `vars` — Get/set/clear per-branch variables. [src/cli/mod.rs:43-51]()
- `logs` — List or clear background operation logs. [docs/content/hook.md:26-26]()
- `ci-status` — Manage the CI status cache. [src/cli/mod.rs:9-9]()

---

## Hook Commands

Commands for managing and running lifecycle hooks:

### wt hook

Display configured hooks or run them explicitly. [docs/content/hook.md:12-14]()

**Subcommands:**
- `show` — List hooks; `--expanded` shows rendered templates. [docs/content/hook.md:105-106]()
- `<type>` — Run a specific hook (e.g., `wt hook pre-merge`). [docs/content/hook.md:14-14]()

→ Full documentation: [wt hook](#3.7)

---

## Advanced Workflow Commands

### wt step

Run individual merge pipeline steps independently or perform batch operations:

| Subcommand | Purpose |
|------------|---------|
| `commit` | Stage and commit with optional LLM message generation. [src/cli/mod.rs:15-15]() |
| `squash` | Squash commits since the target branch. |
| `push` | Push changes to remote. |
| `rebase` | Rebase current branch onto target. |
| `copy-ignored` | Sync ignored files (like `.env`) between worktrees. |
| `for-each` | Run a command in every worktree. |

→ Full documentation: [wt step](#3.5)

---

## Global Options

These flags work with all commands:

| Flag | Description |
|------|-------------|
| `-C <path>` | Working directory for the command. [tests/snapshots/integration__integration_tests__help__help_root_long.snap:55-56]() |
| `--config <path>` | Override default user config file path. [tests/snapshots/integration__integration_tests__help__help_root_long.snap:58-59]() |
| `-v, -vv` | Verbose output (info/debug logs and hook variables). [tests/snapshots/integration__integration_tests__help__help_root_long.snap:64-65]() |
| `-y, --yes` | Skip approval prompts for project hooks. [tests/snapshots/integration__integration_tests__help__help_root_long.snap:67-68]() |

---

## Command Dispatch Flow

This diagram shows how `wt` translates Natural Language CLI input into Code Entity Space operations:

```mermaid
sequenceDiagram
    participant User
    participant CLI["Cli Parser<br/>(src/cli/mod.rs)"]
    participant Dispatch["Command Dispatcher<br/>(src/main.rs)"]
    participant Repo["Repository<br/>(worktrunk::git::Repository)"]
    participant Exec["Executor<br/>(src/commands/...)"]

    User->>CLI: wt switch feature-auth
    CLI->>CLI: build_command()
    Note over CLI: clap builds Subcommand::Switch
    
    CLI->>Dispatch: match cli.subcommand
    
    Dispatch->>Repo: Repository::open()
    Note over Repo: Loads git config & wt state
    
    Dispatch->>Exec: handle_switch(branch, ...)
    Note over Exec: Triggers hook execution pipeline
    
    Exec-->>User: "Switching to feature-auth..."
```

**Sources:** [src/cli/mod.rs:120-136](), [src/cli/mod.rs:164-174](), [src/llm.rs:75-89]()

---

## Data Flow: LLM Commit Generation

Bridging the user's intent to the LLM integration logic:

```mermaid
graph LR
    UserIntent["User: wt merge"] -- triggers --> MergePipe["Merge Pipeline<br/>(src/commands/merge.rs)"]
    MergePipe -- needs message --> LLMGen["LLM Generator<br/>(src/llm.rs)"]
    
    subgraph "Natural Language Space"
    Prompt["Git Diff +<br/>Commit History"]
    end
    
    subgraph "Code Entity Space"
    Config["CommitGenerationConfig"]
    Detail["CommitDetailValue struct"]
    CmdExec["ShellConfig::get()"]
    end
    
    LLMGen --> Detail
    Detail -- provides context --> Prompt
    Config -- provides template --> LLMGen
    LLMGen -- invokes --> CmdExec
    CmdExec -- returns --> Msg["Generated Message"]
    Msg -- used by --> MergePipe
```

**Sources:** [src/llm.rs:9-12](), [src/llm.rs:31-57](), [src/llm.rs:75-89](), [docs/content/config.md:135-173]()

---

# Page: wt switch

# wt switch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/merge.md](docs/content/merge.md)
- [docs/content/remove.md](docs/content/remove.md)
- [docs/content/switch.md](docs/content/switch.md)
- [skills/worktrunk/reference/merge.md](skills/worktrunk/reference/merge.md)
- [skills/worktrunk/reference/remove.md](skills/worktrunk/reference/remove.md)
- [skills/worktrunk/reference/switch.md](skills/worktrunk/reference/switch.md)
- [src/commands/worktree/switch.rs](src/commands/worktree/switch.rs)
- [tests/integration_tests/switch.rs](tests/integration_tests/switch.rs)
- [tests/snapshots/integration__integration_tests__help__help_md_merge.snap](tests/snapshots/integration__integration_tests__help__help_md_merge.snap)
- [tests/snapshots/integration__integration_tests__help__help_merge_long.snap](tests/snapshots/integration__integration_tests__help__help_merge_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_merge_short.snap](tests/snapshots/integration__integration_tests__help__help_merge_short.snap)
- [tests/snapshots/integration__integration_tests__help__help_remove_long.snap](tests/snapshots/integration__integration_tests__help__help_remove_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_remove_short.snap](tests/snapshots/integration__integration_tests__help__help_remove_short.snap)
- [tests/snapshots/integration__integration_tests__help__help_switch_long.snap](tests/snapshots/integration__integration_tests__help__help_switch_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_switch_short.snap](tests/snapshots/integration__integration_tests__help__help_switch_short.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_create_new.snap](tests/snapshots/integration__integration_tests__switch__switch_create_new.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_execute_creates_file.snap](tests/snapshots/integration__integration_tests__switch__switch_execute_creates_file.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_execute_failure.snap](tests/snapshots/integration__integration_tests__switch__switch_execute_failure.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_existing_internal.snap](tests/snapshots/integration__integration_tests__switch__switch_existing_internal.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_internal_mode.snap](tests/snapshots/integration__integration_tests__switch__switch_internal_mode.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_internal_with_execute.snap](tests/snapshots/integration__integration_tests__switch__switch_internal_with_execute.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_with_base.snap](tests/snapshots/integration__integration_tests__switch__switch_with_base.snap)

</details>



## Purpose and Scope

The `wt switch` command changes the user's working directory to a worktree, creating the worktree if it doesn't exist [src/commands/worktree/switch.rs:1-5](). It is one of worktrunk's core commands and handles:

- **Branch resolution** - Resolves shortcuts (`^`, `-`, `@`, `pr:N`, `mr:N`) and PR URLs to branch names [src/commands/worktree/switch.rs:91-167]().
- **Worktree creation** - Creates new worktrees when needed using computed paths [src/commands/worktree/resolve.rs:35-36]().
- **Hook execution** - Runs multi-stage hooks (pre-switch, pre-start, post-start, post-switch) [docs/content/switch.md:31-41]().
- **Directory changing** - Writes shell directives to change the parent process's directory via the `WORKTRUNK_DIRECTIVE_FILE` protocol [src/output/mod.rs:47-49]().
- **Command execution** - Optionally executes commands after switching via `--execute` [src/commands/worktree/switch.rs:40-41]().

---

## Command Flow Architecture

The following diagram shows the lifecycle of a switch operation, bridging the user intent to the code execution path.

### Lifecycle Diagram: Natural Language to Code Entity Space

```mermaid
graph TB
    User["User runs:<br/>'wt switch feature'"]
    Main["main()<br/>src/main.rs"]
    CmdDispatch["Command Dispatch<br/>src/cli/mod.rs"]
    
    SwitchPipeline["SwitchPipeline::run()<br/>src/commands/worktree/switch.rs"]
    PlanSwitch["plan_switch()<br/>src/commands/worktree/switch.rs"]
    
    ResolveTarget["resolve_target()<br/>src/commands/worktree/switch.rs"]
    ComputePath["compute_worktree_path()<br/>src/commands/worktree/resolve.rs"]
    
    ApproveHooks["approve_hooks()<br/>src/commands/command_approval.rs"]
    ExecuteSwitch["execute_switch()<br/>src/commands/worktree/switch.rs"]
    
    GitWT["git worktree add<br/>src/git/repository/mod.rs"]
    HookExec["execute_hook()<br/>src/commands/hooks.rs"]
    
    HandleOutput["handle_switch_output()<br/>src/output/mod.rs"]
    DirectiveFile["WORKTRUNK_DIRECTIVE_FILE<br/>src/output/mod.rs"]

    User --> Main
    Main --> CmdDispatch
    CmdDispatch --> SwitchPipeline
    SwitchPipeline --> PlanSwitch
    PlanSwitch --> ResolveTarget
    PlanSwitch --> ComputePath
    SwitchPipeline --> ApproveHooks
    SwitchPipeline --> ExecuteSwitch
    ExecuteSwitch --> GitWT
    ExecuteSwitch --> HookExec
    SwitchPipeline --> HandleOutput
    HandleOutput --> DirectiveFile
```
**Sources:** [src/commands/worktree/switch.rs:3-49](), [src/commands/worktree/resolve.rs:35-36](), [src/output/mod.rs:47-49]()

---

## Branch Resolution and Shortcuts

The command resolves branch arguments through `resolve_target()`, which handles special shortcuts and remote references.

| Shortcut | Resolves To | Implementation |
|----------|-------------|----------------|
| `^` | Default branch (main/master) | `Repository::default_branch()` |
| `-` | Previous branch from history | `Repository::get_switch_previous()` |
| `@` | Current branch | `Repository::current_branch()` |
| `pr:{N}` | Pull Request branch | `choose_pr_provider()` [src/commands/worktree/switch.rs:107-167]() |
| `mr:{N}` | Merge Request branch | `GitLabProvider` [src/commands/worktree/switch.rs:113-115]() |

### Remote Reference Resolution Space

```mermaid
graph LR
    Input["pr:123 or mr:42"]
    ChooseProvider["choose_pr_provider()<br/>src/commands/worktree/switch.rs:107"]
    ResolveRemote["resolve_remote_ref()<br/>src/git/remote_ref/mod.rs"]
    
    GitHub["GitHubProvider<br/>src/commands/worktree/switch.rs:63"]
    GitLab["GitLabProvider<br/>src/git/remote_ref/mod.rs"]
    Gitea["GiteaProvider<br/>src/commands/worktree/switch.rs:64"]
    Azure["AzureDevOpsProvider<br/>src/commands/worktree/switch.rs:65"]
    
    Input --> ChooseProvider
    ChooseProvider --> ResolveRemote
    ResolveRemote --> GitHub
    ResolveRemote --> GitLab
    ResolveRemote --> Gitea
    ResolveRemote --> Azure
```
**Sources:** [src/commands/worktree/switch.rs:63-65](), [src/commands/worktree/switch.rs:107-167](), [src/git/remote_ref/mod.rs:19-22]()

---

## Multi-Stage Lifecycle

`wt switch` follows a multi-stage execution pipeline to ensure safety and provide hook points.

1.  **Planning Phase**: Resolves the target branch and computes the worktree path via `SwitchPlan` [src/commands/worktree/types.rs:114-131](). Validates that the path is not occupied [src/commands/worktree/switch.rs:38]().
2.  **Approval Phase**: If hooks are defined, the user is prompted to approve the `ApprovedHookPlan` unless `--yes` is used [src/commands/command_approval.rs:39]().
3.  **Execution Phase**:
    *   **Pre-switch hooks**: Run before any Git operations [docs/content/switch.md:35]().
    *   **Git Operation**: Executes `git worktree add`. For fork PRs, it fetches the ref and configures `pushRemote` [docs/content/switch.md:121-122]().
    *   **Pre-start hooks**: Run after the worktree is created but before the user enters it [docs/content/switch.md:38]().
    *   **Post-start/Post-switch hooks**: Spawned in the background [docs/content/switch.md:39]().
4.  **Finalization**: Writes the directory change directive and optionally executes the `execute_user_command` for `--execute` [src/output/mod.rs:46-49]().

**Sources:** [src/commands/worktree/switch.rs:35-49](), [docs/content/switch.md:31-41](), [src/commands/worktree/types.rs:114-131]()

---

## Path Computation and Mismatches

Worktree paths are computed by `compute_worktree_path()` using the configured template (e.g., `../{{ repo }}.{{ branch | sanitize }}`).

*   **Sanitization**: Slashes in branch names (e.g., `feature/login`) are replaced with dashes (`feature-login`) to create valid directory names [docs/content/switch.md:14-15]().
*   **Mismatches**: If a worktree already exists but its path does not match the current template, `offer_bare_repo_worktree_path_fix` handles potential path issues [src/commands/worktree/switch.rs:35]().

**Sources:** [src/commands/worktree/resolve.rs:35-36](), [docs/content/switch.md:14-15]()

---

## Interactive Picker

When `wt switch` is called without arguments, it launches an interactive TUI selector.

*   **Candidate Sets**: The picker includes local worktrees by default, and can be widened with `--branches`, `--remotes`, and `--prs` [docs/content/switch.md:63-66]().
*   **Keybindings**:
    *   `Enter`: Switch to selected worktree [docs/content/switch.md:80]().
    *   `Alt-c`: Create new worktree named as entered text [docs/content/switch.md:81]().
    *   `Alt-x`: Remove selected worktree/branch [docs/content/switch.md:82]().
*   **Preview Tabs**: Includes diffs (`HEAD±`), logs, and PR details [docs/content/switch.md:98-109]().

**Sources:** [docs/content/switch.md:61-118]()

---

## Shell Integration: The Directive Protocol

To overcome the Unix limitation where a child process cannot change the parent shell's directory, `wt switch` uses directive files [src/output/mod.rs:47-49]().

1.  The shell wrapper sets `WORKTRUNK_DIRECTIVE_FILE` (or specific CD/EXEC variants).
2.  `wt` writes the target path to this file via `handle_switch_output` [src/output/mod.rs:47]().
3.  After `wt` exits, the shell wrapper reads the file and executes `cd`.

```mermaid
sequenceDiagram
    participant Shell as Shell Wrapper
    participant WT as wt binary
    participant Dir as Directive File
    
    Shell->>WT: Run wt switch
    WT->>WT: Resolve path to /path/to/wt
    WT->>Dir: Write "/path/to/wt"
    WT-->>Shell: Exit 0
    Shell->>Dir: Read path
    Shell->>Shell: cd /path/to/wt
```
**Sources:** [src/output/mod.rs:47-49](), [docs/content/switch.md:33-37]()

---

## The Execute Flag

The `-x, --execute <EXECUTE>` flag allows running a command immediately after switching [tests/snapshots/integration__integration_tests__help__help_switch_long.snap:61-62]().

*   **Template Expansion**: The command string supports template variables like `{{ branch }}` and `{{ worktree_path }}` [tests/snapshots/integration__integration_tests__help__help_switch_long.snap:67-68]().
*   **Process Replacement**: The `execute_user_command` replaces the `wt` process with the command after switching, giving it full terminal control [src/output/mod.rs:46]().
*   **Arguments**: Additional arguments for the command are passed after `--` and are POSIX shell-escaped [tests/snapshots/integration__integration_tests__help__help_switch_long.snap:47-50]().

**Sources:** [src/output/mod.rs:46](), [tests/snapshots/integration__integration_tests__help__help_switch_long.snap:61-78]()

---

# Page: wt list

# wt list

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/list.md](docs/content/list.md)
- [docs/static/schema/list-v2.json](docs/static/schema/list-v2.json)
- [plugins/worktrunk/skills/worktrunk/reference/list.md](plugins/worktrunk/skills/worktrunk/reference/list.md)
- [skills/worktrunk/reference/list.md](skills/worktrunk/reference/list.md)
- [src/commands/list/collect/mod.rs](src/commands/list/collect/mod.rs)
- [src/commands/list/columns.rs](src/commands/list/columns.rs)
- [src/commands/list/json_output.rs](src/commands/list/json_output.rs)
- [src/commands/list/layout.rs](src/commands/list/layout.rs)
- [src/commands/list/mod.rs](src/commands/list/mod.rs)
- [src/commands/list/model/item.rs](src/commands/list/model/item.rs)
- [src/commands/list/render.rs](src/commands/list/render.rs)
- [src/md_help.rs](src/md_help.rs)
- [tests/snapshots/integration__integration_tests__help__help_list_long.snap](tests/snapshots/integration__integration_tests__help__help_list_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_list_narrow_80.snap](tests/snapshots/integration__integration_tests__help__help_list_narrow_80.snap)

</details>



## Purpose and Scope

The `wt list` command displays worktrees and branches with their status information, including uncommitted changes, divergence from the default branch, remote tracking status, and optional CI pipeline status. It supports both human-readable table output (with progressive rendering in TTY mode) and JSON output for scripting.

For information about using `wt list` output in shell prompts, see the `statusline` subcommand documentation [src/commands/list/mod.rs:144]().

This page documents the internal architecture. For user-facing documentation, see [docs/content/list.md:1-12]().

---

## Command Flow and Entry Point

```mermaid
graph TB
    CLI["handle_list()<br/>[src/commands/list/mod.rs:146]"]
    
    DETECT_TARGET["RenderTarget::detect()<br/>[src/commands/list/mod.rs:154]"]
    COLLECT["collect()<br/>[src/commands/list/collect/mod.rs:161]"]
    
    subgraph "collect() internals [src/commands/list/collect/mod.rs]"
        BASICS["Fetch basics<br/>git worktree list<br/>git for-each-ref"]
        LAYOUT["calculate_layout_from_basics()<br/>[src/commands/list/layout.rs:797]"]
        SKELETON["Render skeleton table<br/>(branch, path, commit only)"]
        POPULATE["populate_items_parallel()<br/>Spawn rayon tasks per item"]
        UPDATE["Update cells as data arrives<br/>(progressive mode only)"]
        COMPLETE["Render final table + summary"]
    end
    
    FORMAT{format}
    TABLE["Already rendered in collect()"]
    JSON["json_output::to_json_items()<br/>[src/commands/list/json_output.rs:219]"]
    
    CLI --> DETECT_TARGET
    DETECT_TARGET --> COLLECT
    
    COLLECT --> BASICS
    BASICS --> LAYOUT
    LAYOUT --> SKELETON
    SKELETON --> POPULATE
    POPULATE --> UPDATE
    UPDATE --> COMPLETE
    
    COLLECT --> FORMAT
    FORMAT -->|Table| TABLE
    FORMAT -->|Json| JSON
```

**Sources**: [src/commands/list/mod.rs:146-225](), [src/commands/list/collect/mod.rs:161-385]()

The entry point [src/commands/list/mod.rs:146-225]() detects the `RenderTarget` (Table or JSON) [src/commands/list/mod.rs:154](), then calls `collect()`. In table format, `collect()` performs the complete rendering (including progressive updates in TTY mode) and returns `None` when rendering was handled. In JSON format, it returns `ListData` which is then serialized.

---

## Data Model

The core data structures represent the state of worktrees and branches:

| Type | Location | Purpose |
|------|----------|---------|
| `ListItem` | [src/commands/list/model/mod.rs:33]() | Represents one row (worktree or branch) |
| `ItemKind` | [src/commands/list/model/item.rs:131]() | Enum: `Worktree(Box<WorktreeData>)` or `Branch` |
| `WorktreeData` | [src/commands/list/model/item.rs:46]() | Worktree-specific fields (path, is_main, is_current) |
| `StatusSymbols` | [src/commands/list/model/status_symbols.rs:408]() | Parsed git status into display symbols |
| `LayoutConfig` | [src/commands/list/layout.rs:482]() | Final column positions and widths |
| `ColumnLayout` | [src/commands/list/layout.rs:474]() | Individual column metadata |

**Sources**: [src/commands/list/model/item.rs:46-154](), [src/commands/list/layout.rs:474-488]()

```mermaid
classDiagram
    class ListItem {
        +branch: Option~String~
        +head: String
        +kind: ItemKind
        +commit: Option~CommitDetails~
        +counts: Option~AheadBehind~
        +status_symbols: Option~StatusSymbols~
        +upstream: UpstreamStatus
        +pr_status: Option~Option~PrStatus~~
    }
    
    class ItemKind {
        <<enumeration>>
        Worktree(Box~WorktreeData~)
        Branch(BranchScope)
    }
    
    class WorktreeData {
        +path: PathBuf
        +is_main: bool
        +is_current: bool
        +is_previous: bool
        +working_tree_diff: Option~LineDiff~
    }
    
    class StatusSymbols {
        +working_tree: WorkingTreeStatus
        +worktree_state: WorktreeState
        +main_state: MainState
        +remote: UpstreamStatus
        +user_marker: Option~String~
        +render_with_mask(): String
    }
    
    class PositionMask {
        +positions: BTreeSet~usize~
        +FULL: PositionMask
        +from_items(): PositionMask
    }
    
    ListItem --> ItemKind
    ItemKind --> WorktreeData
    ListItem --> StatusSymbols
    StatusSymbols --> PositionMask
```

**Sources**: [src/commands/list/model/item.rs:125-154](), [src/commands/list/model/status_symbols.rs:350-489]()

`ListItem` contains all data for one row. The `kind` field discriminates between worktrees (which have paths and working tree state) and standalone branches. Fields like `counts`, `status_symbols`, `pr_status` are `Option` types because they may not be loaded yet (progressive rendering) or may be skipped based on configuration [src/commands/list/model/mod.rs:33]().

---

## Data Collection Pipeline

The collection pipeline minimizes latency by parallelizing expensive Git operations after a fast "skeleton" phase.

### Sequential Operations (Skeleton Phase)
*   **`git worktree list --porcelain`**: ~5-15ms. Source of worktree paths and HEADs [src/commands/list/mod.rs:12]().
*   **Default branch lookup**: ~1-5ms. Reads cached `worktrunk.default-branch` [src/commands/list/mod.rs:16]().
*   **Sort worktrees**: Orders by current → main → rest by timestamp [src/commands/list/mod.rs:22]().
*   **Branch listing**: Optional `git for-each-ref refs/heads` [src/commands/list/mod.rs:26]().
*   **Layout calculation**: Estimate column widths from identity data [src/commands/list/mod.rs:34]().

### Parallel Operations (Rayon)
Tasks are defined by `TaskKind` [src/commands/list/collect/mod.rs:78]().

| TaskKind | Git Operation | Purpose |
|----------|---------------|---------|
| `WorkingTreeDiff` | `git diff --shortstat HEAD` | HEAD± column data [src/commands/list/columns.rs:148]() |
| `AheadBehind` | `git rev-list --count` | main↕ column data [src/commands/list/columns.rs:149]() |
| `BranchDiff` | `git diff --shortstat <base>...<head>` | main…± column data [src/commands/list/columns.rs:150]() |
| `CiStatus` | `gh`/`glab` API | CI column data [src/commands/list/columns.rs:152]() |
| `UrlStatus` | TCP port check | URL column health [src/commands/list/columns.rs:153]() |
| `SummaryGenerate` | LLM command | Summary column data [src/commands/list/columns.rs:154]() |

**Sources**: [src/commands/list/mod.rs:5-65](), [src/commands/list/collect/mod.rs:78-85](), [src/commands/list/columns.rs:127-163]()

---

## Progressive Rendering Architecture

Progressive rendering displays the table immediately with identity data (branch, path, commit), then updates cells as background git operations complete.

```mermaid
sequenceDiagram
    participant User
    participant collect as collect()
    participant PT as ProgressiveTable
    participant Rayon as Rayon Pool
    participant Term as Terminal
    
    User->>collect: wt list (TTY)
    
    collect->>collect: Fetch basics (50ms)
    collect->>collect: calculate_layout_from_basics()
    
    collect->>PT: new(layout, items)
    PT->>PT: render_skeleton()
    PT->>Term: Write skeleton rows
    Note over Term: Branch, Path, Commit visible<br/>Other columns show "·"
    
    collect->>Rayon: spawn tasks
    
    loop For each completed task
        Rayon->>PT: update_cell(row, column, value)
        PT->>PT: Render new cell value
        PT->>PT: Move cursor to cell position
        PT->>Term: Write ANSI update
    end
    
    Rayon->>collect: All tasks complete
    collect->>PT: finalize()
    PT->>Term: Write summary line
```

**Sources**: [src/commands/list/progressive_table.rs:1-174](), [src/commands/list/collect/mod.rs:469-492]()

### Implementation Details
*   **Placeholders**: Uses `PLACEHOLDER` (`·`) [src/commands/list/render.rs:22]() for pending data. `PLACEHOLDER_BLANK` (` `) is used during the first 200ms to prevent visual flickering for fast operations [src/commands/list/render.rs:24-29]().
*   **ANSI Control**: `ProgressiveTable::update_cell` uses absolute cursor positioning to overwrite specific terminal segments [src/commands/list/progressive_table.rs:116-153]().

---

## Column Layout and Priority System

The allocation system uses a **priority scoring model** to decide which columns to show when terminal width is limited [src/commands/list/layout.rs:50-55]():

`final_priority = base_priority + empty_penalty`

### Priority Tiers
1.  **Tier 1 (Priorities 0-13)**: Columns with actual data.
2.  **Tier 2 (Priorities 13-23)**: Empty columns (assigned an `EMPTY_PENALTY` of +10) [src/commands/list/layout.rs:65-72]().

### Allocation Logic
*   **Gutter**: Priority 0 (always shown) [src/commands/list/layout.rs:59]().
*   **Summary Expansion**: After allocating fixed columns, `Summary` (priority 10) expands up to 70 chars using leftover space, potentially reclaiming space from low-priority columns [src/commands/list/layout.rs:121-131]().
*   **Message**: Priority 13. It is dropped if `Summary` needs the space to reach a minimum readability threshold of 50 chars [src/commands/list/layout.rs:134-139]().

**Sources**: [src/commands/list/layout.rs:50-140](), [src/commands/list/columns.rs:54-60]()

---

## Status Column Architecture

The Status column uses a **unified position-based grid system** for scannability [src/commands/list/layout.rs:5-11]().

| Position | Category | Symbols |
|----------|----------|---------|
| 1 | Working Tree | `+` (staged), `!` (modified), `?` (untracked) [src/commands/list/model/status_symbols.rs:15]() |
| 2 | Worktree State | `⚑` (locked/prunable/mismatch) [src/commands/list/model/status_symbols.rs:20]() |
| 3 | Main State | `↕` (diverged), `↑` (ahead), `↓` (behind) [src/commands/list/model/status_symbols.rs:13]() |
| 4 | Remote State | `⇡` (ahead), `⇣` (behind) [src/commands/list/model/status_symbols.rs:14]() |
| 5 | User Marker | Custom emojis/symbols [src/commands/list/model/status_symbols.rs:16]() |

**Sources**: [src/commands/list/layout.rs:19-25](), [src/commands/list/model/status_symbols.rs:11-26]()

---

## Diff Rendering and Overflow

Diff values (lines or commits) are rendered with `DiffColumnConfig`.

*   **Alignment**: Numbers are right-aligned within their digit width [src/commands/list/render.rs:92]().
*   **Compact Notation**: Values ≥ 100 use compact suffixes (e.g., `6C` for 600, `1K` for 1000) [src/commands/list/render.rs:60-70]().
*   **Emphasis**: Compact notation triggers `bump_emphasis`, which removes `DIMMED` or adds `BOLD` to highlight approximated values [src/commands/list/render.rs:37-44]().
*   **Extreme Values**: Values ≥ 10,000 render as `∞` to avoid false precision [src/commands/list/render.rs:72-74]().

**Sources**: [src/commands/list/render.rs:31-125]()

---

## JSON Output

For scripting, `wt list --format=json` provides a structured representation of the `ListItem` model [src/commands/list/json_output.rs:3-7]().

*   **`JsonItem`**: The root object containing identity, commit info, and concept-grouped status [src/commands/list/json_output.rs:31-126]().
*   **Concept Groups**: `working_tree` (changes), `main` (divergence), `remote` (upstream), and `ci` (pipeline status) [src/commands/list/json_output.rs:10-16]().
*   **Schema**: A JSON schema is generated and exported for integration [src/commands/list/mod.rs:158-159]().

**Sources**: [src/commands/list/json_output.rs:31-212](), [src/commands/list/mod.rs:158-160]()

---

# Page: wt merge

# wt merge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/merge.md](docs/content/merge.md)
- [docs/content/remove.md](docs/content/remove.md)
- [docs/content/switch.md](docs/content/switch.md)
- [skills/worktrunk/reference/merge.md](skills/worktrunk/reference/merge.md)
- [skills/worktrunk/reference/remove.md](skills/worktrunk/reference/remove.md)
- [skills/worktrunk/reference/switch.md](skills/worktrunk/reference/switch.md)
- [src/commands/worktree/push.rs](src/commands/worktree/push.rs)
- [tests/common/mod.rs](tests/common/mod.rs)
- [tests/integration_tests/list.rs](tests/integration_tests/list.rs)
- [tests/integration_tests/merge.rs](tests/integration_tests/merge.rs)
- [tests/integration_tests/push.rs](tests/integration_tests/push.rs)
- [tests/integration_tests/shell_wrapper.rs](tests/integration_tests/shell_wrapper.rs)
- [tests/snapshots/integration__integration_tests__help__help_md_merge.snap](tests/snapshots/integration__integration_tests__help__help_md_merge.snap)
- [tests/snapshots/integration__integration_tests__help__help_merge_long.snap](tests/snapshots/integration__integration_tests__help__help_merge_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_merge_short.snap](tests/snapshots/integration__integration_tests__help__help_merge_short.snap)
- [tests/snapshots/integration__integration_tests__help__help_remove_long.snap](tests/snapshots/integration__integration_tests__help__help_remove_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_remove_short.snap](tests/snapshots/integration__integration_tests__help__help_remove_short.snap)
- [tests/snapshots/integration__integration_tests__help__help_switch_long.snap](tests/snapshots/integration__integration_tests__help__help_switch_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_switch_short.snap](tests/snapshots/integration__integration_tests__help__help_switch_short.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_auto_commit_and_squash.snap](tests/snapshots/integration__integration_tests__merge__merge_auto_commit_and_squash.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_auto_commit_deterministic.snap](tests/snapshots/integration__integration_tests__merge__merge_auto_commit_deterministic.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_auto_commit_with_llm.snap](tests/snapshots/integration__integration_tests__merge__merge_auto_commit_with_llm.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_dirty_working_tree.snap](tests/snapshots/integration__integration_tests__merge__merge_dirty_working_tree.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_fast_forward.snap](tests/snapshots/integration__integration_tests__merge__merge_fast_forward.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_no_commits_with_changes.snap](tests/snapshots/integration__integration_tests__merge__merge_no_commits_with_changes.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_pre_commit_command_success.snap](tests/snapshots/integration__integration_tests__merge__merge_pre_commit_command_success.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_squash_deterministic.snap](tests/snapshots/integration__integration_tests__merge__merge_squash_deterministic.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_squash_single_commit.snap](tests/snapshots/integration__integration_tests__merge__merge_squash_single_commit.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_squash_with_llm.snap](tests/snapshots/integration__integration_tests__merge__merge_squash_with_llm.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_squash_with_working_tree_creates_backup.snap](tests/snapshots/integration__integration_tests__merge__merge_squash_with_working_tree_creates_backup.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_with_untracked_files.snap](tests/snapshots/integration__integration_tests__merge__merge_with_untracked_files.snap)

</details>



## Purpose and Scope

The `wt merge` command integrates a feature branch into a target branch (typically the default branch) through a multi-stage pipeline: **commit → squash → rebase → push → remove**. Unlike `git merge`, which is often run from the destination branch, `wt merge` is run from the feature worktree—mirroring the "Merge" button experience in GitHub or GitLab [docs/content/merge.md:12-14]().

This page covers the merge pipeline architecture, the configuration hierarchy, and the specialized hook integration system. For details on granular operations, see [wt step](@/step.md). For worktree removal mechanics, see [wt remove](@/remove.md).

---

## Command Structure

### CLI Signature

```bash
wt merge [OPTIONS] [TARGET_BRANCH]
```

### Options and Flags

Sources: [tests/snapshots/integration__integration_tests__help__help_merge_long.snap:41-72](), [docs/content/merge.md:109-128]()

| Flag | Type | Purpose | Config Key |
|------|------|---------|------------|
| `TARGET` | argument | Target branch to merge into (default: `^` default branch) | N/A |
| `--commit` / `--no-commit` | bool | Commit dirty changes before merge | `merge.commit` |
| `--squash` / `--no-squash` | bool | Squash commits into one | `merge.squash` |
| `--rebase` / `--no-rebase` | bool | Rebase onto target before push | `merge.rebase` |
| `--remove` / `--no-remove` | bool | Remove worktree after successful merge | `merge.remove` |
| `--hooks` / `--no-hooks` | bool | Run hooks (pre-merge, post-merge, etc.) | `merge.verify` |
| `--stage` | mode | Stage mode for commit (`all`/`tracked`/`none`) | `commit.stage` |
| `--no-ff` | bool | Create a merge commit instead of fast-forwarding | N/A |
| `--yes` | N/A | Skip approval prompts for project hooks | N/A |

### Configuration Hierarchy

Sources: [docs/content/merge.md:67-80](), [tests/snapshots/integration__integration_tests__help__help_merge_long.snap:149-160]()

The effective behavior is resolved by merging CLI overrides with the configuration hierarchy.

```
CLI flags (e.g., --no-squash)
    ↓
Project config (.config/wt.toml → [merge] section)
    ↓
Global config (~/.config/worktrunk/config.toml → [merge] section)
    ↓
Built-in defaults: commit=true, squash=true, rebase=true, remove=true, verify=true
```

---

## Pipeline Architecture

### Multi-Stage Execution Flow

Sources: [docs/content/merge.md:67-78](), [tests/snapshots/integration__integration_tests__help__help_merge_long.snap:149-160]()

The pipeline ensures that the target branch only advances if all validation steps pass.

```mermaid
graph TB
    Start["wt merge invoked"]
    Parse["Resolve target & flags"]
    
    subgraph "Approval Phase"
        Plan["HookPlanBuilder gathers hooks"]
        Gate["Approval prompt (unless --yes)"]
    end
    
    subgraph "Preparation"
        Commit["Commit/Squash step"]
        Rebase["Rebase onto target"]
    end
    
    subgraph "Integration"
        PreMerge["Run Pre-Merge Hooks"]
        Push["Push to target (Fast-forward)"]
    end
    
    subgraph "Cleanup"
        Remove{"remove=true?"}
        DoRemove["Trash worktree & delete branch"]
        PostMerge["Run Post-Merge Hooks"]
    end
    
    Start --> Parse --> Plan --> Gate
    Gate -->|Approved| Commit
    Commit --> Rebase
    Rebase --> PreMerge
    PreMerge --> Push
    Push --> Remove
    Remove -->|Yes| DoRemove --> PostMerge
    Remove -->|No| PostMerge
    PostMerge --> End["Success"]

    style Gate fill:#fff3cd
    style PreMerge fill:#ffe66d
    style Push fill:#d4edda
    style DoRemove fill:#f8d7da
```

### Commit and Squash Interaction

Sources: [docs/content/merge.md:69-70](), [tests/snapshots/integration__integration_tests__help__help_merge_long.snap:151-152]()

The commit phase behavior depends on whether squashing is enabled.

| Scenario | Logic Path | Result |
|----------|------------|--------|
| **Dirty + Squash** | Squash Step | Uncommitted changes are swept into the squash commit. A backup is created in `refs/wt-backup/`. |
| **Dirty + No Squash** | Commit Step | Dirty changes are committed according to the `--stage` mode before proceeding. |
| **Clean + Squash** | Squash Step | Existing commits ahead of target are folded into a single new commit. |

### Integration Safety

Sources: [tests/integration_tests/push.rs:69-98](), [docs/content/remove.md:42-49]()

Before the push lands on the target branch, `worktrunk` performs safety checks. If the target branch is checked out in another worktree (e.g., the primary worktree), `worktrunk` detects if uncommitted changes in that worktree overlap with the files being pushed [tests/integration_tests/push.rs:69-86](). If no overlap exists, the push proceeds, carrying uncommitted changes in the target worktree forward [tests/integration_tests/push.rs:105-128]().

---

## Hook Integration

### Unified Approval Gate

Sources: [docs/content/merge.md:72-76](), [tests/snapshots/integration__integration_tests__help__help_merge_long.snap:154-157]()

To prevent mid-pipeline failures from leaving the repository in an inconsistent state, `wt merge` resolves all hooks (Pre-Commit, Pre-Merge, Pre-Remove, etc.) before any destructive operations begin. This creates a single approval point for the user.

### Hook Execution Points

Sources: [docs/content/merge.md:67-78](), [tests/snapshots/integration__integration_tests__help__help_merge_long.snap:149-160]()

| Hook Type | Timing | Context |
|-----------|--------|---------|
| `pre-commit` | Before committing dirty changes | Feature Worktree |
| `pre-merge` | After rebase, before push | Feature Worktree |
| `pre-remove` | Just before worktree deletion | Feature Worktree |
| `post-remove`| After worktree deletion | Destination Worktree (Background) |
| `post-merge` | After successful integration | Destination Worktree (Background) |

### Template Variables in Merge

Sources: [docs/content/merge.md:73](), [tests/snapshots/integration__integration_tests__help__help_switch_long.snap:68-70]()

During the merge pipeline, hooks receive specific context via template variables:
- `{{ branch }}`: The feature branch being merged.
- `{{ target }}`: The target branch (e.g., `main`).
- `{{ worktree_path }}`: The path of the worktree where the hook is executing.

---

## State and Removal Logic

### Eligibility for Removal

Sources: [docs/content/merge.md:75](), [docs/content/remove.md:57-58]()

Worktree removal is a core part of the "clean up as you go" philosophy, but it is automatically suppressed in specific safety scenarios:

1.  **Primary Worktree Protection**: If the merge is initiated from the primary worktree (the main repo root), the worktree is never removed [docs/content/merge.md:75]().
2.  **Target Collision**: If the current branch is already the target branch, removal is skipped [docs/content/merge.md:75]().
3.  **Manual Override**: Using `--no-remove` or setting `merge.remove = false` in config.

### Integration Detection

Sources: [docs/content/remove.md:42-49](), [tests/integration_tests/merge.rs:194-205]()

Before removing the worktree and branch, `worktrunk` performs a safety check to ensure the branch is fully integrated into the target. It uses a 6-level cascade of checks, ranging from simple SHA comparisons to patch-id matching [docs/content/remove.md:42-49](). If the branch contains unique commits not present in the target (e.g., if `--no-commit` was used and rebase was skipped), the removal may be refused or the branch may be retained [tests/integration_tests/merge.rs:194-205]().

---

## Data Flow: Code Entity Space

The following diagram maps the logical merge steps to the internal system components.

```mermaid
graph LR
    subgraph "CLI Command"
        CMD["wt merge"]
    end

    subgraph "Pipeline Steps"
        Commit["wt step commit"]
        Squash["wt step squash"]
        Rebase["wt step rebase"]
        Push["wt step push"]
        Remove["wt remove"]
    end

    subgraph "Safety & State"
        Integration["Integration Detection Cascade"]
        Overlap["Target Overlap Check"]
        Hooks["Hook Execution Engine"]
    end

    CMD --> Hooks
    Hooks --> Commit
    Commit --> Squash
    Squash --> Rebase
    Rebase --> Integration
    Integration --> Push
    Push --> Overlap
    Overlap --> Remove
```

Sources: [docs/content/merge.md:65-80](), [docs/content/remove.md:42-49](), [tests/integration_tests/push.rs:69-86]()

---

## Technical Implementation Details

### Background Removal Mechanics

Sources: [docs/content/remove.md:72-77](), [tests/integration_tests/merge.rs:37-38]()

When a merge completes and removal is triggered:
1.  **Atomic Rename**: The worktree directory is instantly renamed into `.git/wt/trash/` [docs/content/remove.md:74]().
2.  **Metadata Pruning**: Git's internal worktree metadata is cleaned up.
3.  **Detached Cleanup**: A background process is spawned to perform the `rm -rf` on the trash directory, allowing the `wt merge` command to return to the user immediately [docs/content/remove.md:74]().
4.  **Sweeping**: Subsequent `wt remove` or `wt merge` calls sweep the trash directory for entries older than 24 hours [docs/content/remove.md:76]().

### Integration Detection Cascade

Sources: [docs/content/remove.md:42-49]()

Worktrunk checks six conditions (in order of increasing computational cost) to determine if a branch is "merged":
1.  **Same commit**: Branch HEAD equals target HEAD.
2.  **Ancestor**: Branch is in target's history.
3.  **No added changes**: Three-dot diff is empty.
4.  **Trees match**: Tree SHAs are identical.
5.  **Merge adds nothing**: A simulated merge produces the target tree.
6.  **Patch-id match**: The branch's diff matches a single squash-merge commit on target.

Sources: [docs/content/merge.md:1-130](), [docs/content/remove.md:1-150](), [tests/integration_tests/merge.rs:1-205](), [tests/integration_tests/push.rs:1-161]()

---

# Page: wt remove

# wt remove

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/merge.rs](src/commands/merge.rs)
- [src/commands/mod.rs](src/commands/mod.rs)
- [src/commands/repository_ext.rs](src/commands/repository_ext.rs)
- [src/main.rs](src/main.rs)
- [src/output/handlers.rs](src/output/handlers.rs)
- [tests/integration_tests/remove.rs](tests/integration_tests/remove.rs)
- [tests/snapshots/integration__integration_tests__remove__remove_branch_matching_tree_content.snap](tests/snapshots/integration__integration_tests__remove__remove_branch_matching_tree_content.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_branch_no_worktree_path_occupied.snap](tests/snapshots/integration__integration_tests__remove__remove_branch_no_worktree_path_occupied.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_branch_not_fully_merged.snap](tests/snapshots/integration__integration_tests__remove__remove_branch_not_fully_merged.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_branch_only_force_delete.snap](tests/snapshots/integration__integration_tests__remove__remove_branch_only_force_delete.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_branch_only_merged.snap](tests/snapshots/integration__integration_tests__remove__remove_branch_only_merged.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_branch_only_unmerged.snap](tests/snapshots/integration__integration_tests__remove__remove_branch_only_unmerged.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_by_name_dirty_target.snap](tests/snapshots/integration__integration_tests__remove__remove_by_name_dirty_target.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_by_name_from_main.snap](tests/snapshots/integration__integration_tests__remove__remove_by_name_from_main.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_by_name_from_other_worktree.snap](tests/snapshots/integration__integration_tests__remove__remove_by_name_from_other_worktree.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_current_by_name.snap](tests/snapshots/integration__integration_tests__remove__remove_current_by_name.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_detached_worktree_in_multi.snap](tests/snapshots/integration__integration_tests__remove__remove_detached_worktree_in_multi.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_from_worktree.snap](tests/snapshots/integration__integration_tests__remove__remove_from_worktree.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_internal_mode.snap](tests/snapshots/integration__integration_tests__remove__remove_internal_mode.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_multiple_including_current.snap](tests/snapshots/integration__integration_tests__remove__remove_multiple_including_current.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_multiple_worktrees.snap](tests/snapshots/integration__integration_tests__remove__remove_multiple_worktrees.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_no_delete_branch.snap](tests/snapshots/integration__integration_tests__remove__remove_no_delete_branch.snap)
- [tests/snapshots/integration__integration_tests__remove__remove_squash_merged_then_main_advanced.snap](tests/snapshots/integration__integration_tests__remove__remove_squash_merged_then_main_advanced.snap)

</details>



## Purpose and Scope

The `wt remove` command removes worktrees and their branches with multi-tier safety checks. It supports removing the current worktree (returning to the main worktree), removing specific branches by name, or removing worktrees by path. Removal operations default to background execution for the current worktree to ensure a smooth shell experience during directory transitions.

For worktree creation, see [wt switch](3.1). For the merge workflow that includes automatic cleanup, see [wt merge](3.3).

---

## Command Dispatch Flow

The removal process begins with target resolution and safety validation before handing off to the output system for execution.

### Removal System Architecture

```mermaid
graph TB
    CLI["CLI Parser<br/>(Cli::Remove)"]
    HandleRemove["handle_remove_command()<br/>commands/remove.rs"]
    PrepareRemoval["prepare_worktree_removal()<br/>repository_ext.rs"]
    ResolveTarget["Resolve target:<br/>RemoveTarget enum"]
    CheckUncommitted["ensure_clean()"]
    ComputeIntegration["Compute IntegrationReason<br/>(5-tier check)"]
    RemovalPlan["RemovalPlan enum"]
    HandleOutput["handle_remove_output()<br/>output/handlers.rs"]
    ExecuteHooks["execute_planned_hook()"]
    RemoveWorktree["execute_instant_removal_or_fallback()"]
    DeleteBranch["execute_branch_deletion()"]
    
    CLI --> HandleRemove
    HandleRemove --> ResolveTarget
    ResolveTarget --> PrepareRemoval
    PrepareRemoval --> CheckUncommitted
    PrepareRemoval --> ComputeIntegration
    PrepareRemoval --> RemovalPlan
    HandleRemove --> HandleOutput
    HandleOutput --> ExecuteHooks
    ExecuteHooks --> RemoveWorktree
    RemoveWorktree --> DeleteBranch
```

**Execution Flow**
1. **Resolution**: `resolve_remove_targets` [src/commands/remove.rs:136-174]() determines the `RemoveTarget` [src/commands/repository_ext.rs:15-29]().
2. **Preparation**: `prepare_worktree_removal` [src/commands/repository_ext.rs:111-234]() fetches worktree metadata and checks if the branch is integrated.
3. **Safety Check**: Unless `--force` is used, `ensure_clean` [src/git/mod.rs:1145-1175]() blocks removal if there are uncommitted changes.
4. **Planning**: An `ApprovedHookPlan` [src/commands/hook_plan.rs:111-125]() is built for `pre-remove` and `post-remove` hooks.
5. **Output Execution**: `handle_remove_output` [src/output/handlers.rs:356-465]() coordinates hook execution and the final deletion of files and git metadata.

**Sources:** [src/commands/remove.rs:24-102](), [src/commands/repository_ext.rs:111-234](), [src/output/handlers.rs:356-465]()

---

## Five-Tier Integration Detection

Branch deletion safety is determined by checking if the branch's content has been integrated into the default branch. The system performs checks in order of computational cost, stopping at the first match.

| Tier | Check | Code Entity | Meaning |
|------|-------|-------------|---------|
| 1 | `SameCommit` | `IntegrationReason::SameCommit` | HEAD SHAs match exactly. |
| 2 | `Ancestor` | `IntegrationReason::Ancestor` | Branch is in the target's history (fast-forward). |
| 3 | `NoAddedChanges` | `IntegrationReason::NoAddedChanges` | Three-dot diff (`target...branch`) is empty. |
| 4 | `TreesMatch` | `IntegrationReason::TreesMatch` | Tree SHAs match (squash-merge or rebase). |
| 5 | `MergeAddsNothing` | `IntegrationReason::MergeAddsNothing` | Simulated merge produces a tree identical to target. |

**Sources:** [src/git/mod.rs:45-265]()

---

## Background vs Foreground Execution

`wt remove` defaults to background removal for the current worktree to avoid blocking the shell.

### Background Removal Strategy
The `spawn_background_removal` [src/output/handlers.rs:162-234]() function performs a multi-stage cleanup:
1. **Stop FSMonitor**: `stop_fsmonitor_daemon` [src/git/mod.rs:1190]() is called to release file locks.
2. **Instant Rename**: The worktree is moved into `<git-common-dir>/wt/trash/` via `stage_worktree_removal` [src/git/mod.rs:1190]().
3. **Prune**: Git metadata is removed immediately so the branch is no longer "checked out."
4. **Detached Cleanup**: A background process spawned via `spawn_detached` [src/commands/process.rs:117-142]() runs `rm -rf` on the trash directory.

### Foreground Cleanup
When running in the foreground (e.g., via `--foreground` or for non-current worktrees), `cleanup_staged_with_progress` [src/output/handlers.rs:61-71]() uses a TTY spinner to show deletion progress via `remove_dir_with_progress` [src/worktrunk/remove_dir.rs:13-35]().

**Sources:** [src/output/handlers.rs:61-234](), [src/git/mod.rs:1190]()

---

## Branch Deletion Modes

The `BranchDeletionMode` enum [src/git/mod.rs:1190]() controls the logic used in `execute_branch_deletion` [src/output/handlers.rs:500-539]().

```mermaid
graph LR
    Flags["CLI Flags"]
    NoDelete["--no-delete-branch"]
    ForceD["-D / --force-delete"]
    Neither["(default)"]
    
    Keep["BranchDeletionMode::Keep"]
    Force["BranchDeletionMode::ForceDelete"]
    Safe["BranchDeletionMode::SafeDelete"]
    
    Flags --> NoDelete
    Flags --> ForceD
    Flags --> Neither
    
    NoDelete --> Keep
    ForceD --> Force
    Neither --> Safe
```

- **SafeDelete**: Only deletes if `IntegrationReason` is found.
- **ForceDelete**: Deletes regardless of merge status (uses `git branch -D`).
- **Keep**: Removes the worktree but leaves the branch ref intact.

**Sources:** [src/git/mod.rs:1190](), [src/output/handlers.rs:500-539]()

---

## Hook Lifecycle

Removal is integrated into the worktrunk hook system, supporting both project-level and user-level automation.

| Hook Type | Execution Timing | Context |
|-----------|------------------|---------|
| `pre-remove` | Before worktree files are moved to trash. | Runs in the worktree being removed. |
| `post-remove` | After git metadata is pruned. | Runs in the destination worktree (usually main). |
| `post-switch` | After returning to the main worktree. | Runs in the destination worktree. |

Hooks are executed via `execute_planned_hook` [src/commands/hook_plan.rs:335-364](), ensuring that the commands run are exactly those approved by the user at the start of the command.

**Sources:** [src/commands/worktree/hooks.rs:1-40](), [src/output/handlers.rs:467-498]()

---

## Data Structure: RemovalPlan

The `RemovalPlan` [src/commands/worktree/mod.rs:101]() encapsulates the outcome of the preparation phase, allowing the output handler to execute the plan without further git queries.

```rust
pub enum RemovalPlan {
    Worktree {
        main_path: PathBuf,
        worktree_path: PathBuf,
        changed_directory: bool,
        branch_name: Option<String>,
        deletion_mode: BranchDeletionMode,
        target_branch: Option<String>,
        integration_reason: Option<IntegrationReason>,
        force_worktree: bool,
        retained_reason: Option<RetainedReason>,
    },
    BranchOnly {
        branch_name: String,
        deletion_mode: BranchDeletionMode,
        integration_reason: Option<IntegrationReason>,
        prune_entry: Option<PathBuf>,
    },
}
```

**Sources:** [src/commands/worktree/mod.rs:101](), [src/commands/repository_ext.rs:111-234]()

---

## Error Handling and Safety

`wt remove` implements specific protections to prevent repository corruption or accidental data loss:

1. **Locked Worktrees**: `prepare_worktree_removal` [src/commands/repository_ext.rs:163-172]() detects `GitError::WorktreeLocked` and displays the lock reason.
2. **Main Worktree Protection**: The system prevents removing the primary worktree (the one containing the `.git` directory or the default branch worktree) [src/commands/repository_ext.rs:188-195]().
3. **Stale Metadata**: If a worktree directory is missing but git metadata remains, `wt remove` triggers `prune_worktrees` [src/commands/repository_ext.rs:158-162]() automatically via `BranchOnly` plan with `prune_entry`.
4. **CWD Removed Hint**: If the current directory is removed, `cwd_removed_hint` [src/git/mod.rs:1181-1190]() provides advice on how to recover the shell session.
5. **Reap Processes**: The `--reap` flag [src/cli.rs:453]() allows terminating background processes (like language servers) holding locks on the worktree before removal [tests/integration_tests/remove.rs:55-131]().

**Sources:** [src/commands/repository_ext.rs:111-234](), [src/git/mod.rs:1181-1190](), [tests/integration_tests/remove.rs:55-131]()

---

# Page: wt step

# wt step

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/step.md](docs/content/step.md)
- [plugins/worktrunk/skills/worktrunk/reference/step.md](plugins/worktrunk/skills/worktrunk/reference/step.md)
- [skills/worktrunk/reference/step.md](skills/worktrunk/reference/step.md)
- [src/cli/step.rs](src/cli/step.rs)
- [src/commands/for_each.rs](src/commands/for_each.rs)
- [src/commands/relocate.rs](src/commands/relocate.rs)
- [src/commands/step/commit.rs](src/commands/step/commit.rs)
- [src/commands/step/copy_ignored.rs](src/commands/step/copy_ignored.rs)
- [src/commands/step/promote.rs](src/commands/step/promote.rs)
- [src/commands/step/rebase.rs](src/commands/step/rebase.rs)
- [src/commands/step/relocate.rs](src/commands/step/relocate.rs)
- [src/commands/step/shared.rs](src/commands/step/shared.rs)
- [src/commands/step/squash.rs](src/commands/step/squash.rs)
- [src/copy.rs](src/copy.rs)
- [src/progress.rs](src/progress.rs)
- [tests/integration_tests/for_each.rs](tests/integration_tests/for_each.rs)
- [tests/integration_tests/step_copy_ignored.rs](tests/integration_tests/step_copy_ignored.rs)
- [tests/integration_tests/step_relocate.rs](tests/integration_tests/step_relocate.rs)
- [tests/snapshots/integration__integration_tests__config_show__plugins_claude_install_command_fails.snap](tests/snapshots/integration__integration_tests__config_show__plugins_claude_install_command_fails.snap)
- [tests/snapshots/integration__integration_tests__config_show__plugins_claude_install_second_step_fails.snap](tests/snapshots/integration__integration_tests__config_show__plugins_claude_install_second_step_fails.snap)
- [tests/snapshots/integration__integration_tests__config_show__plugins_claude_uninstall_command_fails.snap](tests/snapshots/integration__integration_tests__config_show__plugins_claude_uninstall_command_fails.snap)
- [tests/snapshots/integration__integration_tests__for_each__for_each_spawn_fails.snap](tests/snapshots/integration__integration_tests__for_each__for_each_spawn_fails.snap)
- [tests/snapshots/integration__integration_tests__help__help_step_long.snap](tests/snapshots/integration__integration_tests__help__help_step_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_step_short.snap](tests/snapshots/integration__integration_tests__help__help_step_short.snap)
- [tests/snapshots/integration__integration_tests__step_relocate__relocate_blocked_occupant_skips_chain.snap](tests/snapshots/integration__integration_tests__step_relocate__relocate_blocked_occupant_skips_chain.snap)
- [tests/snapshots/integration__integration_tests__step_relocate__relocate_blocked_occupant_skips_dependent.snap](tests/snapshots/integration__integration_tests__step_relocate__relocate_blocked_occupant_skips_dependent.snap)

</details>



## Purpose and Scope

The `wt step` command provides atomic operations for worktree lifecycle management. These operations are the building blocks of [wt merge](@/merge.md), exposed as standalone commands for manual workflows, testing, and CI integration. Each step command performs a single, well-defined operation on the current worktree: staging and committing changes, squashing commits, rebasing onto a target branch, pushing to a target branch, or utilities like copying gitignored files, relocating worktrees, and running commands across all worktrees. [docs/content/step.md:1-12](), [src/cli/step.rs:61-69]()

This document covers the command dispatch system, individual operation semantics, hook integration patterns, and the relationship between step commands and the merge pipeline.

---

## Command Architecture

### Overall Structure

```mermaid
graph TB
    subgraph "CLI Layer"
        StepCmd["StepCommand enum<br/>src/cli/step.rs"]
    end
    
    subgraph "Dispatch Layer"
        Main["main.rs:476-546<br/>Commands::Step match"]
    end
    
    subgraph "Operation Handlers"
        Commit["step_commit()<br/>src/commands/step/commit.rs"]
        Squash["step_squash()<br/>src/commands/step/squash.rs"]
        Rebase["step_rebase()<br/>src/commands/step/rebase.rs"]
        Push["step_push()<br/>src/commands/worktree.rs"]
        Diff["step_diff()<br/>src/commands/step/diff.rs"]
        CopyIgnored["step_copy_ignored()<br/>src/commands/step/copy_ignored.rs"]
        ForEach["step_for_each()<br/>src/commands/for_each.rs"]
        Relocate["step_relocate()<br/>src/commands/step/relocate.rs"]
    end
    
    subgraph "Support Systems"
        Hooks["Hook Execution<br/>src/commands/hooks.rs"]
        LLM["LLM Integration<br/>src/llm.rs"]
        CopyPool["COPY_POOL (4 threads)<br/>src/copy.rs"]
        RelocExec["RelocationExecutor<br/>src/commands/relocate.rs"]
    end
    
    StepCmd -->|clap parsing| Main
    
    Main -->|"StepCommand::Commit"| Commit
    Main -->|"StepCommand::Squash"| Squash
    Main -->|"StepCommand::Rebase"| Rebase
    Main -->|"StepCommand::Push"| Push
    Main -->|"StepCommand::Diff"| Diff
    Main -->|"StepCommand::CopyIgnored"| CopyIgnored
    Main -->|"StepCommand::ForEach"| ForEach
    Main -->|"StepCommand::Relocate"| Relocate
    
    Commit --> Hooks
    Commit --> LLM
    Squash --> Hooks
    Squash --> LLM
    
    CopyIgnored --> CopyPool
    Relocate --> RelocExec
```

**Sources**: [src/main.rs:476-546](), [src/cli/step.rs:69-280](), [src/copy.rs:33-40](), [src/commands/relocate.rs:108-124]()

### Relationship to wt merge Pipeline

The `wt merge` command orchestrates multiple step operations in sequence. [docs/content/step.md:46-46](). Independently calling steps allows for manual review between operations. [docs/content/step.md:24-27]()

---

## Command Dispatch

The CLI dispatch for step commands occurs in `src/main.rs`. [src/main.rs:476-546](). It maps `StepCommand` variants to their respective handler functions, often wrapping them in hook approval logic. [src/main.rs:489-528]()

### Squash Dispatch Pattern

The squash command demonstrates the "Approve at the Gate" pattern where hooks are approved before the destructive `git reset` occurs. [src/main.rs:489-528]()

```mermaid
sequenceDiagram
    participant User
    participant Main as main.rs
    participant Approval as approve_hooks()
    participant Squash as step_squash()
    
    User->>Main: wt step squash
    
    Main->>Main: Check --show-prompt flag
    alt show prompt only
        Main->>Squash: step_show_squash_prompt()
    else normal execution
        Main->>Approval: Collect pre-commit hooks
        Approval->>User: Show commands, prompt
        User->>Approval: Approve or decline
        
        alt approved
            Main->>Squash: step_squash(verify=true)
        else declined
            Main->>Main: Output "squashing without hooks"
            Main->>Squash: step_squash(verify=false)
        end
    end
```

**Sources**: [src/main.rs:489-528](), [src/commands/command_approval.rs:12-40]()

---

## Individual Operations

### wt step commit

Stages changes and commits with an LLM-generated message. [docs/content/step.md:95-99]()

*   **Stage Mode**: Controlled by `--stage`. `all` (default) stages everything, `tracked` stages only modified tracked files (like `git add -u`), and `none` commits only what is already staged. [src/cli/step.rs:12-14](), [docs/content/step.md:107-112]()
*   **Dry Run**: The `--dry-run` flag renders the prompt and generates the message but skips the actual commit. [src/cli/step.rs:16-18](), [docs/content/step.md:122-128]()

### wt step relocate

Moves worktrees to their expected paths based on the `worktree-path` template. [src/commands/relocate.rs:3-5]()

*   **RelocationExecutor**: Handles the dependency graph to resolve move order, including cycle detection. [src/commands/relocate.rs:108-124]()
*   **Cycle Breaking**: Uses temporary relocations to break cycles (e.g., A needs to move to B's path, while B needs to move to A's path). [src/commands/relocate.rs:79-84]()
*   **Validation**: Skips locked worktrees, worktrees with uncommitted changes (unless `--commit` is used), or worktrees with unmerged conflicts. [src/commands/relocate.rs:67-71](), [tests/integration_tests/step_relocate.rs:89-114]()

### wt step copy-ignored

Copies gitignored files between worktrees using reflink (COW) when possible. [src/copy.rs:1-5]()

*   **Parallelism**: Uses a dedicated `COPY_POOL` capped at 4 threads to avoid saturating the CPU. [src/copy.rs:33-40]()
*   **Filtering**: If `.worktreeinclude` exists, it filters the `git ls-files --ignored` list by these patterns. [tests/integration_tests/step_copy_ignored.rs:140-159](). Otherwise, it copies all gitignored files. [tests/integration_tests/step_copy_ignored.rs:91-116]()
*   **Reflink**: Uses `reflink_copy::reflink_or_copy` for efficient cloning on supported filesystems (APFS, btrfs, XFS). [src/copy.rs:3-5](), [src/copy.rs:125-145]()

### wt step for-each

Runs a command sequentially in each worktree. [src/commands/for_each.rs:43-45]()

*   **Direct Exec**: Executes commands directly (no implicit shell) to preserve argv boundaries. [src/commands/for_each.rs:3-6](), [tests/integration_tests/for_each.rs:113-145]()
*   **Template Expansion**: Arguments are expanded using the same template engine as hooks, making variables like `{{ branch }}` available. [src/commands/for_each.rs:84-89](), [tests/integration_tests/for_each.rs:61-68]()
*   **Interruption**: If a child process is killed by a signal (e.g., Ctrl-C), the loop aborts immediately. [src/commands/for_each.rs:66-67](), [src/commands/for_each.rs:153-164]()

---

## Implementation Details

### Copying Logic (`src/copy.rs`)

The directory copying used by `copy-ignored` is implemented as a parallelized walk:
1.  **Thread Pool**: A dedicated `rayon::ThreadPool` with 4 threads is used to avoid CPU saturation. [src/copy.rs:35-40]()
2.  **Reflink Support**: The `copy_leaf` function attempts `reflink_or_copy`, which utilizes copy-on-write clones if supported by the OS/filesystem. [src/copy.rs:42-49](), [src/copy.rs:125-145]()
3.  **Progress Tracking**: Uses the `Progress` struct to feed a TTY spinner and accumulate byte/file totals. [src/copy.rs:15-19](), [src/progress.rs:109-118]()

### Relocation Pipeline (`src/commands/relocate.rs`)

The relocation process follows a strict multi-stage pipeline:
1.  **Gather**: `gather_candidates()` finds worktrees where `current_path != expected_path`. [src/commands/relocate.rs:14-20](), [src/commands/relocate.rs:140-147]()
2.  **Validate**: `validate_candidates()` checks for locks, dirty states, and blocked target paths. [src/commands/relocate.rs:16-17]()
3.  **Execute**: `RelocationExecutor` performs moves in topological order to handle path dependencies. [src/commands/relocate.rs:18-20](), [src/commands/relocate.rs:108-124]()

**Sources**: [src/main.rs:476-546](), [src/cli/step.rs:1-150](), [src/commands/for_each.rs:1-164](), [src/copy.rs:1-150](), [src/commands/relocate.rs:1-134](), [src/progress.rs:1-120]()

---

# Page: wt config

# wt config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/wt.example.toml](dev/wt.example.toml)
- [src/cli/config.rs](src/cli/config.rs)
- [src/commands/config/create.rs](src/commands/config/create.rs)
- [src/commands/config/mod.rs](src/commands/config/mod.rs)
- [src/commands/config/opencode.rs](src/commands/config/opencode.rs)
- [src/commands/config/plugins.rs](src/commands/config/plugins.rs)
- [src/commands/config/show.rs](src/commands/config/show.rs)
- [src/commands/config/state.rs](src/commands/config/state.rs)
- [src/commands/config/update.rs](src/commands/config/update.rs)
- [src/commands/process.rs](src/commands/process.rs)
- [src/config/deprecation.rs](src/config/deprecation.rs)
- [src/config/expansion.rs](src/config/expansion.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/config/project.rs](src/config/project.rs)
- [src/path.rs](src/path.rs)
- [tests/integration_tests/config_init.rs](tests/integration_tests/config_init.rs)
- [tests/integration_tests/config_show.rs](tests/integration_tests/config_show.rs)
- [tests/integration_tests/config_state.rs](tests/integration_tests/config_state.rs)
- [tests/integration_tests/output_system_guard.rs](tests/integration_tests/output_system_guard.rs)
- [tests/snapshots/integration__integration_tests__config_show__config_show_full_command_not_found.snap](tests/snapshots/integration__integration_tests__config_show__config_show_full_command_not_found.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_full_not_configured.snap](tests/snapshots/integration__integration_tests__config_show__config_show_full_not_configured.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_github_remote.snap](tests/snapshots/integration__integration_tests__config_show__config_show_github_remote.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_gitlab_remote.snap](tests/snapshots/integration__integration_tests__config_show__config_show_gitlab_remote.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_no_project_config.snap](tests/snapshots/integration__integration_tests__config_show__config_show_no_project_config.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_outside_git_repo.snap](tests/snapshots/integration__integration_tests__config_show__config_show_outside_git_repo.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_partial_shell_config_shows_hint.snap](tests/snapshots/integration__integration_tests__config_show__config_show_partial_shell_config_shows_hint.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_warns_unknown_project_keys.snap](tests/snapshots/integration__integration_tests__config_show__config_show_warns_unknown_project_keys.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_warns_unknown_user_keys.snap](tests/snapshots/integration__integration_tests__config_show__config_show_warns_unknown_user_keys.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_with_project_config.snap](tests/snapshots/integration__integration_tests__config_show__config_show_with_project_config.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_zsh_compinit_correct_order.snap](tests/snapshots/integration__integration_tests__config_show__config_show_zsh_compinit_correct_order.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_zsh_compinit_warning.snap](tests/snapshots/integration__integration_tests__config_show__config_show_zsh_compinit_warning.snap)
- [tests/snapshots/integration__integration_tests__config_show__opencode_install_uses_xdg_config_home.snap](tests/snapshots/integration__integration_tests__config_show__opencode_install_uses_xdg_config_home.snap)
- [tests/snapshots/integration__integration_tests__config_state__state_get_comprehensive.snap](tests/snapshots/integration__integration_tests__config_state__state_get_comprehensive.snap)
- [tests/snapshots/integration__integration_tests__config_state__state_get_with_ci_entries.snap](tests/snapshots/integration__integration_tests__config_state__state_get_with_ci_entries.snap)

</details>



`wt config` manages configuration files, shell integration, and diagnostics. It handles creating and viewing configuration files, setting up shell wrappers that enable directory changes, and verifying system state through diagnostics.

---

## Configuration File System

Worktrunk uses a three-tier configuration model. Settings are merged in order, with later sources overriding earlier ones.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "1. System Configuration"
        SYS_PATH["/etc/xdg/worktrunk/config.toml"]
        SYS_CONTENT["Organization-wide defaults"]
    end
    
    subgraph "2. User Configuration"
        USER_PATH["~/.config/worktrunk/config.toml"]
        USER_CONTENT["Personal preferences<br/>• worktree-path template<br/>• LLM settings<br/>• User hooks"]
    end
    
    subgraph "3. Project Configuration"
        PROJECT_PATH[".config/wt.toml"]
        PROJECT_CONTENT["Shared automation<br/>• Project hooks<br/>• CI settings<br/>• Dev server URLs"]
    end
    
    subgraph "Loading Logic"
        LOAD["UserConfig::load() / Repository::load_project_config()"]
        MERGE["Deep merge (System + User)<br/>+ Project context"]
    end
    
    SYS_PATH --> SYS_CONTENT
    USER_PATH --> USER_CONTENT
    PROJECT_PATH --> PROJECT_CONTENT
    
    SYS_CONTENT --> LOAD
    USER_CONTENT --> LOAD
    PROJECT_CONTENT --> LOAD
    LOAD --> MERGE
```

**Sources:** [src/config/mod.rs:1-15](), [src/config/user.rs:1-50](), [src/config/project.rs:178-183](), [src/commands/config/show.rs:101-112]()

### Configuration Files

| File | Type | Purpose |
|:---|:---|:---|
| `~/.config/worktrunk/config.toml` | **User** | Personal preferences (paths, LLM, global hooks). [src/config/mod.rs:7-7]() |
| `.config/wt.toml` | **Project** | Lifecycle hooks and project-specific automation. [src/config/mod.rs:8-8]() |
| `~/.config/worktrunk/approvals.toml` | **State** | Database of approved project commands. [src/config/approvals.rs:1-15]() |

### User Configuration (`UserConfig`)
User config defines how worktrees are named and how the CLI behaves globally.

**Key Settings:**
- `worktree-path`: A Jinja2 template for directory naming (e.g., `"../{{ repo }}.{{ branch | sanitize }}"`). [src/config/user.rs:113-114]()
- `[commit.generation]`: Configuration for AI-generated commit messages. [src/config/user.rs:132-136]()
- `[hooks]`: Global hooks that run in every repository. [src/config/hooks.rs:1-25]()

### Project Configuration (`ProjectConfig`)
Project config is checked into the repository. It defines the automation pipeline for the specific codebase.

**Key Sections:**
- `pre-start` / `post-start`: Commands run when switching into a worktree. [src/config/hooks.rs:102-125]()
- `[list]`: Project-specific display settings, like dev server URLs. [src/config/project.rs:26-38]()
- `[forge]`: CI/CD platform and hostname configuration. [src/config/project.rs:108-126]()

**Sources:** [src/config/mod.rs:55-81](), [src/config/user.rs:110-168](), [src/config/project.rs:178-190]()

---

## Creating and Updating Config

### wt config create
Creates a new configuration file with all available options documented as comments. It uses the `wt.example.toml` template for project configs.

```bash
# Create user config
wt config create

# Create project config in current repo
wt config create --project
```
**Sources:** [src/commands/config/create.rs:1-30](), [dev/wt.example.toml:1-61]()

### wt config update
Detects and fixes deprecations in existing config files. It migrates old keys and moves approvals to the dedicated `approvals.toml` file.

```bash
# Show proposed migrations
wt config update --print

# Apply migrations to files
wt config update
```
**Sources:** [src/config/deprecation.rs:1-30](), [src/config/deprecation.rs:141-157]()

---

## Shell Integration

Shell integration is required for `wt switch` to change the parent shell's directory. It uses a **Directive Passing Protocol**.

### Directive Passing Protocol

```mermaid
sequenceDiagram
    participant Shell as Shell Wrapper (wt function)
    participant Binary as wt Binary
    participant FS as Directive File (Temp)
    
    Shell->>FS: Create temp file
    Shell->>Binary: WORKTRUNK_DIRECTIVE_FILE=/tmp/wt.dir wt switch feature
    Note over Binary: Logic executes...
    Binary->>FS: Write "cd /path/to/worktree"
    Binary-->>Shell: Exit 0
    Shell->>FS: Read & Execute (source/eval)
    Shell->>FS: Delete temp file
```

**Sources:** [src/path.rs:139-145](), [src/cli/config.rs:28-54]()

### Installation and Setup
Worktrunk automates the setup for Bash, Zsh, Fish, and PowerShell.

| Command | Action |
|:---|:---|
| `wt config shell init <shell>` | Generates the wrapper code for `eval` or `source`. [src/cli/config.rs:28-55]() |
| `wt config shell install` | Scans shell configs and appends the integration line. [src/cli/config.rs:70-88]() |
| `wt config shell uninstall` | Removes the integration lines from shell profiles. [src/cli/config.rs:107-132]() |

**Lazy Completion System:** To prevent slow shell startup, completions are loaded on-demand by registering a trigger that calls the binary only when the user first hits `TAB`. [src/cli/config.rs:157-167]()

---

## Diagnostics and Verification

### wt config show
Provides a comprehensive view of the configuration state and environment.

```bash
# Basic view
wt config show

# Full diagnostic (includes network checks for CI and LLM)
wt config show --full
```

**What it verifies:**
1. **Config Paths:** Displays locations and existence of system, user, and project files. [src/commands/config/show.rs:101-163]()
2. **Syntax Validation:** Checks for unknown keys or misplaced sections using `warn_unknown_fields`. [src/config/deprecation.rs:159-163]()
3. **Shell Status:** Verifies if the `wt` function is active in the current shell. [src/commands/config/show.rs:58-58]()
4. **Tool Integration:** Checks for AI providers (Claude, Codex, Gemini) and Forge CLIs. [src/commands/config/show.rs:60-82]()

**Sources:** [src/commands/config/show.rs:36-98](), [tests/integration_tests/config_show.rs:11-55]()

---

## State Management (`wt config state`)

While `wt config` handles static files, the `state` subcommand manages transient data stored in git config (`worktrunk.*`) and the `.git/wt/` directory.

| State Key | Purpose |
|:---|:---|
| `default-branch` | Manages the cached primary branch (main/master). [src/commands/config/state.rs:53-56]() |
| `cache` | Manages regenerable caches (CI status, summaries, git results). [src/commands/config/state.rs:24-36]() |
| `logs` | Manages background hook logs at `.git/wt/logs/`. [src/commands/process.rs:32-38]() |

**Log Layout Invariant:**
Inside `wt_logs_dir()`, top-level files are shared logs, and top-level directories are per-branch hook-output subtrees. [src/commands/config/state.rs:61-70]()

**Sources:** [src/commands/config/state.rs:1-50](), [src/commands/process.rs:39-56](), [tests/integration_tests/config_state.rs:127-135]()

---

## Implementation Details

### Template Expansion
Worktrunk uses **MiniJinja** for template rendering. Templates are expanded with different `ShellEscapeMode` settings depending on the target (e.g., `Posix` for hooks, `Literal` for paths). [src/config/expansion.rs:1-13]()

**Available Variables:**
- **Repo Context:** `repo`, `repo_path`, `default_branch`, `remote`. [src/config/expansion.rs:50-59]()
- **Active Context:** `branch`, `worktree_path`, `commit`. [src/config/expansion.rs:40-47]()
- **Alias Context:** `args` (positional CLI arguments). [src/config/expansion.rs:82-89]()

**Sources:** [src/config/expansion.rs:122-182](), [src/config/deprecation.rs:159-164]()

### Command Execution Principle
All external commands are routed through `shell_exec::Cmd`. This ensures consistent tracing, real-time output streaming, and correct signal handling across platforms. [src/commands/config/show.rs:21-21]()

**Sources:** [src/commands/process.rs:182-200](), [src/config/expansion.rs:29-33]()

---

# Page: wt hook

# wt hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/hook.rs](src/cli/hook.rs)
- [src/commands/command_approval.rs](src/commands/command_approval.rs)
- [src/commands/config/approvals.rs](src/commands/config/approvals.rs)
- [src/config/approvals.rs](src/config/approvals.rs)
- [tests/integration_tests/approval_save.rs](tests/integration_tests/approval_save.rs)
- [tests/integration_tests/approvals.rs](tests/integration_tests/approvals.rs)
- [tests/integration_tests/hook_show.rs](tests/integration_tests/hook_show.rs)
- [tests/snapshots/integration__integration_tests__approval_ui__approval_fails_in_non_tty.snap](tests/snapshots/integration__integration_tests__approval_ui__approval_fails_in_non_tty.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__approval_mixed_approved_unapproved.snap](tests/snapshots/integration__integration_tests__approval_ui__approval_mixed_approved_unapproved.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__approval_multiple_commands.snap](tests/snapshots/integration__integration_tests__approval_ui__approval_multiple_commands.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__approval_named_commands.snap](tests/snapshots/integration__integration_tests__approval_ui__approval_named_commands.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__approval_single_command.snap](tests/snapshots/integration__integration_tests__approval_ui__approval_single_command.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__decline_approval_skips_only_unapproved.snap](tests/snapshots/integration__integration_tests__approval_ui__decline_approval_skips_only_unapproved.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__run_hook_post_merge_requires_approval.snap](tests/snapshots/integration__integration_tests__approval_ui__run_hook_post_merge_requires_approval.snap)
- [tests/snapshots/integration__integration_tests__approval_ui__run_hook_pre_merge_requires_approval.snap](tests/snapshots/integration__integration_tests__approval_ui__run_hook_pre_merge_requires_approval.snap)
- [tests/snapshots/integration__integration_tests__approvals__add_approvals_all_none_approved.snap](tests/snapshots/integration__integration_tests__approvals__add_approvals_all_none_approved.snap)
- [tests/snapshots/integration__integration_tests__hook_show__hook_show_empty_command_lists.snap](tests/snapshots/integration__integration_tests__hook_show__hook_show_empty_command_lists.snap)

</details>



**Purpose**: `wt hook` provides manual execution of lifecycle hooks, inspection of hook definitions, and management of hook approvals. Hooks are shell commands that run automatically during `wt switch`, `wt merge`, and `wt remove` operations, or can be invoked on-demand for testing and debugging.

**Scope**: This page documents the `wt hook` command interface and its subcommands. For conceptual understanding of hook types and when they run automatically, see [Hooks and Lifecycle](2.2). For internal hook execution implementation, see [Hook Execution Pipeline](4.3). For configuration of hooks, see [wt config](3.6).

## Hook Command Structure

The `wt hook` command provides subcommands for viewing configured hooks, plus a dynamic routing mechanism for executing specific hook types.

```mermaid
graph TB
    HookCmd["wt hook (HookCommand)"]
    
    HookCmd --> Show["Show (show)<br/>List configured hooks"]
    HookCmd --> Run["Run (external_subcommand)<br/>wt hook <type> [args...]"]
    HookCmd --> RunPipeline["RunPipeline (run-pipeline)<br/>Internal: stdin pipe"]
    HookCmd --> Approvals["Approvals (ApprovalsCommand)<br/>Deprecated: use wt config approvals"]
    
    subgraph "Lifecycle Hook Execution"
        Run --> Parse["HookOptions::parse"]
        Parse --> Filter["name_filters (positionals)"]
        Parse --> SmartRoute["Smart Routing (--KEY=VALUE)"]
        Parse --> YesFlag["--yes / -y"]
    end
    
    Show --> ShowExpanded["--expanded flag"]
    Show --> ShowFormat["--format (text/json)"]
```

**Sources**: [src/cli/hook.rs:89-127](), [src/cli/hook.rs:1-38]()

## Hook Types

Each hook type corresponds to a specific point in the worktree lifecycle. Note that `pre-create` and `post-create` are hidden aliases for `pre-start` and `post-start` respectively.

| Hook Type | Canonical Name | Approval Scope | Execution Context |
|-----------|----------------|----------------|-------------------|
| `pre-switch` | `pre-switch` | Project | Blocking |
| `post-switch`| `post-switch`| Project | Background |
| `pre-start`  | `pre-start`  | Project | Blocking |
| `post-start` | `post-start` | Project | Background |
| `pre-commit` | `pre-commit` | Project | Blocking |
| `post-commit`| `post-commit`| Project | Background |
| `pre-merge`  | `pre-merge`  | Project | Blocking |
| `post-merge` | `post-merge` | Project | Blocking |
| `pre-remove` | `pre-remove` | Project | Blocking |
| `post-remove`| `post-remove`| Project | Background |

**Sources**: [src/cli/hook.rs:55-66](), [src/cli/hook.rs:72-82]()

## Hook Configuration and Execution

Hooks are defined in project config (`.config/wt.toml`) or user config (`~/.config/worktrunk/config.toml`).

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserCfg["User Configuration"]
        ProjCfg["Project Configuration"]
        ApprovalState["Approval State"]
    end

    subgraph "Code Entity Space"
        Approvals["Approvals struct (approvals.toml)"]
        ApproveBatch["approve_command_batch()"]
        HookOptions["HookOptions struct"]
        HookType["HookType enum"]
    end

    UserCfg --> HookOptions
    ProjCfg --> HookOptions
    ApprovalState --> Approvals
    HookOptions --> HookType
    HookType --> ApproveBatch
    Approvals --> ApproveBatch
```

**Manual Execution**: When invoked via `wt hook <type>`, `HookOptions::parse` handles arguments using a "smart-routing" model: `--KEY=VALUE` binds to `{{ KEY }}` if the template references it, otherwise it is forwarded to `{{ args }}`.

**Sources**: [src/cli/hook.rs:3-22](), [src/cli/hook.rs:129-145]()

## Approval System Architecture

Worktrunk employs an **"Approve at the Gate"** pattern. Commands that run hooks must approve all project-defined commands upfront before any execution begins. This eliminates the need for interactive prompts deep within the execution layers.

### The Approval Flow
1. **Load**: `Approvals::load()` reads from `~/.config/worktrunk/approvals.toml` with a silent fallback to `config.toml`. [src/config/approvals.rs:106-123]()
2. **Filter**: `approve_command_batch` filters out commands already approved for the current `project_id`. [src/commands/command_approval.rs:56-66]()
3. **Prompt**: If unapproved commands exist and the session is interactive, a batch prompt is shown. [src/commands/command_approval.rs:141-177]()
4. **Persist**: Upon approval, new command templates are saved to `approvals.toml`. [src/commands/command_approval.rs:81-100]()

### Approval Persistence File
Approved commands are stored separately from the main configuration to allow portable `config.toml` management without machine-local trust state.

```toml
[projects."github.com/user/repo"]
approved-commands = [
    "npm install",
    "cargo build",
]
```
**Sources**: [src/config/approvals.rs:1-21](), [src/commands/command_approval.rs:5-18]()

## Hook Subcommands

### wt hook show
Lists user and project hooks.
- **Approval Indicators**: Project hooks show a `❓` symbol if they require approval. [src/cli/hook.rs:92-93]()
- **Filtering**: Can be filtered by type (e.g., `wt hook show pre-merge`). [src/cli/hook.rs:95-96]()
- **Expansion**: The `--expanded` flag resolves templates using current variables. [src/cli/hook.rs:98-100]()
- **JSON Output**: Supports `--format=json` for automation. [src/cli/hook.rs:102-106]()

### wt hook <type>
Manually triggers a hook lifecycle.
- **Positionals**: Used as name filters (e.g., `wt hook pre-merge test` runs only the `test` command within the `pre-merge` hook). [src/cli/hook.rs:27-28]()
- **Literal Forwarding**: Use `--` to forward all following arguments directly to `{{ args }}`. [src/cli/hook.rs:28-29]()
- **Approval Bypass**: The `-y` / `--yes` flag grants one-time consent for the invocation without saving to the approvals file. [src/commands/command_approval.rs:42-45]()
- **Foreground Override**: The `--foreground` flag forces `post-*` background hooks to run in the current shell for debugging. [src/cli/hook.rs:137-139]()

**Sources**: [src/cli/hook.rs:129-145](), [src/commands/command_approval.rs:49-103](), [tests/integration_tests/hook_show.rs:180-233]()

## Technical Implementation Details

### Batch Approval Helper
`approve_command_batch` is the primary entry point for managing security consent. It ensures that users see the raw command **templates** (what gets saved) rather than expanded values, so they know exactly what they are trusting long-term.

**Key Parameters**:
- `commands`: List of `ApprovableCommand` objects.
- `project_id`: The unique identifier for the repository (usually a remote URL or path).
- `yes`: Boolean flag to bypass interactive prompts.

**Sources**: [src/commands/command_approval.rs:49-55](), [src/commands/command_approval.rs:38-40]()

### Approval Storage Logic
The `Approvals` struct manages the `BTreeMap<String, ApprovedProject>` mapping. It uses atomic writes to ensure the `approvals.toml` file is never corrupted during concurrent operations.

**Sources**: [src/config/approvals.rs:34-39](), [src/config/approvals.rs:171-190]()

---

# Page: Internal Architecture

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

# Page: Command Dispatch System

# Command Dispatch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/config.example.toml](dev/config.example.toml)
- [docs/content/config.md](docs/content/config.md)
- [docs/content/hook.md](docs/content/hook.md)
- [plugins/worktrunk/skills/worktrunk/reference/config.md](plugins/worktrunk/skills/worktrunk/reference/config.md)
- [skills/worktrunk/reference/config.md](skills/worktrunk/reference/config.md)
- [skills/worktrunk/reference/hook.md](skills/worktrunk/reference/hook.md)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/commands/context.rs](src/commands/context.rs)
- [src/commands/merge.rs](src/commands/merge.rs)
- [src/commands/mod.rs](src/commands/mod.rs)
- [src/commands/repository_ext.rs](src/commands/repository_ext.rs)
- [src/llm.rs](src/llm.rs)
- [src/main.rs](src/main.rs)
- [src/output/handlers.rs](src/output/handlers.rs)
- [tests/integration_tests/remove.rs](tests/integration_tests/remove.rs)
- [tests/snapshots/integration__integration_tests__help__help_config_create.snap](tests/snapshots/integration__integration_tests__help__help_config_create.snap)
- [tests/snapshots/integration__integration_tests__help__help_config_long.snap](tests/snapshots/integration__integration_tests__help__help_config_long.snap)

</details>



The command dispatch system is the entry point for all `wt` commands. It handles argument parsing using the `clap` crate, intercepts help requests to provide enhanced formatting with markdown rendering and pager support, and routes parsed commands to their respective handlers. It also implements a sophisticated "plan→approve→execute" pattern for commands involving project hooks to ensure security and consistency.

## Architecture Overview

The dispatch process follows a multi-stage pipeline from raw arguments to execution.

### Entry Point Flow
```mermaid
graph TB
    ARGV["Command-line arguments"]
    ENV_CHECK["completion::maybe_handle_env_completion()"]
    HELP_CHECK["maybe_handle_help_with_pager()"]
    CLAP_PARSE["cli::build_command().try_get_matches()"]
    CLI_STRUCT["Cli::from_arg_matches()"]
    DISPATCH["match cli.command"]
    HANDLERS["Command handlers<br/>(handle_switch, handle_list, etc.)"]
    
    ARGV --> ENV_CHECK
    ENV_CHECK -->|"COMPLETE env var"| COMP_GEN["Generate completions<br/>Exit 0"]
    ENV_CHECK -->|"Not set"| HELP_CHECK
    HELP_CHECK -->|"--help/--help-md/--help-page"| HELP_RENDER["Render & display help<br/>Exit 0"]
    HELP_CHECK -->|"Normal args"| CLAP_PARSE
    CLAP_PARSE -->|"Parse error"| ENHANCE["enhance_and_exit_error()"]
    CLAP_PARSE -->|"Success"| CLI_STRUCT
    CLI_STRUCT --> DISPATCH
    DISPATCH --> HANDLERS
    
    ENHANCE -->|"Add hints"| EXIT["Exit with error code"]
```
**Sources:** [src/main.rs:620-713](), [src/main.rs:73-93]()

### Plan→Approve→Execute Pattern
For complex operations like `wt merge` or `wt switch`, the system separates command logic into three distinct phases to handle project hooks safely.

```mermaid
sequenceDiagram
    participant CLI as cli::Commands
    participant Handler as handle_merge / handle_switch_command
    participant Planner as HookPlanBuilder
    participant User as Terminal UI
    participant Exec as execute_planned_hook

    CLI->>Handler: Dispatch with parsed args
    Handler->>Planner: new(project_config, user_config, pid)
    Handler->>Planner: add(anchor_path, hook_types)
    Planner-->>Handler: HookPlan (Frozen commands)
    Handler->>User: approve(project_id, yes_flag)
    User-->>Handler: ApprovedHookPlan
    Note over Handler: Perform Git mutation<br/>(e.g. git worktree add)
    Handler->>Exec: execute_planned_hook(ApprovedHookPlan)
```
**Sources:** [src/commands/merge.rs:98-150](), [src/commands/hook_plan.rs:1-20](), [src/output/handlers.rs:14-15]()

## Main Entrypoint Flow

The `main()` function in `src/main.rs` orchestrates the dispatch sequence:

### Phase 1: Pre-Parsing Interception
Before `clap` processes arguments, the system checks for environment-based triggers.
*   **Completion:** `completion::maybe_handle_env_completion()` checks for the `COMPLETE` env var to generate shell completions dynamically [src/main.rs:624-631]().
*   **Help:** `maybe_handle_help_with_pager()` intercepts `--help` to provide a custom pager experience. This is handled before full `clap` parsing to allow for dynamic help generation for aliases and hooks [src/main.rs:633-640]().

### Phase 2: Argument Parsing
The `build_command()` function in `src/cli/mod.rs` constructs the `clap::Command` tree. It applies custom styles via `help_styles()` [src/cli/mod.rs:54-87]() and recursively applies a standard `HELP_TEMPLATE` to all subcommands [src/cli/mod.rs:164-174]().

If parsing fails, `enhance_and_exit_error` is called. It checks if an unknown subcommand might be a misplaced nested command (e.g., `wt squash` instead of `wt step squash`) via `suggest_nested_subcommand` and provides a tip [src/main.rs:73-105](), [src/cli/mod.rs:144-162]().

### Phase 3: Global Configuration
Global flags are processed before command-specific logic:
*   **Working Directory:** `-C <path>` sets the base path via `set_base_path` [src/main.rs:645-647]().
*   **Config Path:** `--config <path>` overrides the user config location via `set_config_path` [src/main.rs:649-651]().
*   **Verbosity:** `-v` or `-vv` configures the logger and hook output levels via `logging::setup` [src/main.rs:661-706]().

### Phase 4: Command Dispatch
The `match cli.command` statement in `src/main.rs` routes to specific handlers [src/main.rs:716-1335]().

| Command | Primary Handler | Key Logic |
| :--- | :--- | :--- |
| `switch` | `handle_switch_command` | Branch resolution, worktree creation, hook planning [src/main.rs:721-744]() |
| `merge` | `handle_merge` | Rebase/Squash pipeline, LLM message generation [src/main.rs:1044-1065](), [src/commands/merge.rs:152-185]() |
| `list` | `handle_list` | Progressive table rendering [src/main.rs:967-987]() |
| `remove` | `handle_remove_command` | Planning removal, background directory cleanup, branch deletion [src/main.rs:1078-1113]() |

## Command Routing and Types

### Cli and Commands Enums
The CLI structure is defined using `clap`'s derive macros. The `Cli` struct holds global options, while the `Commands` enum defines the subcommands [src/cli/mod.rs:18-20]().

```rust
#[derive(Parser)]
pub struct Cli {
    #[arg(short = 'C', global = true)]
    pub directory: Option<PathBuf>,
    
    #[command(subcommand)]
    pub command: Option<Commands>,
}
```

### Nested Subcommands
Several commands act as "parent" commands for granular operations:
*   **`wt step`**: Granular git operations like `commit`, `squash`, `rebase`, `prune` [src/cli/step.rs:1-40]().
*   **`wt hook`**: Manual hook execution, viewing hook definitions, and managing approvals [src/cli/hook.rs:1-35]().
*   **`wt config`**: Configuration management, shell integration setup, and state/cache inspection [src/cli/config.rs:1-120]().

**Sources:** [src/cli/mod.rs:1-15](), [src/main.rs:716-1335]()

## The Plan→Approve→Execute Pattern

To prevent Time-of-Check to Time-of-Use (TOCTOU) vulnerabilities where a `git rebase` might change the `.config/wt.toml` file between the time a user approves a hook and the time it executes, `worktrunk` uses a "frozen" plan.

1.  **Planning:** `HookPlanBuilder` reads the configuration from the repository and collects all commands for the requested `HookType`. It binds these to an "anchor" path (the worktree where they will run) [src/commands/merge.rs:139-149]().
2.  **Approval:** The `ApprovedHookPlan` is generated by calling `.approve()` on the builder. Project-defined commands require explicit approval unless `--yes` is passed [src/commands/merge.rs:149]().
3.  **Execution:** The plan is executed via `execute_planned_hook`. The executor uses the frozen command strings from the plan rather than re-reading the config file at execution time [src/output/handlers.rs:14-15](), [src/commands/merge.rs:17-23]().

**Sources:** [src/commands/merge.rs:98-150](), [src/commands/hook_plan.rs:1-20]()

## Help and Diagnostic System

### Enhanced Help
`worktrunk` uses a custom help system that renders markdown content found in `clap`'s `after_long_help` blocks.
*   **Pager:** Help is piped into a pager via `help_pager::run` if the output is a TTY [src/main.rs:21]().
*   **Markdown Rendering:** Headers and code blocks are styled to match the worktrunk theme via `help_styles()` [src/cli/mod.rs:54-87]().

### Error Handling and Suggestions
When a command fails or a subcommand is not recognized, the system provides enhanced feedback:
*   **Nested Suggestions:** If a user types `wt squash`, `suggest_nested_subcommand` finds `wt step squash` [src/cli/mod.rs:144-162]().
*   **Did You Mean:** `did_you_mean` uses Jaro–Winkler similarity to suggest corrections for typos based on visible subcommands and aliases [src/commands/mod.rs:96-117]().
*   **Clap Error Enhancement:** `print_enhanced_clap_error` injects these custom tips into standard `clap` error output [src/main.rs:73-93]().

**Sources:** [src/main.rs:73-114](), [src/commands/mod.rs:96-167](), [src/cli/mod.rs:144-162]()

---

# Page: Repository Abstraction Layer

# Repository Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/list/collect/tasks.rs](src/commands/list/collect/tasks.rs)
- [src/config/test.rs](src/config/test.rs)
- [src/git/diff.rs](src/git/diff.rs)
- [src/git/error.rs](src/git/error.rs)
- [src/git/mod.rs](src/git/mod.rs)
- [src/git/parse.rs](src/git/parse.rs)
- [src/git/remote_ref/github.rs](src/git/remote_ref/github.rs)
- [src/git/remote_ref/gitlab.rs](src/git/remote_ref/gitlab.rs)
- [src/git/remote_ref/mod.rs](src/git/remote_ref/mod.rs)
- [src/git/repository/config.rs](src/git/repository/config.rs)
- [src/git/repository/diff.rs](src/git/repository/diff.rs)
- [src/git/repository/integration.rs](src/git/repository/integration.rs)
- [src/git/repository/mod.rs](src/git/repository/mod.rs)
- [src/git/repository/remotes.rs](src/git/repository/remotes.rs)
- [src/git/repository/sha_cache.rs](src/git/repository/sha_cache.rs)
- [src/git/repository/tests.rs](src/git/repository/tests.rs)
- [src/git/repository/working_tree.rs](src/git/repository/working_tree.rs)
- [src/git/test.rs](src/git/test.rs)
- [src/git/url.rs](src/git/url.rs)
- [tests/integration_tests/doc_templates.rs](tests/integration_tests/doc_templates.rs)
- [tests/integration_tests/git_error_display.rs](tests/integration_tests/git_error_display.rs)
- [tests/integration_tests/repository.rs](tests/integration_tests/repository.rs)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_mr_fork_project_fetch_error.snap](tests/snapshots/integration__integration_tests__switch__switch_mr_fork_project_fetch_error.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_mr_fork_project_invalid_json.snap](tests/snapshots/integration__integration_tests__switch__switch_mr_fork_project_invalid_json.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_mr_fork_target_project_fetch_error.snap](tests/snapshots/integration__integration_tests__switch__switch_mr_fork_target_project_fetch_error.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_pr_fork_gh_default.snap](tests/snapshots/integration__integration_tests__switch__switch_pr_fork_gh_default.snap)

</details>



The Repository Abstraction Layer provides a high-level interface for git operations, encapsulating command execution, path management, and intelligent caching. It serves as the primary bridge between Worktrunk's command logic and the underlying git binary.

---

## Purpose and Design

The `Repository` struct wraps a filesystem path and provides methods for git operations. Rather than calling `git` commands directly throughout the codebase, all git interactions flow through this abstraction, which provides:

1.  **Consistent command execution** - All git commands are logged and traced via `shell_exec`. [src/git/repository/mod.rs:1085-1104]()
2.  **Two-layer caching** - Expensive queries (remote URLs, config, worktree inventory) are cached either per-instance or process-wide. [src/git/repository/mod.rs:19-46]()
3.  **Path context** - Each `Repository` instance carries its working directory, ensuring commands run in the correct worktree. [src/git/repository/mod.rs:1085-1104]()
4.  **Logical Abstractions** - Provides `WorkingTree` and `Branch` handles for scoped operations. [src/git/repository/mod.rs:3-5]()

**Sources:** [src/git/repository/mod.rs:1-83](), [src/git/repository/working_tree.rs:145-166]()

---

## Core Architecture

```mermaid
graph TB
    subgraph "Creation & Discovery"
        Current["Repository::current()"]
        At["Repository::at(path)"]
        Prewarm["Repository::prewarm()"]
    end
    
    subgraph "Repository Struct"
        RepoPath["path: PathBuf"]
        Cache["cache: Arc<RepoCache>"]
    end
    
    subgraph "Handles"
        WT["WorkingTree"]
        BR["Branch"]
    end

    subgraph "RepoCache (Per-Instance)"
        AllConfig["all_config: OnceCell<RwLock<ConfigMap>>"]
        WTList["worktree_list: OnceCell<Vec<WorktreeInfo>>"]
        Remotes["effective_remote_urls: DashMap<String, Option<String>>"]
    end

    subgraph "Process-Wide Statics (LazyLock DashMap)"
        GCDC["GIT_COMMON_DIR_CACHE"]
        WTRC["WORKTREE_ROOTS"]
        GDC["GIT_DIRS"]
        CBC["CURRENT_BRANCHES"]
    end
    
    Current --> RepoPath
    At --> RepoPath
    RepoPath --> Repository
    Cache --> Repository
    
    Repository -- "current_worktree()" --> WT
    Repository -- "branch(name)" --> BR
    
    WT -- "uses" --> RepoPath
    WT -- "queries" --> GCDC
    WT -- "queries" --> WTRC
    
    Repository -- "config_value()" --> AllConfig
    Repository -- "list_worktrees()" --> WTList
    
    Prewarm -- "populates" --> GCDC
    Prewarm -- "populates" --> CBC
```

**Diagram: Repository structure and cache layers**

**Sources:** [src/git/repository/mod.rs:25-46](), [src/git/repository/mod.rs:77-80](), [src/git/repository/working_tree.rs:145-166]()

---

## Caching Strategy

Worktrunk employs a sophisticated caching strategy to minimize git subprocess forks, which is critical for performance in commands like `wt list`.

### Two Layers of Scope

1.  **RepoCache (Instance Scope):** Attached to a `Repository` instance via `Arc`. It caches values that are stable for a command but might vary between different repositories (e.g., config, worktree inventory). [src/git/repository/mod.rs:26-27]()
2.  **Process-Wide Statics:** Keyed by canonicalized filesystem paths. This allows multiple `Repository` instances (e.g., created during parallel processing) to share discovery data like `GIT_DIRS` and `WORKTREE_ROOTS`. [src/git/repository/mod.rs:28-34]()

### In-Memory vs On-Disk
*   **In-Memory (`RepoCache` / `DashMap`):** Used for cheap-to-compute or bulk-primeable data like `commit_to_tree_sha`. [src/git/repository/mod.rs:48-56]()
*   **On-Disk (`sha_cache`):** Persistent JSON under `.git/wt/cache/` for expensive operations like `merge-base`, `patch-id`, and `diff-stats`. [src/git/repository/mod.rs:57-60]()

### Invariants and Performance
*   **Immutability:** A cached value, once written, is never updated within the same command, except for `all_config` which is kept coherent with in-process writes. [src/git/repository/mod.rs:98-107]()
*   **Non-cached Values:** Values that change during command execution (e.g., `is_dirty()`, `head_sha()`) are intentionally excluded to prevent stale reads in hook templates. [src/git/repository/mod.rs:82-87]()

**Sources:** [src/git/repository/mod.rs:19-111](), [src/git/repository/config.rs:82-104]()

---

## WorkingTree and Branch Abstractions

The repository layer provides specialized handles for specific git entities.

### WorkingTree
A `WorkingTree` is a borrowed handle for operations restricted to a specific directory.
*   **Construction:** Created via `repo.current_worktree()` or `repo.worktree_at(path)`. [src/git/repository/working_tree.rs:157-166]()
*   **State Detection:** Detects in-progress operations like `Merge`, `Rebase`, `CherryPick`, `Revert`, or `Bisect` by inspecting `.git` state files. [src/git/repository/working_tree.rs:28-52]()
*   **Dirty Check:** `is_dirty()` provides a cached-within-call check for uncommitted changes. [src/git/repository/working_tree.rs:179-181]()

### Branch
A `Branch` handle provides operations for a specific local or remote branch.
*   **Features:** Upstream detection, remote tracking, and existence checks. [src/git/repository/mod.rs:11-13]()
*   **Integration Checks:** Supports complex integration detection ordered by cost, from SHA comparison to `patch-id` matching. [src/git/mod.rs:90-153]()

**Sources:** [src/git/repository/working_tree.rs:1-166](), [src/git/mod.rs:90-176]()

---

## Command Execution and Integration

All git interactions route through `run_command` or `run_command_output`.

### Execution Flow

```mermaid
sequenceDiagram
    participant WT as WorkingTree
    participant Repo as Repository
    participant Cmd as shell_exec::Cmd
    participant Git as git binary

    WT->>Repo: run_command_output(args)
    Repo->>Cmd: new("git")
    Repo->>Cmd: current_dir(wt.path)
    Repo->>Cmd: run()
    Cmd->>Git: spawn()
    Git-->>Cmd: Output
    Cmd-->>Repo: Result<Output>
    Repo-->>WT: Result<Output>
```

**Diagram: Git command execution from a WorkingTree context**

**Sources:** [src/git/repository/working_tree.rs:145-166](), [src/git/repository/mod.rs:1085-1104]()

### Integration Detection
The abstraction layer includes logic to determine if a branch's content is present in a target branch, even if history has diverged (e.g., squash merges).
*   **Cheapest:** `is_ancestor_by_sha` (~1ms). [src/git/repository/integration.rs:147-150]()
*   **Content-based:** `TreesMatch` compares tree SHAs. [src/git/mod.rs:128-132]()
*   **Heavyweight:** `is_squash_merged_via_patch_id` scans commit history. This is capped by `PATCH_ID_SCAN_MAX_COMMITS` (500) to prevent performance degradation. [src/git/repository/integration.rs:101-131]()

**Sources:** [src/git/repository/integration.rs:86-160](), [src/git/mod.rs:90-153]()

---

## Configuration Management

The `Repository` manages git configuration with a focus on coherence between on-disk state and the in-memory `RepoCache`.

| Method | Behavior | Cache Interaction |
| :--- | :--- | :--- |
| `config_value(key)` | Reads a single value. | Hits `all_config` cache. [src/git/repository/config.rs:62-64]() |
| `set_config(key, val)` | Writes to disk. | Updates `all_config` in-memory. [src/git/repository/config.rs:70-72]() |
| `unset_config(key)` | Removes from disk. | Removes from `all_config` in-memory. [src/git/repository/config.rs:78-80]() |
| `get_config_regexp(pat)` | Runs regex search. | Bypasses cache (direct git call). [src/git/repository/config.rs:140-151]() |

**Sources:** [src/git/repository/config.rs:56-132]()

---

## Performance: Heavy Operations Semaphore

To prevent system resource exhaustion (mmap thrash) during parallel operations, Worktrunk uses a `HEAVY_OPS_SEMAPHORE` with a permit count of 4. [src/git/mod.rs:22-36]()

**Protected Operations:**
*   `git rev-list --count`: Accesses commit-graph via mmap. [src/git/repository/diff.rs:43-48]()
*   `git diff --shortstat`: Accesses pack files and indexes. [src/git/mod.rs:31-33]()

**Sources:** [src/git/mod.rs:22-36](), [src/git/repository/diff.rs:41-54]()

---

# Page: Hook Execution Pipeline

# Hook Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/alias.rs](src/commands/alias.rs)
- [src/commands/command_executor.rs](src/commands/command_executor.rs)
- [src/commands/commit.rs](src/commands/commit.rs)
- [src/commands/config/alias.rs](src/commands/config/alias.rs)
- [src/commands/custom.rs](src/commands/custom.rs)
- [src/commands/hook_commands.rs](src/commands/hook_commands.rs)
- [src/commands/hook_plan.rs](src/commands/hook_plan.rs)
- [src/commands/hooks.rs](src/commands/hooks.rs)
- [src/commands/pipeline_spec.rs](src/commands/pipeline_spec.rs)
- [src/commands/run_pipeline.rs](src/commands/run_pipeline.rs)
- [src/output/concurrent.rs](src/output/concurrent.rs)
- [src/shell_exec.rs](src/shell_exec.rs)
- [tests/integration_tests/approval_ui.rs](tests/integration_tests/approval_ui.rs)
- [tests/integration_tests/post_start_commands.rs](tests/integration_tests/post_start_commands.rs)
- [tests/integration_tests/step_alias.rs](tests/integration_tests/step_alias.rs)
- [tests/integration_tests/user_hooks.rs](tests/integration_tests/user_hooks.rs)

</details>



This page describes the internal architecture of worktrunk's hook execution system—how hooks are collected, approved, expanded, and executed. For user-facing documentation on hook types and configuration, see [2.2 Hooks and Lifecycle](). For the command reference, see [3.7 wt hook]().

The hook execution pipeline consists of five distinct phases: collection, approval, expansion, execution, and logging. This separation enables the "Approve at the Gate" security pattern where all project hook commands are shown to the user upfront before any execution begins [src/commands/hook_plan.rs:5-7]().

## Hook Collection Phase

Hook collection aggregates commands from both user and project configurations into a unified list. The system distinguishes between two hook sources: user hooks (`~/.config/worktrunk/config.toml`) which are auto-approved, and project hooks (`.config/wt.toml`) which require explicit approval [tests/integration_tests/user_hooks.rs:1-7]().

### Collection Architecture

```mermaid
graph TD
    CMD["Command Entry Point<br/>(e.g., wt merge)"]
    HPB["HookPlanBuilder::add()"]
    USER["UserConfig::hooks"]
    PROJECT["ProjectConfig::hooks"]
    HT["HookType<br/>(e.g. pre-merge)"]
    
    CMD --> HPB
    HPB --> USER
    HPB --> PROJECT
    HPB --> HT
    
    USER --> UC["User Commands<br/>(auto-approved)"]
    PROJECT --> PC["Project Commands<br/>(need approval)"]
    
    UC --> PLAN["PlanEntry"]
    PC --> PLAN
    
    PLAN --> HP["HookPlan"]
```

**Diagram: Hook collection aggregates user and project commands into a HookPlan**

Sources: [src/commands/hook_plan.rs:89-95](), [src/commands/hook_plan.rs:119-156]()

The `HookPlanBuilder` is the primary mechanism for selection. It performs selection exactly once and freezes it into an `ApprovedHookPlan` [src/commands/hook_plan.rs:23-26]().

| Entity | Role | File Reference |
|----------|---------|---------|
| `HookPlanBuilder` | Accumulates per-anchor selections from resolved config | [src/commands/hook_plan.rs:90-95]() |
| `PlanEntry` | Frozen pair of HookType, Anchor, and Selection | [src/commands/hook_plan.rs:73-77]() |
| `prepare_and_check` | Validates filters and prepares steps for manual `wt hook` | [src/commands/hooks.rs:102-109]() |

Sources: [src/commands/hook_plan.rs:73-95](), [src/commands/hooks.rs:102-151]()

## Approval Batch Processing

The approval system implements the "Approve at the Gate" pattern: all project hooks are collected upfront and approved in a single batch before any command execution begins [src/commands/hook_plan.rs:5-15](). This prevents approval prompt interruptions during the operation and mitigates TOCTOU (Time-of-Check to Time-of-Use) vulnerabilities where a repo mutation could change the hook command between approval and execution [src/commands/hook_plan.rs:18-22]().

### Approval Architecture

```mermaid
graph TB
    HP["HookPlan"]
    GATE["HookPlan::approve()"]
    APPROV["Approvals::load()"]
    
    HP --> GATE
    APPROV --> GATE
    
    GATE --> FILTER["Filter Project Source"]
    FILTER --> CHECK["approve_command_batch()"]
    
    CHECK --> CACHED{"Already Approved?"}
    CACHED -->|Yes| AHP["ApprovedHookPlan"]
    CACHED -->|No| PROMPT["Prompt User"]
    
    PROMPT --> YES["'y' - Confirm & Save"]
    PROMPT --> NO["'n' - Decline"]
    
    YES --> SAVE["Approvals::approve_commands()"]
    SAVE --> AHP
```

**Diagram: Approval batch processing with TOCTOU protection**

Sources: [src/commands/hook_plan.rs:165-198](), [src/commands/hook_plan.rs:215-230]()

### Approval Prompting
The `approve_command_batch` function manages the UI for approvals [src/commands/hook_plan.rs:52-52](). It displays the raw templates to the user. If the user accepts, the commands are persisted to the global approvals file [src/commands/hook_plan.rs:35-37]().

## Template Variable Expansion

Template expansion transforms command strings from template form to executable form using `minijinja`. This phase occurs immediately before execution [src/commands/command_executor.rs:25-38]().

### Expansion Architecture

```mermaid
graph LR
    PC["PreparedCommand"]
    REPO["Repository"]
    TCX["TemplateContext"]
    
    PC --> RENDER["expand_shell_template()"]
    REPO --> RENDER
    TCX --> RENDER
    
    RENDER --> ESCAPE["ShellEscapeMode::Posix"]
    ESCAPE --> EXEC["Final Shell String"]
```

**Diagram: Template variable expansion and shell escaping**

Sources: [src/commands/command_executor.rs:25-43](), [src/commands/run_pipeline.rs:110-111]()

### Context and Freshness
The system distinguishes between two types of template data:
1.  **Base Context**: Snapshotted once at the gate (e.g., `branch`, `worktree_path`) [src/commands/run_pipeline.rs:42-44]().
2.  **State Variables**: `vars.*` are read fresh from git config on every expansion call, allowing inter-step communication via `wt config state vars set` [src/commands/run_pipeline.rs:46-49]().

Sources: [src/commands/run_pipeline.rs:40-56](), [src/commands/command_executor.rs:25-38]()

## Sequential vs Background Execution

Worktrunk supports two execution strategies: sequential (blocking) and background (detached).

### Execution Strategies

| Strategy | Implementation | Failure Handling | Use Case |
|-----------|----------|------------------|----------|
| **Foreground** | `execute_pipeline_foreground` | `FailFast` (pre-hooks) or `Warn` (post-hooks) | `pre-merge`, `pre-commit`, aliases |
| **Background** | `run_pipeline` (detached) | Abort pipeline on first failure | `post-start`, `post-merge` |

Sources: [src/commands/command_executor.rs:157-163](), [src/commands/run_pipeline.rs:17-24](), [src/commands/hooks.rs:23-34]()

### Background Orchestration
Background hooks are executed by spawning a new `wt hook run-pipeline` process [src/commands/run_pipeline.rs:3-6](). The parent process serializes a `PipelineSpec` to JSON and pipes it to the child's stdin [src/commands/run_pipeline.rs:74-90]().

```mermaid
graph TD
    PARENT["Parent wt Process"]
    SPEC["PipelineSpec (JSON)"]
    CHILD["wt hook run-pipeline"]
    
    PARENT -->|spawn_detached_exec| CHILD
    SPEC -->|stdin| CHILD
    CHILD -->|Step 1| S1["sh -c '...'"]
    CHILD -->|Step 2| S2["sh -c '...'"]
    
    S1 --> LOG1["branch-source-name.log"]
    S2 --> LOG2["branch-source-name.log"]
```

**Diagram: Background pipeline orchestration and logging**

Sources: [src/commands/run_pipeline.rs:1-15](), [src/commands/run_pipeline.rs:98-124]()

## Logging and Signals

### Signal Handling
Foreground execution uses `Cmd::stream()` which handles process groups [src/shell_exec.rs:11-13]().
- **Isolated**: Child gets its own process group. `wt` catches `SIGINT` and `killpg`s the child group [src/shell_exec.rs:16-21]().
- **Shared-tty**: Child stays in `wt`'s process group to drive `/dev/tty` (used for interactive TUIs) [src/shell_exec.rs:23-29]().

### Logging
Background execution redirects `stdout` and `stderr` for each command to a specific log file in `.git/wt/logs/` [src/commands/run_pipeline.rs:77-82](). Files are named according to the pattern `{branch}-{source}-{hook_type}-{name}.log` [src/commands/run_pipeline.rs:107-108]().

### Trace Logging
All command executions are wrapped in `CommandTrace` to record start/end times and status [src/commands/run_pipeline.rs:164-165](), [src/shell_exec.rs:65-65]().

---

**Sources:**
- `src/commands/hook_plan.rs:1-240`
- `src/commands/hooks.rs:1-151`
- `src/commands/command_executor.rs:1-180`
- `src/commands/run_pipeline.rs:1-160`
- `src/shell_exec.rs:1-150`
- `tests/integration_tests/user_hooks.rs:1-113`

---

# Page: State and Configuration Management

# State and Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/wt.example.toml](dev/wt.example.toml)
- [src/cli/config.rs](src/cli/config.rs)
- [src/commands/config/mod.rs](src/commands/config/mod.rs)
- [src/commands/config/show.rs](src/commands/config/show.rs)
- [src/commands/config/state.rs](src/commands/config/state.rs)
- [src/commands/config/update.rs](src/commands/config/update.rs)
- [src/commands/process.rs](src/commands/process.rs)
- [src/commands/project_config.rs](src/commands/project_config.rs)
- [src/config/deprecation.rs](src/config/deprecation.rs)
- [src/config/expansion.rs](src/config/expansion.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/config/project.rs](src/config/project.rs)
- [src/config/user/accessors.rs](src/config/user/accessors.rs)
- [src/config/user/mod.rs](src/config/user/mod.rs)
- [src/config/user/mutation.rs](src/config/user/mutation.rs)
- [src/config/user/path.rs](src/config/user/path.rs)
- [src/config/user/persistence.rs](src/config/user/persistence.rs)
- [src/config/user/sections.rs](src/config/user/sections.rs)
- [src/config/user/tests.rs](src/config/user/tests.rs)
- [src/path.rs](src/path.rs)
- [tests/integration_tests/config_show.rs](tests/integration_tests/config_show.rs)
- [tests/integration_tests/config_state.rs](tests/integration_tests/config_state.rs)
- [tests/integration_tests/list_config.rs](tests/integration_tests/list_config.rs)
- [tests/integration_tests/output_system_guard.rs](tests/integration_tests/output_system_guard.rs)
- [tests/integration_tests/select_config.rs](tests/integration_tests/select_config.rs)
- [tests/snapshots/integration__integration_tests__config_state__state_get_comprehensive.snap](tests/snapshots/integration__integration_tests__config_state__state_get_comprehensive.snap)
- [tests/snapshots/integration__integration_tests__config_state__state_get_with_ci_entries.snap](tests/snapshots/integration__integration_tests__config_state__state_get_with_ci_entries.snap)

</details>



This document covers Worktrunk's storage architecture: the three-tier configuration hierarchy, state storage in git config, file-based cache systems, and the migration system for deprecated variables and sections.

---

## Configuration Loading Hierarchy

Worktrunk loads configuration from three sources in order, where later sources override earlier ones at the key level via a deep merge.

```mermaid
graph TD
    System["System Config<br/>(Global Defaults)"]
    User["User Config<br/>(Personal Preferences)"]
    Project["Project Config<br/>(Repository Hooks)"]
    Merged["Resolved Configuration"]

    System -->|"1. Load & Merge"| User
    User -->|"2. Load & Merge"| Merged
    Project -.->|"3. Independent Context"| Merged

    subgraph "Files (Code Entities)"
        SystemFile["/etc/xdg/worktrunk/config.toml"]
        UserFile["~/.config/worktrunk/config.toml"]
        ProjectFile[".config/wt.toml"]
    end

    SystemFile -.-> System
    UserFile -.-> User
    ProjectFile -.-> Project
```

**Sources:** [src/config/mod.rs:1-12](), [src/config/user/mod.rs:1-17](), [src/config/user/mod.rs:148-190]()

### 1. System Configuration
Located at `/etc/xdg/worktrunk/config.toml` (or platform equivalent), this provides organization-wide defaults. The path can be overridden via the `WORKTRUNK_SYSTEM_CONFIG_PATH` environment variable.
**Sources:** [src/config/mod.rs:5-6](), [src/config/user/mod.rs:61-63](), [tests/integration_tests/config_show.rs:90-106]()

### 2. User Configuration
Located at `~/.config/worktrunk/config.toml` (XDG standard). This stores personal preferences like `worktree-path` templates and LLM settings. It also contains the `projects` table for repository-specific overrides.
**Sources:** [src/config/mod.rs:7-8](), [src/config/user/mod.rs:201-210](), [src/config/user/sections.rs:173-178]()

### 3. Project Configuration
Located at `.config/wt.toml` within a Git repository. This file is intended to be checked into version control and defines lifecycle hooks (e.g., `post-start`, `pre-merge`) shared by all developers on the project.
**Sources:** [src/config/mod.rs:8-9](), [src/config/project.rs:178-185](), [src/config/mod.rs:69-81]()

---

## State and Cache Management

Worktrunk distinguishes between **Authoritative State** (stored in Git config) and **Regenerable Caches** (stored in the filesystem).

### State Storage in Git Config
Worktrunk uses the Git configuration system (`.git/config`) for repository-specific state. This allows state to be worktree-isolated and leverages Git's file locking.

| Key | Code Entity | Purpose |
|-----|-------------|---------|
| `worktrunk.default-branch` | `handle_state_set_default_branch` | Cached primary branch (e.g., `main`) |
| `worktrunk.history` | `handle_state_show` | Path of the last worktree used (for `wt switch -`) |
| `worktrunk.state.<branch>.marker` | `ApprovalsCommand` | User-defined status labels shown in `wt list` |
| `worktrunk.state.<branch>.vars.*` | `TemplateContext` | Per-branch template variable overrides |

**Sources:** [src/commands/config/state.rs:13-36](), [tests/integration_tests/config_state.rs:127-135](), [src/config/expansion.rs:122-125]()

### Cache and Log Files
For high-frequency data, Worktrunk uses dedicated files within the `.git/wt/` directory.

- **CI Status Cache:** Results are cached in `.git/wt/cache/ci-status/{branch}.json`.
- **Summary Cache:** AI-generated branch summaries live in `.git/wt/cache/summary/{branch}/{hash}.json`.
- **Internal Logs:** Logs for background tasks (like `wt remove`) are stored in `.git/wt/logs/`.

```mermaid
graph LR
    subgraph "Log Layout Invariant"
        LogsDir[".git/wt/logs/"]
        BranchDir["{sanitized-branch}/"]
        SourceDir["{user | project}/"]
        HookTypeDir["{hook-type}/"]
        LogFile["{name}.log"]
    end

    LogsDir --> BranchDir
    BranchDir --> SourceDir
    SourceDir --> HookTypeDir
    HookTypeDir --> LogFile
```

**Sources:** [src/commands/config/state.rs:61-70](), [src/commands/process.rs:32-51](), [tests/integration_tests/config_state.rs:9-35]()

---

## Migration and Deprecation System

Worktrunk includes a system for handling deprecated configuration patterns. Detection occurs in-memory during config loading; migrations are only written to disk when the user executes `wt config update`.

### Deprecated Variable Normalization
Variables are automatically mapped to their modern equivalents during template expansion via `normalize_template_vars`.

| Old Variable | New Variable |
|--------------|--------------|
| `repo_root` | `repo_path` |
| `worktree` | `worktree_path` |
| `main_worktree` | `repo` |
| `main_worktree_path` | `primary_worktree_path` |

**Sources:** [src/config/deprecation.rs:109-120](), [src/config/expansion.rs:97-102]()

### Section Migrations
The system detects top-level keys that have been renamed or nested into sub-tables.

```mermaid
graph TD
    subgraph "Deprecated (Old Section)"
        Old1["[commit-generation]"]
        Old2["[select]"]
        Old3["[ci]"]
    end

    subgraph "Canonical (New Section)"
        New1["[commit.generation]"]
        New2["[switch.picker]"]
        New3["[forge]"]
    end

    Old1 -->|"wt config update"| New1
    Old2 -->|"wt config update"| New2
    Old3 -->|"wt config update"| New3
```

**Implementation:** `detect_deprecations` scans the TOML structure and `check_and_migrate` applies the transformations. `classify_unknown_key` helps users find where a misplaced key belongs (e.g., advising that a user-config key belongs under `[projects."<id>"]`).
**Sources:** [src/config/deprecation.rs:141-157](), [src/config/deprecation.rs:159-163](), [src/config/mod.rs:129-140]()

---

# Page: List Command Progressive Rendering

# List Command Progressive Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/list/CLAUDE.md](src/commands/list/CLAUDE.md)
- [src/commands/list/collect/execution.rs](src/commands/list/collect/execution.rs)
- [src/commands/list/collect/mod.rs](src/commands/list/collect/mod.rs)
- [src/commands/list/collect/results.rs](src/commands/list/collect/results.rs)
- [src/commands/list/collect/types.rs](src/commands/list/collect/types.rs)
- [src/commands/list/columns.rs](src/commands/list/columns.rs)
- [src/commands/list/layout.rs](src/commands/list/layout.rs)
- [src/commands/list/mod.rs](src/commands/list/mod.rs)
- [src/commands/list/model/item.rs](src/commands/list/model/item.rs)
- [src/commands/list/model/state.rs](src/commands/list/model/state.rs)
- [src/commands/list/model/status_symbols.rs](src/commands/list/model/status_symbols.rs)
- [src/commands/list/progressive_table.rs](src/commands/list/progressive_table.rs)
- [src/commands/list/render.rs](src/commands/list/render.rs)
- [src/commands/list/snapshots/wt__commands__list__layout__tests__snapshot_path_yields_to_summary.snap](src/commands/list/snapshots/wt__commands__list__layout__tests__snapshot_path_yields_to_summary.snap)
- [tests/common/progressive_output.rs](tests/common/progressive_output.rs)
- [tests/integration_tests/list_progressive.rs](tests/integration_tests/list_progressive.rs)
- [tests/snapshots/integration__integration_tests__list__list_empty_repo.snap](tests/snapshots/integration__integration_tests__list__list_empty_repo.snap)
- [tests/snapshots/integration__integration_tests__list__list_shows_warning_on_git_error.snap](tests/snapshots/integration__integration_tests__list__list_shows_warning_on_git_error.snap)

</details>



## Purpose and Scope

This page documents the internal architecture of the `wt list` command's progressive rendering system. This system is designed to provide "Time to First Information" (TTFI) by displaying a skeleton table within ~50ms and incrementally filling in data as parallel git operations complete.

The progressive rendering architecture consists of:
- A four-phase collection pipeline [src/commands/list/collect/mod.rs:8-98]().
- A `ProgressiveTable` implementation for in-place terminal updates [src/commands/list/progressive_table.rs:1-52]().
- A priority-based column allocation system that adapts to terminal width [src/commands/list/layout.rs:48-90]().
- A type-safe task framework for flat parallelism [src/commands/list/collect/execution.rs:61-74]().

Sources: [src/commands/list/mod.rs:1-46](), [src/commands/list/collect/mod.rs:8-98]()

## Architecture Overview

The `wt list` command uses a unified collection architecture where both progressive and buffered modes share the same logic. The primary difference is the `RenderTarget`, which determines if intermediate updates are flushed to the terminal [src/commands/list/mod.rs:154-169]().

### System Entity Map

```mermaid
graph TB
    Handle["handle_list()"] -- "detects" --> RT["RenderTarget"]
    Handle -- "calls" --> Collect["collect()"]
    
    subgraph "Phase 1 & 2: Layout & Skeleton"
        Collect -- "computes" --> Layout["LayoutConfig"]
        Collect -- "initializes" --> PT["ProgressiveTable"]
    end
    
    subgraph "Phase 3: Execution"
        Collect -- "spawns" --> Rayon["Rayon Thread Pool"]
        Rayon -- "executes" --> WorkItem["WorkItem::execute()"]
        WorkItem -- "dispatches" --> Task["dispatch_task()"]
    end
    
    subgraph "Phase 4: Draining"
        Task -- "sends Result" --> Chan["crossbeam_channel"]
        Collect -- "calls" --> Drain["drain_results()"]
        Chan -- "receives" --> Drain
        Drain -- "updates" --> Item["ListItem"]
        Drain -- "triggers" --> PT_Flush["ProgressiveTable::flush()"]
    end

    style Handle stroke-width:2px
    style Item stroke-dasharray: 5 5
```

Sources: [src/commands/list/mod.rs:143-169](), [src/commands/list/collect/mod.rs:31-44](), [src/commands/list/collect/execution.rs:71-85](), [src/commands/list/collect/results.rs:111-132]()

## Progressive Pipeline Phases

### Phase 1: Pre-Skeleton (Minimal Operations)
This phase performs only the git operations essential for displaying the skeleton.
1. **`git worktree list --porcelain`**: Identifies all worktrees and their HEADs (~5-15ms) [src/commands/list/mod.rs:12-14]().
2. **Default branch lookup**: Reads `worktrunk.default-branch` config (~1-5ms) [src/commands/list/mod.rs:16-21]().
3. **Sorting**: Orders by current → main → recency (<1ms) [src/commands/list/mod.rs:22-25]().
4. **Batched Commit Metadata**: A single `git log` fork fetches timestamps, subjects, and abbreviated SHAs for all items to avoid N subprocesses [src/commands/list/collect/mod.rs:50-98]().

### Phase 2: Skeleton Render
The skeleton displays known identity data (branch names, paths) with placeholders for computed columns.
- **`PLACEHOLDER_BLANK` (" ")**: Used for the first 200ms to avoid flickering for fast commands [src/commands/list/render.rs:24-29]().
- **`PLACEHOLDER` ("·")**: Promoted after 200ms to indicate "loading" [src/commands/list/render.rs:22-23]().
- **Layout Calculation**: Determines which columns fit in the current terminal width based on priority [src/commands/list/layout.rs:50-90]().

Sources: [src/commands/list/mod.rs:38-46](), [src/commands/list/render.rs:22-30](), [src/commands/list/layout.rs:1-30]()

### Phase 3: Progressive Collection
Tasks are spawned as `WorkItem` units and processed in parallel via Rayon [src/commands/list/collect/execution.rs:65-74]().
- **Flat Parallelism**: Avoids nested parallelism by collecting all tasks for all worktrees upfront and processing them in a single pool [src/commands/list/collect/execution.rs:65-74]().
- **Task Dispatch**: The `dispatch_task` function routes `TaskKind` to specific implementations like `AheadBehindTask` or `CiStatusTask` [src/commands/list/collect/execution.rs:88-106]().

### Phase 4: Finalize
Once `drain_results` completes (or times out after 120s), the table is finalized [src/commands/list/collect/results.rs:25-31]().
- **Status Computation**: `ListItem::refresh_status_symbols` resolves the final gutter symbols based on the now-available data [src/commands/list/collect/results.rs:8-13]().

Sources: [src/commands/list/collect/execution.rs:65-106](), [src/commands/list/collect/results.rs:1-25]()

## Layout and Priority System

The allocation system uses a **priority scoring model** to decide which columns to drop when terminal space is limited [src/commands/list/layout.rs:52-56]().

### Priority Tiers
| Tier | Priority | Columns |
| :--- | :--- | :--- |
| **Identity** | 0-1 | Gutter, Branch |
| **Critical** | 2-4 | Status, Working Diff, Ahead/Behind |
| **Context** | 5-11 | CI, Branch Diff, Path, Upstream, URL, Commit |
| **Nice-to-have** | 12-13 | Age, Message |

Sources: [src/commands/list/layout.rs:57-63](), [src/commands/list/columns.rs:54-60]()

### Dynamic Adjustments
- **Empty Penalty**: Columns with no data receive a `+10` penalty to their priority score, making them the first to be dropped [src/commands/list/layout.rs:65-75]().
- **Summary/Message Expansion**: The `Summary` column is allocated at priority 10 but expands up to 70 chars using leftover space [src/commands/list/layout.rs:128-131](). The `Message` column is only kept if `Summary` reaches at least 50 chars [src/commands/list/layout.rs:134-139]().

Sources: [src/commands/list/layout.rs:50-139]()

## ProgressiveTable Implementation

The `ProgressiveTable` uses `crossterm` for direct terminal control, allowing in-place updates of rows [src/commands/list/progressive_table.rs:1-12]().

### Rendering Logic
1. **Skeleton**: `new_with_height` calculates how many rows can fit in the terminal viewport, reserving space for header, spacer, and footer [src/commands/list/progressive_table.rs:151-156]().
2. **Prompt Reserve**: Reserves blank rows below the table so the shell prompt doesn't scroll the table at exit [src/commands/list/progressive_table.rs:40-52]().
3. **Dirty Tracking**: `update_row` and `update_footer` modify internal state and mark lines as "dirty" [src/commands/list/progressive_table.rs:97-98]().
4. **Flushing**: `flush()` moves the cursor to the specific lines that changed and overwrites them, minimizing terminal flicker [src/commands/list/progressive_table.rs:195-210]().

### Code Entity Interaction

```mermaid
classDiagram
    class ProgressiveTable {
        -lines: Vec~String~
        -dirty: Vec~usize~
        -row_count: usize
        +update_row(row_idx, content) bool
        +update_footer(content) bool
        +flush() Result
    }
    
    class ListItem {
        +refresh_status_symbols()
        +display_name() String
    }
    
    class DrainEvent {
        <<enumeration>>
        Result
        Reveal
        Stall
    }

    ProgressiveTable ..> DrainEvent : consumed by
    ListItem ..> DrainEvent : payload in
```

Sources: [src/commands/list/progressive_table.rs:86-105](), [src/commands/list/collect/results.rs:48-67]()

## Task Execution and Draining

### Task Spawning
`WorkItem` objects are created for each worktree/branch. `COMMIT_TASKS` (like `AheadBehind` or `WorkingTreeDiff`) are skipped for unborn branches to avoid `git` errors on null OIDs [src/commands/list/collect/execution.rs:38-59]().

### Result Draining
`drain_results` is the core loop that consumes results from the crossbeam channel [src/commands/list/collect/results.rs:111-132]().
- **Stall Detection**: If no results arrive for 5 seconds, a `DrainEvent::Stall` is emitted to provide user feedback [src/commands/list/collect/results.rs:28-31]().
- **One-shot Reveal**: At 200ms, it triggers a `Reveal` event to promote blank placeholders to dots [src/commands/list/collect/results.rs:157-164]().

Sources: [src/commands/list/collect/execution.rs:38-85](), [src/commands/list/collect/results.rs:137-176]()

## Status and Diff Rendering

### Unified Status Grid
The Status column uses a unified position-based grid (7 positions) for all indicators including user markers [src/commands/list/layout.rs:5-25](). Symbols align vertically for scannability, and empty positions render as padded whitespace [src/commands/list/layout.rs:15-18]().

### Compact Diff Notation
Diff columns (like `HEAD±` or `main↕`) use specialized compact rendering:
- **Line Diffs (`Signs`)**: Show full numbers up to 999, then use `K` for thousands [src/commands/list/render.rs:71-81]().
- **Commit Counts (`Arrows`)**: Use `C` for hundreds (e.g., `6C` for ~600) and `K` for thousands [src/commands/list/render.rs:82-85]().
- **Extreme Values**: Values $\ge$ 10,000 are displayed as `∞` to indicate "very large" [src/commands/list/render.rs:72-74]().
- **Emphasis**: Compact notation (C/K suffix) triggers a `bump_emphasis` (e.g., dim → normal, normal → bold) to flag approximated counts [src/commands/list/render.rs:31-44]().

Sources: [src/commands/list/layout.rs:5-30](), [src/commands/list/render.rs:31-89](), [src/commands/list/render.rs:96-125]()

---

# Page: Integration Detection System

# Integration Detection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/list/ci_status/azure.rs](src/commands/list/ci_status/azure.rs)
- [src/commands/list/ci_status/gitea.rs](src/commands/list/ci_status/gitea.rs)
- [src/commands/list/ci_status/github.rs](src/commands/list/ci_status/github.rs)
- [src/commands/list/ci_status/gitlab.rs](src/commands/list/ci_status/gitlab.rs)
- [src/commands/list/ci_status/mod.rs](src/commands/list/ci_status/mod.rs)
- [src/commands/list/ci_status/platform.rs](src/commands/list/ci_status/platform.rs)
- [src/commands/list/collect/tasks.rs](src/commands/list/collect/tasks.rs)
- [src/git/error.rs](src/git/error.rs)
- [src/git/mod.rs](src/git/mod.rs)
- [src/git/remote_ref/github.rs](src/git/remote_ref/github.rs)
- [src/git/remote_ref/gitlab.rs](src/git/remote_ref/gitlab.rs)
- [src/git/remote_ref/mod.rs](src/git/remote_ref/mod.rs)
- [src/git/repository/branch.rs](src/git/repository/branch.rs)
- [src/git/repository/branches.rs](src/git/repository/branches.rs)
- [src/git/repository/config.rs](src/git/repository/config.rs)
- [src/git/repository/diff.rs](src/git/repository/diff.rs)
- [src/git/repository/integration.rs](src/git/repository/integration.rs)
- [src/git/repository/mod.rs](src/git/repository/mod.rs)
- [src/git/repository/ref_snapshot.rs](src/git/repository/ref_snapshot.rs)
- [src/git/repository/remotes.rs](src/git/repository/remotes.rs)
- [src/git/repository/sha_cache.rs](src/git/repository/sha_cache.rs)
- [src/git/repository/tests.rs](src/git/repository/tests.rs)
- [src/git/repository/working_tree.rs](src/git/repository/working_tree.rs)
- [src/git/url.rs](src/git/url.rs)
- [tests/integration_tests/ci_status.rs](tests/integration_tests/ci_status.rs)
- [tests/integration_tests/default_branch.rs](tests/integration_tests/default_branch.rs)
- [tests/integration_tests/git_error_display.rs](tests/integration_tests/git_error_display.rs)
- [tests/integration_tests/repository.rs](tests/integration_tests/repository.rs)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_mr_fork_project_fetch_error.snap](tests/snapshots/integration__integration_tests__switch__switch_mr_fork_project_fetch_error.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_mr_fork_project_invalid_json.snap](tests/snapshots/integration__integration_tests__switch__switch_mr_fork_project_invalid_json.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_mr_fork_target_project_fetch_error.snap](tests/snapshots/integration__integration_tests__switch__switch_mr_fork_target_project_fetch_error.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_pr_fork_gh_default.snap](tests/snapshots/integration__integration_tests__switch__switch_pr_fork_gh_default.snap)

</details>



## Purpose and Scope

The integration detection system determines whether a branch's content has been fully incorporated into a target branch (typically the default branch like `main`), making it safe to delete. This system implements a **5-level integration detection cascade** ordered by computational cost, with early-exit optimization to minimize expensive operations.

Integration detection is used in three primary contexts:
- **`wt remove`**: Decides whether to allow automatic branch deletion [src/git/remove.rs:75-79]().
- **`wt list`**: Computes status symbols (`_`, `–`, `⊂`) showing integration state [src/git/mod.rs:90-105]().
- **`wt step prune`**: Identifies branches that can be safely removed across the repository.

Sources: [src/git/mod.rs:90-105](), [src/git/remove.rs:75-79]()

---

## The 5-Level Integration Cascade

The system uses five progressively expensive checks, stopping at the first successful match. Each level corresponds to a variant of the `IntegrationReason` enum [src/git/mod.rs:109-153]().

| Level | Reason | Git Mechanism | Cost | Description |
|:---|:---|:---|:---|:---|
| 1 | `SameCommit` | SHA comparison | ~1ms | Branch HEAD is literally the same commit as target. |
| 2 | `Ancestor` | `merge-base --is-ancestor` | ~1ms | Branch HEAD is in the history of the target. |
| 3 | `NoAddedChanges` | `diff --name-only` | ~50ms | Three-dot diff (`main...branch`) shows no unique file changes. |
| 4 | `TreesMatch` | `rev-parse ^{tree}` | ~100ms | Commit history differs but final file contents (Tree SHA) are identical. |
| 5 | `MergeAddsNothing` | `merge-tree` simulation | ~500ms+ | Merging the branch would produce a tree identical to the target. |

### Level 6: Patch-ID Matching (Fallback)
When `git merge-tree` conflicts (e.g., both sides modified the same files after a squash-merge), the system employs a final fallback: `PatchIdMatch`. It computes a `patch-id` for the branch's squashed diff and scans the target's history (up to 500 commits) for a matching ID [src/git/repository/integration.rs:101-131]().

Sources: [src/git/mod.rs:109-153](), [src/git/repository/integration.rs:86-131]()

---

## Code Entity Space: Integration Logic

The following diagram bridges the logical integration checks to the specific functions and structs in the codebase.

```mermaid
graph TB
    subgraph "Integration Logic (src/git/repository/integration.rs)"
        CheckInt["check_integration(provider)"]
        
        subgraph "Cascade Functions"
            Same["is_same_commit()"]
            Anc["is_ancestor_by_sha()"]
            Diff["has_added_changes_by_sha()"]
            Tree["trees_match_by_sha()"]
            Probe["merge_probe()"]
        end
    end

    subgraph "Data Entities"
        Reason["IntegrationReason (enum)"]
        Targets["IntegrationTargets (struct)"]
        Snapshot["RefSnapshot (struct)"]
    end

    CheckInt --> Same
    CheckInt --> Anc
    CheckInt --> Diff
    CheckInt --> Tree
    CheckInt --> Probe
    
    Probe --> PatchID["is_squash_merged_via_patch_id()"]
    
    CheckInt --> Reason
    Targets --> CheckInt
    Snapshot --> Anc
```

Sources: [src/git/repository/integration.rs:1-100](), [src/git/mod.rs:109-153](), [src/git/repository/ref_snapshot.rs:1-20]()

---

## Parallel Execution and Caching

### Parallel Collection in `wt list`
The `wt list` command uses **Rayon** to parallelize integration checks across all worktrees and branches. Each check is encapsulated in a `Task` (e.g., `IntegrationStatusTask`) [src/commands/list/collect/tasks.rs:3-18]().

1.  **Task Context**: Tasks receive a `TaskContext` which shares the `Repository` and its cache via `Arc<RepoCache>` [src/commands/list/collect/tasks.rs:53-92]().
2.  **Resource Limiting**: Heavy git operations (like `rev-list --count` or `diff --shortstat`) are governed by `HEAVY_OPS_SEMAPHORE` (limited to 4 concurrent permits) to prevent mmap thrash on shared commit-graph and pack files [src/git/mod.rs:22-36]().
3.  **Timeout Handling**: Tasks detect timeouts (e.g., during `ls-remote` or heavy diffs) and report them as `ErrorCause::Timeout` to degrade gracefully [src/commands/list/collect/tasks.rs:95-111]().

### Caching Strategy (`RepoCache` & `sha_cache`)
The system employs a two-tier caching strategy to ensure that repeated integration checks are efficient.

-   **`RepoCache`**: Attached to the `Repository` instance. Caches `effective_remote_urls`, `all_config`, and `commit_tree` mappings [src/git/repository/mod.rs:25-36]().
-   **`sha_cache`**: A persistent on-disk cache (SHA-keyed JSON under `.git/wt/cache/`) for expensive, content-addressed results like `merge-base` and `patch-id` [src/git/repository/mod.rs:44-59](). This survives across CLI invocations [src/git/repository/sha_cache.rs:1-20]().

Sources: [src/commands/list/collect/tasks.rs:21-92](), [src/git/mod.rs:22-36](), [src/git/repository/mod.rs:19-69](), [src/git/repository/sha_cache.rs:1-20]()

---

## CI Status Fetching

The integration detection system is augmented by CI status fetching, which identifies if a branch is "integrated" from the perspective of the remote platform (GitHub PRs, GitLab MRs, etc.).

```mermaid
graph LR
    subgraph "CI Status Pipeline (src/commands/list/ci_status/)"
        Collector["CiStatusTask"]
        Platform["CiPlatform (Trait)"]
        
        GitHub["GitHub (github.rs)"]
        GitLab["GitLab (gitlab.rs)"]
        Gitea["Gitea (gitea.rs)"]
        Azure["Azure (azure.rs)"]
    end

    subgraph "Data Flow"
        Remote["Remote URL"] --> Platform
        Auth["Auth Token"] --> Platform
        Platform --> API["REST/GraphQL API"]
        API --> Status["PrStatus (struct)"]
    end

    Collector --> Platform
```

### Implementation Details
-   **Detection**: The system detects the platform via remote URLs (e.g., `github.com` vs `gitlab.com`) and supports configuration via `forge.platform` [src/git/repository/remotes.rs:22-42]().
-   **State Mapping**: Remote states (e.g., "Merged", "Closed", "Open") are mapped to internal `PrStatus` types to show CI results in the `wt list` table [src/commands/list/ci_status/mod.rs:1-20]().
-   **Timeouts**: Network operations like `ls-remote` are bounded by `REMOTE_DETECTION_TIMEOUT` (10s) to prevent hanging on dropped connections [src/git/repository/config.rs:25-45]().

Sources: [src/git/repository/remotes.rs:3-61](), [src/git/repository/config.rs:16-45](), [tests/integration_tests/ci_status.rs:1-55]()

---

## Integration in `wt remove`

When a user runs `wt remove`, the system uses `check_integration` to perform the cascade.

1.  **Target Resolution**: It first resolves the `IntegrationTargets` (the primary default branch and an optional secondary if the local branch has diverged from its upstream) [src/git/repository/integration.rs:13-25]().
2.  **Safety Check**: If `BranchDeletionMode` is `SafeDelete` (default), the cascade runs. If the branch is not integrated, deletion is blocked unless `--force` is used [src/git/remove.rs:75-79]().
3.  **Result Reporting**: If integrated, the specific `IntegrationReason` is reported to the user (e.g., "same commit as main") [src/git/mod.rs:156-169]().

Sources: [src/git/remove.rs:75-79](), [src/git/repository/integration.rs:13-25](), [src/git/mod.rs:156-169]()

---

# Page: Error Handling System

# Error Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/list/collect/tasks.rs](src/commands/list/collect/tasks.rs)
- [src/diagnostic.rs](src/diagnostic.rs)
- [src/git/error.rs](src/git/error.rs)
- [src/git/mod.rs](src/git/mod.rs)
- [src/git/repository/config.rs](src/git/repository/config.rs)
- [src/git/repository/diff.rs](src/git/repository/diff.rs)
- [src/git/repository/integration.rs](src/git/repository/integration.rs)
- [src/git/repository/mod.rs](src/git/repository/mod.rs)
- [src/git/repository/sha_cache.rs](src/git/repository/sha_cache.rs)
- [src/git/repository/tests.rs](src/git/repository/tests.rs)
- [src/git/repository/working_tree.rs](src/git/repository/working_tree.rs)
- [src/log_files.rs](src/log_files.rs)
- [src/logging.rs](src/logging.rs)
- [src/output/global.rs](src/output/global.rs)
- [src/output/mod.rs](src/output/mod.rs)
- [src/trace/chrome.rs](src/trace/chrome.rs)
- [src/trace/emit.rs](src/trace/emit.rs)
- [src/trace/mod.rs](src/trace/mod.rs)
- [src/trace/parse.rs](src/trace/parse.rs)
- [src/trace/profile.rs](src/trace/profile.rs)
- [src/trace/snapshots/worktrunk__trace__profile__tests__truncates_slowest_and_collapses_cache.snap](src/trace/snapshots/worktrunk__trace__profile__tests__truncates_slowest_and_collapses_cache.snap)
- [tests/integration_tests/diagnostic.rs](tests/integration_tests/diagnostic.rs)
- [tests/integration_tests/directives.rs](tests/integration_tests/directives.rs)
- [tests/integration_tests/git_error_display.rs](tests/integration_tests/git_error_display.rs)
- [tests/integration_tests/security.rs](tests/integration_tests/security.rs)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap)
- [tests/snapshots/integration__integration_tests__diagnostic__diagnostic_file_format.snap](tests/snapshots/integration__integration_tests__diagnostic__diagnostic_file_format.snap)
- [tests/snapshots/integration__integration_tests__diagnostic__diagnostic_gh_hint.snap](tests/snapshots/integration__integration_tests__diagnostic__diagnostic_gh_hint.snap)
- [tests/snapshots/integration__integration_tests__merge__merge_error_detached_head.snap](tests/snapshots/integration__integration_tests__merge__merge_error_detached_head.snap)
- [tests/snapshots/integration__integration_tests__post_start_commands__invalid_toml.snap](tests/snapshots/integration__integration_tests__post_start_commands__invalid_toml.snap)
- [tests/snapshots/integration__integration_tests__push__push_error_not_fast_forward.snap](tests/snapshots/integration__integration_tests__push__push_error_not_fast_forward.snap)
- [tests/snapshots/integration__integration_tests__security__branch_name_with_cd_directive_not_executed.snap](tests/snapshots/integration__integration_tests__security__branch_name_with_cd_directive_not_executed.snap)
- [tests/snapshots/integration__integration_tests__security__error_message_with_directive_not_executed.snap](tests/snapshots/integration__integration_tests__security__error_message_with_directive_not_executed.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_create_existing_error.snap](tests/snapshots/integration__integration_tests__switch__switch_create_existing_error.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_error_missing_directory.snap](tests/snapshots/integration__integration_tests__switch__switch_error_missing_directory.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_previous_branch_no_history.snap](tests/snapshots/integration__integration_tests__switch__switch_previous_branch_no_history.snap)

</details>



This page documents the error handling architecture in worktrunk: the typed error hierarchy, how errors propagate through the system, exit code semantics, and special handling for hooks and silent errors.

## Error Type Hierarchy

Worktrunk uses a multi-tier error system that separates domain errors (structured, testable) from semantic errors (exit codes, silent failures).

### Natural Language to Code Entity Mapping: Error Types
The following diagram maps error concepts to the specific Rust types and variants used in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Domain["Domain Logic Errors"]
        Semantic["Process/Shell Control"]
        Execution["Command Failures"]
    end

    subgraph "Code Entity Space"
        GitError["GitError (enum)"]
        WorktrunkError["WorktrunkError (enum)"]
        CommandError["CommandError (struct)"]
        HookError["HookErrorWithHint (struct)"]
    end

    Domain --> GitError
    Semantic --> WorktrunkError
    Execution --> CommandError
    Execution --> HookError

    subgraph "GitError Variants"
        GE1["GitError::DetachedHead"]
        GE2["GitError::UncommittedChanges"]
        GE3["GitError::BranchAlreadyExists"]
        GE4["GitError::RebaseConflict"]
    end

    subgraph "WorktrunkError Variants"
        WE1["WorktrunkError::ExitCode { code }"]
        WE2["WorktrunkError::Silent"]
        WE3["WorktrunkError::ChildProcessExited { code, signal }"]
    end

    GitError --- GE1
    GitError --- GE2
    GitError --- GE3
    GitError --- GE4

    WorktrunkError --- WE1
    WorktrunkError --- WE2
    WorktrunkError --- WE3
```
**Sources:** [src/git/error.rs:41-87](), [src/git/error.rs:182-200](), [src/git/error.rs:459-473](), [src/git/error.rs:475-485]()

### GitError - Domain Errors
`GitError` is a typed enum representing domain-specific error conditions. Each variant stores data needed to construct a user-facing error message. The enum implements `std::fmt::Display` for single-line labels and `Diagnostic` for rich terminal output [src/git/error.rs:16-22]().

| Variant | Purpose | Key Fields |
|---------|---------|------------|
| `DetachedHead` | Operation requires being on a branch | `action: Option<String>` |
| `UncommittedChanges` | Working tree must be clean | `action, branch: Option<String>` |
| `BranchAlreadyExists` | Branch name collision | `branch: String` |
| `InvalidReference` | Branch/ref not found | `reference: String` |
| `RebaseConflict` | Rebase encountered conflicts | `target_branch, git_output: String` |
| `WorktreeMissing` | Worktree directory gone | `branch: String` |

**Sources:** [src/git/error.rs:24-437]()

### WorktrunkError - Semantic Errors
`WorktrunkError` handles errors that require special control flow rather than standard display.
- `ExitCode`: Propagates specific exit codes without additional messages [src/git/error.rs:461-462]().
- `Silent`: Suppresses all output, used when an error was already reported [src/git/error.rs:463-464]().
- `ChildProcessExited`: Captures exit status and signal information from subprocesses [src/git/error.rs:469-472]().

**Sources:** [src/git/error.rs:459-473]()

## Error Propagation and Extraction

Worktrunk extends `anyhow::Error` with the `ErrorExt` trait to provide unified access to diagnostic rendering and exit code extraction.

```mermaid
sequenceDiagram
    participant Repo as Repository/WorkingTree
    participant Cmd as Command Implementation
    participant Anyhow as anyhow::Error
    participant Main as main.rs

    Repo->>Repo: git command fails
    Repo->>Anyhow: wrap CommandError or GitError
    Repo-->>Cmd: return Err(anyhow::Error)
    Cmd-->>Main: return Err(anyhow::Error)

    Note over Main: Error Processing (ErrorExt)
    Main->>Anyhow: err.exit_code()
    Main->>Anyhow: err.render_diagnostic()
    
    alt is Diagnostic
        Main->>Main: print rich styled block
    else is generic
        Main->>Main: print err.to_string()
    end

    Main->>Main: process::exit(code)
```
**Sources:** [src/git/error.rs:100-148](), [src/git/error.rs:711-724]()

### Key Extension Methods (`ErrorExt`)
- `render_diagnostic()`: Walks the error chain looking for the first `Diagnostic` implementation and returns the rich styled block [src/git/error.rs:111-115]().
- `display_message()`: Returns captured stderr/stdout if a `CommandError` exists in the chain; otherwise falls back to `Display` [src/git/error.rs:129-130]().
- `exit_code()`: Extracts a propagatable exit code, looking through `HookErrorWithHint` and `WorktrunkError` variants [src/git/error.rs:134-135]().
- `interrupt_signal()`: Implements the Ctrl-C cancellation policy by detecting signal-derived failures [src/git/error.rs:147-148]().

**Sources:** [src/git/error.rs:100-148]()

## Command and Hook Failures

### CommandError
When a buffered git command fails (via `Repository::run_command` or `WorkingTree::run_command`), it returns a `CommandError` [src/git/error.rs:182-200]().
- **program**: The binary name (e.g., "git") [src/git/error.rs:184]().
- **args**: The arguments passed to the command [src/git/error.rs:186]().
- **stdout/stderr**: Captured output buffers [src/git/error.rs:191-193]().
- **exit_info**: Human-readable exit status (e.g., "exit code 128") [src/git/error.rs:188]().

**Sources:** [src/git/error.rs:182-212](), [src/git/repository/working_tree.rs:13-14]()

### Hook Hint Wrapping
The `add_hook_skip_hint` function wraps an existing error with a `HookErrorWithHint` to provide the user with a specific instruction on how to bypass the failure (e.g., using `--no-verify`) [src/git/error.rs:487-521]().

```rust
// Example implementation pattern
pub fn add_hook_skip_hint(err: anyhow::Error) -> anyhow::Error {
    HookErrorWithHint {
        error: err,
        hint: "To skip hooks, pass --no-verify".into(),
    }.into()
}
```
**Sources:** [src/git/error.rs:487-521]()

## Exit Code Extraction Logic

The system follows a specific hierarchy when determining the final process exit code:

1.  **Interrupt Signals**: If `interrupt_signal()` returns a value, the exit code is `128 + signal` [src/git/error.rs:141-143]().
2.  **Explicit Exit Codes**: If a `WorktrunkError::ExitCode` or `WorktrunkError::ChildProcessExited` is found in the chain, its code is used [src/git/error.rs:134-135]().
3.  **Default**: Standard failures default to `1`.

**Sources:** [src/git/error.rs:131-148](), [src/git/error.rs:459-473]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/running-tend/SKILL.md](.claude/skills/running-tend/SKILL.md)
- [.claude/skills/running-tend/references/nightly-cleaner.md](.claude/skills/running-tend/references/nightly-cleaner.md)
- [.github/.codecov.yaml](.github/.codecov.yaml)
- [.github/workflows/affected.yaml](.github/workflows/affected.yaml)
- [Taskfile.yaml](Taskfile.yaml)
- [dev/config.example.toml](dev/config.example.toml)
- [docs/content/claude-code.md](docs/content/claude-code.md)
- [docs/content/config.md](docs/content/config.md)
- [docs/content/hook.md](docs/content/hook.md)
- [docs/content/llm-commits.md](docs/content/llm-commits.md)
- [docs/static/llms.txt](docs/static/llms.txt)
- [plugins/worktrunk/.codex-plugin/plugin.json](plugins/worktrunk/.codex-plugin/plugin.json)
- [plugins/worktrunk/CLAUDE.md](plugins/worktrunk/CLAUDE.md)
- [plugins/worktrunk/README.md](plugins/worktrunk/README.md)
- [plugins/worktrunk/hooks/hooks.json](plugins/worktrunk/hooks/hooks.json)
- [plugins/worktrunk/skills/worktrunk/reference/claude-code.md](plugins/worktrunk/skills/worktrunk/reference/claude-code.md)
- [plugins/worktrunk/skills/worktrunk/reference/config.md](plugins/worktrunk/skills/worktrunk/reference/config.md)
- [plugins/worktrunk/skills/wt-switch-create/SKILL.md](plugins/worktrunk/skills/wt-switch-create/SKILL.md)
- [plugins/worktrunk/skills/wt-switch-create/rationale.md](plugins/worktrunk/skills/wt-switch-create/rationale.md)
- [skills/worktrunk/reference/claude-code.md](skills/worktrunk/reference/claude-code.md)
- [skills/worktrunk/reference/config.md](skills/worktrunk/reference/config.md)
- [skills/worktrunk/reference/hook.md](skills/worktrunk/reference/hook.md)
- [skills/worktrunk/reference/llm-commits.md](skills/worktrunk/reference/llm-commits.md)
- [skills/wt-switch-create/SKILL.md](skills/wt-switch-create/SKILL.md)
- [skills/wt-switch-create/rationale.md](skills/wt-switch-create/rationale.md)
- [src/cli/list.rs](src/cli/list.rs)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/commands/config/codex.rs](src/commands/config/codex.rs)
- [src/llm.rs](src/llm.rs)
- [src/output/commit_generation.rs](src/output/commit_generation.rs)
- [tests/snapshots/integration__integration_tests__config_show__plugins_codex_install.snap](tests/snapshots/integration__integration_tests__config_show__plugins_codex_install.snap)
- [tests/snapshots/integration__integration_tests__config_show__plugins_codex_uninstall.snap](tests/snapshots/integration__integration_tests__config_show__plugins_codex_uninstall.snap)
- [tests/snapshots/integration__integration_tests__help__help_config_create.snap](tests/snapshots/integration__integration_tests__help__help_config_create.snap)
- [tests/snapshots/integration__integration_tests__help__help_config_long.snap](tests/snapshots/integration__integration_tests__help__help_config_long.snap)
- [tests/snapshots/integration__integration_tests__help__help_config_plugins.snap](tests/snapshots/integration__integration_tests__help__help_config_plugins.snap)
- [tests/snapshots/integration__integration_tests__help__help_config_plugins_codex.snap](tests/snapshots/integration__integration_tests__help__help_config_plugins_codex.snap)

</details>



## Purpose and Scope

The LLM Integration system provides automatic commit message generation by interfacing with external LLM CLI tools. It prepares structured prompts from git diffs, manages template customization, applies intelligent diff filtering for large changes, and executes external commands to generate messages for both regular commits and squash operations. 

Beyond commit generation, worktrunk provides a rich AI agent plugin architecture supporting **Claude Code**, **Codex**, **OpenCode**, and **Gemini CLI**, enabling activity tracking, worktree isolation, and specialized statusline reporting.

## System Architecture

### Configuration Flow and Command Execution

```mermaid
graph TB
    UserConfig["UserConfig\n(config.rs)"]
    CommitGenConfig["CommitGenerationConfig\n(config.rs)\ncommand: Option<String>\ntemplate: Option<String>"]
    
    MergeCmd["wt merge\n(commands/merge.rs)"]
    CommitCmd["wt step commit\n(commands/commit.rs)"]
    SquashCmd["wt step squash\n(commands/squash.rs)"]
    
    GenCommit["generate_commit_message\n(llm.rs:428)"]
    GenSquash["generate_squash_message\n(llm.rs:536)"]
    
    BuildCommitPrompt["build_commit_prompt\n(llm.rs:490)"]
    BuildSquashPrompt["build_squash_prompt\n(llm.rs:583)"]
    
    BuildPrompt["build_prompt\n(llm.rs:373)"]
    PrepDiff["prepare_diff\n(llm.rs:171)"]
    
    ExecLLM["execute_llm_command\n(llm.rs:279)"]
    CmdShell["Cmd::new(command)\n.stdin_bytes(prompt)\n(shell_exec.rs)"]
    
    UserConfig --> CommitGenConfig
    CommitGenConfig --> GenCommit
    CommitGenConfig --> GenSquash
    
    MergeCmd --> GenSquash
    CommitCmd --> GenCommit
    SquashCmd --> GenSquash
    
    GenCommit --> BuildCommitPrompt
    GenSquash --> BuildSquashPrompt
    
    BuildCommitPrompt --> PrepDiff
    BuildSquashPrompt --> PrepDiff
    
    BuildCommitPrompt --> BuildPrompt
    BuildSquashPrompt --> BuildPrompt
    
    BuildPrompt --> ExecLLM
    ExecLLM --> CmdShell
```

**Sources**: [src/llm.rs:1-733](), [src/cli/mod.rs:1-197]()

### Template Context Construction

```mermaid
graph LR
    subgraph "Repository Data Collection"
        GitDiff["git diff --staged\n(Repository::run_command)"]
        GitStat["git diff --staged --stat"]
        Branch["current_worktree().branch()"]
        RecentCommits["recent_commit_subjects\n(Repository)"]
    end
    
    subgraph "TemplateContext Struct"
        TC["TemplateContext\n(llm.rs:188)\ngit_diff: &str\ngit_diff_stat: &str\nbranch: &str\nrecent_commits: Option\nrepo_name: &str\ncommit_details: Vec<CommitDetailValue>\ntarget_branch: Option"]
    end
    
    subgraph "Template Rendering"
        LoadTmpl["load_template\n(llm.rs:318)"]
        MinijinjaEnv["Environment::new()\ntemplate_from_str"]
        Render["tmpl.render(context)"]
    end
    
    GitDiff --> PreparedDiff["PreparedDiff\ndiff: String\nstat: String"]
    GitStat --> PreparedDiff
    
    PreparedDiff --> TC
    Branch --> TC
    RecentCommits --> TC
    
    TC --> Render
    LoadTmpl --> MinijinjaEnv
    MinijinjaEnv --> Render
    
    Render --> Prompt["Final Prompt String"]
```

**Sources**: [src/llm.rs:188-212](), [src/llm.rs:31-57](), [src/llm.rs:318-360](), [src/llm.rs:373-426]()

## Configuration

The `CommitGenerationConfig` structure defines LLM command and template settings.

| Field | Type | Purpose |
|-------|------|---------|
| `command` | `Option<String>` | External LLM CLI executable (e.g., `"llm"`, `"aichat"`, `"claude"`) |
| `template` | `Option<String>` | Inline commit message template (minijinja syntax) |
| `template_file` | `Option<String>` | **Deprecated**: File path to template |
| `squash_template` | `Option<String>` | Inline squash message template |
| `squash_template_file` | `Option<String>` | **Deprecated**: File path to squash template |

**Sources**: [docs/content/config.md:134-173](), [dev/config.example.toml:58-88]()

### Plugin Management
Worktrunk supports automated installation of plugins for various agents:
- **Claude Code**: `wt config plugins claude install` [src/cli/mod.rs:8]()
- **Codex**: `wt config plugins codex install` [src/cli/mod.rs:8]()
- **OpenCode**: `wt config plugins opencode install` [src/cli/mod.rs:9]()
- **Gemini**: Handled via `gemini extensions install` [docs/content/claude-code.md:49]()

## Template System

### Commit Detail Object
The system uses `CommitDetailValue` to wrap commit data for templates. It implements the `minijinja::Object` trait, providing `subject` and `body` properties while rendering as the `subject` by default to maintain backward compatibility [src/llm.rs:31-57]().

### Default Templates

#### DEFAULT_TEMPLATE
Used for regular commit messages. It instructs the LLM to write a concise subject line followed by a bulleted body.
- **Variables**: `{{ git_diff }}`, `{{ git_diff_stat }}`, `{{ branch }}`, `{{ repo }}`, `{{ recent_commits }}`.

**Sources**: [src/llm.rs:219-246]()

#### DEFAULT_SQUASH_TEMPLATE
Used for squash operations during `wt merge`.
- **Additional Variables**: `{{ commit_details }}` (list of squashed commit objects), `{{ target_branch }}` (e.g., `main`).

**Sources**: [src/llm.rs:251-275]()

## Diff Processing Pipeline

Large diffs are filtered to stay within LLM context windows using a strict byte budget.

| Constant | Value | Purpose |
|----------|-------|---------|
| `DIFF_BUDGET` | 100,000 bytes | Total byte limit for prompt diffs [src/llm.rs:137]() |
| `MAX_LINES_PER_FILE` | 50 | Max lines per file once budget is exceeded [src/llm.rs:140]() |
| `MAX_LINE_LEN` | 500 bytes | Max length per line to prevent minified file blowup [src/llm.rs:146]() |
| `STAT_MAX_LINES` | 200 | Max lines for the diffstat [src/llm.rs:151]() |
| `MAX_SQUASH_COMMITS` | 200 | Limit on number of commits in squash prompt [src/llm.rs:158]() |
| `LOCK_FILE_PATTERNS` | `.lock`, etc. | Filtered when diff is too large [src/llm.rs:161]() |

### Truncation Logic
The `truncate_diff_section` function preserves diff headers (up to the first `@@` line) while truncating content lines to `MAX_LINE_LEN` and limiting the total count to `MAX_LINES_PER_FILE` [src/llm.rs:144-168]().

**Sources**: [src/llm.rs:133-168]()

## AI Agent Integration Features

### Activity Tracking
Plugins for Claude Code, Codex, OpenCode, and Gemini track active sessions. This manifests in `wt list` as:
- 🤖: Agent is currently working.
- 💬: Agent is idle/waiting.

These are stored in the git config under `worktrunk.state.<branch>.marker` [docs/content/claude-code.md:95]().

**Sources**: [docs/content/claude-code.md:64-87]()

### Claude Code Statusline
The `wt list statusline --format=claude-code` command provides a high-density status string for agent UIs.

**Implementation Details**:
- **Rate Limit Prediction**: Uses a Brownian-with-drift model to predict if a user will hit 5-hour or 7-day limits based on current `used_percentage` and `resets_at` [src/commands/statusline.rs:155-212]().
- **Moon Phase Gauge**: Visualizes context window usage (🌕 to 🌑) [docs/content/claude-code.md:112-114]().

**Sources**: [src/commands/statusline.rs:27-250]()

### Worktree Isolation (Claude Code)
The Claude plugin intercepts agent worktree creation. Instead of standard `git worktree add`, it routes through `wt switch --create`, ensuring that agent-created worktrees follow the project's naming conventions and trigger lifecycle hooks [docs/content/claude-code.md:114-117]().

## Command Execution

The `execute_llm_command` function:
1. Wraps the command in the appropriate system shell (`sh -c` or `powershell -Command`) [src/llm.rs:68-89]().
2. Pipes the rendered prompt into the command's `stdin` via `worktrunk::shell_exec::Cmd` [src/llm.rs:279-316]().
3. Captures `stdout` as the generated message.

If the command fails, worktrunk provides a reproduction string (e.g., `wt step commit --show-prompt | llm ...`) formatted by `format_reproduction_command` [src/llm.rs:112-128]().

**Sources**: [src/llm.rs:68-128](), [src/llm.rs:279-316]()

---

# Page: Shell Integration Deep Dive

# Shell Integration Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nix/home-manager-module.nix](nix/home-manager-module.nix)
- [src/commands/configure_shell.rs](src/commands/configure_shell.rs)
- [src/output/shell_integration.rs](src/output/shell_integration.rs)
- [src/shell/detection.rs](src/shell/detection.rs)
- [src/shell/mod.rs](src/shell/mod.rs)
- [src/shell/paths.rs](src/shell/paths.rs)
- [src/shell/snapshots/worktrunk__shell__tests__init_nu.snap](src/shell/snapshots/worktrunk__shell__tests__init_nu.snap)
- [src/shell/utils.rs](src/shell/utils.rs)
- [templates/bash.sh](templates/bash.sh)
- [templates/fish.fish](templates/fish.fish)
- [templates/nushell.nu](templates/nushell.nu)
- [templates/powershell.ps1](templates/powershell.ps1)
- [templates/zsh.zsh](templates/zsh.zsh)
- [tests/integration_tests/approval_pty.rs](tests/integration_tests/approval_pty.rs)
- [tests/integration_tests/configure_shell.rs](tests/integration_tests/configure_shell.rs)
- [tests/integration_tests/shell_integration_prompt.rs](tests/integration_tests/shell_integration_prompt.rs)
- [tests/snapshots/integration__integration_tests__init__init_bash.snap](tests/snapshots/integration__integration_tests__init__init_bash.snap)
- [tests/snapshots/integration__integration_tests__init__init_fish.snap](tests/snapshots/integration__integration_tests__init__init_fish.snap)
- [tests/snapshots/integration__integration_tests__init__init_zsh.snap](tests/snapshots/integration__integration_tests__init__init_zsh.snap)

</details>



## Purpose and Scope

This page provides a comprehensive technical explanation of how Worktrunk's shell integration works end-to-end, from installation to runtime execution. It covers the directive file protocol, shell wrapper functions, and completion system that enable the CLI to change the parent shell's directory.

For installation procedures and user-facing documentation, see [Installation System](#5.1). For specific implementation details of individual shells, see [Shell-Specific Implementations](#5.3).

## The Core Problem

Unix and Windows impose a fundamental constraint: **child processes cannot modify parent process state**. When you run `wt switch branch`, the `wt` binary executes as a child process of your shell. It can compute the target worktree path, but cannot execute `cd` in the parent shell to change its working directory.

Traditional solutions include:
- `cd $(command)` - requires knowing the destination beforehand, breaks on errors.
- Shell aliases - limited to simple command wrapping, can't handle complex logic.
- **Directive files** (Worktrunk's approach) - the binary writes shell commands to temporary files, and the parent shell wrapper sources them upon binary exit.

Sources: [src/output/shell_integration.rs:5-15](), [templates/bash.sh:38-41]()

## Architecture Overview

The shell integration system consists of components that work together to enable directory changes and lazy completions. The `wt config shell install` command orchestrates the setup by detecting the user's shell and writing the appropriate wrapper.

### Integration Component Map

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCmd["'wt switch feature'"]
        Install["'wt config shell install'"]
        Complete["'wt <TAB>'"]
    end

    subgraph "Code Entity Space"
        Binary["wt (Binary)"]
        Wrapper["wt() (Shell Function)"]
        Scanner["scan_shell_configs()"]
        Installer["handle_configure_shell()"]
        LazyComp["_wt_lazy_complete()"]
        ClapComp["_clap_dynamic_completer_wt"]
    end

    UserCmd --> Wrapper
    Install --> Installer
    Installer --> Scanner
    Scanner -.-> Wrapper
    
    Wrapper -- "Sets Env" --> Binary
    Binary -- "Writes" --> CDFile["WORKTRUNK_DIRECTIVE_CD_FILE"]
    Binary -- "Writes" --> ExecFile["WORKTRUNK_DIRECTIVE_EXEC_FILE"]
    CDFile -. "Read by" .-> Wrapper
    ExecFile -. "Sourced by" .-> Wrapper
    
    Complete --> LazyComp
    LazyComp -- "COMPLETE=shell" --> Binary
    Binary -- "Generates" --> ClapComp
    ClapComp --> UserCmd
```

**Sources:** [src/commands/configure_shell.rs:115-127](), [src/output/shell_integration.rs:77-80](), [templates/zsh.zsh:60-79](), [templates/bash.sh:79]()

## The Directive Passing Protocol

The directive protocol is the core mechanism that allows the binary to communicate shell commands back to the parent shell. Worktrunk uses a **split directive** approach, separating directory changes from arbitrary execution (like hooks).

### Protocol Flow

```mermaid
sequenceDiagram
    participant Shell as Shell (Parent)
    participant Wrapper as wt() Function
    participant Binary as wt Binary
    participant CDFile as CD Temp File
    participant ExecFile as Exec Temp File

    Shell->>Wrapper: wt switch feature
    Wrapper->>CDFile: mktemp
    Wrapper->>ExecFile: mktemp
    Note over Wrapper: Sets WORKTRUNK_DIRECTIVE_CD_FILE & EXEC_FILE
    Wrapper->>Binary: Execute wt
    Binary->>CDFile: Write: /path/to/worktree
    Binary->>ExecFile: Write: source hooks.sh (if any)
    Binary-->>Wrapper: Exit code 0
    Wrapper->>CDFile: builtin cd (read path)
    Wrapper->>ExecFile: source/eval (execute shell)
    Wrapper->>CDFile: rm -f
    Wrapper->>ExecFile: rm -f
```

### Environment Variables

The binary reads two environment variables to determine where to write directives:

| Variable | Purpose | Binary Logic |
|----------|---------|--------------|
| `WORKTRUNK_DIRECTIVE_CD_FILE` | Target directory path | Writes raw path string (no escaping) |
| `WORKTRUNK_DIRECTIVE_EXEC_FILE` | Shell commands | Writes escaped shell code (e.g. for hooks) |

**Sources:** [templates/bash.sh:73-79](), [templates/fish.fish:67](), [templates/zsh.zsh:76-87]()

## Shell Wrapper Function

Each shell has a wrapper function that intercepts calls to `wt`. The function name matches the command name (typically `wt`), though users can customize this via the `--cmd` flag during installation.

### Common Logic Pattern

All wrapper functions follow this pattern:
1. **Source/Binary Selection**: Detects if it should use `cargo run` (via `--source`) or the installed binary. [templates/bash.sh:29-36]()
2. **Completion Bypass**: If `COMPLETE` is set, it calls the binary directly to avoid recursion. [templates/bash.sh:68-71]()
3. **Directive Setup**: Creates temp files via `mktemp`. [templates/zsh.zsh:77-78]()
4. **Execution**: Runs the binary with directive env vars set. [templates/powershell.ps1:34-37]()
5. **Post-Processing**: 
    - `cd` to the path in the CD file using `builtin cd` (to bypass aliases like zoxide). [templates/bash.sh:79]()
    - `source` or `eval` the content of the Exec file. [templates/fish.fish:67]()
6. **Cleanup**: Deletes temp files regardless of success/failure. [templates/powershell.ps1:71-74]()

### Shell-Specific Variations

| Shell | CD Method | Exec Method | Key Trait |
|-------|-----------|-------------|-----------|
| **Bash** | `builtin cd -- "$(<"$cd_file")"` | `source "$exec_file"` | POSIX compatibility [templates/bash.sh:79]() |
| **Zsh** | `builtin cd -- "$(<"$cd_file")"` | `source "$exec_file"` | `zstyle` for single-column completions [templates/zsh.zsh:89-93]() |
| **Fish** | `builtin cd -- "$target"` | `eval $directive` | `string collect` for directive reading [templates/fish.fish:67]() |
| **Nu** | `cd $target_dir` | `^sh -c $script` | Split `list` (streaming) vs others (buffered) [templates/nushell.nu:87-140]() |
| **Pwsh** | `Set-Location -LiteralPath $target` | `Invoke-Expression $script` | Simple function (no `CmdletBinding`) [templates/powershell.ps1:13-19]() |

## Completion System

Worktrunk uses **lazy completion loading** to ensure zero impact on shell startup time. The heavy work of generating completions via `clap` only happens when the user actually requests them.

### Lazy Loading Sequence

1. **Registration**: The init script registers a "lazy" function (e.g., `_wt_lazy_complete`) with the shell's completion engine. [templates/bash.sh:79](), [templates/zsh.zsh:94]()
2. **First Trigger**: When the user hits TAB for the first time, the lazy function executes. [templates/zsh.zsh:94]()
3. **Generation**: The lazy function calls `COMPLETE=shell` (e.g., `COMPLETE=zsh`) and `WORKTRUNK_COMPLETE_NAME="wt"` to generate the full completion script. [templates/zsh.zsh:94]()
4. **Evaluation**: The shell `eval`s the generated script, which defines the real completer (e.g., `_clap_dynamic_completer_wt`). [templates/zsh.zsh:94]()
5. **Delegation**: The lazy function passes the current request to the newly defined real completer. [templates/zsh.zsh:94]()

**Sources:** [templates/bash.sh:79](), [templates/zsh.zsh:94](), [templates/nushell.nu:7-29]()

## WORKTRUNK_BIN and Testing

The `WORKTRUNK_BIN` environment variable allows the wrapper to target a specific binary instead of whatever is in `PATH`. This is critical for:
- Testing development builds (`cargo run`) without installing them globally. [templates/bash.sh:56]()
- Integration tests where the binary is in a temporary directory. [tests/snapshots/integration__integration_tests__init__init_zsh.snap:55]()

**Sources:** [templates/bash.sh:52-57](), [templates/fish.fish:65-67](), [templates/powershell.ps1:22-26]()

## Integration Detection and Maintenance

Worktrunk provides tools to manage the lifecycle of these integrations:

- **Config Scanning**: `scan_shell_configs` identifies which shells are currently integrated by looking for the `wt config shell init` marker or dedicated wrapper files. [src/commands/configure_shell.rs:115-127]()
- **Legacy Cleanup**: The system automatically detects and cleans up legacy integration files, such as the old Fish `conf.d/wt.fish` location. [src/commands/configure_shell.rs:126]()
- **Uninstall**: `wt config shell uninstall` performs a heuristic-based cleanup of shell RC files, removing the `eval` lines it previously added. [src/commands/configure_shell.rs:25-39]()

**Sources:** [src/commands/configure_shell.rs:41-48](), [src/commands/configure_shell.rs:167-173](), [src/output/shell_integration.rs:77-80]()

---

# Page: Installation System

# Installation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/configure_shell.rs](src/commands/configure_shell.rs)
- [src/output/shell_integration.rs](src/output/shell_integration.rs)
- [src/shell/detection.rs](src/shell/detection.rs)
- [src/shell/mod.rs](src/shell/mod.rs)
- [src/shell/paths.rs](src/shell/paths.rs)
- [src/shell/utils.rs](src/shell/utils.rs)
- [tests/integration_tests/approval_pty.rs](tests/integration_tests/approval_pty.rs)
- [tests/integration_tests/configure_shell.rs](tests/integration_tests/configure_shell.rs)
- [tests/integration_tests/shell_integration_prompt.rs](tests/integration_tests/shell_integration_prompt.rs)
- [tests/snapshots/integration__integration_tests__config_show__config_show_full_command_not_found.snap](tests/snapshots/integration__integration_tests__config_show__config_show_full_command_not_found.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_full_not_configured.snap](tests/snapshots/integration__integration_tests__config_show__config_show_full_not_configured.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_github_remote.snap](tests/snapshots/integration__integration_tests__config_show__config_show_github_remote.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_gitlab_remote.snap](tests/snapshots/integration__integration_tests__config_show__config_show_gitlab_remote.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_no_project_config.snap](tests/snapshots/integration__integration_tests__config_show__config_show_no_project_config.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_outside_git_repo.snap](tests/snapshots/integration__integration_tests__config_show__config_show_outside_git_repo.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_partial_shell_config_shows_hint.snap](tests/snapshots/integration__integration_tests__config_show__config_show_partial_shell_config_shows_hint.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_warns_unknown_project_keys.snap](tests/snapshots/integration__integration_tests__config_show__config_show_warns_unknown_project_keys.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_warns_unknown_user_keys.snap](tests/snapshots/integration__integration_tests__config_show__config_show_warns_unknown_user_keys.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_with_project_config.snap](tests/snapshots/integration__integration_tests__config_show__config_show_with_project_config.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_zsh_compinit_correct_order.snap](tests/snapshots/integration__integration_tests__config_show__config_show_zsh_compinit_correct_order.snap)
- [tests/snapshots/integration__integration_tests__config_show__config_show_zsh_compinit_warning.snap](tests/snapshots/integration__integration_tests__config_show__config_show_zsh_compinit_warning.snap)

</details>



## Purpose and Scope

The Installation System automates the process of adding shell integration to user shell configuration files. It detects available shells, locates their configuration files, and writes the necessary integration code to enable the `wt` wrapper function and tab completions.

This page covers the `wt config shell install` and `wt config shell uninstall` commands. For the generated shell integration code itself, see [Directive Passing Protocol]() and [Shell-Specific Implementations](). For completion generation, see [Lazy Completion System]().

## Installation Command Structure

The installation system is managed by `handle_configure_shell` [src/commands/configure_shell.rs:722-835](). It coordinates shell detection, user prompting, and file modification. The entry point for the subcommand is `wt config shell install`.

### Code to Entity Mapping: Installation

```mermaid
graph TB
    subgraph "Command Entry [src/commands/configure_shell.rs]"
        Install["handle_configure_shell()"]
    end
    
    subgraph "Detection Phase [src/shell/mod.rs]"
        Scan["scan_shell_configs()"]
        Locate["Shell::config_paths()"]
        Detect["is_shell_integration_line()"]
    end

    subgraph "Execution Phase [src/commands/configure_shell.rs]"
        Prompt["prompt_for_install()"]
        Write["apply_confirmed_shell_config()"]
        Cleanup["collect_legacy_cleanups()"]
    end
    
    Install --> Scan
    Scan --> Locate
    Scan --> Detect
    Scan --> Prompt
    Prompt --> Write
    Write --> Cleanup
```

**Sources:** [src/commands/configure_shell.rs:722-835](), [src/shell/mod.rs:142-145](), [src/shell/detection.rs:87-89]()

## Shell Configuration File Detection

The system detects shell configuration files based on standard locations and environment variables. The detection logic is encapsulated in the `Shell` enum [src/shell/mod.rs:61-71]() and the `paths` module [src/shell/paths.rs:1-183]().

| Shell | Primary Location | Logic |
|-------|-----------------|-------|
| **Bash** | `~/.bashrc`, `~/.bash_profile` | Checks for existence in home directory [src/shell/paths.rs:231-252]() |
| **Zsh** | `~/.zshrc` | Respects `$ZDOTDIR` if set [src/shell/paths.rs:210-229]() |
| **Fish** | `~/.config/fish/functions/wt.fish` | Uses `functions/` for the wrapper and `completions/` for tab-complete [src/shell/mod.rs:156-162]() |
| **Nushell** | `<data-dir>/vendor/autoload/wt.nu` | Queries `nu` for `$nu.vendor-autoload-dirs` [src/shell/paths.rs:61-93]() |
| **PowerShell** | `$PROFILE` | Resolves profile paths for both PowerShell Core and Desktop [src/shell/paths.rs:185-208]() |

The `is_installed()` method [src/shell/mod.rs:108-136]() determines if a shell binary is available in the system `$PATH` before attempting configuration, suppressing "Skipped" entries for shells not present on the system.

**Sources:** [src/shell/mod.rs:108-136](), [src/shell/paths.rs:61-93](), [src/shell/paths.rs:185-208](), [src/shell/mod.rs:156-162]()

## Installation Flow

### Integration Pattern Detection

The system identifies existing installations using `is_shell_integration_line` [src/shell/detection.rs:87-89](). It looks for the `config shell init` invocation while carefully avoiding false positives from other binaries (e.g., distinguishing `wt` from `git-wt`).

**Detection Strategy:**
- **POSIX (Bash/Zsh):** Matches `eval "$(wt config shell init ...)"` while excluding `git ` prefixes [src/shell/detection.rs:42-55]().
- **Comment Handling:** The `line_code_portion` function [src/shell/detection.rs:98-109]() strips trailing comments to ensure detection only reads active shell code.
- **Word Boundaries:** Uses word boundary checks to avoid matching unrelated commands like `newt` [src/shell/detection.rs:63-64]().

```mermaid
flowchart TD
    Start["wt config shell install"] --> Scan["scan_shell_configs()"]
    Scan --> CheckExist["is_shell_integration_line()"]
    
    CheckExist -->|Match Found| StateExist["ConfigAction::AlreadyExists"]
    CheckExist -->|No Match| StateMissing["ConfigAction::WouldAdd / WouldCreate"]
    
    StateMissing --> Prompt{"prompt_for_install()"}
    Prompt -->|Confirmed| Execute["apply_confirmed_shell_config()"]
    Prompt -->|Dry Run| Display["format_with_gutter() preview"]
    
    Execute --> Migration["collect_legacy_cleanups()"]
```

**Sources:** [src/shell/detection.rs:87-89](), [src/shell/detection.rs:98-109](), [src/commands/configure_shell.rs:722-835]()

### Writing Integration Code

For **eval-based shells** (Bash, Zsh, PowerShell), the system appends the `config_line()` [src/shell/mod.rs:168-190]() to the end of the detected RC file.

For **wrapper-based shells** (Fish, Nushell), the system writes a complete file. 
- **Fish:** Creates `functions/wt.fish` containing the function definition and `completions/wt.fish` for completions [src/shell/mod.rs:156-166]().
- **Nushell:** Writes to the `vendor/autoload` directory, preferring the path reported by `nu` [src/shell/paths.rs:113-127]().

**Sources:** [src/shell/mod.rs:95-97](), [src/shell/mod.rs:168-190](), [src/shell/paths.rs:113-127]()

## Legacy Cleanup and Migrations

The installation system automatically cleans up "stranded" or deprecated configuration files from older versions of worktrunk:

1. **Fish Migration:** Moves integration from `conf.d/wt.fish` to `functions/wt.fish` to avoid PATH ordering issues (Issue #566) [src/shell/mod.rs:152-154]().
2. **Nushell Migration:** Moves files from `<config-dir>/vendor/autoload` to `<data-dir>/vendor/autoload` as the former is not actually autoloaded by Nushell (Issue #2878) [src/shell/paths.rs:129-154]().

The `WRAPPER_MARKER` [src/commands/configure_shell.rs:169]() and `COMPLETION_MARKER` [src/commands/configure_shell.rs:172]() strings are used to identify worktrunk-managed files, ensuring the system only deletes files it owns.

**Sources:** [src/shell/mod.rs:152-154](), [src/shell/paths.rs:129-154](), [src/commands/configure_shell.rs:169-172]()

## Zsh Completion System Validation

For **Zsh**, the system checks if `compinit` is active using `probe_zsh_compdef` [src/shell/utils.rs:24-25](). This is done by checking the shell environment for the `compdef` function.

If `compinit` is missing, a warning is displayed advising the user to add `autoload -Uz compinit && compinit` to their `.zshrc` before the worktrunk integration line [src/output/shell_integration.rs:106-107]().

**Sources:** [src/shell/utils.rs:24-25](), [src/output/shell_integration.rs:106-107](), [tests/integration_tests/configure_shell.rs:49-50]()

## Dry-Run Mode

When `--dry-run` is passed, the system performs the full scan but stops before writing to disk. It sets the `ConfigAction` to `WouldAdd` or `WouldCreate` [src/commands/configure_shell.rs:142-143]().

It uses `format_with_gutter` to display a preview of the changes [src/commands/configure_shell.rs:10](). Added lines are prefixed with `+` in the gutter, and existing files are shown with line numbers. This allows users to verify exactly what will be appended to their `.bashrc` or `.zshrc`.

**Sources:** [src/commands/configure_shell.rs:142-143](), [src/commands/configure_shell.rs:10]()

## Uninstallation Process

The `wt config shell uninstall` command reverses the installation.

### Code to Entity Mapping: Uninstallation

```mermaid
graph LR
    subgraph "Uninstall Logic [src/commands/configure_shell.rs]"
        ScanU["scan_uninstall()"]
        Result["UninstallResult::apply()"]
        RemoveFile["remove_config_file()"]
        RemoveLines["uninstall_previewed_lines()"]
    end

    subgraph "Detection [src/shell/detection.rs]"
        Permissive["is_shell_integration_line_for_uninstall_any_cmd()"]
    end

    ScanU --> Permissive
    ScanU --> Result
    Result --> RemoveFile
    Result --> RemoveLines
```

1. **Scan:** `scan_uninstall` [src/commands/configure_shell.rs:465-546]() locates files containing worktrunk patterns.
2. **Detection:** Uses `is_shell_integration_line_for_uninstall_any_cmd` [src/shell/detection.rs:141-145](), which is command-agnostic to catch lines installed under any binary name (`wt`, `git-wt`, etc.).
3. **Removal:**
   - For **Bash/Zsh/PowerShell**, it reads the file and filters out the matching lines [src/commands/configure_shell.rs:555-582]().
   - For **Fish/Nushell**, it deletes the wrapper and completion files from their respective directories [src/commands/configure_shell.rs:99-105]().

**Sources:** [src/commands/configure_shell.rs:465-546](), [src/shell/detection.rs:141-145](), [src/commands/configure_shell.rs:555-582](), [src/commands/configure_shell.rs:99-105]()

## Diagnostics and Status

The `wt config show` command provides diagnostic visibility into the installation state. It reports:
- **Active Status:** Whether the shell wrapper is currently intercepting commands via the `WORKTRUNK_DIRECTIVE_CD_FILE` mechanism [src/output/shell_integration.rs:55-63]().
- **Configured Status:** Whether the files on disk contain the necessary integration lines [src/shell/detection.rs:68-71]().
- **Hint Counters:** Tracks how many times a user has been prompted to install integration via `SHELL_INTEGRATION_HINT` [src/output/shell_integration.rs:85-115]().

**Sources:** [src/output/shell_integration.rs:55-63](), [src/output/shell_integration.rs:85-115](), [src/shell/detection.rs:68-71]()

---

# Page: Directive Passing Protocol

# Directive Passing Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/configure_shell.rs](src/commands/configure_shell.rs)
- [src/output/global.rs](src/output/global.rs)
- [src/output/mod.rs](src/output/mod.rs)
- [src/output/shell_integration.rs](src/output/shell_integration.rs)
- [src/shell/detection.rs](src/shell/detection.rs)
- [src/shell/mod.rs](src/shell/mod.rs)
- [src/shell/paths.rs](src/shell/paths.rs)
- [src/shell/utils.rs](src/shell/utils.rs)
- [tests/integration_tests/approval_pty.rs](tests/integration_tests/approval_pty.rs)
- [tests/integration_tests/configure_shell.rs](tests/integration_tests/configure_shell.rs)
- [tests/integration_tests/directives.rs](tests/integration_tests/directives.rs)
- [tests/integration_tests/security.rs](tests/integration_tests/security.rs)
- [tests/integration_tests/shell_integration_prompt.rs](tests/integration_tests/shell_integration_prompt.rs)
- [tests/snapshots/integration__integration_tests__merge__merge_error_detached_head.snap](tests/snapshots/integration__integration_tests__merge__merge_error_detached_head.snap)
- [tests/snapshots/integration__integration_tests__post_start_commands__invalid_toml.snap](tests/snapshots/integration__integration_tests__post_start_commands__invalid_toml.snap)
- [tests/snapshots/integration__integration_tests__push__push_error_not_fast_forward.snap](tests/snapshots/integration__integration_tests__push__push_error_not_fast_forward.snap)
- [tests/snapshots/integration__integration_tests__security__branch_name_with_cd_directive_not_executed.snap](tests/snapshots/integration__integration_tests__security__branch_name_with_cd_directive_not_executed.snap)
- [tests/snapshots/integration__integration_tests__security__error_message_with_directive_not_executed.snap](tests/snapshots/integration__integration_tests__security__error_message_with_directive_not_executed.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_create_existing_error.snap](tests/snapshots/integration__integration_tests__switch__switch_create_existing_error.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_error_missing_directory.snap](tests/snapshots/integration__integration_tests__switch__switch_error_missing_directory.snap)
- [tests/snapshots/integration__integration_tests__switch__switch_previous_branch_no_history.snap](tests/snapshots/integration__integration_tests__switch__switch_previous_branch_no_history.snap)

</details>



## Purpose and Scope

The **Directive Passing Protocol** is the file-based communication mechanism that enables the `wt` binary to instruct its parent shell to execute commands (like `cd`) after the binary exits. This protocol solves the fundamental subprocess limitation: a child process cannot modify its parent's environment or working directory [src/output/global.rs:1-7]().

This document covers:
- The technical problem solved by directive passing [src/output/global.rs:1-7]().
- The protocol's environment variables and file lifecycle [src/output/global.rs:11-25]().
- The transition from the legacy single-file protocol to the split-file mechanism [src/output/global.rs:39-41]().
- How directives are written by the binary and executed by each shell [src/output/mod.rs:20-25]().

## The Subprocess Problem

When a user runs `wt switch feature-branch`, the command must change the user's shell to that worktree's directory. This is impossible for a subprocess to perform directly because a child process cannot affect the parent's environment [src/output/global.rs:3-7]().

The directive passing protocol solves this by **inverting the control flow**: the binary writes shell commands to temporary files, then the shell wrapper function (installed via `wt config shell install`) executes those commands in the parent shell's context after `wt` exits [src/output/global.rs:13-25]().

### Protocol Entities and Data Flow

The following diagram bridges the natural language concepts of "directives" to the specific environment variables and code entities used in the protocol.

```mermaid
graph TD
    subgraph "Code Entity Space"
        ENV_CD["DIRECTIVE_CD_FILE_ENV_VAR<br/>(WORKTRUNK_DIRECTIVE_CD_FILE)"]
        ENV_EXEC["DIRECTIVE_EXEC_FILE_ENV_VAR<br/>(WORKTRUNK_DIRECTIVE_EXEC_FILE)"]
        ENV_LEGACY["RETIRED_DIRECTIVE_FILE_ENV_VAR<br/>(WORKTRUNK_DIRECTIVE_FILE)"]
        OUTPUT_STATE["OutputState struct"]
        MODE["DirectiveMode enum"]
    end

    subgraph "Natural Language Space"
        CD["Directory Change Directive"]
        EXEC["Shell Execution Directive"]
        LEGACY["Legacy Protocol (Retired)"]
    end

    CD --> ENV_CD
    EXEC --> ENV_EXEC
    LEGACY --> ENV_LEGACY
    ENV_CD --> OUTPUT_STATE
    ENV_EXEC --> OUTPUT_STATE
    ENV_LEGACY --> MODE
    OUTPUT_STATE --> MODE
```
**Sources:** [src/output/global.rs:64-66](), [src/output/global.rs:96-115](), [src/output/global.rs:118-131]()

## Split-File Protocol

The protocol uses two separate files with different trust levels to enhance security and prevent command injection [src/output/global.rs:11-12]().

### 1. CD Directive File
*   **Env Var:** `WORKTRUNK_DIRECTIVE_CD_FILE` [src/output/global.rs:13-17]().
*   **Content:** A single raw path, written without prefixes or quotes [tests/integration_tests/directives.rs:17-18]().
*   **Execution:** The shell wrapper runs `cd -- "$(< file)"` [src/output/global.rs:13-17]().
*   **Trust:** High. Since there is no shell parsing of the file content, it is safe from injection [src/output/global.rs:14-17]().

### 2. EXEC Directive File
*   **Env Var:** `WORKTRUNK_DIRECTIVE_EXEC_FILE` [src/output/global.rs:19-24]().
*   **Content:** Arbitrary shell code [src/output/global.rs:19-20]().
*   **Execution:** The shell wrapper sources this file verbatim after the `cd` operation [src/output/global.rs:19-20]().
*   **Trust:** Low. This is how `wt switch --execute <cmd>` runs its payload in the user's interactive shell [src/output/global.rs:20-21]().

**Sources:** [src/output/global.rs:9-25](), [tests/integration_tests/directives.rs:16-20]()

## Directive Execution and Security

### The "Scrub" Mechanism
Because the `EXEC` file sources content verbatim, `wt` performs a **conservative scrub** of the `WORKTRUNK_DIRECTIVE_EXEC_FILE` environment variable from project-alias and foreground-hook child processes [src/output/global.rs:22-25](). This prevents a hook body authored in shared project config from injecting malicious shell code into the parent session [src/output/global.rs:23-25]().

User-source aliases (defined in the user's global config) pass the `EXEC` variable through because they are considered a trusted source [src/output/global.rs:28-31]().

### Implementation in Code

The `OutputState` struct manages which mode the binary is currently operating in based on the presence of environment variables [src/output/global.rs:118-131]().

```mermaid
sequenceDiagram
    participant Binary as wt Binary
    participant Handler as Output Handler (global.rs)
    participant File as Directive File

    Binary->>Handler: change_directory(new_path)
    Handler->>Handler: Resolve Symlinks (SymlinkMapping)
    Handler->>File: Write raw path to WORKTRUNK_DIRECTIVE_CD_FILE
    
    Binary->>Handler: execute(cmd_string)
    Note over Handler: Check DirectiveMode
    alt Split (Unscrubbed)
        Handler->>File: Write shell code to WORKTRUNK_DIRECTIVE_EXEC_FILE
    else Split (Scrubbed)
        Handler->>Handler: Emit Warning (EXEC_SCRUB_ISSUE_URL)
    else Interactive
        Handler->>Handler: Run command directly (no directive)
    end
```
**Sources:** [src/output/global.rs:72-77](), [src/output/global.rs:97-115](), [src/output/global.rs:153-158](), [src/output/mod.rs:41-46]()

## Legacy Compatibility

For users with older shell wrappers, the protocol detects a "Retired" state [src/output/global.rs:111-115]().

*   **Trigger:** Only `WORKTRUNK_DIRECTIVE_FILE` is set [src/output/global.rs:111-115]().
*   **Behavior:** `wt` refuses to write to the retired file and refuses to run `--execute` payloads to ensure security [tests/integration_tests/directives.rs:23-55]().
*   **Warning:** A diagnostic hint is emitted suggesting the user run `wt config shell install` to update the integration [src/output/shell_integration.rs:11-13]().

**Sources:** [src/output/global.rs:39-41](), [src/output/shell_integration.rs:59-62](), [tests/integration_tests/directives.rs:23-55]()

## Symlink Handling

The protocol includes a `SymlinkMapping` mechanism to ensure that if a user navigates into a repository via a symlink (e.g., `/workspace/project` -> `/mnt/wsl/workspace/project`), the `cd` directives preserve that logical path [src/output/global.rs:134-138]().

*   **Detection:** Computed by comparing `$PWD` (logical) against `std::env::current_dir()` (canonical) [src/output/global.rs:153-158]().
*   **Mapping:** Stores a `canonical_prefix` and `logical_prefix` [src/output/global.rs:141-143]().
*   **Usage:** When a `cd` directive is generated, the `to_logical_path` function translates the canonical path back to the user's logical symlink tree [src/output/global.rs:137-138]().

**Sources:** [src/output/global.rs:134-160]()

---

# Page: Shell-Specific Implementations

# Shell-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nix/home-manager-module.nix](nix/home-manager-module.nix)
- [plugins/worktrunk/skills/worktrunk/reference/shell-integration.md](plugins/worktrunk/skills/worktrunk/reference/shell-integration.md)
- [skills/worktrunk/reference/shell-integration.md](skills/worktrunk/reference/shell-integration.md)
- [src/git/reap.rs](src/git/reap.rs)
- [src/invocation.rs](src/invocation.rs)
- [src/shell/snapshots/worktrunk__shell__tests__init_bash.snap](src/shell/snapshots/worktrunk__shell__tests__init_bash.snap)
- [src/shell/snapshots/worktrunk__shell__tests__init_nu.snap](src/shell/snapshots/worktrunk__shell__tests__init_nu.snap)
- [src/shell/snapshots/worktrunk__shell__tests__init_powershell.snap](src/shell/snapshots/worktrunk__shell__tests__init_powershell.snap)
- [src/shell/snapshots/worktrunk__shell__tests__init_zsh.snap](src/shell/snapshots/worktrunk__shell__tests__init_zsh.snap)
- [src/shell/snapshots/worktrunk__shell__tests__shell_init_with_custom_prefix.snap](src/shell/snapshots/worktrunk__shell__tests__shell_init_with_custom_prefix.snap)
- [src/testing/mock_stub.rs](src/testing/mock_stub.rs)
- [templates/bash.sh](templates/bash.sh)
- [templates/fish.fish](templates/fish.fish)
- [templates/nushell.nu](templates/nushell.nu)
- [templates/powershell.ps1](templates/powershell.ps1)
- [templates/zsh.zsh](templates/zsh.zsh)
- [tests/common/pty.rs](tests/common/pty.rs)
- [tests/common/shell.rs](tests/common/shell.rs)
- [tests/integration_tests/e2e_shell.rs](tests/integration_tests/e2e_shell.rs)
- [tests/integration_tests/e2e_shell_post_start.rs](tests/integration_tests/e2e_shell_post_start.rs)
- [tests/integration_tests/init.rs](tests/integration_tests/init.rs)
- [tests/integration_tests/shell_integration_windows.rs](tests/integration_tests/shell_integration_windows.rs)
- [tests/integration_tests/shell_powershell.rs](tests/integration_tests/shell_powershell.rs)
- [tests/snapshots/integration__integration_tests__configure_shell__pty_tests__install_preview_declined.snap](tests/snapshots/integration__integration_tests__configure_shell__pty_tests__install_preview_declined.snap)
- [tests/snapshots/integration__integration_tests__configure_shell__pty_tests__install_preview_with_gutter.snap](tests/snapshots/integration__integration_tests__configure_shell__pty_tests__install_preview_with_gutter.snap)
- [tests/snapshots/integration__integration_tests__init__init_bash.snap](tests/snapshots/integration__integration_tests__init__init_bash.snap)
- [tests/snapshots/integration__integration_tests__init__init_fish.snap](tests/snapshots/integration__integration_tests__init__init_fish.snap)
- [tests/snapshots/integration__integration_tests__init__init_zsh.snap](tests/snapshots/integration__integration_tests__init__init_zsh.snap)

</details>



This page documents the implementation differences between the shell wrapper functions for Bash, Zsh, Fish, Nushell, and PowerShell. Each shell has unique syntax and semantics that require tailored approaches to directive file execution, exit code handling, and completion mode detection.

For the overall shell integration architecture, see [Shell Integration Overview](2.3). For directive file protocol details, see [Directive Passing Protocol](5.2). For completion system specifics, see [Lazy Completion System](5.4).

---

## Common Pattern Across All Shells

Despite syntactic differences, all shell wrappers follow the same conceptual flow to enable directory changes and post-execution shell scripts.

### Wrapper Invocation Flow
Title: Wrapper Invocation Flow
```mermaid
flowchart TD
    Start["Shell function invoked"]
    CheckCmd["Check for wt binary availability"]
    CheckComplete["Check COMPLETE env var (Bash/Zsh)"]
    CreateTemp["Create temp files (mktemp)"]
    SetEnv["Set WORKTRUNK_DIRECTIVE_CD_FILE & EXEC_FILE"]
    ExecBinary["Execute wt binary"]
    CheckCD["Check if CD file has content"]
    ExecuteCD["Execute 'cd' to target path"]
    CheckExec["Check if EXEC file has content"]
    ExecuteExec["Source/Eval EXEC file"]
    Cleanup["Remove temp files"]
    ReturnCode["Return exit code"]
    
    Start --> CheckCmd
    CheckCmd -->|Available| CheckComplete
    CheckCmd -->|Not available| ReturnCode
    CheckComplete -->|Set| ExecBinary
    CheckComplete -->|Not set| CreateTemp
    CreateTemp --> SetEnv
    SetEnv --> ExecBinary
    ExecBinary --> CheckCD
    CheckCD -->|Has content| ExecuteCD
    CheckCD -->|Empty| CheckExec
    ExecuteCD --> CheckExec
    CheckExec -->|Has content| ExecuteExec
    CheckExec -->|Empty| Cleanup
    ExecuteExec --> Cleanup
    Cleanup --> ReturnCode
```
Sources: [templates/bash.sh:9-61](), [templates/zsh.zsh:12-64](), [templates/fish.fish:9-62](), [templates/nushell.nu:66-141](), [templates/powershell.ps1:19-83]()

---

## Bash and Zsh Implementation

Bash and Zsh share similar implementations, differing primarily in array syntax (`args=()` vs `local -a args`).

### Core Wrapper Function
- **Alias Bypass:** Both shells use `builtin cd` at [templates/bash.sh:43]() and [templates/zsh.zsh:46]() to ensure that user-defined aliases (like `zoxide`) do not intercept the directory change. This was implemented to fix issue #2643 [tests/integration_tests/e2e_shell.rs:142-151]().
- **Directive Execution:** The `source` command is used to execute the contents of the `WORKTRUNK_DIRECTIVE_EXEC_FILE` within the current shell context [templates/bash.sh:54](), [templates/zsh.zsh:57]().

### Completion Mode Bypass
A critical check at [templates/bash.sh:20-23]() and [templates/zsh.zsh:23-26]() detects if the shell is in completion mode via the `COMPLETE` environment variable. If set, it calls the binary directly using `command "${WORKTRUNK_BIN:-wt}"` to avoid the overhead of creating directive files during tab-completion.

### Code-to-System Mapping: Zsh Integration
Title: Code-to-System Mapping: Zsh Integration
```mermaid
graph LR
    subgraph "Shell Environment"
        ZshFunc["Zsh Function: wt()"]
        ZshLazy["_wt_lazy_complete()"]
    end
    
    subgraph "Code Entities"
        ZshTemplate["templates/zsh.zsh"]
        Binary["wt binary"]
    end
    
    ZshTemplate -- "defines" --> ZshFunc
    ZshTemplate -- "defines" --> ZshLazy
    ZshFunc -- "sets env" --> WORKTRUNK_DIRECTIVE_CD_FILE
    ZshFunc -- "calls" --> Binary
    ZshLazy -- "evals output of" --> Binary
```
Sources: [templates/zsh.zsh:12-79](), [tests/snapshots/integration__integration_tests__init__init_zsh.snap:60-127]()

---

## Fish Implementation

Fish uses `eval` for the execution directive and `cd` for the path directive. 

**Key characteristics:**
- **Shell Identification:** It explicitly tells the binary it is running in Fish via `WORKTRUNK_SHELL=fish` [templates/fish.fish:30](). This is necessary because Fish treats backslashes inside single quotes differently than POSIX shells [templates/fish.fish:25-27]().
- **Reading Directives:** Reads the CD file using `string trim < "$cd_file"` [templates/fish.fish:42]() and the EXEC file via `string collect < "$exec_file"` [templates/fish.fish:55]().
- **Alias Bypass:** Like Bash/Zsh, it uses `builtin cd` to bypass overrides like `zoxide.fish` [templates/fish.fish:46]().

Sources: [templates/fish.fish:9-65](), [tests/snapshots/integration__integration_tests__init__init_fish.snap:57-113]()

---

## Nushell Implementation

Nushell requires a unique implementation because a function's output is its return value, not its `stdout` stream.

### Pipeline Workaround
To allow `wt list | from json` to work while still processing directives, Nushell splits execution paths [templates/nushell.nu:35-57]():
- **Streaming Path:** For the `list` command, it performs a direct passthrough using `^$worktrunk_bin ...$args` [templates/nushell.nu:91](). This allows progressive rendering to stream to the terminal.
- **Buffered Path:** For other commands, it redirects `stdout` to a temp file (`o> $stdout_file`) [templates/nushell.nu:102](). After processing directives, it returns the file content as the function's last expression [templates/nushell.nu:138]().

### Directive Execution
Since Nushell does not have a `source` command for arbitrary strings, it executes the `EXEC` directive via `^sh -c $script` [templates/nushell.nu:129]().

Sources: [templates/nushell.nu:66-141]()

---

## PowerShell Implementation

### Simple Functions
The PowerShell wrapper is defined as a "simple function" (avoiding `[CmdletBinding()]`) to ensure that common parameters like `-Debug` or `-Verbose` do not intercept worktrunk flags like `-D` or `-V` [templates/powershell.ps1:13-19]().

### Exit Code Propagation
PowerShell integration uses a specific pattern to propagate failure:
1. It captures `$LASTEXITCODE` from the binary [templates/powershell.ps1:38]().
2. It sets `$global:LASTEXITCODE = $exitCode` [templates/powershell.ps1:85]().
3. It uses `Write-Error "wt exited with code $exitCode" -ErrorAction SilentlyContinue` to signal failure to the shell without throwing a terminating exception [templates/powershell.ps1:89]().

### Code-to-System Mapping: PowerShell Integration
Title: Code-to-System Mapping: PowerShell Integration
```mermaid
graph LR
    subgraph "PowerShell Session"
        PSFunc["Function: wt"]
        CompReg["Register-ArgumentCompleter"]
    end
    
    subgraph "Code Entities"
        PSTemplate["templates/powershell.ps1"]
        Binary["wt.exe"]
    end
    
    PSTemplate -- "defines" --> PSFunc
    PSTemplate -- "invokes" --> CompReg
    PSFunc -- "sets" --> Env:WORKTRUNK_SHELL
    PSFunc -- "invokes" --> Binary
    Binary -- "writes to" --> TempFiles["[System.IO.Path]::GetTempFileName()"]
    PSFunc -- "reads" --> TempFiles
```
Sources: [templates/powershell.ps1:19-121](), [tests/common/shell.rs:155-155]()

---

## Comparison of Implementation Details

| Feature | Bash | Zsh | Fish | Nushell | PowerShell |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CD Method** | `builtin cd` | `builtin cd` | `builtin cd` | `cd` | `Set-Location` |
| **Exec Method** | `source` | `source` | `eval` | `^sh -c` | `Invoke-Expression` |
| **Shell Hint** | N/A | N/A | `WORKTRUNK_SHELL=fish` | N/A | `WORKTRUNK_SHELL=powershell` |
| **Temp File** | `mktemp` | `mktemp` | `mktemp` | `mktemp --tmpdir` | `GetTempFileName()` |
| **Exit Code** | `$?` | `$?` | `$status` | `$env.LAST_EXIT_CODE` | `$LASTEXITCODE` |

Sources: [templates/bash.sh:26-35](), [templates/zsh.zsh:29-38](), [templates/fish.fish:22-36](), [templates/nushell.nu:93-107](), [templates/powershell.ps1:28-38]()

---

# Page: Lazy Completion System

# Lazy Completion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/extending.md](docs/content/extending.md)
- [docs/content/tips-patterns.md](docs/content/tips-patterns.md)
- [skills/worktrunk/reference/extending.md](skills/worktrunk/reference/extending.md)
- [skills/worktrunk/reference/tips-patterns.md](skills/worktrunk/reference/tips-patterns.md)
- [src/commands/configure_shell.rs](src/commands/configure_shell.rs)
- [src/commands/init.rs](src/commands/init.rs)
- [src/completion.rs](src/completion.rs)
- [src/output/shell_integration.rs](src/output/shell_integration.rs)
- [src/shell/detection.rs](src/shell/detection.rs)
- [src/shell/mod.rs](src/shell/mod.rs)
- [src/shell/paths.rs](src/shell/paths.rs)
- [src/shell/utils.rs](src/shell/utils.rs)
- [tests/integration_tests/approval_pty.rs](tests/integration_tests/approval_pty.rs)
- [tests/integration_tests/completion.rs](tests/integration_tests/completion.rs)
- [tests/integration_tests/configure_shell.rs](tests/integration_tests/configure_shell.rs)
- [tests/integration_tests/shell_integration_prompt.rs](tests/integration_tests/shell_integration_prompt.rs)

</details>



The lazy completion system defers loading clap-generated completion scripts until the first TAB press, optimizing shell startup time. This page explains how completion generation is triggered, the `command` bypass mechanism that prevents infinite recursion, and shell-specific implementation differences including Zsh's ordering preservation workaround and the `COMPLETE` environment variable protocol.

---

## Architecture Overview

The lazy completion system has three phases: registration, lazy generation, and delegation. On shell startup, a lightweight stub function is registered with the shell's completion system. When the user presses TAB for the first time, the stub checks if completions have already been generated. If not, it invokes the binary with the `COMPLETE` environment variable set, `eval`s the generated completion script, and delegates to the newly-created completion function. Subsequent TAB presses skip generation and delegate directly.

**Diagram: Lazy Completion Lifecycle**

```mermaid
sequenceDiagram
    participant ShellStartup as "Shell Startup"
    participant Stub as "_wt_lazy_complete"
    participant CheckFunc as "Function Check"
    participant Binary as "wt Binary (COMPLETE mode)"
    participant ClapGen as "clap_complete"
    participant Delegate as "Shell Completion Function"
    participant User

    ShellStartup->>Stub: "Register stub function"
    Note over Stub: "Lightweight, minimal overhead"
    
    User->>Stub: "First TAB press"
    Stub->>CheckFunc: "Check if clap function exists"
    CheckFunc-->>Stub: "Not found"
    
    Stub->>Binary: "COMPLETE=shell command wt"
    Note over Stub,Binary: "Use 'command' to bypass wrapper"
    Binary->>ClapGen: "Generate completion script"
    ClapGen-->>Binary: "Completion code"
    Binary-->>Stub: "Completion script"
    
    Stub->>Stub: "eval completion script"
    Note over Stub: "Defines _clap_complete_wt (bash) or _clap_dynamic_completer_wt (zsh)"
    
    Stub->>Delegate: "Delegate to clap function"
    Delegate-->>User: "Show completions"
    
    User->>Stub: "Second TAB press"
    Stub->>CheckFunc: "Check if clap function exists"
    CheckFunc-->>Stub: "Found"
    Stub->>Delegate: "Delegate immediately"
    Delegate-->>User: "Show completions"
```

**Sources:** [src/completion.rs:49-108](), [src/commands/init.rs:24-52]()

---

## The `COMPLETE` Environment Variable Protocol

The `COMPLETE` environment variable is the primary signal used to trigger completion mode. When `maybe_handle_env_completion` [src/completion.rs:49-52]() detects this variable, it silences configuration warnings [src/completion.rs:61-61]() and parses the command line to generate completion candidates rather than executing a command.

**Diagram: Completion Mode Dispatch**

```mermaid
graph TB
    Start["wt execution"]
    CheckEnv["maybe_handle_env_completion()"]
    IsSet{"COMPLETE set?"}
    BinaryDirect["wt binary (via command)"]
    ClapHandler["clap completion engine"]
    NormalCmd["Normal Command Dispatch"]
    
    Start --> CheckEnv
    CheckEnv --> IsSet
    IsSet -->|Yes| ClapHandler
    IsSet -->|No| NormalCmd
    
    subgraph "Natural Language Space"
    TAB["User presses TAB"]
    end

    subgraph "Code Entity Space"
    LazyStub["_wt_lazy_complete()"]
    BinaryDirect
    ClapHandler
    end

    TAB --> LazyStub
    LazyStub -->|"COMPLETE=$SHELL command wt"| BinaryDirect
    BinaryDirect --> CheckEnv
```

The protocol also allows for performance tracing. If `WORKTRUNK_VERBOSE` is set (equivalent to `-vv`), completion timing and subprocess calls are logged to `.git/wt/logs/trace.log` [src/completion.rs:64-73]().

**Sources:** [src/completion.rs:49-112](), [tests/integration_tests/completion.rs:57-72]()

---

## Bash Lazy Completion Implementation

Bash uses a stub function registered with `complete`. On first invocation, it checks for the existence of the clap-generated function. If missing, it executes `COMPLETE=bash wt --` to fetch the registration script.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Registration | `EnvBash.write_registration` | Emits the shell script to stdout [src/commands/init.rs:59-63]() |
| Command Name | `crate::binary_name()` | Usually `wt` or `git-wt` [src/commands/init.rs:54-55]() |
| Invocation | `COMPLETE=bash wt` | Triggers candidate generation [src/completion.rs:49-52]() |

**Sources:** [src/commands/init.rs:59-63](), [src/completion.rs:49-52]()

---

## Zsh Lazy Completion Implementation

Zsh integration requires an "autoload-safe" transformation to work correctly with Homebrew-style `fpath` installations [src/commands/init.rs:35-36]().

### Autoload Transformation
Clap's default registration ends with `compdef`, which works for `eval` but fails when the script is autoloaded as a function. `make_zsh_autoload_safe` [src/commands/init.rs:124-143]() wraps the completion in a dual-mode guard:
1.  **Autoload Mode:** If `funcstack[1]` is `_wt`, call the completer directly.
2.  **Sourced Mode:** Register via `compdef`.

### Ordering Preservation
To prevent Zsh from alphabetically re-sorting branch names (which Worktrunk provides in recency order), the system applies `zstyle` settings:
*   `list-max 1`: Single-column display to keep descriptions associated [src/commands/init.rs:131-132]().
*   `list-grouped false`: Prevents grouping branches with identical timestamps [src/commands/init.rs:133-134]().

**Sources:** [src/commands/init.rs:64-73](), [src/commands/init.rs:124-143]()

---

## Fish and Nushell Implementations

### Fish Recursion Bypass
Fish completions must resolve the real binary via `type -P` rather than calling the bare `wt` command [src/commands/init.rs:37-40](). If the completion script calls `wt` while the lazy-load wrapper function is active, it can recurse to the call-stack limit [src/commands/init.rs:75-80](). Worktrunk emits a binary-resolving registration to avoid this [src/commands/init.rs:81-85]().

### Nushell Template
Nushell uses a template-based integration where the shell wrapper and completer live in the same file [src/commands/init.rs:46-48](). The `handle_completions` function returns the full `init` template for Nushell [src/commands/init.rs:87-95]().

**Sources:** [src/commands/init.rs:74-85](), [src/commands/init.rs:87-95]()

---

## Performance and Concurrency

Completion is the one path where wall-clock latency is the primary feature [src/completion.rs:3-5](). To minimize delays:
*   **Prewarming:** `Repository::prewarm()` fills discovery, git-config, and user-config caches on three concurrent threads [src/completion.rs:12-17](), [src/completion.rs:121-121]().
*   **Pruning:** The completer determines if remote branches are needed before scanning `refs/remotes/`, which is often the most expensive read [src/completion.rs:20-24]().
*   **Suppression:** Config deprecation and unknown-field warnings are suppressed to keep candidate lists clean [src/completion.rs:58-61]().

**Sources:** [src/completion.rs:1-31](), [src/completion.rs:121-121](), [src/completion.rs:61-61]()

---

# Page: Development Guide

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

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.config/nextest.toml](.config/nextest.toml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [dist-workspace.toml](dist-workspace.toml)
- [docs/static/.well-known/agent-skills/index.json](docs/static/.well-known/agent-skills/index.json)
- [skills/worktrunk/SKILL.md](skills/worktrunk/SKILL.md)
- [tests/helpers/wt-perf/Cargo.toml](tests/helpers/wt-perf/Cargo.toml)

</details>



This page documents worktrunk's build system configuration, dependency architecture, and cross-platform build considerations. It covers the `Cargo.toml` structure, feature flags, dependency selection rationale, and the vendored TUI components.

---

## Workspace Structure

Worktrunk uses a Cargo workspace with the main package and helper binaries for testing and benchmarking.

```mermaid
graph TB
    subgraph "Workspace Root"
        ROOT["Cargo.toml<br/>worktrunk package"]
    end
    
    subgraph "Workspace Members"
        PERF["tests/helpers/wt-perf<br/>Performance analysis tool"]
    end
    
    ROOT -.->|"[workspace].members"| PERF
    
    subgraph "Binary Targets"
        WT["wt<br/>main binary"]
        GITWT["git-wt<br/>git subcommand (optional)"]
    end
    
    ROOT -->|bin: wt| WT
    ROOT -->|bin: git-wt| GITWT
```

**Sources:** [Cargo.toml:1-5](), [Cargo.toml:115-127](), [tests/helpers/wt-perf/Cargo.toml:1-9]()

The workspace defines `default-members` to include `wt-perf`, ensuring `cargo test` builds its binary automatically for use in performance validation and integration tests [Cargo.toml:5](), [tests/helpers/wt-perf/Cargo.toml:1-5]().

---

## Feature Flags

Feature flags control optional functionality and testing scopes.

| Feature | Components | Purpose |
| :--- | :--- | :--- |
| `cli` | `clap`, `skim`, `ratatui`, `crossterm`, `arboard` | Enables the `wt` binary, argument parsing, interactive picker, and clipboard support. [Cargo.toml:83-97]() |
| `syntax-highlighting` | `tree-sitter-bash`, `tree-sitter-highlight` | ANSI-colored highlighting for bash commands in output. [Cargo.toml:98]() |
| `git-wt` | `git-wt` binary | Installs as `git-wt` so `git wt` works as a subcommand (useful on Windows). [Cargo.toml:109]() |
| `shell-integration-tests` | PTY-based tests | Enables tests for shell wrappers, TUI select, and progressive rendering. [Cargo.toml:99-101]() |
| `large-repository-benches` | `wt-perf` | Enables benchmarks requiring multi-gigabyte repository fixtures. [Cargo.toml:102-107]() |

**Sources:** [Cargo.toml:73-109]()

### Dependency Selection Rationale

Worktrunk prunes heavy dependencies to minimize binary size and maintain cross-platform stability:
*   **`askama`**: Used for shell integration templates with `default-features = false` to keep the footprint small. [Cargo.toml:158]()
*   **`chrono`**: Pinned to ≥ 0.4.31 for `DateTime::from_timestamp` support. [Cargo.toml:159-162]()
*   **`clap`**: Specifically enables `unstable-markdown` to render doc-comments as styled help text. [Cargo.toml:167]()
*   **`petname`**: Pinned to `=3.0.0` to prevent worktree path naming drift, which would orphan on-disk data. [Cargo.toml:189-195]()
*   **`dunce`**: Essential for Windows path handling, ensuring paths passed to `git` do not use verbatim prefixes (`\\?\`) that Git cannot parse. [Cargo.toml:177-179]()

**Sources:** [Cargo.toml:158-195]()

---

## Vendored TUI: `skim` and `tuikit`

Worktrunk depends on `skim` for its interactive fuzzy-finding interface [Cargo.toml:88](). 

### Dependency Architecture

```mermaid
graph LR
    subgraph "Current CLI Stack"
        WT_BIN["wt binary"]
        SKIM["skim 0.10.4"]
        TUIKIT["tuikit"]
        RATA["ratatui 0.29"]
        
        WT_BIN --> SKIM
        WT_BIN --> RATA
        SKIM --> TUIKIT
    end
```

**Sources:** [Cargo.lock:1270-1285](), [Cargo.toml:88-89]()

### Migration Path to Skim 4.x
The codebase is prepared for a migration to `skim 4.x`. The current version relies on `tuikit` for terminal interaction, while `skim 4.x` represents a substantial rewrite that moves to `ratatui` natively.

**Key migration impacts documented in the build system:**
1.  **Stable Help Output**: Worktrunk explicitly depends on `clap`'s `unstable-markdown` because while `skim 0.20` pulled it in transitively, newer versions may not, and losing it would revert styled help to raw text. [Cargo.toml:163-167]()
2.  **Snapshot Stability**: Integration tests snapshot rendered output that includes syntax highlighting. The `integration` test target requires both `cli` and `syntax-highlighting` features to ensure consistent snapshots. [Cargo.toml:140-143]()

---

## Build and Release Pipeline

Worktrunk uses `cargo-dist` for multi-platform binary distribution, targeting macOS, Linux, and Windows.

```mermaid
graph TB
    subgraph "Build Environment"
        C_DIST["cargo-dist 0.30.2"]
        TARGETS["Targets: aarch64-apple-darwin, x86_64-apple-darwin, x86_64-unknown-linux-musl, x86_64-pc-windows-msvc"]
    end

    subgraph "Release Artifacts"
        EXE_WT["wt / wt.exe"]
        EXE_GITWT["git-wt / git-wt.exe"]
        INSTALLERS["Shell, PowerShell, Homebrew"]
    end

    C_DIST -->|builds| TARGETS
    TARGETS -->|produces| EXE_WT
    TARGETS -->|produces| EXE_GITWT
    C_DIST -->|generates| INSTALLERS
```

**Sources:** [dist-workspace.toml:7-25]()

### Cross-Platform Considerations
*   **Windows Naming Conflict**: The `wt` binary conflicts with the "Windows Terminal" executable. The `git-wt` binary is provided so users can use `git wt` as a subcommand. [Cargo.toml:121-123](), [dist-workspace.toml:31]()
*   **Path Normalization**: The build system includes `dunce` to resolve Windows path quirks before they reach Git or shell execution. [Cargo.toml:177-179]()
*   **Shell Integration**: Installers are generated for `shell` and `powershell`. A `WORKTRUNK_NO_MODIFY_PATH` environment variable is supported for users with non-standard shell configurations to prevent `Permission denied` errors during installation. [dist-workspace.toml:11-17]()

**Sources:** [dist-workspace.toml:11-33](), [Cargo.toml:121-127](), [CHANGELOG.md:25-26]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [benches/CLAUDE.md](benches/CLAUDE.md)
- [benches/alias.rs](benches/alias.rs)
- [benches/completion.rs](benches/completion.rs)
- [benches/list.rs](benches/list.rs)
- [benches/picker_preview.rs](benches/picker_preview.rs)
- [benches/prune.rs](benches/prune.rs)
- [benches/remove.rs](benches/remove.rs)
- [benches/time_to_first_output.rs](benches/time_to_first_output.rs)
- [flake.nix](flake.nix)
- [src/commands/CLAUDE.md](src/commands/CLAUDE.md)
- [src/commands/worktree/push.rs](src/commands/worktree/push.rs)
- [src/testing/mock_commands.rs](src/testing/mock_commands.rs)
- [src/testing/mod.rs](src/testing/mod.rs)
- [tests/CLAUDE.md](tests/CLAUDE.md)
- [tests/common/mod.rs](tests/common/mod.rs)
- [tests/helpers/wt-perf/src/lib.rs](tests/helpers/wt-perf/src/lib.rs)
- [tests/helpers/wt-perf/src/main.rs](tests/helpers/wt-perf/src/main.rs)
- [tests/integration_tests/bare_repository.rs](tests/integration_tests/bare_repository.rs)
- [tests/integration_tests/list.rs](tests/integration_tests/list.rs)
- [tests/integration_tests/merge.rs](tests/integration_tests/merge.rs)
- [tests/integration_tests/mod.rs](tests/integration_tests/mod.rs)
- [tests/integration_tests/push.rs](tests/integration_tests/push.rs)
- [tests/integration_tests/shell_wrapper.rs](tests/integration_tests/shell_wrapper.rs)

</details>



## Purpose and Scope

This document describes worktrunk's testing infrastructure, including the `TestRepo` fixture system, snapshot testing with `insta`, PTY-based shell integration tests, coverage collection, and benchmark infrastructure using `Criterion` and `wt-perf`. The system is designed to provide isolated, deterministic execution across platforms while capturing full command output and subprocess coverage.

---

## Test Categories

Worktrunk's test suite is organized into four primary categories, managed via `cargo` and `nextest`:

| Category | Command | Description |
|----------|---------|-------------|
| **Unit Tests** | `cargo test --lib --bins` | Fast, isolated tests of individual functions and modules. |
| **Integration Tests** | `cargo test --test integration` | Full command execution using `TestRepo` fixtures. |
| **Shell Tests** | `cargo test --test integration --features shell-integration-tests` | PTY-based tests for shell wrappers, completions, and interactive pickers. |
| **Benchmarks** | `cargo bench` | Performance tracking for scaling and startup latency. |

The pre-merge hook (run via `wt merge` or manually) executes the full suite:
`cargo run -- hook pre-merge --yes` [CLAUDE.md:6-6]().

Sources: [tests/CLAUDE.md:3-13](), [tests/common/mod.rs:11-19]()

---

## Test Fixture System

### TestRepo Architecture

The `TestRepo` struct (defined in `src/testing/mod.rs`) is the core abstraction for creating isolated Git environments. It manages temporary directories and deterministic Git state.

```mermaid
graph TD
    subgraph "TestRepo Instance [src/testing/mod.rs:210]"
        TR["TestRepo Struct"]
        TR_Root["root: PathBuf"]
        TR_Temp["temp_dir: TempDir"]
        TR_WT["worktrees: HashMap&lt;String, PathBuf&gt;"]
        TR_Remote["remote: Option&lt;PathBuf&gt;"]
    end

    subgraph "Initialization Methods"
        M_New["TestRepo::new()<br/>git init"]
        M_Std["TestRepo::standard()<br/>Copies fixture"]
        M_Bare["TestRepo::bare()<br/>git init --bare"]
    end

    M_New --> TR
    M_Std --> TR
    M_Bare --> TR

    TR -->|"wt_command()"| Cmd["Configured Command<br/>(Isolated Env)"]
    
    style TR fill:none
    style Cmd fill:none
```

### Environment Isolation
To ensure tests are not affected by the developer's local machine, every `wt` and `git` command is run in a hermetic environment. The `shell_exec::enable_hermetic_test_env` latch ensures that `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` point to non-existent paths, preventing the loading of host `~/.gitconfig` files [src/testing/mod.rs:28-42]().

### rstest Fixtures
The suite uses `rstest` to compose repository states. Common fixtures include:
- `repo`: A fresh standard repository [tests/common/mod.rs:118-135]().
- `repo_with_remote`: A repository with a configured remote tracking branch [tests/common/mod.rs:186-189]().
- `repo_with_main_worktree`: A repository that includes a linked worktree for the main branch [tests/common/mod.rs:200-201]().

Sources: [src/testing/mod.rs:9-54](), [src/testing/mod.rs:210-210](), [tests/common/mod.rs:118-233]()

---

## Snapshot Testing with insta

Worktrunk relies heavily on `insta` for asserting against CLI output. Snapshots capture stdout, stderr, and exit codes.

### Normalization and Redaction
Because Git output contains non-deterministic data (hashes, absolute paths, timestamps), the suite applies a cascade of filters in `setup_snapshot_settings_for_paths`:
- **Paths**: Absolute paths are replaced with `[TMPDIR]` or `[REPO]` [tests/common/mod.rs:1134-1140]().
- **Hashes**: Git commit SHAs are redacted to `[HASH]` [tests/common/mod.rs:1143-1143]().
- **Windows**: Backslashes are converted to forward slashes for cross-platform snapshot compatibility [tests/common/mod.rs:1145-1145]().

### Command Snapshots
The `make_snapshot_cmd` helper prepares a command for snapshotting by setting terminal width and stripping environment-specific variables [tests/common/mod.rs:1072-1081]().

Sources: [tests/integration_tests/merge.rs:41-56](), [tests/integration_tests/list.rs:93-95](), [tests/common/mod.rs:1124-1188]()

---

## Shell and PTY Testing

Tests requiring terminal interaction (like `wt switch` pickers or shell directory changes) use the `shell-integration-tests` feature.

### PTY Infrastructure
The infrastructure uses `portable_pty` to spawn real shells (bash, zsh, fish, powershell) in a pseudo-terminal [tests/common/mod.rs:11-19]().
- **Signal Handling**: The `pty_safe` fixture blocks `SIGTTIN` and `SIGTTOU` to prevent tests from being stopped when running in background process groups (e.g., in CI or Codex) [tests/common/mod.rs:30-73]().
- **Directives**: Tests in `shell_wrapper.rs` verify that the `__WORKTRUNK_CD__` and `__WORKTRUNK_EXEC__` directives are correctly processed by the shell wrapper and never leaked to the user's view [tests/integration_tests/shell_wrapper.rs:64-75]().

```mermaid
sequenceDiagram
    participant Test as "shell_wrapper.rs"
    participant PTY as "portable_pty Master"
    participant Shell as "Interactive Shell (e.g. zsh)"
    participant WT as "wt binary"

    Test->>PTY: Spawn Shell with wt-wrapper
    Test->>PTY: Write "wt switch feature\n"
    PTY->>Shell: Input
    Shell->>WT: Execute wt switch
    WT-->>Shell: Write Directive File
    WT-->>Shell: Print Success Message
    Shell->>Shell: Source Directive File (cd feature)
    Shell-->>PTY: Output (Clean of Directives)
    PTY-->>Test: Capture & Assert Output
```

Sources: [tests/common/mod.rs:30-94](), [tests/integration_tests/shell_wrapper.rs:1-100](), [tests/common/pty.rs:1-20]()

---

## Coverage Collection

Coverage is collected using `llvm-cov`. A critical challenge in worktrunk is capturing coverage from subprocesses (since `wt` often spawns itself).

### Subprocess Coverage
The `isolate_subprocess_env` function ensures that `LLVM_PROFILE_FILE` and related variables are passed to child processes, allowing the coverage tool to aggregate data from the entire execution tree [src/testing/mod.rs:48-50]().

### Coverage Reporting
The `task coverage` command runs the suite and generates an HTML report [tests/CLAUDE.md:43-46](). The project maintains a strict coverage gate; any new code must include tests or a justification for being uncovered [tests/CLAUDE.md:47-54]().

Sources: [src/testing/mod.rs:43-54](), [tests/CLAUDE.md:43-77]()

---

## Benchmark Infrastructure

Worktrunk uses `Criterion` for Cadence-tracked performance testing and a dedicated `wt-perf` tool for trace analysis.

### wt-perf and Fixtures
The `wt-perf` crate provides two types of benchmark fixtures:
1. **Generated**: Synthetic repos with a specific number of worktrees and branches (e.g., 200 divergent branches to test `wt list` scaling) [benches/list.rs:158-177](), [tests/helpers/wt-perf/src/lib.rs:141-151]().
2. **Imported**: A pinned version of a large repository (e.g., `rust-lang/rust`) to test real-world history depth [benches/list.rs:107-121](), [tests/helpers/wt-perf/src/lib.rs:153-153]().

### Cold vs. Warm Benchmarks
Benchmarks are categorized by `CacheState`:
- **Cold**: Caches in `.git/wt/cache/` are invalidated before the run to measure full processing time [benches/list.rs:91-102](), [benches/CLAUDE.md:127-136]().
- **Warm**: Caches are populated, measuring the overhead of the re-fork and cache read [benches/list.rs:91-102]().

### Startup Latency
The `WORKTRUNK_FIRST_OUTPUT=1` environment variable is used to measure "Time to First Output," ensuring that the progressive rendering system (used in `wt list` and `wt switch`) remains responsive even in large repositories [benches/CLAUDE.md:99-105]().

Sources: [benches/list.rs:1-26](), [benches/CLAUDE.md:1-136](), [tests/helpers/wt-perf/src/lib.rs:1-201]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/CLAUDE.md](docs/CLAUDE.md)
- [docs/config.toml](docs/config.toml)
- [docs/content/code-signing.md](docs/content/code-signing.md)
- [docs/content/worktrunk.md](docs/content/worktrunk.md)
- [docs/demos/.gitignore](docs/demos/.gitignore)
- [docs/demos/CLAUDE.md](docs/demos/CLAUDE.md)
- [docs/demos/build](docs/demos/build)
- [docs/demos/shared/__init__.py](docs/demos/shared/__init__.py)
- [docs/demos/shared/lib.py](docs/demos/shared/lib.py)
- [docs/demos/shared/validation.py](docs/demos/shared/validation.py)
- [docs/demos/tapes/shared-commands.tape](docs/demos/tapes/shared-commands.tape)
- [docs/demos/tapes/wt-switch-picker.tape](docs/demos/tapes/wt-switch-picker.tape)
- [docs/sass/custom.scss](docs/sass/custom.scss)
- [docs/static/code-copy.js](docs/static/code-copy.js)
- [docs/static/code-signing.md](docs/static/code-signing.md)
- [docs/static/demos/twitter/thread-preview.html](docs/static/demos/twitter/thread-preview.html)
- [docs/static/demos/twitter/thread.md](docs/static/demos/twitter/thread.md)
- [docs/templates/_variables.html](docs/templates/_variables.html)
- [docs/templates/base.html](docs/templates/base.html)
- [docs/templates/index.html](docs/templates/index.html)
- [docs/templates/macros.html](docs/templates/macros.html)
- [docs/templates/page.html](docs/templates/page.html)
- [docs/templates/sitemap.xml](docs/templates/sitemap.xml)
- [plugins/worktrunk/skills/worktrunk/reference/README.md](plugins/worktrunk/skills/worktrunk/reference/README.md)
- [plugins/worktrunk/skills/worktrunk/reference/worktrunk.md](plugins/worktrunk/skills/worktrunk/reference/worktrunk.md)
- [skills/worktrunk/reference/code-signing.md](skills/worktrunk/reference/code-signing.md)
- [skills/worktrunk/reference/worktrunk.md](skills/worktrunk/reference/worktrunk.md)
- [src/help.rs](src/help.rs)
- [tests/integration_tests/help.rs](tests/integration_tests/help.rs)
- [tests/integration_tests/readme_sync.rs](tests/integration_tests/readme_sync.rs)

</details>



Worktrunk's documentation system automatically generates and syncs content from source code to prevent documentation drift. The system extracts CLI help text, test output examples, and code templates directly from the codebase, validates that all `AUTO-GENERATED` sections are current, and publishes to a Zola-based static site at worktrunk.dev.

## Documentation Pipeline Overview

The system maintains three layers of documentation:

| Layer | Purpose | Source of Truth | Output |
|-------|---------|----------------|--------|
| **CLI help** | Terminal `--help` output | `src/cli/mod.rs` clap attributes | ANSI-colored terminal text |
| **Web docs** | worktrunk.dev pages | `--help-page` + snapshots + templates | Zola markdown with HTML shortcodes |
| **README** | GitHub repository page | Snapshots + doc sections | Plain markdown with code blocks |

### Data Flow Diagram

The following diagram bridges the "Natural Language Space" of documentation targets to the "Code Entity Space" of the pipeline implementation.

```mermaid
graph TB
    subgraph "Source of Truth (Code Entity Space)"
        CliCode["src/cli/mod.rs<br/>clap attributes"]
        Snapshots["tests/snapshots/*.snap<br/>insta_cmd output"]
        Templates["src/llm.rs<br/>DEFAULT_TEMPLATE"]
    end
    
    subgraph "Generation Commands (Internal Tools)"
        HelpCmd["wt cmd --help<br/>maybe_handle_help_with_pager()"]
        HelpMd["wt cmd --help-md<br/>PageMode::Plain"]
        HelpPage["wt cmd --help-page<br/>PageMode::Web"]
    end
    
    subgraph "Output Targets (Natural Language Space)"
        Terminal["Terminal Output<br/>ANSI colors + pager"]
        ReadmeMd["README.md<br/>AUTO-GENERATED regions"]
        DocsPages["docs/content/*.md<br/>Zola Markdown"]
        ConfigEx["dev/config.example.toml<br/>Example configuration"]
    end
    
    CliCode --> HelpCmd
    CliCode --> HelpMd
    CliCode --> HelpPage
    
    HelpCmd --> Terminal
    HelpMd --> ReadmeMd
    HelpPage --> DocsPages
    
    Snapshots --> ReadmeMd
    Snapshots --> DocsPages
    Templates --> ConfigEx
    
    style CliCode fill:#f9f9f9
    style HelpPage fill:#f9f9f9
```

**Sources:** [tests/integration_tests/readme_sync.rs:1-20](), [src/help.rs:8-39](), [src/help.rs:170-174]()

## AUTO-GENERATED Marker System

Documentation files use `AUTO-GENERATED` HTML comment markers to denote regions managed by the sync system. The `readme_sync` integration tests validate these regions and automatically update them when out of sync.

### Marker Format

```html
<!-- ⚠️ AUTO-GENERATED from <source-id> — edit <source-file> to update -->
<content>
<!-- END AUTO-GENERATED -->
```

The `MARKER_PATTERN` regex in [tests/integration_tests/readme_sync.rs:47-54]() detects these regions. The system identifies the source based on the ID format:

| ID Format | Marker Type | Content Wrapper | Example |
|-----------|-----------|-----------------|---------|
| `path.snap` | Snapshot | ```` ```console ```` | `integration__help__list.snap` |
| `` `command` `` | Help | Unwrapped markdown | `` `wt list --help-page` `` |
| `path#anchor` | Section | Unwrapped markdown | `worktrunk.md#install..next-steps` |

### Sync Pipeline Architecture

The sync system uses a unified pipeline defined in [tests/integration_tests/readme_sync.rs:13-20]().

```mermaid
graph TB
    subgraph "Test Execution"
        CargoTest["cargo test readme_sync"]
        ReadmeTest["test_readme_examples_sync"]
        DocsTest["test_docs_snapshots_sync"]
    end
    
    subgraph "Content Processing (Code Entities)"
        ParseSnap["parse_snapshot_raw()"]
        ReplacePlaceholders["replace_placeholders()"]
        ConvertANSI["ansi_to_html::convert()"]
    end
    
    subgraph "Validation & Update"
        FindMarkers["MARKER_PATTERN.captures_iter()"]
        Compare["Compare current vs expected"]
        UpdateSection["update_section()"]
    end
    
    CargoTest --> ReadmeTest
    CargoTest --> DocsTest
    
    ReadmeTest --> FindMarkers
    DocsTest --> FindMarkers
    
    FindMarkers --> ParseSnap
    ParseSnap --> ReplacePlaceholders
    ReplacePlaceholders --> ConvertANSI
    ConvertANSI --> Compare
    
    Compare --> Match{"Matches?"}
    Match -->|No| UpdateSection
    Match -->|Yes| Pass["Test passes"]
    
    UpdateSection --> Fail["Fail with update message"]
    
    style ParseSnap fill:#f9f9f9
    style UpdateSection fill:#f9f9f9
```

**Sources:** [tests/integration_tests/readme_sync.rs:13-20](), [tests/integration_tests/readme_sync.rs:37-41](), [tests/integration_tests/readme_sync.rs:47-54]()

## Help Text Rendering

### Terminal and Markdown Output

The `PageMode` enum in [src/help.rs:65-68]() controls how help text is transformed for different surfaces.

- **`PageMode::Web`**: Keeps Zola shortcodes, HTML spans, and demo GIF figures for the docs site. It uses `ColorChoice::Always` to keep ANSI escapes for the docs pipeline to turn into HTML spans [src/help.rs:78-83]().
- **`PageMode::Plain`**: Strips these for portable markdown used in skill reference files. It uses `ColorChoice::Never` [src/help.rs:78-83]().

### Help Page Generation (`--help-page`)

Each command page flows through a specific transform pipeline [src/help.rs:10-39]():
1.  **`combine_command_docs()`**: Assembles the definition, subtitle, and `after_long_help` [src/help.rs:18]().
2.  **`convert_dollar_console_to_terminal()`**: Rewrites `$`-prefixed console blocks into `{% terminal() %}` shortcodes [src/help.rs:55](), [src/help.rs:91]().
3.  **`post_process_for_html()`**: Converts CLI markers (like `[experimental]`) into HTML spans [src/help.rs:25-28]().

**Sources:** [src/help.rs:10-39](), [src/help.rs:65-83](), [docs/CLAUDE.md:113-136]()

## Zola Site Architecture

The documentation site at worktrunk.dev is built using the **Zola** static site generator.

### Theme and Layout

The "warm workbench" theme is implemented primarily in `docs/sass/custom.scss` and `docs/templates/base.html`. Key features include:
- **Layout Variables**: Uses CSS variables like `--wt-header-height` (60px) and `--wt-main-padding-top` (40px) to ensure sticky headers and TOC anchors align perfectly [docs/CLAUDE.md:52-62]().
- **iOS Viewport Polyfill**: A script in `base.html` captures `window.innerHeight` and sets `--vh-full` to prevent layout jank on mobile browsers [docs/templates/base.html:48-75]().
- **1Password Extension Workaround**: A `MutationObserver` renames `language-*` classes to `lang-*` to prevent the 1Password extension from stripping syntax highlighting [docs/templates/base.html:6-32]().

**Sources:** [docs/sass/custom.scss:1-28](), [docs/templates/base.html:6-32](), [docs/templates/base.html:48-75](), [docs/CLAUDE.md:52-62]()

## Demo Tape Generation

Worktrunk uses a custom build system for generating GIF demos using **VHS**.

### Build Pipeline

The `docs/demos/build` script manages the lifecycle of a demo recording:
1.  **`prepare_demo_repo()`**: Creates an isolated Git repository with specific fixtures [docs/demos/build:121]().
2.  **`DemoEnv`**: Manages isolated home and repository paths for the recording [docs/demos/shared/lib.py:203-230]().
3.  **`ensure_vhs_binary()`**: Builds a custom VHS fork that supports keystroke overlays [docs/demos/shared/lib.py:120-172]().

### TUI Validation

Because standard text snapshots cannot capture TUI interactions (like Zellij or Claude Code), the system uses OCR-based validation:
- **`TUI_CHECKPOINTS`**: Defines frame numbers and expected text patterns [docs/demos/shared/validation.py]().
- **OCR Pipeline**: Uses `ffmpeg` to extract frames and `tesseract` to verify the UI state [docs/demos/CLAUDE.md:69-77]().

**Sources:** [docs/demos/build:1-12](), [docs/demos/shared/lib.py:203-230](), [docs/demos/shared/lib.py:120-172](), [docs/demos/CLAUDE.md:69-77]()

---

# Page: Release Process

# Release Process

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
- [dist-workspace.toml](dist-workspace.toml)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



This document describes the end-to-end release workflow for Worktrunk, from version bumping through binary distribution. It covers the structured release pipeline including mandatory changelog verification, automated multi-platform builds via `cargo-dist`, and publishing to crates.io and Homebrew.

---

## Release Pipeline Overview

The release process follows a highly structured workflow with automated validation and distribution. The process is designed to ensure safety invariants, particularly around the data-loss surface inherent in a tool that manages git worktrees and branches.

### Release Flow Logic

The following diagram maps the release stages to the specific code entities and automation scripts involved:

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User: 'Cut a release'"]
    end

    subgraph "Preparation & Validation"
        Sync["Sync release branch with main"]
        PreMerge["wt hook pre-merge --yes"]
        Audit["Data-Loss Surface Review"]
    end

    subgraph "Version Management"
        Bump["cargo release <version>"]
        Changelog["Update CHANGELOG.md"]
        FinalCommit["Final Release Commit"]
    end

    subgraph "Distribution Automation"
        Tag["git tag vX.Y.Z && git push"]
        Workflow["release.yaml (GitHub Actions)"]
        Dist["dist build"]
        Crates["cargo publish (OIDC)"]
        Brew["publish-homebrew job"]
    end

    UserReq --> Sync
    Sync --> PreMerge
    PreMerge --> Audit
    Audit --> Bump
    Bump --> Changelog
    Changelog --> FinalCommit
    FinalCommit --> Tag
    Tag --> Workflow
    Workflow --> Dist
    Workflow --> Crates
    Workflow --> Brew

    style Audit stroke-width:4px
```

**Sources:** [.github/workflows/release.yaml:48-53](), [.config/wt.toml:20-30]()

---

## Pre-Release Validation

### Test Execution
Before starting the release process, the full test suite must pass using the project's hook system. This ensures that all platform-specific tests and integration suites are green.

```bash
wt hook pre-merge --yes
```

This runs the hooks defined in `.config/wt.toml`, including:
- **Lockfile sync**: `cargo update --workspace --locked` [.config/wt.toml:26]()
- **Pre-commit checks**: `pre-commit run --all-files` [.config/wt.toml:27]()
- **Snapshot tests**: `cargo insta test` with nextest and orphan detection [.config/wt.toml:28]()
- **Documentation tests**: `cargo test --doc` [.config/wt.toml:29]()
- **Private API docs**: `cargo doc --document-private-items` [.config/wt.toml:30]()

### Nightly Safety Net
The `nightly.yaml` workflow runs daily to catch regressions that are too slow for PR-level CI [.github/workflows/nightly.yaml:1-12]():
- **Feature Powerset**: Compiles and tests every combination of `cli`, `syntax-highlighting`, and `git-wt` features [.github/workflows/nightly.yaml:92-100]().
- **MSRV Verification**: Ensures the project still builds on the Minimum Supported Rust Version [.github/workflows/ci.yaml:195-198]().
- **Nix Flake**: Validates the `flake.nix` packaging environment [.github/workflows/nightly.yaml:10]().

**Sources:** [.config/wt.toml:20-30](), [.github/workflows/nightly.yaml:1-12](), [.github/workflows/ci.yaml:195-198]()

---

## Changelog and Versioning

### Changelog Verification
Entries in `CHANGELOG.md` are organized by category: `Improved`, `Fixed`, `Documentation`, and `Internal`. Release agents are expected to verify that every user-facing entry accurately reflects the technical changes by auditing the git history.

### Version Bumping
The project uses `cargo-release` for the version bump, which updates the version in `Cargo.toml` and reconciles the lockfile. 

**Sources:** [.github/workflows/release.yaml:25-37]()

---

## Automated Distribution

### GitHub Actions Release Workflow
The `release.yaml` workflow (autogenerated by `cargo-dist`) is the primary distribution engine. It is triggered by the push of a SemVer-compliant git tag [.github/workflows/release.yaml:48-53]().

#### Data Flow in release.yaml

```mermaid
graph LR
    Tag["Git Tag Push"] --> Plan["'plan' Job"]
    Plan --> Build["'build-local-artifacts' Job"]
    Build --> Publish["'publish' Job"]

    subgraph "build-local-artifacts (dist build)"
        B1["aarch64-apple-darwin"]
        B2["x86_64-apple-darwin"]
        B3["x86_64-unknown-linux-musl"]
        B4["x86_64-pc-windows-msvc"]
    end

    subgraph "publish (release environment)"
        P1["GitHub Release Assets"]
        P2["crates.io (Trusted Publishing)"]
        P3["Homebrew Tap Update"]
    end

    Build --> P1
    Build --> P2
    Build --> P3
```

### cargo-dist Configuration
Configuration for the build pipeline is defined in `dist-workspace.toml` [.刻-workspace.toml:1-34]():
- **Installers**: Generates `shell`, `powershell`, and `homebrew` installers [.刻-workspace.toml:17]().
- **Homebrew**: Publishes to `max-sixty/homebrew-worktrunk` as the `wt` formula [.刻-workspace.toml:19-21]().
- **Targets**: Builds for Apple Silicon, Intel Mac, Linux (musl), and Windows (MSVC) [.刻-workspace.toml:25]().
- **Features**: The `git-wt` binary is explicitly enabled in release builds to avoid naming conflicts on Windows [.刻-workspace.toml:31]().

### Security and Environments
Release secrets are strictly scoped using GitHub Environments [.github/CLAUDE.md:27-38]():
- **`signing`**: Admits any tag; holds `SIGNPATH_API_TOKEN` for binary signing [.github/CLAUDE.md:38]().
- **`release`**: Admits any tag; holds `TEND_BOT_TOKEN` for publishing to Homebrew and Winget [.github/CLAUDE.md:37]().
- **crates.io**: Uses OIDC-based **Trusted Publishing**, so no long-lived token is stored in the repository [.github/CLAUDE.md:78-81]().

**Sources:** [.github/workflows/release.yaml:56-62](), [dist-workspace.toml:1-33](), [.github/CLAUDE.md:27-38]()

---

## Post-Release Tasks

### Documentation Deployment
Once the release commit lands on `main`, the `publish-docs.yaml` workflow triggers [.github/workflows/publish-docs.yaml:5-10](). It:
1. Installs **Zola** [.github/workflows/publish-docs.yaml:25-28]().
2. Clones the `worktrunk-assets` repository to include static assets like demo tapes [.github/workflows/publish-docs.yaml:30-35]().
3. Builds the site and deploys to GitHub Pages via OIDC [.github/workflows/publish-docs.yaml:37-68]().

### Performance Tracking
The `benchmarks.yaml` workflow runs daily to append performance metrics to a time-series gist owned by `worktrunk-bot` [.github/workflows/benchmarks.yaml:76-89](). This ensures that release-over-release performance regressions are visible even if they don't block the CI pipeline [.github/workflows/benchmarks.yaml:1-9]().

**Sources:** [.github/workflows/publish-docs.yaml:5-68](), [.github/workflows/benchmarks.yaml:1-110]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/lychee.toml](.config/lychee.toml)
- [.config/tend.yaml](.config/tend.yaml)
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
- [.github/workflows/tend-ci-fix.yaml](.github/workflows/tend-ci-fix.yaml)
- [.github/workflows/tend-mention.yaml](.github/workflows/tend-mention.yaml)
- [.github/workflows/tend-nightly.yaml](.github/workflows/tend-nightly.yaml)
- [.github/workflows/tend-notifications.yaml](.github/workflows/tend-notifications.yaml)
- [.github/workflows/tend-review-runs.yaml](.github/workflows/tend-review-runs.yaml)
- [.github/workflows/tend-review.yaml](.github/workflows/tend-review.yaml)
- [.github/workflows/tend-triage.yaml](.github/workflows/tend-triage.yaml)
- [.github/workflows/tend-weekly.yaml](.github/workflows/tend-weekly.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



This page describes the day-to-day development workflow for contributing to worktrunk, including quality gates, testing strategies, coverage requirements, and documentation maintenance.

---

## Pre-Merge Quality Gate

The primary quality gate before merging changes is the `pre-merge` hook, which orchestrates all validation checks in a single command.

### Running the Full Check

```bash
wt hook pre-merge --yes
```

This command executes the full suite of validations required for a PR to pass CI. The `--yes` flag auto-approves any hook prompts, enabling non-interactive usage [.github/workflows/ci.yaml:115]().

### Pre-Merge Hook Architecture

The `wt hook pre-merge` command executes a pipeline defined in the project configuration [.config/wt.toml:20-30](). It ensures consistency across the lockfile, code quality, and documentation.

**Pre-Merge Hook Flow:**

| Hook ID | Command | Purpose |
| :--- | :--- | :--- |
| `lockfile` | `cargo update --workspace --locked` | Assert `Cargo.lock` is in sync with `Cargo.toml` before builds [.config/wt.toml:26](). |
| `pre-commit` | `pre-commit run --all-files` | Runs linters, formatters, and custom project audits [.config/wt.toml:27](). |
| `insta` | `cargo insta test ...` | Executes the full test suite (via `nextest`) and verifies snapshots [.config/wt.toml:28](). |
| `doctest` | `cargo test --doc` | Validates code examples in documentation [.config/wt.toml:29](). |
| `doc` | `cargo doc --no-deps` | Ensures the rustdoc build succeeds without warnings [.config/wt.toml:30](). |

```mermaid
graph TB
    PM["wt hook pre-merge --yes"]
    
    subgraph "Lockfile Stage"
        LF["cargo update --workspace --locked"]
    end
    
    subgraph "Pre-Commit Stage"
        PC["pre-commit run --all-files"]
        CLIPPY["clippy lints"]
        FMT["rustfmt checks"]
        TYPOS["typos checks"]
        AUDIT["custom project audits"]
    end
    
    subgraph "Test Stage"
        NEXTEST["cargo nextest run"]
        INSTA["insta snapshot check"]
        DOCTEST["cargo test --doc"]
    end
    
    subgraph "Documentation Stage"
        DOCBUILD["cargo doc -D warnings"]
    end
    
    PM --> LF
    LF --> PC
    PC --> CLIPPY
    PC --> FMT
    PC --> TYPOS
    PC --> AUDIT
    PC --> NEXTEST
    NEXTEST --> INSTA
    NEXTEST --> DOCTEST
    PM --> DOCBUILD
```

**Sources:** [.config/wt.toml:20-30](), [.github/workflows/ci.yaml:114-115](), [.pre-commit-config.yaml:1-89]()

---

## Local Development Hooks

Worktrunk uses its own hook system to manage the development lifecycle of the repository itself.

### Post-Start (Worktree Creation)
When creating a new worktree for a feature, `wt` runs `post-start` hooks to prepare the environment [.config/wt.toml:1-9]().
- **Dependency Copying**: `wt step copy-ignored` uses CoW (Copy-on-Write) to bring the `target/` directory from the main worktree, reducing rebuild times from minutes to seconds [.config/wt.toml:2-3]().
- **Background Services**: `wt step tether` starts a `zola serve` instance for documentation preview, automatically tied to the worktree's lifecycle [.config/wt.toml:9]().

### Post-Merge (Integration)
After a successful `wt merge`, hooks perform cleanup and local installation [.config/wt.toml:11-18]().
- **Local Install**: `cargo install --path .` ensures the developer's global `wt` binary is updated to the latest version [.config/wt.toml:17]().
- **Main Branch Sync**: If merging into `main`, it automatically pulls and pushes to keep the remote in sync [.config/wt.toml:18]().

**Sources:** [.config/wt.toml:1-18]()

---

## Testing Infrastructure

Worktrunk uses `nextest` for test execution and `insta` for snapshot testing.

### Test Execution Requirements
- **PTY Tests**: Tests involving shell integration or terminal interaction require a PTY. When running in environments that lack an input handler, set `NEXTEST_NO_INPUT_HANDLER=1` [.github/workflows/nightly.yaml:188-190]().
- **Snapshot Integrity**: The `insta` hook runs with `--unreferenced reject` on Linux to ensure no orphaned snapshot files are left in the codebase [.config/wt.toml:28]().
- **Sandbox Leaks**: CI verifies that no untracked files are left in the working tree after tests run (e.g., `.profraw` files), which indicates a test wrote outside its temporary sandbox [.github/workflows/ci.yaml:121-128]().

### Code Coverage
Coverage is collected and uploaded to Codecov [.github/workflows/ci.yaml:137-144]().
- **Requirements**: New features should include integration tests that exercise the CLI entry points.
- **CI Gate**: The `test` job runs on Linux, macOS, and Windows to ensure cross-platform coverage [.github/workflows/ci.yaml:73-84]().

**Sources:** [.github/workflows/ci.yaml:73-84](), [.github/workflows/ci.yaml:121-128](), [.config/wt.toml:28]()

---

## Contribution Guidelines

### Code Quality Audits
The project uses `pre-commit` to enforce specific Rust patterns via `pygrep` [.pre-commit-config.yaml:45-89]().

| Audit Rule | Rationale |
| :--- | :--- |
| `no-dbg` | Prevents merging `dbg!` macros [.pre-commit-config.yaml:54-59](). |
| `no-manual-ansi` | Requires using `anstyle` or `osc8` instead of raw escape sequences [.pre-commit-config.yaml:60-69](). |
| `no-std-canonicalize` | Requires `dunce::canonicalize` to avoid Windows UNC path prefixes (`\\?\`) [.pre-commit-config.yaml:70-75](). |
| `no-direct-cmd-output` | Requires `shell_exec::Cmd` instead of `std::process::Command::output()` for consistent logging [.pre-commit-config.yaml:76-88](). |

### Documentation Sync
Documentation is auto-generated from the CLI definition.
- **Source**: `src/cli/mod.rs` is the source of truth for command help text [.github/workflows/publish-docs.yaml:10]().
- **Sync**: Changes to the CLI require a documentation rebuild via Zola [.github/workflows/publish-docs.yaml:37-39]().

### Release Process
Releases are automated via `cargo-dist` [.github/workflows/release.yaml:1-12]().
1. **Tagging**: Pushing a SemVer tag (e.g., `v0.74.0`) triggers the `release` workflow [.github/workflows/release.yaml:50-52]().
2. **Artifacts**: `dist` builds binaries for Linux, macOS, and Windows [.github/workflows/release.yaml:97-115]().
3. **Publishing**: Artifacts are uploaded to GitHub Releases and the crate is published to crates.io [.github/workflows/release.yaml:10-12]().

**Sources:** [.pre-commit-config.yaml:45-89](), [.github/workflows/publish-docs.yaml:10-39](), [.github/workflows/release.yaml:1-52]()

---

# Page: Appendices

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

# Page: Cross-Platform Considerations

# Cross-Platform Considerations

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
- [plugins/worktrunk/skills/worktrunk/reference/shell-integration.md](plugins/worktrunk/skills/worktrunk/reference/shell-integration.md)
- [rust-toolchain.toml](rust-toolchain.toml)
- [skills/worktrunk/reference/shell-integration.md](skills/worktrunk/reference/shell-integration.md)
- [src/git/reap.rs](src/git/reap.rs)
- [src/shell/snapshots/worktrunk__shell__tests__init_bash.snap](src/shell/snapshots/worktrunk__shell__tests__init_bash.snap)
- [src/shell/snapshots/worktrunk__shell__tests__init_powershell.snap](src/shell/snapshots/worktrunk__shell__tests__init_powershell.snap)
- [src/shell/snapshots/worktrunk__shell__tests__init_zsh.snap](src/shell/snapshots/worktrunk__shell__tests__init_zsh.snap)
- [src/shell/snapshots/worktrunk__shell__tests__shell_init_with_custom_prefix.snap](src/shell/snapshots/worktrunk__shell__tests__shell_init_with_custom_prefix.snap)
- [tests/integration_tests/shell_integration_windows.rs](tests/integration_tests/shell_integration_windows.rs)
- [tests/integration_tests/shell_powershell.rs](tests/integration_tests/shell_powershell.rs)

</details>



This page documents platform-specific implementation details, limitations, and workarounds required for worktrunk to run on Windows, macOS, and Linux. It covers binary naming conflicts, path handling differences, shell integration architecture variations, and platform-specific testing strategies.

For shell integration implementation details (directive passing protocol, completion systems), see [Shell Integration Deep Dive](). For build system and dependency management, see [Build System and Dependencies]().

---

## Binary Naming and Installation Strategy

Worktrunk provides two binary names to handle platform-specific conflicts, particularly on Windows.

| Binary | Platform | Purpose |
|--------|----------|---------|
| `wt` | Unix (Linux, macOS) | Default command name |
| `git-wt` | Windows (primary) | Avoids conflict with Windows Terminal (`wt.exe`) |

### Windows Terminal Conflict

On Windows, the `wt` command is reserved for Windows Terminal, creating a naming collision. The resolution strategy involves providing a secondary `git-wt` binary that allows worktrunk to be invoked as a Git subcommand (`git wt`).

**Binary Naming Conflict Resolution**
```mermaid
graph TD
    ["User installs worktrunk"] --> Method{"Installation method?"}
    Method -->|"Recommended"| Winget["Winget install"]
    Method -->|"From source"| Cargo["Cargo install"]
    
    Winget --> GitWT["git-wt binary installed"]
    Cargo --> Feature{"--features git-wt?"}
    Feature -->|"Yes"| WTBin["wt + git-wt installed"]
    Feature -->|"No (default)"| GitWT
    
    GitWT --> Usage1["Use: git wt switch"]
    WTBin --> Aliases{"App Execution Aliases?"}
    Aliases -->|"Disabled"| Usage2["Use: wt switch"]
    Aliases -->|"Enabled (default)"| Conflict["Windows Terminal takes precedence"]
```
Sources: [Cargo.toml:61-74]()

### Installation Configuration

The `git-wt` feature flag controls binary installation:

[Cargo.toml:54-56]()
[Cargo.toml:61-74]()

```toml
[features]
# Install git-wt binary so `git wt` works as a git subcommand
git-wt = []

[[bin]]
name = "wt"
path = "src/main.rs"
required-features = ["cli"]

# Also install as git-wt so `git wt <command>` works as a git subcommand.
# Primarily useful on Windows where `wt` conflicts with Windows Terminal.
[[bin]]
name = "git-wt"
path = "src/git_wt.rs"
required-features = ["cli", "git-wt"]
```

Sources: [Cargo.toml:54-74]()

---

## Path Handling Differences

Cross-platform path handling requires careful attention to Windows verbatim paths and path separators.

### Verbatim Path Problem

Windows path canonicalization can produce verbatim paths (`\\?\C:\path\to\file`) which external tools like Git cannot handle. Worktrunk uses the `dunce` crate to ensure paths remain compatible with the Git CLI.

**Path Canonicalization Data Flow**
```mermaid
graph LR
    Input["User path:<br/>~/repo/feature"] --> Canonicalize{"Canonicalize<br/>for platform"}
    Canonicalize -->|"Unix"| Unix["Unix result:<br/>/home/user/repo/feature"]
    Canonicalize -->|"Windows"| WindowsRaw["Windows std::fs:<br/>\\?\C:\Users\user\repo\feature"]
    WindowsRaw --> Dunce["dunce::simplified()"]
    Dunce --> WindowsClean["Windows result:<br/>C:\Users\user\repo\feature"]
    
    Unix --> Git["✓ Git accepts"]
    WindowsClean --> Git
    WindowsRaw --> GitFail["✗ Git rejects"]
```
Sources: [Cargo.toml:138-140]()

### Shell-Specific Implementations

Shell integration varies significantly across platforms due to shell availability and syntax compatibility.

| Shell | Platform | Support Status | Implementation File |
|-------|----------|----------------|---------------------|
| Bash | Linux/macOS/Win | Full | [src/shell/snapshots/worktrunk__shell__tests__init_bash.snap:1-83]() |
| Zsh | Linux/macOS | Full | [src/shell/snapshots/worktrunk__shell__tests__init_zsh.snap:1-98]() |
| Fish | Linux/macOS | Full | [src/shell/snapshots/worktrunk__shell__tests__init_fish.snap:1-71]() |
| PowerShell | Windows | Full | [tests/integration_tests/shell_powershell.rs:1-182]() |

### PowerShell Quirks

PowerShell integration requires specific handling for flag passthrough and output streams:

1.  **Short Flag Passthrough**: The wrapper function uses `$args` instead of named parameters to avoid PowerShell consuming `-D` as the common `-Debug` parameter. [tests/integration_tests/shell_powershell.rs:72-121]()
2.  **Stdout Pollution**: The wrapper must not use `return $exitCode` as it writes the integer to the output stream, corrupting JSON captures. Instead, it relies on `$global:LASTEXITCODE`. [tests/integration_tests/shell_powershell.rs:123-182]()
3.  **Command Evaluation**: The `config_line` implementation uses `Out-String` to ensure `Invoke-Expression` handles the multi-line init script correctly. [tests/integration_tests/shell_powershell.rs:12-70]()

Sources: [tests/integration_tests/shell_powershell.rs:1-182](), [src/shell/snapshots/worktrunk__shell__tests__init_powershell.snap:1-125]()

---

## Testing Across Platforms

### CI Matrix

Worktrunk is tested across Linux, macOS, and Windows in GitHub Actions to ensure cross-platform compatibility.

[.github/workflows/ci.yaml:73-86]()

```yaml
  test:
    strategy:
      fail-fast: false
      matrix:
        include:
          - os: ubuntu-24.04
            name: linux
          - os: macos-15
            name: macos
          - os: windows-2022
            name: windows
```

On Windows, CI uses the `D:` drive for temporary files to bypass I/O bottlenecks and path length issues. [.github/workflows/ci.yaml:99-106]()

### Shell Integration Testing

The `shell-integration-tests` feature gates PTY-based tests that exercise real shell environments. [.github/workflows/nightly.yaml:93-110]()

**Shell Testing Matrix**
```mermaid
graph TD
    subgraph "Platform Runners"
        Linux["ubuntu-24.04"]
        MacOS["macos-15"]
        Win["windows-2022"]
    end
    
    Linux -->|"Installs"| LShells["bash, zsh, fish, nushell"]
    MacOS -->|"Installs"| MShells["bash, zsh, fish, nushell"]
    Win -->|"Native"| WShells["pwsh (PowerShell Core)"]
    
    LShells --> PTYTests["PTY Integration Tests"]
    MShells --> PTYTests
    WShells --> PSExp["PowerShell Expression Tests"]
```
Sources: [.github/actions/test-setup/action.yaml:56-72](), [.github/workflows/ci.yaml:99-106](), [tests/integration_tests/shell_powershell.rs:6-8]()

### Feature Powerset Validation

The `nightly` workflow validates that worktrunk compiles and tests pass across all feature combinations, including the `git-wt` binary and `shell-integration-tests`. [.github/workflows/nightly.yaml:92-148]()

Sources: [.github/workflows/nightly.yaml:92-148](), [Cargo.toml:48-56]()

---

## Performance Optimization

Platform-specific optimizations are used to speed up common operations like copying ignored files.

[Cargo.toml:145-145]()
[.config/wt.toml:1-3]()

Worktrunk uses `reflink-copy` to perform Copy-on-Write (CoW) copies of the `target/` directory when creating new worktrees via `wt step copy-ignored`. This is supported on filesystems like APFS (macOS) and XFS/Btrfs (Linux). On Windows, it falls back to standard copy or manual symlinking if configured.

Sources: [Cargo.toml:145-145](), [.config/wt.toml:1-3]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benches/CLAUDE.md](benches/CLAUDE.md)
- [benches/alias.rs](benches/alias.rs)
- [benches/completion.rs](benches/completion.rs)
- [benches/list.rs](benches/list.rs)
- [benches/picker_preview.rs](benches/picker_preview.rs)
- [benches/prune.rs](benches/prune.rs)
- [benches/remove.rs](benches/remove.rs)
- [benches/time_to_first_output.rs](benches/time_to_first_output.rs)
- [src/commands/CLAUDE.md](src/commands/CLAUDE.md)
- [src/commands/list/collect/tasks.rs](src/commands/list/collect/tasks.rs)
- [src/commands/picker/items.rs](src/commands/picker/items.rs)
- [src/commands/picker/mod.rs](src/commands/picker/mod.rs)
- [src/commands/picker/pr_pane.rs](src/commands/picker/pr_pane.rs)
- [src/commands/picker/preview.rs](src/commands/picker/preview.rs)
- [src/commands/picker/preview_cache.rs](src/commands/picker/preview_cache.rs)
- [src/commands/picker/preview_orchestrator.rs](src/commands/picker/preview_orchestrator.rs)
- [src/commands/picker/progressive_handler.rs](src/commands/picker/progressive_handler.rs)
- [src/commands/picker/prs.rs](src/commands/picker/prs.rs)
- [src/git/error.rs](src/git/error.rs)
- [src/git/mod.rs](src/git/mod.rs)
- [src/git/repository/config.rs](src/git/repository/config.rs)
- [src/git/repository/diff.rs](src/git/repository/diff.rs)
- [src/git/repository/integration.rs](src/git/repository/integration.rs)
- [src/git/repository/mod.rs](src/git/repository/mod.rs)
- [src/git/repository/sha_cache.rs](src/git/repository/sha_cache.rs)
- [src/git/repository/tests.rs](src/git/repository/tests.rs)
- [src/git/repository/working_tree.rs](src/git/repository/working_tree.rs)
- [tests/helpers/wt-perf/src/lib.rs](tests/helpers/wt-perf/src/lib.rs)
- [tests/helpers/wt-perf/src/main.rs](tests/helpers/wt-perf/src/main.rs)
- [tests/integration_tests/git_error_display.rs](tests/integration_tests/git_error_display.rs)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap)
- [tests/integration_tests/switch_picker.rs](tests/integration_tests/switch_picker.rs)

</details>



This document explains worktrunk's performance optimization strategies, including parallel execution, caching, resource contention management, and progressive rendering. For cross-platform compatibility considerations, see [Cross-Platform Considerations](#7.1).

## Rayon Thread Pool Configuration

Worktrunk uses Rayon for parallel operations, configured at startup with a custom thread count based on workload characteristics.

### Thread Count Strategy

The global Rayon thread pool is configured to **2× CPU cores** to optimize for mixed I/O workloads:

```mermaid
graph LR
    subgraph "Thread Pool Sizing Logic"
        CPU["available_parallelism()"]
        MULT["× 2"]
        ENV["RAYON_NUM_THREADS env?"]
        THREADS["Thread Count"]
        
        ENV -->|Set| THREADS
        ENV -->|Not Set| CPU
        CPU --> MULT
        MULT --> THREADS
    end
    
    subgraph "Rationale"
        IO["I/O-bound tasks<br/>(git commands, network)"]
        COMPUTE["CPU-bound tasks<br/>(parsing, rendering)"]
        OVERLAP["Allow blocked threads<br/>to overlap with compute"]
        
        IO --> OVERLAP
        COMPUTE --> OVERLAP
    end
```

**Implementation**: [src/main.rs:102-118]()

The 2× multiplier allows threads blocked on I/O (git operations, CI status checks) to overlap with compute work (parsing, layout calculation). Override with `RAYON_NUM_THREADS=N` for benchmarking.

**Sources**: [src/main.rs:102-118]()

## Repository Caching System

The `RepoCache` provides memoization for expensive git operations, shared across all clones of a `Repository` instance via `Arc`.

### Cache Architecture

```mermaid
graph TB
    subgraph "Repository Instance"
        REPO["Repository<br/>{discovery_path, git_common_dir}"]
        CACHE["Arc&lt;RepoCache&gt;<br/>Shared cache"]
        REPO --> CACHE
    end
    
    subgraph "Repo-Wide Cache (OnceCell)"
        BARE["is_bare: OnceCell&lt;bool&gt;"]
        REPOPATH["repo_path: OnceCell&lt;PathBuf&gt;"]
        DEFBR["default_branch: OnceCell&lt;Option&lt;String&gt;&gt;"]
        INVALID["invalid_default_branch: OnceCell&lt;Option&lt;String&gt;&gt;"]
        TARGET["integration_target: OnceCell&lt;Option&lt;String&gt;&gt;"]
        REMOTE["primary_remote: OnceCell&lt;Option&lt;String&gt;&gt;"]
        URL["primary_remote_url: OnceCell&lt;Option&lt;String&gt;&gt;"]
        PROJID["project_identifier: OnceCell&lt;String&gt;"]
        PROJCFG["project_config: OnceCell&lt;Option&lt;ProjectConfig&gt;&gt;"]
    end
    
    subgraph "Hash-Based Cache (DashMap)"
        MERGE["merge_base: DashMap&lt;(String, String), Option&lt;String&gt;&gt;"]
        AHEAD["ahead_behind: DashMap&lt;(String, String), (usize, usize)&gt;"]
    end
    
    subgraph "Process-Wide Statics (DashMap)"
        WTROOT["WORKTREE_ROOTS"]
        GDIR["GIT_DIRS"]
        CURBR["CURRENT_BRANCHES"]
    end
    
    CACHE --> BARE
    CACHE --> REPOPATH
    CACHE --> DEFBR
    CACHE --> INVALID
    CACHE --> TARGET
    CACHE --> REMOTE
    CACHE --> URL
    CACHE --> PROJID
    CACHE --> PROJCFG
    CACHE --> MERGE
    CACHE --> AHEAD
    CACHE --> WTROOT
    CACHE --> GDIR
    CACHE --> CURBR
```

### Cache Granularity

Worktrunk utilizes three distinct layers of caching to minimize process forking and I/O [src/git/repository/mod.rs:25-59]():

1.  **RepoCache (Per-Instance)**: Lives for the duration of a CLI command. Holds repo-wide values like config and worktree inventory [src/git/repository/mod.rs:26-27]().
2.  **Process-wide Statics**: `LazyLock<DashMap>` containers keyed by canonicalized paths. Survives across `Repository` instances in the same process (critical for tests and the picker) [src/git/repository/mod.rs:28-32]().
3.  **Persistent On-Disk Cache**: SHA-keyed JSON files stored under `.git/wt/cache/`. Survives across separate CLI invocations [src/git/repository/mod.rs:45-46]().

| Cache Type | Data Structure | Key | Persistence | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Repo-wide** | `OnceCell` | N/A | Process | Properties same for all worktrees |
| **Merge-base** | `DashMap` | `(SHA, SHA)` | Disk | Ancestor calculations [src/git/repository/mod.rs:64-68]() |
| **Ahead/behind** | `DashMap` | `(base, branch)` | Disk | Batch commit counting |
| **Commit-to-Tree** | `DashMap` | `SHA` | Process | `wt list` row metadata [src/git/repository/mod.rs:56]() |
| **Worktree Roots** | `DashMap` | `PathBuf` | Process | Path resolution [src/git/repository/mod.rs:29]() |

**Key insight**: `Arc<RepoCache>` is shared across cloned `Repository` instances, enabling cache reuse in parallel operations without locks on the outer container [src/git/repository/mod.rs:77-80]().

**Sources**: [src/git/repository/mod.rs:19-111]()

### Cache Invariants

Values that change during command execution are **intentionally excluded** from caching to prevent stale data in hooks or subsequent steps [src/git/repository/mod.rs:82-87]():
*   `WorkingTree::is_dirty()`: Changes as files are staged/committed.
*   `WorkingTree::head_sha()`: HEAD moves on commit, rebase, or merge.

**Sources**: [src/git/repository/mod.rs:82-111]()

## Heavy Operations Semaphore

The `HEAVY_OPS_SEMAPHORE` prevents excessive parallelism on mmap-intensive git operations that thrash shared resources like the commit-graph and pack files [src/git/mod.rs:22-34]().

### Mmap Contention Problem

Concurrent git processes accessing large `commit-graph` or pack files can cause significant I/O thrashing. Worktrunk limits these "heavy" operations to a fixed permit count [src/git/mod.rs:25-30]().

```mermaid
graph TB
    subgraph "Without Semaphore"
        T1["Thread 1: git rev-list"]
        T2["Thread 2: git rev-list"]
        T3["Thread 3: git diff"]
        T4["Thread 4: git diff"]
        T5["Thread 5: git rev-list"]
        T6["Thread 6: git diff"]
        T7["Thread 7: git rev-list"]
        T8["Thread 8: git diff"]
        
        T1 --> CG["commit-graph<br/>(mmap)"]
        T2 --> CG
        T5 --> CG
        T7 --> CG
        T3 --> PF["pack files<br/>(mmap)"]
        T4 --> PF
        T6 --> PF
        T8 --> PF
        
        CG -.->|Thrashing| SLOW1["Slow I/O<br/>Cache evictions"]
        PF -.->|Thrashing| SLOW1
    end
    
    subgraph "With Semaphore (4 permits)"
        S1["Thread 1: git rev-list"]
        S2["Thread 2: git diff"]
        S3["Thread 3: git rev-list"]
        S4["Thread 4: git diff"]
        W5["Thread 5: waiting"]
        W6["Thread 6: waiting"]
        W7["Thread 7: waiting"]
        W8["Thread 8: waiting"]
        
        S1 --> CG2["commit-graph<br/>(mmap)"]
        S3 --> CG2
        S2 --> PF2["pack files<br/>(mmap)"]
        S4 --> PF2
        
        CG2 -.->|Stable| FAST["Efficient I/O<br/>Cache hits"]
        PF2 -.->|Stable| FAST
    end
```

### Implementation

The semaphore limits concurrent heavy operations to **4 permits**. This value was chosen based on empirical testing showing a **25.6% improvement** on 4-worktree repositories by balancing parallelism against mmap contention [src/git/mod.rs:25-29]().

**Global semaphore**: [src/git/mod.rs:36]()
```rust
static HEAVY_OPS_SEMAPHORE: LazyLock<Semaphore> = LazyLock::new(|| Semaphore::new(4));
```

### Protected Operations
Heavy operations acquire a permit before executing:
*   `git rev-list --count`: Accesses `commit-graph` via mmap [src/git/mod.rs:32]().
*   `git diff --shortstat`: Accesses pack files and indexes via mmap [src/git/mod.rs:33]().

**Sources**: [src/git/mod.rs:22-37]()

## Progressive Rendering Pipeline

The `wt list` and `wt switch` (picker) commands use a progressive rendering architecture to display a "Skeleton" immediately while background tasks fetch expensive data [src/commands/picker/mod.rs:3-9]().

### Skeleton Performance
The skeleton renders after a minimal set of git forks (approx. 5-6). On a representative repo, **Time-to-skeleton** is roughly **~96ms**, while full parallel execution can take **>1s** [src/commands/picker/mod.rs:59-62]().

### Integration Detection Strategies
Integration checks are ordered by computational cost (cheapest first) to allow early exit [src/git/mod.rs:99-105]():

| Order | Reason | Implementation | Cost |
| :--- | :--- | :--- | :--- |
| 1 | `SameCommit` | SHA comparison | ~1ms |
| 2 | `Ancestor` | `merge-base --is-ancestor` | ~1ms |
| 3 | `NoAddedChanges` | Three-dot diff (`main...branch`) | ~50-100ms |
| 4 | `TreesMatch` | Tree SHA comparison | ~100-300ms |
| 5 | `MergeAddsNothing` | `merge-tree` simulation | ~500ms-2s |
| 6 | `PatchIdMatch` | Patch-id matching (squash-merge detection) | ~1-3s |

**Sources**: [src/git/mod.rs:90-153](), [src/commands/picker/mod.rs:1-63]()

## Benchmarking and Profiling

Worktrunk includes a comprehensive benchmarking suite and the `wt-perf` tool for performance analysis.

### Benchmark Groups
Benchmarks are categorized to track specific performance dimensions [benches/list.rs:3-11]():
*   `skeleton`: Measures time until the initial UI paints [benches/list.rs:4]().
*   `worktree_scaling`: Measures full execution scaling with worktree count [benches/list.rs:5]().
*   `full`: Realistic "everything at once" workload with many worktrees and branches [benches/list.rs:6-8]().
*   `large_repository`: Stress tests using a pinned upstream corpus (e.g., `rust-lang/rust`) [benches/list.rs:10-11]().

### Trace Analysis with wt-perf
The `wt-perf` tool can convert worktrunk's debug logs into Chrome Trace Format (JSON) for analysis in tools like Perfetto [src/commands/picker/mod.rs:83-91]().

```bash
RUST_LOG=debug wt switch 2> >(wt-perf trace > trace.json)
```

### Scaling Limits
To prevent pathological hangs on fast-moving monorepos, certain expensive checks are capped. For example, the `PatchIdMatch` scan is limited to the most recent **500 commits** on the target branch [src/git/repository/integration.rs:131]().

**Sources**: [benches/list.rs:1-180](), [benches/CLAUDE.md:1-135](), [src/git/repository/integration.rs:101-131](), [tests/helpers/wt-perf/src/lib.rs:1-202]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/static/.well-known/agent-skills/index.json](docs/static/.well-known/agent-skills/index.json)
- [flake.nix](flake.nix)
- [skills/worktrunk/SKILL.md](skills/worktrunk/SKILL.md)
- [src/commands/list/collect/mod.rs](src/commands/list/collect/mod.rs)
- [src/commands/list/collect/tasks.rs](src/commands/list/collect/tasks.rs)
- [src/commands/list/columns.rs](src/commands/list/columns.rs)
- [src/commands/list/layout.rs](src/commands/list/layout.rs)
- [src/commands/list/mod.rs](src/commands/list/mod.rs)
- [src/commands/list/model/item.rs](src/commands/list/model/item.rs)
- [src/commands/list/render.rs](src/commands/list/render.rs)
- [src/commands/merge.rs](src/commands/merge.rs)
- [src/commands/mod.rs](src/commands/mod.rs)
- [src/commands/picker/items.rs](src/commands/picker/items.rs)
- [src/commands/picker/mod.rs](src/commands/picker/mod.rs)
- [src/commands/picker/pr_pane.rs](src/commands/picker/pr_pane.rs)
- [src/commands/picker/preview.rs](src/commands/picker/preview.rs)
- [src/commands/picker/preview_cache.rs](src/commands/picker/preview_cache.rs)
- [src/commands/picker/preview_orchestrator.rs](src/commands/picker/preview_orchestrator.rs)
- [src/commands/picker/progressive_handler.rs](src/commands/picker/progressive_handler.rs)
- [src/commands/picker/prs.rs](src/commands/picker/prs.rs)
- [src/commands/repository_ext.rs](src/commands/repository_ext.rs)
- [src/git/error.rs](src/git/error.rs)
- [src/git/mod.rs](src/git/mod.rs)
- [src/git/repository/config.rs](src/git/repository/config.rs)
- [src/git/repository/diff.rs](src/git/repository/diff.rs)
- [src/git/repository/integration.rs](src/git/repository/integration.rs)
- [src/git/repository/mod.rs](src/git/repository/mod.rs)
- [src/git/repository/sha_cache.rs](src/git/repository/sha_cache.rs)
- [src/git/repository/tests.rs](src/git/repository/tests.rs)
- [src/git/repository/working_tree.rs](src/git/repository/working_tree.rs)
- [src/main.rs](src/main.rs)
- [src/output/handlers.rs](src/output/handlers.rs)
- [src/testing/mock_commands.rs](src/testing/mock_commands.rs)
- [src/testing/mod.rs](src/testing/mod.rs)
- [tests/CLAUDE.md](tests/CLAUDE.md)
- [tests/helpers/wt-perf/Cargo.toml](tests/helpers/wt-perf/Cargo.toml)
- [tests/integration_tests/bare_repository.rs](tests/integration_tests/bare_repository.rs)
- [tests/integration_tests/git_error_display.rs](tests/integration_tests/git_error_display.rs)
- [tests/integration_tests/remove.rs](tests/integration_tests/remove.rs)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__git_state_errors.snap)
- [tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap](tests/integration_tests/snapshots/integration__integration_tests__git_error_display__worktree_errors.snap)
- [tests/integration_tests/switch_picker.rs](tests/integration_tests/switch_picker.rs)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the **worktrunk** repository. It serves as a technical reference for onboarding engineers to bridge the gap between natural language descriptions and the underlying Rust implementation.

## Purpose and Scope

Worktrunk operates at the intersection of the Git filesystem, shell environments, and automated hook execution. Because it manages multiple concurrent working directories (worktrees), precise terminology is required to distinguish between different types of worktrees, branches, and states.

## Domain Concepts

### Worktree Taxonomy
Worktrunk classifies Git worktrees based on their role and origin to determine how they are managed (e.g., which can be pruned, which are "home").

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **Main Worktree** | The original Git directory created by `git clone` or `git init`. Bare repositories have none. | `WorkingTree::is_main()` in [src/git/repository/working_tree.rs:1-100]() |
| **Linked Worktree** | A worktree created via `git worktree add`. | `WorkingTree` struct in [src/git/repository/working_tree.rs:12-40]() |
| **Primary Worktree** | The "home" worktree. For normal repos, it is the **Main Worktree**. For bare repos, it is the worktree currently holding the **Default Branch**. | `Repository::primary_worktree()` in [src/git/repository/worktrees.rs:1-50]() |
| **Feature Worktree** | A linked worktree created for a specific feature branch. | N/A (Contextual usage in `wt switch`) |
| **Unborn Worktree** | A worktree created with `--orphan` that sits on a branch with no commits yet (null OID). | [CHANGELOG.md:37-38]() |

**Sources:** [CLAUDE.md:21-28](), [src/git/repository/working_tree.rs:12-40]()

### Branching and Integration
Concepts related to how branches relate to each other and the upstream remote.

*   **Default Branch:** The repository's primary development branch (e.g., `main` or `master`). Worktrunk caches this to avoid network calls.
    *   *Implementation:* `DefaultBranchName` enum in [src/git/mod.rs:1-50]().
*   **Target Branch:** The destination for a merge, rebase, or push operation.
    *   *Implementation:* `target` field in `MergeOptions` [src/commands/merge.rs:72-78]().
*   **Integration Reason:** The mathematical relationship between a feature branch and its target (e.g., `SameCommit`, `Ancestor`, `TreesMatch`).
    *   *Implementation:* `IntegrationReason` enum in [src/git/repository/integration.rs:1-50](), computed via `compute_integration_reason` in [src/commands/repository_ext.rs:1-50]().

**Sources:** [CLAUDE.md:21-30](), [src/git/repository/mod.rs:21-24](), [src/output/handlers.rs:26-26]()

## Codebase Jargon

### Shell Integration Entities
Worktrunk uses a "Directive Passing Protocol" to allow the binary to control the parent shell (e.g., changing directories).

```mermaid
graph TD
    subgraph "Natural Language Space"
        WRAPPER["'wt' Shell Function"]
        CD_DIRECTIVE["Change Directory Directive"]
        EXEC_DIRECTIVE["Execute Shell Directive"]
    end

    subgraph "Code Entity Space"
        SH_TMPL["templates/zsh.zsh"]
        ENV_CD["WORKTRUNK_DIRECTIVE_FILE"]
        ENV_EXEC["WORKTRUNK_DIRECTIVE_EXEC_FILE"]
        MKTEMP["mktemp in shell script"]
    end

    WRAPPER --- SH_TMPL
    CD_DIRECTIVE --- ENV_CD
    EXEC_DIRECTIVE --- ENV_EXEC
    ENV_CD --- MKTEMP
    ENV_EXEC --- MKTEMP
```

*   **Directive File:** Temporary files created by the shell wrapper. The Rust binary writes a path or script to these files, and the shell wrapper reads/executes them upon binary exit.
    *   *Code Pointer:* `WORKTRUNK_DIRECTIVE_FILE` mechanism described in [src/main.rs:32-34]().
*   **Lazy Completion:** A strategy where completions are only generated by the binary the first time the user hits `TAB`, then cached in the shell session.
    *   *Code Pointer:* [src/main.rs:17-17](), [src/main.rs:47-47]().

**Sources:** [src/main.rs:32-34](), [src/main.rs:40-57]()

### Execution and Safety
*   **Hook Gate:** A mechanism that collects required approvals for project-level hooks before execution.
    *   *Implementation:* `HookGate` in [src/main.rs:40-40]() and `ApprovedHookPlan` in [src/commands/hook_plan.rs:14-14]().
*   **Delayed Stream:** A UI pattern where output is buffered for a few hundred milliseconds. If the command finishes quickly, no output is shown; if it's slow, a progress spinner appears.
    *   *Implementation:* `Cmd::delayed_stream` in [CLAUDE.md:75-75]().
*   **Progressive Rendering:** The `wt list` technique of rendering a table skeleton immediately and filling in data (like CI status) asynchronously as it arrives.
    *   *Implementation:* `PLACEHOLDER` and `PLACEHOLDER_BLANK` in [src/commands/list/render.rs:22-29]().

**Sources:** [src/main.rs:13-13](), [src/commands/list/render.rs:22-29](), [src/output/handlers.rs:61-71]()

## Internal Architecture Components

### Repository Abstraction
The core interface for Git operations, utilizing heavy caching to maintain performance.

```mermaid
graph BT
    subgraph "Repository Layer (src/git/repository/mod.rs)"
        REPO["Repository Struct"]
        CACHE["RepoCache (Arc)"]
        DASH["DashMap (Process-wide Statics)"]
    end

    subgraph "Sub-Abstractions"
        WT["WorkingTree"]
        BR["Branch"]
        REMS["Remotes"]
    end

    WT --> REPO
    BR --> REPO
    REMS --> REPO
    REPO --> CACHE
    CACHE --> DASH
```

*   **RepoCache:** A per-instance cache for values stable during a command (e.g., config, merge-bases).
    *   *Implementation:* [src/git/repository/mod.rs:21-27]()
*   **Process-wide Statics:** Global caches keyed by filesystem path (e.g., `GIT_COMMON_DIR_CACHE`) to share data across `Repository` instances.
    *   *Implementation:* [src/git/repository/mod.rs:28-34]()

**Sources:** [src/git/repository/mod.rs:1-60](), [src/git/repository/working_tree.rs:12-40]()

### Table Layout System
Used by `wt list` to allocate space dynamically based on terminal width and data presence.

*   **Priority Scoring Model:** Columns are assigned a `base_priority`. If a column is empty, it receives an `EMPTY_PENALTY` (+10) to deprioritize it.
    *   *Implementation:* [src/commands/list/layout.rs:52-76]().
*   **Skeleton Row:** A row containing placeholders (`·`) rendered before asynchronous data (like CI status or diffs) has been fetched.
    *   *Implementation:* [src/commands/list/render.rs:22-29](), [src/commands/picker/mod.rs:11-17]().

**Sources:** [src/commands/list/layout.rs:1-140](), [src/commands/list/render.rs:22-29]()

## Abbreviations and Symbols

| Symbol/Abbrev | Meaning | Context |
| :--- | :--- | :--- |
| **OID** | Object ID (SHA-1/SHA-256 hash) | Git commit identifiers |
| **DWIM** | "Do What I Mean" | Git's logic for matching remote branches to local names |
| **PTY** | Pseudo-terminal | Used in integration tests for interactive UI |
| **TOCTOU** | Time-of-check to time-of-use | A race condition worktrunk avoids during file renames |
| **`@`** | Current Worktree | Used in `wt list` output |
| **`·`** | Loading/Placeholder | Used in `wt list` for pending data |
| **`wt-trace`** | Internal Command Record | Performance tracing for subprocesses |

**Sources:** [src/git/repository/mod.rs:98-111](), [src/commands/list/render.rs:22-29](), [CLAUDE.md:60-63](), [CLAUDE.md:82-85]()