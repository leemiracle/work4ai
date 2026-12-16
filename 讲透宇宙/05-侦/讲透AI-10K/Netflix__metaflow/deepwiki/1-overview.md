<!-- source: DeepWiki mcp.deepwiki.com · repo Netflix/metaflow · page 1 Overview · fetched 2026-11-19 -->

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

