<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/sandcastle · page 3 Programmatic API · fetched 2026-11-16 -->

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/codex-effort-max.md](.changeset/codex-effort-max.md)
- [README.md](README.md)
- [api-report/index.api.md](api-report/index.api.md)
- [docs/guide/agent-providers.md](docs/guide/agent-providers.md)
- [src/AgentProvider.test.ts](src/AgentProvider.test.ts)
- [src/AgentProvider.ts](src/AgentProvider.ts)
- [src/index.ts](src/index.ts)

</details>



The programmatic API consists of four top-level functions exported from `src/index.ts`: `run()`, `createSandbox()`, `createWorktree()`, and `interactive()` [src/index.ts:1-24](). These functions allow developers to embed Sandcastle's agent orchestration logic into custom scripts, CI/CD pipelines, or multi-agent workflows.

## Overview

Sandcastle provides multiple levels of abstraction for managing the lifecycle of AI agents and their environments. While `run()` is the simplest "one-shot" entry point, `createSandbox()` and `createWorktree()` provide handles for long-lived sessions and manual resource management [src/index.ts:1-34]().

### The Four Primary APIs

| Function | Purpose | Typical Use Case |
| :--- | :--- | :--- |
| `run()` | One-shot execution. | CI/CD tasks, automated bug fixing, or single-task scripts. |
| `createSandbox()` | Long-lived sandbox handle. | Multi-step agent workflows where the container must persist between tasks. |
| `createWorktree()` | Worktree-first management. | Managing host-side git worktrees independently of container lifecycles. |
| `interactive()` | TTY-enabled session. | Launching a TUI for a human to interact with an agent in a sandbox. |

Sources: [src/index.ts:1-34]()

### High-Level Execution Flow

The diagram below illustrates how the programmatic API bridges high-level user intent to the internal execution engine.

**Programmatic API Bridge**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserPrompt["User Prompt"] --> Options
        PromptArgs["Prompt Args"] --> Options
    end

    subgraph "Code_Entity_Space"
        Options --> API_LAYER["run() / createSandbox() / createWorktree()"]
        API_LAYER --> PromptResolver["PromptResolver"]
        API_LAYER -- "substitutes" --> PromptSub["substitutePromptArgs"]
        API_LAYER -- "manages" --> Lifecycle["withSandboxLifecycle"]
        API_LAYER -- "triggers" --> Orchestrator["orchestrate()"]
    end

    API_LAYER --> ResultObject["Result Object"]
```
Sources: [src/index.ts:1-34](), [src/AgentProvider.ts:1-50]()

## API Selection Guide

### One-Shot Execution: `run()`
The `run()` function encapsulates the entire lifecycle: environment resolution, sandbox creation, prompt preprocessing, and the iteration loop. It is designed to be infrastructure-aware, automatically handling container management and Git worktree isolation. It returns a `RunResult` containing iterations run, commits made, and the target branch. It also supports structured output via the `Output` API and session continuity via `RunResult.resume()` and `RunResult.fork()` [src/index.ts:1-10]().

For complete details on options, validation constraints, timeouts, and structured output, see [run() — One-Shot Execution](#3.1).

### Long-Lived Sessions: `createSandbox()` and `createWorktree()`
These functions return handles that allow for finer control over resources across multiple operations:
- **`createSandbox()`**: Creates a reusable `Sandbox` handle, allowing callers to execute multiple runs, interactive sessions, or arbitrary shell commands within the same container environment via methods like `sandbox.run()` and `sandbox.exec()` [src/index.ts:13-24](). Supports `await using` for automatic resource cleanup via `[Symbol.asyncDispose]` [src/index.ts:13-24]().
- **`createWorktree()`**: Manages host-side Git worktrees independently of container lifecycles, returning a `Worktree` handle that can spawn multiple sandboxes using `WorktreeBranchStrategy` [src/index.ts:25-34]().

For complete details on session lifecycles, handle methods, and worktree branch strategies, see [createSandbox() and createWorktree() — Long-Lived Sessions](#3.2).

### Interactive Sessions: `interactive()`
Used to launch an agent in a mode that supports TTY/interactive input. This is the programmatic equivalent of the `sandcastle interactive` CLI command, defaulting to the `noSandbox()` provider when no container sandbox is explicitly requested [src/index.ts:11-12]().

Sources: [src/index.ts:1-34]()

## System Integration Diagram

The following diagram maps the top-level API entities to the internal services they configure.

**API to Service Mapping**
```mermaid
graph LR
    subgraph "Public_API"
        RUN["run()"]
        CS["createSandbox()"]
        CW["createWorktree()"]
    end

    subgraph "Internal_Services"
        PR["PromptResolver"]
        PAS["PromptArgumentSubstitution"]
        DS["Display"]
        WM["WorktreeManager"]
        SL["withSandboxLifecycle"]
    end

    RUN --> PR
    RUN --> PAS
    RUN --> DS
    CS --> WM
    CS --> SL
    CW --> WM
```
Sources: [src/index.ts:1-34]()

## Core Pillars of the API

1. **Prompt Processing**: All programmatic entry points utilize prompt resolution and argument substitution to transform prompt templates and arguments into final executable strings [src/index.ts:35-35](). For details, see [Prompt Processing Pipeline](#3.3).
2. **Logging and Observability**: Execution progress and streaming events are managed via the `Display` service and event emitters [src/index.ts:36-36](). For details, see [Logging, Display, and Stream Events](#3.4).
3. **Environment Management**: Sandcastle automatically merges provider-specific environment variables with local configuration via environment resolvers [src/index.ts:1-34]().
4. **Session Persistence**: The API supports resuming or forking prior agent sessions via `resumeSession` and `forkSession` options using session storage helpers [src/index.ts:38-46](). For details, see [Session Capture and Resume](#3.5).

Sources: [src/index.ts:1-46]()

## Related Pages
- [run() — One-Shot Execution](#3.1) — Detailed field reference for `RunOptions`, `RunResult`, and structured outputs.
- [createSandbox() and createWorktree() — Long-Lived Sessions](#3.2) — Managing handles, resource cleanup, and branch strategies.
- [Prompt Processing Pipeline](#3.3) — How prompts and arguments are transformed and validated.
- [Logging, Display, and Stream Events](#3.4) — Configuring output streams, display services, and agent events.
- [Session Capture and Resume](#3.5) — Persisting and transferring agent session state across iterations.

---

