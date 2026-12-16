<!-- source: DeepWiki mcp.deepwiki.com · repo max-sixty/worktrunk · page 5 Shell Integration Deep Dive · fetched 2026-11-19 -->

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

