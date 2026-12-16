<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Index Supervision and Worker Processes · fetched 2026-11-19 -->

# 5.6.3 Index Supervision and Worker Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run-test-wave.py](scripts/run-test-wave.py)
- [src/daemon/application.c](src/daemon/application.c)
- [src/daemon/application_internal.h](src/daemon/application_internal.h)
- [src/foundation/compat.c](src/foundation/compat.c)
- [src/foundation/compat.h](src/foundation/compat.h)
- [src/foundation/lock_registry.c](src/foundation/lock_registry.c)
- [src/foundation/lock_registry_internal.h](src/foundation/lock_registry_internal.h)
- [src/foundation/subprocess.c](src/foundation/subprocess.c)
- [src/foundation/subprocess.h](src/foundation/subprocess.h)
- [src/foundation/system_info_internal.h](src/foundation/system_info_internal.h)
- [src/mcp/index_supervisor.c](src/mcp/index_supervisor.c)
- [src/mcp/index_supervisor.h](src/mcp/index_supervisor.h)
- [tests/test_daemon.c](tests/test_daemon.c)
- [tests/test_daemon_application.c](tests/test_daemon_application.c)
- [tests/test_edge_types_probe.c](tests/test_edge_types_probe.c)
- [tests/test_lock_registry.c](tests/test_lock_registry.c)
- [tests/test_lsp_resolution_probe.c](tests/test_lsp_resolution_probe.c)
- [tests/test_node_creation_probe.c](tests/test_node_creation_probe.c)
- [tests/test_parallel_harness_contract.sh](tests/test_parallel_harness_contract.sh)
- [tests/test_platform.c](tests/test_platform.c)
- [tests/test_subprocess.c](tests/test_subprocess.c)

</details>



This page documents the mechanisms and implementation details of **index supervision** and **worker processes** in the `codebase-memory-mcp` system, primarily implemented in `index_supervisor.c`. It covers the subprocess spawning and monitoring, worker role state management, cancellation and hang detection, progress reporting, and project lock coordination fundamental to robust and safe indexing of repositories into the persistent knowledge graph.

---

## Purpose and Scope

The MCP server indexes repositories, a process that can be fragile due to risks of:

- Hard crashes (e.g., segmentation faults, stack overflow).
- Infinite hangs (e.g., external parser infinite loops).
- Resource exhaustion.

To mitigate these risks, the **index supervision** system asynchronously spawns the real indexing logic (`index_repository`) in a **supervised child process** (a worker). The parent supervisor process controls and watches the worker:

- The parent remains alive even if the worker fails.
- Crashes and hangs are detected and classified precisely.
- Worker logs are reliably captured and flushed.
- Cancellation and resource limits (memory) are enforced.
- Coordinated access via project locks prevents races/overlaps.
- Recovery strategies and quarantining can be applied to failing subtrees.

This page explains the key design and code components that enable these goals.

---

## Architectural Overview

### Worker subprocess spawning

- The parent supervisor spawns the same binary as a worker process but with a special CLI flag (`--index-worker`) that activates the **worker role** state.
- This re-invocation avoids in-process forking issues (no fork without exec), important due to mimalloc and SQLite global states.
- Worker-local environment variables are set to control threading, memory budget, marker/quarantine file paths, and the build fingerprint for compatibility verification.

### Worker lifecycle and monitoring

- The worker logs are redirected to a dedicated file which the parent process tails in real time.
- Each completed log line resets a **quiet-timeout**. If the worker produces no progress in that window, it's classified as a hang and forcibly terminated.
- The exit code or termination signal of the worker is classified precisely into categories: clean exit, nonzero exit, crash, hang, killed, or spawn failure.
- The worker also writes its final JSON-like response string to a designated file, which the parent reads after worker termination.

### Worker role state management

- The worker role is a global flag (`g_worker_active`) visible inside the process, set early by CLI recognition.
- Worker options (threading mode, paths, memory budget) affect behavior during indexing.
- A build fingerprint fingerprint check prevents mismatched workers being launched against the current build version.

### Project lock management

- Workers acquire project-specific private file locks to coordinate exclusive indexing.
- Lock leasing, release, and coordination reduce contention and prevent multiple concurrent index runs on the same target.

---

## Implementation Details

### Worker role state and configuration

