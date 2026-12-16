<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-build · page 6 Workspace and Sandbox · fetched 2026-11-19 -->

# Workspace and Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Workspace and Sandbox layer provides the execution environment for Grok Build, managing the interaction between the agent, the filesystem, and OS-level sandboxing. It abstracts filesystem access to support local and remote environments, enforces security permissions at the kernel level, coordinates multiple worktree instances, and integrates with the Computer Hub for remote or distributed workspaces.

---

## Architecture Overview

At a high level, the workspace system is centered around the `xai-workspace-server`, which coordinates between agents (and their tool invocations) and the underlying filesystem, applying sandboxing constraints and syncing workspace state through worktrees.

The workspace server implements the `AsyncFileSystem` trait to provide asynchronous, abstracted filesystem operations that are not necessarily bound to the local disk. This enables locality-agnostic tooling—for example, tools running inside secure sandboxes or remote backends accessed via the Computer Hub.

Parallelism and isolation between subagents are ensured through a **Worktree Pool**, which manages multiple git worktrees or Jujutsu workspaces to avoid git index lock contention and race conditions. All git operations are funneled through guarded CLI wrappers that enforce lock suppression and cache invalidation as needed.

Sandbox enforcement is carried out by the `SandboxManager`, which applies OS kernel restrictions via Landlock (Linux) or Seatbelt (macOS). These sandboxes constrain filesystem and network access based on configurable profiles, improving security and stability of tool execution.

Integration with the Computer Hub allows seamless forwarding of workspace operations to remote workspaces managed by `xai-workspace-server` daemons, enabling distributed or cloud-based workflows.

### Workspace Layer System Components and Data Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    UserPrompt["UserPrompt / Input"]
    AgentIntent["AgentIntent"]
  end

  subgraph "Code Entity Space"
    AgentActor["AgentActor"]
    ToolRuntime["ToolRuntime"]
    AsyncFS["AsyncFileSystem (trait)"]

    subgraph "xai-workspace-server"
      AsyncFS --> WorkspaceSession["WorkspaceSession"]
      WorkspaceSession --> SandboxMgr["SandboxManager"]
      SandboxMgr --> OS_Prims["OS Kernel Primitives (Landlock/Seatbelt)"]

      WorkspaceSession --> WorktreePool["WorktreePool"]
      WorktreePool --> GitCLI["git_cli"]
      WorktreePool --> JjCLI["jj_cli"]
    end

    OS_Prims --> LocalFS["LocalFileSystem"]

    AgentActor --> ToolRuntime
    ToolRuntime --> AsyncFS
  end

  UserPrompt --> AgentIntent
  AgentIntent --> AgentActor
  
  style WorkspaceSession stroke-dasharray: 5 5
  style SandboxMgr stroke-dasharray: 5 5
