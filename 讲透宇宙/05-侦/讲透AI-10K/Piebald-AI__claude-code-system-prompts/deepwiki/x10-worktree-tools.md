<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · extra page Worktree Tools · fetched 2026-11-19 -->

# Worktree Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-agent-hook.md](system-prompts/agent-prompt-agent-hook.md)
- [system-prompts/system-prompt-action-safety-and-truthful-reporting.md](system-prompts/system-prompt-action-safety-and-truthful-reporting.md)
- [system-prompts/system-prompt-subagent-delegation-restraint.md](system-prompts/system-prompt-subagent-delegation-restraint.md)
- [system-prompts/tool-description-agent-simple-usage-notes.md](system-prompts/tool-description-agent-simple-usage-notes.md)
- [system-prompts/tool-description-bash-prefer-dedicated-tools-bullet.md](system-prompts/tool-description-bash-prefer-dedicated-tools-bullet.md)
- [system-prompts/tool-description-enterplanmode.md](system-prompts/tool-description-enterplanmode.md)
- [system-prompts/tool-description-enterworktree.md](system-prompts/tool-description-enterworktree.md)
- [system-prompts/tool-description-glob.md](system-prompts/tool-description-glob.md)
- [system-prompts/tool-description-readfile.md](system-prompts/tool-description-readfile.md)

</details>



## Purpose and Scope

This document covers the `EnterWorktree` and `ExitWorktree` tools that enable creation of isolated development environments within Claude Code sessions. These tools support both Git-based worktree creation and VCS-agnostic hook-based isolation, allowing users to experiment with changes in a separate environment without affecting their main working directory. 

These tools also provide isolation for subagents, allowing specialized agents to perform tasks in a dedicated workspace without interfering with the parent session's state.

Sources: [system-prompts/tool-description-enterworktree.md:1-6](), [system-prompts/tool-description-agent-simple-usage-notes.md:31-31]()

## EnterWorktree Tool

The `EnterWorktree` tool creates an isolated environment and switches the current session into it. This tool operates in one of two modes depending on the repository context:

*   **Git Repository Mode**: Creates a new Git worktree inside `.claude/worktrees/` on a new branch. The base ref is governed by the `worktree.baseRef` setting (`fresh` for origin/default-branch or `head` for local HEAD). [system-prompts/tool-description-enterworktree.md:26-26]()
*   **Hook-Based Mode**: For non-Git repositories or custom VCS setups, delegates to `WorktreeCreate` and `WorktreeRemove` hooks defined in `settings.json`. [system-prompts/tool-description-enterworktree.md:27-27]()

Sources: [system-prompts/tool-description-enterworktree.md:1-33]()

### When to Use EnterWorktree

The tool is designed for **explicit user requests** or specific project instructions. Valid usage scenarios include:

*   User explicitly says "worktree" (e.g., "start a worktree", "work in a worktree"). [system-prompts/tool-description-enterworktree.md:10-10]()
*   `CLAUDE.md` or memory instructions direct the agent to work in a worktree for the current task. [system-prompts/tool-description-enterworktree.md:11-11]()
*   Subagent isolation: When spawning a subagent with `isolation: "worktree"`, it receives its own git worktree (auto-cleaned if unchanged). [system-prompts/tool-description-agent-simple-usage-notes.md:31-31]()

Sources: [system-prompts/tool-description-enterworktree.md:8-12](), [system-prompts/tool-description-agent-simple-usage-notes.md:31-31]()

### When NOT to Use EnterWorktree

The following scenarios should use standard Git workflow or other tools:

*   User asks to create a branch, switch branches, or work on a different branch — use standard `git` commands. [system-prompts/tool-description-enterworktree.md:15-15]()
*   User asks to fix a bug or work on a feature without mentioning worktrees — use normal Git workflow. [system-prompts/tool-description-enterworktree.md:16-16]()
*   **Never use this tool unless "worktree" is explicitly mentioned** by the user or in `CLAUDE.md`/memory. [system-prompts/tool-description-enterworktree.md:17-17]()

Sources: [system-prompts/tool-description-enterworktree.md:13-17]()

### Requirements

Before using `EnterWorktree`, one of these conditions must be met:

