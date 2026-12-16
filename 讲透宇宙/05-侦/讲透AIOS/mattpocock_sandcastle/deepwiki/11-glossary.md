<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/sandcastle · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GLOSSARY.md](GLOSSARY.md)
- [README.md](README.md)
- [docs/adr/0015-no-sandbox-in-run-and-create-sandbox.md](docs/adr/0015-no-sandbox-in-run-and-create-sandbox.md)
- [docs/guide/agent-sessions.md](docs/guide/agent-sessions.md)
- [docs/guide/branch-strategies.md](docs/guide/branch-strategies.md)
- [docs/guide/core-concepts.md](docs/guide/core-concepts.md)
- [docs/guide/hooks.md](docs/guide/hooks.md)
- [docs/guide/init.md](docs/guide/init.md)
- [docs/guide/iterations.md](docs/guide/iterations.md)
- [docs/guide/run-logs.md](docs/guide/run-logs.md)
- [docs/guide/run.md](docs/guide/run.md)
- [src/AgentProvider.test.ts](src/AgentProvider.test.ts)
- [src/AgentProvider.ts](src/AgentProvider.ts)
- [src/index.ts](src/index.ts)
- [src/protectGitMounts.ts](src/protectGitMounts.ts)
- [src/run.test.ts](src/run.test.ts)
- [src/run.ts](src/run.ts)
- [tests/hostGitGuard.mounts.test.ts](tests/hostGitGuard.mounts.test.ts)

</details>



This page serves as the canonical reference for codebase-specific terms, domain vocabulary, architecture concepts, and implementation constructs used across Sandcastle. It bridges natural language abstractions to underlying code entities and modules.

---

## 1. Core Architectural Concepts

### Sandbox
The isolation boundary surrounding the agent. Depending on the configuration, a sandbox can be a container (`docker()`, `podman()`), an isolated microVM (`vercel()`, `daytona()`), or a native OS process boundary (`bwrap()`, `seatbelt()`). Managed via the `SandboxProvider` abstraction.
Sources: `[src/SandboxProvider.ts:162-213]()`, `[README.md:46]()`

### Worktree
A git worktree created in `.sandcastle/worktrees/` on the host, isolating the agent's working state and branch commits from the developer's primary checkout. Managed by `WorktreeManager`.
Sources: `[src/createWorktree.ts:22-31]()`, `[src/WorktreeManager.ts:1-50]()`

### Agent
The AI coding assistant tool (e.g., Claude Code, Pi, Codex, Cursor, Copilot, OpenCode) invoked inside the sandbox to execute tasks, abstracted behind the `AgentProvider` interface.
Sources: `[src/AgentProvider.ts:201-210]()`, `[README.md:46]()`

### Iteration
A single execution cycle performed by the Orchestrator, comprising prompt preprocessing, agent invocation, stream event parsing, completion signal inspection, and commit tracking.
Sources: `[src/AgentProvider.ts:32-37]()`, `[src/Orchestrator.ts:139-178]()`

### Branch Strategy
A configuration option (`BranchStrategy`) controlling how the agent's changes relate to git branches (`head`, `merge-to-head`, or explicit named `branch`).
Sources: `[src/SandboxProvider.ts:98-105]()`, `[docs/guide/branch-strategies.md:21-34]()`

### baseBranch
The active host branch targeted for merging or comparison when executing under `merge-to-head` or explicit branch strategies.
Sources: `[src/WorktreeManager.ts:1-30]()`

**Natural Language to Code Entity Space: Orchestration & Execution**
```mermaid
graph TD
    NL_Agent[""Agent AI Tool""] --> AP["AgentProvider.ts"]
    NL_Iter[""Iteration Loop""] --> ORC["Orchestrator.ts"]
    NL_Sandbox[""Sandbox Container/VM""] --> SP["SandboxProvider.ts"]
    NL_Worktree[""Git Worktree""] --> WM["WorktreeManager.ts"]

    AP --> ORC
    SP --> SF["SandboxFactory.ts"]
    WM --> SF
```
Sources: `[src/AgentProvider.ts:201-210]`, `[src/Orchestrator.ts:139-178]`, `[src/SandboxProvider.ts:162-213]`, `[src/WorktreeManager.ts:1-50]`, `[src/SandboxFactory.ts:1-50]`

Sources: `[src/SandboxProvider.ts:162-213]`, `[src/createWorktree.ts:22-31]`, `[src/WorktreeManager.ts:1-50]`, `[src/AgentProvider.ts:201-210]`, `[src/Orchestrator.ts:139-178]`

