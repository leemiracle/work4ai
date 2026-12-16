<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Process Supervision and Lifecycle · fetched 2026-11-19 -->

# Process Supervision and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/runtime/ServerService.ts](src/server/runtime/ServerService.ts)
- [src/services/infrastructure/HealthMonitor.ts](src/services/infrastructure/HealthMonitor.ts)
- [src/services/infrastructure/ProcessManager.ts](src/services/infrastructure/ProcessManager.ts)
- [src/services/worker-shutdown.ts](src/services/worker-shutdown.ts)
- [src/services/worker-spawner.ts](src/services/worker-spawner.ts)
- [src/shared/kill-process-tree.ts](src/shared/kill-process-tree.ts)
- [src/shared/port-reclaim.ts](src/shared/port-reclaim.ts)
- [src/shared/process-identity.ts](src/shared/process-identity.ts)
- [src/shared/worker-utils.ts](src/shared/worker-utils.ts)
- [src/supervisor/process-registry.ts](src/supervisor/process-registry.ts)
- [src/supervisor/shutdown.ts](src/supervisor/shutdown.ts)
- [tests/infrastructure/health-monitor.test.ts](tests/infrastructure/health-monitor.test.ts)
- [tests/infrastructure/process-manager.test.ts](tests/infrastructure/process-manager.test.ts)
- [tests/infrastructure/windows-hide-regressions.test.ts](tests/infrastructure/windows-hide-regressions.test.ts)
- [tests/integration/fixtures/ghost-worker-host.ts](tests/integration/fixtures/ghost-worker-host.ts)
- [tests/integration/helpers/ghost-state.test.ts](tests/integration/helpers/ghost-state.test.ts)
- [tests/integration/helpers/ghost-state.ts](tests/integration/helpers/ghost-state.ts)
- [tests/integration/worker-ghost-port-recovery.test.ts](tests/integration/worker-ghost-port-recovery.test.ts)
- [tests/services/worker-spawner.test.ts](tests/services/worker-spawner.test.ts)
- [tests/shared/kill-process-tree-cross-platform.test.ts](tests/shared/kill-process-tree-cross-platform.test.ts)
- [tests/shared/kill-process-tree-identity.test.ts](tests/shared/kill-process-tree-identity.test.ts)
- [tests/shared/kill-process-tree-modes.test.ts](tests/shared/kill-process-tree-modes.test.ts)
- [tests/shared/kill-process-tree-pid-reuse.test.ts](tests/shared/kill-process-tree-pid-reuse.test.ts)
- [tests/shared/port-reclaim.test.ts](tests/shared/port-reclaim.test.ts)
- [tests/shared/worker-utils-version-recycle.test.ts](tests/shared/worker-utils-version-recycle.test.ts)
- [tests/shared/worker-utils-zombie-port.test.ts](tests/shared/worker-utils-zombie-port.test.ts)
- [tests/supervisor/process-registry.test.ts](tests/supervisor/process-registry.test.ts)

</details>



This page documents the worker service's process supervision architecture: the `Supervisor` pattern, `ProcessRegistry` for subprocess tracking, orphan reaping, stale session cleanup, PID file coordination, signal handling, daemon spawning, and graceful shutdown. For HTTP server initialization, see [3.2.1: HTTP API Endpoints](). For session-level business logic, see [3.2.2: Session Management]().

## Architecture Overview

The worker service operates as a long-running daemon that supervises multiple subprocess types while preventing resource leaks. The supervision architecture consists of core components coordinating process registration, health checks, and lifecycle teardown.

| Component | File | Responsibilities |
|-----------|------|------------------|
| `Supervisor` | `src/supervisor/index.ts` | Singleton orchestrator for registry, signal handling, and health checking. [src/supervisor/index.ts:14-142]() |
| `ProcessRegistry` | `src/supervisor/process-registry.ts` | Persistent tracking of PIDs, session IDs, and subprocess types with identity verification. [src/supervisor/process-registry.ts:94-205]() |
| `ProcessManager` | `src/services/infrastructure/ProcessManager.ts` | PID file I/O, daemon spawning, and runtime resolution. [src/services/infrastructure/ProcessManager.ts:73-185]() |
| `HealthMonitor` | `src/services/infrastructure/HealthMonitor.ts` | Port occupancy checks, HTTP health/readiness probing, and shutdown triggers. [src/services/infrastructure/HealthMonitor.ts:44-168]() |
| `KillProcessTree` | `src/shared/kill-process-tree.ts` | Subtree signal propagation, process identity revalidation, and zombie prevention. [src/shared/kill-process-tree.ts:113-156]() |

**Diagram: Process Supervision Code Architecture**
```mermaid
graph TB
    subgraph "Infrastructure Layer"
        ProcessManager["ProcessManager.ts"]
        HealthMonitor["HealthMonitor.ts"]
        KillProcessTree["kill-process-tree.ts"]
    end
    
    subgraph "Supervisor Layer"
        Supervisor["Supervisor.ts"]
        ProcessRegistry["ProcessRegistry.ts"]
    end
    
    ProcessManager -->|writePidFile| ProcessRegistry
    Supervisor -->|initialize| ProcessRegistry
    HealthMonitor -->|waitForHealth| ProcessManager
    KillProcessTree -->|isSameProcess| ProcessRegistry
```
Sources: [src/supervisor/index.ts:14-142](), [src/supervisor/process-registry.ts:94-205](), [src/services/infrastructure/ProcessManager.ts:73-185](), [src/services/infrastructure/HealthMonitor.ts:44-168](), [src/shared/kill-process-tree.ts:113-156]()

