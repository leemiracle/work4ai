<!-- source: DeepWiki mcp.deepwiki.com · repo max-sixty/worktrunk · page 8 Glossary · fetched 2026-11-19 -->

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