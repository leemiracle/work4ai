<!-- source: DeepWiki mcp.deepwiki.com · repo Netflix/metaflow · page 2 Core Execution Engine · fetched 2026-11-19 -->

# Core Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/cli.py](metaflow/cli.py)
- [metaflow/decorators.py](metaflow/decorators.py)
- [metaflow/flowspec.py](metaflow/flowspec.py)
- [metaflow/runtime.py](metaflow/runtime.py)
- [metaflow/task.py](metaflow/task.py)

</details>



The Core Execution Engine drives local Metaflow flow execution. It encompasses the CLI entry point, the `FlowSpec` base class that defines the DAG, the `NativeRuntime` and `SpinRuntime` orchestrators, and `MetaflowTask` which executes individual steps.

For programmatic execution via Runner/Deployer APIs, see page [3](). For orchestration platforms like Kubernetes and AWS, see page [4]().

## System Overview

The five key files that comprise the core engine:

| File | Primary Class/Function | Role |
|---|---|---|
| `metaflow/cli.py` | `start()`, `main()`, `CliState` | CLI entry point, context wiring |
| `metaflow/flowspec.py` | `FlowSpec`, `FlowSpecMeta` | Flow DAG definition, step management |
| `metaflow/runtime.py` | `NativeRuntime`, `SpinRuntime` | Run orchestration, worker scheduling |
| `metaflow/task.py` | `MetaflowTask` | Single-step execution |
| `metaflow/decorators.py` | `StepDecorator`, `FlowDecorator`, `step()` | Decorator base classes and lifecycle |

Sources: [metaflow/cli.py:1-50](), [metaflow/flowspec.py:1-50](), [metaflow/runtime.py:1-80](), [metaflow/task.py:1-40](), [metaflow/decorators.py:1-35]()

### Execution Flow Architecture

**End-to-end path from CLI invocation to step execution**

```mermaid
graph TD
    entrypoint["FlowSpec.__init__(use_cli=True)"] --> main["cli.main(flow)"]
    main --> start["start() [click command]"]
    start --> CliState["CliState [holds flow, graph, environment, metadata]"]
    start --> configproc["_process_config_decorators()"]
    start --> decoinit["decorators._init_flow_decorators() / _init_step_decorators()"]
    start --> runcmd["run_cmds.run() / resume() / spin()"]
    runcmd --> NativeRuntime["NativeRuntime.execute()"]
    runcmd --> SpinRuntime["SpinRuntime.execute()"]
    NativeRuntime --> newTask["NativeRuntime._new_task(step, input_paths)"]
    newTask --> TaskObj["Task [runtime.Task - subprocess wrapper]"]
    TaskObj --> worker["Worker [subprocess + log streaming]"]
    worker --> stepcmd["python flow.py step <step_name>"]
    stepcmd --> MetaflowTask["MetaflowTask.run_step()"]
    MetaflowTask --> execstep["_exec_step_function(step_func)"]
```

Sources: [metaflow/flowspec.py:296-317](), [metaflow/cli.py:333-651](), [metaflow/cli.py:707-750](), [metaflow/runtime.py:344-456](), [metaflow/runtime.py:749-923](), [metaflow/task.py:564-987]()

### Core Class Relationships

**Static relationships between the principal classes**

```mermaid
classDiagram
    class FlowSpec {
        +name str
        +_graph FlowGraph
        +_datastore TaskDataStore
        +_flow_state _FlowState
        +__init__(use_cli)
        +next(*dsts, foreach, condition)
        +_set_constants(graph, kwargs, config_options)
        +_get_parameters()
        +merge_artifacts(inputs)
    }
    class FlowSpecMeta {
        +_init_attrs(cls)
        +_init_graph(cls)
    }
    class NativeRuntime {
        +_run_id str
        +_flow FlowSpec
        +_workers dict
        +_run_queue list
        +_finished dict
        +execute()
        +persist_constants()
        +clone_original_run()
        +_new_task(step, input_paths)
        +_poll_workers()
        +_queue_tasks(finished)
        +_launch_workers()
    }
    class SpinRuntime {
        +run_id str
        +_orig_flow_datastore FlowDataStore
        +_spin_pathspec str
        +execute()
        +_launch_and_monitor_task()
    }
    class MetaflowTask {
        +flow FlowSpec
        +flow_datastore FlowDataStore
        +metadata MetadataProvider
        +run_step(step_name, run_id, task_id, ...)
        +_exec_step_function(step_func, orig_step_func)
        +_init_parameters(parameter_ds)
        +_init_data(run_id, join_type, input_paths)
        +_init_foreach(step_name, join_type, inputs, split_index)
    }
    class CliState {
        +flow FlowSpec
        +graph FlowGraph
        +environment MetaflowEnvironment
        +metadata MetadataProvider
        +flow_datastore FlowDataStore
        +entrypoint list
    }
    FlowSpecMeta --> FlowSpec : metaclass
    CliState --> FlowSpec : holds
    CliState --> NativeRuntime : configures
    CliState --> SpinRuntime : configures
    NativeRuntime --> MetaflowTask : spawns via subprocess
    SpinRuntime --> MetaflowTask : spawns via subprocess
```

