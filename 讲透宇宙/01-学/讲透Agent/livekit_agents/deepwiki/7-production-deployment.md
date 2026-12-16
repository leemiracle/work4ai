<!-- source: DeepWiki mcp.deepwiki.com · repo livekit/agents · page 7 Production Deployment · fetched 2026-11-13 -->

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/job.py](livekit-agents/livekit/agents/job.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/telemetry/pii.py](livekit-agents/livekit/agents/telemetry/pii.py)
- [livekit-agents/livekit/agents/telemetry/traces.py](livekit-agents/livekit/agents/telemetry/traces.py)
- [livekit-agents/livekit/agents/telemetry/utils.py](livekit-agents/livekit/agents/telemetry/utils.py)
- [livekit-agents/livekit/agents/voice/report.py](livekit-agents/livekit/agents/voice/report.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_recording.py](tests/test_recording.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)

</details>



This document provides guidance for deploying LiveKit Agents to production environments. It covers server configuration, environment setup, process management, and operational best practices. For detailed information about specific subsystems, see [Process Pool and Scaling](#7.1), [Telemetry and Observability](#7.2), and [Configuration and Environment](#7.3).

**Scope**: This page focuses on running the `AgentServer` worker process in production. For local development and testing, see [Console Mode](#6.3). For building agents themselves, see [Building Agents](#3).

## Production vs Development Modes

The framework provides two operational modes with different default configurations. These are controlled by the `dev` flag in `CliArgs` [livekit-agents/livekit/agents/cli/proto.py:20]() or passed via `WorkerOptions` to the `AgentServer` [livekit-agents/livekit/agents/worker.py:179]().

| Aspect | Development Mode | Production Mode |
|--------|-----------------|-----------------|
| Activation | `dev=True` | `dev=False` (default) |
| HTTP Port | 0 (random) | 8081 |
| Idle Processes | 0 | `min(cpu_count, 4)` |
| Load Threshold | Disabled (`math.inf`) | 0.7 |
| Log Level | `DEBUG` | `INFO` |

**Development mode** is designed for rapid iteration with hot reloading via `WatchClient` [livekit-agents/livekit/agents/cli/watcher.py:27-42]() and console integration. **Production mode** optimizes for reliability and performance with process pooling and load management.

The `ServerEnvOption` class automatically selects appropriate defaults based on the mode [livekit-agents/livekit/agents/worker.py:136-146]():

```python
@dataclass(frozen=True)
class ServerEnvOption(Generic[T]):
    dev_default: T
    prod_default: T

    @staticmethod
    def getvalue(opt: T | ServerEnvOption[T], devmode: bool) -> T:
        if isinstance(opt, ServerEnvOption):
            return opt.dev_default if devmode else opt.prod_default
        return opt
```

**Sources**: [livekit-agents/livekit/agents/worker.py:136-146](), [livekit-agents/livekit/agents/worker.py:148-150](), [livekit-agents/livekit/agents/worker.py:207-209](), [livekit-agents/livekit/agents/cli/proto.py:20]()

## Server Configuration

### ServerOptions and WorkerOptions

Server behavior is controlled through `ServerOptions` (aliased as `WorkerOptions`), which is passed to the `AgentServer` constructor [livekit-agents/livekit/agents/worker.py:179-244]().

#### Core Configuration Architecture

The following diagram illustrates how configuration sources are unified into the `AgentServer` runtime.

```mermaid
graph TD
    subgraph "Configuration_Sources"
        EnvVars["Environment Variables<br/>LIVEKIT_URL<br/>LIVEKIT_API_KEY<br/>LIVEKIT_API_SECRET"]
        SOpts["ServerOptions<br/>livekit.agents.worker.ServerOptions"]
        CLI["CliArgs<br/>livekit.agents.cli.proto.CliArgs"]
    end
    
    subgraph "AgentServer_Initialization"
        Constructor["AgentServer.__init__"]
        Validate["_validate_and_normalize_log_level"]
    end
    
    subgraph "Runtime_Entities"
        ProcPool["ProcPool<br/>livekit.agents.ipc.proc_pool.ProcPool"]
        LoadCalc["_DefaultLoadCalc<br/>livekit.agents.worker._DefaultLoadCalc"]
        Permissions["WorkerPermissions<br/>livekit.agents.worker.WorkerPermissions"]
    end
    
    EnvVars --> Constructor
    SOpts --> Constructor
    CLI --> Constructor
    
    Constructor --> Validate
    Constructor --> ProcPool
    Constructor --> LoadCalc
    Constructor --> Permissions
```

**Sources**: [livekit-agents/livekit/agents/worker.py:179-244](), [livekit-agents/livekit/agents/cli/proto.py:12-23]()

#### Key Configuration Options

| Option | Type | Default (Prod) | Description |
|--------|------|----------------|-------------|
| `entrypoint_fnc` | Callable | Required | Main job handler function |
| `request_fnc` | Callable | `_default_request_fnc` | Job acceptance logic |
| `prewarm_fnc` | Callable | `_default_setup_fnc` | Process initialization |
| `load_fnc` | Callable | `_DefaultLoadCalc.get_load` | Load calculation function |
| `job_executor_type` | JobExecutorType | `PROCESS`* | Process or thread-based execution |
| `num_idle_processes` | int | `min(cpu_count, 4)` | Pre-warmed process pool size |
| `load_threshold` | float | 0.7 | Max load before unavailable |
| `job_memory_warn_mb` | float | 1000 | Memory warning threshold |
| `job_memory_limit_mb` | float | 0 (disabled) | Hard memory limit |
| `drain_timeout` | int | 3600 | Graceful shutdown timeout (seconds) |

\* On Windows, defaults to `THREAD` due to platform limitations [livekit-agents/livekit/agents/worker.py:126-130]().

**Sources**: [livekit-agents/livekit/agents/worker.py:126-130](), [livekit-agents/livekit/agents/worker.py:179-211](), [livekit-agents/livekit/agents/worker.py:64]()

### Memory Management

Memory limits protect the host system from runaway agent processes. `ServerOptions` provides two thresholds:
- `job_memory_warn_mb`: Logs a warning when usage exceeds this limit in MB [livekit-agents/livekit/agents/worker.py:198-199]().
- `job_memory_limit_mb`: Terminates the job process if usage exceeds this limit in MB [livekit-agents/livekit/agents/worker.py:200-203]().

**Sources**: [livekit-agents/livekit/agents/worker.py:198-203]()

### Load Threshold

The `load_threshold` determines when the worker stops accepting new jobs [livekit-agents/livekit/agents/worker.py:192-196](). Default load calculation uses a moving average of CPU percentage via `_DefaultLoadCalc`, which samples CPU usage every 0.5 seconds [livekit-agents/livekit/agents/worker.py:83-113]().

**Sources**: [livekit-agents/livekit/agents/worker.py:83-113](), [livekit-agents/livekit/agents/worker.py:192-196]()

## Environment Variables

The worker detects and uses standard LiveKit environment variables. These are also used to configure observability endpoints for `JobContext` [livekit-agents/livekit/agents/job.py:60-68]().

| Variable | Purpose |
|----------|---------|
| `LIVEKIT_URL` | WebSocket URL to LiveKit server |
| `LIVEKIT_API_KEY` | API authentication key |
| `LIVEKIT_API_SECRET` | API authentication secret |
| `LIVEKIT_OBSERVABILITY_URL` | Endpoint for telemetry and logs |
| `LIVEKIT_REGION_NAME` | Injected in LiveKit Cloud for logging [livekit-agents/livekit/agents/log.py:32]() |

**Sources**: [livekit-agents/livekit/agents/job.py:60-68](), [livekit-agents/livekit/agents/log.py:29-32]()

## Running the Worker

### Basic Startup

A production worker is typically initialized by creating an `AgentServer` and providing an entrypoint [livekit-agents/livekit/agents/worker.py:180]().

```python
from livekit.agents import AgentServer, JobContext, WorkerOptions

async def entrypoint(ctx: JobContext):
    await ctx.connect()
    # Agent logic...

server = AgentServer(WorkerOptions(entrypoint_fnc=entrypoint))
```

**Sources**: [livekit-agents/livekit/agents/worker.py:179-181]()

### Worker Lifecycle

The following diagram maps the logical worker lifecycle to specific code entities responsible for job execution and process isolation.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Server as "AgentServer"
    participant Pool as "ProcPool"
    participant JobExec as "ProcJobExecutor (IPC)"
    participant LK as "LiveKit Server"
    
    App->>Server: "run(devmode=False)"
    Server->>Server: "Validate configuration"
    
    Server->>Pool: "start()"
    Pool->>Pool: "Pre-warm num_idle_processes"
    
    Server->>LK: "Register worker (WebSocket)"
    LK-->>Server: "WorkerID assigned"
    
    loop Every 2.5s (UPDATE_STATUS_INTERVAL)
        Server->>LK: "UpdateWorkerStatus (Load/Status)"
    end
    
    Note over Server: "Worker available for jobs"
    
    LK->>Server: "JobAssignment"
    Server->>Pool: "launch_job(RunningJobInfo)"
    Pool->>JobExec: "launch_job(info)"
    JobExec-->>Server: "Job running in isolated process"
```

**Sources**: [livekit-agents/livekit/agents/worker.py:60-63](), [livekit-agents/livekit/agents/worker.py:207-209]()

### Signal Handling

The worker handles graceful shutdown on standard termination signals `SIGINT` and `SIGTERM` [livekit-agents/livekit/agents/cli/cli.py:23-26](). It enters a "draining" state where it stops accepting new jobs and waits up to `drain_timeout` for active jobs to complete [livekit-agents/livekit/agents/worker.py:205-206](). The `_EXIT_ESCALATION_TIMEOUT` [livekit-agents/livekit/agents/cli/cli.py:33]() defines how long the event loop can be blocked before a watchdog preempts it with a `_ExitCli` [livekit-agents/livekit/agents/cli/cli.py:36]() exception, ensuring timely shutdown even if synchronous code blocks the loop.

**Sources**: [livekit-agents/livekit/agents/cli/cli.py:23-26](), [livekit-agents/livekit/agents/worker.py:205-206](), [livekit-agents/livekit/agents/cli/cli.py:33](), [livekit-agents/livekit/agents/cli/cli.py:36]()

## Monitoring and Telemetry

LiveKit Agents includes built-in support for OpenTelemetry and structured logging.

- **Metrics**: Detailed metrics for AI providers and job lifecycle are collected via OpenTelemetry integration [livekit-agents/livekit/agents/telemetry/traces.py:18-45]().
- **Logging**: The `JsonFormatter` provides machine-readable logs in production [livekit-agents/livekit/agents/cli/log.py:92-147](). Log levels for noisy third-party libraries (e.g., `openai`, `anthropic`, `httpx`) are silenced by default [livekit-agents/livekit/agents/cli/log.py:17-30]().
- **Cloud Integration**: Telemetry and session reports can be uploaded to LiveKit Cloud for enhanced observability [livekit-agents/livekit/agents/telemetry/traces.py:128-169](), [livekit-agents/livekit/agents/job.py:41](). The `_upload_session_report` function [livekit-agents/livekit/agents/telemetry/traces.py:18-19]() handles the actual upload, using `api.AccessToken` [livekit-agents/livekit/agents/telemetry/traces.py:165]() for authentication and `aiohttp.ClientSession` [livekit-agents/livekit/agents/telemetry/traces.py:19]() for HTTP requests. PII redaction is handled by `telemetry.pii` [livekit-agents/livekit/agents/telemetry/pii.py]() based on attribute naming conventions [livekit-agents/livekit/agents/telemetry/trace_types.py:1-8]().

**Sources**: [livekit-agents/livekit/agents/telemetry/traces.py:18-45](), [livekit-agents/livekit/agents/cli/log.py:92-147](), [livekit-agents/livekit/agents/cli/log.py:17-30](), [livekit-agents/livekit/agents/telemetry/traces.py:128-169](), [livekit-agents/livekit/agents/job.py:41](), [livekit-agents/livekit/agents/telemetry/traces.py:18-19](), [livekit-agents/livekit/agents/telemetry/traces.py:165](), [livekit-agents/livekit/agents/telemetry/traces.py:19](), [livekit-agents/livekit/agents/telemetry/pii.py](), [livekit-agents/livekit/agents/telemetry/trace_types.py:1-8]()

## Production Best Practices

1.  **Use Process Isolation**: Always use `JobExecutorType.PROCESS` (default on Linux) to ensure agent sessions are isolated from each other [livekit-agents/livekit/agents/worker.py:126-130]().
2.  **Configure Idle Processes**: Set `num_idle_processes` to a value that matches your expected burst traffic to eliminate process startup latency [livekit-agents/livekit/agents/worker.py:207-209]().
3.  **Monitor CPU Load**: The framework's load-balancing relies on accurate CPU reporting via `_DefaultLoadCalc` [livekit-agents/livekit/agents/worker.py:83-113]().
4.  **Structured Logging**: Enable JSON logging in production via `setup_logging` to integrate with external monitoring stacks [livekit-agents/livekit/agents/cli/log.py:205-207]().
5.  **Set Memory Limits**: Always set `job_memory_limit_mb` to prevent a single leaking agent from causing an Out-Of-Memory event on the host [livekit-agents/livekit/agents/worker.py:200-203]().

---

For detailed information about specific production deployment aspects:
- **Process management and scaling**: See [Process Pool and Scaling](#7.1)
- **Monitoring and metrics**: See [Telemetry and Observability](#7.2)
- **Configuration reference**: See [Configuration and Environment](#7.3)

---

