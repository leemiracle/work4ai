<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/dsh-superagent-prototype · page 5 Executor and Worker Sessions · fetched 2026-11-19 -->

# Executor and Worker Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/003-execution.md](docs/003-execution.md)
- [src/executor/dsh.ts](src/executor/dsh.ts)
- [tests/runtime-concurrency.spec.ts](tests/runtime-concurrency.spec.ts)

</details>



The execution tier of `dsh-superagent` is responsible for running accepted tickets as isolated DeepSeek Harness (DSH) worker sessions. Defined primarily in `src/executor/dsh.ts` and `src/executor/background.ts`, this tier bridges abstract domain decisions (such as `accept` outcomes) with concrete OS-level execution, workspace directory provisioning, tool invocation, and background job coordination.

---

## 5.1. DshExecutor and Concurrency

`DshExecutor` implements the `Executor` port (`[src/core/ports.ts:59-69]()`) to manage persistent worker sessions (`worker-<ticketId>`) and individual workspace directories [src/executor/dsh.ts:1-24](). It coordinates the full ticket execution lifecycle: launching new sessions, delivering subsequent inputs, handling transient network or model-provider failures via `transient()` [src/executor/dsh.ts:50-55](), managing worker slots, and handling process restarts or handoffs.

```mermaid
graph TD
    Engine["Engine"] -->|start/deliver| DshExecutor["DshExecutor"]
    DshExecutor -->|acquireSlot| WorkerSlots["WorkerSlots"]
    DshExecutor -->|workerSessionId| Sessions["Sessions"]
    DshExecutor -->|spawnPrepare| Subprocess["SubprocessService"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: `DshExecutor` control flow interacting with core concurrency and session primitives (`src/executor/dsh.ts`).*

> **Sources:** `[src/executor/dsh.ts:1-82]`, `[src/core/ports.ts:59-69]`, `[docs/003-execution.md:23-59]()`

For details, see [DshExecutor and Concurrency](#5.1).

---

## 5.2. Background Jobs and Subagents

Managed via `src/executor/background.ts`, worker sessions can execute long-running shell commands and delegate tasks to subagents without blocking the main event loop. Foreground shell commands automatically transition to background jobs if they exceed short time thresholds, allowing workers to receive new messages promptly [docs/003-execution.md:27-35](). 

Background work is bound by a strict time limit (`BACKGROUND_LIMIT_MS`, defaulting to 30 minutes) [src/executor/dsh.ts:32-35](), after which unresponsive shell jobs are terminated. Subagents and background tasks report their results back to the session on subsequent turns.

```mermaid
graph TD
    WorkerSession["WorkerSession"] -->|spawnShellJob| RunningJobs["runningJobs"]
    RunningJobs -->|exceedsLimit| KillJobs["killJobs"]
    RunningJobs -->|completes| WakeWorker["wakeWorker"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Background job lifecycle and time enforcement managed by `src/executor/background.ts`.*

> **Sources:** `[src/executor/background.ts:1-50]`, `[src/executor/dsh.ts:20-36]`, `[docs/003-execution.md:31-48]()`

For details, see [Background Jobs and Subagents](#5.2).

---

## 5.3. Worker Environment Isolation

Worker environments are configured using `src/infra/environment.ts`, which sets up workspace paths, environment variables (`executionRoot`, `Variable`), and tool shims (`gh`, `lark-cli`) [src/executor/dsh.ts:11-78](). Git worktrees are isolated per ticket [docs/003-execution.md:25-53](), and blocked commands are explicitly restricted to prevent unauthorized operations.

```mermaid
graph TD
    Exec["DshExecutor"] -->|runAsWorker| RunAsWorker["runAsWorker"]
    RunAsWorker -->|verifyDirectory| VerifyDirectory["verifyDirectory"]
    RunAsWorker -->|injectShims| Shims["gh/lark-cli shims"]
    RunAsWorker -->|applyEnv| Vars["Variable"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Environment isolation and setup flow handled by `src/infra/environment.ts`.*

> **Sources:** `[src/infra/environment.ts:1-60]`, `[src/executor/dsh.ts:77-80]`, `[docs/003-execution.md:63-81]()`

For details, see [Worker Environment Isolation](#5.3).

---