Sources: [metaflow/flowspec.py:166-265](), [metaflow/runtime.py:344-456](), [metaflow/runtime.py:97-215](), [metaflow/task.py:38-66](), [metaflow/cli.py:707-711]()

## CLI Entry Point and Command Structure

The execution engine starts with the CLI in `cli.py`. When a `FlowSpec` subclass is instantiated with `use_cli=True` (the default when running from `__main__`), it calls `cli.main(self)` [metaflow/flowspec.py:312-316]().

`main()` creates a `CliState` object, wraps it as the Click context object, and invokes the `start` command group [metaflow/cli.py:712-750](). `start()` is the top-level Click command and does the bulk of context wiring before dispatching to subcommands.

### `start()` Responsibilities

`start()` [metaflow/cli.py:333-651]() performs these steps in order:

1. Resolves and configures the datastore backend
2. Processes user `--config` / `--config-value` options; for `resume`, loads configs from the origin run's datastore
3. Calls `_process_config_decorators()` on the flow class, which evaluates `FlowMutator` and `StepMutator` pre-mutate hooks and regenerates the `FlowGraph`
4. Instantiates the environment, event logger, monitor, and metadata provider
5. Creates the `FlowDataStore`
6. For `spin` mode, swaps in spin-specific metadata/datastore implementations
7. Calls `decorators._init_flow_decorators()` and `decorators._init_step_decorators()` to run `flow_init` / `step_init` hooks
8. Initializes the `current` singleton and parameter context

### CLI Commands

The `start` group (registered as `LazyPluginCommandCollection`) provides these built-in subcommands, with orchestrator-specific commands added by plugins:

| Command | Lazy-loaded from | Purpose |
|---|---|---|
| `run` | `cli_components.run_cmds.run` | Execute the flow locally |
| `resume` | `cli_components.run_cmds.resume` | Re-run from a previous run, cloning successful tasks |
| `spin` | `cli_components.run_cmds.spin` | Re-run a single step against existing task artifacts |
| `step` | `cli_components.step_cmd.step` | Execute one step in-process (used by the runtime subprocess) |
| `spin-step` | `cli_components.step_cmd.spin_step` | Execute one step in spin mode |
| `init` | `cli_components.init_cmd.init` | Persist flow constants (`_parameters` task) |
| `dump` | `cli_components.dump_cmd.dump` | Dump artifact data |
| `check` | inline | Validate flow graph + run pylint |
| `show` | inline | Print step graph documentation |

Sources: [metaflow/cli.py:122-135](), [metaflow/cli.py:333-651](), [metaflow/flowspec.py:312-316]()

## NativeRuntime: Local Flow Execution

`NativeRuntime` [metaflow/runtime.py:344-456]() orchestrates the full run. It is constructed by the `run`/`resume` commands and then driven by two calls: `persist_constants()` followed by `execute()`.

### `NativeRuntime` Scheduling Loop

**State machine inside `NativeRuntime.execute()`**

```mermaid
graph TD
    init["NativeRuntime.__init__()"] --> persistconstants["persist_constants()\n writes _parameters task"]
    persistconstants --> execute["execute()"]
    execute --> configfile["dump_config_values() -> temp config file"]
    configfile --> queuepush["_queue_push('start', input_paths=[params_task.path])"]
    queuepush --> loop["Main loop: while _run_queue or _active_tasks[0] > 0"]
    loop --> pollworkers["_poll_workers() -> finished_tasks list"]
    pollworkers --> queuetasks["_queue_tasks(finished_tasks)\n reads _transition, _foreach_stack from finished task"]
    queuetasks --> launchworkers["_launch_workers()\n pops _run_queue, calls task.launch()"]
    launchworkers --> worker["Worker subprocess: python flow.py step <step>"]
    worker --> pollworkers
    loop --> done["('end', (), ()) in _finished -> Done!"]
```

Sources: [metaflow/runtime.py:749-943](), [metaflow/runtime.py:498-503]()

### Runtime Data Structures

| Attribute | Type | Purpose |
|---|---|---|
| `_run_queue` | `list[(step, task_kwargs)]` | Tasks ready to launch |
| `_workers` | `dict[fd -> Worker]` | Active subprocesses, keyed by stdout/stderr fd |
| `_finished` | `dict[(step_name, foreach_tuple, iteration_tuple) -> pathspec]` | Completed task registry |
| `_is_cloned` | `dict[pathspec -> bool]` | Whether a task was cloned from a previous run (resume) |
| `_active_tasks` | `dict[step_name -> [running, done]]` | Task counts; key `0` is total running |
| `_origin_ds_set` | `TaskDataStoreSet` | Prefetched datastore for the clone run (resume only) |