Defined in `index_supervisor.c`, the worker state is managed through static globals:

```c
static bool g_worker_active = false;
static char g_worker_response_out[CBM_SZ_4K] = {0};
static size_t g_worker_memory_budget_bytes = 0;
static bool g_build_fingerprint_capture_attempted = false;
static char g_build_fingerprint[CBM_INDEX_WORKER_BUILD_FINGERPRINT_SIZE] = {0};
```

- `cbm_index_set_worker_role()` enables worker mode and sets the response output file path.
- `cbm_index_set_worker_role_options()` additionally sets flags for single-thread mode, marker files, quarantine files, and memory budgets by adjusting environment variables visible to the worker subprocess.
- The worker's build fingerprint is captured once, cached, and used to verify CLI argument compatibility.

(Sources: `src/mcp/index_supervisor.c:45-180`)

---

### Spawning and supervising the worker process

The worker subprocess is launched by re-executing the same binary with the `--index-worker` CLI grammar. This avoids deadlocks associated with forking in a process using SQLite/mimalloc.

The spawning is implemented using cross-platform abstractions from `foundation/subprocess.c`:

- `cbm_subprocess_spawn()` launches the child.
- The child's stdout and stderr are redirected to a log file which the supervisor tails asynchronously.
- Child process termination is detected by polling, classifying the exit outcome with `cbm_proc_classify()`.

Classification recognizes timeouts, signal terminations, abnormal exit codes, and Windows NTSTATUS crash exception codes to emit high-fidelity outcome classifications: crash, hang, killed, exit_nonzero, clean, or spawn_failed.

(Sources: `src/mcp/index_supervisor.c:15-180`, `src/foundation/subprocess.c:1-213`)

---

### Log tailing and progress reporting

The supervisor tails the worker's log file to detect progress:

- The partial line buffering and tailing reads limited batches (up to 64 lines or 64 KiB).
- Each completed line resets the quiet-timeout to detect hangs.
- The last partial line is flushed once the process tree is quiescent or terminated.
- A callback pattern delivers logged lines for real-time monitoring.

The synchronous writing of a startup header log event (`CBM_INDEX_WORKER_LOG_START_EVENT`) ensures even crashed or prematurely killed worker logs contain metadata identifying the run: version, build fingerprint, PID, repo path, and indexing arguments.

(Sources: `src/mcp/index_supervisor.c:95-115`, `src/foundation/subprocess.c:114-212`)

---

### Cancellation and graceful termination

The supervisor supports cancellation:

- When cancellation is requested, the child is asked to terminate gracefully within a window (~1000ms default).
- After grace expiry, a forced termination is issued.
- The subprocess lifecycle poll state machine handles:

  - RUNNING: The process is alive, monitored.
  - TERMINAL: Process exited and entire process tree is quiescent.
  - ERROR: Supervision encountered unrecoverable error.

Graceful cancellation and forced killing are implemented in `foundation/subprocess.c` with OS-dependent containment primitives:

- POSIX uses process group signaling.
- Windows uses Job Objects with commit caps for memory limiting.
  
(Sources: `src/foundation/subprocess.h` and related `subprocess.c`)

---

### Build fingerprint verification

To detect and reject mismatched worker binaries (ensuring the worker is the exact build fingerprint), a cryptographic hash of the executable image is captured once per process lifetime. This fingerprint is propagated to the worker via CLI arguments.

If the fingerprint mismatches, the worker rejects the role activation, preventing corrupt indexing or protocol confusion.

The fingerprint capture scheme includes a test API seam to override the hash for fast test runs, avoiding long hash times on resource-constrained CI runners.

(Sources: `src/mcp/index_supervisor.c:117-167`)

---

### Project lock coordination

Workers acquire exclusive locks per project (repository) using `cbm_project_lock_manager_t` abstractions:

- Locks are implemented as private file locks (cross-platform).
- The supervisor waits and retries to acquire locks safely.
- Lock leases are passed to the worker processes so they respect concurrent access.
- This prevents multiple indexing jobs colliding on the same project, allowing safe state mutation and preventing database corruption.

Tests ensure that locks can be acquired and cleaned up properly even under contention and crash scenarios.

(Sources: `tests/test_daemon_application.c:40-150` and `src/daemon/application.c` for context)

---

## Data Flow Diagram: Index Supervision System Entities

