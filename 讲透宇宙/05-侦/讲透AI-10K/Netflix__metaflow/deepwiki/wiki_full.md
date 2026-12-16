# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADOPTERS.md](ADOPTERS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/metaflow.svg](docs/metaflow.svg)
- [docs/multicloud.png](docs/multicloud.png)
- [docs/prototype-to-prod.png](docs/prototype-to-prod.png)
- [metaflow/__init__.py](metaflow/__init__.py)
- [metaflow/exception.py](metaflow/exception.py)
- [metaflow/extension_support/__init__.py](metaflow/extension_support/__init__.py)
- [metaflow/extension_support/plugins.py](metaflow/extension_support/plugins.py)
- [metaflow/plugins/__init__.py](metaflow/plugins/__init__.py)
- [metaflow/py.typed](metaflow/py.typed)
- [metaflow/pylint_wrapper.py](metaflow/pylint_wrapper.py)
- [metaflow/util.py](metaflow/util.py)
- [setup.py](setup.py)
- [test/core/tests/task_exception.py](test/core/tests/task_exception.py)
- [test_runner](test_runner)
- [tox.ini](tox.ini)

</details>



This page introduces Metaflow: its purpose, key capabilities, supported platforms, and top-level package organization. For architectural details of individual subsystems, see [Architecture](#1.1). For explanations of the core execution model — `FlowSpec`, steps, runs, tasks, and the `current` singleton — see [Core Concepts](#1.2). For setting up a local development stack, see [Development Environment](#1.3).

---

## What Is Metaflow

Metaflow is a Python framework for building and managing AI and ML systems. Originally developed at Netflix, it covers the complete ML project lifecycle: authoring flows as DAGs of Python functions, executing them locally or on cloud compute, managing Python environments per step, versioning data artifacts, tracking run metadata, and deploying to production workflow orchestrators.

The central abstraction is the **flow**: a directed acyclic graph of Python functions called *steps*, defined by subclassing `FlowSpec` (`metaflow/flowspec.py`). Metaflow schedules and executes those steps, snapshots their outputs as typed artifacts in a content-addressed store, and exposes a client API (`Flow`, `Run`, `Step`, `Task`, `DataArtifact`) for programmatic inspection of completed runs.

Sources: `README.md:1-18`, `metaflow/__init__.py:1-43`

---

## Key Capabilities

| Capability | Key Classes / Decorators | Wiki Section |
|---|---|---|
| Flow definition | `FlowSpec`, `@step`, `FlowGraph` | [Core Concepts](#1.2) |
| Parameters and config | `Parameter`, `Config`, `IncludeFile`, `DeployTimeField` | [Parameters and Configuration](#2.3) |
| Local execution | `NativeRuntime`, `SpinRuntime`, `MetaflowTask` | [CLI and Flow Execution](#2.1), [Task Management](#2.2) |
| AWS Batch compute | `BatchDecorator`, `Batch` | [AWS Step Functions and Batch](#4.2) |
| Kubernetes compute | `KubernetesDecorator`, `KubernetesJob`, `KubernetesJobSet` | [Kubernetes and Argo Workflows](#4.1) |
| Conda / PyPI environments | `CondaEnvironment`, `PyPIEnvironment` | [Conda and PyPI Environments](#5.1) |
| uv environments | `UVEnvironment` | [UV Environment](#5.4) |
| Artifact storage | `TaskDataStore`, `FlowDataStore`, `ContentAddressedStore` | [Datastore System](#6.1) |
| Metadata tracking | `LocalMetadataProvider`, `ServiceMetadataProvider` | [Metadata Providers](#6.3) |
| Argo Workflows deployment | `ArgoWorkflows`, `ArgoWorkflowsDeployer` | [Kubernetes and Argo Workflows](#4.1) |
| AWS Step Functions deployment | `StepFunctions`, `StepFunctionsDeployer` | [AWS Step Functions and Batch](#4.2) |
| Event-driven triggers | `TriggerDecorator`, `TriggerOnFinishDecorator`, `ArgoEvent` | [Argo Events and Triggers](#4.3) |
| Client API (post-run inspection) | `Flow`, `Run`, `Step`, `Task`, `DataArtifact` | [Client API](#2.4) |
| Programmatic execution | `Runner`, `NBRunner`, `ExecutingRun` | [Runner API](#3.1) |
| Programmatic deployment | `Deployer`, `DeployedFlow`, `TriggeredRun` | [Deployer API](#3.2) |
| Visualization | `CardDecorator`, card component classes | [Card System](#6.4) |
| Third-party extensions | `metaflow_extensions` namespace package | [Plugin Architecture](#7.1), [Extension Support](#7.2) |
| Type annotations | `metaflow-stubs` package | [Type Stubs](#8.2) |

Sources: `metaflow/__init__.py`, `metaflow/plugins/__init__.py`

---

## Execution Lifecycle

The following diagram maps the stages of a flow's lifecycle to the Python classes and modules that implement each stage.

**Flow execution lifecycle — concept to code entity:**

```mermaid
flowchart TD
    subgraph AUTH["Authoring"]
        FS["FlowSpec"]
        DC["@step"]
        PA["Parameter / Config"]
    end
    subgraph EXEC["Local Execution"]
        CLI["CLI - cli.py"]
        RT["NativeRuntime - runtime.py"]
        TK["MetaflowTask - task.py"]
    end
    subgraph PERSIST["Persistence"]
        DS["TaskDataStore - datastore/"]
        MP["MetadataProvider - metadata_provider/"]
    end
    subgraph PROD["Production Deployment"]
        ARGO["ArgoWorkflows - plugins/argo/"]
        SF["StepFunctions - plugins/aws/step_functions/"]
    end
    subgraph INSPECT["Inspection"]
        CL["Flow / Run / Step / Task - client/"]
    end
    FS -->|"python flow.py run"| CLI
    CLI --> RT
    RT --> TK
    TK --> DS
    TK --> MP
    CLI -->|"argo-workflows create"| ARGO
    CLI -->|"step-functions create"| SF
    DS --> CL
    MP --> CL
```

| Class | Module |
|---|---|
| `FlowSpec` | `metaflow/flowspec.py` |
| `@step` (via `step()`) | `metaflow/decorators.py` |
| `Parameter`, `Config` | `metaflow/parameters.py`, `metaflow/user_configs/` |
| `CLI` (main flow commands) | `metaflow/cli.py`, `metaflow/cmd/main_cli.py` |
| `NativeRuntime` | `metaflow/runtime.py` |
| `MetaflowTask` | `metaflow/task.py` |
| `TaskDataStore` | `metaflow/datastore/` |
| `MetadataProvider` | `metaflow/metadata_provider/` |
| `ArgoWorkflows` | `metaflow/plugins/argo/argo_workflows.py` |
| `StepFunctions` | `metaflow/plugins/aws/step_functions/step_functions.py` |
| `Flow`, `Run`, `Step`, `Task` | `metaflow/client/` |

Sources: `metaflow/runtime.py`, `metaflow/task.py`, `metaflow/cli.py`, `metaflow/flowspec.py`, `metaflow/__init__.py`

---

## Top-Level Package Structure

`metaflow/__init__.py` assembles the public API. At import time it:

1. Loads any `metaflow_extensions` packages discovered on the Python path (via `metaflow/extension_support/`).
2. Imports core symbols: `FlowSpec`, `Parameter`, `Config`, `current`, client classes, the `Runner`/`Deployer` API.
3. Calls `_import_plugin_decorators(globals())` to auto-generate top-level decorator functions from all registered step and flow decorators.

Key modules and packages within `metaflow/`:

| Module / Package | Key Contents |
|---|---|
| `metaflow/flowspec.py` | `FlowSpec` base class |
| `metaflow/graph.py` | `FlowGraph` DAG representation |
| `metaflow/cli.py` | Main flow CLI (run, check, resume, etc.) |
| `metaflow/cli_components/` | Individual CLI sub-command groups |
| `metaflow/cmd/main_cli.py` | Console entry point (`metaflow` command) |
| `metaflow/runtime.py` | `NativeRuntime`, `SpinRuntime` |
| `metaflow/task.py` | `MetaflowTask` |
| `metaflow/parameters.py` | `Parameter`, `DeployTimeField`, `JSONType` |
| `metaflow/user_configs/` | `Config`, `ConfigValue`, `config_expr`, `MutableFlow` |
| `metaflow/decorators.py` | `StepDecorator`, `FlowDecorator` base classes |
| `metaflow/metaflow_current.py` | `Current` class, `current` singleton |
| `metaflow/client/` | `Metaflow`, `Flow`, `Run`, `Step`, `Task`, `DataArtifact` |
| `metaflow/datastore/` | `TaskDataStore`, `FlowDataStore`, `ContentAddressedStore`, `DataStoreStorage` |
| `metaflow/metadata_provider/` | `MetadataProvider` abstract base |
| `metaflow/mflog/` | Log capture and forwarding |
| `metaflow/runner/` | `Runner`, `NBRunner`, `Deployer`, `DeployedFlow`, `NBDeployer` |
| `metaflow/includefile.py` | `IncludeFile` |
| `metaflow/metaflow_config.py` | Configuration constants and defaults |
| `metaflow/metaflow_profile.py` | `profile` utility |
| `metaflow/plugins/` | All plugins (compute, orchestration, environment, storage, metadata, cards) |
| `metaflow/plugins/argo/` | `ArgoWorkflows`, `ArgoWorkflowsInternalDecorator`, Argo Events |
| `metaflow/plugins/aws/batch/` | `BatchDecorator`, `Batch` |
| `metaflow/plugins/aws/step_functions/` | `StepFunctions`, `StepFunctionsInternalDecorator` |
| `metaflow/plugins/kubernetes/` | `KubernetesDecorator`, `KubernetesJob`, `KubernetesJobSet` |
| `metaflow/plugins/pypi/` | `CondaEnvironment`, `PyPIEnvironment`, `CondaStepDecorator`, `PyPIStepDecorator` |
| `metaflow/plugins/uv/` | `UVEnvironment` |
| `metaflow/plugins/metadata_providers/` | `LocalMetadataProvider`, `ServiceMetadataProvider` |
| `metaflow/plugins/datastores/` | `LocalStorage`, `S3Storage`, `AzureStorage`, `GSStorage` |
| `metaflow/plugins/datatools/` | `S3`, `Local`, `Azure`, `GS` data clients |
| `metaflow/plugins/cards/` | `CardDecorator`, card component classes, `CardDatastore` |
| `metaflow/plugins/env_escape/` | Environment escape IPC mechanism |
| `metaflow/extension_support/` | Extension discovery, loading, and aliasing machinery |

Sources: `metaflow/__init__.py`, `setup.py`, `CONTRIBUTING.md:88-101`

---

## Plugin Registry

All compute backends, environments, datastores, metadata providers, orchestrators, and CLI commands are registered as plugins in `metaflow/plugins/__init__.py` using `_DESC` lists of `(name, class_path)` tuples. The `process_plugins` function in `metaflow/extension_support/plugins.py` processes these lists at import time; `resolve_plugins` resolves them into class objects exposed as `STEP_DECORATORS`, `ENVIRONMENTS`, `DATASTORES`, etc.

**Plugin category descriptors and their implementing classes:**

```mermaid
graph TD
    REG["metaflow/plugins/__init__.py"]
    REG -->|"STEP_DECORATORS_DESC"| SD["BatchDecorator, KubernetesDecorator, CondaStepDecorator, PyPIStepDecorator, CardDecorator, CatchDecorator, RetryDecorator, TimeoutDecorator, ResourcesDecorator ..."]
    REG -->|"FLOW_DECORATORS_DESC"| FD["ScheduleDecorator, ProjectDecorator, TriggerDecorator, TriggerOnFinishDecorator, CondaFlowDecorator, PyPIFlowDecorator ..."]
    REG -->|"ENVIRONMENTS_DESC"| EN["CondaEnvironment, PyPIEnvironment, UVEnvironment"]
    REG -->|"DATASTORES_DESC"| DS["LocalStorage, S3Storage, AzureStorage, GSStorage, SpinStorage"]
    REG -->|"METADATA_PROVIDERS_DESC"| MP["ServiceMetadataProvider, LocalMetadataProvider, SpinMetadataProvider"]
    REG -->|"DEPLOYER_IMPL_PROVIDERS_DESC"| DP["ArgoWorkflowsDeployer, StepFunctionsDeployer"]
    REG -->|"CLIS_DESC"| CL["batch, kubernetes, argo-workflows, step-functions, card, tag, logs ..."]
    REG -->|"SECRETS_PROVIDERS_DESC"| SP["InlineSecretsProvider, AwsSecretsManagerSecretsProvider, GcpSecretManagerSecretsProvider, AzureKeyVaultSecretsProvider"]
```

Third-party extensions can contribute to any of these categories by providing a `metaflow_extensions` namespace package. The extension discovery mechanism in `metaflow/extension_support/__init__.py` recognizes the following extension points:

| Extension point | Purpose |
|---|---|
| `plugins` | Add or override step/flow decorators, environments, datastores, metadata providers |
| `plugins.cards` | Add card types |
| `plugins.datatools` | Add data client implementations |
| `plugins.env_escape` | Add environment escape configurations |
| `config` | Override Metaflow configuration values |
| `exceptions` | Add exception classes merged into `metaflow.exception` |
| `toplevel` | Inject symbols into the `metaflow` top-level namespace |
| `cmd` | Add CLI commands |
| `alias` | Create module aliases |

Sources: `metaflow/plugins/__init__.py`, `metaflow/extension_support/__init__.py:341-351`, `metaflow/extension_support/plugins.py`

---

## Supported Platforms

### Compute Backends

| Backend | Decorator | Module |
|---|---|---|
| Local subprocess | (default, no decorator needed) | `metaflow/runtime.py` |
| AWS Batch | `@batch` | `metaflow/plugins/aws/batch/` |
| Kubernetes | `@kubernetes` | `metaflow/plugins/kubernetes/` |

### Orchestrators

| Orchestrator | CLI command | Deployer class | Module |
|---|---|---|---|
| Argo Workflows | `argo-workflows` | `ArgoWorkflowsDeployer` | `metaflow/plugins/argo/` |
| AWS Step Functions | `step-functions` | `StepFunctionsDeployer` | `metaflow/plugins/aws/step_functions/` |
| Apache Airflow | `airflow` | — | `metaflow/plugins/airflow/` |

### Storage Backends

| Backend | Class | Type key |
|---|---|---|
| Local filesystem | `LocalStorage` | `"local"` |
| Amazon S3 | `S3Storage` | `"s3"` |
| Google Cloud Storage | `GSStorage` | `"gs"` |
| Azure Blob Storage | `AzureStorage` | `"azure"` |

### Metadata Providers

| Provider | Class | Type key |
|---|---|---|
| Local file | `LocalMetadataProvider` | `"local"` |
| Remote service | `ServiceMetadataProvider` | `"service"` |

### Environment Managers

| Manager | Class | Step decorator | Flow decorator |
|---|---|---|---|
| Conda | `CondaEnvironment` | `@conda` | `@conda_base` |
| PyPI / pip | `PyPIEnvironment` | `@pypi` | `@pypi_base` |
| uv | `UVEnvironment` | `@uv` | — |

Sources: `metaflow/plugins/__init__.py:76-96`, `setup.py`

---

## Python Version and Dependencies

Metaflow supports Python 3.6 through 3.13 ([setup.py:26-39]()). Runtime dependencies are minimal ([setup.py:64]()):

- `requests`
- `boto3`

The `Runner`, `NBRunner`, and `Deployer` APIs require Python 3.7+ ([metaflow/__init__.py:162-167]()). An optional `stubs` extra installs `metaflow-stubs` for IDE type checking ([setup.py:66]()).

Two console entry points are registered at install time ([setup.py:59-63]()):

| Command | Entry point |
|---|---|
| `metaflow` | `metaflow.cmd.main_cli:start` |
| `metaflow-dev` | `metaflow.cmd.make_wrapper:main` |

Sources: `setup.py`

---

## Wiki Navigation

| Section | Covers |
|---|---|
| [Architecture](#1.1) | Plugin system internals, execution model, major subsystem relationships |
| [Core Concepts](#1.2) | `FlowSpec`, steps, runs, tasks, decorators, parameters, `current` singleton |
| [Development Environment](#1.3) | `metaflow-dev` CLI, Makefile targets, Tiltfile services |
| [Core Execution Engine](#2) | CLI, flow graph, runtime scheduling, task execution |
| [Programmatic APIs](#3) | `Runner`, `Deployer`, subprocess management |
| [Orchestration Platforms](#4) | Kubernetes/Argo, Step Functions/Batch, event triggers |
| [Environment Management](#5) | Conda, PyPI, uv, environment escape mechanism |
| [Storage and Metadata](#6) | Datastore, S3 tools, metadata providers, card system |
| [Plugin System](#7) | Plugin registration, resolution, third-party extension loading |
| [Developer Guide](#8) | Dev setup, type stubs, integration test framework, CI/CD |

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/__init__.py](metaflow/__init__.py)
- [metaflow/cli.py](metaflow/cli.py)
- [metaflow/decorators.py](metaflow/decorators.py)
- [metaflow/exception.py](metaflow/exception.py)
- [metaflow/extension_support/__init__.py](metaflow/extension_support/__init__.py)
- [metaflow/extension_support/plugins.py](metaflow/extension_support/plugins.py)
- [metaflow/flowspec.py](metaflow/flowspec.py)
- [metaflow/plugins/__init__.py](metaflow/plugins/__init__.py)
- [metaflow/plugins/cards/card_datastore.py](metaflow/plugins/cards/card_datastore.py)
- [metaflow/plugins/cards/card_modules/__init__.py](metaflow/plugins/cards/card_modules/__init__.py)
- [metaflow/plugins/cards/card_modules/card.py](metaflow/plugins/cards/card_modules/card.py)
- [metaflow/plugins/cards/card_modules/renderer_tools.py](metaflow/plugins/cards/card_modules/renderer_tools.py)
- [metaflow/plugins/cards/component_serializer.py](metaflow/plugins/cards/component_serializer.py)
- [metaflow/plugins/env_escape/__init__.py](metaflow/plugins/env_escape/__init__.py)
- [metaflow/runtime.py](metaflow/runtime.py)
- [metaflow/task.py](metaflow/task.py)
- [metaflow/util.py](metaflow/util.py)
- [metaflow/version.py](metaflow/version.py)
- [test/core/tests/task_exception.py](test/core/tests/task_exception.py)

</details>



This page describes Metaflow's overall architecture: its major subsystems, the plugin and extension system, and the execution model that ties them together. It focuses on structural relationships between components rather than detailed per-subsystem documentation.

- For the CLI and flow execution details, see [2.1](#2.1)
- For step decorator lifecycle and task execution, see [2.2](#2.2)
- For storage and metadata systems, see [6](#6)
- For plugin registration mechanisms, see [7.1](#7.1)

---

## High-Level System Map

Metaflow is composed of several layered subsystems. At the base is a plugin framework that allows swappable backends (storage, metadata, environments, orchestration). On top of that, the execution engine drives DAG-based flows. User-facing APIs (CLI, Runner, Deployer, Client) sit at the top.

**Overall system structure**

```mermaid
graph TD
    subgraph "User Code"
        UC["FlowSpec subclass"]
    end
    subgraph "Core Execution Engine"
        CLI["cli.start()"]
        RT["NativeRuntime / SpinRuntime"]
        TASK["MetaflowTask.run_step()"]
        GRAPH["FlowGraph"]
    end
    subgraph "Programmatic APIs"
        RUNNER["Runner / Deployer"]
        CLIENT["Client API (Flow/Run/Step/Task)"]
    end
    subgraph "Plugin Backends"
        DS["Datastores"]
        META["Metadata Providers"]
        ENV["Environments"]
        DECO["Step & Flow Decorators"]
        ORCH["Orchestrators (Argo/SFN/Batch)"]
        CARDS["Card System"]
    end
    subgraph "Extension Support"
        EXT["metaflow_extensions packages"]
    end

    UC --> CLI
    CLI --> GRAPH
    CLI --> RT
    RT --> TASK
    RUNNER --> CLI
    TASK --> DS
    TASK --> META
    CLI --> ENV
    CLI --> DECO
    ORCH --> CLI
    CARDS --> DS
    EXT --> DECO
    EXT --> DS
    EXT --> META
    CLIENT --> DS
    CLIENT --> META
```

Sources: [metaflow/__init__.py:1-208](), [metaflow/cli.py:1-50](), [metaflow/runtime.py:1-80](), [metaflow/task.py:1-35](), [metaflow/plugins/__init__.py:1-30]()

---

## Core Components

### FlowSpec and FlowGraph

Every user flow is a subclass of `FlowSpec` (`metaflow/flowspec.py`). When a flow file is run directly (`use_cli=True`), `FlowSpec.__init__` immediately invokes `cli.main(self)`, handing off control to the CLI layer.

The `FlowSpecMeta` metaclass constructs a `FlowGraph` automatically when a `FlowSpec` subclass is defined, by scanning step functions and their `self.next()` transitions. The graph is stored as `cls._graph` and `cls._steps`.

**FlowSpec class-level state**

| Attribute | Type | Purpose |
|---|---|---|
| `_graph` | `FlowGraph` | DAG of all steps |
| `_steps` | `list` | Step function objects |
| `_flow_state` | `_FlowState` | Decorators, configs, mutators |
| `_configs_processed` | `bool` | Guards against re-processing configs |

`_FlowState` (a `MutableMapping`) splits data into `_self_data` (specific to this class) and `_inherited` (from base classes), merging them on access. It holds these categories via the `FlowStateItems` enum: `FLOW_MUTATORS`, `FLOW_DECORATORS`, `CONFIGS`, `CACHED_PARAMETERS`, `SET_CONFIG_PARAMETERS`.

Sources: [metaflow/flowspec.py:81-263]()

---

### CLI and Execution Context

The `start` command in `metaflow/cli.py` is the top-level Click command for all flow invocations. It is responsible for constructing the full execution context before any subcommand runs.

**Execution context setup order in `cli.start()`**

```mermaid
flowchart TD
    A["cli.start() invoked"]
    B["Select datastore impl (DATASTORES)"]
    C["Process config decorators\n_process_config_decorators()"]
    D["Create FlowGraph\nctx.obj.graph"]
    E["Create MetaflowEnvironment\n(ENVIRONMENTS)"]
    F["Create event_logger\n(LOGGING_SIDECARS)"]
    G["Create monitor\n(MONITOR_SIDECARS)"]
    H["Create MetadataProvider\n(METADATA_PROVIDERS)"]
    I["Create FlowDataStore"]
    J["Init flow decorators\n_init_flow_decorators()"]
    K["Attach decospecs\n_attach_decorators()"]
    L["Init step decorators\n_init_step_decorators()"]
    M["Invoke subcommand\n(run/step/resume/spin)"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L --> M
```

The CLI uses a lazy plugin command collection (`LazyPluginCommandCollection`) that defers loading of plugin-contributed CLI subcommands until they are needed. Plugin CLIs are registered via `CLIS_DESC` in `metaflow/plugins/__init__.py`.

Sources: [metaflow/cli.py:122-650](), [metaflow/plugins/__init__.py:10-21]()

---

### Runtime: NativeRuntime and SpinRuntime

`NativeRuntime` (`metaflow/runtime.py`) orchestrates execution of an entire flow DAG locally. It:

- Assigns a `run_id` from the metadata provider.
- Walks the DAG topologically, launching each step as a subprocess (`Worker`).
- Polls subprocesses via `procpoll` for output/completion.
- Handles `foreach` fan-out, join synchronization, and resume/clone logic.

`SpinRuntime` is a lightweight sibling designed for "spin" execution — it re-executes a single step against artifacts from a prior real run, bypassing most decorators.

**NativeRuntime internal state**

| Attribute | Purpose |
|---|---|
| `_run_id` | Run identifier from metadata |
| `_workers` | `{fd: subprocess}` active worker map |
| `_finished` | Completed tasks indexed by `(step, foreach_tuple, iteration_tuple)` |
| `_is_cloned` | Tracks which tasks were cloned from a prior run (resume) |
| `_origin_ds_set` | `TaskDataStoreSet` pre-fetched from clone_run_id for resume |
| `_clone_run_id` | Source run for resume |

Sources: [metaflow/runtime.py:83-460]()

---

### MetaflowTask

`MetaflowTask` (`metaflow/task.py`) runs inside the subprocess that `NativeRuntime` spawned. It prepares the `FlowSpec` instance for executing one step:

1. Registers the task with the metadata provider.
2. Opens the output `TaskDataStore`.
3. Loads input artifact paths via `_init_data()`.
4. Initializes `foreach` stack state via `_init_foreach()`.
5. Initializes the `current` singleton via `current._set_env()`.
6. Calls `_exec_step_function()`, which manages the wrapper chain for step decorators.
7. Persists output artifacts and metadata.

**Step execution wrapper chain in `_exec_step_function()`**

```mermaid
sequenceDiagram
    participant RT as "NativeRuntime"
    participant TASK as "MetaflowTask"
    participant W as "StepDecorator wrappers (reversed)"
    participant STEP as "User step function"

    RT->>TASK: run_step()
    TASK->>W: pre_step() for each wrapper (outermost first)
    W->>STEP: execute step_function()
    STEP-->>W: return
    W->>TASK: post_step() for each wrapper (innermost first)
    TASK-->>RT: step complete
```

Sources: [metaflow/task.py:38-200]()

---

## Plugin System

### Plugin Categories and Registration

All plugin categories are declared in `metaflow/plugins/__init__.py` as `*_DESC` lists of `(name, dotted.class.path)` tuples. The function `process_plugins(globals())` ingests these lists along with contributions from any installed `metaflow_extensions` packages, building a master dictionary per category. `resolve_plugins(category)` then resolves the `ENABLED_*` configuration variable to return the final active set.

**Plugin categories**

| Descriptor Variable | Resolved Variable | What it Contains |
|---|---|---|
| `CLIS_DESC` | `get_plugin_cli()` | Pluggable CLI subcommands |
| `STEP_DECORATORS_DESC` | `STEP_DECORATORS` | Step decorator classes |
| `FLOW_DECORATORS_DESC` | `FLOW_DECORATORS` | Flow decorator classes |
| `ENVIRONMENTS_DESC` | `ENVIRONMENTS` | Environment implementations |
| `METADATA_PROVIDERS_DESC` | `METADATA_PROVIDERS` | Metadata backends |
| `DATASTORES_DESC` | `DATASTORES` | Storage backends |
| `DATACLIENTS_DESC` | `DATACLIENTS` | IncludeFile data clients |
| `SIDECARS_DESC` | `SIDECARS` | Background sidecar processes |
| `LOGGING_SIDECARS_DESC` | `LOGGING_SIDECARS` | Event loggers |
| `MONITOR_SIDECARS_DESC` | `MONITOR_SIDECARS` | Monitors |
| `SECRETS_PROVIDERS_DESC` | `SECRETS_PROVIDERS` | Secrets manager backends |
| `DEPLOYER_IMPL_PROVIDERS_DESC` | `DEPLOYER_IMPL_PROVIDERS` | Deployer implementations |
| `AWS_CLIENT_PROVIDERS_DESC` | `AWS_CLIENT_PROVIDERS` | Boto3 / AWS client factories |

Sources: [metaflow/plugins/__init__.py:9-222](), [metaflow/extension_support/plugins.py:9-150]()

---

### Decorator Base Classes

`Decorator` is the root base class. `StepDecorator` and `FlowDecorator` extend it.

**Decorator class hierarchy and lifecycle hooks**

```mermaid
classDiagram
    class Decorator {
        +name: str
        +defaults: dict
        +attributes: dict
        +statically_defined: bool
        +inserted_by: list
        +init()
        +external_init()
        +make_decorator_spec() str
        +parse_decorator_spec(deco_spec) Decorator
    }
    class FlowDecorator {
        +options: dict
        +flow_init(flow, graph, environment, ...)
        +get_top_level_options() list
    }
    class StepDecorator {
        +step_init(flow, graph, step_name, ...)
        +runtime_init(flow, graph, package, run_id)
        +runtime_task_created(task_datastore, ...)
        +runtime_step_cli(cli_args, ...)
        +task_pre_step(step_name, task_datastore, ...)
        +task_decorate(step_func, ...) func
        +task_post_step(step_name, ...)
        +task_exception(exception, ...)
        +task_finished(step_name, ...)
    }
    Decorator <|-- FlowDecorator
    Decorator <|-- StepDecorator
```

Sources: [metaflow/decorators.py:115-484]()

---

### Extension Support

Third-party extensions live in packages named `metaflow_extensions`. The `metaflow/extension_support/__init__.py` module handles:

- **Discovery**: Scanning installed packages for `mfextinit_*.py` config files per extension point.
- **Loading**: `get_modules(extension_point)` returns extension modules for a given integration point (e.g., `"plugins"`, `"toplevel"`, `"plugins.cards"`).
- **Aliasing**: `alias_submodules()` + `lazy_load_aliases()` allow `metaflow.X` to transparently resolve to `metaflow_extensions.Y.X`.
- **Packaging**: `package_mfext_all()` bundles extension files into the Metaflow code package for remote execution.

Extension points recognized: `toplevel`, `plugins`, `plugins.cards`, `plugins.env_escape`, `exceptions`, and others.

Sources: [metaflow/extension_support/__init__.py:1-100](), [metaflow/__init__.py:48-93]()

---

## Major Subsystems

The following subsystems integrate into the architecture through the plugin and decorator mechanisms described above. Each is documented in detail on its own wiki page.

**Subsystem integration map**

```mermaid
graph LR
    subgraph "Execution Engine"
        CLI2["cli.start()"]
        RT2["NativeRuntime"]
        TASK2["MetaflowTask"]
    end
    subgraph "Storage & Metadata (§6)"
        FDS["FlowDataStore"]
        TDS["TaskDataStore"]
        CAS["ContentAddressedStore"]
        MPROV["MetadataProvider"]
    end
    subgraph "Environment Mgmt (§5)"
        MFENV["MetaflowEnvironment"]
        CENV["CondaEnvironment"]
        UENV["UVEnvironment"]
        ESCAPE["env_escape (IPC)"]
    end
    subgraph "Orchestration (§4)"
        ARGO["ArgoWorkflows CLI"]
        SFN["StepFunctions CLI"]
        K8S["KubernetesDecorator"]
    end
    subgraph "Cards (§6.4)"
        CARD["MetaflowCard"]
        CDS["CardDatastore"]
    end
    subgraph "Runner & Deployer (§3)"
        RUN["Runner"]
        DEP["Deployer"]
    end

    CLI2 --> MFENV
    CLI2 --> MPROV
    CLI2 --> FDS
    RT2 --> TDS
    TASK2 --> TDS
    TASK2 --> MPROV
    FDS --> CAS
    MFENV --> CENV
    MFENV --> UENV
    CENV --> ESCAPE
    ARGO --> CLI2
    SFN --> CLI2
    K8S --> TASK2
    CARD --> CDS
    RUN --> CLI2
    DEP --> ARGO
    DEP --> SFN
```

| Subsystem | Key Classes | Wiki Page |
|---|---|---|
| CLI & Flow Execution | `FlowSpec`, `FlowGraph`, `NativeRuntime`, `SpinRuntime` | [2.1](#2.1) |
| Task Management | `MetaflowTask`, `StepDecorator` | [2.2](#2.2) |
| Parameters & Config | `Parameter`, `Config`, `ConfigValue` | [2.3](#2.3) |
| Client API | `Flow`, `Run`, `Step`, `Task`, `DataArtifact` | [2.4](#2.4) |
| Runner & Deployer | `Runner`, `Deployer`, `DeployedFlow` | [3.1](#3.1), [3.2](#3.2) |
| Kubernetes & Argo | `KubernetesDecorator`, `ArgoWorkflows` | [4.1](#4.1) |
| AWS Step Functions & Batch | `StepFunctions`, `BatchDecorator` | [4.2](#4.2) |
| Conda/PyPI Environments | `CondaEnvironment`, `PyPIEnvironment` | [5.1](#5.1) |
| Environment Escape | `ModuleImporter`, `RemoteInterpreterException` | [5.3](#5.3) |
| Datastore | `TaskDataStore`, `FlowDataStore`, `S3Storage` | [6.1](#6.1) |
| Metadata Providers | `LocalMetadataProvider`, `ServiceMetadataProvider` | [6.3](#6.3) |
| Card System | `MetaflowCard`, `CardDatastore` | [6.4](#6.4) |
| Plugin Architecture | `process_plugins`, `resolve_plugins`, `merge_lists` | [7.1](#7.1) |
| Extension Support | `get_modules`, `alias_submodules`, `lazy_load_aliases` | [7.2](#7.2) |

Sources: [metaflow/plugins/__init__.py:75-223](), [metaflow/plugins/env_escape/__init__.py:28-75]()

---

## Execution Model

The following diagram traces a complete local flow execution from user invocation to task completion.

**End-to-end local execution flow**

```mermaid
sequenceDiagram
    participant USER as "User: python flow.py run"
    participant FS as "FlowSpec.__init__"
    participant CLIMAIN as "cli.main()"
    participant START as "cli.start()"
    participant RUN as "run command"
    participant NRT as "NativeRuntime"
    participant WORKER as "Worker subprocess"
    participant MFT as "MetaflowTask.run_step()"
    participant DS as "TaskDataStore"
    participant META as "MetadataProvider"

    USER->>FS: instantiate flow class
    FS->>CLIMAIN: cli.main(self)
    CLIMAIN->>START: parse args, build context
    START->>START: create FlowDataStore, Environment, Metadata
    START->>START: _init_flow_decorators()
    START->>RUN: invoke subcommand
    RUN->>NRT: NativeRuntime(flow, graph, ...)
    NRT->>NRT: persist_constants() → _parameters step
    loop "for each ready step in DAG"
        NRT->>WORKER: subprocess: python flow.py step <step_name>
        WORKER->>MFT: MetaflowTask.run_step()
        MFT->>META: register_task_id()
        MFT->>DS: init output TaskDataStore
        MFT->>DS: load input artifacts
        MFT->>MFT: _exec_step_function()
        MFT->>DS: save_artifacts()
        MFT-->>WORKER: exit 0
        WORKER-->>NRT: poll: task done
    end
    NRT-->>USER: run complete
```

Sources: [metaflow/flowspec.py:296-316](), [metaflow/cli.py:333-644](), [metaflow/runtime.py:344-500](), [metaflow/task.py:564-900]()

---

## Package Structure

The top-level `metaflow` package exposes its public API from `metaflow/__init__.py`. The key sub-packages are:

```
metaflow/
├── __init__.py           # Public API: FlowSpec, Parameter, decorators, client objects, Runner, Deployer
├── cli.py                # Top-level click CLI (start, check, show, ...)
├── flowspec.py           # FlowSpec, FlowSpecMeta, _FlowState, FlowStateItems
├── decorators.py         # Decorator, StepDecorator, FlowDecorator base classes
├── graph.py              # FlowGraph, DAGNode
├── runtime.py            # NativeRuntime, SpinRuntime, Worker, Task (runtime)
├── task.py               # MetaflowTask
├── parameters.py         # Parameter, parameter context management
├── metaflow_current.py   # current singleton
├── datastore/            # FlowDataStore, TaskDataStore, ContentAddressedStore
├── metadata_provider/    # MetadataProvider base, MetaDatum, heartbeat
├── metaflow_environment.py # MetaflowEnvironment base class
├── extension_support/    # Extension discovery, aliasing, packaging
├── plugins/              # All pluggable backends and decorators
│   ├── __init__.py       # Plugin descriptors and resolution
│   ├── aws/              # Batch, Step Functions, S3
│   ├── argo/             # Argo Workflows
│   ├── kubernetes/       # Kubernetes
│   ├── pypi/             # Conda, PyPI environments
│   ├── uv/               # UV environment
│   ├── cards/            # Card system
│   ├── metadata_providers/ # local, service, spin
│   ├── datastores/       # local, S3, Azure, GCS, spin
│   └── env_escape/       # Cross-interpreter IPC
├── runner/               # Runner, Deployer, NBRunner
└── client/               # Flow, Run, Step, Task, DataArtifact client objects
```

Sources: [metaflow/__init__.py:1-208](), [metaflow/plugins/__init__.py:1-276]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/cli.py](metaflow/cli.py)
- [metaflow/decorators.py](metaflow/decorators.py)
- [metaflow/flowspec.py](metaflow/flowspec.py)
- [metaflow/graph.py](metaflow/graph.py)
- [metaflow/lint.py](metaflow/lint.py)
- [metaflow/runtime.py](metaflow/runtime.py)
- [metaflow/task.py](metaflow/task.py)
- [metaflow/unbounded_foreach.py](metaflow/unbounded_foreach.py)
- [test/core/tests/basic_log.py](test/core/tests/basic_log.py)
- [test/core/tests/basic_tags.py](test/core/tests/basic_tags.py)
- [test/core/tests/basic_unbounded_foreach.py](test/core/tests/basic_unbounded_foreach.py)
- [test/core/tests/current_singleton.py](test/core/tests/current_singleton.py)
- [test/core/tests/detect_segfault.py](test/core/tests/detect_segfault.py)
- [test/core/tests/dynamic_parameters.py](test/core/tests/dynamic_parameters.py)
- [test/core/tests/large_artifact.py](test/core/tests/large_artifact.py)
- [test/core/tests/large_mflog.py](test/core/tests/large_mflog.py)
- [test/core/tests/nested_unbounded_foreach.py](test/core/tests/nested_unbounded_foreach.py)
- [test/core/tests/project_branch.py](test/core/tests/project_branch.py)
- [test/core/tests/project_production.py](test/core/tests/project_production.py)
- [test/core/tests/timeout_decorator.py](test/core/tests/timeout_decorator.py)
- [test/parallel/parallel_test_flow.py](test/parallel/parallel_test_flow.py)

</details>



This document explains the fundamental concepts that define how Metaflow workflows are structured and configured. These core building blocks - FlowSpec, parameters, configurations, included files, and testing framework - provide the foundation for building data science workflows.

For information about execution and orchestration, see [Core Execution Engine](#2). For extensibility through plugins, see [Plugin System](#7).

## FlowSpec: The Foundation Class

Metaflow workflows are defined by inheriting from the `FlowSpec` class and defining steps as methods decorated with `@step`. This class-based model provides the structure for building reproducible data science pipelines.

### FlowSpec Architecture

```mermaid
classDiagram
    class FlowSpec {
        +name: str
        +_graph: FlowGraph
        +_flow_state: Dict
        +index: Optional[int]
        +input: Optional[Any]
        +foreach_stack(): List[Tuple]
        +merge_artifacts(inputs, exclude, include)
        +_get_parameters(): Iterator
        +_set_constants(graph, kwargs, config_options)
    }
    
    class UserFlow {
        +param1: Parameter
        +config1: Config
        +file1: IncludeFile
        +start(): step
        +process(): step
        +end(): step
    }
    
    UserFlow --|> FlowSpec : inherits
```

**Key FlowSpec Capabilities:**
- **Parameter Definition**: Class-level `Parameter`, `Config`, and `IncludeFile` declarations
- **Step Definition**: Methods decorated with `@step` become workflow steps
- **Graph Construction**: Automatically builds DAG from `self.next()` transitions
- **Artifact Management**: Handles data persistence between steps via `self` attributes
- **Execution Context**: Provides access to current state via `index`, `input`, `foreach_stack`

### Step Definition and Flow Structure

```mermaid
graph TB
    subgraph "Flow Definition"
        FlowClass["MyFlow(FlowSpec)"]
        Parameters["param = Parameter(...)"]
        Configs["config = Config(...)"]
        Files["data_file = IncludeFile(...)"]
        Steps["@step methods"]
    end
    
    subgraph "Step Execution Flow"
        start["@step start()"] --> process["@step process()"]
        process --> end["@step end()"]
    end
    
    FlowClass --> Parameters
    FlowClass --> Configs  
    FlowClass --> Files
    FlowClass --> Steps
    Steps --> start
```

**Step Types and Transitions:**
- **Linear**: `self.next(self.next_step)` - single path forward
- **Split**: `self.next(self.step_a, self.step_b)` - parallel branches
- **Join**: Methods with `inputs` parameter - merge parallel branches
- **Foreach**: `self.next(self.step, foreach='data')` - iterate over data

**Sources:** [metaflow/flowspec.py:148-700](), [metaflow/graph.py:162-339]()

## Parameters

Parameters define the input interface for flows, allowing users to pass values and configuration at runtime. The parameter system supports different types of inputs and evaluation strategies.

### Parameter Class Hierarchy

```mermaid
classDiagram
    class Parameter {
        +name: str
        +default: Any
        +type: Type
        +help: str
        +required: bool
        +IS_CONFIG_PARAMETER: bool
        +init(ignore_errors: bool)
        +load_parameter(v): Any
        +option_kwargs(deploy_mode): Dict
    }
    
    class Config {
        +IS_CONFIG_PARAMETER: bool
        +parser: Callable
        +default_value: Any
    }
    
    class IncludeFile {
        +is_text: bool
        +encoding: str
    }
    
    class DeployTimeField {
        +fun: Callable
        +parameter_name: str
        +field: str
        +__call__(deploy_time: bool): Any
    }
    
    class DelayedEvaluationParameter {
        +_name: str
        +_field: str
        +_fun: Callable
        +__call__(return_str: bool): Any
    }
    
    Parameter <|-- Config
    Parameter <|-- IncludeFile
    Parameter --> DeployTimeField : can use
    Parameter --> DelayedEvaluationParameter : converts to
```

### Parameter Types and Usage

| Parameter Type | Purpose | Example |
|---|---|---|
| `Parameter` | Runtime values | `alpha = Parameter('alpha', default=0.5)` |
| `Config` | Complex configuration | `config = Config('config', default='config.json')` |
| `IncludeFile` | File inclusion | `data = IncludeFile('data', default='input.csv')` |

### Parameter Context and Deploy-Time Evaluation

The parameter system supports functions that are evaluated at different times:

```mermaid
graph TB
    subgraph "Parameter Evaluation Timeline"
        Definition["Parameter Definition"]
        ClickProcessing["Click CLI Processing"]
        DeployTime["Deploy-Time Evaluation"]
        Runtime["Runtime Access"]
    end
    
    subgraph "Evaluation Types"
        DeployTimeField["DeployTimeField"]
        DelayedEval["DelayedEvaluationParameter"]
        ParameterContext["ParameterContext"]
    end
    
    Definition --> ClickProcessing
    ClickProcessing --> DeployTime
    DeployTime --> Runtime
    
    DeployTimeField --> DeployTime
    DelayedEval --> ClickProcessing
    ParameterContext --> DeployTime
```

**Parameter Context**: The `ParameterContext` provides deploy-time functions with access to flow metadata:

```python
ParameterContext(
    flow_name=str,
    user_name=str, 
    parameter_name=str,
    logger=Callable,
    ds_type=str,
    configs=Optional[ConfigValue]
)
```

**Deploy-Time Fields**: Functions wrapped in `DeployTimeField` are evaluated when flows are deployed, allowing dynamic parameter values based on deployment context.

**Sources:** [metaflow/parameters.py:108-516](), [metaflow/parameters.py:27-40]()

## IncludeFile: File Inclusion System

The `IncludeFile` parameter type allows workflows to include local files as data inputs. Files are automatically uploaded to the datastore and made available as artifacts in all steps.

### IncludeFile Architecture

```mermaid
classDiagram
    class IncludeFile {
        +name: str
        +is_text: bool
        +encoding: str
        +default: Union[str, Callable]
        +required: bool
        +_eval_default(is_text, encoding, default_path)
        +load_parameter(v): Any
    }
    
    class FilePathClass {
        +_is_text: bool
        +_encoding: str
        +convert(value, param, ctx): DelayedEvaluationParameter
    }
    
    class IncludedFile {
        +_descriptor: Dict[str, Any]
        +size: int
        +decode(name, var_type): Any
    }
    
    class UploaderV2 {
        +file_type: str
        +store(flow_name, path, is_text, encoding, handler, echo)
        +load(descriptor): Any
        +size(descriptor): int
    }
    
    IncludeFile --> FilePathClass : uses
    FilePathClass --> IncludedFile : creates
    IncludedFile --> UploaderV2 : decoded by
```

### File Processing Pipeline

```mermaid
graph TB
    subgraph "File Input Processing"
        LocalFile["Local File Path"]
        Validation["File Validation"]
        DelayedEval["DelayedEvaluationParameter"]
    end
    
    subgraph "Upload Process"
        Compression["Gzip Compression"]
        SHA1["SHA1 Hashing"]
        DatastoreUpload["Datastore Upload"]
        Descriptor["File Descriptor"]
    end
    
    subgraph "Runtime Access"
        IncludedFile["IncludedFile"]
        Decompression["Decompression"]
        Decoding["Text/Binary Decoding"]
        UserData["User Accessible Data"]
    end
    
    LocalFile --> Validation
    Validation --> DelayedEval
    DelayedEval --> Compression
    Compression --> SHA1
    SHA1 --> DatastoreUpload
    DatastoreUpload --> Descriptor
    Descriptor --> IncludedFile
    IncludedFile --> Decompression
    Decompression --> Decoding
    Decoding --> UserData
```

### IncludeFile Configuration

| Parameter | Purpose | Default |
|---|---|---|
| `is_text` | Decode file as text string | `True` |
| `encoding` | Text encoding for decoding | `'utf-8'` |
| `default` | Default file path or function | `None` |
| `required` | Require user to provide file | `False` |

### File Descriptor Format

IncludeFile creates a descriptor that tracks file metadata:

```python
{
    "type": "uploader-v2",
    "sub-type": "uploaded", 
    "url": "s3://bucket/path/sha1hash",
    "is_text": True,
    "encoding": "utf-8",
    "size": 1024
}
```

**Deploy-Time Evaluation**: IncludeFile defaults support deploy-time functions that are evaluated when flows are deployed, enabling dynamic file selection based on deployment context.

**Sources:** [metaflow/includefile.py:233-362](), [metaflow/includefile.py:457-539]()

## Configuration System

Metaflow provides a sophisticated configuration system for managing complex workflow parameters through the `Config` parameter type and configuration expressions.

### Configuration Architecture

```mermaid
classDiagram
    class Config {
        +name: str
        +default: Optional[str]
        +default_value: Optional[Dict]
        +parser: Optional[Callable]
        +IS_CONFIG_PARAMETER: bool
        +load_parameter(v): ConfigValue
        +__getattr__(name): DelayEvaluator
        +__getitem__(key): DelayEvaluator
    }
    
    class ConfigValue {
        +_data: Dict[str, Any]
        +to_dict(): Dict
        +__getattr__(key): Any
        +__getitem__(key): Any
        +keys(): KeysView
    }
    
    class DelayEvaluator {
        +_config_expr: str
        +_access: List[str]
        +__getattr__(name): DelayEvaluator
        +__getitem__(key): DelayEvaluator
        +__call__(): Any
    }
    
    class ConfigInput {
        +_req_configs: Set[str]
        +_defaults: Dict
        +_parsers: Dict
        +process_configs(): Dict[str, ConfigValue]
    }
    
    Config --> ConfigValue : loads to
    Config --> DelayEvaluator : creates
    ConfigInput --> ConfigValue : processes
```

### Configuration Processing Flow

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLIConfig["--config file.json"]
        CLIValue["--config-value name {...}"]
        DefaultFile["Config(default='file.json')"]
        DefaultValue["Config(default_value={...})"]
    end
    
    subgraph "Processing Pipeline"
        ConfigInput["ConfigInput.process_configs()"]
        Parsing["JSON/Custom Parser"]
        Validation["Validation & Merging"]
        FlowState["_FlowState.CONFIGS"]
    end
    
    subgraph "Runtime Access"
        ConfigValue["ConfigValue Objects"]
        DelayEvaluator["DelayEvaluator Expressions"]
        UserCode["User Code Access"]
    end
    
    CLIConfig --> ConfigInput
    CLIValue --> ConfigInput
    DefaultFile --> ConfigInput
    DefaultValue --> ConfigInput
    
    ConfigInput --> Parsing
    Parsing --> Validation
    Validation --> FlowState
    FlowState --> ConfigValue
    FlowState --> DelayEvaluator
    ConfigValue --> UserCode
    DelayEvaluator --> UserCode
```

### Configuration Usage Patterns

| Usage Pattern | Syntax | When Evaluated |
|---|---|---|
| Direct Access | `self.config.database.host` | Runtime |
| Expression | `config_expr("config.timeout * 2")` | Decorator processing |
| Dictionary Unpacking | `**config` | Decorator processing |

### ConfigValue: Immutable Configuration Objects

`ConfigValue` provides dot-notation access to nested configuration dictionaries:

```python
# Configuration: {"database": {"host": "localhost", "port": 5432}}
config = ConfigValue(data)
config.database.host      # "localhost"
config["database"]["port"] # 5432
```

### DelayEvaluator: Deferred Configuration Expressions

`DelayEvaluator` enables configuration expressions in decorators and other contexts where configs aren't directly accessible:

```python
@environment(vars={"DB_HOST": config_expr("config.database.host")})
@step
def process_data(self):
    # Environment variable set from config at execution time
    pass
```

**Configuration Resolution Order:**
1. Command-line `--config-value` options
2. Command-line `--config` file options  
3. Default file path (if file exists)
4. Default value (if no file)
5. Error if required and no value found

**Sources:** [metaflow/user_configs/config_parameters.py:423-541](), [metaflow/user_configs/config_parameters.py:275-421](), [metaflow/user_configs/config_options.py:127-439]()

## Data Flow and Artifacts

Data flows through Metaflow via artifacts - named data objects that are automatically persisted between steps.

```mermaid
graph LR
    subgraph "Step A"
        CodeA["self.data = value"]
        ArtifactA["data artifact"]
    end
    
    subgraph "Datastore"
        Storage["TaskDataStore"]
        Persistence["Serialization"]
    end
    
    subgraph "Step B"  
        ArtifactB["self.data"]
        CodeB["value = self.data"]
    end
    
    CodeA --> ArtifactA
    ArtifactA --> Storage
    Storage --> Persistence
    Persistence --> ArtifactB
    ArtifactB --> CodeB
```

**Artifact Lifecycle:**
1. **Creation**: User assigns values to `self` in step code
2. **Serialization**: Metaflow automatically pickles artifact data
3. **Storage**: Data saved to configured datastore (S3, local filesystem)
4. **Retrieval**: Next step automatically loads artifacts via `self.attribute`
5. **Merging**: Join steps can merge artifacts from multiple branches

**Sources:** [metaflow/flowspec.py:588-700](), [metaflow/task.py:728-730]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADOPTERS.md](ADOPTERS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [devtools/Makefile](devtools/Makefile)
- [devtools/Tiltfile](devtools/Tiltfile)
- [devtools/pick_services.sh](devtools/pick_services.sh)
- [docs/metaflow.svg](docs/metaflow.svg)
- [docs/multicloud.png](docs/multicloud.png)
- [docs/prototype-to-prod.png](docs/prototype-to-prod.png)
- [metaflow/cmd/make_wrapper.py](metaflow/cmd/make_wrapper.py)
- [metaflow/plugins/argo/exit_hooks.py](metaflow/plugins/argo/exit_hooks.py)
- [metaflow/plugins/exit_hook/__init__.py](metaflow/plugins/exit_hook/__init__.py)
- [metaflow/plugins/exit_hook/exit_hook_decorator.py](metaflow/plugins/exit_hook/exit_hook_decorator.py)
- [metaflow/plugins/exit_hook/exit_hook_script.py](metaflow/plugins/exit_hook/exit_hook_script.py)
- [setup.cfg](setup.cfg)

</details>



This page describes how to set up and use the Metaflow local development environment, covering the `metaflow-dev` CLI, the `devtools/Makefile` targets, the Tiltfile service definitions, and the `pick_services.sh` interactive selector. This environment is intended for contributors who need to test Metaflow against a local Kubernetes cluster, S3-compatible storage, or orchestration services.

For information on the broader testing framework, see page [8.3](#8.3). For CI/CD pipeline setup, see page [8.4](#8.4).

---

## Overview

The dev environment is a self-contained local stack defined under `devtools/`. It provisions a Minikube cluster with Helm-deployed services and uses Tilt to manage their lifecycle. A Python wrapper (`metaflow-dev`) bridges the user's terminal to the underlying Makefile.

**Architecture summary:**

```mermaid
flowchart TD
    user["User Terminal"]
    cli["metaflow-dev CLI\nmetaflow/cmd/make_wrapper.py"]
    makefile["devtools/Makefile"]
    pick["devtools/pick_services.sh\n(gum TUI)"]
    tilt["Tilt\ndevtools/Tiltfile"]
    minikube["Minikube Cluster"]
    services["Kubernetes Services\n(Helm charts)"]
    config[".devtools/config_local.json\n.devtools/aws_config"]

    user -->|"metaflow-dev up"| cli
    cli -->|"make -f Makefile up"| makefile
    makefile -->|"invoke"| pick
    pick -->|"SERVICES=..."| makefile
    makefile -->|"tilt up -f Tiltfile"| tilt
    tilt -->|"helm_remote()"| minikube
    minikube --> services
    tilt -->|"generate-configs"| config
```

Sources: [metaflow/cmd/make_wrapper.py:1-79](), [devtools/Makefile:1-348](), [devtools/Tiltfile:1-727](), [devtools/pick_services.sh:1-105]()

---

## The `metaflow-dev` CLI

The `metaflow-dev` command is a thin Python wrapper installed as a console script entry point. Its implementation is in `metaflow/cmd/make_wrapper.py`.

### Makefile Discovery

The `find_makefile()` function resolves the path to `devtools/Makefile` by checking locations in this order:

| Priority | Path Strategy |
|----------|--------------|
| 1 | `sysconfig.get_paths()["data"] / share/metaflow/devtools` |
| 2 | `site.getuserbase() / share/metaflow/devtools` |
| 3 | Adjacent to each `site.getsitepackages()` entry |
| 4 | Editable install: reads `direct_url.json` from package metadata |

Sources: [metaflow/cmd/make_wrapper.py:8-61]()

The `main()` function constructs a `make -f <path>` command, forwarding all CLI arguments verbatim to Make:

```
metaflow-dev up         →  make -f /path/to/devtools/Makefile up
metaflow-dev shell      →  make -f /path/to/devtools/Makefile shell
metaflow-dev down       →  make -f /path/to/devtools/Makefile down
```

Sources: [metaflow/cmd/make_wrapper.py:64-79]()

The `devtools/` directory is included in the package distribution via `MANIFEST.in`:

```
recursive-include devtools *
```

Sources: [MANIFEST.in:6]()

---

## Makefile Targets

The `devtools/Makefile` orchestrates tool installation and lifecycle management. The following versions are pinned:

| Tool | Variable | Version |
|------|----------|---------|
| Helm | `HELM_VERSION` | v3.14.0 |
| Minikube | `MINIKUBE_VERSION` | v1.32.0 |
| Tilt | `TILT_VERSION` | v0.33.11 |
| Gum (TUI) | `GUM_VERSION` | v0.15.2 |

Sources: [devtools/Makefile:14-17]()

### Primary Targets

**`up`** — Full environment startup. Dependencies:

```mermaid
flowchart LR
    up["up"]
    ib["install-brew"]
    cd["check-docker"]
    ic["install-curl"]
    ig["install-gum"]
    sm["setup-minikube"]
    ih["install-helm"]
    st["setup-tilt"]

    up --> ib
    up --> cd
    up --> ic
    up --> ig
    up --> sm
    up --> ih
    up --> st
```

Sources: [devtools/Makefile:170]()

After all prerequisites are satisfied, `up` generates a `.devtools/start.sh` script that:
1. Evaluates `minikube docker-env` to point Docker at Minikube's registry.
2. Runs `pick_services.sh` (or uses `SERVICES_OVERRIDE` if set).
3. Starts `minikube tunnel` in the background.
4. Invokes `tilt up -f Tiltfile` with the selected services via `SERVICES=...`.

Sources: [devtools/Makefile:171-191]()

**`all-up`** — Starts all services by setting `SERVICES_OVERRIDE=all`:

```
SERVICES_OVERRIDE=all make up
```

Sources: [devtools/Makefile:193-195]()

**`shell`** — Opens an interactive shell with Metaflow configured to use the local stack. It:
1. Waits for Tilt session to become available (polls up to 180 seconds).
2. Waits for the `generate-configs` Tilt resource to reach `Ready` state (timeout 300s).
3. Launches a new shell with environment variables:

| Variable | Value |
|----------|-------|
| `METAFLOW_HOME` | `$(DEVTOOLS_DIR)` (`.devtools/`) |
| `METAFLOW_PROFILE` | `local` |
| `AWS_CONFIG_FILE` | `.devtools/aws_config` (if MinIO is enabled) |
| `AWS_SHARED_CREDENTIALS_FILE` | *(cleared)* |
| `AWS_PROFILE` | *(cleared)* |

Sources: [devtools/Makefile:209-263]()

**`down`** — Stops Minikube tunnel, tears down Minikube, removes Tilt binary, and cleans `.devtools/`.

Sources: [devtools/Makefile:197-207]()

**`ui`** — Waits for the `metaflow-ui` Tilt resource to be `Ready`, then opens `http://localhost:3000`.

Sources: [devtools/Makefile:320-343]()

**`dashboard`** — Opens the Minikube dashboard.

Sources: [devtools/Makefile:165-167]()

**`wait-until-ready`** — Used in automation (CI). Waits for Tilt and the `generate-configs` resource to become ready.

Sources: [devtools/Makefile:265-273]()

---

## Service Selection: `pick_services.sh`

When `up` runs without `SERVICES_OVERRIDE`, it calls `devtools/pick_services.sh`. This script uses the `gum` CLI to present an interactive multi-select menu. If no selection is made, all services are deployed.

Available service options:

```
minio
metadata-service
ui
argo-workflows
argo-events
jobset
```

The script outputs a comma-separated list of selected services, which is then passed as the `SERVICES` environment variable to Tilt.

Sources: [devtools/pick_services.sh:15-105]()

---

## Tiltfile Services

`devtools/Tiltfile` defines all Kubernetes resources and generates Metaflow configuration. It reads the `SERVICES` environment variable to determine which components to activate.

### Component Dependency Graph

```mermaid
flowchart TD
    minio["minio"]
    pg["postgresql"]
    ms["metadata-service"]
    ui["ui"]
    aw["argo-workflows"]
    ae["argo-events"]
    js["jobset"]

    ms --> pg
    ui --> pg
    ui --> minio
    ae --> aw
```

Sources: [devtools/Tiltfile:28-36]()

### Component Details

| Component | Helm Chart / Source | Port Forwards | Notes |
|-----------|--------------------|-----------|----|
| `minio` | `charts.min.io/minio` | 9000 (API), 9001 (Console) | Credentials: `rootuser` / `rootpass123`, bucket: `metaflow-test` |
| `postgresql` | `bitnami/postgresql` v12.5.6 | 5432 | Credentials: `metaflow` / `metaflow123` |
| `metadata-service` | `outerbounds/metaflow-service` | 8080 | Image: `public.ecr.aws/outerbounds/metaflow_metadata_service:2.5.0` |
| `ui` | `outerbounds/metaflow-ui` | 3000 (static), 8083 (backend) | UI: `public.ecr.aws/outerbounds/metaflow_ui:v1.3.14` |
| `argo-workflows` | `argoproj/argo-helm` | 2746 | Chart: `0.45.2`, Image: `v3.6.0` |
| `argo-events` | `argoproj/argo-helm` | 12000 (webhook) | Chart: `2.4.8`, Image: `v1.9.2`, EventBus: JetStream |
| `jobset` | GitHub releases manifest | — | Version: `v0.8.2` |

Sources: [devtools/Tiltfile:18-26](), [devtools/Tiltfile:111-725]()

### Configuration Generation

After all selected services are ready, the `generate-configs` local resource runs `write_config_files()`, which writes:

- `.devtools/config_local.json` — Metaflow config JSON (used when `METAFLOW_PROFILE=local`)
- `.devtools/aws_config` — AWS CLI config pointing to MinIO (only when `minio` is enabled)

The generated `config_local.json` accumulates keys from whichever components are active:

```mermaid
flowchart LR
    minio_comp["minio component"]
    pg_comp["postgresql component"]
    ms_comp["metadata-service component"]
    ui_comp["ui component"]
    aw_comp["argo-workflows component"]
    ae_comp["argo-events component"]
    js_comp["jobset component"]
    config["config_local.json"]

    minio_comp -->|"METAFLOW_DEFAULT_DATASTORE\nMETAFLOW_DATASTORE_SYSROOT_S3\nMETAFLOW_KUBERNETES_SECRETS"| config
    ms_comp -->|"METAFLOW_DEFAULT_METADATA\nMETAFLOW_SERVICE_URL\nMETAFLOW_SERVICE_INTERNAL_URL"| config
    ui_comp -->|"METAFLOW_UI_URL"| config
    ae_comp -->|"METAFLOW_ARGO_EVENTS_*"| config
    js_comp -->|"METAFLOW_KUBERNETES_JOBSET_ENABLED"| config
```

Sources: [devtools/Tiltfile:53-64](), [devtools/Tiltfile:163-166](), [devtools/Tiltfile:649-652](), [devtools/Tiltfile:704-706](), [devtools/Tiltfile:552-558](), [devtools/Tiltfile:582]()

---

## Typical Workflows

### Minimal Local S3 Setup

```bash
cd devtools
make up
# Select: minio
# In a new terminal:
metaflow-dev shell
# Now METAFLOW_HOME and AWS credentials point to MinIO
cd test/data/s3
METAFLOW_S3_TEST_ROOT=s3://metaflow-test/test python -m pytest -v
```

### Full Stack (All Services)

```bash
cd devtools
make all-up
# Waits for all services to be ready
metaflow-dev shell
# METAFLOW_PROFILE=local points to .devtools/config_local.json
```

### Open the Metaflow UI

```bash
metaflow-dev ui
# Waits for metaflow-ui Tilt resource, then opens http://localhost:3000
```

### Teardown

```bash
cd devtools
make down
# Kills minikube tunnel, deletes Minikube cluster, removes .devtools/
```

Sources: [devtools/Makefile:170-207](), [CONTRIBUTING.md:386-435]()

---

## MinIO Credentials Reference

When `minio` is selected, the following credentials are configured automatically in `.devtools/aws_config`:

| Setting | Value |
|---------|-------|
| Endpoint | `http://localhost:9000` |
| Access Key ID | `rootuser` |
| Secret Access Key | `rootpass123` |
| Bucket | `metaflow-test` |
| Metaflow S3 root | `s3://metaflow-test/metaflow` |

A Kubernetes Secret named `minio-secret` is also created in the `default` namespace, containing `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and `AWS_ENDPOINT_URL_S3` for use by pods running in Minikube.

Sources: [devtools/Tiltfile:151-171]()

---

## Minikube Configuration

Minikube is started with these defaults (overridable via environment variables):

| Variable | Default |
|----------|---------|
| `MINIKUBE_CPUS` | `4` |
| `MINIKUBE_MEMORY` | `6144` (MB) |
| `MINIKUBE_DISK_SIZE` | `20g` |
| Driver | `docker` |

Minikube's `metrics-server` and `dashboard` addons are enabled automatically on first start.

Sources: [devtools/Makefile:31-34](), [devtools/Makefile:121-144]()

---

# Page: Core Execution Engine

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

# Page: CLI and Flow Execution

# CLI and Flow Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/cli.py](metaflow/cli.py)
- [metaflow/cli_components/run_cmds.py](metaflow/cli_components/run_cmds.py)
- [metaflow/cli_components/step_cmd.py](metaflow/cli_components/step_cmd.py)
- [metaflow/cmd/code/__init__.py](metaflow/cmd/code/__init__.py)
- [metaflow/cmd/main_cli.py](metaflow/cmd/main_cli.py)
- [metaflow/decorators.py](metaflow/decorators.py)
- [metaflow/flowspec.py](metaflow/flowspec.py)
- [metaflow/graph.py](metaflow/graph.py)
- [metaflow/lint.py](metaflow/lint.py)
- [metaflow/metadata_provider/heartbeat.py](metaflow/metadata_provider/heartbeat.py)
- [metaflow/runtime.py](metaflow/runtime.py)
- [metaflow/sidecar/sidecar_worker.py](metaflow/sidecar/sidecar_worker.py)
- [metaflow/task.py](metaflow/task.py)
- [metaflow/tracing/__init__.py](metaflow/tracing/__init__.py)
- [metaflow/tracing/span_exporter.py](metaflow/tracing/span_exporter.py)
- [metaflow/tracing/tracing_modules.py](metaflow/tracing/tracing_modules.py)
- [metaflow/unbounded_foreach.py](metaflow/unbounded_foreach.py)
- [test/cmd/diff/test_metaflow_diff.py](test/cmd/diff/test_metaflow_diff.py)
- [test/core/tests/basic_unbounded_foreach.py](test/core/tests/basic_unbounded_foreach.py)
- [test/core/tests/nested_unbounded_foreach.py](test/core/tests/nested_unbounded_foreach.py)
- [test/parallel/parallel_test_flow.py](test/parallel/parallel_test_flow.py)

</details>



This page documents how Metaflow flows are defined, validated, and executed locally. It covers the CLI command structure, the `FlowSpec` base class and its graph representation, and the two local execution runtimes: `NativeRuntime` (used for `run` and `resume`) and `SpinRuntime` (used for `spin`). For programmatic execution without the CLI, see the Runner API ([3.1](#3.1)). For how individual step tasks are orchestrated once launched, see Task Management ([2.2](#2.2)). For remote execution on platforms like Kubernetes or AWS, see Orchestration Platforms ([4](#4)).

---

## CLI Entry Point and Command Structure

Every Metaflow flow script doubles as its own CLI. When `FlowSpec.__init__` is called with `use_cli=True` (the default when the file is run directly as `__main__`), it invokes `cli.main()`:

[metaflow/flowspec.py:296-316]()

`main()` constructs a `CliState` object and calls the top-level `start` click command:

[metaflow/cli.py:712-749]()

The CLI is built on two layered click constructs defined in `metaflow/cli.py`:

- **`cli`**: an inner `@click.group(cls=LazyGroup)` that holds the core subcommands with lazy loading.
- **`start`**: the outer `@click.command(cls=LazyPluginCommandCollection)` that is the actual entry point, merging `cli` with plugin-contributed commands.

[metaflow/cli.py:122-135]()
[metaflow/cli.py:233-241]()

**CLI Command Hierarchy**

```mermaid
graph TD
    mf_init["FlowSpec.__init__()
    flowspec.py"] --> main_fn["main()
    cli.py:712"]
    main_fn --> start_cmd["start()
    LazyPluginCommandCollection
    cli.py:333"]
    start_cmd --> cli_group["cli
    LazyGroup
    cli.py:122"]
    cli_group --> run_cmd["run()
    run_cmds.py"]
    cli_group --> resume_cmd["resume()
    run_cmds.py"]
    cli_group --> spin_cmd["spin()
    run_cmds.py"]
    cli_group --> step_cmd["step()
    step_cmd.py"]
    cli_group --> spin_step_cmd["spin_step()
    step_cmd.py"]
    cli_group --> init_cmd["init
    init_cmd.py"]
    cli_group --> dump_cmd["dump
    dump_cmd.py"]
    cli_group --> check_cmd["check()
    cli.py:138"]
    cli_group --> show_cmd["show()
    cli.py:165"]
    cli_group --> output_raw_cmd["output_raw()
    cli.py:194"]
    cli_group --> output_dot_cmd["output_dot()
    cli.py:213"]
```

Sources: [metaflow/cli.py:122-135](), [metaflow/cli.py:233-241](), [metaflow/cli_components/run_cmds.py:1-20](), [metaflow/cli_components/step_cmd.py:1-20]()

---

## The `CliState` Object

`CliState` (defined at [metaflow/cli.py:707-709]()) is the shared context object (`ctx.obj`) passed through all Click commands. It starts with just a `flow` attribute, and the `start()` function populates it before any subcommand runs.

| Attribute | Set by | Description |
|---|---|---|
| `flow` | `CliState.__init__` | The `FlowSpec` instance |
| `graph` | `start()` | The `FlowGraph` for the flow |
| `environment` | `start()` | Active `MetaflowEnvironment` |
| `flow_datastore` | `start()` | `FlowDataStore` instance |
| `metadata` | `start()` | Active metadata provider |
| `event_logger` | `start()` | Logging sidecar |
| `monitor` | `start()` | Monitoring sidecar |
| `echo` / `echo_always` | `start()` | Console output functions |
| `logger` | `start()` | Timestamp-prefixed logger |
| `config_options` | `start()` | Resolved user config values |
| `tl_decospecs` | `start()` | Top-level `--with` decospecs |
| `package` | `before_run()` | `MetaflowPackage` code archive |
| `is_spin` | `start()` | True when running `spin` commands |
| `skip_decorators` | `start()` | True when `--skip-decorators` passed |

Sources: [metaflow/cli.py:333-650](), [metaflow/cli_components/run_cmds.py:27-89]()

---

## Top-Level Options and `start()` Initialization

The `start()` function at [metaflow/cli.py:333-650]() runs before any subcommand. Its responsibilities are:

1. **Select infrastructure** — Picks the datastore implementation, metadata provider, environment, event logger, and monitor based on CLI flags (`--datastore`, `--metadata`, `--environment`, etc.).
2. **Resolve configurations** — Processes `--config` / `--config-value` options. For `resume`, it loads config artifacts from the original run instead.
3. **Run flow mutators** — Calls `_process_config_decorators()` on the flow class, which evaluates any user-defined `FlowMutator` and `StepMutator` decorators that modify the flow structure based on config values.
4. **Initialize decorators** — Calls `decorators._init_flow_decorators()` to invoke `flow_init()` on all flow-level decorators.
5. **Initialize the `current` singleton** — Sets flow context so deploy-time parameters can evaluate correctly.
6. **Fall through to `check`** — If no subcommand is specified, runs `check` by default.

The `--mode spin` top-level option switches the metadata provider and datastore to spin-specific implementations (null sidecars, spin metadata, spin datastore), affecting all subsequent command behavior.

Sources: [metaflow/cli.py:333-650]()

---

## Subcommands

### `check`

Validates the flow graph and optionally runs pylint. Calls `_check()` which delegates to `FlowLinter.run_checks()`.

[metaflow/cli.py:138-161]()

### `show`

Prints each step's name, docstring, decorators, and transitions to stdout.

[metaflow/cli.py:164-185]()

### `run`

Defined in [metaflow/cli_components/run_cmds.py:350-429](). Calls `before_run()`, instantiates `NativeRuntime`, calls `persist_constants()`, then `execute()`.

Key options:

| Option | Description |
|---|---|
| `--tag` | Attach metadata tags to the run |
| `--max-workers` | Max parallel task processes (default 16) |
| `--max-num-splits` | Safety limit on foreach splits (default 100) |
| `--max-log-size` | Truncate stdout/stderr beyond this MB threshold |
| `--with` | Attach decorators to all steps at runtime |
| `--namespace` | Override the identity namespace |

### `resume`

Defined in [metaflow/cli_components/run_cmds.py:185-348](). Instantiates `NativeRuntime` with `clone_run_id` set to the origin run. Tasks from the original run that succeeded are cloned; failed or unrun steps are re-executed.

Key options: `--origin-run-id`, `--step-to-rerun` (reruns a specific step and all downstream steps).

### `spin`

Defined in [metaflow/cli_components/run_cmds.py:432-...]() . Instantiates `SpinRuntime` for a single step. Accepts a pathspec of the form `FlowName/run_id/step_name` or `FlowName/run_id/step_name/task_id`.

### `step` (internal)

Defined in [metaflow/cli_components/step_cmd.py:18-182](). An internal command, not intended for direct user invocation. The runtime spawns this as a subprocess for each task. It creates a `MetaflowTask` and calls `run_step()`.

### `spin-step` (internal)

Defined in [metaflow/cli_components/step_cmd.py:185-...]() . The internal subprocess command invoked by `SpinRuntime`, analogous to `step` but for spin execution.

Sources: [metaflow/cli_components/run_cmds.py:1-600](), [metaflow/cli_components/step_cmd.py:1-340]()

---

## FlowSpec: The Flow Definition Class

`FlowSpec` is the base class all user flows inherit from. Its metaclass `FlowSpecMeta` does most of the structural work at class-definition time.

**Class Relationship Diagram**

```mermaid
classDiagram
    class FlowSpecMeta {
        "__init__(cls, name, bases, attrs)"
        "_init_attrs(cls)"
        "_init_graph(cls)"
    }
    class _FlowState {
        "_self_data: dict"
        "_merged_data: dict"
        "_inherited: dict"
        "__getitem__(key)"
        "__setitem__(key, value)"
    }
    class FlowSpec {
        "name: str"
        "_datastore: TaskDataStore"
        "_transition: tuple"
        "_flow_state: _FlowState [class]"
        "_graph: FlowGraph [class]"
        "_steps: list [class]"
        "next(*steps, foreach, num_parallel, condition)"
        "merge_artifacts(inputs, include, exclude)"
        "foreach_stack() -> list[ForeachFrame]"
        "index -> int"
        "input -> Any"
        "_set_constants(graph, kwargs, config_options)"
        "_process_config_decorators(config_options)"
        "_get_parameters() -> generator"
    }
    class FlowGraph {
        "name: str"
        "nodes: dict[str, DAGNode]"
        "sorted_nodes: list[str]"
        "doc: str"
        "_create_nodes(flow)"
        "_traverse_graph()"
        "_postprocess()"
        "output_steps() -> tuple"
        "output_dot() -> str"
    }
    class DAGNode {
        "name: str"
        "type: str"
        "out_funcs: list[str]"
        "in_funcs: set[str]"
        "decorators: list"
        "wrappers: list"
        "foreach_param: str"
        "parallel_foreach: bool"
        "num_parallel: int"
        "split_parents: list"
        "matching_join: str"
        "is_inside_foreach: bool"
        "switch_cases: dict"
        "condition: str"
    }
    FlowSpecMeta --> FlowSpec : "metaclass"
    FlowSpec *-- "_FlowState" : "_flow_state"
    FlowSpec --> FlowGraph : "_graph"
    FlowGraph *-- DAGNode : "nodes"
```

Sources: [metaflow/flowspec.py:81-263](), [metaflow/graph.py:49-252](), [metaflow/graph.py:255-403]()

### `FlowSpecMeta` and `_FlowState`

`FlowSpecMeta.__init__` ([metaflow/flowspec.py:167-257]()) runs when a user class is defined. It:

1. Constructs `_FlowState` keyed by `FlowStateItems` enum values.
2. Walks `cls.__mro__` to inherit flow-level decorators and mutators from parent classes.
3. Calls `_init_graph()` to parse the class into a `FlowGraph`.

`_FlowState` ([metaflow/flowspec.py:89-163]()) is a dict-like that merges `_self_data` (the current class's own state) with `_inherited` (aggregated from base classes). Some keys (`CONFIGS`, `CACHED_PARAMETERS`, `SET_CONFIG_PARAMETERS`) are non-inheritable.

`FlowStateItems` enum values:

| Key | Type | Description |
|---|---|---|
| `FLOW_MUTATORS` | `list` | `FlowMutator` instances |
| `FLOW_DECORATORS` | `dict[str, list]` | Flow-level decorator instances keyed by name |
| `CONFIGS` | `dict` | Config parameter name → (value, plain_flag) |
| `CACHED_PARAMETERS` | `list` or `None` | Cached result of `_get_parameters()` |
| `SET_CONFIG_PARAMETERS` | `list` | Config params that have been evaluated |

### `FlowSpec.next()` and Transition Rules

Each step must call `self.next()` as its last statement. The `FlowGraph` parser reads this call statically from the AST. The `next()` method at runtime sets `self._transition` to `(next_steps, foreach_var)` which is read by the runtime after step execution.

Step transition types are determined by the signature of the `self.next()` call:

| Pattern | Node `type` | Description |
|---|---|---|
| `self.next(self.a)` from `start` | `"start"` | First step |
| `self.next(self.a)` (1 arg, `self` only) | `"linear"` | Single successor |
| `self.next(self.a, self.b, ...)` | `"split"` | Static fan-out |
| `self.next(self.a, foreach='var')` | `"foreach"` | Dynamic fan-out over iterable |
| `self.next(self.a, num_parallel=N)` | `"foreach"` (parallel) | Multi-node parallel step |
| `self.next({...}, condition='var')` | `"split-switch"` | Conditional routing |
| step with `(self, inputs)` args | `"join"` | Merge branches |
| no `self.next()` | `"end"` | Terminal step |

Sources: [metaflow/graph.py:139-224](), [metaflow/flowspec.py:266-320]()

---

## Flow Graph Construction

`FlowGraph` ([metaflow/graph.py:255-...]()) parses the flow class at definition time:

1. **`_create_nodes()`** — Iterates `dir(flow)` looking for callables with `is_step=True`. For each, it reads the source and parses the AST with `ast.parse()`, constructing a `DAGNode`.
2. **`_traverse_graph()`** — Does a depth-first traversal from `"start"`, populating `in_funcs`, `split_parents`, `split_branches`, `matching_join`, and building `sorted_nodes` (topological order).
3. **`_postprocess()`** — Marks nodes where `is_inside_foreach=True`.

`DAGNode._parse()` ([metaflow/graph.py:139-224]()) inspects the AST of the function body to extract the `self.next()` call and classify the node type.

The graph is accessible at `FlowSpec._graph` (class attribute) and `CliState.graph`. It supports subscript access (`graph["step_name"]`), containment checks, and iteration.

Sources: [metaflow/graph.py:255-403]()

---

## Flow Validation

`FlowLinter` ([metaflow/lint.py:10-45]()) runs a series of static checks on the `FlowGraph`. The `linter` singleton in `lint.py` collects checks via the `@linter.check` decorator, each optionally gated by requirement flags.

Checks performed (from [metaflow/lint.py:48-...]()]):

| Check function | What it verifies |
|---|---|
| `check_reserved_words` | Step names don't use reserved words (`name`, `next`, `input`, `index`, `cmd`) |
| `check_basic_steps` | Flow has both `start` and `end` steps |
| `check_that_end_is_end` | `end` has no `self.next()` and is not a join |
| `check_step_names` | Names are lowercase alphanumeric + underscores only |
| `check_num_args` | Steps take 1 arg (`self`) or 2 args (`self`, `inputs` for joins) |
| `check_static_transitions` | All non-end steps have a `self.next()` call |
| `check_valid_transitions` | `self.next()` uses a supported pattern |
| `check_unknown_transitions` | All referenced step names exist |
| `check_for_acyclicity` | No cycles (except `split-switch` self-loops for recursion) |
| `check_for_orphans` | All steps are reachable from `start` |
| `check_split_join_balance` | Every split has a matching join |
| `check_switch_splits` | Switch nodes have ≥ 2 branches and a condition variable |

`linter.run_checks(graph)` is called by `_check()` in `cli.py`, which is invoked by the `check` command and also at the start of `run`/`resume`/`spin` via `before_run()`.

Sources: [metaflow/lint.py:1-350](), [metaflow/cli.py:653-687]()

---

## NativeRuntime: Local Flow Execution

`NativeRuntime` ([metaflow/runtime.py:344-...]()) is the local execution engine used by `run` and `resume`. It manages the scheduling of tasks as subprocesses and handles the resume-clone logic.

**NativeRuntime Execution Flow**

```mermaid
sequenceDiagram
    participant run_cmds
    participant NativeRuntime
    participant MetadataProvider
    participant Worker
    participant step_subprocess as "step subprocess"

    run_cmds->>NativeRuntime: "__init__(flow, graph, ...)"
    NativeRuntime->>MetadataProvider: "new_run_id()"
    MetadataProvider-->>NativeRuntime: "run_id"
    run_cmds->>NativeRuntime: "persist_constants()"
    Note over NativeRuntime: "Saves _parameters task (params, constants, graph_info)"
    run_cmds->>NativeRuntime: "execute()"
    NativeRuntime->>NativeRuntime: "_queue_push('start', input_paths=[])"
    loop "poll loop"
        NativeRuntime->>Worker: "launch(task)"
        Worker->>step_subprocess: "python flow.py step step_name --run-id --task-id --input-paths"
        step_subprocess-->>Worker: "stdout/stderr fds"
        NativeRuntime->>Worker: "read_logline(fd)"
        Worker-->>NativeRuntime: "task completion"
        NativeRuntime->>NativeRuntime: "_queue_next_steps(step_name, transition)"
    end
```

Sources: [metaflow/runtime.py:344-500](), [metaflow/cli_components/run_cmds.py:350-429]()

### Constructor

[metaflow/runtime.py:344-456]()

Key state initialized:

| Field | Description |
|---|---|
| `_run_id` | New run ID from metadata (or provided for resume) |
| `_active_tasks` | `{step_name: [running, done], 0: total_running}` |
| `_unprocessed_steps` | Set of all step names not yet done |
| `_run_queue` | List of pending tasks to launch |
| `_poll` | `procpoll` object monitoring subprocess file descriptors |
| `_workers` | `{fd: Worker}` mapping |
| `_finished` | `{(step, foreach_tuple, iter_tuple): pathspec}` |
| `_is_cloned` | `{pathspec: bool}` |
| `_clone_run_id` | Original run ID when resuming |
| `_origin_ds_set` | `TaskDataStoreSet` prefetching origin run data for resume |
| `_steps_to_rerun` | Set of step names to rerun (and all their descendants) |

If `clone_run_id` is provided, the constructor prefetches the origin run's full DAG using `TaskDataStoreSet` with `PREFETCH_DATA_ARTIFACTS`:

```
PREFETCH_DATA_ARTIFACTS = [
    "_foreach_stack", "_iteration_stack", "_task_ok",
    "_transition", "_control_mapper_tasks", "_control_task_is_mapper_zero"
]
```

[metaflow/runtime.py:72-79]()

### `persist_constants()`

[metaflow/runtime.py:498-503]()

Creates a special `_parameters` task that persists:
- All `Parameter` values (from CLI args)
- Class-level constants
- The `_graph_info` dict (DAG structure, decorators, extensions)

This is the first task in every run; all subsequent tasks read their initial parameter values from it.

### `execute()`

[metaflow/runtime.py:749-...]()

The main scheduling loop:
1. Pushes pre-cloned tasks from resume into `_run_queue`.
2. Enters a poll loop that alternates between launching queued tasks as `Worker` subprocesses and polling for output/completion.
3. When a task finishes, reads the `_transition` artifact from the task's datastore to determine which steps to schedule next.
4. Handles foreach splits by creating N tasks for each element; join steps wait until all N predecessors are done.
5. Respects `--max-workers` and `--max-num-splits` limits.

### Resume Logic

When `clone_run_id` is set, `clone_original_run()` ([metaflow/runtime.py:614-746]()) is called before `execute()`. It:

1. Iterates all tasks in `_origin_ds_set`.
2. For tasks with `_task_ok=True` that are not in `_steps_to_rerun`, calls `clone_task_helper()` to copy their metadata and datastore content to the new run.
3. Uses a `ThreadPoolExecutor` for parallel cloning.
4. Records cloned tasks in `_finished` and `_is_cloned`.

Tasks that could not be cloned (failed, not run, or in `_steps_to_rerun`) fall through to the normal `execute()` path.

Sources: [metaflow/runtime.py:344-750]()

---

## SpinRuntime: Single-Step Execution

`SpinRuntime` ([metaflow/runtime.py:97-342]()) runs a single step against a previous run's state, without creating a full new run. It is designed for fast iteration on a single step during development.

**SpinRuntime Execution Flow**

```mermaid
sequenceDiagram
    participant spin_cmd as "spin() run_cmds.py"
    participant SpinRuntime
    participant MetaflowClient as "Task (client API)"
    participant FlowDataStore
    participant Worker

    spin_cmd->>SpinRuntime: "__init__(flow, graph, step_func, spin_pathspec, ...)"
    SpinRuntime->>MetaflowClient: "Task(spin_pathspec)"
    MetaflowClient-->>SpinRuntime: "task (metadata: ds-type, ds-root)"
    SpinRuntime->>FlowDataStore: "FlowDataStore(orig_datastore_impl)"
    Note over SpinRuntime: "Sets up FileBlobCache and TaskMetadataCache"
    SpinRuntime->>SpinRuntime: "metadata.new_run_id()"
    spin_cmd->>SpinRuntime: "execute()"
    SpinRuntime->>SpinRuntime: "input_paths (from parent tasks)"
    SpinRuntime->>Worker: "Worker(task, config_file, orig_flow_datastore, ...)"
    Worker-->>SpinRuntime: "stdout/stderr fds"
    SpinRuntime->>SpinRuntime: "_launch_and_monitor_task()"
    Note over SpinRuntime: "Polls fds until completion"
```

Sources: [metaflow/runtime.py:97-342](), [metaflow/cli_components/run_cmds.py:432-600]()

### Constructor

[metaflow/runtime.py:97-215]()

Key initialization steps:
1. Resolves `spin_pathspec` to a `Task` object. Accepts 3-part (`flow/run/step`) or 4-part (`flow/run/step/task_id`) pathspecs.
2. Reads `ds-type` and `ds-root` from task metadata to reconstruct the original `FlowDataStore`.
3. Sets up a `FileCache`, `FileBlobCache`, and `TaskMetadataCache` on the original datastore for efficient artifact reads.
4. Creates a new `run_id` for the spin execution.
5. Validates that no disallowed decorators are present (`SPIN_DISALLOWED_DECORATORS`).
6. Calls `runtime_init()` on whitelisted decorators only.

### Decorator Whitelist

`SpinRuntime` only applies decorators whose names start with a prefix in `SPIN_ALLOWED_DECORATORS`. Decorators in `SPIN_DISALLOWED_DECORATORS` raise an exception. The `--skip-decorators` flag disables all decorators.

The `whitelist_decorators` property ([metaflow/runtime.py:253-265]()) filters `step_func.decorators` accordingly.

### `execute()`

[metaflow/runtime.py:285-341]()

1. Dumps config values to a temp file.
2. Resolves `input_paths` from the original task's parent tasks (or from `_parameters` for the `start` step).
3. Creates a single `Task` object and `Worker`.
4. Uses `procpoll` to monitor the worker's file descriptors until the subprocess exits.
5. Calls `runtime_finished()` on whitelisted decorators.

The subprocess spawned is `python flow.py spin-step <step_name>`, handled by `spin_step()` in [metaflow/cli_components/step_cmd.py:185-...]().

Sources: [metaflow/runtime.py:97-342]()

---

## Worker Subprocesses and the `step` / `spin-step` Commands

Both runtimes dispatch individual task executions as subprocesses. The `Worker` class in `runtime.py` builds and spawns the subprocess command. It sets:

- `--run-id` and `--task-id` for this execution
- `--input-paths` as a compressed list of upstream task pathspecs
- `--split-index` for foreach tasks
- `--retry-count` and `--max-user-code-retries`
- `--clone-only` for resume clone tasks
- Top-level options (datastore, metadata, environment, decorators) forwarded from the parent process

The subprocess invokes the same flow script via the `step` or `spin-step` subcommand, which constructs a `MetaflowTask` and calls `run_step()`. This is covered in detail in [Task Management (2.2)](#2.2).

**Command Dispatch Overview**

```mermaid
graph LR
    NR["NativeRuntime.execute()
    runtime.py"] --> W1["Worker.__init__()
    runtime.py"]
    SR["SpinRuntime.execute()
    runtime.py"] --> W2["Worker.__init__()
    runtime.py"]
    W1 --> SP1["subprocess
    flow.py step step_name
    step_cmd.py:step()"]
    W2 --> SP2["subprocess
    flow.py spin-step step_name
    step_cmd.py:spin_step()"]
    SP1 --> MFT1["MetaflowTask.run_step()
    task.py"]
    SP2 --> MFT2["MetaflowTask.run_step()
    task.py"]
```

Sources: [metaflow/runtime.py:344-750](), [metaflow/cli_components/step_cmd.py:18-340](), [metaflow/task.py:38-600]()

---

# Page: Task Management

# Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/cli.py](metaflow/cli.py)
- [metaflow/decorators.py](metaflow/decorators.py)
- [metaflow/flowspec.py](metaflow/flowspec.py)
- [metaflow/runtime.py](metaflow/runtime.py)
- [metaflow/task.py](metaflow/task.py)

</details>



This document covers the core components responsible for managing individual task execution within Metaflow workflows. Task management encompasses task lifecycle orchestration, execution context initialization, metadata handling, and runtime coordination. For information about flow-level execution and CLI interfaces, see [CLI and Flow Execution](#2.1). For details about the client API for accessing completed tasks, see [Client API](#2.4).

## Core Task Components

The task management system is built around two primary classes that work together to handle task execution:

### MetaflowTask Class

The `MetaflowTask` class serves as the core execution engine for individual steps within a flow. Located in [metaflow/task.py:37-62](), this class prepares a FlowSpec instance for execution of a single step and manages the complete task lifecycle.

```mermaid
graph TD
    FlowSpec["FlowSpec Instance"] --> MetaflowTask["MetaflowTask"]
    FlowDatastore["FlowDatastore"] --> MetaflowTask
    Metadata["MetadataProvider"] --> MetaflowTask
    Environment["Environment"] --> MetaflowTask
    
    MetaflowTask --> run_step["run_step()"]
    MetaflowTask --> clone_only["clone_only()"]
    
    run_step --> init_data["_init_data()"]
    run_step --> init_foreach["_init_foreach()"]
    run_step --> init_parameters["_init_parameters()"]
    run_step --> exec_step["_exec_step_function()"]
```

**Core Task Execution Components**

Sources: [metaflow/task.py:37-60]()

### Task Wrapper Class

The `Task` class in the runtime system acts as a higher-level wrapper that coordinates task execution, manages subprocess communication, and handles task state transitions within the broader workflow execution context. This class is defined within the `NativeRuntime` class and manages the execution lifecycle of individual tasks.

```mermaid
graph LR
    NativeRuntime["NativeRuntime"] --> _new_task["_new_task()"]
    _new_task --> Task["Task (runtime wrapper)"]
    Task --> run_step["MetaflowTask.run_step()"]
    Task --> clone_only["MetaflowTask.clone_only()"]
    Task --> TaskDataStore["task_datastore"]
    
    Task --> subprocess["Subprocess Management"]
    subprocess --> logs["Log Collection via procpoll"]
    subprocess --> monitoring["Process Monitoring"]
    TaskDataStore --> persistence["Data Persistence"]
    TaskDataStore --> cloning["Task Cloning via clone_task_helper"]
```

**Runtime Task Management Architecture**

Sources: [metaflow/runtime.py:191-225](), [metaflow/runtime.py:77-190]()

## Task Lifecycle

### Task Creation and Registration

Tasks are created through the metadata provider system, which assigns unique identifiers and registers task metadata:

| Phase | Component | Key Methods | Purpose |
|-------|-----------|-------------|---------|
| ID Generation | `MetadataProvider` | `new_task_id()`, `register_task_id()` | Create unique task identifiers |
| Runtime Setup | `NativeRuntime` | `_new_task()` | Initialize task wrapper with execution context |
| Execution Prep | `MetaflowTask` | `__init__()` | Prepare task execution environment |

The task creation process begins when `NativeRuntime._new_task()` is called, which creates a `Task` instance with the appropriate execution context including datastore, metadata provider, and environment configuration.

Sources: [metaflow/runtime.py:191-225]()

### Task Execution Flow

The complete task execution process follows a structured sequence managed by `MetaflowTask.run_step()`:

```mermaid
sequenceDiagram
    participant Runtime as "NativeRuntime"
    participant Task as "Task"
    participant MetaflowTask as "MetaflowTask"
    participant Decorators as "Step Decorators"
    participant DataStore as "TaskDataStore"
    
    Runtime->>Task: launch task
    Task->>MetaflowTask: run_step()
    MetaflowTask->>MetaflowTask: _init_data()
    MetaflowTask->>MetaflowTask: _init_foreach()
    MetaflowTask->>MetaflowTask: _init_parameters()
    
    loop For each decorator
        MetaflowTask->>Decorators: task_pre_step()
        MetaflowTask->>Decorators: task_decorate()
    end
    
    MetaflowTask->>MetaflowTask: _exec_step_function()
    
    loop For each decorator
        MetaflowTask->>Decorators: task_post_step()
    end
    
    MetaflowTask->>DataStore: persist()
    MetaflowTask->>DataStore: done()
    
    loop For each decorator
        MetaflowTask->>Decorators: task_finished()
    end
```

**Task Execution Sequence**

Sources: [metaflow/task.py:456-784]()

## Task Execution Context

### Parameter and Data Initialization

Task execution requires careful initialization of the execution context, including parameters, input data, and foreach state management.

#### Parameter Handling

The `_init_parameters()` method processes both user-defined parameters and class-level constants, making them available as read-only properties on the flow instance:

- Parameter values are loaded from the parameter datastore
- Class variables are converted to read-only properties  
- Graph information is passed down through the execution chain

Sources: [metaflow/task.py:147-207]()

#### Input Data Management

The `_init_data()` method handles input data initialization with optimizations for different scenarios:

- Single input: Direct datastore initialization
- Multiple inputs (>4): Parallelized initialization using `TaskDataStoreSet`
- Prefetching: Optimized data loading for foreach operations

Sources: [metaflow/task.py:209-251]()

### Foreach State Management

The `_init_foreach()` method manages the complex state transitions in foreach operations:

| Scenario | Action | State Change |
|----------|--------|--------------|
| `start` step | Initialize empty stack | `_foreach_stack = []` |
| After split | Push new frame | Append `ForeachFrame` to stack |
| Join step | Pop topmost frame | Remove last frame from stack |
| Linear propagation | Maintain stack | Copy stack from input |

The foreach stack maintains execution context through nested iterations, storing variable names, split indices, and values for each nesting level.

Sources: [metaflow/task.py:253-355]()

## Runtime Task Management

### Task Scheduling and Queuing

The `NativeRuntime` class manages task execution through a sophisticated queuing and polling system:

```mermaid
graph TD
    run_queue["_run_queue"] --> launch_workers["_launch_workers()"]
    launch_workers --> active_tasks["_active_tasks"]
    active_tasks --> poll_workers["_poll_workers()"]
    poll_workers --> finished_tasks["finished tasks"]
    finished_tasks --> queue_tasks["_queue_tasks()"]
    queue_tasks --> run_queue
    
    subgraph "Task States"
        queued["Queued"]
        running["Running"]
        finished["Finished"]
        cloned["Cloned"]
    end
    
    queued --> running
    running --> finished
    finished --> cloned
```

**Task State Management in NativeRuntime**

Sources: [metaflow/runtime.py:477-599]()

### Task Cloning and Resume

Task cloning enables efficient resume operations by copying successful task results rather than re-executing them:

#### Clone Decision Logic

- Tasks are eligible for cloning if all input tasks were also cloned
- The `_steps_to_rerun` set excludes specific steps from cloning
- UBF (Unbounded Foreach) tasks have special cloning rules based on control task completion

#### Clone Execution

The `clone_task()` method in `NativeRuntime` handles the cloning process:
1. Generate task object if needed
2. Update runtime state mappings
3. Call `clone_task_helper()` to perform actual data/metadata copying
4. Mark task as cloned in runtime state

Sources: [metaflow/runtime.py:286-345](), [metaflow/runtime.py:346-476]()

## Metadata and Monitoring

### Task Metadata Registration

Task execution generates extensive metadata through the `MetadataProvider` system:

| Metadata Type | Examples | Purpose |
|---------------|----------|---------|
| Execution Info | `attempt`, `origin-run-id`, `ds-type` | Track execution context |
| Foreach Context | `foreach-stack`, `foreach-execution-path` | Maintain iteration state |
| System Info | `attempt_ok`, `ds-root` | Record system state |
| Tracing | `otel-trace-id` | Enable distributed tracing |

Sources: [metaflow/task.py:483-596]()

### Heartbeat and Monitoring

Tasks maintain heartbeats during execution to indicate liveness:
- Run-level heartbeats for overall workflow monitoring
- Task-level heartbeats for individual task monitoring  
- Automatic heartbeat termination on task completion

The monitoring system integrates with configurable monitor sidecars for metrics collection and system observability.

Sources: [metaflow/task.py:649-684]()

## Error Handling and Retries

### Exception Management

Task execution includes comprehensive exception handling through decorator integration:

```mermaid
graph TD
    user_code["User Step Function"] --> exception{Exception?}
    exception -->|Yes| decorators["Decorator Exception Handlers"]
    decorators --> handled{Handled?}
    handled -->|Yes| task_ok["_task_ok = True"]
    handled -->|No| task_failed["_task_ok = False"]
    exception -->|No| task_success["_task_ok = True"]
    
    task_failed --> persist_state["Persist State"]
    task_ok --> persist_state
    task_success --> persist_state
```

**Task Exception Handling Flow**

### Retry Mechanisms

Task retries are managed at multiple levels:
- Maximum attempts enforced by `MAX_ATTEMPTS` configuration
- Retry count tracked in metadata and attempt IDs
- Decorator-level retry logic for specific failure types
- Runtime-level task requeue for transient failures

The `attempt_ok` metadata field records the final success/failure state for each attempt, enabling accurate task status determination across retries.

Sources: [metaflow/task.py:686-753](), [metaflow/task.py:394-400]()

---

# Page: Parameters and Configuration

# Parameters and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/includefile.py](metaflow/includefile.py)
- [metaflow/parameters.py](metaflow/parameters.py)
- [metaflow/plugins/parsers.py](metaflow/plugins/parsers.py)
- [metaflow/runner/click_api.py](metaflow/runner/click_api.py)
- [metaflow/user_configs/config_options.py](metaflow/user_configs/config_options.py)
- [metaflow/user_configs/config_parameters.py](metaflow/user_configs/config_parameters.py)
- [metaflow/user_decorators/mutable_flow.py](metaflow/user_decorators/mutable_flow.py)
- [test/core/metaflow_test/__init__.py](test/core/metaflow_test/__init__.py)
- [test/core/metaflow_test/cli_check.py](test/core/metaflow_test/cli_check.py)
- [test/core/metaflow_test/formatter.py](test/core/metaflow_test/formatter.py)
- [test/core/metaflow_test/metadata_check.py](test/core/metaflow_test/metadata_check.py)
- [test/core/tests/basic_include.py](test/core/tests/basic_include.py)
- [test/core/tests/constants.py](test/core/tests/constants.py)
- [test/unit/configs/flows/config_plain_flow.py](test/unit/configs/flows/config_plain_flow.py)

</details>



This document covers Metaflow's parameter and configuration system, which enables flows to accept runtime inputs and configuration data. The system provides simple command-line parameters via `Parameter`, file-based inclusion via `IncludeFile`, and immutable deploy-time configuration via `Config`. All three integrate with Click for CLI generation, support deploy-time evaluation, and are exposed programmatically through the Runner API.

For CLI command processing context, see page 2.1. For the programmatic Runner and Deployer APIs, see page 3.1.

## Core Parameter System

The parameter system is built around the `Parameter` class, which defines user-visible parameters that can be passed to flows via command line arguments or programmatic APIs.

### Parameter Class Architecture

**Class hierarchy and key relationships in `metaflow/parameters.py`**

```mermaid
graph TB
    subgraph "metaflow/parameters.py"
        Parameter["Parameter\n(class, line 276)"]
        DeployTimeField["DeployTimeField\n(class, line 108)"]
        DelayedEvaluationParameter["DelayedEvaluationParameter\n(class, line 250)"]
        ParameterContext["ParameterContext\n(NamedTuple, line 30)"]
        JSONTypeClass["JSONTypeClass\n(click.ParamType, line 89)"]
        add_custom_parameters["add_custom_parameters()\n(decorator, line 497)"]
        current_flow["current_flow\n(thread-local, line 50)"]
    end

    Parameter -- "wraps callable default in" --> DeployTimeField
    Parameter -- "type field uses" --> JSONTypeClass
    DeployTimeField -- "receives" --> ParameterContext
    add_custom_parameters -- "reads from" --> current_flow
    add_custom_parameters -- "creates click.Option per" --> Parameter
```

**`Parameter.__init__` and `Parameter.init()`**

`Parameter` has a two-phase construction:

- `__init__` ([metaflow/parameters.py:329-360]()) stores raw arguments without resolving config references.
- `init()` ([metaflow/parameters.py:362-452]()) is called later, once the flow context and configs are available. It resolves `DelayEvaluator` references in kwargs, validates types, checks reserved names, and wraps callable defaults in `DeployTimeField`.

The `IS_CONFIG_PARAMETER = False` class flag distinguishes `Parameter` from its `Config` subclass.

**Supported types**

| Type | Source | Notes |
|------|--------|-------|
| `str` | Default | Used when no type or default is given |
| `int` | Inferred or explicit | |
| `float` | Inferred or explicit | |
| `bool` | Inferred or explicit | |
| `JSONType` | `JSONTypeClass` instance | Accepts any JSON-serializable value; exposed as `metaflow.JSONType` |

Type is inferred from `default` if not explicitly given, via `_get_type()` ([metaflow/parameters.py:476-483]()).

Reserved parameter names that cause an error: `params`, `with`, `tag`, `namespace`, `obj`, `tags`, `decospecs`, `run-id-file`, `max-num-splits`, `max-workers`, `max-log-size`, `user-namespace`, `run-id`, `task-id`, `runner-attribute-file`.

The `separator` keyword splits a string parameter value into a list. Only valid for `str`-typed parameters.

Sources: [metaflow/parameters.py:276-494]()

### Parameter Processing Flow

**From flow class definition to CLI option**

```mermaid
graph LR
    FlowDef["FlowSpec subclass\n(Parameter as class attr)"] --> flow_context["flow_context(flow_cls)\nparameters.py:53"]
    flow_context --> current_flow["current_flow\n(thread-local stack)\nparameters.py:50"]
    current_flow --> _get_parameters["FlowSpec._get_parameters()"]
    _get_parameters --> add_custom_parameters["add_custom_parameters(deploy_mode)\nparameters.py:497"]
    add_custom_parameters --> click_Option["click.Option per Parameter\n(--param-name)"]
    click_Option --> click_CLI["Click CLI invocation"]
    click_CLI --> _set_constants["FlowSpec._set_constants()\n(calls DelayedEvaluationParameter)"]
    _set_constants --> StepExecution["Step self.param_name"]
```

**Thread-local flow context**

`current_flow` ([metaflow/parameters.py:50]()) is a `threading.local` that holds `flow_cls_stack`, a list used as a stack. `flow_context()` ([metaflow/parameters.py:53-73]()) is a context manager that pushes/pops the `FlowSpec` class, enabling nested invocations (e.g. from the Runner) to each resolve the correct flow's parameters independently. `replace_flow_context()` ([metaflow/parameters.py:79-86]()) is used after config decorators may have replaced the flow class.

`add_custom_parameters(deploy_mode=False)` ([metaflow/parameters.py:497-519]()) reads `current_flow.flow_cls`, iterates `_get_parameters()`, skips `IS_CONFIG_PARAMETER=True` entries, and inserts a `click.Option` for each `Parameter`.

Sources: [metaflow/parameters.py:45-74](), [metaflow/parameters.py:497-519]()

## IncludeFile

`IncludeFile` ([metaflow/includefile.py:234]()) is a `Parameter` subclass that reads its value from a local file path instead of a direct value. The file contents are uploaded to the datastore and stored as a read-only artifact available in all steps.

### IncludeFile Processing

**Upload and access flow for IncludeFile**

```mermaid
graph LR
    UserCLI["--param-name /path/to/file\n(CLI)"] --> FilePathClass["FilePathClass.convert()\nincludefile.py:105"]
    FilePathClass -- "valid local path" --> DelayedEvaluationParameter["DelayedEvaluationParameter\nparameters.py:250"]
    FilePathClass -- "already-uploaded JSON blob" --> IncludedFile["IncludedFile\nincludefile.py:58"]
    DelayedEvaluationParameter -- "called in _set_constants" --> UploaderV2["UploaderV2.store()\nincludefile.py:492"]
    UploaderV2 -- "gzip + SHA1 + put to datastore" --> StoredURL["URL in datastore"]
    StoredURL --> IncludedFile2["IncludedFile(descriptor)"]
    IncludedFile2 --> load_parameter["IncludeFile.load_parameter()\nincludefile.py:345"]
    load_parameter -- "optional parser" --> ArtifactValue["artifact value in step"]
```

Key classes and their roles:

| Class / Object | File | Role |
|---|---|---|
| `IncludeFile` | `includefile.py:234` | `Parameter` subclass; declares the parameter |
| `FilePathClass` | `includefile.py:98` | Click `ParamType`; validates path and produces `DelayedEvaluationParameter` |
| `DelayedEvaluationParameter` | `parameters.py:250` | Defers upload until `_set_constants` is called |
| `IncludedFile` | `includefile.py:58` | Thin wrapper around the stored descriptor dict |
| `UploaderV2` | `includefile.py:478` | Stores file as gzip to datastore; records size |
| `UploaderV1` | `includefile.py:386` | Older uploader; `UploaderV2` delegates storage to it |

**Two-phase delay**

`FilePathClass.convert()` does not immediately upload. It returns a `DelayedEvaluationParameter` whose `__call__` performs the actual upload when invoked by `_set_constants`. This prevents uploading during flow syntax checking (e.g. `python flow.py show`).

For deploy-time defaults (e.g. `step-functions create`), `IncludeFile.init()` wraps the default in a `DeployTimeField` so `deploy_time_eval()` triggers the upload at creation time ([metaflow/includefile.py:302-343]()).

A `parser` argument to `IncludeFile` is applied inside `load_parameter()` to transform raw file content (string or bytes) before the artifact is stored.

Sources: [metaflow/includefile.py:58-560](), [metaflow/parameters.py:250-273]()

## Configuration Management

The configuration system extends the parameter system with the `Config` class, which provides immutable, deploy-time configuration values that can be used throughout flows and decorators.

### Config Class Architecture

**Config, ConfigValue, and DelayEvaluator in `metaflow/user_configs/`**

```mermaid
graph TB
    subgraph "user_configs/config_parameters.py"
        Config["Config\n(line 428)\nIS_CONFIG_PARAMETER=True"]
        ConfigValue["ConfigValue\n(line 66)\nimmutable Mapping + dict"]
        DelayEvaluator["DelayEvaluator\n(line 278)\nlazy config expression"]
        config_expr["config_expr(expr)\n(line 395)"]
    end
    subgraph "user_configs/config_options.py"
        ConfigInput["ConfigInput\n(line 127)"]
        ConvertPath["ConvertPath\n(line 40)"]
        ConvertDictOrStr["ConvertDictOrStr\n(line 72)"]
    end

    Parameter["Parameter\n(parameters.py:276)"] -- "subclassed by" --> Config
    Config -- "load_parameter() returns" --> ConfigValue
    Config -- "__getattr__() returns" --> DelayEvaluator
    config_expr -- "creates" --> DelayEvaluator
    ConfigInput -- "stores result into FlowState.CONFIGS\nthen returns" --> ConfigValue
    ConvertPath -- "used by ConfigInput for" --> ConfigInput
    ConvertDictOrStr -- "used by ConfigInput for" --> ConfigInput
```

**`Config` class**

`Config` ([metaflow/user_configs/config_parameters.py:428-551]()) extends `Parameter` with `IS_CONFIG_PARAMETER = True`. It is determined entirely before any step runs and cannot change at runtime. Key constructor arguments:

| Argument | Type | Purpose |
|---|---|---|
| `name` | `str` | CLI option name |
| `default` | `str` \| callable | Default *file path* to read configuration from |
| `default_value` | `str` \| dict \| callable | Default *value* directly. Mutually exclusive with `default`. |
| `required` | `bool` | Whether the configuration must be provided |
| `parser` | `str` \| callable | Function to parse raw string into dict. Defaults to JSON. |
| `plain` | `bool` | If `True`, skip `ConfigValue` wrapping; return raw parsed value. |

**`ConfigValue` wrapper**

`ConfigValue` ([metaflow/user_configs/config_parameters.py:66-275]()) is an immutable `Mapping` that also inherits from `dict` to allow `json.dumps()`. All nested dicts are recursively converted to `ConfigValue` on construction.

| Access pattern | Behavior |
|---|---|
| `config.key` | `__getattr__` delegates to `__getitem__` |
| `config["key"]` | Returns nested `ConfigValue` or scalar |
| `**config` | Supported via `__iter__` / `__len__` / `__getitem__` using `UNPACK_KEY` protocol |
| `config.to_dict()` | Recursively converts back to plain dicts |

Mutation methods (`update`, `pop`, `clear`, `setdefault`, `__setitem__`, `__setattr__`) all raise `TypeError`.

Sources: [metaflow/user_configs/config_parameters.py:66-275](), [metaflow/user_configs/config_parameters.py:428-551]()

### Configuration Processing Pipeline

**How --config and --config-value options are processed**

```mermaid
graph TD
    CLI_config["--config name file.json\n(click option)"] --> ConvertPath["ConvertPath.convert()\nconfig_options.py:43\nreads file → prefixed string"]
    CLI_config_value["--config-value name '{...}'\n(click option)"] --> ConvertDictOrStr["ConvertDictOrStr.convert()\nconfig_options.py:75\nprefixes string/dict"]
    ConvertPath --> process_configs["ConfigInput.process_configs()\nconfig_options.py:179"]
    ConvertDictOrStr --> process_configs
    process_configs -- "called twice (once per option type)\nmerges defaults + user values" --> merged["merged_configs dict"]
    merged -- "kv. prefix → load from INFO file" --> get_config["ConfigInput.get_config()"]
    merged -- "direct value → JSON parse / custom parser" --> parsed["parsed dict"]
    parsed --> FlowStateConfigs["FlowState.CONFIGS[name] = (value, is_plain)"]
    FlowStateConfigs --> ConfigValue["ConfigValue(value)\n(if not plain)"]
```

`ConfigInput` ([metaflow/user_configs/config_options.py:127]()) is instantiated once per CLI invocation. `process_configs()` is called twice by Click — once for `--config` (file paths) and once for `--config-value` (direct values). It uses internal flags `_path_values` and `_value_values` to know when both calls are complete before merging.

The `kv.` prefix in a config value indicates the value should be loaded from the bundled code package info file rather than re-parsed from the command line — this is the path taken in subprocesses (e.g. tasks running remotely).

Internal string prefixes used for state tracking:

| Prefix constant | Meaning |
|---|---|
| `_CONVERT_PREFIX` (`@!c!@:`) | Value has been processed by `ConvertPath`/`ConvertDictOrStr` |
| `_DEFAULT_PREFIX` (`@!d!@:`) | Value came from a default, not user input |
| `_NO_FILE` (`@!n!@:`) | File path was given but file could not be opened |

Sources: [metaflow/user_configs/config_options.py:17-23](), [metaflow/user_configs/config_options.py:127-425]()

### DelayEvaluator and `config_expr()`

`DelayEvaluator` ([metaflow/user_configs/config_parameters.py:278-392]()) lazily evaluates a Python expression involving config variables. It is used in two scenarios:

1. **`Config` attribute access**: `Config.__getattr__` returns `DelayEvaluator(self.name).attr`, enabling `my_config.section.key` in decorator arguments without evaluating immediately.
2. **`config_expr()`**: The `config_expr(expr)` function ([metaflow/user_configs/config_parameters.py:395-425]()) creates a `DelayEvaluator` from an arbitrary expression string, capturing the caller's `globals()` for function lookup.

**DelayEvaluator attribute-chaining and `**` unpacking**

```mermaid
graph LR
    config_expr_call["config_expr('config.section')\nor config.section.key"] --> DE["DelayEvaluator\n_config_expr = 'config'\n_access = ['section', 'key']"]
    DE -- "__getattr__(name)" --> DE_copy["copy with _access.append(name)"]
    DE -- "__call__()" --> eval_expr["eval('config.section.key', globals,\n{name: ConfigValue(v) for name, (v,_) in CONFIGS})"]
    eval_expr --> result["resolved value"]
    DE -- "__iter__ / **unpacking" --> UNPACK_KEY["yield UNPACK_KEY+id(self)\nfor dict-unpack support"]
```

The `**config` unpack pattern in decorator arguments (e.g. `@environment(vars={**my_config.section})`) works because `DelayEvaluator` implements `__iter__`, `__len__`, and `__getitem__` using `UNPACK_KEY` ([metaflow/user_configs/config_parameters.py:317-333]()). The receiving code (e.g. `unpack_delayed_evaluator()`) detects keys starting with `UNPACK_KEY` and resolves them.

Sources: [metaflow/user_configs/config_parameters.py:278-425]()

## Deploy-time Evaluation

### DeployTimeField

`DeployTimeField` ([metaflow/parameters.py:108-221]()) wraps a user-supplied callable for a `Parameter` `default` (or other field). It defers evaluation and provides:

- Correct display in `run --help` (shows the actual computed default, not `<function ...>`)
- Type validation via `_check_type()` ([metaflow/parameters.py:167-207]())
- `deploy_time=True/False` flag passed to the function so it can behave differently at deploy vs run time

**Two call sites for `DeployTimeField.__call__()`**

```mermaid
graph LR
    DeployTimeField["DeployTimeField.__call__(deploy_time)\nparameters.py:138"]
    click_eval["Click default evaluation\n(deploy_time=False)\nduring 'run' command"]
    deploy_time_eval["deploy_time_eval(value)\nparameters.py:224\n(deploy_time=True)\nduring 'step-functions create'"]
    
    click_eval --> DeployTimeField
    deploy_time_eval --> DeployTimeField
    DeployTimeField --> context_proto["context_proto._replace(parameter_name=...)\nParameterContext"]
    context_proto --> user_fn["user function(ctx, deploy_time)"]
    user_fn --> _check_type["_check_type(val, deploy_time)"]
```

`deploy_time_eval()` ([metaflow/parameters.py:224-230]()) is called by scheduler integrations (e.g. Step Functions, Argo) before deployment to materialize default values into JSON-serializable strings.

### DelayedEvaluationParameter

`DelayedEvaluationParameter` ([metaflow/parameters.py:250-273]()) is a wrapper that postpones the actual conversion of a parameter value until `_set_constants` is called on the `FlowSpec`. This is primarily used by `IncludeFile` to defer the file upload step past the flow syntax-checking phase.

When Click converts an option value to a `DelayedEvaluationParameter`, `_set_constants` detects it and calls `__call__()` on it (without `return_str`). Schedulers call it with `return_str=True` to obtain a JSON string.

Sources: [metaflow/parameters.py:108-231](), [metaflow/parameters.py:250-273]()

## ParameterContext

`ParameterContext` ([metaflow/parameters.py:30-40]()) is a `NamedTuple` passed to every deploy-time function. It is created by `set_parameter_context()` ([metaflow/parameters.py:234-247]()) which is called from `cli.main` during startup.

| Field | Type | Description |
|---|---|---|
| `flow_name` | `str` | Name of the flow class |
| `user_name` | `str` | Username from `get_username()` |
| `parameter_name` | `str` | Name of the specific parameter being evaluated (filled in per-parameter) |
| `logger` | `Callable` | Echo function for progress messages |
| `ds_type` | `str` | Datastore backend type (e.g. `"s3"`, `"local"`) |
| `configs` | `ConfigValue` | All resolved config values, available for deploy-time functions to inspect |

`context_proto` is a module-level variable in `parameters.py` holding the base context; each `DeployTimeField.__call__()` calls `context_proto._replace(parameter_name=self.parameter_name)` to set the correct parameter name before invoking the user function.

Sources: [metaflow/parameters.py:30-40](), [metaflow/parameters.py:234-247]()

## CLI Integration

### Parameter Options via `add_custom_parameters`

`add_custom_parameters(deploy_mode=False)` ([metaflow/parameters.py:497-519]()) is a decorator applied to Click commands (e.g. `run`, `step-functions create`). It reads `current_flow.flow_cls`, calls `_get_parameters()` to get all non-config parameters, and prepends a `click.Option("--" + arg.name, **kwargs)` for each one.

`option_kwargs(deploy_mode)` ([metaflow/parameters.py:460-471]()) controls how `DeployTimeField` defaults are exposed. When `deploy_mode=False` (runtime), deploy-time defaults are hidden and the help text notes `[default: deploy-time value of 'name']`. When `deploy_mode=True` (scheduler creation), the actual callable default is passed to Click for evaluation.

### Config Options

Config parameters are added separately via `config_options_with_config_input()` in `config_options.py`. This function adds:
- `--config name file_path` — accepts a file path per named config (using `ConvertPath`)
- `--config-value name json_str` — accepts a direct JSON/YAML string per named config (using `ConvertDictOrStr` and `MultipleTuple`)
- `--local-config-file` — internal option for subprocess config passing

`MultipleTuple` ([metaflow/user_configs/config_options.py:109-124]()) overrides `split_envvar_value()` so the `METAFLOW_FLOW_CONFIG` and `METAFLOW_FLOW_CONFIG_VALUE` environment variables accept a JSON object mapping config names to values rather than whitespace-split strings.

### Click Type Mapping (Runner API)

The programmatic API in `metaflow/runner/click_api.py` maps Click parameter types to Python type annotations for type-checking and signature generation:

| Click Type | Python Type |
|---|---|
| `StringParamType` | `str` |
| `IntParamType` | `int` |
| `FloatParamType` | `float` |
| `BoolParamType` | `bool` |
| `JSONTypeClass` | `JSON` (recursive Union) |
| `FilePathClass` | `str` |
| `UUIDParameterType` | `uuid.UUID` |
| `DateTime` | `datetime.datetime` |
| `LocalFileInput` | `str` |
| `MultipleTuple` | `Tuple[str, Union[JSON, ConfigValue]]` |

This mapping is defined in `click_to_python_types` ([metaflow/runner/click_api.py:63-78]()) and used by `get_annotation()` to build `inspect.Parameter` objects with correct type annotations.

Sources: [metaflow/parameters.py:457-519](), [metaflow/runner/click_api.py:63-78](), [metaflow/user_configs/config_options.py:109-124]()

## Configuration Processing

The configuration system handles complex scenarios including file reading, value parsing, and default resolution.

### Configuration Value Processing

```mermaid
graph TB
    UserInput["User Config Input<br/>Files or Values"] --> ConvertPath["ConvertPath<br/>config_options.py:35"]
    UserInput --> ConvertDictOrStr["ConvertDictOrStr<br/>config_options.py:67"]
    
    ConvertPath --> FileRead["File Reading<br/>with error handling"]
    ConvertDictOrStr --> ValueParsing["JSON/Custom Parsing"]
    
    FileRead --> MergedConfigs["Merged Configuration"]
    ValueParsing --> MergedConfigs
    DefaultValues["Default Values"] --> MergedConfigs
    
    MergedConfigs --> FlowState["Flow State Storage"]
    FlowState --> ConfigValue["ConfigValue Creation"]
```

**Configuration File Processing**

The system supports:

1. **File Path Resolution**: Converting file paths to configuration content
2. **Value Parsing**: JSON parsing with custom parser support  
3. **Default Handling**: Processing default files and values
4. **Error Handling**: Comprehensive error reporting for missing files or invalid syntax

Sources: [metaflow/user_configs/config_options.py:35-94](), [metaflow/user_configs/config_options.py:122-434]()

### Integration with Runner API

The parameter system integrates with the programmatic Runner API through Click API extraction:

```mermaid
graph LR
    FlowFile["Flow File"] --> ExtractFlowClass["extract_flow_class_from_file()<br/>click_api.py:239"]
    ExtractFlowClass --> FlowContext["flow_context()"]
    FlowContext --> ConfigProcessing["Config Processing"]
    ConfigProcessing --> ParameterExtraction["Parameter Extraction"]
    ParameterExtraction --> APIGeneration["Programmatic API"]
```

The Click API system converts CLI commands to programmatic methods, preserving parameter types and validation:

Sources: [metaflow/runner/click_api.py:239-296](), [metaflow/runner/click_api.py:532-563]()

---

# Page: Client API

# Client API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [metaflow/client/core.py](metaflow/client/core.py)
- [metaflow/client/filecache.py](metaflow/client/filecache.py)
- [metaflow/metadata_provider/metadata.py](metaflow/metadata_provider/metadata.py)
- [metaflow/metaflow_environment.py](metaflow/metaflow_environment.py)
- [metaflow/metaflow_git.py](metaflow/metaflow_git.py)
- [metaflow/plugins/cards/card_modules/chevron/renderer.py](metaflow/plugins/cards/card_modules/chevron/renderer.py)
- [metaflow/plugins/cards/card_modules/test_cards.py](metaflow/plugins/cards/card_modules/test_cards.py)
- [metaflow/plugins/cards/ui/demo/card-example.json](metaflow/plugins/cards/ui/demo/card-example.json)
- [metaflow/plugins/env_escape/data_transferer.py](metaflow/plugins/env_escape/data_transferer.py)
- [metaflow/plugins/metadata_providers/local.py](metaflow/plugins/metadata_providers/local.py)
- [metaflow/plugins/metadata_providers/service.py](metaflow/plugins/metadata_providers/service.py)
- [test/core/tests/runtime_dag.py](test/core/tests/runtime_dag.py)

</details>



The Client API provides programmatic access to Metaflow flow execution data through a hierarchical object model. This system allows users to query and retrieve artifacts, metadata, and execution history from completed or running flows without requiring access to the original flow code.

The Client API operates independently of flow execution and focuses on data retrieval and navigation. For running flows programmatically, see page 3.1. For metadata storage backends, see page 6.3.

All client classes are defined in `metaflow/client/core.py`. The `FileCache` that backs artifact retrieval is in `metaflow/client/filecache.py`.

## Entry Points

There are two primary ways to access the object hierarchy:

**Direct instantiation** — construct any object by its pathspec:

```
Flow('FlowName')
Run('FlowName/RunID')
Step('FlowName/RunID/StepName')
Task('FlowName/RunID/StepName/TaskID')
DataArtifact('FlowName/RunID/StepName/TaskID/ArtifactName')
```

**Top-level `Metaflow` object** — list all flows visible in the current namespace:

```
mf = Metaflow()
for flow in mf:
    print(flow.id)
```

The `Metaflow` class wraps a `MetadataProvider` instance. It is also used internally: every `MetaflowObject` stores a reference to a `Metaflow` instance as `self._metaflow`, and calls `self._metaflow.metadata.get_object(...)` for all queries. [metaflow/client/core.py:283-296]()

The class registry `_CLASSES` (populated at the bottom of `core.py`) maps string names like `"flow"`, `"run"`, `"step"`, `"task"`, `"artifact"` to the corresponding Python classes. It is used by `__iter__` and `__getitem__` to instantiate child objects without hard-coding class references. [metaflow/client/core.py:53-54]()

## Object Hierarchy

The Client API is built around a hierarchical object model that mirrors the structure of Metaflow executions. Each level in the hierarchy provides access to its children and maintains references to execution metadata.

**Client Object Class Hierarchy**

```mermaid
graph TD
    MetaflowObject["MetaflowObject\n(core.py:227)"] --> Flow["Flow\n_NAME='flow'\n_CHILD_CLASS='run'"]
    MetaflowObject --> Run["Run\n_NAME='run'\n_CHILD_CLASS='step'"]
    MetaflowObject --> Step["Step\n_NAME='step'\n_CHILD_CLASS='task'"]
    MetaflowObject --> Task["Task\n_NAME='task'\n_CHILD_CLASS='artifact'"]
    MetaflowObject --> DataArtifact["DataArtifact\n_NAME='artifact'\n_CHILD_CLASS=None"]

    Flow -->|"__iter__ / __getitem__"| Run
    Run -->|"__iter__ / __getitem__"| Step
    Step -->|"__iter__ / __getitem__"| Task
    Task -->|"__iter__ / __getitem__"| DataArtifact

    Task -->|".data"| MetaflowData["MetaflowData\n(attribute container)"]
    Task -->|".code"| MetaflowCode["MetaflowCode\n(code package accessor)"]
    Run -->|".code"| MetaflowCode
```

Sources: [metaflow/client/core.py:227-270](), [metaflow/client/core.py:376-422]()

| Object | `_NAME` | Pathspec Format | `_PARENT_CLASS` | `_CHILD_CLASS` |
|--------|---------|-----------------|-----------------|----------------|
| `Flow` | `"flow"` | `FlowName` | — | `"run"` |
| `Run` | `"run"` | `FlowName/RunID` | `"flow"` | `"step"` |
| `Step` | `"step"` | `FlowName/RunID/StepName` | `"run"` | `"task"` |
| `Task` | `"task"` | `FlowName/RunID/StepName/TaskID` | `"step"` | `"artifact"` |
| `DataArtifact` | `"artifact"` | `FlowName/RunID/StepName/TaskID/ArtifactName` | `"task"` | — |

Sources: [metaflow/client/core.py:309-337]()

## Core Client Classes

### MetaflowObject Base Class

`MetaflowObject` is the base class for all five client objects. It handles pathspec parsing, metadata lookups via the `MetadataProvider`, namespace filtering, and pickle serialization for passing objects across process boundaries.

**MetaflowObject initialization and navigation**

```mermaid
graph TB
    subgraph "MetaflowObject.__init__(core.py:272)"
        A["pathspec provided?"] -->|"yes"| B["split on '/'"]
        B --> C["_get_object(*ids)\ncalls metadata.get_object()"]
        A -->|"no (_object provided)"| D["use _object dict directly"]
        C --> E["self._object = result dict"]
        D --> E
        E --> F["extract id, created_at,\ntags, system_tags, user_tags"]
        F --> G["_is_in_namespace() check\nif _namespace_check is True"]
    end

    subgraph "navigation"
        H["__iter__"] -->|"queries metadata\nwith any_tags filter"| I["yield child MetaflowObjects\nvia _CLASSES[_CHILD_CLASS]"]
        J["__getitem__(id)"] --> K["_get_child(id)"]
        K --> I
        L["parent property"] -->|"lazy; from pathspec"| M["_CLASSES[_PARENT_CLASS](parent_pathspec)"]
    end
```

Sources: [metaflow/client/core.py:272-367](), [metaflow/client/core.py:376-532]()

Key properties:

| Property / Method | Type | Description |
|---|---|---|
| `pathspec` | `str` | Full slash-separated path uniquely identifying the object |
| `path_components` | `List[str]` | `pathspec.split('/')` |
| `parent` | `MetaflowObject` | Lazily computed parent object |
| `tags` | `FrozenSet[str]` | Union of user and system tags |
| `user_tags` | `FrozenSet[str]` | Tags set by users |
| `system_tags` | `FrozenSet[str]` | Tags set by the Metaflow runtime |
| `created_at` | `datetime` | From `ts_epoch` field in metadata |
| `origin_pathspec` | `Optional[str]` | Source pathspec for resumed runs |

Sources: [metaflow/client/core.py:644-733]()

**Pickle serialization** is versioned. `__getstate__` records `(pathspec, attempt, metadata_str, namespace, namespace_check)` under version `"2.12.27"`. `__setstate__` dispatches to `_unpickle_284`, `_unpickle_2124`, or `_unpickle_21227` depending on the version string found in the state dict. [metaflow/client/core.py:587-642]()

### DataArtifact Class

The `DataArtifact` class represents individual data objects produced during task execution, providing access to the actual data and metadata.

```mermaid
graph TB
    subgraph "DataArtifact Access"
        DataProperty["data Property"] --> FileCache["FileCache.get_artifact()"]
        FileCache --> Datastore["Datastore Backend<br/>(S3, Local, Azure, GCS)"]
        FileCache --> Unpickling["Pickle Deserialization"]
        
        SizeProperty["size Property"] --> SizeCalculation["FileCache.get_artifact_size()"]
        ShaProperty["sha Property"] --> UniqueID["SHA Hash Identifier"]
    end
    
    subgraph "Data Types"
        StandardData["Standard Python Objects"] --> PickleFormat["Pickle Format"]
        IncludedFiles["IncludedFile Objects"] --> Decoding["decode() Method"]
    end
    
    subgraph "Metadata"
        Location["location<br/>Storage Path"] --> DSType["ds_type<br/>Datastore Type"]
        ContentType["content_type<br/>Encoding Info"] --> Metadata["Artifact Metadata"]
    end
```

**DataArtifact Data Access Architecture**

Sources: [metaflow/client/core.py:950-1013](), [metaflow/client/core.py:1016-1042]()

The `data` property handles the complex process of retrieving and deserializing artifacts from various storage backends:

1. Constructs metadata for datastore access
2. Uses `FileCache` to retrieve the object 
3. Handles special cases like `IncludedFile` objects
4. Returns the unpickled Python object

Sources: [metaflow/client/core.py:972-1013]()

### MetaflowData Container

`MetaflowData` is instantiated by `Task.data` and provides attribute-style and dictionary-style access to all `DataArtifact` objects produced by that task.

| Access Pattern | Example |
|---|---|
| Attribute access | `task.data.my_artifact` |
| Membership test | `'my_artifact' in task.data` |
| Iteration | `for name, value in task.data:` |

`MetaflowData` fetches artifacts lazily when accessed. Internally it calls `FileCache.get_all_artifacts()`, which loads and unpickles all artifacts for the task in one batch. [metaflow/client/core.py:1106-]()

The `Metadata` namedtuple (`name`, `value`, `created_at`, `type`, `task`) is used to represent individual task metadata items returned by `Task.metadata`. [metaflow/client/core.py:56-56]()

Sources: [metaflow/client/core.py:56-56](), [metaflow/client/core.py:1106-]()

### MetaflowCode Class

The `MetaflowCode` class provides access to the code package snapshot associated with a run, including the original FlowSpec source and all packaged files.

```mermaid
graph LR
    subgraph "Code Package Components"
        CodePackage["MetaflowCode"] --> TarballAccess["tarball Property<br/>TarFile Access"]
        CodePackage --> FlowspecSource["flowspec Property<br/>Source Code"]
        CodePackage --> PackageInfo["info Property<br/>Metadata Dict"]
        CodePackage --> ExtractMethod["extract() Method<br/>TemporaryDirectory"]
    end
    
    subgraph "Storage Backend"
        FileCache["FileCache"] --> CodeMetadata["Code Package Metadata"]
        FileCache --> BlobData["Binary Code Data"]
        MetaflowPackage["MetaflowPackage"] --> ContentExtraction["Content Extraction"]
    end
    
    subgraph "Access Patterns"
        RunLevel["Run.code"] --> CodeInstance["MetaflowCode Instance"]
        TaskLevel["Task.code"] --> SameInstance["Same Code Package"]
        DirectAccess["Direct File Access"] --> TarballExtraction["Archive Extraction"]
    end
```

**Code Package Access Architecture**

Sources: [metaflow/client/core.py:786-929]()

Key functionality:

- `tarball`: Returns a `TarFile` object for direct archive access
- `flowspec`: Source code of the main Python file
- `extract()`: Extracts code to a temporary directory
- `script_name`: Name of the main Python script
- `info`: Dictionary of code package metadata

Sources: [metaflow/client/core.py:844-944]()

## Metadata Integration

The `Metaflow` class wraps a `MetadataProvider` and is stored as `self._metaflow` on every `MetaflowObject`. All backend queries flow through `self._metaflow.metadata.get_object(obj_type, sub_type, filters, attempt, *path_components)`.

**Metadata provider wiring from client to backend**

```mermaid
graph LR
    subgraph "core.py globals"
        current_metadata["current_metadata\n(False = uninitialized)"]
        current_namespace["current_namespace\n(False = uninitialized)"]
    end

    subgraph "module-level functions"
        metadata_fn["metadata(ms)"]
        get_metadata_fn["get_metadata()"]
        default_metadata_fn["default_metadata()"]
        namespace_fn["namespace(ns)"]
        get_namespace_fn["get_namespace()"]
        default_namespace_fn["default_namespace()"]
    end

    subgraph "MetaflowObject"
        init["__init__()"] -->|"Metaflow(_current_metadata)"| mf_obj["self._metaflow\n(Metaflow instance)"]
        mf_obj -->|".metadata"| provider["MetadataProvider subclass"]
        provider -->|"get_object()"| query["backend query"]
    end

    subgraph "MetadataProvider implementations"
        LocalMetadataProvider["LocalMetadataProvider\n(plugins/metadata_providers/local.py)"]
        ServiceMetadataProvider["ServiceMetadataProvider\n(plugins/metadata_providers/service.py)"]
    end

    metadata_fn --> current_metadata
    default_metadata_fn -->|"DEFAULT_METADATA config"| current_metadata
    current_metadata --> provider
    provider --> LocalMetadataProvider
    provider --> ServiceMetadataProvider
```

Sources: [metaflow/client/core.py:64-151](), [metaflow/client/core.py:283-296](), [metaflow/metadata_provider/metadata.py:351-440]()

Global functions for managing the active metadata provider:

| Function | Effect |
|---|---|
| `metadata(ms)` | Switch provider; `ms` can be a path, URL, or `type@info` string |
| `get_metadata()` | Return `current_metadata.metadata_str()` |
| `default_metadata()` | Reset to `DEFAULT_METADATA` config value |

The provider is initialized lazily: `current_metadata = False` is the sentinel meaning "not yet initialized." `get_metadata()` calls `default_metadata()` on first access. [metaflow/client/core.py:58-62](), [metaflow/client/core.py:104-124]()

The `attempt` parameter on `MetaflowObject.__init__` is forwarded to all metadata queries, enabling retrieval of data from a specific retry attempt. Only `Task` and `DataArtifact` support `attempt`. [metaflow/client/core.py:301-319]()

Sources: [metaflow/client/core.py:64-151](), [metaflow/metadata_provider/metadata.py:78-131]()

## Namespace Handling

A namespace is a string tag (typically `user:<username>`) used to filter which objects are visible. It is stored as `current_namespace` in `core.py` module scope. Like `current_metadata`, `False` is used as a sentinel meaning "not yet initialized."

| Function | Behavior |
|---|---|
| `namespace(ns)` | Set `current_namespace = ns`; pass `None` to disable filtering |
| `get_namespace()` | Returns `current_namespace`; calls `default_namespace()` on first call |
| `default_namespace()` | Sets `current_namespace = resolve_identity()` |
| `inspect_spin(datastore_root)` | Calls `metadata("spin@<root>")` to inspect spin-mode executions |

Sources: [metaflow/client/core.py:154-222]()

**Namespace filtering in MetaflowObject**

```mermaid
graph TD
    subgraph "MetaflowObject namespace logic"
        A["__init__: _current_namespace\n= _current_namespace or get_namespace()"]
        A --> B{"_current_namespace\nis None?"}
        B -->|"yes"| C["_namespace_check = False\n(disable filtering)"]
        B -->|"no"| D["_is_in_namespace() check\non construction"]

        E["__iter__: builds query_filter"]
        E --> F{"_namespace_check\nand _current_namespace?"}
        F -->|"yes"| G["query_filter = {any_tags: namespace}\npassed to metadata.get_object()"]
        F -->|"no"| H["no tag filter applied"]

        I["_is_in_namespace(ns)\nfor Flow: checks if any child exists\nfor others: ns in self._tags"]
    end
```

Sources: [metaflow/client/core.py:283-300](), [metaflow/client/core.py:388-422](), [metaflow/client/core.py:459-477]()

When `namespace(None)` is called, `_namespace_check` is set to `False` on all subsequently created objects, allowing access to objects from any user or environment.

Namespace filtering cascades to child objects: `__iter__` passes `_namespace_check` and `_current_namespace` when instantiating children, so the same namespace context applies throughout a traversal. [metaflow/client/core.py:404-416]()

## Environment and Metadata Context

The Client API integrates with Metaflow's environment system to provide context about execution environments and code provenance.

```mermaid
graph TB
    subgraph "Environment Integration"
        MetaflowEnvironment["MetaflowEnvironment"] --> EnvironmentInfo["get_environment_info()"]
        EnvironmentInfo --> PlatformInfo["Platform, Python Version"]
        EnvironmentInfo --> MetaflowVersion["Metaflow Version"]
        EnvironmentInfo --> GitInfo["Git Repository Info"]
    end
    
    subgraph "Git Integration"
        GitModule["metaflow_git"] --> RepoInfo["get_repository_info()"]
        RepoInfo --> RepoURL["repo_url"]
        RepoInfo --> BranchName["branch_name"] 
        RepoInfo --> CommitSHA["commit_sha"]
        RepoInfo --> UncommittedChanges["has_uncommitted_changes"]
    end
    
    subgraph "Metadata Storage"
        SystemMetadata["System Metadata"] --> TaskMetadata["Task-level Storage"]
        CodePackageInfo["Code Package Info"] --> MetadataField["code-package field"]
        GitMetadata["Git Metadata"] --> GitInfoField["git-info field"]
    end
```

**Environment and Git Integration**

Sources: [metaflow/metaflow_environment.py:250-279](), [metaflow/metaflow_git.py:91-115]()

The environment integration provides:

- **System Information**: Platform, Python version, username, runtime name
- **Code Provenance**: Git repository information for tracking changes
- **Version Tracking**: Metaflow and R version information
- **Extension Information**: Information about loaded extension modules

Sources: [metaflow/metadata_provider/metadata.py:614-715]()

This comprehensive Client API enables users to programmatically explore and analyze Metaflow execution data, providing both high-level navigation through the object hierarchy and detailed access to individual artifacts and metadata.

---

# Page: Programmatic APIs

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

# Page: Runner API

# Runner API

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



The Runner API provides a programmatic interface for executing Metaflow flows from Python code, either synchronously or asynchronously. This system allows developers to run, monitor, and control flow executions without using the command-line interface directly.

For information about deploying flows to production orchestrators, see [Deployer API](#3.2). For accessing completed flow runs and their artifacts, see [Client API](#2.4).

## Architecture Overview

The Runner API consists of several key components that work together to execute flows in separate subprocesses while providing programmatic control and monitoring capabilities.

```mermaid
graph TB
    subgraph "User Interface"
        Runner["Runner"]
        NBRunner["NBRunner"]
        ExecutingRun["ExecutingRun"]
    end
    
    subgraph "Process Management"
        SubprocessManager["SubprocessManager"]
        CommandManager["CommandManager"]
    end
    
    subgraph "Flow Execution"
        MetaflowAPI["MetaflowAPI"]
        PythonSubprocess["Python Subprocess"]
        FlowFile["Flow File"]
    end
    
    subgraph "Communication"
        FIFO["FIFO/Named Pipe"]
        LogFiles["Log Files"]
        AttributeFile["Attribute File"]
    end
    
    Runner --> SubprocessManager
    NBRunner --> Runner
    Runner --> ExecutingRun
    SubprocessManager --> CommandManager
    CommandManager --> PythonSubprocess
    Runner --> MetaflowAPI
    MetaflowAPI --> FlowFile
    PythonSubprocess --> FIFO
    PythonSubprocess --> LogFiles
    FIFO --> AttributeFile
    ExecutingRun --> LogFiles
    ExecutingRun --> AttributeFile
```

Sources: [metaflow/runner/metaflow_runner.py:1-524](), [metaflow/runner/subprocess_manager.py:1-631]()

## Core Classes

### Runner Class

The `Runner` class is the primary entry point for programmatic flow execution. It accepts a flow file path and various configuration options, then provides methods for running flows synchronously or asynchronously. The class uses a metaclass `RunnerMeta` that dynamically injects CLI subcommands as methods.

**Class hierarchy and relationships:**

```mermaid
classDiagram
    class RunnerMeta {
        +__new__(mcs, name, bases, dct)
        "_injected_method(subcommand_name, runner_subcommand)"
    }
    class Runner {
        +flow_file: str
        +show_output: bool
        +env_vars: Dict
        +spm: SubprocessManager
        +api: MetaflowAPI
        +top_level_kwargs: Dict
        +run(**kwargs) ExecutingRun
        +resume(**kwargs) ExecutingRun
        +spin(pathspec, **kwargs) ExecutingTask
        +async_run(**kwargs) ExecutingRun
        +async_resume(**kwargs) ExecutingRun
        +async_spin(pathspec, **kwargs) ExecutingTask
        +cleanup()
    }
    class ExecutingProcess {
        +runner: Runner
        +command_obj: CommandManager
        +returncode: int
        +status: str
        +stdout: str
        +stderr: str
        +wait(timeout, stream)
        +stream_log(stream, position)
    }
    class ExecutingRun {
        +run: Run
    }
    class ExecutingTask {
        +task: Task
    }
    class SubprocessManager {
        +commands: Dict
        +run_command(command, env, cwd, show_output) int
        +async_run_command(command, env, cwd) int
        +get(pid) CommandManager
        +cleanup()
    }
    class CommandManager {
        +command: List
        +process: subprocess.Popen
        +log_files: Dict
        +timeout: bool
        +run(show_output) int
        +async_run() int
        +sync_wait()
        +wait(timeout, stream)
        +stream_log(stream, position)
        +emit_logs(stream)
        +kill(termination_timeout)
    }
    RunnerMeta --> Runner : "creates via metaclass"
    Runner --> ExecutingRun : "run() / resume()"
    Runner --> ExecutingTask : "spin()"
    Runner --> SubprocessManager : "uses (self.spm)"
    SubprocessManager --> CommandManager : "manages"
    ExecutingProcess <|-- ExecutingRun
    ExecutingProcess <|-- ExecutingTask
    ExecutingProcess --> CommandManager : "wraps (self.command_obj)"
```

#### Dynamic Method Injection

The `RunnerMeta` metaclass automatically injects CLI subcommands as methods on the `Runner` class. It calls `get_runner_cli()` to discover available subcommands and synthesizes a method for each one with a proper signature derived from `inspect.signature()`.

Sources: [metaflow/runner/metaflow_runner.py:271-302](), [metaflow/runner/metaflow_runner.py:305-414]()

### ExecutingProcess, ExecutingRun, and ExecutingTask Classes

`ExecutingProcess` [metaflow/runner/metaflow_runner.py:24-198]() is the base class shared by `ExecutingRun` and `ExecutingTask`. It holds a reference to the parent `Runner` and a `CommandManager` managing the underlying subprocess. Both subclasses are context managers: `__exit__` delegates to `runner.__exit__`, ensuring cleanup on scope exit.

| Class | Returned by | Extra attribute |
|---|---|---|
| `ExecutingRun` | `run()`, `resume()`, `async_run()`, `async_resume()` | `run: metaflow.Run` |
| `ExecutingTask` | `spin()`, `async_spin()` | `task: metaflow.Task` |

Key properties and methods inherited from `ExecutingProcess`:
- `status` — one of `"running"`, `"successful"`, `"failed"`, or `"timeout"`
- `returncode` — subprocess exit code (`None` while still running)
- `stdout` / `stderr` — reads the current content of the respective log file
- `wait(timeout, stream)` — async; optionally streams output while waiting
- `stream_log(stream, position)` — async iterator yielding `(position, line)` tuples; `position` can be passed back in to resume streaming

Sources: [metaflow/runner/metaflow_runner.py:24-199](), [metaflow/runner/metaflow_runner.py:201-268]()

## Execution Flow

The Runner API follows a specific execution pattern that involves subprocess creation, communication through named pipes, and result retrieval.

```mermaid
sequenceDiagram
    participant Client
    participant Runner
    participant SubprocessManager
    participant CommandManager
    participant PythonProcess
    participant FIFO
    
    Client->>Runner: run(**kwargs)
    Runner->>Runner: create_temporary_fifo()
    Runner->>SubprocessManager: run_command([python, ...])
    SubprocessManager->>CommandManager: create & run subprocess
    CommandManager->>PythonProcess: start execution
    
    PythonProcess->>FIFO: write run metadata
    Runner->>FIFO: read_from_fifo_when_ready()
    Runner->>Runner: create Run object
    Runner->>Client: return ExecutingRun
    
    Client->>ExecutingRun: wait() / stream_log()
    ExecutingRun->>CommandManager: monitor process
    CommandManager->>Client: return status/logs
```

The `spin()` / `async_spin()` path follows the same pattern but writes a four-part pathspec (`flow/run/step/task`) from the attribute file and constructs a `Task` object instead of a `Run` object.

Sources: [metaflow/runner/metaflow_runner.py:438-473](), [metaflow/runner/metaflow_runner.py:506-545](), [metaflow/runner/utils.py:76-160]()

## Notebook Integration

The `NBRunner` class provides specialized support for executing flows defined in Jupyter notebook cells. It extracts the cell content, creates a temporary flow file, and uses the standard `Runner` for execution.

```mermaid
graph LR
    subgraph "Notebook Environment"
        JupyterCell["Jupyter Cell"]
        FlowSpec["FlowSpec Class"]
    end
    
    subgraph "NBRunner Processing"
        CellExtraction["get_current_cell()"]
        FlowFormatting["format_flowfile()"]
        TempFile["Temporary .py File"]
    end
    
    subgraph "Execution"
        Runner["Runner"]
        PythonSubprocess["Python Subprocess"]
    end
    
    JupyterCell --> CellExtraction
    FlowSpec --> FlowFormatting
    CellExtraction --> FlowFormatting
    FlowFormatting --> TempFile
    TempFile --> Runner
    Runner --> PythonSubprocess
```

The `NBRunner` provides convenience methods:

| Method | Blocking | Returns |
|---|---|---|
| `nbrun(**kwargs)` | Yes | `metaflow.Run` (calls `cleanup()` automatically) |
| `nbresume(**kwargs)` | Yes | `metaflow.Run` (calls `cleanup()` automatically) |
| `run(**kwargs)` | Yes | `ExecutingRun` |
| `resume(**kwargs)` | Yes | `ExecutingRun` |
| `async_run(**kwargs)` | No (async) | `ExecutingRun` |
| `async_resume(**kwargs)` | No (async) | `ExecutingRun` |

The `nbrun()` and `nbresume()` methods are the primary notebook-friendly pattern: they call `cleanup()` internally so the temporary file is removed after execution, whereas `async_run()` and `async_resume()` require the caller to invoke `cleanup()` explicitly.

`JPY_PARENT_PID` is cleared from the subprocess environment to prevent Jupyter's process management from interfering with the flow subprocess.

There is a parallel `NBDeployer` class in [metaflow/runner/nbdeploy.py]() that wraps the `Deployer` API in the same notebook-extraction pattern.

Sources: [metaflow/runner/nbrun.py:1-226](), [metaflow/runner/utils.py:17-41]()

## Subprocess Management

The subprocess management system handles the creation, monitoring, and cleanup of Python processes that execute flows. It provides both synchronous and asynchronous execution modes with comprehensive process lifecycle management.

### SubprocessManager

The `SubprocessManager` coordinates multiple `CommandManager` instances and handles signal management for process cleanup. It registers signal handlers for `SIGINT` to ensure graceful shutdown of all managed subprocesses.

Key features:
- Process registry with PID-based lookup via `commands` dictionary
- Signal handler registration using `_handle_sigint()` and `_async_handle_sigint()`
- Environment variable handling for packaged Metaflow installations
- Support for both sync (`run_command`) and async (`async_run_command`) process creation

#### Environment Variable Management

The `SubprocessManager` automatically configures environment variables for packaged Metaflow installations by calling `MetaflowCodeContent.get_env_vars_for_packaged_metaflow()`, ensuring subprocess executions can locate Metaflow components correctly.

### CommandManager

Each `CommandManager` instance manages a single subprocess execution with comprehensive logging and process control:

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Running : "run() or async_run()"
    Running --> Completed : "process.returncode == 0"
    Running --> Failed : "process.returncode != 0"
    Running --> Timeout : "timeout in wait()"
    Running --> Killed : "kill() called"
    Completed --> [*]
    Failed --> [*]
    Timeout --> [*]
    Killed --> [*]
    
    Running --> SyncWait : "sync_wait()"
    Running --> AsyncWait : "wait(timeout, stream)"
    Running --> LogStreaming : "stream_log(stream, position)"
    SyncWait --> Running
    AsyncWait --> Running
    LogStreaming --> Running
```

#### Process Management Features

- **Log Management**: Creates temporary log files for `stdout` and `stderr` with real-time streaming capabilities
- **Threading Model**: Uses separate threads for log streaming in synchronous mode
- **Async Support**: Provides async execution with `asyncio.create_subprocess_exec()`
- **Process Cleanup**: Supports graceful termination with configurable timeout via `kill_processes_and_descendants()`

Sources: [metaflow/runner/subprocess_manager.py:73-231](), [metaflow/runner/subprocess_manager.py:233-556](), [metaflow/runner/subprocess_manager.py:17-67](), [metaflow/runner/subprocess_manager.py:154-172]()

## Communication Mechanisms

The Runner API uses several communication mechanisms to coordinate between the parent process and flow execution subprocesses:

### Named Pipes (FIFO)

Named pipes facilitate communication of run metadata between the parent process and flow execution subprocess:
- Created using `temporary_fifo()` context manager which creates a non-blocking FIFO
- Used for passing flow name, run ID, and metadata information as JSON
- Supports non-blocking reads with timeout handling via `read_from_fifo_when_ready()`
- Handles platform differences (macOS requires special timeout handling for EOF detection)

The FIFO communication process:
1. Parent creates FIFO with `os.mkfifo()` and opens read side with `os.O_RDONLY | os.O_NONBLOCK`
2. Subprocess writes run metadata JSON to the `runner_attribute_file` parameter
3. Parent reads using `select.poll()` with timeout and error handling
4. Data is parsed to create `Run` object with correct metadata context

### Log File Management

Each subprocess writes stdout and stderr to temporary log files with comprehensive streaming support:
- Files created in temporary directories via `tempfile.mkdtemp()`
- Support for real-time streaming via `stream_log(stream, position)` with resumable positions
- Automatic cleanup on process termination using `shutil.rmtree()`
- Threading model for synchronous execution with `stream_to_stdout_and_file()`
- Async file I/O for asynchronous execution using `asyncio.create_subprocess_exec()`

Sources: [metaflow/runner/utils.py:53-74](), [metaflow/runner/utils.py:76-160](), [metaflow/runner/utils.py:163-198](), [metaflow/runner/subprocess_manager.py:340-390](), [metaflow/runner/subprocess_manager.py:400-429](), [metaflow/runner/subprocess_manager.py:431-512]()

## Usage Patterns

### Synchronous Execution

```python
# Context manager ensures cleanup() is called on exit
with Runner('myflow.py', pylint=False) as runner:
    result = runner.run(alpha=5, tags=["experiment"])
    print(result.status)       # "successful" or "failed"
    print(result.run.id)       # metaflow Run object
```

### Asynchronous Execution

```python
async with Runner('myflow.py') as runner:
    executing = await runner.async_run(alpha=5)

    # Stream logs while the flow is still running
    async for position, line in executing.stream_log('stdout'):
        print(line)

    # Wait with a timeout; kills the subprocess if exceeded
    await executing.wait(timeout=300, stream='stderr')
```

### Spinning Up a Single Task

```python
with Runner('myflow.py') as runner:
    result = runner.spin('MyFlow/1/start/1')
    print(result.task.pathspec)   # metaflow Task object
```

### Notebook Usage

```python
# Last line of the notebook cell that defines MyFlow
run = NBRunner(MyFlow).nbrun()
print(run.data.my_artifact)
```

Sources: [metaflow/runner/metaflow_runner.py:305-343](), [metaflow/runner/metaflow_runner.py:438-473](), [metaflow/runner/nbrun.py:113-136]()

## Integration with Metaflow CLI

The Runner API leverages the existing Metaflow CLI infrastructure through the `MetaflowAPI` class. This ensures consistency between programmatic and command-line execution:

```mermaid
graph TD
    subgraph "Runner API"
        Runner["Runner"]
        MetaflowAPI["MetaflowAPI"]
    end
    
    subgraph "CLI Infrastructure"
        CLIStart["metaflow.cli.start"]
        ClickCommands["Click Commands"]
        Parameters["Flow Parameters"]
    end
    
    subgraph "Flow Execution"
        PythonCommand["python myflow.py run"]
        FlowSpec["FlowSpec"]
        NativeRuntime["NativeRuntime"]
    end
    
    Runner --> MetaflowAPI
    MetaflowAPI --> CLIStart
    CLIStart --> ClickCommands
    ClickCommands --> Parameters
    MetaflowAPI --> PythonCommand
    PythonCommand --> FlowSpec
    FlowSpec --> NativeRuntime
```

Sources: [metaflow/runner/metaflow_runner.py:304-325](), [metaflow/runner/click_api.py]()

---

# Page: Deployer API

# Deployer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/plugins/airflow/airflow_cli.py](metaflow/plugins/airflow/airflow_cli.py)
- [metaflow/plugins/argo/argo_workflows_cli.py](metaflow/plugins/argo/argo_workflows_cli.py)
- [metaflow/plugins/argo/argo_workflows_deployer.py](metaflow/plugins/argo/argo_workflows_deployer.py)
- [metaflow/plugins/argo/argo_workflows_deployer_objects.py](metaflow/plugins/argo/argo_workflows_deployer_objects.py)
- [metaflow/plugins/aws/step_functions/step_functions_cli.py](metaflow/plugins/aws/step_functions/step_functions_cli.py)
- [metaflow/plugins/aws/step_functions/step_functions_deployer.py](metaflow/plugins/aws/step_functions/step_functions_deployer.py)
- [metaflow/plugins/aws/step_functions/step_functions_deployer_objects.py](metaflow/plugins/aws/step_functions/step_functions_deployer_objects.py)
- [metaflow/plugins/pypi/conda_decorator.py](metaflow/plugins/pypi/conda_decorator.py)
- [metaflow/plugins/pypi/pypi_decorator.py](metaflow/plugins/pypi/pypi_decorator.py)
- [metaflow/runner/deployer.py](metaflow/runner/deployer.py)
- [metaflow/runner/deployer_impl.py](metaflow/runner/deployer_impl.py)
- [metaflow/runner/metaflow_runner.py](metaflow/runner/metaflow_runner.py)
- [metaflow/runner/nbdeploy.py](metaflow/runner/nbdeploy.py)
- [metaflow/runner/nbrun.py](metaflow/runner/nbrun.py)
- [metaflow/runner/subprocess_manager.py](metaflow/runner/subprocess_manager.py)
- [metaflow/runner/utils.py](metaflow/runner/utils.py)
- [test/unit/test_conda_decorator.py](test/unit/test_conda_decorator.py)
- [test/unit/test_pypi_decorator.py](test/unit/test_pypi_decorator.py)

</details>



This page documents the Python API for programmatically deploying Metaflow flows to production orchestrators, including the core `Deployer`, `DeployerImpl`, `DeployedFlow`, and `TriggeredRun` classes, their orchestrator-specific subclasses for Argo Workflows and AWS Step Functions, and the internal subprocess communication protocol that ties them together.

For running flows locally (not deploying to production), see the Runner API ([3.1](#3.1)). For the underlying orchestrator implementations (ArgoWorkflows, StepFunctions classes), see Orchestration Platforms ([4](#4)).

---

## Purpose

The Deployer API allows Python code to:
- Deploy a flow to a production orchestrator (e.g., Argo Workflows or AWS Step Functions).
- Trigger a deployed flow programmatically.
- Retrieve, monitor, and control running or previously triggered executions.
- Recover a handle to a deployed flow or triggered run by identifier, without re-deploying.

Internally, all operations are implemented by spawning CLI subprocesses and exchanging data via named pipes (FIFOs).

---

## Class Overview

**Class hierarchy diagram: Deployer API**

```mermaid
classDiagram
    class Deployer {
        +flow_file: str
        +show_output: bool
        +profile: str
        +env: dict
        +cwd: str
        +file_read_timeout: int
        +top_level_kwargs: dict
        +argo_workflows(**kwargs) ArgoWorkflowsDeployer
        +step_functions(**kwargs) StepFunctionsDeployer
    }

    class DeployerImpl {
        +TYPE: ClassVar[str]
        +flow_file: str
        +spm: SubprocessManager
        +api: MetaflowAPI
        +env_vars: dict
        +name: str
        +flow_name: str
        +metadata: str
        +deployer_kwargs: dict
        +create(**kwargs) DeployedFlow
        +_create(create_class, **kwargs) DeployedFlow
        +cleanup()
    }

    class ArgoWorkflowsDeployer {
        +TYPE = "argo-workflows"
        +create(**kwargs) ArgoWorkflowsDeployedFlow
        +deployed_flow_type() ArgoWorkflowsDeployedFlow
    }

    class StepFunctionsDeployer {
        +TYPE = "step-functions"
        +create(**kwargs) StepFunctionsDeployedFlow
        +deployed_flow_type() StepFunctionsDeployedFlow
    }

    class DeployedFlow {
        +TYPE: ClassVar[str]
        +deployer: DeployerImpl
        +name: str
        +flow_name: str
        +metadata: str
        +from_deployment(identifier, metadata, impl) DeployedFlow
        +list_deployed_flows(flow_name, impl) Iterator
        +get_triggered_run(identifier, run_id, metadata, impl) TriggeredRun
    }

    class ArgoWorkflowsDeployedFlow {
        +TYPE = "argo-workflows"
        +trigger(**kwargs) ArgoWorkflowsTriggeredRun
        +delete(**kwargs) bool
        +list_runs() list
        +from_deployment(identifier, metadata) ArgoWorkflowsDeployedFlow
        +list_deployed_flows(flow_name) Iterator
        +get_triggered_run(identifier, run_id, metadata) ArgoWorkflowsTriggeredRun
    }

    class StepFunctionsDeployedFlow {
        +TYPE = "step-functions"
        +trigger(**kwargs) StepFunctionsTriggeredRun
        +delete(**kwargs) bool
        +list_runs(states) list
        +production_token: str
    }

    class TriggeredRun {
        +deployer: DeployerImpl
        +pathspec: str
        +name: str
        +metadata_for_flow: str
        +run: Run
        +wait_for_run(check_interval, timeout)
    }

    class ArgoWorkflowsTriggeredRun {
        +status: str
        +is_running: bool
        +suspend(**kwargs) bool
        +unsuspend(**kwargs) bool
        +terminate(**kwargs) bool
        +wait_for_completion(check_interval, timeout)
    }

    class StepFunctionsTriggeredRun {
        +terminate(**kwargs) bool
    }

    Deployer --> DeployerImpl : creates via injected methods
    DeployerImpl <|-- ArgoWorkflowsDeployer
    DeployerImpl <|-- StepFunctionsDeployer
    DeployedFlow <|-- ArgoWorkflowsDeployedFlow
    DeployedFlow <|-- StepFunctionsDeployedFlow
    TriggeredRun <|-- ArgoWorkflowsTriggeredRun
    TriggeredRun <|-- StepFunctionsTriggeredRun
    ArgoWorkflowsDeployer --> ArgoWorkflowsDeployedFlow : create()
    StepFunctionsDeployer --> StepFunctionsDeployedFlow : create()
    ArgoWorkflowsDeployedFlow --> ArgoWorkflowsTriggeredRun : trigger()
    StepFunctionsDeployedFlow --> StepFunctionsTriggeredRun : trigger()
```

Sources: [metaflow/runner/deployer.py:1-471](), [metaflow/runner/deployer_impl.py:1-202](), [metaflow/plugins/argo/argo_workflows_deployer.py:1-107](), [metaflow/plugins/argo/argo_workflows_deployer_objects.py:1-400](), [metaflow/plugins/aws/step_functions/step_functions_deployer.py:1-98](), [metaflow/plugins/aws/step_functions/step_functions_deployer_objects.py:1-240]()

---

## Deployer

`Deployer` ([metaflow/runner/deployer.py:99-147]()) is the entry point. It takes a flow file path and top-level CLI options, then exposes one method per registered orchestrator. These methods return a `DeployerImpl` subclass instance.

```python
from metaflow import Deployer

d = Deployer("myflow.py", profile="prod")
argo_impl = d.argo_workflows(name="my-workflow")
deployed = argo_impl.create()
```

### DeployerMeta

`DeployerMeta` ([metaflow/runner/deployer.py:66-97]()) is the metaclass for `Deployer`. At class creation time, it iterates over `DEPLOYER_IMPL_PROVIDERS` (the registered deployer plugins) and injects one method per provider onto `Deployer`. Each injected method instantiates the corresponding `DeployerImpl` subclass, forwarding the `Deployer`'s configuration.

The method name on `Deployer` is derived from the provider's `TYPE` string with hyphens replaced by underscores (e.g., `"argo-workflows"` → `argo_workflows`).

Sources: [metaflow/runner/deployer.py:66-97]()

---

## DeployerImpl

`DeployerImpl` ([metaflow/runner/deployer_impl.py:22-202]()) is the abstract base class for all orchestrator-specific deployer implementations.

| Attribute | Description |
|-----------|-------------|
| `TYPE` | CLI group name (e.g., `"argo-workflows"`). Must be set by subclasses. |
| `spm` | `SubprocessManager` managing the deployment subprocess. |
| `api` | `MetaflowAPI` instance constructed from the flow file and CLI. |
| `env_vars` | Merged environment for subprocesses. |
| `name` | Populated after a successful `create()` with the deployed workflow name. |
| `flow_name` | The flow class name, populated after `create()`. |
| `metadata` | Metadata service string, populated after `create()`. |

### `_create` method

[metaflow/runner/deployer_impl.py:148-189]() implements the core deployment protocol:

1. Opens a temporary FIFO via `temporary_fifo()`.
2. Builds the CLI command: `python <flow.py> <TYPE> create --deployer-attribute-file <fifo_path>`.
3. Spawns the subprocess via `SubprocessManager.run_command()`.
4. Blocks on `handle_timeout()` reading the FIFO until the CLI writes a JSON payload.
5. Parses `name`, `flow_name`, `metadata` from the payload.
6. Waits for the subprocess to exit; if exit code is 0, returns the `create_class` instance.

### `deployer_kwargs` property

Each subclass implements `deployer_kwargs` to return the orchestrator-specific CLI group options (e.g., `name` for `--name`).

Sources: [metaflow/runner/deployer_impl.py:22-202]()

---

## Deployer Attribute File Protocol

Both deployment and trigger operations communicate data back to Python through a **named pipe (FIFO)** written to by the CLI subprocess.

**Deployment (`create`)** — the CLI writes:
```json
{"name": "<workflow_name>", "flow_name": "<FlowName>", "metadata": "<metadata_str>"}
```

**Trigger** — the CLI writes:
```json
{"name": "<run_id>", "metadata": "<metadata_str>", "pathspec": "<FlowName>/<run_id>"}
```

The `--deployer-attribute-file` CLI flag is the FIFO path passed by `DeployerImpl` to the subprocess. The CLI handlers write to this file and then continue normally.

**Sequence diagram: create() flow**

```mermaid
sequenceDiagram
    participant User
    participant "Deployer.argo_workflows()" as D
    participant "DeployerImpl._create()" as Impl
    participant "SubprocessManager" as SPM
    participant "CLI: argo-workflows create" as CLI
    participant "FIFO" as FIFO

    User->>D: argo_workflows(name="x")
    D-->>User: ArgoWorkflowsDeployer
    User->>Impl: create()
    Impl->>FIFO: mkfifo (temporary_fifo)
    Impl->>SPM: run_command([python, flow.py, argo-workflows, create, --deployer-attribute-file, fifo])
    SPM->>CLI: spawn subprocess
    CLI->>FIFO: write JSON {name, flow_name, metadata}
    CLI-->>SPM: exit 0
    Impl->>FIFO: read JSON (handle_timeout)
    Impl->>Impl: self.name, self.flow_name, self.metadata = parsed JSON
    Impl-->>User: ArgoWorkflowsDeployedFlow(deployer=self)
```

Sources: [metaflow/runner/deployer_impl.py:148-189](), [metaflow/runner/utils.py:54-74](), [metaflow/plugins/argo/argo_workflows_cli.py:281-290](), [metaflow/plugins/aws/step_functions/step_functions_cli.py:184-193]()

---

## DeployedFlow

`DeployedFlow` ([metaflow/runner/deployer.py:455-470]()) is the base class representing a successfully deployed flow. It holds a reference back to the `DeployerImpl` that created it and exposes `name`, `flow_name`, and `metadata`.

It is not instantiated directly. Subclasses add orchestrator-specific operations such as `trigger()`, `delete()`, and `list_runs()`.

### DeployedFlowMeta

`DeployedFlowMeta` ([metaflow/runner/deployer.py:219-452]()) is the metaclass for `DeployedFlow`. It injects the following class methods **only** onto `DeployedFlow` itself (not its subclasses):

| Injected class method | Description |
|---|---|
| `from_deployment(identifier, metadata, impl)` | Retrieves a `DeployedFlow` from an existing deployment identifier. |
| `list_deployed_flows(flow_name, impl)` | Lists all deployed flows for the given orchestrator. |
| `get_triggered_run(identifier, run_id, metadata, impl)` | Retrieves a `TriggeredRun` for an existing run. |

Additionally, for each registered `impl` (e.g., `argo_workflows`, `step_functions`), it injects:
- `from_<impl>(identifier, metadata)` — e.g., `from_argo_workflows`
- `list_<impl>(flow_name)` — e.g., `list_argo_workflows`
- `get_triggered_<impl>_run(identifier, run_id, metadata)` — e.g., `get_triggered_argo_workflows_run`

These delegate to the respective `DeployedFlow` subclass's class methods.

Sources: [metaflow/runner/deployer.py:219-452]()

---

## TriggeredRun

`TriggeredRun` ([metaflow/runner/deployer.py:149-216]()) represents an execution that has been triggered on a production orchestrator.

| Member | Description |
|---|---|
| `pathspec` | `"FlowName/run_id"` string, parsed from the FIFO payload. |
| `name` | The run ID or workflow execution name. |
| `run` (property) | Returns a `metaflow.Run` object or `None` if the `start` step has not begun. |
| `wait_for_run(check_interval, timeout)` | Polls `self.run` until it is non-`None`, or raises `TimeoutError`. |

The `run` property attempts `Run(self.pathspec, _namespace_check=False)` and catches `MetaflowNotFound`, returning `None` if the start task has not yet registered.

**Sequence diagram: trigger() flow**

```mermaid
sequenceDiagram
    participant User
    participant "ArgoWorkflowsDeployedFlow" as DF
    participant "DeployerImpl" as Impl
    participant "SubprocessManager" as SPM
    participant "CLI: argo-workflows trigger" as CLI
    participant "FIFO" as FIFO
    participant "metaflow.Run" as RunObj

    User->>DF: trigger(alpha=5)
    DF->>FIFO: mkfifo (temporary_fifo)
    DF->>SPM: run_command([python, flow.py, argo-workflows, trigger, --deployer-attribute-file, fifo, --alpha, 5])
    SPM->>CLI: spawn subprocess
    CLI->>FIFO: write JSON {name, metadata, pathspec}
    CLI-->>SPM: exit 0
    DF->>FIFO: read JSON (handle_timeout)
    DF-->>User: ArgoWorkflowsTriggeredRun(deployer=Impl, content=JSON)
    User->>DF: triggered_run.wait_for_run()
    loop poll
        DF->>RunObj: Run(pathspec)
        RunObj-->>DF: Run or MetaflowNotFound
    end
    DF-->>User: metaflow.Run
```

Sources: [metaflow/runner/deployer.py:149-216](), [metaflow/plugins/argo/argo_workflows_deployer_objects.py:350-430]()

---

## Argo Workflows Implementation

### ArgoWorkflowsDeployer

[metaflow/plugins/argo/argo_workflows_deployer.py:9-104]() — `TYPE = "argo-workflows"`. Accepts `deployer_kwargs` containing the optional `name` for the workflow template. Its `create()` delegates to `_create(ArgoWorkflowsDeployedFlow)`.

### ArgoWorkflowsDeployedFlow

[metaflow/plugins/argo/argo_workflows_deployer_objects.py:199-430]() — `TYPE = "argo-workflows"`.

| Method | Description |
|---|---|
| `trigger(**kwargs)` | Runs `argo-workflows trigger --deployer-attribute-file <fifo>`, returns `ArgoWorkflowsTriggeredRun`. |
| `delete(**kwargs)` | Runs `argo-workflows delete`. |
| `list_runs(**kwargs)` | Returns a list of `ArgoWorkflowsTriggeredRun` objects. |
| `from_deployment(identifier, metadata)` | Class method. Queries `ArgoClient` for the workflow template, extracts annotations, generates a fake flow file, and creates a `Deployer`/`ArgoWorkflowsDeployer` to back the result. |
| `list_deployed_flows(flow_name)` | Class method. Calls `ArgoWorkflows.list_templates()` and yields `ArgoWorkflowsDeployedFlow` objects. |
| `get_triggered_run(identifier, run_id, metadata)` | Class method. Returns an `ArgoWorkflowsTriggeredRun`. |

#### `from_deployment` internals

[metaflow/plugins/argo/argo_workflows_deployer_objects.py:238-311]() — When reconstructing a `DeployedFlow` from an existing deployment, the system cannot use the original flow file (it may not be present). Instead, it:

1. Queries the Argo `ArgoClient` for the workflow template metadata annotations (`metaflow/flow_name`, `metaflow/parameters`, `metaflow/branch_name`, etc.).
2. Calls `generate_fake_flow_file_contents()` ([metaflow/runner/deployer.py:11-58]()) to synthesize a minimal Python flow file with matching parameters and optionally a `@project` decorator.
3. Instantiates a `Deployer` with the fake file and calls `.argo_workflows()` on it.
4. Patches `d.name`, `d.flow_name`, and `d.metadata` directly.

### ArgoWorkflowsTriggeredRun

[metaflow/plugins/argo/argo_workflows_deployer_objects.py:22-197]():

| Method/Property | Description |
|---|---|
| `status` | Queries `ArgoWorkflows.get_workflow_status()` and adjusts based on the associated `Run` object. |
| `is_running` | `True` if `status` is `"Pending"` or `"Running"`. |
| `suspend(**kwargs)` | Runs `argo-workflows suspend <run_id>`. |
| `unsuspend(**kwargs)` | Runs `argo-workflows unsuspend <run_id>`. |
| `terminate(**kwargs)` | Runs `argo-workflows terminate <run_id>`. |
| `wait_for_completion(check_interval, timeout)` | Polls `is_running` until `False` or timeout. |

Sources: [metaflow/plugins/argo/argo_workflows_deployer.py:1-107](), [metaflow/plugins/argo/argo_workflows_deployer_objects.py:1-430]()

---

## AWS Step Functions Implementation

### StepFunctionsDeployer

[metaflow/plugins/aws/step_functions/step_functions_deployer.py:9-97]() — `TYPE = "step-functions"`. Accepts `deployer_kwargs` with an optional `name`. Its `create()` delegates to `_create(StepFunctionsDeployedFlow)`.

### StepFunctionsDeployedFlow

[metaflow/plugins/aws/step_functions/step_functions_deployer_objects.py:52-240]() — `TYPE = "step-functions"`.

| Method/Property | Description |
|---|---|
| `trigger(**kwargs)` | Runs `step-functions trigger --deployer-attribute-file <fifo>`, returns `StepFunctionsTriggeredRun`. |
| `delete(**kwargs)` | Runs `step-functions delete`. |
| `list_runs(states)` | Calls `StepFunctions.list()` directly; returns a list of `StepFunctionsTriggeredRun`. |
| `production_token` | Calls `StepFunctions.get_existing_deployment(name)`. |
| `from_deployment` | Not implemented; raises `NotImplementedError`. |
| `list_deployed_flows` | Not implemented; raises `NotImplementedError`. |
| `get_triggered_run` | Not implemented; raises `NotImplementedError`. |

### StepFunctionsTriggeredRun

[metaflow/plugins/aws/step_functions/step_functions_deployer_objects.py:11-50]() — Only adds:

| Method | Description |
|---|---|
| `terminate(**kwargs)` | Runs `step-functions terminate <run_id>`. |

Sources: [metaflow/plugins/aws/step_functions/step_functions_deployer.py:1-98](), [metaflow/plugins/aws/step_functions/step_functions_deployer_objects.py:1-240]()

---

## Plugin Registration

Deployer implementations are registered as plugins via `DEPLOYER_IMPL_PROVIDERS`. Both `DeployerMeta` and `DeployedFlowMeta` iterate this list to inject their methods.

**Plugin wiring diagram**

```mermaid
flowchart TD
    DEPLOYER_IMPL_PROVIDERS["DEPLOYER_IMPL_PROVIDERS\n(plugin registry)"]

    subgraph "DeployerMeta.__new__"
        DM_inject["inject method: argo_workflows()\ninto Deployer\nreturns ArgoWorkflowsDeployer(...)"]
        DM_inject2["inject method: step_functions()\ninto Deployer\nreturns StepFunctionsDeployer(...)"]
    end

    subgraph "DeployedFlowMeta.__new__"
        DFM_inject["inject classmethods:\nfrom_argo_workflows()\nlist_argo_workflows()\nget_triggered_argo_workflows_run()\netc.\ninto DeployedFlow"]
    end

    DEPLOYER_IMPL_PROVIDERS --> DM_inject
    DEPLOYER_IMPL_PROVIDERS --> DM_inject2
    DEPLOYER_IMPL_PROVIDERS --> DFM_inject

    ArgoWorkflowsDeployer["ArgoWorkflowsDeployer\n(TYPE='argo-workflows')"]
    StepFunctionsDeployer["StepFunctionsDeployer\n(TYPE='step-functions')"]
    ArgoWorkflowsDeployedFlow["ArgoWorkflowsDeployedFlow"]
    StepFunctionsDeployedFlow["StepFunctionsDeployedFlow"]

    DM_inject --> ArgoWorkflowsDeployer
    DM_inject2 --> StepFunctionsDeployer
    DFM_inject --> ArgoWorkflowsDeployedFlow
    DFM_inject --> StepFunctionsDeployedFlow
```

Sources: [metaflow/runner/deployer.py:66-97](), [metaflow/runner/deployer.py:219-452]()

---

## File and Module Map

| Concern | File |
|---|---|
| `Deployer`, `DeployerMeta`, `DeployedFlow`, `DeployedFlowMeta`, `TriggeredRun` | `metaflow/runner/deployer.py` |
| `DeployerImpl` base class | `metaflow/runner/deployer_impl.py` |
| Fake flow file generation | `metaflow/runner/deployer.py` (`generate_fake_flow_file_contents`) |
| Argo Workflows deployer | `metaflow/plugins/argo/argo_workflows_deployer.py` |
| Argo Workflows deployed/triggered objects | `metaflow/plugins/argo/argo_workflows_deployer_objects.py` |
| Step Functions deployer | `metaflow/plugins/aws/step_functions/step_functions_deployer.py` |
| Step Functions deployed/triggered objects | `metaflow/plugins/aws/step_functions/step_functions_deployer_objects.py` |
| FIFO utilities | `metaflow/runner/utils.py` |
| Notebook deployer wrapper | `metaflow/runner/nbdeploy.py` |
| Argo CLI (`--deployer-attribute-file`) | `metaflow/plugins/argo/argo_workflows_cli.py` |
| Step Functions CLI (`--deployer-attribute-file`) | `metaflow/plugins/aws/step_functions/step_functions_cli.py` |

---

## NBDeployer

`NBDeployer` ([metaflow/runner/nbdeploy.py:15-133]()) wraps `Deployer` for use from a Jupyter notebook cell. It extracts and writes the current cell's `FlowSpec` to a temporary file, then creates a standard `Deployer` pointing to that file. All attribute access is forwarded via `__getattr__` to the underlying `Deployer`.

```python
deployer = NBDeployer(MyFlow)
argo = deployer.argo_workflows(name="my-flow")
deployed = argo.create()
triggered = deployed.trigger(alpha=300)
triggered.wait_for_completion()
```

Call `cleanup()` explicitly when done to remove the temporary flow file.

Sources: [metaflow/runner/nbdeploy.py:1-133]()

---

## End-to-End Usage Pattern

```python
from metaflow import Deployer, DeployedFlow

# Deploy
with Deployer("myflow.py") as d:
    argo = d.argo_workflows(name="my-workflow")
    deployed = argo.create()          # ArgoWorkflowsDeployedFlow
    run1 = deployed.trigger(alpha=5)  # ArgoWorkflowsTriggeredRun
    run1.wait_for_run()               # blocks until start task registers
    print(run1.run)                   # metaflow.Run object

# Recover a deployed flow later (no flow file needed)
deployed2 = DeployedFlow.from_argo_workflows("my-workflow")
run2 = deployed2.trigger()

# Recover a previously triggered run
triggered = DeployedFlow.get_triggered_argo_workflows_run("my-workflow", "argo-xyz123")
print(triggered.status)
triggered.terminate()
```

Sources: [metaflow/runner/deployer.py:99-470](), [metaflow/plugins/argo/argo_workflows_deployer_objects.py:199-430]()

---

# Page: Orchestration Platforms

# Orchestration Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/metaflow_config.py](metaflow/metaflow_config.py)
- [metaflow/plugins/airflow/airflow.py](metaflow/plugins/airflow/airflow.py)
- [metaflow/plugins/argo/argo_workflows.py](metaflow/plugins/argo/argo_workflows.py)
- [metaflow/plugins/aws/batch/batch.py](metaflow/plugins/aws/batch/batch.py)
- [metaflow/plugins/aws/batch/batch_cli.py](metaflow/plugins/aws/batch/batch_cli.py)
- [metaflow/plugins/aws/batch/batch_client.py](metaflow/plugins/aws/batch/batch_client.py)
- [metaflow/plugins/aws/batch/batch_decorator.py](metaflow/plugins/aws/batch/batch_decorator.py)
- [metaflow/plugins/aws/step_functions/step_functions.py](metaflow/plugins/aws/step_functions/step_functions.py)
- [metaflow/plugins/kubernetes/kube_utils.py](metaflow/plugins/kubernetes/kube_utils.py)
- [metaflow/plugins/kubernetes/kubernetes.py](metaflow/plugins/kubernetes/kubernetes.py)
- [metaflow/plugins/kubernetes/kubernetes_cli.py](metaflow/plugins/kubernetes/kubernetes_cli.py)
- [metaflow/plugins/kubernetes/kubernetes_client.py](metaflow/plugins/kubernetes/kubernetes_client.py)
- [metaflow/plugins/kubernetes/kubernetes_decorator.py](metaflow/plugins/kubernetes/kubernetes_decorator.py)
- [metaflow/plugins/kubernetes/kubernetes_job.py](metaflow/plugins/kubernetes/kubernetes_job.py)
- [metaflow/plugins/kubernetes/kubernetes_jobsets.py](metaflow/plugins/kubernetes/kubernetes_jobsets.py)
- [test/unit/test_kubernetes.py](test/unit/test_kubernetes.py)

</details>



This document covers Metaflow's integration with production orchestration platforms for scalable workflow execution. These platforms enable automatic scheduling, dependency management, and distributed execution of Metaflow workflows in production environments.

Metaflow supports three primary orchestration platforms:

- **Argo Workflows** - Cloud-native workflow orchestration on Kubernetes with event-driven capabilities
- **AWS Step Functions** - Serverless workflow orchestration with AWS Batch compute integration  
- **Apache Airflow** - Traditional workflow orchestration with Kubernetes compute backend

Each platform compiles FlowSpec definitions into platform-specific representations while maintaining consistent execution semantics across environments.

For information about local execution and development environments, see [Core Execution Engine](#2). For programmatic deployment APIs, see [Deployer API](#3.2).

## Platform Architecture Overview

Metaflow's orchestration platforms follow a common pattern where workflows are compiled from FlowSpec definitions into platform-specific representations, then deployed and executed on the target infrastructure.

## Orchestration Platform Architecture

The diagram below maps user-facing concepts to the concrete compiler classes and output formats in the codebase.

```mermaid
graph TB
    subgraph "User_Definition" ["User Definition"]
        FlowSpec["FlowSpec\n(flow class)"]
        Decorators["@schedule @trigger\n@kubernetes @batch"]
    end

    subgraph "Compiler_Classes" ["Compiler Classes (plugins/)"]
        ArgoWorkflows["argo/argo_workflows.py\nArgoWorkflows"]
        StepFunctions["aws/step_functions/step_functions.py\nStepFunctions"]
        Airflow["airflow/airflow.py\nAirflow"]
    end

    subgraph "Platform_Outputs" ["Deployed Artifacts"]
        WorkflowTemplate["Argo WorkflowTemplate\n(Kubernetes CRD)"]
        StateMachine["AWS State Machine\n(JSON definition)"]
        AirflowDAG["Airflow DAG\n(Python file)"]
    end

    subgraph "Execution_Infrastructure" ["Execution Infrastructure"]
        ArgoController["Argo Workflows Controller"]
        SFNService["AWS Step Functions"]
        AirflowScheduler["Airflow Scheduler"]
    end

    subgraph "Compute_Backends" ["Compute Backends"]
        KubernetesJob["kubernetes_job.py\nKubernetesJob"]
        KubernetesJobSet["kubernetes_jobsets.py\nKubernetesJobSet"]
        BatchJob["batch/batch.py\nBatch"]
        KubernetesPods["KubernetesPodOperator"]
    end

    FlowSpec --> ArgoWorkflows
    FlowSpec --> StepFunctions
    FlowSpec --> Airflow

    ArgoWorkflows --> WorkflowTemplate
    StepFunctions --> StateMachine
    Airflow --> AirflowDAG

    WorkflowTemplate --> ArgoController
    StateMachine --> SFNService
    AirflowDAG --> AirflowScheduler

    ArgoController --> KubernetesJob
    ArgoController --> KubernetesJobSet
    SFNService --> BatchJob
    AirflowScheduler --> KubernetesPods
```

Sources: [metaflow/plugins/argo/argo_workflows.py:93-192](), [metaflow/plugins/aws/step_functions/step_functions.py:37-91](), [metaflow/plugins/airflow/airflow.py:61-114]()

## Core Orchestration Components

Each orchestration platform implements a common interface for workflow compilation, deployment, and execution management:

| Component | Argo Workflows | AWS Step Functions | Apache Airflow |
|-----------|----------------|-------------------|----------------|
| **Compiler Class** | `ArgoWorkflows` | `StepFunctions` | `Airflow` |
| **Client Class** | `ArgoClient` | `StepFunctionsClient` | File-based deployment |
| **Compiler file** | `argo/argo_workflows.py` | `aws/step_functions/step_functions.py` | `airflow/airflow.py` |
| **Output Format** | WorkflowTemplate YAML | State Machine JSON | Python DAG |
| **Scheduling** | `CronWorkflow` via `ArgoClient.schedule_workflow_template()` | `EventBridgeClient` | `schedule_interval` |
| **Compute Backend** | `KubernetesJob` / `KubernetesJobSet` | `Batch` / `BatchJob` | `KubernetesPodOperator` |
| **Event System** | Argo Events Sensors | EventBridge Rules | Airflow Sensors |
| **Resource Management** | K8s resource requests/limits | AWS Batch job definitions | K8s resource requests/limits |

## Platform Implementation Details

### Argo Workflows Implementation

The `ArgoWorkflows` class compiles FlowSpec definitions into Kubernetes-native WorkflowTemplates:

```mermaid
graph LR
    subgraph "ArgoWorkflows_Class" ["ArgoWorkflows Class"]
        compile_workflow["_compile_workflow_template()"]
        compile_sensor["_compile_sensor()"]
        process_params["_process_parameters()"]
        process_triggers["_process_triggers()"]
    end
    
    subgraph "ArgoClient_Methods" ["ArgoClient Methods"]
        register_template["register_workflow_template()"]
        schedule_template["schedule_workflow_template()"]
        trigger_template["trigger_workflow_template()"]
        delete_template["delete_workflow_template()"]
    end
    
    subgraph "Kubernetes_Resources" ["Kubernetes Resources"]
        WorkflowTemplate["WorkflowTemplate"]
        CronWorkflow["CronWorkflow"]
        Sensor["Argo Events Sensor"]
    end
    
    compile_workflow --> register_template
    compile_sensor --> register_template
    register_template --> WorkflowTemplate
    schedule_template --> CronWorkflow
    register_template --> Sensor
```

### AWS Step Functions Implementation

The `StepFunctions` class compiles workflows into AWS State Machine definitions:

```mermaid
graph LR
    subgraph "StepFunctions_Class" ["StepFunctions Class"]
        compile_method["_compile()"]
        batch_method["_batch()"]
        cron_method["_cron()"]
    end
    
    subgraph "AWS_Clients" ["AWS Clients"]
        SFNClient["StepFunctionsClient"]
        EventBridgeClient["EventBridgeClient"]
        BatchClient["BatchClient"]
    end
    
    subgraph "AWS_Resources" ["AWS Resources"]
        StateMachine["State Machine"]
        EventRule["EventBridge Rule"]
        BatchJobDef["Batch Job Definition"]
    end
    
    compile_method --> SFNClient
    cron_method --> EventBridgeClient
    batch_method --> BatchClient
    
    SFNClient --> StateMachine
    EventBridgeClient --> EventRule
    BatchClient --> BatchJobDef
```

### Apache Airflow Implementation

The `Airflow` class in [metaflow/plugins/airflow/airflow.py]() generates Python DAG files. Each Metaflow step becomes an `AirflowTask` backed by a `KubernetesPodOperator`.

```mermaid
graph LR
    subgraph "Airflow_Class" ["airflow/airflow.py :: Airflow"]
        get_schedule["_get_schedule()"]
        process_params["_process_parameters()"]
        compile_to_file["compile_to_file()"]
        create_task["_create_task()"]
    end

    subgraph "Airflow_Utils" ["airflow/airflow_utils.py"]
        AirflowTask["AirflowTask"]
        Workflow["Workflow"]
        AIRFLOW_MACROS["AIRFLOW_MACROS"]
    end

    subgraph "Airflow_Runtime" ["Airflow Runtime"]
        DAGFile["Python DAG File\n(dag.py template)"]
        KubePodOp["KubernetesPodOperator"]
        AirflowScheduler["Airflow Scheduler"]
    end

    get_schedule --> Workflow
    process_params --> AirflowTask
    create_task --> AirflowTask
    compile_to_file --> DAGFile
    AirflowTask --> KubePodOp
    DAGFile --> AirflowScheduler
    KubePodOp --> AirflowScheduler
```

Sources: [metaflow/plugins/airflow/airflow.py:61-114](), [metaflow/plugins/airflow/airflow.py:534-798]()

## Workflow Compilation Process

All platforms follow a similar compilation process that transforms FlowSpec definitions into platform-specific workflow representations:

### Workflow Compilation Process

Each orchestration platform traverses the `FlowGraph` and maps step node types to platform constructs. The `_compile_workflow_template()` method in `ArgoWorkflows` and `_compile()` in `StepFunctions` both implement this traversal.

```mermaid
graph TD
    subgraph "Graph_Analysis" ["FlowGraph Traversal"]
        FlowGraph["FlowGraph\n(graph.py)"]
        DAGNodes["graph.output_steps()"]
        NodeTypes["node.type:\nstart | linear | split\njoin | foreach | end"]
    end

    subgraph "Step_Processing" ["Per-Step Processing"]
        NodeDecorators["node.decorators"]
        StepDecorators["KubernetesDecorator\nBatchDecorator"]
        ResourceReqs["Resource Requirements\n(cpu, memory, gpu, image)"]
    end

    subgraph "Platform_Mapping" ["Platform-Specific Output"]
        ArgoTemplate["Argo: ContainerTemplate\n+ DAGTemplate"]
        SFNState["SFN: State\n(State / Map / Parallel)"]
        AirflowOperator["Airflow: AirflowTask\n(KubernetesPodOperator)"]
    end

    subgraph "Special_Constructs" ["Node Type Mappings"]
        ForeachArgo["foreach → DAGTemplate\n(fan-out)"]
        ForeachSFN["foreach → Map state\n+ DynamoDB cardinality"]
        SplitSFN["split → Parallel state\n(sub-workflows)"]
    end

    FlowGraph --> DAGNodes
    DAGNodes --> NodeTypes
    NodeTypes --> NodeDecorators
    NodeDecorators --> StepDecorators
    StepDecorators --> ResourceReqs

    ResourceReqs --> ArgoTemplate
    ResourceReqs --> SFNState
    ResourceReqs --> AirflowOperator

    NodeTypes --> ForeachArgo
    NodeTypes --> ForeachSFN
    NodeTypes --> SplitSFN
```

Sources: [metaflow/plugins/argo/argo_workflows.py:787-878](), [metaflow/plugins/aws/step_functions/step_functions.py:304-484](), [metaflow/plugins/airflow/airflow.py:230-534]()

### Parameter and Configuration Handling

Each platform implements parameter passing using different mechanisms:

```mermaid
graph TB
    subgraph "Flow_Parameters" ["Flow Parameters"]
        FlowParams["flow._get_parameters()"]
        ParamTypes["Parameter types: int, str, bool, JSON, IncludeFile"]
        ConfigParams["Config Parameters (IS_CONFIG_PARAMETER)"]
        DefaultValues["deploy_time_eval(default)"]
    end
    
    subgraph "Argo_Implementation" ["Argo Workflows"]
        ArgoArguments["Arguments().parameters()"]
        ArgoParams["Parameter(name).value()"]
        ArgoEvents["Event parameter mapping"]
    end
    
    subgraph "SFN_Implementation" ["Step Functions"]
        SFNInput["State Machine Input JSON"]
        SFNEnvVars["METAFLOW_PARAMETERS env var"]
        SFNDefaults["METAFLOW_DEFAULT_PARAMETERS"]
    end
    
    subgraph "Airflow_Implementation" ["Airflow"]
        AirflowParams["Airflow Params"]
        AirflowConfig["dag_config parameters"]
        TypeTransform["Type transformation dict"]
    end
    
    FlowParams --> ArgoArguments
    FlowParams --> SFNInput
    FlowParams --> AirflowParams
    
    ParamTypes --> ArgoParams
    ParamTypes --> SFNEnvVars
    ParamTypes --> TypeTransform
    
    ConfigParams --> ArgoEvents
    ConfigParams --> SFNDefaults
    ConfigParams --> AirflowConfig
```

Sources: [metaflow/plugins/argo/argo_workflows.py:488-549](), [metaflow/plugins/aws/step_functions/step_functions.py:484-516](), [metaflow/plugins/airflow/airflow.py:192-230]()

## Compute Resource Integration

### Kubernetes Integration

Argo Workflows and Airflow use the Kubernetes backend through the `@kubernetes` decorator:

```mermaid
graph TB
    subgraph "Kubernetes_Decorator" ["@kubernetes Decorator"]
        KubernetesDecorator["KubernetesDecorator"]
        ResourceDefaults["cpu: 1, memory: 4096, disk: 10240"]
        KubeConfig["namespace, service_account, image"]
    end
    
    subgraph "Kubernetes_Resources" ["Kubernetes Resources"]
        KubernetesJob["KubernetesJob"]
        KubernetesJobSet["KubernetesJobSet (parallel)"]
        PodSpec["V1PodSpec"]
        ContainerSpec["V1Container"]
    end
    
    subgraph "Resource_Specs" ["Resource Specifications"]
        ResourceRequests["qos_requests_and_limits()"]
        CPUMemory["CPU/Memory limits"]
        GPUVendor["GPU vendor: nvidia/amd"]
        Storage["ephemeral-storage"]
    end
    
    subgraph "Kubernetes_Client" ["Kubernetes Client"]
        KubernetesClient["KubernetesClient"]
        BatchV1Api["BatchV1Api"]
        CoreV1Api["CoreV1Api"]
    end
    
    KubernetesDecorator --> ResourceRequests
    ResourceRequests --> PodSpec
    PodSpec --> ContainerSpec
    ContainerSpec --> KubernetesJob
    
    KubernetesJob --> KubernetesClient
    KubernetesJobSet --> KubernetesClient
    KubernetesClient --> BatchV1Api
    KubernetesClient --> CoreV1Api
```

### AWS Batch Integration

Step Functions uses AWS Batch through the `@batch` decorator:

```mermaid
graph TB
    subgraph "Batch_Decorator" ["@batch Decorator"]
        BatchDecorator["BatchDecorator"]
        BatchDefaults["cpu: 1, memory: 4096, gpu: 0"]
        BatchConfig["image, queue, iam_role"]
    end
    
    subgraph "Batch_Resources" ["AWS Batch Resources"]
        BatchJob["BatchJob"]
        JobDefinition["Job Definition"]
        JobQueue["Job Queue"]
        ComputeEnvironment["Compute Environment"]
    end
    
    subgraph "Platform_Detection" ["Platform Detection"]
        PlatformType["EC2 | FARGATE | SPOT"]
        ExecutionRole["Fargate execution role"]
        LinuxParameters["Linux parameters for EC2"]
    end
    
    subgraph "Batch_Client" ["Batch Client"]
        BatchClient["BatchClient"]
        SubmitJob["submit_job()"]
        DescribeJobs["describe_jobs()"]
    end
    
    BatchDecorator --> JobDefinition
    JobDefinition --> PlatformType
    PlatformType --> ExecutionRole
    PlatformType --> LinuxParameters
    
    JobDefinition --> BatchJob
    BatchJob --> JobQueue
    JobQueue --> ComputeEnvironment
    
    BatchJob --> BatchClient
    BatchClient --> SubmitJob
    BatchClient --> DescribeJobs
```

Sources: [metaflow/plugins/kubernetes/kubernetes_decorator.py:54-139](), [metaflow/plugins/aws/batch/batch_decorator.py:31-137](), [metaflow/plugins/aws/batch/batch_client.py:143-201]()

## Scheduling and Event Systems

### Schedule Decorator Support

All platforms support the `@schedule` decorator with platform-specific implementations:

```mermaid
graph LR
    subgraph "Schedule Decorator"
        ScheduleDeco["@schedule(cron='...')"]
        CronExpr["Cron Expression"]
        Timezone["Timezone"]
    end
    
    subgraph "Platform Scheduling"
        CronWorkflow["Argo CronWorkflow"]
        EventBridge["AWS EventBridge"]
        AirflowSched["Airflow schedule_interval"]
    end
    
    ScheduleDeco --> CronExpr
    CronExpr --> CronWorkflow
    CronExpr --> EventBridge
    CronExpr --> AirflowSched
    
    Timezone --> CronWorkflow
    Timezone --> AirflowSched
```

## Event-Driven Execution

### Argo Events Integration

Argo Workflows supports event-driven execution through the `@trigger` and `@trigger_on_finish` decorators:

```mermaid
graph TB
    subgraph "Trigger_Decorators" ["Trigger Decorators"]
        TriggerDeco["@trigger(events=[...])"]
        TriggerOnFinish["@trigger_on_finish(flows=[...])"]
        EventValidation["Event name validation: ^[A-Za-z0-9_.-]+$"]
    end
    
    subgraph "Event_Processing" ["Event Processing"]
        ProcessTriggers["_process_triggers()"]
        EventNames["event['name']"]
        EventParameters["event['parameters']"]
        SanitizedNames["event['sanitized_name']"]
    end
    
    subgraph "Argo_Events_Resources" ["Argo Events Resources"]
        EventSource["EventSource"]
        EventBus["ARGO_EVENTS_EVENT_BUS"]
        Sensor["Sensor with triggers"]
        WebhookAuth["ARGO_EVENTS_WEBHOOK_AUTH"]
    end
    
    subgraph "Workflow_Triggering" ["Workflow Triggering"]
        SensorName["_sensor_name()"]
        CompileSensor["_compile_sensor()"]
        WorkflowExecution["Workflow Template execution"]
    end
    
    TriggerDeco --> ProcessTriggers
    TriggerOnFinish --> ProcessTriggers
    ProcessTriggers --> EventNames
    EventNames --> SanitizedNames
    
    SanitizedNames --> Sensor
    Sensor --> EventSource
    Sensor --> EventBus
    EventBus --> WorkflowExecution
    
    CompileSensor --> SensorName
    SensorName --> Sensor
```

### AWS EventBridge Integration

Step Functions uses AWS EventBridge for scheduled execution:

```mermaid
graph TB
    subgraph "Schedule_Decorator" ["@schedule Decorator"]
        ScheduleDeco["@schedule(cron='0 10 * * MON')"]
        CronValidation["Cron expression (no timezone support)"]
        ScheduleMethod["_cron()"]
    end
    
    subgraph "EventBridge_Client" ["EventBridge Client"]
        EventBridgeClient["EventBridgeClient"]
        CreateRule["cron().role_arn().schedule()"]
        RuleTarget["State machine ARN as target"]
    end
    
    subgraph "IAM_Roles" ["IAM Configuration"]
        EventsRole["EVENTS_SFN_ACCESS_IAM_ROLE"]
        SFNRole["SFN_IAM_ROLE"]
        Permission["Events -> Step Functions permission"]
    end
    
    subgraph "AWS_Resources" ["AWS Resources"]
        EventRule["EventBridge Rule"]
        StateMachine["Step Functions State Machine"]
        Execution["State Machine Execution"]
    end
    
    ScheduleDeco --> ScheduleMethod
    ScheduleMethod --> EventBridgeClient
    EventBridgeClient --> CreateRule
    CreateRule --> EventRule
    
    EventsRole --> Permission
    SFNRole --> StateMachine
    EventRule --> StateMachine
    StateMachine --> Execution
```

Sources: [metaflow/plugins/argo/argo_workflows.py:572-701](), [metaflow/plugins/aws/step_functions/step_functions.py:137-162](), [metaflow/plugins/aws/step_functions/event_bridge_client.py]()

## Environment and Code Management

### Code Package Distribution

All platforms handle code package distribution for workflow execution:

| Platform | Storage | Distribution Method |
|----------|---------|-------------------|
| **Argo Workflows** | S3/Azure/GS | Downloaded in init container |
| **AWS Step Functions** | S3 | Downloaded in Batch job |
| **Airflow** | S3/Azure/GS | Downloaded in Kubernetes pod |

### Environment Variables

Each platform configures environment variables for Metaflow runtime:

```mermaid
graph LR
    subgraph "Common Environment"
        CodeSHA["METAFLOW_CODE_SHA"]
        CodeURL["METAFLOW_CODE_URL"]
        ServiceURL["METAFLOW_SERVICE_URL"]
        Datastore["METAFLOW_DATASTORE_*"]
    end
    
    subgraph "Platform Specific"
        ArgoEnv["Argo Environment"]
        BatchEnv["Batch Environment"]
        AirflowEnv["Airflow Environment"]
    end
    
    subgraph "Runtime Context"
        RunID["METAFLOW_RUN_ID"]
        TaskID["METAFLOW_TASK_ID"]
        StepName["METAFLOW_STEP_NAME"]
    end
    
    CodeSHA --> ArgoEnv
    CodeSHA --> BatchEnv
    CodeSHA --> AirflowEnv
    
    CodeURL --> ArgoEnv
    CodeURL --> BatchEnv
    CodeURL --> AirflowEnv
    
    RunID --> ArgoEnv
    RunID --> BatchEnv
    RunID --> AirflowEnv
```

Sources: [metaflow/plugins/argo/argo_workflows.py:1150-1200](), [metaflow/plugins/aws/batch/batch.py:250-300](), [metaflow/plugins/kubernetes/kubernetes.py:235-300]()

## Management and Monitoring

### Lifecycle Management Operations

All orchestration platforms implement a consistent management interface:

```mermaid
graph TD
    subgraph "Common_Interface" ["Common Management Interface"]
        Deploy["deploy()"]
        Schedule["schedule()"]
        Trigger["trigger(name, parameters)"]
        Delete["delete(name)"]
        Terminate["terminate(flow_name, run_id)"]
    end
    
    subgraph "Argo_Operations" ["Argo Workflows Operations"]
        ArgoRegister["ArgoClient.register_workflow_template()"]
        ArgoSchedule["ArgoClient.schedule_workflow_template()"]
        ArgoTrigger["ArgoClient.trigger_workflow_template()"]
        ArgoDelete["ArgoClient.delete_workflow_template()"]
        ArgoTerminate["ArgoClient.terminate_workflow()"]
        ArgoSuspend["ArgoClient.suspend_workflow()"]
    end
    
    subgraph "SFN_Operations" ["Step Functions Operations"]
        SFNPush["StepFunctionsClient.push()"]
        SFNSchedule["EventBridgeClient.schedule()"]
        SFNTrigger["StepFunctionsClient.trigger()"]
        SFNDelete["StepFunctionsClient.delete()"]
        SFNTerminate["StepFunctionsClient.terminate_execution()"]
    end
    
    subgraph "Status_Operations" ["Status Operations"]
        GetStatus["get_workflow_status()"]
        GetExecution["get_execution()"]
        ListExecutions["list_executions()"]
        GetExistingDeployment["get_existing_deployment()"]
    end
    
    Deploy --> ArgoRegister
    Deploy --> SFNPush
    Schedule --> ArgoSchedule
    Schedule --> SFNSchedule
    Trigger --> ArgoTrigger
    Trigger --> SFNTrigger
    
    GetStatus --> ArgoClient
    GetExecution --> SFNClient
    ListExecutions --> SFNClient
```

### Error Handling and Monitoring

Each platform provides different levels of error handling and observability:

| Platform | Error Handling | Monitoring | Log Aggregation |
|----------|---------------|------------|-----------------|
| **Argo Workflows** | Workflow-level failure (`ArgoWorkflowsException`) | Argo UI, Kubernetes events | Container logs via K8s |
| **Step Functions** | State-level error (`StepFunctionsException`) | CloudWatch metrics | CloudWatch Logs |
| **Airflow** | Task-level retries (`AirflowException`) | Airflow UI, metrics | Kubernetes pod logs |

Metaflow's `@retry` decorator applies at all platforms to retry individual steps before the platform-level error is raised.

Sources: [metaflow/plugins/argo/argo_workflows.py:187-244](), [metaflow/plugins/aws/step_functions/step_functions.py:103-176](), [metaflow/plugins/argo/argo_client.py](), [metaflow/plugins/aws/step_functions/step_functions_client.py]()

### Error Handling and Retries

Platforms handle errors and retries at different levels:

| Level | Argo Workflows | Step Functions | Airflow |
|-------|----------------|----------------|---------|
| **Platform Level** | Workflow failure | State Machine failure | DAG failure |
| **Step Level** | Container restart | Batch job retry | Task retry |
| **Metaflow Level** | `@retry` decorator | `@retry` decorator | `@retry` decorator |

Sources: [metaflow/plugins/argo/argo_workflows.py:184-294](), [metaflow/plugins/aws/step_functions/step_functions.py:162-212](), [metaflow/plugins/airflow/airflow.py:165-181]()

---

# Page: Kubernetes and Argo Workflows

# Kubernetes and Argo Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/metaflow_config.py](metaflow/metaflow_config.py)
- [metaflow/plugins/airflow/airflow.py](metaflow/plugins/airflow/airflow.py)
- [metaflow/plugins/airflow/airflow_cli.py](metaflow/plugins/airflow/airflow_cli.py)
- [metaflow/plugins/argo/argo_client.py](metaflow/plugins/argo/argo_client.py)
- [metaflow/plugins/argo/argo_workflows.py](metaflow/plugins/argo/argo_workflows.py)
- [metaflow/plugins/argo/argo_workflows_cli.py](metaflow/plugins/argo/argo_workflows_cli.py)
- [metaflow/plugins/argo/argo_workflows_decorator.py](metaflow/plugins/argo/argo_workflows_decorator.py)
- [metaflow/plugins/argo/conditional_input_paths.py](metaflow/plugins/argo/conditional_input_paths.py)
- [metaflow/plugins/argo/generate_input_paths.py](metaflow/plugins/argo/generate_input_paths.py)
- [metaflow/plugins/aws/step_functions/step_functions_cli.py](metaflow/plugins/aws/step_functions/step_functions_cli.py)
- [metaflow/plugins/kubernetes/kube_utils.py](metaflow/plugins/kubernetes/kube_utils.py)
- [metaflow/plugins/kubernetes/kubernetes.py](metaflow/plugins/kubernetes/kubernetes.py)
- [metaflow/plugins/kubernetes/kubernetes_cli.py](metaflow/plugins/kubernetes/kubernetes_cli.py)
- [metaflow/plugins/kubernetes/kubernetes_client.py](metaflow/plugins/kubernetes/kubernetes_client.py)
- [metaflow/plugins/kubernetes/kubernetes_decorator.py](metaflow/plugins/kubernetes/kubernetes_decorator.py)
- [metaflow/plugins/kubernetes/kubernetes_job.py](metaflow/plugins/kubernetes/kubernetes_job.py)
- [metaflow/plugins/kubernetes/kubernetes_jobsets.py](metaflow/plugins/kubernetes/kubernetes_jobsets.py)
- [metaflow/plugins/pypi/conda_decorator.py](metaflow/plugins/pypi/conda_decorator.py)
- [metaflow/plugins/pypi/pypi_decorator.py](metaflow/plugins/pypi/pypi_decorator.py)
- [test/unit/test_conda_decorator.py](test/unit/test_conda_decorator.py)
- [test/unit/test_kubernetes.py](test/unit/test_kubernetes.py)
- [test/unit/test_pypi_decorator.py](test/unit/test_pypi_decorator.py)

</details>



This page explains how Metaflow integrates with Kubernetes and Argo Workflows for executing and orchestrating data workflows. It covers the architecture, deployment, and execution mechanisms that enable Metaflow workflows to run on Kubernetes infrastructure using both direct Kubernetes integration and Argo Workflows orchestration.

For information about AWS-specific workflow orchestration, see [AWS Step Functions](#3.2).

## Architecture Overview

Metaflow offers two levels of integration with Kubernetes:

1. **Kubernetes execution** - Running individual steps on Kubernetes pods using the `KubernetesDecorator`
2. **Argo Workflows orchestration** - Deploying and orchestrating entire workflows using the `ArgoWorkflows` class

These integrations allow users to leverage Kubernetes for scalable and fault-tolerant execution of workflows, while maintaining the same Metaflow development experience.

**Core System Architecture**

```mermaid
flowchart TB
    subgraph MetaflowCore["Metaflow Framework"]
        FlowSpec["FlowSpec"]
        KubernetesDecorator["KubernetesDecorator"]
        ArgoWorkflowsCLI["argo_workflows_cli.py"]
        ArgoWorkflowsClass["ArgoWorkflows"]
        ArgoClient["ArgoClient"]
        TriggerDecorator["TriggerDecorator"]
    end

    subgraph KubernetesExecution["Kubernetes Execution Layer"]
        Kubernetes["Kubernetes"]
        KubernetesClient["KubernetesClient"]
        KubernetesJob["KubernetesJob"]
        KubernetesJobSet["KubernetesJobSet"]
    end

    subgraph ArgoSystem["Argo Workflows System"]
        WorkflowTemplate["WorkflowTemplate"]
        Workflow["Workflow"]
        CronWorkflow["CronWorkflow"]
        Sensor["Sensor"]
        ArgoEvent["ArgoEvent"]
    end

    FlowSpec --> KubernetesDecorator
    FlowSpec --> ArgoWorkflowsCLI
    FlowSpec --> TriggerDecorator
    
    KubernetesDecorator --> Kubernetes
    Kubernetes --> KubernetesClient
    KubernetesClient --> KubernetesJob
    KubernetesClient --> KubernetesJobSet
    
    ArgoWorkflowsCLI --> ArgoWorkflowsClass
    ArgoWorkflowsClass --> ArgoClient
    TriggerDecorator --> ArgoWorkflowsClass
    
    ArgoClient --> WorkflowTemplate
    ArgoClient --> CronWorkflow
    ArgoClient --> Sensor
    ArgoEvent --> Sensor
    WorkflowTemplate --> Workflow
    CronWorkflow --> Workflow
    Sensor --> Workflow
```

Sources:
- [metaflow/plugins/argo/argo_workflows.py:87-180]()
- [metaflow/plugins/kubernetes/kubernetes_decorator.py:53-140]()
- [metaflow/plugins/kubernetes/kubernetes.py:75-85]()
- [metaflow/plugins/argo/argo_client.py:19-24]()
- [metaflow/plugins/events_decorator.py:14-66]()

## Kubernetes Integration

The Kubernetes integration in Metaflow is implemented through the `@kubernetes` decorator, which allows individual steps to be executed on Kubernetes pods.

### The @kubernetes Decorator

The `@kubernetes` decorator marks steps to be executed on Kubernetes pods and allows configuration of resources and other Kubernetes-specific settings.

```python
@kubernetes(cpu=4, memory=16384, image="python:3.8")
@step
def resource_intensive_step(self):
    # This code will run on a Kubernetes pod
    pass
```

Here's a diagram showing how the `@kubernetes` decorator works:

```mermaid
sequenceDiagram
    participant MetaflowFlow as "Metaflow Flow"
    participant KubeDecorator as "@kubernetes decorator"
    participant Client as "KubernetesClient"
    participant K8s as "Kubernetes API"
    participant Pod as "Kubernetes Pod"
    
    MetaflowFlow->>KubeDecorator: Execute step
    KubeDecorator->>Client: Create job specification
    Client->>Client: Configure job parameters
    Client->>K8s: Submit job
    K8s->>Pod: Create and run pod
    Pod->>Pod: Execute step code
    Pod->>Client: Return results
    Client->>KubeDecorator: Process results
    KubeDecorator->>MetaflowFlow: Continue flow
```

Sources:
- [metaflow/plugins/kubernetes/kubernetes_decorator.py:52-162](metaflow/plugins/kubernetes/kubernetes_decorator.py)
- [metaflow/plugins/kubernetes/kubernetes_cli.py:36-147](metaflow/plugins/kubernetes/kubernetes_cli.py)

### Configuration Options

The `@kubernetes` decorator supports numerous configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `cpu` | Number of CPU cores | 1 |
| `memory` | Memory in MB | 4096 |
| `disk` | Disk space in MB | 10240 |
| `image` | Docker image | python:<version> |
| `service_account` | Kubernetes service account | From KUBERNETES_SERVICE_ACCOUNT |
| `namespace` | Kubernetes namespace | From KUBERNETES_NAMESPACE |
| `gpu` | Number of GPUs | None |
| `gpu_vendor` | GPU vendor (nvidia, amd) | nvidia |
| `node_selector` | Node selector constraints | From KUBERNETES_NODE_SELECTOR |
| `tolerations` | Kubernetes tolerations | From KUBERNETES_TOLERATIONS |
| `persistent_volume_claims` | Persistent volume claims | From KUBERNETES_PERSISTENT_VOLUME_CLAIMS |
| `shared_memory` | Shared memory size in MB | From KUBERNETES_SHARED_MEMORY |
| `qos` | Quality of Service class | From KUBERNETES_QOS |

Sources:
- [metaflow/plugins/kubernetes/kubernetes_decorator.py:53-155](metaflow/plugins/kubernetes/kubernetes_decorator.py)
- [metaflow/metaflow_config.py:350-388](metaflow/metaflow_config.py)

### Kubernetes Job Execution

When executing a step with the `@kubernetes` decorator, the `KubernetesDecorator.runtime_step_cli()` method configures the execution, and the `Kubernetes.launch_job()` method creates either a `KubernetesJob` for single tasks or a `KubernetesJobSet` for parallel execution.

**Kubernetes Execution Flow**

```mermaid
sequenceDiagram
    participant FlowSpec as "FlowSpec"
    participant KubernetesDecorator as "KubernetesDecorator"
    participant Kubernetes as "Kubernetes"
    participant KubernetesClient as "KubernetesClient"
    participant K8sAPI as "Kubernetes API"
    participant KubernetesJob as "KubernetesJob"
    
    FlowSpec->>KubernetesDecorator: "runtime_step_cli()"
    KubernetesDecorator->>Kubernetes: "launch_job()"
    Kubernetes->>Kubernetes: "create_job_object() or create_jobset()"
    Kubernetes->>KubernetesClient: "job() or jobset()"
    KubernetesClient->>KubernetesJob: "create().execute()"
    KubernetesJob->>K8sAPI: "create_namespaced_job()"
    K8sAPI-->>KubernetesJob: "Pod running"
    KubernetesJob-->>Kubernetes: "Job status via wait()"
    Kubernetes-->>FlowSpec: "Execution complete"
```

**Job Creation Architecture**

```mermaid
flowchart TD
    subgraph JobCreation["Job Creation Process"]
        launch_job["Kubernetes.launch_job()"]
        create_job_object["create_job_object()"]
        create_jobset["create_jobset()"]
        KubernetesClient["KubernetesClient"]
    end
    
    subgraph JobTypes["Job Types"]
        KubernetesJob["KubernetesJob"]
        KubernetesJobSet["KubernetesJobSet"]
    end
    
    subgraph K8sResources["Kubernetes Resources"]
        V1Job["V1Job"]
        JobSetSpec["JobSet CustomResource"]
        V1Pod["V1Pod"]
    end
    
    launch_job --> create_job_object
    launch_job --> create_jobset
    create_job_object --> KubernetesClient
    create_jobset --> KubernetesClient
    KubernetesClient --> KubernetesJob
    KubernetesClient --> KubernetesJobSet
    KubernetesJob --> V1Job
    KubernetesJobSet --> JobSetSpec
    V1Job --> V1Pod
    JobSetSpec --> V1Pod
```

Sources:
- [metaflow/plugins/kubernetes/kubernetes.py:148-159]()
- [metaflow/plugins/kubernetes/kubernetes.py:458-497]()
- [metaflow/plugins/kubernetes/kubernetes_decorator.py:466-503]()
- [metaflow/plugins/kubernetes/kubernetes_client.py:163-167]()
- [metaflow/plugins/kubernetes/kubernetes_job.py:281-336]()
- [metaflow/plugins/kubernetes/kubernetes_jobsets.py:242-456]()

## Argo Workflows Integration

Argo Workflows integration allows deploying entire Metaflow workflows as Argo Workflow templates, enabling advanced orchestration features.

### Argo Workflows Architecture

The `ArgoWorkflows` class in `argo_workflows.py` is the core component that compiles Metaflow flows into Argo Workflow templates and manages their deployment through the `ArgoClient`.

**Argo Workflows Component Architecture**

```mermaid
flowchart TD
    subgraph MetaflowFramework["Metaflow Framework"]
        FlowSpec["FlowSpec"]
        argo_workflows_cli["argo_workflows_cli.py"]
        ArgoWorkflows["ArgoWorkflows"]
        ArgoClient["ArgoClient"]
        TriggerDecorator["TriggerDecorator"]
        ArgoWorkflowsInternalDecorator["ArgoWorkflowsInternalDecorator"]
    end
    
    subgraph ArgoSystem["Argo Workflows System"]
        WorkflowTemplate["WorkflowTemplate"]
        CronWorkflow["CronWorkflow"]
        Sensor["Sensor"]
        Workflow["Workflow"]
        ArgoEvent["ArgoEvent"]
    end
    
    subgraph CompilationProcess["Workflow Compilation"]
        _compile_workflow_template["_compile_workflow_template()"]
        _compile_sensor["_compile_sensor()"]
        _process_parameters["_process_parameters()"]
        _process_triggers["_process_triggers()"]
    end
    
    FlowSpec --> argo_workflows_cli
    argo_workflows_cli --> ArgoWorkflows
    ArgoWorkflows --> _compile_workflow_template
    ArgoWorkflows --> _compile_sensor
    ArgoWorkflows --> _process_parameters
    ArgoWorkflows --> _process_triggers
    ArgoWorkflows --> ArgoClient
    TriggerDecorator --> ArgoWorkflows
    ArgoWorkflowsInternalDecorator --> ArgoEvent
    
    ArgoClient --> WorkflowTemplate
    ArgoClient --> CronWorkflow
    ArgoClient --> Sensor
    WorkflowTemplate --> Workflow
    CronWorkflow --> Workflow
    Sensor --> Workflow
    ArgoEvent --> Sensor
```

Sources:
- [metaflow/plugins/argo/argo_workflows.py:87-180]()
- [metaflow/plugins/argo/argo_workflows.py:709-799]()
- [metaflow/plugins/argo/argo_client.py:19-75]()
- [metaflow/plugins/argo/argo_workflows_decorator.py:14-16]()
- [metaflow/plugins/events_decorator.py:14-66]()

### Deploying to Argo Workflows

Metaflow provides a dedicated CLI command for deploying workflows to Argo Workflows:

```bash
python flow.py argo-workflows create
```

This command deploys the flow as an Argo Workflow template, which can be triggered manually or set up with a schedule or other triggers.

The deployment process includes:
1. Validating the workflow
2. Packaging the code
3. Compiling the workflow template
4. Registering the template with Argo Workflows
5. Setting up scheduling and triggers

Sources:
- [metaflow/plugins/argo/argo_workflows_cli.py:90-305](metaflow/plugins/argo/argo_workflows_cli.py)
- [metaflow/plugins/argo/argo_workflows.py:184-460](metaflow/plugins/argo/argo_workflows.py)

### Workflow Template Compilation

The `ArgoWorkflows._compile_workflow_template()` method transforms a Metaflow `FlowSpec` into an Argo `WorkflowTemplate`. This compilation process handles DAG construction, parameter mapping, and resource specification.

**Workflow Template Structure**

```mermaid
flowchart TD
    subgraph CompilationProcess["_compile_workflow_template()"]
        ArgoWorkflows["ArgoWorkflows"]
        FlowGraph["FlowGraph.output_steps()"]
        WorkflowTemplate["WorkflowTemplate"]
        WorkflowSpec["WorkflowSpec"]
        ObjectMeta["ObjectMeta"]
    end
    
    subgraph TemplateComponents["Template Components"]
        DAGTemplate["DAGTemplate"]
        ContainerTemplate["ContainerTemplate"]  
        Arguments["Arguments"]
        Parameters["Parameters"]
        Metadata["Metadata"]
    end
    
    subgraph StepMapping["Step to Template Mapping"]
        MetaflowStep["Metaflow Step"]
        DAGTask["DAGTask"]
        PodTemplate["Pod Template"]
        KubernetesArgoJobSet["KubernetesArgoJobSet"]
    end
    
    ArgoWorkflows --> FlowGraph
    ArgoWorkflows --> WorkflowTemplate
    WorkflowTemplate --> WorkflowSpec
    WorkflowTemplate --> ObjectMeta
    WorkflowSpec --> DAGTemplate
    WorkflowSpec --> ContainerTemplate
    WorkflowSpec --> Arguments
    WorkflowSpec --> Parameters
    ObjectMeta --> Metadata
    
    MetaflowStep --> DAGTask
    DAGTask --> ContainerTemplate
    ContainerTemplate --> PodTemplate
    PodTemplate --> KubernetesArgoJobSet
```

**Template Compilation Details**

| Component | Method | Purpose |
|-----------|--------|---------|
| Parameters | `_process_parameters()` | Converts Metaflow parameters to Argo parameters |
| Triggers | `_process_triggers()` | Processes `@trigger` decorators for event dependencies |
| DAG Structure | `graph.output_steps()` | Extracts workflow DAG from FlowGraph |
| Step Templates | `_step_to_template()` | Converts each step to Argo template |
| JobSet Support | `KubernetesArgoJobSet` | Handles `@parallel` steps with gang scheduling |

Sources:
- [metaflow/plugins/argo/argo_workflows.py:709-799]()
- [metaflow/plugins/argo/argo_workflows.py:494-555]()
- [metaflow/plugins/argo/argo_workflows.py:578-707]()
- [metaflow/plugins/kubernetes/kubernetes_jobsets.py:479-1073]()

### Scheduling and Triggers

Argo Workflows integration supports several triggering mechanisms:

1. **Manual trigger** - Using the `argo-workflows trigger` command
2. **Schedule-based trigger** - Using Argo's CronWorkflow
3. **Event-based trigger** - Using Argo Events with the `@trigger` decorator

```mermaid
flowchart LR
    subgraph Triggers["Triggering Mechanisms"]
        Manual["Manual Trigger"]
        Cron["Schedule Trigger"]
        Event["Event Trigger"]
    end
    
    subgraph ArgoComponents["Argo Components"]
        WorkflowTmpl["WorkflowTemplate"]
        CronWorkflow["CronWorkflow"]
        ArgoSensor["Sensor"]
        ArgoEventSource["EventSource"]
    end
    
    Manual --> WorkflowTmpl
    Cron --> CronWorkflow
    Event --> ArgoSensor
    ArgoSensor --> ArgoEventSource
    CronWorkflow --> WorkflowTmpl
    ArgoSensor --> WorkflowTmpl
```

Sources:
- [metaflow/plugins/argo/argo_workflows.py:396-443](metaflow/plugins/argo/argo_workflows.py)
- [metaflow/plugins/argo/argo_workflows_cli.py:657-722](metaflow/plugins/argo/argo_workflows_cli.py)
- [metaflow/plugins/argo/argo_events.py:36-98](metaflow/plugins/argo/argo_events.py)

## Advanced Features

## Parallel Execution with JobSets

Metaflow supports parallel execution in Kubernetes using `KubernetesJobSet` for steps with the `@parallel` decorator. The `KubernetesArgoJobSet` provides gang scheduling of parallel tasks, ensuring all tasks are scheduled together.

**JobSet Architecture for Parallel Execution**

```mermaid
flowchart TD
    subgraph ParallelExecution["Parallel Step Execution"]
        ParallelDecorator["@parallel decorator"]
        KubernetesDecorator["@kubernetes decorator"]
        Kubernetes["Kubernetes.launch_job()"]
        create_jobset["create_jobset()"]
    end
    
    subgraph JobSetImplementation["JobSet Implementation"]
        KubernetesJobSet["KubernetesJobSet"]
        KubernetesArgoJobSet["KubernetesArgoJobSet"]
        JobSetSpec["JobSetSpec"]
        ControlJobSpec["Control JobSpec"]
        WorkerJobSpec["Worker JobSpec"]
    end
    
    subgraph K8sResources["Kubernetes Resources"]
        JobSetCustomResource["JobSet CustomResource"]
        ControlJob["Control Job"]
        WorkerJobs["Worker Jobs (1..n)"]
        ControlPod["Control Pod"]
        WorkerPods["Worker Pods"]
    end
    
    ParallelDecorator --> KubernetesDecorator
    KubernetesDecorator --> Kubernetes
    Kubernetes --> create_jobset
    create_jobset --> KubernetesJobSet
    KubernetesJobSet --> KubernetesArgoJobSet
    KubernetesArgoJobSet --> JobSetSpec
    JobSetSpec --> ControlJobSpec
    JobSetSpec --> WorkerJobSpec
    
    ControlJobSpec --> JobSetCustomResource
    WorkerJobSpec --> JobSetCustomResource
    JobSetCustomResource --> ControlJob
    JobSetCustomResource --> WorkerJobs
    ControlJob --> ControlPod
    WorkerJobs --> WorkerPods
```

### JobSet Configuration

The `KubernetesJobSet` configures control and worker jobs with specific environment variables:

| Component | Environment Variables | Purpose |
|-----------|----------------------|---------|
| Control Job | `UBF_CONTEXT=UBF_CONTROL`, `MF_CONTROL_INDEX=0` | Manages parallel execution |
| Worker Jobs | `UBF_CONTEXT=UBF_TASK`, `MF_WORKER_REPLICA_INDEX` | Execute parallel tasks |
| All Jobs | `MF_MASTER_ADDR`, `MF_MASTER_PORT`, `MF_WORLD_SIZE` | Inter-pod communication |

**JobSet Status Management**

The `RunningJobSet` class monitors JobSet execution through the `JobsetStatus` namedtuple:

```python
JobsetStatus = namedtuple("JobsetStatus", [
    "control_pod_failed", "control_exit_code", "control_pod_status",
    "control_started", "control_completed", "worker_pods_failed",
    "workers_are_suspended", "workers_have_started",
    "all_jobs_are_suspended", "jobset_finished", "jobset_failed",
    "status_unknown", "jobset_was_terminated", "some_jobs_are_running"
])
```

Sources:
- [metaflow/plugins/kubernetes/kubernetes_jobsets.py:54-72]()
- [metaflow/plugins/kubernetes/kubernetes_jobsets.py:242-456]()
- [metaflow/plugins/kubernetes/kubernetes.py:160-241]()
- [metaflow/plugins/kubernetes/kubernetes_jobsets.py:479-598]()

## Event-Driven Workflows

Metaflow integrates with Argo Events through the `TriggerDecorator` (`@trigger`) and event publishing via the `ArgoEvent` class. The `ArgoWorkflowsInternalDecorator` handles event metadata and automatic event emission.

**Event System Architecture**

```mermaid
flowchart TD
    subgraph MetaflowEventSystem["Metaflow Event System"]
        TriggerDecorator["TriggerDecorator"]
        TriggerOnFinishDecorator["TriggerOnFinishDecorator"]
        ArgoWorkflowsInternalDecorator["ArgoWorkflowsInternalDecorator"]
        ArgoEvent["ArgoEvent"]
        Trigger["current.trigger"]
    end
    
    subgraph ArgoEventsInfrastructure["Argo Events Infrastructure"]
        EventBus["EventBus"]
        EventSource["EventSource"]
        Sensor["Sensor"]
        WebhookEventSource["Webhook EventSource"]
    end
    
    subgraph WorkflowExecution["Workflow Execution"]
        ArgoWorkflow["Argo Workflow"]
        WorkflowTemplate["WorkflowTemplate"]
        SensorTrigger["Sensor Trigger"]
    end
    
    TriggerDecorator --> ArgoWorkflowsInternalDecorator
    TriggerOnFinishDecorator --> ArgoWorkflowsInternalDecorator
    ArgoWorkflowsInternalDecorator --> Sensor
    ArgoEvent --> WebhookEventSource
    WebhookEventSource --> EventBus
    Sensor --> EventBus
    Sensor --> SensorTrigger
    SensorTrigger --> WorkflowTemplate
    WorkflowTemplate --> ArgoWorkflow
    ArgoWorkflowsInternalDecorator --> Trigger
```

### Event Processing Flow

The event processing follows these key steps:

1. **Event Declaration**: `TriggerDecorator.process_event_name()` processes `@trigger` decorator attributes
2. **Sensor Generation**: `ArgoWorkflows._compile_sensor()` creates Argo Events sensors
3. **Event Emission**: `ArgoEvent.publish()` sends events to the webhook endpoint
4. **Event Consumption**: `ArgoWorkflowsInternalDecorator.task_pre_step()` processes incoming event metadata

**Event Trigger Implementation**

```mermaid
sequenceDiagram
    participant Flow as "FlowSpec with @trigger"
    participant TriggerDecorator as "TriggerDecorator"
    participant ArgoWorkflows as "ArgoWorkflows"
    participant ArgoClient as "ArgoClient"
    participant ArgoEvents as "Argo Events"
    participant ArgoWorkflow as "Argo Workflow"
    
    Flow->>TriggerDecorator: "@trigger(event='my-event')"
    TriggerDecorator->>TriggerDecorator: "process_event_name()"
    TriggerDecorator->>ArgoWorkflows: "triggers processed"
    ArgoWorkflows->>ArgoWorkflows: "_compile_sensor()"
    ArgoWorkflows->>ArgoClient: "register_sensor()"
    ArgoClient->>ArgoEvents: "Create Sensor resource"
    ArgoEvents->>ArgoEvents: "Wait for event"
    Note over ArgoEvents: Event published via ArgoEvent.publish()
    ArgoEvents->>ArgoWorkflow: "Trigger workflow"
    ArgoWorkflow->>ArgoWorkflow: "Set event environment variables"
```

### Event Publishing with ArgoEvent

The `ArgoEvent` class enables workflows to publish events that can trigger other workflows:

```python
from metaflow.integrations import ArgoEvent

# Publish an event
event = ArgoEvent("data-processed")
event.add_to_payload("table_name", "users")
event.safe_publish()  # Only publishes when running on Argo Workflows
```

Sources:
- [metaflow/plugins/events_decorator.py:14-206]()
- [metaflow/plugins/argo/argo_workflows.py:578-707]()
- [metaflow/plugins/argo/argo_events.py:21-98]()
- [metaflow/plugins/argo/argo_workflows_decorator.py:14-83]()
- [metaflow/integrations.py:20]()

### Notifications and Monitoring

Argo Workflows integration supports notifications for workflow completion or failure, through:

1. Slack webhooks
2. PagerDuty integration
3. Incident.io integration

These can be configured during deployment with options like `--notify-on-error`, `--notify-on-success`, and various notification endpoint configurations.

Sources:
- [metaflow/plugins/argo/argo_workflows_cli.py:152-186](metaflow/plugins/argo/argo_workflows_cli.py)
- [metaflow/plugins/argo/argo_workflows.py:159-168](metaflow/plugins/argo/argo_workflows.py)

## Configuration Options

The Kubernetes and Argo Workflows integration can be configured through various environment variables and Metaflow configuration settings defined in `metaflow_config.py`:

### Kubernetes Configuration

| Configuration | Description | Default | Config Variable |
|---------------|-------------|---------|-----------------|
| `KUBERNETES_NAMESPACE` | Kubernetes namespace | `default` | `KUBERNETES_NAMESPACE` |
| `KUBERNETES_SERVICE_ACCOUNT` | Service account for Kubernetes jobs | None | `KUBERNETES_SERVICE_ACCOUNT` |
| `KUBERNETES_CONTAINER_IMAGE` | Default container image | None | `KUBERNETES_CONTAINER_IMAGE` |
| `KUBERNETES_CONTAINER_REGISTRY` | Default container registry | None | `KUBERNETES_CONTAINER_REGISTRY` |
| `KUBERNETES_NODE_SELECTOR` | Default node selectors | None | `KUBERNETES_NODE_SELECTOR` |
| `KUBERNETES_TOLERATIONS` | Default tolerations | None | `KUBERNETES_TOLERATIONS` |
| `KUBERNETES_QOS` | Default QoS class | `burstable` | `KUBERNETES_QOS` |
| `KUBERNETES_CPU` | Default CPU allocation | None | `KUBERNETES_CPU` |
| `KUBERNETES_MEMORY` | Default memory allocation | None | `KUBERNETES_MEMORY` |
| `KUBERNETES_DISK` | Default disk allocation | None | `KUBERNETES_DISK` |
| `KUBERNETES_SECRETS` | Default Kubernetes secrets | None | `KUBERNETES_SECRETS` |

### Argo Workflows Configuration

| Configuration | Description | Default | Config Variable |
|---------------|-------------|---------|-----------------|
| `ARGO_WORKFLOWS_UI_URL` | URL to Argo Workflows UI | None | `ARGO_WORKFLOWS_UI_URL` |
| `ARGO_WORKFLOWS_KUBERNETES_SECRETS` | Argo-specific Kubernetes secrets | None | `ARGO_WORKFLOWS_KUBERNETES_SECRETS` |
| `ARGO_WORKFLOWS_ENV_VARS_TO_SKIP` | Environment variables to skip | None | `ARGO_WORKFLOWS_ENV_VARS_TO_SKIP` |
| `ARGO_WORKFLOWS_CAPTURE_ERROR_SCRIPT` | Error capture script | None | `ARGO_WORKFLOWS_CAPTURE_ERROR_SCRIPT` |

### Argo Events Configuration

| Configuration | Description | Default | Config Variable |
|---------------|-------------|---------|-----------------|
| `ARGO_EVENTS_EVENT_BUS` | Argo Events event bus | `default` | `ARGO_EVENTS_EVENT_BUS` |
| `ARGO_EVENTS_EVENT_SOURCE` | Event source name | None | `ARGO_EVENTS_EVENT_SOURCE` |
| `ARGO_EVENTS_EVENT` | Event name | None | `ARGO_EVENTS_EVENT` |
| `ARGO_EVENTS_WEBHOOK_URL` | Webhook URL for Argo Events | None | `ARGO_EVENTS_WEBHOOK_URL` |
| `ARGO_EVENTS_SERVICE_ACCOUNT` | Service account for Argo Events | None | `ARGO_EVENTS_SERVICE_ACCOUNT` |
| `ARGO_EVENTS_WEBHOOK_AUTH` | Webhook authentication method | `none` | `ARGO_EVENTS_WEBHOOK_AUTH` |

### JobSet Configuration

| Configuration | Description | Default | Config Variable |
|---------------|-------------|---------|-----------------|
| `KUBERNETES_JOBSET_GROUP` | JobSet API group | `jobset.x-k8s.io` | `KUBERNETES_JOBSET_GROUP` |
| `KUBERNETES_JOBSET_VERSION` | JobSet API version | `v1alpha2` | `KUBERNETES_JOBSET_VERSION` |

Sources:
- [metaflow/metaflow_config.py:348-411]()
- [metaflow/metaflow_config.py:392-397]()
- [metaflow/metaflow_config.py:268-269]()

## How Argo Workflows Manages Pods

Argo Workflows transforms each Metaflow step into an Argo Workflow task, which creates and manages Kubernetes pods. The workflow execution follows these steps:

1. A workflow template is created from the Metaflow flow
2. When triggered, a workflow instance is created from the template
3. Argo Workflows controller creates pods for each step according to the DAG
4. Steps execute in the defined order with proper dependency management
5. Results and artifacts are stored in the configured datastore

```mermaid
sequenceDiagram
    participant User as "User"
    participant ArgoWorkflows as "Argo Workflows"
    participant K8sAPI as "Kubernetes API"
    participant Pod as "Kubernetes Pods"
    participant DS as "Metaflow Datastore"
    
    User->>ArgoWorkflows: Deploy workflow template
    User->>ArgoWorkflows: Trigger workflow
    ArgoWorkflows->>ArgoWorkflows: Create workflow instance
    ArgoWorkflows->>K8sAPI: Create pod for start step
    K8sAPI->>Pod: Run start step
    Pod->>DS: Store step results
    Pod->>ArgoWorkflows: Report completion
    ArgoWorkflows->>K8sAPI: Create pods for next steps
    K8sAPI->>Pod: Run next steps
    Pod->>DS: Store step results
    Pod->>ArgoWorkflows: Report completion
    Note over ArgoWorkflows,Pod: Process continues until all steps complete
    ArgoWorkflows->>User: Workflow completed
```

Sources:
- [metaflow/plugins/argo/argo_workflows.py:798-856](metaflow/plugins/argo/argo_workflows.py)
- [metaflow/plugins/argo/argo_workflows_decorator.py:14-108](metaflow/plugins/argo/argo_workflows_decorator.py)

## Limitations and Considerations

When using Kubernetes and Argo Workflows integration, be aware of the following:

1. The datastore must be set to S3, Azure Blob Storage, or Google Cloud Storage (`--datastore=s3`, `--datastore=azure`, or `--datastore=gs`)
2. Some decorators are not supported with Argo Workflows, such as `@snowpark`, `@slurm`, and `@nvidia`
3. Python version must be 3.5 or higher for Argo Workflows integration
4. Workflow names in Argo must comply with DNS subdomain name requirements (lowercase alphanumeric characters, '-' or '.' only)
5. Argo Workflows has a limit of 253 characters for workflow names

Sources:
- [metaflow/plugins/argo/argo_workflows_cli.py:39-43](metaflow/plugins/argo/argo_workflows_cli.py)
- [metaflow/plugins/argo/argo_workflows_cli.py:345-360](metaflow/plugins/argo/argo_workflows_cli.py)
- [metaflow/plugins/kubernetes/kubernetes_decorator.py:319-332](metaflow/plugins/kubernetes/kubernetes_decorator.py)

---

# Page: AWS Step Functions and Batch

# AWS Step Functions and Batch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/plugins/aws/aws_utils.py](metaflow/plugins/aws/aws_utils.py)
- [metaflow/plugins/aws/batch/batch.py](metaflow/plugins/aws/batch/batch.py)
- [metaflow/plugins/aws/batch/batch_cli.py](metaflow/plugins/aws/batch/batch_cli.py)
- [metaflow/plugins/aws/batch/batch_client.py](metaflow/plugins/aws/batch/batch_client.py)
- [metaflow/plugins/aws/batch/batch_decorator.py](metaflow/plugins/aws/batch/batch_decorator.py)
- [metaflow/plugins/aws/step_functions/dynamo_db_client.py](metaflow/plugins/aws/step_functions/dynamo_db_client.py)
- [metaflow/plugins/aws/step_functions/event_bridge_client.py](metaflow/plugins/aws/step_functions/event_bridge_client.py)
- [metaflow/plugins/aws/step_functions/set_batch_environment.py](metaflow/plugins/aws/step_functions/set_batch_environment.py)
- [metaflow/plugins/aws/step_functions/step_functions.py](metaflow/plugins/aws/step_functions/step_functions.py)
- [metaflow/plugins/aws/step_functions/step_functions_client.py](metaflow/plugins/aws/step_functions/step_functions_client.py)
- [metaflow/plugins/aws/step_functions/step_functions_decorator.py](metaflow/plugins/aws/step_functions/step_functions_decorator.py)
- [test/unit/test_compute_resource_attributes.py](test/unit/test_compute_resource_attributes.py)

</details>



This page covers Metaflow's production orchestration on AWS using **AWS Step Functions** as the workflow engine and **AWS Batch** as the compute backend. It documents the `StepFunctions` compilation and deployment class, the `BatchDecorator` and `Batch` job management layer, supporting clients (`DynamoDbClient`, `EventBridgeClient`, `StepFunctionsClient`, `BatchClient`), the `StepFunctionsInternalDecorator` runtime hook, and the CLI commands for both systems.

For programmatic deployment via the Deployer API, see [3.2](). For Kubernetes and Argo Workflows, see [4.1](). For event-driven triggers, see [4.3]().

---

## Overview

When a Metaflow flow is deployed to Step Functions (`step-functions create`), the following happens:

1. The flow graph is compiled into an AWS Step Functions state machine definition (JSON).
2. Each step becomes an AWS Batch job invocation embedded in a `Task` state.
3. The state machine is pushed to AWS using `StepFunctionsClient`.
4. Optionally, an AWS EventBridge rule is registered for cron-based scheduling.
5. At runtime, foreach fan-out cardinalities and parent task IDs are tracked via DynamoDB.

**System architecture diagram:**

```mermaid
flowchart TD
    subgraph "Deploy Time"
        A["StepFunctions.__init__"] --> B["StepFunctions._compile()"]
        B --> C["Workflow / State / Map / Parallel objects"]
        C --> D["StepFunctionsClient.push()"]
        D --> E["AWS Step Functions State Machine"]
        A --> F["EventBridgeClient.schedule()"]
        F --> G["AWS EventBridge Cron Rule"]
    end

    subgraph "Run Time"
        E --> H["AWS Step Functions Execution"]
        H --> I["AWS Batch Job (per step)"]
        I --> J["BatchJob.execute()"]
        J --> K["RunningJob (polling)"]
        I --> L["DynamoDbClient (foreach state)"]
        L --> M["AWS DynamoDB Table"]
        I --> N["StepFunctionsInternalDecorator.task_finished()"]
        N --> L
    end
```

Sources: [metaflow/plugins/aws/step_functions/step_functions.py:37-91](), [metaflow/plugins/aws/step_functions/event_bridge_client.py:1-88](), [metaflow/plugins/aws/step_functions/dynamo_db_client.py:1-62](), [metaflow/plugins/aws/batch/batch.py:55-61]()

---

## StepFunctions Class

The `StepFunctions` class in [metaflow/plugins/aws/step_functions/step_functions.py:37-484]() is the central object for deploy-time compilation and lifecycle management.

### Constructor parameters

| Parameter | Type | Purpose |
|---|---|---|
| `name` | str | State machine name |
| `graph` | FlowGraph | Compiled DAG |
| `flow` | FlowSpec | Flow object |
| `code_package_url` | str | S3 URL of code package |
| `production_token` | str | Authorization token |
| `metadata` | MetadataProvider | Metadata backend |
| `max_workers` | int | Map state `maxConcurrency` |
| `workflow_timeout` | int | State machine timeout (seconds) |
| `use_distributed_map` | bool | Enable Step Functions Distributed Map |
| `compress_state_machine` | bool | Compress state definition before upload |

### Lifecycle methods

| Method | Description |
|---|---|
| `_compile()` | Walks the flow graph and builds the state machine definition |
| `deploy(log_execution_history)` | Calls `StepFunctionsClient.push()` to create or update the state machine |
| `schedule()` | Calls `EventBridgeClient.schedule()` to set up a cron rule |
| `trigger(name, parameters)` | Starts a new execution with parameters |
| `delete(name)` | Removes both the state machine and any EventBridge rule |
| `get_existing_deployment(name)` | Returns `(owner, production_token)` from the deployed state machine |
| `list(name, states)` | Lists executions filtered by status |
| `get_execution(state_machine_name, name)` | Returns execution ARN and metadata for a named execution |

Sources: [metaflow/plugins/aws/step_functions/step_functions.py:109-302]()

---

## Graph Compilation

`StepFunctions._compile()` performs a depth-first traversal of the flow graph, converting each node type to the appropriate Step Functions state construct. The internal `_visit()` function returns a `Workflow` object.

**Node type mapping:**

| Flow node type | Step Functions construct |
|---|---|
| `start`, `linear`, `join` | `Task` state (AWS Batch) chained with `.next()` |
| `split` | `Parallel` state with one sub-workflow per branch |
| `foreach` | `Map` state with a DynamoDB cardinality lookup preceding it |
| `end` | `Task` state with `.end()` |
| `split-switch`, `parallel_foreach` | **Not supported** — raises `StepFunctionsException` |

**Compilation flow diagram:**

```mermaid
flowchart TD
    start_node["node.type == start/linear/join"] --> task_state["State(node.name).batch(...)"]
    task_state --> next_state[".next(out_funcs[0])"]
    next_state --> recurse["_visit(next_node, workflow)"]

    split_node["node.type == split"] --> parallel["Parallel(branch_name)"]
    parallel --> sub_wf["sub-workflow per branch\n_visit(branch_node, Workflow(...))"]
    sub_wf --> resume["_visit(matching_join, workflow)"]

    foreach_node["node.type == foreach"] --> dyn["State(cardinality_state_name)\n.dynamo_db(SFN_DYNAMO_DB_TABLE)"]
    dyn --> map["Map(iterator_name)\n.items_path($.Result.Item.for_each_cardinality.NS)"]
    map --> foreach_iter["_visit(out_funcs[0], Workflow(...))"]
    foreach_iter --> join_resume["_visit(matching_join, workflow)"]

    end_node["node.type == end"] --> end_state["State(node.name).end()"]
```

Sources: [metaflow/plugins/aws/step_functions/step_functions.py:304-484]()

### State objects

The internal DSL in `step_functions.py` uses builder-pattern classes to construct the JSON state machine definition:

| Class | Maps to |
|---|---|
| `Workflow` | Top-level or nested state machine |
| `State` | `Task` state (runs a Batch job) |
| `Parallel` | `Parallel` state |
| `Map` | `Map` state |
| `Pass` | `Pass` state (used in distributed map result processing) |
| `JSONItemReader` | S3-backed item reader for distributed Map |

Sources: [metaflow/plugins/aws/step_functions/step_functions.py:819-1400]()

### Distributed Map

When `use_distributed_map=True`, foreach iterations run as Step Functions [Distributed Map](https://aws.amazon.com/blogs/aws/step-functions-distributed-map-a-serverless-solution-for-large-scale-parallel-data-processing/) instead of inline Map. Because distributed Map does not support subsetting output to a single element, a post-processing workflow reads the `ResultWriter` S3 output via two additional states (`*GetManifest` and `*Map`) to reconstruct the single-element output that the join step expects.

Sources: [metaflow/plugins/aws/step_functions/step_functions.py:377-468]()

---

## Batch Job Construction

For each step node, `StepFunctions._batch(node)` in [metaflow/plugins/aws/step_functions/step_functions.py:552-817]() generates the AWS Batch job specification. This is where environment variables and Batch `Parameters` are assembled.

### Key environment variables set per step

| Variable | Value / Source |
|---|---|
| `METAFLOW_RUN_ID` | `$$.Execution.Name` (start step) or `$.Parameters['metaflow.run_id']` |
| `METAFLOW_STEP_NAME` | Static step name |
| `METAFLOW_INPUT_PATHS` | Constructed from parent step names and task IDs via JsonPath |
| `METAFLOW_PARAMETERS` | `$.Parameters` (start step only) |
| `METAFLOW_SPLIT_INDEX` | `$.Index` (first child of a foreach) |
| `METAFLOW_SPLIT_PARENT_TASK_ID` | From Batch parameters (inside foreach) |
| `METAFLOW_FLOW_CONFIG_VALUE` | JSON map of config parameter key names |
| `SFN_STATE_MACHINE` | State machine name |

### Parameter passing limitations

AWS Step Functions passes state between steps via the job description payload, which is subject to a **32 KB limit**. Several constraints follow:

- `METAFLOW_TASK_ID` is not set at deploy time — the `AWS_BATCH_JOB_ID` serves as the task ID at runtime.
- `METAFLOW_RETRY_COUNT` cannot be injected via Step Functions because `$$.State.RetryCount` resolves to an integer, but Batch environment variables require strings.
- Foreach join input paths are collected via DynamoDB rather than passing an array through the state payload.

Sources: [metaflow/plugins/aws/step_functions/step_functions.py:552-817]()

---

## BatchDecorator

`BatchDecorator` in [metaflow/plugins/aws/batch/batch_decorator.py:33-463]() is a `StepDecorator` (name: `"batch"`) that annotates individual steps to run on AWS Batch.

### Decorator parameters

| Parameter | Default | Description |
|---|---|---|
| `cpu` | `1` | vCPU requirement |
| `gpu` | `0` | GPU requirement |
| `memory` | `4096` | Memory in MB |
| `image` | `BATCH_CONTAINER_IMAGE` or `python:X.Y` | Docker image |
| `queue` | `BATCH_JOB_QUEUE` | Job queue |
| `iam_role` | `ECS_S3_ACCESS_IAM_ROLE` | Job role ARN |
| `execution_role` | `ECS_FARGATE_EXECUTION_ROLE` | Fargate execution role ARN |
| `shared_memory` | `None` | `/dev/shm` size (MiB) |
| `use_tmpfs` | `False` | Enable tmpfs mount |
| `tmpfs_path` | `/metaflow_temp` | tmpfs mount path |
| `ephemeral_storage` | `None` | Fargate ephemeral storage (GiB) |
| `inferentia` / `trainium` | `None` | Inferentia/Trainium chip count |
| `efa` | `0` | Elastic fabric adapter count |
| `num_parallel` | (not in defaults, via `@parallel`) | Multi-node job count |
| `aws_batch_tags` | `{}` | AWS resource tags |
| `log_driver` | `None` | ECS log driver |
| `privileged` | `False` | Privileged container mode |

### Decorator lifecycle hooks

| Hook | Behavior |
|---|---|
| `init()` | Resolves default Docker image, merges `BATCH_DEFAULT_TAGS` |
| `step_init()` | Validates datastore is S3; resolves resource attributes via `compute_resource_attributes` |
| `runtime_step_cli()` | Redirects CLI command to `batch step ...` |
| `task_pre_step()` | Records Batch job metadata; starts `save_logs_periodically` and `spot_termination_monitor` sidecars |
| `task_finished()` | Syncs local metadata to datastore if using local metadata provider; waits for multi-node secondary tasks |

Sources: [metaflow/plugins/aws/batch/batch_decorator.py:148-462]()

---

## Batch Class and Job Execution

The `Batch` class in [metaflow/plugins/aws/batch/batch.py:55-587]() manages job submission and monitoring.

**Execution diagram:**

```mermaid
sequenceDiagram
    participant CLI as "batch step (CLI)"
    participant Batch as "Batch.launch_job()"
    participant BatchJob as "BatchJob.execute()"
    participant AWS as "AWS Batch API"
    participant S3 as "S3 (log tailing)"

    CLI->>Batch: "launch_job(...)"
    Batch->>Batch: "create_job() → BatchJob"
    Batch->>BatchJob: "execute()"
    BatchJob->>AWS: "submit_job(payload)"
    AWS-->>BatchJob: "jobId"
    BatchJob-->>Batch: "RunningJob"
    Batch->>Batch: "wait(stdout_location, stderr_location)"
    loop "poll until running"
        Batch->>AWS: "describe_jobs(jobId)"
    end
    loop "tail logs"
        Batch->>S3: "S3Tail(stdout_location)"
        Batch->>S3: "S3Tail(stderr_location)"
    end
    Batch-->>CLI: "exit code"
```

Sources: [metaflow/plugins/aws/batch/batch.py:407-587]()

### Command construction

`Batch._command()` in [metaflow/plugins/aws/batch/batch.py:63-155]() builds the bash entrypoint for the container:

```
true
  && mkdir -p $PWD/.logs
  && <mflog env vars>
  && <package bootstrap commands>
  && bash_capture_logs(<bootstrap cmds> && <step cli>)
; c=$?; <BASH_SAVE_LOGS>; exit $c
```

If `offload_command_to_s3=True`, the generated command is uploaded to S3 and the container downloads and executes it at startup, working around AWS Batch's 30 KB job specification limit.

Sources: [metaflow/plugins/aws/batch/batch.py:63-155]()

### BatchClient and BatchJob

`BatchClient` in [metaflow/plugins/aws/batch/batch_client.py:18-65]() wraps the boto3 `batch` client. `BatchJob` (a builder) accumulates the `submit_job` payload. Key builder methods:

| Method | Payload field |
|---|---|
| `job_name(name)` | `jobName` |
| `job_queue(queue)` | `jobQueue` |
| `job_def(...)` | `jobDefinition` (creates/reuses via `_register_job_definition`) |
| `cpu(n)` | `containerOverrides.resourceRequirements` (VCPU) |
| `memory(n)` | `containerOverrides.resourceRequirements` (MEMORY) |
| `gpu(n)` | `containerOverrides.resourceRequirements` (GPU) |
| `environment_variable(k, v)` | `containerOverrides.environment`; values starting with `$.` or `$$.` are emitted as `value.$` for Step Functions context substitution |
| `parameter(k, v)` | `parameters` |
| `tag(k, v)` | `tags` |
| `attempts(n)` | `retryStrategy.attempts` |

`_register_job_definition()` computes a SHA-224 hash of the job definition dict to form a stable name (`metaflow_<hash>`), and reuses an existing definition if one with that hash already exists.

Sources: [metaflow/plugins/aws/batch/batch_client.py:71-637]()

### Multi-node jobs

When `num_parallel >= 1`, `BatchJob.execute()` constructs a multi-node job with `nodeOverrides`. The main node (index 0) runs as `ubf_control`; secondary nodes (indices 1..N-1) run as `ubf_task` with their split index appended to the task ID. The `BatchDecorator.task_finished()` hook on the control task waits up to 600 seconds for all secondary tasks to finish writing their outputs.

Sources: [metaflow/plugins/aws/batch/batch_client.py:87-141](), [metaflow/plugins/aws/batch/batch_decorator.py:415-448]()

---

## DynamoDbClient

`DynamoDbClient` in [metaflow/plugins/aws/step_functions/dynamo_db_client.py:6-62]() wraps the boto3 `dynamodb` client and is keyed on `SFN_DYNAMO_DB_TABLE` (config variable).

Three operations are used at runtime:

| Method | When called | What it stores |
|---|---|---|
| `save_foreach_cardinality(task_id, cardinality, ttl)` | After a `foreach` step finishes | Number set `{0, 1, ..., N-1}` under the foreach split task ID — consumed by the Step Functions Map state `items_path` |
| `save_parent_task_id_for_foreach_join(split_id, join_parent_id)` | When a task inside a foreach is about to transition to the join | Adds to a set of parent task IDs so the join step can build `METAFLOW_PARENT_TASK_IDS` |
| `get_parent_task_ids_for_foreach_join(split_id)` | At the start of a foreach join | Returns the set of parent task IDs |

The TTL for each DynamoDB record defaults to 1 year + 90 days (Step Functions execution history retention). It can be overridden by `METAFLOW_SFN_WORKFLOW_TIMEOUT`.

Sources: [metaflow/plugins/aws/step_functions/dynamo_db_client.py:13-62](), [metaflow/plugins/aws/step_functions/step_functions_decorator.py:47-97]()

### Foreach state flow

```mermaid
sequenceDiagram
    participant foreach_step as "foreach Task state"
    participant deco as "StepFunctionsInternalDecorator.task_finished()"
    participant dynamo as "DynamoDbClient"
    participant sfn as "Step Functions Map state"
    participant child as "child Task states"
    participant join as "foreach join Task state"

    foreach_step->>deco: "task_finished(is_task_ok=True)"
    deco->>dynamo: "save_foreach_cardinality(AWS_BATCH_JOB_ID, N, ttl)"
    sfn->>dynamo: "GetItem (cardinality)"
    dynamo-->>sfn: "{0, 1, ..., N-1}"
    sfn->>child: "launch N parallel Map iterations"
    child->>deco: "task_finished() for each child near join"
    deco->>dynamo: "save_parent_task_id_for_foreach_join(split_id, job_id)"
    join->>dynamo: "get_parent_task_ids_for_foreach_join(split_id)"
    dynamo-->>join: "set of parent task IDs"
```

Sources: [metaflow/plugins/aws/step_functions/step_functions_decorator.py:39-97](), [metaflow/plugins/aws/step_functions/set_batch_environment.py:24-29]()

---

## StepFunctionsInternalDecorator

`StepFunctionsInternalDecorator` in [metaflow/plugins/aws/step_functions/step_functions_decorator.py:10-97]() is a `StepDecorator` (name: `"step_functions_internal"`) injected automatically for all steps when running under Step Functions.

| Hook | Behavior |
|---|---|
| `task_pre_step()` | Registers `aws-step-functions-execution` and `aws-step-functions-state-machine` metadata entries |
| `task_finished()` | If step is a `foreach` node: calls `save_foreach_cardinality`. If step is inside a foreach and the next transition leads to a foreach join: calls `save_parent_task_id_for_foreach_join`. |

Sources: [metaflow/plugins/aws/step_functions/step_functions_decorator.py:10-97]()

---

## EventBridgeClient

`EventBridgeClient` in [metaflow/plugins/aws/step_functions/event_bridge_client.py:8-88]() manages AWS EventBridge rules for cron scheduling.

| Method | Behavior |
|---|---|
| `schedule()` | If `cron` is set, calls `_set()`; otherwise calls `_disable()` |
| `_set()` | `put_rule` with cron expression + `put_targets` pointing to the state machine ARN |
| `_disable()` | `disable_rule` (suppresses errors if rule doesn't exist) |
| `delete()` | `remove_targets` then `delete_rule` |

Rule names are limited to 64 characters; longer names are truncated to 47 characters and a 16-character base32 hash suffix is appended.

The `@schedule` flow decorator is read in `StepFunctions._cron()`. Timezone-based schedules raise `StepFunctionsException` because EventBridge does not support them.

Sources: [metaflow/plugins/aws/step_functions/event_bridge_client.py:8-88](), [metaflow/plugins/aws/step_functions/step_functions.py:486-495]()

---

## StepFunctionsClient

`StepFunctionsClient` in [metaflow/plugins/aws/step_functions/step_functions_client.py:8-133]() wraps the boto3 `stepfunctions` client.

| Method | Description |
|---|---|
| `push(name, definition, role_arn, log_execution_history)` | Creates or updates the state machine; upserts on `StateMachineAlreadyExists` |
| `get(name)` | Describes the state machine by name |
| `trigger(arn, input)` | Starts an execution with JSON input |
| `list_executions(arn, states)` | Paginates execution list filtered by status |
| `terminate_execution(arn)` | Stops a running execution |
| `delete(name)` | Deletes the state machine |
| `get_state_machine_arn(name)` | Looks up ARN by name; in sandbox mode constructs it from region/account without an API call |

Sources: [metaflow/plugins/aws/step_functions/step_functions_client.py:8-133]()

---

## CLI Commands

### Step Functions CLI

Defined in `metaflow/plugins/aws/step_functions/step_functions_cli.py`:

| Command | Description |
|---|---|
| `step-functions create` | Compiles and deploys the flow as a state machine; optionally schedules via EventBridge |
| `step-functions trigger` | Starts an execution with optional parameter overrides |
| `step-functions list` | Lists executions (filterable by status) |
| `step-functions terminate` | Stops a named execution |
| `step-functions delete` | Removes the state machine and its EventBridge rule |

### Batch CLI

Defined in [metaflow/plugins/aws/batch/batch_cli.py:1-384]():

| Command | Description |
|---|---|
| `batch step <step-name> ...` | Submits a single step as a Batch job (called internally by `BatchDecorator.runtime_step_cli`) |
| `batch list` | Lists unfinished Batch jobs for this flow |
| `batch kill` | Terminates unfinished Batch jobs |

The `batch step` command accepts all resource parameters (`--cpu`, `--memory`, `--gpu`, `--image`, etc.) and passes them through to `Batch.launch_job()`, then calls `Batch.wait()` to tail logs until the job finishes.

Sources: [metaflow/plugins/aws/batch/batch_cli.py:17-384]()

---

## Configuration Variables

The following `metaflow_config` variables govern both systems:

| Variable | Used by | Purpose |
|---|---|---|
| `SFN_IAM_ROLE` | `StepFunctions.deploy()` | IAM role for the state machine |
| `SFN_DYNAMO_DB_TABLE` | `DynamoDbClient`, `StepFunctions._compile()` | DynamoDB table for foreach state |
| `SFN_EXECUTION_LOG_GROUP_ARN` | `StepFunctionsClient` | CloudWatch log group for execution history |
| `SFN_S3_DISTRIBUTED_MAP_OUTPUT_PATH` | `StepFunctions._compile()` | S3 path for distributed Map `ResultWriter` |
| `EVENTS_SFN_ACCESS_IAM_ROLE` | `StepFunctions.schedule()` | IAM role for EventBridge to invoke Step Functions |
| `BATCH_JOB_QUEUE` | `BatchDecorator` | Default Batch job queue |
| `BATCH_CONTAINER_IMAGE` | `BatchDecorator.init()` | Default Docker image |
| `BATCH_CONTAINER_REGISTRY` | `BatchDecorator.init()` | Default Docker registry prefix |
| `BATCH_DEFAULT_TAGS` | `BatchDecorator.init()` | Tags applied to all Batch jobs |
| `BATCH_EMIT_TAGS` | `Batch.create_job()` | Whether to emit Metaflow metadata as Batch tags |
| `ECS_S3_ACCESS_IAM_ROLE` | `BatchDecorator` | IAM role for containers to access S3 |
| `ECS_FARGATE_EXECUTION_ROLE` | `BatchDecorator` | Execution role for Fargate |

Sources: [metaflow/plugins/aws/step_functions/step_functions.py:12-19](), [metaflow/plugins/aws/batch/batch_decorator.py:10-19](), [metaflow/plugins/aws/batch/batch.py:12-26]()

---

## End-to-End Deployment Flow

```mermaid
flowchart LR
    subgraph "User"
        U["python flow.py step-functions create"]
    end

    subgraph "StepFunctions"
        SC["StepFunctions._compile()"]
        SB["StepFunctions._batch(node)"]
        SD["StepFunctions.deploy()"]
        SS["StepFunctions.schedule()"]
    end

    subgraph "Clients"
        SFC["StepFunctionsClient.push()"]
        EBC["EventBridgeClient._set()"]
    end

    subgraph "AWS"
        SM["State Machine (Step Functions)"]
        EB["EventBridge Rule"]
        DDB["DynamoDB Table"]
        BQ["Batch Job Queue"]
    end

    U --> SC
    SC --> SB
    SB --> SD
    SD --> SFC
    SFC --> SM
    SC --> SS
    SS --> EBC
    EBC --> EB
    EB -.->|"cron trigger"| SM
    SM -.->|"each step"| BQ
    BQ -.->|"foreach cardinality"| DDB
    DDB -.->|"Map items_path"| SM
```

Sources: [metaflow/plugins/aws/step_functions/step_functions.py:109-168](), [metaflow/plugins/aws/step_functions/step_functions_client.py:26-48](), [metaflow/plugins/aws/step_functions/event_bridge_client.py:41-61]()

---

# Page: Argo Events and Triggers

# Argo Events and Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/events.py](metaflow/events.py)
- [metaflow/extension_support/integrations.py](metaflow/extension_support/integrations.py)
- [metaflow/integrations.py](metaflow/integrations.py)
- [metaflow/plugins/airflow/airflow_cli.py](metaflow/plugins/airflow/airflow_cli.py)
- [metaflow/plugins/argo/argo_events.py](metaflow/plugins/argo/argo_events.py)
- [metaflow/plugins/argo/argo_workflows_cli.py](metaflow/plugins/argo/argo_workflows_cli.py)
- [metaflow/plugins/aws/step_functions/step_functions_cli.py](metaflow/plugins/aws/step_functions/step_functions_cli.py)
- [metaflow/plugins/events_decorator.py](metaflow/plugins/events_decorator.py)
- [metaflow/plugins/namespaced_events.py](metaflow/plugins/namespaced_events.py)
- [metaflow/plugins/pypi/conda_decorator.py](metaflow/plugins/pypi/conda_decorator.py)
- [metaflow/plugins/pypi/pypi_decorator.py](metaflow/plugins/pypi/pypi_decorator.py)
- [test/unit/test_conda_decorator.py](test/unit/test_conda_decorator.py)
- [test/unit/test_pypi_decorator.py](test/unit/test_pypi_decorator.py)

</details>



This page covers Metaflow's event-driven orchestration layer: how flows publish events after completion, how flows declare event-based dependencies, and how trigger metadata is exposed at runtime. This is specific to the Argo Workflows backend. For information about deploying flows to Argo Workflows itself (templates, job specs, the Argo CLI), see [Kubernetes and Argo Workflows](#4.1). For the Deployer API's `TriggeredRun` abstraction, see [Deployer API](#3.2).

---

## Conceptual Overview

Metaflow's Argo Events integration enables two directions of event-driven control:

| Direction | Mechanism | Purpose |
|---|---|---|
| **Outbound** | `ArgoEvent.publish()` / `safe_publish()` | A running flow sends a named event to Argo Events |
| **Inbound** | `@trigger`, `@trigger_on_finish` | A deployed flow waits for named events before starting |

Events are plain HTTP POST messages sent to an Argo Events webhook endpoint. At deploy time, `@trigger` and `@trigger_on_finish` configure the Argo Events Sensor that watches for those events and starts the workflow when they arrive.

**Component-to-file map:**

| Component | File |
|---|---|
| `ArgoEvent` | `metaflow/plugins/argo/argo_events.py` |
| `TriggerDecorator` (`@trigger`) | `metaflow/plugins/events_decorator.py` |
| `TriggerOnFinishDecorator` (`@trigger_on_finish`) | `metaflow/plugins/events_decorator.py` |
| `namespaced_event_name` | `metaflow/plugins/namespaced_events.py` |
| `Trigger`, `MetaflowEvent` | `metaflow/events.py` |
| `integrations.ArgoEvent` alias | `metaflow/integrations.py` |

Sources: [metaflow/plugins/argo/argo_events.py:1-172](), [metaflow/plugins/events_decorator.py:1-601](), [metaflow/plugins/namespaced_events.py:1-105](), [metaflow/events.py:1-174](), [metaflow/integrations.py:1-31]()

---

## System Architecture

**Figure 1 — End-to-end event-driven orchestration (code entity view)**

```mermaid
flowchart TD
    subgraph "Deploy Time"
        TD["TriggerDecorator\n(@trigger)"]
        TOF["TriggerOnFinishDecorator\n(@trigger_on_finish)"]
        NEN["namespaced_event_name()"]
        DTF["DeployTimeField\n(lazy eval)"]
        AW["ArgoWorkflows.schedule()\nargo_workflows.py"]
        SENSOR["Argo Events Sensor\n(Kubernetes resource)"]

        TD -->|"produces trigger list"| AW
        TOF -->|"produces trigger list"| AW
        NEN -->|"returns callable → DeployTimeField"| TD
        TD -->|"wraps callable"| DTF
        DTF -->|"evaluated at deploy"| AW
        AW -->|"creates"| SENSOR
    end

    subgraph "Runtime"
        FLOW["Running Argo Workflow"]
        AE["ArgoEvent\nargo_events.py"]
        WH["ARGO_EVENTS_WEBHOOK_URL\n(HTTP POST)"]
        TRIG["Trigger object\nevents.py"]
        MFE["MetaflowEvent\nnamedtuple"]
        CUR["current.trigger"]

        FLOW -->|"calls"| AE
        AE -->|"safe_publish / publish"| WH
        WH -->|"fires"| SENSOR
        SENSOR -->|"starts"| FLOW2["Downstream Workflow"]
        TRIG -->|"contains"| MFE
        CUR -->|"exposes"| TRIG
    end
```

Sources: [metaflow/plugins/argo/argo_events.py:90-171](), [metaflow/plugins/events_decorator.py:14-314](), [metaflow/events.py:9-174](), [metaflow/plugins/argo/argo_workflows_cli.py:166-172]()

---

## ArgoEvent — Publishing Events

`ArgoEvent` is the outbound event publisher. It is importable as `from metaflow.integrations import ArgoEvent`, which is a configured alias pointing at `metaflow.plugins.argo.argo_events.ArgoEvent`.

### Constructor

```python
ArgoEvent(name, url=ARGO_EVENTS_WEBHOOK_URL, payload=None, access_token=None)
```

- `name` — event name string, **or** a callable that returns a string (e.g., `namespaced_event_name('foo')`). If callable, it is invoked immediately.
- `url` — defaults to `ARGO_EVENTS_WEBHOOK_URL` from Metaflow config.
- `payload` — initial dict of key-value pairs.
- `access_token` — optional Bearer token for the webhook.

### Methods

| Method | Signature | Behavior |
|---|---|---|
| `add_to_payload` | `(key, value) → self` | Adds a string key-value pair to the payload. Chainable. |
| `publish` | `(payload=None, force=True, ignore_errors=True)` | Sends the event unconditionally (unless `force=False`). |
| `safe_publish` | `(payload=None, ignore_errors=True)` | Calls `publish(force=False)` — only sends when the `ARGO_WORKFLOW_TEMPLATE` environment variable is set, i.e., when running inside Argo Workflows. |

### Payload Structure

Every published event POSTs the following JSON to the webhook:

```json
{
  "name": "<event_name>",
  "payload": {
    "name": "<event_name>",
    "id": "<uuid4>",
    "timestamp": <unix_epoch_int>,
    "utc_date": "<YYYYMMDD>",
    "generated-by-metaflow": true,
    "<user_keys>": "<user_values>"
  }
}
```

The `id` returned by `publish()` is the UUID string from `payload.id`.

### Authentication

- If `ARGO_EVENTS_WEBHOOK_AUTH == "service"`, the `SERVICE_HEADERS` from Metaflow config are added to the request.
- If `access_token` is set, an `Authorization: Bearer <token>` header is added.

Sources: [metaflow/plugins/argo/argo_events.py:22-171]()

---

## Auto-Emission at Workflow Completion

When deploying with `argo-workflows create`, the flag `--auto-emit-argo-events` (default: `True`) causes the generated `ArgoWorkflows` template to automatically publish a completion event when the run succeeds. This is configured in the Argo Workflow Template's exit handler and requires no code changes to the flow.

Sources: [metaflow/plugins/argo/argo_workflows_cli.py:166-172](), [metaflow/plugins/argo/argo_workflows_cli.py:244-268]()

---

## @trigger — Event-Based Flow Start

`TriggerDecorator` is a `FlowDecorator` that declares which named events must arrive before a deployed flow starts.

### Supported Formats

```python
# Simple event name
@trigger(event='foo')

# Multiple events (both must arrive)
@trigger(events=['foo', 'bar'])

# Event with parameter mapping
@trigger(event={'name': 'foo', 'parameters': {'flow_param': 'event_field'}})

# List-style parameter mapping
@trigger(event={'name': 'foo', 'parameters': ['common_name', ('flow_param', 'event_field')]})

# Deploy-time name resolution
@trigger(event=namespaced_event_name('foo'))

# Dict with deploy-time name
@trigger(event={'name': namespaced_event_name('foo'), 'parameters': {'x': 'y'}})
```

### Internal Processing

`flow_init` in `TriggerDecorator` normalizes all event specifications into a list of dicts stored in `self.triggers`. Items can be static dicts or `DeployTimeField` instances. Static events are processed immediately by `process_event()`. Callables are wrapped in `DeployTimeField` for later evaluation.

`format_deploytime_value()` is called at deploy time to evaluate any `DeployTimeField` instances. It performs three passes:
1. Evaluates `DeployTimeField` at the top level (callable returning a list or single event).
2. Evaluates `DeployTimeField` values inside the `name` field.
3. Evaluates `DeployTimeField` values inside the `parameters` field.

**Figure 2 — TriggerDecorator internal data flow**

```mermaid
flowchart LR
    INPUT["@trigger(event=...) or @trigger(events=[...])"]
    PROC["process_event()\nprocess_parameters()"]
    STATIC["Static dict:\n{name: str, parameters: dict}"]
    DTF["DeployTimeField\n(callable wrapper)"]
    TRIGGERS["self.triggers list"]
    FORMAT["format_deploytime_value()\n(deploy time)"]
    FINAL["Resolved list of\n{name: str, parameters: dict}"]

    INPUT --> PROC
    PROC -->|"string/dict"| STATIC
    PROC -->|"callable"| DTF
    STATIC --> TRIGGERS
    DTF --> TRIGGERS
    TRIGGERS --> FORMAT
    FORMAT --> FINAL
```

Sources: [metaflow/plugins/events_decorator.py:14-314]()

---

## @trigger_on_finish — Flow-Completion Trigger

`TriggerOnFinishDecorator` declares that this flow should start when one or more upstream Metaflow flows finish successfully. It is `@project`-aware.

### Supported Formats

```python
# Single upstream flow
@trigger_on_finish(flow='FooFlow')

# Multiple upstream flows
@trigger_on_finish(flows=['FooFlow', 'BarFlow'])

# Fully qualified project flow name
@trigger_on_finish(flow='my_project.my_branch.FooFlow')

# Dict with explicit project/branch
@trigger_on_finish(flow={'name': 'FooFlow', 'project': 'my_project', 'project_branch': 'prod'})
```

### Fully Qualified Name Parsing

`_parse_fq_name()` interprets the `fq_name` field:

| Dot count | Interpretation | Example |
|---|---|---|
| 0 | Plain flow name | `FooFlow` |
| ≥ 2 | `project.branch.flow` | `proj.prod.FooFlow` |
| 1 | Invalid — raises `MetaflowException` | `proj.FooFlow` |

### Local Testing

`TriggerOnFinishDecorator` exposes a `--trigger` CLI option that accepts run pathspecs (`FlowName/run_id`). When provided, it loads those `Run` objects and populates `current.trigger` with a `Trigger` constructed via `Trigger.from_runs()`. This allows testing trigger-dependent logic without an actual event.

Sources: [metaflow/plugins/events_decorator.py:316-601]()

---

## namespaced_event_name — Project-Scoped Event Names

`namespaced_event_name(event_name)` returns a **callable** (not a string). This callable is evaluated at deploy time and produces a fully qualified event name that encodes the current `@project` namespace.

### Name Format

| Scenario | Output |
|---|---|
| `@project(name='foo')` with `branch_name='prod'` | `mfns.foo.prod.data_ready` |
| No `@project` decorator | `mfns.data_ready` |

The prefix `mfns` comes from `NAMESPACED_EVENTS_PREFIX` in Metaflow config.

### Usage Pattern

The callable is accepted anywhere an event name is expected:

- `@trigger(event=namespaced_event_name('foo'))` — within `TriggerDecorator`
- `@trigger(event={'name': namespaced_event_name('foo'), ...})`
- `ArgoEvent(namespaced_event_name('foo')).publish()` — the callable is invoked in `ArgoEvent.__init__`

`_make_namespaced_event_name()` in the same file does the actual string construction. It sanitizes project and branch names to remove characters not matching `[a-zA-Z0-9_\-\.]`.

Sources: [metaflow/plugins/namespaced_events.py:1-105]()

---

## Trigger and MetaflowEvent — Runtime Objects

When a flow starts because of an event, `current.trigger` is populated with a `Trigger` instance.

### MetaflowEvent

`MetaflowEvent` is a `namedtuple` defined in `metaflow/events.py`:

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Event name |
| `id` | `str` | Unique event identifier (UUID for Metaflow-published events) |
| `timestamp` | `datetime` | Creation time of the event |
| `type` | `str` | `"event"` or `"run"` |

### Trigger

`Trigger` wraps one or more `MetaflowEvent` objects. It sorts events by timestamp descending.

| Property / Method | Returns | Description |
|---|---|---|
| `event` | `MetaflowEvent` or `None` | The most recent triggering event |
| `events` | `List[MetaflowEvent]` or `None` | All triggering events |
| `run` | `Run` or `None` | Latest triggering `Run` (if `type == "run"`) |
| `runs` | `List[Run]` or `None` | All triggering `Run` objects |
| `__getitem__(key)` | `Run` or `MetaflowEvent` | Key is flow name (for runs) or event name (for events) |
| `__contains__(ident)` | `bool` | Check membership by name |
| `from_runs(run_objs)` | `Trigger` | Class method — constructs a `Trigger` from `Run` objects (used for local testing) |

`Trigger.from_runs()` builds synthetic `MetaflowEvent` entries with `type="run"`, where the `id` is the task pathspec of the `end` task and the `name` is `"metaflow.<flow_name>.<run_id>"`.

`Trigger.runs` lazily materializes `Run` objects from the event `id` fields on first access.

Sources: [metaflow/events.py:1-174]()

---

## End-to-End Data Flow

**Figure 3 — Sequence for event-driven pipeline execution**

```mermaid
sequenceDiagram
    participant "UpstreamFlow (Argo)" as UF
    participant "ArgoEvent.safe_publish()" as AE
    participant "ARGO_EVENTS_WEBHOOK_URL" as WH
    participant "Argo Events Sensor" as SEN
    participant "ArgoWorkflows template" as DWF
    participant "current.trigger" as CUR

    UF->>AE: "safe_publish(payload={'key':'val'})"
    Note over AE: "checks ARGO_WORKFLOW_TEMPLATE env var"
    AE->>WH: "HTTP POST {name, payload}"
    WH->>SEN: "event received"
    SEN->>DWF: "trigger downstream workflow"
    Note over DWF: "maps event payload to flow Parameters"
    DWF->>CUR: "populate Trigger with MetaflowEvent"
    Note over CUR: "current.trigger.event.name\ncurrent.trigger.event.id"
```

Sources: [metaflow/plugins/argo/argo_events.py:71-171](), [metaflow/events.py:27-174]()

---

## Configuration

| Config Variable | Default | Purpose |
|---|---|---|
| `ARGO_EVENTS_WEBHOOK_URL` | — | HTTP endpoint for posting events |
| `ARGO_EVENTS_WEBHOOK_AUTH` | — | If `"service"`, adds `SERVICE_HEADERS` to requests |
| `SERVICE_HEADERS` | — | Headers for Metaflow service authentication |
| `SERVICE_RETRY_COUNT` | — | Number of HTTP retry attempts with exponential backoff |
| `NAMESPACED_EVENTS_PREFIX` | `"mfns"` | Prefix for `namespaced_event_name` |

Sources: [metaflow/plugins/argo/argo_events.py:10-15](), [metaflow/plugins/namespaced_events.py:5]()

---

## Relationship to Other Subsystems

- **ArgoWorkflows (4.1)**: `TriggerDecorator.triggers` and `TriggerOnFinishDecorator.triggers` are consumed by `ArgoWorkflows` to generate the Argo Events Sensor resource during `flow.schedule()`.
- **Deployer API (3.2)**: `TriggeredRun` is the programmatic handle to a run started via an event trigger.
- **Parameters (2.3)**: Event payload fields are mapped to flow `Parameter` names via the `parameters` dict in `@trigger`. This mapping is encoded into the Argo Events Sensor template at deploy time.
- **current singleton (1.2)**: `current.trigger` is injected by `TriggerOnFinishDecorator.flow_init` (for local testing) or by the Argo Workflows internal decorator during a live run.

---

# Page: Environment Management

# Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/plugins/env_escape/client.py](metaflow/plugins/env_escape/client.py)
- [metaflow/plugins/env_escape/client_modules.py](metaflow/plugins/env_escape/client_modules.py)
- [metaflow/plugins/env_escape/configurations/emulate_test_lib/overrides.py](metaflow/plugins/env_escape/configurations/emulate_test_lib/overrides.py)
- [metaflow/plugins/env_escape/configurations/emulate_test_lib/server_mappings.py](metaflow/plugins/env_escape/configurations/emulate_test_lib/server_mappings.py)
- [metaflow/plugins/env_escape/configurations/test_lib_impl/test_lib.py](metaflow/plugins/env_escape/configurations/test_lib_impl/test_lib.py)
- [metaflow/plugins/env_escape/consts.py](metaflow/plugins/env_escape/consts.py)
- [metaflow/plugins/env_escape/exception_transferer.py](metaflow/plugins/env_escape/exception_transferer.py)
- [metaflow/plugins/env_escape/override_decorators.py](metaflow/plugins/env_escape/override_decorators.py)
- [metaflow/plugins/env_escape/server.py](metaflow/plugins/env_escape/server.py)
- [metaflow/plugins/env_escape/stub.py](metaflow/plugins/env_escape/stub.py)
- [metaflow/plugins/env_escape/utils.py](metaflow/plugins/env_escape/utils.py)
- [metaflow/plugins/pypi/bootstrap.py](metaflow/plugins/pypi/bootstrap.py)
- [metaflow/plugins/pypi/conda_environment.py](metaflow/plugins/pypi/conda_environment.py)
- [metaflow/plugins/pypi/micromamba.py](metaflow/plugins/pypi/micromamba.py)
- [metaflow/plugins/pypi/pip.py](metaflow/plugins/pypi/pip.py)
- [metaflow/plugins/pypi/pip_patcher/sitecustomize.py](metaflow/plugins/pypi/pip_patcher/sitecustomize.py)
- [metaflow/plugins/pypi/utils.py](metaflow/plugins/pypi/utils.py)
- [test/env_escape/example.py](test/env_escape/example.py)

</details>



Environment Management in Metaflow handles Python environments and dependencies for flow execution across different platforms. This system ensures that flows can run consistently whether executed locally, on Kubernetes, AWS Batch, or other compute environments by managing package dependencies, Python interpreters, and environment isolation.

For information about specific execution platforms that use these environments, see [Orchestration Platforms](#4). For details about the plugin system that enables environment extensibility, see [Plugin System](#7).

## Environment Types and Architecture

Metaflow supports multiple environment management systems, each optimized for different use cases and package managers:

```mermaid
graph TB
    subgraph "Environment Types"
        CondaEnv["CondaEnvironment<br/>TYPE: conda"]
        PyPIEnv["PyPIEnvironment<br/>TYPE: pypi"] 
        UVEnv["UVEnvironment<br/>TYPE: uv"]
        EnvEscape["Environment Escape<br/>Inter-process communication"]
    end
    
    subgraph "Core Components"
        MetaflowEnv["MetaflowEnvironment<br/>Base class"]
        PluginRegistry["Plugin Registry<br/>ENVIRONMENTS"]
    end
    
    subgraph "Package Managers"
        Micromamba["Micromamba<br/>Fast conda solver"]
        Pip["Pip<br/>PyPI integration"]
        UV["UV<br/>Fast Python package manager"]
    end
    
    subgraph "Bootstrap Scripts"
        CondaBootstrap["conda/bootstrap.py"]
        UVBootstrap["uv/bootstrap.py"]
    end
    
    MetaflowEnv --> CondaEnv
    MetaflowEnv --> PyPIEnv
    MetaflowEnv --> UVEnv
    
    CondaEnv --> Micromamba
    PyPIEnv --> Pip
    UVEnv --> UV
    
    CondaEnv --> CondaBootstrap
    UVEnv --> UVBootstrap
    
    PluginRegistry --> CondaEnv
    PluginRegistry --> PyPIEnv
    PluginRegistry --> UVEnv
```

Sources: [metaflow/plugins/__init__.py:75-80](), [metaflow/plugins/pypi/conda_environment.py:33-50](), [metaflow/plugins/uv/uv_environment.py:12-18]()

## Environment Lifecycle

The environment management system follows a consistent lifecycle across all environment types:

```mermaid
graph LR
    subgraph "Flow Definition"
        FlowSpec["FlowSpec"]
        Decorators["@conda/@pypi/@uv decorators"]
    end
    
    subgraph "Environment Lifecycle"
        Validate["validate_environment()"]
        Init["init_environment()"]
        Bootstrap["bootstrap_commands()"]
        Execute["executable()"]
    end
    
    subgraph "Remote Execution"
        Package["add_to_package()"]
        Deploy["Remote Bootstrap"]
        Run["Task Execution"]
    end
    
    FlowSpec --> Decorators
    Decorators --> Validate
    Validate --> Init
    Init --> Package
    Package --> Deploy
    Deploy --> Bootstrap
    Bootstrap --> Execute
    Execute --> Run
```

Each environment implements the `MetaflowEnvironment` interface with these key methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `validate_environment()` | Initialize package managers and validate configuration | [conda_environment.py:51-78]() |
| `init_environment()` | Solve dependencies and create local environments | [conda_environment.py:80-297]() |
| `executable()` | Return Python executable path for step execution | [conda_environment.py:299-311]() |
| `bootstrap_commands()` | Generate shell commands for remote environment setup | [conda_environment.py:484-506]() |
| `add_to_package()` | Include environment metadata in deployment package | [conda_environment.py:474-482]() |

Sources: [metaflow/metaflow_environment.py](), [metaflow/plugins/pypi/conda_environment.py:33-552]()

## Package Resolution and Caching

The Conda environment system uses an optimized approach for package resolution and caching:

```mermaid
graph TB
    subgraph "Dependency Resolution"
        UserSpecs["User Package Specs<br/>@conda(packages={...})"]
        PinnedLibs["get_pinned_conda_libs()<br/>Metaflow dependencies"]
        Solver["Micromamba.solve()<br/>Dependency resolution"]
    end
    
    subgraph "Package Management"
        CondaPkgs["Conda Packages<br/>conda_platform()"]
        PyPIPkgs["PyPI Packages<br/>pip_tags()"]
        CrossPlatform["Cross-platform<br/>Target vs Local"]
    end
    
    subgraph "Caching Strategy"
        LocalCache["Local Environment Cache<br/>~/.metaflowconfig/micromamba"]
        RemoteCache["Remote Package Cache<br/>S3/Datastore"]
        Manifest["Environment Manifest<br/>MAGIC_FILE"]
    end
    
    UserSpecs --> Solver
    PinnedLibs --> Solver
    
    Solver --> CondaPkgs
    Solver --> PyPIPkgs
    
    CondaPkgs --> CrossPlatform
    PyPIPkgs --> CrossPlatform
    
    CrossPlatform --> LocalCache
    CrossPlatform --> RemoteCache
    CrossPlatform --> Manifest
```

The system supports cross-platform deployment by resolving packages for target platforms while creating environments only for the local platform. This enables flows developed on macOS to deploy to Linux-based compute environments.

Sources: [metaflow/plugins/pypi/conda_environment.py:89-446](), [metaflow/plugins/pypi/micromamba.py:91-142](), [metaflow/plugins/pypi/utils.py:27-112]()

## Bootstrap Process for Remote Execution

When flows execute on remote compute platforms, the bootstrap process sets up the required environment:

```mermaid
graph TB
    subgraph "Local Development"
        LocalFlow["Local Flow Execution"]
        PackageCreation["Code Package Creation"]
        ManifestGen["Environment Manifest<br/>MAGIC_FILE generation"]
    end
    
    subgraph "Remote Bootstrap"
        BootstrapPy["bootstrap.py execution"]
        ToolInstall["install_micromamba()<br/>install_uv()"]
        PkgDownload["download_packages()<br/>from datastore"]
        EnvCreate["create_environment()"]
    end
    
    subgraph "Execution Environment"
        PythonExec["Python Executable<br/>$MF_ARCH/{id}/bin/python"]
        TaskRun["Task Execution"]
    end
    
    LocalFlow --> PackageCreation
    PackageCreation --> ManifestGen
    ManifestGen --> BootstrapPy
    
    BootstrapPy --> ToolInstall
    ToolInstall --> PkgDownload
    PkgDownload --> EnvCreate
    EnvCreate --> PythonExec
    PythonExec --> TaskRun
```

The bootstrap scripts handle different environment types:

- **Conda/PyPI**: [metaflow/plugins/pypi/bootstrap.py]() - Downloads micromamba, creates conda environments, installs PyPI packages
- **UV**: [metaflow/plugins/uv/bootstrap.py]() - Downloads UV tool, syncs project dependencies from `pyproject.toml` and `uv.lock`

Sources: [metaflow/plugins/pypi/bootstrap.py:26-391](), [metaflow/plugins/uv/bootstrap.py:17-129]()

## Environment Escape System

The Environment Escape system enables inter-process communication between different Python environments, allowing code to access libraries from the host environment while running in an isolated environment:

```mermaid
graph LR
    subgraph "Client Environment"
        ClientPython["Isolated Python<br/>(e.g., Conda env)"]
        ClientStub["Client Stubs<br/>Proxy objects"]
        Trampolines["Trampoline Files<br/>module.py"]
    end
    
    subgraph "Communication"
        UnixSocket["Unix Socket<br/>IPC Channel"]
        DataTransfer["DataTransferer<br/>Pickle protocol"]
    end
    
    subgraph "Server Environment" 
        ServerPython["Host Python<br/>METAFLOW_ENV_ESCAPE_PY"]
        RealObjects["Real Objects<br/>Native libraries"]
        ServerMappings["server_mappings.py<br/>Export configuration"]
    end
    
    ClientPython --> Trampolines
    Trampolines --> ClientStub
    ClientStub --> UnixSocket
    UnixSocket --> DataTransfer
    DataTransfer --> ServerPython
    ServerPython --> RealObjects
    RealObjects --> ServerMappings
```

This system is particularly useful when the isolated environment lacks certain native dependencies or when accessing system-specific libraries that cannot be easily packaged.

Sources: [metaflow/plugins/env_escape/__init__.py:76-198](), [metaflow/plugins/env_escape/client.py:50-552](), [metaflow/plugins/env_escape/server.py:63-412]()

## Integration with Execution Platforms

Environment management integrates with various execution platforms through standardized interfaces:

| Platform | Environment Support | Bootstrap Method |
|----------|-------------------|------------------|
| Local (`NativeRuntime`) | All types | Direct Python execution |
| Kubernetes | Conda, PyPI, UV | `bootstrap_commands()` in init containers |
| AWS Batch | Conda, PyPI, UV | `bootstrap_commands()` in job definition |
| Step Functions | Conda, PyPI, UV | Bootstrap in Lambda/Batch tasks |
| Argo Workflows | Conda, PyPI, UV | Init container setup |

The `decospecs()` method ensures environment decorators are applied to all steps:

```python
def decospecs(self):
    # Apply conda decorator to manage the task execution lifecycle
    return ("conda",) + super().decospecs()
```

Sources: [metaflow/plugins/pypi/conda_environment.py:47-49](), [metaflow/plugins/uv/uv_environment.py:59-72]()

---

# Page: Conda and PyPI Environments

# Conda and PyPI Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/plugins/airflow/airflow_cli.py](metaflow/plugins/airflow/airflow_cli.py)
- [metaflow/plugins/argo/argo_workflows_cli.py](metaflow/plugins/argo/argo_workflows_cli.py)
- [metaflow/plugins/aws/step_functions/step_functions_cli.py](metaflow/plugins/aws/step_functions/step_functions_cli.py)
- [metaflow/plugins/pypi/__init__.py](metaflow/plugins/pypi/__init__.py)
- [metaflow/plugins/pypi/bootstrap.py](metaflow/plugins/pypi/bootstrap.py)
- [metaflow/plugins/pypi/conda_decorator.py](metaflow/plugins/pypi/conda_decorator.py)
- [metaflow/plugins/pypi/conda_environment.py](metaflow/plugins/pypi/conda_environment.py)
- [metaflow/plugins/pypi/micromamba.py](metaflow/plugins/pypi/micromamba.py)
- [metaflow/plugins/pypi/pip.py](metaflow/plugins/pypi/pip.py)
- [metaflow/plugins/pypi/pip_patcher/sitecustomize.py](metaflow/plugins/pypi/pip_patcher/sitecustomize.py)
- [metaflow/plugins/pypi/pypi_decorator.py](metaflow/plugins/pypi/pypi_decorator.py)
- [metaflow/plugins/pypi/utils.py](metaflow/plugins/pypi/utils.py)
- [test/unit/test_conda_decorator.py](test/unit/test_conda_decorator.py)
- [test/unit/test_pypi_decorator.py](test/unit/test_pypi_decorator.py)

</details>



The Conda and PyPI Environment system manages Python virtual environments and package dependencies for Metaflow flow execution across different platforms. It provides isolation, reproducibility, and cross-platform compatibility for flow steps by creating dedicated conda environments (via Micromamba) with specified package versions. Both conda packages and PyPI packages are managed within the same environment framework.

For the environment escape mechanism that allows inter-process communication across Python interpreter boundaries, see page 5.3. For the UV-based alternative bootstrap mechanism, see page 5.4.

## Architecture Overview

The Conda Environment system integrates with Metaflow's core execution engine to provide environment isolation for flow steps. It consists of environment specification through decorators, environment resolution and creation, package management, and bootstrap processes for remote execution.

**Component Map: Decorators → Environment → Solvers → Bootstrap**

```mermaid
graph TB
    subgraph "pypi/conda_decorator.py & pypi/pypi_decorator.py"
        CondaDecorator["CondaStepDecorator (@conda)"]
        CondaBaseDecorator["CondaFlowDecorator (@conda_base)"]
        PyPIDecorator["PyPIStepDecorator (@pypi)"]
        PyPIBaseDecorator["PyPIFlowDecorator (@pypi_base)"]
    end

    subgraph "pypi/conda_environment.py"
        CondaEnvironment["CondaEnvironment (TYPE='conda')"]
        EnvManifest["conda.manifest (MAGIC_FILE)"]
        SolversDict["self.solvers = {'conda': Micromamba, 'pypi': Pip}"]
    end

    subgraph "pypi/micromamba.py & pypi/pip.py"
        Micromamba["Micromamba\n.solve() .download() .create()"]
        Pip["Pip\n.solve() .download() .create()"]
        PipPatcher["pip_patcher/sitecustomize.py\n(cross-platform marker override)"]
    end

    subgraph "pypi/bootstrap.py"
        BootstrapScript["bootstrap.py __main__\nsetup_environment() / fast_setup_environment()"]
        FastInitializer["fast-initializer binary\n(CONDA_USE_FAST_INIT)"]
    end

    subgraph "Datastores"
        PackageCache["Remote Datastore\n(S3 / Azure / GCS)\n_datastore_packageroot()"]
    end

    CondaDecorator --> CondaEnvironment
    CondaBaseDecorator --> CondaEnvironment
    PyPIDecorator --> CondaEnvironment
    PyPIBaseDecorator --> CondaEnvironment

    CondaEnvironment --> EnvManifest
    CondaEnvironment --> SolversDict

    SolversDict --> Micromamba
    SolversDict --> Pip
    Pip --> PipPatcher

    Micromamba --> PackageCache
    Pip --> PackageCache

    CondaEnvironment -->|"bootstrap_commands()"| BootstrapScript
    BootstrapScript --> FastInitializer
    BootstrapScript --> PackageCache
```

Sources: [metaflow/plugins/pypi/conda_environment.py:33-446](), [metaflow/plugins/pypi/conda_decorator.py:13-357](), [metaflow/plugins/pypi/pypi_decorator.py:5-171](), [metaflow/plugins/pypi/bootstrap.py:40-391](), [metaflow/plugins/pypi/__init__.py:1-29]()

## Core Components

### CondaEnvironment Class

`CondaEnvironment` (`TYPE = "conda"`) inherits from `MetaflowEnvironment` and serves as the central orchestrator. It is activated via `--environment=conda` or `--environment=pypi` (the two are aliased).

| Method | Description |
|--------|-------------|
| `validate_environment(logger, datastore_type)` | Instantiates `Micromamba` and `Pip` solvers; stores them in `self.solvers = {"conda": micromamba, "pypi": Pip(...)}` |
| `init_environment(echo, only_steps)` | Runs the full solve → download → create → cache pipeline using a `ThreadPoolExecutor` |
| `get_environment(step)` | Reads step decorators, merges flow-level defaults, pins Metaflow runtime packages via `get_pinned_conda_libs()`, resolves platforms, and returns a dict with a deterministic `id_` (SHA-256 of sorted config) |
| `executable(step_name, default)` | Returns `"$MF_ARCH/{id_}/bin/python -s"` for use in remote task commands |
| `interpreter(step_name)` | Returns `Micromamba.interpreter(id_)` (absolute path to local conda env Python) |
| `bootstrap_commands(step_name, datastore_type)` | Returns the list of shell commands that download and initialize the environment on the remote worker |
| `decospecs()` | Returns `("conda",)` so the `@conda` decorator is always attached |
| `is_disabled(step)` | Returns `True` when `@conda(disabled=True)` or `@pypi(disabled=True)` is set |
| `add_to_package()` | Adds `conda.manifest` (the `MAGIC_FILE`) to the Metaflow code package |
| `get_client_info(flow_name, metadata)` | Reads the manifest from the code package tarball for the Client API |
| `read_from_environment_manifest(keys)` | Reads a nested value from the local manifest JSON |
| `write_to_environment_manifest(keys, value)` | Writes a nested value into the manifest JSON with `fcntl` file locking |

Sources: [metaflow/plugins/pypi/conda_environment.py:33-552]()

### Environment Resolution Process

`get_environment(step)` (decorated with `@functools.lru_cache`) transforms decorator attributes into a concrete environment configuration dict and a stable `id_`.

**`CondaEnvironment.get_environment()` flow**

```mermaid
flowchart TD
    CondaDeco["CondaStepDecorator\n(@conda attributes)"]
    PyPIDeco["PyPIStepDecorator\n(@pypi attributes)"]
    CondaBaseDeco["CondaFlowDecorator\n(@conda_base attributes)"]

    GetEnv["CondaEnvironment.get_environment(step)"]

    MergePackages["Merge packages:\nflow-level base + step-level overrides"]

    PinnedLibs["get_pinned_conda_libs(env_python, datastore_type)\n(Metaflow runtime deps)"]

    PlatformCheck["conda_platform() -> local platform\ndecorator.target_platform -> remote platform\n(@batch, @kubernetes, etc. -> 'linux-64')"]

    DeepSort["deep_sort()\nDeterministic key/value ordering"]

    EnvId["id_ = sha256(json.dumps(sorted_env + package_root))[:15]"]

    Result["environment dict:\n{conda: {...}, pypi: {...}, id_: str}"]

    CondaDeco --> GetEnv
    PyPIDeco --> GetEnv
    CondaBaseDeco --> GetEnv

    GetEnv --> MergePackages
    MergePackages --> PinnedLibs
    PinnedLibs --> PlatformCheck
    PlatformCheck --> DeepSort
    DeepSort --> EnvId
    EnvId --> Result
```

Sources: [metaflow/plugins/pypi/conda_environment.py:328-446](), [metaflow/plugins/pypi/utils.py:27-42]()

### Package Solvers

`CondaEnvironment.validate_environment()` creates two solver objects stored in `self.solvers`:

```
self.solvers = {
    "conda": Micromamba(logger, force_rebuild),
    "pypi":  Pip(micromamba, logger),
}
```

**Micromamba** (`metaflow/plugins/pypi/micromamba.py`)

| Method | Description |
|--------|-------------|
| `solve(id_, packages, python, platform)` | Runs `micromamba create --dry-run` to resolve the full dependency set; returns a list of `{"url": ...}` dicts |
| `download(id_, packages, python, platform)` | Runs `micromamba create --download-only`; short-circuits if env already exists |
| `create(id_, packages, python, platform)` | Runs `micromamba create` to install the resolved packages into the local environment prefix |
| `metadata(id_, packages, python, platform)` | Scans package cache directories to map package URLs to local file paths |
| `interpreter(id_)` | Returns `{env_path}/bin/python` |
| `path_to_environment(id_, platform)` | Searches `micromamba env list` for an environment matching `metaflow/{platform}/{id_}` |
| `info()` | Calls `micromamba config list -a` (cached with `lru_cache`) |
| `platform()` | Returns the host conda platform string (e.g., `linux-64`) |

The `Micromamba.bin` property lazily installs micromamba on first access if not found in `PATH`, `METAFLOW_PATH_TO_MICROMAMBA`, or `~/.metaflowconfig/micromamba/bin/`.

**Pip** (`metaflow/plugins/pypi/pip.py`)

All pip commands are executed via `micromamba run --prefix {prefix} pip3 ...` to use the pip inside the conda environment.

| Method | Description |
|--------|-------------|
| `solve(id_, packages, python, platform)` | Runs `pip install --dry-run --only-binary=:all: --report=...` to resolve wheel URLs; uses `pip_tags()` to compute compatible platform/ABI tags |
| `download(id_, packages, python, platform)` | Downloads wheel files into `{prefix}/.pip/wheels/`; builds source distributions if needed |
| `create(id_, packages, python, platform)` | Runs `pip install --no-index` from the local wheel cache; writes an installation marker at `{prefix}/.pip/id` |
| `metadata(id_, packages, python, platform)` | Reads the `{prefix}/.pip/metadata` JSON file mapping URLs to local wheel paths |
| `indices(prefix)` | Reads `pip config list` from inside the conda env to discover configured index URLs |

Sources: [metaflow/plugins/pypi/micromamba.py:33-412](), [metaflow/plugins/pypi/pip.py:53-390]()

### Pip Patcher

For cross-platform package resolution (e.g., solving Linux packages from a macOS host), `Pip.solve()` sets `PYTHONPATH` to `metaflow/plugins/pypi/pip_patcher/` and the env var `PIP_CUSTOMIZE_OVERRIDES` with a JSON dict of marker overrides (`platform_system`, `platform_machine`).

`metaflow/plugins/pypi/pip_patcher/sitecustomize.py` is loaded automatically by Python on startup and patches `pip._vendor.packaging.markers.default_environment` to inject the override values. This allows pip to resolve conditional dependencies (e.g., `torch` extras) for a target platform different from the host.

Sources: [metaflow/plugins/pypi/pip.py:122-134](), [metaflow/plugins/pypi/pip_patcher/sitecustomize.py:1-23](), [metaflow/plugins/pypi/utils.py:44-63]()

## Environment Bootstrap Process

When a task runs remotely (e.g., on Kubernetes or AWS Batch), `CondaEnvironment.bootstrap_commands()` generates the following shell commands that run before the task step:

```
echo 'Bootstrapping virtual environment...'
flush_mflogs
DISABLE_TRACING=True python -m metaflow.plugins.pypi.bootstrap "<flow_name>" <id_> "<datastore_type>"
echo 'Environment bootstrapped.'
flush_mflogs
export PATH=$PATH:$(pwd)/micromamba/bin
export MF_ARCH=$(case $(uname)/$(uname -m) in ...)
```

`bootstrap.py` is invoked as a `__main__` script with three arguments: `flow_name`, `id_`, and `datastore_type`. It reads the `conda.manifest` (packaged in the code bundle) to find the resolved packages for the current architecture and installs the environment.

**Bootstrap Sequence**

```mermaid
sequenceDiagram
    participant Worker as "Remote Worker"
    participant Bootstrap as "bootstrap.py __main__"
    participant Storage as "Datastore (S3/GCS/Azure)"
    participant Micromamba as "micromamba binary"
    participant FastInit as "fast-initializer binary"

    Worker->>Bootstrap: "python -m metaflow.plugins.pypi.bootstrap flow_name id_ ds_type"
    Bootstrap->>Bootstrap: "Detect architecture (linux-64 / osx-arm64 / ...)"
    Bootstrap->>Bootstrap: "Read conda.manifest -> env dict for id_+arch"

    alt "CONDA_USE_FAST_INIT=True"
        Bootstrap->>FastInit: "install_fast_initializer(architecture)"
        Bootstrap->>FastInit: "fast-initializer --prefix {prefix} --packages-dir {pkgs_dir}"
        Note over FastInit,Storage: "fast-initializer downloads and installs in one pass"
    else "Standard setup_environment()"
        par "Parallel"
            Bootstrap->>Micromamba: "install_micromamba(architecture)"
        and
            Bootstrap->>Storage: "download_conda_packages(storage, packages, dest)"
        and
            Bootstrap->>Storage: "download_pypi_packages(storage, packages, dest)"
        end
        Bootstrap->>Micromamba: "create_conda_environment(prefix, conda_pkgs_dir)"
        Bootstrap->>Micromamba: "install_pypi_packages(prefix, pypi_pkgs_dir)"
    end

    Bootstrap->>Worker: "Exit 0 — environment at ./{arch}/{id_}/"
```

Sources: [metaflow/plugins/pypi/bootstrap.py:40-391](), [metaflow/plugins/pypi/conda_environment.py:485-507]()

## Environment Manifest System

The environment manifest (`conda.manifest`, the `MAGIC_FILE` constant) stores resolved package metadata keyed by `[environment_id][platform][package_type]`. It is stored locally in `~/.metaflow/<flow_name>/conda.manifest` and bundled into the code package for remote execution.

### Manifest Structure

```json
{
  "<id_>": {
    "<platform>": {
      "conda": [
        {"url": "https://conda.anaconda.org/...", "path": "channel/subdir/pkg.conda"}
      ],
      "pypi": [
        {"url": "https://files.pythonhosted.org/.../pkg.whl", "path": "pypi/host/path/pkg.whl", "require_build": false}
      ]
    }
  }
}
```

- The key `<id_>` is the 15-character hex SHA-256 digest produced by `get_environment()`.
- The `path` field under each package record is the location in the remote datastore (relative to `_datastore_packageroot()`).
- The manifest is written with `fcntl.LOCK_EX` file locking to handle concurrent multi-threaded writes safely.

### Manifest Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Read | `read_from_environment_manifest(keys)` | Returns a nested value from the JSON, or `None` on a key miss |
| Write | `write_to_environment_manifest(keys, value)` | Atomically merges a value into the JSON under the given key path |
| Package | `add_to_package()` | Appends the manifest file to `MetaflowPackage` as `ContentType.OTHER_CONTENT` |
| Client Info | `get_client_info(flow_name, metadata)` | Extracts environment info from the code package tarball for the Client API |

Sources: [metaflow/plugins/pypi/conda_environment.py:510-552](), [metaflow/plugins/pypi/__init__.py:1-29]()

## Decorator System

The decorator system provides user-facing APIs for specifying environment requirements. All four decorators are defined in two files.

**Decorator Reference**

```mermaid
graph LR
    subgraph "conda_decorator.py"
        CS["CondaStepDecorator\nname='conda'\ndefaults: packages, libraries, python, disabled"]
        CF["CondaFlowDecorator\nname='conda_base'\ndefaults: packages, libraries, python, disabled"]
    end

    subgraph "pypi_decorator.py"
        PS["PyPIStepDecorator\nname='pypi'\ndefaults: packages, python, disabled"]
        PF["PyPIFlowDecorator\nname='pypi_base'\ndefaults: packages, python, disabled"]
    end

    CF -->|"flow_init: _attach_decorators(flow, ['conda'])"| CS
    PF -->|"flow_init: _attach_decorators(flow, ['pypi'])"| PS

    CS -->|"step_init: merges conda_base attributes"| CS
    PS -->|"step_init: merges pypi_base attributes"| PS
```

| Decorator Class | `name` | Scope | Key `step_init` / `flow_init` behavior |
|----------------|--------|-------|----------------------------------------|
| `CondaStepDecorator` | `conda` | Step | Merges `@conda_base` packages; sets `python` default to `platform.python_version()`; validates `environment.TYPE` |
| `CondaFlowDecorator` | `conda_base` | Flow | Attaches `@conda` to all steps via `_attach_decorators` |
| `PyPIStepDecorator` | `pypi` | Step | Merges `@pypi_base` packages; requires `--environment=conda` or `--environment=pypi` |
| `PyPIFlowDecorator` | `pypi_base` | Flow | Attaches `@pypi` to all steps via `_attach_decorators` |

**Runtime hooks** (on `CondaStepDecorator`):

| Hook | Description |
|------|-------------|
| `runtime_init()` | Extracts the code package into a temp directory under `/tmp`; sets up `_metaflow_home` (done once per flow process) |
| `runtime_task_created()` | Resolves the local `interpreter` path; skips for remote-execution decorators (`@batch`, `@kubernetes`, etc.) |
| `runtime_step_cli()` | Sets `cli_args.entrypoint[0]` to the conda environment's Python binary; sets `PYTHONNOUSERSITE=1` |
| `task_pre_step()` | Prepends the interpreter's `bin/` dir to `PATH`; registers `conda_env_prefix` metadata |
| `runtime_finished()` | Cleans up the temp `_metaflow_home` directory |

Sources: [metaflow/plugins/pypi/conda_decorator.py:13-357](), [metaflow/plugins/pypi/pypi_decorator.py:5-171]()

## Cross-Platform Support

### Platform Detection

`conda_platform()` in `metaflow/plugins/pypi/utils.py` maps the host OS and architecture to a conda platform string:

| Host OS | Architecture | `conda_platform()` result |
|---------|-------------|--------------------------|
| Linux | 64-bit | `linux-64` |
| Linux | 32-bit | `linux-32` |
| macOS | ARM (M1/M2) | `osx-arm64` |
| macOS | Intel | `osx-64` |

### Target Platform Resolution

`get_environment()` determines the target platform for conda package resolution by inspecting step decorators. If a decorator sets `supports_conda_environment = True` or is in the hardcoded list, its `target_platform` attribute (defaulting to `"linux-64"`) overrides the local platform.

| Decorator name | Triggers remote platform |
|----------------|--------------------------|
| `batch` | `linux-64` (default) |
| `kubernetes` | `linux-64` (default) |
| `nvidia`, `snowpark`, `slurm`, `nvct`, `skypilot` | `linux-64` (default) |
| None / local | result of `conda_platform()` |

For PyPI packages, conda environments are solved for **both** the local platform and the target platform (so pip can run inside a local conda env to solve remote packages). PyPI packages are then only installed locally for the local platform; cross-platform wheels are only cached.

Sources: [metaflow/plugins/pypi/utils.py:27-42](), [metaflow/plugins/pypi/conda_environment.py:380-406]()

## Environment Lifecycle

**`init_environment()` Orchestration in `CondaEnvironment`**

```mermaid
stateDiagram-v2
    [*] --> Specified : "@conda / @pypi decorators"
    Specified --> Resolved : "get_environment(step)"
    Resolved --> ManifestCheck : "read_from_environment_manifest([id_, platform, type_])"

    ManifestCheck --> AlreadyCached : "Cache hit"
    ManifestCheck --> Solve : "Cache miss"

    Solve --> WriteManifest : "solvers[type_].solve(id_, **environment)"
    WriteManifest --> Download : "write_to_environment_manifest(...)"

    AlreadyCached --> Download : "skip solve"

    Download --> Create : "solvers[type_].download(id_, packages, ...)"
    Create --> RemoteCache : "solvers[type_].create(id_, packages, ...)"

    RemoteCache --> Ready : "storage.save_bytes(...) [if remote datastore]"
    Create --> Ready : "local datastore — skip remote cache"

    Ready --> Executing : "executable() / interpreter() path used by task"
    Executing --> [*] : "Task complete"
```

The `init_environment()` method uses a `ThreadPoolExecutor` to run conda solves for all steps in parallel, then sequences downloads, then parallels environment creation. PyPI solves are started only after the corresponding conda environment is created.

Sources: [metaflow/plugins/pypi/conda_environment.py:80-297]()

## Performance Optimizations

The system includes several performance optimizations to reduce environment setup latency:

### Parallel Operations

- Conda solving runs in parallel across environments
- Package downloads are batched and sequential
- Environment creation runs in parallel after downloads
- PyPI solving starts after conda environment creation

### Caching Strategies

- Environment manifest caches resolved package metadata
- Micromamba package cache prevents re-downloads
- Environment reuse based on configuration hash
- Force rebuild option for development workflows

### Fast Initialization

- Optional `fast-initializer` binary for faster environment setup
- Reduced download and installation time for remote execution
- Configurable via `CONDA_USE_FAST_INIT` environment variable

Sources: [metaflow/plugins/pypi/conda_environment.py:216-296](), [metaflow/plugins/pypi/bootstrap.py:309-331]()

---

# Page: PyPI Environment

# PyPI Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/plugins/pypi/bootstrap.py](metaflow/plugins/pypi/bootstrap.py)
- [metaflow/plugins/pypi/conda_environment.py](metaflow/plugins/pypi/conda_environment.py)
- [metaflow/plugins/pypi/micromamba.py](metaflow/plugins/pypi/micromamba.py)
- [metaflow/plugins/pypi/pip.py](metaflow/plugins/pypi/pip.py)
- [metaflow/plugins/pypi/pip_patcher/sitecustomize.py](metaflow/plugins/pypi/pip_patcher/sitecustomize.py)
- [metaflow/plugins/pypi/utils.py](metaflow/plugins/pypi/utils.py)

</details>



This page documents the PyPI-specific package management subsystem within Metaflow's environment management layer. It covers the `Pip` class, pip-based dependency solving and downloading, cross-platform wheel resolution via the pip patcher, and how PyPI environments are bootstrapped on remote compute. For the broader Conda+PyPI environment orchestration (the `CondaEnvironment` class, manifest management, and the `@conda`/`@pypi` decorators), see [Conda and PyPI Environments](#5.1). For the UV-based alternative installer, see [UV Environment](#5.4).

---

## Key Components

The PyPI subsystem lives under `metaflow/plugins/pypi/` and consists of the following modules:

| Module | Primary Class/Entry Point | Role |
|---|---|---|
| `pip.py` | `Pip` | Solve, download, and install PyPI packages |
| `pip_patcher/sitecustomize.py` | *(module-level patch)* | Override pip's platform markers for cross-platform resolution |
| `utils.py` | `pip_tags()`, `markers_from_platform()` | Generate wheel compatibility tags and PEP 508 marker overrides |
| `bootstrap.py` | `__main__` block | Reconstruct environments on remote compute |
| `micromamba.py` | `Micromamba` | Provides the prefix path and subprocess runner for pip |
| `conda_environment.py` | `CondaEnvironment` | Orchestrates both conda and PyPI solvers |

---

## Lifecycle Overview

PyPI packages are handled in four sequential phases: **solve → download → create → cache**. These are driven by `CondaEnvironment.init_environment()` using a `ThreadPoolExecutor`.

**PyPI environment lifecycle**

```mermaid
flowchart TD
    A["CondaEnvironment.init_environment()"] --> B["Micromamba.solve() + Micromamba.create()\n(conda env must exist first)"]
    B --> C["Pip.solve()\n--dry-run to get wheel URLs"]
    C --> D["Pip.download()\npip download --no-index\nwheels stored in prefix/.pip/wheels"]
    D --> E["Pip.create()\npip install --no-index --no-deps\nfrom local wheels"]
    D --> F["CondaEnvironment.cache()\nupload wheels to datastore"]
    E --> G["INSTALLATION_MARKER written\nprefix/.pip/id"]
    F --> H["environment manifest updated\n(MAGIC_FILE)"]
```

Sources: [metaflow/plugins/pypi/conda_environment.py:80-296](), [metaflow/plugins/pypi/pip.py:72-316]()

> **Important constraint**: PyPI solving (`Pip.solve()`) can only begin after the conda environment for that step has been created, because pip runs *inside* the conda prefix via `micromamba run --prefix`. This is the reason the `ThreadPoolExecutor` chains `conda_create_future.result()` before submitting `pypi_solve`.

---

## The `Pip` Class

`Pip` is the central object managing all pip operations. It delegates subprocess calls to `Micromamba` using `micromamba run --prefix <prefix> pip3 ...`.

**`Pip` class methods**

```mermaid
classDiagram
    class Pip {
        +micromamba: Micromamba
        +logger: Callable
        +solve(id_, packages, python, platform) list
        +download(id_, packages, python, platform)
        +create(id_, packages, python, platform)
        +metadata(id_, packages, python, platform) dict
        +indices(prefix) tuple
        +_call(prefix, args, env, isolated) str
        +_get_resolved_python_version(prefix) str
    }
    class Micromamba {
        +bin: str
        +run(prefix, cmd)
        +path_to_environment(id_, platform) str
    }
    Pip --> Micromamba : "delegates subprocess via micromamba run"
```

Sources: [metaflow/plugins/pypi/pip.py:53-389]()

### Solve

`Pip.solve()` runs `pip install --dry-run --only-binary=:all:` and reads the resulting install report JSON (`--report=<path>`). It returns a list of package records with `url`, `require_build`, and optionally `hash` (for VCS packages).

Key behaviors:
- Only binary wheels are accepted (`--only-binary=:all:`). Source distributions are explicitly rejected.
- The `--platform`, `--abi`, and `--implementation` flags restrict resolution to the *target* platform, not necessarily the local machine's platform.
- Platform flags are computed by `pip_tags()` in `utils.py`, which returns a list of `packaging.tags.Tag` objects covering all compatible wheel tags for a given Python version and conda platform.
- Custom index URLs are discovered via `Pip.indices()`, which reads `pip config list` from within the conda prefix.
- For cross-platform solves (when target platform ≠ local platform), the pip patcher is activated via environment variables. See [Cross-Platform Resolution](#cross-platform-resolution) below.

[metaflow/plugins/pypi/pip.py:72-167]()

### Download

`Pip.download()` fetches wheel files to disk at `prefix/.pip/wheels/`. It uses `pip download --no-deps --no-index` with direct URLs from the solve phase output.

- Packages requiring a build step (`require_build=True`, e.g. VCS/sdist sources) are built first via `pip wheel --no-deps`.
- Built wheels are validated against the target platform's tag set using `wheel_tags()`.
- A metadata file at `prefix/.pip/metadata` maps source URLs to local wheel paths. This file acts as an idempotency guard: if all package URLs are already present, download is skipped.

[metaflow/plugins/pypi/pip.py:169-284]()

### Create

`Pip.create()` installs the downloaded wheels into the conda prefix using `pip install --no-compile --no-deps --no-index`.

- Only runs if the current machine's platform matches the target platform (cross-platform installs are skipped; the remote machine handles its own install at bootstrap).
- An installation marker at `prefix/.pip/id` prevents re-installation on subsequent runs.

[metaflow/plugins/pypi/pip.py:286-309]()

---

## Cross-Platform Resolution

When the local machine's platform differs from the target platform (e.g., building for `linux-64` on `osx-arm64`), pip's default environment markers would cause it to resolve the wrong set of conditional dependencies (e.g., packages like `torch` have platform-conditional extras).

**Pip patcher activation flow**

```mermaid
sequenceDiagram
    participant "Pip.solve()" as solve
    participant "os.environ" as env
    participant "pip subprocess" as pip
    participant "sitecustomize.py" as sc
    participant "pip._vendor.packaging.markers" as markers

    solve->>env: "set PIP_CUSTOMIZE_OVERRIDES={platform_system, platform_machine}"
    solve->>env: "set PYTHONPATH=.../pip_patcher/"
    solve->>pip: "micromamba run --prefix ... pip install --dry-run ..."
    pip->>sc: "Python startup: import sitecustomize"
    sc->>markers: "wrap default_environment() with override dict"
    markers-->>pip: "returns patched environment markers"
    pip-->>solve: "report.json with cross-platform resolved packages"
```

Sources: [metaflow/plugins/pypi/pip.py:122-133](), [metaflow/plugins/pypi/pip_patcher/sitecustomize.py:1-23]()

The patcher works by:
1. `Pip.solve()` sets `PYTHONPATH` to the `pip_patcher/` directory and `PIP_CUSTOMIZE_OVERRIDES` to a JSON dict of marker overrides.
2. When pip starts, Python automatically imports `sitecustomize.py` from `PYTHONPATH`.
3. `sitecustomize.py` wraps `pip._vendor.packaging.markers.default_environment` to inject the overridden values (`platform_system`, `platform_machine`).
4. pip then resolves dependencies using the *target* machine's markers rather than the local machine's.

The override values are computed by `markers_from_platform()` in `utils.py`, which translates conda platform strings (e.g., `linux-64`, `osx-arm64`) to PEP 508 marker values.

[metaflow/plugins/pypi/utils.py:44-63]()

---

## Platform Tag Computation

`pip_tags()` in `utils.py` produces the full list of pip wheel compatibility tags for a given Python version and conda platform. This mirrors pip's internal `compatibility_tags` logic:

| Conda Platform | Wheel Platforms Generated |
|---|---|
| `linux-64` | `manylinux1_x86_64`, `manylinux2010_x86_64`, `manylinux2014_x86_64`, `manylinux_2_17_x86_64` ... `manylinux_2_38_x86_64`, `linux_x86_64` |
| `linux-aarch64` | `manylinux2014_aarch64`, `manylinux_2_17_aarch64` ... `manylinux_2_38_aarch64`, `linux_aarch64` |
| `osx-64` | `macosx_*_x86_64` (via `tags.mac_platforms`) |
| `osx-arm64` | `macosx_*_arm64` (via `tags.mac_platforms`) |

CPython ABI tags are derived from `tags._cpython_abis()`. For free-threaded Python (version strings ending in `t`), ABI tags are suffixed with `t` (e.g., `cp313t`).

[metaflow/plugins/pypi/utils.py:71-136]()

---

## Remote Bootstrap

When a task runs on a remote compute backend (Kubernetes, AWS Batch, etc.), the environment does not exist on the remote machine. `bootstrap.py` reconstructs it by downloading cached packages from the datastore and reassembling the environment.

**Bootstrap command injection (in `CondaEnvironment.bootstrap_commands()`)**:

```
DISABLE_TRACING=True python -m metaflow.plugins.pypi.bootstrap "<flow_name>" <id_> "<datastore_type>"
```

[metaflow/plugins/pypi/conda_environment.py:485-507]()

**Bootstrap sequence**

```mermaid
flowchart TD
    A["bootstrap.py __main__"] --> B["Detect architecture\n(linux-64 / linux-aarch64 / osx-64 / osx-arm64)"]
    B --> C["Read MAGIC_FILE from code package\n-> extract env spec for id_ + architecture"]
    C --> D{"CONDA_USE_FAST_INIT?"}
    D -- "True" --> E["fast_setup_environment()\nfast-initializer binary"]
    D -- "False" --> F["setup_environment()\nparallel ThreadPoolExecutor"]
    F --> G["install_micromamba(architecture)"]
    F --> H["download_conda_packages(storage, ...)"]
    G --> I["create_conda_environment(prefix, conda_pkgs_dir)"]
    H --> I
    I --> J["download_pypi_packages(storage, ...)"]
    J --> K["install_pypi_packages(prefix, pypi_pkgs_dir)\nmicromamba run pip install --no-index *.whl"]
```

Sources: [metaflow/plugins/pypi/bootstrap.py:259-390]()

The bootstrap script:
1. Detects the remote machine's architecture and constructs `prefix = <cwd>/<architecture>/<id_>`.
2. Reads the environment manifest (`MAGIC_FILE`) that was bundled into the Metaflow code package by `CondaEnvironment.add_to_package()`.
3. Downloads packages from the remote datastore (`storage.load_bytes()`).
4. Creates the conda environment offline using `micromamba create --offline --no-deps`.
5. Installs wheels via `micromamba run --prefix ... pip install --no-index --find-links=<pypi_pkgs_dir>`.

**Fast initialization path**: When `CONDA_USE_FAST_INIT` is set, `fast_setup_environment()` is used instead, which delegates to the `fast-initializer` binary (downloaded from `FAST_INIT_BIN_URL`). This binary handles parallel downloads and environment assembly more efficiently than the Python-based path.

[metaflow/plugins/pypi/bootstrap.py:309-330]()

---

## Environment Manifest (`MAGIC_FILE`)

The manifest is a JSON file that stores solved package lists indexed by environment ID and platform. It is written and read by `CondaEnvironment` using file-level locking (`fcntl.LOCK_EX`) to support concurrent writes from the `ThreadPoolExecutor`.

**Manifest structure**:

```
{
  "<env_id>": {
    "<platform>": {
      "conda": [ { "url": "...", "path": "..." }, ... ],
      "pypi":  [ { "url": "...", "path": "...", "require_build": false }, ... ]
    }
  }
}
```

The `path` field is the datastore-relative path where the cached package wheel lives. This is how `bootstrap.py` on the remote machine knows which files to fetch from the datastore.

[metaflow/plugins/pypi/conda_environment.py:514-552]()

---

## Concurrency and Idempotency

`CondaEnvironment.init_environment()` uses `ThreadPoolExecutor` to parallelize solves and caching, but serializes downloads (both conda and PyPI) to avoid overwhelming the package index.

**Concurrency model**:

```mermaid
gantt
    title "Parallel execution in init_environment()"
    dateFormat X
    axisFormat %s

    section "Conda"
    "conda solve (all envs)" : 0, 3
    "conda download (sequential)" : 3, 5
    "conda create (parallel)" : 5, 7
    "conda cache (parallel)" : 5, 8

    section "PyPI (per env, after conda create)"
    "pypi solve (parallel)" : 7, 9
    "pypi download (sequential)" : 9, 11
    "pypi create (parallel)" : 11, 12
    "pypi cache (parallel)" : 11, 13
```

Sources: [metaflow/plugins/pypi/conda_environment.py:216-295]()

**Idempotency guards**:

| Guard | Location | What it prevents |
|---|---|---|
| `prefix/.pip/metadata` JSON | `Pip.download()` | Re-downloading already-fetched wheels |
| `prefix/.pip/id` marker file | `Pip.create()` | Re-installing already-installed packages |
| Environment manifest read | `CondaEnvironment.solve()` | Re-solving already-solved environments |
| `fake.done` marker | `Micromamba.download()` | Re-downloading conda pkgs for cross-platform envs |

---

## Error Handling

`PipException` is the top-level exception for pip failures. `PipPackageNotFound` is an internal exception raised when pip stderr contains `"No matching distribution"`, which `Pip.solve()` catches to produce a human-readable message noting that `@pypi` only supports binary distributions (wheels).

[metaflow/plugins/pypi/pip.py:18-43](), [metaflow/plugins/pypi/pip.py:134-140]()

---

## Integration with `CondaEnvironment`

`CondaEnvironment` instantiates `Pip` with a reference to the shared `Micromamba` instance:

```python
self.solvers = {"conda": micromamba, "pypi": Pip(micromamba, self.logger)}
```

Both solvers share the same `Micromamba` instance so they use the same conda binary and environment directory paths. The `CondaEnvironment.get_environment()` method merges `@conda` and `@pypi` decorator attributes, computes environment IDs (SHA-256 hash of the full dependency spec), and enforces that conda and PyPI packages cannot be mixed in the same step.

[metaflow/plugins/pypi/conda_environment.py:38-79](), [metaflow/plugins/pypi/conda_environment.py:328-447]()

---

# Page: Environment Escape

# Environment Escape

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/plugins/cards/card_datastore.py](metaflow/plugins/cards/card_datastore.py)
- [metaflow/plugins/cards/card_modules/__init__.py](metaflow/plugins/cards/card_modules/__init__.py)
- [metaflow/plugins/cards/card_modules/card.py](metaflow/plugins/cards/card_modules/card.py)
- [metaflow/plugins/cards/card_modules/renderer_tools.py](metaflow/plugins/cards/card_modules/renderer_tools.py)
- [metaflow/plugins/cards/component_serializer.py](metaflow/plugins/cards/component_serializer.py)
- [metaflow/plugins/env_escape/__init__.py](metaflow/plugins/env_escape/__init__.py)
- [metaflow/plugins/env_escape/client.py](metaflow/plugins/env_escape/client.py)
- [metaflow/plugins/env_escape/client_modules.py](metaflow/plugins/env_escape/client_modules.py)
- [metaflow/plugins/env_escape/configurations/emulate_test_lib/overrides.py](metaflow/plugins/env_escape/configurations/emulate_test_lib/overrides.py)
- [metaflow/plugins/env_escape/configurations/emulate_test_lib/server_mappings.py](metaflow/plugins/env_escape/configurations/emulate_test_lib/server_mappings.py)
- [metaflow/plugins/env_escape/configurations/test_lib_impl/test_lib.py](metaflow/plugins/env_escape/configurations/test_lib_impl/test_lib.py)
- [metaflow/plugins/env_escape/consts.py](metaflow/plugins/env_escape/consts.py)
- [metaflow/plugins/env_escape/exception_transferer.py](metaflow/plugins/env_escape/exception_transferer.py)
- [metaflow/plugins/env_escape/override_decorators.py](metaflow/plugins/env_escape/override_decorators.py)
- [metaflow/plugins/env_escape/server.py](metaflow/plugins/env_escape/server.py)
- [metaflow/plugins/env_escape/stub.py](metaflow/plugins/env_escape/stub.py)
- [metaflow/plugins/env_escape/utils.py](metaflow/plugins/env_escape/utils.py)
- [metaflow/version.py](metaflow/version.py)
- [test/env_escape/example.py](test/env_escape/example.py)

</details>



The Environment Escape system provides inter-process communication for executing code in different Python environments while maintaining transparent access to modules and objects. This enables Metaflow flows running in specialized environments (like Conda environments) to seamlessly access libraries and functionality available in the base Python environment without requiring installation of those dependencies in the target environment.

For information about Conda environment management, see [Conda Environment](#5.1). For PyPI-based package management, see [PyPI Environment](#5.2).

## Architecture Overview

The Environment Escape system uses a client-server architecture where the client runs in the current Python environment and the server runs in the target environment via subprocess. Communication occurs over Unix domain sockets with a custom serialization protocol for data transfer.

```mermaid
graph TB
    subgraph "Current Environment (e.g., Conda)"
        Client["Client"]
        ModuleImporter["ModuleImporter"]
        WrappedModule["_WrappedModule"]
        Stubs["Proxy Objects/Stubs"]
    end
    
    subgraph "Target Environment (e.g., Base Python)"
        Server["Server"]
        RealObjects["Real Objects"]
        ActualModules["Actual Modules"]
    end
    
    subgraph "Communication Layer"
        UnixSocket["Unix Domain Socket"]
        DataTransferer["DataTransferer"]
        Channel["Channel"]
    end
    
    ModuleImporter --> WrappedModule
    WrappedModule --> Client
    Client --> UnixSocket
    UnixSocket --> Server
    Server --> RealObjects
    Server --> ActualModules
    
    Client --> DataTransferer
    Server --> DataTransferer
    DataTransferer --> Channel
    Channel --> UnixSocket
    
    Stubs --> Client
    Client --> Stubs
```

**Sources:** [metaflow/plugins/env_escape/__init__.py:1-198](), [metaflow/plugins/env_escape/client.py:50-581](), [metaflow/plugins/env_escape/server.py:63-537]()

## Client-Server Communication Protocol

The communication between client and server follows a request-response pattern with specific message types for different operations. The client encodes operations and arguments, sends them over the socket, and receives responses that are decoded back into local objects.

```mermaid
sequenceDiagram
    participant Client as "Client Process"
    participant Socket as "Unix Socket"
    participant Server as "Server Process"
    participant Module as "Target Module"
    
    Client->>Socket: MSG_OP with operation details
    Socket->>Server: Forward message
    Server->>Module: Execute operation
    Module-->>Server: Return result
    Server->>Socket: MSG_REPLY with encoded result
    Socket->>Client: Forward response
    Client->>Client: Decode and create local stub
```

**Message Types and Operations:**

| Message Type | Purpose | Field Content |
|--------------|---------|---------------|
| `MSG_OP` | Operation request | Target, operation type, args, kwargs |
| `MSG_REPLY` | Successful response | Encoded result object |
| `MSG_EXCEPTION` | Exception occurred | Exception details |
| `MSG_CONTROL` | Control operations | Shutdown, get exports |

**Operation Types:**
- `OP_GETATTR`, `OP_SETATTR`, `OP_DELATTR` - Attribute access
- `OP_CALL`, `OP_CALLATTR` - Method/function calls  
- `OP_INIT` - Object instantiation
- `OP_GETMETHODS` - Retrieve available methods
- `OP_CALLFUNC` - Call standalone functions

**Sources:** [metaflow/plugins/env_escape/client.py:317-344](), [metaflow/plugins/env_escape/server.py:314-371](), [metaflow/plugins/env_escape/consts.py:1-44]()

## Data Transfer and Object Proxying

The system uses a sophisticated data transfer mechanism that can handle both simple data types and complex objects. Simple types are serialized directly, while complex objects are proxied through object references.

```mermaid
graph LR
    subgraph "Client Side"
        LocalStub["Local Stub Object"]
        ClientDataTransferer["Client DataTransferer"]
    end
    
    subgraph "Serialization Layer"
        SimpleTypes["Simple Types<br/>(int, str, list, etc.)"]
        ObjReference["ObjReference<br/>(VALUE_REMOTE/LOCAL)"]
        PickledData["Base64 Pickled Data"]
    end
    
    subgraph "Server Side"
        ServerDataTransferer["Server DataTransferer"]
        RealObject["Real Object"]
        LocalObjects["_local_objects cache"]
    end
    
    LocalStub -->|"encode()"| ClientDataTransferer
    ClientDataTransferer --> SimpleTypes
    ClientDataTransferer --> ObjReference
    SimpleTypes --> PickledData
    ObjReference --> PickledData
    
    PickledData --> ServerDataTransferer
    ServerDataTransferer -->|"decode()"| RealObject
    RealObject --> LocalObjects
    
    ServerDataTransferer -->|"pickle_object()"| ObjReference
    LocalObjects -->|"unpickle_object()"| RealObject
```

**Object Reference Types:**
- `VALUE_REMOTE`: Object exists on server, referenced by client
- `VALUE_LOCAL`: Object exists on client, referenced by server

**Supported Data Types:**
- **Simple types**: `None`, `bool`, `int`, `float`, `str`, `bytes`
- **Container types**: `list`, `tuple`, `dict`, `set`, `OrderedDict`, `defaultdict`
- **Complex types**: `datetime`, `timedelta`
- **Proxied types**: Custom classes, functions, exceptions

**Sources:** [metaflow/plugins/env_escape/data_transferer.py:1-383](), [metaflow/plugins/env_escape/client.py:346-358](), [metaflow/plugins/env_escape/server.py:289-312]()

## Module Import Mechanism

The Environment Escape system integrates with Python's import system through PEP 302 meta path finders. When a configured module is imported, it creates trampoline files that set up the module importer infrastructure.

```mermaid
graph TD
    ImportStatement["import module_name"]
    
    TrampolineFile["module_name.py<br/>(Trampoline File)"]
    
    ModuleImporter["ModuleImporter"]
    LoadModule["load_module()"]
    
    ClientInit["Client.__init__()"]
    ServerProcess["Server Subprocess"]
    
    WrappedModule["_WrappedModule"]
    GetExports["get_exports()"]
    
    SysModules["sys.modules"]
    
    ImportStatement --> TrampolineFile
    TrampolineFile --> ModuleImporter
    ModuleImporter --> LoadModule
    LoadModule --> ClientInit
    ClientInit --> ServerProcess
    LoadModule --> GetExports
    GetExports --> WrappedModule
    WrappedModule --> SysModules
    
    classDef trampolineStyle fill:#e1f5fe
    classDef clientStyle fill:#f3e5f5
    classDef serverStyle fill:#e8f5e8
    
    class TrampolineFile trampolineStyle
    class ModuleImporter,LoadModule,WrappedModule clientStyle
    class ServerProcess serverStyle
```

**Trampoline Generation Process:**
1. `generate_trampolines()` scans configuration directories
2. Creates `.py` files for each emulated module
3. Files contain import logic that sets up `ModuleImporter`
4. `ModuleImporter` implements `find_module()` and `load_module()`

**Module Loading Process:**
1. Import triggers trampoline file execution
2. Trampoline checks if module exists locally
3. If not found locally, sets up `ModuleImporter` in `sys.meta_path`
4. `ModuleImporter` creates client connection and `_WrappedModule`
5. `_WrappedModule` provides attribute access to remote exports

**Sources:** [metaflow/plugins/env_escape/__init__.py:76-198](), [metaflow/plugins/env_escape/client_modules.py:119-243](), [metaflow/plugins/env_escape/client_modules.py:17-117]()

## Configuration and Setup

Environment Escape configurations are stored in directory structures under `configurations/emulate_<module_names>`. Each configuration defines what modules, classes, functions, and values to export from the target environment.

**Configuration Structure:**
```
configurations/
└── emulate_<module1>__<module2>/
    ├── server_mappings.py    # Defines exports
    └── overrides.py          # Optional behavioral overrides
```

**Environment Variables:**
- `METAFLOW_ENV_ESCAPE_PY`: Python executable for target environment
- `METAFLOW_ENV_ESCAPE_PATHS`: PYTHONPATH for target environment  
- `METAFLOW_ENV_ESCAPE_PICKLE_VERSION`: Maximum pickle protocol version
- `METAFLOW_ENV_ESCAPE_DISABLED`: Disable environment escape functionality

**Server Mappings Configuration:**
```python
# server_mappings.py structure
EXPORTED_CLASSES = {
    "module_name": {"ClassName": ClassObject}
}
EXPORTED_FUNCTIONS = {
    "module_name": {"function_name": function_object}
}
EXPORTED_VALUES = {
    "module_name": {"value_name": value_object}  
}
EXPORTED_EXCEPTIONS = {
    "module_name": {"ExceptionName": ExceptionClass}
}
PROXIED_CLASSES = [ClassType1, ClassType2]  # Classes to proxy
```

**Sources:** [metaflow/plugins/env_escape/__init__.py:55-74](), [metaflow/plugins/env_escape/server.py:64-85](), [metaflow/plugins/env_escape/client.py:112-162]()

## Override System

The override system allows customization of how methods, attributes, and exceptions behave when accessed through the Environment Escape mechanism. This enables fine-tuning of the proxying behavior for specific use cases.

**Override Types:**

| Override Class | Purpose | Usage |
|----------------|---------|-------|
| `LocalOverride` | Override method behavior on client | Custom method implementations |
| `LocalAttrOverride` | Override attribute access on client | Custom getattr/setattr behavior |
| `LocalExceptionDeserializer` | Custom exception deserialization | Extract additional exception data |
| `RemoteOverride` | Override method behavior on server | Server-side customization |
| `RemoteAttrOverride` | Override attribute access on server | Server-side attribute handling |
| `RemoteExceptionSerializer` | Custom exception serialization | Add extra data to exceptions |

**Example Override Configuration:**
```python
# overrides.py
from metaflow.plugins.env_escape.override_decorators import LocalOverride

def custom_method_handler(target, original_method, *args, **kwargs):
    # Custom logic here
    result = original_method(*args, **kwargs)
    return result + 8  # Modify result

# Apply override to specific class method
override = LocalOverride("ClassName", "method_name", custom_method_handler)
```

**Override Resolution:**
1. Client checks for local overrides before making remote calls
2. Server checks for remote overrides when executing operations
3. Exception serializers/deserializers add custom data to exception transfers
4. Attribute overrides handle property access patterns

**Sources:** [metaflow/plugins/env_escape/override_decorators.py:1-100](), [metaflow/plugins/env_escape/client.py:212-255](), [metaflow/plugins/env_escape/server.py:132-174]()

---

# Page: UV Environment

# UV Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/plugins/uv/__init__.py](metaflow/plugins/uv/__init__.py)
- [metaflow/plugins/uv/bootstrap.py](metaflow/plugins/uv/bootstrap.py)
- [metaflow/plugins/uv/uv_environment.py](metaflow/plugins/uv/uv_environment.py)

</details>



## Purpose and Scope

This page documents the UV-based environment management system in Metaflow. It covers the `UVEnvironment` class, its integration with the Metaflow environment plugin architecture, the remote bootstrap process, and how `uv.lock` / `pyproject.toml` project files are packaged and replayed on remote compute.

UV is a fast Python package installer and project manager. The UV environment is an alternative to the Conda/PyPI environment system — for that system, see [Conda and PyPI Environments](#5.1). For background on the general environment management architecture and plugin system, see [Environment Management](#5) and [Plugin Architecture](#7.1).

---

## Overview

The UV environment system allows Metaflow tasks to run inside a [uv](https://github.com/astral-sh/uv)-managed virtual environment. The user provides a `pyproject.toml` and `uv.lock` file alongside their flow. Metaflow packages these files into the code bundle, ships them to the remote compute node, and bootstraps a uv project environment before the task step runs.

**Bootstrap flow (high level):**

```mermaid
sequenceDiagram
    participant "Local Machine" as Local
    participant "Remote Compute" as Remote

    Local->>Local: "UVEnvironment.add_to_package() bundles uv.lock + pyproject.toml"
    Local->>Remote: "Code package shipped"
    Remote->>Remote: "bootstrap_commands() shell commands run"
    Remote->>Remote: "install_uv(): download uv binary if absent"
    Remote->>Remote: "sync_uv_project(): uv sync --frozen --no-dev"
    Remote->>Remote: "uv pip install <metaflow required deps>"
    Remote->>Remote: "Task step runs under: uv run --no-sync python"
```

Sources: [metaflow/plugins/uv/uv_environment.py:59-72](), [metaflow/plugins/uv/bootstrap.py:97-128]()

---

## UVEnvironment Class

**File:** `metaflow/plugins/uv/uv_environment.py`

`UVEnvironment` extends `MetaflowEnvironment` and is registered as an environment plugin with `TYPE = "uv"`.

| Method | Signature | Role |
|---|---|---|
| `validate_environment` | `(logger, datastore_type)` | Stores `datastore_type` and `logger` for later use |
| `init_environment` | `(echo, only_steps=None)` | Emits a log message; no actual local setup needed |
| `executable` | `(step_name, default=None)` | Returns `"uv run --no-sync python"` as the Python interpreter |
| `add_to_package` | `()` | Walks up the directory tree to find `uv.lock` and `pyproject.toml`, returns them for bundling |
| `pylint_config` | `()` | Appends `--disable=F0401` to suppress import errors |
| `bootstrap_commands` | `(step_name, datastore_type)` | Returns an ordered list of shell commands for remote setup |

### Package Discovery

`add_to_package` [metaflow/plugins/uv/uv_environment.py:29-51]() searches upward from the current working directory for `pyproject.toml` and `uv.lock`. If either file is not found before the filesystem root, it raises `UVException`. Both files are registered with `ContentType.OTHER_CONTENT` so the packaging system includes them in the code bundle.

### Remote Executable

`executable` returns `"uv run --no-sync python"` [metaflow/plugins/uv/uv_environment.py:26-27](). The `--no-sync` flag tells uv not to re-sync the project when spawning Python — syncing is already done during bootstrap.

---

## Bootstrap Process

**File:** `metaflow/plugins/uv/bootstrap.py`

The bootstrap script is invoked as a module (`python -m metaflow.plugins.uv.bootstrap <datastore_type>`) inside the `bootstrap_commands` shell sequence. It is designed to run entirely under `__main__` guard.

### Bootstrap Command Sequence

`bootstrap_commands` [metaflow/plugins/uv/uv_environment.py:59-72]() emits these shell statements in order:

```
echo 'Bootstrapping uv project...'
flush_mflogs
DISABLE_TRACING=True python -m metaflow.plugins.uv.bootstrap "<datastore_type>"
echo 'uv project bootstrapped.'
flush_mflogs
export PATH=$PATH:$(pwd)/uv_install
```

`DISABLE_TRACING=True` is set because the bootstrap process uses the internal S3 client. If tracing were enabled, it would attempt to import tracing dependencies that are not yet available in the pre-bootstrap environment.

The `PATH` export at the end ensures the uv binary installed into `./uv_install/` remains accessible for all subsequent commands, including `uv run --no-sync python`.

### install_uv

[metaflow/plugins/uv/bootstrap.py:34-75]()

| Step | Detail |
|---|---|
| Check PATH | Calls `which("uv")`; skips installation if uv already exists |
| Create directory | `./uv_install/` in the current working directory |
| Download | Fetches `UV_URL` — a pinned tarball from the astral-sh GitHub releases |
| Extract | Extracts only the `uv` binary from the tarball using a filter |
| Retry logic | Up to 3 attempts with exponential backoff on `URLError` / `IOError` |
| PATH update | Appends `uv_install_path` to `os.environ["PATH"]` |

The current pinned release is `0.6.11` for `x86_64-unknown-linux-gnu` [metaflow/plugins/uv/bootstrap.py:15]().

### sync_uv_project

[metaflow/plugins/uv/bootstrap.py:97-116]()

1. **Relocate project files** — moves `uv.lock` and `pyproject.toml` from the code package extraction path (via `MetaflowCodeContent.get_filename`) to the current working directory, so uv can find them.
2. **Collect Metaflow required dependencies** — calls `get_dependencies(datastore_type)`, which calls `get_pinned_conda_libs(None, datastore_type)` and returns only the dependency names (not pinned versions).
3. **Collect packages to skip** — calls `skip_metaflow_dependencies()`, which builds a list of `metaflow` plus any extension package names read from the `INFO` file via `read_info_file()`. These are excluded from `uv sync` because they are already present in the base environment.
4. **Run sync** — executes:

```
uv sync --frozen --no-dev --no-install-package metaflow [--no-install-package <ext>...]
uv pip install <metaflow required deps> --strict
```

The `--frozen` flag ensures the lockfile is respected exactly. The `--no-dev` flag excludes development dependencies.

---

## Component Diagram

**UV Environment components and their relationships:**

```mermaid
graph TD
    subgraph "Local Side"
        UVEnv["UVEnvironment\n(uv_environment.py)"]
        addPkg["add_to_package()"]
        bootstrapCmds["bootstrap_commands()"]
        executable["executable()"]
    end

    subgraph "Code Package"
        uvlock["uv.lock\n(ContentType.OTHER_CONTENT)"]
        pyproject["pyproject.toml\n(ContentType.OTHER_CONTENT)"]
    end

    subgraph "Remote Bootstrap"
        bootstrapScript["bootstrap.py\n(__main__)"]
        installUV["install_uv()"]
        syncProject["sync_uv_project()"]
        uvBinary["uv binary\n(./uv_install/uv)"]
        uvEnv["uv virtual environment\n(.venv)"]
    end

    subgraph "Remote Execution"
        uvRun["uv run --no-sync python"]
        taskStep["MetaflowTask step"]
    end

    UVEnv --> addPkg
    UVEnv --> bootstrapCmds
    UVEnv --> executable
    addPkg --> uvlock
    addPkg --> pyproject
    uvlock --> bootstrapScript
    pyproject --> bootstrapScript
    bootstrapScript --> installUV
    bootstrapScript --> syncProject
    installUV --> uvBinary
    syncProject --> uvBinary
    syncProject --> uvEnv
    uvBinary --> uvRun
    uvEnv --> uvRun
    executable --> uvRun
    uvRun --> taskStep
```

Sources: [metaflow/plugins/uv/uv_environment.py:1-73](), [metaflow/plugins/uv/bootstrap.py:1-128]()

---

## Dependency Handling

The bootstrap distinguishes between two groups of dependencies:

| Group | Source | Treatment |
|---|---|---|
| **User dependencies** | `uv.lock` / `pyproject.toml` | Installed via `uv sync --frozen --no-dev` |
| **Metaflow required deps** | `get_pinned_conda_libs(None, datastore_type)` | Installed via `uv pip install --strict`; only names, not pinned versions |
| **Metaflow + extensions** | `read_info_file()` → `ext_info` | Excluded from `uv sync` via `--no-install-package` |

The exclusion of metaflow and its extensions avoids reinstalling packages already bundled in the execution environment. The Metaflow-required dependencies (e.g., boto3 for S3 access) are added separately to ensure the task has access to them within the uv virtual environment.

Sources: [metaflow/plugins/uv/bootstrap.py:77-116]()

---

## Error Handling

| Failure point | Behavior |
|---|---|
| `uv.lock` or `pyproject.toml` not found locally | `UVException` raised by `add_to_package()` |
| UV download fails after 3 retries | `Exception` raised with message, `sys.exit(1)` |
| `uv.lock` or `pyproject.toml` missing from code package | `RuntimeError` raised by `sync_uv_project()` |
| Any shell command in `run_cmd` returns non-zero | Prints stdout/stderr, calls `sys.exit(1)` |
| `read_info_file()` fails | Warning printed; metaflow-related packages may get reinstalled |

Sources: [metaflow/plugins/uv/bootstrap.py:18-32](), [metaflow/plugins/uv/bootstrap.py:59-72](), [metaflow/plugins/uv/bootstrap.py:84-95](), [metaflow/plugins/uv/uv_environment.py:29-51]()

---

## Plugin Registration

`UVEnvironment` is an environment plugin. It is discovered by the plugin system using the `ENVIRONMENTS_DESC` mechanism described in [Plugin Architecture](#7.1). The `TYPE = "uv"` class attribute is used as the plugin identifier. Users activate it by passing `--environment=uv` to the Metaflow CLI or by setting the corresponding configuration value.

---

## Limitations and Known Constraints

- The uv binary download URL is pinned to a specific version (`0.6.11`) and targets `x86_64-unknown-linux-gnu` only. Support for other platforms or architecture selection is noted as a `TODO` in [metaflow/plugins/uv/bootstrap.py:14]().
- The bootstrap requires internet access on the remote compute node to download the uv binary, unless uv is already available in the environment's `PATH`.
- `DISABLE_TRACING=True` must be set during bootstrap because tracing dependencies are not yet available at that stage [metaflow/plugins/uv/uv_environment.py:66-67]().

---

# Page: Storage and Metadata

# Storage and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/client/core.py](metaflow/client/core.py)
- [metaflow/datastore/content_addressed_store.py](metaflow/datastore/content_addressed_store.py)
- [metaflow/datastore/datastore_set.py](metaflow/datastore/datastore_set.py)
- [metaflow/datastore/datastore_storage.py](metaflow/datastore/datastore_storage.py)
- [metaflow/datastore/flow_datastore.py](metaflow/datastore/flow_datastore.py)
- [metaflow/datastore/task_datastore.py](metaflow/datastore/task_datastore.py)
- [metaflow/metadata_provider/metadata.py](metaflow/metadata_provider/metadata.py)
- [metaflow/metaflow_environment.py](metaflow/metaflow_environment.py)
- [metaflow/metaflow_git.py](metaflow/metaflow_git.py)
- [metaflow/plugins/logs_cli.py](metaflow/plugins/logs_cli.py)
- [metaflow/plugins/metadata_providers/local.py](metaflow/plugins/metadata_providers/local.py)
- [metaflow/plugins/metadata_providers/service.py](metaflow/plugins/metadata_providers/service.py)
- [test/core/tests/runtime_dag.py](test/core/tests/runtime_dag.py)

</details>



This page provides an overview of Metaflow's data persistence systems: how artifacts are stored and retrieved, how run/task metadata is tracked, and how these systems are layered. It covers the datastore, content-addressed store, metadata provider abstraction, and the client-facing data access model.

For detailed documentation of sub-systems:
- Datastore internals (TaskDataStore, FlowDataStore, ContentAddressedStore): see [Datastore System](#6.1)
- S3/cloud storage and credential management: see [S3 Data Tools](#6.2)
- Metadata provider implementations: see [Metadata Providers](#6.3)
- Card visualization system: see [Card System](#6.4)

---

## Responsibilities

| Responsibility | Owner |
|---|---|
| Persisting Python artifacts (pickled objects) | `TaskDataStore` / `ContentAddressedStore` |
| Tracking run, step, task, and artifact records | `MetadataProvider` |
| Abstracting storage backend (local, S3, Azure, GCS) | `DataStoreStorage` |
| Client-side access to stored artifacts and metadata | `MetaflowObject` / `FileCache` |
| Visualizing task results and flow DAGs | Card system |

---

## Layered Architecture

**Datastore architecture diagram:**

```mermaid
graph TD
    FlowSpec["FlowSpec\n(user flow)"]
    MetaflowTask["MetaflowTask\n(task_datastore.py)"]
    FDS["FlowDataStore\n(flow_datastore.py)"]
    TDS["TaskDataStore\n(task_datastore.py)"]
    CAS["ContentAddressedStore\n(content_addressed_store.py)"]
    DSS["DataStoreStorage\n(datastore_storage.py)"]
    LocalStorage["LocalStorage\n(plugins/datastores/local_storage.py)"]
    S3Storage["S3Storage\n(plugins/datastores/s3_storage.py)"]
    MetaProvider["MetadataProvider\n(metadata_provider/metadata.py)"]
    LocalMeta["LocalMetadataProvider\n(plugins/metadata_providers/local.py)"]
    ServiceMeta["ServiceMetadataProvider\n(plugins/metadata_providers/service.py)"]
    ClientAPI["Client API\n(client/core.py)"]
    FileCache["FileCache\n(client/filecache.py)"]

    FlowSpec --> MetaflowTask
    MetaflowTask --> FDS
    FDS --> TDS
    FDS --> CAS
    TDS --> CAS
    CAS --> DSS
    DSS --> LocalStorage
    DSS --> S3Storage
    TDS --> MetaProvider
    MetaProvider --> LocalMeta
    MetaProvider --> ServiceMeta
    ClientAPI --> MetaProvider
    ClientAPI --> FileCache
    FileCache --> DSS
```

Sources: [metaflow/datastore/flow_datastore.py:1-80](), [metaflow/datastore/task_datastore.py:58-130](), [metaflow/datastore/content_addressed_store.py:11-40](), [metaflow/datastore/datastore_storage.py:26-45]()

---

## Datastore System

### FlowDataStore

`FlowDataStore` ([metaflow/datastore/flow_datastore.py:13-76]()) is the top-level object that ties together the storage backend, content-addressed store, and metadata provider for a given flow. It:

- Accepts a `storage_impl` (a `DataStoreStorage` subclass) and `ds_root` path.
- Creates a `ContentAddressedStore` at `<flow_name>/data/` within the root.
- Acts as a factory for `TaskDataStore` instances via `get_task_datastore` and `get_task_datastores`.

### TaskDataStore

`TaskDataStore` ([metaflow/datastore/task_datastore.py:58-250]()) is scoped to a single task attempt. It operates in one of three modes:

| Mode | Purpose |
|---|---|
| `"r"` | Read artifacts and metadata from a completed attempt |
| `"w"` | Write artifacts, metadata, and mark done |
| `"d"` | Destructive access (e.g., scrubbing logs) |

**File markers in the task path:**

| Constant | File name | Meaning |
|---|---|---|
| `METADATA_ATTEMPT_SUFFIX` | `<attempt>.attempt.json` | Attempt has started |
| `METADATA_DONE_SUFFIX` | `<attempt>.DONE.lock` | Attempt has completed |
| `METADATA_DATA_SUFFIX` | `<attempt>.data.json` | Artifact index (SHA keys + type info) |

When a task finishes, `TaskDataStore.done()` ([metaflow/datastore/task_datastore.py:658-710]()) writes `data.json` containing the artifact index and `DONE.lock`, then calls `MetadataProvider.register_metadata` and `register_data_artifacts`.

### ContentAddressedStore

`ContentAddressedStore` ([metaflow/datastore/content_addressed_store.py:11-40]()) stores blobs by their SHA1 hash. Key behaviors:

- **Deduplication**: if the hash of a blob already exists in the store, the upload is skipped.
- **Compression**: blobs are gzip-compressed using `_pack_v1` before storage; decompressed on load with `_unpack_v1`.
- **Raw mode**: callers can pass `raw=True` to `save_blobs` to store bytes directly (used for code packages).
- **Cache**: an optional `BlobCache` can be attached via `set_blob_cache` to avoid repeated loads.

Blob path format: `<prefix>/<sha[:2]>/<sha>` (two-character prefix for directory sharding).

### DataStoreStorage Interface

`DataStoreStorage` ([metaflow/datastore/datastore_storage.py:26-274]()) defines the abstract interface that all backends implement:

| Method | Description |
|---|---|
| `save_bytes(path_and_bytes_iter)` | Write objects to backing store |
| `load_bytes(keys)` | Fetch objects; returns a `CloseAfterUse` context |
| `list_content(paths)` | List directory-level contents |
| `is_file(paths)` | Check existence of objects |
| `size_file(path)` | Return byte size of an object |
| `info_file(path)` | Return existence and metadata dict |

**Artifact write/read flow:**

```mermaid
sequenceDiagram
    participant "MetaflowTask" as T
    participant "TaskDataStore" as TDS
    participant "ContentAddressedStore" as CAS
    participant "DataStoreStorage" as DSS

    T->>TDS: "save_artifacts(artifacts_iter)"
    TDS->>TDS: "pickle.dumps(obj) -> blob"
    TDS->>CAS: "save_blobs(blob_iter)"
    CAS->>CAS: "sha1(blob) -> key"
    CAS->>DSS: "save_bytes(path, gzip(blob))"
    TDS->>TDS: "_objects[name] = sha_key"
    T->>TDS: "done()"
    TDS->>DSS: "save data.json + DONE.lock"

    T->>TDS: "load_artifacts(names)"
    TDS->>CAS: "load_blobs(sha_keys)"
    CAS->>DSS: "load_bytes(paths)"
    CAS->>CAS: "gunzip -> blob"
    CAS-->>TDS: "(key, blob)"
    TDS->>TDS: "pickle.loads(blob)"
    TDS-->>T: "(name, object)"
```

Sources: [metaflow/datastore/task_datastore.py:327-442](), [metaflow/datastore/content_addressed_store.py:41-219]()

### TaskDataStoreSet

`TaskDataStoreSet` ([metaflow/datastore/datastore_set.py:15-63]()) supports prefetching artifacts for many tasks at once:

- Calls `flow_datastore.get_task_datastores` for a given run/steps combination.
- Optionally prefetches named artifacts into a shared `ImmutableBlobCache`, so common artifacts (e.g., parameters) are loaded only once.
- Provides `get_with_pathspec` and `get_with_pathspec_index` for fast lookup.

---

## Metadata System

The metadata system is orthogonal to the datastore: it tracks which objects (flows, runs, steps, tasks, artifacts) exist and associates them with tags, timestamps, and system info. It does **not** store the artifact blobs themselves.

### MetadataProvider Abstract Base

`MetadataProvider` ([metaflow/metadata_provider/metadata.py:78-740]()) defines the interface:

| Method | Description |
|---|---|
| `new_run_id(tags, sys_tags)` | Allocate and register a new run ID |
| `register_run_id(run_id, ...)` | Register an externally-assigned run ID |
| `new_task_id(run_id, step_name, ...)` | Allocate and register a new task ID |
| `register_task_id(...)` | Register an externally-assigned task ID |
| `register_data_artifacts(run_id, ..., artifacts)` | Record artifact SHA/location records |
| `register_metadata(run_id, ..., metadata)` | Record arbitrary key-value metadata for a task |
| `get_object(obj_type, sub_type, filters, attempt, *args)` | Query the metadata hierarchy |
| `mutate_user_tags_for_run(flow_id, run_id, ...)` | Add/remove user tags on a run |
| `start_task_heartbeat / start_run_heartbeat` | Initiate periodic heartbeat signals |

`DataArtifact` and `MetaDatum` are namedtuples defined at [metaflow/metadata_provider/metadata.py:13-15]() used to pass structured data to `register_*` methods.

`ObjectOrder` ([metaflow/metadata_provider/metadata.py:51-75]()) establishes the hierarchy used by `get_object`:

```
root → flow → run → step → task → artifact → metadata
```

### LocalMetadataProvider

`LocalMetadataProvider` ([metaflow/plugins/metadata_providers/local.py:19-631]()) persists metadata as JSON files under `.metaflow/` in the local filesystem.

- **Object records**: `_self.json` in each object's metadata directory.
- **Artifact records**: `<attempt>_artifact_<name>.json` files.
- **System metadata**: `sysmeta_<field>_<ts>.json` files.
- **Run IDs**: timestamp-based microsecond integers.
- **Tag mutation**: optimistic concurrency with up to 5 retries using `_persist_tags_for_run`.

### ServiceMetadataProvider

`ServiceMetadataProvider` ([metaflow/plugins/metadata_providers/service.py:36-580]()) sends all registration calls to a remote HTTP service at `METAFLOW_SERVICE_URL`.

- Uses a shared `requests.Session` with connection pooling (20 connections).
- `register_data_artifacts` and `register_metadata` issue POST requests to REST endpoints.
- Supports heartbeating via a sidecar process (`Sidecar("heartbeat")`).
- Implements optimistic retry with exponential backoff for tag mutations (up to 10 tries).
- Checks service version before using features like attempt-specific queries (`_supports_attempt_gets`) and tag mutation (`_supports_tag_mutation`).

**Metadata provider comparison:**

| Feature | LocalMetadataProvider | ServiceMetadataProvider |
|---|---|---|
| Storage | Local filesystem JSON files | Remote HTTP service |
| Run ID generation | Microsecond timestamp | Server-assigned integer |
| Heartbeats | No-op | Sidecar process |
| Tag mutation | Optimistic file-system CAS | HTTP PATCH with retry |
| Attempt-specific queries | Glob-based | Requires service ≥ 2.0.6 |

Sources: [metaflow/plugins/metadata_providers/local.py:19-130](), [metaflow/plugins/metadata_providers/service.py:36-200]()

---

## Metadata Registration Flow

**Metadata provider interaction at task completion:**

```mermaid
sequenceDiagram
    participant "MetaflowTask" as T
    participant "TaskDataStore.done()" as TDS
    participant "MetadataProvider" as MP
    participant "LocalMetadataProvider\nor ServiceMetadataProvider" as IMPL

    T->>TDS: "done()"
    TDS->>TDS: "write data.json + DONE.lock"
    TDS->>MP: "register_metadata([MetaDatum(attempt-done,...)])"
    MP->>IMPL: "_metadata_to_json -> POST or write sysmeta_*.json"
    TDS->>MP: "register_data_artifacts([DataArtifact(name, sha, ...)])"
    MP->>IMPL: "_artifacts_to_json -> POST or write <attempt>_artifact_*.json"
```

Sources: [metaflow/datastore/task_datastore.py:658-710](), [metaflow/metadata_provider/metadata.py:237-280]()

---

## Client-Side Data Access

The client API in `metaflow/client/core.py` provides a read-only view of stored data through the `MetaflowObject` hierarchy.

**Object hierarchy:**

```mermaid
graph TD
    Metaflow["Metaflow\n(root namespace)"]
    Flow["Flow\n_NAME='flow'"]
    Run["Run\n_NAME='run'"]
    Step["Step\n_NAME='step'"]
    Task["Task\n_NAME='task'"]
    DA["DataArtifact\n_NAME='artifact'"]
    Code["MetaflowCode\n(code package)"]
    Data["MetaflowData\n(artifact container)"]

    Metaflow --> Flow
    Flow --> Run
    Run --> Step
    Step --> Task
    Task --> DA
    Task --> Code
    Task --> Data
```

Each `MetaflowObject` holds a reference to a `MetadataProvider` instance (via `self._metaflow.metadata`) and resolves children by calling `metadata.get_object(obj_type, sub_type, ...)`.

**`DataArtifact.data`** ([metaflow/client/core.py:994-1036]()) resolves the artifact bytes by:
1. Reading the `location` and `sha` from the metadata record.
2. Calling `FileCache.get_artifact` (or `get_artifact_by_location` for legacy paths).
3. The `FileCache` routes through the appropriate `DataStoreStorage` to fetch raw bytes.
4. Bytes are deserialized with `pickle.loads`.

**`MetaflowCode`** ([metaflow/client/core.py:801-970]()) loads the code package tarball stored at a content-addressed path. It uses `FileCache.get_data` to retrieve the blob and exposes `.flowspec`, `.info`, `.tarball`, and `.extract()`.

### Namespace and Metadata Switching

The module-level functions in `client/core.py` manage global state:

| Function | Effect |
|---|---|
| `namespace(ns)` | Filter all client objects to those tagged with `ns` |
| `get_namespace()` | Return current namespace |
| `default_namespace()` | Reset to `resolve_identity()` (username) |
| `metadata(ms)` | Switch active `MetadataProvider` (e.g., `"local@/path"`, `"service@https://..."`) |
| `get_metadata()` | Return current provider description string |
| `default_metadata()` | Reset to the provider configured in `DEFAULT_METADATA` |

Sources: [metaflow/client/core.py:64-207](), [metaflow/client/core.py:973-1036]()

---

## Data Persistence Lifecycle

**Complete artifact persistence and retrieval lifecycle:**

```mermaid
flowchart LR
    subgraph "Write Path (task execution)"
        W1["FlowDataStore.get_task_datastore(mode='w')"]
        W2["TaskDataStore.init_task()\nwrites attempt.json"]
        W3["TaskDataStore.save_artifacts()\nCAS.save_blobs()"]
        W4["TaskDataStore.done()\nwrites data.json + DONE.lock\ncalls MetadataProvider"]
    end

    subgraph "Read Path (client API)"
        R1["MetadataProvider.get_object('artifact','self',...)"]
        R2["DataArtifact.data\nFileCache.get_artifact()"]
        R3["ContentAddressedStore.load_blobs()"]
        R4["pickle.loads(blob)"]
    end

    W1 --> W2 --> W3 --> W4
    R1 --> R2 --> R3 --> R4
```

Sources: [metaflow/datastore/task_datastore.py:251-710](), [metaflow/client/core.py:994-1036]()

---

## Configuration

Key configuration variables that affect storage and metadata behavior (from `metaflow/metaflow_config.py`):

| Config Variable | Purpose |
|---|---|
| `DEFAULT_METADATA` | Which metadata provider to use by default |
| `DATASTORE_LOCAL_DIR` | Local metadata directory name (`.metaflow`) |
| `SERVICE_URL` | Base URL for `ServiceMetadataProvider` |
| `SERVICE_HEADERS` | HTTP headers for metadata service requests |
| `SERVICE_RETRY_COUNT` | Number of HTTP retries |
| `MAX_ATTEMPTS` | Maximum task retry attempts tracked in datastore |

---

## Sub-System Pages

| Topic | Page |
|---|---|
| TaskDataStore, FlowDataStore, CAS, DataStoreStorage, S3Storage, LocalStorage | [Datastore System](#6.1) |
| S3 client, S3Object, parallel s3op, AWS credentials | [S3 Data Tools](#6.2) |
| MetadataProvider, LocalMetadataProvider, ServiceMetadataProvider | [Metadata Providers](#6.3) |
| Card system, MetaflowCard, CardDatastore, Svelte UI | [Card System](#6.4) |

---

# Page: Datastore System

# Datastore System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/datastore/content_addressed_store.py](metaflow/datastore/content_addressed_store.py)
- [metaflow/datastore/datastore_set.py](metaflow/datastore/datastore_set.py)
- [metaflow/datastore/datastore_storage.py](metaflow/datastore/datastore_storage.py)
- [metaflow/datastore/flow_datastore.py](metaflow/datastore/flow_datastore.py)
- [metaflow/datastore/task_datastore.py](metaflow/datastore/task_datastore.py)
- [metaflow/plugins/logs_cli.py](metaflow/plugins/logs_cli.py)

</details>



The Datastore System provides high-performance data storage and retrieval capabilities for Metaflow workflows. It primarily implements S3-based storage through a comprehensive client library that handles uploading, downloading, and managing artifacts at scale. The system includes parallel operations, retry logic, error handling, and support for multiple storage backends.

For metadata management and querying capabilities, see [Metadata Providers](#6.2). For visual data presentation features, see [Card System](#6.3).

## Architecture Overview

The datastore system is built around a layered architecture that separates high-level user operations from low-level storage implementation details.

```mermaid
graph TB
    subgraph "User API Layer"
        S3["S3 Client"]
        S3Object["S3Object"]
        S3GetObject["S3GetObject"]
        S3PutObject["S3PutObject"]
    end
    
    subgraph "Operation Layer"
        get_many["get_many()"]
        put_many["put_many()"]
        list_paths["list_paths()"]
        info_many["info_many()"]
    end
    
    subgraph "Worker Layer"
        s3op["s3op module"]
        worker["worker()"]
        start_workers["start_workers()"]
        parallel_map["parallel_map()"]
    end
    
    subgraph "AWS Layer"
        aws_client["aws_client module"]
        Boto3ClientProvider["Boto3ClientProvider"]
        get_s3_client["get_s3_client()"]
    end
    
    subgraph "Storage Backends"
        S3Backend["AWS S3"]
        MinIO["MinIO"]
        LocalStore["Local Storage"]
    end
    
    S3 --> get_many
    S3 --> put_many
    S3 --> list_paths
    S3 --> info_many
    
    get_many --> s3op
    put_many --> s3op
    list_paths --> s3op
    info_many --> s3op
    
    s3op --> worker
    s3op --> start_workers
    s3op --> parallel_map
    
    worker --> aws_client
    aws_client --> Boto3ClientProvider
    Boto3ClientProvider --> get_s3_client
    
    get_s3_client --> S3Backend
    get_s3_client --> MinIO
    S3 --> LocalStore
    
    S3Object --> S3
    S3GetObject --> get_many
    S3PutObject --> put_many
```

**Sources:** [metaflow/plugins/datatools/s3/s3.py:1-1200](), [metaflow/plugins/datatools/s3/s3op.py:1-900](), [metaflow/plugins/aws/aws_client.py:1-117]()

## S3 Client Configuration and Initialization

The `S3` class serves as the primary interface for datastore operations. It supports multiple initialization modes and configuration options for different deployment scenarios.

```mermaid
graph LR
    subgraph "Initialization Modes"
        RunMode["S3(run=self)"]
        S3RootMode["S3(s3root='s3://bucket/path')"]
        FullURLMode["S3() with full URLs"]
        ConfigMode["S3(bucket, prefix, tmproot)"]
    end
    
    subgraph "Configuration Sources"
        DATATOOLS_S3ROOT["DATATOOLS_S3ROOT"]
        S3_SERVER_SIDE_ENCRYPTION["S3_SERVER_SIDE_ENCRYPTION"]
        S3_WORKER_COUNT["S3_WORKER_COUNT"]
        TEMPDIR["TEMPDIR"]
    end
    
    subgraph "S3Client Management"
        S3Client["S3Client"]
        get_s3_client["get_s3_client()"]
        reset_client["reset_client()"]
    end
    
    RunMode --> DATATOOLS_S3ROOT
    S3RootMode --> S3Client
    FullURLMode --> S3Client
    ConfigMode --> DATATOOLS_S3ROOT
    
    DATATOOLS_S3ROOT --> S3Client
    S3_SERVER_SIDE_ENCRYPTION --> S3Client
    S3_WORKER_COUNT --> get_s3_client
    TEMPDIR --> S3Client
    
    S3Client --> get_s3_client
    S3Client --> reset_client
```

The `S3` class constructor accepts several configuration parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `tmproot` | str | Local temporary directory for downloads |
| `bucket` | str | Override bucket from `DATATOOLS_S3ROOT` |
| `prefix` | str | Override path prefix |
| `run` | FlowSpec/Run | Use current or past run for path derivation |
| `s3root` | str | Explicit S3 prefix |
| `encryption` | str | Server-side encryption type |

**Sources:** [metaflow/plugins/datatools/s3/s3.py:520-583](), [metaflow/plugins/datatools/s3/s3.py:430-456]()

## S3Object Data Representation

The `S3Object` class encapsulates both metadata and content for S3 objects, providing a unified interface for accessing remote and local data.

```mermaid
graph TB
    subgraph "S3Object Properties"
        url["url: str"]
        key["key: str"]
        prefix["prefix: str"]
        path["path: Optional[str]"]
        size["size: Optional[int]"]
        exists["exists: bool"]
        downloaded["downloaded: bool"]
    end
    
    subgraph "Content Access"
        blob["blob: Optional[bytes]"]
        text["text: Optional[str]"]
        has_info["has_info: bool"]
    end
    
    subgraph "Metadata"
        content_type["content_type: Optional[str]"]
        metadata["metadata: Optional[Dict]"]
        encryption["encryption: Optional[str]"]
        range_info["range_info: Optional[RangeInfo]"]
        last_modified["last_modified: Optional[int]"]
    end
    
    subgraph "Range Support"
        RangeInfo["RangeInfo"]
        total_size["total_size: int"]
        request_offset["request_offset: int"]
        request_length["request_length: int"]
    end
    
    path --> blob
    blob --> text
    size --> exists
    path --> downloaded
    
    content_type --> has_info
    metadata --> has_info
    encryption --> has_info
    range_info --> has_info
    
    RangeInfo --> total_size
    RangeInfo --> request_offset
    RangeInfo --> request_length
    range_info --> RangeInfo
```

**Sources:** [metaflow/plugins/datatools/s3/s3.py:145-428](), [metaflow/plugins/datatools/s3/s3.py:88-112]()

## High-Level Data Operations

The S3 client provides both single-item and batch operations for different use cases. Batch operations leverage parallel processing for improved performance.

### Single Operations

| Method | Purpose | Returns |
|--------|---------|---------|
| `get(key)` | Download single object | `S3Object` |
| `put(key, value)` | Upload single object | `S3Object` |
| `info(key)` | Get metadata only | `S3Object` |
| `list_paths(keys)` | List directory contents | `List[S3Object]` |

### Batch Operations

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_many(keys)` | Download multiple objects | `List[S3Object]` |
| `put_many(objects)` | Upload multiple objects | `List[S3Object]` |
| `info_many(keys)` | Get metadata for multiple objects | `List[S3Object]` |
| `get_recursive(prefixes)` | Download all objects under prefixes | `List[S3Object]` |

**Sources:** [metaflow/plugins/datatools/s3/s3.py:871-1051](), [metaflow/plugins/datatools/s3/s3.py:1053-1127]()

## Worker-Based Parallel Operations

The `s3op` module implements a multiprocessing worker pool system for high-throughput operations. This system handles the complexity of parallel S3 operations while maintaining order and error handling.

```mermaid
graph TB
    subgraph "s3op Process Architecture"
        main_process["Main Process"]
        queue["Queue"]
        result_files["Result Files"]
    end
    
    subgraph "Worker Processes"
        worker1["worker()")
        worker2["worker()"]
        workerN["worker()"]
    end
    
    subgraph "Operation Types"
        download_mode["download mode"]
        upload_mode["upload mode"]
        info_mode["info mode"]
        list_mode["list mode"]
    end
    
    subgraph "Error Handling"
        ERROR_TRANSIENT["ERROR_TRANSIENT"]
        ERROR_URL_NOT_FOUND["ERROR_URL_NOT_FOUND"]
        ERROR_URL_ACCESS_DENIED["ERROR_URL_ACCESS_DENIED"]
        ERROR_OUT_OF_DISK_SPACE["ERROR_OUT_OF_DISK_SPACE"]
    end
    
    main_process --> queue
    queue --> worker1
    queue --> worker2
    queue --> workerN
    
    worker1 --> result_files
    worker2 --> result_files
    workerN --> result_files
    
    worker1 --> download_mode
    worker1 --> upload_mode
    worker1 --> info_mode
    worker1 --> list_mode
    
    worker1 --> ERROR_TRANSIENT
    worker1 --> ERROR_URL_NOT_FOUND
    worker1 --> ERROR_URL_ACCESS_DENIED
    worker1 --> ERROR_OUT_OF_DISK_SPACE
    
    result_files --> main_process
```

The worker system operates through the following key functions:

- `start_workers()`: Initializes worker processes and distributes work
- `worker()`: Individual worker process that handles S3 operations
- `process_urls()`: Coordinates the entire operation and collects results

**Sources:** [metaflow/plugins/datatools/s3/s3op.py:405-474](), [metaflow/plugins/datatools/s3/s3op.py:169-369]()

## AWS Client Management

The AWS client management layer provides a pluggable system for obtaining boto3 clients with support for different authentication methods and configurations.

```mermaid
graph LR
    subgraph "Client Provider System"
        get_aws_client["get_aws_client()"]
        cached_provider_class["cached_provider_class"]
        AWS_CLIENT_PROVIDERS["AWS_CLIENT_PROVIDERS"]
    end
    
    subgraph "Boto3ClientProvider"
        get_client["get_client()"]
        role_assumption["Role Assumption"]
        session_creation["Session Creation"]
        config_handling["Config Handling"]
    end
    
    subgraph "Authentication Modes"
        DefaultCreds["Default Credentials"]
        AssumeRole["Assume Role"]
        SandboxMode["Sandbox Mode"]
    end
    
    subgraph "Configuration"
        S3_CLIENT_RETRY_CONFIG["S3_CLIENT_RETRY_CONFIG"]
        AWS_SANDBOX_ENABLED["AWS_SANDBOX_ENABLED"]
        DEFAULT_AWS_CLIENT_PROVIDER["DEFAULT_AWS_CLIENT_PROVIDER"]
    end
    
    get_aws_client --> cached_provider_class
    cached_provider_class --> AWS_CLIENT_PROVIDERS
    cached_provider_class --> get_client
    
    get_client --> role_assumption
    get_client --> session_creation
    get_client --> config_handling
    
    role_assumption --> AssumeRole
    session_creation --> DefaultCreds
    AWS_SANDBOX_ENABLED --> SandboxMode
    
    S3_CLIENT_RETRY_CONFIG --> config_handling
    DEFAULT_AWS_CLIENT_PROVIDER --> cached_provider_class
```

**Sources:** [metaflow/plugins/aws/aws_client.py:94-117](), [metaflow/plugins/aws/aws_client.py:5-92]()

## Error Handling and Retry Logic

The datastore system implements comprehensive error handling with automatic retries for transient failures and clear error reporting for permanent failures.

### Error Classification

| Error Code | Constant | Description |
|------------|----------|-------------|
| 404 | `ERROR_URL_NOT_FOUND` | Object or bucket not found |
| 403 | `ERROR_URL_ACCESS_DENIED` | Access denied |
| 416 | `ERROR_INVALID_RANGE` | Invalid byte range request |
| 503 | `ERROR_TRANSIENT` | Temporary service issues |
| 13 | `ERROR_OUT_OF_DISK_SPACE` | Local disk space exhausted |

### Retry Configuration

The system uses boto3's built-in retry logic combined with custom retry handling for worker processes. Key configuration options include:

- `S3_RETRY_COUNT`: Number of retries for standard operations
- `S3_TRANSIENT_RETRY_COUNT`: Additional retries for transient errors
- `S3_CLIENT_RETRY_CONFIG`: Boto3 retry configuration

**Sources:** [metaflow/plugins/datatools/s3/s3op.py:100-110](), [metaflow/plugins/datatools/s3/s3op.py:127-164](), [metaflow/plugins/datatools/s3/s3op.py:387-402]()

## Testing and Development Support

The datastore system includes comprehensive testing infrastructure that supports both real S3 and MinIO for local development.

### Test Configuration

The system supports configurable failure injection for testing resilience:

- `TEST_INJECT_RETRYABLE_FAILURES`: Environment variable for failure simulation
- `inject_failure_rate`: Parameter for simulating network issues
- MinIO integration for local testing without AWS dependencies

### Benchmark Support

Performance testing is integrated through pytest-benchmark with test cases covering:

- Single vs. batch operation performance
- Various data sizes and object counts
- Failure scenario handling
- Parallel operation scaling

**Sources:** [test/data/s3/test_s3.py:182-266](), [.github/workflows/metaflow.s3_tests.minio.yml:16-62](), [metaflow/plugins/datatools/s3/s3.py:77-80]()

---

# Page: S3 Data Tools

# S3 Data Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/plugins/aws/aws_client.py](metaflow/plugins/aws/aws_client.py)
- [metaflow/plugins/datatools/s3/s3.py](metaflow/plugins/datatools/s3/s3.py)
- [metaflow/plugins/datatools/s3/s3op.py](metaflow/plugins/datatools/s3/s3op.py)
- [test/data/s3/conftest.py](test/data/s3/conftest.py)
- [test/data/s3/s3_data.py](test/data/s3/s3_data.py)
- [test/data/s3/test_s3.py](test/data/s3/test_s3.py)
- [test/data/s3/test_s3op.py](test/data/s3/test_s3op.py)

</details>



This page documents the S3 client library (`S3`, `S3Object`, `S3Client`), the multiprocessing worker system (`s3op`), and the AWS credentials provider used for all S3 access in Metaflow. These components are the implementation layer for S3 storage and are used by the datastore system described in [Datastore System](#6.1). For how the datastore system calls these tools to persist artifacts and logs, see [Datastore System](#6.1).

---

## Overview

The S3 data tools provide a high-level Python API for reading and writing objects to S3, with automatic retry logic, parallel transfers, byte-range support, and optional server-side encryption. The key design principle is that bulk operations (many objects) are dispatched through a pool of forked worker processes for parallelism, while single-object operations use direct boto3 calls.

**Module location:** `metaflow/plugins/datatools/s3/`

**Primary classes and files:**

| Symbol | File | Role |
|--------|------|------|
| `S3` | `s3.py` | High-level client. Context manager. Entry point for all operations. |
| `S3Object` | `s3.py` | Represents a single S3 path or downloaded object. |
| `S3Client` | `s3.py` | Lazy-initialized wrapper around a boto3 S3 client. |
| `S3GetObject` | `s3.py` | Named tuple: `(key, offset, length)` for range downloads. |
| `S3PutObject` | `s3.py` | Named tuple: `(key, value, path, content_type, encryption, metadata)`. |
| `RangeInfo` | `s3.py` | Named tuple: `(total_size, request_offset, request_length)`. |
| `worker` | `s3op.py` | Multiprocessing worker function executing download/upload/info operations. |
| `S3Ops` | `s3op.py` | Stateful wrapper for S3 list and HEAD operations with retry support. |
| `S3Url` | `s3op.py` | Internal URL struct used inside the worker process pool. |
| `Boto3ClientProvider` | `aws_client.py` | Default boto3-based AWS credential and client provider. |
| `get_aws_client` | `aws_client.py` | Factory function for obtaining AWS service clients. |

---

## Initialization and URL Addressing

The `S3` class supports three initialization modes that determine how keys are resolved to full S3 URLs.

**S3 Initialization Modes**

```mermaid
flowchart TD
    S3_init["S3.__init__()"]
    mode1["run= provided\n(FlowSpec or Run object)"]
    mode2["s3root= provided\n(explicit s3:// prefix)"]
    mode3["neither provided\n(full URLs required)"]

    S3_init --> mode1
    S3_init --> mode2
    S3_init --> mode3

    mode1 --> r1["_s3root = s3://bucket/DATATOOLS_S3ROOT/flow_name/run_id"]
    mode2 --> r2["_s3root = s3root.rstrip('/')"]
    mode3 --> r3["_s3root = None\n(all keys must be full s3:// URLs)"]
```

Sources: [metaflow/plugins/datatools/s3/s3.py:523-591]()

Key configuration variables consumed at initialization:

| Config Variable | Purpose |
|----------------|---------|
| `DATATOOLS_S3ROOT` | Base S3 path used when `run=` is provided |
| `S3_SERVER_SIDE_ENCRYPTION` | Default encryption algorithm for uploads |
| `TEMPDIR` | Root for the temporary download directory |
| `S3_WORKER_COUNT` | Number of parallel worker processes |
| `S3_RETRY_COUNT` | Retry count for terminal errors |
| `S3_TRANSIENT_RETRY_COUNT` | Retry count for transient (throttling, 5xx) errors |

The `_url()` method [metaflow/plugins/datatools/s3/s3.py:611-645]() resolves a key or suffix to a full `s3://` URL based on `_s3root`. The `_url_and_range()` method [metaflow/plugins/datatools/s3/s3.py:647-666]() additionally computes the HTTP `Range` header string for byte-range requests.

The `S3` object creates a `mkdtemp`-based working directory on construction and removes it on `close()` or context manager exit.

---

## S3Object

`S3Object` is the return type for all get, list, and info operations. It wraps both metadata and an optional local file path.

**S3Object Properties**

| Property | Type | Meaning |
|----------|------|---------|
| `url` | `str` | Full `s3://` URL of the object |
| `key` | `str` | Suffix relative to the requested prefix, or full URL if no prefix |
| `prefix` | `str` | The prefix that was requested, or `None` |
| `exists` | `bool` | `True` if `size` is not `None` |
| `downloaded` | `bool` | `True` if a local file path is set |
| `path` | `str \| None` | Path to temporary local file (valid only within S3 context) |
| `blob` | `bytes \| None` | File contents as bytes (reads from `path`) |
| `text` | `str \| None` | File contents decoded as UTF-8 |
| `size` | `int \| None` | Object size in bytes |
| `content_type` | `str \| None` | MIME content type |
| `metadata` | `dict \| None` | User-defined metadata (decoded from `metaflow-user-attributes` key) |
| `range_info` | `RangeInfo \| None` | Start offset and length when a range was downloaded |
| `last_modified` | `int \| None` | Unix timestamp of last modification |
| `encryption` | `str \| None` | Server-side encryption type |
| `has_info` | `bool` | `True` if any of `content_type`, `metadata`, `range_info`, or `encryption` are set |

Sources: [metaflow/plugins/datatools/s3/s3.py:146-428]()

User metadata is stored in S3 under the key `metaflow-user-attributes` as a JSON blob. `S3Object.__init__` decodes it automatically [metaflow/plugins/datatools/s3/s3.py:178-179]().

---

## S3 Client API

The `S3` class exposes the following public methods. Single-object operations use a direct `_one_boto_op()` call. Bulk operations go through the `s3op` worker process pool via `_read_many_files()`.

**Operation routing**

```mermaid
flowchart LR
    subgraph "S3 class (s3.py)"
        get["get()"]
        info["info()"]
        put["put()"]
        get_many["get_many()"]
        info_many["info_many()"]
        put_many["put_many()\nput_files()"]
        list_paths["list_paths()"]
        list_recursive["list_recursive()"]
        get_recursive["get_recursive()"]
        get_all["get_all()"]
    end

    subgraph "Execution path"
        direct["_one_boto_op()\n(direct boto3 call)"]
        worker_pool["_read_many_files()\n-> s3op worker pool"]
    end

    get --> direct
    info --> direct
    put --> direct

    get_many --> worker_pool
    info_many --> worker_pool
    put_many --> worker_pool
    list_paths --> worker_pool
    list_recursive --> worker_pool
    get_recursive --> worker_pool
    get_all --> worker_pool
```

Sources: [metaflow/plugins/datatools/s3/s3.py:668-1200]()

### Single-Object Methods

- **`get(key, return_missing, return_info)`** — Downloads one object. Supports `S3GetObject` for range requests. For large files (above boto3's multipart threshold, approximately 8 MB), uses `download_file()` for multi-part parallel download. Returns one `S3Object`. [metaflow/plugins/datatools/s3/s3.py:882-987]()

- **`info(key, return_missing)`** — Issues a `HEAD` request. Returns an `S3Object` with metadata but no local file path. [metaflow/plugins/datatools/s3/s3.py:764-820]()

- **`put(key, obj, overwrite, content_type, metadata, encryption)`** — Uploads a string, bytes, or file-like object. [metaflow/plugins/datatools/s3/s3.py:1127-1200]() (approximate range)

### Bulk Methods

- **`get_many(keys, return_missing, return_info)`** — Downloads many objects in parallel. `keys` can be strings or `S3GetObject` tuples. [metaflow/plugins/datatools/s3/s3.py:989-1062]()

- **`info_many(keys, return_missing)`** — Issues HEAD requests in parallel via the worker pool. [metaflow/plugins/datatools/s3/s3.py:822-880]()

- **`put_many(key_objs, overwrite)`** / **`put_files(key_paths, overwrite)`** — Uploads many objects in parallel.

- **`list_paths(keys)`** — Lists the immediate children under each prefix (non-recursive). Returns prefixes with `exists == False`. [metaflow/plugins/datatools/s3/s3.py:668-716]()

- **`list_recursive(keys)`** — Lists all leaf objects recursively under each prefix. [metaflow/plugins/datatools/s3/s3.py:718-762]()

- **`get_recursive(keys)`** — Downloads all objects recursively under each prefix. [metaflow/plugins/datatools/s3/s3.py:1064-1125]()

- **`get_all(return_info)`** — Downloads everything under `_s3root`.

---

## Worker Process Pool (s3op)

Bulk operations are handled by spawning `S3_WORKER_COUNT` worker processes (default from config). This avoids Python GIL limitations for I/O-bound S3 transfers.

**Worker pool data flow**

```mermaid
sequenceDiagram
    participant S3 as "S3._read_many_files()"
    participant Q as "multiprocessing.Queue"
    participant W1 as "worker process 1"
    participant W2 as "worker process N"
    participant RF as "result files (TempDir)"

    S3->>Q: enqueue (S3Url, idx) for each URL
    S3->>Q: enqueue (None, None) sentinel x N workers
    S3->>W1: Process(target=worker, args=(result_file, queue, mode, s3config))
    S3->>W2: Process(target=worker, args=(result_file, queue, mode, s3config))
    W1->>Q: dequeue URL
    W1->>W1: download / upload / info via boto3
    W1->>RF: write "idx size\n" to result_file
    W2->>Q: dequeue URL
    W2->>W2: download / upload / info via boto3
    W2->>RF: write "idx size\n" to result_file
    W1->>Q: dequeue None sentinel, exit
    S3->>RF: read result files after all procs finish
    S3->>S3: reconstruct ordered results by idx
```

Sources: [metaflow/plugins/datatools/s3/s3op.py:425-501](), [metaflow/plugins/datatools/s3/s3op.py:170-383]()

### `worker()` Function

[metaflow/plugins/datatools/s3/s3op.py:171-383]()

Each worker process:
1. Creates its own `S3` boto3 client via `get_s3_client()`.
2. Loops over items pulled from the `Queue` until it receives a `None` sentinel.
3. Executes one of three modes: `info`, `download`, or `upload`.
4. Writes results (or error codes) as `"idx size\n"` lines to a per-process result file.

The `mode` string can be compound: `"info_download"` means "also return metadata during download" and `"info_upload"` means "skip upload if object already exists (no-overwrite)".

**Worker modes**

| Mode string | Behavior |
|------------|---------|
| `"info"` | `head_object` → write JSON metadata to `url.local`, write size to result file |
| `"download"` | `get_object` or `download_file` → write bytes to `url.local` |
| `"upload"` | `upload_file` → optionally with `ContentType`, `Metadata`, `ServerSideEncryption` |
| `"info_download"` | Download + write `<local>_meta` JSON sidecar file |
| `"info_upload"` | HEAD first; upload only if object does not exist (`ERROR_URL_NOT_FOUND`) |

### Error Handling

Worker processes communicate errors back through numeric codes written to the result file, not exceptions (which are unreliable across process boundaries).

| Error Code | Constant | Meaning |
|-----------|---------|---------|
| 4 | `ERROR_INVALID_URL` | Unparseable URL |
| 5 | `ERROR_NOT_FULL_PATH` | URL missing path component |
| 6 | `ERROR_URL_NOT_FOUND` | HTTP 404 |
| 7 | `ERROR_URL_ACCESS_DENIED` | HTTP 403 |
| 8 | `ERROR_WORKER_EXCEPTION` | Unhandled worker exception |
| 9 | `ERROR_VERIFY_FAILED` | Downloaded size does not match expected |
| 10 | `ERROR_LOCAL_FILE_NOT_FOUND` | Local file missing for upload |
| 11 | `ERROR_INVALID_RANGE` | HTTP 416 |
| 12 | `ERROR_TRANSIENT` | 503 / throttling / transient network error |
| 13 | `ERROR_OUT_OF_DISK_SPACE` | `ENOSPC` on download |

Sources: [metaflow/plugins/datatools/s3/s3op.py:99-110]()

The `normalize_client_error()` function [metaflow/plugins/datatools/s3/s3op.py:128-164]() maps boto3 `ClientError` string codes to these numeric codes, normalizing throttling-related codes (e.g. `SlowDown`, `Throttling`, `TooManyRequestsException`) to HTTP 503.

### Transient Retry Logic

When `_read_many_files()` in `s3.py` receives `ERROR_TRANSIENT` results, it re-runs only the failed URLs in a new worker pool invocation, up to `S3_TRANSIENT_RETRY_COUNT` times with exponential backoff. Permanent errors (`ERROR_URL_NOT_FOUND`, `ERROR_URL_ACCESS_DENIED`) are raised immediately as the corresponding Metaflow exceptions.

### `S3Ops` and `parallel_op`

List and info operations (which return variable-size result sets) use a different dispatch path:

[metaflow/plugins/datatools/s3/s3op.py:549-770]()

- `S3Ops` wraps a boto3 client and exposes `get_info()` and `list_prefix()`, both decorated with `@aws_retry` for automatic retry on transient errors.
- `parallel_op()` divides URLs into batches and runs each batch in a separate process via `metaflow.multicore_utils.parallel_map`.
- `op_list_prefix()`, `op_list_prefix_nonrecursive()`, and `op_get_info()` are the top-level functions passed to `parallel_op`.

**`generate_local_path(url, range, suffix)`**

[metaflow/plugins/datatools/s3/s3op.py:712-741]()

Generates a filesystem-safe local filename from an S3 URL. Uses a SHA-1 hash of the URL-encoded URL combined with the leaf component (truncated to 150 chars to stay under the 255-character Linux filename limit). Different byte ranges of the same object produce different local filenames.

---

## AWS Client and Credentials Provider

All boto3 client creation goes through a provider system in `metaflow/plugins/aws/aws_client.py`.

**Provider resolution**

```mermaid
flowchart TD
    get_aws_client["get_aws_client(module, ...)"]
    config["DEFAULT_AWS_CLIENT_PROVIDER\n(metaflow_config)"]
    registry["AWS_CLIENT_PROVIDERS\n(plugin registry)"]
    Boto3ClientProvider["Boto3ClientProvider.get_client()"]
    sandbox["AWS_SANDBOX_ENABLED?\nFetch STS token from\nAWS_SANDBOX_STS_ENDPOINT_URL"]
    role["role_arn provided?\nAssumeRoleCredentialFetcher\nDeferredRefreshableCredentials"]
    client["boto3 Session.client(module)"]

    get_aws_client --> config
    config --> registry
    registry --> Boto3ClientProvider
    Boto3ClientProvider --> sandbox
    sandbox -->|"Yes"| client
    Boto3ClientProvider --> role
    role --> client
    sandbox -->|"No"| role
```

Sources: [metaflow/plugins/aws/aws_client.py:1-116]()

`get_s3_client()` in `s3util.py` calls `get_aws_client("s3", with_error=True, ...)` to obtain a boto3 S3 client and the `ClientError` class together.

**`Boto3ClientProvider.get_client()` behavior:**

- If `AWS_SANDBOX_ENABLED` is `True`: authenticates via a REST call to `AWS_SANDBOX_STS_ENDPOINT_URL` using `AWS_SANDBOX_API_KEY`, caches credentials globally in `cached_aws_sandbox_creds`. The `role_arn` parameter is ignored in sandbox mode.
- If `role_arn` is provided: uses `botocore.credentials.AssumeRoleCredentialFetcher` with `DeferredRefreshableCredentials` so the assumed role is refreshed lazily.
- Applies `S3_CLIENT_RETRY_CONFIG` (from metaflow config) as the botocore retry configuration for S3 clients, unless the caller has already set `config.retries`.

The `S3` class passes `role`, `session_vars`, and `client_params` through to `S3Client`, which passes them to `get_s3_client()` on first use.

---

## Exception Hierarchy

```mermaid
flowchart TD
    MetaflowException["MetaflowException\n(base)"]
    MetaflowS3Exception["MetaflowS3Exception\n'S3 access failed'"]
    MetaflowS3InvalidObject["MetaflowS3InvalidObject\n'Not a string-like object'"]
    MetaflowS3URLException["MetaflowS3URLException\n'Invalid address'"]
    MetaflowS3NotFound["MetaflowS3NotFound\n'S3 object not found'"]
    MetaflowS3AccessDenied["MetaflowS3AccessDenied\n'S3 access denied'"]
    MetaflowS3InvalidRange["MetaflowS3InvalidRange\n'S3 invalid range'"]
    MetaflowS3InsufficientDiskSpace["MetaflowS3InsufficientDiskSpace\n'Insufficient disk space'"]

    MetaflowException --> MetaflowS3Exception
    MetaflowException --> MetaflowS3InvalidObject
    MetaflowException --> MetaflowS3URLException
    MetaflowException --> MetaflowS3NotFound
    MetaflowException --> MetaflowS3AccessDenied
    MetaflowException --> MetaflowS3InvalidRange
    MetaflowException --> MetaflowS3InsufficientDiskSpace
```

Sources: [metaflow/plugins/datatools/s3/s3.py:118-143]()

---

## Configuration Summary

All S3-related configuration variables are sourced from `metaflow.metaflow_config`:

| Variable | Default | Effect |
|---------|---------|--------|
| `DATATOOLS_S3ROOT` | — | Base S3 URL for `run=` mode |
| `S3_RETRY_COUNT` | — | Retry count for permanent errors |
| `S3_TRANSIENT_RETRY_COUNT` | — | Retry count for transient errors |
| `S3_LOG_TRANSIENT_RETRIES` | — | Whether to log transient retry attempts |
| `S3_SERVER_SIDE_ENCRYPTION` | `None` | Default SSE algorithm (`AES256`, `aws:kms`, etc.) |
| `S3_WORKER_COUNT` | — | Worker process count for parallel transfers |
| `S3_CLIENT_RETRY_CONFIG` | — | botocore retry configuration dict for S3 clients |
| `TEMPDIR` | system temp | Root directory for temporary download files |
| `DEFAULT_AWS_CLIENT_PROVIDER` | `"boto3"` | Name of the `AWS_CLIENT_PROVIDERS` entry to use |
| `AWS_SANDBOX_ENABLED` | `False` | Use sandbox STS authentication |
| `AWS_SANDBOX_STS_ENDPOINT_URL` | — | STS endpoint for sandbox credential exchange |
| `AWS_SANDBOX_API_KEY` | — | API key for sandbox authentication |

Sources: [metaflow/plugins/datatools/s3/s3.py:17-25](), [metaflow/plugins/aws/aws_client.py:13-18]()

---

# Page: Metadata Providers

# Metadata Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/client/core.py](metaflow/client/core.py)
- [metaflow/metadata_provider/metadata.py](metaflow/metadata_provider/metadata.py)
- [metaflow/metaflow_environment.py](metaflow/metaflow_environment.py)
- [metaflow/metaflow_git.py](metaflow/metaflow_git.py)
- [metaflow/plugins/metadata_providers/local.py](metaflow/plugins/metadata_providers/local.py)
- [metaflow/plugins/metadata_providers/service.py](metaflow/plugins/metadata_providers/service.py)
- [test/core/tests/runtime_dag.py](test/core/tests/runtime_dag.py)

</details>



## Purpose and Scope

Metadata Providers form the core storage and retrieval system for all Metaflow execution metadata, including information about flows, runs, steps, tasks, artifacts, and associated metadata. This system provides a pluggable architecture supporting both local file-based storage and remote service-based metadata persistence.

For information about data artifact storage, see [Datastore System](#6.1). For details about the card visualization system, see [Card System](#6.3).

## Architecture Overview

The Metadata Provider system uses a pluggable architecture with global provider selection and multiple concrete implementations:

#### Global Provider Selection and Client Integration

```mermaid
graph TB
    subgraph "Global Provider Management"
        metadata_func["metadata(ms)<br/>(metaflow.client.core:64-101)"]
        get_metadata_func["get_metadata()<br/>(metaflow.client.core:104-124)"] 
        default_metadata_func["default_metadata()<br/>(metaflow.client.core:127-151)"]
        current_metadata["current_metadata<br/>(global variable)"]
        METADATA_PROVIDERS["METADATA_PROVIDERS<br/>(from metaflow.plugins)"]
        DEFAULT_METADATA["DEFAULT_METADATA<br/>(from metaflow_config)"]
    end
    
    subgraph "Client Objects"
        MetaflowObject["MetaflowObject<br/>(metaflow.client.core:213-784)"]
        Metaflow_class["Metaflow class<br/>(instantiated per object)"]
        Flow["Flow"]
        Run["Run"] 
        Step["Step"]
        Task["Task"]
        DataArtifact["DataArtifact"]
    end
    
    subgraph "Provider Interface"
        MetadataProvider["MetadataProvider<br/>(metaflow/metadata_provider/metadata.py:78-820)"]
        get_object["get_object()<br/>(metadata.py:352-441)"]
    end
    
    subgraph "Concrete Implementations"
        ServiceProvider["ServiceMetadataProvider"]
        LocalProvider["LocalMetadataProvider"]
    end
    
    metadata_func --> current_metadata
    get_metadata_func --> current_metadata
    default_metadata_func --> METADATA_PROVIDERS
    default_metadata_func --> DEFAULT_METADATA
    
    MetaflowObject --> Metaflow_class
    Metaflow_class --> current_metadata
    Flow --> get_object
    Run --> get_object  
    Step --> get_object
    Task --> get_object
    DataArtifact --> get_object
    
    get_object --> MetadataProvider
    MetadataProvider --> ServiceProvider
    MetadataProvider --> LocalProvider
```

#### Provider Implementation Architecture

```mermaid
graph TB
    subgraph "Abstract Interface"
        MetadataProvider["MetadataProvider<br/>(metaflow/metadata_provider/metadata.py)"]
    end
    
    subgraph "Core Operations"
        RunRegistration["new_run_id()<br/>register_run_id()"]
        TaskRegistration["new_task_id()<br/>register_task_id()"]
        ArtifactStorage["register_data_artifacts()"]
        MetadataStorage["register_metadata()"]
        ObjectRetrieval["get_object()<br/>_get_object_internal()"]
    end
    
    subgraph "Concrete Implementations"
        ServiceProvider["ServiceMetadataProvider<br/>(service.py)"]
        LocalProvider["LocalMetadataProvider<br/>(local.py)"]
    end
    
    subgraph "Storage Backends"
        MetadataService["Metaflow Metadata Service<br/>(HTTP API)"]
        LocalFileSystem["Local Filesystem<br/>(.metaflow directories)"]
    end
    
    MetadataProvider --> ServiceProvider
    MetadataProvider --> LocalProvider
    
    ServiceProvider --> RunRegistration
    ServiceProvider --> TaskRegistration
    ServiceProvider --> ArtifactStorage
    ServiceProvider --> MetadataStorage
    ServiceProvider --> ObjectRetrieval
    
    LocalProvider --> RunRegistration
    LocalProvider --> TaskRegistration
    LocalProvider --> ArtifactStorage
    LocalProvider --> MetadataStorage
    LocalProvider --> ObjectRetrieval
    
    ServiceProvider --> MetadataService
    LocalProvider --> LocalFileSystem
```

Sources: [metaflow/client/core.py:64-151](), [metaflow/client/core.py:213-784](), [metaflow/metadata_provider/metadata.py:78-820](), [metaflow/plugins/__init__.py:37]()

## Object Hierarchy and Ordering

The metadata system organizes information in a strict hierarchy with well-defined relationships implemented via the `ObjectOrder` class:

```mermaid
graph TB
    Root["root"] --> Flow["flow"]
    Flow --> Run["run"]  
    Run --> Step["step"]
    Step --> Task["task"]
    Task --> Artifact["artifact"]
    Task --> Metadata["metadata"]
    
    subgraph "ObjectOrder Class"
        Order["ObjectOrder._order_as_list = [<br/>'root', 'flow', 'run',<br/>'step', 'task', 'artifact',<br/>'metadata', 'self']<br/>(metadata.py:55-64)"]
        OrderDict["ObjectOrder._order_as_dict<br/>(index lookup)"]
        type_to_order["type_to_order()<br/>(metadata.py:74-75)"]
        order_to_type["order_to_type()<br/>(metadata.py:68-71)"]
    end
    
    subgraph "Core Data Structures"
        DataArtifact["DataArtifact = namedtuple(<br/>'name', 'ds_type', 'ds_root',<br/>'url', 'type', 'sha')<br/>(metadata.py:13)"]
        MetaDatum["MetaDatum = namedtuple(<br/>'field', 'value', 'type', 'tags')<br/>(metadata.py:15)"]
        Metadata_namedtuple["Metadata = namedtuple(<br/>'name', 'value', 'created_at',<br/>'type', 'task')<br/>(core.py:56)"]
    end
    
    Order --> type_to_order
    Order --> order_to_type
    OrderDict --> type_to_order
```

Sources: [metaflow/metadata_provider/metadata.py:51-76](), [metaflow/metadata_provider/metadata.py:13-15](), [metaflow/client/core.py:56]()

## Provider Implementations

### ServiceMetadataProvider

The `ServiceMetadataProvider` implements remote metadata storage through HTTP API calls to the Metaflow Metadata Service:

```mermaid
graph LR
    subgraph "Service Provider Components"
        ServiceMetadataProvider["ServiceMetadataProvider<br/>(service.py:36)"]
        requests_session["self._session<br/>(requests.Session)"]
        base_url["self._base_url"]
        heartbeat_sidecar["HeartBeatSidecar<br/>(service.py:26-33)"]
        version_check["_version_check()<br/>(service.py:56-57)"]
    end
    
    subgraph "HTTP API Endpoints"
        flows_endpoint["/flows/{flow_id}"]
        runs_endpoint["/flows/{flow_id}/runs/{run_number}"]
        steps_endpoint["/flows/{flow_id}/runs/{run_number}/steps/{step_name}"]
        tasks_endpoint["/flows/{flow_id}/runs/{run_number}/steps/{step_name}/tasks/{task_id}"]
        artifacts_endpoint["/flows/{flow_id}/runs/{run_number}/steps/{step_name}/tasks/{task_id}/artifacts"]
        metadata_endpoint["/flows/{flow_id}/runs/{run_number}/steps/{step_name}/tasks/{task_id}/metadata"]
        filtered_tasks_endpoint["/flows/{flow_id}/runs/{run_number}/steps/{step_name}/filtered_tasks"]
    end
    
    subgraph "Core Methods"
        get_object_internal["_get_object_internal()<br/>(service.py:385-465)"]
        request_helper["_request_helper()<br/>(service.py:488-555)"]
        mutate_user_tags["_mutate_user_tags_for_run()<br/>(service.py:207-253)"]
    end
    
    ServiceMetadataProvider --> requests_session
    ServiceMetadataProvider --> heartbeat_sidecar
    requests_session --> flows_endpoint
    requests_session --> runs_endpoint
    requests_session --> steps_endpoint  
    requests_session --> tasks_endpoint
    requests_session --> artifacts_endpoint
    requests_session --> metadata_endpoint
    requests_session --> filtered_tasks_endpoint
    
    get_object_internal --> request_helper
    mutate_user_tags --> request_helper
```

Key characteristics:
- **Connection Management**: Uses `requests.Session` with connection pooling and timeout handling
- **Heartbeat Support**: Manages task and run heartbeats via `HeartBeatSidecar` processes  
- **Version Detection**: Dynamically detects service capabilities via `_version_check()`
- **Retry Logic**: Implements exponential backoff for failed requests in `_request_helper()`
- **Tag Mutation**: Supports atomic tag operations with conflict resolution (HTTP 409 handling)

Sources: [metaflow/plugins/metadata_providers/service.py:36-611]()

### LocalMetadataProvider

The `LocalMetadataProvider` stores metadata in local JSON files within `.metaflow` directories:

```mermaid
graph TB
    subgraph "LocalMetadataProvider Components"
        LocalMetadataProvider["LocalMetadataProvider<br/>(local.py:19)"]
        datastore_root["self._datastore_root<br/>(_get_datastore_root_from_config)"]
        get_object_internal["_get_object_internal()<br/>(local.py:271-363)"]
        mutate_user_tags["_mutate_user_tags_for_run()<br/>(local.py:126-205)"]
    end
    
    subgraph "File Structure Implementation"
        DatastoreRoot[".metaflow/"]
        FlowDir["{flow_name}/"]
        RunDir["{run_id}/"]
        StepDir["{step_name}/"]
        TaskDir["{task_id}/"]
        MetaDir["_meta/"]
        SelfFile["_self.json"]
        ArtifactFiles["{attempt_id}_artifact_{name}.json"]
        MetadataFiles["sysmeta_{field_name}_{timestamp}.json"]
    end
    
    subgraph "Key Methods"  
        path_for_metadata["_path_for_metadata()<br/>(local.py:583-608)"]
        save_metadata["_save_metadata()<br/>(local.py:611-624)"]
        new_run_id["new_run_id()<br/>(local.py:58-64)"]
        filter_tasks_by_metadata["filter_tasks_by_metadata()<br/>(local.py:207-269)"]
    end
    
    LocalMetadataProvider --> datastore_root
    datastore_root --> DatastoreRoot
    DatastoreRoot --> FlowDir
    FlowDir --> RunDir  
    RunDir --> StepDir
    StepDir --> TaskDir
    TaskDir --> MetaDir
    MetaDir --> SelfFile
    MetaDir --> ArtifactFiles
    MetaDir --> MetadataFiles
    
    get_object_internal --> path_for_metadata
    mutate_user_tags --> save_metadata
    new_run_id --> save_metadata
```

Key characteristics:
- **File-based Storage**: Uses JSON files organized in directory hierarchy via `_path_for_metadata()`
- **Atomic Operations**: Uses temporary files and atomic renames in `_save_metadata()`
- **Tag Mutation**: Implements optimistic concurrency control with retry logic in `_mutate_user_tags_for_run()`
- **Timestamp-based IDs**: Generates unique run IDs using microsecond timestamps in `new_run_id()`
- **Regex Filtering**: Task filtering by metadata uses regex pattern matching on JSON files

Sources: [metaflow/plugins/metadata_providers/local.py:19-637]()

## Core Metadata Operations

### ID Generation and Registration

Both providers support creating and registering unique identifiers for runs and tasks:

| Operation | ServiceMetadataProvider | LocalMetadataProvider |
|-----------|------------------------|----------------------|
| `new_run_id()` | Server-generated integer | Microsecond timestamp |
| `register_run_id()` | HTTP POST with conflict handling | File existence check |
| `new_task_id()` | Server-generated integer | Sequential counter |
| `register_task_id()` | HTTP POST with system metadata | File creation with metadata |

Sources: [metaflow/metadata_provider/metadata.py:133-219]()

### Artifact and Metadata Registration

The system registers data artifacts and metadata with comprehensive provenance information:

```mermaid
graph LR
    subgraph "Artifact Registration"
        DataArtifact["DataArtifact<br/>(name, ds_type, ds_root, url, type, sha)"]
        ArtifactJSON["Artifact JSON<br/>(run_number, step_name, task_id, attempt_id)"]
    end
    
    subgraph "Metadata Registration"  
        MetaDatum["MetaDatum<br/>(field, value, type, tags)"]
        MetadataJSON["Metadata JSON<br/>(field_name, value, type, user_name, ts_epoch)"]
    end
    
    subgraph "System Metadata"
        SystemInfo["System Info<br/>(runtime, python_version, metaflow_version)"]
        GitInfo["Git Info<br/>(repo_url, branch_name, commit_sha)"]
        CodePackage["Code Package<br/>(ds_type, sha, location)"]
    end
    
    DataArtifact --> ArtifactJSON
    MetaDatum --> MetadataJSON
    SystemInfo --> MetadataJSON
    GitInfo --> MetadataJSON  
    CodePackage --> MetadataJSON
```

Sources: [metaflow/metadata_provider/metadata.py:577-612](), [metaflow/metadata_provider/metadata.py:653-709]()

### Object Retrieval and Filtering

The `get_object()` method provides a unified interface for retrieving metadata objects with filtering support:

```mermaid
graph TB
    subgraph "Query Parameters" 
        ObjType["obj_type<br/>('root', 'flow', 'run', 'step', 'task', 'artifact')"]
        SubType["sub_type<br/>('self' or any obj_type below current level)"]
        Filters["filters<br/>({'any_tags', 'tags', 'system_tags'})"]
        Attempt["attempt<br/>(int or None for latest)"]
    end
    
    subgraph "Validation"
        OrderCheck["ObjectOrder validation"]
        HierarchyCheck["Type hierarchy enforcement"]
        MetadataCheck["Metadata only at task level"]
    end
    
    subgraph "Provider-Specific Implementation"
        ServiceAPI["Service: HTTP GET requests"]
        LocalFiles["Local: File system traversal"]
    end
    
    ObjType --> OrderCheck
    SubType --> HierarchyCheck
    Filters --> ServiceAPI
    Filters --> LocalFiles
    Attempt --> ServiceAPI
    Attempt --> LocalFiles
```

Sources: [metaflow/metadata_provider/metadata.py:352-441]()

## Integration with Environment and Provenance

The metadata system automatically captures comprehensive environment and provenance information through the `MetaflowEnvironment` integration:

### Environment Integration

```mermaid
graph LR
    subgraph "Environment Sources"
        MetaflowEnvironment["MetaflowEnvironment<br/>(metaflow_environment.py:21)"]
        get_environment_info["get_environment_info()<br/>(metaflow_environment.py:250-279)"]
        metaflow_git["metaflow_git module<br/>(metaflow_git.py)"]
        get_repository_info["get_repository_info()<br/>(metaflow_git.py:91-115)"]
    end
    
    subgraph "System Info Collection"
        _get_system_info_as_dict["_get_system_info_as_dict()<br/>(metadata.py:614-631)"]
        _get_git_info_as_dict["_get_git_info_as_dict()<br/>(metadata.py:633-645)"]
        _get_system_tags["_get_system_tags()<br/>(metadata.py:647-651)"]
    end
    
    subgraph "Captured Metadata"
        RuntimeInfo["runtime: dev/production<br/>(METAFLOW_RUNTIME_NAME)"]
        PythonVersion["python_version_code: X.Y.Z"]
        MetaflowVersion["metaflow_version"]
        GitMetadata["repo_url, branch_name,<br/>commit_sha, has_uncommitted_changes"]
        UserInfo["username (resolve_identity)"]
        CodePackaging["code-package metadata<br/>(METAFLOW_CODE_SHA, METAFLOW_CODE_URL)"]
    end
    
    subgraph "System Metadata Registration"
        _register_system_metadata["_register_system_metadata()<br/>(metadata.py:653-715)"]
        MetaDatum_creation["MetaDatum objects<br/>with attempt_id tags"]
    end
    
    MetaflowEnvironment --> get_environment_info
    get_environment_info --> _get_system_info_as_dict
    metaflow_git --> get_repository_info
    get_repository_info --> _get_git_info_as_dict
    
    _get_system_info_as_dict --> RuntimeInfo
    _get_system_info_as_dict --> PythonVersion  
    _get_system_info_as_dict --> MetaflowVersion
    _get_git_info_as_dict --> GitMetadata
    _get_system_info_as_dict --> UserInfo
    
    _register_system_metadata --> MetaDatum_creation
    RuntimeInfo --> _register_system_metadata
    PythonVersion --> _register_system_metadata
    GitMetadata --> _register_system_metadata
    CodePackaging --> _register_system_metadata
```

Sources: [metaflow/metadata_provider/metadata.py:614-715](), [metaflow/metaflow_environment.py:250-279](), [metaflow/metaflow_git.py:91-115]()

### System Tags Generation and Metadata Registration

The metadata provider automatically generates system tags and registers comprehensive system metadata for each task:

#### System Tags Format
```python
# Example system tags generated by _get_system_tags()
system_tags = [
    "runtime:dev",
    "python_version:3.9.0", 
    "metaflow_version:2.8.0",
    "username:alice"
]
```

#### System Metadata Registration
```mermaid
graph TB
    subgraph "Metadata Registration Process"
        _register_system_metadata["_register_system_metadata()<br/>(metadata.py:653-715)"]
        system_info["_get_system_info_as_dict()"]
        git_info["_get_git_info_as_dict()"]
        code_package_env["Environment Variables:<br/>METAFLOW_CODE_SHA<br/>METAFLOW_CODE_URL<br/>METAFLOW_CODE_DS<br/>METAFLOW_CODE_METADATA"]
    end
    
    subgraph "Generated MetaDatum Objects"
        runtime_metadata["MetaDatum(<br/>field='runtime',<br/>value='dev',<br/>type='runtime',<br/>tags=['attempt_id:0'])"]
        python_metadata["MetaDatum(<br/>field='python_version',<br/>value='3.9.0',<br/>type='python_version',<br/>tags=['attempt_id:0'])"]
        code_metadata["MetaDatum(<br/>field='code-package',<br/>value='{...json...}',<br/>type='code-package',<br/>tags=['attempt_id:0'])"]
        script_metadata["MetaDatum(<br/>field='script-name',<br/>value='myflow.py',<br/>type='script-name',<br/>tags=['attempt_id:0'])"]
        git_metadata["MetaDatum(<br/>field='git-info',<br/>value='{...json...}',<br/>type='git-info',<br/>tags=['attempt_id:0'])"]
    end
    
    _register_system_metadata --> system_info
    _register_system_metadata --> git_info  
    _register_system_metadata --> code_package_env
    
    system_info --> runtime_metadata
    system_info --> python_metadata
    code_package_env --> code_metadata
    system_info --> script_metadata
    git_info --> git_metadata
```

Sources: [metaflow/metadata_provider/metadata.py:647-715]()

## Advanced Features

### Tag Mutation

Both providers support atomic tag mutation operations with conflict resolution:

| Provider | Strategy | Concurrency Handling |
|----------|----------|---------------------|
| Service | HTTP PATCH with retry | Server-side conflict detection (409 responses) |
| Local | Optimistic updates | Read-back verification with exponential backoff |

Sources: [metaflow/plugins/metadata_providers/service.py:207-253](), [metaflow/plugins/metadata_providers/local.py:126-205]()

### Task Filtering by Metadata

Both providers implement metadata-based task filtering for advanced querying:

```mermaid
graph LR
    subgraph "Query Interface"
        FilterMethod["filter_tasks_by_metadata()<br/>(field_name, pattern)"]
    end
    
    subgraph "Service Implementation"
        ServiceEndpoint["/flows/{flow_id}/runs/{run_id}/steps/{step_name}/filtered_tasks"]
        QueryParams["?metadata_field_name=X&pattern=Y"]
    end
    
    subgraph "Local Implementation"
        FileTraversal["Traverse task metadata files"]
        RegexMatching["Regex pattern matching"]
    end
    
    FilterMethod --> ServiceEndpoint
    FilterMethod --> FileTraversal
    ServiceEndpoint --> QueryParams
    FileTraversal --> RegexMatching
```

Sources: [metaflow/plugins/metadata_providers/service.py:327-383](), [metaflow/plugins/metadata_providers/local.py:207-269]()

---

# Page: Card System

# Card System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/_vendor/click/core.py](metaflow/_vendor/click/core.py)
- [metaflow/_vendor/imghdr/__init__.py](metaflow/_vendor/imghdr/__init__.py)
- [metaflow/_vendor/vendor_any.txt](metaflow/_vendor/vendor_any.txt)
- [metaflow/cards.py](metaflow/cards.py)
- [metaflow/plugins/cards/card_cli.py](metaflow/plugins/cards/card_cli.py)
- [metaflow/plugins/cards/card_client.py](metaflow/plugins/cards/card_client.py)
- [metaflow/plugins/cards/card_creator.py](metaflow/plugins/cards/card_creator.py)
- [metaflow/plugins/cards/card_datastore.py](metaflow/plugins/cards/card_datastore.py)
- [metaflow/plugins/cards/card_decorator.py](metaflow/plugins/cards/card_decorator.py)
- [metaflow/plugins/cards/card_modules/__init__.py](metaflow/plugins/cards/card_modules/__init__.py)
- [metaflow/plugins/cards/card_modules/base.html](metaflow/plugins/cards/card_modules/base.html)
- [metaflow/plugins/cards/card_modules/basic.py](metaflow/plugins/cards/card_modules/basic.py)
- [metaflow/plugins/cards/card_modules/bundle.css](metaflow/plugins/cards/card_modules/bundle.css)
- [metaflow/plugins/cards/card_modules/card.py](metaflow/plugins/cards/card_modules/card.py)
- [metaflow/plugins/cards/card_modules/components.py](metaflow/plugins/cards/card_modules/components.py)
- [metaflow/plugins/cards/card_modules/convert_to_native_type.py](metaflow/plugins/cards/card_modules/convert_to_native_type.py)
- [metaflow/plugins/cards/card_modules/json_viewer.py](metaflow/plugins/cards/card_modules/json_viewer.py)
- [metaflow/plugins/cards/card_modules/main.js](metaflow/plugins/cards/card_modules/main.js)
- [metaflow/plugins/cards/card_modules/renderer_tools.py](metaflow/plugins/cards/card_modules/renderer_tools.py)
- [metaflow/plugins/cards/component_serializer.py](metaflow/plugins/cards/component_serializer.py)
- [metaflow/plugins/cards/metadata.py](metaflow/plugins/cards/metadata.py)
- [metaflow/plugins/cards/ui/README.md](metaflow/plugins/cards/ui/README.md)
- [metaflow/plugins/cards/ui/package-lock.json](metaflow/plugins/cards/ui/package-lock.json)
- [metaflow/plugins/cards/ui/package.json](metaflow/plugins/cards/ui/package.json)
- [metaflow/plugins/cards/ui/prism.js](metaflow/plugins/cards/ui/prism.js)
- [metaflow/plugins/cards/ui/src/components/card-component-renderer.svelte](metaflow/plugins/cards/ui/src/components/card-component-renderer.svelte)
- [metaflow/plugins/cards/ui/src/components/dag/connector.svelte](metaflow/plugins/cards/ui/src/components/dag/connector.svelte)
- [metaflow/plugins/cards/ui/src/components/dag/connectors.svelte](metaflow/plugins/cards/ui/src/components/dag/connectors.svelte)
- [metaflow/plugins/cards/ui/src/components/dag/dag.svelte](metaflow/plugins/cards/ui/src/components/dag/dag.svelte)
- [metaflow/plugins/cards/ui/src/components/dag/step-wrapper.svelte](metaflow/plugins/cards/ui/src/components/dag/step-wrapper.svelte)
- [metaflow/plugins/cards/ui/src/components/dag/step.svelte](metaflow/plugins/cards/ui/src/components/dag/step.svelte)
- [metaflow/plugins/cards/ui/src/components/events-timeline.svelte](metaflow/plugins/cards/ui/src/components/events-timeline.svelte)
- [metaflow/plugins/cards/ui/src/components/json-viewer.svelte](metaflow/plugins/cards/ui/src/components/json-viewer.svelte)
- [metaflow/plugins/cards/ui/src/components/table-data-renderer.svelte](metaflow/plugins/cards/ui/src/components/table-data-renderer.svelte)
- [metaflow/plugins/cards/ui/src/components/yaml-viewer.svelte](metaflow/plugins/cards/ui/src/components/yaml-viewer.svelte)
- [metaflow/plugins/cards/ui/src/store.ts](metaflow/plugins/cards/ui/src/store.ts)
- [metaflow/plugins/cards/ui/src/types.ts](metaflow/plugins/cards/ui/src/types.ts)
- [metaflow/plugins/env_escape/__init__.py](metaflow/plugins/env_escape/__init__.py)
- [metaflow/version.py](metaflow/version.py)

</details>



## Overview

The Card System generates HTML reports ("cards") for Metaflow tasks. The `@card` step decorator triggers card creation after a task completes; the resulting HTML file is stored in the Metaflow datastore and can be retrieved via CLI or a Python client API. Cards support user-defined components, automatic task artifact rendering, real-time updates during task execution, and an embedded Svelte-based UI.

This page covers: `MetaflowCard` and `MetaflowCardComponent` base classes, the `@card` decorator and `current.card` object, built-in component types, `TaskToDict` artifact conversion, `CardDatastore` persistence, `CardCreator` subprocess management, the Svelte UI, the card CLI, and the `card_client` API.

For the underlying datastore backends used to persist cards, see [6.1](#6.1). For task execution lifecycle and decorator hooks, see [2.2](#2.2). For metadata registration, see [6.3](#6.3).

---

## Architecture

Diagram: Card System — Key Code Entities

```mermaid
flowchart TD
    A["CardDecorator\ncard_decorator.py"]
    B["CardComponentCollector\ncomponent_serializer.py"]
    C["ComponentStore\ncomponent_serializer.py"]
    D["MetaflowCard\ncard_modules/card.py"]
    E["CardCreator\ncard_creator.py"]
    F["CardProcessManager\ncard_creator.py"]
    G["TaskToDict\nconvert_to_native_type.py"]
    H["CardDatastore\ncard_datastore.py"]
    I["card_cli.py\nview/get/list/create"]
    J["card_client.py\nCard / CardContainer / get_cards"]
    K["Svelte UI\nui/src + main.js + bundle.css"]

    A -->|"task_pre_step: exposes"| B
    B --> C
    A -->|"task_post_step: spawns"| E
    E --> F
    F -->|"Popen card create"| I
    I -->|"instantiates"| D
    D -->|"render(task)"| G
    G -->|"JSON data"| K
    D -->|"save_card()"| H
    B -->|"serialize() runtime JSON"| H
    I -->|"reads/writes"| H
    J -->|"reads"| H
```

Sources: `metaflow/plugins/cards/card_decorator.py`, `metaflow/plugins/cards/card_creator.py`, `metaflow/plugins/cards/card_cli.py`, `metaflow/plugins/cards/card_datastore.py`, `metaflow/plugins/cards/card_client.py`, `metaflow/plugins/cards/component_serializer.py`

---

## Core Abstractions

### `MetaflowCard`

Defined in [metaflow/plugins/cards/card_modules/card.py:8-100]().

All card types inherit from `MetaflowCard`. The desired card type `T` is selected via `@card(type=T)`. After the task finishes, Metaflow instantiates the matching subclass and calls `render(task)`.

| Member | Type | Description |
|---|---|---|
| `type` | `str` | Globally unique identifier used in `@card(type=...)` |
| `RELOAD_POLICY` | `str` | `"on_finish"` (default) or `"never"` |
| `ALLOW_USER_COMPONENTS` | `bool` | If `True`, `current.card.append()` is enabled for this card |
| `RUNTIME_UPDATABLE` | `bool` | If `True`, card accepts live updates via the `runtime/` data path |
| `render(task)` | `str` | Returns the full HTML string for the card |

Constructor signature: `MetaflowCard(options={}, components=[], graph=None)`. `options` comes from `@card(options=...)`, `components` from user `current.card.append()` calls, and `graph` from the flow graph.

Built-in card type classes in `metaflow/plugins/cards/card_modules/basic.py`:

| Class | `type` value | `ALLOW_USER_COMPONENTS` | Description |
|---|---|---|---|
| `DefaultCard` | `"default"` | `True` | Renders artifacts, stdout/stderr, and DAG |
| `BlankCard` | `"blank"` | `True` | Empty card for fully custom content |
| `ErrorCard` | `"error"` | `False` | Rendered when the step fails |

Sources: [metaflow/plugins/cards/card_modules/card.py:8-100](), [metaflow/plugins/cards/card_modules/basic.py:1-60]()

### `MetaflowCardComponent`

Defined in [metaflow/plugins/cards/card_modules/card.py:100-135]().

Base class for all card UI components. `render()` returns a `dict` (JSON-serializable) whose `type` field maps to a Svelte component in the UI. An optional `component_id` string allows real-time updates to target specific components.

The `with_default_component_id` decorator (in the same file) assigns a UUID-based `component_id` at render time if the component doesn't have one already.

Sources: [metaflow/plugins/cards/card_modules/card.py:100-135]()

---

## Component Class Hierarchy

Diagram: `MetaflowCardComponent` Hierarchy

```mermaid
classDiagram
    class MetaflowCardComponent {
        +component_id str
        +render() dict
    }
    class DefaultComponent {
        +type str
    }
    class UserComponent {
        +REALTIME_UPDATABLE bool
        +update()
    }
    class StubComponent {
        +update()
    }
    MetaflowCardComponent <|-- DefaultComponent
    MetaflowCardComponent <|-- UserComponent
    UserComponent <|-- StubComponent
    UserComponent <|-- Artifact
    UserComponent <|-- Table
    UserComponent <|-- Image
    UserComponent <|-- Markdown
    UserComponent <|-- VegaChart
    UserComponent <|-- ProgressBar
    UserComponent <|-- ValueBox
    UserComponent <|-- PythonCode
    UserComponent <|-- EventsTimeline
    UserComponent <|-- JSONViewer
    UserComponent <|-- YAMLViewer
    DefaultComponent <|-- SectionComponent
    DefaultComponent <|-- PageComponent
    DefaultComponent <|-- TableComponent
    DefaultComponent <|-- ImageComponent
    DefaultComponent <|-- LogComponent
    DefaultComponent <|-- DagComponent
    DefaultComponent <|-- TitleComponent
    DefaultComponent <|-- SubTitleComponent
    DefaultComponent <|-- ArtifactsComponent
    DefaultComponent <|-- MarkdownComponent
    DefaultComponent <|-- ErrorComponent
```

Sources: [metaflow/plugins/cards/card_modules/card.py](), [metaflow/plugins/cards/card_modules/components.py](), [metaflow/plugins/cards/card_modules/basic.py]()

---

## User-Facing Components

All user-facing components are subclasses of `UserComponent(MetaflowCardComponent)` in `metaflow/plugins/cards/card_modules/components.py`. They are re-exported from `metaflow/cards.py`.

| Class | JSON `type` | `REALTIME_UPDATABLE` | Description |
|---|---|---|---|
| `Artifact` | `"artifacts"` | Yes | Pretty-prints any Python object via `reprlib` |
| `Table` | `"table"` | Yes | Rows × columns; cells can be strings or other components |
| `Image` | `"image"` | Yes | PNG/JPG/GIF from `bytes`, `PIL.Image`, or Matplotlib figure |
| `Markdown` | `"markdown"` | Yes | Rendered Markdown |
| `VegaChart` | `"vegaChart"` | Yes | Vega-Lite spec + data |
| `ProgressBar` | `"progressBar"` | Yes | Progress indicator with label/value/max/unit |
| `ValueBox` | `"valueBox"` | Yes | KPI-style value display with optional CSS theme |
| `PythonCode` | `"pythonCode"` | Yes | Syntax-highlighted Python code block |
| `EventsTimeline` | `"eventsTimeline"` | Yes | Timeline of labelled events |
| `JSONViewer` | `"jsonViewer"` | No | Collapsible JSON tree view |
| `YAMLViewer` | `"yamlViewer"` | No | Collapsible YAML tree view |
| `Error` | `"error"` | No | Error message display |

`StubComponent` is returned by `ComponentStore.__getitem__` when a component with the requested `id` does not exist. Its `update()` method logs a warning instead of raising.

Sources: [metaflow/plugins/cards/card_modules/components.py:1-50](), [metaflow/cards.py]()

### Internal Components

Used internally by `DefaultCard` and `BlankCard` to construct card content; not intended for direct use in flow code. Defined in `metaflow/plugins/cards/card_modules/basic.py`.

`SectionComponent`, `PageComponent`, `TableComponent`, `ImageComponent`, `LogComponent`, `DagComponent`, `TitleComponent`, `SubTitleComponent`, `ArtifactsComponent`, `MarkdownComponent`, `ErrorComponent`, `TextComponent`.

The `SectionComponent.render_subcomponents()` class method renders a list of `MetaflowCardComponent` instances (and allowed primitive types) into a list of dicts safe to embed in JSON.

Sources: [metaflow/plugins/cards/card_modules/basic.py:58-300]()

---

## `@card` Decorator

`CardDecorator` in `metaflow/plugins/cards/card_decorator.py` is a `StepDecorator` with `allow_multiple = True` (multiple `@card` decorators can stack on a single step).

### Parameters

| Parameter | Default | Description |
|---|---|---|
| `type` | `"default"` | Matches `MetaflowCard.type` |
| `id` | `None` | Identifies this card when multiple are present; must match `CARD_ID_PATTERN` |
| `options` | `{}` | Passed to `MetaflowCard.__init__` |
| `timeout` | `45` | Seconds before card creation subprocess is killed |
| `customize` | `False` | Enable `current.card.append()` even if `ALLOW_USER_COMPONENTS` is not set |
| `refresh_interval` | `5` | Polling interval in seconds for runtime data updates |
| `scope` | `"task"` | Scope of the card (reserved for future use) |
| `rank` | `None` | Optional ordering hint for UIs (`"high"` / `"medium"` / `"low"`) |
| `save_errors` | `True` | Render an error card if the card creation subprocess fails |

### Decorator Lifecycle

| Hook | Action |
|---|---|
| `step_init()` | Counts `CardDecorator` instances on the step via `_set_card_counts_per_step()`; stores config values |
| `task_pre_step()` | Creates `CardComponentCollector`, sets `_is_editable` from card class, increments `step_counter` |
| `task_post_step()` | Calls `CardCreator.create_card()` (or `render_card()` for synchronous mode) |
| `task_finished()` | Calls `CardCreator.wait()` to ensure all processes finish; removes temporary config file |

Sources: [metaflow/plugins/cards/card_decorator.py:45-300]()

### `current.card` — `CardComponentCollector`

`current.card` is a `CardComponentCollector` instance set up in `task_pre_step`. It manages one `ComponentStore` per `@card` decorator on the step.

```python
current.card.append(Artifact(my_obj))           # append to the default card
current.card.extend([Markdown("## Hello"), ...]) # extend the default card
current.card["my_id"].append(Image(bytes_data))  # target a specific card by id
```

`finalize()` is called after all `task_pre_step` hooks complete, establishing which `ComponentStore` is the default target for `current.card.append()`.

Sources: [metaflow/plugins/cards/component_serializer.py:46-350]()

---

## `ComponentStore`

`ComponentStore` in `metaflow/plugins/cards/component_serializer.py` manages components for a single card instance. It behaves as both an ordered list and a keyed dictionary.

| Method | Description |
|---|---|
| `append(component)` | Add one `MetaflowCardComponent` |
| `extend(components)` | Add multiple `MetaflowCardComponent` instances |
| `__getitem__(id)` | Returns the component with `component_id == id`; returns `StubComponent` if not found |
| `__setitem__(id, component)` | Replace a component by id |
| `serialize()` | Returns `{component_id: component.render()}` dict for real-time updates |

Sources: [metaflow/plugins/cards/component_serializer.py:46-150]()

---

## `TaskToDict` — Artifact Data Conversion

`TaskToDict` in `metaflow/plugins/cards/card_modules/convert_to_native_type.py` converts Python task artifacts to JSON-serializable structures for card rendering.

Instantiated as `TaskToDict(only_repr=False, runtime=False, max_artifact_size=None)`.

- `__call__(task, graph=None)` — produces the full task dict: `{stderr, stdout, created_at, finished_at, pathspec, graph, data, images, tables}`.
- `infer_object(artifact_object)` — converts a single Python object.
- `parse_image(data_object)` — returns a `data:image/{type};base64,...` URI if bytes contain a valid image.

### Type Dispatch Table

| Python Type | Serialized Form |
|---|---|
| `str`, `int`, `float`, `bool`, `NoneType` | Pass-through |
| `list`, `tuple`, `set`, `frozenset` | Recursively converted list |
| `dict` | Recursively converted dict |
| `bytes` | Base64 string; auto-promotes to image URI if JPEG/PNG/GIF/WebP |
| `bytearray` | UTF-8 decoded string |
| `datetime.datetime` | `"%Y-%m-%d %I:%M:%S %p"` string |
| `decimal.Decimal` | `float` |
| `pandas.core.frame.DataFrame` | `{full_size, headers, data, truncated}` dict |
| `numpy.ndarray` | `tolist()` |
| `complex` | `str()` |
| `range` | `reprlib.Repr` output |
| `type` | `__name__` string |
| `Exception` | `reprlib.Repr` output |
| Any other | `reprlib.Repr` output |

Objects exceeding `MAX_ARTIFACT_SIZE` (256 MB, defined at [metaflow/plugins/cards/card_modules/convert_to_native_type.py:13]()) are skipped and replaced with a `"skipped"` placeholder. In-memory objects that expand beyond the limit after conversion fall back to `reprlib` repr.

Image type detection uses `metaflow._vendor.imghdr` (a vendored copy of the Python 3.13-removed standard library module).

Sources: [metaflow/plugins/cards/card_modules/convert_to_native_type.py:1-475]()

---

## `CardDatastore`

`CardDatastore` in `metaflow/plugins/cards/card_datastore.py` is a thin adapter over the Metaflow storage backend specifically for card files.

### Storage Root by Backend

| Backend (`storage_type`) | Config Variable |
|---|---|
| `"s3"` | `CARD_S3ROOT` |
| `"azure"` | `CARD_AZUREROOT` |
| `"gs"` | `CARD_GSROOT` |
| `"local"` / `"spin"` | `CARD_LOCALROOT` (or derived from `DATASTORE_LOCAL_DIR`) |

### File Path Layout

```
{root}/{flow_name}/runs/{run_id}/steps/{step_name}/tasks/{task_id}/
    cards/{card_name}-{hash}.html
    cards/{card_name}-{card_id}-{hash}.html
    runtime/{card_name}-{hash}-data.json
```

- `CardPathSuffix.CARD = "cards"` — final rendered HTML
- `CardPathSuffix.DATA = "runtime"` — live update JSON during execution
- `CardNameSuffix.CARD = "html"` — file extension for HTML
- `CardNameSuffix.DATA = "data.json"` — file extension for JSON data

`CardInfo = namedtuple("CardInfo", ["type", "hash", "id", "filename"])` represents one card file.

### Key Methods

| Method | Description |
|---|---|
| `get_storage_root(storage_type)` | Class method; returns root path |
| `get_card_location(base_path, card_name, uuid, card_id, suffix)` | Builds filename |
| `save_card(card_uuid, card_html_data)` | Persists rendered HTML |
| `save_data(card_uuid, data)` | Persists runtime update JSON |
| `get_card_html(path)` | Reads HTML file from backend |
| `get_card_names(card_paths)` | Returns list of `CardInfo` namedtuples |
| `extract_data_paths(card_type, card_hash, card_id)` | Lists runtime data JSON paths |

Sources: [metaflow/plugins/cards/card_datastore.py:1-260]()

---

## Card Creation Process

`CardCreator` in `metaflow/plugins/cards/card_creator.py` manages card generation. It is a class-level singleton (`CardDecorator.card_creator`).

Diagram: Card Creation Subprocess Flow

```mermaid
sequenceDiagram
    participant T as "MetaflowTask"
    participant CD as "CardDecorator\ntask_post_step()"
    participant CC as "CardCreator\ncreate_card()"
    participant PM as "CardProcessManager\n_register_card_process()"
    participant SP as "Subprocess\npython flow.py card create"
    participant MC as "MetaflowCard\n.render(task)"
    participant CDS as "CardDatastore\nsave_card()"

    T->>CD: step finishes
    CD->>CC: create_card(card_uuid, card_type, options, ...)
    CC->>PM: register and spawn process
    PM->>SP: Popen([sys.executable, flow.py, 'card', 'create', '--type', '--uuid', '--options', ...])
    SP->>MC: instantiate MetaflowCard subclass
    MC->>MC: render(task) via TaskToDict
    MC-->>SP: HTML string
    SP->>CDS: save_card(card_uuid, html)
    SP-->>CD: process exits
    CD->>CD: task_finished() checks CardProcessManager
```

`CardProcessManager` maintains `async_card_processes = {card_uuid: {"proc": Popen, "started": float}}`. On `task_finished()`, `CardDecorator` waits up to `timeout` seconds for each registered process.

For synchronous creation (e.g., tests), `CardCreator.render_card()` runs the render step in-process without spawning a subprocess.

Sources: [metaflow/plugins/cards/card_creator.py:1-200](), [metaflow/plugins/cards/card_decorator.py:200-350]()

---

## Real-Time Updates

Cards with `RUNTIME_UPDATABLE = True` support live component updates while the task is running.

**Update flow:**

1. User code calls `component.update(new_value)` (e.g., `progress_bar.update(50)`)
2. `CardDecorator` periodically serializes changed components via `CardComponentCollector.serialize()` → `{component_id: rendered_dict}`
3. Serialized data is written to `CardDatastore.save_data()` in the `runtime/` path
4. The card HTML polls this path at `refresh_interval` seconds
5. `window.metaflow_card_update(dataChanges)` is called (defined in `metaflow/plugins/cards/ui/src/store.ts`)
6. `findAndMutateTree(components, change)` walks the component tree by `id` and mutates the matching node

Components must set `REALTIME_UPDATABLE = True` and implement `update()`. Components that do not implement `update()` log a one-time warning via `_warning_with_component()`.

`RUNTIME_CARD_RENDER_INTERVAL` (config) and the decorator's `refresh_interval` parameter both influence update frequency.

Sources: [metaflow/plugins/cards/component_serializer.py:150-350](), [metaflow/plugins/cards/card_decorator.py:100-200](), [metaflow/plugins/cards/ui/src/store.ts:1-80]()

---

## Svelte UI

The card HTML is a self-contained file that embeds the Svelte application. Source lives in `metaflow/plugins/cards/ui/src/`; compiled output committed to `metaflow/plugins/cards/card_modules/main.js` and `metaflow/plugins/cards/card_modules/bundle.css`.

Built with: Vite 5, Svelte 4, TypeScript 5. Dependencies: `vega`, `vega-lite`, `vega-embed`, `svelte-vega`, `svelte-markdown`, `@iconify/svelte`.

### Key Source Files

| File | Role |
|---|---|
| `src/types.ts` | TypeScript interfaces for all component types (`CardResponse`, `DagStep`, `TableComponent`, etc.) |
| `src/store.ts` | Svelte writable store; exposes `metaflow_card_update` on `window` |
| `src/components/card-component-renderer.svelte` | Top-level dispatcher mapping `type` string → Svelte component |
| `src/components/table-data-renderer.svelte` | Renders individual table cells (may be components or primitives) |
| `src/components/dag/dag.svelte` | DAG visualization root |
| `src/components/dag/step.svelte` | Single step node rendering |
| `src/components/dag/step-wrapper.svelte` | Recursive layout for steps and their children |
| `src/components/dag/connector.svelte` | SVG connector lines between steps |
| `src/components/vega-chart.svelte` | Vega-Lite chart via `svelte-vega` |

### Component Dispatch

`card-component-renderer.svelte` maps type strings to Svelte component constructors in a `typesMap` record. `page` and `section` types recurse via `<svelte:self>` to render nested `contents` arrays.

Supported `type` values in the UI: `artifacts`, `dag`, `heading`, `image`, `log`, `markdown`, `page`, `progressBar`, `section`, `subtitle`, `table`, `text`, `title`, `valueBox`, `vegaChart`, `pythonCode`, `eventsTimeline`, `jsonViewer`, `yamlViewer`.

Sources: [metaflow/plugins/cards/ui/src/types.ts](), [metaflow/plugins/cards/ui/src/store.ts](), [metaflow/plugins/cards/ui/src/components/card-component-renderer.svelte](), [metaflow/plugins/cards/ui/package.json]()

---

## Card CLI Commands

All commands are under the `card` group in `metaflow/plugins/cards/card_cli.py`.

| Command | Description |
|---|---|
| `card view PATHSPEC` | Resolve card and open in browser via `webbrowser` |
| `card get PATHSPEC` | Write card HTML to a file (`--file`) or stdout |
| `card list PATHSPEC` | List available cards; `--as-json` for machine-readable output |
| `card create PATHSPEC` | Internal: instantiate `MetaflowCard`, call `render()`, save to datastore |

### Pathspec Resolution

`resolve_task_from_pathspec(flow_name, pathspec)` accepts:
- `stepname` → latest run, specified step
- `runid/stepname` → specified run+step, first task
- `runid/stepname/taskid` → exact task

`resolve_card(ctx, pathspec, type, hash, card_id)` wraps task resolution and calls `resolve_paths_from_task()` from `card_resolver.py` which filters card files by type, hash, and ID. `resumed_info(task)` follows resumed-task provenance to the origin task's pathspec.

Sources: [metaflow/plugins/cards/card_cli.py:1-300]()

---

## Client API

The client API is in `metaflow/plugins/cards/card_client.py`, exported from `metaflow/cards.py`.

### `get_cards`

```python
from metaflow.cards import get_cards
cards = get_cards(task, type=None, id=None, follow_resumed=True)
# Returns: CardContainer
```

`follow_resumed=True` follows task provenance from resumed runs back to the origin task.

### `Card`

| Member | Type | Description |
|---|---|---|
| `card.type` | `str` | Card type string |
| `card.hash` | `str` | Short hash from the filename |
| `card.id` | `Optional[str]` | Card ID if set via `@card(id=...)` |
| `card.path` | `str` | Full datastore path |
| `card.from_resumed` | `bool` | Whether resolved from a resumed task |
| `card.get()` | `str` | Returns HTML (lazy, cached) |
| `card.view()` | `None` | Opens card in browser (uses `tempfile` + `webbrowser`) |
| `card.get_data()` | `Optional[dict]` | Returns runtime data JSON dict |
| `card._repr_html_()` | `str` | Jupyter notebook inline rendering via `<div class='embed'>` wrapper |

### `CardContainer`

`CardContainer` is an iterable, indexable sequence of `Card` objects:
- `container[0]` — first card
- `container["some_id"]` — lookup by card ID
- `for card in container` — iterate all cards

Sources: [metaflow/plugins/cards/card_client.py:1-280](), [metaflow/cards.py]()

---

## Card Metadata

`CardDecorator` registers card metadata via `_save_metadata()` in `metaflow/plugins/cards/metadata.py`. A `MetaDatum` entry with `field=card_uuid` is written to the Metaflow metadata provider once the card is created. `MetadataStateManager` (defined inline in `card_decorator.py`) ensures each card's metadata is written exactly once, even if the `create` command is called multiple times during a card's lifecycle.

The `_GLOBAL_CARD_INFO` class-level dict on `CardDecorator` collects `{card_uuid: card_info_dict}` across all decorator instances in a step, so every decorator can read the info registered by others.

Sources: [metaflow/plugins/cards/metadata.py](), [metaflow/plugins/cards/card_decorator.py:27-165]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/__init__.py](metaflow/__init__.py)
- [metaflow/exception.py](metaflow/exception.py)
- [metaflow/extension_support/__init__.py](metaflow/extension_support/__init__.py)
- [metaflow/extension_support/plugins.py](metaflow/extension_support/plugins.py)
- [metaflow/plugins/__init__.py](metaflow/plugins/__init__.py)
- [metaflow/plugins/cards/card_datastore.py](metaflow/plugins/cards/card_datastore.py)
- [metaflow/plugins/cards/card_modules/__init__.py](metaflow/plugins/cards/card_modules/__init__.py)
- [metaflow/plugins/cards/card_modules/card.py](metaflow/plugins/cards/card_modules/card.py)
- [metaflow/plugins/cards/card_modules/renderer_tools.py](metaflow/plugins/cards/card_modules/renderer_tools.py)
- [metaflow/plugins/cards/component_serializer.py](metaflow/plugins/cards/component_serializer.py)
- [metaflow/plugins/env_escape/__init__.py](metaflow/plugins/env_escape/__init__.py)
- [metaflow/util.py](metaflow/util.py)
- [metaflow/version.py](metaflow/version.py)
- [test/core/tests/task_exception.py](test/core/tests/task_exception.py)

</details>



## Purpose and Scope

Metaflow's plugin system provides an extensibility mechanism that allows core functionality to be augmented with new decorators, CLI commands, environments, and other components. Plugins are registered via descriptor lists (`*_DESC`) in `metaflow/plugins/__init__.py`, processed by `process_plugins()`, and resolved to actual classes by `resolve_plugins()`. This system supports both built-in plugins distributed with Metaflow and external extension packages.

For details on the registration, processing, and resolution internals, see page [7.1](). For the extension discovery mechanism (how third-party `metaflow_extensions` packages are found and loaded), see page [7.2]().

## Plugin Architecture Overview

The plugin system is built around a central registration and resolution mechanism that categorizes plugins by type and manages their lifecycle from discovery to runtime integration.

**Plugin Architecture Components**

```mermaid
graph TB
    subgraph "Plugin Registry"
        PluginInit["metaflow/plugins/__init__.py"]
        PluginDescLists["*_DESC Lists"]
        ProcessPlugins["process_plugins()"]
    end
    
    subgraph "Plugin Categories"
        StepDecorators["STEP_DECORATORS_DESC"]
        FlowDecorators["FLOW_DECORATORS_DESC"] 
        Environments["ENVIRONMENTS_DESC"]
        Datastores["DATASTORES_DESC"]
        MetadataProviders["METADATA_PROVIDERS_DESC"]
        CLIs["CLIS_DESC"]
    end
    
    subgraph "Plugin Processing"
        ResolvePlugins["resolve_plugins()"]
        GetPlugin["get_plugin()"]
        MergeExtensions["Extension Integration"]
    end
    
    subgraph "Runtime Integration"
        DecoratorImport["_import_plugin_decorators()"]
        CLIGeneration["CLI Command Generation"]
        EnvBootstrap["Environment Bootstrap"]
    end
    
    PluginInit --> PluginDescLists
    PluginDescLists --> StepDecorators
    PluginDescLists --> FlowDecorators
    PluginDescLists --> Environments
    PluginDescLists --> Datastores
    PluginDescLists --> MetadataProviders
    PluginDescLists --> CLIs
    
    ProcessPlugins --> ResolvePlugins
    ResolvePlugins --> GetPlugin
    GetPlugin --> MergeExtensions
    
    MergeExtensions --> DecoratorImport
    MergeExtensions --> CLIGeneration
    MergeExtensions --> EnvBootstrap
```

Sources: [metaflow/plugins/__init__.py:1-272](), [metaflow/extension_support/plugins.py:1-274]()

## Core Plugin Categories

Every plugin category has a corresponding `*_DESC` list in `metaflow/plugins/__init__.py` and an entry in the `_plugin_categories` dict in `metaflow/extension_support/plugins.py`. The `_plugin_categories` dict maps a category key to the function used to extract a plugin's name from its class (or `None` for unnamed plugins like sidecars).

| Category Key | `*_DESC` List | Name Extractor | Example Plugins |
|---|---|---|---|
| `step_decorator` | `STEP_DECORATORS_DESC` | `x.name` | `BatchDecorator`, `KubernetesDecorator`, `CondaStepDecorator` |
| `flow_decorator` | `FLOW_DECORATORS_DESC` | `x.name` | `ScheduleDecorator`, `ProjectDecorator`, `TriggerDecorator` |
| `environment` | `ENVIRONMENTS_DESC` | `x.TYPE` | `CondaEnvironment`, `PyPIEnvironment`, `UVEnvironment` |
| `datastore` | `DATASTORES_DESC` | `x.TYPE` | `S3Storage`, `LocalStorage`, `AzureStorage` |
| `dataclient` | `DATACLIENTS_DESC` | `x.TYPE` | `S3`, `Local`, `Azure` |
| `metadata_provider` | `METADATA_PROVIDERS_DESC` | `x.TYPE` | `ServiceMetadataProvider`, `LocalMetadataProvider` |
| `cli` | `CLIS_DESC` | first command name | `batch`, `kubernetes`, `card`, `argo-workflows` |
| `runner_cli` | `RUNNER_CLIS_DESC` | `x.name` | _(empty by default)_ |
| `sidecar` | `SIDECARS_DESC` | _(None)_ | `SaveLogsPeriodicallySidecar`, `MetadataHeartBeat` |
| `logging_sidecar` | `LOGGING_SIDECARS_DESC` | _(None)_ | `DebugEventLogger`, `NullEventLogger` |
| `monitor_sidecar` | `MONITOR_SIDECARS_DESC` | _(None)_ | `DebugMonitor`, `NullMonitor` |
| `secrets_provider` | `SECRETS_PROVIDERS_DESC` | `x.TYPE` | `InlineSecretsProvider`, `AwsSecretsManagerSecretsProvider` |
| `aws_client_provider` | `AWS_CLIENT_PROVIDERS_DESC` | `x.name` | `Boto3ClientProvider` |
| `gcp_client_provider` | `GCP_CLIENT_PROVIDERS_DESC` | `x.name` | `GcpDefaultClientProvider` |
| `azure_client_provider` | `AZURE_CLIENT_PROVIDERS_DESC` | `x.name` | `AzureDefaultClientProvider` |
| `deployer_impl_provider` | `DEPLOYER_IMPL_PROVIDERS_DESC` | `x.TYPE` | `ArgoWorkflowsDeployer`, `StepFunctionsDeployer` |
| `tl_plugin` | `TL_PLUGINS_DESC` | _(None)_ | `yaml_parser`, `namespaced_event_name` |

`SIDECARS`, `LOGGING_SIDECARS`, and `MONITOR_SIDECARS` are merged into a single `SIDECARS` dict at resolution time. `TL_PLUGINS` are injected into the top-level `metaflow` namespace via `_import_tl_plugins()`.

**Plugin Category to Code Entity Mapping**

```mermaid
graph LR
    subgraph "_plugin_categories [metaflow/extension_support/plugins.py:182-202]"
        StepDec["step_decorator\nx.name"]
        FlowDec["flow_decorator\nx.name"]
        Env["environment\nx.TYPE"]
        DS["datastore\nx.TYPE"]
        MP["metadata_provider\nx.TYPE"]
        CLI["cli\nfirst command"]
        SC["sidecar\nNone"]
        TL["tl_plugin\nNone"]
    end

    subgraph "STEP_DECORATORS_DESC examples [plugins/__init__.py:31-58]"
        BatchDec["BatchDecorator"]
        K8sDec["KubernetesDecorator"]
        CardDec["CardDecorator"]
    end

    subgraph "ENVIRONMENTS_DESC [plugins/__init__.py:76-80]"
        CondaEnv["CondaEnvironment"]
        PyPIEnv["PyPIEnvironment"]
        UVEnv["UVEnvironment"]
    end

    subgraph "TL_PLUGINS_DESC [plugins/__init__.py:174-180]"
        YAMLParser["yaml_parser"]
        EventName["namespaced_event_name"]
    end

    StepDec --> BatchDec
    StepDec --> K8sDec
    StepDec --> CardDec
    Env --> CondaEnv
    Env --> PyPIEnv
    Env --> UVEnv
    TL --> YAMLParser
    TL --> EventName
```

Sources: [metaflow/plugins/__init__.py:30-180](), [metaflow/extension_support/plugins.py:182-202]()

## Plugin Registration and Discovery

Each plugin is registered as a tuple `(name, class_path)` in a `*_DESC` list. Relative class paths (starting with `.`) are resolved to absolute paths by `_resolve_relative_paths()` based on the declaring package.

**Plugin Registration and Processing Flow**

```mermaid
flowchart TD
    subgraph "metaflow/plugins/__init__.py"
        DescLists["STEP_DECORATORS_DESC, FLOW_DECORATORS_DESC,\nENVIRONMENTS_DESC, DATASTORES_DESC, ..."]
        CallProcess["process_plugins(globals())"]
    end

    subgraph "metaflow/extension_support/plugins.py: process_plugins()"
        ResolveRel["_resolve_relative_paths(module_globals)\nConverts '.' paths to absolute"]
        InitEnabled["ENABLED_* = from_conf('ENABLED_*')\n_TOGGLE_* = []"]
        CorePlugins["_get_ext_plugins(module_globals, category)\nReads *_DESC from globals"]
        GetModules["get_modules('plugins')\nDiscovers extension packages"]
        ExtLoop["For each extension module:\nread TOGGLE_*, ENABLED_*, *_DESC"]
        BuildDict["Build _all_*s_dict\n{name: class_path}"]
        ResolveEnabled["Merge ENABLED_* with _TOGGLE_*"]
    end

    DescLists --> CallProcess
    CallProcess --> ResolveRel
    ResolveRel --> InitEnabled
    InitEnabled --> CorePlugins
    CorePlugins --> GetModules
    GetModules --> ExtLoop
    ExtLoop --> BuildDict
    BuildDict --> ResolveEnabled
```

After `process_plugins()` runs, the module holds `ENABLED_<CATEGORY>` (a list of active plugin names) and `_all_<category>s_dict` (a dict of all known `{name: class_path}` pairs) for every category.

Sources: [metaflow/plugins/__init__.py:182](), [metaflow/extension_support/plugins.py:9-84](), [metaflow/extension_support/plugins.py:227-273]()

## Plugin Resolution and Loading

`resolve_plugins(category)` is called at module load time (bottom of `metaflow/plugins/__init__.py`) to produce the final lists and dicts of active plugin classes.

**`resolve_plugins()` Internals**

```mermaid
flowchart TD
    subgraph "resolve_plugins(category) [plugins.py:121-168]"
        ReadEnabled["Read ENABLED_<CATEGORY>\n(list of name strings)"]
        BuildSet["Build set_of_plugins\nHandle +/- prefixes"]
        ForEach["For each name in set_of_plugins"]
        LookupPath["Look up class_path in\n_all_<category>s_dict"]
        CallGetPlugin["get_plugin(category, class_path, name)"]
        ReturnResult["Return List[class] or Dict[name, class]"]
    end

    subgraph "get_plugin(category, class_path, name) [plugins.py:96-118]"
        SplitPath["Split class_path into\nmodule path + class name"]
        ImportMod["importlib.import_module(path)"]
        GetAttr["getattr(module, cls_name)"]
        ValidateName["get_plugin_name() and\nvalidate matches expected name"]
        StoreGlobal["globals()[cls_name] = cls"]
    end

    ReadEnabled --> BuildSet
    BuildSet --> ForEach
    ForEach --> LookupPath
    LookupPath --> CallGetPlugin
    CallGetPlugin --> SplitPath
    SplitPath --> ImportMod
    ImportMod --> GetAttr
    GetAttr --> ValidateName
    ValidateName --> StoreGlobal
    StoreGlobal --> ReturnResult
```

`+name` adds a plugin; `-name` removes one. If `ENABLED_*` is `None` at startup, it is auto-populated with all discovered plugin names plus any `_TOGGLE_*` additions from extensions.

For sidecars and `tl_plugin` (where the name extractor is `None`), `resolve_plugins()` returns a `dict` instead of a list.

Sources: [metaflow/extension_support/plugins.py:96-168]()

## Plugin Configuration and Enablement

Plugin enablement is controlled by `ENABLED_<CATEGORY>` variables (read via `from_conf()` at startup) and `TOGGLE_<CATEGORY>` lists contributed by extension packages.

| Variable | Set By | Effect |
|---|---|---|
| `ENABLED_<CATEGORY>` | Config file / env var / extension override | If non-`None`, exactly this list is used; extension toggles are ignored |
| `TOGGLE_<CATEGORY>` | Extension `mfextinit_*.py` modules | Appended to auto-discovered list when `ENABLED_*` is `None` |

**Toggle syntax** (used inside `ENABLED_*` lists):
- `"name"` — enable plugin
- `"+name"` — add plugin (toggle on)
- `"-name"` — remove plugin (toggle off)

**Configuration Precedence**

```mermaid
flowchart TD
    A["from_conf('ENABLED_<CATEGORY>')"]
    B{"Is ENABLED_* non-None?"}
    C["Use ENABLED_* list as-is\n(ignores TOGGLE_ from extensions)"]
    D["Auto-populate:\nAll discovered names\n+ _TOGGLE_* from extensions"]
    E["resolve_plugins() applies\n+/- prefixes to build final set"]

    A --> B
    B -- "Yes (user/extension set it)" --> C
    B -- "No (None)" --> D
    C --> E
    D --> E
```

Sources: [metaflow/extension_support/plugins.py:14-83](), [metaflow/extension_support/plugins.py:128-139]()

## Runtime Plugin Integration

Once plugins are resolved, they are integrated into the Metaflow runtime through several mechanisms including decorator generation, CLI command registration, and environment setup.

**Plugin Runtime Integration**

```mermaid
graph LR
    subgraph "Plugin Resolution"
        ResolvedPlugins["Resolved Plugin Classes"]
        StepDecorators["STEP_DECORATORS"]
        FlowDecorators["FLOW_DECORATORS"]
        Environments["ENVIRONMENTS"]
        CLICommands["CLI Commands"]
    end
    
    subgraph "Integration Points"
        DecoratorGen["_import_plugin_decorators()<br/>metaflow/__init__.py:136"]
        CLIGen["get_plugin_cli()<br/>metaflow/plugins/__init__.py:182"]
        EnvInit["Environment.init_environment()"]
        RuntimeAccess["current.decorator_name"]
    end
    
    subgraph "User Interface"
        FlowCode["@batch<br/>@conda<br/>@kubernetes"]
        CLIUsage["metaflow batch list<br/>metaflow kubernetes logs"]
        EnvBootstrap["Environment Bootstrap"]
    end
    
    ResolvedPlugins --> StepDecorators
    ResolvedPlugins --> FlowDecorators
    ResolvedPlugins --> Environments
    ResolvedPlugins --> CLICommands
    
    StepDecorators --> DecoratorGen
    CLICommands --> CLIGen
    Environments --> EnvInit
    
    DecoratorGen --> FlowCode
    CLIGen --> CLIUsage
    EnvInit --> EnvBootstrap
    DecoratorGen --> RuntimeAccess
```

The integration process ensures that plugins are available both as importable symbols in the `metaflow` namespace and as runtime components that can be accessed through the `current` object.

Sources: [metaflow/__init__.py:134-136](), [metaflow/plugins/__init__.py:181-194](), [metaflow/plugins/__init__.py:197-219]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/__init__.py](metaflow/__init__.py)
- [metaflow/exception.py](metaflow/exception.py)
- [metaflow/extension_support/__init__.py](metaflow/extension_support/__init__.py)
- [metaflow/extension_support/plugins.py](metaflow/extension_support/plugins.py)
- [metaflow/plugins/__init__.py](metaflow/plugins/__init__.py)
- [metaflow/util.py](metaflow/util.py)
- [test/core/tests/task_exception.py](test/core/tests/task_exception.py)

</details>



This page documents how Metaflow's plugin system works: how plugins are declared, registered, loaded, and resolved at runtime. It covers the descriptor lists in `metaflow/plugins/__init__.py`, the `process_plugins` and `resolve_plugins` machinery in `metaflow/extension_support/plugins.py`, the `merge_lists` helper, and the `ENABLED_*` / `TOGGLE_*` configuration mechanism.

For how third-party extension packages hook into this system via `metaflow_extensions`, see [Extension Support](#7.2). For individual plugin subsystems (cards, environments, metadata providers, etc.), see the respective pages under [Storage and Metadata](#6) and [Environment Management](#5).

---

## Overview

Metaflow's plugin system has two layers:

1. **Core plugin declarations** — lists of `(name, class_path)` tuples defined in `metaflow/plugins/__init__.py` for each plugin category.
2. **Plugin resolution engine** — functions in `metaflow/extension_support/plugins.py` that merge core and extension plugins, apply enable/disable configuration, import the actual classes, and return them for use.

**Plugin lifecycle diagram**

```mermaid
flowchart TD
    A["metaflow/plugins/__init__.py\n*_DESC lists"] -->|"passed to"| B["process_plugins(module_globals)"]
    C["metaflow_extensions\nplugins modules"] -->|"loaded by"| B
    B -->|"builds"| D["_all_<category>s_dict\n(name -> class_path)"]
    B -->|"sets"| E["ENABLED_<CATEGORY>\n(list of names)"]
    D --> F["resolve_plugins(category)"]
    E --> F
    F -->|"imports classes via"| G["get_plugin(category, class_path, name)"]
    G -->|"returns"| H["List or Dict of plugin classes"]
    H -->|"assigned to"| I["STEP_DECORATORS, ENVIRONMENTS,\nMETADATA_PROVIDERS, etc."]
```

Sources: [metaflow/plugins/__init__.py:1-222](), [metaflow/extension_support/plugins.py:1-274]()

---

## Plugin Category Descriptors

Every plugin category has a corresponding `*_DESC` variable in `metaflow/plugins/__init__.py`. Each is a list of `(name, class_path)` tuples where `class_path` may be relative (starting with `.`) to the package.

| Variable | Plugin Category Key | Used As |
|---|---|---|
| `CLIS_DESC` | `cli` | Top-level CLI command groups |
| `RUNNER_CLIS_DESC` | `runner_cli` | Commands accessible via `Runner().<command>()` |
| `STEP_DECORATORS_DESC` | `step_decorator` | `@step`-level decorators |
| `FLOW_DECORATORS_DESC` | `flow_decorator` | Class-level flow decorators |
| `ENVIRONMENTS_DESC` | `environment` | Python environment implementations |
| `METADATA_PROVIDERS_DESC` | `metadata_provider` | Metadata backends |
| `DATASTORES_DESC` | `datastore` | Artifact storage backends |
| `DATACLIENTS_DESC` | `dataclient` | Data client implementations (used by `IncludeFile`) |
| `SIDECARS_DESC` | `sidecar` | Background sidecar processes |
| `LOGGING_SIDECARS_DESC` | `logging_sidecar` | Logging sidecars |
| `MONITOR_SIDECARS_DESC` | `monitor_sidecar` | Monitoring sidecars |
| `AWS_CLIENT_PROVIDERS_DESC` | `aws_client_provider` | AWS credential/client providers |
| `SECRETS_PROVIDERS_DESC` | `secrets_provider` | Secrets backends |
| `GCP_CLIENT_PROVIDERS_DESC` | `gcp_client_provider` | GCP credential providers |
| `AZURE_CLIENT_PROVIDERS_DESC` | `azure_client_provider` | Azure credential providers |
| `DEPLOYER_IMPL_PROVIDERS_DESC` | `deployer_impl_provider` | Deployer implementations |
| `TL_PLUGINS_DESC` | `tl_plugin` | Top-level non-decorator plugins (e.g. parsers) |

Sources: [metaflow/plugins/__init__.py:9-180]()

### Example: Step Decorators

```
STEP_DECORATORS_DESC = [
    ("catch",   ".catch_decorator.CatchDecorator"),
    ("timeout", ".timeout_decorator.TimeoutDecorator"),
    ("batch",   ".aws.batch.batch_decorator.BatchDecorator"),
    ("card",    ".cards.card_decorator.CardDecorator"),
    ...
]
```

The `name` string becomes the decorator's registered name (e.g., `@catch`). The `class_path` is resolved relative to `metaflow.plugins`.

Sources: [metaflow/plugins/__init__.py:31-58]()

---

## `_plugin_categories` Registry

The authoritative set of valid plugin categories is defined in `_plugin_categories` in `metaflow/extension_support/plugins.py`. Each entry maps a category key to a **name extractor function** — a lambda that, given a plugin class, returns the name it is registered under. For sidecar-type categories (which do not expose a name field on the class), the value is `None`.

**Plugin categories and their name extractors**

```mermaid
flowchart LR
    subgraph "Named plugins (extractor returns name)"
        SD["step_decorator\nlambda x: x.name"]
        FD["flow_decorator\nlambda x: x.name"]
        ENV["environment\nlambda x: x.TYPE"]
        MP["metadata_provider\nlambda x: x.TYPE"]
        DS["datastore\nlambda x: x.TYPE"]
        DC["dataclient\nlambda x: x.TYPE"]
        SP["secrets_provider\nlambda x: x.TYPE"]
        DI["deployer_impl_provider\nlambda x: x.TYPE"]
        CLI["cli\nlambda x: list(x.commands)[0]"]
        RC["runner_cli\nlambda x: x.name"]
        ACP["aws_client_provider\nlambda x: x.name"]
        GCP["gcp_client_provider\nlambda x: x.name"]
        AZP["azure_client_provider\nlambda x: x.name"]
    end
    subgraph "Unnamed plugins (extractor is None)"
        SID["sidecar"]
        LOG["logging_sidecar"]
        MON["monitor_sidecar"]
        TL["tl_plugin"]
    end
```

Sources: [metaflow/extension_support/plugins.py:182-202]()

When the extractor is `None`, `resolve_plugins` returns a **dict** (`{name: class}`) instead of a list. This is why `SIDECARS`, `LOGGING_SIDECARS`, and `MONITOR_SIDECARS` are merged together with `.update()` in `metaflow/plugins/__init__.py`.

Sources: [metaflow/plugins/__init__.py:207-212](), [metaflow/extension_support/plugins.py:140-168]()

---

## `process_plugins`: Registration and Merging

`process_plugins(module_globals)` is called once at the bottom of `metaflow/plugins/__init__.py` and is the central step that populates all internal plugin state.

**Step-by-step flow of `process_plugins`**

```mermaid
sequenceDiagram
    participant P as "metaflow/plugins/__init__.py"
    participant PP as "process_plugins()"
    participant RP as "_resolve_relative_paths()"
    participant GM as "get_modules('plugins')"
    participant EXT as "metaflow_extensions\nplugins modules"

    P->>PP: "process_plugins(globals())"
    PP->>RP: "resolve relative class_paths in *_DESC lists"
    PP->>PP: "read ENABLED_<CATEGORY> from config"
    PP->>PP: "init _TOGGLE_<CATEGORY> = []"
    PP->>PP: "build _all_<category>s from core *_DESC"
    PP->>GM: "get extension plugin modules"
    GM->>EXT: "import extension plugin configs"
    EXT-->>PP: "TOGGLE_* and ENABLED_* overrides"
    PP->>PP: "extend _all_<category>s with extension plugins"
    PP->>PP: "build _all_<category>s_dict (name -> class_path)"
    PP->>PP: "finalize ENABLED_<CATEGORY> using toggles"
```

Sources: [metaflow/extension_support/plugins.py:9-83]()

### Relative Path Resolution

Before any merging, `_resolve_relative_paths` rewrites paths like `.batch_decorator.BatchDecorator` into fully qualified paths like `metaflow.plugins.aws.batch.batch_decorator.BatchDecorator`.

Sources: [metaflow/extension_support/plugins.py:238-273]()

### Extension Plugin Merging

Extensions can contribute to any plugin category by defining `<CATEGORY>S_DESC` in their plugin init module. Extensions can also:

- Override `ENABLED_<CATEGORY>` to explicitly set the full enabled list.
- Append to `TOGGLE_<CATEGORY>` with entries like `"+mybatch"` or `"-batch"` to add or remove specific plugins without rewriting the full list.

Sources: [metaflow/extension_support/plugins.py:34-47]()

### Internal Variables Produced

After `process_plugins` runs, for each category the following module-level variables exist in `metaflow/extension_support/plugins.py`:

| Variable Pattern | Contents |
|---|---|
| `_all_<category>s` | `List[Tuple[str, str]]` — all `(name, class_path)` pairs from core + extensions |
| `_all_<category>s_dict` | `Dict[str, str]` — deduplicated, extensions win over core |
| `ENABLED_<CATEGORY>` | `List[str]` — the final set of plugin names that should be activated |
| `_TOGGLE_<CATEGORY>` | `List[str]` — toggle directives from extensions (e.g., `"+name"`, `"-name"`) |

Sources: [metaflow/extension_support/plugins.py:56-83]()

---

## `resolve_plugins`: Loading Plugin Classes

`resolve_plugins(category, path_only=False)` is called after `process_plugins` to import and return the actual plugin classes.

```mermaid
flowchart TD
    A["resolve_plugins(category)"] --> B["read ENABLED_<CATEGORY> list"]
    B --> C["apply +/- toggles to produce set_of_plugins"]
    C --> D["for each name in set_of_plugins"]
    D --> E["look up class_path in _all_<category>s_dict"]
    E --> F["get_plugin(category, class_path, name)"]
    F --> G["importlib.import_module(module_path)"]
    G --> H["getattr(module, class_name)"]
    H --> I["validate name via name_extractor"]
    I --> J["return class"]
    J --> K["named plugin? → append to list\nunnamed plugin? → add to dict"]
```

Sources: [metaflow/extension_support/plugins.py:121-168](), [metaflow/extension_support/plugins.py:96-118]()

The toggle mechanism supports prefixed names in `ENABLED_<CATEGORY>`:

| Entry format | Effect |
|---|---|
| `"batch"` | Activate plugin named `batch` |
| `"+mybatch"` | Add `mybatch` to the active set |
| `"-batch"` | Remove `batch` from the active set |

Sources: [metaflow/extension_support/plugins.py:131-138]()

### Results Assigned in `metaflow/plugins/__init__.py`

After `resolve_plugins` runs, the results are assigned to module-level names:

```
STEP_DECORATORS    = resolve_plugins("step_decorator")     # List of classes
FLOW_DECORATORS    = resolve_plugins("flow_decorator")     # List of classes
ENVIRONMENTS       = resolve_plugins("environment")        # List of classes
METADATA_PROVIDERS = resolve_plugins("metadata_provider")  # List of classes
DATASTORES         = resolve_plugins("datastore")          # List of classes
DATACLIENTS        = resolve_plugins("dataclient")         # List of classes
SIDECARS           = resolve_plugins("sidecar")            # Dict {name: class}
...
```

Sources: [metaflow/plugins/__init__.py:201-222]()

---

## `merge_lists`: Override Merging

`merge_lists(base, overrides, attr)` is a utility for merging two lists of classes where one list should take precedence over the other, using `attr` as the equality key.

```python
merge_lists(CARDS, MF_EXTERNAL_CARDS, "type")
```

Given `base` and `overrides`:
- All items from `overrides` are kept as-is.
- Items from `base` are added only if their `attr` value does not already appear in `overrides`.
- `base` is mutated in-place to hold the merged result.

This is used for cards, which are not filtered through `resolve_plugins` because the card system requires a simpler override model.

Sources: [metaflow/extension_support/plugins.py:85-93](), [metaflow/plugins/__init__.py:269]()

---

## Top-Level Plugin Injection (`TL_PLUGINS`)

`TL_PLUGINS_DESC` holds plugins that are injected directly as names into module globals rather than being used as classes. The function `_import_tl_plugins(globals_dict)` iterates over `TL_PLUGINS` and assigns each plugin object to `globals_dict` under its registered name.

```
TL_PLUGINS_DESC = [
    ("yaml_parser",         ".parsers.yaml_parser"),
    ("requirements_txt_parser", ".pypi.parsers.requirements_txt_parser"),
    ("namespaced_event_name",   ".namespaced_events.namespaced_event_name"),
    ...
]
```

`_import_tl_plugins` is called from `metaflow/__init__.py`, injecting these names into the top-level `metaflow` namespace.

Sources: [metaflow/plugins/__init__.py:174-180](), [metaflow/plugins/__init__.py:272-275](), [metaflow/__init__.py:130-132]()

---

## CLI Plugin Exposure

Two functions in `metaflow/plugins/__init__.py` expose resolved CLI plugins for use by the CLI layer:

| Function | Returns |
|---|---|
| `get_plugin_cli()` | `resolve_plugins("cli")` — list of Click command groups |
| `get_plugin_cli_path()` | `resolve_plugins("cli", path_only=True)` — dict of `{name: class_path}` |
| `get_runner_cli()` | `resolve_plugins("runner_cli")` — runner-specific commands |
| `get_runner_cli_path()` | `resolve_plugins("runner_cli", path_only=True)` |

Sources: [metaflow/plugins/__init__.py:185-198]()

---

## Exception Module

`metaflow/exception.py` defines the base exception hierarchy used throughout Metaflow, including the plugin system. At the bottom of the file, extension exceptions are merged into the module's globals using the extension support machinery:

```python
multiload_globals(get_modules("exceptions"), globals())
```

This allows extension packages to add custom `MetaflowException` subclasses that are visible at the `metaflow.exception` level.

**Core exception hierarchy:**

| Class | Headline |
|---|---|
| `MetaflowException` | `"Flow failed"` — base class |
| `MetaflowExceptionWrapper` | Wraps exceptions for cross-process transport (pickle-safe) |
| `MetaflowInternalError` | Internal errors |
| `MetaflowNotFound` | Object not found |
| `MetaflowNamespaceMismatch` | Namespace violations |
| `MetaflowInvalidPathspec` | Malformed pathspecs |
| `MetaflowDataMissing` | Missing artifact data |
| `MetaflowUnknownUser` | User identity not determinable |
| `InvalidDecoratorAttribute` | Unknown decorator keyword argument |
| `CommandException` | Invalid CLI command invocation |
| `ParameterFieldFailed` | Parameter evaluation error |

Sources: [metaflow/exception.py:1-175]()

`METAFLOW_EXIT_DISALLOW_RETRY = 202` and `METAFLOW_EXIT_ALLOW_RETRY = 203` are special exit codes checked by the task retry machinery.

Sources: [metaflow/exception.py:5-6]()

---

## `metaflow/util.py` Utilities

`metaflow/util.py` provides general-purpose utilities used throughout the codebase, including by the plugin system. Notable entries:

| Function/Class | Purpose |
|---|---|
| `to_unicode(x)` | Convert any object to a `str` |
| `to_bytes(x)` | Convert any object to `bytes` |
| `url_quote(url)` / `url_unquote(url_bytes)` | URL encode/decode |
| `compress_list(lst)` / `decompress_list(lststr)` | Compact encoding for large lists of task IDs |
| `dict_to_cli_options(params)` | Convert a param dict to CLI flag strings |
| `get_username()` | Determine the current user from env vars |
| `resolve_identity()` | Return `user:<name>` or `production:<token>` |
| `cached_property(getter)` | Decorator for lazy-evaluated properties stored on `self` |
| `TempDir` | Context manager for temporary directories |
| `walk_without_cycles(top_root)` | `os.walk` with symlink cycle detection |
| `which(cmd)` | Cross-version `shutil.which` |
| `tar_safe_extract(tar, path)` | Path-traversal-safe `tar.extractall` |
| `get_metaflow_root()` | Return the directory containing the `metaflow` package |
| `version_parse` | Re-exported from vendored `packaging.version` |

Sources: [metaflow/util.py:1-664]()

`dict_to_cli_options` has special handling for `decospecs` (mapped to `--with`), `config` / `config_value`, and values starting with `$` (passed unquoted for shell expansion).

Sources: [metaflow/util.py:416-457]()

---

# Page: Extension Support

# Extension Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/__init__.py](metaflow/__init__.py)
- [metaflow/exception.py](metaflow/exception.py)
- [metaflow/extension_support/__init__.py](metaflow/extension_support/__init__.py)
- [metaflow/extension_support/plugins.py](metaflow/extension_support/plugins.py)
- [metaflow/plugins/__init__.py](metaflow/plugins/__init__.py)
- [metaflow/plugins/cards/card_datastore.py](metaflow/plugins/cards/card_datastore.py)
- [metaflow/plugins/cards/card_modules/__init__.py](metaflow/plugins/cards/card_modules/__init__.py)
- [metaflow/plugins/cards/card_modules/card.py](metaflow/plugins/cards/card_modules/card.py)
- [metaflow/plugins/cards/card_modules/renderer_tools.py](metaflow/plugins/cards/card_modules/renderer_tools.py)
- [metaflow/plugins/cards/component_serializer.py](metaflow/plugins/cards/component_serializer.py)
- [metaflow/plugins/env_escape/__init__.py](metaflow/plugins/env_escape/__init__.py)
- [metaflow/util.py](metaflow/util.py)
- [metaflow/version.py](metaflow/version.py)
- [test/core/tests/task_exception.py](test/core/tests/task_exception.py)

</details>



This page documents Metaflow's extension support system: how third-party packages are discovered, loaded, and integrated into core Metaflow at runtime. The scope is the `metaflow/extension_support/` module and its interaction with `metaflow/__init__.py`, `metaflow/plugins/__init__.py`, and related callsites.

For the plugin registry that this system feeds into (the descriptor lists and `resolve_plugins`), see [Plugin Architecture](#7.1). For environment-escape IPC, which also uses `get_modules`, see [Environment Escape](#5.3).

---

## Overview

Metaflow's extension system allows third-party Python packages to contribute new decorators, CLI commands, environments, metadata providers, card types, exceptions, and top-level symbols to `metaflow` without modifying the core codebase. The convention is that all extension packages must provide a **namespace package** rooted at `metaflow_extensions` (the value of `EXT_PKG`).

```
metaflow_extensions/
  <org_name>/          # "top-level package" (tl_package)
    plugins/
      mfextinit_<id>.py
    toplevel/
      mfextinit_<id>.py
    exceptions/
      mfextinit_<id>.py
    ...
```

Each sub-directory under `<org_name>` that matches a known **extension point** name is a contribution to that extension point.

Sources: [metaflow/extension_support/__init__.py:20-60]()

---

## Key Constants and Named Tuples

| Symbol | Value / Type | Purpose |
|--------|-------------|---------|
| `EXT_PKG` | `"metaflow_extensions"` | Root namespace for all extensions |
| `EXT_CONFIG_REGEXP` | `^mfextinit_[a-zA-Z0-9_-]+\.py$` | Matches init/config files in extension points |
| `EXT_META_REGEXP` | `^mfextmeta_[a-zA-Z0-9_-]+\.py$` | Matches metadata files (packaging hints) |
| `EXT_EXCLUDE_SUFFIXES` | `[".pyc"]` | Suffixes excluded when packaging extensions |
| `DEBUG_EXT` | `bool` from `METAFLOW_DEBUG_EXT` | Enable verbose extension debug output |
| `EXTENSIONS_SEARCH_DIRS` | from `METAFLOW_EXTENSIONS_SEARCH_DIRS` | Restrict discovery to specific directories |
| `MFExtPackage` | `namedtuple(package_name, tl_package, config_module)` | Represents a discovered extension package at an extension point |
| `MFExtModule` | `namedtuple(package_name, tl_package, module)` | Represents a loaded extension module |

Sources: [metaflow/extension_support/__init__.py:82-99]()

---

## Extension Points

Extension points are predefined sub-paths inside `metaflow_extensions/<org>/` that Metaflow inspects during loading. More specific paths are listed first to ensure correct precedence.

| Extension Point | What it contributes |
|----------------|---------------------|
| `plugins.env_escape` | Additional environment-escape configurations |
| `plugins.cards` | Additional card types |
| `plugins.datatools` | Additional data tools |
| `plugins` | Step/flow decorators, CLI commands, environments, etc. |
| `config` | Configuration overrides |
| `exceptions` | Additional exception classes |
| `toplevel` | Symbols and submodules to expose at `metaflow.*` |
| `cmd` | Additional CLI command groups |
| `alias` | Module alias declarations |

Sources: [metaflow/extension_support/__init__.py:341-351]()

---

## Package Discovery

**Discovery flow diagram**

```mermaid
flowchart TD
    A["metaflow import"] --> B["_get_extension_packages()"]
    B --> C{"INFO file\npresent?"}
    C -->|"yes"| D["Load ext_info from\nread_info_file()"]
    C -->|"no"| E["importlib.import_module('metaflow_extensions')"]
    E -->|"ImportError"| F["Return empty dicts"]
    E -->|"success"| G["Walk submodule_search_locations"]
    G --> H["Discover installed distributions\nmetadata.distributions()"]
    H --> I["Check top_level.txt == 'metaflow_extensions'"]
    I --> J["process_file() per file\nin distribution"]
    J --> K["Populate extension_points_to_pkg\nand mf_ext_packages"]
    G --> L["Discover PYTHONPATH packages\nnot in any distribution"]
    L --> K
    K --> M["Return all_packages,\npkgs_per_extension_point"]
```

Sources: [metaflow/extension_support/__init__.py:361-651]()

`_get_extension_packages()` runs once at import time and produces two structures:

- `_all_packages`: `dict[dist_name -> {root_paths, files, meta_module, ...}]`
- `_pkgs_per_extension_point`: `dict[extension_point -> dict[dist_name -> dict[tl_package -> MFExtPackage]]]`

These are stored as module-level globals. If an INFO file is present (produced by `dump_module_info()`), the pre-computed results are used directly, which is what happens when code runs from a packaged artifact on a remote compute node.

Sources: [metaflow/extension_support/__init__.py:361-381]()

---

## Core API Functions

**Function interaction diagram**

```mermaid
flowchart LR
    subgraph "extension_support/__init__.py"
        GM["get_modules(extension_point)"]
        LM["load_module(module_name)"]
        LG["load_globals(module, dst_globals)"]
        AS["alias_submodules(module, tl_package, ext_point)"]
        LLA["lazy_load_aliases(aliases)"]
        MG["multiload_globals(modules, dst_globals)"]
        MA["multiload_all(modules, ext_point, dst_globals)"]
    end

    GM -->|"returns list of MFExtModule"| LG
    GM -->|"returns list of MFExtModule"| AS
    LM -->|"returns module"| LG
    AS -->|"returns alias dict"| LLA
    LLA -->|"inserts _LazyFinder\ninto sys.meta_path"| SP["sys.meta_path"]
    MG --> LG
    MA --> AS
    MA --> LG
```

Sources: [metaflow/extension_support/__init__.py:102-320]()

### `get_modules(extension_point)`

Returns a list of `MFExtModule` namedtuples for all packages contributing to the given extension point. Internally loads the `mfextinit_*.py` config file for each package via `_get_extension_config()`.

### `load_globals(module, dst_globals, extra_indent=False)`

Copies all non-dunder, non-module attributes from `module.__dict__` into `dst_globals`. Used to merge extension symbols into a target namespace (e.g., `metaflow.__init__`'s `globals()`).

### `alias_submodules(module, tl_package, extension_point, extra_indent=False)`

Scans a loaded module for:
1. Submodules whose `__package__` starts with `metaflow_extensions.<tl_package>` — these are automatically aliased.
2. Names listed in `module.__mf_promote_submodules__` — these are explicitly promoted.

Returns a dict mapping `"metaflow.<name>"` → `"metaflow_extensions.<tl_package>.<ext_point>.<name>"` (or the module object directly).

### `lazy_load_aliases(aliases)`

Takes the dict from `alias_submodules` and prepends a `_LazyFinder` instance to `sys.meta_path`. `_LazyFinder` is a `MetaPathFinder` + `Loader` that intercepts `import metaflow.X` and transparently redirects it to the aliased module path, loading it on first access.

### `multiload_globals` / `multiload_all`

Convenience wrappers that call `load_globals` or `alias_submodules` + `load_globals` on each module in the list returned by `get_modules`.

Sources: [metaflow/extension_support/__init__.py:102-320]()

---

## Module Aliasing Mechanism

The aliasing system makes `import metaflow.X` work even when `X` physically lives in `metaflow_extensions.<org>.toplevel.X`.

**Alias resolution diagram**

```mermaid
sequenceDiagram
    participant "user code" as U
    participant "sys.meta_path" as MP
    participant "_LazyFinder" as LF
    participant "importlib" as IL
    participant "metaflow_extensions.org.toplevel.X" as EXT

    U->>MP: "import metaflow.X"
    MP->>LF: "find_spec('metaflow.X', ...)"
    LF->>LF: "lookup in _aliases dict"
    LF->>IL: "importlib.import_module(aliased_path)"
    IL->>EXT: "load module"
    EXT-->>LF: "module object"
    LF-->>MP: "ModuleSpec pointing to aliased module"
    MP-->>U: "module object registered as metaflow.X"
```

The `_aliased_modules` list (module-level global in `extension_support/__init__.py`) accumulates all aliases registered, and is exposed via `get_aliased_modules()` for use by tools like Pylint.

Sources: [metaflow/extension_support/__init__.py:303-306](), [metaflow/extension_support/__init__.py:184-185]()

---

## Plugin Integration

`metaflow/extension_support/plugins.py` bridges the extension discovery system with the plugin registry in `metaflow/plugins/__init__.py`.

### `process_plugins(module_globals)`

Called at the bottom of `metaflow/plugins/__init__.py` with `globals()`. It:

1. Calls `_resolve_relative_paths(module_globals)` to convert all relative class paths (e.g. `.batch.batch_decorator.BatchDecorator`) to fully qualified paths.
2. For each plugin category, reads the `ENABLED_<CATEGORY>` configuration value and initializes `_TOGGLE_<CATEGORY>` to `[]`.
3. Calls `get_modules("plugins")` to find all extension plugin modules.
4. For each extension module, collects `TOGGLE_<CATEGORY>` lists (appended) and `ENABLED_<CATEGORY>` values (overriding).
5. Calls `_resolve_relative_paths` on each extension module's `__dict__`.
6. Builds `_all_<category>s` lists and `_all_<category>s_dict` dicts.

### `resolve_plugins(category, path_only=False)`

Called after `process_plugins`. Reads `ENABLED_<CATEGORY>`, processes `+`/`-` toggles, and returns either a list of loaded plugin classes or a dict of name→class_path (if `path_only=True`).

### `merge_lists(base, overrides, attr)`

Used specifically for cards. Merges two lists of plugin classes by comparing `attr` (e.g. `"type"`), preferring entries from `overrides`.

**Plugin category table**

| Category key | Name extractor |
|---|---|
| `step_decorator` | `lambda x: x.name` |
| `flow_decorator` | `lambda x: x.name` |
| `environment` | `lambda x: x.TYPE` |
| `metadata_provider` | `lambda x: x.TYPE` |
| `datastore` | `lambda x: x.TYPE` |
| `dataclient` | `lambda x: x.TYPE` |
| `secrets_provider` | `lambda x: x.TYPE` |
| `deployer_impl_provider` | `lambda x: x.TYPE` |
| `gcp_client_provider` | `lambda x: x.name` |
| `azure_client_provider` | `lambda x: x.name` |
| `aws_client_provider` | `lambda x: x.name` |
| `sidecar` | `None` (dict return) |
| `logging_sidecar` | `None` (dict return) |
| `monitor_sidecar` | `None` (dict return) |
| `cli` | `lambda x: list(x.commands)[0]` |
| `runner_cli` | `lambda x: x.name` |
| `tl_plugin` | `None` (dict return) |

Sources: [metaflow/extension_support/plugins.py:182-202](), [metaflow/extension_support/plugins.py:9-83]()

---

## Integration at Startup

**Startup integration diagram**

```mermaid
flowchart TD
    A["metaflow/__init__.py"] --> B["get_modules('toplevel')"]
    B --> C{"module_overrides\nin module.__dict__?"}
    C -->|"yes"| D["load_module(override_module_path)"]
    D --> E["alias_submodules()\n+ lazy_load_aliases()"]
    C -->|"no"| F["continue"]
    A --> G["load core metaflow symbols"]
    A --> H["get_modules('toplevel') again\nfor tl_module"]
    H --> I["load_globals(extension_module, globals())"]
    I --> J["alias_submodules()\n+ lazy_load_aliases()"]

    K["metaflow/exception.py"] --> L["get_modules('exceptions')"]
    L --> M["multiload_globals(modules, globals())"]

    N["metaflow/plugins/__init__.py"] --> O["process_plugins(globals())"]
    O --> P["get_modules('plugins')"]
    P --> Q["resolve_plugins(category)\nfor each category"]

    R["metaflow/plugins/cards/card_modules/__init__.py"] --> S["get_modules('plugins.cards')"]
    S --> T["_load_external_cards()\n→ MF_EXTERNAL_CARDS"]
    T --> U["merge_lists(CARDS, MF_EXTERNAL_CARDS, 'type')"]
```

Sources: [metaflow/__init__.py:48-203](), [metaflow/exception.py:163-175](), [metaflow/plugins/__init__.py:1-8](), [metaflow/plugins/cards/card_modules/__init__.py:1-95]()

### Toplevel override loading

`metaflow/__init__.py` first scans for `module_overrides` in each toplevel extension module. If present, the override module is loaded and its submodules are aliased before any core metaflow symbols are defined. This allows an extension to patch metaflow internals before they are exposed.

[metaflow/__init__.py:62-92]()

### Toplevel symbol loading

After core symbols are loaded, `metaflow/__init__.py` iterates `_tl_modules` and calls `load_globals` + `alias_submodules` for each, injecting extension-contributed symbols directly into the `metaflow` namespace.

[metaflow/__init__.py:169-179]()

---

## Packaging Extensions

When a Metaflow run is executed remotely (e.g., on Batch or Kubernetes), extension code must be included in the code package. The packaging API is:

| Function | Purpose |
|---|---|
| `package_mfext_package(package_name)` | Yields `(source_path, dest_path)` tuples for files of one extension |
| `package_mfext_all()` | Yields tuples for all discovered extensions, plus a synthetic `metaflow_extensions/__init__.py` |
| `dump_module_info(all_packages, pkgs_per_extension_point)` | Returns `("ext_info", [all_packages, pkgs_per_extension_point])` for embedding in the INFO file |
| `get_extensions_in_dir(d)` | Discover extensions rooted at directory `d` (ignores the INFO file) |
| `extension_info(packages)` | Returns version/name metadata suitable for storing in `_graph_info` |
| `update_package_info(pkg_to_update, package_name, **kwargs)` | Adds extra keys (e.g., `extension_name`, `package_version`) to a package record |

When the code package is unpacked on a remote node, `read_info_file()` in `_get_extension_packages()` reads the pre-computed `ext_info` and skips the full filesystem scan. The synthetic `__init__.py` prevents Python from searching elsewhere on the system for more `metaflow_extensions` packages.

Sources: [metaflow/extension_support/__init__.py:127-229](), [metaflow/extension_support/__init__.py:214-222]()

---

## External Cards

Card extensions follow a slightly different path because cards predate the general extension mechanism. `metaflow/plugins/cards/card_modules/__init__.py` calls `get_modules("plugins.cards")` and then iterates the resulting modules' `CARDS` lists, collecting subclasses of `MetaflowCard`. These are collected into `MF_EXTERNAL_CARDS`.

Back in `metaflow/plugins/__init__.py`, `merge_lists(CARDS, MF_EXTERNAL_CARDS, "type")` merges them with the built-in `CARDS` list, preferring external cards when `type` collides.

Sources: [metaflow/plugins/cards/card_modules/__init__.py:19-95](), [metaflow/plugins/__init__.py:224-269]()

---

## Environment Escape Integration

`metaflow/plugins/env_escape/__init__.py` also uses `get_modules("plugins.env_escape")` to discover additional escape-configuration directories contributed by extensions. These directories (named `emulate_<module_name>`) provide the configuration for the IPC proxy system.

[metaflow/plugins/env_escape/__init__.py:86-91]()

---

## Debugging

Set `METAFLOW_DEBUG_EXT=1` in the environment to enable verbose output from the extension system. All debug messages are printed to `stderr` via the `_ext_debug(*args)` function.

Sources: [metaflow/extension_support/__init__.py:89-91](), [metaflow/extension_support/__init__.py:354-358]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADOPTERS.md](ADOPTERS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/metaflow.svg](docs/metaflow.svg)
- [docs/multicloud.png](docs/multicloud.png)
- [docs/prototype-to-prod.png](docs/prototype-to-prod.png)
- [metaflow/py.typed](metaflow/py.typed)
- [metaflow/pylint_wrapper.py](metaflow/pylint_wrapper.py)
- [setup.py](setup.py)
- [test_runner](test_runner)
- [tox.ini](tox.ini)

</details>



This guide provides technical information for developers contributing to Metaflow. It covers the contribution workflow, environment setup, package structure, testing infrastructure, and CI/CD processes.

## Overview

Metaflow's development infrastructure consists of four main components:

| Component | Description | Detail Page |
|-----------|-------------|-------------|
| **Development Environment** | Minikube/Tilt local stack + `metaflow-dev` CLI | Page 8.1 |
| **Type Stubs** | `StubGenerator` for IDE type annotations | Page 8.2 |
| **Testing Framework** | `MetaflowTest` + unit/integration/data test suites | Page 8.3 |
| **CI/CD Pipeline** | GitHub Actions for testing, stubs, and PyPI publishing | Page 8.4 |

Developer Infrastructure Map:
```mermaid
graph TB
    subgraph DevEnv["Development Environment (8.1)"]
        make_wrapper["metaflow/cmd/make_wrapper.py\nmetaflow-dev CLI"] --> Makefile["devtools/Makefile"]
        Makefile --> Minikube["Minikube + Docker"]
        Makefile --> Tilt["devtools/Tiltfile\nTilt Orchestration"]
        Tilt --> MinIO["MinIO (S3)"]
        Tilt --> Postgres["PostgreSQL (metadata)"]
        Tilt --> Argo["Argo Workflows"]
    end

    subgraph Testing["Testing (8.3)"]
        UnitTests["test/unit/\npytest unit tests"]
        IntegTests["test/core/\nMetaflowTest framework"]
        DataTests["test/data/\nS3/storage tests"]
    end

    subgraph Stubs["Type Stubs (8.2)"]
        StubGenerator["metaflow/cmd/develop/stub_generator.py\nStubGenerator"]
        StubsCLI["metaflow develop stubs"]
    end

    subgraph CICD["CI/CD (8.4)"]
        TestYml[".github/workflows/test.yml"]
        PublishYml[".github/workflows/publish.yml"]
        TestStubsYml[".github/workflows/test-stubs.yml"]
    end

    DevEnv --> Testing
    Testing --> CICD
    Stubs --> CICD
```

Sources:
- [metaflow/cmd/make_wrapper.py:34-49]()
- [setup.py:59-63]()
- [CONTRIBUTING.md:1-50]()

## Contribution Workflow

The standard workflow for contributing to Metaflow:

Contribution Process:
```mermaid
flowchart LR
    Fork["Fork + Clone\ngithub.com/Netflix/metaflow"] --> Install["pip install -e .\nEditable install"]
    Install --> PreCommit["pre-commit install\nAuto-formatting (black)"]
    PreCommit --> Develop["Develop + Write Tests"]
    Develop --> UnitTest["cd test/unit\npython -m pytest -v"]
    UnitTest --> PR["Pull Request\n.github/pull_request_template.md"]
    PR --> CI["GitHub Actions\ntest.yml + test-stubs.yml"]
    CI --> Review["Code Review\n2-7 business days"]
    Review --> Merge["Merge to master"]
    Merge --> Release["Tagged Release"]
    Release --> Publish["publish.yml\nPyPI deploy"]
```

### Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/metaflow.git
cd metaflow
pip install -e .
pip install pre-commit && pre-commit install
cd test/unit && python -m pytest -v
```

For cloud features (S3, Kubernetes), a full local stack is available via the `metaflow-dev` CLI backed by `devtools/Makefile`. See page 8.1 for full setup instructions.

### PR Requirements

| Requirement | Details |
|-------------|---------|
| **Bug fixes** | Must include a regression test |
| **New features** | Tests expected |
| **Code style** | `black` formatter via `pre-commit` |
| **PR description** | Use `.github/pull_request_template.md` |
| **AI disclosure** | Disclose AI tool usage in PR template |

### Core Runtime Areas

Changes to the following paths have a higher acceptance bar and require an issue link, minimal reproduction, and technical rationale:

| Area | Paths |
|------|-------|
| Execution engine | `metaflow/runtime.py`, `metaflow/task.py`, `metaflow/flowspec.py` |
| Subprocess management | `metaflow/runner/metaflow_runner.py`, `metaflow/runner/subprocess_manager.py` |
| CLI plumbing | `metaflow/cli.py`, `metaflow/cli_components/`, `metaflow/runner/click_api.py` |
| Datastore | `metaflow/datastore/`, `metaflow/plugins/datastores/` |
| Metadata | `metaflow/metadata_provider/`, `metaflow/plugins/metadata_providers/` |
| Config/parameters | `metaflow/metaflow_config.py`, `metaflow/parameters.py`, `metaflow/user_configs/` |
| Decorators (core) | `metaflow/decorators.py` |
| Graph/DAG | `metaflow/graph.py` |
| Orchestrator plugins | `metaflow/plugins/argo/`, `metaflow/plugins/aws/batch/`, `metaflow/plugins/kubernetes/` |

Core Runtime changes are subtle because Metaflow executes user code across subprocess and worker-process boundaries. A fix that appears to work in simple testing may fail silently in production (e.g., Kubernetes, Batch, Argo) where output must propagate across these boundaries.

### Code Style

Metaflow uses [black](https://black.readthedocs.io/) for Python formatting and [numpydoc](https://numpydoc.readthedocs.io/) style for docstrings. `pre-commit install` handles formatting automatically on commit.

Sources:
- [CONTRIBUTING.md:24-44]()
- [CONTRIBUTING.md:86-142]()
- [CONTRIBUTING.md:239-295]()
- [.github/pull_request_template.md:1-94]()

## Testing

Metaflow has three test suites targeting different layers of the system:

Test Suite Structure:
```mermaid
graph TB
    subgraph Unit["test/unit/ — Unit Tests"]
        UnitPytest["pytest\nFast, isolated component tests"]
    end

    subgraph Integration["test/core/ — Integration Tests"]
        RunTests["run_tests.py\ntest runner"]
        MetaflowTest["MetaflowTest\nbase class"]
        FlowFormatter["FlowFormatter\ngenerates flow source code"]
        CliCheck["CliCheck\nvalidates via CLI commands"]
        MetadataCheck["MetadataCheck\nvalidates via Client API"]
        RunTests --> MetaflowTest
        MetaflowTest --> FlowFormatter
        MetaflowTest --> CliCheck
        MetaflowTest --> MetadataCheck
    end

    subgraph Data["test/data/ — Data Tests"]
        DataPytest["pytest + benchmark\nS3/storage layer tests"]
    end
```

### Running Tests Locally

| Test Suite | Command |
|------------|---------|
| Unit tests | `cd test/unit && python -m pytest -v` |
| Integration tests | `cd test/core && PYTHONPATH=$(pwd)/../../ python run_tests.py --debug --contexts dev-local` |
| Specific integration test | `python run_tests.py --debug --contexts dev-local --tests YourTestName` |
| Data/S3 tests | `cd test/data && python -m pytest -x -s -v --benchmark-skip` |

### Test Requirements

| Change Type | Testing Requirement |
|-------------|---------------------|
| Bug fix | **Mandatory** — test that reproduces the bug |
| New feature | **Expected** — tests covering the functionality |
| Refactoring | **Required** — existing tests must pass |
| Documentation | Not required (unless code examples) |

Full details of the `MetaflowTest` framework, `CliCheck`, `MetadataCheck`, `FlowFormatter`, and how integration tests are structured are documented in page 8.3.

Sources:
- [CONTRIBUTING.md:159-195]()
- [test_runner:1-31]()
- [tox.ini:1-6]()

## CI/CD Pipeline

Metaflow uses three GitHub Actions workflows:

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `test.yml` | push to master, pull_request | Runs pre-commit, Python 3.7–3.13 matrix tests, R tests via `tox` |
| `test-stubs.yml` | pull_request | Validates type stubs with `mypy` across Python versions |
| `publish.yml` | release published | Calls test workflows, generates stubs via `StubGenerator`, publishes to PyPI |

CI/CD Workflow Relationships:
```mermaid
flowchart TD
    PR["pull_request event"] --> test_yml[".github/workflows/test.yml"]
    PR --> test_stubs_yml[".github/workflows/test-stubs.yml"]
    Push["push to master"] --> test_yml
    Release["release published"] --> publish_yml[".github/workflows/publish.yml"]
    publish_yml --> CallTest["calls test.yml"]
    publish_yml --> CallStubs["calls test-stubs.yml"]
    publish_yml --> DeployJob["deploy job"]
    DeployJob --> StubGen["StubGenerator.write_out()"]
    StubGen --> BuildMetaflow["setup.py sdist bdist_wheel\nmetaflow"]
    StubGen --> BuildStubs["stubs/setup.py sdist bdist_wheel\nmetaflow-stubs"]
    BuildMetaflow --> PyPI["pypa/gh-action-pypi-publish"]
    BuildStubs --> PyPI
```

Full documentation of the `test.yml` matrix strategy, `test-stubs.yml` mypy validation, CodeQL security analysis, and publishing steps is in page 8.4.

Sources:
- [setup.py:59-63]()
- [CONTRIBUTING.md:296-330]()

## Package Structure

Metaflow is distributed as a Python package with specific configuration for dependencies, entry points, and included files.

Package Configuration and Structure:
```mermaid
graph TB
    subgraph PackageConfig["setup.py Configuration"]
        SetupPy["setup.py"] --> VersionExtraction["version extraction\nmetaflow/version.py"]
        SetupPy --> PackageDiscovery["find_packages()\nexclude metaflow_test"]
        SetupPy --> EntryPoints["Entry Points"]
        SetupPy --> PackageData["Package Data"]
        SetupPy --> DataFiles["Data Files"]
    end
    
    subgraph EntryPoints["Console Scripts"]
        MetaflowCLI["metaflow=metaflow.cmd.main_cli:start"]
        MetaflowDevCLI["metaflow-dev=metaflow.cmd.make_wrapper:main"]
    end
    
    subgraph PackageData["Included Package Data"]
        Tutorials["tutorials/*/*"]
        EnvEscapeConfigs["plugins/env_escape/configurations/*/*"]
        TypedMarker["py.typed"]
        StubFiles["**/*.pyi"]
    end
    
    subgraph DataFiles["Shared Data Files"]
        DevtoolsFiles["share/metaflow/devtools\nfind_devtools_files()"]
    end
    
    subgraph Dependencies["Package Dependencies"]
        CoreDeps["install_requires\nrequests, boto3"]
        ExtrasDeps["extras_require\nstubs: metaflow-stubs"]
    end
    
    PackageConfig --> EntryPoints
    PackageConfig --> PackageData
    PackageConfig --> DataFiles
    PackageConfig --> Dependencies
```

Sources:
- [setup.py:4-6]()
- [setup.py:46]()
- [setup.py:59-63]()
- [setup.py:50-57]()
- [setup.py:64-67]()

### Package Metadata and Configuration

The `setup.py` defines key package characteristics:

| Configuration | Value | Description |
|---------------|-------|-------------|
| Package Discovery | `find_packages(exclude=["metaflow_test"])` | Includes all packages except test suite |
| Python Support | 3.6, 3.7, 3.8, 3.9, 3.10, 3.11, 3.12, 3.13 | Supported Python versions |
| Core Dependencies | `requests`, `boto3` | Required for basic functionality |
| Optional Dependencies | `metaflow-stubs` | Type stubs for development |

### Included Files and Data

The package includes several types of non-Python files:

1. **Tutorials**: Pattern `tutorials/*/*` for user examples
2. **Environment Configurations**: `plugins/env_escape/configurations/*/*` 
3. **Type Information**: `py.typed` marker and `**/*.pyi` stub files
4. **Development Tools**: Files from `devtools/` directory via `find_devtools_files()`

The `find_devtools_files()` function recursively discovers development tools:

```python
def find_devtools_files():
    filepaths = []
    for path in glob.iglob("devtools/**/*", recursive=True):
        if os.path.isfile(path):
            filepaths.append(path)
    return filepaths
```

Sources:
- [setup.py:8-13]()
- [setup.py:50-57]()
- [setup.py:58]()
- [setup.py:26-39]()
- [metaflow/py.typed:1]()

## Conclusion

This guide provides an overview of the development workflow and tools for contributing to Metaflow. Remember to:

1. Set up the development environment with `metaflow-dev up`
2. Test your changes locally with `tox`
3. Create a pull request to the main repository
4. Address any issues found in CI or code review

For more detailed information, refer to:
- [Development Setup](#7.1)
- [Testing Framework](#7.2)
- [CI/CD Pipeline](#7.3)

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADOPTERS.md](ADOPTERS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [devtools/Makefile](devtools/Makefile)
- [devtools/Tiltfile](devtools/Tiltfile)
- [devtools/pick_services.sh](devtools/pick_services.sh)
- [docs/metaflow.svg](docs/metaflow.svg)
- [docs/multicloud.png](docs/multicloud.png)
- [docs/prototype-to-prod.png](docs/prototype-to-prod.png)
- [metaflow/cmd/make_wrapper.py](metaflow/cmd/make_wrapper.py)
- [metaflow/plugins/argo/exit_hooks.py](metaflow/plugins/argo/exit_hooks.py)
- [metaflow/plugins/exit_hook/__init__.py](metaflow/plugins/exit_hook/__init__.py)
- [metaflow/plugins/exit_hook/exit_hook_decorator.py](metaflow/plugins/exit_hook/exit_hook_decorator.py)
- [metaflow/plugins/exit_hook/exit_hook_script.py](metaflow/plugins/exit_hook/exit_hook_script.py)
- [metaflow/py.typed](metaflow/py.typed)
- [metaflow/pylint_wrapper.py](metaflow/pylint_wrapper.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [test_runner](test_runner)
- [tox.ini](tox.ini)

</details>



This document covers the development environment setup, build processes, packaging, and development tools for Metaflow. It includes information about the package structure, extension system, type stub generation, testing framework, and version management.

For information about the plugin architecture and extension development, see [Plugin Architecture](#7.1). For CI/CD pipeline details, see [CI/CD Pipeline](#8.3).

## Package Structure and Build System

Metaflow uses a standard Python setuptools-based build system with several specialized components for handling extensions, type stubs, and development tools.

### Core Package Configuration

The main package is configured in `setup.py`, which defines the package metadata, dependencies, entry points, and special handling for development tools and extensions.

```mermaid
graph TB
    setup_py["setup.py"]
    version_py["metaflow/version.py"]
    find_devtools["find_devtools_files()"]
    entry_points["Entry Points"]
    package_data["Package Data"]
    
    setup_py --> version_py
    setup_py --> find_devtools
    setup_py --> entry_points
    setup_py --> package_data
    
    entry_points --> metaflow_cli["metaflow CLI"]
    entry_points --> metaflow_dev["metaflow-dev wrapper"]
    
    package_data --> tutorials["tutorials/*/*"]
    package_data --> env_escape_configs["plugins/env_escape/configurations/*/*"]
    package_data --> type_files["py.typed, **/*.pyi"]
    
    find_devtools --> devtools_share["share/metaflow/devtools"]
```

**Core Package Setup Flow**

Sources: [setup.py:1-69]()

### Extension System Integration

The package build system integrates with Metaflow's extension system to handle discovery, loading, and packaging of extensions.

```mermaid
graph LR
    ext_discovery["Extension Discovery"]
    ext_loading["Extension Loading"]
    ext_packaging["Extension Packaging"]
    
    subgraph "Discovery Phase"
        get_extension_packages["_get_extension_packages()"]
        dist_discovery["Distribution Discovery"]
        pythonpath_discovery["PYTHONPATH Discovery"]
    end
    
    subgraph "Loading Phase"
        get_modules["get_modules()"]
        load_module["load_module()"]
        multiload_all["multiload_all()"]
    end
    
    subgraph "Packaging Phase"
        dump_module_info["dump_module_info()"]
        package_mfext_all["package_mfext_all()"]
        package_mfext_package["package_mfext_package()"]
    end
    
    ext_discovery --> ext_loading
    ext_loading --> ext_packaging
    
    get_extension_packages --> get_modules
    get_modules --> load_module
    load_module --> multiload_all
    
    multiload_all --> dump_module_info
    dump_module_info --> package_mfext_all
    package_mfext_all --> package_mfext_package
```

**Extension System Build Integration**

Sources: [metaflow/extension_support/__init__.py:346-850]()

## Type Stub Generation System

Metaflow includes a sophisticated type stub generation system that creates `.pyi` files for better IDE support and type checking.

### Stub Generator Architecture

```mermaid
graph TB
    subgraph "Stub Generation Pipeline"
        stub_generator["StubGenerator"]
        module_analysis["Module Analysis"]
        type_processing["Type Processing"]
        stub_writing["Stub File Writing"]
    end
    
    subgraph "CLI Commands"
        stubs_check["metaflow develop stubs check"]
        stubs_install["metaflow develop stubs install"]
        stubs_remove["metaflow develop stubs remove"]
    end
    
    subgraph "Type Processing Components"
        get_element_name["_get_element_name_with_module()"]
        generate_class_stub["_generate_class_stub()"]
        generate_function_stub["_generate_function_stub()"]
        exploit_annotation["_exploit_annotation()"]
    end
    
    stub_generator --> module_analysis
    module_analysis --> type_processing
    type_processing --> stub_writing
    
    stubs_check --> get_packages_for_stubs["get_packages_for_stubs()"]
    stubs_install --> stub_generator
    stubs_remove --> get_packages_for_stubs
    
    type_processing --> get_element_name
    type_processing --> generate_class_stub
    type_processing --> generate_function_stub
    type_processing --> exploit_annotation
```

**Type Stub Generation Architecture**

Sources: [metaflow/cmd/develop/stub_generator.py:238-331](), [metaflow/cmd/develop/stubs.py:24-344]()

### Stub Generation Process

The stub generator dynamically analyzes the runtime Metaflow installation to create comprehensive type hints:

```mermaid
flowchart TD
    start["Start Stub Generation"]
    load_modules["Load Metaflow Modules"]
    analyze_objects["Analyze Module Objects"]
    process_types["Process Type Annotations"]
    generate_stubs["Generate .pyi Files"]
    package_stubs["Package as metaflow-stubs"]
    install_stubs["Install via pip"]
    
    start --> load_modules
    load_modules --> analyze_objects
    analyze_objects --> process_types
    process_types --> generate_stubs
    generate_stubs --> package_stubs
    package_stubs --> install_stubs
    
    subgraph "Type Processing Details"
        handle_generics["Handle Generic Types"]
        handle_classes["Handle Class Objects"]
        handle_callables["Handle Callable Types"]
        handle_unions["Handle Union Types"]
    end
    
    process_types --> handle_generics
    process_types --> handle_classes
    process_types --> handle_callables
    process_types --> handle_unions
```

**Stub Generation Workflow**

Sources: [metaflow/cmd/develop/stub_generator.py:575-627](), [metaflow/cmd/develop/stubs.py:118-237]()

## Version Management System

Metaflow implements a sophisticated version management system that handles both core Metaflow versions and extension versions.

### Version Resolution Flow

```mermaid
graph TB
    get_version["get_version(public=False)"]
    version_cache["_version_cache"]
    info_file["read_info_version()"]
    git_describe["call_git_describe()"]
    package_version["metaflow.__version__"]
    extension_versions["Extension Versions"]
    
    get_version --> version_cache
    version_cache -->|cache miss| info_file
    info_file -->|no info file| git_describe
    git_describe -->|not in git| package_version
    package_version --> extension_versions
    
    subgraph "Extension Version Processing"
        ext_tl_modules["__ext_tl_modules__"]
        ext_git_describe["Git Describe for Extensions"]
        ext_package_version["Extension __version__"]
        update_package_info["update_package_info()"]
    end
    
    extension_versions --> ext_tl_modules
    ext_tl_modules --> ext_git_describe
    ext_git_describe --> ext_package_version
    ext_package_version --> update_package_info
```

**Version Management Flow**

Sources: [metaflow/metaflow_version.py:136-213]()

### Version String Format

The version system creates comprehensive version strings that include both core and extension information:

```mermaid
graph LR
    core_version["Core Version"]
    ext_versions["Extension Versions"]
    final_version["Final Version String"]
    
    subgraph "Core Version Sources"
        git_tag["Git Tag + Commits"]
        package_ver["Package Version"]
        info_file_ver["INFO File Version"]
    end
    
    subgraph "Extension Version Format"
        ext_name["Extension Name"]
        ext_ver["Extension Version"]
        ext_format["name(version)"]
    end
    
    core_version --> final_version
    ext_versions --> final_version
    
    git_tag --> core_version
    package_ver --> core_version
    info_file_ver --> core_version
    
    ext_name --> ext_format
    ext_ver --> ext_format
    ext_format --> ext_versions
    
    final_version --> version_example["2.8.0+ext1(1.0.0);ext2(1.1.0)"]
```

**Version String Construction**

Sources: [metaflow/metaflow_version.py:104-126](), [metaflow/metaflow_version.py:189-211]()

## Testing Framework

The development setup includes a comprehensive testing framework with support for parallel execution and specialized test types.

### Test Execution Pipeline

```mermaid
graph TB
    test_runner["test_runner script"]
    install_deps["install_deps()"]
    install_extensions["install_extensions()"]
    run_tests["run_tests()"]
    run_runtime_card_tests["run_runtime_card_tests()"]
    
    test_runner --> install_deps
    install_deps --> install_extensions
    install_extensions --> run_tests
    run_tests --> run_runtime_card_tests
    
    subgraph "Test Installation"
        pip_install_2["pip install . (Python 2)"]
        pip_install_3["pip install . (Python 3)"]
        ext_install["Extension Package Installation"]
    end
    
    subgraph "Test Execution"
        core_tests["Core Tests (Parallel)"]
        card_tests["Runtime Card Tests"]
        test_contexts["Test Contexts"]
    end
    
    install_deps --> pip_install_2
    install_deps --> pip_install_3
    install_extensions --> ext_install
    
    run_tests --> core_tests
    run_runtime_card_tests --> card_tests
    core_tests --> test_contexts
```

**Test Framework Architecture**

Sources: [test_runner:1-31](), [tox.ini:1-7]()

### Test Configuration

The testing system uses `tox` for environment management and a custom test runner for orchestration:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `tox.ini` | Environment standardization | Defines test environments and commands |
| `test_runner` | Test orchestration | Handles dependency installation and test execution |
| `run_tests.py` | Core test execution | Manages parallel test execution with contexts |
| Card tests | Real-time validation | Separate execution for time-sensitive tests |

Sources: [tox.ini:1-7](), [test_runner:18-28]()

## Development Tools and CLI

The development setup includes specialized CLI commands for managing stubs, extensions, and development workflows.

### Development CLI Structure

```mermaid
graph TB
    metaflow_dev["metaflow-dev"]
    develop_group["develop command group"]
    stubs_group["stubs command group"]
    
    subgraph "Stub Management Commands"
        stubs_check["stubs check"]
        stubs_install["stubs install"]
        stubs_remove["stubs remove"]
    end
    
    subgraph "Stub Operations"
        check_validity["Check stub validity"]
        generate_stubs["Generate new stubs"]
        uninstall_stubs["Uninstall existing stubs"]
        package_validation["Package validation"]
    end
    
    metaflow_dev --> develop_group
    develop_group --> stubs_group
    
    stubs_group --> stubs_check
    stubs_group --> stubs_install
    stubs_group --> stubs_remove
    
    stubs_check --> check_validity
    stubs_install --> generate_stubs
    stubs_remove --> uninstall_stubs
    
    check_validity --> package_validation
    generate_stubs --> package_validation
```

**Development CLI Commands**

Sources: [setup.py:59-63](), [metaflow/cmd/develop/stubs.py:24-36]()

### Extension Development Support

The system provides comprehensive support for extension development through the extension support system:

```mermaid
graph LR
    ext_development["Extension Development"]
    
    subgraph "Extension Discovery"
        search_dirs["METAFLOW_EXTENSIONS_SEARCH_DIRS"]
        package_discovery["Package Discovery"]
        file_enumeration["File Enumeration"]
    end
    
    subgraph "Extension Integration"
        lazy_loading["Lazy Loading"]
        module_aliasing["Module Aliasing"]
        globals_loading["Globals Loading"]
    end
    
    subgraph "Extension Packaging"
        info_dumping["INFO File Generation"]
        file_packaging["File Packaging"]
        dependency_resolution["Dependency Resolution"]
    end
    
    ext_development --> search_dirs
    search_dirs --> package_discovery
    package_discovery --> file_enumeration
    
    file_enumeration --> lazy_loading
    lazy_loading --> module_aliasing
    module_aliasing --> globals_loading
    
    globals_loading --> info_dumping
    info_dumping --> file_packaging
    file_packaging --> dependency_resolution
```

**Extension Development Workflow**

Sources: [metaflow/extension_support/__init__.py:61-122](), [metaflow/extension_support/__init__.py:181-215]()

## Build and Packaging Process

The complete build and packaging process integrates all these components into a cohesive development workflow.

### Complete Development Workflow

```mermaid
flowchart TD
    dev_setup["Development Setup"]
    
    subgraph "Initial Setup"
        clone_repo["Clone Repository"]
        install_dev_deps["Install Development Dependencies"]
        setup_extensions["Setup Extension Environment"]
    end
    
    subgraph "Development Cycle"
        code_changes["Code Changes"]
        run_tests["Run Tests"]
        generate_stubs["Generate Type Stubs"]
        validate_build["Validate Package Build"]
    end
    
    subgraph "Packaging"
        build_package["Build Package"]
        include_extensions["Include Extensions"]
        version_tagging["Version Tagging"]
        distribution["Create Distribution"]
    end
    
    dev_setup --> clone_repo
    clone_repo --> install_dev_deps
    install_dev_deps --> setup_extensions
    
    setup_extensions --> code_changes
    code_changes --> run_tests
    run_tests --> generate_stubs
    generate_stubs --> validate_build
    validate_build --> code_changes
    
    validate_build --> build_package
    build_package --> include_extensions
    include_extensions --> version_tagging
    version_tagging --> distribution
```

**Complete Development Workflow**

Sources: [setup.py:16-68](), [metaflow/extension_support/__init__.py:124-164](), [metaflow/metaflow_version.py:136-213]()

---

# Page: Type Stubs

# Type Stubs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/cmd/develop/stub_generator.py](metaflow/cmd/develop/stub_generator.py)
- [metaflow/cmd/develop/stubs.py](metaflow/cmd/develop/stubs.py)
- [metaflow/metaflow_version.py](metaflow/metaflow_version.py)
- [metaflow/plugins/project_decorator.py](metaflow/plugins/project_decorator.py)
- [stubs/test/test_stubs.yml](stubs/test/test_stubs.yml)
- [test/cmd/develop/test_stub_generator.py](test/cmd/develop/test_stub_generator.py)

</details>



This page covers Metaflow's type stub generation system: the `StubGenerator` class, the `stubs` CLI subcommands, and version pinning via `metaflow_version.py`. These components produce a separate `metaflow-stubs` package that delivers IDE type checking support for Metaflow's dynamic, runtime-generated API surface.

For information about the decorator system whose runtime behavior is being captured here, see [Plugin Architecture](#7.1). For the `current` object whose dynamically-injected properties appear in the stubs, see [Core Concepts](#1.2). For the `Deployer` and `DeployerImpl` classes that receive special treatment during stub generation, see [Deployer API](#3.2).

---

## Why Stubs Are Necessary

Metaflow's public API is partly dynamic:

- **Decorators** (`@step`, `@batch`, `@retry`, …) are `functools.partial` objects created at import time, not statically-typed callables.
- **`current` properties** (`current.project_name`, `current.flow_name`, …) are injected by `FlowDecorator` subclasses at flow init time, not defined on the `Current` class directly.
- **`Deployer` methods** (`Deployer.argo_workflows(…)`) are injected by `DeployerImpl` subclasses discovered at runtime.

None of these appear to static analyzers (mypy, Pyright, IDEs) without explicit `.pyi` stub files. The stub system solves this by *running* Metaflow, inspecting the live objects, and writing out equivalent static declarations.

---

## High-Level Architecture

**Stub generation and installation pipeline**

```mermaid
flowchart TD
    CLI["stubs install\n(metaflow/cmd/develop/stubs.py)"]
    SG["StubGenerator\n(stub_generator.py)"]
    MV["get_version()\n(metaflow_version.py)"]
    PM["_pending_modules\nqueue"]
    MF["metaflow (live import)"]
    PYI[".pyi files\n(metaflow-stubs/)"]
    PKG["metaflow-stubs\n(wheel via build)"]
    PIP["pip install\nmetaflow-stubs"]

    CLI --> MV
    CLI --> SG
    SG --> PM
    PM --> MF
    MF --> SG
    SG --> PYI
    PYI --> PKG
    PKG --> PIP
```

Sources: [metaflow/cmd/develop/stubs.py:118-236](), [metaflow/cmd/develop/stub_generator.py:237-330]()

---

## StubGenerator

`StubGenerator` lives in [metaflow/cmd/develop/stub_generator.py]() and is the core engine.

### Initialization

[metaflow/cmd/develop/stub_generator.py:251-329]()

| Field | Type | Purpose |
|---|---|---|
| `_pending_modules` | `List[Tuple[str, str]]` | Queue of `(alias, real_name)` pairs to process |
| `_done_modules` | `Set[str]` | Tracks already-processed modules |
| `_exclude_modules` | `Set[str]` | Internal modules that should not get `.pyi` files |
| `_root_module` | `str` | `"metaflow."` — the namespace root |
| `_safe_modules` | `List[str]` | `["metaflow.", "metaflow_extensions."]` — modules eligible for inclusion |
| `_deployer_injected_methods` | `Dict` | Collects injected `Deployer` methods from `DeployerImpl` subclasses |
| `_addl_current` | `Dict` | Collects `current` property additions from decorator docstrings |

On construction, `METAFLOW_STUBGEN=1` is set in the environment. Extensions can check this variable to skip expensive initialization during stub generation.

`get_aliased_modules()` is called immediately to add any extension-provided modules to the pending queue [metaflow/cmd/develop/stub_generator.py:274-277]().

### Per-file State (reset between modules)

`_reset()` [metaflow/cmd/develop/stub_generator.py:331-352]() clears:

- `_imports` — regular imports needed at the file top
- `_typing_imports` — imports placed behind `TYPE_CHECKING`
- `_typevars` — `TypeVar` and `NewType` definitions
- `_stubs` — accumulated stub text for the current file
- `_current_objects` — objects defined in the current module
- `_current_references` — re-export import lines

### Module Discovery: `_get_module()`

[metaflow/cmd/develop/stub_generator.py:382-481]()

For each module in `_pending_modules`, `_get_module()` iterates `__dict__` and classifies each member:

```mermaid
flowchart TD
    ENTRY["__dict__ entry"]
    SKIP_PRIVATE["skip: starts with _"]
    IS_MODULE{"inspect.ismodule?"}
    SAFE{"in _safe_modules\nand not excluded?"}
    ADD_QUEUE["add to _pending_modules"]
    ADD_REF["add relative import to\n_current_references"]
    PARENT{"parent_module\n== this module?"}
    PARTIAL{"functools.partial\nor step?"}
    ADD_OBJ["add to _current_objects"]
    ADD_REF2["add re-export reference"]
    DONE["skip"]

    ENTRY --> SKIP_PRIVATE
    SKIP_PRIVATE -->|no| IS_MODULE
    IS_MODULE -->|yes| SAFE
    SAFE -->|yes| ADD_QUEUE
    ADD_QUEUE --> ADD_REF
    SAFE -->|no| DONE
    IS_MODULE -->|no| PARENT
    PARENT -->|yes| ADD_OBJ
    PARENT -->|no| PARTIAL
    PARTIAL -->|yes| ADD_OBJ
    PARTIAL -->|no| ADD_REF2
```

A special key `_addl_stubgen_modules` in a module's `__dict__` lets any module dynamically extend the processing queue [metaflow/cmd/develop/stub_generator.py:387-393]().

### Module Name Aliasing

`metaflow_extensions.*` modules are re-aliased under `metaflow.mf_extensions.*` so that the stubs appear to users as part of the `metaflow` namespace [metaflow/cmd/develop/stub_generator.py:354-361]().

### Stub Generation Methods

| Method | Handles |
|---|---|
| `_generate_function_stub()` | Functions, including overloads for decorators with/without arguments |
| `_generate_class_stub()` | Classes, with special logic for `Deployer`, `DeployedFlow`, `TriggeredRun`, `TypedDict`, `NamedTuple` |
| `_generate_variable_stub()` | Module-level variables |
| `_get_element_name_with_module()` | Converts any live type to its string representation with proper import paths |
| `_exploit_annotation()` | Formats a single `inspect.Parameter` annotation |

### Type Resolution: `_get_element_name_with_module()`

[metaflow/cmd/develop/stub_generator.py:483-627]()

This method handles the full Python type system:

```mermaid
flowchart TD
    INPUT["element (any)"]
    STR{"isinstance str?"}
    EVAL["try eval() against\nparent module globals"]
    TYPEVAR{"TypeVar or\nNewType?"}
    RECORD["record in _typevars"]
    TYPE{"isinstance type?"}
    MOD["inspect.getmodule()"]
    ALIAS["_get_module_name_alias()"]
    GENERIC{"typing._GenericAlias?"}
    RECURSE["recurse on __args__"]
    FORWARD{"ForwardRef?"}
    BUILTIN["return plain name"]
    QUALIFY["return module.ClassName"]

    INPUT --> STR
    STR -->|yes| EVAL
    EVAL --> TYPEVAR
    STR -->|no| TYPEVAR
    TYPEVAR -->|yes| RECORD
    RECORD --> BUILTIN
    TYPEVAR -->|no| TYPE
    TYPE -->|yes| MOD
    MOD --> ALIAS
    ALIAS --> QUALIFY
    TYPE -->|no| GENERIC
    GENERIC -->|yes| RECURSE
    RECURSE --> QUALIFY
    GENERIC -->|no| FORWARD
    FORWARD -->|yes| ALIAS
    FORWARD -->|no| BUILTIN
```

`_add_to_import()` and `_add_to_typing_check()` are called as a side effect to track which imports the generated file needs [metaflow/cmd/develop/stub_generator.py:487-503]().

---

## Special Runtime Patterns Captured in Stubs

### Decorator Overload Generation

Metaflow decorators can be used with or without arguments:

```python
@batch          # no-arg form
@batch(cpu=2)   # keyword-arg form
def step(self): ...
```

`_generate_function_stub()` emits `@overload` variants for each usage pattern. The parameter list is derived from the decorator's `defaults` dict and `options` dict [metaflow/cmd/develop/stub_generator.py:637-900]().

`FlowSpecDerived` and `StepFlag` are module-level `TypeVar`/`NewType` values that enforce type safety at the call site [metaflow/cmd/develop/stub_generator.py:53-60]():

```python
FlowSpecDerived = TypeVar("FlowSpecDerived", bound=FlowSpec)
StepFlag = NewType("StepFlag", bool)
MetaflowStepFunction = Union[
    Callable[[FlowSpecDerived, StepFlag], None],
    Callable[[FlowSpecDerived, Any, StepFlag], None],
]
```

### `Current` Property Injection via `MF Add To Current`

Decorators can inject properties onto the `current` singleton. They document these injections using a structured docstring section:

```
MF Add To Current
-----------------
project_name -> str
    The name of the project assigned to this flow.
```

`parse_add_to_docs()` [metaflow/cmd/develop/stub_generator.py:174-230]() reads these sections and accumulates them in `_addl_current`. The generator then emits read-only `@property` stubs on the `Current` class.

The `project_decorator.py` provides a concrete example [metaflow/plugins/project_decorator.py:47-90]().

### `Deployer` Method Injection

When a `DeployerImpl` subclass is encountered, `_generate_class_stub()` reads its `TYPE` attribute and records the class path in `_deployer_injected_methods` [metaflow/cmd/develop/stub_generator.py:639-645](). When the `Deployer` class is later processed, these entries are used to emit typed method stubs instead of the generic runtime stubs.

`DeployedFlow.from_deployment()` is given a return type that is the `Union` of all registered deployer types [metaflow/cmd/develop/stub_generator.py:763-823]().

---

## Stubs CLI

[metaflow/cmd/develop/stubs.py]()

The `stubs` group hangs off the `develop` CLI group.

**Command tree**

```mermaid
flowchart LR
    ROOT["metaflow develop"]
    STUBS["stubs"]
    CHECK["check"]
    INSTALL["install\n--force/--no-force"]
    REMOVE["remove"]

    ROOT --> STUBS
    STUBS --> CHECK
    STUBS --> INSTALL
    STUBS --> REMOVE
```

### `check`

[metaflow/cmd/develop/stubs.py:38-72]()

1. Calls `get_packages_for_stubs()` to discover all packages and paths on `sys.path` that provide `metaflow-stubs`.
2. If exactly one source is found, calls `internal_check()`.
3. If multiple are found, reports a conflict.

### `install`

[metaflow/cmd/develop/stubs.py:118-236]()

1. Requires the `build` package.
2. Checks whether valid stubs are already installed (unless `--force`).
3. Writes a `setup.py` and `MANIFEST.in` into a temp directory.
4. Calls `StubGenerator.write_out()` targeting `<tmp>/metaflow-stubs/`.
5. Runs `python -m build --wheel`.
6. Uninstalls any conflicting existing `metaflow-stubs` packages.
7. Runs `pip install --force-reinstall --no-index` from the local `dist/` directory.

### `remove`

[metaflow/cmd/develop/stubs.py:75-115]()

Discovers all installed packages that provide `metaflow-stubs` via `get_packages_for_stubs()` and calls `pip uninstall -y` on them.

### Helper Functions

| Function | Location | Purpose |
|---|---|---|
| `get_packages_for_stubs()` | [stubs.py:290-330]() | Returns `(dist_packages, paths)` — packages and raw-path entries providing `metaflow-stubs` |
| `get_mf_version()` | [stubs.py:246-249]() | Returns `(base, extensions)` tuple from `get_version()` |
| `get_stubs_version()` | [stubs.py:252-262]() | Reads `generated_for.txt` from installed stubs directory |
| `internal_check()` | [stubs.py:265-287]() | Compares `get_stubs_version()` against `get_mf_version()` |
| `split_version()` | [stubs.py:239-243]() | Splits `X.Y.Z+ext_info` into `(X.Y.Z, ext_info)` |
| `print_status()` | [stubs.py:333-343]() | Prints colored `valid`/`invalid` or machine-readable output for `--quiet` |

---

## Version Management

[metaflow/metaflow_version.py]()

`get_version(public=False)` determines the running Metaflow version through a priority chain:

```mermaid
flowchart TD
    CACHE{"_version_cache\nhit?"}
    INFO["read_info_file()\n(INFO file)"]
    GIT["call_git_describe()\n(git describe --tags --dirty --long)"]
    PKG["metaflow.__version__\n(installed package)"]
    EXT["per-extension versions\nfrom __ext_tl_modules__"]
    RESULT["version string\nX.Y.Z+ext1(v1);ext2(v2)"]

    CACHE -->|hit| RESULT
    CACHE -->|miss| INFO
    INFO -->|found| RESULT
    INFO -->|not found| GIT
    GIT -->|found| EXT
    GIT -->|not found| PKG
    PKG --> EXT
    EXT --> RESULT
```

`format_git_describe()` [metaflow/metaflow_version.py:104-125]() converts `git describe` output (e.g., `2.12.5-3-gabcdef0-dirty`) into a PEP 440 version string.

`make_public_version()` [metaflow/metaflow_version.py:136-143]() strips local identifiers (`+`) and dev markers (`-`) to produce a clean version for package metadata.

The installed stubs record the version they were generated for in `generated_for.txt`. `get_stubs_version()` reads this file and `internal_check()` compares it against the current `get_mf_version()` output.

---

## Excluded Modules

The following internal modules are explicitly excluded from stub generation to avoid producing `.pyi` files for non-user-facing internals [metaflow/cmd/develop/stub_generator.py:279-314]():

| Excluded prefix |
|---|
| `metaflow.cli_args` |
| `metaflow.cmd` |
| `metaflow.datastore` |
| `metaflow.decorators` |
| `metaflow.extension_support` |
| `metaflow.graph` |
| `metaflow.runtime` |
| `metaflow.task` |
| `metaflow.util` |
| `metaflow._vendor` |
| `metaflow.plugins.datastores` |
| `metaflow.plugins.env_escape` |
| `metaflow.plugins.metadata_providers` |

---

## Stub Test Cases

[stubs/test/test_stubs.yml]() contains mypy regression cases. Each case specifies a Python snippet and the expected mypy error output (with regex matching). Examples include:

| Case | What is checked |
|---|---|
| `step_decorator_validity` | `@step` rejects non-`FlowSpec` targets, wrong arg counts, static/class methods |
| `batch_decorator_validity` | `@batch` requires keyword args, rejects positional args and non-step targets |
| `project_decorator_validity` | `@project` rejects bare classes, requires valid args |
| `current_object` | `current.flow_name = ...` is rejected as read-only property |
| `client_types` | `Flow[str]` returns `Run`, `Run[str]` returns `Step`, etc.; integer index rejected |
| `decorator_order` | `@retry` without `@step` beneath it is an error |
| `sample_flow` | A correctly-written flow produces zero mypy errors |

Unit tests for `StubGenerator` internals are in [test/cmd/develop/test_stub_generator.py](), covering type resolution for generics, forward references, `NewType`, `Callable`, nested types, and module aliasing.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/full-stack-test.yml](.github/workflows/full-stack-test.yml)
- [.github/workflows/metaflow.s3_tests.minio.yml](.github/workflows/metaflow.s3_tests.minio.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test-card-build.yml](.github/workflows/test-card-build.yml)
- [.github/workflows/test-stubs.yml](.github/workflows/test-stubs.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [R/tests/run_tests.R](R/tests/run_tests.R)
- [metaflow/includefile.py](metaflow/includefile.py)
- [metaflow/plugins/parsers.py](metaflow/plugins/parsers.py)
- [metaflow/py.typed](metaflow/py.typed)
- [metaflow/pylint_wrapper.py](metaflow/pylint_wrapper.py)
- [setup.py](setup.py)
- [test/core/metaflow_test/__init__.py](test/core/metaflow_test/__init__.py)
- [test/core/metaflow_test/cli_check.py](test/core/metaflow_test/cli_check.py)
- [test/core/metaflow_test/formatter.py](test/core/metaflow_test/formatter.py)
- [test/core/metaflow_test/metadata_check.py](test/core/metaflow_test/metadata_check.py)
- [test/core/tests/basic_include.py](test/core/tests/basic_include.py)
- [test/core/tests/constants.py](test/core/tests/constants.py)
- [test_runner](test_runner)
- [tox.ini](tox.ini)

</details>



This page documents the Metaflow integration test framework located in `test/core/`. It covers the core test abstractions (`MetaflowTest`, `MetaflowCheck`), the code-generation layer (`FlowFormatter`), the two checker implementations (`CliCheck`, `MetadataCheck`), and how tests are executed.

For information about the CI/CD pipelines that run these tests, see [CI/CD Pipeline](#8.4). For information about type-stub tests specifically, see [Type Stubs](#8.2).

---

## Architecture Overview

The integration test framework is built on a **code-generation model**: tests are not pre-written flows. Instead, each test class defines step logic and assertion logic separately, and the framework combines them with a *graph specification* to produce a runnable flow. This lets a single test case run against many different DAG shapes (linear, branching, foreach, etc.) without duplicating step code.

**Integration Test Pipeline**

```mermaid
flowchart TD
    A["MetaflowTest subclass\n(test/core/tests/*.py)"] --> B["FlowFormatter\n(formatter.py)"]
    C["graphspec\n(graph JSON)"] --> B
    B --> D["test_flow.py\n(generated flow code)"]
    B --> E["check script\n(generated checker code)"]
    D --> F["run_tests.py\nexecutes flow"]
    F --> G["CliCheck\n(cli_check.py)"]
    F --> H["MetadataCheck\n(metadata_check.py)"]
    E --> G
    E --> H
    G --> I["assert_artifact / assert_log / assert_card"]
    H --> I
```

Sources: [test/core/metaflow_test/__init__.py](), [test/core/metaflow_test/formatter.py](), [test/core/metaflow_test/cli_check.py](), [test/core/metaflow_test/metadata_check.py]()

---

## Core Abstractions

### `MetaflowTest`

`MetaflowTest` is the base class that all test cases inherit from. It is defined in [test/core/metaflow_test/__init__.py:154-163]().

| Class attribute | Type | Purpose |
|---|---|---|
| `PRIORITY` | `int` | Controls test execution order (lower = earlier). |
| `PARAMETERS` | `dict` | Parameters to inject into the generated flow (`Parameter(...)` statements). |
| `INCLUDE_FILES` | `dict` | `IncludeFile` declarations to inject into the generated flow. |
| `CONFIGS` | `dict` | `Config` declarations to inject. |
| `CLASS_VARS` | `dict` | Class-level constants to inject as class attributes. |
| `HEADER` | `str` | Raw Python code placed at module level in the generated flow (imports, setup). |
| `SKIP_GRAPHS` | `list` | Graph names to skip for this test. |
| `ONLY_GRAPHS` | `list` | If non-empty, only run against these graph names. |
| `RESUME` | `bool` | If `True`, the flow is resumed rather than run from scratch. |
| `SHOULD_FAIL` | `bool` | If `True`, the flow is expected to fail. |

The single method a test class must implement is:

```python
def check_results(self, flow, checker):
    ...
```

`check_results` receives a `flow` object (the generated `FlowSpec` class, instantiated with `use_cli=False`) and a `checker` object (either `CliCheck` or `MetadataCheck`). It uses `checker` methods to assert that the flow produced the expected artifacts, logs, and cards.

Sources: [test/core/metaflow_test/__init__.py:154-163]()

---

### The `steps` Decorator

[test/core/metaflow_test/__init__.py:9-18]()

```python
@steps(prio, quals, required=False)
def step_all(self):
    ...
```

`steps` marks a method in a `MetaflowTest` subclass as a *step provider*. It attaches three attributes to the function:

| Attribute | Meaning |
|---|---|
| `prio` | Priority — `FlowFormatter` selects the lowest-priority step that matches a node. |
| `quals` | Set of qualifiers — strings like `"all"`, `"join"`, `"start"`, `"end"`, `"linear"`, `"foreach"`, `"parallel-step"`. |
| `required` | If `True`, the test is considered invalid if this step is never used for any graph node. |

`FlowFormatter._node_quals` [test/core/metaflow_test/formatter.py:70-85]() computes the qualifiers for each graph node. `FlowFormatter._choose_step` [test/core/metaflow_test/formatter.py:87-95]() then picks the first step (by priority) whose `quals` set intersects the node's qualifier set.

The `tag` decorator [test/core/metaflow_test/__init__.py:21-25]() appends Metaflow decorator strings (e.g., `"retry(times=2)"`) to a step's `tags` list, causing `FlowFormatter` to emit `@retry(times=2)` above the generated step.

Sources: [test/core/metaflow_test/__init__.py:9-25](), [test/core/metaflow_test/formatter.py:70-95]()

---

## Flow Code Generation — `FlowFormatter`

`FlowFormatter` [test/core/metaflow_test/formatter.py:8-217]() combines a `MetaflowTest` instance with a `graphspec` dict to produce two strings:

- `flow_code` — a complete `FlowSpec` subclass ready to run.
- `check_code` — a script that imports the generated flow, instantiates a checker, and calls `check_results`.

**FlowFormatter internals**

```mermaid
flowchart LR
    subgraph "FlowFormatter.__init__"
        A["graphspec dict"] --> B["_index_steps(test)"]
        B --> C["sorted step list\nby prio"]
        A --> D["_flow_lines()"]
        C --> D
        D --> E["flow_code string"]
        D --> F["_check_lines()"]
        F --> G["check_code string"]
    end
```

**`_flow_lines`** [test/core/metaflow_test/formatter.py:97-191]() iterates the graph nodes in `graphspec["graph"]`, calls `_choose_step` for each node, and emits:
1. Decorator annotations (`@retry`, `@parallel`, `@step`).
2. The step definition (`def stepname(self):` or `def stepname(self, inputs):` for joins).
3. The body extracted from the test step method via `inspect.getsourcelines`.
4. The `self.next(...)` call derived from the node's `linear`, `branch`, `foreach`, `num_parallel`, or `switch` key.

It also emits the `Parameter`, `IncludeFile`, and `Config` declarations from the test's class attributes, and any top-level `HEADER` code.

**`_check_lines`** [test/core/metaflow_test/formatter.py:193-204]() emits a short script that:
1. Imports `new_checker` from `metaflow_test`.
2. Instantiates the flow class with `use_cli=False`.
3. Calls `check_results(flow, checker)`.

**Validity check**: After construction, `FlowFormatter.valid` is `False` if the graph name is in `SKIP_GRAPHS`, not in `ONLY_GRAPHS`, or if any `required=True` step was never selected for any node.

Sources: [test/core/metaflow_test/formatter.py:8-217]()

---

## Result Verification — `MetaflowCheck`

`MetaflowCheck` [test/core/metaflow_test/__init__.py:166-235]() is the abstract base class for result checkers. It exposes:

| Method | Purpose |
|---|---|
| `assert_artifact(step, name, value, fields)` | Verify a named artifact has a specific value. |
| `artifact_dict(step, name)` | Return `{task_id: {name: value}}` for all tasks in a step. |
| `assert_log(step, logtype, value, exact_match)` | Verify stdout/stderr logs for a step. |
| `get_card(step, task, card_type)` | Retrieve a card object. |
| `get_card_data(step, task, card_type, card_id)` | Return `(card_present, card_data)`. |
| `list_cards(step, task, card_type)` | List available cards for a task. |
| `assert_card(step, task, card_type, value, ...)` | Verify card content. |
| `get_user_tags()` / `get_system_tags()` | Retrieve run tags. |
| `add_tag` / `remove_tag` / `replace_tag` (and plural variants) | Mutate run tags. |

`new_checker` [test/core/metaflow_test/__init__.py:227-235]() is the factory that selects the concrete implementation based on `sys.argv[1]` (`"CliCheck"` or `"MetadataCheck"`).

**Checker class hierarchy**

```mermaid
classDiagram
    class MetaflowCheck {
        +run_id: str
        +cli_options: list
        +get_run()
        +assert_artifact(step, name, value, fields)
        +artifact_dict(step, name)
        +assert_log(step, logtype, value, exact_match)
        +get_card(step, task, card_type)
        +get_card_data(step, task, card_type, card_id)
        +list_cards(step, task, card_type)
        +get_user_tags()
        +add_tag(tag)
    }
    class CliCheck {
        +run_cli(args)
        +assert_artifact(step, name, value, fields)
        +artifact_dict(step, name)
        +assert_log(step, logtype, value)
        +get_card(step, task, card_type)
        +list_cards(step, task, card_type)
    }
    class MetadataCheck {
        +flow: FlowSpec
        +run: Run
        +_test_namespace()
        +assert_artifact(step, name, value, fields)
        +artifact_dict(step, name)
        +assert_log(step, logtype, value)
        +get_card(step, task, card_type)
    }
    MetaflowCheck <|-- CliCheck
    MetaflowCheck <|-- MetadataCheck
```

Sources: [test/core/metaflow_test/__init__.py:166-235](), [test/core/metaflow_test/cli_check.py](), [test/core/metaflow_test/metadata_check.py]()

---

### `CliCheck`

[test/core/metaflow_test/cli_check.py:26-232]()

`CliCheck` verifies results by invoking the Metaflow CLI as a subprocess. The helper `run_cli` [test/core/metaflow_test/cli_check.py:27-37]() runs `python test_flow.py <cli_options> <args>` and returns a `CompletedProcess`.

Key implementation details:

- **`artifact_dict`** [test/core/metaflow_test/cli_check.py:81-97]() calls `dump --include <name> --file <tmp>` and deserializes the resulting pickle file.
- **`assert_log`** [test/core/metaflow_test/cli_check.py:102-110]() calls `logs --stdout` or `logs --stderr` and compares the captured output.
- **`get_card`** [test/core/metaflow_test/cli_check.py:169-188]() calls `card get <pathspec> <outfile> --type <type>` and reads the output file.
- **`list_cards`** [test/core/metaflow_test/cli_check.py:143-154]() calls `card list <pathspec> --as-json --file <outfile>`.
- Tag operations (`add_tag`, `remove_tag`, `replace_tag`, etc.) call `tag add/remove/replace` CLI subcommands.

Sources: [test/core/metaflow_test/cli_check.py]()

---

### `MetadataCheck`

[test/core/metaflow_test/metadata_check.py:16-221]()

`MetadataCheck` verifies results using the Metaflow Python client API (see [Client API](#2.4)) rather than subprocess calls. During `__init__`:

1. It instantiates `Flow(flow.name)[run_id]` to get the `Run` object.
2. It verifies that executed steps are a subset of the declared flow steps.
3. It runs `_test_namespace` [test/core/metaflow_test/metadata_check.py:29-48]() which exercises namespace switching, checks that the run is visible under the correct user namespace, verifies that the wrong namespace raises `MetaflowNamespaceMismatch`, and confirms that global namespace (`None`) works.

Key implementation details:

- **`artifact_dict`** [test/core/metaflow_test/metadata_check.py:93-94]() builds `{task.id: {name: task[name].data}}` using the client API.
- **`assert_log`** [test/core/metaflow_test/metadata_check.py:101-111]() concatenates `task.stdout` or `task.stderr` across all tasks in a step.
- **`get_card`** [test/core/metaflow_test/metadata_check.py:193-197]() calls `get_cards(pathspec, type=..., id=...)` from `metaflow.cards`.
- Tag operations delegate directly to `self.run.add_tag(...)`, `self.run.remove_tag(...)`, etc.

Sources: [test/core/metaflow_test/metadata_check.py]()

---

## Test Helper Functions

All of these are importable by test code via `from metaflow_test import ...` [test/core/metaflow_test/__init__.py:122-152]():

| Function / Class | Purpose |
|---|---|
| `assert_equals(expected, got)` | Raises `ExpectationFailed` if values differ. |
| `assert_equals_metadata(expected, got, exclude_keys)` | Compares two metadata dicts key-by-key, ignoring `exclude_keys`. |
| `assert_exception(func, exception)` | Asserts that calling `func()` raises `exception`. |
| `ExpectationFailed` | Exception raised by assertion helpers. Prints truncated expected/got values. |
| `ResumeFromHere` | `MetaflowException` subclass used in resume tests to trigger a deliberate failure. |
| `TestRetry` | `MetaflowException` subclass used to trigger retry logic in tests. |
| `is_resumed()` | Returns `True` if `current.origin_run_id is not None`. |
| `try_to_get_card(id, timeout)` | Polls for a card with retries until `timeout` seconds. |
| `retry_until_timeout(cb_fn, *args, timeout)` | Generic polling helper for async operations. |

The `truncate` helper [test/core/metaflow_test/__init__.py:29-33]() limits string output to 500 characters in failure messages.

Sources: [test/core/metaflow_test/__init__.py:29-152]()

---

## Writing a Test

A test file lives in `test/core/tests/` and follows this pattern:

```python
# test/core/tests/constants.py
from metaflow_test import MetaflowTest, ExpectationFailed, steps

class ConstantsTest(MetaflowTest):
    PRIORITY = 0
    PARAMETERS = {
        "int_param": {"default": 456},
    }
    CLASS_VARS = {
        "int_const": 123,
    }

    @steps(0, ["all"])
    def step_all(self):
        assert_equals(123, self.int_const)
        assert_equals(456, self.int_param)

    def check_results(self, flow, checker):
        for step in flow:
            checker.assert_artifact(step.name, "int_param", 456)
            checker.assert_artifact(step.name, "int_const", 123)
```

The qualifiers passed to `@steps` determine which graph nodes this method is eligible for. The qualifier `"all"` matches every node. More specific qualifiers include:

| Qualifier | Matches |
|---|---|
| `"all"` | Every node. |
| `"start"` | The `start` step. |
| `"end"` | The `end` step. |
| `"join"` | Any join step (receives `inputs`). |
| `"linear"` | Steps with a single successor. |
| `"foreach"` | Steps that fan out via `foreach`. |
| `"parallel-step"` | Steps decorated with `@parallel`. |
| `"switch-step"` | Steps that use `condition`-based branching. |

Sources: [test/core/tests/constants.py](), [test/core/tests/basic_include.py](), [test/core/metaflow_test/formatter.py:70-95]()

---

## Test Execution

**Invocation flow**

```mermaid
flowchart TD
    A["tox\n(tox.ini)"] --> B["./test_runner\n(test_runner bash script)"]
    B --> C["cd test/core\npython3 run_tests.py --num-parallel 8"]
    B --> D["python3 run_tests.py\n--contexts python3-all-local-cards-realtime\n--graphs CARD_GRAPHS"]
    C --> E["FlowFormatter generates\ntest_flow.py per graph"]
    D --> E
    E --> F["Metaflow CLI runs\nthe generated flow"]
    F --> G["CliCheck subprocess\nassertions"]
    F --> H["MetadataCheck client API\nassertions"]
```

### `tox.ini`

[tox.ini:1-6]()

`tox` is the top-level test entry point. The `[testenv]` block runs `./test_runner` and passes through the `USER` environment variable.

### `test_runner`

[test_runner:1-30]()

The shell script does three things in sequence:

1. `install_deps` — installs Metaflow via `pip install .`.
2. `install_extensions` — runs `test/extensions/install_packages.sh` to install test extension packages.
3. `run_tests` — runs `run_tests.py` from `test/core/` with `--num-parallel 8`.
4. `run_runtime_card_tests` — re-runs `run_tests.py` with `--contexts python3-all-local-cards-realtime` and a restricted set of graph shapes. Card realtime tests are separated because they depend on async timing and can fail under resource starvation.

### R Tests

R tests are run separately [R/tests/run_tests.R:1-8](). They create a Python virtualenv via `reticulate`, install Metaflow into it, then source `testthat.R` and `run_integration_tests.R`. These are executed by the `R` job in `.github/workflows/test.yml` [.github/workflows/test.yml:59-92]().

Sources: [tox.ini](), [test_runner](), [.github/workflows/test.yml](), [R/tests/run_tests.R]()

---

## Test File Structure

```
test/
├── core/
│   ├── run_tests.py              # Test orchestrator (not shown, invoked by test_runner)
│   ├── metaflow_test/
│   │   ├── __init__.py           # MetaflowTest, MetaflowCheck, steps, tag, helpers
│   │   ├── formatter.py          # FlowFormatter
│   │   ├── cli_check.py          # CliCheck
│   │   └── metadata_check.py     # MetadataCheck
│   └── tests/
│       ├── constants.py          # ConstantsTest
│       ├── basic_include.py      # BasicIncludeTest
│       └── ...                   # Other test cases
├── extensions/
│   └── install_packages.sh       # Extension package installer
└── data/
    └── ...                       # Data tests (run separately via pytest)
```

The `metaflow_test` package is excluded from the Metaflow distribution package — it is listed in `setup.py` `find_packages(exclude=["metaflow_test"])` [setup.py:46]() and is only used during development and CI.

Sources: [setup.py:46](), [test/core/metaflow_test/__init__.py](), [test/core/metaflow_test/formatter.py](), [test/core/metaflow_test/cli_check.py](), [test/core/metaflow_test/metadata_check.py]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/full-stack-test.yml](.github/workflows/full-stack-test.yml)
- [.github/workflows/metaflow.s3_tests.minio.yml](.github/workflows/metaflow.s3_tests.minio.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test-card-build.yml](.github/workflows/test-card-build.yml)
- [.github/workflows/test-stubs.yml](.github/workflows/test-stubs.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [R/tests/run_tests.R](R/tests/run_tests.R)

</details>



## Purpose and Scope

This document covers Metaflow's continuous integration and deployment (CI/CD) infrastructure implemented using GitHub Actions. The pipeline includes automated testing across multiple Python and R versions, type stub validation, security analysis, and automated package publishing to PyPI. For information about local development setup, see page 8.1. For details about the testing framework used within flows, see page 8.3.

## Workflow Architecture Overview

The CI/CD pipeline consists of seven GitHub Actions workflow files. The table below summarizes each workflow's trigger conditions and purpose.

| Workflow File | Triggers | Purpose |
|---|---|---|
| `test.yml` | push/PR to master, `workflow_call` | Core Python and R tests, pre-commit checks |
| `test-stubs.yml` | push/PR to master, `workflow_call` | Type stub validation via mypy |
| `publish.yml` | Release published | Build and publish packages to PyPI |
| `codeql.yml` | push/PR to master, weekly schedule | CodeQL security analysis |
| `full-stack-test.yml` | push/PR to master | End-to-end flow on Minikube |
| `metaflow.s3_tests.minio.yml` | push/PR to master (label-gated) | S3 compatibility tests against MinIO |
| `test-card-build.yml` | PR touching `cards/ui/**` | Card UI Svelte build verification |

**Trigger and dependency diagram:**

```mermaid
graph TB
    subgraph "Triggers"
        PushMaster["Push to master"]
        PullRequest["Pull Request to master"]
        Release["Release published"]
        WeeklySchedule["Weekly cron (Friday)"]
        LabelGated["PR labeled 'approved' or 'ok-to-test'"]
        CardUIPath["PR touches metaflow/plugins/cards/ui/**"]
    end

    subgraph "Workflow Files"
        TestYml[".github/workflows/test.yml"]
        TestStubsYml[".github/workflows/test-stubs.yml"]
        PublishYml[".github/workflows/publish.yml"]
        CodeQLYml[".github/workflows/codeql.yml"]
        FullStackYml[".github/workflows/full-stack-test.yml"]
        MinioYml[".github/workflows/metaflow.s3_tests.minio.yml"]
        CardBuildYml[".github/workflows/test-card-build.yml"]
    end

    PushMaster --> TestYml
    PushMaster --> TestStubsYml
    PushMaster --> CodeQLYml
    PushMaster --> FullStackYml
    PushMaster --> MinioYml

    PullRequest --> TestYml
    PullRequest --> TestStubsYml
    PullRequest --> CodeQLYml
    PullRequest --> FullStackYml

    LabelGated --> MinioYml
    CardUIPath --> CardBuildYml

    Release --> PublishYml
    PublishYml -->|"uses: workflow_call"| TestYml
    PublishYml -->|"uses: workflow_call"| TestStubsYml
    PublishYml -->|"needs: [test, test-stubs]"| DeployJob["deploy job"]

    WeeklySchedule --> CodeQLYml
```

Sources: [.github/workflows/test.yml:2-9](), [.github/workflows/publish.yml:2-11](), [.github/workflows/test-stubs.yml:2-9](), [.github/workflows/codeql.yml:14-21](), [.github/workflows/full-stack-test.yml:1-10](), [.github/workflows/metaflow.s3_tests.minio.yml:1-17](), [.github/workflows/test-card-build.yml:1-9]()

## Testing Workflows

### Core Test Workflow (`test.yml`)

The primary test workflow validates Metaflow across multiple Python versions and operating systems using a matrix strategy. It contains three jobs: `pre-commit`, `Python`, and `R`.

**Python test matrix:**

| OS | Python Versions |
|---|---|
| `ubuntu-22.04` | 3.7, 3.8, 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 |
| `macos-latest` | 3.10, 3.11, 3.12, 3.13, 3.14 |

**R test matrix:**

| OS | R Version |
|---|---|
| `ubuntu-22.04` | 4.4.1 |

**Jobs in `test.yml`:**

| Job name | Runner action | Tool |
|---|---|---|
| `pre-commit` | `pre-commit/action@2c7b3805...` | `pre-commit` hooks |
| `Python` | `actions/setup-python@a309ff8b...` | `tox` |
| `R` | `r-lib/actions/setup-r@33f03a86...` | `Rscript run_tests.R` |

The Python job installs `tox` and `numpy`, then executes `tox` [.github/workflows/test.yml:51-57](). The R job installs system packages via `apt-get`, sets up a Python virtual environment, installs `devtools` and R package dependencies, and then runs the test suite via `Rscript run_tests.R` [.github/workflows/test.yml:75-92]().

The `workflow_call` trigger [.github/workflows/test.yml:9]() allows `publish.yml` to invoke this workflow as a reusable dependency.

**Job and tool mapping diagram:**

```mermaid
graph LR
    subgraph "test.yml"
        PreCommitJob["pre-commit job"]
        PythonJob["Python job (matrix)"]
        RJob["R job (matrix)"]
    end

    subgraph "Python job steps"
        SetupPython["actions/setup-python"]
        InstallDeps["pip install tox numpy"]
        RunTox["tox"]
    end

    subgraph "R job steps"
        SetupR["r-lib/actions/setup-r"]
        SysDeps["apt-get: libcurl4-openssl-dev libgit2-dev etc."]
        PythonVenv["python3 -m venv path/to/venv && pip install ."]
        RDeps["devtools::install_deps + R CMD INSTALL R"]
        RunTests["Rscript R/tests/run_tests.R"]
    end

    subgraph "R/tests/run_tests.R"
        VenvCreate["virtualenv_create('r-metaflow')"]
        VenvInstall["virtualenv_install('r-metaflow', ...)"]
        Testthat["source('testthat.R')"]
        IntegrationTests["source('run_integration_tests.R')"]
    end

    PythonJob --> SetupPython --> InstallDeps --> RunTox
    RJob --> SetupR --> SysDeps --> PythonVenv --> RDeps --> RunTests
    RunTests --> VenvCreate --> VenvInstall --> Testthat
    Testthat --> IntegrationTests
```

Sources: [.github/workflows/test.yml:14-92](), [R/tests/run_tests.R:1-8]()

### Type Stubs Testing (`test-stubs.yml`)

The `test-stubs.yml` workflow validates Metaflow's type stubs (see page 8.2) using `mypy` and `pytest-mypy-plugins` across the same Python version matrix as `test.yml`.

**Steps per matrix cell:**

1. Install `pytest`, `build`, `mypy<1.9`, and `pytest-mypy-plugins`
2. `pip install .` to install Metaflow
3. `metaflow develop stubs install --force` to generate and install the stubs package
4. Copy `./stubs/test/setup.cfg` to a version-specific file `mypy_<ver>.cfg` and append `python_version = <ver>`
5. For Python 3.7 specifically, also append `follow_imports = skip` [.github/workflows/test-stubs.yml:59]()
6. Run `pytest --mypy-ini-file test/mypy_<ver>.cfg --mypy-only-local-stub` via the `nick-fields/retry@v2` action (max 2 attempts, 3-minute timeout) [.github/workflows/test-stubs.yml:62-69]()

**Stub testing pipeline diagram:**

```mermaid
graph LR
    subgraph "test-stubs.yml (per matrix cell)"
        InstallTools["pip install mypy pytest-mypy-plugins"]
        InstallMF["pip install . (metaflow)"]
        InstallStubs["metaflow develop stubs install --force"]
        GenConfig["cp setup.cfg mypy_VER.cfg\nappend python_version"]
        Py37Special["if ver==3.7: append follow_imports=skip"]
        RunMypy["pytest --mypy-ini-file test/mypy_VER.cfg\n--mypy-only-local-stub"]
        RetryWrapper["nick-fields/retry@v2\n(max_attempts=2, timeout=3m)"]
    end

    InstallTools --> InstallMF --> InstallStubs --> GenConfig --> Py37Special --> RetryWrapper
    RetryWrapper --> RunMypy
```

Sources: [.github/workflows/test-stubs.yml:14-69]()

## Publishing Workflow (`publish.yml`)

The `publish.yml` workflow handles automated package publishing when a GitHub Release is published. It invokes `test.yml` and `test-stubs.yml` as reusable workflows via `workflow_call`, then gates the `deploy` job on both passing.

Authentication uses PyPI **Trusted Publishing** (OIDC) rather than stored secrets — the `deploy` job runs in the `pypi` GitHub Environment and requests `id-token: write` permission [.github/workflows/publish.yml:14-17]().

**Publish pipeline diagram:**

```mermaid
graph TB
    subgraph "publish.yml"
        ReleaseTrigger["on: release published"]
        TestJob["job: test\n(uses: .github/workflows/test.yml)"]
        TestStubsJob["job: test-stubs\n(uses: .github/workflows/test-stubs.yml)"]
        DeployJob["job: deploy\n(needs: [test, test-stubs])\nenvironment: pypi"]
    end

    subgraph "deploy job steps"
        InstallMF["pip install ."]
        GenStubs["StubGenerator('./metaflow-stubs').write_out()\n(metaflow.cmd.develop.stub_generator)"]
        BuildMain["python3 setup.py sdist bdist_wheel --universal"]
        BuildStubs["cd ./stubs && python3 setup.py sdist bdist_wheel --universal"]
        PublishStubsPkg["pypa/gh-action-pypi-publish\n(packages-dir: ./stubs/dist)"]
        PublishMainPkg["pypa/gh-action-pypi-publish\n(packages-dir: dist/)"]
    end

    ReleaseTrigger --> TestJob
    ReleaseTrigger --> TestStubsJob
    TestJob --> DeployJob
    TestStubsJob --> DeployJob

    DeployJob --> InstallMF --> GenStubs
    GenStubs --> BuildStubs --> PublishStubsPkg
    InstallMF --> BuildMain --> PublishMainPkg
```

**Key steps in the `deploy` job:**

| Step | Command / Action |
|---|---|
| Install metaflow | `pip install .` |
| Generate stubs | `StubGenerator('./metaflow-stubs').write_out()` via `metaflow.cmd.develop.stub_generator` |
| Build main package | `python3 setup.py sdist bdist_wheel --universal` |
| Build stubs package | `cd ./stubs && python3 setup.py sdist bdist_wheel --universal` |
| Publish stubs to PyPI | `pypa/gh-action-pypi-publish@ed0c5393...` with `packages-dir: ./stubs/dist` |
| Publish main to PyPI | `pypa/gh-action-pypi-publish@ed0c5393...` with default `dist/` |

Sources: [.github/workflows/publish.yml:1-44]()

## Security and Quality Analysis

### CodeQL Security Scanning (`codeql.yml`)

The `codeql.yml` workflow provides automated security analysis for Python and JavaScript code using GitHub's CodeQL engine.

- **Languages analyzed:** `javascript`, `python` (matrix) [.github/workflows/codeql.yml:35-36]()
- **Schedule:** Also runs on a weekly cron `22 12 * * 5` (Fridays) [.github/workflows/codeql.yml:20-21]()
- **Permissions:** `actions: read`, `contents: read`, `security-events: write` [.github/workflows/codeql.yml:27-30]()

**CodeQL pipeline diagram:**

```mermaid
graph LR
    subgraph "codeql.yml (per language: javascript, python)"
        Checkout["actions/checkout@v6"]
        InitCodeQL["github/codeql-action/init@v2\n(languages: matrix.language)"]
        Autobuild["github/codeql-action/autobuild@v2"]
        Analyze["github/codeql-action/analyze@v2\n(category: /language:matrix.language)"]
    end

    Checkout --> InitCodeQL --> Autobuild --> Analyze
```

Sources: [.github/workflows/codeql.yml:22-76]()

### Card UI Build Test (`test-card-build.yml`)

This workflow verifies that the Svelte-based card UI compiles successfully. It is triggered only when a pull request modifies files under `metaflow/plugins/cards/ui/**` [.github/workflows/test-card-build.yml:6-8]().

Steps: `npm ci` followed by `npm run build`, executed with `working-directory: ./metaflow/plugins/cards/ui` using Node.js 20.x.

Sources: [.github/workflows/test-card-build.yml:1-22]()

## Additional Workflows

### Full-Stack Kubernetes Test (`full-stack-test.yml`)

This workflow runs a real end-to-end Metaflow flow against a local Minikube cluster using the `metaflow-dev` CLI (see page 1.3). It is triggered on push and pull requests to `master`.

**Steps:**

1. Install Metaflow with `kubernetes` extra: `pip install . kubernetes`
2. Start Minikube stack in background: `MINIKUBE_CPUS=2 metaflow-dev all-up &`
3. Wait for readiness: `WAIT_TIMEOUT=600 metaflow-dev wait-until-ready`
4. Run a Metaflow tutorial flow via `metaflow-dev shell`: `python metaflow/tutorials/00-helloworld/helloworld.py --environment=pypi run --with kubernetes --with card`
5. Tear down: `metaflow-dev down`

Sources: [.github/workflows/full-stack-test.yml:1-44]()

### S3/MinIO Compatibility Tests (`metaflow.s3_tests.minio.yml`)

This workflow runs the S3 data tools test suite against a local MinIO instance. Because it requires a Minikube environment, it is **label-gated**: it only runs on PRs that have been labeled `approved` or `ok-to-test` [.github/workflows/metaflow.s3_tests.minio.yml:17]().

**Matrix:** `ubuntu-22.04` × Python `3.8, 3.9, 3.10, 3.11, 3.12`

**Key environment variables set before test execution:**

| Variable | Value |
|---|---|
| `AWS_ACCESS_KEY_ID` | `rootuser` |
| `AWS_SECRET_ACCESS_KEY` | `rootpass123` |
| `AWS_DEFAULT_REGION` | `us-east-1` |
| `METAFLOW_S3_TEST_ROOT` | `s3://metaflow-test/metaflow/` |
| `METAFLOW_DATASTORE_SYSROOT_S3` | `s3://metaflow-test/metaflow/` |
| `AWS_ENDPOINT_URL_S3` | `http://localhost:9000` |
| `MINIO_TEST` | `1` |

Tests run from `test/data/` using `python3 -m pytest --benchmark-skip -s -v` [.github/workflows/metaflow.s3_tests.minio.yml:56-58]().

Sources: [.github/workflows/metaflow.s3_tests.minio.yml:1-62]()

## Workflow Integration and Dependencies

The workflows are designed with specific dependency relationships to ensure quality gates are maintained.

| Workflow | Triggers | Dependencies | Purpose |
|----------|----------|-------------|---------|
| `test.yml` | Push, PR | None | Core functionality testing |
| `test-stubs.yml` | Push, PR | None | Type safety validation |
| `publish.yml` | Release | `test.yml`, `test-stubs.yml` | Package publishing |
| `codeql.yml` | Push, PR, Schedule | None | Security analysis |

The `publish.yml` workflow explicitly declares dependencies using `workflow_call` [.github/workflows/publish.yml:7](), [.github/workflows/publish.yml:9]() and `needs` declarations [.github/workflows/publish.yml:11]() to ensure no packages are published without passing all tests.

**Sources:** [.github/workflows/test.yml:9](), [.github/workflows/test-stubs.yml:9](), [.github/workflows/publish.yml:6-11](), [.github/workflows/codeql.yml:14-21]()