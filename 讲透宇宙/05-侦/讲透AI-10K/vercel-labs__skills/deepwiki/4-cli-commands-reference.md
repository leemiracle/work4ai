<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/skills · page 4 CLI Commands Reference · fetched 2026-11-19 -->

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)

</details>



This page provides a comprehensive reference for all CLI commands available in the `skills` package manager. Each command is documented with its aliases, available options, and usage patterns. For detailed implementation and workflows of individual commands, see the sub-pages linked in each section.

For information about core concepts referenced in command options (agents, scopes, source types), see [Core Concepts](#3). For architectural details about command implementation, see [Architecture and Implementation](#5).

## Command Overview

The skills CLI provides several primary commands for managing AI agent skills, including experimental features for project-level synchronization and restoration.

| Command | Aliases | Description | Handler Function |
|---------|---------|-------------|------------------|
| `add` | `install`, `i`, `a` | Install skills from various sources | `runAdd()` in [src/add.ts:6-6]() |
| `use` | - | Use a skill without installing | `runUse()` in [src/use.ts:15-15]() |
| `remove` | `rm`, `r` | Uninstall skills from agents | `removeCommand()` in [src/remove.ts:10-10]() |
| `list` | `ls` | Display installed skills | `runList()` in [src/list.ts:9-9]() |
| `find` | `search`, `f`, `s` | Search for skills interactively | `runFind()` in [src/find.ts:7-7]() |
| `update` | `upgrade` | Apply skill updates | `runUpdate()` in [src/update.ts:14-14]() |
| `init` | - | Create new SKILL.md templates | `runInit()` (invoked in [src/cli.ts:93-93]()) |
| `experimental_install` | - | Restore skills from lock file | `runInstallFromLock()` in [src/install.ts:8-8]() |
| `experimental_sync` | - | Sync skills from `node_modules` | `runSync()` in [src/sync.ts:11-11]() |

**Global Options:**
- `--help`, `-h`: Display help information ([src/cli.ts:105-172]())
- `--version`, `-v`: Show CLI version ([src/cli.ts:29-30]())

Sources: [src/cli.ts:6-15](), [src/cli.ts:105-172]()

## Command Routing Architecture

The CLI dispatcher in `src/cli.ts` routes commands to specialized handler functions based on command name and aliases.

```mermaid
graph TB
    UserInput["User Input<br/>process.argv"]
    cli_entry["CLI Entry<br/>src/cli.ts"]
    switch["Command Switch"]
    
    add_handler["runAdd()<br/>src/add.ts"]
    use_handler["runUse()<br/>src/use.ts"]
    remove_handler["removeCommand()<br/>src/remove.ts"]
    list_handler["runList()<br/>src/list.ts"]
    find_handler["runFind()<br/>src/find.ts"]
    update_handler["runUpdate()<br/>src/update.ts"]
    exp_install_handler["runInstallFromLock()<br/>src/install.ts"]
    exp_sync_handler["runSync()<br/>src/sync.ts"]
    
    UserInput --> cli_entry
    cli_entry --> switch
    
    switch -->|"add|install|i|a"| parseAddOptions["parseAddOptions()<br/>src/add.ts"]
    switch -->|"use"| parseUseOptions["parseUseOptions()<br/>src/use.ts"]
    switch -->|"remove|rm|r"| parseRemoveOptions["parseRemoveOptions()<br/>src/remove.ts"]
    switch -->|"list|ls"| list_handler
    switch -->|"find|search|f|s"| find_handler
    switch -->|"update|upgrade"| update_handler
    switch -->|"experimental_install"| exp_install_handler
    switch -->|"experimental_sync"| exp_sync_handler
    
    parseAddOptions --> add_handler
    parseUseOptions --> use_handler
    parseRemoveOptions --> remove_handler
```

The routing logic normalizes command aliases and delegates execution to specific modules. Each command handler is responsible for its own execution logic, often involving specialized option parsers.

Sources: [src/cli.ts:6-15](), [src/cli.ts:105-172]()

## Common Option Patterns

Several option patterns are shared across multiple commands to ensure a consistent user experience:

### Scope Options

| Option | Short | Description | Commands |
|--------|-------|-------------|----------|
| `--global` | `-g` | Operate on global scope instead of project scope | `add`, `remove`, `list`, `update` |
| `--project` | `-p` | Operate on project scope | `update` |

### Agent Selection Options

| Option | Short | Description | Commands |
|--------|-------|-------------|----------|
| `--agent <agents...>` | `-a` | Target specific agents; use `'*'` for all agents | `add`, `use`, `remove`, `list`, `experimental_sync` |

### Skill Selection Options

| Option | Short | Description | Commands |
|--------|-------|-------------|----------|
| `--skill <skills...>` | `-s` | Specify skill names; use `'*'` for all skills | `add`, `use`, `remove` |

### Non-Interactive Options

| Option | Short | Description | Commands |
|--------|-------|-------------|----------|
| `--yes` | `-y` | Skip all confirmation prompts | `add`, `remove`, `update`, `experimental_sync` |
| `--all` | - | Shorthand for `--skill '*' --agent '*' -y` | `add`, `remove` |

Sources: [src/cli.ts:125-167]()

## Command Details

### add / install
For details, see [add / install](#4.1).

Installs skills from various source types (GitHub, GitLab, local paths, direct URLs, well-known endpoints). This command supports both project-level and global installations.

**Key Options:**
- `-g, --global`: Install to user directory instead of project ([src/cli.ts:136]())
- `-a, --agent <agents...>`: Target specific agents ([src/cli.ts:137]())
- `-s, --skill <skills...>`: Install specific skills by name ([src/cli.ts:138]())
- `-l, --list`: List available skills in the repository without installing ([src/cli.ts:139]())
- `--copy`: Copy files instead of symlinking ([src/cli.ts:141]())
- `--full-depth`: Search all subdirectories even if root `SKILL.md` exists ([src/cli.ts:145]())

Sources: [src/cli.ts:110-112](), [src/cli.ts:135-145]()

### use
For details, see [use](#4.7).

Allows using a skill without permanent installation by generating a prompt or starting an interactive session.

**Key Options:**
- `-s, --skill <skill>`: Specify the skill to use ([src/cli.ts:148]())
- `-a, --agent <agent>`: Start one supported agent interactively ([src/cli.ts:149]())
- `--full-depth`: Search all subdirectories even when a root `SKILL.md` exists ([src/cli.ts:150]())

Sources: [src/cli.ts:113-114](), [src/cli.ts:147-151]()

### remove
For details, see [remove](#4.2).

Removes installed skills from agents, with support for interactive selection or explicit skill names.

**Key Options:**
- `-g, --global`: Remove from global scope ([src/cli.ts:153]())
- `-a, --agent <agents...>`: Remove from specific agents ([src/cli.ts:154]())
- `-y, --yes`: Skip confirmation prompts ([src/cli.ts:156]())

Sources: [src/cli.ts:115](), [src/cli.ts:152-158]()

### list
For details, see [list](#4.3).

Displays installed skills with filtering by scope and agent. It can output machine-readable data using the `--json` flag.

**Key Options:**
- `-g, --global`: List only global skills ([src/cli.ts:164]())
- `--json`: Output as JSON ([src/cli.ts:166]())

Sources: [src/cli.ts:116](), [src/cli.ts:163-167]()

### find / search
For details, see [find / search](#4.4).

Searches for skills interactively using an fzf-style interface or by keyword. You can filter results by a specific GitHub owner.

**Key Options:**
- `--owner <owner>`: Search only repositories from a specific GitHub owner ([src/cli.ts:120]())

Sources: [src/cli.ts:117](), [src/cli.ts:119-121]()

### check
For details, see [check](#4.5).

Checks for available updates to installed skills. This is typically invoked as part of the update workflow to detect version drift.

Sources: [src/cli.ts:14]()

### update
For details, see [update](#4.6).

Updates all installed skills to their latest versions by checking remote sources and re-installing if changes are detected.

**Key Options:**
- `-g, --global`: Only update global skills ([src/cli.ts:126]())
- `-p, --project`: Only update project skills ([src/cli.ts:127]())
- `-y, --yes`: Skip scope prompt ([src/cli.ts:128]())

Sources: [src/cli.ts:123-129]()

### init
For details, see [init](#4.8).

Creates a new `SKILL.md` template file to help users author new skills. If a name is provided, it creates a directory for the skill.

Sources: [src/cli.ts:93]()

### experimental_install
For details, see [experimental_install](#4.9).

Restores skills to the current project based on the definitions found in the `skills-lock.json` file. This is useful for CI/CD or team environments.

Sources: [src/cli.ts:90]()

### experimental_sync
For details, see [experimental_sync](#4.10).

Synchronizes skills that are packaged within `node_modules` into the appropriate agent directories.

**Key Options:**
- `-a, --agent <agents>`: Specify target agents ([src/cli.ts:160]())
- `-y, --yes`: Skip confirmation prompts ([src/cli.ts:161]())

Sources: [src/cli.ts:95](), [src/cli.ts:159-162]()

## Option Parsing Architecture

Option parsing is handled by command-specific parser functions that normalize arguments into typed option objects before passing them to the runners.

```mermaid
graph TB
    cli_args["process.argv"]
    
    parseAddOptions["parseAddOptions()<br/>src/add.ts"]
    parseRemoveOptions["parseRemoveOptions()<br/>src/remove.ts"]
    parseSyncOptions["parseSyncOptions()<br/>src/sync.ts"]
    parseUseOptions["parseUseOptions()<br/>src/use.ts"]
    
    add_cmd["runAdd()"]
    remove_cmd["removeCommand()"]
    sync_cmd["runSync()"]
    use_cmd["runUse()"]
    
    cli_args --> parseAddOptions --> add_cmd
    cli_args --> parseRemoveOptions --> remove_cmd
    cli_args --> parseSyncOptions --> sync_cmd
    cli_args --> parseUseOptions --> use_cmd
```

Sources: [src/cli.ts:6-15]()

## Telemetry Integration

The CLI initializes telemetry at startup, passing the current version retrieved from `package.json`. Telemetry data is flushed before the process exits to ensure all events are captured.

**Tracked Events:**
- Command execution and success/failure.
- Skill installation and removal metrics.
- Agent detection and configuration usage.

Sources: [src/cli.ts:30](), [src/cli.ts:12](), [src/cli.ts:19-27]()

---