Sources: [metaflow/runtime.py:380-451]()

### Resume Logic

When `clone_run_id` is provided (the `resume` command), `NativeRuntime` prefetches `PREFETCH_DATA_ARTIFACTS` (`_foreach_stack`, `_task_ok`, `_transition`, etc.) from the origin run via `TaskDataStoreSet`, then calls `clone_original_run()` [metaflow/runtime.py:614-747]() which copies metadata for each successful task using `clone_task_helper`. Tasks in `_steps_to_rerun` are excluded from cloning and executed fresh.

Sources: [metaflow/runtime.py:413-441](), [metaflow/runtime.py:614-747](), [metaflow/runtime.py:64-79]()

## SpinRuntime: Single-Step Re-execution

`SpinRuntime` [metaflow/runtime.py:97-341]() re-runs a single step of an existing flow, fetching its inputs from a prior run's datastore. It is used by the `spin` command and is designed for fast iteration on a single step without re-running the entire flow.

Key construction parameters:
- `step_func`: the step method to execute
- `spin_pathspec`: `flow/run/step[/task_id]` identifying the reference task

On `__init__`, `SpinRuntime`:
1. Resolves the reference task via the client API (`Task` or `get_latest_task_pathspec`)
2. Opens the original `FlowDataStore` by reading `ds-type`/`ds-root` from the task's metadata
3. Creates a new `run_id` via `self._metadata.new_run_id()`
4. Filters step decorators against `SPIN_ALLOWED_DECORATORS` (from config) and rejects any in `SPIN_DISALLOWED_DECORATORS`

`execute()` [metaflow/runtime.py:285-305]() dumps config values to a temp file, constructs a single `Task` object with the resolved `input_paths`, then calls `_launch_and_monitor_task()` which runs a `Worker` subprocess and streams its logs until it exits.

Sources: [metaflow/runtime.py:97-341](), [metaflow/runtime.py:253-266](), [metaflow/runtime.py:285-341]()

## MetaflowTask: Step Execution

`MetaflowTask` [metaflow/task.py:38-66]() runs inside each worker subprocess. It is invoked by the `step` CLI command. Its primary method is `run_step()`.

### `run_step()` Execution Order

**Sequence of operations inside `MetaflowTask.run_step()`**

```mermaid
graph TD
    runstep["run_step(step_name, run_id, task_id, input_paths, split_index, retry_count, ...)"]
    runstep --> regmeta["metadata.register_run_id() + register_task_id()"]
    regmeta --> outputds["flow_datastore.get_task_datastore(mode='w') -> output TaskDataStore"]
    outputds --> initdata["_init_data(run_id, join_type, input_paths) -> ds_list"]
    initdata --> initforeach["_init_foreach(step_name, join_type, inputs, split_index)\n manages _foreach_stack"]
    initforeach --> inititer["_init_iteration(step_name, inputs, is_recursive_step)\n manages _iteration_stack"]
    inititer --> savemeta["metadata.register_metadata([attempt, origin-run-id, ds-type, foreach-stack, ...])"]
    savemeta --> setenv["current._set_env(flow, run_id, step_name, task_id, retry_count, ...)"]
    setenv --> initparams["_init_parameters(inputs[0]) -> parameter_names"]
    initparams --> prestep["for deco in decorators: deco.task_pre_step(...)"]
    prestep --> taskdecorate["for deco in decorators: step_func = deco.task_decorate(step_func, ...)"]
    taskdecorate --> execstep["_exec_step_function(step_func, orig_step_func, [input_obj])"]
    execstep --> poststep["for deco in decorators: deco.task_post_step(...)"]
    poststep --> persist["output.persist(flow) -> serialize artifacts"]
    persist --> done["output.done() -> write success marker"]
    done --> finished["for deco in decorators: deco.task_finished(...)"]
```

Sources: [metaflow/task.py:564-987]()

### Join vs. Linear Steps

Inside `run_step()`, the join type determines how input data is presented to the step function:

- **Linear step**: `flow._set_datastore(inputs[0])` — the single input datastore is set directly on the flow instance. Attribute access on `self` in the step function reads from this datastore.
- **Join step**: `input_obj = Inputs(self._clone_flow(inp) for inp in inputs)` — an `Inputs` iterator is passed as an argument to the step function. The user calls `self.merge_artifacts(inputs)` to merge common artifacts.

Sources: [metaflow/task.py:799-857]()

### `_init_data()` Input Path Loading

`_init_data()` [metaflow/task.py:246-309]() resolves `input_paths` (formatted as `run_id/step/task_id[/attempt]`) to `TaskDataStore` instances. For more than 4 inputs it uses `TaskDataStoreSet` for parallel loading with prefetching of foreach-related artifacts; for 4 or fewer it opens each datastore directly.

