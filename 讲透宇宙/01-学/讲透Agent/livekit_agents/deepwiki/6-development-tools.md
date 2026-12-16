<!-- source: DeepWiki mcp.deepwiki.com · repo livekit/agents · page 6 Development Tools · fetched 2026-11-13 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/__main__.py](livekit-agents/livekit/agents/__main__.py)
- [livekit-agents/livekit/agents/cli/_legacy.py](livekit-agents/livekit/agents/cli/_legacy.py)
- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/log.py](livekit-agents/livekit/agents/cli/log.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/log.py](livekit-agents/livekit/agents/log.py)
- [livekit-agents/livekit/agents/simulation.py](livekit-agents/livekit/agents/simulation.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/test_cli_console_output.py](tests/test_cli_console_output.py)
- [tests/test_cli_exit.py](tests/test_cli_exit.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)

</details>



The LiveKit Agents framework provides a comprehensive suite of development tools to facilitate agent creation, testing, and debugging. This page covers the CLI interface, hot-reload system, console mode for local testing, and Jupyter notebook integration. For production deployment configuration, see [Production Deployment](#7).

---

## CLI Architecture

The framework provides the `lk-agents` command-line tool (accessible via `python -m livekit.agents`) as the primary interface for running agents [livekit-agents/livekit/agents/__main__.py:98-101](). The CLI supports multiple execution modes optimized for different development and deployment scenarios.

### Entry Point and Command Structure

The CLI implementation resides in [livekit-agents/livekit/agents/cli/cli.py](). The `run_app` function serves as the high-level entry point for starting an `AgentServer` with specific configurations [livekit-agents/livekit/agents/cli/cli.py:230-244](). In a typical project, this is triggered via the start command defined in the main dispatcher [livekit-agents/livekit/agents/__main__.py:64-79]().

**CLI Execution Flow to Code Entities**
```mermaid
graph TB
    subgraph "CLI_Entry_Point"
        "python-m-livekit.agents"["python -m livekit.agents"] --> "main-fnc"["main() [__main__.py]"]
        "main-fnc" --> "dispatch-fnc"["_dispatch() [__main__.py]"]
    end
    
    subgraph "Execution_Modes"
        "dispatch-fnc" --> "cmd-start"["start command"]
        "dispatch-fnc" --> "cmd-console"["console command"]
        "main-fnc" --> "cmd-download"["download-files command"]
    end
    
    subgraph "Supporting_Systems"
        "cmd-start" --> "run-worker-fnc"["_run_worker() [cli.py]"]
        "run-worker-fnc" --> "AgentServer-class"["AgentServer [worker.py]"]
        "run-worker-fnc" -.-> "WatchClient-class"["WatchClient [watcher.py]"]
        "cmd-console" --> "run-tcp-console-fnc"["_run_tcp_console() [cli.py]"]
    end
```
Sources: [livekit-agents/livekit/agents/__main__.py:58-80](), [livekit-agents/livekit/agents/__main__.py:97-136](), [livekit-agents/livekit/agents/cli/cli.py:196-224]()

### CLI Flags and Configuration

The CLI accepts several key flags that control execution behavior, mapped to the `CliArgs` dataclass [livekit-agents/livekit/agents/cli/proto.py:12-23]().

| Flag | Purpose | Impact |
|------|---------|--------|
| `--dev` | Enable development mode | Sets `dev=True`, impacting `ServerEnvOption` values like `load_threshold` [livekit-agents/livekit/agents/worker.py:148]() |
| `--cli-addr` | Enable hot reload | Connects to the driving `lk` CLI's dev channel via `WatchClient` [livekit-agents/livekit/agents/cli/watcher.py:27-42]() |
| `--simulation` | Simulation mode | Disables worker load limits for performance testing [livekit-agents/livekit/agents/cli/proto.py:21-23]() |
| `--log-format` | Log appearance | Choices include `json` or `colored` [livekit-agents/livekit/agents/__main__.py:111]() |

For details on CLI flags and their behaviors, see [CLI Modes](#6.1).

Sources: [livekit-agents/livekit/agents/cli/proto.py:12-23](), [livekit-agents/livekit/agents/__main__.py:108-123](), [livekit-agents/livekit/agents/worker.py:142-148]()

---

## Live Reloading System

The hot-reload system enables iterative development by automatically reloading the agent when source code changes are detected, while gracefully migrating active jobs to the new process.

### WatchClient and Job Restoration

The `WatchClient` connects to a reload server (typically managed by the LiveKit CLI) over TCP using `agent_dev` protobuf messages [livekit-agents/livekit/agents/cli/watcher.py:27-42]().

**Hot Reload and Job Migration**
```mermaid
graph TB
    subgraph "Reload_Protocol"
        "WatchClient-inst"["WatchClient [watcher.py]"] -- "1. Request Jobs" --> "GetRunningAgentJobsRequest-pb"["GetRunningAgentJobsRequest"]
        "GetRunningAgentJobsRequest-pb" -- "2. Serialize" --> "AgentDevMessage-pb"["agent_dev.AgentDevMessage"]
    end
    
    subgraph "State_Restoration"
        "AgentDevMessage-pb" -- "3. Restore State" --> "reload-jobs-fnc"["_reload_jobs()"]
        "reload-jobs-fnc" --> "AgentServer-inst"["AgentServer [worker.py]"]
        "AgentServer-inst" -- "4. Track Active" --> "active-jobs-prop"["active_jobs property"]
    end
```
Sources: [livekit-agents/livekit/agents/cli/watcher.py:27-100](), [livekit-agents/livekit/agents/cli/proto.py:26-51]()

### Job Migration Protocol

When a change is detected, the `WatchClient` coordinates with the `AgentServer` to preserve state:
1. **Startup Connection**: On startup, `WatchClient` sends `ServerInfo` to the CLI to identify the agent [livekit-agents/livekit/agents/cli/watcher.py:51-58]().
2. **State Restoration**: The client sends a `GetRunningAgentJobsRequest`. If jobs are returned, the worker calls `AgentServer._reload_jobs` to resume them [livekit-agents/livekit/agents/cli/watcher.py:60-75]().
3. **Active Monitoring**: While running, the client listens for requests and reports the current `active_jobs` back to the CLI so they can be preserved across the next restart [livekit-agents/livekit/agents/cli/watcher.py:77-95]().

For details on the hot-reload mechanism and graceful migration, see [Live Reloading and WatchServer](#6.2).

Sources: [livekit-agents/livekit/agents/cli/watcher.py:45-97](), [livekit-agents/livekit/agents/cli/proto.py:39-51]()

---

## Console Mode

Console mode provides a local development environment using the terminal for interaction, connecting to the Go CLI's TCP server for audio and text transport.

### AgentsConsole Components

The `AgentsConsole` coordinates console I/O, providing specialized components that bridge to a `TcpSessionTransport` [livekit-agents/livekit/agents/cli/cli.py:36-63]():
- **ConsoleAudioInput**: An `io.AudioInput` implementation that receives audio data from the console transport [livekit-agents/livekit/agents/cli/_legacy.py:123-140]().
- **ConsoleAudioOutput**: An `io.AudioOutput` implementation that sends agent audio output back to the console transport [livekit-agents/livekit/agents/cli/_legacy.py:146-203]().
- **TranscriptSynchronizer**: Aligns agent text output with the audio stream for the console display [livekit-agents/livekit/agents/cli/cli.py:98-101]().

For details on local development using `AgentsConsole` and sounddevice integration, see [Console Mode](#6.3).

Sources: [livekit-agents/livekit/agents/cli/cli.py:36-100](), [livekit-agents/livekit/agents/cli/cli.py:196-224](), [livekit-agents/livekit/agents/cli/_legacy.py:123-140](), [livekit-agents/livekit/agents/cli/_legacy.py:146-203]()

---

## Jupyter Integration

The framework provides utilities for running agents in Jupyter notebooks, enabling interactive development and experimentation.

### Notebook Execution

The integration in [livekit-agents/livekit/agents/jupyter.py]() allows executing an agent entrypoint directly within a cell. It handles:
- **Token Generation**: Automatically creates `user_token` and `agent_token` using provided API credentials or a `jupyter_url` for simplified auth [livekit-agents/livekit/agents/jupyter.py:50-106]().
- **Job Simulation**: Bypasses standard orchestration by calling `server.simulate_job` to start a local agent instance in the notebook process [livekit-agents/livekit/agents/jupyter.py:116-128]().
- **Visual Feedback**: Uses `display_room` from `livekit.rtc.jupyter` to render the LiveKit room interface within the notebook cell [livekit-agents/livekit/agents/jupyter.py:108]().

For details on running agents in notebooks and room display utilities, see [Jupyter Integration](#6.4).

Sources: [livekit-agents/livekit/agents/jupyter.py:1-131]()

---

## Logging and Observability

### Contextual Logging

The `AgentServer` ensures that logs from worker processes are correctly routed. The framework uses a `setup_logging` utility to configure handlers based on whether the agent is in `devmode` [livekit-agents/livekit/agents/cli/log.py:204-228]().

### JSON and Colored Formatters

- **JsonFormatter**: Serializes log records to JSON for production ingestion, including exception tracebacks [livekit-agents/livekit/agents/cli/log.py:91-147]().
- **ColoredFormatter**: Provides ANSI-colored output for terminal readability during development [livekit-agents/livekit/agents/cli/log.py:149-203]().

### Telemetry and Tracing
The framework integrates with OpenTelemetry to provide deep observability. It silences noisy loggers (e.g., `openai`, `anthropic`, `watchfiles`, `mcp.client`) by default to ensure focus on relevant agent activity [livekit-agents/livekit/agents/cli/log.py:16-37]().

Sources: [livekit-agents/livekit/agents/cli/log.py:91-228](), [livekit-agents/livekit/agents/worker.py:152-174]()

---