---

## 2. Sandbox Providers and Infrastructure

### Bind-Mount / Isolated / Native / No-Sandbox Providers
*   **Bind-Mount Provider (`BindMountSandboxProvider`):** Mounts the host filesystem directly into the container/environment (`docker()`, `podman()`).
*   **Isolated Provider (`IsolatedSandboxProvider`):** Operates on an isolated environment without direct host file mounts; relies on explicit file synchronization (`vercel()`, `daytona()`, `e2b()`, `modal()`, `sprites()`).
*   **Native Provider:** A host-level process sandbox leveraging Bubblewrap (`bwrap()`) on Linux/WSL2 or Seatbelt on macOS (`seatbelt()`).
*   **No-Sandbox Provider (`NoSandboxProvider`):** Executes commands directly on the host without containerization or process sandboxing (restricted to interactive sessions).
Sources: `[src/SandboxProvider.ts:84-105]()`

### Sync-In / Sync-Out
The two-phase synchronization mechanism used by isolated sandbox providers:
*   **Sync-In (`syncIn`):** Packages the repository (via git bundle or archive) and copies it into the isolated sandbox environment before execution.
*   **Sync-Out (`syncOut`):** Extracts committed changes, uncommitted modifications, and untracked files back to the host worktree after execution.
Sources: `[src/syncIn.ts:1-30]()`, `[src/syncOut.ts:1-30]()`

### refs/sandcastle/sync-base
A special internal git reference managed by isolated providers to track synchronization bases and compute diff patches accurately across multiple run cycles.
Sources: `[src/syncOut.ts:1-20]()`

### MountConfig
Configuration specification governing host directory mounts (such as package manager caches) into sandboxes.
Sources: `[src/MountConfig.ts:1-25]()`

### SANDBOX_REPO_DIR
The constant defining the standard repository mount location inside sandbox containers (`/home/agent/workspace`).
Sources: `[src/SandboxFactory.ts:41-41]()`

### selinuxLabel
Container security options utilized by Docker and Podman providers to configure SELinux labels (`z`/`Z`) for volume mounts.
Sources: `[src/sandboxes/docker.ts:1-50]()`

**Natural Language to Code Entity Space: Infrastructure & Sync**
```mermaid
graph LR
    NL_Bind[""Bind-Mount Provider""] --> BMSP["BindMountSandboxProvider"]
    NL_Isol[""Isolated MicroVM""] --> ISP["IsolatedSandboxProvider"]
    NL_SyncIn[""Sync-In Bundle""] --> SI["syncIn.ts"]
    NL_SyncOut[""Sync-Out Extraction""] --> SO["syncOut.ts"]
    NL_Ref[""Sync Base Ref""] --> REF["refs/sandcastle/sync-base"]

    BMSP --> SF["SandboxFactory.ts"]
    ISP --> SF
    SI --> SF
    SO --> SF
    SO --> REF
```
Sources: `[src/SandboxProvider.ts:84-105]`, `[src/syncIn.ts:1-30]`, `[src/syncOut.ts:1-30]`, `[src/SandboxFactory.ts:1-50]`

Sources: `[src/SandboxProvider.ts:84-105]`, `[src/syncIn.ts:1-30]`, `[src/syncOut.ts:1-30]`, `[src/MountConfig.ts:1-46]`, `[src/SandboxFactory.ts:41-41]`, `[src/sandboxes/docker.ts:1-50]`

---

## 3. Orchestration and Execution Engine

### Completion Signal
A string marker (e.g., `<promise>COMPLETE</promise>`) emitted by the agent in its output stream indicating that all actionable tasks are finished.
Sources: `[src/Orchestrator.ts:28-29]()`

### idleTimeoutSeconds & completionTimeoutSeconds
*   `idleTimeoutSeconds`: Maximum allowable duration of silence between agent stream outputs before triggering an `AgentIdleTimeoutError` (default: 600s).
*   `completionTimeoutSeconds`: Grace period following a completion signal detection, allowing hanging subprocesses to exit cleanly before forcing termination (default: 60s).
Sources: `[src/createSandbox.ts:115-118]()`, `[src/Orchestrator.ts:27-28]()`

### TextDeltaBuffer
A buffering utility that accumulates raw streaming chunks from the agent output until complete lines or tokens are recognized.
Sources: `[src/TextDeltaBuffer.ts:1-16]()`