```mermaid
flowchart TD
    A["MCP Server: index_repository handler"] -->|checks supervisor host mark| B["Index Supervisor (index_supervisor.c)"]
    B -->|spawns| C["Worker Subprocess (same binary, --index-worker)"]
    C -->|writes logs to| D["Worker Log File"]
    B -->|tails logs| D
    C -->|writes final response to| E["Response Output File"]
    B -->|reads response| E
    C -->|acquires| F["Project Lock (cbm_project_lock_manager)"]
    B -->|coordinates| F
    B -->|monitors| C
    B -->|detects crash/hang/killed exits| C
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
```

This diagram reflects how the MCP server invokes the index supervisor, which spawns and monitors the worker subprocess. The worker writes logs and final responses to files the supervisor tails and reads. Project locks enforce exclusive indexing access.

Sources: `src/mcp/index_supervisor.c:1-180`, `src/foundation/subprocess.c:1-213`

---

## Key Functions and Types

| Function / Type                         | Description                                                          | Location                       |
|---------------------------------------|----------------------------------------------------------------------|-------------------------------|
| `cbm_index_set_worker_role()`         | Sets the global worker mode flag and output response file path.      | `index_supervisor.c:53-60`    |
| `cbm_index_set_worker_role_options()` | Sets per-worker options (single thread, memory budget, marker files) | `index_supervisor.c:70-81`    |
| `cbm_index_worker_log_begin()`        | Writes a durable startup log header for the worker process.          | `index_supervisor.c:95-115`   |
| `cbm_index_supervisor_capture_build_fingerprint()` | Captures the binary fingerprint for worker compatibility.            | `index_supervisor.c:119-147`  |
| `cbm_proc_classify()`                  | Classifies process exit outcome (clean, crash, hang, killed, etc.)   | `subprocess.c:59-84`           |
| `cbm_subprocess_spawn()`               | Cross-platform spawn of child process with supervision.              | `subprocess.c` (partial via header) |
| `cbm_subprocess_run()`                 | Run subprocess with supervision and log tailing.                     | `subprocess.c`                 |
| `cbm_project_lock_try_acquire()`      | Attempts to acquire a project lock.                                  | `tests/test_daemon_application.c` (uses it)     |

---

## CLI and Environment Interface

Workers are spawned by the supervisor using the same binary with an internal grammar: CLI arg `--index-worker` plus supplementary args:

- `--index-worker-single-thread`: limit worker to single-threaded index runs.
- `--index-worker-marker`: path to marker file for signaling.
- `--index-worker-quarantine`: path to quarantine file for failure isolates.
- `--index-worker-memory-budget-bytes`: memory budget enforcement.
- `--index-worker-build`: expected build fingerprint.

The supervisor sets these CLI args and environment variables to instruct the worker process.

Workers write a JSON string response to a file path provided in the `response_out` environment variable. The parent process reads this to produce the final MCP response.

---

## Process Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Spawned : spawn subprocess
    Spawned --> Running : child process running
    Running --> Terminal : child process exits\nAND tree quiescent
    Running --> CancelRequested : cancellation requested
    CancelRequested --> GracePeriod : graceful termination start
    GracePeriod --> ForcedKill : grace timeout expired
    GracePeriod --> Terminal : child terminated gracefully
    ForcedKill --> Terminal : forced termination completed
    Terminal --> [*]
