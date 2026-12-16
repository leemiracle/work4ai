<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Exec, Code Mode & Background Processes · fetched 2026-11-19 -->

# Exec, Code Mode & Background Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/child-memory-batched-sampler.txt](config/test-lines-allocations/child-memory-batched-sampler.txt)
- [config/test-lines-allocations/process-change-queue.txt](config/test-lines-allocations/process-change-queue.txt)
- [config/test-lines-allocations/process-poll-owner-wakeup.txt](config/test-lines-allocations/process-poll-owner-wakeup.txt)
- [docs/gateway/background-process.md](docs/gateway/background-process.md)
- [docs/tools/code-mode.md](docs/tools/code-mode.md)
- [docs/tools/code-mode/tool-surface.md](docs/tools/code-mode/tool-surface.md)
- [docs/tools/exec.md](docs/tools/exec.md)
- [scripts/perf/child-memory-adaptive-runaway.ts](scripts/perf/child-memory-adaptive-runaway.ts)
- [scripts/perf/child-memory-fixture.cjs](scripts/perf/child-memory-fixture.cjs)
- [scripts/perf/child-memory-measure.ts](scripts/perf/child-memory-measure.ts)
- [scripts/perf/code-mode-control-schema-measure.ts](scripts/perf/code-mode-control-schema-measure.ts)
- [scripts/perf/long-lived-error-stacks-measure.ts](scripts/perf/long-lived-error-stacks-measure.ts)
- [scripts/perf/main-code-space-preload.mjs](scripts/perf/main-code-space-preload.mjs)
- [scripts/perf/process-change-gateway-measure.ts](scripts/perf/process-change-gateway-measure.ts)
- [scripts/perf/process-change-queue-measure.ts](scripts/perf/process-change-queue-measure.ts)
- [scripts/perf/process-poll-wait-measure.ts](scripts/perf/process-poll-wait-measure.ts)
- [src/agents/bash-process-id.ts](src/agents/bash-process-id.ts)
- [src/agents/bash-process-registry.test.ts](src/agents/bash-process-registry.test.ts)
- [src/agents/bash-process-registry.ts](src/agents/bash-process-registry.ts)
- [src/agents/bash-process-scope.ts](src/agents/bash-process-scope.ts)
- [src/agents/bash-tools.exec-diagnostics.ts](src/agents/bash-tools.exec-diagnostics.ts)
- [src/agents/bash-tools.exec-foreground-failures.test.ts](src/agents/bash-tools.exec-foreground-failures.test.ts)
- [src/agents/bash-tools.exec-host-node-failure.ts](src/agents/bash-tools.exec-host-node-failure.ts)
- [src/agents/bash-tools.exec-host-node-phases.test.ts](src/agents/bash-tools.exec-host-node-phases.test.ts)
- [src/agents/bash-tools.exec-host-node-phases.ts](src/agents/bash-tools.exec-host-node-phases.ts)
- [src/agents/bash-tools.exec-output.ts](src/agents/bash-tools.exec-output.ts)
- [src/agents/bash-tools.exec-run.ts](src/agents/bash-tools.exec-run.ts)
- [src/agents/bash-tools.exec-runtime.cleanup.test.ts](src/agents/bash-tools.exec-runtime.cleanup.test.ts)
- [src/agents/bash-tools.exec-runtime.test.ts](src/agents/bash-tools.exec-runtime.test.ts)
- [src/agents/bash-tools.exec-runtime.ts](src/agents/bash-tools.exec-runtime.ts)
- [src/agents/bash-tools.exec-settlement.ts](src/agents/bash-tools.exec-settlement.ts)
- [src/agents/bash-tools.exec-support.ts](src/agents/bash-tools.exec-support.ts)
- [src/agents/bash-tools.exec-types.ts](src/agents/bash-tools.exec-types.ts)
- [src/agents/bash-tools.exec.approval-id.test.ts](src/agents/bash-tools.exec.approval-id.test.ts)
- [src/agents/bash-tools.exec.pty.test.ts](src/agents/bash-tools.exec.pty.test.ts)
- [src/agents/bash-tools.notify-on-exit-ack.test.ts](src/agents/bash-tools.notify-on-exit-ack.test.ts)
- [src/agents/bash-tools.process.poll-timeout.test.ts](src/agents/bash-tools.process.poll-timeout.test.ts)
- [src/agents/bash-tools.process.ts](src/agents/bash-tools.process.ts)
- [src/agents/bash-tools.test.ts](src/agents/bash-tools.test.ts)
- [src/agents/code-mode.agent-loop.test.ts](src/agents/code-mode.agent-loop.test.ts)
- [src/agents/code-mode.test.ts](src/agents/code-mode.test.ts)
- [src/agents/code-mode.ts](src/agents/code-mode.ts)
- [src/gateway/cron-creator-authority-grant.test.ts](src/gateway/cron-creator-authority-grant.test.ts)
- [src/gateway/cron-creator-authority-grant.ts](src/gateway/cron-creator-authority-grant.ts)
- [src/gateway/server-methods/cron-creator-transports.integration.test.ts](src/gateway/server-methods/cron-creator-transports.integration.test.ts)
- [src/gateway/server-methods/requester-cron-authority.integration.test.ts](src/gateway/server-methods/requester-cron-authority.integration.test.ts)
- [src/gateway/server-methods/requester-cron-authority.test-support.ts](src/gateway/server-methods/requester-cron-authority.test-support.ts)
- [src/infra/error-graph-internal.test.ts](src/infra/error-graph-internal.test.ts)
- [src/infra/error-graph-internal.ts](src/infra/error-graph-internal.ts)
- [src/process/child-memory.test.ts](src/process/child-memory.test.ts)
- [src/process/child-memory.ts](src/process/child-memory.ts)
- [src/process/spawn-broker/cleanup-group.test.ts](src/process/spawn-broker/cleanup-group.test.ts)
- [src/process/spawn-broker/cleanup.ts](src/process/spawn-broker/cleanup.ts)
- [src/process/supervisor/supervisor.one-shot-tools.test.ts](src/process/supervisor/supervisor.one-shot-tools.test.ts)
- [src/process/supervisor/supervisor.test-support.ts](src/process/supervisor/supervisor.test-support.ts)
- [src/process/supervisor/supervisor.test.ts](src/process/supervisor/supervisor.test.ts)
- [src/process/supervisor/supervisor.ts](src/process/supervisor/supervisor.ts)
- [src/process/supervisor/types.ts](src/process/supervisor/types.ts)