```

This diagram bridges the natural-language realm (prompts and agent intents) with the code entity realm demonstrating key classes and subsystems managing workspace logic and sandbox enforcement.

**Sources:** [crates/codegen/xai-grok-workspace/src/session/git.rs:61-121](), [crates/codegen/xai-grok-sandbox/src/lib.rs:8-16]()

---

## Filesystem Abstraction and Worktrees

The core interface `AsyncFileSystem` abstracts access to files and directories, enabling different implementations such as local disk FS, sandboxed FS views, or remote proxies. This abstraction is key to making the workspace system flexible for local or remote (via Computer Hub) execution.

To safely allow concurrent work by multiple subagents and prevent git index locking conflicts, Grok employs a **Worktree Pool** strategy. Separate git worktrees or jj repositories are managed to isolate agent mutating operations without contention. All git commands are invoked through wrappers (`git_cli` and `jj_cli`) which apply necessary CLI flags like `--no-optional-locks` and environment variable suppression to avoid unwanted background activities and cache invalidation bugs.

Additionally, the worktree pool handles synchronization between these parallel worktrees and the primary Git repository state.

For technical details including the trait definitions and worktree pool management, see **[Filesystem Abstraction and Worktrees](#6.1)**.

**Sources:** [crates/codegen/xai-grok-workspace/src/session/git.rs:61-128]()

---

## Sandbox Enforcement

To ensure security and isolation during tool execution, Grok employs OS-level sandboxing enforced by the `SandboxManager`. On Linux, **Landlock** secures file and directory access, while on macOS, the **Seatbelt** sandbox is used. These are integrated through the Rust crate `nono`.

Sandbox profiles allow configurable restriction levels:

| Profile Name | Description |
|--------------|-------------|
| `Workspace`  | Default; limits write access to the current working directory and specific internal Grok paths. |
| `ReadOnly`   | Disallows any filesystem modifications in the workspace. |
| `Strict`     | The most restrictive profile, restricting reads and writes to essential paths only. |
| `Devbox`     | Relaxed profile tuned for developer environments (e.g., disables some hook protections). |
| `Off`        | No sandboxing is enforced; requires explicit opt-in due to security risks. |

Network restrictions on Linux child processes are enforced via seccomp filters configured by the sandbox manager, preventing unauthorized external connections.

A `SandboxLogger` tracks and records policy violations, flushing logs to disk for audit and debugging purposes.

For full details on sandbox lifecycle, enforcement mechanisms, and profile management, see **[Sandbox Enforcement](#6.2)**.

**Sources:** [crates/codegen/xai-grok-sandbox/src/lib.rs:8-16](), [crates/codegen/xai-grok-sandbox/src/lib.rs:52-64](), [crates/codegen/xai-grok-sandbox/src/lib.rs:162-168]()

---

## Computer Hub and Remote Workspace

The workspace layer supports integration with remote execution environments through the **Computer Hub**. The `xai-workspace-server` daemon exposes a remote gRPC/JSON-RPC interface for workspace operations such as file reading, writing, and project synchronizations.

Clients use the `xai-grok-workspace-client` crate to transparently forward filesystem requests to remote servers via the hub. This enables a unified experience whether workspaces reside locally or on remote machines.

Remote operations are proxied through the Computer Hub which handles encrypted RPC transport between local clients and remote workspace servers. The workspace server applies the same sandbox enforcement and worktree management as local environments.

### Remote Workspace Interaction Sequence

```mermaid
sequenceDiagram
  participant Pager as [xai-grok-pager]
  participant Client as [xai-grok-workspace-client]
  participant Hub as [Computer Hub Proxy]
  participant Server as [xai-workspace-server]

  Pager->>Client: call(WorkspaceOp::ReadFile)
  Client->>Hub: ToolRequest (Encrypted)
  Hub->>Server: Forward RPC
  Server->>Server: Apply Sandbox Profile in SandboxManager
  Server-->>Hub: ToolResponse (File buffer)
  Hub-->>Client: Forward response
  Client-->>Pager: Async result
```

For detailed information on Computer Hub SDK, RPC forwarding, and the workspace daemon, see **[Computer Hub and Remote Workspace](#6.3)**.

**Sources:** [crates/codegen/xai-grok-workspace/src/session/git.rs:12-18](), [crates/codegen/xai-grok-sandbox/src/lib.rs:162-168]()

---

## Sub-pages

- **[Filesystem Abstraction and Worktrees](#6.1)**: Covers the `AsyncFileSystem` trait, git/jj CLI wrappers, worktree pool management, file watching via `xai-fsnotify`, and fuzzy file search.
- **[Sandbox Enforcement](#6.2)**: Details the `SandboxManager`, supported profiles, Landlock and Seatbelt integration, bubblewrap re-exec, and seccomp network restrictions.
- **[Computer Hub and Remote Workspace](#6.3)**: Documentation of the Computer Hub SDK, workspace client, hub-proxied RPC calls, workspace availability signaling, and the daemon binary.

---

This workspace and sandboxing architecture ensures Grok Build provides secure, isolated, and scalable environments for agent-driven tool executions both locally and remotely.

---