### Display
An Effect service abstracting progress logging and terminal UI, with implementations such as `ClackDisplay`, `FileDisplay`, and `SilentDisplay`.
Sources: `[src/Display.ts:1-30]()`

### Effect Layer
The functional dependency injection mechanism leveraging Effect `Layer` and `Context.Tag` to provide services like `Display` and `AgentStreamEmitter`.
Sources: `[src/createSandbox.ts:1-4]()`, `[src/Display.ts:1-30]()`

### SandboxFactory
The internal service factory responsible for initializing, setting up, and provisioning sandbox handles (`SandboxService`) from provider definitions.
Sources: `[src/SandboxFactory.ts:1-50]()`

### WorktreeManager
The domain service responsible for creating, removing, pruning stale worktrees, validating paths, and handling branch naming collisions.
Sources: `[src/WorktreeManager.ts:1-50]()`

### Output & StructuredOutputError
The schema-validated structured output API (`Output.object`, `Output.string`) and the exception thrown when an agent fails to emit valid conforming JSON payload structures.
Sources: `[src/Output.ts:1-52]()`

### shutdownRegistry
Global process resource shutdown registry tracking active cleanup hooks to ensure safe process teardown on exit.
Sources: `[src/shutdownRegistry.ts:1-15]()`

Sources: `[src/Orchestrator.ts:27-29]`, `[src/createSandbox.ts:115-118]`, `[src/TextDeltaBuffer.ts:1-16]`, `[src/Display.ts:1-30]`, `[src/SandboxFactory.ts:1-50]`, `[src/WorktreeManager.ts:1-50]`, `[src/Output.ts:1-52]`, `[src/shutdownRegistry.ts:1-15]`

---

## 4. Prompts, Configuration, and Quality Gates

### Prompt Arg
Key-value placeholders (e.g., `{{KEY}}`) embedded within prompt templates that are substituted with host-side values via `substitutePromptArgs`.
Sources: `[src/PromptArgumentSubstitution.ts:1-30]()`

### Shell Expression
Dynamic shell commands enclosed in `` !`command` `` within prompt files, evaluated sandbox-side via `preprocessPrompt`.
Sources: `[src/PromptPreprocessor.ts:1-20]()`

### Inline Prompt
A raw prompt string passed directly via the `prompt` option that bypasses template file loading and argument substitution.
Sources: `[src/createSandbox.ts:138-139]()`

### onSandboxReady
A lifecycle hook for executing container setup commands (e.g., `npm install`) inside the sandbox right after startup and before agent execution begins.
Sources: `[src/SandboxLifecycle.ts:92-95]()`

### permissionMode
An agent-specific configuration option dictating how tool execution permissions and automated approvals are handled.
Sources: `[src/AgentProvider.ts:67-68]()`

### DEFAULT_MODEL
The default AI model identifier string used when instantiating built-in agent providers without an explicit model parameter.
Sources: `[src/AgentProvider.ts:1-50]()`

### lint ratchet
Quality-gate script tooling that enforces strict linting baselines and prevents regression across codebase files.
Sources: `[scripts/lint-ratchet.ts:1-40]()`

### coverage gate
Automated testing verification scripts enforcing code coverage floors across unit and end-to-end suites.
Sources: `[scripts/coverage-gate.ts:1-30]()`

Sources: `[src/PromptArgumentSubstitution.ts:1-30]`, `[src/PromptPreprocessor.ts:1-20]`, `[src/createSandbox.ts:138-139]`, `[src/SandboxLifecycle.ts:92-95]`, `[src/AgentProvider.ts:1-68]`, `[scripts/lint-ratchet.ts:1-40]`, `[scripts/coverage-gate.ts:1-30]`

---

## 5. Session Management

### AgentSessionStorage
The storage interface owned by agent providers for persisting, locating, and transferring agent session JSONL logs between host and sandbox.
Sources: `[src/AgentProvider.ts:208-208]()`

### encodeProjectPath
Path normalization utility mapping absolute project paths to safe directory name identifiers for session storage isolation.
Sources: `[src/SessionStore.ts:49-53]()`

### Fork / Resume Sessions
*   **Resume Session:** Replays a prior agent session by ID to continue an established context thread.
*   **Fork Session:** Branches an existing session into a new trajectory without mutating the parent historical session logs.
Sources: `[src/createSandbox.ts:144-155]()`, `[src/SessionStore.ts:1-205]()`

Sources: `[src/AgentProvider.ts:208-208]`, `[src/SessionStore.ts:1-205]`, `[src/createSandbox.ts:144-155]`