</details>



This page provides a comprehensive technical overview of OpenClaw's execution and background process infrastructure. It covers shell command execution (`exec`), foreground and background task lifecycle management, host memory protection safeguards, the process registry (`bash-process-registry.ts`) and process supervisor, and **Code Mode**—the sandboxed JavaScript execution bridge powered by workers and tool catalogs.

---

## Overview & Scope

OpenClaw's execution framework handles arbitrary shell commands, persistent background services, isolated subprocesses, and model-authored JavaScript routines. The system is architected around three primary tiers:
1. **Shell & Process Tools (`exec` & `process`)**: Mutable shell execution primitives supporting asynchronous yielding, durable systemd services on Linux [docs/tools/exec.md:11-57](), and robust output buffering [src/agents/bash-process-registry.ts:55-129]().
2. **Process Supervision & Memory Watchdogs**: The process supervisor and memory sampling loops (`watchChildMemory`) that track process trees and enforce host resource boundaries [src/process/child-memory.ts:94-154]().
3. **Code Mode Engine**: A sandboxed JS execution bridge that exposes tool catalogs as asynchronous global bindings, allowing agents to execute structured logic, handle concurrent tasks, and orchestrate sub-agents [src/agents/code-mode.ts:11-125]().

### Key Code Entities

| Component | Code Entity | Source File |
| :--- | :--- | :--- |
| Exec Tool Runner | `createExecTool` | [src/agents/bash-tools.exec-run.ts:86-130]() |
| Process Registry | `ProcessSession`, `ProcessOutput` | [src/agents/bash-process-registry.ts:55-164]() |
| Process Supervisor | `createProcessSupervisor` | [src/process/supervisor/supervisor.ts]() |
| Memory Watcher | `watchChildMemory`, `resolveHostExecMemoryLimit` | [src/process/child-memory.ts:37-154]() |
| Code Mode Execution | `runCodeModeExec` | [src/agents/code-mode.ts:20]() |

Sources: [src/agents/bash-tools.exec-run.ts:86-130](), [src/agents/bash-process-registry.ts:55-164](), [src/process/child-memory.ts:37-154](), [src/agents/code-mode.ts:20]()

---

## Exec Tool & Foreground vs Background Execution

The `exec` tool runs shell commands in the workspace [docs/tools/exec.md:9-10](). It is a mutating shell surface capable of file system modification [docs/tools/exec.md:9-10](). 

### Execution Modes & Parameters
- **Foreground vs Background**: Foreground runs collect output synchronously until completion or timeout. Commands running past `yieldMs` (default `10000` ms) can return a running process handle (`sessionId`) for asynchronous management via the `process` tool [docs/tools/exec.md:11-52]().
- **Durable Processes**: On Linux systems with systemd 250+, Gateway-hosted background commands can opt into `durable: true`, allowing process trees to survive Gateway restarts [docs/tools/exec.md:11-56]().
- **Host Dispatch**: Execution can target local gateway (`gateway`), isolated containers (`sandbox`), or paired remote nodes (`node`) [docs/tools/exec.md:56-68](). Remote `host=node` calls execute via synchronous `system.run` and never create a background `process` session [docs/tools/exec.md:11]().

