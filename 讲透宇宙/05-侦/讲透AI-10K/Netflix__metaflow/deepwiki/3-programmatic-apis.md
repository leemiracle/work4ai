<!-- source: DeepWiki mcp.deepwiki.com · repo Netflix/metaflow · page 3 Programmatic APIs · fetched 2026-11-19 -->

# Programmatic APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/plugins/argo/argo_workflows_deployer.py](metaflow/plugins/argo/argo_workflows_deployer.py)
- [metaflow/plugins/argo/argo_workflows_deployer_objects.py](metaflow/plugins/argo/argo_workflows_deployer_objects.py)
- [metaflow/plugins/aws/step_functions/step_functions_deployer.py](metaflow/plugins/aws/step_functions/step_functions_deployer.py)
- [metaflow/plugins/aws/step_functions/step_functions_deployer_objects.py](metaflow/plugins/aws/step_functions/step_functions_deployer_objects.py)
- [metaflow/runner/deployer.py](metaflow/runner/deployer.py)
- [metaflow/runner/deployer_impl.py](metaflow/runner/deployer_impl.py)
- [metaflow/runner/metaflow_runner.py](metaflow/runner/metaflow_runner.py)
- [metaflow/runner/nbdeploy.py](metaflow/runner/nbdeploy.py)
- [metaflow/runner/nbrun.py](metaflow/runner/nbrun.py)
- [metaflow/runner/subprocess_manager.py](metaflow/runner/subprocess_manager.py)
- [metaflow/runner/utils.py](metaflow/runner/utils.py)

</details>



This page covers the Python APIs for programmatically running and deploying Metaflow flows without invoking the CLI directly. There are two top-level APIs:

- **Runner API** — runs a flow locally or resumes a previous run, returning live handles to the executing process. Detailed documentation is in [Runner API](#3.1).
- **Deployer API** — deploys a flow to a production orchestrator (Argo Workflows, AWS Step Functions) and manages the lifecycle of deployed workflows. Detailed documentation is in [Deployer API](#3.2).

Both APIs wrap CLI subcommands in Python objects and use subprocess management to execute flow files out-of-process. For documentation on the CLI commands they wrap, see [CLI and Flow Execution](#2.1). For the client-side objects (`Run`, `Task`) returned by these APIs, see [Client API](#2.4).

---

## Architecture Overview

Both APIs follow the same structural pattern: a front-end Python class translates Python method calls into CLI command strings, launches them as subprocesses via a shared subprocess manager, and uses a FIFO (named pipe) to receive run identity metadata back from the child process.

**Figure: Programmatic API — component relationships**

```mermaid
graph TD
    subgraph "Runner API"
        Runner["Runner\nmetaflow_runner.py"]
        NBRunner["NBRunner\nnbrun.py"]
        ExecRun["ExecutingRun\nmetaflow_runner.py"]
        ExecTask["ExecutingTask\nmetaflow_runner.py"]
        ExecProc["ExecutingProcess\nmetaflow_runner.py"]
    end

    subgraph "Deployer API"
        Deployer["Deployer\ndeployer.py"]
        NBDeployer["NBDeployer\nnbdeploy.py"]
        DeployerImpl["DeployerImpl\ndeployer_impl.py"]
        DeployedFlow["DeployedFlow\ndeployer.py"]
        TriggeredRun["TriggeredRun\ndeployer.py"]
    end

    subgraph "Subprocess Layer"
        SPM["SubprocessManager\nsubprocess_manager.py"]
        CM["CommandManager\nsubprocess_manager.py"]
        FIFO["temporary_fifo\nutils.py"]
    end

    subgraph "CLI Layer"
        MetaflowAPI["MetaflowAPI\nclick_api.py"]
        CLIStart["start\ncli.py"]
    end

    Runner -->|"uses"| SPM
    Runner -->|"builds commands via"| MetaflowAPI
    Runner -->|"returns"| ExecRun
    Runner -->|"returns"| ExecTask
    ExecRun -->|"inherits"| ExecProc
    ExecTask -->|"inherits"| ExecProc
    ExecProc -->|"holds"| CM
    NBRunner -->|"wraps"| Runner

    Deployer -->|"returns"| DeployerImpl
    DeployerImpl -->|"uses"| SPM
    DeployerImpl -->|"builds commands via"| MetaflowAPI
    DeployerImpl -->|"returns"| DeployedFlow
    DeployedFlow -->|"trigger returns"| TriggeredRun
    NBDeployer -->|"wraps"| Deployer

    SPM -->|"manages"| CM
    CM -->|"subprocess.Popen or asyncio"| subprocess
    Runner -->|"reads pathspec via"| FIFO
    DeployerImpl -->|"reads deploy info via"| FIFO

    MetaflowAPI -->|"reflects"| CLIStart
```

Sources: [metaflow/runner/metaflow_runner.py:1-715](), [metaflow/runner/deployer.py:1-471](), [metaflow/runner/deployer_impl.py:1-202](), [metaflow/runner/subprocess_manager.py:73-231](), [metaflow/runner/nbrun.py:1-226](), [metaflow/runner/nbdeploy.py:1-133]()

---

## Runner API

The `Runner` class ([metaflow/runner/metaflow_runner.py:305-714]()) provides a Python interface for launching a flow run. It supports synchronous blocking calls, asynchronous non-blocking calls, and resuming prior runs.

**Key classes:**

| Class | File | Role |
|---|---|---|
| `Runner` | `metaflow_runner.py` | Entry point; builds CLI commands, manages subprocesses |
| `RunnerMeta` | `metaflow_runner.py` | Metaclass; injects plugin subcommands as methods |
| `ExecutingProcess` | `metaflow_runner.py` | Base for run/task handles; exposes stdout, stderr, status |
| `ExecutingRun` | `metaflow_runner.py` | Holds a `metaflow.Run` reference and a `CommandManager` |
| `ExecutingTask` | `metaflow_runner.py` | Holds a `metaflow.Task` reference and a `CommandManager` |
| `NBRunner` | `nbrun.py` | Notebook-friendly wrapper; writes cell content to a temp file |

**How a run is launched:**

1. `Runner.__init__` resolves the flow file path and builds a `MetaflowAPI` instance from the CLI.
2. `Runner.run()` (or `async_run()`) calls `self.api(...).run(runner_attribute_file=<fifo_path>, ...)` to produce a CLI argument list.
3. The argument list is passed to `SubprocessManager.run_command()`, which starts `python <flow_file>.py run ...` as a subprocess.
4. The child process writes a JSON payload (flow name, run ID, metadata) to the FIFO at `<fifo_path>`.
5. `handle_timeout` / `async_handle_timeout` ([metaflow/runner/utils.py:218-289]()) reads the FIFO and parses the payload.
6. A `metaflow.Run` object is constructed from the pathspec and wrapped in an `ExecutingRun`.

**Figure: Runner execution sequence**

```mermaid
sequenceDiagram
    participant User
    participant Runner
    participant MetaflowAPI
    participant SubprocessManager
    participant ChildProcess
    participant FIFO

    User->>Runner: "run(**kwargs)"
    Runner->>MetaflowAPI: "api(**top_level_kwargs).run(runner_attribute_file=fifo, **kwargs)"
    MetaflowAPI-->>Runner: "CLI arg list"
    Runner->>SubprocessManager: "run_command([sys.executable, *command])"
    SubprocessManager->>ChildProcess: "Popen(...)"
    ChildProcess->>FIFO: "write JSON {flow_name, run_id, metadata}"
    Runner->>FIFO: "read_from_fifo_when_ready()"
    FIFO-->>Runner: "JSON content"
    Runner->>Runner: "Run(pathspec)"
    Runner-->>User: "ExecutingRun(runner, command_obj, run_obj)"
```

Sources: [metaflow/runner/metaflow_runner.py:438-473](), [metaflow/runner/utils.py:218-253](), [metaflow/runner/subprocess_manager.py:121-172]()

**Methods on `Runner`:**

| Method | Blocking | Returns |
|---|---|---|
| `run(**kwargs)` | Yes | `ExecutingRun` |
| `resume(**kwargs)` | Yes | `ExecutingRun` |
| `spin(pathspec, **kwargs)` | Yes | `ExecutingTask` |
| `async_run(**kwargs)` | No (async) | `ExecutingRun` |
| `async_resume(**kwargs)` | No (async) | `ExecutingRun` |
| `async_spin(pathspec, **kwargs)` | No (async) | `ExecutingTask` |

**`ExecutingProcess` properties** (accessible on both `ExecutingRun` and `ExecutingTask`):

| Property / Method | Description |
|---|---|
| `status` | `"running"`, `"successful"`, `"failed"`, or `"timeout"` |
| `returncode` | Raw subprocess return code, or `None` if still running |
| `stdout` | Full captured stdout as string |
| `stderr` | Full captured stderr as string |
| `wait(timeout, stream)` | Async; waits for completion, optionally streams output |
| `stream_log(stream, position)` | Async generator yielding `(position, line)` tuples |

See [Runner API](#3.1) for full details.

---

## Deployer API

The `Deployer` class ([metaflow/runner/deployer.py:99-147]()) is the entry point for deploying flows to production orchestrators. It uses the same subprocess and FIFO mechanism as `Runner`, but targets orchestrator-specific CLI groups instead of `run`.

**Key classes:**

| Class | File | Role |
|---|---|---|
| `Deployer` | `deployer.py` | Entry point; one method per registered orchestrator |
| `DeployerMeta` | `deployer.py` | Metaclass; injects orchestrator methods from `DEPLOYER_IMPL_PROVIDERS` |
| `DeployerImpl` | `deployer_impl.py` | Base class for orchestrator-specific deployment backends |
| `DeployedFlow` | `deployer.py` | Represents a deployed workflow template or state machine |
| `DeployedFlowMeta` | `deployer.py` | Metaclass; injects `from_deployment`, `list_deployed_flows`, `get_triggered_run` |
| `TriggeredRun` | `deployer.py` | Represents a triggered run on the orchestrator; holds a pathspec |
| `NBDeployer` | `nbdeploy.py` | Notebook wrapper; extracts cell content and forwards to `Deployer` |

**Orchestrator-specific implementations:**

| Class | File | `TYPE` |
|---|---|---|
| `ArgoWorkflowsDeployer` | `argo_workflows_deployer.py` | `"argo-workflows"` |
| `ArgoWorkflowsDeployedFlow` | `argo_workflows_deployer_objects.py` | `"argo-workflows"` |
| `ArgoWorkflowsTriggeredRun` | `argo_workflows_deployer_objects.py` | — |
| `StepFunctionsDeployer` | `step_functions_deployer.py` | `"step-functions"` |
| `StepFunctionsDeployedFlow` | `step_functions_deployer_objects.py` | `"step-functions"` |
| `StepFunctionsTriggeredRun` | `step_functions_deployer_objects.py` | — |

**Figure: Deployer class hierarchy and data flow**

```mermaid
graph LR
    subgraph "User-facing"
        Deployer["Deployer\ndeployer.py"]
        DeployedFlow["DeployedFlow\ndeployer.py"]
        TriggeredRun["TriggeredRun\ndeployer.py"]
    end

    subgraph "Argo Workflows"
        ArgoDeployer["ArgoWorkflowsDeployer\nargo_workflows_deployer.py"]
        ArgoDeployedFlow["ArgoWorkflowsDeployedFlow\nargo_workflows_deployer_objects.py"]
        ArgoTriggeredRun["ArgoWorkflowsTriggeredRun\nargo_workflows_deployer_objects.py"]
    end

    subgraph "AWS Step Functions"
        SFNDeployer["StepFunctionsDeployer\nstep_functions_deployer.py"]
        SFNDeployedFlow["StepFunctionsDeployedFlow\nstep_functions_deployer_objects.py"]
        SFNTriggeredRun["StepFunctionsTriggeredRun\nstep_functions_deployer_objects.py"]
    end

    subgraph "Base"
        DeployerImpl["DeployerImpl\ndeployer_impl.py"]
    end

    Deployer -->|"argo_workflows()"| ArgoDeployer
    Deployer -->|"step_functions()"| SFNDeployer

    ArgoDeployer -->|"inherits"| DeployerImpl
    SFNDeployer -->|"inherits"| DeployerImpl

    ArgoDeployer -->|"create() returns"| ArgoDeployedFlow
    SFNDeployer -->|"create() returns"| SFNDeployedFlow

    ArgoDeployedFlow -->|"inherits"| DeployedFlow
    SFNDeployedFlow -->|"inherits"| DeployedFlow

    ArgoDeployedFlow -->|"trigger() returns"| ArgoTriggeredRun
    SFNDeployedFlow -->|"trigger() returns"| SFNTriggeredRun

    ArgoTriggeredRun -->|"inherits"| TriggeredRun
    SFNTriggeredRun -->|"inherits"| TriggeredRun
```

Sources: [metaflow/runner/deployer.py:66-97](), [metaflow/runner/deployer_impl.py:22-202](), [metaflow/plugins/argo/argo_workflows_deployer.py:1-106](), [metaflow/plugins/argo/argo_workflows_deployer_objects.py:1-454](), [metaflow/plugins/aws/step_functions/step_functions_deployer.py:1-97](), [metaflow/plugins/aws/step_functions/step_functions_deployer_objects.py:1-265]()

**Typical deployer workflow:**

```
Deployer("flow.py")
  .argo_workflows(name="my-flow")    # returns ArgoWorkflowsDeployer (DeployerImpl)
  .create()                          # deploys; returns ArgoWorkflowsDeployedFlow
  .trigger(alpha=5)                  # triggers a run; returns ArgoWorkflowsTriggeredRun
```

`DeployedFlow` also exposes class methods for looking up existing deployments without going through `Deployer.create()`:
- `DeployedFlow.from_deployment(identifier, impl="argo_workflows")` — reconstructs a `DeployedFlow` from an existing deployment identifier.
- `DeployedFlow.list_deployed_flows(flow_name, impl="argo_workflows")` — iterates over all deployed flows.
- `DeployedFlow.get_triggered_run(identifier, run_id, impl="argo_workflows")` — reconstructs a `TriggeredRun` from a prior run ID.

See [Deployer API](#3.2) for full details.

---

## Shared Infrastructure

### SubprocessManager and CommandManager

Both APIs rely on the subprocess layer in [metaflow/runner/subprocess_manager.py]().

| Class | Role |
|---|---|
| `SubprocessManager` | Owns a dict of `{pid: CommandManager}`; handles SIGINT cleanup |
| `CommandManager` | Manages a single subprocess; captures stdout/stderr to temp log files; supports sync wait, async wait, log streaming |

`CommandManager.run()` launches a synchronous subprocess via `subprocess.Popen`. `CommandManager.async_run()` uses `asyncio.create_subprocess_exec`. Both methods write stdout and stderr to temporary log files in a `tempfile.mkdtemp()` directory and expose them via `self.log_files`.

### FIFO-Based IPC

The runner/deployer does not poll for run IDs. Instead, it creates a named pipe (FIFO) before launching the subprocess ([metaflow/runner/utils.py:54-74]()). The child process writes a JSON payload to this path as part of its startup. The parent reads it with `read_from_fifo_when_ready()` ([metaflow/runner/utils.py:77-163]()), which:
- Polls the FIFO using `select.poll()` in non-blocking mode.
- Switches to blocking mode once data arrives to drain all bytes.
- Raises `CalledProcessError` if the child exits without writing anything.
- Raises `TimeoutError` if no data arrives within `file_read_timeout` seconds.

---

## Notebook Support

Two classes adapt the Runner and Deployer APIs for Jupyter notebook environments:

**`NBRunner`** ([metaflow/runner/nbrun.py:15-226]()):
- Reads the currently executing notebook cell via `IPython.get_ipython().history_manager`.
- Extracts the `FlowSpec` class definition using `format_flowfile()` ([metaflow/runner/utils.py:24-42]()).
- Writes it to a `NamedTemporaryFile` and creates a `Runner` pointed at that file.
- Provides `nbrun()` / `nbresume()` convenience methods that call `cleanup()` automatically after blocking execution.
- Clears `JPY_PARENT_PID` to prevent the Jupyter server from interfering with the subprocess.

**`NBDeployer`** ([metaflow/runner/nbdeploy.py:15-133]()):
- Same cell-extraction pattern as `NBRunner`.
- Wraps a `Deployer` instance and forwards attribute access via `__getattr__`.
- `cleanup()` removes the temporary flow file.

---

## Method Injection via Metaclasses

Both `Runner` and `Deployer` use metaclasses to attach methods at class creation time rather than defining them statically, so that plugins can extend the available commands without modifying core files.

| Metaclass | Injects into | Source of methods |
|---|---|---|
| `RunnerMeta` | `Runner` | `get_runner_cli()` from `metaflow.plugins` |
| `DeployerMeta` | `Deployer` | `DEPLOYER_IMPL_PROVIDERS` from `metaflow.plugins` |
| `DeployedFlowMeta` | `DeployedFlow` | `DEPLOYER_IMPL_PROVIDERS`; adds `from_<impl>`, `list_<impl>`, `get_triggered_<impl>_run` |

[metaflow/runner/metaflow_runner.py:271-302](), [metaflow/runner/deployer.py:66-97](), [metaflow/runner/deployer.py:219-452]()

---

