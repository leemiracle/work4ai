<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · extra page Bash Tool and Git Safety · fetched 2026-11-19 -->

# Bash Tool and Git Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/system-reminder-plan-mode-is-active.md](system-prompts/system-reminder-plan-mode-is-active.md)
- [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md](system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md)
- [system-prompts/tool-description-bash-sandbox-tmpdir.md](system-prompts/tool-description-bash-sandbox-tmpdir.md)
- [system-prompts/tool-description-exitplanmode.md](system-prompts/tool-description-exitplanmode.md)
- [system-prompts/tool-description-websearch.md](system-prompts/tool-description-websearch.md)

</details>



This page documents the Bash tool's capabilities, execution model, and the comprehensive Git safety protocol that prevents destructive operations. It covers working directory persistence, shell state behavior, command chaining patterns, and the critical rules for git commits and GitHub pull requests.

For general tool selection policies and when to prefer specialized tools over bash commands, see [Tool Selection Policies](#2.3.1). For file operation tools that should be used instead of bash commands, see [File Operation Tools](#2.3.2).

## Core Bash Tool Structure

The Bash tool enables terminal operations like git, npm, docker, and other system commands while explicitly prohibiting its use for file operations that have dedicated tools.

### Tool Parameters and Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `command` | The bash command to execute (required) | - |
| `timeout` | Optional timeout in milliseconds | `MAX_TIMEOUT_MS` (varies) |
| `description` | Human-readable description of command purpose | - |
| `run_in_background` | Execute as background task with output file | `false` |

**Sources:** [system-prompts/tool-description-bash.md:1-67]()

### Working Directory vs Shell State Behavior

```mermaid
graph TB
    BashCall1["Bash Tool Call #1<br/>cd /project/src"]
    BashCall2["Bash Tool Call #2<br/>pwd"]
    BashCall3["Bash Tool Call #3<br/>echo $MY_VAR"]
    
    subgraph "Persisted Between Calls"
        WorkingDir["Working Directory<br/>/project/src"]
    end
    
    subgraph "NOT Persisted (Reset Each Call)"
        ShellVars["Environment Variables"]
        Aliases["Shell Aliases"]
        Functions["Shell Functions"]
        History["Command History"]
    end
    
    BashCall1 --> WorkingDir
    WorkingDir --> BashCall2
    BashCall2 -.->|Returns: /project/src| Output2["Output: /project/src"]
    
    BashCall1 -.->|Sets $MY_VAR| ShellVars
    ShellVars -.->|Reset| Reset["Shell Re-initialized"]
    Reset --> BashCall3
    BashCall3 -.->|Returns: empty| Output3["Output: (empty)"]
    
    Init["User Profile<br/>bash/zsh"] --> Reset
```

**Key Behavior:**
- **Working directory persists** across all bash calls in a session [system-prompts/tool-description-bash.md:19]().
- **Shell state does not persist** - environment is re-initialized from user's profile (bash or zsh) for each command [system-prompts/tool-description-bash.md:19]().
- This means: `cd` changes directory for future commands, but exported variables, aliases, and functions are lost.

**Sources:** [system-prompts/tool-description-bash.md:19](), [CHANGELOG.md:16]()

### Sandbox and Temporary Files

When operating in a sandbox environment, specific policies apply to temporary file creation to ensure write access and security.

| Requirement | Implementation |
|-------------|----------------|
| **Temp Directory** | Always use the `$TMPDIR` environment variable [system-prompts/tool-description-bash-sandbox-tmpdir.md:6](). |
| **Prohibited Paths** | Do NOT use `/tmp` directly [system-prompts/tool-description-bash-sandbox-tmpdir.md:6](). |
| **Sandbox Context** | `$TMPDIR` is automatically set to the correct sandbox-writable directory [system-prompts/tool-description-bash-sandbox-tmpdir.md:6](). |

**Sources:** [system-prompts/tool-description-bash-sandbox-tmpdir.md:1-7]()

## Command Execution Patterns

### Sequential Chaining with &&

Commands that depend on each other must use `&&` to chain them together, ensuring earlier commands succeed before later ones execute.

```mermaid
graph TD
    Decision{"Commands<br/>dependent?"}
    
    Decision -->|"Yes<br/>(sequential)"| Sequential["Single Bash call<br/>with && chaining"]
    Decision -->|"No<br/>(independent)"| Parallel["Multiple Bash calls<br/>in parallel"]
    
    Sequential --> Example1["Example: mkdir foo && cp file foo/<br/>mkdir must succeed before cp"]
    Sequential --> Example2["Example: git add . && git commit && git push<br/>Each must succeed in order"]
    
    Parallel --> Example3["Example: Two separate Bash calls:<br/>1. git status<br/>2. git diff"]
    Parallel --> Example4["Parallel execution<br/>Results returned together"]
    
    Sequential -.->|"Don't care if fails?"| Semicolon["Use ; instead of &&<br/>(rarely needed)"]
```

**Rules:**
- Use `&&` for dependent commands (e.g., `mkdir` before `cp`, `Write` before `git add`) [system-prompts/tool-description-bash.md:53-57]().
- Use parallel tool calls for independent commands (e.g., `git status` and `git diff`) [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:28]().
- Use `;` only when commands should run sequentially but failures can be ignored.
- **DO NOT** use newlines to separate commands (newlines are only allowed in quoted strings) [system-prompts/tool-description-bash.md:53-57]().

**Sources:** [system-prompts/tool-description-bash.md:53-57](), [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:28]()

## Git Safety Protocol

The Bash tool enforces a 7-point Git safety protocol to prevent destructive operations and ensure repository integrity.

### 7-Point Safety Protocol

1.  **NEVER update git config** [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:31]().
2.  **NEVER run destructive commands** (e.g., `push --force`, `reset --hard`, `checkout .`, `restore .`, `clean -f`, `branch -D`) unless the user explicitly requests them [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:32]().
3.  **NEVER skip hooks** (`--no-verify`, `--no-gpg-sign`) unless explicitly requested [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:33]().
4.  **NEVER force push to main/master**; warn the user if they request it [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:34]().
5.  **CRITICAL: Always create NEW commits** rather than amending, unless explicitly requested. If a pre-commit hook fails, the commit did NOT happen; using `--amend` would modify the PREVIOUS commit [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:35]().
6.  **Prefer specific files when staging**; avoid `git add -A` or `git add .` to prevent accidental inclusion of secrets (`.env`, credentials) or large binaries [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:36]().
7.  **NEVER commit changes unless the user explicitly asks** [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:37]().

**Sources:** [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:30-37]()

### Git Commit Creation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant BASH_TOOL_NAME
    participant Git
    
    User->>Agent: Request commit
    
    rect rgb(240, 240, 240)
    note right of Agent: Phase 1: Parallel Analysis
    Agent->>BASH_TOOL_NAME: git status (NO -uall flag)
    Agent->>BASH_TOOL_NAME: git diff (staged + unstaged)
    Agent->>BASH_TOOL_NAME: git log (check repo style)
    BASH_TOOL_NAME-->>Agent: Status, diff, and log results
    end
    
    Agent->>Agent: Draft commit message<br/>(focus on 'why', 1-2 sentences)
    Agent->>Agent: Filter secrets (.env, credentials.json)
    
    rect rgb(240, 240, 240)
    note right of Agent: Phase 2: Sequential Commit
    Agent->>BASH_TOOL_NAME: git add [files] && git commit -m "..." && git status
    BASH_TOOL_NAME->>Git: Execute sequentially with &&
    
    alt Commit succeeds
        Git-->>BASH_TOOL_NAME: Success
        BASH_TOOL_NAME-->>Agent: Commit created + status
    else Pre-commit hook fails
        Git-->>BASH_TOOL_NAME: Hook failure
        Agent->>Agent: Fix issue
        Agent->>BASH_TOOL_NAME: Create NEW commit (not --amend)
    end
    end
    
    Agent-->>User: Commit complete
```

**Key Implementation Details:**
- **Interactive Flags:** Never use `-i` flags (e.g., `git rebase -i`) as interactive input is not supported [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:19, 60]().
- **Memory Safety:** Never use `git status -uall` as it can cause memory issues on large repositories [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:40]().
- **Formatting:** Always pass commit messages via a HEREDOC to ensure good formatting [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:63-71]().

**Sources:** [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:39-71]()

## GitHub Pull Request Creation

### PR Workflow and Templates

When creating pull requests, Claude Code uses the `gh` CLI via the Bash tool for all operations [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:76]().

```mermaid
sequenceDiagram
    participant Agent
    participant BASH as Bash Tool (gh CLI)
    
    Agent->>BASH: git status, git diff, git log, git diff [base]...HEAD
    BASH-->>Agent: Branch history and state
    
    Agent->>Agent: Analyze ALL commits in history
    Agent->>Agent: Draft PR title (< 70 chars) and body
    
    Agent->>BASH: gh pr create --title "..." --body "$(cat <<'EOF'...)"
    BASH-->>Agent: PR URL
    Agent-->>User: "PR created: [URL]"
```

**PR Requirements:**
- **Comprehensive Analysis:** Analyze all relevant commits included in the PR, not just the latest one [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:85]().
- **Standard Template:** The PR body must include a `## Summary` and a `## Test plan` [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:94-98]().
- **VCS State:** Verify if the current branch tracks a remote and is up to date before creating the PR [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:83]().

**Sources:** [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:76-103]()

## Plan Mode Constraints

When Claude is in Plan Mode, the Bash tool's utility changes significantly to enforce a read-only environment.

| Constraint | Description |
|------------|-------------|
| **Read-Only** | Do NOT write or edit any files while in plan mode [system-prompts/system-reminder-plan-mode-is-active.md:20](). |
| **Exploration** | Use Bash to explore the codebase and understand architectural patterns [system-prompts/system-reminder-plan-mode-is-active.md:13-14](). |
| **Approval Flow** | Use `ExitPlanMode` to present the plan for approval once exploration is complete [system-prompts/system-reminder-plan-mode-is-active.md:18](). |
| **Prohibited Tools** | Do not use `ExitPlanMode` for simple research tasks; it is reserved for implementation planning [system-prompts/tool-description-exitplanmode.md:17](). |

**Sources:** [system-prompts/system-reminder-plan-mode-is-active.md:10-21](), [system-prompts/tool-description-exitplanmode.md:8-24]()

## Common Operations and Anti-Patterns

| Category | Instruction / Tool |
|----------|--------------------|
| **View PR Comments** | `gh api repos/:owner/:repo/pulls/:number/comments` [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:110](). |
| **Web Search** | Use `WebSearch` tool for current events/documentation; include a "Sources:" section [system-prompts/tool-description-websearch.md:9-18](). |
| **Anti-Pattern** | Using `git commit --amend` after a pre-commit hook failure [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:35](). |
| **Anti-Pattern** | Using `git rebase --no-edit` (invalid option) [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:61](). |

**Sources:** [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:35, 61, 110](), [system-prompts/tool-description-websearch.md:9-18]()

---