```

- **Spawned:** subprocess creation ongoing.
- **Running:** subprocess active, log tail in progress.
- **CancelRequested:** cancellation signaled.
- **GracePeriod:** allow graceful termination.
- **ForcedKill:** forcibly kill after grace.
- **Terminal:** subprocess and descendants dead, results collected.

---

## Worker Log Structure and Quiescence

- The log file is line-oriented, newly-written lines trigger activity.
- Worker progress resets quiet-timeout to prevent false hang detection.
- The parent polls the worker log, reading up to 64 lines or 64 KB per batch.
- When no new lines appear and subprocess is dead, the system declares quiescence.
- Worker logs begin with a **control record** detailing worker version, build, PID, repo path, and arguments.
- Durable flush ensures partial or crashed workers leave identifiable logs.

---

## Summary Table: Exit Outcome Classification

| Outcome                         | Description                                                  | Interpretation                     |
|--------------------------------|--------------------------------------------------------------|-----------------------------------|
| CBM_PROC_CLEAN                 | Exited with code 0                                           | Success                          |
| CBM_PROC_EXIT_NONZERO          | Exited with nonzero code                                    | Expected failure                 |
| CBM_PROC_CRASH                 | Fatal signal / NTSTATUS fatal exception code                | Crashed unexpectedly             |
| CBM_PROC_HANG                  | No progress within quiet-timeout; killed forcibly           | Infinite hang                   |
| CBM_PROC_KILLED                | Killed by non-fault signal (e.g., SIGTERM)                  | External termination (not crash) |
| CBM_PROC_SPAWN_FAILED          | Spawn failed: no subprocess created                          | Failure to launch               |

This classification drives supervisor reporting, quarantining, and retry logic.

(Sources: `src/foundation/subprocess.c:59-84`)

---

## Integration with MCP Server and Daemon

The index supervision facility is integrated into MCP server handlers:

- The server sets the **host mark** for supervision (see `cbm_index_supervisor_mark_host()`).
- On indexing requests, if supervision is enabled and this is not already a worker, the server calls the index supervisor to spawn a worker.
- The worker runs the indexing in-process (no supervision recursion).
- On completion, the supervisor reads worker output, classifies success/failure, and reports back.
  
This ensures **robust indexing isolation** and **response reliability**.

(Sources: `src/mcp/index_supervisor.h:10-130`, `src/daemon/application.c` partial context)

---

## Summary and Concluding Remarks

- The **index supervision** subsystem is a critical robustness layer that isolates hazardous indexing tasks in worker subprocesses.
- Via precise exit classification, log tailing, and cancellation, the system recovers gracefully from crashes and hangs.
- Environment and CLI argument protocols carefully control worker invocation and memory budgets.
- Project lock management ensures exclusive indexing access and reduces concurrency risks.
- The design favors strict separation of parent supervisor and worker subprocess to avoid deadlocks and resource conflicts due to shared SQLite and mimalloc states.
- Extensive testing (including spawning, classification, and lock racing) guards these subsystems.

This architecture is fundamental to the reliability and scalability of `codebase-memory-mcp` indexing operations.

---

# Appendix: Code Entity Associations Diagram

```mermaid
graph TD
    subgraph SupervisorProcess
        IS[cbm_index_supervisor.c]
        IS_SET[cbm_index_set_worker_role()]
        IS_SPAWN[cbm_subprocess_spawn()]
        IS_LOG[cbm_index_worker_log_begin()]
        IS_BUILD[cbm_index_supervisor_capture_build_fingerprint()]
    end

    subgraph WorkerProcess
        CLI["--index-worker CLI flag"]
        LOG[Worker Log File]
        RESP[Response Output File]
        ENV["Worker-local env vars"]
        BUILD[Build Fingerprint Verification]
    end

    subgraph FoundationSubprocess
        SPAN[cbm_subprocess_run()]
        CLASS[cbm_proc_classify()]
        TAIL[cbm_tail_log()]
    end

    IS --> IS_SET
    IS --> IS_SPAWN
    IS --> IS_LOG
    IS --> IS_BUILD
    IS_SPAWN --> SPAN
    SPAN --> CLASS
    SPAN --> TAIL
    IS_SPAWN -->|launches| WorkerProcess
    WorkerProcess --> LOG
    WorkerProcess --> RESP
    WorkerProcess --> ENV
    WorkerProcess --> BUILD
```

- **SupervisorProcess (`index_supervisor.c`)** sets worker role, spawns subprocess using `subprocess` APIs, writes the startup log header, and captures executable fingerprints.
- **WorkerProcess** reads CLI flags, enforces build fingerprint checks, writes logs and final response files, and sets environment variables for configuration.
- **FoundationSubprocess (`subprocess.c`)** manages low-level spawn and supervision, including exit classification and log tailing.

Sources: `src/mcp/index_supervisor.c`, `src/foundation/subprocess.c`, `src/mcp/index_supervisor.h`

---

# References

- `src/mcp/index_supervisor.c:1-180`  
- `src/foundation/subprocess.c:1-213`  
- `src/mcp/index_supervisor.h:1-131`  
- `src/foundation/subprocess.h:1-120`  
- `tests/test_daemon_application.c:40-150`  
- `src/daemon/application.c:1-190`

---