| Requirement | Description |
|-------------|-------------|
| Git Repository | Must be in a Git repository OR have hooks configured. |
| Hook Configuration | `WorktreeCreate`/`WorktreeRemove` hooks in `settings.json`. |
| Not Already in Worktree | Must not already be in a worktree session when creating a new one (`name`). |

Sources: [system-prompts/tool-description-enterworktree.md:19-22]()

### Worktree Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> NormalSession: "Session start"
    
    NormalSession --> CheckRequest: "User mentions 'worktree' OR Agent isolation='worktree'"
    
    CheckRequest --> ValidateEnvironment: "EnterWorktree called"
    
    state ValidateEnvironment {
        [*] --> CheckGit
        CheckGit: "Check if in Git repo"
        CheckGit --> GitMode: "Git repo detected"
        CheckGit --> CheckHooks: "No Git repo"
        CheckHooks: "Check for WorktreeCreate/Remove hooks"
        CheckHooks --> HookMode: "Hooks configured"
        CheckHooks --> Error: "No Git, no hooks"
    }
    
    GitMode --> CreateGitWorktree: "Create .claude/worktrees/{name}"
    CreateGitWorktree --> CreateBranch: "git worktree add with baseRef"
    CreateBranch --> SwitchDirectory: "Change session working directory"
    
    HookMode --> InvokeCreateHook: "Execute WorktreeCreate hook"
    InvokeCreateHook --> SwitchDirectory
    
    SwitchDirectory --> WorktreeActive: "Session/Agent in isolated environment"
    
    state WorktreeActive {
        [*] --> Working
        Working: "Normal file operations"
        Working --> SubagentSpawn: "isolation: 'worktree'"
        SubagentSpawn --> Working: "Subagent gets separate worktree"
    }
    
    WorktreeActive --> ExitRequest: "ExitWorktree called or session ends"
    
    state ExitRequest {
        [*] --> PromptUser
        PromptUser: "Prompt: Keep or remove worktree?"
        PromptUser --> KeepDecision: "User chooses"
        KeepDecision --> Keep: "action: 'keep'"
        KeepDecision --> Remove: "action: 'remove'"
    }
    
    Keep --> ReturnToMain: "Worktree remains on disk"
    Remove --> DeleteWorktree: "git worktree remove OR HookRemove"
    
    ReturnToMain --> NormalSession: "Return to original working directory"
```

Sources: [system-prompts/tool-description-enterworktree.md:23-33](), [system-prompts/tool-description-agent-simple-usage-notes.md:31-31]()

### Entering an Existing Worktree

Claude Code supports switching into worktrees that were created outside the tool (e.g., via manual `git worktree add`).

*   **Parameter**: Pass `path` instead of `name`. [system-prompts/tool-description-enterworktree.md:33-33]()
*   **Validation**: The path must appear in `git worktree list` for the repository. [system-prompts/tool-description-enterworktree.md:33-33]()
*   **Subagent Switching**: If a subagent is pinned to a directory, `EnterWorktree` with `path` only affects that agent, not the parent. [system-prompts/tool-description-enterworktree.md:35-35]()
*   **Writability**: After switching away from a worktree, it becomes read-only. Re-issue `EnterWorktree` with `path` to return and regain write access. [system-prompts/tool-description-enterworktree.md:35-35]()

Sources: [system-prompts/tool-description-enterworktree.md:31-36]()

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | string | Optional | Name for a new worktree. Randomly generated if omitted. |
| `path` | string | Optional | Path to an existing worktree to enter. Mutually exclusive with `name`. |

Sources: [system-prompts/tool-description-enterworktree.md:37-41]()

## ExitWorktree Tool

The `ExitWorktree` tool allows leaving a worktree environment. It prompts the user to decide whether to keep or remove the worktree.

### Behavior

1.  **Action Prompt**: User chooses `keep` or `remove`. [system-prompts/tool-description-enterworktree.md:29-29]()
2.  **Git Cleanup**: If `remove`, executes `git worktree remove`. [system-prompts/tool-description-enterworktree.md:29-29]()
3.  **Hook Cleanup**: If `remove` in hook mode, delegates to `WorktreeRemove`. [system-prompts/tool-description-enterworktree.md:27-27]()
4.  **Directory Return**: The session returns to the original launch directory. [system-prompts/tool-description-enterworktree.md:33-33]()

Note: `ExitWorktree` will **not** remove a worktree that was entered via the `path` parameter; it only returns the session to the original directory. [system-prompts/tool-description-enterworktree.md:33-33]()

Sources: [system-prompts/tool-description-enterworktree.md:24-33]()

## Implementation Modes

### Git Worktree Mode

```mermaid
graph TB
    subgraph "Git Entity Space"
        MainRepo["Main Repository<br/>/path/to/repo"]
        WorktreeDir[".claude/worktrees/{name}/"]
        GitMeta[".git/worktrees/{name}/"]
        BaseRef["worktree.baseRef Setting"]
    end
    
    EnterWorktree["EnterWorktree(name='feature-x')"]
    
    EnterWorktree --> CheckGit{"Is Git Repo?"}
    CheckGit -->|"Yes"| GitWorkflow["Git Worktree Workflow"]
    
    subgraph GitWorkflow ["Git Worktree Workflow"]
        GetBase["Resolve Base Ref<br/>(fresh vs head)"]
        CreateDir["Create .claude/worktrees/feature-x/"]
        GitAdd["git worktree add .claude/worktrees/feature-x -b worktree-feature-x"]
    end
    
    GitAdd --> UpdateCWD["Update Session process.cwd()"]
    UpdateCWD --> WorktreeActive["Session active in worktree"]
