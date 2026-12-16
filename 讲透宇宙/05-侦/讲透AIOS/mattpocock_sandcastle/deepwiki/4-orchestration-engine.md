<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/sandcastle · page 4 Orchestration Engine · fetched 2026-11-16 -->

# Orchestration Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Orchestrator.test.ts](src/Orchestrator.test.ts)
- [src/Orchestrator.ts](src/Orchestrator.ts)
- [src/SandboxFactory.test.ts](src/SandboxFactory.test.ts)
- [src/SandboxFactory.ts](src/SandboxFactory.ts)
- [src/SandboxLifecycle.test.ts](src/SandboxLifecycle.test.ts)
- [src/SandboxLifecycle.ts](src/SandboxLifecycle.ts)

</details>



The **Orchestration Engine** is the core driver of Sandcastle. It manages the lifecycle of a sandbox, coordinates the interaction with the AI agent, and ensures that changes made within the isolated environment are safely reconciled back to the host repository.

This engine is built on three primary pillars:
1. **The Iteration Loop**: The recursive process of prompting the agent and parsing its streaming output (`src/Orchestrator.ts`) [src/Orchestrator.ts:1-695]().
2. **Sandbox Lifecycle**: The setup and teardown logic that prepares the environment and handles git state (`src/SandboxLifecycle.ts`) [src/SandboxLifecycle.ts:1-300]().
3. **Workspace Management**: The filesystem strategy used to provide the agent with an isolated yet linked copy of the repository via git worktrees (`src/WorktreeManager.ts`) [src/SandboxFactory.ts:14-14]().

### System Architecture Overview

The following diagram illustrates how the high-level orchestration concepts map to specific code entities and how they interact during a run.

**Orchestration Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Host Space (Effect Environment)"
        ORCH["orchestrate() src/Orchestrator.ts"]
        LIFECYCLE["withSandboxLifecycle() src/SandboxLifecycle.ts"]
        WT_MGR["WorktreeManager src/WorktreeManager.ts"]
        DISPLAY["Display src/Display.ts"]
    end

    subgraph "Sandbox Space (Container/Worktree)"
        AGENT["AgentProvider src/AgentProvider.ts"]
        SB_EXEC["SandboxService.exec() src/SandboxFactory.ts"]
        GIT["Git Process"]
    end

    ORCH -->|"1. Setup"| LIFECYCLE
    LIFECYCLE -->|"2. Create"| WT_MGR
    ORCH -->|"3. Loop"| SB_EXEC
    SB_EXEC -->|"4. Stream Line"| AGENT
    AGENT -->|"5. Parsed Events"| ORCH
    ORCH -->|"6. Log"| DISPLAY
    LIFECYCLE -->|"7. Reconcile"| GIT
```
Sources: [src/Orchestrator.ts:1-695](), [src/SandboxLifecycle.ts:1-300](), [src/SandboxFactory.ts:41-63]()

---

### [Orchestrator: The Iteration Loop](#4.1)

The `orchestrate` function in [src/Orchestrator.ts]() is the entry point for the agent's execution loop. It is responsible for invoking the agent via the provider's print command, parsing its streaming output in real-time, and detecting completion signals.

**Key Responsibilities:**
* **Prompt Preprocessing**: Evaluates shell expressions (e.g., `` !`cat file.txt` ``) within the sandbox environment before sending the final prompt to the agent [src/Orchestrator.ts:4-4]().
* **Stream Parsing**: Uses `provider.parseStreamLine` to extract text, results, tool calls, usage, and session IDs from the agent's stdout.
* **Idle Monitoring**: Implements a configurable idle timeout that fails the run with an `AgentIdleTimeoutError` if the agent stops producing output, while providing periodic warnings [src/Orchestrator.ts:7-7](), [src/Orchestrator.ts:106-117]().
* **Completion Grace Window**: Uses a completion timeout to allow the agent process to finish cleanly after a completion signal is detected in the stream buffer [src/Orchestrator.ts:58-61](), [src/Orchestrator.ts:119-131]().
* **Session Management**: Handles session ID extraction and persistence.

For a deep dive into the streaming logic, `parseStreamJsonLine`, `TextDeltaBuffer`, tool call allowlists, and error types, see **[Orchestrator: The Iteration Loop](#4.1)**.

Sources: [src/Orchestrator.ts:1-695]()

---

### [Sandbox Lifecycle](#4.2)

The `withSandboxLifecycle` function in [src/SandboxLifecycle.ts]() manages the setup and teardown phases of sandbox execution. It ensures the environment is authenticated, hooks are run, and git history remains clean.

**Execution Flow:**
1. **Identity Propagation**: Reads the host's `user.name` and `user.email` and configures them inside the sandbox so commits are attributed correctly.
2. **Dubious Ownership Fix**: Automatically sets `safe.directory` in the sandbox to allow git operations on bind-mounted volumes where UIDs may mismatch.
3. **Environment Readiness**: Executes `onSandboxReady` hooks (both host-side and sandbox-side) with configurable timeouts and `AbortSignal` propagation [src/SandboxLifecycle.ts:30-48](), [src/SandboxLifecycle.ts:169-176]().
4. **Commit Reconciliation**: After the agent finishes, it identifies new commits relative to the `baseHead` and reconciles them back to the target branch.

For details on path translation, transient exec retries, branch strategies, and preserved worktrees, see **[Sandbox Lifecycle](#4.2)**.

Sources: [src/SandboxLifecycle.ts:1-300]()

---

### [Workspace Manager](#4.3)

Sandcastle uses `git worktree` via [src/WorktreeManager.ts]() (exposed through `SandboxFactory`) to provide isolation. Unlike a simple file copy, a worktree allows the agent to have its own branch and HEAD while sharing the same underlying `.git` database as the host.

**Workspace Strategy and Code Entities**
```mermaid
graph LR
    subgraph "Host Space"
        DOT_GIT[".git/ Repository Database"]
        WT_MGR["WorktreeManager src/WorktreeManager.ts"]
    end

    subgraph "Filesystem Worktrees [.sandcastle/worktrees/]"
        WT_A["Host Worktree Path src/SandboxFactory.ts"]
    end

    subgraph "Sandbox Space"
        CONTAINER["SANDBOX_REPO_DIR src/SandboxFactory.ts"]
    end

    WT_MGR -.->|"git worktree add"| WT_A
    DOT_GIT -.->|"Shared DB"| WT_A
    WT_A -->|"Bind-Mount / Copy"| CONTAINER
```
Sources: [src/SandboxFactory.ts:14-14](), [src/SandboxFactory.ts:131-138]()

**Key Features:**
* **Path Management**: Creates worktrees inside `.sandcastle/worktrees/` to avoid polluting the main source tree.
* **Branch Naming**: Automatically generates unique branch names using timestamps and sanitization helpers to prevent collisions during concurrent runs.
* **Stale Pruning**: Provides `pruneStale` to remove worktree metadata and directories for sessions that didn't exit cleanly.
* **Refresh Logic**: Supports fetching and performing fast-forward merges during worktree creation to ensure the agent starts from the latest upstream state.

For details on directory layout, collision detection, Windows path handling, and `baseBranch` support, see **[Workspace Manager](#4.3)**.

Sources: [src/SandboxFactory.ts:1-202](), [src/SandboxLifecycle.ts:1-300]()

---