## Supervisor Pattern

The worker uses a centralized `Supervisor` singleton that maintains a registry of all spawned processes via `ProcessRegistry`. This provides a single source of truth for process lifecycle tracking and enables coordinated cleanup across different process types.

**Diagram: Supervisor and ProcessRegistry Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        SupervisorClass["Supervisor"]
        RegistryClass["ProcessRegistry"]
        RecordInterface["ManagedProcessInfo"]
    end
    
    subgraph "Subprocess Types"
        WorkerProc["worker"]
        McpProc["mcp-server"]
        ChromaProc["chroma-mcp"]
        SdkProc["sdk-session"]
    end
    
    SupervisorClass -->|manages| RegistryClass
    RegistryClass -->|stores| RecordInterface
    RecordInterface -->|type: worker| WorkerProc
    RecordInterface -->|type: mcp| McpProc
    RecordInterface -->|type: chroma| ChromaProc
    RecordInterface -->|type: sdk| SdkProc
```
Sources: [src/supervisor/index.ts:23-33](), [src/supervisor/process-registry.ts:20-34]()

## PID File Coordination and Identity Verification

The worker writes its process ID and port to `~/.claude-mem/worker.pid` to coordinate with CLI hooks and the web UI using `writePidFile()` [src/services/infrastructure/ProcessManager.ts:157-162]() and parsed via `readPidFile()` [src/services/infrastructure/ProcessManager.ts:164-177]().

**PID File Structure**
```json
{
  "pid": 12345,
  "port": 37777,
  "startedAt": "2024-01-15T10:30:00.000Z",
  "startToken": "20240115102959.000000"
}
```

### Identity Tokens and PID Reuse Protection
To prevent false-positives where a new process reuses the PID of a dead worker (common in containerized environments), `claude-mem` uses start tokens:
1. **Capture**: `captureProcessStartToken(pid)` extracts the process start timestamp. On Linux, it reads `/proc/${pid}/stat`. [src/shared/process-identity.ts:1-50]() On Windows, it queries `CreationDate` via CIM. [src/shared/process-identity.ts:51-99]() On macOS, it parses `ps`. [src/shared/process-identity.ts:100-140]()
2. **Verification**: `verifyPidFileOwnership(info)` compares the stored start token with the current PID's token via `isSameProcess()`. A mismatch identifies the PID as stale even if `isPidAlive(pid)` returns true. [src/supervisor/process-registry.ts:74-92]()

Sources: [src/supervisor/process-registry.ts:74-92](), [src/services/infrastructure/ProcessManager.ts:157-177](), [src/shared/process-identity.ts:1-140]()

## Graceful Shutdown Sequence and Tree Termination

The worker implements a multi-step shutdown sequence triggered by `SIGTERM` or `SIGINT` signals, ensuring clean port release and database checkpointing [src/services/infrastructure/GracefulShutdown.ts:30-75](). Subprocesses are terminated using `killProcessTree()`, which handles recursive descent and start-token revalidation to prevent orphan leaks [src/shared/kill-process-tree.ts:113-156]().

When ghost listeners occur (where a dead worker's sidechain like `chroma-mcp` holds an inherited socket open), `reclaimGhostListeningPort()` is executed during `ensureWorkerStarted()` to safely sweep lingering PIDs [src/services/worker-spawner.ts:133-167](), [src/shared/port-reclaim.ts:1-80]().

Sources: [src/services/infrastructure/GracefulShutdown.ts:30-75](), [src/shared/kill-process-tree.ts:113-156](), [src/services/worker-spawner.ts:133-167](), [src/shared/port-reclaim.ts:1-80]()

## Platform-Specific Handling

### Runtime Resolution
`resolveWorkerRuntimePath()` locates the correct `bun` binary by validating `process.execPath`, environment variables (`BUN`, `BUN_PATH`), standard installation paths (`~/.bun/bin/bun`, `/usr/local/bin/bun`), and system `PATH` lookups [src/services/infrastructure/ProcessManager.ts:73-148]().

### Platform Timeouts and Port Probing
Operations on Windows utilize fallback mechanisms such as HTTP health probing inside `isPortInUse()` before falling back to POSIX-style `net.createServer()` checks, guarding against unresponsive ghost sockets [src/services/infrastructure/HealthMonitor.ts:44-106]().

Sources: [src/services/infrastructure/ProcessManager.ts:73-148](), [src/services/infrastructure/HealthMonitor.ts:44-106]()

## Process Reaping and Registry Maintenance

The `ProcessRegistry` persists process metadata to disk at the path configured via `paths.supervisorRegistry()` [src/supervisor/process-registry.ts:18-19]().

### Orphan and Session Reaping
- `pruneDeadEntries()` scans registered PIDs via `isPidAlive(pid)` and removes stale records from memory and disk [src/supervisor/process-registry.ts:36-53](), [src/supervisor/process-registry.ts:186-205]().
- `reapSession(sessionId)` targets subprocesses bound to a specific session, applying a two-stage signal cascade:
  1. **SIGTERM**: Dispatched with a 5-second timeout (`REAP_SESSION_SIGTERM_TIMEOUT_MS`) [src/supervisor/process-registry.ts:15](), [src/supervisor/process-registry.ts:207-251]().
  2. **SIGKILL**: Dispatched if processes remain active after the grace period (`REAP_SESSION_SIGKILL_TIMEOUT_MS`) [src/supervisor/process-registry.ts:16](), [src/supervisor/process-registry.ts:252-260]().

Sources: [src/supervisor/process-registry.ts:15-53](), [src/supervisor/process-registry.ts:186-260]()

---