```

Sources: [system-prompts/tool-description-enterworktree.md:26-26](), [system-prompts/tool-description-enterworktree.md:33-33]()

### Hook-Based Mode (VCS-Agnostic)

Claude Code allows for VCS-agnostic isolation by delegating worktree lifecycle events to external scripts defined in the user's configuration.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Settings["settings.json"]
        CreateHook["WorktreeCreate Hook"]
        RemoveHook["WorktreeRemove Hook"]
    end
    
    EnterWorktree["EnterWorktree(name='exp-1')"]
    
    EnterWorktree --> CheckGit{"Is Git Repo?"}
    CheckGit -->|"No"| CheckHooks{"Hooks in settings.json?"}
    
    subgraph HookExecution ["Hook Workflow"]
        InvokeCreate["Exec: WorktreeCreate(name='exp-1')"]
        HookLogic["External Script Logic<br/>(e.g. p4 client, docker run)"]
        ReturnPath["Hook returns workspace path"]
    end
    
    CheckHooks -->|"Yes"| InvokeCreate
    InvokeCreate --> HookLogic
    HookLogic --> ReturnPath
    ReturnPath --> UpdateCWD["Update Session process.cwd()"]
```

Sources: [system-prompts/tool-description-enterworktree.md:22-27]()

## Decision Tree for Worktree Usage

```mermaid
graph TD
    UserRequest["User Request"]
    
    UserRequest --> MentionsWorktree{"'Worktree' mentioned<br/>or CLAUDE.md rule?"}
    
    MentionsWorktree -->|"Yes"| EnterWorktreeTool["EnterWorktree"]
    MentionsWorktree -->|"No"| CheckSubagent{"Is this a subagent<br/>requiring isolation?"}
    
    CheckSubagent -->|"Yes"| AgentTool["Agent(isolation='worktree')"]
    CheckSubagent -->|"No"| StandardGit["Use standard Git tools<br/>(checkout, branch)"]
    
    EnterWorktreeTool --> SessionIsolation["Main session switches CWD"]
    AgentTool --> SubagentIsolation["Subagent gets unique CWD"]
```

Sources: [system-prompts/tool-description-enterworktree.md:6-17](), [system-prompts/tool-description-agent-simple-usage-notes.md:31-31]()

## Session Lifecycle Integration

Worktrees are automatically tracked by the session manager. If a session is terminated while still inside a worktree, the user is prompted to `keep` or `remove` the environment to prevent disk clutter from orphaned worktrees. [system-prompts/tool-description-enterworktree.md:29-29]()

Sources: [system-prompts/tool-description-enterworktree.md:28-30]()

---