### `_exec_step_function()` Wrapper Stack

`_exec_step_function()` [metaflow/task.py:67-183]() implements a pre/post wrapper stack for step-wrapping decorators (those attached via `.wrappers` on the step function, as distinct from `.decorators`). Wrappers are called in reverse order for pre-hooks and forward order for post-hooks, matching a standard middleware stack. A wrapper's `pre_step()` can return a replacement function or set `skip_step` to bypass user code entirely; `post_step()` can suppress or replace exceptions.

Sources: [metaflow/task.py:67-183]()

## Decorator Lifecycle

Both `StepDecorator` [metaflow/decorators.py:304-484]() and `FlowDecorator` [metaflow/decorators.py:239-263]() define hook methods that are called at specific points in the execution lifecycle.

### `StepDecorator` Hook Sequence

**When each `StepDecorator` hook fires relative to execution phases**

```mermaid
sequenceDiagram
    participant CLI as "start() [cli.py]"
    participant RT as "NativeRuntime [runtime.py]"
    participant Worker as "Worker subprocess"
    participant MFT as "MetaflowTask [task.py]"

    CLI->>RT: decorators._init_step_decorators()
    Note over CLI,RT: step_init() called for each deco on each step

    RT->>RT: NativeRuntime.__init__()
    Note over RT: runtime_init(flow, graph, package, run_id) for each deco

    RT->>Worker: task.launch() -> subprocess
    Note over RT: runtime_task_created(task_datastore, task_id, ...) for each deco
    Note over RT: runtime_step_cli(cli_args, ...) lets decos modify subprocess args

    Worker->>MFT: MetaflowTask.run_step()
    Note over MFT: task_pre_step(step_name, output, metadata, ...) for each deco
    Note over MFT: step_func = task_decorate(step_func, ...) for each deco
    Note over MFT: [user step code runs]
    Note over MFT: task_post_step(...) for each deco (on success)
    Note over MFT: task_exception(...) for each deco (on exception)
    Note over MFT: task_finished(...) for each deco (always)

    Worker-->>RT: subprocess exits
    Note over RT: runtime_finished(exception) for each deco
```

Sources: [metaflow/decorators.py:334-484](), [metaflow/decorators.py:744-890](), [metaflow/task.py:856-987]()

### `FlowDecorator` Hooks

`FlowDecorator` has two hooks beyond `Decorator.init()`:

- `flow_init(flow, graph, environment, flow_datastore, metadata, logger, echo, options)` — called once per flow decorator during `_init_flow_decorators()` in `start()`. Used for top-level setup (e.g., setting namespace, registering project metadata).
- `get_top_level_options()` — returns `(option, value)` pairs that should be forwarded to task subprocesses.

Sources: [metaflow/decorators.py:239-263](), [metaflow/decorators.py:744-797]()

### The `@step` Decorator

The `step()` function [metaflow/decorators.py:949-988]() marks a method as a Metaflow step by attaching three lists to the function object:

- `f.decorators` — `StepDecorator` instances attached to this step
- `f.config_decorators` — `StepMutator` instances for config-time flow mutation
- `f.wrappers` — `UserStepDecoratorBase` instances that wrap the step function execution

`FlowGraph` discovers steps by scanning the flow class for methods with `is_step = True`.

Sources: [metaflow/decorators.py:949-988]()

## Configuration and Parameter Management

The execution engine handles complex configuration scenarios including deploy-time parameters, user configurations, and decorator options:

### Configuration Processing Flow

```mermaid
graph TD
    CLIStart["CLI start() Function"] --> ConfigOptions["Config Options Processing<br/>--config/--config-value"]
    ConfigOptions --> ConfigDecorators["Config Decorator Processing<br/>_process_config_decorators()"]
    
    ConfigDecorators --> FlowMutators["Flow-level Mutators<br/>FlowMutator.pre_mutate()"]
    ConfigDecorators --> StepMutators["Step-level Mutators<br/>StepMutator.pre_mutate()"]
    
    FlowMutators --> GraphRegeneration["Graph Regeneration<br/>_init_graph()"]
    StepMutators --> GraphRegeneration
    
    GraphRegeneration --> ParameterInit["Parameter Initialization<br/>_set_constants()"]
    ParameterInit --> RuntimeExecution["Runtime Execution<br/>NativeRuntime"]
```

Sources: [metaflow/cli.py:386-465](), [metaflow/flowspec.py:244-355](), [metaflow/flowspec.py:357-435]()

The Core Execution Engine provides a robust foundation for executing Metaflow flows across different environments while maintaining consistent behavior and comprehensive error handling. It seamlessly bridges local development with production deployment through its modular architecture and comprehensive CLI interface.

---