### Host Memory Protection
On Linux hosts, Gateway-hosted exec processes are subject to automatic memory bounds computed across the command's process tree (foreground, PTY, and background) [docs/tools/exec.md:19-21](). 
- The bound is calculated via `resolveHostExecMemoryLimit()` as the smaller of one-quarter of total host memory (or cgroup constraint) and half of remaining memory after the Gateway's resident usage [src/process/child-memory.ts:37-44]().
- `watchChildMemory()` continuously monitors resident set size (RSS) and swapped private pages against the limit, terminating runaway process trees when violated [src/process/child-memory.ts:94-154]().

Sources: [docs/tools/exec.md:9-59](), [src/process/child-memory.ts:37-154]()

---

## Process Registry & Supervisor

Long-running background sessions and subprocesses are coordinated through the in-memory process registry (`bash-process-registry.ts`) and process supervisor.

### Natural Language to Code Entity Space: Process Supervision

The following diagram bridges natural language execution commands to the concrete supervisory classes and adapters in the codebase.

```mermaid
graph TD
    NL[""Natural Language / Exec Task""] -->|""Tool Call (exec / process)""| ExecRun[""createExecTool (src/agents/bash-tools.exec-run.ts)""]
    ExecRun -->|""Spawn Process""| Supervisor[""createProcessSupervisor (src/process/supervisor/supervisor.ts)""]
    Supervisor -->|""Mode: Child""| ChildAdapter[""createChildAdapter (src/process/supervisor/adapters/child.ts)""]
    Supervisor -->|""Mode: PTY""| PtyAdapter[""createPtyAdapter (src/process/supervisor/adapters/pty.ts)""]
    ChildAdapter -->|""Process Registry""| Registry[""addSession / ProcessSession (src/agents/bash-process-registry.ts)""]
    Registry -->|""Bounded Output""| OutputStore[""ProcessOutput (src/agents/bash-process-registry.ts:55-129)""]
```
Sources: [src/agents/bash-tools.exec-run.ts:86-130](), [src/process/supervisor/supervisor.ts](), [src/agents/bash-process-registry.ts:55-164]()

### Registry & Output Management
- **`ProcessOutput`**: UTF-16 byte-backed chunks own their storage without round-tripping through string concatenation on every append [src/agents/bash-process-registry.ts:55-60](). Head offsets ensure O(1) buffer eviction independent of the retained log's total size [src/agents/bash-process-registry.ts:55-60]().
- **Session Lifecycle**: Running, completed, failed, and killed sessions are tracked with configurable TTLs (`OPENCLAW_BASH_JOB_TTL_MS`, default 30 minutes) [src/agents/bash-process-registry.ts:23-43](). Finished session records are bounded globally to prevent memory leaks [src/agents/bash-process-registry.ts:27-28]().

Sources: [src/agents/bash-process-registry.ts:1-178](), [src/process/supervisor/supervisor.ts]()

---

## Code Mode & Sandboxed JS Execution Bridge

Code Mode allows large language models to write and execute JavaScript snippets within a sandboxed QuickJS worker, directly invoking tools via an asynchronous global catalog bridge.

### Natural Language to Code Entity Space: Code Mode Bridge

The diagram below connects model-driven Code Mode prompts to the internal worker execution bridge and tool search runtime.

```mermaid
graph TD
    ModelPrompt[""Model Script / Code Mode Prompt""] -->|""exec({ code })""| CodeModeExec[""runCodeModeExec (src/agents/code-mode.execution.ts)""]
    CodeModeExec -->|""Bootstrap Script""| Worker[""CodeWorker (src/agents/code-mode.worker.ts)""]
    Worker -->|""__openclawHostRequest""| HostBridge[""Host Request Handler (src/agents/code-mode.bridge.ts)""]
    HostBridge -->|""Catalog Search""| ToolSearch[""ToolSearchRuntime (src/agents/tool-search-runtime.ts)""]
    ToolSearch -->|""Invoke Tool""| ToolResult[""AgentToolResult (src/agents/tools/common.ts)""]
    ToolResult -->|""Promise Resolution""| Worker
```
Sources: [src/agents/code-mode.ts:11-20](), [src/agents/tool-search-runtime.ts:35-36]()

### Implementation & Data Flow
- **Worker Isolation**: Guest scripts execute inside isolated runtimes where environment variables, CPU time limits, and memory usage are strictly regulated [src/agents/code-mode.ts:11-125]().
- **Catalog Binding**: Non-MCP tool declarations are indexed and surfaced as asynchronous global functions inside the guest environment (`catalog.search`, direct global tool calls) [src/agents/code-mode.ts:111-150]().
- **Timeouts & Safety**: Execution calls enforce strict run/tool deadlines and output size bounds to prevent resource exhaustion or infinite loops [src/agents/code-mode.ts:66-87]().

Sources: [src/agents/code-mode.ts:1-160](), [src/agents/tool-search-runtime.ts:35-36]()

---

