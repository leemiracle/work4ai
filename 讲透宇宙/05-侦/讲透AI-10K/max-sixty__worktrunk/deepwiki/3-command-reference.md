<!-- source: DeepWiki mcp.deepwiki.com · repo max-sixty/worktrunk · page 3 Command Reference · fetched 2026-11-19 -->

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

