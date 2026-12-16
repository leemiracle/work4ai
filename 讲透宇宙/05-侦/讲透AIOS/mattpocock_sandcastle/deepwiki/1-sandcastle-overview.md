<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/sandcastle · page 1 Sandcastle Overview · fetched 2026-11-16 -->

# Sandcastle Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/standard-schema-dependency.md](.changeset/standard-schema-dependency.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/guide/prompts.md](docs/guide/prompts.md)
- [docs/guide/sandbox-providers.md](docs/guide/sandbox-providers.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/AgentProvider.test.ts](src/AgentProvider.test.ts)
- [src/AgentProvider.ts](src/AgentProvider.ts)
- [src/index.ts](src/index.ts)
- [tests/docs-guide.test.ts](tests/docs-guide.test.ts)
- [tests/publicTypeDependencies.test.ts](tests/publicTypeDependencies.test.ts)

</details>



Sandcastle is a TypeScript library and CLI tool designed to orchestrate AI coding agents within isolated sandbox environments [README.md:9-17](). It manages the complexities of git lifecycle management—specifically creating worktrees, handling branch transitions, and syncing or merging results—allowing developers to run autonomous agents against repositories with a simple programmatic API call [README.md:46]().

By using a provider-agnostic architecture, Sandcastle supports OS-native process sandboxes (`bwrap`, `seatbelt`), local container runtimes (`docker`, `podman`), and cloud-based isolated environments (`vercel`, `e2b`, `modal`, `sprites`, `daytona`) [README.md:17](), [docs/guide/getting-started.md:11](). It handles the mapping between the host filesystem and the agent's environment, ensuring code changes made by agents are correctly persisted or merged back [README.md:14-15]().

Sources: [README.md:9-17](), [docs/guide/getting-started.md:11]()

---

## Core Architecture and Major Subsystems

Sandcastle is built on a layered architecture separating orchestration (the AI iteration loop), sandbox infrastructure (containers, VMs, or OS process sandboxes), and workspace management (Git worktrees).

### System Component Mapping

```mermaid
graph TD
  subgraph "HostProcess"
    A["run() (src/index.ts)"] --> B["orchestrate() (src/Orchestrator.ts)"]
    B --> C["withSandboxLifecycle() (src/SandboxLifecycle.ts)"]
    C --> D["WorktreeManager (src/WorktreeManager.ts)"]
    
    subgraph "Filesystem"
      E["worktrees/ (src/WorktreeManager.ts)"] 
      F["logs/ (src/run.ts)"]
    end
  end

  subgraph "SandboxContainerOrProcess"
    G["SandboxProvider (src/SandboxProvider.ts)"]
    H["AgentProvider (src/AgentProvider.ts)"]
    I["SANDBOX_WORKSPACE_DIR (src/SandboxLifecycle.ts)"]
  end

  D -- "git worktree add" --> E
  E -- "bind-mount or sync" --> I
  B -- "exec / interactiveExec" --> G
  G -- "spawns agent process" --> H
  H -- "modifies files in" --> I
```
Sources: [src/index.ts:1-34](), [src/SandboxProvider.ts:84-105](), [README.md:9-17]()

---

## Primary APIs

Sandcastle exposes its core programmatic capabilities via top-level functions exported from `src/index.ts`:

1. **`run()`**: One-shot execution of an agent with automated branch creation, prompt injection, and result merging [README.md:13-15]().
2. **`createSandbox()`**: Long-lived session management providing reusable sandbox handles for sequential commands or interactive sessions [CHANGELOG.md:8-9]().
3. **`createWorktree()`**: Host-side git worktree administration independent of sandbox lifecycles [CHANGELOG.md:73-77]().
4. **`interactive()`**: Launches a TTY-enabled agent session with optional argument collection via `@clack/prompts` [src/index.ts:11-12](), [package.json:128]().

Sources: [src/index.ts:1-34](), [README.md:13-15](), [package.json:128]()

---

## Workflow Overview

The execution lifecycle of a Sandcastle run typically follows this sequence:

1. **Initialization**: The workspace manager creates a dedicated git worktree [docs/guide/getting-started.md:8]().
2. **Sandbox Setup**: A sandbox provider initializes the environment. Bind-mount providers mount the worktree directly, while isolated providers sync files in [docs/guide/sandbox-providers.md:5-16]().
3. **Prompt Resolution**: Host-side argument substitution and sandbox-side shell expressions are evaluated [docs/guide/prompts.md:38-46]().
4. **Iteration Loop**: The agent executes within the sandbox while the orchestrator parses the output stream and tracks token usage [src/AgentProvider.ts:36-53]().
5. **Sync and Cleanup**: Changes are reconciled, branches are merged back according to the branch strategy, and the sandbox closes [README.md:13-16]().

### Agent Iteration Loop Flow

```mermaid
flowchart TD
    Start["run() (src/index.ts)"] --> Init["withSandboxLifecycle() (src/SandboxLifecycle.ts)"]
    Init --> Expand["substitutePromptArgs() (src/PromptArgumentSubstitution.ts)"]
    Expand --> Invoke["orchestrate() (src/Orchestrator.ts)"]
    Invoke --> Stream["parseStreamLine() (src/AgentProvider.ts)"]
    Stream --> Detect{"Completion Signal?"}
    Detect -- "No" --> Invoke
    Detect -- "Yes" --> Sync["Sync and Merge (src/SandboxLifecycle.ts)"]
    Sync --> End["RunResult (src/run.ts)"]
```
Sources: [src/index.ts:1-10](), [src/AgentProvider.ts:36-53](), [README.md:13-16]()

---

## Subsystems and Child Pages

To explore specific subsystems in depth, refer to the following child pages:

- [Getting Started](#1.1) — Step-by-step installation instructions, `sandcastle init` scaffolding, configuration of `.sandcastle/`, and prerequisites [README.md:28-33]().
- [Key Concepts and Ubiquitous Language](#1.2) — Domain vocabulary definitions including Sandbox, Worktree, Agent, Iteration, Completion Signal, Branch Strategy, and Session Management [README.md:24-33]().

Sources: [README.md:24-33]()

---

