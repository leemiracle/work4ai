<!-- source: DeepWiki mcp.deepwiki.com · repo max-sixty/worktrunk · page 2 Core Concepts · fetched 2026-11-19 -->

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

