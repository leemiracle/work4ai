# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [NNsight.md](NNsight.md)
- [README.md](README.md)
- [docs/concepts/index.md](docs/concepts/index.md)
- [docs/errors/index.md](docs/errors/index.md)
- [docs/index.md](docs/index.md)
- [docs/reference/index.md](docs/reference/index.md)
- [pyproject.toml](pyproject.toml)
- [src/nnsight/__init__.py](src/nnsight/__init__.py)

</details>



## Purpose and Scope
NNsight is a neural network interpretation and manipulation library designed to inspect and alter internal PyTorch model states during inference [README.md:20-27](). This page provides a comprehensive architectural overview of NNsight version 0.8, detailing its layered codebase structure, the data flow from user-written intervention blocks through AST capture and compilation, and the cooperative greenlet-based interleaving execution model [NNsight.md:1-25]().

Sources: [README.md:20-27](), [NNsight.md:1-25]()

## Core Purpose and the Intervention Problem
Traditional deep learning interpretability relies on PyTorch forward hooks (`torch.nn.Module.register_forward_hook`) [NNsight.md:54-61](). While functional, hooks suffer from poor composability, require managing disconnected callback scopes, and cannot easily reach sub-operations inside a module's `forward` method [NNsight.md:55-61]().

NNsight solves this by introducing a **deferred execution model**. Users write straight-line Python code inside a `with model.trace(...)` block, treating transient activations as if they were immediately available [NNsight.md:62-88](). NNsight captures this code, compiles it, and executes it **interleaved** with the model's forward pass, blocking worker execution until each required activation is produced by the model [NNsight.md:82-87]().

Sources: [NNsight.md:54-88]()

## Layered Design Architecture
The NNsight codebase is organized into three primary architectural subsystems under `src/nnsight/`:
1.  **`tracing/`**: Responsible for user interface context managers (`trace`, `generate`, `scan`, `edit`, `session`), frame inspection, AST parsing, memoization (`BLOCKS`), compilation, and exception handling (`ExitTracingException`) [src/nnsight/__init__.py:81-84]().
2.  **`intervention/`**: Implements the `Envoy` proxy tree mirroring module structures, the `eproperty` descriptor system (`.output`, `.input`, `.inputs`), source-level AST rewriting (`.source`), and the greenlet-based `Interleaver` and `Mediator` execution engine [src/nnsight/__init__.py:89]().
3.  **`modeling/`**: Houses concrete model wrappers and runtimes, including base `NNsight` wrapping, `TransformersModel` (backed by HuggingFace pipelines), `DiffusionModel`, and the `VLLM` inference engine integration [src/nnsight/__init__.py:87](), [src/nnsight/__init__.py:94-98]().

**Diagram: System Architecture Bridging Natural Language to Code Entities**

```mermaid
graph TB
    subgraph Natural_Language_Space["Natural Language Space"]
        UI["User Trace Context"]
        ProxyTree["Module Proxy Tree"]
        Coordination["Greenlet Interleaver & Mediator"]
        Transformers["HuggingFace Transformers Wrapper"]
    end

    subgraph Code_Entity_Space["Code Entity Space (src/nnsight/)"]
        Tracer["src/nnsight/tracing/tracer.py:Tracer"]
        EnvoyClass["src/nnsight/intervention/envoy.py:Envoy"]
        InterleaverClass["src/nnsight/intervention/interleaver.py:Interleaver"]
        TransformersModelClass["src/nnsight/modeling/transformers.py:TransformersModel"]
        NNsightBase["src/nnsight/modeling/base.py:NNsight"]
    end

    UI --> Tracer
    ProxyTree --> EnvoyClass
    Coordination --> InterleaverClass
    Transformers --> TransformersModelClass
    NNsightBase --> EnvoyClass
```

Sources: [src/nnsight/__init__.py:81-84](), [src/nnsight/__init__.py:87](), [src/nnsight/__init__.py:89](), [src/nnsight/__init__.py:94-98]()

## Execution Pipeline: Tracing to Greenlet Interleaving
When a user opens a trace context, NNsight processes the block through four sequential phases: capture, parse, compile, and greenlet-interleaved execution [NNsight.md:130-140]().

**Diagram: Tracing and Greenlet Data Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Tracer as "src/nnsight/tracing/tracer.py:Tracer"
    participant Compiler as "Python AST & Compile"
    participant Interleaver as "src/nnsight/intervention/interleaver.py:Interleaver"
    participant Mediator as "src/nnsight/intervention/interleaver.py:Mediator (Greenlet)"
    participant Model as "torch.nn.Module.forward"

    User->>Tracer: "with model.trace(...) as tracer:"
    activate Tracer
    Tracer->>Compiler: "Capture frame, parse AST, compile function"
    Compiler-->>Tracer: "Executable code object"
    
    Tracer->>Interleaver: "Initialize execution and create Mediator greenlet"
    activate Interleaver
    
    par Forward Pass & Greenlet Interleaving
        Interleaver->>Model: "Run model forward pass"
        Model->>Interleaver: "Module hook fires (VALUE event)"
        Interleaver->>Mediator: "Provide activation tensor"
        activate Mediator
        Mediator->>Mediator: "Execute user intervention statement"
        Mediator->>Interleaver: "Request/Swap/Skip/Barrier"
        deactivate Mediator
    end

    Interleaver-->>Tracer: "Execution finished"
    deactivate Interleaver
    Tracer-->>User: "Return saved results (tracer.result)"
    deactivate Tracer
```

### 1. Capture and AST Parsing
Upon entering a trace context manager, `Tracer` (or its specialized subclasses like `InterleavingTracer`) inspects the caller's stack frame to capture the source code of the `with` block [src/nnsight/tracing/tracer.py:81-84](). Python's `ast` module parses the block into an abstract syntax tree, recording referenced variables and expressions [NNsight.md:23-24]().

### 2. Compilation and Namespace Merging
The captured AST is wrapped into a callable function with merged global and local namespaces, allowing the intervention code to reference local variables defined outside the block [NNsight.md:24-25]().

### 3. Interleaved Execution via Greenlets
NNsight v0.8 utilizes cooperative **greenlets** via the `greenlet` library [pyproject.toml:31]() for interleaved execution. Each invoke block runs in its own worker greenlet (`Mediator`) [docs/concepts/threading-and-mediators.md](). When intervention code reads an `.output` property, the `Mediator` yields control, parking until the PyTorch module forward pass triggers a hook. This hook delivers the value via the `Event` protocol (`VALUE`, `SWAP`, `SKIP`, `BARRIER`) [docs/concepts/interleaver-and-controller.md]().

Sources: [pyproject.toml:31](), [NNsight.md:23-25](), [src/nnsight/tracing/tracer.py:81-84](), [docs/concepts/threading-and-mediators.md](), [docs/concepts/interleaver-and-controller.md]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/access-and-modify.md](docs/usage/access-and-modify.md)
- [docs/usage/iteration.md](docs/usage/iteration.md)
- [docs/usage/save.md](docs/usage/save.md)
- [docs/usage/scan.md](docs/usage/scan.md)
- [docs/usage/trace.md](docs/usage/trace.md)
- [pyproject.toml](pyproject.toml)
- [src/nnsight/__init__.py](src/nnsight/__init__.py)

</details>



This page provides a high-level overview of installing NNsight, wrapping models, and running your first interventions. For detailed technical instructions regarding optional dependencies, C extension compilation, and API key configuration, see [Installation and Configuration](#2.1). For an exhaustive walkthrough of the deferred execution mental model and tracing mechanics, see [First Trace Example](#2.2).

Sources: []()

---

## Installation and Configuration Overview

NNsight installs via standard package management tools using definitions in `pyproject.toml` [pyproject.toml:5-46](). The core installation includes PyTorch, Transformers, Greenlet, Pydantic, and Cloudpickle [pyproject.toml:28-46](). Optional extras such as `vllm` or `dev` supply specialized runtimes and testing suites [pyproject.toml:48-71](). 

Upon import, NNsight attempts to load the optional C extension `py_mount` to attach `.save()` directly onto arbitrary Python objects, falling back to functional `save()` calls if compilation fails [src/nnsight/__init__.py:139-149](). Remote execution through NDIF requires configuring an authentication token via `nnsight.ndif.login()` [src/nnsight/__init__.py:132]().

For step-by-step installation instructions, dependency extras, and environment setup, see [Installation and Configuration](#2.1).

Sources: [pyproject.toml:28-71](), [src/nnsight/__init__.py:139-149](), [src/nnsight/__init__.py:132]()

---

## First Trace Example and Deferred Execution

The foundational abstraction in NNsight is the **trace context**, entered via `model.trace(...)` [docs/usage/trace.md:13](). When wrapping models with `TransformersModel` or base `NNsight` wrappers, an `Envoy` proxy tree mirrors the module hierarchy [src/nnsight/__init__.py:89](). Code written inside the trace context is captured rather than immediately executed; upon exiting the context, NNsight runs the model and the intervention code interleaved together.

### NNsight Core Components
```mermaid
graph TD
    A[User Code] --> B{with model.trace(...)}
    B --> C[Intervention Logic]
    C --> D["model.transformer.wte.output = torch.zeros_like(...)"]
    C --> E["model.transformer.h[0].output[:] = 0"]
    C --> F["hidden = model.transformer.h[-1].output.save()"]
    B --> G[Exit Trace Context]
    G --> H[NNsight Backend]
    H --> I[Model Forward Pass]
    H --> J[Interleave Intervention]
    J --> K[Return Saved Values]

    subgraph "NNsight System"
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
    end
```
Sources: [docs/usage/access-and-modify.md:29-35](), [docs/usage/trace.md:13]()

The `model.trace()` context captures the operations within its `with` block. For example, `model.transformer.wte.output = ...` demonstrates a replacement, `model.transformer.h[0].output[:] = 0` an in-place modification, and `model.transformer.h[-1].output.save()` a read operation [docs/usage/access-and-modify.md:29-35](). The `.save()` method (or `nnsight.save()`) is crucial for persisting values outside the trace context [docs/usage/save.md:11-12](). Without it, variables defined within the `with` block will not be accessible after the block exits [docs/usage/save.md:13-14]().

### `save()` and `nnsight.save()`
```mermaid
graph TD
    A["Value (e.g., model.output.logits)"] --> B{Is it an object with .save()?}
    B -- Yes --> C["value.save()"]
    B -- No (e.g., int, list) --> D["nnsight.save(value)"]
    C --> E[Marked for persistence]
    D --> E
    E --> F{Trace Context Exits}
    F --> G[Value returned from trace]
```
Sources: [src/nnsight/__init__.py:80](), [src/nnsight/tracing/tracer.py:11](), [docs/usage/save.md:32-34]()

For a complete minimal working example, token extraction, and activation saving walkthrough, see [First Trace Example](#2.2).

Sources: [docs/usage/access-and-modify.md:29-35](), [docs/usage/save.md:11-14](), [src/nnsight/__init__.py:80](), [src/nnsight/tracing/tracer.py:11]()

---

## Child Pages

- [Installation and Configuration](#2.1) — Installation procedures, dependency extras from `pyproject.toml`, optional C extension compilation, and NDIF API key setup.
- [First Trace Example](#2.2) — Minimal working example, model loading, trace context entry, activation access, and the deferred execution mental model.

---

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/nnsight/__init__.py](src/nnsight/__init__.py)
- [src/nnsight/_c/py_mount.c](src/nnsight/_c/py_mount.c)
- [src/nnsight/config.yaml](src/nnsight/config.yaml)
- [src/nnsight/schema/config.py](src/nnsight/schema/config.py)

</details>





This page provides detailed technical instructions for installing `nnsight`, configuring its environment, building the optional `py_mount` C extension, and setting up API keys and configuration parameters for local and remote execution.

---

## 1. Installation and Dependencies

`nnsight` requires Python >= 3.10. It can be installed directly from PyPI or built from source using standard package managers. 

### Core Dependencies
The core package installation pulls in libraries responsible for tensor operations, greenlet-based cooperative multitasking, configuration management, serialization, and HuggingFace hub integration:
* `torch`
* `greenlet`
* `pydantic`
* `pyyaml`
* `cloudpickle`
* `transformers` and `huggingface-hub`
* Remote execution clients (`websocket-client`, `zstandard`, `httpx`, `tqdm`)

### Optional Dependency Groups
Optional dependencies are organized into extras defined in packaging specifications:
* **dev**: Testing and model support (`pytest`, `pillow`, `diffusers`, `accelerate`, `pandas`, `timm`) [pyproject.toml:50-59]()
* **vllm**: High-throughput tensor-parallel inference (`vllm`, `triton`) [pyproject.toml:61-65]()
* **serve**: HTTP serving via `nnsight-serve` CLI (`nnsight[vllm]`, `fastapi`, `uvicorn`) [pyproject.toml:67-72]()

Sources: [pyproject.toml:28-72]()

---

## 2. C Extension: `py_mount`

`nnsight` utilizes an optional C extension (`py_mount`) defined in `src/nnsight/_c/py_mount.c` to inject the `.save()` method directly onto Python's base object class (`PyBaseObject_Type`) [src/nnsight/_c/py_mount.c:60-63](). This allows any Python object (such as tensors or intermediate activations) to be marked for saving via `value.save()` instead of relying exclusively on functional wrappers like `nnsight.save(value)` [src/nnsight/__init__.py:138-139]().

### Implementation Details
* `mount_function`: Parses arguments (`func`, `mount_point`), checks if the object is callable, manages a dynamic array of mounted functions, and alters `PyBaseObject_Type`'s dictionary via `PyType_Modified` [src/nnsight/_c/py_mount.c:26-67]().
* `unmount_function`: Reverses the injection by clearing items from the base type dictionary [src/nnsight/_c/py_mount.c:70-99]().

During package initialization, `CONFIG.APP.PYMOUNT` gates whether the extension is loaded and mounted [src/nnsight/__init__.py:141-149]().

### Diagram: C Extension Mounting Workflow
The following diagram maps the natural language concept of extension mounting to the exact C and Python entities responsible for modifying the Python object model.

```mermaid
graph TD
    subgraph "Initialization Space"
        Init["src/nnsight/__init__.py"] -->|Reads CONFIG.APP.PYMOUNT| Check{CONFIG.APP.PYMOUNT} [src/nnsight/__init__.py:141]()
        Check -->|True| ImportC["from ._c import mount"] [src/nnsight/__init__.py:145]()
    end

    subgraph "C Extension Space (src/nnsight/_c/py_mount.c)"
        ImportC -->|Calls| MountFunc["mount(save, 'save')"] [src/nnsight/__init__.py:146]()
        MountFunc["mount_function(func, 'save')"] -->|Fetches Type Dict| GetDict["get_dict(&PyBaseObject_Type)"] [src/nnsight/_c/py_mount.c:60]()
        GetDict -->|Accesses| PyTypeDict["tp_dict"] [src/nnsight/_c/py_mount.c:18]()
    end

    subgraph "CPython Runtime Space"
        PyTypeDict -->|Modifies| BaseObj["PyBaseObject_Type"] [src/nnsight/_c/py_mount.c:61]()
        BaseObj -->|Exposes Method| ObjSave["object.save()"]
    end
```
Sources: [src/nnsight/_c/py_mount.c:16-67](), [src/nnsight/__init__.py:141-149](), [src/nnsight/schema/config.py:41-42]()

---

## 3. Configuration and Environment

Configuration settings are governed by `Config` schemas defined in `src/nnsight/schema/config.py`, supporting a hierarchical loading pattern: **Shipped defaults < User config file < Environment variables / Colab secrets** [src/nnsight/schema/config.py:93-117](). The default configuration values are shipped in `src/nnsight/config.yaml` [src/nnsight/config.yaml:1-14]().

### Configuration Parameters
The active configuration is split into distinct logical blocks:

| Block | Field | Default | Purpose / Behavior |
| :--- | :--- | :--- | :--- |
| **API** | `HOST` | `"https://api.ndif.us"` | Base URL for remote NDIF execution [src/nnsight/schema/config.py:17-17]() |
| **API** | `APIKEY` | `None` | Authentication token for NDIF remote requests [src/nnsight/schema/config.py:20-20]() |
| **API** | `COMPRESS` | `True` | Zstd-compress request payloads and decompress results [src/nnsight/schema/config.py:23-23]() |
| **APP** | `DEBUG` | `False` | Enables verbose diagnostics and per-status timelines (`NNSIGHT_DEBUG` env var) [src/nnsight/schema/config.py:35-35]() |
| **APP** | `REMOTE_LOGGING`| `True` | Displays status spinners and download progress bars for remote runs [src/nnsight/schema/config.py:37-37]() |
| **APP** | `PYMOUNT` | `True` | Enables object-level `.save()` via the `py_mount` C extension [src/nnsight/schema/config.py:42-42]() |
| **APP** | `DISABLE_CPP_BACKTRACE` | `True` | Neutralizes glibc `backtrace()` at import to prevent greenlet segfaults [src/nnsight/schema/config.py:48-48]() |

### Resolution and Environment Overrides
Configuration precedence resolves environment overrides dynamically on import and load within `Config._from_env()` and `Config._from_cli()` [src/nnsight/schema/config.py:119-152]():
1. **Environment Variables**: `NDIF_API_KEY` overrides `CONFIG.API.APIKEY`; `NDIF_HOST` overrides `CONFIG.API.HOST`; `NNSIGHT_DEBUG=1` sets `CONFIG.APP.DEBUG = True` [src/nnsight/schema/config.py:122-133]().
2. **Google Colab Secrets**: When environment variables and user files lack an API key, `Config.load()` attempts to fetch `NDIF_API_KEY` via `google.colab.userdata.get("NDIF_API_KEY")` [src/nnsight/schema/config.py:68-81]().
3. **User Config File Path**: Resolved via `$NNSIGHT_CONFIG` or defaulting to `$XDG_CONFIG_HOME/nnsight/config.yaml` [src/nnsight/schema/config.py:60-65]().

Sources: [src/nnsight/config.yaml:1-14](), [src/nnsight/schema/config.py:1-165]()

---

## 4. NDIF API Setup and Authentication

Executing traces remotely on NDIF infrastructure requires an authenticated API key. Keys can be acquired at [https://login.ndif.us/](https://login.ndif.us/).

### Authentication Methods
1. **Interactive Helper (`login`)**:
   ```python
   from nnsight import login, whoami
   login()  # Prompts securely via getpass and validates/persists the key
   whoami() # Returns metadata associated with the stored key
   ```
   The `login` function is part of the `nnsight.ndif` module [src/nnsight/__init__.py:128-136]().

2. **Persistent Programmatic Setup**:
   ```python
   from nnsight import CONFIG
   CONFIG.set_default_api_key("YOUR_API_KEY")
   # Persists directly to ~/.config/nnsight/config.yaml via Config.save()
   ```
   *(Reference: [src/nnsight/schema/config.py:153-162]())*

### Diagram: Configuration and API Key Data Flow
The following diagram bridges the user setup interface to the internal `Config` loader and file persistence layer.

```mermaid
graph TD
    subgraph "User Interface Space"
        CLI["nnsight CLI (nnsight.ndif:main)"] -->|Invokes| Main["nnsight.ndif.main()"] [pyproject.toml:76]()
        PythonCall["nnsight.login()"] -->|Calls| LoginFunc["nnsight.ndif.login(api_key)"] [src/nnsight/__init__.py:130]()
    end

    subgraph "Configuration Management Space (src/nnsight/schema/config.py)"
        LoginFunc -->|Calls| SetKey["Config.set_default_api_key(key)"] [src/nnsight/schema/config.py:160]()
        SetKey -->|Updates and Saves| ConfigSave["Config.save()"] [src/nnsight/schema/config.py:161]()
        ConfigSave -->|Writes YAML| YamlFile["~/.config/nnsight/config.yaml"] [src/nnsight/schema/config.py:155]()
    end

    subgraph "Runtime Loading Space"
        Load["Config.load()"] -->|Reads File| YamlFile [src/nnsight/schema/config.py:112]()
        Load -->|Checks Env| EnvCheck["os.environ['NDIF_API_KEY']"] [src/nnsight/schema/config.py:123]()
        Load -->|Checks Colab| ColabCheck["google.colab.userdata"] [src/nnsight/schema/config.py:74]()
        EnvCheck -->|Overrides| ActiveConfig["CONFIG.API.APIKEY"] [src/nnsight/schema/config.py:124]()
        ColabCheck -->|Fallback| ActiveConfig [src/nnsight/schema/config.py:126]()
    end
```
Sources: [src/nnsight/schema/config.py:1-165](), [src/nnsight/config.yaml:1-14](), [src/nnsight/__init__.py:128-136](), [pyproject.toml:76]()

---

# Page: First Trace Example

# First Trace Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [NNsight.md](NNsight.md)
- [README.md](README.md)
- [docs/usage/access-and-modify.md](docs/usage/access-and-modify.md)
- [docs/usage/iteration.md](docs/usage/iteration.md)
- [docs/usage/save.md](docs/usage/save.md)
- [docs/usage/scan.md](docs/usage/scan.md)
- [docs/usage/trace.md](docs/usage/trace.md)

</details>



## Purpose and Scope

This page explains the minimal `nnsight` trace workflow: wrap a model, provide an input to `model.trace(...)`, read or modify values during the trace, and save values that must remain available after the context exits. The key mental model is deferred execution: the trace body describes interventions that run interleaved with the model’s forward pass; it does not immediately read real activations as ordinary Python statements would. [README.md:22-26](), [NNsight.md:80-87](), [docs/usage/trace.md:11-16]()

Sources: [README.md:22-26](), [NNsight.md:80-87](), [docs/usage/trace.md:11-16]()

## The Mental Model: Deferred Execution

Inside `with model.trace(...)`, write ordinary Python that reads and modifies model values. An access such as `model.transformer.h[5].output` refers to the value at that module when the forward pass reaches it; it is not an immediately available activation tensor during the initial description of the trace. When the context exits, `nnsight` runs the model and interleaves the intervention code with the forward pass: reads wait for the relevant value, and writes are applied before the model continues with that value. [NNsight.md:80-87](), [README.md:62-65]()

Values assigned in the trace body do not automatically become available after the context. Mark values to keep with `.save()` or `nnsight.save(...)`, and bind the saved result to a name. [docs/usage/save.md:11-14](), [docs/usage/save.md:23-30](), [docs/usage/save.md:88-90]()

Sources: [NNsight.md:80-87](), [README.md:62-65](), [docs/usage/save.md:11-14](), [docs/usage/save.md:23-30](), [docs/usage/save.md:88-90]()

### Data Flow Overview

**From a Trace Body to Saved Results**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Body["Describe reads and writes in a trace body"]
        Keep["Keep selected results after the context"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Trace["model.trace(...)"]
        Envoy["Envoy .output"]
        Run["Interleaved model forward"]
        Save["value.save()"]
    end

    Body --> Trace
    Trace --> Envoy
    Envoy --> Run
    Run --> Save
    Save --> Keep
```

Sources: [NNsight.md:80-87](), [README.md:62-65](), [docs/usage/save.md:11-14]()

## Minimal Working Example

A minimal trace has four parts: construct or load a wrapped model, enter a trace context with an input, access the module values of interest in forward order, and save the results needed after the context. The examples below use the repository’s documented `NNsight` and `TransformersModel` entry points. [README.md:43-60](), [README.md:137-154](), [docs/usage/trace.md:18-30]()

Sources: [README.md:43-60](), [README.md:137-154](), [docs/usage/trace.md:18-30]()

### 1. Model Setup and Wrapping

For a plain PyTorch model, wrap the `torch.nn.Module` with `NNsight`; the repository’s quick-start example uses a `torch.nn.Sequential` model. For a pretrained Hugging Face model, the quick start uses `TransformersModel` with a model identifier and `dispatch=True`. Choose the wrapper appropriate to the model you want to trace. [README.md:41-46](), [README.md:137-154]()

Sources: [README.md:41-46](), [README.md:137-154]()

### 2. Entering the Trace Context

Pass the model input to `model.trace(...)` to describe a single forward pass. The trace body is the place to express reads, writes, and saves; model execution and those interventions are interleaved when the context exits. [docs/usage/trace.md:11-16](), [docs/usage/trace.md:18-30](), [NNsight.md:80-87]()

Within one invoke, access modules in the order they execute in the model. Requesting an earlier module after the forward pass has already moved past it can raise `OutOfOrderError`. [docs/usage/trace.md:29-30](), [docs/usage/access-and-modify.md:40-47]()

Sources: [docs/usage/trace.md:11-16](), [docs/usage/trace.md:18-30](), [NNsight.md:80-87](), [docs/usage/access-and-modify.md:40-47]()

### 3. Accessing Activations

Each wrapped module’s `Envoy` exposes `.output`, `.input`, and `.inputs` for its runtime values: `.output` is the module’s forward return value, `.input` is its first positional input (or first keyword argument value), and `.inputs` contains the positional and keyword arguments. These properties are accessed during a traced run; outside interleaving, accessing them raises a `ValueError`. [docs/usage/access-and-modify.md:11-19]()

A module’s `.output` has the type of the object that module returns. It may be a tensor or a tuple, so index tuple outputs when the value of interest is one element of the return. [README.md:67-69](), [docs/usage/access-and-modify.md:66-83]()

Assigning to an output slice modifies the live tensor in place; assigning a replacement changes the value passed onward by the model. [README.md:48-56](), [docs/usage/access-and-modify.md:49-64]()

Sources: [docs/usage/access-and-modify.md:11-19](), [README.md:67-69](), [docs/usage/access-and-modify.md:66-83](), [README.md:48-56](), [docs/usage/access-and-modify.md:49-64]()

### 4. Saving Values

Call `.save()` on a value, or pass it to `nnsight.save(...)`, to make it available after the trace context. Save inside the context and bind the saved value to a name; an unsaved local does not escape the tracing boundary. The function form also works for plain Python values such as integers and lists. [docs/usage/save.md:11-14](), [docs/usage/save.md:23-32](), [docs/usage/save.md:88-92]()

A saved tensor aliases the live tensor by default. If later in-place edits must not affect the saved copy, clone the value before saving it. [docs/usage/save.md:91-92]()

Sources: [docs/usage/save.md:11-14](), [docs/usage/save.md:23-32](), [docs/usage/save.md:88-92]()

## Key Components and Data Flow

The user-facing path connects a model wrapper’s trace context to module `Envoy` accessors and the runtime values they expose. The trace body describes operations; execution is deferred until the context exits, then the model forward and intervention code run interleaved. Explicit saves mark values for return across the context boundary. [NNsight.md:80-87](), [docs/usage/access-and-modify.md:11-19](), [docs/usage/save.md:11-14]()

**Natural Language to Code Entities: Trace Lifecycle**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        User["Load a model and describe an intervention"]
        Read["Read or modify an activation"]
        Return["Use selected values after the trace"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Wrapper["NNsight or TransformersModel"]
        Context["model.trace(...)"]
        Accessor["Envoy .output / .input / .inputs"]
        Execution["Interleaved forward execution"]
        Saved[".save() or nnsight.save(...)"]
    end

    User --> Wrapper
    Wrapper --> Context
    Context --> Accessor
    Read --> Accessor
    Accessor --> Execution
    Execution --> Saved
    Saved --> Return
```

Sources: [README.md:41-60](), [README.md:137-154](), [NNsight.md:80-87](), [docs/usage/access-and-modify.md:11-19](), [docs/usage/save.md:11-14]()

### Summary Table: Trace Operations

| Action | Code entity | Role |
|---|---|---|
| Wrap or load a model | `NNsight` or `TransformersModel` | Provides a traceable model interface. [README.md:41-46](), [README.md:137-154]() |
| Start a single forward trace | `model.trace(input)` | Opens the trace context for a model input. [docs/usage/trace.md:18-30]() |
| Access module values | `Envoy.output`, `Envoy.input`, `Envoy.inputs` | Reads or replaces runtime values at module boundaries. [docs/usage/access-and-modify.md:11-19]() |
| Keep a value after the context | `.save()` or `nnsight.save(...)` | Marks a value to survive the trace boundary. [docs/usage/save.md:11-14](), [docs/usage/save.md:23-32]() |
| Run the intervention | Interleaved forward execution | Executes the model and trace body together after the context exits. [NNsight.md:80-87]() |

Sources: [README.md:41-46](), [README.md:137-154](), [docs/usage/trace.md:18-30](), [docs/usage/access-and-modify.md:11-19](), [docs/usage/save.md:11-14](), [docs/usage/save.md:23-32](), [NNsight.md:80-87]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/deferred-execution.md](docs/concepts/deferred-execution.md)
- [docs/concepts/threading-and-mediators.md](docs/concepts/threading-and-mediators.md)
- [src/nnsight/intervention/envoy.py](src/nnsight/intervention/envoy.py)
- [src/nnsight/intervention/interleaver.py](src/nnsight/intervention/interleaver.py)
- [src/nnsight/modeling/base.py](src/nnsight/modeling/base.py)
- [src/nnsight/modeling/language.py](src/nnsight/modeling/language.py)
- [src/nnsight/modeling/mixins/loadable.py](src/nnsight/modeling/mixins/loadable.py)
- [src/nnsight/modeling/mixins/meta.py](src/nnsight/modeling/mixins/meta.py)

</details>



This page introduces the foundational systems that underpin all NNsight functionality: the **Envoy mirror tree**, **deferred execution**, the **Interleaver/Mediator greenlet protocol**, and **event types**. Understanding these core concepts is necessary for navigating the codebase and reasoning about how interventions are captured and executed.

- For model wrapper hierarchies, see [Model Wrappers](#3.1)
- For the full tracing context API and AST parsing, see [Tracing and Contexts](#3.2)
- For Envoy tree construction, paths, and `eproperty`, see [The Envoy Proxy System](#3.3)
- For code capture, compilation, and execution backends, see [Deferred Execution Model](#3.4)
- For the Interleaver and Mediator greenlet architecture, see [Interleaving, Mediators, and Greenlets](#3.5)

---

## Overview

NNsight enables interpreting and intervening on neural networks by wrapping standard PyTorch models and intercepting their execution. When a user writes a `with model.trace(...)` block, the system transitions through several phases bridging standard Python code and running model activations.

1.  **Capture**: The source code inside the `with` block is extracted via AST inspection and compiled into a function [src/nnsight/intervention/envoy.py:88-96]().
2.  **Envoy Access**: Inside the block, attributes like `model.transformer.h[0].output` refer to `Envoy` proxy objects [src/nnsight/intervention/envoy.py:110-136]() that mirror the module hierarchy.
3.  **Execution**: The compiled function runs in a cooperative greenlet worker via a `Mediator` [src/nnsight/intervention/interleaver.py:119-133](). When it accesses `.output`, the worker parks until the model's forward pass reaches that module.
4.  **Interleaving**: PyTorch hooks managed by an `Interleaver` [src/nnsight/intervention/interleaver.py:25-31]() fire during the forward pass, passing values to waiting greenlet workers and receiving modified values back.

Sources: [src/nnsight/intervention/envoy.py:88-96](), [src/nnsight/intervention/interleaver.py:25-31](), [src/nnsight/intervention/interleaver.py:119-133]()

---

## The Envoy Proxy System

Every `torch.nn.Module` in a wrapped model has a corresponding `Envoy` instance [src/nnsight/intervention/envoy.py:110-136](). These `Envoy` objects form a tree mirroring the `torch.nn.Module` hierarchy exactly, allowing users to navigate the model using standard attribute access and property hooks via `eproperty` [src/nnsight/intervention/envoy.py:68-68]().

Title: Envoy Tree Code Mapping
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NLModel["ModelModulePath"]
    NLActivation["ActivationProperty"]
  end

  subgraph "CodeEntitySpace"
    EnvoyClass["Envoy [src/nnsight/intervention/envoy.py:110-136]"]
    ModuleClass["torch.nn.Module"]
    EPropertyClass["eproperty [src/nnsight/intervention/envoy.py:68-68]"]
  end

  NLModel --> EnvoyClass
  NLActivation --> EPropertyClass
  EnvoyClass -->|"_module"| ModuleClass
  EnvoyClass -->|"exposes"| EPropertyClass
```

The `Envoy` constructor [src/nnsight/intervention/envoy.py:138-161]() wraps the underlying module and recursively builds child envoys. For details on envoy tree construction, name collisions, and custom extensions, see [The Envoy Proxy System](#3.3) and [Model Wrappers](#3.1).

Sources: [src/nnsight/intervention/envoy.py:68-161]()

---

## Tracing and Contexts

The tracing subsystem captures intervention code without running it immediately during the initial Python interpreter pass. It uses frame inspection and AST parsing of the `with`-block [src/nnsight/intervention/envoy.py:88-96]().

When entering a trace context, NNsight raises an `ExitTracingException` to bypass immediate execution of the block body in the main thread, routing the captured syntax tree to an execution backend.

For details on frame inspection, AST parsing, memoization, and session/trace/edit/scan contexts, see [Tracing and Contexts](#3.2).

Sources: [src/nnsight/intervention/envoy.py:88-96]()

---

## Interleaving, Mediators, and Greenlets

Interleaving is the mechanism synchronizing the model's forward pass with the user's intervention code using single-threaded cooperative coroutines (`greenlets`), rather than OS threads [src/nnsight/intervention/interleaver.py:10-37]().

Title: Greenlet Interleaving Protocol Mapping
```mermaid
sequenceDiagram
  participant Model as "ForwardPass [torch.nn.Module]"
  participant Interleaver as "Interleaver [src/nnsight/intervention/interleaver.py:25-31]"
  participant Mediator as "Mediator [src/nnsight/intervention/interleaver.py:119-133]"

  Model->>Interleaver: "handle(location, value)"
  Interleaver->>Mediator: "switch(value) [Event.VALUE]"
  Note over Mediator: "Worker executes intervention logic"
  Mediator->>Interleaver: "park(Event, location, value)"
  Interleaver->>Model: "returns modified tensor"
```

### Event Types and Protocol
The `Event` enum defines what a parked worker is requesting from the model execution [src/nnsight/intervention/interleaver.py:56-72]():
- `Event.VALUE`: Read an activation at a given location.
- `Event.SWAP`: Replace an activation with a new tensor.
- `Event.SKIP`: Bypass a module's computation entirely using a provided output.
- `Event.BARRIER`: Synchronize multiple workers without referencing a model location.

The `Pending` NamedTuple [src/nnsight/intervention/interleaver.py:74-99]() captures the state of a parked worker, including the `Event` type, the `provider` location, and the `iteration` (occurrence count) if applicable. If a worker requests a location the model has already passed, an `OutOfOrderError` [src/nnsight/intervention/interleaver.py:109-117]() is raised.

For details on occurrence counts, pending records, dangling mediators, and the controller forward, see [Interleaving, Mediators, and Greenlets](#3.5).

Sources: [src/nnsight/intervention/interleaver.py:10-133]()

---

## Deferred Execution Model

Deferred execution ensures that NNsight can capture, compile, and execute intervention logic across different backends, including local execution and remote NDIF workers.

1.  **Skip Execution**: The interpreter skips the `with`-block body during the initial pass via tracing exceptions.
2.  **Compilation**: Captured AST nodes are compiled into callable functions [src/nnsight/intervention/envoy.py:88-96]().
3.  **Backend Execution**: The compiled code runs via the backend protocol, utilizing merged namespaces and variable push/pull semantics.

For details on backends, namespace merging, and execution protocols, see [Deferred Execution Model](#3.4).

Sources: [src/nnsight/intervention/envoy.py:88-96]()

---

## Child Pages

For deeper technical dives into each core subsystem, refer to the following child pages:

| Page | Description |
| :--- | :--- |
| [Model Wrappers](#3.1) | The model wrapper hierarchy (`Envoy` -> `Loadable` -> `Meta` -> `HuggingFaceModel`/`TransformersModel`), plus `Remotable` and construction routing. |
| [Tracing and Contexts](#3.2) | How intervention code is captured via frame inspection, AST parsing, compilation, and tracing contexts. |
| [The Envoy Proxy System](#3.3) | Envoy tree construction, module mirroring, path resolution, and `eproperty` extension API. |
| [Deferred Execution Model](#3.4) | Compilation and execution after with-block exits via the Backend protocol and merged namespaces. |
| [Interleaving, Mediators, and Greenlets](#3.5) | Interleaver/Mediator architecture, greenlet workers, the Event protocol, and occurrence counting. |

Sources: [src/nnsight/intervention/envoy.py:1-43](), [src/nnsight/intervention/interleaver.py:1-37]()

---

# Page: Model Wrappers

# Model Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/backends.md](docs/developing/backends.md)
- [src/nnsight/intervention/envoy.py](src/nnsight/intervention/envoy.py)
- [src/nnsight/intervention/interleaver.py](src/nnsight/intervention/interleaver.py)
- [src/nnsight/modeling/base.py](src/nnsight/modeling/base.py)
- [src/nnsight/modeling/huggingface.py](src/nnsight/modeling/huggingface.py)
- [src/nnsight/modeling/language.py](src/nnsight/modeling/language.py)
- [src/nnsight/modeling/mixins/loadable.py](src/nnsight/modeling/mixins/loadable.py)
- [src/nnsight/modeling/mixins/meta.py](src/nnsight/modeling/mixins/meta.py)
- [src/nnsight/modeling/mixins/remotable.py](src/nnsight/modeling/mixins/remotable.py)
- [tests/test_construction_routing.py](tests/test_construction_routing.py)

</details>



## Purpose and Scope

This page covers the model wrapper class hierarchy in NNsight, which bridges arbitrary PyTorch modules and HuggingFace checkpoints into the `Envoy` proxy tree for tracing and intervention. It details the inheritance structure (`Envoy` -> `NNsight` -> `Loadable` -> `Meta` -> `Remotable` -> `HuggingFaceModel` / `TransformersModel`, plus deprecated aliases like `LanguageModel`), construction routing for handling raw modules versus repository IDs, lazy loading via meta devices, per-module-type envoy customization through the `envoys=` keyword argument, and remote execution identities.

Sources: [src/nnsight/modeling/base.py:6-32](), [src/nnsight/modeling/mixins/loadable.py:30-41](), [src/nnsight/modeling/mixins/meta.py:143-152](), [src/nnsight/modeling/huggingface.py:76-88](), [src/nnsight/modeling/language.py:20-46]()

---

## The Model Wrapper Hierarchy

NNsight structures model wrappers using a mixin-based class hierarchy. The root of all models is `Envoy` [src/nnsight/intervention/envoy.py](), specialized by `NNsight`, extended with instantiation logic via `Loadable`, weightless skeleton construction via `Meta`, remote identities via `Remotable`, and hub integration via `HuggingFaceModel`.

### Diagram: Model Wrapper Class Hierarchy (Code Entity Space)

```mermaid
graph BT
    Envoy["Envoy (src/nnsight/intervention/envoy.py)"]
    NNsightClass["NNsight (src/nnsight/modeling/base.py)"]
    LoadableClass["Loadable (src/nnsight/modeling/mixins/loadable.py)"]
    MetaClass["Meta (src/nnsight/modeling/mixins/meta.py)"]
    RemotableClass["Remotable (src/nnsight/modeling/mixins/remotable.py)"]
    HuggingFaceModelClass["HuggingFaceModel (src/nnsight/modeling/huggingface.py)"]
    TransformersModelClass["TransformersModel (src/nnsight/modeling/transformers.py)"]
    LanguageModelClass["LanguageModel (src/nnsight/modeling/language.py)"]

    NNsightClass --> Envoy
    LoadableClass --> NNsightClass
    MetaClass --> LoadableClass
    RemotableClass --> MetaClass
    HuggingFaceModelClass --> RemotableClass
    TransformersModelClass --> HuggingFaceModelClass
    LanguageModelClass --> TransformersModelClass
```

Sources: [src/nnsight/modeling/base.py:6-16](), [src/nnsight/modeling/mixins/loadable.py:30-41](), [src/nnsight/modeling/mixins/meta.py:143-152](), [src/nnsight/modeling/mixins/remotable.py:148-152](), [src/nnsight/modeling/huggingface.py:76-88](), [src/nnsight/modeling/language.py:20-29]()

---

## Construction Routing: Module vs. Repo ID (`Loadable`)

The `Loadable` mixin intercepts construction parameters to determine whether the user passed an instantiated `torch.nn.Module` or load instructions (such as a HuggingFace repository ID string) [src/nnsight/modeling/mixins/loadable.py:30-50](). 

`split_envoy_kwargs` inspects the signature of `Envoy.__init__` to separate arguments intended for tree configuration (`interleaver`, `rename`, etc.) from those intended for model loading (`_load` or subclass-specific parameters) [src/nnsight/modeling/mixins/loadable.py:10-28](). If an instance of `torch.nn.Module` is passed as the first positional argument, `_wrap` is invoked; otherwise, `_load` builds the module [src/nnsight/modeling/mixins/loadable.py:43-50]().

### Diagram: Construction Routing Flow (Natural to Code Space)

```mermaid
graph TD
    UserCall["UserCallsModelConstructor"] --> SplitKwargs["split_envoy_kwargs(kwargs)"]
    SplitKwargs --> CheckArg["Is args[0] a torch.nn.Module?"]
    CheckArg -- Yes --> WrapPath["Loadable._wrap(module)"]
    CheckArg -- No --> LoadPath["Loadable._load(*args, **load_kwargs)"]
    WrapPath --> InitEnvoy["Envoy.__init__(model, **envoy_kwargs)"]
    LoadPath --> InitEnvoy
```

Sources: [src/nnsight/modeling/mixins/loadable.py:10-66]()

---

## Lazy Loading and Meta Architecture (`Meta` & `MetaDevice`)

To avoid the memory and time overhead of loading heavy weights before planning a trace, `Meta` and `MetaDevice` allow models to be constructed lazily as weightless skeletons on the PyTorch meta device [src/nnsight/modeling/mixins/meta.py:1-26]().

- `MetaDevice`: A `TorchFunctionMode` subclass that forces tensor allocation and movement onto the `meta` device, providing a `real()` context manager to temporarily suspend forcing when genuine tensors are required [src/nnsight/modeling/mixins/meta.py:58-141]().
- `Meta`: Extends `Loadable` to build the meta skeleton via `_load_meta` during initialization and dispatches real weights on demand during the first non-scan trace interleave [src/nnsight/modeling/mixins/meta.py:143-156]().

Sources: [src/nnsight/modeling/mixins/meta.py:1-156]()

---

## Concrete Wrappers and Remote Identity (`Remotable`, `HuggingFaceModel`, `LanguageModel`)

The `HuggingFaceModel` wrapper inherits from `Remotable` and uses transformers auto-classes to build model skeletons from repository configurations [src/nnsight/modeling/huggingface.py:76-132](). It also handles tensor parallelism by integrating `TPFragments` into its interleaver to manage sharded activations [src/nnsight/modeling/huggingface.py:104-116]().

The `Remotable` mixin provides the infrastructure for a model to have a remote execution identity. This is crucial for running traces on remote backends like NDIF. It defines methods like `to_model_key()` and `from_model_key()` to serialize and deserialize a model's identity, allowing a remote server to reconstruct the correct model wrapper and checkpoint [src/nnsight/modeling/mixins/remotable.py:10-16](). The `remote=` argument in `trace` and `session` methods leverages this identity to route execution through appropriate remote or local-simulation backends [docs/developing/backends.md:40-65]().

Deprecated aliases such as `LanguageModel` inherit from `TransformersModel` and pin the task to `text-generation`, emitting an `NNsightDeprecationWarning` upon construction [src/nnsight/modeling/language.py:20-42]().

Sources: [src/nnsight/modeling/huggingface.py:76-132](), [src/nnsight/modeling/huggingface.py:104-116](), [src/nnsight/modeling/language.py:1-59](), [src/nnsight/modeling/mixins/remotable.py:10-16](), [docs/developing/backends.md:40-65]()

---

# Page: Tracing and Contexts

# Tracing and Contexts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/performance.md](docs/developing/performance.md)
- [docs/developing/tracing-pipeline.md](docs/developing/tracing-pipeline.md)
- [src/nnsight/intervention/__init__.py](src/nnsight/intervention/__init__.py)
- [src/nnsight/intervention/batching.py](src/nnsight/intervention/batching.py)
- [src/nnsight/intervention/tracer.py](src/nnsight/intervention/tracer.py)
- [src/nnsight/modeling/vllm/tracer.py](src/nnsight/modeling/vllm/tracer.py)
- [src/nnsight/tracing/__init__.py](src/nnsight/tracing/__init__.py)
- [src/nnsight/tracing/tracer.py](src/nnsight/tracing/tracer.py)
- [src/nnsight/tracing/util.py](src/nnsight/tracing/util.py)
- [tests/test_batching.py](tests/test_batching.py)

</details>



## Purpose and Scope

This page explains how NNsight captures code written inside a traced `with` block, compiles the block body, and runs it through a backend rather than executing it inline. It covers frame and source lookup, AST parsing, `BLOCKS` memoization, `ExitTracingException`, the `Scope` namespace, and the `InterleavingTracer` context used for model interventions. [docs/developing/tracing-pipeline.md:13-25](), [src/nnsight/tracing/tracer.py:1-24](), [src/nnsight/intervention/tracer.py:1-22]()

The available source excerpts describe the base tracing pipeline and intervention tracing. They do not provide implementation details for `session`, edit, or scan contexts, so those context types are not specified here. [src/nnsight/tracing/tracer.py:1-24](), [src/nnsight/intervention/tracer.py:1-22]()

Sources: [docs/developing/tracing-pipeline.md:13-25](), [src/nnsight/tracing/tracer.py:1-24](), [src/nnsight/intervention/tracer.py:1-22]()

---

## The Tracing Pipeline Architecture

When a user enters a trace context, the base `Tracer` captures the surrounding source and compiles the body of the matching `with` block. On entry, it arms a mechanism to prevent that body from running inline. On exit, it sends the compiled code to the backend for execution. [src/nnsight/tracing/tracer.py:1-24](), [docs/developing/tracing-pipeline.md:18-25]()

The base `Tracer` supplies the capture and compile plumbing; `InterleavingTracer` specializes execution to run the captured intervention code alongside the traced callable. [src/nnsight/intervention/tracer.py:18-22](), [src/nnsight/intervention/tracer.py:48-55]()

### Pipeline Flow

```mermaid
flowchart LR
    A["Tracer.__enter__"] --> B["capture"]
    B --> C["Tracer.source"]
    C --> D["Tracer.parse"]
    D --> E["Tracer.build"]
    E --> F["Tracer.compile"]
    F --> G["skip_context"]
    G --> H["ExitTracingException"]
    H --> I["Tracer.__exit__"]
    I --> J["backend execution"]
    J --> K["InterleavingTracer.execute"]
    K --> L["Envoy.interleave"]
```

Sources: [src/nnsight/tracing/tracer.py:13-24](), [src/nnsight/tracing/tracer.py:128-150](), [docs/developing/tracing-pipeline.md:18-25](), [src/nnsight/intervention/tracer.py:18-22](), [src/nnsight/intervention/tracer.py:48-55]()

---

## Capture, Parse, and BLOCKS Memoization

`Tracer.capture()` identifies the user frame, obtains source text, finds the `with` node corresponding to the entry line, and compiles the node’s body. Capture is idempotent, and its parse-and-compile result is memoized by source location. [docs/developing/tracing-pipeline.md:29-34](), [docs/developing/tracing-pipeline.md:51-68]()

The implementation uses a site key containing the frame’s filename, current line number, code name, and first line number. `BLOCKS` maps that key to an AST node and compiled code object. A site that is not a traced `with` block is cached as `(None, None)`; `capture()` raises `WithBlockNotFoundError` for that case. [docs/developing/tracing-pipeline.md:51-68]()

| Stage | Implementation role |
|---|---|
| Frame lookup | `capture()` reads the caller’s frame using `sys._getframe(2)`. [docs/developing/tracing-pipeline.md:74-80]() |
| Source retrieval | `Tracer.source(filename)` obtains source text; `SOURCES` caches the text by filename. [docs/developing/tracing-pipeline.md:82-99]() |
| AST lookup | `Tracer.parse(source, lineno)` locates the relevant `ast.With` or `ast.AsyncWith` node. [docs/developing/tracing-pipeline.md:105-116]() |
| AST construction | `build(node)` wraps the block body, rather than the `with` statement itself, in a module. [docs/developing/tracing-pipeline.md:118-124]() |
| Compilation | `compile(module, frame)` compiles the body under the original frame’s filename and code name. [docs/developing/tracing-pipeline.md:118-124]() |
| Site cache | `BLOCKS` stores the AST node and compiled code for a source location; `SOURCES` stores source text by filename. [docs/developing/tracing-pipeline.md:51-72]() |

The parser first attempts to isolate the block by indentation and bracket depth, then falls back to parsing the full source if the slice cannot be parsed. It adjusts line numbers after dedenting, so the parsed node can be matched back to the source location. [docs/developing/tracing-pipeline.md:105-116]()

The source cache is process-wide and is not revalidated against edits to a file during the process. Consequently, an already-seen file continues to use the cached source text. [docs/developing/tracing-pipeline.md:64-72]()

Sources: [docs/developing/tracing-pipeline.md:29-34](), [docs/developing/tracing-pipeline.md:51-72](), [docs/developing/tracing-pipeline.md:74-80](), [docs/developing/tracing-pipeline.md:82-99](), [docs/developing/tracing-pipeline.md:105-124]()

---

## Natural Language Space to Code Entity Space

This mapping connects the user-visible act of tracing a context block to the base tracer entities that capture and compile it. [src/nnsight/tracing/tracer.py:13-24](), [docs/developing/tracing-pipeline.md:51-68]()

```mermaid
flowchart LR
    subgraph "UserConcepts"
        A["with model.trace(...)"]
        B["Capture block source"]
        C["Skip inline body"]
        D["Run intervention code"]
    end

    subgraph "CodeEntities"
        E["Tracer.__enter__"]
        F["Tracer.capture"]
        G["Tracer.parse"]
        H["BLOCKS"]
        I["skip_context"]
        J["ExitTracingException"]
        K["Tracer.__exit__"]
        L["Tracer.execute"]
    end

    A --> E
    E --> F
    F --> G
    G --> H
    E --> I
    I --> J
    J --> K
    K --> L
```

Sources: [src/nnsight/tracing/tracer.py:13-24](), [src/nnsight/tracing/tracer.py:50-65](), [src/nnsight/tracing/tracer.py:128-150](), [docs/developing/tracing-pipeline.md:51-68]()

---

## Interleaving Tracers and Context API

`InterleavingTracer` inherits from the base `Tracer` and is the context manager returned by `Envoy.trace`. It remembers the callable and its arguments, then, when the context exits, runs the captured body interleaved with that callable. [src/nnsight/intervention/tracer.py:1-7](), [src/nnsight/intervention/tracer.py:48-55]()

Within the captured block, the user can access model activations through `Envoy` properties and use tracer members such as `result` and `stop`. [src/nnsight/intervention/tracer.py:56-69]()

| Feature | Role |
|---|---|
| `tracer.result` | Provides the traced callable’s return value, such as the model output. [src/nnsight/intervention/tracer.py:127-137]() |
| `tracer.stop()` | Raises `EarlyStopException` to halt the model run at that point. [src/nnsight/intervention/tracer.py:115-125]() |
| `tracer.iter` | Provides iteration selection for repeated occurrences of a location, such as generation steps. [src/nnsight/intervention/tracer.py:139-155]() |
| `tracer.barrier(n)` | Provides a barrier for trace blocks to meet; the excerpt describes the API and its purpose. [src/nnsight/intervention/tracer.py:157-162]() |
| `tracer.invoke(...)` | Adds invoke inputs to the trace’s `Batcher`, allowing a trace to collect inputs for a combined forward. [src/nnsight/intervention/tracer.py:88-91](), [src/nnsight/intervention/batching.py:82-93]() |

`InterleavingTracer.__exit__` delegates to the base context exit and then clears its references to the envoy, callable, arguments, keyword arguments, and batcher. [src/nnsight/intervention/tracer.py:93-113]()

Sources: [src/nnsight/intervention/tracer.py:48-69](), [src/nnsight/intervention/tracer.py:88-113](), [src/nnsight/intervention/tracer.py:115-162](), [src/nnsight/intervention/batching.py:82-93]()

---

## Batching and `tracer.invoke()`

A `Batcher` collects inputs for invokes in one trace. Each input-bearing invoke is assigned a `batch_group`, a row range in the combined batch. When an intervention reads an activation, `narrow()` can select that invoke’s rows; when an intervention edits an activation, `widen()` can splice the edited rows back into the full batch. [src/nnsight/intervention/batching.py:1-21](), [src/nnsight/intervention/batching.py:82-93]()

`narrow()` leaves values unchanged when batching is inactive or the invoke has no group. Otherwise it applies the tensor narrowing operation through nested values; the base tensor implementation narrows along dimension 0 when the tensor’s leading dimension matches the combined batch size. [src/nnsight/intervention/batching.py:108-136]()

| Batching entity | Role |
|---|---|
| `Batcher.add` | Records an invoke input and assigns its `batch_group`. [src/nnsight/intervention/batching.py:82-93]() |
| `Batcher.assemble` | Passes collected invokes to the model’s batching function to prepare the combined call input. [src/nnsight/intervention/batching.py:82-93]() |
| `Batcher.narrow` | Selects the rows associated with an invoke when batching is active. [src/nnsight/intervention/batching.py:108-117]() |
| `Batcher.widen` | Splices an invoke’s edited rows into the full batched value. [src/nnsight/intervention/batching.py:138-142]() |
| `_batcher_class` | Allows models with non-standard batch layouts to select a specialized batcher. [src/nnsight/intervention/batching.py:82-93]() |

The tests demonstrate separate `tracer.invoke(...)` blocks inside one trace and check that edits in one invoke do not affect another invoke’s rows. [tests/test_batching.py:93-115]()

### Invoke Batching Flow

```mermaid
flowchart TD
    subgraph "UserCode"
        A["with model.trace() as tracer"]
        B["with tracer.invoke(input1)"]
        C["with tracer.invoke(input2)"]
    end

    subgraph "BatchingEntities"
        D["InterleavingTracer.batcher"]
        E["Batcher.add"]
        F["Batcher.assemble"]
        G["model._batch"]
        H["Batcher.narrow"]
        I["Batcher.widen"]
    end

    A --> B
    A --> C
    B --> E
    C --> E
    E --> D
    D --> F
    F --> G
    G --> H
    H --> I
```

Sources: [src/nnsight/intervention/tracer.py:88-91](), [src/nnsight/intervention/batching.py:82-93](), [src/nnsight/intervention/batching.py:108-142](), [tests/test_batching.py:93-115]()

---

## `VLLMTracer` and Remote Execution Contexts

`VLLMTracer` extends `InterleavingTracer` and separates worker preparation from model execution. Its `prepare()` method builds the workers and combined call input without running the model, which supports an asynchronous path that submits work to the vLLM engine. [src/nnsight/modeling/vllm/tracer.py:1-10](), [src/nnsight/modeling/vllm/tracer.py:42-60]()

For the synchronous path, `execute()` calls `prepare()` and then `envoy.interleave()`. The implementation pushes mediator writes back to the caller’s frame in a `finally` block and cancels the interleaver during cleanup. [src/nnsight/modeling/vllm/tracer.py:95-114]()

`VLLMTracer.barrier()` is disabled: each invoke is a separate request, so the blocks cannot rely on sharing a single forward to release a barrier. [src/nnsight/modeling/vllm/tracer.py:24-39](), [src/nnsight/modeling/vllm/tracer.py:42-47]()

Sources: [src/nnsight/modeling/vllm/tracer.py:1-10](), [src/nnsight/modeling/vllm/tracer.py:24-60](), [src/nnsight/modeling/vllm/tracer.py:95-114]()

---

## Bridge Diagram: VLLM Tracing and Execution

```mermaid
flowchart LR
    subgraph "UserConcepts"
        A["Prepare workers before async request"]
        B["Run synchronous trace"]
        C["Do not synchronize separate requests"]
    end

    subgraph "CodeEntities"
        D["VLLMTracer.prepare"]
        E["VLLMTracer.execute"]
        F["Envoy.interleave"]
        G["VLLMTracer.barrier"]
        H["no_barrier"]
    end

    A --> D
    D --> E
    B --> E
    E --> F
    C --> G
    G --> H
```

Sources: [src/nnsight/modeling/vllm/tracer.py:24-60](), [src/nnsight/modeling/vllm/tracer.py:95-100]()

---

## `Scope` and Variable Management

A captured body runs later than the source line where it was written, so its namespace must preserve the names needed by the block. `Scope` is a dictionary subclass initialized with a snapshot of the frame’s locals, a shared store, and the frame’s globals. [src/nnsight/tracing/util.py:41-76]()

When a name is absent from the snapshot, `Scope.__missing__` looks first in the shared store and then in globals. Assignments through `Scope.__setitem__` update the scope and shared store and record the name in `written`. [src/nnsight/tracing/util.py:80-93]()

This arrangement supports reading values from sibling blocks and tracking assignments made by the captured block. `push()` is the frame-writeback helper used to copy executed-block results into the frame where the `with` statement appeared. [src/nnsight/tracing/util.py:14-19](), [src/nnsight/tracing/util.py:65-70]()

| `Scope` field or method | Purpose |
|---|---|
| `own` / initial dictionary contents | Snapshot of the frame’s locals at capture time. [src/nnsight/tracing/util.py:48-51](), [src/nnsight/tracing/util.py:73-76]() |
| `shared` | Store shared by blocks written in the same frame. [src/nnsight/tracing/util.py:52-57](), [src/nnsight/tracing/util.py:73-76]() |
| `glbls` | Globals used as the final lookup fallback. [src/nnsight/tracing/util.py:58-63](), [src/nnsight/tracing/util.py:80-84]() |
| `written` | Names assigned through the scope and eligible for writeback. [src/nnsight/tracing/util.py:77-93]() |
| `push()` | Copies executed-block results back into the original frame. [src/nnsight/tracing/util.py:14-19]() |

Sources: [src/nnsight/tracing/util.py:14-19](), [src/nnsight/tracing/util.py:41-93]()

---

# Page: The Envoy Proxy System

# The Envoy Proxy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/envoy.md](docs/concepts/envoy.md)
- [docs/usage/rename-modules.md](docs/usage/rename-modules.md)
- [src/nnsight/intervention/aliasing.py](src/nnsight/intervention/aliasing.py)
- [src/nnsight/intervention/envoy.py](src/nnsight/intervention/envoy.py)
- [src/nnsight/intervention/eproperty.py](src/nnsight/intervention/eproperty.py)
- [src/nnsight/intervention/interleaver.py](src/nnsight/intervention/interleaver.py)
- [src/nnsight/intervention/util.py](src/nnsight/intervention/util.py)
- [src/nnsight/modeling/base.py](src/nnsight/modeling/base.py)
- [src/nnsight/modeling/language.py](src/nnsight/modeling/language.py)
- [src/nnsight/modeling/mixins/loadable.py](src/nnsight/modeling/mixins/loadable.py)
- [src/nnsight/modeling/mixins/meta.py](src/nnsight/modeling/mixins/meta.py)
- [src/nnsight/modeling/peft.py](src/nnsight/modeling/peft.py)
- [tests/test_envoy.py](tests/test_envoy.py)

</details>



## Purpose and Scope
The Envoy proxy system serves as NNsight's primary window into a running PyTorch model. It implements a parallel mirror hierarchy of a model's submodule tree using `Envoy` instances [src/nnsight/intervention/envoy.py:110-141](), allowing users to interact with intermediate model states using natural Python syntax within tracing blocks [src/nnsight/intervention/envoy.py:1-43](). This section details Envoy tree construction, module mirroring, attribute path resolution, module renaming (`rename`), name collision prevention, and the `eproperty` descriptor extension API [src/nnsight/intervention/eproperty.py:1-106]().

Sources: [src/nnsight/intervention/envoy.py:1-141](), [src/nnsight/intervention/eproperty.py:1-106]()

---

## Envoy Tree Construction and Module Mirroring
An `Envoy` wraps a `torch.nn.Module` [src/nnsight/intervention/envoy.py:134-142]() and recursively mirrors its submodule tree so that every submodule is reachable by its dotted attribute path (e.g., `model.transformer.h[0].mlp`) [src/nnsight/intervention/envoy.py:108-140](). When an `Envoy` is instantiated, it registers itself in the shared `Interleaver`'s envoy mapping [src/nnsight/intervention/envoy.py:144-146]() and instruments the underlying module [src/nnsight/intervention/envoy.py:150]() via `Interleaver.instrument` [src/nnsight/intervention/envoy.py:158-161]().

Child envoys are constructed by inspecting the underlying module's named children and submodules [src/nnsight/intervention/envoy.py:134-210](). Users can retrieve submodules or navigate the hierarchy using attribute access or the `get()` method [src/nnsight/intervention/envoy.py:211-250](). The `envoys=` constructor argument allows specifying custom Envoy subclasses per module type or path suffix [src/nnsight/intervention/envoy.py:139-162]().

**Diagram: Envoy Tree Mirroring PyTorch Module Hierarchy (Natural Language Space to Code Entity Space)**
```mermaid
graph TB
    subgraph "PyTorch_Module_Space"
        PM["torch.nn.Module:Model"]
        PM_EMB["torch.nn.Module:embed"]
        PM_LAY["torch.nn.ModuleList:layers"]
        PM_BLK["torch.nn.Module:Block"]
        
        PM --> PM_EMB
        PM --> PM_LAY
        PM_LAY --> PM_BLK
    end
    
    subgraph "Code_Entity_Space:Envoy_Tree"
        ENV["Envoy:path='model'"]
        ENV_EMB["Envoy:path='model.embed'"]
        ENV_LAY["Envoy:path='model.layers'"]
        ENV_BLK["Envoy:path='model.layers.0'"]
        
        ENV --> ENV_EMB
        ENV --> ENV_LAY
        ENV_LAY --> ENV_BLK
    end
    
    ENV -. "self._module" .-> PM
    ENV_EMB -. "self._module" .-> PM_EMB
    ENV_LAY -. "self._module" .-> PM_LAY
    ENV_BLK -. "self._module" .-> PM_BLK
```
Sources: [src/nnsight/intervention/envoy.py:108-250]()

---

## Module Aliasing, Rename Handling, and Name Collisions
To support cross-architecture portability, NNsight accepts a `rename` dictionary during construction [src/nnsight/intervention/envoy.py:139-159](), [docs/usage/rename-modules.md:11-40](). The `rename` mapping associates source module paths or child names with alternative attribute aliases [docs/usage/rename-modules.md:49-64]().

During tree initialization, `aliasing.bind` executes binding rules that verify name collisions against existing attributes, sibling modules, and reserved `Envoy` attributes to prevent shadowing [src/nnsight/intervention/aliasing.py:20-136](). If an alias conflicts with an existing attribute or wrapped module attribute, a `ValueError` is raised [src/nnsight/intervention/aliasing.py:125-132]().

**Diagram: Rename Aliasing and Path Resolution (Natural Language Space to Code Entity Space)**
```mermaid
graph TD
    subgraph "Code_Entity_Space:Envoy_Aliases"
        ROOT["Envoy:model"]
        LAYERS["Envoy:model.layers"]
        TRANS["Envoy:model.transformer.h"]
        
        ROOT -->|"rename={'transformer.h': 'layers'}"| LAYERS
        ROOT -->|"original path"| TRANS
    end
    
    LAYERS -. "aliasing.bind: points to same underlying Envoy" .-> TRANS
```
Sources: [src/nnsight/intervention/envoy.py:139-159](), [src/nnsight/intervention/aliasing.py:20-136](), [docs/usage/rename-modules.md:11-64]()

---

## Standard Served Properties: `.output`, `.input`, and `.inputs`
Every `Envoy` instance exposes standard served activations via `eproperty` descriptors [docs/concepts/envoy.md:11-23]():
- **`.output`**: Exposes the module's forward-pass return value [docs/concepts/envoy.md:17]().
- **`.input`**: Exposes the first positional argument or keyword argument extracted via `first_input` [docs/concepts/envoy.md:18](), [src/nnsight/intervention/util.py:20-29]().
- **`.inputs`**: Exposes the full `(args, kwargs)` tuple [docs/concepts/envoy.md:19]().

Assignment to `.input` automatically repacks the modified value back into the full `(args, kwargs)` structure using `replace_first_input` [src/nnsight/intervention/util.py:31-37]().

Sources: [src/nnsight/intervention/envoy.py:170-210](), [src/nnsight/intervention/util.py:20-37](), [docs/concepts/envoy.md:11-23]()

---

## Path Resolution, `get()`, and Interleaving Integration
Path resolution links an attribute access or `get()` call on an `Envoy` to a specific string location in the `Interleaver` (e.g., `model.transformer.h.0.output`) [src/nnsight/intervention/eproperty.py:146-148](). When an `eproperty` is accessed, it combines the host envoy's `path` attribute with its own `key` [src/nnsight/intervention/eproperty.py:146-148](). 

The generated location string is passed to `Mediator.value()` or `Mediator.swap()`, which parks the tracer worker greenlet until the model's forward pass controller hits that exact location [src/nnsight/intervention/interleaver.py:118-150](). Accessing these properties outside of an active tracing context raises a `ValueError` [tests/test_envoy.py:51-60]().

Sources: [src/nnsight/intervention/eproperty.py:146-178](), [src/nnsight/intervention/interleaver.py:118-150](), [tests/test_envoy.py:51-60]()

---

## The `eproperty` Extension API
The `eproperty` class [src/nnsight/intervention/eproperty.py:147-152]() is a specialized Python `property` descriptor that acts as the public extension API for defining hookable values on `IEnvoy` instances [src/nnsight/intervention/eproperty.py:120-145](). 

An `eproperty` defines three core callbacks for interception:
1. **Preprocess**: Transforms the raw value served by the interleaver into the user-facing representation [src/nnsight/intervention/eproperty.py:9-10]().
2. **Postprocess**: Processes user-assigned values before they are handed to `Mediator.swap` [src/nnsight/intervention/eproperty.py:12-13]().
3. **Transform**: Maps views or slices back to the model's native tensor layout during in-place updates [src/nnsight/intervention/eproperty.py:14-36]().

**Diagram: eproperty Lifecycle and Data Flow**
```mermaid
sequenceDiagram
    participant User
    participant eproperty as "eproperty descriptor"
    participant Mediator as "Mediator / Interleaver"
    participant Model as "PyTorch Module"
    
    User->>eproperty: "Access .output / .input"
    eproperty->>Mediator: "Mediator.value(location)"
    Model->>Mediator: "Forward pass yields value"
    Mediator-->>eproperty: "Raw tensor / tuple"
    eproperty->>eproperty: "preprocess(value)"
    eproperty-->>User: "Processed activation"
    
    User->>eproperty: "Assignment / in-place edit"
    eproperty->>eproperty: "postprocess() or transform()"
    eproperty->>Mediator: "Mediator.swap(location, new_value)"
    Mediator->>Model: "Resumes execution with swapped value"
```
Sources: [src/nnsight/intervention/eproperty.py:66-178](), [src/nnsight/intervention/interleaver.py:118-200]()

---

# Page: Deferred Execution Model

# Deferred Execution Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/batching-and-invokers.md](docs/concepts/batching-and-invokers.md)
- [docs/concepts/deferred-execution.md](docs/concepts/deferred-execution.md)
- [docs/concepts/threading-and-mediators.md](docs/concepts/threading-and-mediators.md)
- [src/nnsight/_c/__init__.py](src/nnsight/_c/__init__.py)
- [src/nnsight/_c/backtrace.py](src/nnsight/_c/backtrace.py)
- [src/nnsight/intervention/backends/display.py](src/nnsight/intervention/backends/display.py)
- [src/nnsight/intervention/backends/local.py](src/nnsight/intervention/backends/local.py)
- [src/nnsight/intervention/barrier.py](src/nnsight/intervention/barrier.py)
- [src/nnsight/tracing/backend.py](src/nnsight/tracing/backend.py)

</details>



## Purpose and Scope

The **Deferred Execution Model** is the core mechanism that allows `nnsight` to capture user intervention code and execute it synchronously with a neural network's forward pass. Because activations (like `model.layer.output`) do not exist until the model is actually running, code inside a `with model.trace(...)` block cannot execute immediately. Instead, `nnsight` captures the source code, parses it via AST, compiles it into a standalone function, and runs it coordinated by an interleaver/mediator greenlet protocol [docs/concepts/deferred-execution.md:3-3]().

This page details the full lifecycle of an intervention: **Capture**, **Parse**, **Compile**, **Execute**, the **Backend** protocol, memoization via `BLOCKS`, merged namespaces, and synchronization barriers.

Sources: [docs/concepts/deferred-execution.md](), [src/nnsight/tracing/tracer.py]()

---

## Overview

When a user enters a tracing context, `nnsight` prevents the code inside the block from running inline, captures the block, and processes it to run later.

| Phase | Responsibility | Key Entities |
| :--- | :--- | :--- |
| **Capture & Memoization** | Extract raw source code from the calling frame and check process-wide caches. | `Tracer.capture`, `src/nnsight/tracing/globals.py` (`BLOCKS`, `SOURCES`) |
| **Parse** | Use AST to isolate the specific code within the `with` block. | `ast.parse`, `ast.With` |
| **Compile** | Transform the code into a callable function with context arguments. | `Backend`, `compile()`, `exec()` |
| **Execute** | Run the function in a greenlet worker coordinated by an Interleaver. | `Interleaver`, `Mediator`, `ExecutionBackend`, `Barrier` |

Sources: [src/nnsight/tracing/globals.py](), [src/nnsight/tracing/backend.py](), [src/nnsight/intervention/backends/execution.py]()

---

## Phase 1: Capture and Process-Wide Memoization

The Capture phase extracts the source code from the `with` block using frame inspection and line caching, relying on module-level caches to avoid redundant work across repeated trace sites [src/nnsight/tracing/globals.py:1-13]().

### Frame Inspection and `BLOCKS` Memoization
When a `Tracer` context is entered, it inspects the calling frame to identify the source file, line number, and function name. 
- **`SOURCES`**: A process-wide dictionary tracking raw source text keyed by filename [src/nnsight/tracing/globals.py:22-22]().
- **`BLOCKS`**: A memoized cache keyed by `(filename, lineno, co_name, co_firstlineno)` storing tuples of `(ast.AST, CodeType)` or `(None, None)` for non-block sites [src/nnsight/tracing/globals.py:31-31](). This ensures that a `with model.trace(...)` statement inside a loop is read, parsed, and compiled exactly once [src/nnsight/tracing/globals.py:4-7]().

Sources: [src/nnsight/tracing/globals.py](), [src/nnsight/tracing/tracer.py]()

---

## Phase 2: Parse and AST Compilation

The Parse phase identifies the exact boundaries of the `with` block within the captured source text.

### AST Isolation
`nnsight` parses the captured file content via the `ast` module. The target `ast.With` node is extracted, and its body statements are isolated. Indentation is normalized based on the starting line's offset to ensure valid Python syntax.

### Compilation
The isolated AST nodes are compiled into a code object (`CodeType`) using Python's built-in `compile()` function, ready for execution against a merged namespace.

Sources: [src/nnsight/tracing/tracer.py]()

---

## Phase 3: The Backend Protocol and ExecutionBackend

The `Backend` base class and its concrete subclass `ExecutionBackend` define the strategy pattern for executing captured trace code.

### The Backend Protocol
Backends decouple trace specification from execution infrastructure. The `Backend` class defines the interface for running a `Tracer`'s captured block [src/nnsight/tracing/backend.py:18-26](). Subclasses override its `__call__` method to implement different execution strategies. For instance, the base `Backend` runs the block in the caller's process [src/nnsight/tracing/backend.py:28](). By swapping backends (e.g., `ExecutionBackend`, `RemoteBackend`, or `LocalSimulationBackend`), identical trace objects can be executed locally, submitted to NDIF, or validated via local simulation.

The `LocalSimulationBackend` is particularly useful for validating remote execution readiness. It serializes the trace locally, then deserializes it with local (non-installed) modules hidden, mimicking a server environment where the user's source files might not exist. This allows for early detection of `ModuleNotFoundError` if the block references local functions or classes not shipped by value [src/nnsight/intervention/backends/local.py:3-11]().

### Namespace Merging
Before invoking the compiled code object, `ExecutionBackend` creates a merged execution namespace combining the caller's local variables and global frame state (`pull_variables`). This allows intervention blocks to reference external variables naturally while keeping local mutations encapsulated.

Sources: [src/nnsight/tracing/backend.py](), [src/nnsight/intervention/backends/execution.py](), [src/nnsight/intervention/backends/local.py]()

---

## Phase 4: Execution, Greenlets, and Barriers

Execution runs the compiled intervention code concurrently and in lockstep with the PyTorch model forward pass using a greenlet-based worker protocol [docs/concepts/threading-and-mediators.md:11-22]().

### Greenlet Workers and Mediators
Each block of intervention code runs inside its own `Mediator` greenlet [docs/concepts/threading-and-mediators.md:13-14](). 
- The worker executes until it accesses an `Envoy` property (like `.output`), at which point it **parks** (suspends execution) and switches back to the model controller.
- The model controller resumes the worker once the target module is reached, supplying the requested value via the event protocol (`VALUE`, `SWAP`, `SKIP`, `BARRIER`) [docs/concepts/threading-and-mediators.md:46-54]().

A critical aspect of greenlet execution is handling C++ exceptions from libraries like PyTorch. When a `c10` error is raised within a greenlet, the default glibc `backtrace()` can cause a segfault due to greenlet's stack switching mechanism. `nnsight` addresses this by neutralizing glibc `backtrace()` in-process, ensuring that C++ errors propagate as normal Python exceptions instead of crashing the process [src/nnsight/_c/backtrace.py:1-29](). This is controlled by `CONFIG.APP.DISABLE_CPP_BACKTRACE` and is only patched on x86-64 Linux where the crash occurs [src/nnsight/_c/backtrace.py:24-26]().

### Synchronization via `Barrier`
When multiple invoke blocks run in a batched trace, they execute in the order the model reaches their requested locations rather than their written sequence [src/nnsight/intervention/barrier.py:3-6](). To synchronize blocks that exchange values, `Barrier` acts as a meeting point [src/nnsight/intervention/barrier.py:8-13]().
- Calling `barrier()` parks the calling `Mediator` until all `n` expected blocks arrive [src/nnsight/intervention/barrier.py:53-56]().
- The last block to arrive releases the waiting greenlets, ensuring all writes above the barrier complete before any reads below it execute [src/nnsight/intervention/barrier.py:11-13]().

Sources: [src/nnsight/intervention/barrier.py](), [docs/concepts/threading-and-mediators.md](), [src/nnsight/intervention/interleaver.py](), [src/nnsight/_c/backtrace.py]()

---

## Diagrams

### Diagram: Capture and Memoization Flow
This diagram maps natural language tracing statements to the code entities responsible for capture, AST parsing, and process-wide block memoization.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCode[""with model.trace(x): ...""]
    end

    subgraph "Code Entity Space"
        Tracer["Tracer [src/nnsight/tracing/tracer.py]"]
        Capture["Tracer.capture()"]
        Globals["src/nnsight/tracing/globals.py"]
        BlocksCache["BLOCKS dict"]
        AstParse["ast.parse()"]
    end

    UserCode --> Tracer
    Tracer --> Capture
    Capture --> Globals
    Globals --> BlocksCache
    BlocksCache -->|Cache Miss| AstParse
```
Sources: [src/nnsight/tracing/tracer.py](), [src/nnsight/tracing/globals.py]()

### Diagram: Backend Execution and Synchronization Pipeline
This diagram associates execution backends, compiled functions, and greenlet synchronization constructs with their corresponding code entities.

```mermaid
graph LR
    subgraph "Code Entity Space"
        ExecBackend["ExecutionBackend [src/nnsight/intervention/backends/execution.py]"]
        LocalSimBackend["LocalSimulationBackend [src/nnsight/intervention/backends/local.py]"]
        BaseBackend["Backend [src/nnsight/tracing/backend.py]"]
        Mediator["Mediator [src/nnsight/intervention/interleaver.py]"]
        Barrier["Barrier [src/nnsight/intervention/barrier.py]"]
        Interleaver["Interleaver [src/nnsight/intervention/interleaver.py]"]
        BacktraceGuard["install_backtrace_guard() [src/nnsight/_c/backtrace.py]"]
    end

    ExecBackend -->|invokes| BaseBackend
    LocalSimBackend -->|invokes| BaseBackend
    BaseBackend -->|executes| Mediator
    Mediator -->|parks/switches| Interleaver
    Mediator -->|waits at| Barrier
    Mediator -->|protected by| BacktraceGuard
```
Sources: [src/nnsight/tracing/backend.py](), [src/nnsight/intervention/backends/execution.py](), [src/nnsight/intervention/backends/local.py](), [src/nnsight/intervention/interleaver.py](), [src/nnsight/intervention/barrier.py](), [src/nnsight/_c/backtrace.py]()

---

# Page: Interleaving, Mediators, and Greenlets

# Interleaving, Mediators, and Greenlets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/interleaver-and-controller.md](docs/concepts/interleaver-and-controller.md)
- [docs/concepts/source-tracing.md](docs/concepts/source-tracing.md)
- [docs/developing/controller.md](docs/developing/controller.md)
- [docs/developing/interleaver-internals.md](docs/developing/interleaver-internals.md)
- [docs/developing/source-internals.md](docs/developing/source-internals.md)
- [src/nnsight/intervention/envoy.py](src/nnsight/intervention/envoy.py)
- [src/nnsight/intervention/interleaver.py](src/nnsight/intervention/interleaver.py)
- [src/nnsight/intervention/iterator.py](src/nnsight/intervention/iterator.py)
- [src/nnsight/modeling/base.py](src/nnsight/modeling/base.py)
- [src/nnsight/modeling/language.py](src/nnsight/modeling/language.py)
- [src/nnsight/modeling/mixins/loadable.py](src/nnsight/modeling/mixins/loadable.py)
- [src/nnsight/modeling/mixins/meta.py](src/nnsight/modeling/mixins/meta.py)
- [tests/test_interleaving.py](tests/test_interleaving.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



The interleaving architecture coordinates a model's forward pass on the main execution thread with user intervention code running in cooperative, single-threaded coroutines via `greenlet` [src/nnsight/intervention/interleaver.py:10-37](). Rather than using OS threads or locks, NNsight executes model modules and user intervention blocks in strict turn-taking lockstep: an intervention pauses (parks) when it requests an activation the model has not yet produced, the model forward runs until it reaches that location, hands over the value, and resumes the intervention [src/nnsight/intervention/interleaver.py:1-37]().

---

## 1. Architecture Overview: Natural Language to Code Entity Mapping

The interleaving subsystem bridges user-defined intervention code with PyTorch's execution engine. The following diagram bridges natural language concepts to the concrete classes and methods implementing them across the codebase.

Title: "Architecture Bridge: Concepts to Code Entities"
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        W["Worker / Coroutine"]
        M["Intervention Block Manager"]
        C["Module Forward Gate"]
        E["Requested Location"]
    end

    subgraph CodeSpace["Code Entity Space"]
        GS["greenlet.greenlet<br/>[src/nnsight/intervention/interleaver.py:46]()"]
        Med["Mediator<br/>[src/nnsight/intervention/interleaver.py:119-133]()"]
        IL["Interleaver<br/>[src/nnsight/intervention/interleaver.py:134-140]()"]
        Ctrl["Controller<br/>[src/nnsight/intervention/envoy.py:158-160]()"]
        Pend["Pending<br/>[src/nnsight/intervention/interleaver.py:74-97]()"]
    end

    W --> GS
    W --> Med
    M --> IL
    C --> Ctrl
    E --> Pend
```

Sources: `[src/nnsight/intervention/interleaver.py:46-140]()`, `[src/nnsight/intervention/envoy.py:158-160]()`

---

## 2. The Greenlet Worker Model: Mediator and Interleaver

The system revolves around two primary classes defined in `src/nnsight/intervention/interleaver.py`:

- [`Interleaver`][nnsight.intervention.interleaver.Interleaver]: One per envoy tree; owns the active worker list, per-location index state, visit counts, and handles model-side controller handoffs [src/nnsight/intervention/envoy.py:158-160]().
- [`Mediator`][nnsight.intervention.interleaver.Mediator]: One per captured block (such as a `with tracer.invoke(...)` body or registered edit); wraps the block in a child greenlet worker and manages park/switch communication [src/nnsight/intervention/interleaver.py:119-133]().

Because the worker and model execute cooperatively on a single thread, there are no queue synchronization overheads or thread locks. Each [`Mediator`][nnsight.intervention.interleaver.Mediator] tracks its current parked state using a [`Pending`][nnsight.intervention.interleaver.Pending] named tuple [src/nnsight/intervention/interleaver.py:74-97]().

Title: "Interleaving Park and Switch Control Flow"
```mermaid
graph TD
    subgraph ModelSide["Model Side (Parent Greenlet)"]
        MF["model.forward(...)<br/>(via Controller)"]
        IC["Interleaver.handle(provider, value)<br/>[src/nnsight/intervention/interleaver.py:134-140]()"]
        MH["Mediator.handle()<br/>[src/nnsight/intervention/interleaver.py:119-133]()"]
    end

    subgraph WorkerSide["Worker Greenlet (Mediator)"]
        WB["exec(block)<br/>[src/nnsight/intervention/interleaver.py:119-133]()"]
        EV["Mediator.value() / swap()<br/>[src/nnsight/intervention/interleaver.py:67-70]()"]
        PS["Pending State<br/>[src/nnsight/intervention/interleaver.py:74-97]()"]
    end

    MF --> IC
    IC --> MH
    MH -->|"Match Found"| PS
    PS -->|"switch(value)"| WB
    WB --> EV
    EV -->|"switch(Pending)"| MH
```

Sources: `[src/nnsight/intervention/interleaver.py:1-140]()`, `[src/nnsight/intervention/envoy.py:158-160]()`

---

## 3. The Event Protocol and Pending Records

When a worker intervention requires interaction with the model or other workers, it parks by yielding a [`Pending`][nnsight.intervention.interleaver.Pending] record containing an [`Event`][nnsight.intervention.interleaver.Event] type, a provider string, an occurrence iteration, and an optional payload value [src/nnsight/intervention/interleaver.py:55-97]().

| Event Type | Raising Method / Property | Served By | Description |
| :--- | :--- | :--- | :--- |
| `VALUE` | `Mediator.value(loc)` | Model controller | Read a live tensor value from a module or operation [src/nnsight/intervention/interleaver.py:68]() |
| `SWAP` | `Mediator.swap(loc, v)` | Model controller | Replace a live tensor value in place with a custom tensor [src/nnsight/intervention/interleaver.py:69]() |
| `SKIP` | `Mediator.skip(loc, v)` | Model controller | Bypass module forward execution entirely and inject replacement [src/nnsight/intervention/interleaver.py:70]() |
| `BARRIER` | `Mediator.barrier()` | Another worker (`Barrier`) | Synchronize multiple concurrent invoke blocks [src/nnsight/intervention/interleaver.py:71]() |

Title: "Event Protocol and Code Entity Mapping"
```mermaid
graph LR
    subgraph UserCode["User Intervention Space"]
        V["envoy.output"] -->|"Mediator.value()<br/>[src/nnsight/intervention/interleaver.py:119-133]()"| E1["Event.VALUE<br/>[src/nnsight/intervention/interleaver.py:68]()"]
        S["envoy.output = x"] -->|"Mediator.swap()<br/>[src/nnsight/intervention/interleaver.py:119-133]()"| E2["Event.SWAP<br/>[src/nnsight/intervention/interleaver.py:69]()"]
        SK["envoy.skip()"] -->|"Mediator.skip()<br/>[src/nnsight/intervention/interleaver.py:119-133]()"| E3["Event.SKIP<br/>[src/nnsight/intervention/interleaver.py:70]()"]
        B["tracer.barrier()"] -->|"Mediator.barrier()<br/>[src/nnsight/intervention/interleaver.py:119-133]()"| E4["Event.BARRIER<br/>[src/nnsight/intervention/interleaver.py:71]()"]
    end

    subgraph Runtime["Interleaver Runtime Space"]
        E1 --> IL["Interleaver.handle()<br/>[src/nnsight/intervention/interleaver.py:134-140]()"]
        E2 --> IL
        E3 --> IL
        E4 --> BR["Barrier._waiting<br/>[src/nnsight/intervention/barrier.py:49]()"]
    end
```

Sources: `[src/nnsight/intervention/interleaver.py:55-97]()`, `[src/nnsight/intervention/interleaver.py:119-133]()`, `[src/nnsight/intervention/interleaver.py:134-140]()`, `[src/nnsight/intervention/barrier.py:49]()`

---

## 4. Controllers and the Pass-Through Forward

To avoid the performance penalties of permanent PyTorch hooks, NNsight instruments modules with a custom `Controller` by replacing the module's `forward` method [src/nnsight/intervention/envoy.py:158-160](). This `Controller` is responsible for interacting with the `Interleaver`.

### Pass-Through Optimization
When no trace is active or an interleaver has no active workers (`interleaver.interleaving` is `False` [src/nnsight/intervention/envoy.py:86]()), the controller bypasses all interleaver overhead, directly executing the underlying module body and returning at native engine speed. This is handled by the `traceable` decorator [src/nnsight/intervention/envoy.py:74-98]().

```python
# Simplified representation of the controller's logic
# The actual controller is installed by Interleaver.instrument(self) [src/nnsight/intervention/envoy.py:158-160]
# and its behavior is driven by the Interleaver.handle method.
# The `traceable` decorator on Envoy methods handles the initial check for interleaving.
def __call__(self, *args, **kwargs):
    # This check is conceptually similar to what happens in the `traceable` decorator
    # and the Interleaver's internal state.
    if not self.interleaver.interleaving: # [src/nnsight/intervention/envoy.py:86]()
        return method(self, *args, **kwargs) # Direct call if not interleaving
    # ... otherwise, the Interleaver.handle logic is invoked ...
    # args, kwargs = interleaver.handle(locations[0], (args, kwargs))   # "{path}.input"
    # output = interleaver.handle(locations[1], NO_SKIP)                # "{path}.skip"
    # if output is NO_SKIP:
    #     output = body(module, *args, **kwargs)
    # return interleaver.handle(locations[2], output)                   # "{path}.output"
```

Sources: `[src/nnsight/intervention/envoy.py:74-98]()`, `[src/nnsight/intervention/envoy.py:158-160]()`

---

## 5. Occurrence Counts and Iteration

A module or operation can be visited multiple times during a single model execution, such as across steps in a generation loop. The [`Interleaver`][nnsight.intervention.interleaver.Interleaver] tracks a single global visit counter per provider string (`counts[provider]`), incremented after all parked workers have been served.

- **Default (`.i0`)**: Without iteration specifiers, workers park with iteration `0`, binding exclusively to the first visit [src/nnsight/intervention/interleaver.py:93]().
- **Pinned Iteration (`tracer.iter[k]`)**: The `Iterations` class [src/nnsight/intervention/iterator.py:40-101]() allows specifying which occurrences of a location a trace body targets. Looping over `tracer.iter` walks the running mediator's `iteration` pointer across a range of occurrences [src/nnsight/intervention/iterator.py:131-145](). The request waits while earlier visits pass by, binding when `occurrence(provider) == k`.
- **Relaxation**: After hitting a pinned non-zero step, the mediator resets its iteration attribute to `None`, allowing subsequent requests in that block to follow the model sequentially [src/nnsight/intervention/iterator.py:144-145]().

Sources: `[src/nnsight/intervention/interleaver.py:93]()`, `[src/nnsight/intervention/iterator.py:40-101]()`, `[src/nnsight/intervention/iterator.py:131-145]()`

---

## 6. Synchronization and Barriers

When multiple invoke blocks coordinate across a trace, [`Barrier`][src/nnsight/intervention/barrier.py:49-65]() acts as an internal synchronization point. Each participating block calls the barrier, parking itself with [`Event.BARRIER`][src/nnsight/intervention/interleaver.py:71]() until the expected number of arrivals (`n`) is reached. The final arriving worker releases all waiting mediators, permitting execution to proceed.

Sources: `[src/nnsight/intervention/interleaver.py:71]()`, `[src/nnsight/intervention/barrier.py:49-65]()`

---

## 7. Dangling Mediators and OutOfOrderError

When a model forward pass completes, [`Interleaver.check_dangling_mediators`][src/nnsight/intervention/interleaver.py:700-720]() inspects any remaining worker greenlets that are still parked:

- **`iteration == 0`**: If a worker expected a location that was never reached or already passed, [`OutOfOrderError`][src/nnsight/intervention/interleaver.py:108-116]() is thrown directly into the worker greenlet to generate an accurate stack trace [src/nnsight/intervention/interleaver.py:108-116]().
- **`iteration != 0`**: For open or uncompleted generation loops, exceptions unwind `finally` blocks and issue a warning while preserving saved values [src/nnsight/intervention/iterator.py:65-71]().

Sources: `[src/nnsight/intervention/interleaver.py:108-116]()`, `[src/nnsight/intervention/interleaver.py:700-720]()`, `[src/nnsight/intervention/iterator.py:65-71]()`

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/extending.md](docs/developing/extending.md)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/usage/access-and-modify.md](docs/usage/access-and-modify.md)
- [docs/usage/index.md](docs/usage/index.md)
- [docs/usage/iteration.md](docs/usage/iteration.md)
- [docs/usage/save.md](docs/usage/save.md)
- [docs/usage/scan.md](docs/usage/scan.md)
- [docs/usage/trace.md](docs/usage/trace.md)

</details>



## Purpose and Scope

This page provides practical guidance for common NNsight operations and serves as the entry point for hands-on usage. It covers the essential patterns needed to work with neural network models effectively, including choosing the right context manager, reading and modifying activations, managing batching, and handling generation.

For detailed instructions and advanced use cases, see the child pages:
- **[Accessing Activations](#4.1)** — Reading module outputs/inputs and intermediate values via `.output`, `.input`, `.inputs`; `save()` and value lifetimes.
- **[Modifying Activations](#4.2)** — Swap/assignment semantics, in-place edits, tuple outputs, rename-modules, and the modification pitfalls.
- **[Working with Gradients](#4.3)** — `backward()` context, `wrap_grad`, and accessing/monitoring gradients during backpropagation.
- **[Batching with Invokers](#4.4)** — `tracer.invoke()` batching, Batcher narrow/widen, batch groups, and `barrier()` for cross-invoke synchronization.
- **[Multi-Token Generation](#4.5)** — `model.generate()`, `tracer.iter[]`, iterator occurrence tagging, and per-step interventions.
- **[Sessions and Control Flow](#4.6)** — `session()` for cross-trace state, conditionals and loops inside traces, `stop()` and early exit.
- **[Caching Activations](#4.7)** — `tracer.cache()`: CacheDict, cache hooks, attribute-style access, avoiding redundant traces.
- **[Skip, Edit, and Persistent Modifications](#4.8)** — `module.skip()` to bypass forward computation and `model.edit()` for persistent modifications; EditingTracer/EditingBackend and export/import of edits.
- **[Pipelines: pipe() and scan()](#4.9)** — Running full HuggingFace pipelines end-to-end with `model.pipe()`, and lightweight shape/metadata validation with `model.scan()` under `FakeTensorMode`.

Sources: [docs/usage/access-and-modify.md:1-5](), [docs/usage/trace.md:1-5](), [docs/usage/save.md:1-5](), [docs/usage/iteration.md:1-5]()

---

## User-Facing Components

NNsight exposes a layered interface consisting of model wrappers, execution context managers, proxy trees (`Envoy`), and trace controls.

### Component Overview Diagram

```mermaid
graph TB
    subgraph "Model Wrappers"
        NNsight["NNsight<br/>(src/nnsight/modeling/base.py)"]
        TransformersModel["TransformersModel<br/>(src/nnsight/modeling/transformers.py)"]
    end
    
    subgraph "Context Managers"
        trace["model.trace()<br/>(src/nnsight/intervention/tracer.py)"]
        generate["model.generate()<br/>(src/nnsight/modeling/base.py)"]
        scan["model.scan()<br/>(src/nnsight/modeling/base.py)"]
        edit["model.edit()<br/>(src/nnsight/intervention/envoy.py)"]
    end
    
    subgraph "Envoy Proxy Tree"
        envoy["Envoy<br/>(src/nnsight/intervention/envoy.py)"]
        output["module.output<br/>(eproperty)"]
        input["module.input<br/>(eproperty)"]
    end
    
    NNsight --> trace
    TransformersModel --> generate
    trace --> envoy
    envoy --> output
    envoy --> input
```
Sources: [src/nnsight/modeling/base.py](), [src/nnsight/modeling/transformers.py](), [src/nnsight/intervention/tracer.py](), [src/nnsight/intervention/envoy.py]()

### Key Classes and Their Roles

| Class | Role | Code Entity |
|-------|------|-------------|
| **NNsight Base** | Root model wrapper orchestrating execution and tracing. | `nnsight.modeling.base.NNsight` |
| **Envoy** | Proxy mirroring `nn.Module` submodule hierarchies. | `nnsight.intervention.envoy.Envoy` |
| **Tracer** | Captures intervention statements inside with-blocks. | `nnsight.intervention.tracer.Tracer` |
| **Mediator** | Thread-local synchronization manager for hook execution. | `nnsight.intervention.interleaver.Mediator` |
| **eproperty** | Descriptor backing `.output`, `.input`, and `.inputs`. | `nnsight.intervention.interleaver.eproperty` |

Sources: [src/nnsight/modeling/base.py](), [src/nnsight/intervention/envoy.py](), [src/nnsight/intervention/tracer.py](), [src/nnsight/intervention/interleaver.py]()

---

## Basic Usage Pattern

Tracing follows a Capture-Compile-Execute lifecycle. User code inside a context manager is inspected, converted into an operation graph, and interleaved with model execution via greenlets.

```mermaid
sequenceDiagram
    participant User
    participant Model as TransformersModel
    participant Tracer as Tracer
    participant Mediator as Mediator
    participant Exec as PyTorch Forward
    
    User->>Model: model.trace("input")
    Model->>Tracer: Enter context
    Note over Tracer: Capture code statements
    User->>Tracer: model.layer.output.save()
    Model->>Tracer: Exit context
    Tracer->>Exec: Run forward pass
    Exec->>Mediator: Hook triggered
    Mediator->>User: Return activation Tensor
```
Sources: [src/nnsight/intervention/tracer.py](), [src/nnsight/intervention/interleaver.py]()

### Code Pattern Example

```python
from nnsight.modeling.transformers import TransformersModel
import torch

model = TransformersModel("openai-community/gpt2", dispatch=True)

with model.trace("Hello world"):
    # In-place modification
    model.transformer.h[0].output[:] = 0
    
    # Read and save intermediate activation
    hidden = model.transformer.h[-1].output.save()

assert tuple(hidden.shape) == (1, 2, 768)
```
Sources: [docs/usage/access-and-modify.md:26-38]()

---

## Overview of Operation Guides (Child Pages)

### 4.1 Accessing Activations
NNsight provides `.output`, `.input`, and `.inputs` properties on wrapped modules (`Envoy`) to read runtime values during a traced run. These properties return the actual runtime objects, allowing direct inspection and manipulation. Values intended for use outside the trace context must be marked with `.save()`. For details, see [Accessing Activations](#4.1).
Sources: [docs/usage/access-and-modify.md:11-17](), [docs/usage/save.md:10-11]()

### 4.2 Modifying Activations
Activations can be modified either in-place (e.g., `module.output[:] = 0`) or by replacement (e.g., `module.output = my_new_tensor`). In-place modifications mutate the existing tensor, preserving the autograd graph, while replacements can sever it if the new tensor is unrelated. Special considerations apply to tuple outputs and modifying inputs via `.input` or `.inputs`. For details, see [Modifying Activations](#4.2).
Sources: [docs/usage/access-and-modify.md:49-50](), [docs/usage/access-and-modify.md:56-66](), [docs/usage/access-and-modify.md:70-81]()

### 4.3 Working with Gradients
NNsight allows access to gradients during backpropagation. This typically involves using a `backward()` context on a loss tensor and then accessing the `.grad` attribute of an activation. For details, see [Working with Gradients](#4.3).
Sources: [docs/usage/save.md:74-79]()

### 4.4 Batching with Invokers
When `model.trace()` is called without an input, it requires explicit `tracer.invoke(...)` blocks to define inputs. This allows for multiple inputs to be processed in a single batched forward pass. The `tracer.invoke()` method adds another input to the batch, enabling complex batching strategies and cross-invoke synchronization with `tracer.barrier(n)`. For details, see [Batching with Invokers](#4.4).
Sources: [docs/usage/trace.md:35-36](), [docs/usage/trace.md:78-79]()

### 4.5 Multi-Token Generation
For autoregressive tasks, `model.generate(...)` runs the model forward once per generated token. Interventions can be targeted at specific generation steps using `for step in tracer.iter[...]` or `tracer.all()`. This allows for per-step modifications or data collection. For details, see [Multi-Token Generation](#4.5).
Sources: [docs/usage/iteration.md:10-14](), [docs/usage/iteration.md:27-30]()

### 4.6 Sessions and Control Flow
NNsight supports standard Python control flow (e.g., `if`, `for` loops) directly within trace contexts. This enables dynamic interventions based on runtime values. The `tracer.stop()` method can be used to exit the current forward pass early. For details, see [Sessions and Control Flow](#4.6).
Sources: [docs/usage/trace.md:100](), [docs/usage/trace.md:82]()

### 4.7 Caching Activations
The `tracer.cache(...)` method provides a way to bulk cache activations. This can be useful for collecting many intermediate values efficiently and avoiding redundant traces. For details, see [Caching Activations](#4.7).
Sources: [docs/usage/trace.md:80]()

### 4.8 Skip, Edit, and Persistent Modifications
Modules can be bypassed entirely using `module.skip()`, preventing their forward computation. For persistent modifications that apply across multiple traces, `model.edit()` can be used. This allows for more permanent alterations to the model's behavior. For details, see [Skip, Edit, and Persistent Modifications](#4.8).
Sources: [docs/usage/access-and-modify.md:120]()

### 4.9 Pipelines: pipe() and scan()
NNsight integrates with HuggingFace pipelines via `model.pipe()` for end-to-end task execution. For lightweight shape and metadata validation without actual computation, `model.scan()` can be used, which operates under `FakeTensorMode`. For details, see [Pipelines: pipe() and scan()](#4.9).
Sources: [docs/usage/trace.md:11]()

---

# Page: Accessing Activations

# Accessing Activations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/access-and-modify.md](docs/usage/access-and-modify.md)
- [docs/usage/iteration.md](docs/usage/iteration.md)
- [docs/usage/save.md](docs/usage/save.md)
- [docs/usage/scan.md](docs/usage/scan.md)
- [docs/usage/trace.md](docs/usage/trace.md)
- [tests/test_saving.py](tests/test_saving.py)

</details>



This page provides full technical detail on how NNsight accesses module outputs, inputs, and intermediate values during model execution. It covers the `Envoy` property descriptors (`.output`, `.input`, `.inputs`), the deferred execution flow, the `save()` mechanism and value lifetimes, execution order constraints, and handling complex types or overloaded submodule names. For information on modifying these values, see [Modifying Activations](4.2). For gradients, see [Working with Gradients](4.3).

---

## 1. Overview of Activation Properties

Every wrapped module (`Envoy`) exposes three properties that read or replace its runtime values during a traced run (`trace`, `generate`, `pipe`, `scan`) [docs/usage/access-and-modify.md:11-17](). These properties are implemented using `eproperty` descriptors [src/nnsight/intervention/envoy.py:11-23](), which orchestrate greenlet switching between the user's intervention code and the model's forward pass via the `Interleaver` and `Mediator` classes [src/nnsight/intervention/interleaver.py:37-70]().

| Property | Returns | Description |
|---|---|---|
| `module.output` | The module's forward-pass return value | The return value of the module's `forward` pass [docs/usage/access-and-modify.md:13-17]() |
| `module.input` | The first positional input (or first kwarg value) | The first positional argument (or first keyword argument) passed to the module [docs/usage/access-and-modify.md:13-18]() |
| `module.inputs` | `(args, kwargs)` tuple of all inputs | The full `(args, kwargs)` argument pair received by the module [docs/usage/access-and-modify.md:13-19]()

Reading one returns the real runtime object: `print`, `.shape`, `.mean()`, `.item()` all work, there is no proxy to unwrap. Outside a traced run they raise `ValueError: Cannot access '<path>' outside of interleaving`; use [scan](scan.md) for shapes without execution [docs/usage/access-and-modify.md:19-20]().

Sources: [src/nnsight/intervention/envoy.py:11-23](), [src/nnsight/intervention/interleaver.py:37-70](), [docs/usage/access-and-modify.md:11-20]()

---

## 2. Deferred Execution and Data Flow Architecture

When you access an activation inside a `with model.trace(...)` block, the code does not execute inline. Instead, it runs inside a greenlet worker managed by a `Mediator` [src/nnsight/intervention/interleaver.py:37-70](), which parks execution until the model's forward pass reaches the requested module location.

### System-to-Code Architecture Mapping

The following diagram bridges natural language descriptions of activation retrieval to the underlying classes and files in the NNsight codebase.

```mermaid
graph TD
    UserInterventionCode["User Intervention Code"] -->|Accesses e.g., .output| EnvoyEproperty["Envoy.eproperty [src/nnsight/intervention/envoy.py]"]
    EnvoyEproperty -->|Triggers Mediator.value()| MediatorWorker["Mediator (Greenlet) [src/nnsight/intervention/interleaver.py]"]
    MediatorWorker -->|Parks Greenlet, Awaits Event| InterleaverController["Interleaver [src/nnsight/intervention/interleaver.py]"]
    TorchModuleForward["PyTorch Module Forward Pass"] -->|Executes, Triggers Hook| InterleaverController
    InterleaverController -->|Dispatches Event.VALUE| MediatorWorker
    MediatorWorker -->|Resumes Greenlet, Provides Value| UserInterventionCode
```
*Sources: [src/nnsight/intervention/envoy.py:11-23](), [src/nnsight/intervention/interleaver.py:37-70]()*

---

## 3. Execution Synchronization Protocol

```mermaid
sequenceDiagram
    participant UserWorker as "Mediator (interleaver.py)"
    participant InterleaverController as "Interleaver (interleaver.py)"
    participant ForwardHook as "ForwardHook (hooks.py)"
    participant ModelRun as "Model Forward Pass"
    
    UserWorker->>UserWorker: "Accesses module.output"
    UserWorker->>InterleaverController: "eproperty.__get__ requests location"
    Note over UserWorker: "Greenlet PARKS (Mediator.value)"
    
    ModelRun->>ForwardHook: "Forward execution reaches module"
    ForwardHook->>InterleaverController: "handle(location, value)"
    InterleaverController->>UserWorker: "Provide value via Event.VALUE"
    Note over UserWorker: "Greenlet UNBLOCKS"
    
    UserWorker->>UserWorker: "Continue tensor processing"
```
*Sources: [src/nnsight/intervention/interleaver.py:531-555](), [src/nnsight/intervention/hooks.py:101-118]()*

---

## 4. Detailed Property Behaviors & Complex Outputs

### Tuples and Nested Structures
A module's `.output` is whatever it returns [docs/usage/access-and-modify.md:68-68](). In HuggingFace LLMs, the attention module often returns a tuple; GPT-2 blocks return a plain tensor. Check with `isinstance(module.output, tuple)` when unsure [docs/usage/access-and-modify.md:68-70]().

```python
with model.trace("Hello world"):
    attn_out = model.transformer.h[0].attn.output[0].save()   # first element
    # In-place on the first element
    model.transformer.h[0].attn.output[0][:] = 0
    # Or replace the whole tuple, keeping the other elements
    model.transformer.h[0].attn.output = (
        torch.zeros_like(attn_out),
    ) + model.transformer.h[0].attn.output[1:]
```
`module.output[0] = x` is a `__setitem__` on a tuple and fails. Use the in-place form to modify the values that are there, and the rebuilt tuple when a new tensor (a reshape, a stack) takes the element's place [docs/usage/access-and-modify.md:72-83]().

### `.input` vs `.inputs`
`.inputs` is the raw `(args, kwargs)` captured before the module runs; `.input` is its first positional argument (or first kwarg value). Setting `.input` repacks into `(args, kwargs)`. `.inputs` is assignable too, and is the only way to edit anything past the first argument [docs/usage/access-and-modify.md:85-88]().

```python
with model.trace("Hello world"):
    model.transformer.h[1].input = model.transformer.h[1].input * 0
    args, kwargs = model.transformer.h[3].inputs
    model.transformer.h[3].inputs = ((args[0] * 0, *args[1:]), kwargs)
    logits = model.output.logits.save()
```
On the root model, `model.inputs` kwargs carry the tokenizer's `attention_mask` [docs/usage/access-and-modify.md:90-91]().

### Overloaded Names (`E_output`)
Some models have a submodule named `output` or `input` (e.g., every BERT-style encoder's attention block has an `output` module). The submodule moves to `.E_output`, with a warning, so `.output` still reads the forward output [docs/usage/access-and-modify.md:124-128]().

```python
attention = model.encoder.layer[0].attention
with model.trace("Hello World"):
    whole_block = attention.output.save()        # the attention block's output
    inner = attention.E_output.output.save()     # the submodule, and its own output
```
*Sources: [docs/usage/access-and-modify.md:68-133]()*

### Direct Module Calls Inside Traces
Calling an envoy inside a trace runs the module normally but **stands this trace down**: nothing the call touches (the module or its submodules) serves a value or spends an occurrence, so the call applies `lm_head` out of order without disturbing the trace. The module's own PyTorch hooks still fire [docs/usage/access-and-modify.md:111-116]().

`hook=True` lets the trace watch the call: `module(x, hook=True)` makes the module and its submodules observable. Use it for a module attached to the tree that isn't part of the real forward pass — an SAE, adapter or LoRA applied in an [edit](edit.md). Without it, reading such a module's submodules ends in `OutOfOrderError`. Modules the model calls itself are always watched [docs/usage/access-and-modify.md:118-123]().

*Sources: [docs/usage/access-and-modify.md:111-123]()*

---

## 5. Value Lifetimes and Saving Mechanism

Variables assigned inside a tracing context (`model.trace`, `model.generate`, `model.pipe`, `model.scan`, `model.session`, `tensor.backward`) do **not** escape the with-block unless they are marked as saved. Mark every value you want to read after the block with `nnsight.save(value)` or `value.save()` [docs/usage/save.md:11-14]().

### Canonical Pattern
```python
import nnsight
from nnsight.modeling.transformers import TransformersModel

model = TransformersModel("openai-community/gpt2", dispatch=True)

with model.trace("Hello"):
    hidden = nnsight.save(model.transformer.h[-1].output)   # function form
    logits = model.output.logits.save()                     # method form

print(hidden.shape, logits.shape)
```
`save` returns its argument unchanged, so save the value you bind: `(x.save() * 2)` saves `x` and returns an unsaved product; write `(x * 2).save()` [docs/usage/save.md:21-23]().

**Prefer `nnsight.save()`**. The method form relies on a C extension that mounts `.save()` onto every Python object at import (check with `hasattr(object(), "save")`). The function form does not, and still works when a class defines its own `.save`. For plain Python values (ints, lists, dicts) always use `nnsight.save(...)`. Saving metadata such as shapes inside a scan: see [scan](scan.md) [docs/usage/save.md:30-33]().

### `save()` Raises Outside a Trace
A save with no trace running has nowhere to return to, so it errors instead of silently doing nothing [docs/usage/save.md:36-37]().

```python
import nnsight
nnsight.save([])
```
```
ValueError: save() was called outside a trace. `.save()` / nnsight.save(x) marks a
value to return from the enclosing `with model.trace(...):` block, so it only works
inside one — move the save into the trace block.
```
The method form raises the same way. See [save-outside-trace](../errors/save-outside-trace.md) [docs/usage/save.md:43-49]().

### Collecting Values in a List (or Dict)
To gather values across steps or layers, **save the container and put raw values into it** — do not `.save()` the elements [docs/usage/save.md:53-54]():

```python
with model.generate("Hello", max_new_tokens=5) as tracer:
    per_step = nnsight.save([])                 # save the list itself, inside the trace
    for step in tracer.iter[:5]:
        per_step.append(model.lm_head.output[0, -1].argmax(dim=-1))   # append raw values
    final = tracer.result.save()
```
Two ways this goes wrong [docs/usage/save.md:61-62]():
- **Saving the elements** (`per_step.append(x.save())`) marks values with no name to return them under. It happens to work locally (the list is mutated in your own frame) but returns nothing on a remote trace [docs/usage/save.md:63-65]().
- **Leaving the container unsaved** (`per_step = []` inside the trace, or a `[x.save() for ...]` comprehension bound to an unsaved name) never pushes it back, so the name is undefined after the block [docs/usage/save.md:66-68]().

A comprehension follows the same rule: `hiddens = nnsight.save([b.output for b in model.transformer.h])` [docs/usage/save.md:70-70]().

### Remote Traces
`.save()` tells the remote backend which values to ship back; anything unsaved is computed on the server and discarded. Move tensors to CPU before saving for smaller transfers: `out = model.output.logits.detach().cpu().save()` [docs/usage/save.md:73-75]().

### Gotchas
- **A saved value comes back by its variable *name*, so bind it.** A value marked but never assigned (a bare `model.output.logits.save()` on its own line) has no local to return under, so it silently doesn't come back. Invisible locally, obvious on vLLM/remote/serve where you read it by name: `output.saves["logits"]` will be missing. Write `logits = model.output.logits.save()` [docs/usage/save.md:88-90]().
- **Nested traces don't need `.save()` between them.** Only the outermost boundary filters to saved values; an inner `model.trace()` inside a `model.session()` pushes all its locals up, so a value from one inner trace is usable in the next unsaved (not on `VLLM`, where each trace is its own request). Save only what leaves the session [docs/usage/save.md:91-92]().
- **Unpacking across `.save()` loses both values.** `a, b = x.output.save()` marks the tuple, which is never bound to a name, so `a` and `b` come back unbound. Save first, then unpack: `out = x.output.save()` inside the trace, `a, b = out` after it [docs/usage/save.md:92]().
- Saving the same value twice is harmless [docs/usage/save.md:92]().
- A saved tensor aliases the live one: writing it in place later in the trace (or after it) changes what you saved. Clone for isolation: `nnsight.save(x.clone())` [docs/usage/save.md:92]().

### Implementation Details
1. **Thread-State Tracking:** `nnsight.save(value)` records the object's reference ID in a thread-local saved set [tests/test_saving.py:144-168]().
2. **Result Propagation:** Upon exit, the tracer pushes saved variables back to the calling frame while dropping unsaved local variables [tests/test_saving.py:48-68]().
3. **C Extension (`py_mount`):** When available, the `py_mount` C extension dynamically injects `.save()` methods onto arbitrary Python objects and tensors [docs/usage/save.md:30-33](). The standalone `nnsight.save()` function acts as a robust fallback.

*Sources: [docs/usage/save.md:11-92](), [tests/test_saving.py:26-78](), [tests/test_saving.py:144-168]()*

---

## 6. Execution Order Constraints

Within one invoke, request modules in the order they execute (a submodule before the block containing it) [docs/usage/access-and-modify.md:39-40](). The write comes before the read because block 0 runs before block 11. Every access in one invoke has to follow the model's own order, or it raises `OutOfOrderError` [docs/usage/trace.md:29-31]().

- **`OutOfOrderError`:** Asking for a later module and then an earlier one raises once the model finishes [docs/usage/access-and-modify.md:40-48]().
- **Cloning:** In-place edits happen on the live tensor, so reading `.output` again afterwards returns the modified value. Clone to keep a pre-edit copy [docs/usage/access-and-modify.md:99-108]().

```python
with model.trace("Hello world"):
    before = model.transformer.h[0].output.clone().save()  # pre-mod
    model.transformer.h[0].output[:] = 0
    after = model.transformer.h[0].output.save()           # all zeros
```
*Sources: [docs/usage/access-and-modify.md:39-48](), [docs/usage/access-and-modify.md:99-108](), [docs/usage/trace.md:29-31]()*

---

# Page: Modifying Activations

# Modifying Activations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/envoy.md](docs/concepts/envoy.md)
- [docs/usage/access-and-modify.md](docs/usage/access-and-modify.md)
- [docs/usage/iteration.md](docs/usage/iteration.md)
- [docs/usage/rename-modules.md](docs/usage/rename-modules.md)
- [docs/usage/save.md](docs/usage/save.md)
- [docs/usage/scan.md](docs/usage/scan.md)
- [docs/usage/trace.md](docs/usage/trace.md)
- [src/nnsight/intervention/aliasing.py](src/nnsight/intervention/aliasing.py)
- [src/nnsight/intervention/eproperty.py](src/nnsight/intervention/eproperty.py)
- [src/nnsight/intervention/util.py](src/nnsight/intervention/util.py)
- [src/nnsight/modeling/peft.py](src/nnsight/modeling/peft.py)
- [tests/test_envoy.py](tests/test_envoy.py)

</details>



## Purpose and Scope
This page covers the technical mechanisms and practical patterns for modifying activations during a neural network forward pass in NNsight. Topics include swap and assignment semantics via `eproperty` descriptors, in-place tensor edits (`[:] = v`), direct replacements (`= v`), handling tuple outputs, module skipping, renaming modules for architectural portability (`rename={...}`), and custom view transforms using `@eproperty` and `.transform`.

Sources: [docs/concepts/envoy.md](), [docs/usage/access-and-modify.md](), [docs/usage/rename-modules.md](), [src/nnsight/intervention/envoy.py]()

---

## Overview and Modification Architecture

NNsight provides two primary approaches for modifying activations during a trace:
1. **In-place modification** — Using slice assignment (`[:]`) to mutate storage the forward pass already holds.
2. **Direct replacement** — Using assignment (`=`) through an `eproperty` descriptor [src/nnsight/intervention/eproperty.py:1-150]() to substitute a new tensor or tuple via a swap event handled by the `Interleaver` and `Batcher`.

The following diagram bridges natural language concepts of modification to concrete code entities in the NNsight codebase:

Title: Natural-to-Code Activation Modification Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAssignment["User assigns or mutates activation"]
        ModelExecution["Model forward pass continues with new tensor"]
    end

    subgraph "Code Entity Space"
        EnvoyProperty["Envoy eproperty descriptor\n(src/nnsight/intervention/envoy.py)"]
        EpropertySetter["eproperty.__set__\n(src/nnsight/intervention/eproperty.py)"]
        MediatorSwap["Mediator.swap\n(src/nnsight/intervention/interleaver.py)"]
        InterleaverHandle["Interleaver.handle\n(src/nnsight/intervention/interleaver.py)"]
        BatcherSwap["Batcher.swap\n(src/nnsight/intervention/batching.py)"]
    end

    UserAssignment --> EnvoyProperty
    EnvoyProperty --> EpropertySetter
    EpropertySetter --> MediatorSwap
    MediatorSwap --> InterleaverHandle
    InterleaverHandle --> BatcherSwap
    BatcherSwap --> ModelExecution
```
Sources: [docs/concepts/envoy.md](), [docs/usage/access-and-modify.md](), [src/nnsight/intervention/envoy.py](), [src/nnsight/intervention/eproperty.py]()

---

## In-Place vs. Direct Replacement Semantics

Modifying `.output` or `.input` can be done either in-place or via assignment [docs/usage/access-and-modify.md:49-65]().

```python
with model.trace("Hello world"):
    # IN-PLACE: Mutates the tensor storage held by the model.
    model.transformer.h[0].output[:] = 0

    # REPLACEMENT: Hands the model a new value via Mediator swap.
    model.transformer.h[0].output = torch.zeros_like(model.transformer.h[0].output)
```

- **In-place (`[:] =`)**: Modifies the existing tensor data in place. Any downstream consumer or aliased reference sees the updated values.
- **Replacement (`=`)**: Invokes `eproperty.__set__` [src/nnsight/intervention/eproperty.py:1-150](), dispatching a swap event to the interleaver. The model receives a completely separate tensor object.

> **Autograd Warning:** A replacement built completely from scratch (e.g., `torch.zeros_like(output)` without depending on the old tensor) severs the autograd graph at that node. Upstream `.grad` reads will either fail loudly with an `OutOfOrderError` (if all paths are cut) or silently return incomplete gradients (if bypass routes exist) [docs/usage/access-and-modify.md:58-64](). Always derive new values from the old tensor from the original value (`output * 0`, `output + steering`) or write in place (`output[:] = 0`); both keep the graph.

Sources: [docs/usage/access-and-modify.md](), [src/nnsight/intervention/eproperty.py]()

**Data Flow: Swap Event Execution**

Title: Code-Level Sequence for Swap Events
```mermaid
sequenceDiagram
    participant UserCode as "User Traced Body"
    participant Eproperty as "eproperty.__set__\n(src/nnsight/intervention/eproperty.py)"
    participant Mediator as "Mediator.swap\n(src/nnsight/intervention/interleaver.py)"
    participant Interleaver as "Interleaver.handle\n(src/nnsight/intervention/interleaver.py)"
    participant Batcher as "Batcher.swap\n(src/nnsight/intervention/batching.py)"

    UserCode->>Eproperty: "module.output = new_tensor"
    Eproperty->>Mediator: "Mediator.swap(location, new_tensor)"
    Mediator->>Interleaver: "EventQueue.put(Events.SWAP)"
    Interleaver->>Batcher: "Batcher.swap(batch_group, new_tensor)"
    Batcher-->>Interleaver: "Slice updated in active tensor"
```
Sources: [src/nnsight/intervention/envoy.py](), [src/nnsight/intervention/eproperty.py](), [src/nnsight/intervention/interleaver.py]()

---

## Handling Tuple Outputs

Some modules (such as HuggingFace attention blocks) return a tuple of values `(attn_out, weights, ...)`. Direct assignment to a tuple element or item assignment can fail if not handled correctly [docs/usage/access-and-modify.md:66-84]().

```python
with model.trace("Hello world"):
    # WRONG: Tuple items do not support direct assignment
    # model.transformer.h[0].attn.output[0] = torch.zeros(...)

    # RIGHT: In-place assignment on the first tensor element of the tuple
    model.transformer.h[0].attn.output[0][:] = 0

    # RIGHT: Rebuilding the tuple for direct replacement
    out = model.transformer.h[0].attn.output
    model.transformer.h[0].attn.output = (torch.zeros_like(out[0]),) + tuple(out[1:])
```

Sources: [docs/usage/access-and-modify.md]()

---

## Modifying Inputs

Similar to outputs, module inputs can be modified. `.input` refers to the first positional argument (or first keyword argument if no positional arguments exist), while `.inputs` provides the full `(args, kwargs)` tuple [docs/usage/access-and-modify.md:85-98]().

```python
with model.trace("Hello world"):
    # Modify the first input argument
    model.transformer.h[1].input = model.transformer.h[1].input * 0

    # Access and modify the full (args, kwargs) tuple
    args, kwargs = model.transformer.h[3].inputs
    model.transformer.h[3].inputs = ((args[0] * 0, *args[1:]), kwargs)
```
The `first_input` and `replace_first_input` helper functions [src/nnsight/intervention/util.py:20-36]() are used internally to manage the single-value view of `.input`.

Sources: [docs/usage/access-and-modify.md](), [src/nnsight/intervention/util.py]()

---

## Module Skipping

To bypass a module's forward computation entirely and substitute a custom output, use `.skip()` or pass `__nnsight_skip__=True` during a module call [docs/concepts/envoy.md:22]():

```python
with model.trace("Hello world"):
    layer0_in = model.transformer.h[0].input
    # Skip layer 0, returning its input directly as its output
    model.transformer.h[0].skip(layer0_in)
```

Sources: [docs/concepts/envoy.md]()

---

## Renaming and Aliasing Modules (`rename=`)

To make interventions portable across different model architectures with varying naming conventions (e.g., `transformer.h` vs `model.layers`), provide the `rename={...}` dictionary when initializing the model wrapper [docs/usage/rename-modules.md:11-38]():

```python
from nnsight.modeling.transformers import TransformersModel

model = TransformersModel(
    "openai-community/gpt2",
    dispatch=True,
    rename={
        "transformer.h": "layers",        # Mount subtree on root
        "mlp": "my_mlp",                  # Rename every MLP child
    },
)

with model.trace("Hello"):
    a = model.layers[0].my_mlp.output.save()  # Accessible via alias
    b = model.transformer.h[0].mlp.output.save() # Original path remains valid
```

Aliases point to the exact same underlying `Envoy` objects, ensuring that iteration, attribute resolution, and activation caches work seamlessly through any alias path [src/nnsight/intervention/aliasing.py:20-70]().

Sources: [docs/usage/rename-modules.md](), [src/nnsight/intervention/aliasing.py]()

---

## Transform Round-Trip

For advanced views (such as splitting hidden states into individual attention heads), `eproperty` descriptors support `.preprocess`, `.transform`, and `.postprocess` hooks [src/nnsight/intervention/eproperty.py:1-50]() to map modified user-space views back into the model's expected storage format.

```python
from nnsight.intervention.envoy import Envoy, traceable
from nnsight.intervention.eproperty import eproperty
import torch.nn as nn
import torch

class Heads(Envoy):
    n_heads = 12

    @eproperty(key="output")
    def heads(self, value):
        b, s, h = value.shape
        return value.view(b, s, self.n_heads, h // self.n_heads).transpose(1, 2)

    @heads.transform
    def heads(self, value, raw):
        b, nh, s, hd = value.shape
        return value.transpose(1, 2).reshape(b, s, nh * hd)

class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.attn = nn.Linear(8, 8) # Example module that would have heads

    def forward(self, x):
        return self.attn(x)

# Example usage (conceptual, requires full NNsight setup)
# model = NNsight(Model(), envoys={nn.Linear: Heads})
# with model.trace(torch.randn(1, 8)):
#     model.attn.heads[:, 5] = 0 # Zero head 5; transform swaps it back
```
The `eproperty` decorator defines the `heads` attribute on the `Envoy` [src/nnsight/intervention/eproperty.py:147-150](). The `preprocess` function (the decorated method itself) takes the raw `value` (e.g., `[B,S,H]`) and transforms it into the desired view (e.g., `[B,NH,S,HD]`). The `@heads.transform` decorator registers a `transform` function that takes the `edited` view and the `raw` original value, mapping the edited view back to the model's layout before it is swapped in [src/nnsight/intervention/eproperty.py:1-50]().

Sources: [src/nnsight/intervention/eproperty.py](), [tests/test_envoy.py:11-20]()

---

# Page: Working with Gradients

# Working with Gradients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/backward-and-grad.md](docs/usage/backward-and-grad.md)
- [docs/usage/edit.md](docs/usage/edit.md)
- [src/nnsight/intervention/backward.py](src/nnsight/intervention/backward.py)
- [tests/test_backward.py](tests/test_backward.py)

</details>



This page details the implementation, architecture, and usage of gradient tracking, access, and modification in NNsight during backpropagation. For accessing and modifying forward-pass activations, see [Accessing Activations](4.1.md) and [Modifying Activations](4.2.md).

## Overview

NNsight enables reading and editing gradients during backpropagation via the `with tensor.backward():` context manager [src/nnsight/intervention/backward.py:3-5](). Unlike forward-pass activations that are intercepted via module properties (`.output`, `.input`), gradients reside on tensor objects and are accessed via `.grad` [src/nnsight/intervention/backward.py:18-20]().

A backward trace is interleaved with PyTorch's autograd engine, allowing inspection and replacement of gradients as they flow backward through the computation graph [src/nnsight/intervention/backward.py:3-5]().

Sources: `src/nnsight/intervention/backward.py:1-28]`, `docs/usage/backward-and-grad.md:1-21`()

## The Backward Context and `BackwardTracer`

The backward context is managed by `BackwardTracer`, which inherits from `Tracer` [src/nnsight/intervention/backward.py:123-127](). When a user invokes `with tensor.backward():`, the execution is deferred and replayed under the interleaver protocol.

Diagram: Natural Language Space to Code Entity Space for Backward Tracing Setup

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserContext["Open Backward Context<br/>with loss.backward()"]
        ConfigureBackward["Store Target Tensor & Arguments"]
    end

    subgraph "CodeEntitySpace"
        TracerInit["BackwardTracer.__init__()<br/>[src/nnsight/intervention/backward.py:141-164]"]
        StoreFields["Store tensor, fn, args, kwargs<br/>[src/nnsight/intervention/backward.py:160-163]"]
        BaseTracer["Tracer.__init__()<br/>[src/nnsight/intervention/backward.py:159]"]
    end

    UserContext --> TracerInit
    ConfigureBackward --> StoreFields
    TracerInit --> BaseTracer
    TracerInit --> StoreFields
```

### Critical Execution Rule: Capture Forward Tensors First
Because the forward pass completes before backpropagation begins, attempting to request forward activations (`.output` or `.input`) inside the backward block will fail with an `OutOfOrderError`. Tensors whose gradients are needed must be captured during the forward pass *before* opening the backward block [docs/usage/backward-and-grad.md:22-28]().

Sources: `src/nnsight/intervention/backward.py:123-164]`, `docs/usage/backward-and-grad.md:11-35`()

## Gradient Interception via `_grad_property`

Gradient access and modification are implemented dynamically via `_grad_property`, which constructs a replacement property for `torch.Tensor.grad` for the duration of the backward run [src/nnsight/intervention/backward.py:42-45]().

Diagram: Natural Language Space to Code Entity Space for Gradient Access and Hooks

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ReadGrad["Read Incoming Gradient (t.grad)"]
        EditGrad["Assign/Replace Gradient (t.grad = ...)"]
        HandleBatches["Slice Batched Activation View"]
    end

    subgraph "CodeEntitySpace"
        Getter["_grad_property.getter()<br/>[src/nnsight/intervention/backward.py:112-115]"]
        Setter["_grad_property.setter()<br/>[src/nnsight/intervention/backward.py:116-119]"]
        WrapFn["_grad_property.wrap()<br/>[src/nnsight/intervention/backward.py:66-111]"]
        BatchCheck["Batcher Storage Base Check<br/>[src/nnsight/intervention/backward.py:79]"]
        RegisterHook["tensor.register_hook()<br/>[src/nnsight/intervention/backward.py:109]"]
    end

    ReadGrad --> Getter
    EditGrad --> Setter
    Getter --> WrapFn
    Setter --> WrapFn
    WrapFn --> BatchCheck
    BatchCheck --> RegisterHook
```

When `t.grad` is accessed or assigned, `_grad_property` ensures that:
1. A self-removing autograd hook is registered on the tensor (at most once per tensor ID) [src/nnsight/intervention/backward.py:47-50]().
2. The block is parked via `Mediator.value()` or `Mediator.swap()` until autograd fires the hook [src/nnsight/intervention/backward.py:112-119]().

### Batched Invokes and View Handling
When working with batched invokes, activations are often sliced views of a full-batch tensor (`Batcher._narrow_tensor`) [src/nnsight/intervention/backward.py:79]() which do not directly participate in the loss graph. `_grad_property.wrap()` detects these views, redirects the autograd hook to `tensor._base`, and uses `as_strided()` to slice the base gradient back to the view's geometry [src/nnsight/intervention/backward.py:79-98]().

Sources: `src/nnsight/intervention/backward.py:42-121]`, `docs/usage/backward-and-grad.md:80-99`()

## Practical Rules and Limitations

### 1. Reverse-Forward Order
Gradients propagate backward from the output toward the inputs. Consequently, requests for `.grad` inside the backward block must occur in the **reverse** of forward order (e.g., later layers before earlier layers) [src/nnsight/intervention/backward.py:18-20](). Requesting an earlier tensor's gradient before a later one raises an `OutOfOrderError` [tests/test_backward.py:93-104]().

### 2. Multiple Backward Passes (`retain_graph=True`)
If multiple backward passes are executed within the same trace (or across shared-graph invokes), PyTorch's computation graph must be retained using `retain_graph=True` on all but the final backward call [docs/usage/backward-and-grad.md:58-74]().

### 3. Incompatibility with `model.generate()`
HuggingFace generation methods are decorated with `@torch.no_grad()`, meaning activations inside `model.generate()` carry `requires_grad=False` [docs/usage/backward-and-grad.md:133-140](). Attempting to open a backward block inside a generation trace raises a `NotImplementedError` [docs/usage/backward-and-grad.md:131-140]().

### 4. Frozen Models
Similarly, if a model or part of it is frozen (`model.requires_grad_(False)`), no gradients will be produced for those parameters. A backward block on such a model will raise the same `NotImplementedError` [docs/usage/backward-and-grad.md:157-162](). If a tensor that requires gradients is injected (e.g., a steering vector), gradients will only exist downstream of that injection; `.grad` upstream will raise a `RuntimeError` [docs/usage/backward-and-grad.md:157-162]().

Sources: `src/nnsight/intervention/backward.py:18-27]`, `docs/usage/backward-and-grad.md:52-162]`, `tests/test_backward.py:93-104`()

---

# Page: Batching with Invokers

# Batching with Invokers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/barrier.md](docs/usage/barrier.md)
- [docs/usage/invoke-and-batching.md](docs/usage/invoke-and-batching.md)
- [docs/usage/session.md](docs/usage/session.md)
- [src/nnsight/intervention/batching.py](src/nnsight/intervention/batching.py)
- [src/nnsight/intervention/tracer.py](src/nnsight/intervention/tracer.py)
- [src/nnsight/modeling/vllm/tracer.py](src/nnsight/modeling/vllm/tracer.py)
- [src/nnsight/tracing/tracer.py](src/nnsight/tracing/tracer.py)
- [src/nnsight/tracing/util.py](src/nnsight/tracing/util.py)
- [tests/test_batching.py](tests/test_batching.py)

</details>



This page covers the technical architecture and usage of `tracer.invoke()` batching, the [`Batcher`](src/nnsight/intervention/batching.py:72-83)() class, batch group calculations, row narrowing and widening ([`Batcher.narrow`](src/nnsight/intervention/batching.py:98-107)() / [`Batcher.widen`](src/nnsight/intervention/batching.py:128-135)()), empty invokes, and cross-invoke synchronization using [`tracer.barrier()`](src/nnsight/intervention/tracer.py:157-162) [src/nnsight/intervention/batching.py:1-22]().

---

## Architecture of Invokers and the `Batcher`

When multiple [`tracer.invoke()`](src/nnsight/intervention/tracer.py:1) blocks are opened inside a single [`model.trace()`](src/nnsight/intervention/tracer.py:48) context, NNsight combines their inputs into a single batched forward pass [src/nnsight/intervention/batching.py:1-6](). Each invoke runs in its own worker greenlet managed by a mediator, maintaining isolated intervention logic while sharing model weights and compute.

The [`Batcher`](src/nnsight/intervention/batching.py:72-83)() class collects these inputs, assigns each a `batch_group` (`[start, size]`), and orchestrates the reconstruction of batched tensors [src/nnsight/intervention/batching.py:7-12]().

Title: "Invoker to Code Entity Space Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCode["with tracer.invoke(prompt)"]
        EmptyInvoke["with tracer.invoke()"]
    end

    subgraph "Code Entity Space: src/nnsight/intervention/"
        Tracer["tracer.py<br/>InterleavingTracer.invoke()"]
        BatcherCls["batching.py<br/>Batcher"]
        BatchGroupType["batching.py<br/>BatchGroup = Optional[list]"]
        NarrowMethod["batching.py<br/>Batcher.narrow()"]
        WidenMethod["batching.py<br/>Batcher.widen()"]
    end

    UserCode -->|"creates"| Tracer
    Tracer -->|"adds input to"| BatcherCls
    BatcherCls -->|"assigns"| BatchGroupType
    BatchGroupType -->|"scoped via"| NarrowMethod
    BatchGroupType -->|"spliced via"| WidenMethod
    EmptyInvoke -->|"sets group = None"| BatchGroupType
```
Sources: [src/nnsight/intervention/batching.py:35-140](), [src/nnsight/intervention/tracer.py:88-91]()

---

## Batch Groups, Narrow, and Widen Mechanics

The [`Batcher`](src/nnsight/intervention/batching.py:72-83)() class defines how tensors are sliced for individual worker consumption and reassembled when modified [src/nnsight/intervention/batching.py:7-12]().

### Core Methods

| Method / Class | File Location | Role |
| :--- | :--- | :--- |
| [`Batcher`](src/nnsight/intervention/batching.py:72-83)() | `src/nnsight/intervention/batching.py:72` | Collects invoke inputs, builds combined forward arguments, tracks row ranges. |
| [`Batcher.narrow()`](src/nnsight/intervention/batching.py:98-107)() | `src/nnsight/intervention/batching.py:98` | Slices batched tensors down to a specific invoke's `batch_group` rows [src/nnsight/intervention/batching.py:98-107](). |
| [`Batcher._narrow_tensor()`](src/nnsight/intervention/batching.py:109-126)() | `src/nnsight/intervention/batching.py:109` | Implements dim-0 narrowing and marks tensors with `_nnsight_batch = True` for backward hook redirection [src/nnsight/intervention/batching.py:109-126](). |
| [`Batcher.widen()`](src/nnsight/intervention/batching.py:128-135)() | `src/nnsight/intervention/batching.py:128` | Splices edited block rows back into the full batch tensor [src/nnsight/intervention/batching.py:128-135](). |
| [`concat()`](src/nnsight/intervention/batching.py:53-70)() | `src/nnsight/intervention/batching.py:53` | Concatenates skip replacements leaf-by-leaf along dimension 0 [src/nnsight/intervention/batching.py:53-70]().

Title: "Batcher Slicing and Splicing Flow"
```mermaid
sequenceDiagram
    participant Worker as "Worker Greenlet"
    participant Batcher as "Batcher (batching.py)"
    participant Model as "PyTorch Model"

    Model->>Batcher: "Full Batched Tensor [Total, Seq, Dim]"
    Batcher->>Batcher: "Check batching and group != None"
    Batcher->>Worker: "narrow(tensor, group=[start, size])"
    Note over Worker: "Worker reads/edits local slice [size, Seq, Dim]"
    Worker->>Batcher: "widen(full, group, edited)"
    Batcher->>Model: "Spliced tensor returned to full batch"
```
Sources: [src/nnsight/intervention/batching.py:72-140](), [tests/test_batching.py:54-92]()

---

## Empty Invokes and Whole-Batch Operations

Calling `tracer.invoke()` with no arguments passes `group = None` [docs/usage/invoke-and-batching.md:127-134]().
- **No row scoping**: The empty invoke receives the entire combined batch tensor without dim-0 slicing [docs/usage/invoke-and-batching.md:127-134]().
- **Aggregation**: Ideal for computing global metrics or summary statistics across all prompt variations within a single trace [docs/usage/invoke-and-batching.md:127-134]().

```python
with model.trace() as tracer:
    with tracer.invoke("Prompt A"):
        a = model.lm_head.output[:, -1].save() # 1 row
    with tracer.invoke("Prompt B"):
        b = model.lm_head.output[:, -1].save() # 1 row
    with tracer.invoke():
        whole = model.lm_head.output[:, -1].save() # Whole batch (2 rows)
```
Sources: [src/nnsight/intervention/batching.py:98-107](), [docs/usage/invoke-and-batching.md:65-87]()

---

## Cross-Invoke Synchronization with `tracer.barrier()`

Because invokers run asynchronously via greenlet scheduling determined by model forward progression, sharing variables across invokes requires explicit synchronization using [`tracer.barrier(n)`](src/nnsight/intervention/tracer.py:157-162)() [docs/usage/barrier.md:11-16]().

### Synchronization Mechanics

- Every participating invoke must call the barrier object [docs/usage/barrier.md:14-16]().
- The last arriving worker releases all waiting greenlets [docs/usage/barrier.md:14-16]().
- Essential for write operations or when consumers must execute at or before the producer's location [docs/usage/barrier.md:25-29]().
- Note that `tracer.barrier()` is not available for `VLLMTracer` as each invoke is a separate request [src/nnsight/modeling/vllm/tracer.py:44-48]().

Title: "Barrier Synchronization State Machine"
```mermaid
graph TB
    subgraph "Code Entities"
        TracerBarrier["tracer.py: InterleavingTracer.barrier(n)"]
        BarrierImpl["barrier.py: Barrier.__call__()"]
    end

    subgraph "Execution Flow"
        Call1["Worker 1 calls barrier()"] --> Check1{"Count == n?"}
        Call2["Worker 2 calls barrier()"} --> Check2{"Count == n?"}
        
        Check1 -->|No| Park1["Park Worker 1"]
        Check2 -->|Yes| Release["Release All Waiting Workers"]
        Park1 --> Release
    end

    TracerBarrier --> BarrierImpl
    BarrierImpl --> Call1
    BarrierImpl --> Call2
```
Sources: [src/nnsight/intervention/tracer.py:157-162](), [docs/usage/barrier.md:11-16](), [src/nnsight/modeling/vllm/tracer.py:44-48]()

---

## Skipping Modules in Batched Forwards

When using `.skip()` inside a batched forward, the module body is bypassed [src/nnsight/intervention/batching.py:39-47](). Consequently, replacements across all invokes are collected via [`SkipParts`](src/nnsight/intervention/batching.py:39-52)() and assembled using [`concat()`](src/nnsight/intervention/batching.py:53-70)() [src/nnsight/intervention/batching.py:42-47](). 

> **Constraint**: Every invoke in the batch must either skip the module or let it run normally; mixing skipped and unskipped invokes for the same module raises a `ValueError`.

Sources: [src/nnsight/intervention/batching.py:39-70]()

---

# Page: Multi-Token Generation

# Multi-Token Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/interleaver-internals.md](docs/developing/interleaver-internals.md)
- [docs/usage/generate.md](docs/usage/generate.md)
- [docs/usage/source.md](docs/usage/source.md)
- [src/nnsight/intervention/iterator.py](src/nnsight/intervention/iterator.py)
- [tests/test_interleaving.py](tests/test_interleaving.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



## Purpose and Scope

Multi-token generation in language models involves running multiple forward passes—one per generated token—in an autoregressive manner. This page covers:

- Using `model.generate()` instead of `model.trace()` for autoregressive generation.
- Iterating over individual generation steps using `tracer.iter[...]`, `tracer.all()`, and explicit step indices [src/nnsight/intervention/iterator.py:103-110]().
- The `Iterations` mechanism, mediator iteration pointers, and step occurrence tagging [src/nnsight/intervention/iterator.py:1-21]().
- Handling multi-token batching via `tracer.invoke()` and the `Batcher` system.
- Per-step interventions, streamer outputs, and common iteration pitfalls like outrunning the run or unbounded iteration deadlocks [docs/usage/generate.md:1-105](), [src/nnsight/intervention/iterator.py:65-81]().

Sources: [src/nnsight/intervention/iterator.py:1-21](), [src/nnsight/intervention/iterator.py:65-81](), [src/nnsight/intervention/iterator.py:103-110](), [docs/usage/generate.md:1-105]()

---

## Background: Why Generation Requires Special Handling

In autoregressive language generation, the model performs multiple forward passes:

```mermaid
graph LR
    Input["InputTextSpace(\"The Eiffel\")"] --> Pass1["LanguageModelGenerateForward<br/>[src/nnsight/modeling/transformers.py]"]
    Pass1 --> Pass2["AutoregressiveStep<br/>[src/nnsight/intervention/iterator.py]"]
    Pass2 --> Output["GeneratedTokenSequence<br/>(tracer.result)"]
```

**Title: Natural Language to Code Entity Bridge: Autoregressive Generation**

Each forward pass calls the same modules multiple times. This creates challenges for nnsight's intervention system:

| Conceptual Operation (Natural Language Space) | Code Entity Implementation (Code Entity Space) |
|---|---|
| Single Forward Pass | `model.trace(x)` via `Tracer` [src/nnsight/tracing/tracer.py]() |
| Autoregressive Generation | `model.generate(...)` via `TransformersModel` generation logic [src/nnsight/modeling/transformers.py]() |
| Per-Step Targeting | `tracer.iter[...]` via `Iterations` [src/nnsight/intervention/iterator.py:40-102]() |
| Step State Tracking | `mediator.iteration` pointer [src/nnsight/intervention/interleaver.py:98-101]() |

Sources: [src/nnsight/intervention/iterator.py:1-21](), [src/nnsight/intervention/iterator.py:40-102](), [src/nnsight/intervention/interleaver.py:98-101](), [docs/usage/generate.md:1-22]()

---

## Using `model.generate()`

The `generate()` context manager enables multi-token generation with interventions. It wraps the model's generation logic and provides access to each generation step.

### Basic Syntax

```python
with model.generate("The Eiffel Tower is in the city of", max_new_tokens=3) as tracer:
    ids = tracer.result.save()
```

```mermaid
graph TB
    UserCode["UserTraceBlock<br/>[docs/usage/generate.md:25]"] --> ModelGenerate["TransformersModel.generate<br/>[src/nnsight/modeling/transformers.py]"]
    ModelGenerate --> Interleaver["InterleaverMediator<br/>[src/nnsight/intervention/interleaver.py]"]
    Interleaver --> HFGenerate["PreTrainedModel.generate<br/>(HuggingFace Runtime)"]
    HFGenerate --> Streamer["StreamerOutputBridge<br/>[docs/usage/generate.md:60-72]"]
    Streamer --> TracerResult["tracer.result<br/>[docs/usage/generate.md:21-22]"]
```

**Title: Natural Language to Code Entity Bridge: Generation Data Flow**

Sources: [docs/usage/generate.md:1-50](), [docs/usage/generate.md:21-22](), [docs/usage/generate.md:60-72]()

---

## Iterating Over Generation Steps (`tracer.iter` and `tracer.all`)

The `tracer.iter` property returns an `Iterations` object that enables binding a stretch of trace body to a chosen range of occurrence steps [src/nnsight/intervention/iterator.py:40-102]().

### Canonical Patterns

```python
import nnsight
from nnsight.modeling.transformers import TransformersModel

model = TransformersModel("openai-community/gpt2", dispatch=True)

with model.generate("Hello", max_new_tokens=3, do_sample=False) as tracer:
    toks = nnsight.save([])
    for step in tracer.iter[:3]:                 # steps 0, 1, 2
        toks.append(model.lm_head.output[0, -1].argmax(dim=-1))
    ids = tracer.result.save()                   # final generated ids
```

`tracer.all()` is a direct shorthand for `tracer.iter[:]` (every step) [src/nnsight/intervention/iterator.py:111-120]():

```python
with model.generate("Hello", max_new_tokens=3, do_sample=False) as tracer:
    hidden = nnsight.save([])
    for step in tracer.all():                     # == tracer.iter[:]
        model.transformer.h[0].output[:] = 0   # zero-ablate layer 0 every step
        hidden.append(model.transformer.h[-1].output)
```

Sources: [src/nnsight/intervention/iterator.py:40-120](), [docs/usage/generate.md:60-72]()

---

## Iteration Patterns and Variations

The `Iterations` class supports multiple indexing forms via `__getitem__` [src/nnsight/intervention/iterator.py:103-110]():

| Subscript Key | Description | Implementation Details |
|---|---|---|
| `tracer.iter[:n]` | Bounded range from `0` to `n-1` | `start=0`, `stop=n` [src/nnsight/intervention/iterator.py:103-106]() |
| `tracer.iter[a:b]` | Bounded range from `a` to `b-1` | `start=a`, `stop=b` [src/nnsight/intervention/iterator.py:103-106]() |
| `tracer.iter[i]` | Specific single step `i` | `start=i`, `stop=i+1` [src/nnsight/intervention/iterator.py:109]() |
| `tracer.iter[[i,j,...]]` | Explicit list of occurrences | `steps=[i, j, ...]` [src/nnsight/intervention/iterator.py:107-108]() |
| `tracer.iter[:]` / `tracer.all()` | Open-ended execution | `stop=None` until run terminates [src/nnsight/intervention/iterator.py:111-120]() |

Sources: [src/nnsight/intervention/iterator.py:92-120](), [docs/usage/generate.md:65-71]()

---

## Iteration Pitfalls and Gotchas

### A Loop That Outruns the Run

A loop that asks for a step the run does not make is cut short. It emits a warning rather than raising an error [src/nnsight/intervention/iterator.py:65-81]():

```python
UserWarning: '...i3' was never reached: the loop asked for a step the run did not make, so it was cut short ...
```

When cut short, values saved inside the loop are kept, but statements placed *after* the loop do not run [src/nnsight/intervention/iterator.py:75-81](). To bind generation counts strictly, use `min_new_tokens=N` on transformers models [docs/usage/generate.md:57-58]().

### Open Loops and Dangling Mediators

An open-ended loop (`tracer.iter[:]` or `tracer.all()`) terminates when the model finishes generation, leaving a dangling request that is cleaned up by the interleaver [src/nnsight/intervention/iterator.py:65-71](). If an open loop contains no module reads or writes inside its body, it will never park on a request, causing the index generator to spin indefinitely.

Sources: [src/nnsight/intervention/iterator.py:65-81](), [docs/usage/generate.md:57-58]()

---

## Batched Generation with Invokers and Batcher

When combining multiple prompts during generation or single tracing blocks, `tracer.invoke(...)` blocks collect inputs into a shared batched forward pass via `Batcher`.

```python
with model.generate(["The Eiffel Tower is in", "Paris"], max_new_tokens=3, do_sample=False) as tracer:
    ids = tracer.result.save()
```

The `Batcher` assigns each invoke a `batch_group` row range and uses `Batcher.narrow` and `Batcher.widen` to scope activations and edits to individual prompts.

Sources: [docs/usage/generate.md:75-89]()

---

# Page: Sessions and Control Flow

# Sessions and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/barrier.md](docs/usage/barrier.md)
- [docs/usage/conditionals-and-loops.md](docs/usage/conditionals-and-loops.md)
- [docs/usage/invoke-and-batching.md](docs/usage/invoke-and-batching.md)
- [docs/usage/pipe.md](docs/usage/pipe.md)
- [docs/usage/session.md](docs/usage/session.md)
- [docs/usage/skip.md](docs/usage/skip.md)
- [docs/usage/stop-and-early-exit.md](docs/usage/stop-and-early-exit.md)

</details>



Sessions and control flow in `nnsight` handle multi-trace state persistence, standard Python logic execution over actual PyTorch tensors within trace greenlets, and early termination of forward passes [docs/usage/session.md:9-15](), [docs/usage/conditionals-and-loops.md:13-18](), [docs/usage/stop-and-early-exit.md:11-16]().

## Overview and Scope

This page covers the technical implementation and usage of:
- **Session contexts** (`model.session()`) for sharing variables across multiple trace executions without explicit `.save()` calls [docs/usage/session.md:9-15]().
- **Python control flow** (`if`, `for`, `while`) inside trace contexts, operating directly on unproxied `torch.Tensor` instances delivered via greenlet handoffs [docs/usage/conditionals-and-loops.md:11-15]().
- **Early exit and stopping mechanisms** (`tracer.stop()`) driven by `EarlyStopException` and handled by the interleaver layer [docs/usage/stop-and-early-exit.md:11-15]().

Sources: [docs/usage/session.md:9-15](), [docs/usage/conditionals-and-loops.md:13-18](), [docs/usage/stop-and-early-exit.md:13-16]()

---

## Sessions for Cross-Trace State

A session context groups multiple individual traces under a shared execution scope. While individual traces act as isolation boundaries where un-saved values are dropped, a session preserves local variables assigned during execution across subsequent traces within the block [docs/usage/session.md:9-15]().

### Architecture and Data Flow

When `model.session()` is invoked, it sets up an enclosing tracing context that captures and executes the block as Python code. Nested `model.trace(...)` calls execute sequentially within this shared scope [docs/usage/session.md:16-30]().

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Conceptual Execution Flow"]
        S1["User Code block inside model.session()"] --> T1["Trace 1: capture h0"]
        T1 --> T2["Trace 2: access h0 without .save()"]
    end

    subgraph CodeEntitySpace ["Code Entity Realization"]
        CS["TransformersModel.session()"] --> IT["InterleavingTracer"]
        IT --> M1["Mediator (Trace 1)"]
        M1 --> M2["Mediator (Trace 2)"]
    end

    NaturalLanguageSpace -.-> CodeEntitySpace
```
Sources: [docs/usage/session.md:16-30]()

### Cross-Trace Interventions

Variables defined or read in one trace can be directly referenced in subsequent traces inside the same session [docs/usage/session.md:11-15]():

```python
with model.session():
    with model.trace("First Prompt"):
        h0 = model.transformer.h[0].output       # Captured in session scope
    with model.trace("Second Prompt"):
        diff = (model.transformer.h[0].output - h0).abs().sum().save()
```

For remote workloads, `model.session(remote=True)` serializes the entire session body as a single payload, executing all nested traces in one server round-trip [docs/usage/session.md:76-88]().

Sources: [docs/usage/session.md:11-33](), [docs/usage/session.md:76-88]()

---

## Conditionals and Loops Inside Traces

Because `nnsight` executes trace bodies inside worker greenlets where `eproperty` lookups (such as `module.output`) block and return actual `torch.Tensor` instances, standard Python control constructs operate directly on real tensor values [docs/usage/conditionals-and-loops.md:11-15]().

### Conditional Execution on Activations

```python
with model.trace("Hello world"):
    hs = model.transformer.h[5].output
    if hs.norm(dim=-1).mean() > 10.0:     # a real 0-d tensor; Python calls __bool__
        model.transformer.h[6].output[:] = 0
```

Python evaluates `torch.all(...)` into a concrete boolean value within the greenlet thread, allowing standard branching without symbolic graph tracing nodes [docs/usage/conditionals-and-loops.md:11-18]().

Sources: [docs/usage/conditionals-and-loops.md:11-18](), [docs/usage/conditionals-and-loops.md:35-46]()

### Loops and Iteration

Loops can be used to iterate over modules or other Python iterables. However, loops cannot reorder module access within a single invoke; modules must be read in forward-pass order to avoid `OutOfOrderError` [docs/usage/conditionals-and-loops.md:35-38](). For iteration over generation steps, `tracer.iter[...]` should be used instead of Python `for` loops [docs/usage/conditionals-and-loops.md:39-40]().

```python
with model.trace("Hello world"):
    z = normalize(model.transformer.h[7].output).save()
    means = nnsight.save([model.transformer.h[i].output.mean() for i in range(8, 12)])
```

Sources: [docs/usage/conditionals-and-loops.md:35-46]()

---

## Early Stopping and `tracer.stop()`

`tracer.stop()` aborts the active forward pass at the current execution point. Modules and layers downstream of the current location are skipped entirely [docs/usage/stop-and-early-exit.md:11-16]().

### Execution Flow of Early Exit

```mermaid
sequenceDiagram
    participant User as "Worker Greenlet (Mediator)"
    participant Interleaver as "Interleaver"
    participant Model as "PyTorch Forward Pass"

    User->>Interleaver: tracer.stop()
    Interleaver->>Interleaver: Mediator.stop()
    Interleaver->>Model: Raise EarlyStopException
    Note over Model: Forward pass halts immediately
    Model->>Interleaver: Exception propagates
    Interleaver->>Interleaver: Interleaver.__exit__ swallows EarlyStopException
    Interleaver-->>User: Trace exits cleanly
```

Sources: [src/nnsight/intervention/tracer.py](), [src/nnsight/intervention/interleaver.py]()

### Usage and Considerations

- **Save before stopping**: Statements following `tracer.stop()` within the same code block are unreachable. Values that need to be preserved must be saved prior to calling `tracer.stop()` [docs/usage/stop-and-early-exit.md:25-32]().
- **Exception handling**: `EarlyStopException` is a control-flow mechanism, not a runtime error. It is caught and swallowed by the interleaver context manager [docs/usage/stop-and-early-exit.md:11-16]().
- **Impact on batching**: A `stop()` in one invoke ends the entire batch for all invokes. All invokes will record the step at which the stop occurred, but subsequent steps will not run [docs/usage/stop-and-early-exit.md:66-89]().
- **`tracer.result` and `stop()`**: `tracer.result` is served when the call returns, meaning the worker parks until the whole pass has run. If `tracer.result.save()` is placed before `tracer.stop()`, it defeats the stop as the `stop()` will only fire after the full forward pass completes [docs/usage/stop-and-early-exit.md:107-119]().

```python
with model.trace("Hello world") as tracer:
    h0 = model.transformer.h[0].output.save()  # Save before stopping
    tracer.stop()
# Layers 1 through N never execute
```

Sources: [docs/usage/stop-and-early-exit.md:11-19](), [docs/usage/stop-and-early-exit.md:25-32](), [docs/usage/stop-and-early-exit.md:66-89](), [docs/usage/stop-and-early-exit.md:107-119]()

---
Sources: [docs/usage/session.md](), [docs/usage/conditionals-and-loops.md](), [docs/usage/stop-and-early-exit.md](), [src/nnsight/intervention/interleaver.py](), [src/nnsight/intervention/tracer.py]()

---

# Page: Caching Activations

# Caching Activations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/cache.md](docs/usage/cache.md)
- [src/nnsight/intervention/cache.py](src/nnsight/intervention/cache.py)

</details>





This section covers the caching subsystem in NNsight, implemented via `tracer.cache()` [src/nnsight/intervention/tracer.py:41](), `Cache`, `Entry`, and `CacheView` [src/nnsight/intervention/cache.py:34-171](). For reading single module outputs without automatic accumulation, see [Accessing Activations](4.1). For caching across generation loops, see [Multi-Token Generation](4.5).

---

## Purpose and Scope

The activation cache system provides automated collection of module outputs and inputs during a forward pass or generation trace. Because the interleaver routes all module interactions through observation points, the cache acts as a post-intervention observer [src/nnsight/intervention/cache.py:13-16](). It allows you to:
- Capture activations from all or a subset of modules simultaneously [docs/usage/cache.md:25-26]().
- Automatically accumulate entries across multiple visits (such as multi-token generation steps) [docs/usage/cache.md:70-72]().
- Automatically apply storage transforms like device placement, dtype conversion, and gradient detachment [src/nnsight/intervention/cache.py:77-82]().

Sources: [src/nnsight/intervention/cache.py:1-19](), [src/nnsight/intervention/tracer.py:41](), [docs/usage/cache.md:25-26](), [docs/usage/cache.md:70-72]()

---

## Basic Usage and Canonical Pattern

To capture activations across a trace, invoke `tracer.cache()` inside a `model.trace()` context [docs/usage/cache.md:24-25]().

```python
from nnsight.modeling.transformers import TransformersModel

model = TransformersModel("openai-community/gpt2", dispatch=True)

with model.trace("The Eiffel Tower is in") as tracer:
    cache = tracer.cache(modules=[model.transformer.h[0], "model.lm_head"])

cache["model.transformer.h.0"].output              # by path: a tensor
cache.transformer.h[0].output                      # or by navigating the tree
```
`modules=` takes Envoy objects or path strings; `None` caches every module. Renamed modules work in both path and tree access [docs/usage/cache.md:31-39]().

Sources: [src/nnsight/intervention/cache.py:5-12](), [docs/usage/cache.md:24-39]()

---

## Core Classes and Implementation

The caching mechanism relies on core classes defined in `src/nnsight/intervention/cache.py`:

1.  **`Entry`**: Represents a single visit to a module, holding `.output` and/or `.inputs` (`(args, kwargs)`), along with a convenience `.input` property returning the first argument [src/nnsight/intervention/cache.py:35-56]().
2.  **`Cache`**: Records selected modules' activations as the run reaches them. It is created by `tracer.cache()` and registered on the calling mediator. It observes values post-intervention and stores them in `entries` (a dictionary mapping module paths to lists of `Entry` objects) [src/nnsight/intervention/cache.py:58-100]().
3.  **`CacheView`**: Provides attribute-style and dictionary-style navigation over recorded entries, integrating with the model's Envoy tree for alias and index resolution [src/nnsight/intervention/cache.py:16-18]() [src/nnsight/intervention/cache.py:67-68]().

Sources: [src/nnsight/intervention/cache.py:34-171]()

---

## Cache Configuration and Memory Management

When calling `tracer.cache()`, several configuration parameters govern what is recorded and how tensors are transformed [src/nnsight/intervention/cache.py:73-83]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `modules` | `None` | List of `Envoy` objects or path strings to cache; `None` caches every module in the tree [src/nnsight/intervention/cache.py:76](). |
| `device` | `torch.device("cpu")` | Target device for captured tensors [src/nnsight/intervention/cache.py:77](). |
| `dtype` | `None` | Optional dtype conversion [src/nnsight/intervention/cache.py:78](). |
| `detach` | `True` | Detaches tensors from the computation graph [src/nnsight/intervention/cache.py:79](). |
| `include_output` | `True` | Whether to cache module outputs [src/nnsight/intervention/cache.py:80](). |
| `include_inputs` | `False` | Whether to cache module inputs [src/nnsight/intervention/cache.py:81](). |
| `non_blocking` | `False` | Performs asynchronous host-device transfers if `True` (requires manual synchronization) [src/nnsight/intervention/cache.py:82](), [docs/usage/cache.md:65-68](). |

**Important Considerations:**
- `include_inputs=True` can pin the live KV cache, leading to increased GPU memory usage. It's recommended to leave it `False` unless specific inputs are needed [docs/usage/cache.md:59-64]().
- `non_blocking=True` is unsafe without explicit synchronization (e.g., `torch.cuda.synchronize()`) as reads might occur before copies are complete [docs/usage/cache.md:65-68]().
- Declaring `tracer.cache()` *before* reading or modifying a model value is crucial to avoid `ValueError` [docs/usage/cache.md:148-151]().
- A kept cache maintains a reference to the model, preventing its weights from being freed. To release the model's memory while retaining the cache, set `cache._cache.model = None` [docs/usage/cache.md:152-159]().
- For gradient-related tasks, `detach=False` and `device=None` are necessary to keep the graph alive, but this increases memory consumption [docs/usage/cache.md:106-109]().

Sources: [src/nnsight/intervention/cache.py:73-109](), [docs/usage/cache.md:43-68](), [docs/usage/cache.md:106-109](), [docs/usage/cache.md:148-159]()

---

## Caching Across Generation Steps

When a module is visited multiple times across generation steps (e.g., in a `model.generate()` loop), the cache accumulates an `Entry` for each visit [docs/usage/cache.md:70-72]().

```python
with model.generate("Hello", max_new_tokens=3, do_sample=False) as tracer:
    cache = tracer.cache(modules=[model.transformer.h[-1]])

len(cache["model.transformer.h.11"])            # 3 (one per step)
cache["model.transformer.h.11"].output[0]       # step 0's tensor
```
- **Single Visit**: Accessing `cache[path].output` returns the tensor directly.
- **Multiple Visits**: Accessing `cache[path].output` returns a `list` of tensors, one per generation step. Index the value (`.output[i]`); the view itself is not subscriptable by visit [docs/usage/cache.md:70-72]().

Sources: [src/nnsight/intervention/cache.py:38-40](), [docs/usage/cache.md:70-72]()

---

## Cache and Interventions

The cache observes values *after* interventions have been applied. This means if you modify a module's output within a trace, the cached value will reflect that modification [docs/usage/cache.md:87-88]().

```python
with model.trace("Hello") as tracer:
    cache = tracer.cache()
    model.transformer.h[0].output[:] = 0

(cache["model.transformer.h.0"].output == 0).all()   # True
```

Sources: [docs/usage/cache.md:87-88]()

---

## Caching Inside an Invoke

When `tracer.cache()` is used within `tracer.invoke(...)`, it records only the rows corresponding to that invoke. The cached tensors will be at the *whole batch's padded length*, without explicit markers for padding. It's important to mask before reducing over the sequence axis or index from the right (`[:, -1]`) [docs/usage/cache.md:97-101](). To capture the entire batch, open the cache in an empty `tracer.invoke()` [docs/usage/cache.md:101-102]().

Sources: [docs/usage/cache.md:97-102]()

---

## Gradients Through a Cache

To enable gradient computation through cached activations, set `detach=False` and `device=None` when calling `tracer.cache()` [docs/usage/cache.md:106-109](). This keeps the computation graph alive for the cached tensors.

```python
with model.trace("the cat") as tracer:
    cache = tracer.cache(modules=[model.transformer.h[0]], detach=False, device=None)

cache["model.transformer.h.0"].output.sum().backward()   # fills model .grad
```
Note that `model.generate()` typically produces no gradients due to `@torch.no_grad()` decoration [docs/usage/cache.md:160-161](). A frozen model also produces no gradients.

Sources: [docs/usage/cache.md:106-109](), [docs/usage/cache.md:160-161]()

---

## Modules Called Ad Hoc

Modules called directly within a trace (e.g., an adapter or SAE) will only appear in the cache if called with `hook=True` [docs/usage/cache.md:120-131](). This ensures the interleaver observes their execution.

```python
with model.trace("The Eiffel Tower is in") as tracer:
    cache = tracer.cache()
    acts = model.transformer.h[9].output
    model.transformer.h[9].output = model.transformer.h[9].adapter(acts, hook=True)

"model.transformer.h.9.adapter" in cache.keys()          # True; False without hook=True
```

Sources: [docs/usage/cache.md:120-131]()

---

## Saving a Cache to Disk

A `CacheView` can be pickled without the model, allowing `torch.save` and `torch.load` to store and retrieve the cached data without dragging along model weights [docs/usage/cache.md:134-137]().

```python
back = torch.load(path, weights_only=False)
back["model.transformer.h.0"].output       # works
back._cache.model = model                  # re-attach, then:
back.transformer.h[0].output               # works
```
Path-based access works on a loaded view, but tree navigation requires re-attaching the model by setting `back._cache.model = model` [docs/usage/cache.md:137-145]().

Sources: [docs/usage/cache.md:134-145]()

---

## Architecture and Data Flow

The following diagrams illustrate how user requests for caching interact with the `InterleavingTracer`, `Cache`, and `Mediator` components, bridging Natural Language Space to Code Entity Space.

### Diagram: Natural Language Space to Code Entity Space: Cache Setup

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCacheReq["User requests cache via tracer.cache()"]
        ModelRun["Model forward execution"]
    end
    
    subgraph "Code Entity Space"
        InterleavingTracer["InterleavingTracer (src/nnsight/intervention/tracer.py)"/.cache()/]
        CacheClass["Cache (src/nnsight/intervention/cache.py)"]
        Mediator["Mediator (src/nnsight/intervention/interleaver.py)"]
        
        UserCacheReq --> InterleavingTracer
        InterleavingTracer -- "Calls Cache.__init__()" --> CacheClass
        CacheClass -- "Registers subscriptions via Cache.subscriptions()" --> Mediator
        ModelRun -- "Triggers observation via Mediator.handle()" --> Mediator
    end
```
Sources: [src/nnsight/intervention/cache.py:58-100](), [src/nnsight/intervention/cache.py:146-159](), [src/nnsight/intervention/tracer.py:41]()

### Diagram: Natural Language Space to Code Entity Space: Data Observation & Inspection

```mermaid
graph TB
    subgraph "Natural Language Space"
        InspectCache["User accesses cache.transformer.h[0].output"]
    end
    
    subgraph "Code Entity Space"
        Mediator["Mediator (src/nnsight/intervention/interleaver.py)"]
        CacheClass["Cache (src/nnsight/intervention/cache.py)"]
        CacheView["CacheView (src/nnsight/intervention/cache.py)"]
        CacheEntry["Entry (src/nnsight/intervention/cache.py)"]
        
        Mediator -- "Feeds values to Cache.observe()" --> CacheClass
        CacheClass -- "Stores Entry objects in entries dict" --> CacheView
        CacheView -- "Contains" --> CacheEntry
        InspectCache --> CacheView
    end
```
Sources: [src/nnsight/intervention/cache.py:58-100](), [src/nnsight/intervention/cache.py:160-171](), [src/nnsight/intervention/tracer.py:41]()

### Diagram: Cache Data Flow Sequence

```mermaid
sequenceDiagram
    participant User
    participant Tracer as InterleavingTracer
    participant Cache as Cache
    participant Med as Mediator
    
    User->>Tracer: tracer.cache(modules=...)
    Tracer->>Cache: __init__(model, modules, device, dtype, ...)
    Cache->>Med: Subscribes locations via subscriptions()
    
    Note over Med,Cache: Model execution passes through interleaver
    Med->>Cache: observe(location, value)
    activate Cache
    Cache->>Cache: _select(location) filter & validate [src/nnsight/intervention/cache.py:110-132]()
    Cache->>Cache: Apply device/dtype/detach transforms [src/nnsight/intervention/cache.py:160-165]()
    Cache->>Cache: Append Entry(output, inputs) to entries[path] [src/nnsight/intervention/cache.py:166-169]()
    deactivate Cache
    
    User->>Cache: cache["model.transformer.h.0"].output
    Cache-->>User: Unwrapped tensor or list of tensors
```
Sources: [src/nnsight/intervention/cache.py:58-169](), [src/nnsight/intervention/tracer.py:41]()

---

# Page: Skip, Edit, and Persistent Modifications

# Skip, Edit, and Persistent Modifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/backward-and-grad.md](docs/usage/backward-and-grad.md)
- [docs/usage/conditionals-and-loops.md](docs/usage/conditionals-and-loops.md)
- [docs/usage/edit.md](docs/usage/edit.md)
- [docs/usage/pipe.md](docs/usage/pipe.md)
- [docs/usage/skip.md](docs/usage/skip.md)
- [docs/usage/stop-and-early-exit.md](docs/usage/stop-and-early-exit.md)
- [src/nnsight/intervention/editing.py](src/nnsight/intervention/editing.py)
- [src/nnsight/modeling/processing.py](src/nnsight/modeling/processing.py)
- [tests/test_editing.py](tests/test_editing.py)
- [tests/test_vlm.py](tests/test_vlm.py)

</details>



This page details the mechanisms in `nnsight` for bypassing model components and creating persistent interventions. It covers `module.skip()` to bypass forward computations, `model.edit()` for permanent modifications, and the underlying architecture involving `EditingTracer`, `envoy._edits`, and export/import workflows.

---

## Module Skipping (`module.skip()`)

The `.skip(replacement)` method allows users to bypass the forward computation of a specific module or source operation during a trace [docs/usage/skip.md:13-16](). When a module is skipped, its `forward` method is not executed; instead, the provided `replacement` tensor or value is substituted as its output.

### Mechanics and Implementation
1.  **Request Registration**: When `.skip()` is called on an `Envoy` [src/nnsight/intervention/envoy.py]() or operation envoy [src/nnsight/intervention/source.py](), it registers a skip directive with the active `Interleaver`.
2.  **Execution Bypass**: During forward execution, the interleaving controller intercepts the target module, checks for a pending skip record, injects the replacement value, and bypasses the module's native `forward` call [docs/usage/skip.md:13-16]().
3.  **Pass-Through Variant**: Skipping a module with its own input (`model.fc1.skip(model.fc1.input)`) turns the module into a residual pass-through [docs/usage/skip.md:46-56]().
4.  **vLLM Limitation**: Note that `.skip()` is largely unsupported in vLLM environments due to the complexities of ensuring consistent skipping across all rows of an engine step, which can lead to engine failures [docs/usage/skip.md:19-21]().

### Diagram: Natural Language Space to Code Entity Space — Skip Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BypassModuleForward"] --> B["ProvideReplacementTensor"]
    end

    subgraph "CodeEntitySpace"
        C["Envoy.skip()"] --> D["Interleaver"]
        D --> E["InterleavingTracer"]
        E --> F["ModuleForwardBypass"]
    end

    A -.-> C
    B -.-> C
```
*Sources:* [docs/usage/skip.md:13-21](), [src/nnsight/intervention/envoy.py]()

---

## Persistent Modifications with `model.edit()`

While standard `model.trace()` calls create temporary interventions that disappear after the context exits, `model.edit()` allows users to define interventions that persist and apply automatically to all future traces, generations, and pipelines on that model instance [src/nnsight/intervention/editing.py:3-6]().

### Inplace vs. Non-Inplace Editing
`model.edit()` supports two modes governed by the `inplace` parameter [src/nnsight/intervention/editing.py:85-86]():
-   **`inplace=False` (Default)**: Creates a shallow copy of the envoy via `envoy._shallow_copy()`, leaving the original model clean and returning both an `EditingTracer` and the edited envoy `(tracer, edited)` [src/nnsight/intervention/editing.py:91-92](), [src/nnsight/intervention/editing.py:110-114]().
-   **`inplace=True`**: Modifies the target envoy directly and binds only the tracer `tracer` [src/nnsight/intervention/editing.py:93-94](), [src/nnsight/intervention/editing.py:110-114]().

### Diagram: Natural Language Space to Code Entity Space — Editing Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RecordPermanentIntervention"] --> B["StoreOnModelEnvoy"]
    end

    subgraph "CodeEntitySpace"
        C["Envoy.edit()"] --> D["EditingTracer"]
        D --> E["EditingTracer.execute()"]
        E --> F["Envoy._edits.append()"]
        F --> G["Envoy.interleave()"]
    end

    A -.-> C
    B -.-> F
```
*Sources:* [src/nnsight/intervention/editing.py:3-6](), [src/nnsight/intervention/editing.py:56-141]()

---

## Technical Details: `EditingTracer`

The `EditingTracer` class manages the capture and storage of persistent edits [src/nnsight/intervention/editing.py:56-75]().

### Key Classes and Methods
-   **`EditingTracer.__init__`**: Initializes the tracer with the target `Envoy`, handling optional shallow-copying when `inplace=False` [src/nnsight/intervention/editing.py:77-94]().
-   **`EditingTracer.__enter__`**: Captures the intervention block using frame inspection while maintaining compatibility with iteration APIs (`tracer.iter`) [src/nnsight/intervention/editing.py:96-121]().
-   **`EditingTracer.execute`**: Overrides standard execution. Instead of running the captured block against a live forward pass, it wraps the compiled code and scope into a `Mediator` and appends it to `envoy._edits` [src/nnsight/intervention/editing.py:123-141]():

```python
self.envoy._edits.append(
    Mediator(
        code,
        self.info.frame.f_globals,
        dict(self.info.frame.f_locals),
        copy=True,
        node=self.node,
    )
)
```[src/nnsight/intervention/editing.py:133-141]()

### Clearing Edits
Stored edits can be dropped from an envoy by invoking `model.clear_edits()`, which resets `envoy._edits = []`.

*Sources:* [src/nnsight/intervention/editing.py:56-141]()

---

## Exporting, Importing, and Remote Execution of Edits

Because edits are stored as `Mediator` objects containing compiled code blocks and captured scopes, they integrate seamlessly with NNsight's serialization and remote execution subsystems (such as NDIF backends).

1.  **Serialization**: When an edited model or request is serialized, the `_edits` list is serialized alongside the model state.
2.  **Remote Replay**: When executed via remote backends or `LocalSimulationBackend`, the restored `Mediator` objects are pre-pended to the execution queue during `Envoy.interleave`, ensuring identical semantics between local and remote environments [src/nnsight/intervention/editing.py:133-141]().

*Sources:* [src/nnsight/intervention/editing.py:56-141]()

---

# Page: Pipelines: pipe() and scan()

# Pipelines: pipe() and scan()

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models/transformers-model.md](docs/models/transformers-model.md)
- [docs/usage/access-and-modify.md](docs/usage/access-and-modify.md)
- [docs/usage/iteration.md](docs/usage/iteration.md)
- [docs/usage/save.md](docs/usage/save.md)
- [docs/usage/scan.md](docs/usage/scan.md)
- [docs/usage/trace.md](docs/usage/trace.md)
- [src/nnsight/modeling/transformers.py](src/nnsight/modeling/transformers.py)
- [tests/test_language.py](tests/test_language.py)

</details>



This page covers two complementary `TransformersModel` entrypoints: `model.pipe()` runs a HuggingFace task pipeline end-to-end, while `model.scan()` validates shape- and metadata-dependent trace logic using fake tensors rather than real tensor data. [src/nnsight/modeling/transformers.py:23-46](), [docs/usage/scan.md:9-11]()

Sources: [src/nnsight/modeling/transformers.py:23-46](), [docs/usage/scan.md:9-11]()

---

## 1. End-to-End Task Execution via `model.pipe()`

`TransformersModel.pipe()` runs the task’s full HuggingFace pipeline rather than only a model forward pass. The pipeline supplies task-specific preprocessing and postprocessing; its input contract and output format therefore depend on the selected task. By contrast, `trace()` assembles inputs for one forward pass, and `generate()` generates through the model and returns token IDs. [src/nnsight/modeling/transformers.py:23-33]()

For each invoke, the task pipeline preprocesses its input. Pipeline parameters are split between preprocessing and forward-call parameters by the task’s `_sanitize_parameters`; encoded inputs from multiple invokes are padded together through `processing.collate`. Padding direction follows the model architecture: causal models left-pad and derive `position_ids` from the attention mask, while encoder and encoder-decoder models right-pad. [src/nnsight/modeling/transformers.py:16-21]()

A pipeline task may also split a single input into several encodings. The implementation treats these chunks as rows of the trace’s one forward, in task-yielded order; a chunked invoke is treated as a whole batch and cannot be batched against another invoke. The module documentation names token classification, zero-shot classification, and automatic speech recognition as examples of chunked tasks. [src/nnsight/modeling/transformers.py:38-46]()

### Pipeline Data Flow and Execution Mechanics

The diagram maps user-facing pipeline behavior to the relevant implementation names. The provided implementation excerpt establishes the preprocessing, collation, and distinction between `pipe()`, `trace()`, and `generate()`; it does not expose the full `pipe()` call path or the internal tracer classes. [src/nnsight/modeling/transformers.py:16-33]()

**Diagram: `model.pipe()` from task input to pipeline output**

```mermaid
graph TD
    UserInput["Task input accepted by the HuggingFace pipeline"] --> ModelPipe["TransformersModel.pipe()"]
    ModelPipe --> TaskPreprocess["Task pipeline preprocess"]
    TaskPreprocess --> Sanitize["Pipeline _sanitize_parameters"]
    Sanitize --> Collate["processing.collate"]
    Collate --> ModelForward["Model forward execution"]
    ModelForward --> TaskPostprocess["Task pipeline postprocess"]
    TaskPostprocess --> PipelineOutput["Task-specific pipeline output"]
```

Sources: [src/nnsight/modeling/transformers.py:16-33]()

### Inputs, Batching, and Task Boundaries

| Concern | `pipe()` behavior |
|---|---|
| Input contract | Accepts what the selected task pipeline accepts, because the pipeline preprocesses its own input. [src/nnsight/modeling/transformers.py:30-32]() |
| Output contract | Returns what the pipeline postprocesses, such as decoded text or labels. [src/nnsight/modeling/transformers.py:30-32]() |
| Per-invoke processing | Uses the task’s `preprocess` and `_sanitize_parameters`. [src/nnsight/modeling/transformers.py:16-18]() |
| Collation | Pads per-invoke encodings together with `processing.collate`. [src/nnsight/modeling/transformers.py:16-18]() |
| Padding side | Left for causal models; right for encoders and encoder-decoders. [src/nnsight/modeling/transformers.py:19-21]() |
| Unbatchable inputs | A lone raw feature tensor or multimodal encoding can pass directly to the model; batching several such inputs is refused. [src/nnsight/modeling/transformers.py:34-36]() |
| Chunked tasks | A chunked input becomes rows in one forward; batching that invoke with another invoke is refused. [src/nnsight/modeling/transformers.py:38-46]() |

Sources: [src/nnsight/modeling/transformers.py:16-21](), [src/nnsight/modeling/transformers.py:23-46]()

---

## 2. Shape and Metadata Validation via `model.scan()`

`model.scan()` runs a tracing context under PyTorch’s `FakeTensorMode`. Fake tensors carry shape and dtype without tensor data, so the scan can validate shape-dependent logic and catch errors such as out-of-range indexing or shape mismatches without running real kernels. A scan does not dispatch the model, so it can be used with a meta-loaded model without loading weights. [docs/usage/scan.md:9-11]()

The scan supports trace-style access, including `.output`, `.input`, `tracer.invoke`, and `tracer.cache`. Values intended to leave the context must still be saved with `.save()` or `nnsight.save(...)`; for example, save a shape-derived integer with `nnsight.save(...)` and a fake activation with `.save()`. [docs/usage/scan.md:9-11]()

### Execution Mechanics under `FakeTensorMode`

This diagram distinguishes the observable behavior documented for `scan()` from internal implementation details not shown in the provided source excerpt. In particular, the supplied material does not include the definitions of `ScanningTracer`, `Meta.interleave`, or their call sites, so this page does not assert a specific internal dispatch sequence. [docs/usage/scan.md:9-11]()

**Diagram: `model.scan()` from validation request to fake activation**

```mermaid
graph TD
    ValidationRequest["Inspect shapes or test shape-dependent trace logic"] --> ModelScan["model.scan(input)"]
    ModelScan --> FakeTensorMode["PyTorch FakeTensorMode"]
    FakeTensorMode --> NoRealData["Fake tensors: shape and dtype, no data"]
    NoRealData --> NoRealKernels["No real tensor kernels run"]
    ModelScan --> NoDispatch["Model is not dispatched"]
    NoRealData --> SavedMetadata["Save shape-derived metadata or fake activations"]
```

Sources: [docs/usage/scan.md:9-11]()

### What a Scan Can and Cannot Validate

A scan is suited to checks based on shapes and dtypes. It cannot establish that a real activation has particular values: content-dependent branching on fake tensors raises a data-dependent guard error. Fake tensors saved from a scan remain fake after the context, so their shapes can still be inspected, but they should not be treated as real activation data. [docs/usage/scan.md:33-71]()

| Scan can help validate | Scan does not establish |
|---|---|
| Shape-dependent indexing and operations. [docs/usage/scan.md:9-11]() | Whether tensor contents satisfy a condition. [docs/usage/scan.md:59-67]() |
| Shape and dtype metadata from fake activations. [docs/usage/scan.md:9-11]() | Whether a saved fake tensor contains usable real values. [docs/usage/scan.md:69-71]() |
| Some indexing and shape-mismatch errors before a real run. [docs/usage/scan.md:9-11]() | Device compatibility in every undispatched-model case; the documented example of a real CPU tensor combined with a meta-model fake activation passes scanning but fails during a real trace. [docs/usage/scan.md:37-47]() |
| Trace-style access and saved results. [docs/usage/scan.md:9-11]() | Whether every operation is supported by a fake or meta kernel; some operations raise during scanning. [docs/usage/scan.md:73-75]() |

Sources: [docs/usage/scan.md:9-11](), [docs/usage/scan.md:33-75]()

### Saving Scan Results

Values assigned inside a tracing context do not escape unless saved. Use `.save()` or `nnsight.save(...)` for values needed after the scan; use `nnsight.save(...)` for plain Python values such as integers, and save metadata rather than fake tensors when only the metadata is needed. [docs/usage/scan.md:13-29](), [docs/usage/save.md:9-13](), [docs/usage/scan.md:69-71]()

Sources: [docs/usage/scan.md:13-29](), [docs/usage/scan.md:69-71](), [docs/usage/save.md:9-13]()

---

## 3. Comparison of Tracing Modalities

`trace()`, `generate()`, and `pipe()` are real model execution paths with different input and output contracts. `scan()` is a validation path that uses fake tensors and does not dispatch the model. [src/nnsight/modeling/transformers.py:23-33](), [docs/usage/scan.md:9-11]()

| Method | Execution purpose | Input/output distinction | Primary use |
|---|---|---|---|
| `model.trace(...)` | Runs one forward. [src/nnsight/modeling/transformers.py:23-26]() | Input is assembled for the model; it accepts inputs the model accepts. [src/nnsight/modeling/transformers.py:23-26]() | Intervene on or inspect a single forward. [src/nnsight/modeling/transformers.py:23-26]() |
| `model.generate(...)` | Generates through the model. [src/nnsight/modeling/transformers.py:27-29]() | Takes forward-style inputs and returns token IDs. [src/nnsight/modeling/transformers.py:27-29]() | Generation through the checkpoint’s model settings. [src/nnsight/modeling/transformers.py:27-29]() |
| `model.pipe(...)` | Runs the whole task pipeline. [src/nnsight/modeling/transformers.py:30-33]() | Accepts pipeline inputs and returns pipeline-postprocessed outputs. [src/nnsight/modeling/transformers.py:30-33]() | End-to-end task inference with task preprocessing and postprocessing. [src/nnsight/modeling/transformers.py:16-18](), [src/nnsight/modeling/transformers.py:30-33]() |
| `model.scan(...)` | Runs validation under `FakeTensorMode` without dispatching the model. [docs/usage/scan.md:9-11]() | Produces fake activations carrying shape and dtype, without real data. [docs/usage/scan.md:9-11]() | Check shape- and metadata-dependent logic before a real run. [docs/usage/scan.md:9-11]() |

Sources: [src/nnsight/modeling/transformers.py:23-33](), [docs/usage/scan.md:9-11]()

---

# Page: Model Integrations

# Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/backends.md](docs/developing/backends.md)
- [docs/models/diffusion-model.md](docs/models/diffusion-model.md)
- [docs/models/index.md](docs/models/index.md)
- [docs/models/language-model.md](docs/models/language-model.md)
- [docs/models/nnsight-base.md](docs/models/nnsight-base.md)
- [docs/models/vision-language-model.md](docs/models/vision-language-model.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [src/nnsight/modeling/huggingface.py](src/nnsight/modeling/huggingface.py)
- [src/nnsight/modeling/mixins/remotable.py](src/nnsight/modeling/mixins/remotable.py)

</details>



## Purpose and Scope

This page provides an overview of the concrete model wrappers shipped with NNsight, including HuggingFace transformers, diffusion pipelines, vLLM runtimes, and tensor-parallel distributed configurations. NNsight wraps native model architectures to harmonize input preprocessing, batching, and device placement while exposing a unified tracing and intervention interface.

For deep technical details, implementation specifics, and advanced usage patterns, consult the respective child pages linked below.

---

## 5.1. TransformersModel and LanguageModel

`TransformersModel` is the primary wrapper for any HuggingFace `transformers` model [docs/models/index.md:20](). It leverages `transformers.pipeline` under the hood to manage task inference, preprocessors (tokenizers, image processors, feature extractors, and processors), chat templates, padding, and batch collation [src/nnsight/modeling/transformers.py:8-18](). It supports a variety of inference tasks, PEFT/LoRA adapter injection (`peft=<repo_id>`), opaque or chunked inputs, and streaming [docs/models/transformers-model.md:68-85]().

`LanguageModel` and `VisionLanguageModel` are maintained as thin, deprecated aliases that pin `task="text-generation"` and `task="image-text-to-text"` respectively, emitting an `NNsightDeprecationWarning` upon construction [docs/models/language-model.md:11-13](), [docs/models/vision-language-model.md:11-13]().

### TransformersModel Architecture Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Dataset"]
        TaskInference["Task Inference (text-generation, etc.)"]
    end

    subgraph "Code Entity Space"
        TM["TransformersModel (src/nnsight/modeling/transformers.py)"]
        Pipe["transformers.pipeline"]
        Enc["Preprocessors (Tokenizer / Processor)"]
        HF["HuggingFaceModel (src/nnsight/modeling/huggingface.py)"]
    end

    UserPrompt --> TM
    TM --> TaskInference
    TaskInference --> Pipe
    Pipe --> Enc
    Enc --> HF
```

Sources: [src/nnsight/modeling/transformers.py:8-21](), [docs/models/index.md:20](), [docs/models/language-model.md:11-14](), [docs/models/vision-language-model.md:11-14]()

For details, see [TransformersModel and LanguageModel](#5.1).

---

## 5.2. Diffusion Models

`DiffusionModel` adapts `diffusers` pipelines (such as Stable Diffusion, Flux, DiT, and SDXL) for NNsight tracing [docs/models/diffusion-model.md:11-13](). It coordinates complex iterative denoising loops, classifier-free guidance batch layouts, and multi-component sub-modules (UNet, text encoders, VAE) through specialized pipeline modules (`_PipelineModule` and `DiffusionBatcher`) [src/nnsight/modeling/diffusion.py:1-50](). It automatically infers pipeline architectures and constructs lazy meta pipelines on initialization [docs/models/diffusion-model.md:29-31]().

Sources: [src/nnsight/modeling/diffusion.py:1-50](), [docs/models/diffusion-model.md:11-13](), [docs/models/diffusion-model.md:29-31]()

For details, see [Diffusion Models](#5.2).

---

## 5.3. Lazy Loading, Meta Tensors, and Quantization

NNsight supports lightweight model initialization via `dispatch=False`, which builds the model architecture on the `meta` device using `MetaMixin` and `MetaDevice` torch function modes without allocating real memory for weights [docs/models/diffusion-model.md:31-32](). Real weights can be loaded on demand via `model.dispatch()` [docs/models/diffusion-model.md:122]().

Quantization formats (such as 4-bit `nf4`, `int8`, and `fp8` via bitsandbytes or transformers) are integrated directly into the `dtype` parameter [docs/models/quantization.md:13-17](). The quantization subsystem resolves load arguments (`resolve_load_kwargs`) to map names to quantizer configs while keeping computation dtypes and activation structures consistent [src/nnsight/modeling/quantization.py:70-80](), [tests/test_quantization.py:98-107]().

### Lazy Loading and Quantization Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        LoadRequest["User Initialization (dispatch=False, dtype='nf4')"]
        Sizing["Checkpoint Sizing & Footprint Estimates"]
    end

    subgraph "Code Entity Space"
        Meta["MetaMixin (src/nnsight/modeling/mixins/meta.py)"]
        Quant["quantization.py / resolve_load_kwargs (src/nnsight/modeling/quantization.py)"]
        bnb["BitsAndBytesConfig / FineGrainedFP8Config"]
        Dispatch["TransformersModel.dispatch()"]
    end

    LoadRequest --> Meta
    LoadRequest --> Quant
    Quant --> bnb
    Meta --> Sizing
    Dispatch -->|"Load Real Weights"| RealModel["Dispatched torch.nn.Module"]
```

Sources: [src/nnsight/modeling/quantization.py:70-80](), [src/nnsight/modeling/mixins/remotable.py:10-38](), [tests/test_quantization.py:98-107](), [docs/models/quantization.md:13-17](), [docs/models/diffusion-model.md:31-32](), [docs/models/diffusion-model.md:122]()

For details, see [Lazy Loading, Meta Tensors, and Quantization](#5.3).

---

## 5.4. Tensor Parallelism and Fragments

For models exceeding the memory capacity of a single GPU, NNsight provides a tensor parallelism subsystem (`modeling/tp`) compatible with `transformers` distributed configurations (`DistributedConfig(tp_size=N)`) [docs/models/index.md:34-35](). This subsystem manages sharding plans and tensor parallel envoys.

To ensure that user interventions operate on un-sharded, complete tensors rather than fragmented slices, `Fragments` automatically performs gather and split operations around sharded layers [src/nnsight/modeling/tp/fragments.py:1-40](). A CPU gloo test harness validates distributed behavior across multiple local processes [tests/test_quantization.py:10-11]().

Sources: [src/nnsight/modeling/tp/fragments.py:1-40](), [docs/models/index.md:34-35](), [tests/test_quantization.py:10-11]()

For details, see [Tensor Parallelism and Fragments](#5.4).

---

# Page: TransformersModel and LanguageModel

# TransformersModel and LanguageModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [docs/models/transformers-model.md](docs/models/transformers-model.md)
- [setup.py](setup.py)
- [src/nnsight/intervention/editing.py](src/nnsight/intervention/editing.py)
- [src/nnsight/modeling/processing.py](src/nnsight/modeling/processing.py)
- [src/nnsight/modeling/transformers.py](src/nnsight/modeling/transformers.py)
- [tests/test_chat.py](tests/test_chat.py)
- [tests/test_chunked_tasks.py](tests/test_chunked_tasks.py)
- [tests/test_editing.py](tests/test_editing.py)
- [tests/test_encoder_decoder.py](tests/test_encoder_decoder.py)
- [tests/test_language.py](tests/test_language.py)
- [tests/test_pretokenized.py](tests/test_pretokenized.py)
- [tests/test_vlm.py](tests/test_vlm.py)

</details>



## Purpose and Scope
`nnsight.TransformersModel` is the primary wrapper for any Hugging Face `transformers` model [docs/models/transformers-model.md:13-13](). Backed by a `transformers.pipeline`, it abstracts tokenization, featurization, chat templating, and batch collation across diverse tasks [docs/models/transformers-model.md:13-13](). 

This page covers the architecture, loading mechanics, task inference, preprocessor mapping, chat formatting, opaque and chunked input handling, PEFT integration, and the deprecated `LanguageModel` and `VisionLanguageModel` aliases.

Sources: [docs/models/transformers-model.md:13-13](), [src/nnsight/modeling/transformers.py:1-47]()

---

## Architecture and Class Hierarchy

`TransformersModel` inherits from `HuggingFaceModel`, which composes `Meta` (lazy meta-device construction), `Loadable` (identifier or module routing), and `Envoy` (tree mirroring).

```mermaid
graph TD
    Envoy["Envoy"] --> Loadable["Loadable"]
    Loadable --> Meta["Meta"]
    Meta --> HFModel["HuggingFaceModel"]
    HFModel --> TransModel["TransformersModel"]
    TransModel --> LangModel["LanguageModel"]
    TransModel --> VLMModel["VisionLanguageModel"]
```
Sources: [src/nnsight/modeling/transformers.py:61-63](), [src/nnsight/modeling/vlm.py:33-33](), [src/nnsight/modeling/huggingface.py:19-19](), [src/nnsight/modeling/mixins/meta.py:143-152]()

---

## Constructor and Loading Mechanics

`TransformersModel` accepts either an instantiated `torch.nn.Module` or a Hugging Face repository ID string [docs/models/transformers-model.md:60-74](). 

```python
TransformersModel(
    repo_id,                    # HF repo id string, or a pre-loaded torch.nn.Module
    *,
    task=None,                  # pipeline task; inferred from the checkpoint if None
    tokenizer=None,             # supply one instead of letting the pipeline load it
    processor=None,             # multimodal processor (VLMs)
    image_processor=None,       # vision tasks
    feature_extractor=None,     # audio tasks
    peft=None,                  # HF repo id of a PEFT/LoRA adapter to apply
    revision=None,              # git branch / tag / commit
    dispatch=False,             # True = load real weights now; False = lazy meta build
    rename=None,                # dict of module-path aliases
    **kwargs,                   # forwarded to transformers.pipeline / from_pretrained
                                # (dtype, device, device_map, attn_implementation, ...)
)
```
Sources: [docs/models/transformers-model.md:67-85]()

### Task Inference and Lazy Meta Building
When `task=None`, `TransformersModel` infer the pipeline task from checkpoint metadata or architecture suffixes via `_infer_task` (e.g., `can_generate()` maps to `text-generation`, while `*ForMaskedLM` maps to `fill-mask`) [src/nnsight/modeling/transformers.py:111-128](). 

By default (`dispatch=False`), the model is constructed on the `meta` device, creating a weightless structural skeleton [docs/models/transformers-model.md:93-93](). Real weights are dispatched on the first execution context (`trace`, `generate`, or `pipe`) [docs/models/transformers-model.md:93-93]().

Sources: [src/nnsight/modeling/transformers.py:111-128](), [docs/models/transformers-model.md:93-93]()

---

## Preprocessors and Pipeline Mapping

Depending on the task, the pipeline manages specific preprocessor attributes. Persistent references (`tokenizer`, `processor`, `image_processor`, `feature_extractor`, `pipeline`) are registered for remote execution handling [src/nnsight/modeling/transformers.py:81-87]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Task["PipelineTask"]
        Tokenizer["TokenizerOrProcessor"]
    end

    subgraph "CodeEntitySpace"
        Pipeline["transformers.Pipeline"]
        TAttr["model.tokenizer"]
        PAttr["model.processor"]
        IAttr["model.image_processor"]
    end

    Task --> Pipeline
    Tokenizer --> TAttr
    Tokenizer --> PAttr
    Tokenizer --> IAttr
```
Sources: [src/nnsight/modeling/transformers.py:74-87]()

---

## Chat Templates and Prompt Formatting

Chat conversations formatted as lists of message dictionaries (e.g., `[{"role": "user", "content": "Hello"}]`) are automatically processed via `processing.as_chats` and the underlying tokenizer or processor's `apply_chat_template` [src/nnsight/modeling/processing.py:143-169](), [tests/test_vlm.py:38-38](). 

Conversations are treated as single batch rows (`batch_size` returns 1 per chat conversation), ensuring proper padding and token-length calculations across multi-turn dialogs or multimodal messages [src/nnsight/modeling/processing.py:135-136]().

Sources: [src/nnsight/modeling/processing.py:135-136](), [src/nnsight/modeling/processing.py:143-169](), [tests/test_vlm.py:38-38]()

---

## Opaque and Chunked Inputs

Some pipeline tasks split a single input into multiple encodings evaluated across separate forward passes (e.g., sliding text windows in `token-classification` or candidate label pairs in `zero-shot-classification`) [src/nnsight/modeling/transformers.py:38-46]().

- **Chunked Rows**: Interventions inside a trace block observe one row per chunk in the order yielded by the pipeline [src/nnsight/modeling/transformers.py:42-43]().
- **Batching Restriction**: Because chunked invokes dynamically determine their row count during preprocessing, batching multiple chunked invokes together is explicitly refused rather than silently mangled [src/nnsight/modeling/transformers.py:44-46]().

```mermaid
graph TD
    Input["ChunkedInput"] --> Preprocess["PipelinePreprocess"]
    Preprocess --> Chunks["MultipleEncodings"]
    Chunks --> ForwardRows["TraceForwardRows"]
    ForwardRows --> Interventions["InterventionBlock"]
```
Sources: [src/nnsight/modeling/transformers.py:34-47]()

---

## PEFT and Adapters

Parameter-Efficient Fine-Tuning (PEFT) adapters can be attached at load time via the `peft=` argument or dynamically via `model.load_adapter()` [docs/models/transformers-model.md:90-92](). 

The adapter is grafted onto the base model in place, ensuring that module paths remain valid (e.g., `.base_layer` retains the original weights while the envoy points to the adapted module) [docs/models/transformers-model.md:92-92](). Prompt-learning adapters are refused [docs/models/transformers-model.md:92-92]().

Sources: [docs/models/transformers-model.md:90-92](), [src/nnsight/modeling/peft.py:1-50]()

---

## Execution Modes: Trace, Generate, and Pipe

`TransformersModel` exposes three distinct execution contexts:

1. **`model.trace(...)`**: Executes a single forward pass over raw text, token IDs, tensors, or preprocessed encodings [src/nnsight/modeling/transformers.py:23-26]().
2. **`model.generate(...)`**: Autoregressively generates through the model and returns generated token IDs [src/nnsight/modeling/transformers.py:27-29]().
3. **`model.pipe(...)`**: Executes the entire Hugging Face pipeline end-to-end, returning postprocessed outputs (e.g., decoded text) [src/nnsight/modeling/transformers.py:30-32]().

Sources: [src/nnsight/modeling/transformers.py:23-32]()

---

## Padding and Collation

Padding behavior is determined by the model's causality:
- **Causal Decoders**: Left-pad inputs and derive `position_ids` from the mask [src/nnsight/modeling/transformers.py:20-21]().
- **Encoders and Encoder-Decoders**: Right-pad inputs [src/nnsight/modeling/transformers.py:21-22]().

The `processing.collate` function handles padding of per-invoke encodings to a common length [src/nnsight/modeling/transformers.py:18-18](). `processing.supply_position_ids` ensures left-padded rows maintain correct positional embeddings [src/nnsight/modeling/processing.py:15-15]().

Sources: [src/nnsight/modeling/transformers.py:18-22](), [src/nnsight/modeling/processing.py:15-15](), [tests/test_pretokenized.py:154-162](), [tests/test_encoder_decoder.py:67-69]()

---

## Streamer Integration

For `generate` operations, `TransformersModel` integrates with Hugging Face streamers to provide token-by-token output during generation. The `lm.generator.streamer.output` can be accessed within a `tracer.iter` loop to observe tokens as they are generated [tests/test_language.py:113-121]().

Sources: [tests/test_language.py:113-121]()

---

## Deprecated Aliases: LanguageModel and VisionLanguageModel

To preserve backwards compatibility, `LanguageModel` and `VisionLanguageModel` exist as thin subclasses of `TransformersModel` [src/nnsight/modeling/vlm.py:33-33](), [tests/test_deprecations.py:65-72]().

- **`LanguageModel`**: Pins the pipeline task to `"text-generation"` and emits an `NNsightDeprecationWarning` [tests/test_deprecations.py:66-67]().
- **`VisionLanguageModel`**: Inherits from `LanguageModel` and pins the task to `"image-text-to-text"` [src/nnsight/modeling/vlm.py:53-53](), [tests/test_deprecations.py:69-72]().

Preferred usage is instantiating `TransformersModel` directly with the appropriate `task=` parameter [src/nnsight/modeling/vlm.py:35-36]().

Sources: [src/nnsight/modeling/vlm.py:1-54](), [tests/test_deprecations.py:65-72]()

---

# Page: Diffusion Models

# Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models/diffusion-model.md](docs/models/diffusion-model.md)
- [docs/models/index.md](docs/models/index.md)
- [docs/models/language-model.md](docs/models/language-model.md)
- [docs/models/nnsight-base.md](docs/models/nnsight-base.md)
- [docs/models/vision-language-model.md](docs/models/vision-language-model.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [src/nnsight/modeling/diffusion.py](src/nnsight/modeling/diffusion.py)
- [src/nnsight/modeling/vlm.py](src/nnsight/modeling/vlm.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_deprecations.py](tests/test_deprecations.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)

</details>



## Purpose and Scope

This page covers the architecture and implementation of `DiffusionModel` [src/nnsight/modeling/diffusion.py:1-442](), which wraps any `diffusers.DiffusionPipeline` to enable nnsight tracing and intervention across diffusion components (UNet, transformer, VAE, text encoder). It details lazy meta pipeline construction, component resolution via `_resolve_component_class()` [src/nnsight/modeling/diffusion.py:18-47](), the `_PipelineModule` execution wrapper [src/nnsight/modeling/diffusion.py:49-90](), and `DiffusionBatcher`'s handling of multi-image prompts and classifier-free guidance (CFG) batch layouts [src/nnsight/modeling/diffusion.py:92-156]().

Sources: [src/nnsight/modeling/diffusion.py:1-442](), [tests/test_diffusion.py:1-41]()

---

## Lazy Meta Pipeline Construction and Component Resolution

When instantiating a `DiffusionModel` with `dispatch=False` (the default), nnsight constructs a lazy meta pipeline. Instead of downloading full model weights into memory, it reads the repo's configuration files and resolves pipeline component classes via `_resolve_component_class()` [src/nnsight/modeling/diffusion.py:18-47]().

The function `_resolve_component_class(library, class_name)` maps entries from a repository's `model_index.json` specification to concrete PyTorch classes, stripping Flax or TF prefixes when necessary since meta builds are strictly PyTorch-based [src/nnsight/modeling/diffusion.py:33-37](). It attempts to resolve classes from `diffusers`, `transformers`, or specific `diffusers.pipelines` subpackages [src/nnsight/modeling/diffusion.py:38-46]().

```python
from nnsight.modeling.diffusion import _resolve_component_class

# Resolves a diffusers component class
component_cls = _resolve_component_class("diffusers", "UNet2DConditionModel")
```

### Diagram: Component Resolution Flow
```mermaid
graph TD
    A[model_index.json entry] --> B{_resolve_component_class(library, class_name)}
    B --> C{class_name is None?}
    C -- Yes --> D[Return None]
    C -- No --> E{Strip "Flax" / "TF" prefix}
    E --> F{library == "diffusers"?}
    F -- Yes --> G[getattr(diffusers, class_name)]
    F -- No --> H{library == "transformers"?}
    H -- Yes --> I[getattr(transformers, class_name)]
    H -- No --> J[importlib.import_module(f"diffusers.pipelines.{library}")]
    J --> K[getattr(module, class_name)]
    G --> L[Resolved PyTorch Class]
    I --> L
    K --> L
```
Sources: [src/nnsight/modeling/diffusion.py:18-47](), [tests/test_diffusion.py:120-136]()

---

## The `_PipelineModule` Wrapper

A diffusion pipeline is an orchestrator object rather than a standard `torch.nn.Module`. To expose its internal components (such as `unet`, `vae`, `text_encoder`) to nnsight's Envoy proxy tree, `DiffusionModel` wraps the underlying pipeline inside `_PipelineModule` [src/nnsight/modeling/diffusion.py:49-60]().

`_PipelineModule` inherits from `torch.nn.Module`. During initialization, it iterates through `pipeline.components` and registers each `torch.nn.Module` component as a named submodule using `self.add_module()` [src/nnsight/modeling/diffusion.py:65-67](), while keeping non-module attributes (like schedulers) as plain attributes [src/nnsight/modeling/diffusion.py:63-64]().

The `forward()` method dispatches execution to the underlying pipeline and manages pseudo-random number generation via `_generator()` [src/nnsight/modeling/diffusion.py:69-72](), translating a single `seed` argument into a list of per-image PyTorch `torch.Generator` instances [src/nnsight/modeling/diffusion.py:74-89]().

### Diagram: Pipeline Wrapping
```mermaid
graph TD
    A[DiffusionPipeline Instance] --> B[_PipelineModule.__init__]
    B --> C{Iterate pipeline.components}
    C -- Component is torch.nn.Module --> D[self.add_module(name, component)]
    C -- Component is not torch.nn.Module --> E[self.pipeline = pipeline (plain attribute)]
    D --> F[Envoy Tree Root: DiffusionModel]
    E --> F
    F --> G[model.unet, model.vae, model.text_encoder accessible]

    subgraph _PipelineModule.forward
        H[forward(*args, seed, **kwargs)] --> I{seed is not None and generator is None?}
        I -- Yes --> J[self._generator(seed, args, kwargs)]
        J --> K[kwargs["generator"] = ...]
        I -- No --> L[self.pipeline(*args, **kwargs)]
        K --> L
        L --> M[Pipeline Result]
    end
```
Sources: [src/nnsight/modeling/diffusion.py:49-90](), [tests/test_diffusion.py:120-129]()

---

## `DiffusionBatcher` and Classifier-Free Guidance Batch Layouts

When handling batched prompts, multi-image generations (`num_images_per_prompt`), and classifier-free guidance (CFG), standard batching strategies fail because the denoiser receives an expanded tensor layout. `DiffusionBatcher` extends the base `Batcher` class to map invoke row ranges onto guidance-doubled, multi-image batch layouts [src/nnsight/modeling/diffusion.py:92-102]().

### Batch Expansion Dynamics
1.  **Plain prompts / Text Encoder**: Matches standard batch size equal to the prompt count.
2.  **Multi-image expansion**: Each prompt is repeated `num_images_per_prompt` times. The `add` method tracks `image_groups` and `image_total` to account for this expansion [src/nnsight/modeling/diffusion.py:106-119]().
3.  **Classifier-Free Guidance (CFG)**: Doubled along the leading dimension into an unconditional half followed by a conditional half (`image_total * 2`) [src/nnsight/modeling/diffusion.py:129-133]().

`DiffusionBatcher` implements `_narrow_tensor()` and `_widen_tensor()` to correctly slice and splice tensors across these states at runtime [src/nnsight/modeling/diffusion.py:121-151](). `_narrow_tensor` checks the input tensor's leading dimension to determine its layout (plain, image-expanded, or CFG-doubled) and extracts the relevant slice for the current `BatchGroup` [src/nnsight/modeling/diffusion.py:122-133](). `_widen_tensor` performs the inverse operation, splicing an `edited` tensor back into the `full` tensor at the correct location [src/nnsight/modeling/diffusion.py:137-151]().

### Diagram: `DiffusionBatcher` Operations
```mermaid
graph TD
    A[Input Tensor (full)] --> B{_narrow_tensor(tensor, group)}
    B -- rows == self.total --> C[Narrow plain batch: tensor.narrow(0, start, size)]
    B -- rows == self.image_total --> D[Narrow image-expanded batch: tensor.narrow(0, image_start, image_size)]
    B -- rows == self.image_total * 2 (CFG) --> E[Narrow CFG batch: Extract uncond/cond halves, torch.cat]
    C --> F[Invoke-specific slice]
    D --> F
    E --> F

    G[Edited Tensor (invoke-specific)] --> H{_widen_tensor(full, group, edited)}
    H -- rows == self.total --> I[Splice plain batch: _splice(full, start, size, edited)]
    H -- rows == self.image_total --> J[Splice image-expanded batch: _splice(full, image_start, image_size, edited)]
    H -- rows == self.image_total * 2 (CFG) --> K[Splice CFG batch: edited.chunk(2), _splice uncond, _splice cond]
    I --> L[Full tensor with intervention]
    J --> L
    K --> L
```
Sources: [src/nnsight/modeling/diffusion.py:92-156](), [tests/test_diffusion.py:187-190]()

---

## Automodel Selection and Pipeline Tasks

By default, `DiffusionModel(repo_id)` loads the pipeline class declared in the repository's `model_index.json`. However, users can pass `automodel=` to load alternative pipeline tasks (such as `AutoPipelineForImage2Image` or `AutoPipelineForInpainting`) using the same underlying model weights [docs/models/diffusion-model.md:29-30](). This is particularly useful when a repository's default `DiffusionPipeline` doesn't expose all possible tasks for its weights [docs/models/diffusion-model.md:45-46]().

The `automodel` argument can accept either a `diffusers` class directly or its string name [docs/models/diffusion-model.md:29]().

```python
import diffusers
from nnsight import DiffusionModel

# Load a Stable Diffusion model but force it to be an Image-to-Image pipeline
model = DiffusionModel(
    "stable-diffusion-v1-5/stable-diffusion-v1-5",
    automodel=diffusers.AutoPipelineForImage2Image,
    safety_checker=None # Disable safety checker for tiny models or testing
)

# Example of using the automodel for a specific task
# with model.trace("a photo of a cat", image=source, strength=0.5,
#                  num_inference_steps=20):
#     latents = model.unet.output[0].save()
#     result = model.output.save()
```
Sources: [tests/test_diffusion.py:71-105](), [docs/models/diffusion-model.md:12-46]()

---

# Page: Lazy Loading, Meta Tensors, and Quantization

# Lazy Loading, Meta Tensors, and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models/quantization.md](docs/models/quantization.md)
- [src/nnsight/intervention/envoy.py](src/nnsight/intervention/envoy.py)
- [src/nnsight/intervention/interleaver.py](src/nnsight/intervention/interleaver.py)
- [src/nnsight/modeling/base.py](src/nnsight/modeling/base.py)
- [src/nnsight/modeling/language.py](src/nnsight/modeling/language.py)
- [src/nnsight/modeling/mixins/loadable.py](src/nnsight/modeling/mixins/loadable.py)
- [src/nnsight/modeling/mixins/meta.py](src/nnsight/modeling/mixins/meta.py)
- [src/nnsight/modeling/quantization.py](src/nnsight/modeling/quantization.py)
- [tests/test_quantization.py](tests/test_quantization.py)

</details>



## Purpose and Scope
This page covers NNsight's lazy loading infrastructure, the use of PyTorch meta tensors for weightless structural initialization, the `MetaDevice` torch function mode, lazy dispatch mechanics, scanning mode under meta tensors, and quantized model support (`nf4`, `int8`, `fp8`) via the dtype slot.

Sources: `[src/nnsight/modeling/mixins/meta.py:1-26]()`, `[src/nnsight/modeling/quantization.py:1-45]()`

---

## Meta Tensors Concept and `MetaDevice`

Loading a large model's weights is slow and memory-intensive, but NNsight requires only the module tree and tensor shapes to plan a trace and build the envoy hierarchy. PyTorch **meta tensors** allow creating tensor objects without allocating memory for their data. 

[`MetaDevice`][nnsight.modeling.mixins.meta.MetaDevice] is a `TorchFunctionMode` that intercepts tensor creation and method calls (such as `.to()`, `.cpu()`, `.cuda()`) to force all tensors onto the `meta` device `[src/nnsight/modeling/mixins/meta.py:58-126]()`. It also provides a `real()` context manager to temporarily suspend meta-forcing for components that require genuine tensors during a lazy build `[src/nnsight/modeling/mixins/meta.py:128-141]()`.

```mermaid
graph TD
    subgraph "NNsight Model Wrapper Hierarchy"
        NNsight["NNsight<br/>(src/nnsight/modeling/base.py)"]
        Loadable["Loadable<br/>(src/nnsight/modeling/mixins/loadable.py)"]
        Meta["Meta<br/>(src/nnsight/modeling/mixins/meta.py)"]
        TransformersModel["TransformersModel<br/>(src/nnsight/modeling/transformers.py)"]
        
        NNsight --> Loadable
        Loadable --> Meta
        Meta --> TransformersModel
    end

    subgraph "Meta Tensor Mechanism"
        MetaDevice["MetaDevice<br/>(src/nnsight/modeling/mixins/meta.py)"]
        Meta -. "uses" .-> MetaDevice
    end
```
*Figure 1: Relationship between base classes, `Loadable`, and `Meta` utilizing `MetaDevice`.*

Sources: `[src/nnsight/modeling/mixins/meta.py:58-142]()`, `[src/nnsight/modeling/mixins/loadable.py:30-50]()`, `[src/nnsight/modeling/base.py:6-10]()`, `[src/nnsight/modeling/language.py:20-21]()`

---

## Lazy Loading and Dispatch Semantics

[`Meta`][nnsight.modeling.mixins.meta.Meta] extends [`Loadable`][nnsight.modeling.mixins.loadable.Loadable] to provide a two-phase build:
1. **Meta Build (`dispatch=False`)**: The model's architecture is constructed inside `MetaDevice`, creating a weightless skeleton where every parameter and buffer resides on the `meta` device `[src/nnsight/modeling/mixins/meta.py:143-152]()`. This phase drops weight- and placement-related kwargs like `device_map` or `max_memory` as they are irrelevant for meta tensors `[src/nnsight/modeling/mixins/meta.py:21-24]()`.
2. **Dispatch (`dispatch=True` or Auto-Dispatch)**: When an execution context (like `trace` or `generate`) runs for the first time—and is not a scan—[`Meta.dispatch()`][nnsight.modeling.mixins.meta.Meta.dispatch] loads real weights via `_load` and repoints the envoy tree via `_update` `[src/nnsight/modeling/mixins/meta.py:143-152]()`. Passing a ready module or `dispatch=True` to the constructor skips the meta phase and loads eagerly `[src/nnsight/modeling/mixins/meta.py:150-152]()`.

```mermaid
sequenceDiagram
    participant User
    participant Meta as "Meta (src/nnsight/modeling/mixins/meta.py)"
    participant MetaDevice as "MetaDevice (src/nnsight/modeling/mixins/meta.py)"
    participant Interleaver as "Interleaver (src/nnsight/intervention/interleaver.py)"
    
    User->>Meta: "TransformersModel(repo_id, dispatch=False)"
    activate Meta
    Meta->>MetaDevice: "__enter__()"
    Meta->>Meta: "_load_meta()"
    MetaDevice-->>Meta: "Weightless Meta Skeleton"
    Meta-->>User: "Un-dispatched Model Wrapper"
    deactivate Meta

    User->>Interleaver: "with model.trace(...):"
    activate Interleaver
    Interleaver->>Meta: "interleave() check"
    
    alt "not dispatched and not scanning"
        Meta->>Meta: "dispatch()"
        activate Meta
        Meta->>Meta: "_load() (Real Weights)"
        Meta->>Meta: "_update(real_module)"
        deactivate Meta
    end
    
    Interleaver->>User: "Execute Traced Operations"
    deactivate Interleaver
```
*Figure 2: Sequence of initialization, lazy meta build, and auto-dispatch upon tracing.*

Sources: `[src/nnsight/modeling/mixins/meta.py:143-250]()`, `[src/nnsight/modeling/mixins/loadable.py:30-66]()`, `[src/nnsight/intervention/interleaver.py:1-37]()`

---

## Scanning Mode and Meta Tensors

Scanning mode (`model.scan(...)`) utilizes meta tensors to perform a structural dry run of the intervention graph without loading weights `[src/nnsight/modeling/mixins/meta.py:1-26]`. Because `ScanningTracer` is active, [`Meta`][nnsight.modeling.mixins.meta.Meta] bypasses the automatic weight-dispatch phase, leaving the model in meta mode `[src/nnsight/modeling/mixins/meta.py:143-152]()`. This enables lightweight shape and metadata validation.

Sources: `[src/nnsight/modeling/mixins/meta.py:1-26]()`, `[src/nnsight/modeling/mixins/meta.py:143-152]()`

---

## Quantized Model Support

Quantization allows holding model weights in fewer bits per weight (e.g., 4-bit through bitsandbytes, 8-bit through bitsandbytes or transformers FP8) by passing the format name directly into the `dtype` slot `[src/nnsight/modeling/quantization.py:1-45]()`.

```python
from nnsight import TransformersModel

model = TransformersModel(
    "meta-llama/Llama-3.2-3B",
    task="text-generation",
    dtype="nf4",
    dispatch=True,
)
```

### Key Quantization Mechanics
- **Compute Dtype vs. Storage Dtype**: Activations, norms, embeddings, and the LM head compute in [`DEFAULT_COMPUTE_DTYPE`][nnsight.modeling.quantization.DEFAULT_COMPUTE_DTYPE] (typically `bfloat16`), ensuring intermediate activation reads return standard 16-bit tensors `[src/nnsight/modeling/quantization.py:52-68]()`.
- **Module Tree Preservation**: A quantized linear module is a different class holding packed weights, but it sits at the exact same module path. Interventions, envoys, and remote requests naming submodules require no modification `[src/nnsight/modeling/quantization.py:1-45]()`.
- **Supported Quantizations**: The `dtype` argument can accept names like `"nf4"`, `"fp4"`, `"int8"`, and `"fp8"` `[src/nnsight/modeling/quantization.py:130-145]()`. These are resolved to appropriate `transformers.BitsAndBytesConfig` or `transformers.FineGrainedFP8Config` objects `[src/nnsight/modeling/quantization.py:70-128]()`. For `"fp8"`, NNsight explicitly checks for CUDA compute capability $\ge 8.9$ to prevent silent dequantization by `transformers` `[src/nnsight/modeling/quantization.py:109-123]()`.
- **Remote Model Keys**: The `dtype` parameter for remote models only affects the client's meta build; the actual deployment determines the weight format `[src/nnsight/modeling/quantization.py:40-44]()`.
- **`resolve_load_kwargs`**: This internal function handles the conversion of quantization `dtype` strings into `quantization_config` objects and sets the appropriate `dtype` for `transformers.from_pretrained` calls `[tests/test_quantization.py:88-140]()`. When `quantize=False` (for meta builds), it replaces the quantization name with the `compute_dtype` and avoids building a quantizer config `[tests/test_quantization.py:142-155]()`.

Sources: `[src/nnsight/modeling/quantization.py:1-145]()`, `[tests/test_quantization.py:1-155]()`

---

# Page: Tensor Parallelism and Fragments

# Tensor Parallelism and Fragments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models/tensor-parallel.md](docs/models/tensor-parallel.md)
- [src/nnsight/intervention/fragments.py](src/nnsight/intervention/fragments.py)
- [src/nnsight/modeling/tp/__init__.py](src/nnsight/modeling/tp/__init__.py)
- [src/nnsight/modeling/tp/envoys.py](src/nnsight/modeling/tp/envoys.py)
- [src/nnsight/modeling/tp/fragments.py](src/nnsight/modeling/tp/fragments.py)
- [src/nnsight/modeling/tp/plan.py](src/nnsight/modeling/tp/plan.py)
- [tests/test_fragments.py](tests/test_fragments.py)
- [tests/test_tensor_parallel_rules.py](tests/test_tensor_parallel_rules.py)
- [tests/tp/ep_worker.py](tests/tp/ep_worker.py)
- [tests/tp/test_cpu_expert_parallel.py](tests/tp/test_cpu_expert_parallel.py)
- [tests/tp/test_cpu_gloo.py](tests/tp/test_cpu_gloo.py)
- [tests/tp/test_real_model.py](tests/tp/test_real_model.py)
- [tests/tp/test_sharded_tracing.py](tests/tp/test_sharded_tracing.py)
- [tests/tp/worker.py](tests/tp/worker.py)

</details>



This page details NNsight's `modeling/tp` subsystem, which enables seamless interaction with models sharded using HuggingFace Transformers' tensor parallelism. It covers how NNsight handles sharding plans, introduces `TPEnvoy` for managing sharded modules, and explains the `Fragments` mechanism for gathering and splitting tensors so that interventions always operate on whole tensors. Additionally, it touches upon expert parallelism and the CPU Gloo test harness used for validation.

## What this is for

When a model is too large to fit on a single GPU, it can be split across multiple devices using tensor parallelism. Unlike `device_map="auto"`, which places entire layers on different GPUs, tensor parallelism shards *within* each layer, distributing slices of attention and MLP projections across ranks. The challenge for interpretability tools like NNsight is that an activation from a sharded module on any single rank represents only a slice of the complete tensor.

NNsight addresses this by automatically gathering these slices before your intervention code sees the value and then re-splitting them before the model's forward pass continues. This ensures that **the trace you write behaves exactly as it would against a model running on a single GPU**, abstracting away the complexities of distributed execution. There is no special installation, import, or enablement required; NNsight handles it transparently.

Sources: [docs/models/tensor-parallel.md:1-23]()

## The Canonical Pattern

Tensor parallelism necessitates one process per GPU, meaning the script must be launched using `torchrun` (or `python -m torch.distributed.run`). Crucially, **every rank executes the entire script, including your intervention code** [docs/models/tensor-parallel.md:25-28]().

```python
# tp_trace.py  —  torchrun --nproc_per_node=4 tp_trace.py
import torch
from transformers.distributed import DistributedConfig
from nnsight.modeling.transformers import TransformersModel

model = TransformersModel(
    "meta-llama/Llama-3.2-3B",
    task="text-generation",
    dispatch=True,
    dtype=torch.bfloat16,
    distributed_config=DistributedConfig(tp_size=4),
)

with model.trace("The Eiffel Tower is in the city of"):
    # gate_proj is column-parallel: each rank computes 2048 of these 8192
    # features. Read it and you get all 8192.
    gate = model.model.layers[5].mlp.gate_proj.output.save()
    logits = model.lm_head.output.save()

print(gate.shape)  # (1, 11, 8192) on every rank, not (1, 11, 2048)
```
[docs/models/tensor-parallel.md:30-51]()

When performing edits, you provide the complete tensor, and NNsight automatically distributes the appropriate slices back to each rank. A key consideration is that a gathered value is the output of a collective operation, and PyTorch prevents in-place writes to such outputs. Therefore, you must clone or assign cleanly before modifying it [docs/models/tensor-parallel.md:53-54]().

### When the load fails

Common errors during model loading with tensor parallelism include:
*   `KeyError: 'RANK'`: The script was launched with `python` instead of `torchrun`. Tensor parallelism requires the calling process to be a rank [docs/models/tensor-parallel.md:66-69]().
*   `tp_size (2) * fsdp_size (1) is not equal to world_size (4)`: The `--nproc_per_node` argument for `torchrun` and the `tp_size` in `DistributedConfig` must match [docs/models/tensor-parallel.md:70-71]().
*   `` `tp_plan` and `device_map` are mutually exclusive ``: These are two distinct methods for distributing a model; only one can be used [docs/models/tensor-parallel.md:72-72]().

Sources: [docs/models/tensor-parallel.md:24-73]()

## What is sharded and what is not

Most activations accessed by users are already whole and do not incur gathering costs. For instance, row-parallel layers perform an all-reduce on their output, so decoder layers, `self_attn`, `mlp`, and final norms are complete.

The following table summarizes what is sharded and how NNsight handles it:

| | Sharded? | Example | NNsight's Action |
|---|---|---|---|
| Column-parallel **output** | yes | `q_proj`, `k_proj`, `v_proj`, `gate_proj`, `up_proj` | Gathered for you |
| Row-parallel **input** | yes | `o_proj.input`, `down_proj.input` | Gathered for you |
| Row-parallel output | no | `o_proj.output`, `down_proj.output` | Already whole (all-reduced) |
| Whole modules | no | `model.layers[i].output`, `mlp.output`, `norm.output` | Already whole |
| The LM head | no | `lm_head.output` | Gathered by transformers |
| Embeddings | yes, by vocabulary | `embed_tokens.output` | Reduced for you |
| **Parameters** | **yes** | `q_proj.weight`, `down_proj.weight` | **Not gathered** (remain DTensors) |
| `.source` inside a sharded module | yes | `q_proj.source.F_linear_0` | A `DTensor` whose `.shape` is the whole, but data is this rank's slice. NNsight gathers it. |
| `.source` in a parent that calls one | no | `mlp.source.self_gate_proj_0` | Gather it yourself |
| Anything between two sharded modules | no | `mlp.act_fn.output`, `query_states_0` | Gather it yourself |

[docs/models/tensor-parallel.md:74-92]()

Calling a sharded module ad hoc (e.g., `model.lm_head(hidden)` for a logit lens) is also corrected, returning the full-width result as if on a single GPU [docs/models/tensor-parallel.md:95-98](). The gathering process only activates when an intervention is explicitly parked at a location [docs/models/tensor-parallel.md:97-98]().

A vocabulary `tp_size` that does not divide evenly leaves the last ranks with shorter slices of the embedding and `lm_head`'s output; both still read whole [docs/models/tensor-parallel.md:100-101]().

### Parameters are DTensors

`layer.weight` is a `DTensor`, meaning each rank holds `1/tp_size` of it, but its `.shape` reports the global shape. NNsight does not reassemble weights to avoid excessive memory allocation [docs/models/tensor-parallel.md:104-108]().

```python
w = model.model.layers[0].self_attn.q_proj.weight
w.shape                 # (3072, 3072) — the global shape
w.placements            # (Shard(dim=0),)
w.to_local().shape      # (1536, 3072) — what this rank holds, at tp=2
w.full_tensor()         # the whole thing; every rank must call it
```
[docs/models/tensor-parallel.md:110-115]()

Reducing a sharded weight (e.g., `w.mean()`, `w.norm()`) returns a `DTensor` with a `Partial` placement. Converting this to a `float()` yields a per-rank partial sum, not the global value. To get the correct global reduction, call `.full_tensor()` on the *reduction* result [docs/models/tensor-parallel.md:117-122]().

```python
float(w.norm())                  # rank 0: 81.80   rank 1: 68.97   (wrong)
float(w.norm().full_tensor())    # 106.996 on both
```
[docs/models/tensor-parallel.md:124-126]()

Sharded weights cannot be edited in place directly through the `DTensor` (e.g., `w.fill_()`) due to `NotImplementedError`. Edits must be applied via `.to_local()`, with each rank modifying its own slice [docs/models/tensor-parallel.md:128-133]().

```python
with torch.no_grad():
    model.model.layers[0].mlp.gate_proj.weight.to_local()[:, :10] = 0
```
[docs/models/tensor-parallel.md:135-137]()

### Rules for intervention code under TP

**Every rank runs your block.** This ensures collectives are synchronized and imposes the following obligations:
1.  **No rank-dependent control flow.** Branching on rank or taking different paths across ranks will cause deadlocks as collectives become mismatched [docs/models/tensor-parallel.md:140-148]().

Sources: [docs/models/tensor-parallel.md:74-149]()

## Sharding Plans and `TPFragments`

The core of NNsight's tensor parallelism support lies in the `modeling/tp` subsystem, particularly the `TPFragments` class [src/nnsight/modeling/tp/fragments.py:1-20](). This class is responsible for understanding how a model's activations are sharded and orchestrating their reassembly and re-splitting.

### `TPFragments` Role

`TPFragments` is a subclass of `Fragments` [src/nnsight/intervention/fragments.py:47](), which defines the interface for handling fragmented tensors in distributed runtimes. Its primary purpose is to identify sharded values, gather values into full tensors before interventions run, and split values back before the forward pass proceeds [src/nnsight/modeling/tp/fragments.py:1-38]().

### Sharding Plan Detection

Transformers provides information about how a model is sharded via `tp_plan` and `_device_mesh` on the model [src/nnsight/modeling/tp/fragments.py:11-12](). `TPFragments` uses this information to build a set of rules for each module during the `instrument` phase when the Envoy tree is constructed [src/nnsight/modeling/tp/fragments.py:11-16](), [src/nnsight/intervention/fragments.py:63-75]().

### `SIDES` and Handoffs

The `SIDES` dictionary [src/nnsight/modeling/tp/fragments.py:90]() maps Transformers' tensor parallelism styles (e.g., `"colwise"`, `"rowwise"`) to descriptions of what a module's input or output looks like at the interleaver's handoff point inside the module's forward pass [src/nnsight/modeling/tp/fragments.py:73-85]().

*   `"shard"`: This rank's slice along the last dimension; made whole by an all-gather and handed back as a slice [src/nnsight/modeling/tp/fragments.py:78-79]().
*   `"partial"`: This rank's term of a sum the style's output transform all-reduces; made whole by an all-reduce and handed back as the whole on rank 0 and zeros elsewhere [src/nnsight/modeling/tp/fragments.py:80-84]().

### `TPFragments` Methods

*   `enabled`: A boolean flag indicating if any fragments exist in the model [src/nnsight/intervention/fragments.py:56-61]().
*   `instrument(self, envoy: Any)`: Called for each Envoy during tree construction [src/nnsight/intervention/fragments.py:63-75]().
*   `fragmented(self, location: str) -> bool`: Returns `True` if the value at `location` is a fragment [src/nnsight/intervention/fragments.py:77-83]().
*   `whole(self, location: str, value: Any) -> "tuple[Any, Any]"`: Gathers the fragmented value into a complete tensor and returns it along with an `undo` function [src/nnsight/intervention/fragments.py:85-102]().
*   `split(self, location: str, whole: Any) -> Any`: Splits an already whole tensor into the appropriate fragment for the device (used for `.skip()` replacements or ad-hoc calls) [src/nnsight/intervention/fragments.py:104-112]().

### Diagram: `TPFragments` Data Flow

```mermaid
graph TD
    subgraph "NNsightSystem"
        A["TransformersModel"] --> B("Interleaver")
        B --> C["TPFragments"]
        C -- "instrument(envoy)" --> D["Sharding Rules (TPFragments.tp_rules)"]
    end

    subgraph "ModelForwardPass"
        E["Module.forward"] --> F["Interleaver.handle"]
        F -- "fragmented?" --> G{"Yes & Worker Parked?"}
        G -- "Yes" --> H["TPFragments.whole"]
        H -- "whole, undo" --> I["InterventionCode"]
        I -- "edited" --> J["undo(edited)"]
        J --> K["Module.forward (post)"]
        G -- "No" --> K
    end

    subgraph "AdHocCall"
        L["User call module directly"] --> M["TPEnvoy.__call__"]
        M -- "split if needed" --> N["Original Module Forward"]
        N --> O["TPEnvoy gather if needed"]
        O --> P["Return whole result"]
    end
```
**Diagram: `TPFragments` Data Flow**
Sources: [src/nnsight/modeling/tp/fragments.py:1-63](), [src/nnsight/intervention/fragments.py:1-40]()

Sources: [src/nnsight/modeling/tp/fragments.py:1-116](), [src/nnsight/intervention/fragments.py:1-112]()

## TP Envoys

`TPEnvoy` [src/nnsight/modeling/tp/envoys.py:68]() is a specialized Envoy class designed to handle direct calls to sharded modules (e.g., for a logit lens or other ad-hoc computations).

### `TPEnvoy` Functionality

`TPEnvoy` ensures whole inputs and outputs for direct calls by splitting arguments conditionally (checking `SPLITS_ITS_OWN_INPUT`) and gathering outputs if they remain sharded after the call (checking `SHARDED_AFTER_CALL`) [src/nnsight/modeling/tp/envoys.py:54-65](), [src/nnsight/modeling/tp/envoys.py:99-113]().

### `tp_envoys()`

The `tp_envoys()` function [src/nnsight/modeling/tp/envoys.py:116]() returns a dictionary mapping `torch.nn.Linear` and `torch.nn.Embedding` to `TPEnvoy`, allowing automatic application during Envoy tree construction [src/nnsight/modeling/tp/envoys.py:117-127]().

### Diagram: `TPEnvoy` in Ad-hoc Calls

```mermaid
graph TD
    subgraph "UserCode"
        A["User calls module directly"]
    end

    subgraph "TPEnvoyExecution"
        B["TPEnvoy.__call__"] --> C{"Fragments enabled?"}
        C -- "Yes" --> D{"Input needs split? (style not in SPLITS_ITS_OWN_INPUT)"}
        D -- "Yes" --> E["TPFragments.split"]
        D -- "No" --> F["Pass args as-is"]
        E --> G["Original Module Forward (super().__call__)"]
        F --> G
        G --> H{"Output sharded after call? (style in SHARDED_AFTER_CALL)"}
        H -- "Yes" --> I["_gather output"]
        H -- "No" --> J["Return output as-is"]
        I --> K["Return whole tensor"]
        J --> K
    end

    A --> B
```
**Diagram: `TPEnvoy` in Ad-hoc Calls**
Sources: [src/nnsight/modeling/tp/envoys.py:68-115]()

Sources: [src/nnsight/modeling/tp/envoys.py:1-127]()

## Expert Parallelism

Expert parallelism distributes whole experts across ranks rather than slicing tensor axes. Transformers handles this with a separate plan (`base_model_ep_plan`) activated via `ep_size=N` [tests/tp/test_cpu_expert_parallel.py:1-15]().

NNsight's `TPFragments` accounts for expert parallelism styles:
*   `ep_router`: Replicated router; value is already whole at handoff [src/nnsight/modeling/tp/fragments.py:103-104]().
*   `grouped_gemm`: Shards expert *parameters* and installs an identity wrapper; no activation gather needed [src/nnsight/modeling/tp/fragments.py:105-106]().
*   `moe_tp_experts`: Produces this rank's term of a sum; requires all-reduce to become whole [src/nnsight/modeling/tp/fragments.py:107]().
*   `ep_dispatch_experts`: Transformers 5.19's token-dispatching expert parallelism [src/nnsight/modeling/tp/fragments.py:109-111]().

The `max_tp_size` function [src/nnsight/modeling/tp/plan.py:51]() determines the largest supported expert-parallel degree by checking `_EXPERT_DIVIDES` fields [src/nnsight/modeling/tp/plan.py:27-72]().

Sources: [src/nnsight/modeling/tp/fragments.py:103-110](), [src/nnsight/modeling/tp/plan.py:27-72](), [tests/tp/test_cpu_expert_parallel.py:1-26]()

## CPU Gloo Test Harness

Testing distributed features requires a multi-process environment. NNsight uses a CPU Gloo test harness via `torch.distributed.run` executing `tests/tp/worker.py` and `tests/tp/ep_worker.py` to simulate a multi-rank environment on CPU [tests/tp/test_cpu_expert_parallel.py:38-78](), [tests/tp/test_sharded_tracing.py:48-94]().

This setup allows for verification of rank agreement (ensuring identical execution without divergence) and comparison against single-GPU runs within an acceptable drift tolerance for floating-point non-associativity [tests/tp/test_sharded_tracing.py:21-29](). The CPU Gloo tests are crucial for CI coverage, as they run on any machine without requiring multiple GPUs, catching layout logic regressions that might otherwise go unnoticed [tests/tp/test_cpu_gloo.py:1-14]().

Sources: [tests/tp/test_sharded_tracing.py:1-31](), [tests/tp/test_cpu_expert_parallel.py:1-87](), [tests/tp/test_cpu_gloo.py:1-14]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/vllm-integration.md](docs/developing/vllm-integration.md)
- [docs/models/vllm.md](docs/models/vllm.md)
- [src/nnsight/modeling/vllm/__init__.py](src/nnsight/modeling/vllm/__init__.py)
- [src/nnsight/modeling/vllm/batching.py](src/nnsight/modeling/vllm/batching.py)
- [src/nnsight/modeling/vllm/model_runners/__init__.py](src/nnsight/modeling/vllm/model_runners/__init__.py)
- [src/nnsight/modeling/vllm/workers/__init__.py](src/nnsight/modeling/vllm/workers/__init__.py)

</details>



This page covers the vLLM runtime integration in NNsight, enabling high-performance inference with tensor parallelism, distributed execution, and continuous batching through the `VLLM` wrapper class [src/nnsight/modeling/vllm/vllm.py:1-3]().

As a PARENT page, this section provides a high-level architectural overview of how NNsight interacts with vLLM worker processes. For detailed implementation mechanics, refer to the child pages linked below.

- **Using the VLLM Model** ([Using the VLLM Model](#6.1)) — VLLM class usage: sync/async modes, trace/generate, logits and samples eproperties, taps=, edits=, chunked prefill restrictions.
- **vLLM Internals: Workers, Runners, and Engines** ([vLLM Internals: Workers, Runners, and Engines](#6.2)) — NNsightGPUWorker, NNsightGPUModelRunner, Requests bookkeeping, NNsightLLMEngine collect_nnsight via collective RPC, VLLMBatcher token-span narrowing, CLONE_READS, and the vLLM interleaver.
- **vLLM Parallelism, MoE, and Fragments** ([vLLM Parallelism, MoE, and Fragments](#6.3)) — Tensor parallel and expert parallel execution in vLLM: VLLMFragments gather/scatter, MoE batching, Ray distribution, CUDA stream handling.
- **nnsight-serve: HTTP Serving** ([nnsight-serve: HTTP Serving](#6.4)) — Running a persistent vLLM-backed HTTP server: nnsight-serve CLI, FastAPI server, serve backend/client kwarg, async backend streaming, auth, and limitations.

---

## Overview

Because vLLM executes model forwards inside separate worker processes, an NNsight trace cannot run alongside the engine as it does for a local `nn.Module`. Instead, the intervention travels to the model [docs/models/vllm.md:13-14](). Each invoke packages its serialized mediator via `SamplingParams.extra_args`, riding vLLM's request pipeline directly into the GPU worker [docs/developing/vllm-integration.md:13-19]().

Title: vLLM Client-Worker Intervention Architecture
```mermaid
graph TD
    subgraph "Client Process"
        A["model.trace()"] --> B["Serialize Mediator"]
        B --> C["SamplingParams.extra_args"]
    end
    
    C --> D["vLLM Engine Pipeline"]
    
    subgraph "Worker Process"
        D --> E["NNsightGPUWorker"]
        E --> F["NNsightGPUModelRunner"]
        F --> G["Deserialization via loads()"]
        G --> H["Interleaver & Execution"]
    end
```
Sources: [docs/models/vllm.md:13-14](), [docs/developing/vllm-integration.md:13-19]()

### Key Subsystems

- **Client/Worker Split**: The client process builds a lightweight meta-tensor representation for writing and compiling traces [docs/developing/vllm-integration.md:24-29](). The worker process instantiates `NNsightGPUModelRunner` to execute interventions against live GPU weights [docs/developing/vllm-integration.md:80-81]().
- **Serialized Mediators**: Interventions are pickled and transmitted across process boundaries using `SamplingParams.extra_args`, relying on source-based serialization to reconstruct python scope and globals in the worker [docs/developing/vllm-integration.md:56-70]().
- **Token-Span Narrowing**: vLLM aggregates all in-flight tokens into one `[total_tokens, hidden]` slab. `VLLMBatcher` dynamically maps each request worker to its specific token span per step [src/nnsight/modeling/vllm/batching.py:1-16]().
- **HTTP Serving**: `nnsight-serve` provides a persistent, FastAPI-powered HTTP service wrapper around the vLLM engine, allowing remote clients to execute traces without local GPU resources.

Sources: [docs/models/vllm.md:13-14](), [docs/developing/vllm-integration.md:24-29](), [docs/developing/vllm-integration.md:56-70](), [src/nnsight/modeling/vllm/batching.py:1-16]()

---

## Child Pages Summary

- For usage patterns, synchronous and asynchronous execution modes, and direct property access, see [Using the VLLM Model](#6.1).
- For lower-level execution details including `NNsightGPUWorker`, `NNsightGPUModelRunner`, request bookkeeping, and token-span management, see [vLLM Internals: Workers, Runners, and Engines](#6.2).
- For distributed execution models, tensor/expert parallelism, and fragment gather/scatter operations, see [vLLM Parallelism, MoE, and Fragments](#6.3).
- For hosting persistent inference endpoints, CLI usage, and FastAPI streaming integration, see [nnsight-serve: HTTP Serving](#6.4).

Sources: [docs/models/vllm.md:17-21]()

---

# Page: Using the VLLM Model

# Using the VLLM Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/vllm-integration.md](docs/developing/vllm-integration.md)
- [docs/models/vllm.md](docs/models/vllm.md)
- [src/nnsight/modeling/vllm/batching.py](src/nnsight/modeling/vllm/batching.py)
- [tests/vllm/conftest.py](tests/vllm/conftest.py)
- [tests/vllm/test_chunked_prefill.py](tests/vllm/test_chunked_prefill.py)
- [tests/vllm/test_registration.py](tests/vllm/test_registration.py)
- [tests/vllm/test_tracing.py](tests/vllm/test_tracing.py)

</details>



This page documents the usage, initialization, execution modes, and intervention patterns for the `VLLM` class (`src/nnsight/modeling/vllm/vllm.py` [src/nnsight/modeling/vllm/vllm.py]()), which integrates NNsight with the vLLM inference engine. It covers synchronous and asynchronous modes, trace and generate workflows, `logits` and `samples` `eproperty` descriptors, CUDA-graph `taps`, persistent modifications via `edits`, and restrictions regarding chunked prefill and prefix caching.

---

## Overview and Architectural Split

Because vLLM executes models inside dedicated worker subprocesses using continuous batching and flat activation layouts, NNsight's standard side-by-side tracing cannot hook a local `torch.nn.Module`. Instead, the intervention travels to the model: each `tracer.invoke()` serializes the intervention graph into `SamplingParams.extra_args`, which rides vLLM's request pipeline into the worker process where `NNsightGPUModelRunner` [docs/developing/vllm-integration.md:30-31]() deserializes and executes it against real weights [docs/models/vllm.md:13-16]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserTrace[""User Trace / Invoke Prompt""]
        UserEdit[""Persistent Edit Block""]
    end
    subgraph "CodeEntitySpace"
        VLLMModel[""VLLM (src/nnsight/modeling/vllm/vllm.py)""]
        ExtraArgs[""SamplingParams.extra_args['nnsight_mediator']""]
        GPUWorker[""NNsightGPUWorker (src/nnsight/modeling/vllm/workers/GPUWorker.py)""]
        ModelRunner[""NNsightGPUModelRunner (src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py)""]
    end
    UserTrace --> VLLMModel
    UserEdit --> VLLMModel
    VLLMModel -- "Serializes Mediator" --> ExtraArgs
    ExtraArgs -- "Transmitted via vLLM Request" --> GPUWorker
    GPUWorker -- "Instantiates" --> ModelRunner
    ModelRunner -- "Executes Interventions" --> VLLMModel
```

Sources: [docs/models/vllm.md:13-16](), [docs/developing/vllm-integration.md:30-31](), [src/nnsight/modeling/vllm/vllm.py](), [src/nnsight/modeling/vllm/workers/GPUWorker.py](), [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py]()

---

## Initialization and Construction Parameters

The `VLLM` class inherits from `Remotable` and supports lazy loading via meta-tensors or immediate dispatch.

### Constructor Signature and Options

```python
VLLM(
    repo_id,
    *,
    mode="sync",                  # "sync" (vllm.LLM) or "async" (AsyncLLM)
    dispatch=False,               # True = build the engine now
    tensor_parallel_size=1,
    gpu_memory_utilization=0.9,
    taps=(),                      # locations to serve under CUDA graphs; empty = eager, every location
    **vllm_kwargs,                # forwarded to vllm.LLM / AsyncEngineArgs
)
```
[docs/models/vllm.md:33-42]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `repo_id` | `str` | Required | HuggingFace repo id. |
| `mode` | `str` | `"sync"` | `"sync"` (default) builds a `vllm.LLM` and runs synchronous generation; `"async"` builds a `vllm.v1.engine.async_llm.AsyncLLM` and a trace streams outputs via `async for output in tracer.backend`. Set at construction — you can't switch per trace. |
| `dispatch` | `bool` | `False` | `True` creates the real engine during `__init__`. `False` (default) builds only a meta-tensor tree (via vLLM's `DummyModelLoader`, `device="meta"`) — no GPU memory used until the first trace. |
| `tensor_parallel_size` | `int` | `1` | GPUs to shard across. Transparent to your interventions (see [Parallelism and architectures](vllm-parallelism.md)). |
| `gpu_memory_utilization` | `float` | `0.9` | vLLM KV-cache budget (default 0.9). Lower it (e.g. 0.1) for small models / shared GPUs. |
| `taps` | `Iterable[str]` | `()` | Module locations to serve with CUDA graphs **on** — `"model.layers.*.output"`, `*` one path segment. Empty (default) runs the engine eagerly, where every location is served. See [CUDA graphs with taps](#cuda-graphs-with-taps). |
| `**vllm_kwargs` | `dict` | | Anything valid for `vllm.LLM` / `AsyncEngineArgs`. |

The NNsight worker class is always forced internally, and so is `enforce_eager=True` unless `taps` are declared. CUDA graphs freeze the operations they replay, preventing ordinary hooks from firing inside them [docs/models/vllm.md:55-57]().

Sources: [docs/models/vllm.md:33-57]()

---

## Sync and Async Execution Modes

`VLLM` supports two operational modes determined at construction via the `mode` parameter:

1.  **Synchronous Mode (`mode="sync"`)**: Instantiates `vllm.LLM` whose engine class is rebound to `NNsightLLMEngine` [docs/developing/vllm-integration.md:47-48](). Traces block until generation completes, and saved values are attached directly to completion outputs.
2.  **Asynchronous Mode (`mode="async"`)**: Instantiates `vllm.v1.engine.async_llm.AsyncLLM` [docs/developing/vllm-integration.md:48-49](). Collection happens in the streaming backend instead.

Sources: [docs/developing/vllm-integration.md:47-49]()

---

## Trace, Generate, Logits, and Samples

Interventions are expressed inside `model.trace(...)` or `model.generate(...)` (which serves as a direct alias [tests/vllm/test_tracing.py:158-169]()). Because each `tracer.invoke(...)` is **one vLLM request** (one prompt), multiple prompts require separate `invoke()` blocks rather than a batched list [docs/models/vllm.md:13-16]().

### The `logits` and `samples` eproperties

Model-level outputs like raw pre-sampling logits and sampled token IDs are exposed as `eproperty` descriptors on the `VLLM` instance [docs/developing/vllm-integration.md:96-99]().

```python
from nnsight.modeling.vllm import VLLM
import torch

model = VLLM("gpt2", gpu_memory_utilization=0.1, dispatch=True)

with model.trace("The Eiffel Tower is located in the city of", temperature=0.0, top_p=1):
    logits = model.logits.save()
    samples = model.samples.save()

# Greedy: the sampled id is the argmax of the logits it was drawn from.
assert samples.item() == logits.argmax(dim=-1).item()
```
[docs/models/vllm.md:59-67](), [tests/vllm/test_tracing.py:46-53]()

Overwriting `model.samples` or `model.logits` modifies the generation path in-place inside the worker engine:
```python
token = 1234
with model.trace("The Eiffel Tower is located in the city of", temperature=0.5, max_tokens=1, seed=0) as tracer:
    model.logits[:, token] = 1e4
    result = tracer.result.save()

assert result.outputs[0].token_ids[0] == token
```
[tests/vllm/test_tracing.py:74-80]()

Sources: [docs/models/vllm.md:59-67](), [tests/vllm/test_tracing.py:46-53](), [tests/vllm/test_tracing.py:74-80](), [tests/vllm/test_tracing.py:158-169](), [docs/developing/vllm-integration.md:96-99]()

---

## CUDA Graphs and `taps=`

By default, vLLM runs with `enforce_eager=True` when used with NNsight to allow arbitrary hooks to fire. If CUDA graphs are desired for performance, the user must explicitly declare `taps=` during initialization [docs/models/vllm.md:55-57]():

```python
model = VLLM("gpt2", dispatch=True, taps=["transformer.h.*.output"])
with model.trace("The Eiffel Tower is in", temperature=0.0):
    model.transformer.h[8].output[:] = 0          # in place
    hidden = model.transformer.h[6].output.clone().save()
```
[docs/models/vllm.md:80-83]()

Attempting to access or save activations from an untapped location during a graph-replayed run raises a runtime error.

Sources: [docs/models/vllm.md:55-57](), [docs/models/vllm.md:80-83]()

---

## Persistent Modifications with `edits=` and Registrations

While standard traces apply to a single request, `model.edit()` installs persistent blocks (`Registration` handles) on the engine that execute for every incoming request, including requests submitted by external clients [tests/vllm/test_registration.py:1-7](), [tests/vllm/test_registration.py:23-46]().

```python
from nnsight.modeling.vllm import VLLM
import torch

model = VLLM("gpt2", gpu_memory_utilization=0.1, dispatch=True)
prompts = ["The Eiffel Tower is in", "Hello world", "A"]

with model.edit() as (tracer, registration):
    hidden = model.transformer.h[5].output.save()
try:
    outputs = model.generate(prompts, max_tokens=3, temperature=0.0, ignore_eos=True)

    assert len(outputs) == len(prompts)
    for output in outputs:
        assert "hidden" in output.saves
        assert output.saves["hidden"].shape[0] == len(output.prompt_token_ids)
    assert len({id(o.saves["hidden"]) for o in outputs}) == len(outputs)
finally:
    registration.clear()
```
[tests/vllm/test_registration.py:29-45]()

### Chunked Prefill and Prefix Caching Restrictions

Engines utilizing registrations **must** be initialized with `enable_prefix_caching=False` [tests/vllm/conftest.py:62-68](). Prefix caching bypasses forward passes for cached token prefixes, causing hooks to be skipped and resulting in truncated activations without explicit errors [tests/vllm/conftest.py:62-68](). Additionally, when chunked prefill is enabled (`enable_chunked_prefill=True`), prompts split across steps raise an explicit `RuntimeError` rather than passing a sliced tensor to the intervention [tests/vllm/test_chunked_prefill.py:65-70]().

Sources: [tests/vllm/test_registration.py:1-7](), [tests/vllm/test_registration.py:23-46](), [tests/vllm/conftest.py:62-68](), [tests/vllm/test_chunked_prefill.py:65-70]()

---

## Execution Data Flow

The following diagram illustrates how requests, serialized mediators, and batch spans flow between the client process and the worker execution loop:

```mermaid
sequenceDiagram
    participant Client as "ClientProcess"
    participant Engine as "NNsightLLMEngine (vLLM.py)"
    participant Runner as "NNsightGPUModelRunner (GPUModelRunner.py)"
    participant BATCH as "VLLMBatcher (batching.py)"
    
    Client->>Engine: model.trace(prompt, extra_args={"nnsight_mediator": ...})
    Engine->>Runner: execute_model(execute_request)
    Runner->>BATCH: narrow(tensor, token_span)
    Note over Runner, BATCH: Flat [total_tokens, hidden] token slab sliced per worker
    Runner->>Runner: Interleave hooks & execute forward
    Runner->>Engine: collect_nnsight()
    Engine-->>Client: RequestOutput + .saves
```

Sources: [docs/models/vllm.md:13-16](), [docs/developing/vllm-integration.md:30-31](), [src/nnsight/modeling/vllm/batching.py:1-28](), [src/nnsight/modeling/vllm/vllm.py](), [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py]()

---

# Page: vLLM Internals: Workers, Runners, and Engines

# vLLM Internals: Workers, Runners, and Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nnsight/modeling/vllm/async_backend.py](src/nnsight/modeling/vllm/async_backend.py)
- [src/nnsight/modeling/vllm/engines/engine.py](src/nnsight/modeling/vllm/engines/engine.py)
- [src/nnsight/modeling/vllm/interleaver.py](src/nnsight/modeling/vllm/interleaver.py)
- [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py](src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py)
- [src/nnsight/modeling/vllm/serve/cli.py](src/nnsight/modeling/vllm/serve/cli.py)
- [src/nnsight/modeling/vllm/vllm.py](src/nnsight/modeling/vllm/vllm.py)
- [src/nnsight/modeling/vllm/workers/GPUWorker.py](src/nnsight/modeling/vllm/workers/GPUWorker.py)
- [tests/vllm/redteam_repros.py](tests/vllm/redteam_repros.py)
- [tests/vllm/test_async.py](tests/vllm/test_async.py)
- [tests/vllm/test_preemption.py](tests/vllm/test_preemption.py)
- [tests/vllm/test_requests.py](tests/vllm/test_requests.py)
- [tests/vllm/test_taps.py](tests/vllm/test_taps.py)

</details>



This page documents the internal architecture of NNsight's vLLM integration, focusing on the execution runtime components that operate inside vLLM worker processes and engine cores. It details `NNsightGPUWorker`, `NNsightGPUModelRunner`, request bookkeeping (`Requests` and `Request`), result collection via `NNsightLLMEngine` and collective RPC, token-span narrowing and `CLONE_READS` in `VLLMBatcher`, and the graph-compatible `VLLMInterleaver`.

---

## 1. Worker Architecture: `NNsightGPUWorker`

The vLLM execution backend delegates model execution to worker processes. NNsight intercepts this initialization via `NNsightGPUWorker`, which inherits from `vllm.v1.worker.gpu_worker.Worker` [src/nnsight/modeling/vllm/workers/GPUWorker.py:22]().

During `init_device`, `NNsightGPUWorker` verifies that the runner is the standard `GPUModelRunner` and monkey-patches its class to `NNsightGPUModelRunner` [src/nnsight/modeling/vllm/workers/GPUWorker.py:41-49](). It also implements RPC entry points (`collect_nnsight`, `nnsight_request_count`, `nnsight_register`, `nnsight_clear_registered`) invoked by the engine via vLLM's collective RPC infrastructure [src/nnsight/modeling/vllm/workers/GPUWorker.py:51-83](). `NNsightGPUWorker` also explicitly disallows vLLM's compiled-graph Ray executor due to threading incompatibilities with intervention collection [src/nnsight/modeling/vllm/workers/GPUWorker.py:25-39]().

Title: Worker Initialization to Code Entities
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        WorkerInit["Worker Initialization"]
        WorkerRPC["Collective RPC Dispatch"]
        ExecutorCheck["Executor Compatibility Check"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        Worker["NNsightGPUWorker"]
        InitDevice["NNsightGPUWorker.init_device()"]
        Runner["NNsightGPUModelRunner"]
        CollectRPC["NNsightGPUWorker.collect_nnsight()"]
        RayExecutorCheck["vLLM_USE_RAY_V2_EXECUTOR_BACKEND check"]
    end
    
    WorkerInit --> Worker
    Worker --> InitDevice
    InitDevice -->|"swaps __class__"| Runner
    InitDevice --> RayExecutorCheck
    WorkerRPC --> CollectRPC
```
*Diagram 1: Mapping worker processes to `NNsightGPUWorker` and `NNsightGPUModelRunner`.*

Sources: [src/nnsight/modeling/vllm/workers/GPUWorker.py:22-83]()

---

## 2. Model Runner and Request Bookkeeping

`NNsightGPUModelRunner` extends vLLM's `GPUModelRunner` to manage intervention execution and continuous batching state [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:38](). It is the core component where traces are deserialized and executed against the real model weights [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:1-17]().

### Request and Requests Bookkeeping

Each incoming vLLM request is wrapped by the `Request` class, which parses vLLM request ID formats (including random suffixes and parallel indices) and holds its associated `mediator`, `copies`, `harvested` saves, and any `error` state [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:59-115](). The `Request` class provides methods to identify if an ID names the request (`named`), derive its engine-specific key (`key`), retrieve all associated workers (`workers`), and access saved values (`saves`) or deferred errors (`deferred`) [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:85-115](). Helper functions `_saved` and `_error` extract data from mediators [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:117-129]().

The `Requests` class manages all active requests, templates for registered edits, and out-of-batch preemption bookkeeping [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:132-150](). It distinguishes between *traced* workers (one per request) and *registered* workers (pre-installed blocks copied for each request) [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:134-142]().

| Class / Component | Role in Codebase |
|-------------------|------------------|
| `Request` | Tracks individual request ID parsing, state maps, and deferred error payloads [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:59-115](). |
| `Requests` | Manages active request collections, registration templates, and preemption tracking [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:132-150](). |
| `NNsightGPUModelRunner` | Overrides execution hooks to run the interleaver and manage worker thread lifecycle [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:38](). |

Sources: [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:1-150]()

---

## 3. Engine Collection and `NNsightLLMEngine`

Because saved values and intervention states reside inside worker subprocesses, `NNsightLLMEngine` (subclassing `LLMEngine`) coordinates fetching them when requests complete [src/nnsight/modeling/vllm/engines/engine.py:69]().

During `NNsightLLMEngine.step()`, finished requests trigger a collective RPC to `collect_nnsight` across all workers [src/nnsight/modeling/vllm/engines/engine.py:80-94](). The `outputs` (vLLM's `RequestOutput` objects) are pickled and sent to the workers so that blocks parked on `tracer.result` can be served [src/nnsight/modeling/vllm/engines/engine.py:82-88](). Only the first tensor-parallel rank replies with values, which are then unpickled and attached to the `RequestOutput` objects via the `attach` function [src/nnsight/modeling/vllm/engines/engine.py:96-100,22-51](). The `attach` function distinguishes between `nnsight_saves` (for the trace's own variables) and `saves` (including registered blocks' values) [src/nnsight/modeling/vllm/engines/engine.py:22-51]().

The `acollect` function provides an awaitable form for collecting values, used by async engines [src/nnsight/modeling/vllm/engines/engine.py:53-67](). `NNsightLLMEngine` also handles collection for aborted requests to ensure workers are unwound and resources freed [src/nnsight/modeling/vllm/engines/engine.py:73-78]().

Title: Engine Step Completion to Collective RPC Data Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        EngineStep["Engine Step Completion"]
        ResultCollection["Result Collection & Merging"]
        OutputAttachment["Output Attachment"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        LLMEngine["NNsightLLMEngine.step()"]
        FinishedRequests["Filter finished requests"]
        PickleOutputs["pickle.dumps(by_id)"]
        RPC["engine_core.collective_rpc('collect_nnsight')"]
        WorkerCollect["NNsightGPUWorker.collect_nnsight()"]
        UnpickleReplies["pickle.loads(reply)"]
        Attach["attach(output, entry)"]
    end
    
    EngineStep --> LLMEngine
    LLMEngine --> FinishedRequests
    FinishedRequests --> PickleOutputs
    PickleOutputs --> RPC
    RPC -->|"collect_nnsight"| WorkerCollect
    WorkerCollect --> RPC
    RPC --> UnpickleReplies
    UnpickleReplies --> Attach
```
*Diagram 2: Engine collection data flow from `NNsightLLMEngine` to worker collection and merging.*

Sources: [src/nnsight/modeling/vllm/engines/engine.py:1-102]()

---

## 4. Batching, Token-Span Narrowing, and `CLONE_READS`

vLLM packs all in-flight requests into a flat `[total_tokens, hidden]` activation tensor slab. `VLLMBatcher` implements token-span narrowing to map individual workers to their respective rows within this slab [src/nnsight/modeling/vllm/batching.py:59-68](). This ensures that interventions operate only on the tokens belonging to their specific request.

### `CLONE_READS` Semantics

By default, `VLLMBatcher.narrow()` returns a *view* into the shared activation slab to support in-place edits (`output[:] = ...`) [src/nnsight/modeling/vllm/batching.py:68-98](). However, vLLM's fused kernels overwrite activation buffers aggressively, meaning un-cloned reads kept past their execution step can alias later layer states [src/nnsight/modeling/vllm/batching.py:73-77]().

Setting the environment variable `NNSIGHT_VLLM_CLONE_READS=1` enables `clone_reads_enabled()`, which causes the batcher to return a private clone for every read [src/nnsight/modeling/vllm/batching.py:46-98](). This prevents aliasing issues but incurs a memory and performance overhead.

Sources: [src/nnsight/modeling/vllm/batching.py:39-141]()

---

## 5. The vLLM Interleaver (`VLLMInterleaver`)

When vLLM runs with CUDA graphs enabled (`taps=...`), standard Python forward hooks fail to fire during graph replay [src/nnsight/modeling/vllm/interleaver.py:1-8](). `VLLMInterleaver` integrates with vLLM's breakable graph capture mechanism (`BreakableCUDAGraphCapture`) [src/nnsight/modeling/vllm/interleaver.py:34-40]().

At declared taps, `VLLMInterleaver.handle()` registers a replayed callable via `capture.add_eager()` [src/nnsight/modeling/vllm/interleaver.py:111-120](). The value passed to `add_eager` is weak-referenced to prevent pinning the recording's pool slot [src/nnsight/modeling/vllm/interleaver.py:43-52,118](). During replay, `replay()` trims activations to the worker's active token span, executes the intervention handle, and copies any edited tensors back into the graph's live memory buffer using `_copy_into()` [src/nnsight/modeling/vllm/interleaver.py:55-72,129-142]().

`VLLMInterleaver.instrument()` also ensures that if a tap targets an operation within a module's source (`{path}.source.{op}.output`), the module's source-instrumented forward is installed eagerly during tree construction, and validates that the tapped operation exists [src/nnsight/modeling/vllm/interleaver.py:88-110](). For non-tapped locations, `VLLMInterleaver.handle()` skips intervention, ensuring consistent behavior regardless of whether the graph runs eagerly or is replayed [src/nnsight/modeling/vllm/interleaver.py:121-126]().

Sources: [src/nnsight/modeling/vllm/interleaver.py:1-142]()

---

# Page: vLLM Parallelism, MoE, and Fragments

# vLLM Parallelism, MoE, and Fragments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models/vllm-editing.md](docs/models/vllm-editing.md)
- [docs/models/vllm-parallelism.md](docs/models/vllm-parallelism.md)
- [docs/models/vllm-serving.md](docs/models/vllm-serving.md)
- [src/nnsight/modeling/vllm/collect.py](src/nnsight/modeling/vllm/collect.py)
- [src/nnsight/modeling/vllm/envoys.py](src/nnsight/modeling/vllm/envoys.py)
- [src/nnsight/modeling/vllm/fragments.py](src/nnsight/modeling/vllm/fragments.py)
- [tests/vllm/test_deepseek.py](tests/vllm/test_deepseek.py)
- [tests/vllm/test_lora.py](tests/vllm/test_lora.py)
- [tests/vllm/test_moe_batching.py](tests/vllm/test_moe_batching.py)
- [tests/vllm/test_ray.py](tests/vllm/test_ray.py)
- [tests/vllm/test_tensor_parallel.py](tests/vllm/test_tensor_parallel.py)

</details>



This page details the technical architecture of tensor parallelism, mixture-of-experts (MoE) execution, fragment gathering/scattering, ad-hoc parallel calls, and distributed runtimes (such as Ray) within the `nnsight` vLLM integration subsystem.

---

## 1. Tensor Parallelism and `VLLMFragments`

When vLLM shards linear layers across multiple GPUs using tensor parallelism (TP), the activation tensor residing at any single rank's module (`ColumnParallelLinear`, `RowParallelLinear`, or `VocabParallelEmbedding`) represents only a localized shard of the complete data [src/nnsight/modeling/vllm/fragments.py:1-29]().

To ensure interventions observe and manipulate un-sharded tensors, `VLLMFragments` intercepts module boundaries. During the model runner initialization (`NNsightGPUModelRunner.load_model`), `VLLMFragments.instrument` inspects the environment world size and records any sharded input/output locations into internal rules [src/nnsight/modeling/vllm/fragments.py:42-93]().

During forward traversal, `VLLMFragments.whole()` executes the appropriate distributed collective (`tensor_model_parallel_all_gather` for column shards or inputs, and `tensor_model_parallel_all_reduce` for row shards and deferred partial sums) to reconstruct the full tensor across ranks [src/nnsight/modeling/vllm/fragments.py:97-132](). This includes special handling for fused layers (e.g., `qkv_proj`) where the concatenation of shards needs to be unfused to match the single-rank layout [src/nnsight/modeling/vllm/fragments.py:127-131](), and for layers sharded across decode-context-parallel groups where replicas need to be dropped [src/nnsight/modeling/vllm/fragments.py:132-136](). Conversely, `VLLMFragments.split()` slices modified tensors back into the rank-specific format expected by vLLM's subsequent forward steps [src/nnsight/modeling/vllm/fragments.py:133-151]().

The `VLLMFragments` mechanism avoids the need for extra forward hooks and memoization that would be required if this logic were handled in `VLLMBatcher`, preventing deadlocks from multiple collective operations for a single value [src/nnsight/modeling/vllm/fragments.py:21-28]().

### Diagram: Tensor Parallelism Gathering Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserIntervenesOnFullActivationTensor"]
    end
    subgraph "CodeEntitySpace"
        B["ParallelEnvoy.call()"] --> C["VLLMFragments.whole()"]
        C -- "ColumnParallelLinear / Input" --> D["tensor_model_parallel_all_gather"]
        C -- "RowParallelLinear / FusedMoE" --> D_AR["tensor_model_parallel_all_reduce"]
        D -- "Fused Layers" --> D_UNFUSE["_unfuse"]
        D -- "DCPGroupColumnParallelLinear" --> D_ONEPERGROUP["_one_per_group"]
        D_UNFUSE --> E["RankSpecificShardReconstruction"]
        D_ONEPERGROUP --> E
        D_AR --> E
        E --> F["VLLMFragments.split()"]
    end
    A --> B
```
Sources: [src/nnsight/modeling/vllm/fragments.py:1-151](), [src/nnsight/modeling/vllm/envoys.py:1-102]()

---

## 2. Mixture-of-Experts (MoE) and Partial Sum Batching

Certain architectures (such as Qwen-MoE and DeepSeek) instantiate fused experts with `reduce_results=False`, causing the `mlp.experts` module to return per-rank partial sums instead of a fully reduced output [tests/vllm/test_moe_batching.py:1-27](). The outer model block then all-reduces these partitions downstream.

To prevent rank-local activations from yielding incomplete data or causing double-counting during downstream reduction, `VLLMFragments` treats `FusedMoE` layers similarly to row-parallel linear projections:
1.  **Reads**: Partial sums are gathered via `tensor_model_parallel_all_reduce` across the expert or tensor parallel group [src/nnsight/modeling/vllm/fragments.py:124-131]().
2.  **Writes**: Injected modifications are divided by the group size prior to being written back, preserving the correctness of the outer block's all-reduce [src/nnsight/modeling/vllm/fragments.py:152-160]().

This ensures that interventions on `mlp.experts.output` see and produce the whole value, matching the behavior of a single-rank execution [tests/vllm/test_moe_batching.py:10-12](). The system supports both "tensor-sliced experts" (where `tp_size` is the group) and "whole-expert placement" (where `ep_size` is the group) [tests/vllm/test_moe_batching.py:17-22]().

### Diagram: MoE Partial Sum Assembly Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AccessingMlpExpertsOutput"]
    end
    subgraph "CodeEntitySpace"
        A --> B["VLLMFragments.whole()"]
        B -- "FusedMoE (reduce_results=False)" --> C["tensor_model_parallel_all_reduce"]
        C --> D["FullExpertTensorAssembled"]
        D --> E["UserModificationOrSave"]
        E --> F["VLLMFragments.split()"]
        F -- "Divide by group size" --> G["CorrectedPartialSumForVLLM"]
    end
```
Sources: [tests/vllm/test_moe_batching.py:1-80](), [src/nnsight/modeling/vllm/fragments.py:97-151]()

---

## 3. Ray Distribution and Communication Runtimes

When vLLM is configured to run across workers using Ray (`distributed_executor_backend="ray"`), coordination between ranks relies on Ray's remote object stores and RPC layers instead of standard PyTorch multiprocessing [tests/vllm/test_ray.py:1-22]().

Because state collection routines (`collect_nnsight`) execute on threads distinct from the worker forward loop, thread-local bookkeeping is bypassed [tests/vllm/test_ray.py:99-108](). `VLLM` instances utilizing Ray must propagate collective RPC commands across Ray actors to initialize handlers, distribute compiled traces, and fetch saved activations safely [tests/vllm/test_ray.py:100-110](). The `_CompactPickler` is used to serialize saved values, ensuring that tensors viewing larger storage are sent as copies, preventing excessive memory usage when serializing slices of large buffers [src/nnsight/modeling/vllm/collect.py:70-94]().

Sources: [tests/vllm/test_ray.py:1-110](), [src/nnsight/modeling/vllm/collect.py:70-94]()

---

## 4. Ad-Hoc Calls and `ParallelEnvoy`

Standard interleaving naturally handles activations captured during the model's primary forward pass because all ranks execute intervention hooks synchronously [src/nnsight/modeling/vllm/envoys.py:1-20](). However, **ad-hoc calls** (such as invoking `lm_head` on an intermediate hidden state outside its standard position) require explicit parallel re-mapping [src/nnsight/modeling/vllm/envoys.py:11-20]().

`ParallelEnvoy` overrides `__call__` to intercept ad-hoc module executions [src/nnsight/modeling/vllm/envoys.py:54-102]():
*   Inputs passed to an ad-hoc parallel module are automatically split via `fragments.split()` [src/nnsight/modeling/vllm/envoys.py:86-91](). This ensures the module receives the rank's piece it expects.
*   Outputs returned from the underlying sharded forward pass are gathered via `fragments.whole()` to return unified tensors to the user context [src/nnsight/modeling/vllm/envoys.py:95-102](). The `undo` function returned by `fragments.whole()` is dropped as there is no subsequent forward pass to apply it to in an ad-hoc call [src/nnsight/modeling/vllm/envoys.py:99-102]().

This mechanism ensures that a user calling a parallel layer ad-hoc always works with whole tensors, abstracting away the underlying sharding. This applies to `ColumnParallelLinear`, `RowParallelLinear`, `VocabParallelEmbedding`, and `BaseLinearLayerWithLoRA` [src/nnsight/modeling/vllm/envoys.py:40-54]().

### Diagram: Ad-Hoc Call Sharding and Gathering
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserExecutesAdHocModuleCall"]
    end
    subgraph "CodeEntitySpace"
        A --> B["ParallelEnvoy.__call__()"]
        B -- "If fragments.fragmented(input)" --> C["fragments.split(input)"]
        C --> D["SuperCallForwardExecution"]
        D -- "If fragments.fragmented(output)" --> E["fragments.whole(output)"]
        E --> F["UnifiedTensorReturned"]
    end
```
Sources: [src/nnsight/modeling/vllm/envoys.py:1-102]()

---

# Page: nnsight-serve: HTTP Serving

# nnsight-serve: HTTP Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STYLE.md](STYLE.md)
- [src/nnsight/modeling/vllm/registration.py](src/nnsight/modeling/vllm/registration.py)
- [src/nnsight/modeling/vllm/serve/__init__.py](src/nnsight/modeling/vllm/serve/__init__.py)
- [src/nnsight/modeling/vllm/serve/backend.py](src/nnsight/modeling/vllm/serve/backend.py)
- [src/nnsight/modeling/vllm/serve/http.py](src/nnsight/modeling/vllm/serve/http.py)
- [src/nnsight/modeling/vllm/serve/server.py](src/nnsight/modeling/vllm/serve/server.py)
- [src/nnsight/tracing/globals.py](src/nnsight/tracing/globals.py)
- [tests/test_tracing.py](tests/test_tracing.py)
- [tests/vllm/test_serve.py](tests/vllm/test_serve.py)

</details>



Introduced to provide persistence and decouple heavy vLLM inference from client environments, `nnsight-serve` is a FastAPI-based server running a persistent `VLLM` engine capable of accepting serialized `nnsight` traces over HTTP [src/nnsight/modeling/vllm/serve/server.py:1-14](). It enables GPU-less or remote clients to execute intervention-capable inference without managing full model weights locally.

Sources: [src/nnsight/modeling/vllm/serve/server.py:1-14]()

---

## 1. Overview and Architecture

The serving subsystem bridges local trace authoring with a centralized, persistent vLLM backend.

### Core Characteristics
*   **Persistent Engine**: The server holds a single dispatched `VLLM` model instance in memory, avoiding weight reloading overhead across requests [src/nnsight/modeling/vllm/serve/server.py:1-14]().
*   **Meta-Model Client**: Clients instantiate a lightweight meta-model (`VLLM("gpt2")` with no weights/GPU), write standard `with model.trace(...)` blocks, and serialize them for remote execution [tests/vllm/test_serve.py:94-97]().
*   **Binary Payloads**: Traces are serialized using `RequestModel.serialize()` and responses are returned via binary transports (`torch.save` / `io.BytesIO`) [src/nnsight/modeling/vllm/serve/backend.py:43-65]().
*   **Request Isolation**: Concurrent requests are isolated using unique request IDs, ensuring saved variables do not collide across clients [src/nnsight/modeling/vllm/serve/server.py:18-20](). The server builds workers synchronously before the first `await` to prevent interleaving of concurrent requests sharing the model's single interleaver [src/nnsight/modeling/vllm/serve/server.py:11-13]().

### Diagram: System-to-Code Mapping for Serving Architecture
This diagram bridges the natural language concept of remote serving components to their exact code symbols and file locations.

```mermaid
graph TD
    ClientProcess["Client Process (GPU-less)"] -->|"with model.trace(..., serve=url)"| LSB["LocalServeBackend (src/nnsight/modeling/vllm/serve/backend.py:34)"]
    LSB -->|"POST /v1/nnsight/generate"| FastAPIApp["FastAPI Server (src/nnsight/modeling/vllm/serve/server.py:35)"]
    FastAPIApp -->|"Route Handler"| GenRoute["generate() (src/nnsight/modeling/vllm/serve/server.py:152)"]
    GenRoute -->|"RequestModel.deserialize()"| Deser["Deserialized Tracer (src/nnsight/modeling/vllm/serve/server.py:84)"]
    Deser -->|"Engine Execution"| EngineCore["vllm_entrypoint (vllm.AsyncLLMEngine)"]
```
Sources: [src/nnsight/modeling/vllm/serve/backend.py:34-48](), [src/nnsight/modeling/vllm/serve/server.py:1-14](), [src/nnsight/modeling/vllm/serve/server.py:11-13](), [src/nnsight/modeling/vllm/serve/server.py:18-20](), [src/nnsight/modeling/vllm/serve/server.py:35](), [src/nnsight/modeling/vllm/serve/server.py:84](), [src/nnsight/modeling/vllm/serve/server.py:152](), [tests/vllm/test_serve.py:94-97]()

---

## 2. Server Startup and Configuration

The server is initiated via the `nnsight-serve` console script or module entrypoint (`nnsight.modeling.vllm.serve.cli`) [src/nnsight/modeling/vllm/serve/cli.py:1-25](). It parses CLI arguments, builds the asynchronous `VLLM` engine, registers it with the FastAPI `app`, and optionally applies API key middleware [src/nnsight/modeling/vllm/serve/cli.py:33-62]().

### CLI Usage and Forwarding
```bash
nnsight-serve gpt2 --port 8000 --gpu-memory-utilization 0.1
```

Any unparsed CLI arguments are forwarded to vLLM's `EngineArgs` through argument parsing routines [src/nnsight/modeling/vllm/serve/cli.py:44-81]().

### Diagram: CLI Initialization and Execution Flow
```mermaid
graph TD
    CLIEntryPoint["nnsight.modeling.vllm.serve.cli.main()"] -->|"argparse.parse_known_args()"| ParsedArgs["args, vllm_args"]
    ParsedArgs -->|"_parse_vllm_args()"| VLLMKwargs["vllm_kwargs (dict)"]
    VLLMKwargs -->|"VLLM(model, mode='async', dispatch=True, **vllm_kwargs)"| VLLMModel["VLLM (src/nnsight/modeling/vllm/vllm.py)"]
    VLLMModel -->|"set_model(model)"| SetModelFn["set_model (src/nnsight/modeling/vllm/serve/server.py:61)"]
    SetModelFn -->|sets _model, _persistent_objects| FastAPIApp["app (FastAPI instance)"]
    FastAPIApp -->|"_add_api_key_middleware(app, api_key)"| APIKeyMiddleware["check_api_key (src/nnsight/modeling/vllm/serve/cli.py:99)"]
    APIKeyMiddleware -->|"uvicorn.run(app, ...)"| RunningServer["HTTP Server Endpoint"]
```
Sources: [src/nnsight/modeling/vllm/serve/cli.py:33-62](), [src/nnsight/modeling/vllm/serve/cli.py:44-81](), [src/nnsight/modeling/vllm/serve/cli.py:99](), [src/nnsight/modeling/vllm/serve/server.py:61]()

---

## 3. Client-Side Serving and Backends (`serve=`)

Clients interact with a served model by passing the `serve=` parameter to `model.trace()` or `model.edit()` [src/nnsight/modeling/vllm/serve/backend.py:1-13]().

### Client Execution Flow
1.  **Trace Definition**: The client enters a `with model.trace(..., serve=url) as tracer:` block using a meta model [src/nnsight/modeling/vllm/serve/backend.py:9-12]().
2.  **Serialization**: Upon exiting the block, `LocalServeBackend` serializes the trace via `RequestModel.serialize()` [src/nnsight/modeling/vllm/serve/backend.py:43-45]().
3.  **Transmission**: An HTTP POST request is sent to `${host}/v1/nnsight/generate` using `httpx` with optional headers (`ndif-api-key`) [src/nnsight/modeling/vllm/serve/backend.py:50-61]().
4.  **Frame Push**: The server's saved variables are deserialized and pushed back into the client's local frame via `push()` so variables like `logits` remain locally accessible [src/nnsight/modeling/vllm/serve/backend.py:71-81]().

### Example Client Usage
```python
from nnsight.modeling.vllm import VLLM

model = VLLM("gpt2")  # Meta model only; no GPU or weights required
with model.trace("The Eiffel Tower is in", serve="http://127.0.0.1:8000", api_key="SECRET"):
    logits = model.logits.save()

print(model.tokenizer.decode(logits.argmax(dim=-1)))
```
Sources: [src/nnsight/modeling/vllm/serve/backend.py:1-81]()

---

## 4. Async Backend Streaming (`AsyncVLLMBackend`)

When running locally with `mode="async"` (`VLLM(..., mode="async")`), traces return an asynchronous generator stream handled by `AsyncVLLMBackend` [src/nnsight/modeling/vllm/async_backend.py:1-44]().

*   **Streaming Iteration**: `async for output in tracer.backend:` yields a `RequestOutput` at each decode step [src/nnsight/modeling/vllm/async_backend.py:10-11]().
*   **Finished Saves**: Saved values are attached **only to the finished output** (`output.finished == True`) via worker collection [src/nnsight/modeling/vllm/async_backend.py:14-30]().
*   **Await Syntax**: `last = await tracer.backend` drains the generator stream and returns the final `RequestOutput` [src/nnsight/modeling/vllm/async_backend.py:15-19]().

```mermaid
sequenceDiagram
    participant Tracer as "VLLMTracer"
    participant Backend as "AsyncVLLMBackend (src/nnsight/modeling/vllm/async_backend.py:59)"
    participant Engine as "vllm_entrypoint (vllm.AsyncLLMEngine)"
    participant Worker as "NNsightGPUModelRunner"

    Tracer->>Backend: "__call__(tracer)"
    Backend->>Engine: "generate(prompts[0], params[0], request_id, ...)"
    loop Stream Generation
        Engine-->>Backend: "RequestOutput (step)"
        Backend-->>Consumer: "yield output"
    end
    Engine-->>Backend: "RequestOutput (finished=True)"
    Backend->>Engine: "acollect(request_id, output)"
    Engine-->>Backend: "entry (dict with saves & error)"
    Backend->>Backend: "_attach_saves(output)"
    Backend-->>Consumer: "yield output with output.saves"
```
Sources: [src/nnsight/modeling/vllm/async_backend.py:1-153]()

---

## 5. Registrations and Server-Side Edits

Using `model.edit(serve=url)` or local `model.edit()` installs a persistent block on the vLLM engine that executes on **every** request processed by the server, including un-traced external traffic [src/nnsight/modeling/vllm/serve/server.py:107-120](). This is handled by the `Registration` class [src/nnsight/modeling/vllm/registration.py:88-114]().

*   **Installation**: Sent via `POST /v1/nnsight/register/{registration_id}` and propagated across workers using collective RPC mechanisms [src/nnsight/modeling/vllm/serve/server.py:107-120](). The server-side `register` endpoint calls `model.vllm_entrypoint.collective_rpc("nnsight_register", ...)` [src/nnsight/modeling/vllm/serve/server.py:136-138]().
*   **Prefix Caching Warning**: Engines utilizing registered blocks must disable prefix caching (`enable_prefix_caching=False`) because cache hits bypass forward passes entirely, omitting hook execution [src/nnsight/modeling/vllm/serve/server.py:124-131](). The `_warn_if_prefix_caching` function checks this [src/nnsight/modeling/vllm/registration.py:56-86]().
*   **Clearing**: Removed via `POST /v1/nnsight/register/{registration_id}/clear` [src/nnsight/modeling/vllm/serve/server.py:143-148](). This calls `model.vllm_entrypoint.collective_rpc("nnsight_clear_registered", ...)` [src/nnsight/modeling/vllm/serve/server.py:148-150]().
*   **Asynchronous Engines**: For `mode="async"` engines, `async with model.edit()` and `aclear()` must be used, as `collective_rpc` is a coroutine that needs to be awaited [src/nnsight/modeling/vllm/registration.py:101-105](), [src/nnsight/modeling/vllm/registration.py:140-147]().

Sources: [src/nnsight/modeling/vllm/registration.py:56-86](), [src/nnsight/modeling/vllm/registration.py:88-114](), [src/nnsight/modeling/vllm/registration.py:101-105](), [src/nnsight/modeling/vllm/registration.py:140-147](), [src/nnsight/modeling/vllm/serve/server.py:107-120](), [src/nnsight/modeling/vllm/serve/server.py:124-131](), [src/nnsight/modeling/vllm/serve/server.py:136-138](), [src/nnsight/modeling/vllm/serve/server.py:143-148](), [src/nnsight/modeling/vllm/serve/server.py:148-150]()

---

## 6. Authentication, Security, and Limitations

### Authentication and Wire Protocol
If started with `--api-key KEY`, the FastAPI server enforces HTTP middleware checks [src/nnsight/modeling/vllm/serve/cli.py:95-106](). All endpoints (except `/health`) require the client to supply matching credentials via the `ndif-api-key` header [src/nnsight/modeling/vllm/serve/cli.py:99-105](), [src/nnsight/modeling/vllm/serve/backend.py:58-60](). The `http.headers` utility function constructs these headers [src/nnsight/modeling/vllm/serve/http.py:28-35]().

### Limitations
*   **CLI Argument Constraints**: Boolean flags must be passed with explicit values (e.g., `--enable-prefix-caching False`), short flags are ignored, and values are restricted to scalars [src/nnsight/modeling/vllm/serve/cli.py:18-23]().
*   **Barrier Incompatibility**: `tracer.barrier(n)` is unsupported in vLLM because requests are scheduled independently as separate worker calls.
*   **Single-Consumption Stream**: Async and served streaming generators are single-use; iterating or awaiting them multiple times returns `None` [src/nnsight/modeling/vllm/async_backend.py:32-34]().
*   **Block Scope and `linecache`**: The server uses `block_scope()` to manage `linecache` and internal caches (`SOURCES`, `BLOCKS`) to prevent collisions when deserializing traces from different clients that might use the same filename (e.g., `<stdin>`) [src/nnsight/modeling/vllm/serve/server.py:73-80](), [src/nnsight/tracing/globals.py:39-63](). This ensures that each trace's source is correctly parsed and compiled without interference from previous requests.

Sources: [src/nnsight/modeling/vllm/async_backend.py:32-34](), [src/nnsight/modeling/vllm/serve/backend.py:58-60](), [src/nnsight/modeling/vllm/serve/cli.py:18-23](), [src/nnsight/modeling/vllm/serve/cli.py:95-106](), [src/nnsight/modeling/vllm/serve/http.py:28-35](), [src/nnsight/modeling/vllm/serve/server.py:73-80](), [src/nnsight/tracing/globals.py:39-63]()

---

# Page: Remote Execution with NDIF

# Remote Execution with NDIF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/remote/api-key-and-config.md](docs/remote/api-key-and-config.md)
- [docs/remote/env-comparison.md](docs/remote/env-comparison.md)
- [docs/remote/index.md](docs/remote/index.md)
- [docs/remote/ndif-overview.md](docs/remote/ndif-overview.md)
- [docs/remote/non-blocking-jobs.md](docs/remote/non-blocking-jobs.md)
- [docs/remote/register-local-modules.md](docs/remote/register-local-modules.md)
- [docs/remote/remote-async.md](docs/remote/remote-async.md)
- [src/nnsight/intervention/backends/remote.py](src/nnsight/intervention/backends/remote.py)
- [src/nnsight/schema/request.py](src/nnsight/schema/request.py)
- [src/nnsight/schema/response.py](src/nnsight/schema/response.py)
- [src/nnsight/util.py](src/nnsight/util.py)
- [tests/test_remote_backend.py](tests/test_remote_backend.py)

</details>



## Purpose and Scope

This page provides a high-level overview of running NNsight traces remotely on NDIF (National Deep Inference Fabric) infrastructure. Remote execution allows users to perform interventions on large models (such as `meta-llama/Llama-3.1-70B`) hosted on shared GPU clusters without needing local weights or hardware, while the client model runs on the `meta` device [docs/remote/ndif-overview.md:13-24]().

This parent page summarizes the architecture spanning request submission, status monitoring, payload serialization, configuration management, and local simulation. For deep technical details, refer to the respective child pages:
- [Remote Backends and Job Lifecycle](#7.1) — RemoteBackend/AsyncRemoteBackend: request envelope, websocket subscribe, blocking vs non-blocking polling, status lifecycle, result download, compression.
- [Serialization System](#7.2) — Source-based function serialization, CustomCloudPickler, persistent objects, request/response schemas, and LocalSimulationBackend for offline validation.
- [ndif Module, API Keys, and Registering Local Code](#7.3) — The nnsight.ndif helpers (login, whoami, status, register), CLI entrypoint, API key/config resolution, and shipping local packages to NDIF.
- [Remote Patterns and Sessions](#7.4) — Remote sessions, dataset sweeps, remote training loops, and remote-specific gotchas.

Sources: [docs/remote/ndif-overview.md:13-24]()

---

## 7.1. Remote Backends and Job Lifecycle

When a trace is executed with `remote=True`, NNsight routes the intervention graph through remote execution backends rather than the local interleaver. The primary client-side drivers are `RemoteBackend` and `AsyncRemoteBackend`, which manage connection setup, payload transport, status updates, and result downloading [src/nnsight/intervention/backends/remote.py:59-75]().

Jobs progress through a strict lifecycle defined by `Status` enumerations (such as `RECEIVED`, `QUEUED`, `PROVISIONING`, `DEPLOYING`, `DISPATCHED`, `RUNNING`, `LOG`, `COMPLETED`, and `ERROR`) [src/nnsight/schema/response.py:23-34](). Clients can wait using blocking WebSockets that stream real-time progress, or opt for non-blocking submission where jobs are polled asynchronously using `blocking=False` [src/nnsight/intervention/backends/remote.py:64-71]().

```mermaid
graph TD
    subgraph "Client-Side"
        A["model.trace(..., remote=True)"] --> B{"RemoteBackend"}
        B --> C["RequestModel.serialize()"]
        C --> D["WebSocket Connect /subscribe (blocking)"]
        C --> E["HTTP POST /request (non-blocking)"]
    end

    subgraph "NDIF Server"
        D --> F["NDIF API Server"]
        E --> F
        F --> G{"Job Processing"}
        G --> H["Model Deployment"]
    end

    subgraph "Client-Side (Updates & Results)"
        F -- "WebSocket Status Updates (ResponseModel)" --> I["StatusDisplay"]
        G -- "Result Download (torch.load)" --> J["_push() to caller's frame"]
        E -- "Poll GET /response/{job_id}" --> K["RemoteBackend.poll()"]
        K --> J
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Remote Backend Lifecycle Architecture**

For details on request envelopes, websocket subscriptions, polling modes, result downloads, and job cost metrics, see [Remote Backends and Job Lifecycle](#7.1).

Sources: [src/nnsight/intervention/backends/remote.py:59-75](), [src/nnsight/schema/response.py:23-34](), [src/nnsight/intervention/backends/remote.py:64-71]()

---

## 7.2. Serialization System

Because remote models reside exclusively on server nodes, entire intervention blocks must be serialized without shipping model weights. NNsight achieves this via source-based function reduction and custom pickling utilities [src/nnsight/schema/request.py:40-49](). The `RequestModel.serialize()` method handles this process, converting a `Tracer` into a binary execution payload [src/nnsight/schema/request.py:38-56]().

The serializer extracts AST representations and referenced local/global variables, turning code blocks into portable payloads. For offline validation, the `LocalSimulationBackend` (invoked via `remote="local"`) deserializes and executes these payloads locally in-process to catch missing references or serialization bugs before hitting production servers [docs/remote/ndif-overview.md:87-102]().

```mermaid
graph TD
    subgraph "Client-Side"
        A["User Intervention Code (Tracer)"] --> B{"RequestModel.serialize()"}
        B --> C["reduce_block(tracer.node, glbls, variables)"]
        C --> D["dumps((tracer, interventions))"]
        D --> E["ZstdCompressor (optional)"]
        E --> F["Serialized Payload (bytes)"]
    end

    subgraph "Local Simulation (remote='local')"
        G["model.trace(..., remote='local')"] --> H{"LocalSimulationBackend"}
        H --> I["RequestModel.deserialize()"]
        I --> J["compile(source, filename, 'exec')"]
        J --> K["Execute Locally (against dispatched model)"]
        K --> L["Validate Serialization/Execution"]
    end

    F -- "Sent to NDIF or LocalSimulationBackend" --> H

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Serialization and Simulation Pipeline**

For details on source extraction, `CustomCloudPickler`, persistent objects, and offline simulation schemas, see [Serialization System](#7.2).

Sources: [src/nnsight/schema/request.py:40-49](), [src/nnsight/schema/request.py:38-56](), [docs/remote/ndif-overview.md:87-102]()

---

## 7.3. ndif Module, API Keys, and Registering Local Code

Authentication and service interaction are managed through the `nnsight.ndif` module and global configuration settings [src/nnsight/ndif.py](). API keys, host endpoints, and compression preferences resolve hierarchically from shipped defaults, user YAML configuration files, and environment variables [src/nnsight/schema/config.py]() [src/nnsight/intervention/backends/remote.py:103-104](). The `nnsight.ndif` module provides helpers like `login`, `whoami`, `status`, and `register` for managing NDIF interactions [docs/remote/api-key-and-config.md:33-36]().

Additionally, users can register local custom modules and helper functions using `nnsight.register()` so that custom code dependencies are correctly packed and shipped alongside the intervention payload [docs/remote/register-local-modules.md:13-16](). This ensures that functions defined in local files or custom packages are available on the remote server [docs/remote/register-local-modules.md:49-52]().

For details on login helpers, CLI entrypoints, config resolution, and shipping local packages, see [ndif Module, API Keys, and Registering Local Code](#7.3).

Sources: [src/nnsight/ndif.py](), [src/nnsight/schema/config.py](), [src/nnsight/intervention/backends/remote.py:103-104](), [docs/remote/api-key-and-config.md:33-36](), [docs/remote/register-local-modules.md:13-16](), [docs/remote/register-local-modules.md:49-52]()

---

## 7.4. Remote Patterns and Sessions

Scaling remote executions often requires managing multiple sequential traces, batching dataset sweeps, or maintaining persistent session state across requests. NNsight supports sessions via `model.session(remote=True)` which bundles several traces into a single NDIF job to share one queue wait and pass values directly between traces server-side [docs/remote/remote-session.md:11-50](). This allows for complex multi-step experiments like activation patching across multiple runs within a single remote job [docs/remote/remote-session.md:31-44]().

Remote-specific patterns require careful handling of asynchronous loops, error propagation, and state boundaries between local scripts and remote worker pods. For example, values shared between traces in a remote session do not need `.save()` unless they are intended to be returned to the client [docs/remote/remote-session.md:48-50](). Asynchronous remote jobs can also be managed using `AsyncRemoteBackend` for non-blocking execution within an `asyncio` event loop [src/nnsight/intervention/backends/remote.py:12-13]().

For details on remote sessions, dataset sweeps, training loops, and remote gotchas, see [Remote Patterns and Sessions](#7.4).

Sources: [docs/remote/remote-session.md:11-50](), [docs/remote/remote-session.md:31-44](), [docs/remote/remote-session.md:48-50](), [src/nnsight/intervention/backends/remote.py:12-13]()

---

# Page: Remote Backends and Job Lifecycle

# Remote Backends and Job Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/remote/ndif-overview.md](docs/remote/ndif-overview.md)
- [src/nnsight/intervention/backends/__init__.py](src/nnsight/intervention/backends/__init__.py)
- [src/nnsight/intervention/backends/remote.py](src/nnsight/intervention/backends/remote.py)
- [src/nnsight/schema/request.py](src/nnsight/schema/request.py)
- [src/nnsight/schema/response.py](src/nnsight/schema/response.py)
- [src/nnsight/util.py](src/nnsight/util.py)
- [tests/test_remote_backend.py](tests/test_remote_backend.py)

</details>



## Purpose and Scope

This page documents remote execution via [`RemoteBackend`][nnsight.intervention.backends.remote.RemoteBackend] and [`AsyncRemoteBackend`][nnsight.intervention.backends.remote.AsyncRemoteBackend] in `nnsight`. When a user invokes a trace with `remote=True` (or inside `model.session(remote=True)`), execution is handed off to a remote NDIF server where the model resides. The backend serializes the captured intervention block and tracer state into a [`RequestModel`][nnsight.schema.request.RequestModel], transmits it over HTTP, manages job synchronization via web sockets or polling, downloads and decompresses results, and pushes saved tensors back into the caller's stack frame.

Sources: [src/nnsight/intervention/backends/remote.py:1-74](), [src/nnsight/schema/request.py:15-33]()

---

## Request Envelope, Serialization, and Compression (`RequestModel`)

Remote execution avoids pickling the underlying model by identifying it through a [`model_key`][nnsight.schema.request.RequestModel.model_key] [src/nnsight/schema/request.py:23](). The execution payload is built via [`RequestModel.serialize()`][nnsight.schema.request.RequestModel.serialize], which reduces the traced AST block using [`reduce_block`][nnsight.intervention.serialization.reduce_block] to capture only the necessary source text, globals, and referenced local variables [src/nnsight/schema/request.py:38-49](). Depending on configuration settings (`CONFIG.API.COMPRESS`), the payload may be compressed using `zstandard` [src/nnsight/schema/request.py:52-55](). On the server side, [`RequestModel.deserialize()`][nnsight.schema.request.RequestModel.deserialize] rebuilds the tracer, compiles the source code, updates `linecache`, and injects captured globals and variables [src/nnsight/schema/request.py:58-98]().

```mermaid
graph TD
    subgraph "ClientSideSpace"
        Tracer["Tracer"] --> RequestModelSerialize["RequestModel.serialize()"]
        RequestModelSerialize -->| "reduce_block()" | CapturedData["Source + Locals + Globals"]
        CapturedData -->| "dumps() & zstd" | CompressedPayload["Compressed Payload Bytes"]
    end
    subgraph "TransmissionSpace"
        CompressedPayload -->| "HTTP POST /request" | NDIFServerAPI["NDIF Server API"]
    end
    subgraph "ServerSideSpace"
        NDIFServerAPI -->| "RequestModel.deserialize()" | RecompiledCode["Recompiled Code & Frame"]
        RecompiledCode -->| "tracer.execute()" | ModelActorExecution["Model Actor Execution"]
    end
```

*Diagram 1: Request serialization and deserialization flow linking client tracers to server execution actors via `RequestModel`.*

Sources: [src/nnsight/schema/request.py:15-98](), [src/nnsight/intervention/backends/remote.py:58-140]()

---

## Status Lifecycle (`Status` and `ResponseModel`)

Remote jobs progress through a defined state machine represented by the [`Status`][nnsight.schema.response.Status] enum [src/nnsight/schema/response.py:23-35](). Each update arrives as a [`ResponseModel`][nnsight.schema.response.ResponseModel] containing an `id`, a `status` enum value, an optional `description`, result `data`, and execution cost metrics in `meta` [src/nnsight/schema/response.py:37-55]().

| Status Enum Value | Description / Meaning |
|-------------------|-----------------------|
| `RECEIVED`        | The server has accepted the HTTP POST request envelope. |
| `QUEUED`          | The job is waiting in the scheduler queue for available worker resources. |
| `PROVISIONING`    | Infrastructure or GPU nodes are being provisioned. |
| `DEPLOYING`       | The model and request environment (e.g., PEFT adapters) are loading onto the worker. |
| `DISPATCHED`      | The job is handed off to the active execution actor. |
| `RUNNING`         | The intervention trace is actively executing against the model forward pass. |
| `COMPLETED`       | Execution finished successfully; results are available for download. |
| `ERROR`           | An exception occurred during remote execution, raising a [`RemoteError`][nnsight.intervention.backends.remote.RemoteError]. |
| `LOG`             | A transient server-side log message (e.g., standard output/print statements from the remote block). |

[`ResponseModel`][nnsight.schema.response.ResponseModel] supports serialization via `pickle()` and deserialization via `unpickle()` using protocol 4 and `torch.save`/`torch.load` on CPU [src/nnsight/schema/response.py:59-74]().

Sources: [src/nnsight/schema/response.py:21-74](), [src/nnsight/intervention/backends/remote.py:54-57]()

---

## Websocket Subscription and Polling (`RemoteBackend` and `AsyncRemoteBackend`)

[`RemoteBackend`][nnsight.intervention.backends.remote.RemoteBackend] supports two primary waiting mechanisms governed by the `blocking` parameter [src/nnsight/intervention/backends/remote.py:58-95]():

1. **Blocking Mode (`blocking=True`, default):** 
   - Opens a persistent websocket connection to `{ws_host}/subscribe` to stream real-time status updates [src/nnsight/intervention/backends/remote.py:65-67, 108]().
   - Posts the serialized request envelope to `{host}/request` [src/nnsight/schema/request.py:38-56]().
   - Listens for status updates until a `COMPLETED` or `ERROR` message is received.

2. **Non-Blocking Mode (`blocking=False`):**
   - Submits the request via HTTP without opening a websocket, obtaining and storing a [`job_id`][nnsight.intervention.backends.remote.RemoteBackend.job_id] [src/nnsight/intervention/backends/remote.py:68-70, 96]().
   - Subsequent calls to `backend(tracer)` or `backend.poll(tracer)` query the server's object store until completion, returning `None` while running and the result dictionary once completed.

[`AsyncRemoteBackend`][nnsight.intervention.backends.remote.AsyncRemoteBackend] provides an asynchronous wrapper around the blocking websocket stream, allowing jobs to be awaited or iterated over via an `asyncio` event loop without blocking execution threads [src/nnsight/intervention/backends/remote.py:12-13, 72-73]() (tested in `tests/test_remote_backend.py` [tests/test_remote_backend.py:60-120]()).

```mermaid
sequenceDiagram
    participant RemoteBackend as "RemoteBackend"
    participant FastAPI as "FastAPI Server"
    participant ObjectStore as "Worker / Object Store"

    RemoteBackend->>FastAPI: "POST /request (RequestModel)"
    FastAPI-->>RemoteBackend: "job_id"
    alt blocking=True
        RemoteBackend->>FastAPI: "WS Connect /subscribe/{job_id}"
        loop Status Polling / Push
            ObjectStore->>FastAPI: "Status Update"
            FastAPI-->>RemoteBackend: "ResponseModel (Status)"
        end
    else blocking=False
        Note over RemoteBackend,FastAPI: "Client polls manually via poll()"
        RemoteBackend->>FastAPI: "GET /response/{job_id}"
        FastAPI-->>RemoteBackend: "ResponseModel (Status)"
    end
```

*Diagram 2: Execution and status synchronization sequence across `RemoteBackend`, FastAPI routes, and worker object stores.*

Sources: [src/nnsight/intervention/backends/remote.py:58-140](), [src/nnsight/schema/response.py:35-52](), [tests/test_remote_backend.py:1-120]()

---

## Result Download, Decompression, and Frame Pushing (`_push`)

When a job reaches `COMPLETED`, results are retrieved, optionally decompressed via `zstandard`, and unpickled using `torch.load(..., map_location="cpu")` [src/nnsight/schema/response.py:60-63](). 

For blocking calls made inside an active trace context, [`RemoteBackend.__call__()`][nnsight.intervention.backends.remote.RemoteBackend.__call__] invokes `self._push(result, tracer)` [src/nnsight/intervention/backends/remote.py:136-138]() which marks returned values as saved via `save(value)` and writes them directly into the caller's local frame variables, making saved activations immediately accessible [src/nnsight/intervention/backends/remote.py:143-151](). Non-blocking and async paths return the saves dictionary directly to the caller rather than injecting into active trace frames [src/nnsight/intervention/backends/remote.py:143-149]().

Sources: [src/nnsight/intervention/backends/remote.py:122-151](), [src/nnsight/schema/response.py:53-63]()

---

## Server Metadata and Cost Reporting (`meta`)

Upon completion (`COMPLETED`) or failure (`ERROR`), the server attaches execution metadata (`meta`) reporting wall-clock runtime (`runtime`), peak GPU memory usage (`max_memory_usage`), and per-GPU breakdown stats (`max_mem_by_gpu`, `max_mem_pct_by_gpu`) [tests/test_remote_backend.py:128-136](). The client preserves this dictionary on the backend instance (`backend.meta`) for performance analysis and profiling [tests/test_remote_backend.py:162-188]().

```mermaid
graph TD
    ServerExecution[("Server Execution")] --> ResponseModel[("ResponseModel")]
    ResponseModel -->|meta: dict| RemoteBackend[("RemoteBackend")]
    RemoteBackend -->|stores as| RemoteBackendMeta["backend.meta"]
    
    subgraph "meta keys"
        direction LR
        runtime["runtime (float)"]
        max_memory_usage["max_memory_usage (int)"]
        max_mem_by_gpu["max_mem_by_gpu (dict[str, int])"]
        max_mem_pct_by_gpu["max_mem_pct_by_gpu (dict[str, float])"]
        alloc_shortfall_by_gpu["alloc_shortfall_by_gpu (dict[str, int])"]
    end
    
    RemoteBackendMeta --> runtime
    RemoteBackendMeta --> max_memory_usage
    RemoteBackendMeta --> max_mem_by_gpu
    RemoteBackendMeta --> max_mem_pct_by_gpu
    RemoteBackendMeta --> alloc_shortfall_by_gpu
```

*Diagram 3: Flow of server-side execution metadata (`meta`) to the client's `RemoteBackend` instance.*

Sources: [src/nnsight/intervention/backends/remote.py:98](), [tests/test_remote_backend.py:128-188](), [docs/remote/ndif-overview.md:48-68]()

---

## Status Display and Logging (`StatusDisplay`)

Client-side status rendering and terminal animations are managed by [`StatusDisplay`][nnsight.intervention.backends.display.StatusDisplay], controlled by `CONFIG.APP.REMOTE_LOGGING` and `CONFIG.APP.DEBUG` [src/nnsight/intervention/backends/remote.py:112-115](). It prints animated status transitions, handles `LOG`-level server stdout streams, and surfaces execution errors as [`RemoteError`][nnsight.intervention.backends.remote.RemoteError] [src/nnsight/intervention/backends/remote.py:54-57]().

Sources: [src/nnsight/intervention/backends/remote.py:35-121](), [src/nnsight/schema/config.py:26-37]()

---

# Page: Serialization System

# Serialization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/adding-a-new-runtime.md](docs/developing/adding-a-new-runtime.md)
- [docs/developing/architecture-overview.md](docs/developing/architecture-overview.md)
- [docs/developing/serialization.md](docs/developing/serialization.md)
- [docs/developing/testing.md](docs/developing/testing.md)
- [src/nnsight/intervention/serialization.py](src/nnsight/intervention/serialization.py)
- [src/nnsight/schema/__init__.py](src/nnsight/schema/__init__.py)
- [tests/test_modeling.py](tests/test_modeling.py)
- [tests/test_serialization.py](tests/test_serialization.py)

</details>



## Purpose and Scope

NNsight serializes traced code for remote execution using source text rather than relying solely on Python bytecode. The serialization module describes this approach as a way to support clients and servers running different Python versions, provided each can parse the source syntax. [src/nnsight/intervention/serialization.py:1-18]()

This page covers source reduction, `CustomCloudPickler` and `CustomCloudUnpickler`, persistent object references, the `RequestModel` transport envelope, and local round-trip validation. [docs/developing/serialization.md:13-20]()

**Sources:** [src/nnsight/intervention/serialization.py:1-18](), [docs/developing/serialization.md:13-20]()

---

## Why Source-Based Serialization vs. Bytecode

Standard `cloudpickle` serializes code as bytecode, which can be incompatible across Python versions. NNsight instead serializes source and recompiles it on the destination runtime. [src/nnsight/intervention/serialization.py:1-15]()

| Concern | Serialization behavior |
|---|---|
| Code representation | `code_reduce` represents code as source text plus the globals and locals it needs. [src/nnsight/intervention/serialization.py:10-15]() |
| Scope filtering | `_referenced_names` finds names from AST `Name` nodes, avoiding treating attribute names as variables. [src/nnsight/intervention/serialization.py:38-52]() |
| Bound names | The reducer excludes names merely bound by the block, while retaining reads, deletions, and augmented-assignment targets. [src/nnsight/intervention/serialization.py:53-79]() |
| Source recovery limits | Dynamic functions with recoverable source can use source-based reduction; the documented design falls back to cloudpickle’s bytecode path when source recovery fails. [docs/developing/serialization.md:57-67]() |

**Sources:** [src/nnsight/intervention/serialization.py:1-15](), [src/nnsight/intervention/serialization.py:38-79](), [docs/developing/serialization.md:57-67]()

---

## Core Components and Mechanisms

### `code_reduce` and Scope Filtering

`code_reduce` reduces source and its enclosing scope into a tuple containing the source and filtered globals and locals. The module describes this as the mechanism used for traced blocks and for dynamic function source and globals. [src/nnsight/intervention/serialization.py:8-15]()

`_referenced_names` parses the source and gathers identifiers from `ast.Name` nodes in `Load` or `Del` context, as well as simple-name targets of augmented assignments. This avoids shipping globals whose names happen to match attributes, and avoids capturing enclosing-scope objects for names the block only binds. [src/nnsight/intervention/serialization.py:38-79]()

The tests exercise these filtering rules, including attribute-name shadowing, nested scopes, assignment and loop targets, augmented assignments, and deleted names. [tests/test_serialization.py:46-106]()

**Sources:** [src/nnsight/intervention/serialization.py:8-15](), [src/nnsight/intervention/serialization.py:38-79](), [tests/test_serialization.py:46-106]()

### `CustomCloudPickler` and `CustomCloudUnpickler`

`CustomCloudPickler` serializes dynamic functions by source when source can be recovered. The documented implementation uses `_lambda_source` for lambdas and dedented inspected source for other functions; closure cell contents are included in the globals used to reconstruct the function. If source recovery raises `OSError` or `TypeError`, the documented behavior falls back to cloudpickle’s bytecode path. [docs/developing/serialization.md:57-67]()

`_lambda_source` parses the surrounding source and selects the lambda corresponding to the function’s code object. It uses parameter names to narrow candidates and, where available, source positions to distinguish same-signature lambdas on one line. [src/nnsight/intervention/serialization.py:82-151]()

`CustomCloudUnpickler` resolves persistent identifiers through its `persistent_objects` mapping; an absent identifier raises `UnknownPersistentIdError`. [docs/developing/serialization.md:68-72]()

**Sources:** [docs/developing/serialization.md:57-72](), [src/nnsight/intervention/serialization.py:82-151]()

---

## Persistent Objects and References

Objects whose `__dict__` contains `_persistent_id` can be represented by that identifier rather than serialized as ordinary object contents. The receiving side resolves the identifier through a `persistent_objects` mapping, allowing large or externally available objects to be referenced without placing them in the payload. [src/nnsight/intervention/serialization.py:16-18]()

The serialization API is documented as `dump`/`dumps` and `load`/`loads`; `load` and `loads` accept `persistent_objects=None` and an optional unpickler override. [docs/developing/serialization.md:97-101]()

**Sources:** [src/nnsight/intervention/serialization.py:16-18](), [docs/developing/serialization.md:97-101]()

---

## Request and Response Schemas

`RequestModel` is the JSON routing envelope for a remote execution request. Its documented fields include `model_key`, `session_id`, `compress`, and `env`; the model itself is identified by `model_key` rather than carried in the envelope. [docs/developing/serialization.md:103-114]()

`RequestModel.serialize` gathers tracer frame locals, reduces the captured intervention block, and serializes the tracer together with the reduced intervention tuple. When compression is enabled, the documented path applies zstd compression at level 6. [docs/developing/serialization.md:115-127]()

`RequestModel.deserialize` reverses that process: it loads the tracer and intervention tuple, recompiles the block, registers source in `linecache`, restores the frame globals and locals, and returns a tracer ready for execution. [docs/developing/serialization.md:119-127]()

**Sources:** [docs/developing/serialization.md:103-127]()

### Request Serialization Data Flow

This diagram maps a traced user block to the serialization and request-envelope entities named in the implementation documentation. [docs/developing/serialization.md:103-127]()

```mermaid
flowchart LR
    subgraph Natural["Natural Language Space"]
        UserTrace["User trace block"]
    end
    subgraph Code["Code Entity Space"]
        RequestSerialize["RequestModel.serialize"]
        ReduceBlock["reduce_block"]
        Dumps["dumps"]
        RequestEnvelope["RequestModel"]
        RequestDeserialize["RequestModel.deserialize"]
        Loads["loads"]
    end
    UserTrace -->|"Capture traced block and scope"| RequestSerialize
    RequestSerialize -->|"Reduce intervention source"| ReduceBlock
    RequestSerialize -->|"Serialize tracer and interventions"| Dumps
    Dumps -->|"Populate binary payload"| RequestEnvelope
    RequestEnvelope -->|"Provide payload for reconstruction"| RequestDeserialize
    RequestDeserialize -->|"Load serialized values"| Loads
```

**Sources:** [docs/developing/serialization.md:103-127]()

### `SerializedFrame` and Function Reconstruction

A real Python frame cannot be pickled, so `SerializedFrame` is used as a picklable stand-in carrying code metadata needed for source lookup and remote tracebacks. Its documented `f_locals` and `f_globals` are empty dictionaries; request serialization carries the relevant variables separately. [docs/developing/serialization.md:129-134]()

`_load_function` reconstructs functions by compiling source and extracting the function code object. The documented implementation registers the source in `linecache`; `_fill` populates function globals after pickle has memoized the function, supporting recursive and mutually recursive functions. [docs/developing/serialization.md:74-85]()

**Sources:** [docs/developing/serialization.md:74-85](), [docs/developing/serialization.md:129-134]()

---

## Local Simulation and Offline Validation (`LocalSimulationBackend`)

The serialization test suite covers `remote="local"` as a dry run of the remote path, alongside `dumps`/`loads` round trips. [tests/test_serialization.py:1-16]()

The provided documentation identifies `LocalSimulationBackend` as the local simulation path and describes its purpose as validating serialization without an active remote NDIF daemon. [docs/developing/serialization.md:6-6]()

### Local Simulation Round-Trip

This diagram connects the user-facing `remote="local"` pattern to the serialization functions and test coverage. The supplied sources establish the local dry-run and round-trip scope, but do not show the backend’s internal call sequence. [tests/test_serialization.py:1-16]()

```mermaid
flowchart LR
    subgraph Natural["Natural Language Space"]
        LocalTrace["Trace with remote equals local"]
    end
    subgraph Code["Code Entity Space"]
        LocalSimulation["LocalSimulationBackend"]
        Dumps["dumps"]
        Loads["loads"]
        SerializationTests["tests/test_serialization.py"]
    end
    LocalTrace -->|"Select local dry-run path"| LocalSimulation
    LocalSimulation -->|"Validate serialization path"| Dumps
    Dumps -->|"Round-trip payload"| Loads
    Loads -->|"Covered by tests"| SerializationTests
```

**Sources:** [tests/test_serialization.py:1-16](), [docs/developing/serialization.md:6-6]()

---

# Page: ndif Module, API Keys, and Registering Local Code

# ndif Module, API Keys, and Registering Local Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/api-quick-reference.md](docs/reference/api-quick-reference.md)
- [docs/remote/api-key-and-config.md](docs/remote/api-key-and-config.md)
- [docs/remote/env-comparison.md](docs/remote/env-comparison.md)
- [docs/remote/index.md](docs/remote/index.md)
- [docs/remote/non-blocking-jobs.md](docs/remote/non-blocking-jobs.md)
- [docs/remote/register-local-modules.md](docs/remote/register-local-modules.md)
- [docs/remote/remote-async.md](docs/remote/remote-async.md)
- [docs/remote/status-and-availability.md](docs/remote/status-and-availability.md)
- [src/nnsight/ndif.py](src/nnsight/ndif.py)
- [tests/test_login.py](tests/test_login.py)
- [tests/test_ndif.py](tests/test_ndif.py)

</details>



## Purpose and Scope

This page documents the client-side infrastructure provided by `nnsight.ndif` [src/nnsight/ndif.py:1-10](), configuration resolution and persistence managed by `src/nnsight/schema/config.py`, and module-level helper functions for authentication, service availability checks, and registering local code for remote execution on NDIF servers [src/nnsight/ndif.py:31-61]().

---

## 1. Overview and Architecture

The `nnsight.ndif` module coordinates user identity, service monitoring, and local code packaging for transport via the remote backend. Configuration is handled centrally by the `Config` singleton `CONFIG` [src/nnsight/schema/config.py:93-165]().

### Diagram: Configuration Resolution (Natural Language to Code Entity Space)

```mermaid
graph TD
    UserYaml["UserConfigFile:~/.config/nnsight/config.yaml"] -->|MergedBy| ConfigLoad[Config.load]
    DefaultsYaml["ShippedDefaults:src/nnsight/config.yaml"] -->|BaseValues| ConfigLoad
    EnvVars["EnvironmentVariables:NDIF_HOST_NDIF_API_KEY"] -->|Overrides| ConfigLoad
    ColabSecret["ColabUserdata:google.colab.userdata.get"] -->|FallsBack| ConfigLoad
    ConfigLoad --> ConfigSingleton[ConfigSingleton:CONFIG]
    ConfigSingleton --> ApiSubModel[ApiConfig:CONFIG.API]
    ConfigSingleton --> AppSubModel[AppConfig:CONFIG.APP]

    subgraph "NaturalLanguageSpace"
        UserYaml
        DefaultsYaml
        EnvVars
        ColabSecret
    end

    subgraph "CodeEntitySpace"
        ConfigLoad
        ConfigSingleton
        ApiSubModel
        AppSubModel
    end
```
Sources: [src/nnsight/schema/config.py:51-165](), [src/nnsight/config.yaml:1-14]()

---

## 2. API Key and Configuration System (`CONFIG`)

Configuration parameters are structured within the `Config` class [src/nnsight/schema/config.py:93-165]() and exposed globally as `CONFIG`.

### Configuration Precedence and Loading

Configuration loading follows a multi-tier precedence model implemented in `Config.load()` [src/nnsight/schema/config.py:106-117]():
1. Baseline configuration parsed from `src/nnsight/config.yaml` [src/nnsight/config.yaml:1-14]().
2. User overrides loaded from `$XDG_CONFIG_HOME/nnsight/config.yaml` (or `~/.config/nnsight/config.yaml`) [src/nnsight/schema/config.py:60-66]().
3. Environment variable overrides (`NDIF_HOST`, `NDIF_API_KEY`, `NNSIGHT_DEBUG`, etc.) [src/nnsight/schema/config.py:119-145]().
4. Google Colab userdata secrets accessed via `google.colab.userdata.get("NDIF_API_KEY")` [src/nnsight/schema/config.py:134-140]().

### Configuration Sub-Models

| Sub-Model Attribute | Code Symbol & Path | Default Value | Role |
| :--- | :--- | :--- | :--- |
| `CONFIG.API.HOST` | `ApiConfig.HOST` [src/nnsight/schema/config.py:16-17]() | `https://api.ndif.us` | Base URL for remote backend RPCs and status endpoints. |
| `CONFIG.API.APIKEY` | `ApiConfig.APIKEY` [src/nnsight/schema/config.py:18-20]() | `None` | Authentication token supplied in request headers (`ndif-api-key`). |
| `CONFIG.API.COMPRESS` | `ApiConfig.COMPRESS` [src/nnsight/schema/config.py:21-23]() | `True` | Enables zstd compression on serialized request payloads. |
| `CONFIG.APP.DEBUG` | `AppConfig.DEBUG` [src/nnsight/schema/config.py:26-35]() | `False` | Toggles verbose payload logging and raw greenlet/C backtraces. |
| `CONFIG.APP.PYMOUNT` | `AppConfig.PYMOUNT` [src/nnsight/schema/config.py:38-42]() | `True` | Mounts `.save()` globally process-wide. |

### Persistence

API keys and settings can be saved permanently by invoking `CONFIG.set_default_api_key()` or `CONFIG.save()` [src/nnsight/schema/config.py:153-163]():

```python
from nnsight import CONFIG

CONFIG.set_default_api_key("YOUR_API_KEY")
```
Sources: [src/nnsight/schema/config.py:1-165](), [src/nnsight/config.yaml:1-14]()

---

## 3. NDIF CLI and User Helpers (`login`, `whoami`, `status`, `compare`)

The `nnsight.ndif` module provides helper methods and CLI command handlers for identity management, cluster observation, and environment comparison [src/nnsight/ndif.py:1-12]().

### Authentication Flow (`login`, `whoami`)

- **`nnsight.login(api_key: Optional[str] = None)`**: Interactively prompts for an API key via `getpass.getpass()`, validates it against the `/whoami` endpoint, and persists it via `CONFIG.set_default_api_key()` [src/nnsight/schema/config.py:159-162](), [tests/test_login.py:34-40]().
- **`nnsight.whoami(api_key: Optional[str] = None)`**: Issues an HTTP `GET` request to `/whoami` with the header `ndif-api-key`, returning a dictionary containing user metadata (`email`, `tags`) [tests/test_login.py:73-84]().

### Service and Model Availability (`status`)

- **`nnsight.status(raw: bool = False)`**: Queries the `/status` endpoint via `_get()` [src/nnsight/ndif.py:117-132]() and returns an `NdifStatus` instance [src/nnsight/ndif.py:134-144]() which formats active deployments into an ANSI-colored summary table [src/nnsight/ndif.py:187-203]().

| Deployment State | Code Symbol | Description |
| :--- | :--- | :--- |
| `RUNNING` | `NdifStatus.Status.UP` [src/nnsight/ndif.py:147]() | Fully loaded and accepting requests. |
| `DEPLOYING` | `NdifStatus.Status.REDEPLOYING` [src/nnsight/ndif.py:148]() | Provisioning or downloading weights (requests queue). |
| `UNHEALTHY` | `NdifStatus.Status.DOWN` [src/nnsight/ndif.py:149]() | Deployment encountered an unrecoverable error. |

### Environment Comparison (`compare`)

- **`nnsight.compare()`**: Compares the local Python environment (version, installed packages) with the remote NDIF environment. It fetches remote environment details via `_get()` [src/nnsight/ndif.py:117-132]() to the `/env` endpoint and presents a formatted table highlighting mismatches, especially for critical packages like `nnsight`, `transformers`, and `torch` [src/nnsight/ndif.py:25-26](). This helps debug "works locally, fails remotely" issues [docs/remote/env-comparison.md:13-19]().

```python
import nnsight

print(nnsight.compare())
```

Sources: [src/nnsight/ndif.py:1-203](), [tests/test_login.py:1-84](), [tests/test_ndif.py:1-179](), [docs/remote/env-comparison.md:1-97]()

---

## 4. Registering Local Code for Remote Execution (`register`)

When executing traces remotely (`remote=True`), local custom modules must be transmitted to the server so they can be unpickled and executed [src/nnsight/ndif.py:31-61]().

### Diagram: Module Registration & Serialization (Natural Language to Code Entity Space)

```mermaid
graph TD
    UserScript["UserScript:import_mymodule"] -->|PassedTo| RegisterFn[ndif.register]
    RegisterFn -->|Modifies| PicklezValue[cloudpickle.register_pickle_by_value]
    PicklezValue -->|Populates| TargetSet[_PICKLE_BY_VALUE_MODULES]
    TargetSet -->|ReadBy| Serializer[RequestModel.serialize]
    Serializer -->|BundlesSource| Payload[RemoteRequestPayload]

    subgraph "NaturalLanguageSpace"
        UserScript
        Payload
    end

    subgraph "CodeEntitySpace"
        RegisterFn
        PicklezValue
        TargetSet
        Serializer
    end
```
Sources: [src/nnsight/ndif.py:31-61](), [src/nnsight/schema/request.py:38-56]()

### Manual Registration API

For third-party packages installed normally via pip or custom local modules not automatically detected by the working directory scanner, use `ndif.register()` [src/nnsight/ndif.py:31-61]():

```python
import nnsight
import my_custom_package

nnsight.register(my_custom_package)

with model.trace("Prompt", remote=True):
    out = my_custom_package.evaluate(model.output).save()
```

`ndif.register()` updates `_PICKLE_BY_VALUE_MODULES` [src/nnsight/ndif.py:52-60](). During remote payload construction, `RequestModel.serialize()` serializes the source code of registered modules by value, allowing the remote worker to reconstruct them via `RequestModel.deserialize()` [src/nnsight/schema/request.py:38-98]().

### Auto-registration of Local Modules

The `RemoteBackend` automatically calls `nnsight.ndif.pull_env()` before its first request [docs/remote/register-local-modules.md:50-52](). This function identifies modules importable from your working tree (not `site-packages`/`dist-packages`) and registers them for by-value serialization [src/nnsight/ndif.py:500-520](). This means helper files on `sys.path` and functions defined in your top-level script are shipped without explicit `register()` calls.

Manual registration is still necessary for:
- Editable installs (`pip install -e .`) which appear as installed packages and are skipped by auto-registration [docs/remote/register-local-modules.md:55-56]().
- Packages located outside the working tree or `site-packages` that are not detected [docs/remote/register-local-modules.md:57-58]().

Sources: [src/nnsight/ndif.py:31-61](), [src/nnsight/schema/request.py:15-98](), [docs/remote/register-local-modules.md:1-64]()

---

## 5. Technical Summary Table

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `Config` | [src/nnsight/schema/config.py:93-165]() | Centralized configuration singleton loader and persistence manager. |
| `ApiConfig` | [src/nnsight/schema/config.py:13-24]() | Schema definitions for NDIF host URL, API key, and payload compression. |
| `AppConfig` | [src/nnsight/schema/config.py:26-49]() | Schema definitions for client-side debugging, logging, and `.save()` mounting. |
| `ndif.register` | [src/nnsight/ndif.py:31-61]() | Registers local/third-party modules for source-based pickling by value. |
| `NdifStatus` | [src/nnsight/ndif.py:134-144]() | Dict-like deployment status wrapper with ANSI table rendering. |
| `EnvComparison` | [src/nnsight/ndif.py:300-310]() | Object representing the comparison between local and remote environments. |
| `RequestModel` | [src/nnsight/schema/request.py:15-98]() | Serialization envelope serializing code sources and registered packages. |

Sources: [src/nnsight/ndif.py:1-203](), [src/nnsight/schema/config.py:1-165](), [src/nnsight/schema/request.py:15-98]()

---

# Page: Remote Patterns and Sessions

# Remote Patterns and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/patterns/index.md](docs/patterns/index.md)
- [docs/patterns/remote-dataset-sweep.md](docs/patterns/remote-dataset-sweep.md)
- [docs/patterns/remote-training.md](docs/patterns/remote-training.md)
- [docs/remote/remote-session.md](docs/remote/remote-session.md)
- [docs/remote/remote-trace.md](docs/remote/remote-trace.md)

</details>



Remote patterns and sessions enable executing complex, multi-step experimental workflows, dataset evaluations, and parameter training loops directly on NDIF remote infrastructure without incurring redundant queue times, excessive transport overhead, or client-side memory bottlenecks. This document covers remote session mechanics, job monitoring, cost analysis, dataset sweeps, remote training loops, and remote-specific troubleshooting patterns.

## 1. Remote Sessions Architecture and Data Flow

A session bundles several traces into a **single** NDIF job: the whole session block is serialized as one request, queued once, executed contiguously on the server, and the saved values come back together [docs/remote/remote-session.md:12-14](). This is the way to run a multi-step experiment (clean run, corrupted run, patched run) without paying the queue cost three times [docs/remote/remote-session.md:14-15]().

### Implementation and Serialization Mechanics

When a session exits, `RemoteBackend.__call__()` compiles the active session graph. The client serializes the block using `RequestModel.serialize()` [src/nnsight/schema/request.py]() which extracts the AST source via `reduce_block` and packages captured globals and local variables. The model itself is never serialized; it is referenced by its `model_key`.

Cross-trace communication inside a session occurs entirely in-memory on the remote server. Intermediate activations (e.g., hidden states computed in an early trace) can be referenced directly in subsequent traces within the same session block without invoking `.save()`, because they do not cross the serialization boundary until explicitly requested [docs/remote/remote-session.md:48-52]().

```mermaid
graph TD
    subgraph "ClientProcess"
        A["model.session(remote=True)"] --> B["RequestModel.serialize()"]
        B --> C["RemoteBackend.__call__()"]
        C -->|POST / Websocket Subscribe| D["NDIFServerAPI"]
    end

    subgraph "ServerProcess"
        D --> E["RequestModel.deserialize()"]
        E --> F["Interleaver/MediatorExecution"]
        F -->|Model weights & intermediate tensors| G["ServerGPUModel"]
        F --> H["ResponseModel.pickle()"]
        H -->|Compressed Result Stream| C
    end

    C -->|Push Saves to Frame| I["LocalVariablesPopulated"]

    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Remote Session Execution Flow*

Sources: [src/nnsight/intervention/backends/remote.py](), [src/nnsight/schema/request.py](), [src/nnsight/schema/response.py](), [docs/remote/remote-session.md]()

## 2. Remote Dataset Sweeps

When evaluating models across hundreds or thousands of prompts (e.g., benchmarking or scoring probes), streaming raw datasets from a local client to NDIF introduces prohibitive network overhead. Remote dataset sweeps execute data loading and inference evaluation entirely on the remote server.

### Optimization Strategies

1.  **Server-Side Data Loading:** Import dataset utilities like `datasets` directly inside the remote session block [docs/patterns/remote-dataset-sweep.md:30-31](). Because dataset objects (such as HuggingFace arrow files) are memory-mapped and optimized for the server filesystem, loading them locally on the client and attempting to pickle them fails with `FileNotFoundError` or serialization errors [docs/patterns/remote-dataset-sweep.md:35-38]().
2.  **On-Server Reduction:** Reduce intermediate activations or logits to scalars or small summaries *before* calling `.save()`. Returning full residual streams or probability distributions for thousands of examples will saturate network bandwidth and fail remote memory quotas [docs/patterns/remote-dataset-sweep.md:80-81]().

```python
import nnsight
from nnsight import TransformersModel

model = TransformersModel("openai-community/gpt2")
good = model.tokenizer.encode(" good")[0]
bad  = model.tokenizer.encode(" bad")[0]

with model.session(remote=True) as session:
    import torch
    from datasets import load_dataset

    rows = load_dataset("nyu-mll/glue", "sst2", split="train[:40]")
    tally = nnsight.save({"n": 0, "correct": 0})

    for start in range(0, len(rows), 10):
        batch = rows[start : start + 10]
        with model.trace(batch["sentence"]):
            logits = model.output.logits[:, -1]
            pred = (logits[:, good] > logits[:, bad]).long().cpu()   # zero-shot sentiment guess
        tally["n"] += len(pred)
        tally["correct"] += int((pred == torch.tensor(batch["label"])).sum())

    print(f"server saw {tally['n']} rows")

print(tally)
```

```mermaid
graph TD
    subgraph "ClientSide"
        A["model.session(remote=True)"] --> B["SendCompressedPayload"]
        H["ReceiveScalarTally"] <-- C["DownloadResponseModel.data"]
    end

    subgraph "NDIFServerSide"
        B --> D["load_dataset() on Server"]
        D --> E["BatchEvaluationLoop"]
        E --> F["ComputeReduction"]
        F --> G["nnsight.save(tally)"]
        G --> H
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Remote Dataset Sweep Data Flow*

Sources: [docs/patterns/remote-dataset-sweep.md](), [src/nnsight/intervention/backends/remote.py](), [src/nnsight/schema/request.py]()

## 3. Remote Training Loops

Training small auxiliary modules (such as LoRA adapters, linear probes, or steering vectors) against frozen remote base models requires executing the entire optimization loop—including parameter initialization, forward passes, gradient calculations via `backward()`, and optimizer steps—within a single session block [docs/patterns/remote-training.md]().

### Core Execution Requirements

*   **Server-Side Parameter Creation:** Parameters and optimizers must be instantiated *inside* the remote session block. If instantiated client-side, the tensors default to CPU and `meta` devices, rendering optimizers ineffective [docs/patterns/remote-training.md:41-44]().
*   **Device and Dtype Synchronization:** Because client-side code executes before serialization, module devices and dtypes must be queried dynamically at runtime from target envoys (`module.device`) to prevent device-mismatch errors [docs/remote/remote-trace.md:101]().
*   **Optimizer State Management:** Optimizers running client-side cannot receive gradients computed server-side during `backward()`. The optimizer must run inside the session context so that gradient updates synchronize with server-resident weights [docs/patterns/remote-training.md:124-126]().

```python
import torch, nnsight
from nnsight import TransformersModel

model = TransformersModel("meta-llama/Llama-3.1-70B")
module = model.model.layers[-1].mlp

with model.scan(" "):
    dim = module.output.shape[-1].save()


class LoRA(torch.nn.Module):
    def __init__(self, module, dim, rank, WA=None, WB=None):
        # Named, not bare: a shipped class is recompiled outside any class body,
        # so `super()` has no __class__ cell to read.
        super(LoRA, self).__init__()
        self.module = module
        # Built wherever this runs — on the server — so put the parameters on the
        # device holding the module, not the CPU torch would default to.
        device = module.device
        WA = torch.randn(dim, rank) if WA is None else WA
        WB = torch.zeros(rank, dim) if WB is None else WB
        self.WA = torch.nn.Parameter(WA.to(device), requires_grad=True)
        self.WB = torch.nn.Parameter(WB.to(device), requires_grad=True)

    def __call__(self):
        hidden = self.module.input
        # float32 adapter, bfloat16 model: cast into and back out of the adapter.
        delta = torch.matmul(torch.matmul(hidden.to(self.WA.dtype), self.WA), self.WB)
        self.module.output = delta.to(hidden.dtype) + self.module.output

    def parameters(self):
        return [self.WA, self.WB]


with model.session(remote=True) as session:
    from datasets import load_dataset

    rows = load_dataset("nyu-mll/glue", "sst2", split="train[:5000]")

    adapter = LoRA(module, dim, 4)
    # lr is high because WA starts at an unscaled randn and WB at zero, so the
    # product starts at 0 and the effective step on the composed update is far
    # smaller than lr suggests. Scale WA down (e.g. * 0.01) if you prefer a
    # conventional 1e-3.
    optimizer = torch.optim.AdamW(adapter.parameters(), lr=3)

    for start in range(0, len(rows), 10):
        batch = rows[start : start + 10]
        labels = torch.tensor(batch["label"])

        with model.trace(batch["sentence"]):
            adapter()
            logits = model.lm_head.output
            loss = torch.nn.functional.cross_entropy(
                logits[:, -1], labels.to(logits.device)
            )
            loss.backward()

        optimizer.step()
        optimizer.zero_grad()
        print(f"loss {loss.item():.4f}  |WB| {adapter.WB.norm().item():.4f}")

    # Plain tensors, not the adapter: it holds an Envoy pointing at a module that
    # only exists on the server.
    trained_WA = adapter.WA.detach().save()
    trained_WB = adapter.WB.detach().save()
```

Sources: [docs/patterns/remote-training.md](), [docs/remote/remote-trace.md](), [src/nnsight/intervention/serialization.py]()

## 4. Job Status Lifecycle, Cost Tracking, and Simulation

When jobs are dispatched to NDIF, they progress through a defined status lifecycle managed by `ResponseModel` [src/nnsight/schema/response.py]() and displayed via `StatusDisplay` [src/nnsight/intervention/backends/display.py]().

### Job Status Values

| Status | Meaning |
| :--- | :--- |
| `RECEIVED` | Request validated and accepted by the server [docs/remote/remote-trace.md:44]() |
| `QUEUED` | Waiting in the target model's scheduling queue [docs/remote/remote-trace.md:44]() |
| `PROVISIONING` | Bringing cluster capacity online for the model [docs/remote/remote-trace.md:44]() |
| `DEPLOYING` | Model weights and deployment runtime initializing [docs/remote/remote-trace.md:44]() |
| `DISPATCHED` | Forwarded to a ready model worker; about to execute [docs/remote/remote-trace.md:44]() |
| `RUNNING` | Intervention block actively executing on server hardware [docs/remote/remote-trace.md:44]() |
| `LOG` | Transient `print(...)` output emitted during execution [docs/remote/remote-trace.md:44]() |
| `COMPLETED` | Execution finished successfully; results ready for download [docs/remote/remote-trace.md:44]() |
| `ERROR` | Server-side exception encountered; raises `RemoteError` [docs/remote/remote-trace.md:44]() |

### Cost Metrics and Resource Accounting

Upon completion, `tracer.backend.meta` provides execution telemetry and resource consumption statistics.

```python
with model.trace("Hello", remote=True) as tracer:
    out = model.lm_head.output.save()

meta = tracer.backend.meta
runtime = meta.get("runtime")
peak_mem = meta.get("max_mem_by_gpu")
```

*   `runtime`: Wall-clock execution time of the block in seconds.
*   `max_mem_by_gpu`: Peak allocated bytes consumed *in addition* to resident model weights, keyed by string GPU ID (`"0"`).
*   `alloc_shortfall_by_gpu`: Recorded during out-of-memory (OOM) exceptions, indicating the memory deficit that caused refusal.

### Local Simulation Testing (`remote="local"`)

Before running large-scale jobs against live infrastructure, validate serialization and environment compatibility using `remote="local"`, which invokes `LocalSimulationBackend` [src/nnsight/intervention/backends/local.py]():

```python
model = TransformersModel("openai-community/gpt2", dispatch=True)

with model.trace("The Eiffel Tower is in the city of", remote="local"):
    logit = model.lm_head.output[0][-1].argmax(dim=-1).save()

print(model.tokenizer.decode(logit))   # ' Paris'
```

Sources: [docs/remote/remote-trace.md](), [src/nnsight/schema/response.py](), [src/nnsight/intervention/backends/display.py](), [src/nnsight/intervention/backends/local.py]()

## 5. Remote Gotchas and Troubleshooting

Operating across the client-server boundary introduces specific behavioral traps. Review the following failure modes when designing remote sessions:

| Symptom | Root Cause | Correct Pattern |
| :--- | :--- | :--- |
| **Returned variable is `None`** | Variable was not marked with `.save()`; un-saved values are dropped server-side [docs/remote/remote-trace.md:49-50](). | `h = model.output.save()` |
| **External list `.append()` is empty** | A list created outside the remote trace block lives on the client process; server-side mutations are discarded [docs/remote/remote-session.md:72-73](). | Create containers inside the session using `nnsight.save([])`. |
| **`RuntimeError: Expected all tensors to be on the same device`** | Shipped client-side tensors default to CPU, whereas the server model resides on sharded GPUs [docs/remote/remote-trace.md:101](). | `direction.to(hidden.device, hidden.dtype)` |
| **`super(): __class__ cell not found`** | Custom classes shipped via serialization fail when defined inline without explicit class arguments to `super()` [docs/remote/remote-trace.md:102](). | `super(MyClass, self).__init__()` |
| **Optimizer updates have no effect** | Optimizer instantiated client-side over remote parameters acts as a no-op because server gradients never reach client optimizers [docs/patterns/remote-training.md:124-126](). | Instantiate `torch.optim` inside the `model.session(remote=True)` block. |

Sources: [docs/remote/remote-trace.md](), [docs/remote/remote-session.md](), [docs/patterns/remote-training.md]()

---

# Page: Source Tracing

# Source Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/generate.md](docs/usage/generate.md)
- [docs/usage/source.md](docs/usage/source.md)
- [src/nnsight/intervention/source.py](src/nnsight/intervention/source.py)
- [tests/test_source.py](tests/test_source.py)

</details>



## Purpose and Scope

Source tracing exposes operation-level observation and intervention inside a module’s `forward`, where ordinary module-level access does not expose the individual operations performed between a module’s inputs and outputs [src/nnsight/intervention/source.py:3-13](). It makes calls and assignments inside the forward addressable through `.source` [src/nnsight/intervention/source.py:15-32](), complementing access to a module’s own input and output [src/nnsight/intervention/source.py:49-50]().

This parent page summarizes the role of `.source` and points to the detailed guides. For usage patterns, operation access, recursive `.source`, and iteration, see [Using .source](#8.1). For AST rewriting and implementation details, see [Source Internals](#8.2).

Sources: [src/nnsight/intervention/source.py:3-32](), [src/nnsight/intervention/source.py:49-50]()

## Overview of Source Tracing

The interleaver observes values at locations provided to it; module inputs and outputs are two such locations. Source tracing adds locations within a module’s forward so intermediate operations can also be observed or changed [src/nnsight/intervention/source.py:3-13](). Calls and assignments are wrapped as operations, with call inputs and outputs made available for intervention and a skip gate able to bypass a call [src/nnsight/intervention/source.py:15-32]().

Source tracing is exposed as `envoy.source`; its operation handles offer `.input`, `.inputs`, `.output`, and `.skip` at a finer level than the module envoy [src/nnsight/intervention/source.py:49-50](). The two child pages cover the user-facing workflow and the machinery behind it: see [Using .source](#8.1) and [Source Internals](#8.2).

Sources: [src/nnsight/intervention/source.py:3-13](), [src/nnsight/intervention/source.py:15-32](), [src/nnsight/intervention/source.py:49-50]()

### Natural Language to Code Entity Mapping

This diagram connects the source-tracing concepts to the identifiers used by the implementation: `State`, `Controller`, `OP`, and `BIND` [src/nnsight/intervention/source.py:74-93](), alongside the operation handles exposed through `.source` [src/nnsight/intervention/source.py:49-50]().

Title: "Source Tracing Concepts and Entities"
```mermaid
graph TD
    Need["Observe operations inside forward"] --> Source["envoy.source"]
    Source --> State["State"]
    State --> Controller["Controller"]
    Controller --> OP["__nnsight_op__"]
    OP --> Handle["Interleaver.handle"]
    OP --> BIND["__nnsight_bind__"]
    Handle --> Access[".input / .inputs / .output / .skip"]
```

Sources: [src/nnsight/intervention/source.py:3-19](), [src/nnsight/intervention/source.py:49-50](), [src/nnsight/intervention/source.py:74-93]()

### Operation Interception Flow

Calls and assignments in the forward are rewritten to route values through `__nnsight_op__`; the helper brackets calls with `Interleaver.handle` and assignments use `__nnsight_bind__` [src/nnsight/intervention/source.py:15-32](), [src/nnsight/intervention/source.py:74-85]().

Title: "Forward Operation Interception"
```mermaid
graph LR
    Forward["module forward"] --> Rewrite["rewrite calls and assignments"]
    Rewrite --> OP["__nnsight_op__"]
    OP --> Handle["Interleaver.handle"]
    Rewrite --> BIND["__nnsight_bind__"]
    Handle --> Input[".input"]
    Handle --> Output[".output"]
    Handle --> Skip[".skip"]
```

Sources: [src/nnsight/intervention/source.py:15-32](), [src/nnsight/intervention/source.py:74-85]()

## Using .source

Use `.source` when the value of interest is inside a module’s forward rather than at a module boundary. The operation listing includes calls and assignments; operation names are based on the called function or assigned name, with occurrence counters [src/nnsight/intervention/source.py:15-32](). The child guide explains how to discover and access operations, read or intervene on their values, drill recursively into called functions, and work with `tracer.iter[:]`.

For practical patterns and details, see [Using .source](#8.1).

Sources: [src/nnsight/intervention/source.py:15-32]()

## Source Internals

The implementation rewrites a module’s forward so that calls and assignments pass through the operation wrapper [src/nnsight/intervention/source.py:15-32](). A per-module `State` tracks source and skip state, while the controller runs the module body and hands off module inputs and outputs; the controller is inert outside a trace [src/nnsight/intervention/source.py:40-47](), [src/nnsight/intervention/source.py:118-139]().

The source subsystem also defines `Compiled` as a record of instrumented code, operation names, source-line mappings, and original source text [src/nnsight/intervention/source.py:109-116](). For AST rewriting, accessors and envoys, caching, decorators, and `torch.compile` compatibility, see [Source Internals](#8.2).

Sources: [src/nnsight/intervention/source.py:40-47](), [src/nnsight/intervention/source.py:109-139]()

---

# Page: Using .source

# Using .source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/generate.md](docs/usage/generate.md)
- [docs/usage/source.md](docs/usage/source.md)
- [src/nnsight/intervention/source.py](src/nnsight/intervention/source.py)
- [tests/test_source.py](tests/test_source.py)

</details>



## Purpose and Scope
This page covers the technical usage and architecture of `.source`, NNsight's mechanism for operation-level introspection and intervention inside a module's `forward` method [src/nnsight/intervention/source.py:1-13](), [docs/usage/source.md:9-19](). While a standard `Envoy` provides access only to a module's high-level `.input` and `.output` via its `Controller`, `.source` parses the module's Python source via Abstract Syntax Tree (AST) rewriting, transforming individual call sites and variable assignments into addressable operation nodes bracketed by the interleaver [src/nnsight/intervention/source.py:15-32](), [docs/usage/source.md:11-16]().

Sources: [src/nnsight/intervention/source.py:1-51](), [docs/usage/source.md:1-19]()

---

## Architecture: Natural Language Space to Code Entity Space

The following diagram bridges high-level user concepts regarding source tracing with the concrete classes and functions in the codebase.

Title: "Source Tracing Architecture and Code Entities"
```mermaid
graph TD
    UserConcept[""High-Level Operation Interception""] --> EnvoyClass[""Envoy (src/nnsight/intervention/envoy.py)""]
    EnvoyClass --> SourceProperty[""Envoy.source eproperty""]
    SourceProperty --> SourceClass[""Source Class (src/nnsight/intervention/source.py)""]
    SourceClass --> ASTInstrument[""Instrument ast.NodeTransformer""]
    ASTInstrument --> OpCall[""__nnsight_op__ & __nnsight_bind__""]
    OpCall --> InterleaverHandle[""Interleaver.handle (src/nnsight/intervention/interleaver.py)""]
    
    subgraph "Code Entity Space"
        EnvoyClass
        SourceProperty
        SourceClass
        ASTInstrument
        OpCall
        InterleaverHandle
    end
    
    subgraph "Natural Language Space"
        UserConcept
    end
```
Sources: [src/nnsight/intervention/source.py:1-51](), [docs/usage/source.md:1-19]()

---

## Core Concepts: Operation-Level Interception

When `.source` is accessed on an `Envoy`, NNsight inspects the module's `forward` method, parses its AST, and rewrites every function/method call `fn(*args, **kwargs)` into `__nnsight_op__("source.{name}_{n}", fn, *args, **kwargs)` [src/nnsight/intervention/source.py:15-18](), [docs/usage/source.md:11-16](). Additionally, assignments `x = value` are rewritten into `x = __nnsight_op__("source.x_{n}", __nnsight_bind__, value)`, allowing intermediate products, slices, and loop states to be accessed or modified [src/nnsight/intervention/source.py:25-31](), [docs/usage/source.md:16-19]().

At runtime, `__nnsight_op__` (defined as `OP` [src/nnsight/intervention/source.py:75]()) invokes `Interleaver.handle`, presenting three intervention points for each operation:
1. **`.input` / `.inputs`**: Read or replace arguments before execution.
2. **`.skip()`**: Bypass the operation entirely by supplying a custom return value.
3. **`.output`**: Read or replace the return value after execution.

The `__nnsight_bind__` function (defined as `BIND` [src/nnsight/intervention/source.py:78]()) is a simple identity function `bind(value: Any) -> Any: return value` [src/nnsight/intervention/source.py:81-85]() used for assignment operations.

Sources: [src/nnsight/intervention/source.py:1-51](), [docs/usage/source.md:11-39]()

---

## Discovering and Naming Operations

Operation names follow a deterministic convention based on the dotted callee or target variable name, followed by an occurrence index (`<dotted_callee>_<occurrence>`) [docs/usage/source.md:54-65](). Indices are assigned in **execution order**, meaning nested calls run inner-first and receive lower occurrence numbers [src/nnsight/intervention/source.py:22-24](), [docs/usage/source.md:63-65]().

For example, in an `MLP` module, the operations are listed in execution order: `self_fc1_0`, `torch_relu_0`, `h_0`, `self_fc2_0` [tests/test_source.py:231-235](). The `repr()` of a `Source` object shows the annotated source code with labels for each operation [tests/test_source.py:242-251]().

Title: "Runtime Operation Execution and Interleaver Flow"
```mermaid
graph TD
    ModuleForward[""Module.forward (Instrumented)""] --> OpEncounter[""Encounter __nnsight_op__""]
    OpEncounter --> InterleaverHandle[""Interleaver.handle(location)""]
    InterleaverHandle --> CheckEvent[""Check Pending Events VALUE/SWAP/SKIP""]
    CheckEvent -->|Skip Event| SkipOp[""Bypass Operation / Return Swapped Value""]
    CheckEvent -->|Normal Execution| RunCall[""Execute Target Function or Bind Value""]
    RunCall --> ServeOutput[""Expose .output to Interventions""]
    ServeOutput --> ContinueForward[""Resume Execution""]
```
Sources: [src/nnsight/intervention/source.py:15-32](), [docs/usage/source.md:54-116](), [tests/test_source.py:231-251]()

---

## Reading and Modifying Operation Inputs and Outputs

Accessing operations via `.source` yields operation proxy instances. Users can inspect inputs, read outputs, save values, or perform in-place modifications during a trace context [docs/usage/source.md:94-110]().

```python
with model.trace("Hello world"):
    # read an operation's output
    act = model.transformer.h[0].mlp.source.self_act_0.output.save()

    # read its inputs as (args, kwargs)
    args, kwargs = model.transformer.h[0].mlp.source.self_c_proj_0.inputs

    # replace an operation's output for the rest of the forward
    model.transformer.h[0].mlp.source.self_c_proj_0.output[:] = 0
```
`.input` provides the first positional argument, while `.inputs` provides the full `(args, kwargs)` tuple [docs/usage/source.md:108-109](). Assigning to any of these properties replaces the value downstream. Operations must be requested in execution order within a forward pass.

Sources: [docs/usage/source.md:94-110]()

---

## Recursive `.source` and Traversing Function Boundaries

When an operation's target is a Python function (rather than a C builtin or a child module), its body can be recursively instrumented by chaining `.source` on the resulting operation envoy [docs/usage/source.md:113-136]().

```python
with model.trace("The Eiffel Tower is in"):
    attn = model.transformer.h[0].attn
    scores = (
        attn.source.attention_interface_1
            .source.attn_output_transpose_0
            .output.save()
    )
```
Recursive `.source` resolution requires an active trace session because the called function is evaluated dynamically at runtime [docs/usage/source.md:127-130](). Attempting to use recursive `.source` outside a trace will raise a `SourceNotAvailable` exception [docs/usage/source.md:127-130]().

Sources: [docs/usage/source.md:113-136]()

---

## Using `.source` under `tracer.iter[:]` and Loops

When working with multi-token generation or custom control flow loops via `tracer.iter[:]`, source operations executed across multiple iterations accumulate occurrence indices or map to specific sequence steps [docs/usage/source.md:137-144](). State variables bound inside loops (e.g., recurrent hidden states updated via `s = s * decay + update`) receive incrementing per-iteration occurrence numbers, allowing precise tracking or patching of state across timesteps [src/nnsight/intervention/source.py:25-31](), [docs/usage/source.md:145-157]().

```python
with model.trace(prompt) as tracer:
    kernel = linear_attn.source.torch_chunk_gated_delta_rule_0.source
    states = nnsight.save([])
    for _ in tracer.iter[:3]:                                # chunks 0, 1, 2
        states.append(kernel.last_recurrent_state_1.output)  # _0 is the init
```
It's important to read source operations before the module output that contains them and to "warm" `.source` before the trace begins to ensure proper instrumentation [docs/usage/source.md:142-144]().

Sources: [src/nnsight/intervention/source.py:25-31](), [docs/usage/source.md:137-157]()

---

# Page: Source Internals

# Source Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/interleaver-and-controller.md](docs/concepts/interleaver-and-controller.md)
- [docs/concepts/source-tracing.md](docs/concepts/source-tracing.md)
- [docs/developing/controller.md](docs/developing/controller.md)
- [docs/developing/source-internals.md](docs/developing/source-internals.md)
- [src/nnsight/intervention/source.py](src/nnsight/intervention/source.py)
- [tests/test_source.py](tests/test_source.py)

</details>



## Purpose and Scope

This page documents the internal architecture of NNsight's source-level intervention system (`src/nnsight/intervention/source.py`). It covers how a PyTorch module's `forward` method is parsed and rewritten via Abstract Syntax Tree (AST) transformations, how operation labels and occurrence counts are assigned, how decorator peeling and shell compilation are performed, how accessors and envoys (`SourceEnvoy`/`OperationEnvoy`) interact, caching mechanisms, and compatibility with `torch.compile`.

Sources: [src/nnsight/intervention/source.py:1-51](), [docs/developing/source-internals.md:1-15]()

---

## AST Rewriting and Instrumentation

When `.source` is accessed on an envoy, NNsight performs a lazy and permanent rewrite of the underlying module's `forward` method [src/nnsight/intervention/source.py:40-45](), [docs/concepts/source-tracing.md:63](). The `Instrument` class (an `ast.NodeTransformer`) traverses the function's AST to intercept call sites and variable assignments [docs/developing/source-internals.md:24-25]().

### Rewriting Rules
1. **Call Transformation**: Every `ast.Call` node `fn(*args, **kwargs)` is rewritten into `__nnsight_op__("source.{name}_{n}", fn, *args, **kwargs)` [src/nnsight/intervention/source.py:15-18](), [docs/concepts/source-tracing.md:63]().
2. **Execution Order Numbering**: `visit_Call` visits child nodes *first* so that nested calls (inner-first) receive lower occurrence indices [docs/developing/source-internals.md:37-39]().
3. **Assignment Binding**: Assignments like `x = value` are rewritten into `x = __nnsight_op__("source.x_{n}", __nnsight_bind__, value)` [src/nnsight/intervention/source.py:25-29](), [docs/concepts/source-tracing.md:63](). This brackets non-call intermediates (products, sums, loop states) through the same probe mechanism.

### Natural Language to Code Entity Mapping: AST & Rewriting

The following diagram bridges the user's high-level intent to access internal operations with the corresponding AST transformation classes and code structures.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserIntent["'Read the activation of self.act inside MLP.forward'"]
        Access["'model.mlp.source.self_act_0.output'"]
    end

    subgraph "Code_Entity_Space"
        EnvoyObj["Envoy"]
        SourceEnvoyObj["SourceEnvoy"]
        OpEnvoyObj["OperationEnvoy"]
        StateObj["State"]
        ControllerObj["Controller"]
        InstrumentObj["Instrument (ast.NodeTransformer)"]
        CompiledCode["Compiled (NamedTuple)"]
        
        EnvoyObj -- ".source" --> SourceEnvoyObj
        SourceEnvoyObj -- "__getattr__" --> OpEnvoyObj
        SourceEnvoyObj -- "reads compiled state from" --> StateObj
        ControllerObj -- "manages" --> StateObj
        InstrumentObj -- "rewrites AST into" --> CompiledCode
        StateObj -- "stores" --> CompiledCode
    end

    UserIntent --> Access
    Access --> EnvoyObj
```
Sources: [src/nnsight/intervention/source.py:14-47](), [src/nnsight/intervention/source.py:109-115](), [src/nnsight/intervention/source.py:141-143]()

---

## SourceEnvoy and OperationEnvoy vs State and Controller

The source subsystem separates global module-level persistence from trace-local user proxies.

### Component Breakdown
| Component | Role | Location / Storage |
| :--- | :--- | :--- |
| `Controller` | Intercepts module forward calls and manages handoffs. | Replaces `module.forward` [docs/developing/controller.md:21-22]() |
| `State` | Holds unbound forward body, compiled source info, and active routes. | Stored at `module.__dict__["__nnsight__"]` [src/nnsight/intervention/source.py:88-135]() |
| `SourceAccessor` | User-facing proxy representing the `.source` attribute on an Envoy. | Returned by `Envoy.source` [src/nnsight/intervention/source.py:1080-1081]() |
| `OperationAccessor` | User-facing proxy for a specific operation (`{name}_{n}`). | Child of `SourceAccessor` [src/nnsight/intervention/source.py:1083-1084]() |

Sources: [src/nnsight/intervention/source.py:114-143](), [src/nnsight/intervention/source.py:1080-1084](), [docs/developing/source-internals.md:1-21]()

---

## Decorator Peeling and Shell Compilation

Before AST rewriting, decorators on `forward` are handled by `decorator_chain` and `peel_index` [docs/developing/source-internals.md:103-108](). Wrappers that call a closed-over function directly (`functools.wraps`, `@torch.no_grad()`) are peeled and rebuilt around the instrumented function via `rewrap` [docs/developing/source-internals.md:113-127](). Dispatchers that execute lookups are instrumented intact [docs/developing/source-internals.md:115-121]().

Functions with free variables are compiled inside a shell function whose parameters correspond to `co_freevars`, preserving closure integrity [docs/developing/source-internals.md:74-81]().

Sources: [src/nnsight/intervention/source.py:53-113](), [docs/developing/source-internals.md:68-128]()

---

## Runtime Execution and Interleaver Integration

At runtime, every instrumented operation calls `__nnsight_op__`, which resolves to `make_op`. This function brackets the call execution using the exact same primitive that standard module controllers use: `Interleaver.handle` [src/nnsight/intervention/source.py:3-19]().

1. **Input Handoff**: Calls `Interleaver.handle(location + ".input", args, kwargs)` before the operation runs [src/nnsight/intervention/source.py:15-18]().
2. **Skip Gate**: Checks the `.skip` attribute via `NO_SKIP`; if a replacement is provided, the original call is bypassed [src/nnsight/intervention/source.py:91-93]() and the replacement value is returned.
3. **Output Handoff**: Calls `Interleaver.handle(location + ".output", result)` after execution completes [src/nnsight/intervention/source.py:17-18]().

Recursive `.source` calls (accessing `.source` on an `OperationAccessor` whose callee is a Python function) create nested `State` contexts, enabling drill-down tracing into helper functions during an active trace [docs/concepts/source-tracing.md:63]().

### Natural Language to Code Entity Mapping: Runtime Handoffs

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserAction["'Intervene or read intermediate operation'"]
        OpAccess["'model.mlp.source.self_fc1_0.output'"]
    end

    subgraph "Code_Entity_Space"
        SourceAccessorProxy["SourceAccessor"]
        OpAccessorProxy["OperationAccessor"]
        ControllerObj["Controller"]
        InterleaverObj["Interleaver"]
        MakeOpFunc["make_op (internal helper)"]
        
        SourceAccessorProxy -->|"__getattr__"| OpAccessorProxy
        ControllerObj -- "executes body (instrumented forward)" --> MakeOpFunc
        MakeOpFunc -- "calls handle() for input, skip, output" --> InterleaverObj
        OpAccessorProxy -.->|"registers proxy for intervention"| InterleaverObj
    end

    UserAction --> OpAccess
    OpAccess --> SourceAccessorProxy
```
Sources: [src/nnsight/intervention/source.py:1-48](), [docs/concepts/source-tracing.md:63]()

---

## Caching and `torch.compile` Compatibility

To avoid the overhead of repeated AST parsing and compilation, compiled forward structures are cached in `FORWARD_CACHE` keyed on the source function's code object [docs/developing/source-internals.md:129-131](). This cache significantly reduces the cost of subsequent `.source` accesses on the same function.

Regarding `torch.compile` compatibility: because NNsight replaces `module.forward` with an explicit Python `Controller` wrapping the instrumented function body [docs/developing/controller.md:21-37](), compatibility depends on whether PyTorch's compiler can trace through the controller's dispatch and handoff checks. The `_torch_compile_available` helper in `tests/test_source.py` checks for basic `torch.compile` support, indicating that NNsight aims to be compatible where possible [tests/test_source.py:16-28](). When `torch.compile` is applied to a module, NNsight cooperates by wrapping or preserving optimized code objects where possible, though heavy source-level instrumentation typically executes under eager mode or requires compilation of the rewritten source body directly via `torch.compile` hooks.

Sources: [src/nnsight/intervention/source.py:1-51](), [docs/developing/source-internals.md:129-131](), [tests/test_source.py:16-34]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/concepts/index.md](docs/concepts/index.md)
- [docs/errors/index.md](docs/errors/index.md)
- [docs/index.md](docs/index.md)
- [docs/reference/index.md](docs/reference/index.md)
- [pyproject.toml](pyproject.toml)
- [src/nnsight/__init__.py](src/nnsight/__init__.py)

</details>



This page serves as the parent overview for the comprehensive API documentation of public classes, methods, and configurations within `nnsight`. As a parent page, it provides a high-level architectural summary of the library's public surface and links directly to child pages covering specific subsystems in depth.

For detailed documentation per component, see:
- [NNsight and Envoy](#9.1) — API for the base `NNsight` class, `Envoy` attributes and methods, `eproperty` descriptors, and the `envoys=` argument.
- [Tracer, Session, and Interleaver](#9.2) — API for `Tracer` classes (`invoke()`, `cache()`, `barrier()`, `iter`, `result`, `stop()`), session contexts, and the `Interleaver`/`Mediator` public surface.
- [Model Classes](#9.3) — API for `TransformersModel`, legacy aliases (`LanguageModel`, `VisionLanguageModel`), `DiffusionModel`, and `VLLM` constructor parameters and methods.
- [CONFIG and Schemas](#9.4) — Global `CONFIG` object, `config.yaml`, environment variables, API key management, and `RequestModel`/`ResponseModel`/`Status` schemas.

Sources: [docs/reference/index.md:13-17]()

---

## High-Level Architecture and Component Map

The public API surface maps user intents and high-level neural network interpretation tasks directly to core codebase entities, execution managers, and configuration schemas.

### Component to Code Entity Mapping

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language / User Intent"]
        U1[""Wrap PyTorch Module or HuggingFace Pipeline""]
        U2[""Inspect or Modify Module Outputs/Inputs""]
        U3[""Execute Batched Traces and Interventions""]
        U4[""Configure Library and API Credentials""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        M1[""NNsight / TransformersModel / DiffusionModel / VLLM (nnsight.modeling)""]
        E1[""Envoy / eproperty (nnsight.intervention.envoy)""]
        T1[""InterleavingTracer / Invoker / Interleaver (nnsight.intervention)""]
        C1[""Config / CONFIG (nnsight.schema.config)""]
    end

    U1 --> M1
    U2 --> E1
    U3 --> T1
    U4 --> C1
```

Sources: [docs/reference/index.md:15](), [docs/concepts/index.md:17-18](), [src/nnsight/__init__.py:87](), [src/nnsight/__init__.py:89](), [src/nnsight/__init__.py:142]()

### Core NNsight API Entry Points

The `nnsight` package exposes several top-level functions and classes for direct use. These include the `NNsight` base class for wrapping `torch.nn.Module` instances, the `Envoy` class for module introspection, and utility functions like `save()` for extracting values from traces. Deprecated aliases like `LanguageModel` and `VisionLanguageModel` are also handled with `NNsightDeprecationWarning`.

```mermaid
graph TD
    A[nnsight package] --> B(NNsight class)
    A --> C(Envoy class)
    A --> D(save() function)
    A --> E(Object type hint)
    A --> F(deprecated() decorator)
    A --> G(NNsightDeprecationWarning)
    A --> H(Lazy-loaded Model Classes)

    H --> H1(LanguageModel)
    H --> H2(VisionLanguageModel)
    H --> H3(TransformersModel)
    H --> H4(DiffusionModel)

    style H1 fill:#f9f,stroke:#333,stroke-width:2px
    style H2 fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [src/nnsight/__init__.py:87](), [src/nnsight/__init__.py:89](), [src/nnsight/__init__.py:81](), [src/nnsight/__init__.py:84](), [src/nnsight/__init__.py:55](), [src/nnsight/__init__.py:94-99](), [src/nnsight/__init__.py:102-117]()

---

## Child Pages

The API reference is divided into the following child pages:

| Page | Title | Scope |
|:---|:---|:---|
| [NNsight and Envoy](#9.1) | NNsight and Envoy | API for NNsight base class, Envoy attributes/methods, eproperty descriptor, and envoys= kwarg. |
| [Tracer, Session, and Interleaver](#9.2) | Tracer, Session, and Interleaver | API for Tracer classes: invoke(), cache(), barrier(), iter, result, stop(); session contexts; Interleaver/Mediator public surface. |
| [Model Classes](#9.3) | Model Classes | API for TransformersModel, LanguageModel, VisionLanguageModel, DiffusionModel, and VLLM constructor parameters and methods. |
| [CONFIG and Schemas](#9.4) | CONFIG and Schemas | CONFIG object and config.yaml, environment variables, API key management, and the RequestModel/ResponseModel/Status schemas. |

Sources: [docs/reference/index.md:13-17]()

---

# Page: NNsight and Envoy

# NNsight and Envoy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/envoy.md](docs/concepts/envoy.md)
- [docs/usage/rename-modules.md](docs/usage/rename-modules.md)
- [src/nnsight/intervention/aliasing.py](src/nnsight/intervention/aliasing.py)
- [src/nnsight/intervention/envoy.py](src/nnsight/intervention/envoy.py)
- [src/nnsight/intervention/eproperty.py](src/nnsight/intervention/eproperty.py)
- [src/nnsight/intervention/interleaver.py](src/nnsight/intervention/interleaver.py)
- [src/nnsight/intervention/util.py](src/nnsight/intervention/util.py)
- [src/nnsight/modeling/base.py](src/nnsight/modeling/base.py)
- [src/nnsight/modeling/language.py](src/nnsight/modeling/language.py)
- [src/nnsight/modeling/mixins/loadable.py](src/nnsight/modeling/mixins/loadable.py)
- [src/nnsight/modeling/mixins/meta.py](src/nnsight/modeling/mixins/meta.py)
- [src/nnsight/modeling/peft.py](src/nnsight/modeling/peft.py)
- [tests/test_envoy.py](tests/test_envoy.py)
- [tests/test_multiple_wrappers.py](tests/test_multiple_wrappers.py)

</details>



## Purpose and Scope

This page provides comprehensive API reference documentation for the `Envoy` base proxy system, the `NNsight` wrapper base class, the `IEnvoy` protocol, and the `eproperty` descriptor. `Envoy` is the core abstraction in NNsight that wraps PyTorch modules and mirrors their submodule hierarchies, exposing hookable properties for reading and writing intermediate activations, inputs, and outputs during tracing.

For practical usage guides, see [Accessing Activations](4.1), [Modifying Activations](4.2), and [Tracing and Contexts](3.2). For implementation details about how the interleaver and proxy system coordinate, see [The Envoy Proxy System](3.3), [System Architecture](10.1), and [Interleaver and Controller Internals](10.2).

---

## Class Hierarchy

**Inheritance Chain**

```mermaid
graph TB
    Batchable["Batchable<br/>(src/nnsight/intervention/batching.py)"]
    Envoy["Envoy<br/>(src/nnsight/intervention/envoy.py)"]
    NNsight["NNsight<br/>(src/nnsight/modeling/base.py)"]
    Loadable["Loadable<br/>(src/nnsight/modeling/mixins/loadable.py)"]
    Meta["Meta<br/>(src/nnsight/modeling/mixins/meta.py)"]
    
    Batchable --> Envoy
    Envoy --> NNsight
    NNsight --> Loadable
    Loadable --> Meta
    
    style Envoy fill:none
    style NNsight fill:none
```

Sources: [src/nnsight/intervention/envoy.py:108-108](), [src/nnsight/modeling/base.py:6-6](), [src/nnsight/modeling/mixins/loadable.py:30-30](), [src/nnsight/modeling/mixins/meta.py:143-143]()

---

## NNsight Base Class

### Class Definition

```python
class NNsight(Envoy)
```

The `NNsight` class is the simplest entry point into NNsight, wrapping any arbitrary `torch.nn.Module` for tracing and intervention [src/nnsight/modeling/base.py:6-16](). It inherits all proxy and mirroring capabilities from `Envoy`.

**Key Characteristics:**
- Wraps arbitrary `torch.nn.Module` objects into a root proxy node [src/nnsight/modeling/base.py:7-16]().
- Automatically wraps all child modules recursively into descendant `Envoy` instances [src/nnsight/modeling/base.py:27-28]().
- Exposes intermediate activations inside trace blocks via attribute paths (e.g., `model[0].output`) [src/nnsight/modeling/base.py:29-30]().

Sources: [src/nnsight/modeling/base.py:6-32]()

---

## Envoy Proxy System

The `Envoy` class creates a proxy tree that mirrors the structure of a PyTorch model's module hierarchy. Each PyTorch module gets wrapped in an `Envoy` instance, which intercepts execution via the `Interleaver` and provides access to intermediate values [src/nnsight/intervention/envoy.py:108-151]().

**Envoy Proxy Tree Structure**

```mermaid
graph TB
    UserCode["User Code:<br/>model.transformer.h[0].attn.output"]
    
    subgraph EnvoyTree["Envoy Tree (Python Objects)"]
        ModelEnvoy["Envoy<br/>path='model'<br/>_module=GPT2LMHeadModel"]
        TransformerEnvoy["Envoy<br/>path='model.transformer'<br/>_module=GPT2Model"]
        HEnvoy["Envoy<br/>path='model.transformer.h'<br/>_module=ModuleList"]
        H0Envoy["Envoy<br/>path='model.transformer.h.0'<br/>_module=GPT2Block"]
        AttnEnvoy["Envoy<br/>path='model.transformer.h.0.attn'<br/>_module=GPT2Attention"]
        
        ModelEnvoy --> TransformerEnvoy
        TransformerEnvoy --> HEnvoy
        HEnvoy --> H0Envoy
        H0Envoy --> AttnEnvoy
    end
    
    subgraph PyTorchModel["PyTorch Module Tree"]
        Module["GPT2LMHeadModel"]
        TransformerModule["transformer: GPT2Model"]
        HModule["h: ModuleList"]
        H0Module["h[0]: GPT2Block"]
        AttnModule["attn: GPT2Attention"]
        
        Module --> TransformerModule
        TransformerModule --> HModule
        HModule --> H0Module
        H0Module --> AttnModule
    end
    
    ModelEnvoy -."_module".- Module
    TransformerEnvoy -."_module".- TransformerModule
    HEnvoy -."_module".- HModule
    H0Envoy -."_module".- H0Module
    AttnEnvoy -."_module".- AttnModule
    
    UserCode --> AttnEnvoy
```

Sources: [src/nnsight/intervention/envoy.py:108-151](), [src/nnsight/modeling/base.py:6-16]()

---

## Envoy Class

### Class Definition

```python
class Envoy(Batchable)
```

The `Envoy` class wraps a `torch.nn.Module` to expose and edit its values during a trace [src/nnsight/intervention/envoy.py:108-132]().

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `path` | `str` | Module's dotted location in the tree (e.g., `"model.transformer.h.0"`) [src/nnsight/intervention/envoy.py:119-121]() |
| `interleaver` | `Interleaver` | Shared controller managing execution flow and greenlet parking [src/nnsight/intervention/envoy.py:122-124]() |
| `_module` | `torch.nn.Module` | The wrapped PyTorch module [src/nnsight/intervention/envoy.py:124-124]() |
| `_edits` | `list[Mediator]` | Default interventions registered via `.edit()`, replayed on every trace [src/nnsight/intervention/envoy.py:125-126]() |
| `_children` | `list[Envoy]` | Child envoys owned by this envoy in module order [src/nnsight/intervention/envoy.py:127-129]() |

Sources: [src/nnsight/intervention/envoy.py:108-151]()

### Initialization and the `envoys=` Argument

```python
def __init__(
    self,
    module: torch.nn.Module,
    path: str = "model",
    interleaver: Interleaver | None = None,
    rename: dict[str | type, str | list[str]] | None = None,
    envoys: dict | None = None,
    parent: Envoy | None = None,
) -> None
```

The `envoys` keyword argument allows specifying custom Envoy subclasses or dictionaries mapping module types/path suffixes to custom envoy classes, which are inherited by child modules during recursive tree construction [src/nnsight/intervention/envoy.py:134-161]().

The `rename` argument allows aliasing module paths. This is useful for making intervention code portable across different model architectures or for shortening deep paths. Aliases are bound as attributes on the `Envoy` instance, pointing to the same child `Envoy` object. This means the original path still works, and iteration does not double-count. The `rename` dictionary can map:
- A single component string (e.g., `"mlp"`) to an alias, which binds wherever it resolves.
- A dotted path (e.g., `"transformer.h"`) to an alias, mounting that subtree on the root envoy.
- A `*` component (e.g., `"*.h"`) to an alias, standing for any one entry.
- A module class (e.g., `Mamba2Mixer`) to an alias, binding on every envoy that has exactly one direct child of that class.
- A string or a list of strings as aliases.
- A dotted alias (e.g., `{"attn.c_proj": "attn.o_proj"}`) to bind on the envoy its prefix names [src/nnsight/intervention/aliasing.py:20-70]().

Aliases are bound during `Envoy.__init__` and there is no post-hoc alias API. An alias that would shadow an existing attribute (e.g., another alias, a child module, an `Envoy` attribute like `output`, or an attribute of the wrapped module) will raise a `ValueError` at construction time to prevent silent shadowing [src/nnsight/intervention/aliasing.py:58-66]().

Sources: [src/nnsight/intervention/envoy.py:134-161](), [src/nnsight/intervention/aliasing.py:20-70]()

---

## IEnvoy Protocol and eproperty

### IEnvoy Protocol

```python
@runtime_checkable
class IEnvoy(Protocol):
    interleaver: Interleaver
    path: Optional[str]
```

The `IEnvoy` protocol defines the interface for objects that host `eproperty` descriptors, ensuring they expose an `interleaver` and an optional `path` string [src/nnsight/intervention/eproperty.py:120-145]().

Sources: [src/nnsight/intervention/eproperty.py:120-145]()

### eproperty Descriptor

```python
class eproperty(property)
```

The `eproperty` descriptor turns an attribute into a handoff point in the trace run [src/nnsight/intervention/eproperty.py:147-170](). Reading it pauses the worker until the model reaches the location; writing to it schedules a value swap [src/nnsight/intervention/eproperty.py:147-170]().

**Key Decorators/Callbacks:**
- `preprocess(func)`: Maps the raw value served by the interleaver to what the user reads [src/nnsight/intervention/eproperty.py:1-77]().
- `postprocess(func)`: Maps a written value before it is swapped into the model [src/nnsight/intervention/eproperty.py:1-77]().
- `transform(func)`: Maps an edited preprocess view back to the model's layout upon write-back [src/nnsight/intervention/eproperty.py:1-77]().

The `transform` callback is crucial when `preprocess` hands back a reshaped or sliced *view* of the original value. If the user makes in-place edits to this view, these edits would be invisible to the model which still holds the original. `transform` maps the edited view back to the model's layout, and the result is swapped in when the worker next requests anything from the model, or at the end of its block. It receives the edited view and the raw served value [src/nnsight/intervention/eproperty.py:1-77]().

Sources: [src/nnsight/intervention/eproperty.py:1-177]()

---

## Interaction with Interleaver

**Envoy and Interleaver Coordination**

```mermaid
graph TB
    subgraph EnvoyAPI["Envoy API (eproperty)"]
    end
    
    subgraph InterleaverCore["Interleaver Core"]
        IEnvoy["IEnvoy Protocol<br/>src/nnsight/intervention/eproperty.py:120"]
        eproperty["eproperty Descriptor<br/>src/nnsight/intervention/eproperty.py:147"]
        Mediator["Mediator Worker<br/>src/nnsight/intervention/interleaver.py:119"]
        Interleaver["Interleaver Controller<br/>src/nnsight/intervention/interleaver.py"]
    end
    
    EnvoyAPI --> eproperty
    eproperty --> IEnvoy
    eproperty --> Mediator
    Mediator --> Interleaver
```

Sources: [src/nnsight/intervention/envoy.py:108-151](), [src/nnsight/intervention/eproperty.py:120-177](), [src/nnsight/intervention/interleaver.py:119-134]()

Sources: [src/nnsight/intervention/envoy.py:1-162](), [src/nnsight/intervention/interleaver.py:1-134](), [src/nnsight/modeling/base.py:1-32](), [src/nnsight/modeling/mixins/loadable.py:1-66](), [src/nnsight/intervention/eproperty.py:1-151](), [src/nnsight/intervention/aliasing.py:1-140]()

---

# Page: Tracer, Session, and Interleaver

# Tracer, Session, and Interleaver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/batching-and-invokers.md](docs/concepts/batching-and-invokers.md)
- [src/nnsight/_c/__init__.py](src/nnsight/_c/__init__.py)
- [src/nnsight/_c/backtrace.py](src/nnsight/_c/backtrace.py)
- [src/nnsight/intervention/backends/display.py](src/nnsight/intervention/backends/display.py)
- [src/nnsight/intervention/backends/local.py](src/nnsight/intervention/backends/local.py)
- [src/nnsight/intervention/barrier.py](src/nnsight/intervention/barrier.py)
- [src/nnsight/intervention/batching.py](src/nnsight/intervention/batching.py)
- [src/nnsight/intervention/tracer.py](src/nnsight/intervention/tracer.py)
- [src/nnsight/modeling/vllm/tracer.py](src/nnsight/modeling/vllm/tracer.py)
- [src/nnsight/tracing/hint.py](src/nnsight/tracing/hint.py)
- [src/nnsight/tracing/tracer.py](src/nnsight/tracing/tracer.py)
- [src/nnsight/tracing/util.py](src/nnsight/tracing/util.py)
- [tests/test_batching.py](tests/test_batching.py)

</details>



This page documents the public API and internal mechanisms for `Tracer` classes, session contexts, and the `Interleaver`/`Mediator` greenlet coordination protocol in **NNsight**. These components collectively manage the lifecycle of an intervention trace, capturing Python code via AST parsing, compiling it into executable functions, and executing it synchronously or asynchronously with a model's forward pass.

---

## 1. Tracer Classes and Core API

When a user opens a trace context using `with model.trace(...)` or `with model.generate(...)`, NNsight instantiates an [`InterleavingTracer`](src/nnsight/intervention/tracer.py:48)(). The tracer coordinates code capture, batching, and execution.

### Core Tracer Methods and Properties

*   `invoke(*args, **kwargs)`: Creates an `Invoker` context to capture and batch a single intervention function. Multiple `invoke()` calls enable multi-input batching in a single forward pass. The inputs are collected by a [`Batcher`](src/nnsight/intervention/batching.py:82)() which then combines them into a single batched forward pass. Each invoke's interventions are then scoped to its specific rows in the combined batch via [`Batcher.narrow`](src/nnsight/intervention/batching.py:108)() and [`Batcher.widen`](src/nnsight/intervention/batching.py:140)().
*   `cache(...)`: Records module activations into a path- and attribute-addressable `Cache` or `CacheView` object ([src/nnsight/intervention/cache.py:58]()). The `Cache` observes values flowing past the interleaver, storing them in its `entries` attribute ([src/nnsight/intervention/cache.py:71]()).
*   `barrier(n)`: Creates a synchronization point for `n` intervention blocks, ensuring ordering across parallel invoke scopes ([src/nnsight/intervention/tracer.py:157-161]()). A [`Barrier`](src/nnsight/intervention/barrier.py:49)() waits until `n` blocks have called it before releasing them all ([src/nnsight/intervention/barrier.py:73-79]()). Note that `VLLMTracer` explicitly disables `barrier` due to the independent scheduling of vLLM requests ([src/nnsight/modeling/vllm/tracer.py:33-39](), [src/nnsight/modeling/vllm/tracer.py:45-47]()).
*   `iter`: Returns an `Iterations` proxy for targeting specific token generation steps or execution occurrences ([src/nnsight/intervention/tracer.py:141-155]()).
*   `stop()`: Immediately halts execution of the model's forward pass by raising an `EarlyStopException` ([src/nnsight/intervention/tracer.py:115-125]()).
*   `result`: An `eproperty` providing access to the final return value of the traced call (e.g., model output or generated token IDs) ([src/nnsight/intervention/tracer.py:127-138]()).

### Natural Language to Code Entity Space: Tracer Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Trace Context"]
        B["Intervention Block"]
        C["Activation Cache"]
        D["Synchronization Barrier"]
        E["Batching Multiple Inputs"]
        F["Iteration/Generation Step Targeting"]
        G["Early Model Stop"]
        H["Traced Call Result"]
    end

    subgraph "Code Entity Space"
        IT["InterleavingTracer (src/nnsight/intervention/tracer.py:48)"]
        VLLMT["VLLMTracer (src/nnsight/modeling/vllm/tracer.py:42)"]
        MED["Mediator (src/nnsight/intervention/interleaver.py)"]
        CACHE["Cache (src/nnsight/intervention/cache.py:58)"]
        BARRIER["Barrier (src/nnsight/intervention/barrier.py:49)"]
        BATCHER["Batcher (src/nnsight/intervention/batching.py:82)"]
        ITERATIONS["Iterations (src/nnsight/intervention/iterator.py)"]
        EARLYSTOPEXC["EarlyStopException (src/nnsight/intervention/interleaver.py)"]
        EPROPERTY["eproperty (src/nnsight/intervention/eproperty.py)"]
    end

    A --> IT
    IT -- "specialized for vLLM" --> VLLMT
    B --> MED
    C --> CACHE
    D --> BARRIER
    E --> BATCHER
    F --> ITERATIONS
    G --> EARLYSTOPEXC
    H --> EPROPERTY

    IT -- "creates" --> BATCHER
    IT -- "creates" --> BARRIER
    IT -- "creates" --> ITERATIONS
    IT -- "raises" --> EARLYSTOPEXC
    IT -- "exposes" --> EPROPERTY
    BATCHER -- "collects inputs for" --> IT
    CACHE -- "registered on" --> MED
    BARRIER -- "coordinates" --> MED
    VLLMT -- "disables" --> BARRIER
```

Sources: [src/nnsight/intervention/tracer.py:48-161](), [src/nnsight/intervention/cache.py:58](), [src/nnsight/intervention/barrier.py:49](), [src/nnsight/intervention/batching.py:82](), [src/nnsight/intervention/batching.py:108](), [src/nnsight/intervention/batching.py:140](), [src/nnsight/modeling/vllm/tracer.py:33-39](), [src/nnsight/modeling/vllm/tracer.py:45-47]()

---

## 2. Session Contexts and State Management

Sessions in NNsight manage state across multiple traces and remote interactions. A session context coordinates shared variables, persistent edits, and execution backends without requiring repeated model loading or re-initialization.

Within a session, variables saved via `.save()` or stateful adjustments made through `model.edit()` persist across distinct `with model.trace(...)` invocations, allowing multi-turn or iterative intervention workflows. Local scope sharing is backed by `shared_locals` and the `Scope` dictionary ([src/nnsight/intervention/util.py:46-73](), [src/nnsight/tracing/util.py:41-91]()).

The [`EditingTracer`](src/nnsight/intervention/editing.py:56)() is a specialized tracer that records intervention blocks and replays them on every future trace of an Envoy. Instead of executing the code immediately, it stores the captured block as a [`Mediator`](src/nnsight/intervention/interleaver.py)() in `envoy._edits` ([src/nnsight/intervention/editing.py:130-141]()). This allows for persistent modifications to model behavior.

Sources: [src/nnsight/intervention/util.py:46-73](), [src/nnsight/tracing/util.py:41-91](), [src/nnsight/intervention/editing.py:56](), [src/nnsight/intervention/editing.py:130-141]()

---

## 3. Interleaving, Mediators, and Greenlets

The core mechanism enabling interactive code inside a `with model.trace(...):` block to run in lockstep with a PyTorch model is the greenlet-based cooperative interleaving architecture implemented in `src/nnsight/intervention/interleaver.py`.

### The Greenlet Protocol

*   **Workers (`Mediator`)**: Each block of intervention code runs in its own greenlet worker. The worker executes until it requests an activation or state, at which point it *parks* and switches control back to the parent greenlet (the model execution thread).
*   **Controller**: An `Interleaver` installs a controller hook on each model module. When the forward pass reaches a module, the controller invokes `Interleaver.handle()`, serving values to waiting workers or applying swaps/skips.

### Event Types and Pending Records

Parked workers specify their intent using an `Event` protocol wrapped in a `Pending` record:

*   `Event.VALUE`: Read a location (e.g., `model.layer1.output`).
*   `Event.SWAP`: Replace a location's value.
*   `Event.SKIP`: Skip module computation entirely.
*   `Event.BARRIER`: Wait for other intervention blocks (does not target a model location).

### Natural Language to Code Entity Space: Interleaver Protocol

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Intervention Code Block"]
        B["Model Forward Pass"]
        C["Activation Request"]
        D["Early Stop Signal"]
        E["Synchronization Point"]
        F["Persistent Edit"]
        G["Greenlet Context Switching"]
        H["C++ Backtrace Guard"]
    end

    subgraph "Code Entity Space"
        MED["Mediator (src/nnsight/intervention/interleaver.py)"]
        INTERLEAVER["Interleaver (src/nnsight/intervention/interleaver.py)"]
        PENDING["Pending (src/nnsight/intervention/interleaver.py)"]
        EARLYSTOPEXC["EarlyStopException (src/nnsight/intervention/interleaver.py)"]
        BARRIER["Barrier (src/nnsight/intervention/barrier.py)"]
        EDITINGTRACER["EditingTracer (src/nnsight/intervention/editing.py)"]
        GREENLET["greenlet.getcurrent() (greenlet library)"]
        INSTALL_BACKTRACE_GUARD["install_backtrace_guard (src/nnsight/_c/backtrace.py:44)"]
    end

    A -- "runs in" --> MED
    B -- "controlled by" --> INTERLEAVER
    MED -- "parks on" --> PENDING
    D -- "raises" --> EARLYSTOPEXC
    E -- "uses" --> BARRIER
    F -- "stores mediator in" --> EDITINGTRACER
    G -- "managed by" --> GREENLET
    H -- "prevents crashes from" --> INSTALL_BACKTRACE_GUARD

    INTERLEAVER -- "installs hooks on" --> B
    INTERLEAVER -- "resumes" --> MED
    MED -- "can raise" --> EARLYSTOPEXC
    EDITINGTRACER -- "creates" --> MED
    GREENLET -- "used by" --> MED
    INSTALL_BACKTRACE_GUARD -- "protects" --> GREENLET
```

### Exception Taxonomy

*   `OutOfOrderError`: Raised when an intervention requests a location that the model has already passed, or when a dangling worker remains unfulfilled at the end of execution.
*   `EarlyStopException`: Thrown into model execution via `tracer.stop()` to unwind the forward pass immediately ([src/nnsight/intervention/tracer.py:115-125]()).
*   **C++ Backtrace Guard**: To prevent segfaults when PyTorch C++ errors occur within greenlets, NNsight installs a guard that neutralizes glibc `backtrace()` ([src/nnsight/_c/backtrace.py:1-29](), [src/nnsight/_c/backtrace.py:44]()). This ensures that C++ errors propagate as normal Python exceptions instead of crashing the process.

Sources: [src/nnsight/intervention/tracer.py:115-125](), [src/nnsight/intervention/interleaver.py:1-134](), [src/nnsight/intervention/editing.py:130-141](), [src/nnsight/_c/backtrace.py:1-29](), [src/nnsight/_c/backtrace.py:44]()

---

# Page: Model Classes

# Model Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models/diffusion-model.md](docs/models/diffusion-model.md)
- [docs/models/index.md](docs/models/index.md)
- [docs/models/language-model.md](docs/models/language-model.md)
- [docs/models/nnsight-base.md](docs/models/nnsight-base.md)
- [docs/models/transformers-model.md](docs/models/transformers-model.md)
- [docs/models/vision-language-model.md](docs/models/vision-language-model.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [src/nnsight/modeling/__init__.py](src/nnsight/modeling/__init__.py)
- [src/nnsight/modeling/transformers.py](src/nnsight/modeling/transformers.py)
- [tests/test_language.py](tests/test_language.py)

</details>



This page provides comprehensive API documentation and implementation details for the concrete model wrapper classes in NNsight: `TransformersModel` (along with its deprecated aliases `LanguageModel` and `VisionLanguageModel`), `DiffusionModel`, and `VLLM`. These classes wrap underlying libraries (`transformers`, `diffusers`, and `vllm`) to expose NNsight's Envoy proxy trees, deferred execution, and intervention protocols.

Sources: [src/nnsight/modeling/transformers.py:1-47](), [docs/models/diffusion-model.md:1-149](), [src/nnsight/modeling/vllm/vllm.py:1-18]()

---

## TransformersModel and Aliases

`TransformersModel` is the primary model wrapper for any HuggingFace `transformers` task. It interfaces directly with `transformers.pipeline` to handle automatic task inference, tokenization, preprocessor loading, batch collation, and padding [docs/models/transformers-model.md:1-16](). `LanguageModel` and `VisionLanguageModel` are thin, deprecated aliases that pin specific tasks (`text-generation` and `image-text-to-text` respectively) [docs/models/index.md:42-43](), [docs/models/vision-language-model.md:1-15]().

### Class Signature and Constructor

```python
class TransformersModel(HuggingFaceModel):
    def __init__(
        self,
        repo_id: str | torch.nn.Module,
        *,
        task: Optional[str] = None,
        tokenizer: Optional[PreTrainedTokenizerBase] = None,
        processor: Optional[ProcessorMixin] = None,
        image_processor: Optional[BaseImageProcessor] = None,
        feature_extractor: Optional[FeatureExtractionMixin] = None,
        peft: Optional[str] = None,
        revision: Optional[str] = None,
        dispatch: bool = False,
        rename: Optional[dict[str, str]] = None,
        **kwargs: Any,
    ) -> None:
```

Sources: [src/nnsight/modeling/transformers.py:50-85]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `repo_id` | `str` or `torch.nn.Module` | Required | HuggingFace model repository ID string, or an already instantiated `torch.nn.Module` [docs/models/transformers-model.md:89](). |
| `task` | `str` | `None` | The pipeline task (`"text-generation"`, `"fill-mask"`, `"text-classification"`, `"image-classification"`, `"image-text-to-text"`, ...). If `None`, inferred from the checkpoint [docs/models/transformers-model.md:90](). |
| `tokenizer` / `processor` / `image_processor` / `feature_extractor` | `PreTrainedTokenizerBase` / `ProcessorMixin` / `BaseImageProcessor` / `FeatureExtractionMixin` | `None` | Pass one to adopt it instead of letting the pipeline load it [docs/models/transformers-model.md:91](). |
| `peft` | `str` | `None` | Repo id of a PEFT adapter grafted onto the base model at load [docs/models/transformers-model.md:92](). |
| `revision` | `str` | `None` | Git branch / tag / commit [docs/models/transformers-model.md:80](). |
| `dispatch` | `bool` | `False` | `True` loads real weights during `__init__`; `False` (default) builds the architecture on the `meta` device and loads weights lazily on the first `trace`/`generate`/`pipe` [docs/models/transformers-model.md:93](). |
| `rename` | `dict` | `None` | Dict of module-path aliases [docs/models/transformers-model.md:81](). |
| `**kwargs` | `Any` | - | Forwarded to `transformers.pipeline` / `from_pretrained` (e.g., `dtype`, `device`, `device_map`, `attn_implementation`, ...) [docs/models/transformers-model.md:82-83](). |

Sources: [docs/models/transformers-model.md:88-96]()

### Natural Language to Code Entity Mapping: TransformersModel Architecture

```mermaid
graph TD
    UserQuery["User Instantiates TransformersModel"] --> CheckArgs{{"repo_id type?"}}
    CheckArgs -->|"str (Hub ID)"| PipelineFactory["transformers.pipeline(...)<br/>[src/nnsight/modeling/transformers.py]"]
    CheckArgs -->|"torch.nn.Module"| PreLoaded["Direct Module Wrap<br/>[src/nnsight/modeling/huggingface.py]"]
    
    PipelineFactory --> InferTask["_infer_task(module)<br/>[src/nnsight/modeling/transformers.py:111]"]
    PipelineFactory --> LoadPreproc["Load Preprocessors<br/>(tokenizer, processor, image_processor, feature_extractor)<br/>[src/nnsight/modeling/transformers.py:74]"]
    
    InferTask --> DispatchCheck{{"dispatch=True?"}}
    PreLoaded --> DispatchCheck
    
    DispatchCheck -->|Yes| RealWeights["Load Weights on Target Device<br/>[src/nnsight/modeling/huggingface.py]"]
    DispatchCheck -->|No| MetaBuild["Build Meta Device Placeholders<br/>[src/nnsight/modeling/huggingface.py]"]
    
    RealWeights --> EnvoyTree["Construct Envoy Mirror Tree<br/>[src/nnsight/intervention/envoy.py]"]
    MetaBuild --> EnvoyTree
```

Sources: [src/nnsight/modeling/transformers.py:1-149](), [src/nnsight/modeling/huggingface.py:1-50](), [src/nnsight/intervention/envoy.py:1-50]()

### Key Methods

- `__call__(*args, **kwargs)`: Executes a single forward pass under a trace context. Its input is assembled by the model, so it accepts what the model accepts: text, token ids, a tensor, or an encoding [src/nnsight/modeling/transformers.py:23-27]().
- `generate(*args, **kwargs)`: Generates through the model and returns token ids. It takes the same inputs a forward does and generates with the checkpoint's own settings [src/nnsight/modeling/transformers.py:28-29]().
- `pipe(*args, **kwargs)`: Runs the whole pipeline, which preprocesses and collates its own text, and returns what the pipeline postprocesses to (decoded text, labels, ...) [src/nnsight/modeling/transformers.py:30-32]().
- `scan(*args, **kwargs)`: Performs lightweight shape and metadata validation using `FakeTensorMode` without allocating real device memory or weights [docs/models/transformers-model.md:15]().

Sources: [src/nnsight/modeling/transformers.py:23-32](), [docs/models/transformers-model.md:15]()

---

## DiffusionModel

`DiffusionModel` wraps any `diffusers.DiffusionPipeline` — UNet-based (SD 1.x/2.x/XL) or transformer-based (Flux, DiT, SD3) — so you can trace and intervene on its `nn.Module` components (denoiser, VAE, text encoders) with the same API as other models, across denoising steps and per prompt [docs/models/diffusion-model.md:10-13]().

### Class Signature and Constructor

```python
class DiffusionModel(HuggingFaceModel):
    def __init__(
        self,
        repo_id: str,
        *,
        automodel: Optional[Union[Type[DiffusionPipeline], str]] = None,
        revision: Optional[str] = None,
        dispatch: bool = False,
        rename: Optional[dict[str, str]] = None,
        **kwargs: Any,
    ) -> None:
```

Sources: [src/nnsight/modeling/diffusion.py:1-59]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `repo_id` | `str` | Required | HuggingFace repo id (e.g. `"stabilityai/stable-diffusion-2-1"`, `"black-forest-labs/FLUX.1-schnell"`) [docs/models/diffusion-model.md:38](). |
| `automodel` | `Type[DiffusionPipeline]` or `str` | `None` | The diffusers class to load through, as a class or a name in `diffusers`. Default `None` means `DiffusionPipeline`, which builds whatever class the repo's `model_index.json` declares [docs/models/diffusion-model.md:39](). |
| `revision` | `str` | `None` | Git branch / tag / commit [docs/models/diffusion-model.md:27](). |
| `dispatch` | `bool` | `False` | `True` loads real weights via `DiffusionPipeline.from_pretrained` during `__init__`. `False` (default) builds a meta pipeline [docs/models/diffusion-model.md:41](). |
| `rename` | `dict` | `None` | Module-path aliases, e.g. `{"unet": "denoiser"}` [docs/models/diffusion-model.md:42](). |
| `**kwargs` | `Any` | - | Forwarded to `from_pretrained` for real loading (e.g., `torch_dtype`, `safety_checker=None`, `variant`, ...) [docs/models/diffusion-model.md:43](). |

Sources: [docs/models/diffusion-model.md:37-44]()

### Key Attributes and Component Architecture

The diffusion pipeline is wrapped in an internal `_PipelineModule` that registers all model components (`unet`, `transformer`, `vae`, `text_encoder`, etc.) as child modules, exposing them as Envoy attributes [src/nnsight/modeling/diffusion.py:1-90](), [docs/models/diffusion-model.md:13-116]().

| Attribute | Type | Description |
|-----------|------|-------------|
| `pipeline` | `DiffusionPipeline` | The underlying diffusers pipeline instance [src/nnsight/modeling/diffusion.py:1-59](). |
| `config` | `dict` | Pipeline configuration loaded from `model_index.json` [docs/models/diffusion-model.md:108-116](). |
| Component Envoys | `Envoy` | Exposed attributes such as `model.unet`, `model.vae`, and `model.text_encoder` [docs/models/diffusion-model.md:110-128](). |

Sources: [src/nnsight/modeling/diffusion.py:1-90](), [docs/models/diffusion-model.md:100-136]()

---

## VLLM

`VLLM` integrates NNsight with the vLLM inference engine, enabling real-time activation tracing and intervention on high-throughput serving instances [src/nnsight/modeling/vllm/vllm.py:1-18](). Because vLLM executes models in separate worker processes, interventions are serialized, shipped inside `SamplingParams.extra_args`, and executed inside the remote `GPUModelRunner` [src/nnsight/modeling/vllm/vllm.py:1-18]().

### Class Signature and Constructor

```python
class VLLM(Remotable):
    def __init__(
        self,
        *args: Any,
        mode: str = "sync",
        taps: Iterable[str] = (),
        **kwargs: Any,
    ) -> None:
```

Sources: [src/nnsight/modeling/vllm/vllm.py:98-104]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `*args` | `Any` | Required | Model repository ID or path forwarded to vLLM initialization [src/nnsight/modeling/vllm/vllm.py:100](). |
| `mode` | `str` | `"sync"` | Execution mode: `"sync"` builds vLLM's synchronous `LLM` engine; `"async"` builds the streaming `AsyncLLM` [src/nnsight/modeling/vllm/vllm.py:111-114](). |
| `taps` | `Iterable[str]` | `()` | Locations a CUDA-graph engine serves, as patterns until dispatch resolves them against the module tree. Empty means the engine runs eagerly and every location is served [src/nnsight/modeling/vllm/vllm.py:107-110](). |
| `**kwargs` | `Any` | - | Additional keyword arguments passed to vLLM [src/nnsight/modeling/vllm/vllm.py:101](). |

Sources: [src/nnsight/modeling/vllm/vllm.py:99-104]()

### Natural Language to Code Entity Mapping: VLLM Execution Flow

```mermaid
graph TD
    ClientTrace["Client Enters model.trace() / invoke()<br/>[src/nnsight/modeling/vllm/vllm.py]"] --> SerializeTrace["Serialize Interventions & Graph<br/>[src/nnsight/intervention/serialization.py]"]
    SerializeTrace --> SendParams["Pack into SamplingParams.extra_args<br/>[src/nnsight/modeling/vllm/vllm.py]"]
    
    SendParams --> VLLMEngine["vLLM LLMEngine.step()<br/>[src/nnsight/modeling/vllm/engines/engine.py:106]"]
    VLLMEngine --> GPUWorker["NNsightGPUWorker.init_device()<br/>[src/nnsight/modeling/vllm/workers/GPUWorker.py:25]"]
    
    GPUWorker --> ModelRunner["NNsightGPUModelRunner.execute_model()<br/>[src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py]"]
    ModelRunner --> InterleaverExec["VLLMInterleaver executes hooked forward<br/>[src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py]"]
    
    InterleaverExec --> CollectSaves["Collect Saved Values via collective_rpc<br/>[src/nnsight/modeling/vllm/engines/engine.py:122]"]
    CollectSaves --> ReturnClient["Attach Saves to RequestOutput / tracer.result<br/>[src/nnsight/modeling/vllm/engines/engine.py:60]"]
```

Sources: [src/nnsight/modeling/vllm/vllm.py:1-18](), [src/nnsight/modeling/vllm/workers/GPUWorker.py:25](), [src/nnsight/modeling/vllm/model_runners/GPUModelRunner.py:1-18](), [src/nnsight/modeling/vllm/engines/engine.py:60-102]()

### Key Methods and Attributes

- `vllm_entrypoint`: The underlying `vllm.LLM` (sync) or `AsyncLLM` (async), or `None` until dispatch [src/nnsight/modeling/vllm/vllm.py:94]().
- `tokenizer`: The tokenizer vLLM resolved for the checkpoint [src/nnsight/modeling/vllm/vllm.py:95]().
- `trace(*args, **kwargs)`: Traces a generation request. Sampling settings (e.g., `temperature`, `max_tokens`, `top_p`) are passed to `trace`/`invoke` rather than configured on the model [src/nnsight/modeling/vllm/vllm.py:43-46]().

Sources: [src/nnsight/modeling/vllm/vllm.py:43-46](), [src/nnsight/modeling/vllm/vllm.py:94-95]()

---

# Page: CONFIG and Schemas

# CONFIG and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/config.md](docs/reference/config.md)
- [src/nnsight/config.yaml](src/nnsight/config.yaml)
- [src/nnsight/schema/config.py](src/nnsight/schema/config.py)
- [tests/test_config.py](tests/test_config.py)

</details>





## Purpose and Scope

The `CONFIG` object is NNsight's global configuration system that controls runtime behavior across the entire library, including remote execution API settings, debugging flags, and client-side feature toggles. The request and response schemas (`RequestModel`, `ResponseModel`, and the `Status` enum) provide the data structures and serialization protocols for communicating with remote NDIF servers.

Sources: [src/nnsight/schema/config.py:1-165](), [src/nnsight/config.yaml:1-14]()

---

## Configuration System (CONFIG)

The configuration system is organized into a hierarchical model managed by `Config`. It loads defaults from the baseline YAML file and applies overrides from user configuration files, environment variables, and command-line arguments [src/nnsight/schema/config.py:93-117]().

### Configuration Structure

The configuration architecture bridges logical categories to the internal Pydantic models defined in `src/nnsight/schema/config.py`.

Title: Configuration Object Hierarchy Bridging Natural Language to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RootConfig["GlobalConfiguration"]
        ApiSettings["APICommunicationSettings"]
        AppSettings["LocalClientBehaviorFlags"]
    end

    subgraph "CodeEntitySpace"
        CONFIG["CONFIG: Config [src/nnsight/schema/config.py:165]"]
        API["API: ApiConfig [src/nnsight/schema/config.py:13]"]
        APP["APP: AppConfig [src/nnsight/schema/config.py:26]"]
        
        CONFIG --> API
        CONFIG --> APP
        
        HOST["HOST: str [src/nnsight/schema/config.py:17]"]
        APIKEY["APIKEY: Optional[str] [src/nnsight/schema/config.py:20]"]
        COMPRESS["COMPRESS: bool [src/nnsight/schema/config.py:23]"]
        
        API --> HOST
        API --> APIKEY
        API --> COMPRESS
        
        DEBUG["DEBUG: bool [src/nnsight/schema/config.py:35]"]
        REMOTE_LOGGING["REMOTE_LOGGING: bool [src/nnsight/schema/config.py:36]"]
        PYMOUNT["PYMOUNT: bool [src/nnsight/schema/config.py:42]"]
        DISABLE_CPP_BACKTRACE["DISABLE_CPP_BACKTRACE: bool [src/nnsight/schema/config.py:48]"]
        
        APP --> DEBUG
        APP --> REMOTE_LOGGING
        APP --> PYMOUNT
        APP --> DISABLE_CPP_BACKTRACE
    end

    RootConfig --- CONFIG
    ApiSettings --- API
    AppSettings --- APP
```

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `Config` | Root container for all settings (`CONFIG` singleton). | `API`, `APP` |
| `ApiConfig` | Settings for remote NDIF communication. | `HOST`, `APIKEY`, `COMPRESS` |
| `AppConfig` | Local library behavior and feature flags. | `DEBUG`, `REMOTE_LOGGING`, `PYMOUNT`, `DISABLE_CPP_BACKTRACE` |

Sources: [src/nnsight/schema/config.py:13-49](), [src/nnsight/schema/config.py:93-104](), [src/nnsight/config.yaml:1-14]()

### Configuration Loading and Overrides

Values are loaded in a multi-stage process defined in `Config.load()` [src/nnsight/schema/config.py:105-117]():

1.  **YAML Defaults**: Initially loaded from `src/nnsight/config.yaml` using `yaml.safe_load` [src/nnsight/schema/config.py:51-57]().
2.  **User Configuration File**: Merged with user-specific settings located at `$XDG_CONFIG_HOME/nnsight/config.yaml` or pointed to by the `NNSIGHT_CONFIG` environment variable [src/nnsight/schema/config.py:60-66](), [src/nnsight/schema/config.py:110-112]().
3.  **Environment Variables**: `_from_env()` checks for `NDIF_API_KEY`, `NDIF_HOST`, `NNSIGHT_DEBUG`, and `NNSIGHT_DISABLE_CPP_BACKTRACE` [src/nnsight/schema/config.py:119-146]().
4.  **Colab Userdata**: If `NDIF_API_KEY` is not set in the environment, it attempts a best-effort read from Google Colab secrets via `google.colab.userdata` [src/nnsight/schema/config.py:68-81](), [src/nnsight/schema/config.py:122-126]().
5.  **CLI Arguments**: `_from_cli()` checks `sys.argv` for `-v` or `--verbose` to enable debug mode [src/nnsight/schema/config.py:147-152]().

Sources: [src/nnsight/schema/config.py:51-152](), [src/nnsight/config.yaml:1-14]()

### Programmatic API

The `CONFIG` object exposes methods for runtime modification and persistence:

*   **`save()`**: Serializes the current `Config` state back to the user config file [src/nnsight/schema/config.py:153-158]().
*   **`set_default_api_key(api_key: str)`**: Sets the API key in memory and invokes `save()` to persist it [src/nnsight/schema/config.py:159-163]().

Sources: [src/nnsight/schema/config.py:153-163]()

---

## Remote Execution Schemas

Remote communication relies on structured request and response data exchange between the client and the NDIF server.

### RequestModel

The `RequestModel` class encapsulates routing metadata and execution payloads for remote requests.

Title: RequestModel Serialization Flow Bridging System Concept to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TracerObj["TracerObject"]
        SourceReduction["ASTSourceAndVariableExtraction"]
        PayloadCompression["ZstandardCompression"]
    end

    subgraph "CodeEntitySpace"
        RequestModelClass["RequestModel"]
        SerializeMethod["RequestModel.serialize"]
        ReduceBlock["reduce_block"]
        Dumps["dumps"]
        ZstdCompress["zstd.ZstdCompressor"]

        TracerObj --> SerializeMethod
        SerializeMethod --> ReduceBlock
        ReduceBlock --> Dumps
        Dumps --> ZstdCompress
        ZstdCompress --> RequestModelClass
    end
```

*   **`metadata()`**: Returns a JSON serialization of the request model fields (`model_key`, `session_id`, `compress`, `env`).
*   **`serialize(tracer, compress)`**: Converts a `Tracer` instance into a binary payload by reducing the captured block and pickling the result, optionally applying Zstandard compression.
*   **`deserialize(...)`**: Reconstructs the tracer on the server side, registers source code into `linecache`, and sets up globals and locals.

Sources: [src/nnsight/schema/config.py:1-165]()

### ResponseModel and Status

The `ResponseModel` handles status updates and results returned from remote execution.

*   **`Status` Enum**: Represents the lifecycle stages of a remote job or transient log messages (`RECEIVED`, `QUEUED`, `PROVISIONING`, `DEPLOYING`, `DISPATCHED`, `RUNNING`, `COMPLETED`, `ERROR`, `LOG`).
*   **`pickle()` / `unpickle()`**: Serializes and deserializes response models using `torch.save` and `torch.load` to safely preserve tensor data across network boundaries.

Sources: [src/nnsight/schema/config.py:1-165]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/adding-a-new-runtime.md](docs/developing/adding-a-new-runtime.md)
- [docs/developing/architecture-overview.md](docs/developing/architecture-overview.md)
- [docs/developing/extending.md](docs/developing/extending.md)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/developing/serialization.md](docs/developing/serialization.md)
- [docs/developing/testing.md](docs/developing/testing.md)
- [docs/usage/index.md](docs/usage/index.md)

</details>



This section maps NNsight’s internal architecture and design decisions at a high level. It is a parent page: each subsystem’s implementation details belong on its child page. For user-facing guides, see the [Core Concepts](#3) and [User Guide](#4) sections.

NNsight’s execution model separates trace capture and compilation from model execution. A backend runs the compiled trace, while the interleaver coordinates intervention workers and model execution through greenlet switches. The main subsystem map is tracing, backends, interleaving, controllers, batching, and Envoys. For the full architecture and lifecycle, see [System Architecture](#10.1). [docs/developing/architecture-overview.md:13-23]()

Sources: [docs/developing/architecture-overview.md:13-23]()

## Architectural Subsystems Overview

The architecture connects a captured trace to an execution backend, then to the interleaver and the model’s controller-installed forwards. Envoys expose model locations to intervention code; batching scopes and combines invocations. The table summarizes these roles without duplicating the subsystem deep dives. [docs/developing/architecture-overview.md:62-70]()

| Subsystem | Code entities | Role |
|---|---|---|
| Tracing | `Tracer`, `InterleavingTracer` | Capture and compile the trace body, then execute it through a backend. |
| Backend | `Backend`, `RemoteBackend`, `AsyncRemoteBackend`, `LocalSimulationBackend` | Define how a trace is run, including remote and local-simulation paths. |
| Interleaving | `Interleaver`, `Mediator` | Coordinate workers and serve values at model locations. |
| Controller | `install_controller` | Install the per-module forward path that hands values to the interleaver. |
| Batching | `Batcher` | Combine invocations and scope values to invocation rows. |
| Model proxy | `Envoy`, `eproperty` | Expose module locations and served values to intervention code. |

Sources: [docs/developing/architecture-overview.md:62-70](), [docs/developing/index.md:31-55]()

## Component Relationships and Architecture

This diagram bridges user-facing concepts—trace blocks and Envoy attributes—to the code entities that coordinate execution. `Interleaver.handle(location, value)` is the shared handoff for values produced by a module controller, a runtime, or source-level instrumentation. [docs/developing/architecture-overview.md:78-104]()

**Core architecture and code-entity mapping**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        TraceUser["User writes with model.trace(...)"]
        ReadUser["User reads model.layer.output"]
        EditUser["User modifies a served activation"]
    end

    subgraph CodeEntities["Code Entity Space"]
        TraceMethod["Envoy.trace"]
        TracerClass["InterleavingTracer"]
        BackendCall["Backend.__call__"]
        EnvoyClass["Envoy"]
        EPropertyClass["eproperty"]
        HandleMethod["Interleaver.handle(location, value)"]
        MediatorClass["Mediator"]
        Controller["install_controller"]
        Forward["module.forward(...)"]
    end

    TraceUser --> TraceMethod --> TracerClass --> BackendCall
    ReadUser --> EnvoyClass --> EPropertyClass --> HandleMethod
    EditUser --> EPropertyClass --> HandleMethod
    BackendCall --> MediatorClass
    MediatorClass --> HandleMethod
    Forward --> Controller --> HandleMethod
    HandleMethod --> MediatorClass
```

Sources: [docs/developing/architecture-overview.md:78-104]()

## Interleaving and Execution Lifecycle

The trace body is captured and compiled rather than run inline. During execution, intervention workers and the model take turns: the interleaver starts workers, the model runs, and controller handoffs allow workers to receive or modify values. For the controller, provider matching, events, and greenlet switching, see [Interleaver and Controller Internals](#10.2). [docs/developing/architecture-overview.md:16-23]()

**Trace-to-model execution path**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        TraceBlock["with model.trace(input): ..."]
        ActivationRead["Read or edit model.layer.output"]
    end

    subgraph CodeEntities["Code Entity Space"]
        Capture["Tracer.__enter__"]
        Execute["Tracer.__exit__"]
        Backend["Backend.__call__"]
        Interleave["Envoy.interleave"]
        Worker["Mediator"]
        Forward["module.forward(...)"]
        Controller["controller forward"]
        Handle["Interleaver.handle(location, value)"]
        Result["push_result(frame, mediator.lcls)"]
    end

    TraceBlock --> Capture --> Execute --> Backend --> Interleave
    Interleave --> Worker
    Interleave --> Forward --> Controller --> Handle
    ActivationRead --> Worker
    Handle --> Worker
    Worker --> Handle
    Interleave --> Result
```

Sources: [docs/developing/architecture-overview.md:106-130]()

## Subsystem Details

### System Architecture

The system architecture page describes how tracing, backends, the interleaver, mediator workers, controllers, batching, and Envoys fit together. For details, see [System Architecture](#10.1). [docs/developing/architecture-overview.md:62-76]()

Sources: [docs/developing/architecture-overview.md:62-76]()

### Interleaver and Controller Internals

The interleaver owns controllers and workers; the controller is the forward path installed on wrapped modules. The interleaver’s shared `handle` operation connects module outputs and other runtime values to workers. For details, see [Interleaver and Controller Internals](#10.2). [docs/developing/architecture-overview.md:66-87]()

Sources: [docs/developing/architecture-overview.md:66-87]()

### Tracing Pipeline

The tracing pipeline covers the lifecycle from trace entry and source capture through compilation and backend execution. The architecture overview identifies this as a separate layer from interleaving and backend execution. For details, see [Tracing Pipeline](#10.3). [docs/developing/architecture-overview.md:110-116]()

Sources: [docs/developing/architecture-overview.md:110-116]()

### Batching Internals

The `Batcher` combines invocations and scopes values to the relevant invocation rows. Runtime-specific layouts can use specialized batchers; the runtime extension guide names `DiffusionBatcher` as an example and describes vLLM’s runtime-owned `VLLMBatcher`. For details, see [Batching Internals](#10.4). [docs/developing/architecture-overview.md:68-69](), [docs/developing/adding-a-new-runtime.md:86-93]()

Sources: [docs/developing/architecture-overview.md:68-69](), [docs/developing/adding-a-new-runtime.md:86-93]()

### Exception Handling and Debugging

Exception handling and debugging are documented separately from the architecture overview. The development index points to dedicated controller and interleaver references; consult [Exception Handling and Debugging](#10.5) for the error taxonomy, traceback reconstruction, and debugging behavior. [docs/developing/index.md:29-37]()

Sources: [docs/developing/index.md:29-37]()

### Saving Values and the py_mount C Extension

`obj.save()` is provided by the optional `nnsight._c.py_mount` extension, which mounts the method on Python’s base `object` type. If the extension is unavailable, `nnsight.save(obj)` remains available. For details, see [Saving Values and the py_mount C Extension](#10.6). [docs/developing/testing.md:72-86]()

Sources: [docs/developing/testing.md:72-86]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [NNsight.md](NNsight.md)
- [README.md](README.md)
- [docs/developing/adding-a-new-runtime.md](docs/developing/adding-a-new-runtime.md)
- [docs/developing/architecture-overview.md](docs/developing/architecture-overview.md)
- [docs/developing/serialization.md](docs/developing/serialization.md)
- [docs/developing/testing.md](docs/developing/testing.md)

</details>



## Purpose and Scope
This document provides a comprehensive technical overview of nnsight's internal architecture. It outlines the overall system layout, component relationships, data flow, and implementation details across the core layers: the tracing layer, the intervention layer, the modeling layer, and the backends.

---

## Architecture Overview

NNsight implements a deferred execution model where user code within a `with model.trace(...)` block is captured, compiled, and executed in coordination with a neural network's forward pass. Rather than relying on traditional permanent forward hooks or side effects during the trace context entry, nnsight captures the intervention statements as code objects and runs them interleaved with model execution.

The system is organized into four primary layers:
1. **Tracing Layer**: Captures Python code blocks via frame inspection and AST parsing, handles context management (`session`, `trace`, `edit`, `scan`), and compiles code for deferred execution `[src/nnsight/tracing/tracer.py]()`.
2. **Intervention Layer**: Manages module mirroring (`Envoy`), proxy properties (`eproperty`), the greenlet-based scheduling (`Mediator`/`Interleaver`), and source code interception `[src/nnsight/intervention/envoy.py](), [src/nnsight/intervention/interleaver.py]()`.
3. **Modeling Layer**: Provides base wrapping (`NNsight`), model-specific integration classes (`TransformersModel`, `DiffusionModel`, `VLLM`), and utilities for meta tensors, lazy loading, and tensor parallelism `[src/nnsight/modeling/base.py](), [src/nnsight/modeling/transformers.py]()`.
4. **Backends**: Defines execution strategies via the `Backend` protocol, including local execution, remote submission to NDIF (`RemoteBackend`, `AsyncRemoteBackend`), and local simulation `[src/nnsight/tracing/backend.py](), [src/nnsight/intervention/backends/base.py]()`.

**Figure 1: System Architecture Layers**

```mermaid
graph TB
    subgraph UserLayer["User Interface Layer"]
        User["User Code"]
        NNsightModule["NNsight<br/>src/nnsight/modeling/base.py"]
        TransformersModel["TransformersModel<br/>src/nnsight/modeling/transformers.py"]
        VLLM["VLLM<br/>src/nnsight/modeling/vllm/vllm.py"]
    end
    
    subgraph CaptureLayer["Intervention Capture Layer"]
        TracerBase["Tracer<br/>src/nnsight/tracing/tracer.py"]
        InterleavingTracer["InterleavingTracer<br/>src/nnsight/intervention/tracer.py"]
        Invoker["Invoker<br/>src/nnsight/intervention/batching.py"]
    end
    
    subgraph OrchestrationLayer["Execution Orchestration Layer"]
        Envoy["Envoy<br/>src/nnsight/intervention/envoy.py"]
        Interleaver["Interleaver<br/>src/nnsight/intervention/interleaver.py"]
        Mediator["Mediator<br/>src/nnsight/intervention/interleaver.py"]
        eproperty["eproperty API<br/>src/nnsight/intervention/eproperty.py"]
    end
    
    subgraph BackendLayer["Backend Layer"]
        BackendBase["Backend<br/>src/nnsight/tracing/backend.py"]
        ExecutionBackend["Backend subclasses<br/>src/nnsight/intervention/backends/"]
    end
    
    User -->|"model.trace()"| InterleavingTracer
    
    NNsightModule -->|"inherits"| Envoy
    TransformersModel -->|"inherits"| NNsightModule
    VLLM -->|"inherits"| NNsightModule
    
    InterleavingTracer -->|"inherits"| TracerBase
    Invoker -->|"inherits"| TracerBase
    
    InterleavingTracer -->|"creates List[Mediator]"| Mediator
    Interleaver -->|"self.mediators"| Mediator
    Envoy -->|"self.interleaver"| Interleaver
    
    TracerBase -->|"self.backend"| BackendBase
    ExecutionBackend -->|"implements"| BackendBase
```

Sources: `[src/nnsight/tracing/tracer.py](), [src/nnsight/intervention/envoy.py](), [src/nnsight/intervention/interleaver.py](), [src/nnsight/tracing/backend.py](), [src/nnsight/modeling/base.py](), [src/nnsight/modeling/transformers.py](), [src/nnsight/modeling/vllm/vllm.py]()`

---

## Core Component Relationships

The interplay between module mirroring, the tracing context, and greenlet execution relies on several key entities communicating through standardized events.

**Figure 2: Core Component Relationships and Data Flow**

```mermaid
graph TB
    subgraph ModuleWrapping["Module Wrapping (intervention/envoy.py)"]
        PyTorchModule["torch.nn.Module"]
        Envoy["Envoy<br/>self._module<br/>self.interleaver<br/>self.path"]
    end
    
    subgraph CodeCapture["Code Capture (tracing/)"]
        capture["Tracer.__enter__<br/>tracing/tracer.py"]
        ExitTracingException["ExitTracingException<br/>tracing/tracer.py"]
        TracerInfo["Tracer.Info<br/>self.source<br/>self.frame<br/>self.code"]
    end
    
    subgraph ExecutionMgmt["Execution Management"]
        InterleavingTracer["InterleavingTracer<br/>intervention/tracer.py"]
        Interleaver["Interleaver<br/>intervention/interleaver.py"]
        eproperty_get["eproperty.__get__<br/>intervention/eproperty.py"]
    end
    
    subgraph WorkerWorkers["Worker Greenlets"]
        Mediator["Mediator<br/>greenlet worker"]
        controller_forward["controller forward<br/>intervention/source.py"]
    end
    
    PyTorchModule -->|"__init__"| Envoy
    
    InterleavingTracer -->|"__enter__"| capture
    capture -->|"raises"| ExitTracingException
    capture --> TracerInfo
    
    eproperty_get -->|"requests value"| Interleaver
    
    Interleaver -->|"manages"| Mediator
    Mediator -->|"yields control"| Interleaver
    
    PyTorchModule -->|"triggers"| controller_forward
    controller_forward -->|"interleaver.handle()"| Interleaver
```

- **`Envoy`** (`[src/nnsight/intervention/envoy.py]()`): Recursively wraps a `torch.nn.Module` to expose attribute-based navigation, proxy properties, and integration with the interleaving engine.
- **`eproperty`** (`[src/nnsight/intervention/eproperty.py]()`): A descriptor managing `.output`, `.input`, `.inputs`, and other served attributes. When accessed inside a trace, it invokes the underlying mediator protocol to block until the model supplies the requested value.
- **`Interleaver` and `Mediator`** (`[src/nnsight/intervention/interleaver.py]()`): Coordinate execution on a single thread using greenlets. The `Mediator` runs user intervention code, parking when awaiting model activations, while the model execution runs in the main thread and resumes workers via `interleaver.handle()`.

Sources: `[src/nnsight/intervention/envoy.py](), [src/nnsight/intervention/interleaver.py](), [src/nnsight/intervention/eproperty.py](), [src/nnsight/tracing/tracer.py]()`

---

## Tracing Layer

The tracing layer handles capturing user intervention blocks without immediately executing them. When entering a `with model.trace(...) as tracer:` block, `Tracer.__enter__` (`[src/nnsight/tracing/tracer.py:34-35]()`) inspects the call stack, extracts the source code corresponding to the `with` body, and raises an `ExitTracingException` (`[src/nnsight/tracing/tracer.py:68]()`) to bypass normal inline Python execution.

The captured source is compiled into a standalone Python code object via `Tracer.compile()` (`[src/nnsight/tracing/tracer.py:60]()`) and handed to a `Backend`. The `Backend` determines whether to execute it locally via greenlet interleaving, serialize it for remote transmission to an NDIF cluster via `RemoteBackend` (`[src/nnsight/intervention/backends/remote.py]()`), or run a dry run via `LocalSimulationBackend` (`[src/nnsight/intervention/backends/local.py]()`).

The `Tracer.Info` class (`[src/nnsight/tracing/tracer.py:38-41]()`) stores the caller's live frame and the compiled code object. For remote execution, the live frame is replaced by a `SerializedFrame` (`[src/nnsight/tracing/util.py:130-134]()`) which only retains code metadata for tracebacks and source lookup, with the actual code object and scope rebuilt on the remote side from the source-reduced interventions payload (`[docs/developing/serialization.md:40-56]()`).

The `capture()` method (`[src/nnsight/tracing/tracer.py:34-35]()`) memoizes the parse and compile steps using a `BLOCKS` cache (`[src/nnsight/tracing/globals.py:10]()`) keyed by `(code.co_filename, frame.f_lineno, code.co_name, code.co_firstlineno)` (`[docs/developing/tracing-pipeline.md:56-57]()`). This ensures that a `with` block inside a loop is parsed and compiled only once. `SOURCES` (`[src/nnsight/tracing/globals.py:9]()`) caches raw file text.

Sources: `[src/nnsight/tracing/tracer.py](), [src/nnsight/tracing/backend.py](), [src/nnsight/intervention/backends/remote.py](), [src/nnsight/intervention/backends/local.py](), [src/nnsight/tracing/util.py](), [src/nnsight/tracing/globals.py](), [docs/developing/tracing-pipeline.md](), [docs/developing/serialization.md]()`

---

## Intervention Layer

The intervention layer implements the execution engine that interleaves model execution with user-defined intervention statements. 

1. **Controller Forward**: Every wrapped module receives a controller forward hook installed via `install_controller` (`[src/nnsight/intervention/source.py]()`) that intercepts inputs and outputs.
2. **Event Protocol**: Mediators and the interleaver exchange events (`VALUE`, `SWAP`, `SKIP`, `BARRIER`) to synchronize state (`[src/nnsight/intervention/interleaver.py]()`). When a user reads `model.layer.output`, the active mediator requests the value from the interleaver and yields control until the model reaches that module's forward pass.
3. **Batching**: `Batcher` instances (`[src/nnsight/intervention/batching.py]()`) manage multi-prompt invoker groups, slicing and widening tensors so that batched inputs map correctly to individual `tracer.invoke(...)` blocks.

Sources: `[src/nnsight/intervention/interleaver.py](), [src/nnsight/intervention/source.py](), [src/nnsight/intervention/batching.py]()`

---

## Modeling Layer

The modeling layer bridges native PyTorch modules and HuggingFace/diffusion/vLLM runtimes to nnsight's tracing abstractions.

- **`NNsight` Base Class** (`[src/nnsight/modeling/base.py]()`): Provides the root envoy wrapper and session management context.
- **Model Integrations**: Subclasses such as `TransformersModel` (`[src/nnsight/modeling/transformers.py]()`), `DiffusionModel` (`[src/nnsight/modeling/diffusion.py]()`), and `VLLM` (`[src/nnsight/modeling/vllm/vllm.py]()`) implement tokenization, prompt collation, pipeline setup, and generation looping.
- **Meta Tensors & Sharding**: Utilities support lazy loading (`dispatch=False`), meta-device initialization under `MetaDevice` torch function modes, and tensor parallelism fragment handling (`[src/nnsight/modeling/tp/fragments.py]()`).

Sources: `[src/nnsight/modeling/base.py](), [src/nnsight/modeling/transformers.py](), [src/nnsight/modeling/diffusion.py](), [src/nnsight/modeling/vllm/vllm.py](), [src/nnsight/modeling/tp/fragments.py]()`

---

## Backends

Backends decouple trace capture from trace execution. The base `Backend` class (`[src/nnsight/tracing/backend.py](), [src/nnsight/intervention/backends/base.py]()`) defines the execution protocol:

```python
class Backend:
    def __call__(self, tracer):
        tracer.execute(tracer.info.code)
```

Concrete implementations include:
- **Local Execution**: Directly executes the compiled trace code using greenlet interleaving against the loaded PyTorch model.
- **`RemoteBackend`**: Serializes the trace info, model key, and referenced non-installed modules via `CustomCloudPickler` (`[src/nnsight/intervention/serialization.py:59]()`), establishes a WebSocket subscription for progress updates, and posts the job payload to an NDIF server (`[src/nnsight/intervention/backends/remote.py]()`).
- **`AsyncRemoteBackend`**: Provides asynchronous resolution (`await backend`) and stream iteration (`async for update in backend`) over remote execution jobs (`[src/nnsight/intervention/backends/remote.py]()`).
- **`LocalSimulationBackend`**: Simulates remote serialization and server-side deserialization locally for offline debugging and verification (`[src/nnsight/intervention/backends/local.py]()`).

Sources: `[src/nnsight/tracing/backend.py](), [src/nnsight/intervention/backends/base.py](), [src/nnsight/intervention/backends/remote.py](), [src/nnsight/intervention/backends/local.py](), [src/nnsight/intervention/serialization.py]()`

---

# Page: Interleaver and Controller Internals

# Interleaver and Controller Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench_micro.py](bench_micro.py)
- [docs/concepts/interleaver-and-controller.md](docs/concepts/interleaver-and-controller.md)
- [docs/concepts/source-tracing.md](docs/concepts/source-tracing.md)
- [docs/developing/controller.md](docs/developing/controller.md)
- [docs/developing/interleaver-internals.md](docs/developing/interleaver-internals.md)
- [docs/developing/source-internals.md](docs/developing/source-internals.md)
- [src/nnsight/intervention/envoy.py](src/nnsight/intervention/envoy.py)
- [src/nnsight/intervention/interleaver.py](src/nnsight/intervention/interleaver.py)
- [src/nnsight/intervention/iterator.py](src/nnsight/intervention/iterator.py)
- [src/nnsight/modeling/base.py](src/nnsight/modeling/base.py)
- [src/nnsight/modeling/language.py](src/nnsight/modeling/language.py)
- [src/nnsight/modeling/mixins/loadable.py](src/nnsight/modeling/mixins/loadable.py)
- [src/nnsight/modeling/mixins/meta.py](src/nnsight/modeling/mixins/meta.py)
- [tests/test_interleaving.py](tests/test_interleaving.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>





## Purpose and Scope

This page provides a deep technical dive into the core runtime engine of NNsight: the **Interleaver** and **Controller** architecture (`src/nnsight/intervention/interleaver.py`, `src/nnsight/intervention/envoy.py`) [src/nnsight/intervention/envoy.py:1-43](), [src/nnsight/intervention/interleaver.py:1-37](). NNsight bridges standard PyTorch forward passes with user-defined intervention code written inside `with model.trace(...):` blocks by coordinating execution across greenlet-based cooperative coroutines. Rather than relying on permanent PyTorch hooks, NNsight instruments every module with a lightweight **Controller** forward method that passes through at engine speed when idle and routes tensor data through `Interleaver.handle` when tracing [src/nnsight/intervention/interleaver.py:25-37]().

This section covers:
- The controller forward installed on every module and its pass-through fast path [src/nnsight/intervention/envoy.py:134-151]().
- Greenlet switching between the parent model execution and worker intervention blocks via `Mediator` [src/nnsight/intervention/interleaver.py:11-37]().
- The event protocol (`VALUE`, `SWAP`, `SKIP`, `BARRIER`) and `Pending` records [src/nnsight/intervention/interleaver.py:56-95]().
- Occurrence counting and provider matching across generation steps and iterative loops [src/nnsight/intervention/interleaver.py:73-95]().
- Barrier implementation for cross-worker synchronization [src/nnsight/intervention/interleaver.py:56-72]().
- Performance characteristics of the fast path and trace overhead.

Sources: [src/nnsight/intervention/envoy.py:1-43](), [src/nnsight/intervention/interleaver.py:1-37]()

---

## Controller Forward Architecture

When an `Envoy` is constructed, it invokes `interleaver.instrument(envoy)`, which assigns a `Controller` instance directly to the underlying PyTorch module's `forward` attribute [src/nnsight/intervention/envoy.py:134-151]().

Title: Controller and Interleaver Entity Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        EnvoyClass["Envoy (src/nnsight/intervention/envoy.py)"]
        InterleaverClass["Interleaver (src/nnsight/intervention/interleaver.py)"]
        ControllerClass["Controller (src/nnsight/intervention/controller.py)"]
        MediatorClass["Mediator (src/nnsight/intervention/interleaver.py)"]
        TracerClass["InterleavingTracer (src/nnsight/intervention/tracer.py)"]
    end

    subgraph "Execution Flow"
        ModelForward["Model Forward Pass"]
        CheckActive["Controller.active()"]
        HandleCall["Interleaver.handle()"]
        WorkerGreenlet["Mediator Worker Greenlet"]
    end

    EnvoyClass -- "initializes & instruments" --> InterleaverClass
    InterleaverClass -- "installs forward" --> ControllerClass
    TracerClass -- "spawns" --> MediatorClass
    ControllerClass -- "invokes" --> ModelForward
    ModelForward -- "reaches module" --> CheckActive
    CheckActive -- "active trace & busy" --> HandleCall
    HandleCall -- "switches value" --> WorkerGreenlet
```
Sources: [src/nnsight/intervention/envoy.py:134-151](), [src/nnsight/intervention/interleaver.py:55-126]()

### The Controller Forward Mechanism

The controller replaces the module's `forward` method with a custom callable that intercepts execution only when an active, busy interleaver is present [src/nnsight/intervention/interleaver.py:25-37]().

Because the controller is stored in the module's instance `__dict__` under `forward`, PyTorch's `nn.Module.__call__` executes it directly without incurring the overhead of traditional hook dictionaries or dispatch logic. When no active trace is running (`interleaver is None` or `not interleaver.busy`), the controller immediately executes the original body, ensuring that untraced model runs execute at native engine speed [src/nnsight/intervention/interleaver.py:11-37]().

Sources: [src/nnsight/intervention/envoy.py:134-151](), [src/nnsight/intervention/interleaver.py:11-37]()

---

## Greenlet Switching and Event Protocol

Intervention code runs inside **greenlets** (cooperative single-threaded coroutines via the `greenlet` library) managed by `Mediator` instances [src/nnsight/intervention/interleaver.py:11-37](). Each `tracer.invoke(...)` block or registered edit corresponds to one worker greenlet.

Title: Greenlet Park and Switch Protocol
```mermaid
graph TD
    subgraph "Natural Language Space"
        ModelExecution["Model Forward Execution"]
        WorkerIntervention["Intervention Worker Code"]
    end

    subgraph "Code Entity Space"
        ParentGreenlet["Parent Greenlet (Model Side)"]
        Controller["Controller forward"]
        InterleaverHandle["Interleaver.handle()"]
        MediatorClass["Mediator (src/nnsight/intervention/interleaver.py)"]
        ChildGreenlet["Child Greenlet (Worker)"]
    end

    ModelExecution --> Controller
    Controller --> InterleaverHandle
    InterleaverHandle -- "calls Mediator.handle()" --> MediatorClass
    MediatorClass -- "switch(value)" --> ChildGreenlet
    ChildGreenlet -- "parks on Pending" --> MediatorClass
    MediatorClass -- "switch(Pending)" --> ParentGreenlet
    ParentGreenlet --> ModelExecution
```
Sources: [src/nnsight/intervention/interleaver.py:11-37](), [src/nnsight/intervention/interleaver.py:118-140]()

### The Event Protocol

When an intervention requests a value, swaps it, skips a computation, or synchronizes, the worker parks by yielding a `Pending` record containing an `Event` type [src/nnsight/intervention/interleaver.py:56-95]():

| Event Type | Park Method | Served By | Description |
|:---|:---|:---|:---|
| `VALUE` | `Mediator.value(loc)` | Model controller | Reads a location's live tensor without modification [src/nnsight/intervention/interleaver.py:68-68](). |
| `SWAP` | `Mediator.swap(loc, val)` | Model controller | Replaces a location's live tensor with an intervention value [src/nnsight/intervention/interleaver.py:69-69](). |
| `SKIP` | `Mediator.skip(loc, val)` | Model controller | Bypasses the module body entirely, substituting a replacement output [src/nnsight/intervention/interleaver.py:70-70](). |
| `BARRIER` | `Mediator.barrier()` | Another worker | Synchronizes multiple worker greenlets without model interaction [src/nnsight/intervention/interleaver.py:71-71](). |

Sources: [src/nnsight/intervention/interleaver.py:56-95](), [src/nnsight/intervention/interleaver.py:118-140]()

---

## Occurrence Counting and Provider Matching

Because modules and operations can be visited multiple times during execution (such as during multi-token text generation loops), NNsight tracks occurrences via the interleaver's global counter dictionary:

- **Global Counters:** `Interleaver` maintains `counts[provider]`, which increments once per visit after all active workers have been served [docs/developing/interleaver-internals.md:88-94]().
- **Occurrence Tagging (`.i{n}`):** A worker stores the counts active at its startup (`counts_at_start`). Its target occurrence for any location is computed as `occurrence(loc) = counts[loc] - counts_at_start[loc]` [docs/developing/interleaver-internals.md:88-94]().
- **Iteration Pinned vs. Relaxed:** Inside `tracer.iter[k]`, a worker pins its target iteration to `k`. Once that visit is processed, the mediator relaxes its iteration constraint (`iteration = None`) so subsequent requests follow the model sequentially [docs/developing/interleaver-internals.md:97-107]().

If a worker requests a location that has already been passed by the model without being serviced, an `OutOfOrderError` is raised [src/nnsight/intervention/interleaver.py:109-117]().

Sources: [src/nnsight/intervention/interleaver.py:73-117](), [src/nnsight/intervention/interleaver.py:134-140](), [docs/developing/interleaver-internals.md:88-94](), [docs/developing/interleaver-internals.md:97-107]()

---

## Barrier Implementation

`Event.BARRIER` enables synchronization across multiple concurrent invoke blocks or asynchronous tasks without requiring model-side provider intervention [src/nnsight/intervention/interleaver.py:56-72]().

- When a worker calls `Mediator.barrier()`, it parks with `Event.BARRIER` and no provider string [src/nnsight/intervention/interleaver.py:56-72]().
- The interleaver tracks active barriers. The last worker greenlet to reach the barrier releases all previously parked waiting workers, allowing execution across independent invoke scopes to lock-step [docs/developing/interleaver-internals.md:68-72]().
- If a trace terminates with dangling barriers (fewer blocks reached the barrier than expected), a `ValueError` is raised pointing to the waiting line [src/nnsight/intervention/interleaver.py:109-117]().

Sources: [src/nnsight/intervention/interleaver.py:56-72](), [src/nnsight/intervention/interleaver.py:109-117](), [docs/developing/interleaver-internals.md:68-72]()

---

## Performance Characteristics and Fast Path

The design of the interleaver and controller prioritizes minimal overhead during untraced execution and predictable scaling during tracing [src/nnsight/intervention/interleaver.py:11-37]():

1.  **Untraced Fast Path:** When no trace is active (`interleaver is None` or `not interleaver.busy`), the controller invokes the underlying module body immediately, incurring a single attribute lookup and conditional check per module call [src/nnsight/intervention/interleaver.py:11-37]().
2.  **Constant-Time Model Scaling:** Pipeline overhead is independent of model parameter count. It scales strictly with the number of instrumented module visits and active intervention workers (`Mediator` instances) [src/nnsight/intervention/interleaver.py:11-37]().
3.  **Trace Consolidation:** Because standing up an interleaver and spawning worker greenlets carries a fixed setup cost, looping within a single trace block (`with model.trace(x):`) is substantially faster than executing multiple independent single-module traces [src/nnsight/intervention/interleaver.py:11-37]().

Sources: [src/nnsight/intervention/interleaver.py:11-37](), [src/nnsight/intervention/envoy.py:134-151]()

---

# Page: Tracing Pipeline

# Tracing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/performance.md](docs/developing/performance.md)
- [docs/developing/tracing-pipeline.md](docs/developing/tracing-pipeline.md)
- [src/nnsight/intervention/batching.py](src/nnsight/intervention/batching.py)
- [src/nnsight/intervention/tracer.py](src/nnsight/intervention/tracer.py)
- [src/nnsight/modeling/vllm/serve/server.py](src/nnsight/modeling/vllm/serve/server.py)
- [src/nnsight/modeling/vllm/tracer.py](src/nnsight/modeling/vllm/tracer.py)
- [src/nnsight/tracing/globals.py](src/nnsight/tracing/globals.py)
- [src/nnsight/tracing/tracer.py](src/nnsight/tracing/tracer.py)
- [src/nnsight/tracing/util.py](src/nnsight/tracing/util.py)
- [tests/test_batching.py](tests/test_batching.py)
- [tests/test_tracing.py](tests/test_tracing.py)

</details>



## Purpose and Scope

This page provides a deep technical walkthrough of the tracing pipeline in NNsight (`src/nnsight/tracing/tracer.py`), explaining how a user's `with` block (such as `with model.trace(...)`) is captured, parsed, memoized, compiled, and executed. It details frame access, source extraction, AST parsing via `_parse_block`, process-wide memoization in `BLOCKS` and `SOURCES`, control-flow interception via `ExitTracingException` and `skip_context`, static type hints, and variable synchronization.

Sources: [src/nnsight/tracing/tracer.py:1-151](), [src/nnsight/tracing/globals.py:1-31]()

---

## 1. Pipeline Overview and Lifecycle

When a user enters a tracing context, NNsight intercepts inline execution so that the code inside the block can be executed later by a backend (e.g., interleaved with a model's forward pass).

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["User enters 'with model.trace(...):'"] --> B["Capture calling frame & line"]
    B --> C["Parse block body AST"]
    C --> D["Arm skip hook & raise ExitTracingException"]
    D --> E["Backend executes compiled code"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    A1["Tracer.__init__ [src/nnsight/tracing/tracer.py]"] --> B1["Tracer.capture() [src/nnsight/tracing/tracer.py]"]
    B1 --> C1["Tracer.parse() & _parse_block() [src/nnsight/tracing/tracer.py]"]
    C1 --> D1["skip_context() & ExitTracingException [src/nnsight/tracing/tracer.py]"]
    D1 --> E1["Backend.__call__() [src/nnsight/tracing/backend.py] & Tracer.execute()"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
    E -.-> E1
```
Title: Tracing Pipeline Overview

The `Tracer` (`src/nnsight/tracing/tracer.py`) is model-agnostic and performs five steps:
1.  **Capture**: Finds the calling frame and its source.
2.  **Parse**: Locates the `with` node at the trace line.
3.  **Build**: Wraps the block *body* in a compilable module.
4.  **Compile**: Compiles the body to a code object.
5.  **Execute**: Runs the code object and pushes results back into the caller's frame.

Between compilation and execution, `__enter__` arms a skip hook to prevent inline execution, and `__exit__` hands the compiled body to the backend. [docs/developing/tracing-pipeline.md:11-25]()

Sources: [src/nnsight/tracing/tracer.py:1-25](), [docs/developing/tracing-pipeline.md:1-40]()

---

## 2. Frame Access and Source Extraction

### Finding the Caller's Frame

`Tracer.capture()` inspects the calling stack to locate the user frame [src/nnsight/tracing/tracer.py:35-45](). Specifically, it accesses frames using `sys._getframe(2)` to bypass internal context manager plumbing and reach the user's live frame (`FrameType`), capturing globals, locals, filename, and line numbers [docs/developing/tracing-pipeline.md:51-60](). Subclasses like `EditingTracer` (`src/nnsight/intervention/editing.py`) may adjust this depth if their `__enter__` method is structured differently [docs/developing/tracing-pipeline.md:77-81]().

### Source Retrieval via `Tracer.source`

`Tracer.source(filename)` retrieves the source text for a given filename, caching it in `SOURCES` (`src/nnsight/tracing/globals.py`) so files are read at most once [docs/developing/tracing-pipeline.md:100-117](). It handles three primary environments:
1.  **Files and Jupyter Notebook Cells**: Retrieved via `linecache.getlines(filename)`, ensuring line numbers align with execution. `checkcache` is deliberately *not* called to avoid line number shifts if a file is edited mid-run [docs/developing/tracing-pipeline.md:104-108]().
2.  **`python -c "..."`**: Recovered from `sys.orig_argv` when the filename is `<string>` [docs/developing/tracing-pipeline.md:109-111]().
3.  **Missing Sources**: Unrecoverable sources (like raw `exec` strings or `<stdin>`) yield an empty string, which fails the parse and raises `WithBlockNotFoundError` via `_not_found_message` [src/nnsight/tracing/tracer.py:57-109]() [docs/developing/tracing-pipeline.md:112-116]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Extract file source text"] --> B{"Source available?"}
    B -- "Yes" --> C["Cache in SOURCES dict"]
    B -- "No" --> D["Raise WithBlockNotFoundError"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    A1["Tracer.source(filename) [src/nnsight/tracing/tracer.py]"] --> B1{"filename in SOURCES or linecache"}
    B1 -- "linecache / sys.orig_argv" --> C1["SOURCES[filename] [src/nnsight/tracing/globals.py]"]
    B1 -- "None / stdin" --> D1["_not_found_message() [src/nnsight/tracing/tracer.py:66]"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
```
Title: Source Extraction Flow

Sources: [src/nnsight/tracing/tracer.py:57-110](), [src/nnsight/tracing/globals.py:20-23](), [docs/developing/tracing-pipeline.md:99-122]()

---

## 3. AST Parsing and BLOCKS Memoization

### AST Slicing and Parsing (`_parse_block`)

`Tracer.parse(source, lineno)` locates the `ast.With` or `ast.AsyncWith` node starting at the specified line number [docs/developing/tracing-pipeline.md:123-136](). It first tries `_parse_block` (`src/nnsight/tracing/tracer.py`), which slices just the block out by indentation and bracket depth, dedents it, parses it, and shifts line numbers back. An unparseable slice falls back to parsing the whole file. Blank lines and comments never end the slice to prevent premature parsing. `parse` returns `None` if no `with` block is found at that line. [docs/developing/tracing-pipeline.md:123-136]()

### Process-Wide Memoization in `BLOCKS`

To prevent redundant file reads and AST parsing across loops or repeated trace invocations, NNsight memoizes compiled block data in the process-wide `BLOCKS` dictionary (`src/nnsight/tracing/globals.py`) [docs/developing/tracing-pipeline.md:64-85]().

| Cache Key Component | Description |
|---|---|
| `code.co_filename` | Source file path |
| `frame.f_lineno` | Line number of the `with` statement |
| `code.co_name` | Enclosing function or module name |
| `code.co_firstlineno` | First line number of the enclosing code block |

When a site is not a `with` block, `BLOCKS` caches `(None, None)` so negative verdicts avoid repeated parsing [docs/developing/tracing-pipeline.md:77-81](). `SOURCES` (`src/nnsight/tracing/globals.py`) also caches raw file text. Neither cache is evicted or re-validated against on-disk changes, meaning a file edited mid-run is traced as it was first seen. [docs/developing/tracing-pipeline.md:83-85]()

Sources: [src/nnsight/tracing/globals.py:24-31](), [docs/developing/tracing-pipeline.md:64-90]()

---

## 4. Control-Flow Interception: `ExitTracingException` and `skip_context`

To prevent the `with` block body from executing inline before the backend can take over, NNsight sets up a per-frame trace hook via `skip_context(tracer)` [src/nnsight/tracing/tracer.py:118-124]().

1.  **Trace Hook Installation**: `skip_context` sets a per-frame `f_trace` hook that raises `ExitTracingException` (`src/nnsight/tracing/tracer.py`) the moment execution reaches the body's first line. It also sets a no-op global `sys.settrace` to ensure Python delivers per-frame events. Any displaced tracer (debugger, coverage) is restored in `__exit__`. [docs/developing/tracing-pipeline.md:131-134]()
2.  **Validation Rules**:
    *   The body must start on its own line. A body written on the `with` line would run where it stands and again through the backend, so `skip_context` raises a `ValueError` refusing it. [docs/developing/tracing-pipeline.md:137-140]()
3.  **Exception Catching**: `Tracer.__exit__` catches `ExitTracingException` silently and passes control over to the backend executor [src/nnsight/tracing/tracer.py:48-54]().

Sources: [src/nnsight/tracing/tracer.py:48-151](), [docs/developing/tracing-pipeline.md:145-151]()

---

## 5. Compilation, Typing Helpers, and Variable Push/Pull

### Compilation and Execution

Once captured and parsed, the block body is wrapped in an `ast.Module` via `build(node)` (`src/nnsight/tracing/tracer.py`) and `fix_missing_locations`. It is then compiled into a `CodeType` object using `compile(module, frame)` (`src/nnsight/tracing/tracer.py`) under the original frame's filename and `co_name`, ensuring tracebacks read as if the body ran where it was written. This compiled code is then executed through the active `Backend` [docs/developing/tracing-pipeline.md:137-144]().

### Static Type Hints

NNsight does not currently provide specific typing helper structures for static type checking within trace blocks. The `Object` class mentioned in the previous version of this page is not present in the provided codebase. Users typically interact with `Envoy` objects and their properties, which return actual `torch.Tensor` or similar types, or `Mediator` objects that represent deferred computations.

### Variable Push/Pull

Variables computed or marked for saving inside the trace block are pushed back to the caller's frame locals upon completion via `push` (`src/nnsight/tracing/util.py`), allowing users to capture activations and intermediate values seamlessly [src/nnsight/tracing/util.py:14-16](). This ensures that values like `hidden` in `hidden = model.layer.output.save()` are available in the caller's frame after the `with` block exits. The `Scope` class (`src/nnsight/tracing/util.py`) manages the namespace for the executed block, capturing local variables from the original frame, sharing variables between sibling blocks via `shared_locals`, and writing back modified variables to the original frame. [src/nnsight/tracing/util.py:41-98]()

Sources: [src/nnsight/tracing/tracer.py:1-45](), [src/nnsight/tracing/util.py:14-16](), [src/nnsight/tracing/util.py:41-98]()

---

# Page: Batching Internals

# Batching Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/developing/batching-internals.md](docs/developing/batching-internals.md)
- [docs/developing/contributing.md](docs/developing/contributing.md)
- [docs/developing/extending-envoy.md](docs/developing/extending-envoy.md)
- [docs/developing/vllm-integration.md](docs/developing/vllm-integration.md)
- [docs/models/vllm.md](docs/models/vllm.md)
- [src/nnsight/intervention/batching.py](src/nnsight/intervention/batching.py)
- [src/nnsight/intervention/tracer.py](src/nnsight/intervention/tracer.py)
- [src/nnsight/modeling/vllm/batching.py](src/nnsight/modeling/vllm/batching.py)
- [src/nnsight/modeling/vllm/tracer.py](src/nnsight/modeling/vllm/tracer.py)
- [src/nnsight/tracing/tracer.py](src/nnsight/tracing/tracer.py)
- [src/nnsight/tracing/util.py](src/nnsight/tracing/util.py)
- [tests/test_batching.py](tests/test_batching.py)

</details>



## Purpose and Scope

The batching system in NNsight allows multiple `tracer.invoke()` blocks inside a single trace context to be combined into one batched forward pass [src/nnsight/intervention/batching.py:1-5](). Its primary responsibilities include:
- **Multi-invoke batching**: Collecting individual invoke inputs and assembling them into a unified forward input [src/nnsight/intervention/batching.py:72-83]().
- **Per-invoke isolation**: Scoping each mediator's read/write operations to its respective row range (`batch_group`) within the combined batch [src/nnsight/intervention/batching.py:7-12]().
- **Modification handling**: Slicing and splicing edits back into the main batch via `narrow()` and `widen()` [src/nnsight/intervention/batching.py:8-12]().
- **Specialized layouts**: Supporting non-standard tensor layouts such as diffusion classifier-free guidance (`DiffusionBatcher`) and vLLM token spans (`VLLMBatcher`) [src/nnsight/modeling/vllm/batching.py:59-60]().

Sources: [src/nnsight/intervention/batching.py:1-22](), [tests/test_batching.py:1-6](), [src/nnsight/modeling/vllm/batching.py:59-60]()

## Architecture Overview

The batching subsystem bridges the intervention layer with model-specific execution architectures, relying on model-defined hooks for input normalization and tensor layout management.

**Diagram: Batching Subsystem Architecture**
```mermaid
graph TB
    subgraph "ModelSidePrep"
        EnvoyClass["Envoy<br/>src/nnsight/intervention/envoy.py"]
        BatchSize["_batch_size()<br/>src/nnsight/intervention/envoy.py"]
        BatchFn["_batch()<br/>src/nnsight/intervention/envoy.py"]
    end

    subgraph "PerTraceBatcher"
        BatcherCls["Batcher<br/>src/nnsight/intervention/batching.py"]
        Narrow["narrow()<br/>src/nnsight/intervention/batching.py"]
        Widen["widen()<br/>src/nnsight/intervention/batching.py"]
        GatherSkip["gather_skip()<br/>src/nnsight/intervention/batching.py"]
        AssembleSkip["assemble_skip()<br/>src/nnsight/intervention/batching.py"]
    end

    subgraph "SpecializedBatchers"
        DiffusionBatcher["DiffusionBatcher<br/>src/nnsight/modeling/diffusion.py"]
        VLLMBatcher["VLLMBatcher<br/>src/nnsight/modeling/vllm/batching.py"]
    end

    subgraph "RuntimeInterleaving"
        InterleavingTracer["InterleavingTracer<br/>src/nnsight/intervention/tracer.py"]
        Interleaver["Interleaver<br/>src/nnsight/intervention/interleaver.py"]
        Mediator["Mediator<br/>src/nnsight/intervention/interleaver.py"]
    end

    EnvoyClass --> BatchSize
    EnvoyClass --> BatchFn
    InterleavingTracer -- "creates" --> BatcherCls
    BatcherCls --> Narrow
    BatcherCls --> Widen
    BatcherCls --> GatherSkip
    BatcherCls --> AssembleSkip
    BatcherCls <|-- DiffusionBatcher
    BatcherCls <|-- VLLMBatcher
    Interleaver -- "uses" --> BatcherCls
    Mediator -- "uses" --> BatcherCls
```
Sources: [src/nnsight/intervention/batching.py:72-143](), [src/nnsight/modeling/vllm/batching.py:59-141](), [src/nnsight/intervention/tracer.py:88-91](), [docs/developing/batching-internals.md:23-36]()

## Batch Group Construction and Input Normalization

When a trace contains multiple `tracer.invoke()` blocks, each invoke registers its inputs through the trace's `Batcher` instance [src/nnsight/intervention/batching.py:72-96]().

- **Model-side preparation**: `Envoy._batch_size(*inputs, **kwargs)` determines how many batch rows an invoke contributes (returning `0` for empty or parameter-only invokes) [tests/test_batching.py:58-60](). `Envoy._batch(invokes, fn)` combines the collected inputs into a single `(args, kwargs)` pair for the model [tests/test_batching.py:62-63]().
- **Batch Groups**: `Batcher.add(*inputs, **kwargs)` records each invoke and assigns a `batch_group` defined as `[start, size]` [src/nnsight/intervention/batching.py:35-36](), or `None` for groupless/empty invokes [docs/developing/batching-internals.md:39-45](). This `batch_group` is stored on the invoke's `Mediator` [docs/developing/batching-internals.md:48-51]().
- **Batching Flag**: `Batcher.batching` evaluates to `True` only when there are two or more non-empty invokes (`len(self.invokes) > 1`) [docs/developing/batching-internals.md:53-57](). A lone invoke acts as the entire batch, bypassing narrowing and widening.

**Diagram: Batch Group Slicing Data Flow**
```mermaid
graph LR
    subgraph "InvokeRegistry"
        I1["tracer.invoke(P1)<br/>group=[0, size1]"]
        I2["tracer.invoke(P2)<br/>group=[size1, size2]"]
    end

    subgraph "Batcher"
        Combined["Batcher.invokes<br/>Combined Batch Tensor"]
    end

    subgraph "Execution"
        NarrowOp["Batcher.narrow()<br/>tensor.narrow(0, start, size)"]
        WidenOp["Batcher.widen()<br/>_widen_tensor / torch.cat"]
    end

    I1 --> Combined
    I2 --> Combined
    Combined --> NarrowOp
    NarrowOp --> MediatorCode["Intervention Block"]
    MediatorCode --> WidenOp
    WidenOp --> Combined
```
Sources: [src/nnsight/intervention/batching.py:72-138](), [docs/developing/batching-internals.md:37-58](), [tests/test_batching.py:58-63]()

## Narrowing and Widening Semantics

The `Batcher` manages the correspondence between full batch tensors and per-invoke slices via `narrow()` and `widen()` [src/nnsight/intervention/batching.py:98-143]().

### `narrow`
`narrow(value, group)` inspects nested structures using `apply()` and slices tensors whose leading dimension equals the total batch size (`self.total`) [src/nnsight/intervention/batching.py:98-108]().
- `_narrow_tensor` performs `tensor.narrow(0, start, size)` for matching tensors, while non-batched tensors pass through untouched [src/nnsight/intervention/batching.py:109-126]().
- Narrowed tensor slices are tagged with `view._nnsight_batch = True`. Backward hooks utilize this marker to redirect gradient flow back to the storage-owning base tensor [src/nnsight/intervention/batching.py:119-125]().

### `widen`
`widen(full, group, edited)` merges an edited invoke tensor back into the full batch tensor [src/nnsight/intervention/batching.py:128-143](). Rather than using in-place assignment, widening reconstructs the batch using `torch.cat` (e.g., combining pre-slice, edited rows, and post-slice) to preserve autograd graph integrity and prevent aliasing [docs/developing/batching-internals.md:84-99]().

Sources: [src/nnsight/intervention/batching.py:98-143](), [docs/developing/batching-internals.md:59-107]()

## Batched Skips: `gather_skip` and `assemble_skip`

When `module.skip()` is used within a batched trace, the module's body is bypassed. Instead of splicing into an existing output, the combined output is constructed solely from the replacements provided by the invokes [docs/developing/batching-internals.md:109-112]().

- `gather_skip(running, group, replacement)`: For a single invoke, the replacement becomes the output. With multiple invokes, it accumulates `(group, replacement)` pairs into a `SkipParts` object [docs/developing/batching-internals.md:113-116]().
- `assemble_skip(running)`: After all workers have been served, this method concatenates the collected replacements in row order using the `concat` utility function [src/nnsight/intervention/batching.py:53-69]() into the full-batch output. It requires every row to be covered by a skip, meaning a batched skip must apply to all invokes or none [docs/developing/batching-internals.md:117-128]().

Sources: [src/nnsight/intervention/batching.py:39-70](), [docs/developing/batching-internals.md:109-131]()

## Specialized Batchers

Different runtime backends require specialized batch layout handling.

### `DiffusionBatcher`
Diffusion models handle expanded tensor shapes where prompts are repeated across image generation counts and doubled under classifier-free guidance (CFG) [src/nnsight/modeling/diffusion.py:92-102](). `DiffusionBatcher` overrides `_narrow_tensor` and `_widen_tensor` to index into image row ranges and unconditional/conditional CFG segments correctly [src/nnsight/modeling/diffusion.py:104-151]().

### `VLLMBatcher`
vLLM manages continuous batching over flat token slabs (`[total_tokens, hidden]`) [src/nnsight/modeling/vllm/batching.py:1-8]().
- `VLLMBatcher` treats the batch group as a dynamic token span updated per generation step by the model runner [src/nnsight/modeling/vllm/batching.py:9-15]().
- Supports `CLONE_READS` configuration to return private tensor copies, preventing vLLM's in-place fused kernels from overwriting captured activation references [src/nnsight/modeling/vllm/batching.py:39-98]().
- The `batching` property is always `True` for `VLLMBatcher` because a request's tokens always sit alongside other requests' tokens in the vLLM engine, so narrowing is always necessary [src/nnsight/modeling/vllm/batching.py:100-111]().
- `_token_dim` identifies the token axis (dim 0 for vLLM's own models, dim 1 for models served via vLLM's Transformers backend) to correctly apply narrowing [src/nnsight/modeling/vllm/batching.py:113-129]().

**Diagram: VLLM Token Span Narrowing**
```mermaid
graph TB
    subgraph "vLLM Engine Step"
        Slab["Flat Token Slab<br/>[total_tokens, hidden]"]
    end

    subgraph "VLLMBatcher"
        TokenDim["_token_dim()<br/>Check dim 0 or dim 1"]
        NarrowTensor["_narrow_tensor()<br/>Slice token span [start, size]"]
        CloneCheck["clone_reads_enabled()<br/>Optional tensor.clone()"]
    end

    subgraph "Worker Mediator"
        Intervention["Intervention Block"]
    end

    Slab --> TokenDim
    TokenDim --> NarrowTensor
    NarrowTensor --> CloneCheck
    CloneCheck --> Intervention
```
Sources: [src/nnsight/modeling/diffusion.py:92-151](), [src/nnsight/modeling/vllm/batching.py:1-141]()

## Iterator Integration and Occurrence Tagging

During multi-token generation loops (`tracer.iter[...]`), activations are accessed across multiple decoding steps [src/nnsight/intervention/tracer.py:140-154]().
- The `Iterations` object, returned by `tracer.iter`, manages the selection of occurrence ranges for interventions [src/nnsight/intervention/tracer.py:155]().
- The batcher and interleaver synchronize occurrence counts to guarantee that `narrow()` and `widen()` operate on the correct token span for each execution step.

Sources: [src/nnsight/intervention/tracer.py:140-155]()

## Summary Table

| Class | Module | Key Responsibility |
|---|---|---|
| `Batcher` | `src/nnsight/intervention/batching.py` | Base input accumulation and `narrow`/`widen` slicing for dim-0 stacked batches. |
| `DiffusionBatcher` | `src/nnsight/modeling/diffusion.py` | Tensor slicing and widening for classifier-free guidance and multi-image expansion. |
| `VLLMBatcher` | `src/nnsight/modeling/vllm/batching.py` | Token-span slicing over vLLM flat token slabs with optional clone reads. |

Sources: [src/nnsight/intervention/batching.py:72-143](), [src/nnsight/modeling/diffusion.py:92-151](), [src/nnsight/modeling/vllm/batching.py:59-141]()

---

# Page: Exception Handling and Debugging

# Exception Handling and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/batching-and-invokers.md](docs/concepts/batching-and-invokers.md)
- [docs/errors/out-of-order-error.md](docs/errors/out-of-order-error.md)
- [docs/errors/symptom-index.md](docs/errors/symptom-index.md)
- [src/nnsight/_c/__init__.py](src/nnsight/_c/__init__.py)
- [src/nnsight/_c/backtrace.py](src/nnsight/_c/backtrace.py)
- [src/nnsight/intervention/backends/display.py](src/nnsight/intervention/backends/display.py)
- [src/nnsight/intervention/backends/local.py](src/nnsight/intervention/backends/local.py)
- [src/nnsight/intervention/barrier.py](src/nnsight/intervention/barrier.py)
- [src/nnsight/intervention/errors.py](src/nnsight/intervention/errors.py)

</details>



## Purpose and Scope

This document details NNsight's exception handling, error taxonomy, traceback reconstruction, and low-level runtime safety mechanisms. Because NNsight uses a deferred execution model where user code inside a `with` block is captured via AST parsing, compiled, and executed asynchronously (either interleaved in greenlets or dispatched to remote servers), standard Python and C++ tracebacks often fail or crash. This page covers how NNsight handles execution errors, maps synthetic stack frames back to original source code, manages deferred error envelopes across process boundaries, and prevents segmentation faults via the C backtrace guard for greenlets.

Sources: `[docs/errors/symptom-index.md:1-115]()`, `[src/nnsight/intervention/errors.py:1-62]()`, `[docs/errors/out-of-order-error.md:1-131]()`

---

## Error Taxonomy and Execution Errors

NNsight classifies runtime intervention errors into precise categories based on execution state, timing, and sequence. The primary execution errors involve ordering mismatches and unfulfilled provider expectations during interleaving.

### OutOfOrderError and Missed Providers

When intervention code requests an activation or module output out of forward-pass order, or when a module fails to execute during a run, NNsight raises variations of provider errors.

*   **`OutOfOrderError` (Eager Detection)**: Raised immediately if the `Mediator` encounters a request for a location whose module has already fired and whose value has been consumed in a prior step [docs/errors/out-of-order-error.md:23-30](). This catches patterns like requesting layer 1 after layer 5 within the same block [docs/errors/out-of-order-error.md:41-43]().
*   **Replaced Module Forwards**: `OutOfOrderError` also fires if a module's `forward` method has been replaced or overridden by an external library, removing NNsight's controller hook and causing the location to be marked as never fired or out of order `[docs/errors/out-of-order-error.md:98-125]()`.
*   **Late Detection**: Raised when a forward pass finishes while a greenlet worker is still parked, waiting for an activation that was never produced. This is a variant of `OutOfOrderError` where the provider was simply never reached.

Sources: `[docs/errors/out-of-order-error.md:1-131]()`

### Block Capture Errors

Errors related to how NNsight captures the `with` block body are raised before any model execution begins. These include:

*   **`WithBlockNotFoundError`**: Occurs when NNsight cannot find the source code for the `with` block, or if the `with` statement is not directly at the line where the trace was entered. This can happen with code executed from `stdin`, manual `__enter__()` calls, or source code that doesn't align with `linecache`.
*   **`ValueError` for `try:` as first statement**: A traced `with` block cannot start with `try:` because CPython's exception handling for `try` statements prevents NNsight from intercepting the body correctly.
*   **`ValueError` for body on same line**: The body of a traced `with` block must start on its own line, as NNsight intercepts execution at the start of a line.
*   **`SyntaxError` for `return`**: A `return` statement inside a trace body is a `SyntaxError` because the body is compiled outside any function context.

Sources: `[src/nnsight/intervention/backends/local.py:1-110]()` (indirectly, as `LocalSimulationBackend` deserializes and runs the block, validating its structure)

---

## Traceback Reconstruction and Debug Mode

### Why Tracebacks Break

Intervention code does not execute in the physical frame where it is written. NNsight captures the `with` block body via the `Tracer` class, compiles it into a synthetic function object associated with a temporary filename, and runs it inside greenlet worker threads. Without intervention, standard tracebacks would point exclusively to these generated synthetic strings.

### Traceback Cleaning and `__intervention_tb__`

To restore readability, NNsight stashes an intervention-only traceback on exceptions via `__intervention_tb__` during `Mediator.switch`. The `capture_exception` function then uses this stashed traceback when present, ensuring the surfaced trace points at the user's line rather than NNsight's internal machinery `[src/nnsight/intervention/errors.py:33-38]()`. NNsight strips internal frames belonging to the `nnsight` package while preserving user frames, torch/transformers frames, and helper functions.

Title: "Traceback Translation and Cleaning Flow"
```mermaid
graph TD
    UserScript["User Script<br/>(e.g., script.py:23)"]
    TracerCapture["Tracer.capture()<br/>(src/nnsight/tracing/tracer.py)"]
    MediatorSwitch["Mediator.switch()<br/>(src/nnsight/intervention/interleaver.py)"]
    ExceptionRaised["Exception Raised<br/>(e.g., AttributeError)"]
    InterventionTB["__intervention_tb__<br/>(on exception object)"]
    CaptureException["capture_exception()<br/>(src/nnsight/intervention/errors.py)"]
    CleanedTraceback["Cleaned Traceback<br/>(User-centric)"]

    UserScript --> TracerCapture
    TracerCapture -- "Executes user code in greenlet" --> MediatorSwitch
    MediatorSwitch -- "If exception occurs" --> ExceptionRaised
    ExceptionRaised -- "Stashes user traceback" --> InterventionTB
    InterventionTB --> CaptureException
    CaptureException -- "Formats and filters" --> CleanedTraceback
```
Sources: `[src/nnsight/intervention/errors.py:33-41]()`

### Debug Mode Configuration

Setting `CONFIG.APP.DEBUG = True` disables internal frame filtering, exposing the full execution path through `interleaver.py`, `mediator.py`, and backend execution stubs. It also enables verbose logging in remote backends. Debug mode can be configured programmatically (`nnsight.CONFIG.APP.DEBUG = True`), via environment variables (`NNSIGHT_DEBUG=1`), or via command-line flags (`-v` / `--verbose`).

Sources: `[src/nnsight/intervention/backends/display.py:75-80]()` (indirectly, `StatusDisplay` uses `verbose` for logging behavior)

---

## Server Workers and Deferred Exception Envelope

When interventions execute across process boundaries (such as in `vLLM` workers or remote servers), exceptions cannot be re-raised directly across IPC channels. NNsight captures these exceptions on the server and serializes them into wire-safe dictionaries `[src/nnsight/intervention/errors.py:1-62]()`.

### Data Flow and Serialization

1.  **Capture**: The `Interleaver` records worker exceptions using `capture_exception()`, packaging the exception type name, message, formatted traceback, and control-flow flags into a `DeferredError` `TypedDict` `[src/nnsight/intervention/errors.py:26-47]()`.
2.  **Transmission**: The backend transmits the results and deferred errors back to the client process.
3.  **Surfacing**: The client invokes `raise_deferred()`, which inspects the `DeferredError` payload, ignores control-flow exceptions like `EarlyStopException`, and re-raises a descriptive `RuntimeError` containing the remote traceback `[src/nnsight/intervention/errors.py:14-16, 49-62]()`. The original class is not reconstructed across the process boundary, so callers match on the message string.

Title: "Deferred Error Handling Across Process Boundaries"
```mermaid
graph TD
    WorkerProcess["Worker Process (e.g., vLLM, Remote)"]
    ClientProcess["Client Process"]

    subgraph WorkerProcess
        InterventionCode["Intervention Code"]
        ExceptionOccurs["Exception Occurs"]
        CaptureException["capture_exception()<br/>(src/nnsight/intervention/errors.py)"]
        DeferredErrorDict["DeferredError (TypedDict)"]
        SerializeError["Serialize Error"]
    end

    subgraph ClientProcess
        ReceiveResult["Receive Result & Error"]
        RaiseDeferred["raise_deferred()<br/>(src/nnsight/intervention/errors.py)"]
        RuntimeErrorRaised["RuntimeError (with original details)"]
    end

    InterventionCode --> ExceptionOccurs
    ExceptionOccurs --> CaptureException
    CaptureException --> DeferredErrorDict
    DeferredErrorDict --> SerializeError
    SerializeError -- "IPC / Network" --> ReceiveResult
    ReceiveResult --> RaiseDeferred
    RaiseDeferred --> RuntimeErrorRaised
```
Sources: `[src/nnsight/intervention/errors.py:1-62]()`

---

## The C Backtrace Guard for Greenlets

### The Greenlet Stack Unwinding Problem

NNsight runs asynchronous intervention blocks in greenlets, which time-share a single OS thread stack by copying stack slices in and out of the heap on every context switch. When a PyTorch operation raises a `c10` error within a worker greenlet, PyTorch's `c10::Error` constructor eagerly calls glibc's `backtrace()` function to capture a C++ backtrace.

Because `backtrace()` walks the raw machine stack past greenlet switch trampolines (which lack DWARF unwind info) and into shared stack regions containing stale slices from other workers, libgcc computes an invalid frame address and triggers a hard segmentation fault (`SIGSEGV`), crashing the Python process entirely `[src/nnsight/_c/backtrace.py:4-20]()`.

### Neutralizing glibc `backtrace()`

To prevent process crashes, NNsight includes a C backtrace guard that patches glibc's `backtrace()` function in-process on Linux x86-64 systems, controlled via `CONFIG.APP.DISABLE_CPP_BACKTRACE`. This is exposed via `install_backtrace_guard` in `nnsight._c` `[src/nnsight/_c/__init__.py:12]()`.

Title: "Greenlet C Backtrace Guard Interception"
```mermaid
graph TD
    PyTorchOpFailure["PyTorch Operation Failure"]
    C10ErrorConstructor["c10::Error Constructor"]
    GlibcBacktraceCall["glibc backtrace() call"]
    BacktraceGuardPatch["NNsight C Backtrace Guard Patch"]
    ReturnZero["Returns 0 frames immediately"]
    CleanPythonException["Clean Python Exception Propagation"]

    PyTorchOpFailure --> C10ErrorConstructor
    C10ErrorConstructor --> GlibcBacktraceCall
    GlibcBacktraceCall -- "Intercepted by" --> BacktraceGuardPatch
    BacktraceGuardPatch --> ReturnZero
    ReturnZero --> CleanPythonException
```

**Implementation Details:**
*   **Platform Check**: The guard activates only on Linux x86-64 where glibc is loaded; non-Linux platforms and other architectures bypass the patch safely `[src/nnsight/_c/backtrace.py:58-61]()`.
*   **Memory Patching**: The `install()` function locates `libc.backtrace` via `ctypes.CDLL(None)`, computes memory page boundaries, and uses `mprotect()` to make the function page writable `[src/nnsight/_c/backtrace.py:63-76]()`.
*   **Instruction Overwrite**: It overwrites the function entry with an x86 return-zero stub (`_RET_ZERO = b"\x31\xc0\xc3"` which compiles to `xor eax, eax; ret`) using `ctypes.memmove()`, then restores page protections `[src/nnsight/_c/backtrace.py:40, 77-79]()`.

This causes `backtrace()` to immediately return `0` frames without walking the stack. PyTorch then builds the exception with an empty C++ backtrace, allowing it to propagate cleanly as a normal Python exception without segmentation faults `[src/nnsight/_c/backtrace.py:20-21]()`.

Sources: `[src/nnsight/_c/__init__.py:1-21]()`, `[src/nnsight/_c/backtrace.py:1-89]()`

---

# Page: Saving Values and the py_mount C Extension

# Saving Values and the py_mount C Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nnsight/_c/py_mount.c](src/nnsight/_c/py_mount.c)
- [src/nnsight/modeling/vllm/serve/server.py](src/nnsight/modeling/vllm/serve/server.py)
- [src/nnsight/tracing/globals.py](src/nnsight/tracing/globals.py)
- [tests/test_saving.py](tests/test_saving.py)
- [tests/test_tracing.py](tests/test_tracing.py)

</details>



This leaf page details the implementation and architecture of value persistence within NNsight. It covers how `nnsight.save()` and `value.save()` track and return objects from tracing contexts, the role of thread-local state, the configuration options governing value persistence, and the low-level `py_mount` C extension that injects `.save()` universally into all Python objects via CPython type dictionaries.

---

## 1. The Core Save Mechanism and Thread-Local State

When executing code within a tracing context, assignments made inside the block do not automatically escape to the caller's stack frame unless explicitly marked via `nnsight.save(value)` or its method equivalent `value.save()`.

The save infrastructure relies on per-thread tracking. As demonstrated in `tests/test_saving.py`, calling `nnsight.save()` or `.save()` registers the object's identity during an active trace context:
1. Calling `save()` outside an active trace raises a `ValueError` ([tests/test_saving.py:42-46](), [tests/test_saving.py:121-126]()).
2. Inside an active trace, `save()` returns its input object **unchanged** ([tests/test_saving.py:34-40](), [tests/test_saving.py:118-119]()), ensuring inline expressions like `h = nnsight.save(envoy.fc1.output)` correctly bind the underlying tensor while marking it for retention.
3. Unsaved values do not escape the trace boundary; attempting to access an unsaved intermediate variable outside the trace raises an `UnboundLocalError` or leaves it absent from the frame locals ([tests/test_saving.py:48-68]()).
4. Thread safety is maintained so that concurrent traces running across multiple threads keep separate saved sets without clobbering each other ([tests/test_saving.py:144-168]()).

Sources: [tests/test_saving.py:1-168](), [src/nnsight/tracing/globals.py:1-31]()

---

## 2. Diagram: Save Data Flow and Frame Push

This diagram bridges natural language descriptions of value persistence to the actual code entities and functions responsible for capturing, tracking, and returning objects across trace boundaries.

```mermaid
graph TD
    sub5["UserFrameSpace"]
    sub1["TracingExecutionSpace"]
    sub2["TracerCoreSpace"]
    sub3["CPythonFrameSpace"]

    UserCall["User Code: model.fc1.output.save()"] --> SaveFunc["save() in nnsight.intervention.save"]
    SaveFunc --> DepthCheck{"TraceActive?"}
    DepthCheck -- "No" --> RaiseErr["Raise ValueError Outside Trace"]
    DepthCheck -- "Yes" --> RecordID["Register Object Identity in Thread-Local Saved Set"]
    RecordID --> ReturnUnchanged["Return Value Unchanged"]
    
    sub5 --> UserCall
    sub1 --> SaveFunc
    sub2 --> DepthCheck
    sub2 --> RecordID
    sub2 --> ReturnUnchanged

    ModelExit["Trace Block Exit"] --> PushResult["push_result() in Tracer"]
    PushResult --> FilterSaved["Filter Scratch Namespace Locals by Saved Set"]
    FilterSaved --> WriteFrame["Write Filtered Variables Back to Caller Frame"]
    
    sub3 --> ModelExit
    sub3 --> PushResult
    sub3 --> WriteFrame
```
Sources: [tests/test_saving.py:26-68]()

---

## 3. The `py_mount` C Extension Architecture

To support the method call syntax `value.save()` on arbitrary Python objects without subclassing every built-in type or custom class, NNsight implements an optional low-level C extension named `py_mount` ([src/nnsight/_c/py_mount.c]()).

Standard Python prevents direct modification of the dictionary mapping of foundational types like `PyBaseObject_Type`. The C extension bypasses this restriction by operating directly on CPython's internal type structures.

### Key Implementation Details in `py_mount.c`

1.  **Mounted Function Registry**: The extension maintains a dynamic C array of `MountedFunction` structs tracking active function pointers and their string names ([src/nnsight/_c/py_mount.c:6-14]()).
2.  **Type Dictionary Access**: The helper function `get_dict(PyTypeObject* type)` retrieves the type dictionary safely across Python versions, utilizing `PyType_GetDict(type)` for Python 3.12+ and `type->tp_dict` for older versions ([src/nnsight/_c/py_mount.c:16-23]()).
3.  **Method Injection (`mount_function`)**:
    *   Parses arguments using `PyArg_ParseTuple` to extract a callable `func` and a string `mount_point` (e.g., `"save"`) ([src/nnsight/_c/py_mount.c:26-32]()).
    *   Validates that `func` is callable via `PyCallable_Check` ([src/nnsight/_c/py_mount.c:34-37]()).
    *   Wraps the function using `PyInstanceMethod_New(func)` ([src/nnsight/_c/py_mount.c:58]()).
    *   Inserts the method directly into `PyBaseObject_Type`'s dictionary using `PyDict_SetItemString` ([src/nnsight/_c/py_mount.c:60-61]()).
    *   Invokes `PyType_Modified(&PyBaseObject_Type)` to invalidate CPython's method lookup cache across the interpreter ([src/nnsight/_c/py_mount.c:63]()).
4.  **Unmounting (`unmount_function`)**: Removes the entry from `PyBaseObject_Type` and frees the stored references ([src/nnsight/_c/py_mount.c:70-99]()).

Sources: [src/nnsight/_c/py_mount.c:1-128]()

---

## 4. Diagram: C Extension Mounting Process

This diagram illustrates how the `py_mount` C extension interacts with the CPython runtime to inject the `.save()` method into the base object type structure.

```mermaid
graph TD
    sub1["PythonInitializationSpace"]
    sub2["CExtensionSpace py_mount.c"]
    sub3["CPythonRuntimeSpace"]

    InitScript["Import nnsight package"] --> CheckConfig{"PYMOUNT Enabled?"}
    CheckConfig -- "Yes" --> ImportC["from ._c import mount"]
    ImportC --> CallMount["mount(save_function, 'save')"]
    
    sub1 --> InitScript
    sub1 --> CheckConfig
    sub1 --> ImportC
    sub1 --> CallMount

    CallMount --> ParseArgs["mount_function() parses PyObject* func and const char* mount_point"]
    ParseArgs --> WrapMethod["PyInstanceMethod_New(func)"]
    WrapMethod --> GetDict["get_dict(&PyBaseObject_Type)"]
    GetDict --> SetItem["PyDict_SetItemString(dict, 'save', method)"]
    SetItem --> InvalidateCache["PyType_Modified(&PyBaseObject_Type)"]
    
    sub2 --> ParseArgs
    sub2 --> WrapMethod
    sub2 --> GetDict
    sub2 --> SetItem
    sub2 --> InvalidateCache

    InvalidateCache --> UniversalAccess["Every Python object now exposes .save() method"]
    sub3 --> UniversalAccess
```
Sources: [src/nnsight/_c/py_mount.c:26-67]()

---

## 5. Configuration, Graceful Fallbacks, and Initialization Order

The activation of the `py_mount` extension is controlled by configuration schemas and runtime guards:
-   **Graceful Fallback**: If the C extension fails to compile during installation or throws an exception during import, the block catches the error and silently continues. In this fallback state, `value.save()` method calls on non-tensor objects will raise an `AttributeError`, but users can seamlessly use the functional form `nnsight.save(value)` instead (as tested by `save_mounted` conditional fixtures in [tests/test_saving.py:109-142]()).
-   **Process-Wide Memoization**: Tracing operations leverage process-wide structures such as `SOURCES` and `BLOCKS` defined in [src/nnsight/tracing/globals.py:22-31]() to cache source files and compiled AST blocks across trace executions. The `block_scope` context manager ([src/nnsight/tracing/globals.py:40-63]()) is used in server contexts (like `nnsight-serve` [src/nnsight/modeling/vllm/serve/server.py:64-65]()) to ensure that dynamically received blocks do not pollute these global caches, preventing issues with source re-validation and ensuring correct parsing for subsequent requests.

Sources: [src/nnsight/_c/py_mount.c:1-129](), [tests/test_saving.py:109-142](), [src/nnsight/tracing/globals.py:1-31](), [src/nnsight/tracing/globals.py:40-63](), [src/nnsight/modeling/vllm/serve/server.py:64-65]()

---

# Page: Extending NNsight

# Extending NNsight

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/developing/batching-internals.md](docs/developing/batching-internals.md)
- [docs/developing/contributing.md](docs/developing/contributing.md)
- [docs/developing/extending-envoy.md](docs/developing/extending-envoy.md)
- [docs/developing/extending.md](docs/developing/extending.md)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/usage/index.md](docs/usage/index.md)

</details>



## Purpose and Scope

This page serves as a high-level guide for developers extending `NNsight` with custom model wrappers, hookable values, batch layouts, and execution backends. `NNsight` provides a layered extension architecture where core behaviors are implemented as clean protocols and default methods on base classes like `Envoy` [src/nnsight/intervention/envoy.py:1-50]() and `Backend` [src/nnsight/tracing/backend.py:1-28]().

As a PARENT page, this document provides an architectural overview of extension points. For deep technical details, implementations, and comprehensive walkthroughs, refer to the child pages:
- [Custom Envoys and eproperty](#11.1)
- [Adding New Backends and Runtimes](#11.2)

Sources: [docs/developing/index.md:60-62](), [src/nnsight/intervention/envoy.py:1-50]()

---

## Overview of Extension Architecture

Extending NNsight typically involves subclassing `NNsight` or `Envoy` [src/nnsight/modeling/base.py:1-10]() [src/nnsight/intervention/envoy.py:13-20](), overriding underscore-prefixed extension hooks, or implementing custom descriptors for activation capture. The `NNsight` class itself is a thin subclass of `Envoy`, which forms the node type for the model tree [docs/developing/extending.md:11-14]().

Diagram: Architectural mapping of extension points to code entities
```mermaid
graph TD
    UserRequest["User Request"] --> NNsightModelSubclass["NNsight Model Subclass (e.g., VLLM)"]
    NNsightModelSubclass --> EnvoyProxyTree["Envoy Proxy Tree (Envoy)"]
    EnvoyProxyTree --> BatcherSubclass["Batcher Subclass (e.g., DiffusionBatcher)"]
    EnvoyProxyTree --> epropertyDescriptors["eproperty Descriptors (e.g., VLLM.logits)"]
    NNsightModelSubclass --> BackendExecution["Backend Execution (Backend protocol)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Architectural mapping of extension points to core code entities.*

Sources: [docs/developing/extending.md:11-14](), [docs/developing/extending.md:155-169](), [docs/developing/extending-envoy.md:107-122]()

---

## 11.1 Custom Envoys and eproperty

For details, see [Custom Envoys and eproperty](#11.1).

Customizing how values are exposed, preprocessed, or transformed on a model or module is achieved using the `eproperty` descriptor protocol [src/nnsight/intervention/eproperty.py:1-45]() and custom `Envoy` subclasses [src/nnsight/intervention/envoy.py:15-30](). An `eproperty` is the read/write descriptor over a single location, handling both the read-side preprocess and optional write-side postprocess/transform [docs/developing/extending-envoy.md:10-16]().

Diagram: Bridging natural language concepts of value interception to code entities
```mermaid
graph TD
    CustomValueRead["Read Custom Value (e.g., model.heads)"] --> EpropertyGet["eproperty.__get__ (preprocess)"]
    ValuePreprocessing["Value Preprocessing (e.g., reshape)"] --> EpropertyPreprocess["@eproperty (stub function)"]
    ActivationTransform["Activation Transformation (e.g., write-back)"] --> EpropertyTransform["@name.transform"]
    EpropertyGet --> MediatorValue["Mediator.value(location)"]
    EpropertyPreprocess --> MediatorValue
    EpropertyTransform --> MediatorSwap["Mediator.swap(location, value)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Bridging natural language concepts of value interception to `eproperty` code entities.*

An `eproperty` manages the read and write pipelines for locations in the interleaver [docs/developing/extending-envoy.md:20-27](). By overriding preprocess, postprocess, or transform hooks, developers can reshape tensors (e.g., exposing individual attention heads) while ensuring write-backs map correctly back to the model's underlying layout [docs/developing/extending-envoy.md:66-106](). Furthermore, per-module-type `Envoy` subclasses can be specified via the `envoys=` keyword argument during model initialization [docs/developing/extending-envoy.md:1-106]().

Sources: [docs/developing/extending-envoy.md:1-106](), [src/nnsight/intervention/eproperty.py:1-60](), [src/nnsight/intervention/envoy.py:15-30]()

---

## 11.2 Adding New Backends and Runtimes

For details, see [Adding New Backends and Runtimes](#11.2).

Integrating new inference engines or remote execution targets requires implementing the `Backend` protocol [src/nnsight/tracing/backend.py:1-28]() and extending model wrappers using mixins like `Loadable` [src/nnsight/modeling/mixins/loadable.py:1-30]() or specialized batchers (`Batcher` [src/nnsight/intervention/batching.py:25-40]`). This involves defining how inputs are prepared, how batching occurs, and how values are serialized for remote execution [docs/developing/index.md:53-55]().

Diagram: Bridging runtime concepts to backend and batcher classes
```mermaid
graph TD
    ExecutionEngine["New Inference Engine (e.g., custom C++ runtime)"] --> BackendProtocol["Backend Protocol (src/nnsight/tracing/backend.py)"]
    BackendProtocol --> NNsightSubclass["NNsight Subclass (e.g., VLLM)"]
    NNsightSubclass --> LoadableMixin["Loadable Mixin (src/nnsight/modeling/mixins/loadable.py)"]
    NNsightSubclass --> RemotableMixin["Remotable Mixin (src/nnsight/modeling/mixins/remotable.py)"]
    BatchCombination["Custom Batching Logic"] --> BatcherSubclass["Batcher Subclass (src/nnsight/intervention/batching.py)"]
    BatcherSubclass --> NNsightSubclass
    SerializationHook["Custom Serialization"] --> CustomCloudPickler["CustomCloudPickler"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Bridging runtime concepts to backend and batcher classes.*

To support batched invokes under custom tensor layouts (such as diffusion model guidance or tensor-parallel sharding), developers override `_batch_size` and `_batch` on their `NNsight` subclass [docs/developing/extending.md:47-51]() and supply a custom `Batcher` implementation by setting `_batcher_class` [docs/developing/extending.md:155-169](). The `Backend` protocol defines the interface for execution, while serialization hooks ensure that intervention code and data can be transmitted to remote environments [docs/developing/index.md:68]().

Sources: [docs/developing/index.md:53-55](), [docs/developing/index.md:68](), [docs/developing/extending.md:47-51](), [docs/developing/extending.md:155-169](), [src/nnsight/intervention/batching.py:23-50](), [src/nnsight/modeling/mixins/loadable.py:1-30]()

---

# Page: Custom Envoys and eproperty

# Custom Envoys and eproperty

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/concepts/envoy.md](docs/concepts/envoy.md)
- [docs/developing/batching-internals.md](docs/developing/batching-internals.md)
- [docs/developing/contributing.md](docs/developing/contributing.md)
- [docs/developing/extending-envoy.md](docs/developing/extending-envoy.md)
- [docs/usage/rename-modules.md](docs/usage/rename-modules.md)
- [src/nnsight/intervention/aliasing.py](src/nnsight/intervention/aliasing.py)
- [src/nnsight/intervention/eproperty.py](src/nnsight/intervention/eproperty.py)
- [src/nnsight/intervention/util.py](src/nnsight/intervention/util.py)
- [src/nnsight/modeling/peft.py](src/nnsight/modeling/peft.py)
- [tests/test_envoy.py](tests/test_envoy.py)

</details>



## Purpose and Scope

This page explains how `eproperty` exposes values served during interleaved execution, how its preprocess, postprocess, and transform callbacks shape reads and writes, and how `IEnvoy` defines the host interface. It also describes the role of per-module Envoy subclasses selected through `envoys=`; the available source excerpt does not include the implementation of that constructor option, so this section stays at the API and design level. [src/nnsight/intervention/eproperty.py:1-7]()[src/nnsight/intervention/eproperty.py:120-145]()[docs/developing/extending-envoy.md:81-86]()

Sources: [src/nnsight/intervention/eproperty.py:1-7](), [src/nnsight/intervention/eproperty.py:120-145](), [docs/developing/extending-envoy.md:81-86]()

---

## The IEnvoy Protocol

`IEnvoy` is a runtime-checkable protocol for objects that host `eproperty` descriptors. A host supplies an `interleaver` and may supply a `path`; the descriptor uses those attributes to identify where the value is served. [src/nnsight/intervention/eproperty.py:120-145]()

| Attribute | Role |
| :--- | :--- |
| `interleaver` | The `Interleaver` that manages execution flow and serves values from the model side. [src/nnsight/intervention/eproperty.py:127-130]() |
| `path` | Optional location prefix. With a path, the descriptor identifies a location as `{path}.{key}`; without one, it uses the key by itself. [src/nnsight/intervention/eproperty.py:130-140]() |

A host without a meaningful path need not define `path`: the descriptor treats a missing, `None`, or empty path as no prefix. This supports eproperties hosted on objects such as tracers, whose `result` location is just `result`. [src/nnsight/intervention/eproperty.py:130-140]()

The protocol describes the minimum interface for hosting a descriptor; it does not require the host to be an `Envoy`. The extension documentation identifies Envoys, source-level envoys, and tracers as eproperty hosts. [src/nnsight/intervention/eproperty.py:120-145]()[docs/developing/extending-envoy.md:31-35]()

Sources: [src/nnsight/intervention/eproperty.py:120-145](), [docs/developing/extending-envoy.md:31-35]()

---

## The eproperty Descriptor

`eproperty` is a `property` subclass that turns attribute access into a handoff point for a value served during interleaved execution. The descriptor derives a location from its host and key. Reading requests a value at that location; writing submits a replacement. [src/nnsight/intervention/eproperty.py:1-7]()[src/nnsight/intervention/eproperty.py:147-150]()

The decorated function is the read-side **preprocess**: it receives the raw value served at the location and returns the value exposed to the user. An identity preprocess leaves the served value unchanged. [src/nnsight/intervention/eproperty.py:9-12]()

Two optional callbacks customize write behavior:

- **Postprocess** runs on a user-written value before it is swapped into the location. It is useful when the user-facing value needs to be repacked into the model’s expected representation. [src/nnsight/intervention/eproperty.py:13-14]()
- **Transform** maps an edited user-facing view back to the location’s representation. It receives the edited view and the raw value originally served. [src/nnsight/intervention/eproperty.py:15-24]()

### Callbacks and Data Flow

A read first obtains the raw value from the interleaver and then preprocesses it. A write may be postprocessed before it is swapped. When a preprocess returns a view whose edits do not affect the original value, transform provides the conversion back to the location’s representation. [src/nnsight/intervention/eproperty.py:9-24]()[docs/developing/extending-envoy.md:20-29]()[docs/developing/extending-envoy.md:85-104]()

**Diagram: eproperty value flow from user access to the served location**

```mermaid
flowchart LR
    User["User reads or writes an eproperty"]
    Get["eproperty read"]
    Pre["Preprocess: decorated function"]
    Value["Mediator value request"]
    Provide["eproperty provide"]
    Handle["Interleaver handle"]
    Write["eproperty write"]
    Post["Optional postprocess"]
    Swap["Mediator swap"]
    Transform["Optional transform for edited view"]
    User --> Get
    Get --> Value
    Value --> Handle
    Provide --> Handle
    Handle --> Pre
    Pre --> User
    User --> Write
    Write --> Post
    Post --> Swap
    Transform --> Swap
```

Sources: [src/nnsight/intervention/eproperty.py:1-24](), [docs/developing/extending-envoy.md:20-35]()

A transform is particularly useful when preprocessing returns a reshaped or copied representation whose edits are not reflected in the raw value. It must return a value suitable for the original location, and it runs even if the view was not edited; therefore, it should preserve an unedited value. [src/nnsight/intervention/eproperty.py:15-24]()[docs/developing/extending-envoy.md:90-104]()

For `key="input"`, the served raw value is the complete `(args, kwargs)` pair, not just the first argument. A custom input view must unpack that pair during preprocessing and reconstruct it when writing back. For `key="output"`, the location may serve a structured output such as a tuple; a transform must preserve or rebuild the full location value. [src/nnsight/intervention/eproperty.py:40-55]()

`WriteBack` records a pending transformed view together with the transform function, the eproperty, the location, and the occurrence at which it was read. Its `key` combines the eproperty, location, and occurrence, allowing a repeated read to match the same held view. [src/nnsight/intervention/eproperty.py:87-117]()

The descriptor documentation describes the write-back as deferred: `Mediator.flush` issues the swap when the worker moves on or reaches the end of its block. Until then, another read of the same value returns the held view. [src/nnsight/intervention/eproperty.py:87-105]()

### Failure Mode: `AttributeError` in Preprocess

An `eproperty` is a Python property. If its getter’s preprocess raises `AttributeError`, attribute lookup can fall through to `__getattr__`, making the error appear to be a missing eproperty rather than the original failure. [src/nnsight/intervention/eproperty.py:72-76]()

Sources: [src/nnsight/intervention/eproperty.py:72-76]()

---

## Per-Module Envoy Assignment

`envoys=` is the extension point for choosing Envoy subclasses for particular module types. This lets an extension associate specialized Envoy behavior with selected modules while retaining the Envoy tree as the module-facing proxy. The Envoy tree mirrors the wrapped module tree, and its paths identify the corresponding modules. [docs/developing/extending-envoy.md:81-86]()[tests/test_envoy.py:63-95]()

The available source excerpt does not show the `envoys=` implementation or define its matching precedence and supported key forms. Do not assume details such as whether matching is by exact type, subclass, path, or ordering without consulting the relevant `Envoy` constructor and child-wrapping implementation. [docs/developing/extending-envoy.md:81-86]()

**Diagram: `envoys=` extension point and Envoy tree**

```mermaid
flowchart LR
    Config["Model construction with envoys="]
    Root["Envoy wrapping root module"]
    Tree["Mirrored Envoy module tree"]
    Select["Select specialized Envoy for a child module"]
    Custom["Custom Envoy subclass"]
    Base["Default Envoy"]
    Config --> Root
    Root --> Tree
    Tree --> Select
    Select --> Custom
    Select --> Base
```

Sources: [docs/developing/extending-envoy.md:81-86](), [tests/test_envoy.py:63-95]()

The Envoy tree exposes module children through attributes and paths. For example, tests verify that child access returns Envoys, that a `ModuleList` child is addressed by its index, and that the resulting paths correspond to the wrapped modules. These tree properties provide the context in which custom per-module Envoy classes operate. [tests/test_envoy.py:63-95]()

Sources: [tests/test_envoy.py:63-95]()

---

## Implementation Example: Custom Views and Envoys

A custom Envoy can define an eproperty that presents a transformed view of a served output. The preprocess determines what the user reads; the transform converts the edited view back to the output’s original layout. The eproperty module documents this pattern for attention-head views. [src/nnsight/intervention/eproperty.py:26-38]()

Use the same design when building a specialized Envoy for a module type: put module-specific value access on that subclass, and use `envoys=` to associate the subclass with applicable modules. The available source excerpt does not include the concrete constructor syntax or matching rules for that association. [docs/developing/extending-envoy.md:81-86]()

Sources: [src/nnsight/intervention/eproperty.py:26-38](), [docs/developing/extending-envoy.md:81-86]()

---

# Page: Adding New Backends and Runtimes

# Adding New Backends and Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/adding-a-new-runtime.md](docs/developing/adding-a-new-runtime.md)
- [docs/developing/architecture-overview.md](docs/developing/architecture-overview.md)
- [docs/developing/backends.md](docs/developing/backends.md)
- [docs/developing/serialization.md](docs/developing/serialization.md)
- [docs/developing/testing.md](docs/developing/testing.md)
- [src/nnsight/intervention/backends/__init__.py](src/nnsight/intervention/backends/__init__.py)
- [src/nnsight/modeling/huggingface.py](src/nnsight/modeling/huggingface.py)
- [src/nnsight/modeling/mixins/remotable.py](src/nnsight/modeling/mixins/remotable.py)

</details>



This page provides a technical guide for integrating new execution backends (what happens to a captured trace on `__exit__`) and new runtimes or inference engines (how models are loaded, batched, and executed) into the NNsight ecosystem. NNsight separates tracing and intervention logic from underlying hardware execution and model architectures.

## The Backend Protocol

A backend decides what happens to a captured trace once the `with` block exits. The base `Backend` class is a simple callable taking a `Tracer` instance [src/nnsight/tracing/backend.py:25-28](). When your backend runs, the trace block is already captured and compiled (during `Tracer.capture`) [docs/developing/backends.md:25-28]().

### Backend Contract and Lifecycle
The `Backend` protocol defines a single main method, `__call__(tracer)` [src/nnsight/tracing/backend.py:26-28](). Within `tracer.info`, access is available to:
- `tracer.info.code` — The compiled block body (`CodeType`) [docs/developing/backends.md:25-28]().
- `tracer.info.frame` — The caller's live frame (globals, locals, filename, and line numbers) [docs/developing/backends.md:25-28]().
- `tracer.node` — The block's AST node (or `None` after deserialization) [docs/developing/backends.md:25-28]().

Trace-scope depth and traceback cleanup are managed automatically by `Tracer.__exit__` (`src/nnsight/tracing/tracer.py`) around the backend call [docs/developing/backends.md:34-37]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["with model.trace()"]
        NL2["tracer.__exit__()"]
    end
    subgraph "CodeEntitySpace"
        T["Tracer"]
        B["Backend"]
        RB["RemoteBackend"]
        LB["LocalSimulationBackend"]
    end
    NL1 --> T
    T --> NL2
    NL2 --> B
    B --> LB
    B --> RB
```
Sources: [src/nnsight/tracing/tracer.py](), [src/nnsight/tracing/backend.py:25-28](), [src/nnsight/intervention/backends/remote.py](), [src/nnsight/intervention/backends/local.py](), [docs/developing/backends.md:22-38]()

### Subclassing Backend
To execute custom logic (such as logging or transforming blocks before execution), subclass `Backend` and delegate or replace `tracer.execute(code)` [docs/developing/backends.md:25-38](). For remote backends (like `RemoteBackend`), serialization is performed instead of local execution [docs/developing/backends.md:82-106](). For asynchronous backends, the backend object acts as a dual-call object returning an awaitable/async-iterable from `__call__` [docs/developing/backends.md:114-132]().

Sources: [src/nnsight/tracing/backend.py:25-28](), [src/nnsight/intervention/backends/remote.py](), [docs/developing/backends.md:22-140]()

---

## Integrating a New Runtime (Model Architecture)

A "runtime" represents a model type with specialized loading, batching, or execution mechanisms. All runtimes inherit from a layered mixin chain built on top of `Envoy` [docs/developing/adding-a-new-runtime.md:10-14]().

### The Class Chain and Mixin Architecture
The class hierarchy establishes core capabilities incrementally:
- `Envoy` (`src/nnsight/intervention/envoy.py`) — Base tree structure, controllers, and interleaver hooks [docs/developing/adding-a-new-runtime.md:23]().
- `Loadable` (`src/nnsight/modeling/mixins/loadable.py`) — Instantiation from specifications via `_load` [docs/developing/adding-a-new-runtime.md:24]().
- `Meta` (`src/nnsight/modeling/mixins/meta.py`) — Meta-device tree construction and lazy weight dispatching [docs/developing/adding-a-new-runtime.md:25]().
- `Remotable` (`src/nnsight/modeling/mixins/remotable.py`) — Remote execution keys and environment support [docs/developing/adding-a-new-runtime.md:26]().
- `HuggingFaceModel` (`src/nnsight/modeling/huggingface.py`) — Hub loading patterns [docs/developing/adding-a-new-runtime.md:27]().
- Concrete implementations like `TransformersModel` (`src/nnsight/modeling/transformers.py`) or `VLLM` (`src/nnsight/modeling/vllm/vllm.py`) [docs/developing/adding-a-new-runtime.md:28-32]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        N1["ModelInstantiation"]
        N2["ModelForwardCall"]
    end
    subgraph "CodeEntitySpace"
        E["Envoy"]
        L["Loadable"]
        M["Meta"]
        R["Remotable"]
        HF["HuggingFaceModel"]
        TF["TransformersModel"]
    end
    N1 --> E
    E --> L
    L --> M
    M --> R
    R --> HF
    HF --> TF
    N2 --> TF
```
Sources: [src/nnsight/intervention/envoy.py](), [src/nnsight/modeling/mixins/loadable.py](), [src/nnsight/modeling/mixins/meta.py](), [src/nnsight/modeling/mixins/remotable.py](), [src/nnsight/modeling/huggingface.py](), [src/nnsight/modeling/transformers.py](), [docs/developing/adding-a-new-runtime.md:23-32]()

### Key Extension Points
To integrate a new runtime, override the appropriate underscore-prefixed extension points:
1. **Loading**: Implement `_load_meta` and `_load` to control how modules are constructed under meta-devices versus real device loading [docs/developing/adding-a-new-runtime.md:54-67]().
2. **Input and Batching**: Override `_batch_size(*inputs, **kwargs)` and `_batch(invokes, fn)` to merge multiple concurrent invokes [docs/developing/adding-a-new-runtime.md:72-84](). For custom tensor layouts, specify a custom `_batcher_class` subclassing `Batcher` [docs/developing/adding-a-new-runtime.md:86-91]().
3. **Execution**: Define `_call(...)` and `trace(...)` to route execution into your custom engine or forward pass [docs/developing/adding-a-new-runtime.md:97-105]().

Sources: [src/nnsight/modeling/mixins/loadable.py](), [src/nnsight/modeling/mixins/meta.py](), [src/nnsight/modeling/mixins/remotable.py](), [docs/developing/adding-a-new-runtime.md:54-67](), [docs/developing/adding-a-new-runtime.md:72-84](), [docs/developing/adding-a-new-runtime.md:86-91](), [docs/developing/adding-a-new-runtime.md:97-105]()

---

## Input Preparation and Batching Internals

When a user invokes multiple execution contexts within a trace session, the batching subsystem gathers them into unified batches. 

- `Batcher` (`src/nnsight/intervention/batching.py`) handles concatenation, padding, and splitting across batch groups [docs/developing/architecture-overview.md:69]().
- For specialized execution formats (e.g., vLLM token spans or tensor parallelism), subclasses implement `_narrow_tensor` and `_widen_tensor` and are assigned via `_batcher_class` on the model [docs/developing/adding-a-new-runtime.md:86-91]().

Sources: [src/nnsight/intervention/batching.py](), [docs/developing/architecture-overview.md:69](), [docs/developing/adding-a-new-runtime.md:86-91]()

---

## Serialization Hooks for Remote and Distributed Execution

To support cross-Python-version remote execution (such as submitting traces to NDIF or running local simulations), NNsight utilizes source-based serialization rather than bytecode pickling [docs/developing/serialization.md:13-16]().

### Core Serialization Mechanisms
- **`code_reduce` and `_referenced_names`** (`src/nnsight/intervention/serialization.py`): Captures code as text along with only the referenced globals and locals [docs/developing/serialization.md:44-50]().
- **`CustomCloudPickler`** (`src/nnsight/intervention/serialization.py`): Extends `cloudpickle.CloudPickler` to serialize dynamic functions and lambdas via source extraction (`_lambda_source`) [docs/developing/serialization.md:60-69]().
- **Persistent Objects**: Objects marked with `_persistent_id` are referenced by ID rather than fully serialized, facilitating zero-copy model references [docs/developing/serialization.md:68-70]().
- **`RequestModel`** (`src/nnsight/schema/request.py`): The JSON envelope containing the serialized payload, environment variables, and model keys [docs/developing/serialization.md:105-114]().

Sources: [src/nnsight/intervention/serialization.py](), [docs/developing/serialization.md:13-16](), [docs/developing/serialization.md:44-50](), [docs/developing/serialization.md:60-69](), [docs/developing/serialization.md:68-70](), [docs/developing/serialization.md:105-114]()

---

## Implementation Recipe

To integrate a custom backend or inference engine:

1. **Subclass `Backend`**: Implement `__call__(self, tracer)` to capture, modify, or route the compiled block code object (`tracer.info.code`) [docs/developing/backends.md:22-38]().
2. **Choose a Runtime Base Class**: Inherit from `HuggingFaceModel`, `Remotable`, or `Loadable` depending on your loading requirements [docs/developing/adding-a-new-runtime.md:39-49]().
3. **Implement Model Extension Points**: Define `_load`, `_batch_size`, `_batch`, and `_call` to interface cleanly with the model's forward methods [docs/developing/adding-a-new-runtime.md:54-67](), [docs/developing/adding-a-new-runtime.md:72-84](), [docs/developing/adding-a-new-runtime.md:97-105]().
4. **Configure Serialization**: If supporting remote execution or test simulation, ensure dynamic code constructs properly integrate with `code_reduce` and `CustomCloudPickler` [docs/developing/serialization.md:44-50](), [docs/developing/serialization.md:60-69]().

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `Backend` | Protocol defining captured trace execution handling | `src/nnsight/tracing/backend.py` |
| `RemoteBackend` | Remote transport serialization backend | `src/nnsight/intervention/backends/remote.py` |
| `LocalSimulationBackend` | Serialize-and-run validation backend | `src/nnsight/intervention/backends/local.py` |
| `Loadable` | Mixin for spec-based model instantiation | `src/nnsight/modeling/mixins/loadable.py` |
| `Meta` | Mixin for meta-device building and weight dispatch | `src/nnsight/modeling/mixins/meta.py` |
| `CustomCloudPickler` | Source-based function pickling | `src/nnsight/intervention/serialization.py` |

Sources: [src/nnsight/tracing/backend.py](), [src/nnsight/intervention/backends/remote.py](), [src/nnsight/intervention/backends/local.py](), [src/nnsight/modeling/mixins/loadable.py](), [src/nnsight/modeling/mixins/meta.py](), [src/nnsight/intervention/serialization.py](), [docs/developing/backends.md:22-38](), [docs/developing/adding-a-new-runtime.md:39-49](), [docs/developing/adding-a-new-runtime.md:54-67](), [docs/developing/adding-a-new-runtime.md:72-84](), [docs/developing/adding-a-new-runtime.md:97-105](), [docs/developing/serialization.md:44-50](), [docs/developing/serialization.md:60-69]()

---

# Page: Patterns and Recipes

# Patterns and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NNsight_Walkthrough.ipynb](NNsight_Walkthrough.ipynb)
- [docs/patterns/index.md](docs/patterns/index.md)
- [docs/patterns/remote-dataset-sweep.md](docs/patterns/remote-dataset-sweep.md)
- [docs/patterns/remote-training.md](docs/patterns/remote-training.md)

</details>





This page serves as a high-level parent guide for interpretability patterns implemented within NNsight. These recipes leverage core library mechanisms—such as deferred execution, proxy-based interception, and cross-invoke state sharing—to inspect, modify, and analyze neural network behaviors.

For comprehensive code examples, variations, and potential gotchas, refer to the following child pages:
- [Reading Patterns: Logit Lens, Probing, Attention](#12.1) — Logit lens, linear probing, attention pattern extraction, and per-head attention analysis.
- [Intervention Patterns: Patching, Steering, Ablation](#12.2) — Activation patching, ablation, steering vectors, SAE/auxiliary module integration, and multi-prompt comparison.
- [Gradient and Attribution Patterns](#12.3) — Gradient-based attribution and attribution patching workflows.

Sources: [docs/patterns/index.md:9-18](), [src/nnsight/intervention/tracer.py:1-50]()

---

## 12.1 Reading Patterns: Logit Lens, Probing, Attention

Reading patterns allow researchers to extract and interpret internal model states without disrupting forward execution. The **Logit Lens** applies final layer norms and unembedding heads (`lm_head`) to intermediate residual stream states to decode layer-wise prediction trajectories. **Linear Probing** trains classifiers on cached activations to evaluate feature decodability across model depths. **Attention Pattern Extraction** and **Per-Head Analysis** isolate query-key dot products and slice outputs by attention head indices using `.source` and tensor slicing.

For details, see [Reading Patterns: Logit Lens, Probing, Attention](#12.1).

**Natural Language to Code Entity Space: Reading Patterns**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Lens[""Logit Lens Layer-wise Decoding""]
        NL_Probe[""Linear Probe Feature Decodability""]
        NL_Head[""Per-Head Attention Extraction""]
    end

    subgraph "CodeEntitySpace"
        CE_LmHead[""model.lm_head""]
        CE_LnF[""model.transformer.ln_f""]
        CE_BlockOutput[""block.output""]
        CE_Source[""module.source""]
    end

    NL_Lens --> CE_BlockOutput
    CE_BlockOutput --> CE_LnF
    CE_LnF --> CE_LmHead
    NL_Probe --> CE_BlockOutput
    NL_Head --> CE_Source
```
Sources: [docs/patterns/logit-lens.md:17-25](), [src/nnsight/intervention/envoy.py:239-245]()

Sources: [docs/patterns/logit-lens.md:9-25](), [docs/patterns/probing.md:11-16]()

---

## 12.2 Intervention Patterns: Patching, Steering, Ablation

Intervention patterns actively modify a model's internal representations to establish causal relationships. **Activation Patching** swaps activations between clean and corrupted runs using cross-invoke synchronization via `tracer.barrier(n)`. **Steering** injects precomputed directional vectors into the residual stream (`+=`) to guide generation. **Ablation** removes functional contributions through zero, mean, or resampling strategies. Furthermore, **Sparse Autoencoders (SAEs)** and auxiliary modules can be mounted dynamically as submodules or called inline with hooks.

For details, see [Intervention Patterns: Patching, Steering, Ablation](#12.2).

**Natural Language to Code Entity Space: Intervention Patterns**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Patch[""Activation Patching Causal Mediation""]
        NL_Steer[""Vector Steering ActAdd""]
        NL_Ablate[""Zero and Mean Ablation""]
    end

    subgraph "CodeEntitySpace"
        CE_Barrier[""tracer.barrier(n)""]
        CE_Invoke[""tracer.invoke()""]
        CE_Output[""module.output""]
        CE_Add[""__iadd__ / += operator""]
    end

    NL_Patch --> CE_Invoke
    NL_Patch --> CE_Barrier
    NL_Steer --> CE_Output
    NL_Steer --> CE_Add
    NL_Ablate --> CE_Output
```
Sources: [docs/patterns/index.md:32-41](), [src/nnsight/intervention/tracing/tracer.py:551-560]()

Sources: [docs/patterns/index.md:32-35](), [src/nnsight/intervention/tracing/tracer.py:551-560]()

---

## 12.3 Gradient and Attribution Patterns

Gradient-based techniques rely on backward passes within intervention contexts to compute saliency and feature attribution. By wrapping metrics in `metric.backward()`, NNsight allows access to `.grad` properties on intermediate activations and model parameters during backpropagation. **Attribution Patching** linearizes activation patching effects by multiplying corrupt-run gradients with clean-versus-corrupt activation differences, providing a fast first-order approximation for causal circuits.

For details, see [Gradient and Attribution Patterns](#12.3).

Sources: [docs/patterns/index.md:41]()

---

## 12.4 Remote Patterns: Dataset Sweeps and Training

NNsight supports running complex interpretability workflows remotely on the NDIF platform. This enables scaling analyses to large datasets and models without local resource constraints. Key patterns include **Remote Dataset Sweeps**, where datasets are loaded directly on the server, and only aggregated results are returned, minimizing data transfer. Similarly, **Remote Training** allows for training small components like LoRA adapters or steering vectors entirely on the server, with the optimizer loop and parameter updates occurring remotely, and only the final trained weights being returned to the client. These patterns emphasize minimizing data transfer by performing computations and reductions server-side within a single remote session.

For details, see [Remote Patterns and Sessions](../remote/remote-session.md) and [Remote Backends and Job Lifecycle](../remote/remote-backend.md).

**Natural Language to Code Entity Space: Remote Patterns**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_RemoteSweep[""Remote Dataset Sweep""]
        NL_RemoteTrain[""Remote Parameter Training""]
    end

    subgraph "CodeEntitySpace"
        CE_SessionRemote[""model.session(remote=True)""]
        CE_LoadDataset[""datasets.load_dataset()""]
        CE_NNSightSave[""nnsight.save()""]
        CE_Optimizer[""torch.optim.AdamW()""]
        CE_LoRAClass[""LoRA(torch.nn.Module)""]
        CE_ModuleDevice[""module.device""]
        CE_DetachSave[""adapter.WA.detach().save()""]
    end

    NL_RemoteSweep --> CE_SessionRemote
    NL_RemoteSweep --> CE_LoadDataset
    NL_RemoteSweep --> CE_NNSightSave
    NL_RemoteTrain --> CE_SessionRemote
    NL_RemoteTrain --> CE_LoadDataset
    NL_RemoteTrain --> CE_Optimizer
    NL_RemoteTrain --> CE_LoRAClass
    NL_RemoteTrain --> CE_ModuleDevice
    NL_RemoteTrain --> CE_DetachSave
```
Sources: [docs/patterns/remote-dataset-sweep.md:9-11](), [docs/patterns/remote-dataset-sweep.md:40-41](), [docs/patterns/remote-dataset-sweep.md:81-82](), [docs/patterns/remote-training.md:9-13](), [docs/patterns/remote-training.md:59-60](), [docs/patterns/remote-training.md:90-91](), [src/nnsight/intervention/serialization.py](), [src/nnsight/modeling/mixins/remotable.py]()

---

# Page: Reading Patterns: Logit Lens, Probing, Attention

# Reading Patterns: Logit Lens, Probing, Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/patterns/attention-patterns.md](docs/patterns/attention-patterns.md)
- [docs/patterns/logit-lens.md](docs/patterns/logit-lens.md)
- [docs/patterns/per-head-attention.md](docs/patterns/per-head-attention.md)
- [docs/patterns/probing.md](docs/patterns/probing.md)

</details>





## Purpose and Scope
This page details core interpretability reading patterns implemented via `nnsight`: the **Logit Lens**, **Linear Probing**, **Attention Pattern Extraction**, and **Per-Head Attention Analysis**. These techniques allow researchers to inspect internal model representations, residual streams, classification boundaries, and attention mechanisms without modifying the underlying forward pass graph.

Sources: [docs/patterns/logit-lens.md](), [docs/patterns/probing.md](), [docs/patterns/attention-patterns.md](), [docs/patterns/per-head-attention.md]()

---

## 1. Logit Lens

The logit lens technique projects intermediate hidden states (the residual stream `h_L` at layer `L`) through the model's final layer normalization (`ln_f`) and unembedding head (`lm_head`) to inspect what token predictions are encoded at each layer [docs/patterns/logit-lens.md:13-17]().

### Mechanics and Implementation
In a standard transformer, the final prediction is computed as `lm_head(ln_f(h_final))`. The logit lens applies this exact transformation to intermediate layer outputs: `lm_head(ln_f(h_L))` [docs/patterns/logit-lens.md:13-17](). When executed inside a `model.trace()` context, modules can be called directly out of order to read off predictions without triggering full model re-execution [docs/patterns/logit-lens.md:19-24]().

```python
import nnsight
from nnsight.modeling.transformers import TransformersModel

model = TransformersModel("openai-community/gpt2", dispatch=True)
prompt = "The Eiffel Tower is in the city of"

with model.trace(prompt):
    layer_top_tokens = nnsight.save([])
    for block in model.transformer.h:
        hs = block.output  # residual stream tensor [batch, seq, hidden]
        logits = model.lm_head(model.transformer.ln_f(hs))
        top_tok = logits[:, -1, :].argmax(dim=-1)
        layer_top_tokens.append(top_tok)
```
Sources: [docs/patterns/logit-lens.md](), [src/nnsight/modeling/transformers.py]()

### Handling Model Quirks (e.g., Gemma-2 Softcapping)
Certain architectures post-process logits or apply activation constraints (such as `tanh` logit softcapping in Gemma-2) [docs/patterns/logit-lens.md:98-102](). Failing to apply the softcap curve results in massive entropy collapse and extreme prediction distortion [docs/patterns/logit-lens.md:98-102]().

```python
cap = getattr(model.config, "final_logit_softcapping", None)
logits = model.lm_head(model.model.norm(hs))
if cap is not None:
    logits = torch.tanh(logits / cap) * cap
```
Sources: [docs/patterns/logit-lens.md]()

#### Diagram: Logit Lens Data Flow and Component Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Input Prompt: The Eiffel Tower is in..."]
    end

    subgraph Code_Entity_Space
        B["TransformersModel(dispatch=True)"] --> C["model.transformer.h[L].output"]
        C --> D["model.transformer.ln_f(hs)"]
        D --> E["model.lm_head(...)"]
        E --> F["nnsight.save()"]
    end

    A --> B
```
Sources: [docs/patterns/logit-lens.md](), [src/nnsight/modeling/transformers.py]()

---

## 2. Linear Probing

Probing evaluates whether specific semantic properties or features are linearly decodable from internal activations across layers [docs/patterns/probing.md:13-15]().

### Canonical Probing Workflow
Activations are extracted via `.save()` during a batched trace, gathered across a dataset, and trained using cross-entropy or regression losses [docs/patterns/probing.md:43-56]().

```python
import torch
import nnsight
from nnsight.modeling.transformers import TransformersModel

model = TransformersModel("openai-community/gpt2", dispatch=True)

with torch.no_grad():
    with model.trace(texts):
        activations = nnsight.save([
            block.output[:, -1, :].detach().cpu().float()
            for block in model.transformer.h
        ])
```
Sources: [docs/patterns/probing.md](), [src/nnsight/intervention/envoy.py]()

### Validation Controls
To prevent false positives where a probe memorizes surface tokens or template structures rather than deep latent computations, standard controls must be applied:
1.  **Shuffled Labels Control**: Verifies that performance collapses to chance (0.50 for binary classification) when true labels are randomized [docs/patterns/probing.md:103-111]().
2.  **Held-Out Templates**: Trains on a subset of prompt frames and evaluates on entirely unseen prompt templates [docs/patterns/probing.md:116-121]().

Sources: [docs/patterns/probing.md]()

#### Diagram: Linear Probing Evaluation Pipeline
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Categorized Dataset: Positive/Negative Texts"] --> B["Batched Prompts"]
    end

    subgraph Code_Entity_Space
        B --> C["model.trace(texts)"]
        C --> D["block.output[:, -1, :]"]
        D --> E["nnsight.save()"]
        E --> F["train_probe(features, y, train_idx, test_idx)"]
    end
```
Sources: [docs/patterns/probing.md](), [src/nnsight/intervention/envoy.py]()

---

## 3. Attention Pattern Extraction

Attention probability matrices ($\text{softmax}(QK^T / \sqrt{d})$) reveal information flow and token dependency structures across heads [docs/patterns/attention-patterns.md:13-17]().

### Accessing Attention Weights
To expose attention weights, models must be instantiated with `attn_implementation="eager"` (as SDPA and FlashAttention-2 discard intermediate weight matrices) [docs/patterns/attention-patterns.md:19-28]().

```python
from nnsight.modeling.transformers import TransformersModel

model = TransformersModel(
    "openai-community/gpt2",
    dispatch=True,
    attn_implementation="eager",
)

prompt = "The cat sat on the"

with model.trace(prompt):
    weights = model.transformer.h[0].attn.output[1].save()
```
Sources: [docs/patterns/attention-patterns.md](), [src/nnsight/modeling/transformers.py]()

### Recursive Source Tracing for Raw Softmax
Using `.source` inside a trace enables access to inner operations, such as raw softmax scores before dropout or scaling casts [docs/patterns/attention-patterns.md:19-23]().

```python
with model.trace(prompt):
    softmax_w = (
        model.transformer.h[0].attn.source
        .attention_interface_1
        .source.nn_functional_softmax_0
        .output.save()
    )
```
Sources: [docs/patterns/attention-patterns.md](), [src/nnsight/intervention/source.py]()

Sources: [docs/patterns/attention-patterns.md](), [src/nnsight/intervention/source.py](), [src/nnsight/modeling/transformers.py]()

---

## 4. Per-Head Attention Analysis

Attention outputs are typically flattened as `[batch, seq, n_heads * head_dim]` after projection layers (`c_proj` or `o_proj`) [docs/patterns/per-head-attention.md:13-17](). Inspecting or modifying individual heads requires reshaping or intercepting pre-projection operations [docs/patterns/per-head-attention.md:19-47]().

### Accessing Per-Head Activations via Source Operations
Rather than performing manual reshapes on post-projection outputs (which mixes head contributions across embedding columns), per-head tensors can be accessed directly from source operations before `c_proj` [docs/patterns/per-head-attention.md:63-75]().

```python
LAYER, HEAD = 5, 4
prompt = "The cat sat on the"

with model.trace(prompt):
    ph = (
        model.transformer.h[LAYER].attn
        .source.attention_interface_1.output[0]  # [B, S, n_heads, head_dim]
        .save()
    )
```
Sources: [docs/patterns/per-head-attention.md](), [src/nnsight/intervention/source.py]()

### Per-Head Ablation Pattern
Ablating a specific head requires modifying the pre-projection tensor tuple and reassigning it to the source operation [docs/patterns/per-head-attention.md:68-75]().

```python
with model.trace(prompt):
    out = model.transformer.h[LAYER].attn.source.attention_interface_1.output
    per = out[0].clone()
    per[:, :, HEAD, :] = 0
    model.transformer.h[LAYER].attn.source.attention_interface_1.output = (per,) + tuple(out[1:])
    logits = model.lm_head.output[:, -1, :].save()
```
Sources: [docs/patterns/per-head-attention.md](), [src/nnsight/intervention/source.py](), [src/nnsight/intervention/envoy.py]()

### Custom `.heads` Accessor with `eproperty`
For repeated use, a first-class `.heads` accessor can be implemented using `eproperty` on an `Envoy` subclass. This allows direct access to the per-head view of the projection's input, abstracting away the reshaping logic [docs/patterns/per-head-attention.md:85-105]().

```python
from nnsight import Envoy
from nnsight.intervention.eproperty import eproperty

class ProjHeads(Envoy):
    n_heads = 12

    @eproperty(key="input")
    def heads(self, value):
        (x,), _ = value
        b, s, d = x.shape
        return x.view(b, s, self.n_heads, d // self.n_heads)

    @heads.transform
    def heads(self, value, raw):
        b, s, n, head_dim = value.shape
        return ((value.reshape(b, s, n * head_dim),), {})

model = TransformersModel(
    "openai-community/gpt2", task="text-generation",
    envoys={"attn.c_proj": ProjHeads}, dispatch=True,
)

with model.trace(prompt):
    model.transformer.h[LAYER].attn.c_proj.heads[:, :, HEAD, :] = 0
    logits = model.lm_head.output[:, -1, :].save()
```
Sources: [docs/patterns/per-head-attention.md:85-114](), [src/nnsight/intervention/envoy.py](), [src/nnsight/intervention/eproperty.py]()

#### Diagram: Per-Head Attention and Source Interception Architecture
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Input Prompt Sequence"] --> B["Forward Pass execution"]
    end

    subgraph Code_Entity_Space
        B --> C["TransformersModel"]
        C --> D["Envoy: model.transformer.h[LAYER].attn"]
        D --> E["SourceAccessor: .source.attention_interface_1"]
        E --> F["Tensor Tuple: output[0] [B, S, n_heads, head_dim]"]
        F --> G["Per-Head Intervention / Ablation"]
    end
```
Sources: [docs/patterns/per-head-attention.md](), [src/nnsight/intervention/envoy.py](), [src/nnsight/intervention/source.py]()

---

# Page: Intervention Patterns: Patching, Steering, Ablation

# Intervention Patterns: Patching, Steering, Ablation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/patterns/ablation.md](docs/patterns/ablation.md)
- [docs/patterns/activation-patching.md](docs/patterns/activation-patching.md)
- [docs/patterns/attribution-patching.md](docs/patterns/attribution-patching.md)
- [docs/patterns/gradient-based-attribution.md](docs/patterns/gradient-based-attribution.md)
- [docs/patterns/sae-and-auxiliary-modules.md](docs/patterns/sae-and-auxiliary-modules.md)
- [docs/patterns/steering.md](docs/patterns/steering.md)

</details>



## Purpose and Scope

This page documents standard interpretability intervention patterns implemented via NNsight: activation patching, vector steering, ablation, sparse autoencoder (SAE) / auxiliary module integration, and multi-prompt comparative tracing. These patterns rely on NNsight's deferred execution model, proxy mirroring (`Envoy`), greenlet-based multi-worker execution (`Mediator`), and cross-invoke synchronization primitives (`Barrier`) [src/nnsight/intervention/tracer.py:1-50](), [src/nnsight/intervention/envoy.py:1-40]().

Sources: [src/nnsight/intervention/tracer.py:1-50](), [src/nnsight/intervention/envoy.py:1-40](), [docs/patterns/activation-patching.md:1-10]()

---

## 1. Activation Patching

Activation patching (causal mediation analysis) replaces intermediate tensor values from a source run (e.g., a "clean" prompt) into a target run (e.g., a "corrupt" prompt) at specific module outputs or inputs. This tests whether a particular component is causally sufficient for a downstream behavior [docs/patterns/activation-patching.md:10-35]().

### Mechanism and Data Flow

Because NNsight executes multiple inputs within a single trace block using `tracer.invoke(...)`, invokes run concurrently as greenlet workers (`Mediator`). When a patching operation copies an activation from a clean invoke into a corrupt invoke, a synchronization barrier is required to prevent race conditions where the consumer reads before the producer has written [docs/patterns/activation-patching.md:20-30](), [docs/usage/barrier.md:15-25]().

Title: "Activation Patching Data Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CleanPrompt["Clean_Prompt: 'The Eiffel Tower is in...'"]
        CorruptPrompt["Corrupt_Prompt: 'The Colosseum is in...'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Tracer["Tracer (src/nnsight/intervention/tracer.py)"]
        InvokeClean["tracer.invoke(clean)"]
        InvokeCorrupt["tracer.invoke(corrupt)"]
        EnvoyLayer["model.transformer.h[LAYER].output (src/nnsight/intervention/envoy.py)"]
        Bar["tracer.barrier(2) (src/nnsight/intervention/barrier.py)"]
        Patch["model.transformer.h[LAYER].output = clean_hs"]
    end

    CleanPrompt --> InvokeClean
    CorruptPrompt --> InvokeCorrupt
    InvokeClean --> EnvoyLayer
    InvokeCorrupt --> EnvoyLayer
    EnvoyLayer --> Bar
    Bar --> Patch
```

Sources: [docs/patterns/activation-patching.md:1-100](), [src/nnsight/intervention/tracer.py:1-100](), [src/nnsight/intervention/barrier.py:1-50]()

### Handling Tuple Outputs and Slices

When patching modules whose `.output` is a tuple (such as self-attention blocks returning `(attn_output, weights)`), direct individual element assignment fails because Python tuples are immutable. The complete tuple must be reconstructed via `Envoy` proxy assignments [docs/patterns/ablation.md:89-110](), [src/nnsight/intervention/envoy.py:100-150]().

Sources: [docs/patterns/ablation.md:89-110](), [src/nnsight/intervention/envoy.py:100-150]()

---

## 2. Steering Vectors

Activation steering (Activation Addition, ActAdd) alters model behavior by injecting a fixed vector (derived from contrasting prompt sets or probes) into the residual stream during a forward pass [docs/patterns/steering.md:13-25]().

### Computation and In-Place Addition

Steering vectors are computed across multiple invoke iterations without requiring intermediate `.save()` calls for flow between calculation and injection stages when executed within the same session context [docs/patterns/steering.md:34-66](). Applying the vector via in-place addition (`+=`) directly modifies the underlying tensor retrieved through the `Envoy` proxy [docs/patterns/steering.md:68-85](), [src/nnsight/intervention/envoy.py:50-120]().

Sources: [docs/patterns/steering.md:1-100](), [src/nnsight/intervention/envoy.py:50-120]()

### Steering During Generation

Because standard trace blocks execute once during the prefill forward pass, steering during multi-token generation requires bounded iteration over the generation loop using `tracer.iter[:N]` [docs/patterns/steering.md:159-175](), [src/nnsight/intervention/tracer.py:100-200]().

Title: "Generation Steering Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Prompt["Prompt_String"]
        GenTokens["Generated_Token_Stream"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GenContext["model.generate() (src/nnsight/intervention/tracer.py)"]
        IterBlock["tracer.iter[:N]"]
        SteeringOp["model.transformer.h[LAYER].output += direction * coef"]
        ResultSave["tracer.result.save()"]
    end

    Prompt --> GenContext
    GenContext --> IterBlock
    IterBlock --> SteeringOp
    SteeringOp --> GenTokens
    GenTokens --> ResultSave
```

Sources: [docs/patterns/steering.md:150-175](), [src/nnsight/intervention/tracer.py:100-200]()

---

## 3. Ablation

Ablation studies functional contribution by zeroing, setting to mean values, or resampling intermediate module outputs [docs/patterns/ablation.md:10-25]().

### Ablation Variants

1.  **Zero Ablation**: Direct assignment of zero to tensor slices (`model.transformer.h[LAYER].mlp.output[:] = 0`) [docs/patterns/ablation.md:37-60]().
2.  **Mean Ablation**: Replacing activations with a precomputed mean tensor derived from reference prompts [docs/patterns/ablation.md:114-140]().
3.  **Resampling / Noise Ablation**: Swapping activations from an unrelated prompt, governed by `tracer.barrier(n)` synchronization [docs/patterns/ablation.md:144-167](), [src/nnsight/intervention/barrier.py:1-40]().

### Batch-Wide Ablation via Empty Invokes

An empty invoke (`tracer.invoke()`) operates on the entire batched input without row-scoping, allowing global modifications across heterogeneous inputs in a single forward pass [docs/usage/invoke-and-batching.md:73-95](), [docs/patterns/ablation.md:169-185](), [src/nnsight/intervention/batching.py:1-50]().

Sources: [docs/patterns/ablation.md:1-195](), [docs/usage/invoke-and-batching.md:73-95](), [src/nnsight/intervention/batching.py:1-50]()

---

## 4. SAEs and Auxiliary Modules

Sparse Autoencoders (SAEs), transcoders, and probes represent external `torch.nn.Module` instances integrated into NNsight intervention workflows [docs/patterns/sae-and-auxiliary-modules.md:11-32]().

### Inline vs. Submodule Attachment Patterns

*   **Pattern A (Inline Application)**: Instantiating and calling an auxiliary module directly inside a trace block on a plain tensor. Intermediate submodules of the auxiliary module cannot be observed directly via `.output` here because execution passes through immediately [docs/patterns/sae-and-auxiliary-modules.md:41-85]().
*   **Pattern B (Submodule Attachment & Editing)**: Assigning an `nn.Module` to an envoy attribute (`model.transformer.h[LAYER].sae = sae`) registers it on the underlying module and mirrors it into the envoy tree. Routing computation through it using `model.edit()` and invoking with `hook=True` ensures its submodules hand off their values, making their `.output` properties observable [docs/patterns/sae-and-auxiliary-modules.md:86-120](), [src/nnsight/intervention/envoy.py:100-200](), [src/nnsight/intervention/eproperty.py:1-60]().

Title: "SAE Integration Patterns"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        SAEConcept["Sparse Autoencoder (SAE)"]
        AuxModuleConcept["Auxiliary nn.Module"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SAEClass["class SAE(torch.nn.Module)"]
        ModelEnvoy["model.transformer.h[LAYER] (Envoy)"]
        InlineCall["sae(hs)"]
        EditContext["with model.edit(inplace=True)"]
        AttachSubmodule["model.transformer.h[LAYER].sae = sae"]
        RouteThroughSAE["model.transformer.h[LAYER].output = model.transformer.h[LAYER].sae(acts, hook=True)"]
        ObserveInternal["model.transformer.h[LAYER].sae.encoder.output.save()"]
    end

    SAEConcept --> SAEClass
    AuxModuleConcept --> SAEClass

    SAEClass -- "Pattern A: Inline" --> InlineCall
    InlineCall -- "Called on plain tensor" --> ModelEnvoy

    SAEClass -- "Pattern B: Attached" --> AttachSubmodule
    AttachSubmodule --> ModelEnvoy
    ModelEnvoy -- "Used in edit context" --> EditContext
    EditContext --> RouteThroughSAE
    RouteThroughSAE --> ObserveInternal
```

Sources: [docs/patterns/sae-and-auxiliary-modules.md:1-150](), [src/nnsight/intervention/envoy.py:100-200](), [src/nnsight/intervention/eproperty.py:1-60]()

---

## 5. Multi-Prompt Comparison and Synchronization

Complex intervention patterns such as activation patching and resampling ablation require robust synchronization across multiple `tracer.invoke(...)` blocks.

### Barrier Synchronization Mechanics

When multiple workers exchange tensors, `tracer.barrier(n)` halts participating greenlet mediators until all `n` workers arrive at the synchronization point [docs/usage/barrier.md:11-22](), [src/nnsight/intervention/barrier.py:1-40]().

| Method / Primitive | Target Class | Role in Intervention Pattern |
| :--- | :--- | :--- |
| `tracer.barrier(n)` | `Tracer` / `Barrier` | Synchronizes $n$ invoke blocks to manage cross-invoke data handoffs [src/nnsight/intervention/barrier.py:1-45]() |
| `tracer.invoke(x)` | `Batcher` / `Tracer` | Defines batched input scopes and isolates activation tensors per prompt [src/nnsight/intervention/tracer.py:50-120]() |
| `tracer.invoke()` | `Batcher` / `Tracer` | Empty invoke covering the aggregated batch across all prompts [docs/usage/invoke-and-batching.md:73-95]() |
| `model.edit()` | `EditingTracer` | Installs persistent structural modifications or auxiliary module routing [src/nnsight/intervention/envoy.py:150-220]() |

Sources: [docs/usage/barrier.md:1-138](), [src/nnsight/intervention/barrier.py:1-60](), [src/nnsight/intervention/tracer.py:50-150]()

---

# Page: Gradient and Attribution Patterns

# Gradient and Attribution Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/patterns/ablation.md](docs/patterns/ablation.md)
- [docs/patterns/activation-patching.md](docs/patterns/activation-patching.md)
- [docs/patterns/attribution-patching.md](docs/patterns/attribution-patching.md)
- [docs/patterns/gradient-based-attribution.md](docs/patterns/gradient-based-attribution.md)
- [src/nnsight/intervention/backward.py](src/nnsight/intervention/backward.py)
- [tests/test_backward.py](tests/test_backward.py)

</details>



## Purpose and Scope

This page covers gradient-based interpretability workflows in NNsight, focusing on the implementation and usage of gradient tracking, gradient modification, attribution patching, and integrated gradients. It details how NNsight's `BackwardTracer` and custom autograd property injection enable interleaved execution during backward passes, allowing user code to inspect, log, or mutate `.grad` tensors on-the-fly without breaking the PyTorch autograd graph.

Sources: [src/nnsight/intervention/backward.py:1-28](), [docs/patterns/attribution-patching.md:1-7](), [docs/patterns/gradient-based-attribution.md:1-7]()

---

## 1. The Backward Tracing Architecture

NNsight implements gradient interception via the `BackwardTracer` class and a dynamic property setter/getter mechanism (`_grad_property`) installed on `torch.Tensor` for the duration of a backward trace [src/nnsight/intervention/backward.py:42-121](). When a user executes a block wrapped in `with loss.backward():`, the execution engine constructs a `BackwardTracer` instance which collaborates with the `Interleaver` and `Mediator` to pause execution until specific autograd hooks fire [src/nnsight/intervention/backward.py:42-121](), [src/nnsight/intervention/backward.py:123-164]().

### System Architecture to Code Mapping

The following diagram bridges system-level concepts of gradient intervention to their concrete code entities within the NNsight codebase:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        n1["BackwardContext"]
        n2["TensorHookRegistration"]
        n3["GradientMutation"]
    end

    subgraph "CodeEntitySpace"
        c1["BackwardTracer"]
        c2["_grad_property"]
        c3["Interleaver.handle"]
    end

    n1 -- "implements" --> c1
    n2 -- "implements" --> c2
    n3 -- "routes via" --> c3
```
Sources: [src/nnsight/intervention/backward.py:42-164]()

### Interleaved Backward Data Flow

During backpropagation, PyTorch traverses the computation graph in reverse order. When an autograd hook triggers for a registered tensor, the hook intercepts the gradient tensor, hands it to the active interleaver, and parks the user code block until the value is served or modified.

```mermaid
graph TD
    A["AutogradEngine"] -->|"FiresHook"| B["torch.Tensor.register_hook"]
    B -->|"Invokes"| C["_grad_property.getter/setter"]
    C -->|"Calls"| D["Interleaver.handle"]
    D -->|"Parks/Serves"| E["BackwardTracer User Block"]
    E -->|"Returns Grad/Edit"| D
    D -->|"Resumes"| A
```
Sources: [src/nnsight/intervention/backward.py:42-121]()

Sources: [src/nnsight/intervention/backward.py:1-164]()

---

## 2. Gradient Access and Modification Patterns

To access or modify gradients during backpropagation, forward activations must be captured *before* entering the backward block. Because backward passes execute in reverse-forward order, gradient requests must also follow this sequence [src/nnsight/intervention/backward.py:18-20]().

### Canonical Backward Tracing Pattern

```python
import nnsight
from nnsight.modeling.transformers import TransformersModel

model = TransformersModel("openai-community/gpt2", dispatch=True)

with model.trace("Hello world"):
    hs   = model.transformer.h[-1].output      # Captured during forward pass
    loss = model.output.logits.sum()

    with loss.backward():                      # Interleaved real backward pass
        g = hs.grad.clone().save()             # Read incoming gradient
        hs.grad = hs.grad * 2                  # Mutate gradient flowing downstream
```
Sources: [tests/test_backward.py:47-58]()

### Handling Batched Invocation Views

When gradients are requested inside a batched `tracer.invoke(...)` block, the captured activation is often a view or slice of the full batch tensor rather than a direct node in the loss graph [src/nnsight/intervention/backward.py:79-82](). `_grad_property` automatically detects batched tensors marked by `_nnsight_batch`, registers the hook on the storage-owning base tensor, extracts the correct strided geometry, and splices edits back [src/nnsight/intervention/backward.py:79-98]().

| Feature / Behavior | `with loss.backward():` (Live Editing) | `retain_grad()` + Plain `.backward()` (Read-Only) |
| :--- | :--- | :--- |
| **Memory Cost** | Low (only requested gradients are materialized/held) | High (every registered tensor retains its `.grad`) |
| **Ordering Constraints** | Strict reverse-forward order (`OutOfOrderError` on violation) | None (all `.grad` fields populated after backward completes) |
| **Gradient Mutation** | Supported (`tensor.grad = ...`) | Unsupported (read-only inspection) |
| **Graph Retention** | Requires `retain_graph=True` for multiple passes | Requires `retain_graph=True` for multiple passes |

Sources: [src/nnsight/intervention/backward.py:18-98](), [tests/test_backward.py:93-104]()

---

## 3. Attribution Patching Workflow

Attribution patching approximates full activation patching using a first-order Taylor expansion [docs/patterns/attribution-patching.md:11-28](). By combining a single clean forward pass with a single corrupt forward and backward pass, it computes a saliency heatmap over all layers and positions without requiring $O(\text{layers} \times \text{positions})$ forward passes [docs/patterns/attribution-patching.md:11-16]().

### Attribution Patching Mapping to Code

The following diagram maps attribution patching concepts to their concrete code entities:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        n1["CleanActivations"]
        n2["CorruptGradients"]
        n3["AttributionScore"]
    end

    subgraph "CodeEntitySpace"
        c1["clean_acts[L]"]
        c2["refs[L].grad"]
        c3["attribution vector"]
    end

    n1 -- "captured via" --> c1
    n2 -- "computed via" --> c2
    n3 -- "derived via" --> c3
```
Sources: [docs/patterns/attribution-patching.md:37-77](), [src/nnsight/intervention/backward.py:42-164]()

### Mathematical Formulation and Code Pattern

For a component activation $a$ and metric $M(a)$:
$$M(a_{\text{clean}}) - M(a_{\text{corrupt}}) \approx (a_{\text{clean}} - a_{\text{corrupt}}) \cdot \left.\frac{\partial M}{\partial a}\right|_{a = a_{\text{corrupt}}}$$

```python
import torch
from nnsight.modeling.transformers import TransformersModel

model = TransformersModel("openai-community/gpt2", dispatch=True)

clean   = "The Eiffel Tower is in the city of"
corrupt = "The Colosseum is in the city of"
paris = model.tokenizer.encode(" Paris")[0]
rome  = model.tokenizer.encode(" Rome")[0]
n_layers = len(model.transformer.h)

# Pass 1: Clean activations
clean_acts = [None] * n_layers
with torch.no_grad():
    with model.trace(clean):
        for L in range(n_layers):
            clean_acts[L] = model.transformer.h[L].output.save()

# Pass 2: Corrupt forward + backward
corrupt_acts = [None] * n_layers
corrupt_grads = [None] * n_layers
with model.trace(corrupt):
    refs = []
    for L in range(n_layers):
        hs = model.transformer.h[L].output
        refs.append(hs)
        corrupt_acts[L] = hs.save()
    logits = model.lm_head.output[:, -1, :]
    metric = logits[:, paris] - logits[:, rome]
    with metric.sum().backward():
        for L in reversed(range(n_layers)):
            corrupt_grads[L] = refs[L].grad.save()

attribution = torch.tensor([
    ((clean_acts[L] - corrupt_acts[L]) * corrupt_grads[L]).sum().item()
    for L in range(n_layers)
])
```
Sources: [docs/patterns/attribution-patching.md:11-86]()

---

## 4. Gradient-Based Attribution and Integrated Gradients

Gradient-based attribution methods measure sensitivity via saliency maps ($\frac{\partial \text{metric}}{\partial \text{activation}}$) or input-multiplied gradients [docs/patterns/gradient-based-attribution.md:11-17](). 

### Input-Token Saliency Pattern

```python
prompt = "The Eiffel Tower is in the city of"
target = model.tokenizer.encode(" Paris")[0]

with model.trace(prompt):
    embeds = model.transformer.wte.output
    embeds_save = embeds.save()
    metric = model.lm_head.output[:, -1, target]
    with metric.sum().backward():
        grad = embeds.grad.save()

saliency = (embeds_save * grad).sum(dim=-1).abs()[0]
```
Sources: [docs/patterns/gradient-based-attribution.md:65-79]()

### Integrated Gradients Integration Warnings

When computing integrated gradients along a linear path from a baseline to an activation, specific architectural details must be addressed:
1. **Baseline Choice**: Scaling `wte.output` alone does not zero positional embeddings since positional encodings are added downstream [docs/patterns/gradient-based-attribution.md:89-95]().
2. **LayerNorm Singularities**: A zero baseline on a residual stream causes LayerNorm scale-invariance Jacobians to diverge [docs/patterns/gradient-based-attribution.md:96-104](). Start paths at a small offset like $\alpha = 0.05$ and scale final attributions by $(1 - \alpha_{\text{start}})$ [docs/patterns/gradient-based-attribution.md:104-108]().

Sources: [docs/patterns/gradient-based-attribution.md:83-164]()

---

## 5. Pitfalls, Ordering Rules, and Limitations

When building custom gradient workflows, adhere to the following constraints to prevent runtime errors:

- **OutOfOrderError on Forward Requests**: Requesting `.output` or `.input` inside a backward block raises an error because the forward pass has already concluded. Always capture forward activations *before* opening the `with loss.backward():` block.
- **Reverse-Forward Ordering**: Calling `.grad` on tensors in forward order inside the backward block triggers `OutOfOrderError` [src/nnsight/intervention/backward.py:18-20](). Always traverse in reverse order (`reversed(range(...))`) [docs/patterns/attribution-patching.md:68-69]().
- **Graph Retention (`retain_graph=True`)**: Subsequent backward passes or multiple invokes sharing an autograd graph may require `retain_graph=True` on all but the final backward call.
- **Generation Limits**: `model.generate()` methods execute under `@torch.no_grad()`, meaning activations carry `requires_grad=False` and cannot support backward passes [src/nnsight/intervention/backward.py:25-27](). Use manual prefix-tracing loops instead.

Sources: [src/nnsight/intervention/backward.py:18-28]()

---

# Page: Common Pitfalls and Errors

# Common Pitfalls and Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/batching-not-implemented.md](docs/errors/batching-not-implemented.md)
- [docs/errors/cannot-access-outside-interleaving.md](docs/errors/cannot-access-outside-interleaving.md)
- [docs/errors/debug-mode.md](docs/errors/debug-mode.md)
- [docs/errors/invoke-during-execution.md](docs/errors/invoke-during-execution.md)
- [docs/errors/out-of-order-error.md](docs/errors/out-of-order-error.md)
- [docs/errors/save-outside-trace.md](docs/errors/save-outside-trace.md)
- [docs/errors/symptom-index.md](docs/errors/symptom-index.md)
- [docs/errors/with-block-not-found.md](docs/errors/with-block-not-found.md)
- [docs/reference/migrating-to-0.8.md](docs/reference/migrating-to-0.8.md)

</details>





This page catalogs common errors, gotchas, and troubleshooting strategies when using NNsight. Because NNsight uses deferred execution, greenlet-based interleaving, and proxy objects, runtime behavior can diverge significantly from standard PyTorch code. This page provides a high-level overview of common failure categories, while detailed failure modes and remediation strategies are documented in the child pages.

Sources: [src/nnsight/intervention/interleaver.py:71-120](), [docs/errors/out-of-order-error.md:23-35]()

---

## 13.1 Ordering, Deadlocks, and Missed Providers

NNsight's `Interleaver` (`[src/nnsight/intervention/interleaver.py:1-50]()`) and `Mediator` (`[src/nnsight/intervention/interleaver.py:51-100]()`) coordinate execution between the model forward pass (running on the main execution path) and user intervention code running inside greenlet workers. Because workers park and wait for specific modules to fire, access order matters critically. Requesting values out of forward-pass order or missing provider modules leads to `OutOfOrderError` (`[src/nnsight/intervention/interleaver.py:718-720]()`) or missed provider warnings. Deadlocks can also occur in complex cross-invoke scenarios. The symptom index (`docs/errors/symptom-index.md`) can help diagnose issues where no explicit error is raised.

For details, see [Ordering, Deadlocks, and Missed Providers](#13.1).

### Diagram: Ordering Flow to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["OutOfOrderAccess"]
        N2["MissedProviderModule"]
        N3["CrossInvokeDeadlock"]
        N4["SilentFailure_WrongResult"]
    end

    subgraph "CodeEntitySpace"
        Interleaver["Interleaver (src/nnsight/intervention/interleaver.py)"]
        Mediator["Mediator (src/nnsight/intervention/interleaver.py)"]
        OutOfOrderError["OutOfOrderError (src/nnsight/intervention/interleaver.py)"]
        SymptomIndex["Symptom Index (docs/errors/symptom-index.md)"]
    end

    N1 --> OutOfOrderError
    N2 --> Interleaver
    N3 --> Interleaver
    N4 --> SymptomIndex
    Interleaver --> Mediator
```
Sources: [src/nnsight/intervention/interleaver.py:718-911](), [docs/errors/out-of-order-error.md:23-55](), [docs/errors/symptom-index.md:9-14]()

---

## 13.2 Iteration and Generation Pitfalls

When working with multi-token generation via `model.generate()`, users often interact with generation loops using `tracer.iter` (`[src/nnsight/intervention/iterator.py:1-40]()`) or open-ended iteration primitives provided by `Iterator` (`[src/nnsight/intervention/iterator.py:1-40]()`). Mismanaging loop bounds, expecting `.next()` semantics, or running unbounded loops without handling trailing code can cause silent loop truncation or hanging behavior. For example, a loop that asks for steps the run does not make might be cut short, or a per-step list might be shorter than expected (`[docs/errors/symptom-index.md:27-28]()`, `[docs/errors/symptom-index.md:29-29]()`, `[docs/reference/migrating-to-0.8.md:40-41]()`).

For details, see [Iteration and Generation Pitfalls](#13.2).

### Diagram: Iteration Logic to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        I1["UnboundedIteration"]
        I2["GenerationStepMismatch"]
        I3["LoopCutShort"]
    end

    subgraph "CodeEntitySpace"
        Iterator["Iterator (src/nnsight/intervention/iterator.py)"]
        TracerIter["tracer.iter (src/nnsight/intervention/iterator.py)"]
        TracerAll["tracer.all() (src/nnsight/intervention/iterator.py)"]
        SymptomIndex["Symptom Index (docs/errors/symptom-index.md)"]
    end

    I1 --> Iterator
    I2 --> TracerIter
    I3 --> SymptomIndex
    TracerIter --> TracerAll
```
Sources: [src/nnsight/intervention/iterator.py:1-50](), [docs/errors/symptom-index.md:27-28](), [docs/errors/symptom-index.md:29-29](), [docs/reference/migrating-to-0.8.md:40-41]()

---

## 13.3 Values, Types, and .save()

Values captured inside a trace are proxy objects or live tensors that require explicit saving via `.save()` to persist across the trace boundary. The global state managed by `Globals.saves` (`[src/nnsight/intervention/tracing/globals.py:22-30]()`) tracks these objects. Misunderstanding value lifetimes, garbage collection of unsaved references, or interacting with `FakeTensor` objects during model scanning (`model.scan()`) leads to common type and visibility surprises. For instance, `.save()` now raises an error outside a trace instead of silently doing nothing (`[docs/reference/migrating-to-0.8.md:39-39]()`). Also, a saved value is the value itself, so `.value` on it will raise an `AttributeError` (`[docs/reference/migrating-to-0.8.md:19-19]()`).

For details, see [Values, Types, and .save()](#13.3).

Sources: [src/nnsight/intervention/tracing/globals.py:22-30](), [docs/errors/symptom-index.md:33-33](), [docs/reference/migrating-to-0.8.md:19-19](), [docs/reference/migrating-to-0.8.md:39-39]()

---

## 13.4 Setup, Backend, and Integration Errors

Configuration mistakes—such as invoking run methods without a `with` block (`[docs/errors/symptom-index.md:21-21]()`, `[docs/errors/with-block-not-found.md:61-68]()`), calling `save()` outside a trace (`[docs/reference/migrating-to-0.8.md:39-39]()`), attempting batching on unsupported architectures (`[docs/errors/batching-not-implemented.md:13-23]()`), or encountering source parsing issues managed by `Tracer` (`[src/nnsight/tracing/tracer.py:1-50]()`)—frequently disrupt execution initialization. Third-party integrations (such as vLLM or diffusion models) also introduce specialized integration gotchas. Errors like `WithBlockNotFoundError` (`[docs/errors/with-block-not-found.md:15-45]()`) indicate issues with NNsight's ability to capture the intervention code. Additionally, attempting to open a `tracer.invoke()` inside another invoke's body or a `tracer.iter` loop will result in a `ValueError: Cannot invoke while the model is already running` (`[docs/errors/invoke-during-execution.md:13-25]()`). Accessing Envoy values outside a trace will raise `ValueError: Cannot access <location> outside of interleaving` (`[docs/errors/cannot-access-outside-interleaving.md:13-14]()`).

For details, see [Setup, Backend, and Integration Errors](#13.4).

### Diagram: Setup and Backend Execution Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        S1["WithBlockNotFound"]
        S2["InvokeDuringExecution"]
        S3["SaveOutsideTrace"]
        S4["BatchingNotImplemented"]
        S5["AccessOutsideInterleaving"]
    end

    subgraph "CodeEntitySpace"
        Tracer["Tracer (src/nnsight/tracing/tracer.py)"]
        ExecutionBackend["ExecutionBackend (src/nnsight/tracing/tracer.py)"]
        WithBlockNotFoundError["WithBlockNotFoundError (src/nnsight/tracing/tracer.py)"]
        InvokeDuringExecutionError["ValueError: Cannot invoke while the model is already running (src/nnsight/intervention/tracer.py)"]
        CannotAccessOutsideInterleavingError["ValueError: Cannot access <location> outside of interleaving (src/nnsight/intervention/interleaver.py)"]
        BatchingNotImplementedError["NotImplementedError: <ModelClass> does not support batching multiple invokes (src/nnsight/intervention/envoy.py)"]
    end

    S1 --> WithBlockNotFoundError
    S2 --> InvokeDuringExecutionError
    S3 --> Tracer
    S4 --> BatchingNotImplementedError
    S5 --> CannotAccessOutsideInterleavingError
    WithBlockNotFoundError --> Tracer
```
Sources: [src/nnsight/tracing/tracer.py:1-50](), [docs/errors/symptom-index.md:21-21](), [docs/errors/with-block-not-found.md:15-45](), [docs/errors/with-block-not-found.md:61-68](), [docs/reference/migrating-to-0.8.md:39-39](), [docs/errors/batching-not-implemented.md:13-23](), [docs/errors/invoke-during-execution.md:13-25](), [docs/errors/cannot-access-outside-interleaving.md:13-14]()

---

# Page: Ordering, Deadlocks, and Missed Providers

# Ordering, Deadlocks, and Missed Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/module-never-fired.md](docs/errors/module-never-fired.md)
- [docs/errors/out-of-order-error.md](docs/errors/out-of-order-error.md)
- [docs/errors/symptom-index.md](docs/errors/symptom-index.md)

</details>



## Purpose and Scope

This page covers execution-order semantics, error taxonomies, and synchronization failures in the **NNsight** deferred execution architecture. Specifically, it details how `OutOfOrderError`, missed providers, cross-invoke ordering rules, deadlocks, and symptom identification operate within the `Interleaver` and `Mediator` greenlet protocol.

Sources: [src/nnsight/intervention/interleaver.py](), [docs/errors/out-of-order-error.md]()

---

## The Error Taxonomy: `OutOfOrderError` and Missed Providers

When intervention code runs in a greenlet worker (`Mediator`) alongside the PyTorch forward pass, mismatches between the order of requests and the execution of modules raise specific exceptions defined in `src/nnsight/intervention/interleaver.py`.

| Error Class | Detection Timing | Trigger Cause |
|:---|:---|:---|
| `OutOfOrderError` | **Eager (during execution)** | The worker requested a value for a module path that the model *already* ran past and discarded [src/nnsight/intervention/interleaver.py:911](). |
| `OutOfOrderError` (as a missed provider) | **Late (at completion)** | The model finished execution while the worker was still parked, waiting for a location that never fired [src/nnsight/intervention/interleaver.py:652-668](). This is the same exception class as `OutOfOrderError` but with a different underlying cause [docs/errors/module-never-fired.md:10-13](). |

### Natural Language to Code Entity Space: Error Hierarchy

```mermaid
classDiagram
    class Exception {
        <<Built-in>>
    }
    class OutOfOrderError {
        +str requester
    }
    Exception <|-- OutOfOrderError

    style OutOfOrderError stroke-width:2px
```

Sources: [src/nnsight/intervention/interleaver.py](), [docs/errors/out-of-order-error.md](), [docs/errors/module-never-fired.md]()

---

## Eager Detection: `OutOfOrderError` and History Tracking

`OutOfOrderError` is raised when a worker thread requests a module activation (via `.output` or `.input`) after the model has already executed that module [docs/errors/out-of-order-error.md:23-35]().

### Mediator History Mechanism

The `Mediator` maintains a `history` set (`Mediator.history`) to track which module providers have already been evaluated and passed [src/nnsight/intervention/interleaver.py:911](). When the model executes a module hook, the `Interleaver` dispatches a `VALUE` event. If no worker thread is currently waiting for that specific provider, the `Mediator` records it in its history [src/nnsight/intervention/interleaver.py:911]().

When the worker subsequently accesses an `eproperty` descriptor, the `Mediator` consults this history. If the provider is already listed, it immediately throws an `OutOfOrderError` to point to the exact line waiting on the expired value [src/nnsight/intervention/interleaver.py:911]().

### Implementation Flow

**Natural Language to Code Entity Space: Interleaver and Mediator Event Handling**

```mermaid
flowchart TD
    Event["Interleaver.VALUE"] --> CheckWait{"Mediator.waiting?"}
    CheckWait -- "Yes" --> Deliver["Deliver value to Worker greenlet"]
    CheckWait -- "No" --> AddHist["Add provider to Mediator.history"]
    
    WorkerReq["Worker requests eproperty"] --> CheckHist{"Is provider in Mediator.history?"}
    CheckHist -- "Yes" --> RaiseOOO["Raise OutOfOrderError"]
    CheckHist -- "No" --> Park["Worker parks via Mediator.switch"]
```

Sources: [src/nnsight/intervention/interleaver.py](), [docs/errors/out-of-order-error.md]()

---

## Late Detection: Missed Providers and Dangling Mediators

A `OutOfOrderError` (or its localized warning form in loops) is triggered when the forward pass terminates while a worker is still waiting for a location that was never reached [docs/errors/module-never-fired.md:10-13]().

### Causes for Missed Providers
1.  **Unexecuted Branches or Modules**: The module path exists in the model definition, but conditional logic, evaluation-mode short-circuits, or skipped blocks bypassed it [docs/errors/module-never-fired.md:35-45]().
2.  **Iteration Mismatches**: A loop (`tracer.iter[:]`) requested more steps than the underlying generation run performed. This can lead to a "never reached" warning that blames the loop bound [docs/errors/out-of-order-error.md:91-93](), [docs/errors/module-never-fired.md:47-51]().

### Termination Check

At the conclusion of the execution pass, `Interleaver.check_dangling_mediators` iterates through all registered mediators [src/nnsight/intervention/interleaver.py:652-668](). If a mediator has not terminated, it injects an `OutOfOrderError` into the worker [src/nnsight/intervention/interleaver.py:652-670]().

Sources: [src/nnsight/intervention/interleaver.py](), [docs/errors/out-of-order-error.md](), [docs/errors/module-never-fired.md]()

---

## Cross-Invoke Ordering and Synchronization (`tracer.barrier`)

When multiple `tracer.invoke(...)` blocks execute within a single trace, their workers run concurrently with the forward pass. If values must pass between invokes, incorrect ordering or missing synchronization points lead to `NameError` or deadlocks.

### Barrier Protocol

`tracer.barrier(n)` creates a synchronization point for `n` participating invocation blocks. Every participating worker calls the barrier handle, causing early arrivals to block until the final participant arrives, ensuring all writes above the barrier complete before reads below it.

```python
with model.trace() as tracer:
    barrier = tracer.barrier(2)
    with tracer.invoke("Clean prompt"):
        clean_acts = model.transformer.h[0].output
        barrier()
    with tracer.invoke("Corrupt prompt"):
        barrier()
        model.transformer.h[0].output = clean_acts
```

Sources: [src/nnsight/intervention/interleaver.py](), [docs/errors/out-of-order-error.md]()

---

## Symptom Index and Common Pitfalls

Refer to this index when encountering silent failures or unexpected exceptions during tracing [docs/errors/symptom-index.md:10-45]().

| Observed Symptom | Underlying Cause | Corrective Action |
|:---|:---|:---|
| `OutOfOrderError` | Requesting earlier modules after later modules in a single block [docs/errors/out-of-order-error.md:23-35]() | Reorder requests in forward-pass order or split across multiple `tracer.invoke()` blocks [docs/errors/out-of-order-error.md:75-102]() |
| `UserWarning` on loop cut-short | `tracer.iter` asked for more steps than the model generated [docs/errors/module-never-fired.md:23-29]() | Pin generation length with `min_new_tokens=` or use `tracer.all()` [docs/errors/module-never-fired.md:23-29]() |
| Interventions have no effect | Rebinding a local name instead of writing through the envoy property [docs/errors/symptom-index.md:50-77]() | Assign directly to `model.layer.output` or in-place via slice assignment `[:] = ...` [docs/errors/symptom-index.md:63-76]() |
| `NameError` inside the trace body, on a name an invoke saved | Trace-body code between invokes runs before the invoke workers [docs/errors/symptom-index.md:24]() | Use `tracer.barrier()` to synchronize access across invokes [docs/errors/symptom-index.md:29]() |
| An in-place edit does nothing (or a backward then fails on an in-place version check) | The write came after a later module was already read [docs/errors/symptom-index.md:30]() | Ensure writes occur before the affected module is read or processed by subsequent layers. |
| `OutOfOrderError` because a module's `forward` was replaced | Another library reassigned `module.forward`, bypassing NNsight's controller [docs/errors/out-of-order-error.md:98-102]() | Re-instrument the module by clearing NNsight's state key and re-calling `envoy.interleaver.instrument(envoy)` [docs/errors/out-of-order-error.md:118-125]() |

Sources: [docs/errors/symptom-index.md](), [docs/errors/out-of-order-error.md](), [src/nnsight/intervention/interleaver.py](), [docs/errors/module-never-fired.md]()

---

# Page: Iteration and Generation Pitfalls

# Iteration and Generation Pitfalls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/interleaver-internals.md](docs/developing/interleaver-internals.md)
- [docs/usage/generate.md](docs/usage/generate.md)
- [docs/usage/source.md](docs/usage/source.md)
- [src/nnsight/intervention/iterator.py](src/nnsight/intervention/iterator.py)
- [tests/test_interleaving.py](tests/test_interleaving.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



This page details critical pitfalls, error modes, and troubleshooting strategies when using iteration APIs (`tracer.iter[...]`, `tracer.all()`) during multi-token generation (`model.generate(...)`) in NNsight [docs/usage/generate.md:1-12](), [src/nnsight/intervention/iterator.py:1-21]().

---

## 1. The Problem of Unbounded Iteration

When using an **unbounded iterator** like `tracer.iter[:]` or `tracer.all()`, the iterator waits indefinitely for additional iterations [src/nnsight/intervention/iterator.py:65-71](). Because the worker thread (`Mediator`) remains stuck in the loop waiting for model steps that may never arrive, any code written after the loop in the same invoke block will not execute properly or will raise scoping/name errors [tests/test_interleaving.py:192-202]().

```python
# WRONG - final_logits is never defined!
with model.generate("Hello", max_new_tokens=3) as tracer:
    for step in tracer.iter[:]:
        hidden = model.transformer.h[-1].output.save()
    
    # ⚠️ THIS NEVER EXECUTES
    final_logits = model.lm_head.output.save()

print(final_logits)  # NameError: 'final_logits' is not defined
```

### Symptoms
- A `NameError` when trying to access variables defined after the loop [tests/test_interleaving.py:192-202]()
- A warning from NNsight about dangling mediators or missed providers: `Execution complete but '...' was not provided...` [src/nnsight/intervention/iterator.py:67-71]()
- Silent skipping of code without immediate exceptions within the context because the worker thread is abandoned [src/nnsight/intervention/iterator.py:65-71]()

Sources: [src/nnsight/intervention/iterator.py:55-80](), [tests/test_interleaving.py:192-202]()

---

## 2. Why This Happens: Mechanics and Threading

### Unbounded vs. Bounded Iterators
NNsight's iteration mechanism tracks generation steps using iteration state on the active `Mediator` [src/nnsight/intervention/iterator.py:15-20](). Subscripting `tracer.iter[...]` creates an `Iterations` instance [src/nnsight/intervention/iterator.py:40-110]().

| Pattern | Type | Behavior |
|---------|------|----------|
| `tracer.iter[:]` | Unbounded | Yields indefinitely until the run or stream terminates [src/nnsight/intervention/iterator.py:65-71](). |
| `tracer.iter[:N]` | Bounded | Stops after iteration $N-1$ [src/nnsight/intervention/iterator.py:59-59](). |
| `tracer.all()` | Unbounded | Alias for `iter[:]` [src/nnsight/intervention/iterator.py:65-71](). |

In `model.generate(..., max_new_tokens=N)`, `max_new_tokens` acts as an upper bound, but generation can terminate earlier due to EOS tokens or stop criteria [docs/usage/generate.md:57-57](). If the model stops early, an open loop continues waiting, causing a timeout or unwind [src/nnsight/intervention/iterator.py:65-80]().

### Threading Model and Mediator Parking

Intervention code runs inside a `Mediator` thread, synchronized against the model via the `Interleaver` [src/nnsight/intervention/iterator.py:16-20]().

#### Diagram: Unbounded Iterator Blocks Mediator Indefinitely
```mermaid
sequenceDiagram
    participant M as "Mediator"
    participant I as "Interleaver"
    participant Model as "TransformersModel"
    
    Note over M: "Start: for step in tracer.iter[:]"
    
    loop "Generation Steps"
        M->>I: "Request module.output.i0, i1, i2..."
        I->>Model: "Hook fires"
        Model-->>I: "Provide value"
        I-->>M: "Deliver value"
        Note over M: "mediator.iteration advances"
    end
    
    Note over Model: "Generation finishes (EOS reached)"
    
    M->>I: "Request module.output.i3 (next iteration)"
    Note over I: "No iteration i3 - model finished!"
    Note over I: "Mark mediator as dangling"
    Note over M: "BLOCKED - waits in response queue"
    Note over M: "Code after loop NEVER executes"
```
Sources: [src/nnsight/intervention/iterator.py:15-80](), [tests/test_interleaving.py:71-79]()

---

## 3. Iteration Tracking Internals

### Tracker Bumping and Scope
Iteration counters are maintained by updating `mediator.iteration` inside `Iterations.__iter__()` [src/nnsight/intervention/iterator.py:121-145](). These pointers dictate which visit to a module's `.output` or `.input` is captured [src/nnsight/intervention/iterator.py:40-50]().

### Recurrent Modules vs. Generation Steps
Iteration indices target the sequence of calls to a specific module. In a recurrent module called multiple times per forward pass, `tracer.iter[N]` indexes into that per-call sequence rather than the generation step [docs/usage/source.md:143-157](). This is also true for `module.source` operations [docs/usage/source.md:138-141]().

#### Diagram: Natural Language Space to Code Entity Space Iteration Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL1["IterateOverGenerationSteps"]
        NL2["InterveneOnRecurrentModule"]
    end

    subgraph CodeEntitySpace
        CE1["Iterations"]
        CE2["Mediator"]
        CE3["Interleaver"]
        CE4["SourceAccessor"]
    end

    NL1 --> CE1
    NL2 --> CE4
    CE1 -- "__iter__ updates" --> CE2
    CE4 -- "occurrence counting" --> CE2
    CE2 -- "coordinates via" --> CE3
```
Sources: [src/nnsight/intervention/iterator.py:40-145](), [docs/usage/source.md:138-157]()

---

## 4. Solutions and Best Practices

### Solution 1: Separate Empty Invoker
Isolate post-generation logic into a separate `tracer.invoke()` block. This creates a distinct worker thread, protecting subsequent code from being discarded if an open loop outruns the generation [docs/usage/generate.md:11-27]().

```python
# CORRECT
with model.generate(max_new_tokens=3) as tracer:
    # First invoker - runs the generation steps
    with tracer.invoke("Hello"):
        hidden_steps = list().save()
        for step in tracer.iter[:]:
            hidden_steps.append(model.transformer.h[-1].output)
    
    # Second invoker - runs after the first one finishes
    with tracer.invoke():
        final_logits = model.lm_head.output.save()  # ✅ Works correctly
        result = tracer.result.save()               # ✅ Safe
```

Sources: [docs/usage/generate.md:11-27]()

### Solution 2: Bounded Iteration and `min_new_tokens`
When the step count is fixed, use a bounded slice (`tracer.iter[:N]`) [src/nnsight/intervention/iterator.py:103-109](). Use `min_new_tokens=N` to suppress early EOS truncation if strict iteration counts are required [docs/usage/generate.md:57-58]().

#### Diagram: Bounded Generation Flow to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL1["EnsureExactStepCount"]
    end

    subgraph CodeEntitySpace
        CE1["TransformersModel"]
        CE2["Iterations"]
        CE3["Interleaver"]
    end

    NL1 --> CE1
    CE1 --> CE2
    CE2 --> CE3
```
Sources: [src/nnsight/intervention/iterator.py:103-145](), [docs/usage/generate.md:57-58]()

### Solution 3: Handling Out-of-Order Reads in Iteration
Within an iteration loop, modules must still be read in forward-pass order. An out-of-order read or write can bind to the *next* step instead of raising an `OutOfOrderError` [docs/usage/generate.md:105](). This is because the `Mediator`'s `iteration` pointer is advanced, and the request might match a later occurrence.

For example, in a backward pass, gradients flow in reverse-forward order. Requesting a gradient for an earlier-forward tensor before a later one will raise an `OutOfOrderError` [src/nnsight/intervention/interleaver.py:17-18](), [tests/test_interleaving.py:130-131](). This principle extends to iteration: ensure that within each step of `tracer.iter`, you access modules and operations in the order they would naturally appear in the forward pass.

Sources: [docs/usage/generate.md:105](), [src/nnsight/intervention/interleaver.py:17-18](), [tests/test_interleaving.py:130-131]()

---

# Page: Values, Types, and .save()

# Values, Types, and .save()

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/access-and-modify.md](docs/usage/access-and-modify.md)
- [docs/usage/iteration.md](docs/usage/iteration.md)
- [docs/usage/save.md](docs/usage/save.md)
- [docs/usage/scan.md](docs/usage/scan.md)
- [docs/usage/trace.md](docs/usage/trace.md)
- [tests/test_saving.py](tests/test_saving.py)

</details>



## Purpose and Scope

This page explains which values survive a tracing context, when to use `nnsight.save(...)` or `.save()`, how saved values behave under `model.scan()`, and common type and lifetime surprises. It covers traces, scans, generation, nested contexts, and remote execution. [docs/usage/save.md:9-13]()

Sources: [docs/usage/save.md:9-13]()

---

## The Deferred Execution Timeline and Value Lifetimes

Values assigned in a tracing context do not automatically become available after the context exits. Mark values that must leave the context with `nnsight.save(value)` or `value.save()`; values used only inside the context do not need saving. An unsaved local can raise `NameError` or `UnboundLocalError` after exit. [docs/usage/save.md:11-13]()

The execution path below connects that user-facing rule to the documented trace and scan APIs. The provided materials establish the save behavior and trace boundaries; they do not specify the internal storage or garbage-collection implementation. [docs/usage/save.md:9-13]() [docs/usage/trace.md:9-11]() [docs/usage/scan.md:9-11]()

**Diagram: Trace and Scan Value Lifetimes**

```mermaid
flowchart LR
    User["User enters a tracing context"] --> Context["model.trace() / model.scan() / model.generate()"]
    Context --> Body["Values are read and used inside the context"]
    Body --> Mark["nnsight.save(value) / value.save()"]
    Body --> Exit["Context exits"]
    Mark --> Returned["Saved, bound values are available after exit"]
    Exit --> Filter["Unsaved locals do not escape as returned locals"]
    Filter --> Missing["Later access may raise NameError or UnboundLocalError"]
```

Sources: [docs/usage/save.md:9-13]() [docs/usage/trace.md:9-11]() [docs/usage/scan.md:9-11]()

### Choosing what to save

| Situation | What to do |
|---|---|
| Use a value only within the tracing body | Do not save it. [docs/usage/save.md:11-11]() |
| Read a value after the context exits | Save it inside the context and bind the result to a name. [docs/usage/save.md:11-13]() [docs/usage/save.md:88-88]() |
| Collect values across steps or layers | Save the container, then append or assign raw values into it. [docs/usage/save.md:51-68]() |
| Need an independent pre-modification tensor | Clone before saving; otherwise the saved tensor can alias the live value. [docs/usage/save.md:92-92]() [docs/usage/access-and-modify.md:99-108]() |
| Run a scan and need metadata outside it | Save the metadata with `nnsight.save(...)`; a saved fake tensor remains fake. [docs/usage/scan.md:11-11]() [docs/usage/scan.md:69-71]() |

Sources: [docs/usage/save.md:11-13]() [docs/usage/save.md:51-68]() [docs/usage/save.md:88-92]() [docs/usage/access-and-modify.md:99-108]() [docs/usage/scan.md:11-11]() [docs/usage/scan.md:69-71]()

---

## The `.save()` Mechanism, Globals, and PyMount

`nnsight.save(value)` and `value.save()` mark a value to return from the enclosing context, and both return the original object unchanged. Prefer the function form: the method form depends on a C extension that mounts `.save()` onto Python objects, whereas the function form does not. For plain Python values such as integers, lists, and dictionaries, use `nnsight.save(...)`. [docs/usage/save.md:30-32]() [tests/test_saving.py:34-40]() [tests/test_saving.py:109-125]()

A save must happen inside a tracing context. Calling either form outside a trace raises `ValueError`; it is not a no-op. [docs/usage/save.md:34-49]() [tests/test_saving.py:42-46]() [tests/test_saving.py:121-125]()

**Diagram: Save API Mapped to User-Visible Behavior**

```mermaid
flowchart TD
    Context["model.trace() / model.scan() / model.generate() / other tracing context"] --> Function["nnsight.save(value)"]
    Context --> Method["value.save()"]
    Function --> Same["Returns the same object"]
    Method --> Same
    Function --> Marked["Marks value for return from enclosing context"]
    Method --> Marked
    Marked --> Bound["Bind saved result to a variable"]
    Bound --> Outside["Use variable after context exit"]
    OutsideTrace["Save called outside a trace"] --> Error["ValueError"]
    Method --> Mount["Method form requires the .save() C-extension mount"]
    Function --> NoMount["Function form does not require the mount"]
```

Sources: [docs/usage/save.md:11-13]() [docs/usage/save.md:30-49]() [tests/test_saving.py:34-46]() [tests/test_saving.py:109-125]()

### Bind the value you intend to return

Save the expression whose result you want outside the context. `save()` returns its argument unchanged: saving `x` and then computing a new product does not save that product. Instead, save the product itself. A bare save call without assigning the saved value to a name may not return it under a usable variable name; this matters especially when reading results from vLLM, remote, or serve execution. [docs/usage/save.md:30-30]() [docs/usage/save.md:88-88]()

Saving a tuple and unpacking it in the same assignment does not give the unpacked names a saved binding. Save the tuple to a name inside the context, then unpack it outside. [docs/usage/save.md:90-90]()

Sources: [docs/usage/save.md:30-30]() [docs/usage/save.md:88-90]()

### Containers, nested contexts, and remote execution

To collect values in a list or dictionary across steps, save the container itself inside the context and put raw values into it. Saving each element does not substitute for saving the container; an unsaved container does not escape as a returned local. A comprehension follows the same rule: save the resulting container. [docs/usage/save.md:51-68]()

Nested contexts have a boundary-specific rule: values from an inner trace can be used in the outer context without an inner save, but only values saved by the outermost context reach the user. The documentation notes an exception for VLLM, where each trace is its own request. [docs/usage/save.md:89-89]() [tests/test_saving.py:79-107]()

For remote traces, saved values are the values the backend ships back; unsaved values are computed remotely and discarded. Moving tensors to CPU before saving can reduce transfer size. [docs/usage/save.md:82-84]()

Sources: [docs/usage/save.md:51-68]() [docs/usage/save.md:82-89]() [tests/test_saving.py:79-107]()

---

## FakeTensor Behavior under Scan

`model.scan(input)` runs the traced forward under PyTorch `FakeTensorMode`: tensors carry shape and dtype but no data, kernels do not run, and the model is not dispatched. A scan can help inspect activation shapes or catch some indexing and shape errors without loading weights. Values that must leave the scan still need saving; use `nnsight.save(...)` for metadata such as integers. [docs/usage/scan.md:9-11]() [docs/usage/scan.md:19-29]()

A saved fake tensor remains a fake tensor after the scan. Shape-oriented operations can continue to produce fake values; converting data-dependent values to real numbers can fail. In particular, `.item()` can produce a symbolic value, and converting that value to a real number can raise `GuardOnDataDependentSymNode`. Branch on shapes and dtypes, not fake tensor contents. [docs/usage/scan.md:49-69]()

**Diagram: Scan and Trace Types Mapped to Their APIs**

```mermaid
flowchart LR
    Scan["model.scan(input)"] --> FakeMode["FakeTensorMode"]
    FakeMode --> Fake["FakeTensor: shape and dtype, no data"]
    Fake --> Symbolic["Content-dependent numeric conversion may fail"]
    Fake --> SaveFake["Saved value remains a FakeTensor"]
    Trace["model.trace(input)"] --> Forward["Real model forward"]
    Forward --> Tensor["Runtime tensor with real data"]
    Tensor --> SaveReal["Saved value is available after context"]
    Metadata["Shape / dtype metadata"] --> SaveFunction["nnsight.save(metadata)"]
```

Sources: [docs/usage/scan.md:9-11]() [docs/usage/scan.md:49-71]() [docs/usage/save.md:11-13]()

### What a passing scan does not prove

An undispatched model has weights on `meta`; scan activations report `device='meta'`. Consequently, a scan can allow a real CPU tensor to combine with a fake tensor even when the corresponding real trace would fail because of a device mismatch. Scanning a dispatched model can catch a mismatch as `FakeTensorDeviceMismatchError`, but an undispatched scan may not. Derive a tensor’s device from the activation it will be combined with. [docs/usage/scan.md:33-47]()

Fake values cannot validate value-dependent branches. Converting symbolic results to a real number, or branching on fake tensor contents, may raise `GuardOnDataDependentSymNode`. Some operations also lack a fake/meta kernel and can fail during scan despite working with real tensors. [docs/usage/scan.md:49-67]() [docs/usage/scan.md:73-75]()

Sources: [docs/usage/scan.md:33-47]() [docs/usage/scan.md:49-67]() [docs/usage/scan.md:73-75]()

---

## Type Surprises and Common Pitfalls

### Values are runtime objects, but scan values are fake

During a traced run, `.output`, `.input`, and `.inputs` expose runtime module values; reading them outside interleaving raises `ValueError`. A scan uses fake tensors instead of real activation data, so a saved scan result should not be treated as an ordinary tensor containing computed values. [docs/usage/access-and-modify.md:11-19]() [docs/usage/scan.md:69-71]()

Sources: [docs/usage/access-and-modify.md:11-19]() [docs/usage/scan.md:69-71]()

### Unsaved names do not escape

An assignment inside a tracing context is not by itself a guarantee that the name will be available afterward. Save values that cross the context boundary; otherwise, later access can raise `NameError` or `UnboundLocalError`. Tests also verify that an unsaved local is not pushed into the surrounding frame’s locals mapping. [docs/usage/save.md:11-13]() [tests/test_saving.py:48-67]()

Sources: [docs/usage/save.md:11-13]() [tests/test_saving.py:48-67]()

### Saving does not clone

A saved tensor aliases the live tensor. If that tensor is modified in place later, the saved value reflects the modification. Clone the tensor before saving when the saved value must remain isolated from later writes. In-place edits mutate the storage the forward holds; replacement with a new object has different semantics. [docs/usage/save.md:92-92]() [docs/usage/access-and-modify.md:49-64]() [docs/usage/access-and-modify.md:99-108]()

Sources: [docs/usage/save.md:92-92]() [docs/usage/access-and-modify.md:49-64]() [docs/usage/access-and-modify.md:99-108]()

### Saving a value does not guarantee the computation is differentiable

Replacing an activation with a tensor that has no connection to the original value can cut the autograd graph. Depending on whether other paths bypass the replaced module, gradient reads may fail or return a gradient missing that module’s path. Build replacements from the original value or modify it in place when preserving the graph is required. [docs/usage/access-and-modify.md:56-64]()

Sources: [docs/usage/access-and-modify.md:56-64]()

---

# Page: Setup, Backend, and Integration Errors

# Setup, Backend, and Integration Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/batching-not-implemented.md](docs/errors/batching-not-implemented.md)
- [docs/errors/cannot-access-outside-interleaving.md](docs/errors/cannot-access-outside-interleaving.md)
- [docs/errors/debug-mode.md](docs/errors/debug-mode.md)
- [docs/errors/invoke-during-execution.md](docs/errors/invoke-during-execution.md)
- [docs/errors/save-outside-trace.md](docs/errors/save-outside-trace.md)
- [docs/errors/with-block-not-found.md](docs/errors/with-block-not-found.md)
- [docs/reference/migrating-to-0.8.md](docs/reference/migrating-to-0.8.md)
- [src/nnsight/intervention/errors.py](src/nnsight/intervention/errors.py)

</details>



This page covers setup failures, tracing exceptions, backend limitations, batching errors, and third-party integration gotchas encountered when initializing traces, accessing module states, configuring batching, or working with custom model wrappers in NNsight.

## 1. Tracing Entry and Source Errors (`WithBlockNotFoundError`)

When initializing a trace, NNsight attempts to capture the source code of the calling frame to compile the `with` block body. If the tracer is not used as a context manager, if source code cannot be retrieved (e.g., when running scripts piped via stdin), or if line numbers desynchronize due to runtime code generation, NNsight raises `WithBlockNotFoundError` or validation errors (`ValueError`) during `Tracer.__enter__`.

```mermaid
flowchart TD
  UserEnters["UserEntersWithModelTrace"] --> Capture["Tracer.capture()"]
  Capture --> CheckSource["Tracer.source(filename)"]
  CheckSource -->|No Source or Stdin| RaiseNotFound["raise WithBlockNotFoundError"]
  CheckSource -->|Valid Source| Parse["Tracer.parse()"]
  Parse -->|No With Statement| RaiseNotFound2["raise WithBlockNotFoundError"]
  Parse -->|Found With Block| SkipContext["skip_context()"]
  SkipContext --> CheckBodyLine["BodyStartsOnSameLine"]
  CheckBodyLine -->|Yes| RaiseValue["raise ValueError('own line')"]
  CheckBodyLine -->|No| CheckTry["FirstStatementIsTry"]
  CheckTry -->|Yes| RaiseValueTry["raise ValueError('cannot start with try')"]
  CheckTry -->|No| Success["CompileAndArmInterleaving"]

  style UserEnters stroke-width:2px
  style RaiseNotFound stroke-width:2px
  style Success stroke-width:2px
```
*Figure 1: Tracing capture flow bridging natural language descriptions to code entities in `src/nnsight/tracing/tracer.py`.*

Sources: [src/nnsight/tracing/tracer.py:48-150](), [docs/errors/with-block-not-found.md:1-110]()

---

## 2. Interleaving and State Access Errors (`CannotAccessOutsideInterleaving` and `SaveOutsideTrace`)

### Access Outside Interleaving
Envoy properties such as `.output`, `.input`, `.inputs`, and `.source` require an active interleaver context. When read or written outside of a live trace block, `Mediator.current` returns `None`, and the property accessor raises a `ValueError` rather than an `AttributeError` to avoid masking attribute errors. This is explicitly checked by `Interleaver.validate_interleaving()` [src/nnsight/intervention/interleaver.py:83-85]().

### Save Outside Trace
Calling `.save()` or `nnsight.save()` outside a running trace block triggers a safeguard check in `save()` [src/nnsight/tracing/tracer.py:30-32](), raising a `ValueError` because saving only applies to values returned from a `with model.trace(...):` block. This behavior was changed in version 0.8; previously, `save()` would silently do nothing [docs/reference/migrating-to-0.8.md:40]().

```mermaid
graph LR
  NL1["AccessingEnvoyOutputOutsideTrace"] --- CE1["ValueError: Cannot access outside of interleaving"]
  NL2["CallingSaveOutsideTrace"] --- CE2["ValueError: save() was called outside a trace"]
  NL3["InvokingModelDuringExecution"] --- CE3["ValueError: Cannot invoke while the model is already running"]

  CE1 --> Code1["src/nnsight/intervention/interleaver.py"]
  CE2 --> Code2["src/nnsight/tracing/tracer.py"]
  CE3 --> Code3["src/nnsight/intervention/tracer.py"]

  style NL1 stroke-width:2px
  style CE1 stroke-width:2px
```
*Figure 2: Mapping user exceptions to underlying validation checks in `src/nnsight/intervention/interleaver.py` and `src/nnsight/tracing/tracer.py`.*

Sources: [src/nnsight/intervention/interleaver.py:83](), [src/nnsight/tracing/tracer.py:1-40](), [docs/errors/cannot-access-outside-interleaving.md:1-57](), [docs/errors/save-outside-trace.md:1-55](), [docs/reference/migrating-to-0.8.md:40]()

---

## 3. Invocation and Execution Sequencing Errors

`Invoker.__init__` inspects `tracer.envoy.interleaver.interleaving`. If execution is already underway, constructing a new `tracer.invoke(...)` raises `ValueError("Cannot invoke while the model is already running.")` [src/nnsight/intervention/tracer.py:200-202](). This error manifests when nesting invokes inside an active invoke body or opening an invoke during iteration loops.

Sources: [src/nnsight/intervention/tracer.py:1-30](), [docs/errors/invoke-during-execution.md:1-61]()

---

## 4. Batching and Model Capability Errors (`NotImplementedError`)

When multiple `tracer.invoke(...)` blocks are defined under a trace, NNsight aggregates inputs via `Envoy._batch` and `Batcher.assemble`. If a model class (such as a raw `NNsight(module)`) does not override `_batch`, invoking multiple inputs raises `NotImplementedError` [src/nnsight/intervention/envoy.py:30-50](). In contrast, `TransformersModel` implements automated padding and batch concatenation out of the box.

```mermaid
graph TD
    A[User calls tracer.invoke() multiple times] --> B{Model class has custom _batch()?}
    B -- Yes --> C[Inputs are batched by model's _batch()]
    B -- No --> D[Default Envoy._batch() is used]
    D --> E{Number of invokes > 1?}
    E -- Yes --> F[raise NotImplementedError: NNsight does not support batching multiple invokes]
    E -- No --> G[Single invoke passes through]

    style F stroke-width:2px
```
*Figure 3: Flowchart for batching logic and `NotImplementedError` in `Envoy._batch`.*

Sources: [src/nnsight/intervention/batching.py:1-170](), [src/nnsight/intervention/envoy.py:30-50](), [docs/errors/batching-not-implemented.md:1-54]()

---

## 5. Third-Party Integration and Wrapper Gotchas

- **Model Aliases**: `LanguageModel` and `VisionLanguageModel` issue an `NNsightDeprecationWarning` (a subclass of `FutureWarning`) and point developers to `TransformersModel` [docs/reference/migrating-to-0.8.md:25-28]().
- **Submodule Source Access**: `.source` cannot drill directly into a submodule call (e.g. `self.c_proj(x)`), raising `SourceNotAvailable` and requiring access directly on the target submodule envoy.
- **Auxiliary Modules**: Modules like LoRA adapters or SAEs attached at runtime require `module(x, hook=True)` so that submodules are observable by the trace framework.
- **vLLM Integration**: Sampling parameters (`temperature`, `top_p`, etc.) must be passed to `trace`/`invoke` rather than constructor calls, interacting directly with `model.logits` and `model.samples`.
- **Deferred Errors in Drivers**: When using a deferring driver like vLLM, worker exceptions are recorded and re-raised at the client as a `RuntimeError`. The message of this `RuntimeError` starts with the original exception's type name and message, followed by the intervention traceback. This means that `except` blocks should match on the message string rather than the exception class [src/nnsight/intervention/errors.py:50-62](), [docs/errors/debug-mode.md:80-90]().

Sources: [docs/reference/migrating-to-0.8.md:25-28](), [src/nnsight/intervention/errors.py:50-62](), [docs/errors/debug-mode.md:80-90]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [docs/developing/extending.md](docs/developing/extending.md)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/usage/index.md](docs/usage/index.md)
- [setup.py](setup.py)
- [tests/test_chat.py](tests/test_chat.py)
- [tests/test_chunked_tasks.py](tests/test_chunked_tasks.py)

</details>





This page provides an overview of contribution workflows, test suites, build pipelines, and release management for the NNsight project. As a parent page, it offers a high-level summary of development practices and links to detailed child pages for specific procedures.

For developer setup and contribution workflows, see [Project Setup and Contributing](#14.1). For details on the test suite, see [Testing](#14.2). For release and CI/CD pipelines, see [CI/CD and Publishing](#14.3). For release history and deprecation tracking, see [Version History and Deprecations](#14.4).

Sources: [docs/developing/contributing.md:1-16]()

---

## Development Architecture and Code Entities

The following diagram bridges system development components to their underlying code entities within the repository layout.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Setup["ProjectSetupAndCExtension"]
        TestRunner["TestSuiteAndHarnesses"]
        CICD["CICDWorkflows"]
        Releases["ReleaseManagementAndDeprecations"]
    end
    
    subgraph "CodeEntitySpace"
        CExt["src/nnsight/_c/"]
        PyProject["pyproject.toml"]
        Tests["tests/"]
        Gloo["tests/tp/ & tests/vllm/"]
        Actions[".github/workflows/"]
        Deprecations["src/nnsight/modeling/language.py"]
    end
    
    Setup --> CExt
    Setup --> PyProject
    TestRunner --> Tests
    TestRunner --> Gloo
    CICD --> Actions
    Releases --> Deprecations

    style Setup fill:none
    style TestRunner fill:none
    style CICD fill:none
    style Releases fill:none
    style CExt fill:none
    style PyProject fill:none
    style Tests fill:none
    style Gloo fill:none
    style Actions fill:none
    style Deprecations fill:none
```

Sources: [docs/developing/contributing.md:1-80]()

---

## Contribution and Testing Lifecycle

The following diagram bridges testing and contribution tasks to their corresponding files and directories in the repository.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        StyleCheck["HouseStyleCheck"]
        OfflineTest["OfflineCpuTestSuite"]
        ModuleTest["TargetedModuleTests"]
    end
    
    subgraph "CodeEntitySpace"
        StyleDoc["STYLE.md"]
        PytestRoot["tests/"]
        SubTests["tests/test_tracing.py"]
    end
    
    StyleCheck --> StyleDoc
    OfflineTest --> PytestRoot
    ModuleTest --> SubTests

    style StyleCheck fill:none
    style OfflineTest fill:none
    style ModuleTest fill:none
    style StyleDoc fill:none
    style PytestRoot fill:none
    style SubTests fill:none
```

Sources: [docs/developing/contributing.md:17-103]()

---

## Project Setup and Contributing

Setting up a development environment requires a Python 3.10+ installation [docs/developing/contributing.md:10-10], PyTorch [docs/developing/contributing.md:11-11], and Git with a C compiler for the optional `.save()` mount extension [docs/developing/contributing.md:12-14]. Developers clone the repository and install the package in editable mode with development extras using `pip install -e ".[dev]"` [docs/developing/contributing.md:17-23]. This command includes the test toolchain (pytest) and extra runtimes like `diffusers`, `pillow`, and `accelerate` [docs/developing/contributing.md:25-27]. The optional C extension located in `src/nnsight/_c/` provides performance optimizations for `.save()` operations, with a graceful fallback to `nnsight.save(value)` if compilation fails [setup.py:1-7].

Code contributions should adhere to the house style guidelines detailed in `STYLE.md` [docs/developing/contributing.md:94-98]. Pull requests are submitted against the `dev` branch, and commit messages should follow an `area: summary` format (e.g., `tracing: ...`, `docs: ...`) [docs/developing/contributing.md:111-113].

For details, see [Project Setup and Contributing](#14.1).

Sources: [docs/developing/contributing.md:8-29](), [docs/developing/contributing.md:94-98](), [docs/developing/contributing.md:111-113](), [setup.py:1-7]()

---

## Testing

The test suite is organized within the `tests/` directory [docs/developing/testing.md:1-1], with subdirectories for specific functionalities like `tests/vllm/` and `tests/tp/` [docs/developing/testing.md:1-1]. Tests are executed using `pytest` [docs/developing/testing.md:1-1]. Many tests download small models from the HuggingFace Hub on first run, which are then cached [docs/developing/testing.md:1-1]. CPU-only runs are supported by setting `CUDA_VISIBLE_DEVICES=""` and ignoring GPU-dependent tests like those in `tests/vllm/` [docs/developing/testing.md:1-1]. The `diffusers` tests use `pytest.importorskip("diffusers")` to skip cleanly if the dependency is not installed [docs/developing/testing.md:1-1].

The GitHub Actions workflow for tests (`.github/workflows/python-app.yml`) runs the test suite on CPU across Python versions 3.10, 3.12, and 3.14 [.github/workflows/python-app.yml:23-24]. It caches HuggingFace models to speed up subsequent runs [.github/workflows/python-app.yml:36-42]. The workflow explicitly ignores the `tests/vllm` suite as it requires a GPU [.github/workflows/python-app.yml:60-60]. The `tests/tp` directory, which includes `test_cpu_gloo.py`, is no longer ignored, allowing CPU-based tensor parallelism tests to run [.github/workflows/python-app.yml:62-65].

For details, see [Testing](#14.2).

Sources: [docs/developing/testing.md:1-1](), [.github/workflows/python-app.yml:23-24](), [.github/workflows/python-app.yml:36-42](), [.github/workflows/python-app.yml:60-60](), [.github/workflows/python-app.yml:62-65]()

---

## CI/CD and Publishing

CI/CD automation is managed through GitHub Actions workflows, which are defined in the `.github/workflows/` directory. These workflows are triggered on every pull request and on pushes to the `main` and `dev` branches [.github/workflows/python-app.yml:9-9]. They perform validation, linting, and testing checks across various Python environments. Automated package publishing to PyPI is handled upon the creation of git release tags. Packaging configuration is managed via `pyproject.toml`.

For details, see [CI/CD and Publishing](#14.3).

Sources: [.github/workflows/python-app.yml:9-9]()

---

## Version History and Deprecations

NNsight maintains a deprecation policy to ensure backward compatibility. Deprecated classes and aliases, such as `LanguageModel` and `VisionLanguageModel` (which are deprecated aliases for `TransformersModel` [docs/developing/contributing.md:74-75]), are located in `src/nnsight/modeling/language.py` and `src/nnsight/modeling/vlm.py` respectively. These deprecated entities emit `NNsightDeprecationWarning` notifications to inform users of upcoming changes. Release notes track all breaking changes, API additions, and bug fixes, providing a comprehensive history of the project's evolution.

For details, see [Version History and Deprecations](#14.4).

Sources: [docs/developing/contributing.md:74-75]()

---

# Page: Project Setup and Contributing

# Project Setup and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [STYLE.md](STYLE.md)
- [docs/concepts/index.md](docs/concepts/index.md)
- [docs/developing/batching-internals.md](docs/developing/batching-internals.md)
- [docs/developing/contributing.md](docs/developing/contributing.md)
- [docs/developing/extending-envoy.md](docs/developing/extending-envoy.md)
- [docs/errors/index.md](docs/errors/index.md)
- [docs/index.md](docs/index.md)
- [docs/reference/index.md](docs/reference/index.md)
- [src/nnsight/modeling/vllm/registration.py](src/nnsight/modeling/vllm/registration.py)
- [src/nnsight/modeling/vllm/serve/backend.py](src/nnsight/modeling/vllm/serve/backend.py)
- [src/nnsight/modeling/vllm/serve/http.py](src/nnsight/modeling/vllm/serve/http.py)
- [tests/vllm/test_serve.py](tests/vllm/test_serve.py)

</details>



This page covers establishing a local development environment for NNsight, building the optional `py_mount` C extension, adhering to the repository's house style (`STYLE.md`), and following the contribution workflow.

Sources: [CONTRIBUTING.md:1-124](), [docs/developing/contributing.md:1-123]()

---

## Project Layout

NNsight follows the `src`-layout convention, isolating package sources from the repository root to prevent accidental imports of uninstalled code during development.

```text
nnsight/
├── pyproject.toml          # Project metadata and dependencies
├── setup.py                # C extension registration (py_mount)
├── src/
│   └── nnsight/
│       ├── __init__.py
│       ├── _c/             # C extension source and initialization
│       ├── intervention/   # Tracing, Batching, Serialization, Interleaver
│       ├── modeling/       # Model wrappers (Transformers, Diffusion, VLLM)
│       ├── schema/         # CONFIG and request/response schemas
│       └── util.py         # Utilities
└── tests/                  # Test suite
```

Sources: [CONTRIBUTING.md:54-80]()

---

## Build System and C Extension

NNsight uses `pyproject.toml` for metadata and dependency management, while `setup.py` registers and compiles the optional C extension `py_mount`. This extension provides low-level access to modify `PyBaseObject_Type`, enabling methods like `.save()` to be mounted directly onto base Python objects.

### Build and C Extension Compilation Pipeline

```mermaid
graph TB
    subgraph "Build_Configuration"
        pyproj["pyproject.toml"]
        setup["setup.py"]
        ext_def["Extension('nnsight._c.py_mount')"]
    end
    
    subgraph "Build_Tools"
        setuptools["setuptools.build_meta"]
        scm["setuptools_scm"]
    end
    
    subgraph "Build_Artifacts"
        extension["nnsight._c.py_mount"]
        version["src/nnsight/_version.py"]
    end
    
    pyproj --> setuptools
    pyproj --> scm
    scm --> version
    setup --> ext_def
    ext_def --> setuptools
    setuptools --> extension
```

Sources: [CONTRIBUTING.md:12-14](), [CONTRIBUTING.md:58-58]()

### Code Entity Space Mapping: `py_mount` C Extension

```mermaid
graph TD
    subgraph "Code_Entity_Space_C"
        mount_func["mount_function"]
        unmount_func["unmount_function"]
        mounted_array["mounted_functions"]
        py_init["PyInit_py_mount"]
        get_dict_c["get_dict"]
    end

    subgraph "Code_Entity_Space_Python"
        py_mount_mod["nnsight._c.py_mount"]
        mount_api["nnsight._c.mount"]
    end

    py_init -->|defines| py_mount_mod
    py_mount_mod -->|exports| mount_func
    py_mount_mod -->|exports| unmount_func
    mount_func -->|calls| get_dict_c
    get_dict_c -->|accesses| PyBaseObject["PyBaseObject_Type"]
    mount_func -->|stores_in| mounted_array
    mount_api -->|calls| mount_func
```

Sources: [CONTRIBUTING.md:58-58]()

---

## Development Environment Setup

To contribute to NNsight, clone the repository and install it in editable mode with development extras (`[dev]`).

### Prerequisites
- Python 3.10+ [CONTRIBUTING.md:10-10]()
- PyTorch [CONTRIBUTING.md:11-11]()
- Git, and a C compiler for the optional `py_mount` extension [CONTRIBUTING.md:12-14]()

### Installation Steps

```bash
git clone https://github.com/<your-username>/nnsight.git
cd nnsight
pip install -e ".[dev]"
```

Sources: [CONTRIBUTING.md:17-23]()

Verification can be performed by running a local trace test without downloading large models:

```bash
pytest tests/test_tracing.py -q
```

Sources: [CONTRIBUTING.md:31-35]()

---

## Code Style and House Rules (`STYLE.md`)

NNsight maintains strict coding standards defined in `STYLE.md`. Contributors must follow these design tenets:

- **Comment *why*, never *what*.** Delete comments that merely paraphrase code. Document greenlet/weakref lifetimes, handoff ordering, autograd aliasing, and serialization boundaries [STYLE.md:24-27]().
- **Three-layer documentation.** Module docstrings teach core concepts; function docstrings state contracts and reasoning; inline comments explain implementation constraints [STYLE.md:21-27]().
- **Layer in one direction.** Dependency and import structures strictly flow as `tracing → intervention → modeling`. Submodules never import from higher layers or the root package [STYLE.md:88-93]().
- **One word, one meaning.** Vocabulary terms such as `swap`, `narrow`, `widen`, and `controller` have exact, non-overloaded definitions [STYLE.md:49-64]().
- **Modern typing.** Use `from __future__ import annotations`, and prefer native union syntax (`X | None`) over legacy typing aliases (`Optional`, `List`) [docs/developing/contributing.md:38-41]().

Sources: [STYLE.md:1-136](), [docs/developing/contributing.md:17-45]()

---

## Contribution Workflow

### Branching and Commits
- Base pull requests on `dev`; `main` is the release branch [docs/developing/contributing.md:46-48]().
- Commit subjects follow the format `area: lowercase imperative summary` (e.g., `tracing: add mark() for out-of-trace saves`) [docs/developing/contributing.md:53-56]().

### Pre-PR Routine
Before opening a pull request, run the offline CPU test suite:

```bash
CUDA_VISIBLE_DEVICES="" python -m pytest tests/ --ignore=tests/vllm --ignore=tests/tp
```

Drop `--ignore=tests/tp` on transformers >= 5.19 [docs/developing/contributing.md:73-82]().

Sources: [docs/developing/contributing.md:46-106]()

---

## Updating Documentation

Documentation changes must accompany code changes in the same pull request [docs/developing/contributing.md:107-109](). Follow these guidelines:
- **One topic, one home.** Put new material on the page that owns the topic and link to it from elsewhere [docs/developing/contributing.md:112-115]().
- **Compact.** State the rule, show one example, and stop [docs/developing/contributing.md:116-117]().
- **Nothing environment-specific.** Avoid personal paths, machine names, or specific deployment details [docs/developing/contributing.md:118-119]().

Sources: [docs/developing/contributing.md:107-123]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/adding-a-new-runtime.md](docs/developing/adding-a-new-runtime.md)
- [docs/developing/architecture-overview.md](docs/developing/architecture-overview.md)
- [docs/developing/serialization.md](docs/developing/serialization.md)
- [docs/developing/testing.md](docs/developing/testing.md)
- [src/nnsight/modeling/diffusion.py](src/nnsight/modeling/diffusion.py)
- [src/nnsight/modeling/tp/envoys.py](src/nnsight/modeling/tp/envoys.py)
- [src/nnsight/modeling/vlm.py](src/nnsight/modeling/vlm.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/performance/README.md](tests/performance/README.md)
- [tests/test_deprecations.py](tests/test_deprecations.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)
- [tests/tp/test_cpu_gloo.py](tests/tp/test_cpu_gloo.py)
- [tests/tp/test_real_model.py](tests/tp/test_real_model.py)
- [tests/tp/test_sharded_tracing.py](tests/tp/test_sharded_tracing.py)
- [tests/tp/worker.py](tests/tp/worker.py)

</details>



## Purpose and Scope

This page documents the test suite for `nnsight` located in `tests/`. It covers test organization across directories (`tests/`, `tests/vllm`, `tests/tp`, `tests/performance`), fixtures defined in `conftest.py`, running subsets via `pytest`, the CPU gloo tensor-parallel test harness, the optional `nnsight._c.py_mount` C extension, and the interleaving pipeline performance benchmarks.

Sources: [docs/developing/testing.md]()

---

## Test Organization and Scope

The test suite structure mirrors the source package layout, adhering to the principle that individual test files target specific concepts or modules [docs/developing/testing.md:13-16](). The suite is partitioned into four primary subtrees:
- **`tests/`**: Core units and integrations, covering tracing, envoys, interleaving, serialization, modeling backends, and task-specific model pipelines (`test_chat.py`, `test_chunked_tasks.py`, `test_language.py`, etc.) [docs/developing/testing.md:13-16]().
- **`tests/vllm/`**: vLLM runtime integration tests, exercising synchronization, parallel workers, MoE batching, and async engines [tests/vllm/redteam_repros.py:1-5]().
- **`tests/tp/`**: Tensor-parallelism rules, sharded tracing, fragments, and cross-rank consistency [tests/tp/test_cpu_gloo.py:1-13]().
- **`tests/performance/`**: Interleaving pipeline micro-benchmarks that isolate pipeline overhead from model computation [tests/performance/README.md:1-6]().

```mermaid
graph TD
    subgraph "Natural Language Space" ["User Test Invocation"]
        NL_PYTEST["Run Offline Test Suite"]
    end

    subgraph "Code Entity Space" ["Test Modules and Framework"]
        PYTEST["pytest tests/ -q --ignore=tests/vllm [.github/workflows/python-app.yml:70-70]()"]
        IGNORE_VLLM["--ignore=tests/vllm [.github/workflows/python-app.yml:70-70]()"]
        CONFTEST["tests/conftest.py [docs/developing/testing.md:56-59]()"]
        CORE_TESTS["tests/test_*.py [docs/developing/testing.md:13-16]()"]
        TP_TESTS["tests/tp/test_*.py"]
        VLLM_TESTS["tests/vllm/test_*.py"]
        PERF_TESTS["tests/performance/interleave_bench.py"]
    end

    NL_PYTEST --> PYTEST
    PYTEST --> IGNORE_VLLM
    PYTEST --> CONFTEST
    CONFTEST --> CORE_TESTS
    CONFTEST --> TP_TESTS
    CONFTEST --> VLLM_TESTS
    CONFTEST --> PERF_TESTS
```
*Figure 1: Test execution routing from pytest CLI flags to conftest fixtures and target test modules.*

Sources: [.github/workflows/python-app.yml](), [docs/developing/testing.md](), [tests/vllm/redteam_repros.py](), [tests/tp/test_cpu_gloo.py](), [tests/performance/README.md]()

---

## Running the Suite and Subsets

To execute the offline test suite locally, configure the environment library paths and invoke `pytest` with appropriate ignores for hardware-dependent or version-locked subtrees [docs/developing/testing.md:20-25]():

```bash
export LD_LIBRARY_PATH="$CONDA_PREFIX/lib:$LD_LIBRARY_PATH"
CUDA_VISIBLE_DEVICES="" python -m pytest tests/ --ignore=tests/vllm
```
The `tests/tp` directory is no longer ignored by default in CI, as `test_cpu_gloo.py` provides a CPU-only harness, and GPU tests within `tests/tp` skip themselves if insufficient GPUs are present [tests/tp/test_sharded_tracing.py:40-43](), [.github/workflows/python-app.yml:61-65]().

### Environment Variables and Subsets
- **`LD_LIBRARY_PATH`**: Ensures shared objects for PyTorch and the compiled C extension (`nnsight._c.py_mount`) resolve correctly [docs/developing/testing.md:14-16]().
- **`CUDA_VISIBLE_DEVICES=""`**: Forces CPU execution for determinism and hardware independence [docs/developing/testing.md:27-28](). This is also used in the CI workflow [.github/workflows/python-app.yml:68-68]().
- **`--ignore=tests/vllm`**: Bypasses vLLM tests which require an active GPU and the `vllm` package [docs/developing/testing.md:29-30](). This is explicitly used in the CI workflow [.github/workflows/python-app.yml:70-70]().

Subsets can be selected via standard pytest selectors:
```bash
python -m pytest tests/test_source.py -q                 # Run a single file
python -m pytest tests/test_language.py -k generation    # Run tests matching expression
python -m pytest tests/test_saving.py -x                 # Stop on first failure
```

Sources: [.github/workflows/python-app.yml](), [docs/developing/testing.md](), [tests/tp/test_sharded_tracing.py:40-43]()

---

## The C Extension (`.save()` Mount)

`obj.save()` is a method dynamically mounted onto Python's base `object` type by the optional `nnsight._c.py_mount` C extension (`src/nnsight/_c/py_mount.c`), compiled via `setup.py` [setup.py:9-19](), [docs/developing/testing.md:74-77]().

- **Fallback Mechanism**: If no C compiler is present during installation, setuptools silently skips the extension, and `.save()` becomes unavailable on base objects [docs/developing/testing.md:76-77](). In this case, `nnsight.save(obj)` remains fully functional [docs/developing/testing.md:76-77]().
- **Test Guarding**: Tests asserting method form are skipped if the extension is absent:
  ```python
  @pytest.mark.skipif(not save_mounted, reason="C .save() mount not built/enabled")
  ```
  [docs/developing/testing.md:80-82]()

Sources: [setup.py](), [docs/developing/testing.md]()

---

## Tensor Parallelism and the CPU Gloo Harness

`tests/tp/test_cpu_gloo.py` provides a cross-rank test harness that validates tensor-parallel layouts on CPU using PyTorch's `gloo` distributed backend [tests/tp/test_cpu_gloo.py:1-13](). Because HuggingFace transformers tensor parallelism utilizes `DeviceMesh`, the CPU branch allows verifying sharded weights, style transforms, and `nnsight` gather/re-split logic without requiring multi-GPU hardware [tests/tp/test_cpu_gloo.py:1-13](). The worker script `tests/tp/worker.py` is used by both the CPU gloo tests and the GPU tests in `tests/tp/test_sharded_tracing.py` [tests/tp/worker.py:1-15]().

```mermaid
graph TD
    subgraph "Natural Language Space" ["Cross-Rank CPU Test Simulation"]
        NL_HARNESS["Execute Tensor Parallelism on CPU with Gloo"]
    end

    subgraph "Code Entity Space" ["Tensor Parallel Harness Entities"]
        RUN_FN["_run(tp=2, out=str) [tests/tp/test_cpu_gloo.py:70-71]()"]
        WORKER_SCRIPT["tests/tp/worker.py"]
        MAIN_FN["worker.main() [tests/tp/worker.py:69-70]()"]
        INIT_DIST["torch.distributed.run [tests/tp/test_cpu_gloo.py:88-92]()"]
        BUILD_MODEL["worker.build() [tests/tp/worker.py:31-31]()"]
        TP_FRAGMENTS["nnsight.modeling.tp.TPFragments [src/nnsight/modeling/tp/__init__.py:19-19]()"]
        FIXTURE["runs() fixture [tests/tp/test_cpu_gloo.py:112-113]()"]
        ASSERTIONS["test_the_ranks_agree() [tests/tp/test_cpu_gloo.py:136-137]()"]
    end

    NL_HARNESS --> RUN_FN
    RUN_FN --> INIT_DIST
    INIT_DIST --> WORKER_SCRIPT
    WORKER_SCRIPT --> MAIN_FN
    MAIN_FN --> BUILD_MODEL
    BUILD_MODEL --> TP_FRAGMENTS
    TP_FRAGMENTS --> FIXTURE
    FIXTURE --> ASSERTIONS
```
*Figure 2: Execution flow of the CPU gloo tensor-parallelism harness.*

Sources: [tests/tp/test_cpu_gloo.py](), [tests/tp/worker.py](), [src/nnsight/modeling/tp/__init__.py:19-19]()

---

## Performance Benchmarks

The `tests/performance/` directory contains micro-benchmarks (`interleave_bench.py`) designed to measure the overhead of the `nnsight` tracing pipeline independently of actual model compute [tests/performance/README.md:1-6]().

### Benchmark Categories
- **`baseline_forward`**: Measures the raw module forward pass without tracing (the scheduling floor) [tests/performance/README.md:33-35]().
- **`capture_warm`**: Measures interleave setup, teardown, and forward execution for a pre-captured block [tests/performance/README.md:36-36]().
- **`capture_cold`**: Clears the capture cache on each iteration to measure source parsing and compilation overhead [tests/performance/README.md:37-37]().
- **`invoke_scaling[k]`**: Measures marginal cost per additional `tracer.invoke()` scope [tests/performance/README.md:38-38]().
- **`intervention_scaling[n]`**: Measures marginal cost per saved activation value (parking workers and serving values) [tests/performance/README.md:39-39]().
- **`read_output_warm` vs `read_source_warm`**: Isolates operation-level `.source` overhead inside forward passes [tests/performance/README.md:40-40]().

```mermaid
graph TD
    subgraph "Natural Language Space" ["Performance Measurement"]
        NL_BENCHMARK["Measure NNsight Pipeline Overhead"]
    end

    subgraph "Code Entity Space" ["Performance Benchmarking Tools"]
        INTERLEAVE_BENCH["tests/performance/interleave_bench.py [tests/performance/README.md:9-9]()"]
        COMPARE_SCRIPT["tests/performance/compare.py [tests/performance/README.md:11-11]()"]
        NN_NN_SIGHT["nnsight.NNsight"]
        BENCH_CATEGORIES["Benchmark Categories"]
        BASELINE["baseline_forward"]
        CAPTURE_WARM["capture_warm"]
        CAPTURE_COLD["capture_cold"]
        INVOKE_SCALING["invoke_scaling[k]"]
        INTERVENTION_SCALING["intervention_scaling[n]"]
        READ_SOURCE_OVERHEAD["read_output_warm vs read_source_warm"]
    end

    NL_BENCHMARK --> INTERLEAVE_BENCH
    INTERLEAVE_BENCH --> NN_NN_SIGHT
    INTERLEAVE_BENCH --> BENCH_CATEGORIES
    BENCH_CATEGORIES --> BASELINE
    BENCH_CATEGORIES --> CAPTURE_WARM
    BENCH_CATEGORIES --> CAPTURE_COLD
    BENCH_CATEGORIES --> INVOKE_SCALING
    BENCH_CATEGORIES --> INTERVENTION_SCALING
    BENCH_CATEGORIES --> READ_SOURCE_OVERHEAD
    INTERLEAVE_BENCH -- "Generates JSON" --> COMPARE_SCRIPT
```
*Figure 3: Overview of the performance benchmarking process and categories.*

Sources: [tests/performance/README.md]()

---

## Test Map

The following table summarizes the test modules in `tests/` and their coverage areas:

| File | Scope / Coverage |
|---|---|
| `test_tracing.py` | Block capture, AST parsing, compilation, `Info`, cache, traceback surgery [docs/developing/testing.md:108-110]() |
| `test_interleaving.py` | `Mediator`, `Interleaver`, controller, envoy access/editing, iteration, `.save()` mount [docs/developing/testing.md:111-111]() |
| `test_envoy.py` | Envoy tree, attribute passthrough, repr, setattr, rename, device, out-of-interleaving errors [docs/developing/testing.md:112-112]() |
| `test_source.py` | `.source` listing, capture, inputs, editing, skip, install, recursive drill-in [docs/developing/testing.md:113-113]() |
| `test_batching.py` | Invokers, trace/generate batching, multi-invoke skip, barriers, invoke scope [docs/developing/testing.md:114-114]() |
| `test_backward.py` | `with tensor.backward():` gradient access and manipulation [docs/developing/testing.md:115-115]() |
| `test_saving.py` | `save()` / `.save()` function and method forms, nested saves, thread safety [docs/developing/testing.md:116-116]() |
| `test_editing.py` | `model.edit(...)`, edit-with-attachment, edit serialization [docs/developing/testing.md:117-117]() |
| `test_serialization.py` | Source-based dumps/loads, lambdas, recursion, local env, `remote="local"` simulation [docs/developing/testing.md:118-118]() |
| `test_remote_backend.py` | `AsyncRemoteBackend` websocket status stream consumption [docs/developing/testing.md:119-119]() |
| `test_ndif.py` | `nnsight.ndif` helpers (register, status, env comparison, `pull_env`) offline [docs/developing/testing.md:120-120]() |
| `test_modeling.py` | Meta device, loadable, scan, import path, remotable, remote env, construction [docs/developing/testing.md:121-121]() |
| `test_language.py` | `TransformersModel` (GPT-2) generation, activation edits, gradients, ad-hoc modules [docs/developing/testing.md:122-122]() |
| `test_encoder.py` | Encoder tasks (fill-mask, text-classification), padding, `pipe` [docs/developing/testing.md:123-123]() |
| `test_encoder_decoder.py` | Encoder-decoder models (BART) padding on the right [docs/developing/testing.md:124-124]() |
| `test_pretokenized.py` | Pretokenized inputs keep the model inputs a tokenizer produced [docs/developing/testing.md:125-125]() |
| `test_vision.py` | Image-classification pipeline and `pipe` execution [docs/developing/testing.md:126-126]() |
| `test_vlm.py` | Vision-language models and legacy aliases [docs/developing/testing.md:127-127]() |
| `test_chat.py` | Chat-formatted input parsing, role/content messages, chat templates [tests/test_chat.py:1-7]() |
| `test_chunked_tasks.py` | Chunked task pipelines (token-classification, zero-shot), row mapping [tests/test_chunked_tasks.py:1-22]() |
| `test_diffusion.py` | `DiffusionModel` (tiny stable-diffusion) and CFG batch layouts [docs/developing/testing.md:129-129]() |
| `test_config.py` | Config precedence, Colab userdata fallback, `set_default_api_key` [docs/developing/testing.md:130-130]() |
| `test_deprecations.py` | `NNsightDeprecationWarning` for deprecated classes like `VisionLanguageModel` [tests/test_deprecations.py:1-10]() |

Sources: [docs/developing/testing.md](), [tests/test_chat.py:1-7](), [tests/test_chunked_tasks.py:1-22](), [tests/test_deprecations.py:1-10]()

---

# Page: CI/CD and Publishing

# CI/CD and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.gitignore](.gitignore)
- [context7.json](context7.json)
- [setup.py](setup.py)
- [tests/test_chat.py](tests/test_chat.py)
- [tests/test_chunked_tasks.py](tests/test_chunked_tasks.py)

</details>





## Purpose and Scope

This document details the continuous integration (CI) and publishing infrastructure for the `nnsight` library. It covers GitHub Actions workflows for automated testing and PyPI publishing, packaging configuration via `pyproject.toml`, dynamic versioning with `setuptools_scm`, optional C extension integration (`py_mount`), and Context7 metadata configuration.

For information about setting up a local development environment, see page 14.1. For details on test organization and execution, see page 14.2.

## Overview

The `nnsight` repository utilizes GitHub Actions workflows to ensure code quality through automated test execution and to automate package publishing via PyPI trusted publishing.

| Workflow | File | Trigger | Purpose |
|:---|:---|:---|:---|
| **Tests** | `.github/workflows/python-app.yml` | `push` to `main`/`dev`, `pull_request` | Installs the package and runs the test suite on CPU across multiple Python versions. |
| **Publish to PyPI** | `.github/workflows/publish.yml` | Release (`published`), Workflow Dispatch | Builds source distributions and multi-platform wheels using `cibuildwheel`, then publishes to PyPI via OIDC. |

**Sources:** [.github/workflows/python-app.yml:1-11](), [.github/workflows/publish.yml:1-7]()

## Automated Testing (CI)

The CI environment executes tests across designated event triggers. Due to headless runner constraints, execution defaults to CPU environments and isolates hardware-dependent suites.

### Environment and Matrix Strategy
The `Tests` workflow runs on `ubuntu-latest` and uses a strategy matrix to test against Python versions `3.10`, `3.12`, and `3.14` [.github/workflows/python-app.yml:17-23]().
It caches HuggingFace models to speed up subsequent runs [.github/workflows/python-app.yml:36-42]().
Dependencies, including the `dev` extra group, are installed via pip [.github/workflows/python-app.yml:43-47]().
A specific step installs `librosa` for Python 3.12 only, as `numba` (a `librosa` dependency) might trail new Python releases, preventing it from being a universal `dev` extra [.github/workflows/python-app.yml:49-56](). This is relevant for tasks like `any-to-any` pipelines that might require audio modalities [tests/test_chat.py:98-99]().

### Execution Rules
Tests are run using `pytest tests/ -q --ignore=tests/vllm` [.github/workflows/python-app.yml:66-70]().
The `CUDA_VISIBLE_DEVICES` environment variable is set to an empty string to ensure CPU-only execution, as runners typically lack GPUs [.github/workflows/python-app.yml:68]().
The `tests/vllm` suite is explicitly ignored because it requires a GPU and the `vllm` extra [.github/workflows/python-app.yml:60]().
The `tests/tp` directory is no longer ignored; its GPU tests skip themselves if no GPU is present, and `test_cpu_gloo.py` runs on CPU to cover tensor parallelism layout logic [.github/workflows/python-app.yml:61-65]().
Some tests involve "chunked tasks" where a single input is split into multiple encodings, each becoming a row in the forward pass. The CI ensures these are handled correctly, including scenarios where an edit applies to all chunks [tests/test_chunked_tasks.py:85-92]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["PushToMainDevOrPullRequest"] --> B["TriggerGitHubActionsTests"]
        C["RunTestSuiteOnCPU"] --> D["VerifyCoreLogicAndCPUTP"]
    end

    subgraph "Code_Entity_Space"
        E[".github/workflows/python-app.yml"] --> F["Set_up_Python[3.10, 3.12, 3.14]"]
        F --> G["Cache_HuggingFace_models"]
        G --> H["pip install .[dev]"]
        H --> I["Install_audio_extras (Python 3.12 only)"]
        I --> J["pytest tests/ -q --ignore=tests/vllm"]
        J --> K["tests/tp/test_cpu_gloo.py"]
    end
```

**Sources:** [.github/workflows/python-app.yml:1-70](), [tests/test_chat.py:98-99](), [tests/test_chunked_tasks.py:85-92]()

## Packaging via pyproject.toml

Project packaging, metadata, dependencies, and optional feature sets are defined in `pyproject.toml`.

### Core Packaging & Dependencies
* **Build System**: Uses `setuptools>=64` and `setuptools-scm>=8` with the `setuptools.build_meta` build backend.
* **Dynamic Versioning**: Package version is derived dynamically from git tags using `setuptools_scm`, with a fallback version (`0.8.0`) configured for unbuilt trees.
* **Core Dependencies**: Runtime requirements include `torch`, `greenlet`, `pydantic`, `pyyaml`, `cloudpickle`, `transformers`, `huggingface-hub`, `websocket-client`, `zstandard`, `httpx`, and `tqdm`.
* **Optional Extras**: Optional dependency groups are defined for `dev`, `vllm`, and `serve` (which bundles `vllm`, `fastapi`, and `uvicorn`).
* **Console Scripts**: Entrypoints are registered for `nnsight` and `nnsight-serve`.

### Optional C Extension and Mounts
The package supports an optional performance C extension (`nnsight._c.py_mount`) that mounts `.save()` directly onto Python's base `object` class [setup.py:1-7]().
The `setup.py` script is solely responsible for building this extension [setup.py:9-19]().
It is marked as `optional=True`, so a failed build results in a warning rather than a hard error, allowing `nnsight` to fall back to `nnsight.save(value)` [setup.py:16]().
The compiled extension file `src/nnsight/_c/*.so` is ignored by Git [.gitignore:2]().

**Sources:** [setup.py:1-19](), [.gitignore:2]()

## Publishing Infrastructure

The publishing pipeline automates cross-platform wheel generation and secure distribution to PyPI.

### Build and Release Workflow
1. **Wheel Building**: The `build_wheels` job runs on `ubuntu-latest`, `windows-latest`, and `macos-latest` using `cibuildwheel` version `4.1.1`. It skips PyPy and musllinux builds via `CIBW_SKIP` environment variable [.github/workflows/publish.yml:13-39]().
2. **Source Distribution**: The `build_sdist` job builds a source distribution tarball via `python -m build --sdist` on `ubuntu-latest` [.github/workflows/publish.yml:46-67]().
3. **Publishing**: The `publish` job runs on `ubuntu-latest` and depends on the successful completion of `build_wheels` and `build_sdist`. It uses GitHub's Trusted Publishing mechanism with PyPI, leveraging OIDC (`id-token: write`) for authentication. The `pypa/gh-action-pypi-publish` action is used, pinned to a specific commit for stability [.github/workflows/publish.yml:74-99]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["TriggerReleaseTagOrManualDispatch"] --> B["BuildWheelsAndSourceDistributions"]
        C["AuthenticateViaOIDC"] --> D["UploadToPyPIRepository"]
    end

    subgraph "Code_Entity_Space"
        E[".github/workflows/publish.yml"] --> F["build_wheels"]
        E --> G["build_sdist"]
        F --> H["cibuildwheel --output-dir dist"]
        G --> I["python -m build --sdist"]
        J["publish"] --> K["actions/download-artifact@v4 (merge_multiple)"]
        K --> L["pypa/gh-action-pypi-publish@v1.14.2"]
    end
```

**Sources:** [.github/workflows/publish.yml:1-99]()

## Context7 Metadata

The repository includes metadata configuration for Context7 integration, mapping documentation endpoints and public repository references [context7.json:1-4]().

*   **URL**: `https://context7.com/ndif-team/nnsight` [context7.json:2]()
*   **Public Key**: `pk_DusPgnNwZoY76K4lQACbz` [context7.json:3]()

**Sources:** [context7.json:1-4]()

---

# Page: Version History and Deprecations

# Version History and Deprecations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/batching-not-implemented.md](docs/errors/batching-not-implemented.md)
- [docs/errors/cannot-access-outside-interleaving.md](docs/errors/cannot-access-outside-interleaving.md)
- [docs/errors/debug-mode.md](docs/errors/debug-mode.md)
- [docs/errors/invoke-during-execution.md](docs/errors/invoke-during-execution.md)
- [docs/errors/save-outside-trace.md](docs/errors/save-outside-trace.md)
- [docs/errors/with-block-not-found.md](docs/errors/with-block-not-found.md)
- [docs/reference/migrating-to-0.8.md](docs/reference/migrating-to-0.8.md)
- [pyproject.toml](pyproject.toml)
- [src/nnsight/__init__.py](src/nnsight/__init__.py)
- [src/nnsight/modeling/diffusion.py](src/nnsight/modeling/diffusion.py)
- [src/nnsight/modeling/vlm.py](src/nnsight/modeling/vlm.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_deprecations.py](tests/test_deprecations.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)

</details>



This page documents release notes, architectural version histories, breaking changes, and NNsight's deprecation mechanism (`NNsightDeprecationWarning`, lazy module imports, and deprecated aliases like `LanguageModel` and `VisionLanguageModel`).

---

## 1. Release Notes and Major Architectural Versions

### Version 0.8 — The Pipeline Rewrite

Version 0.8 represents a ground-up architectural rewrite of NNsight's execution, tracing, and intervention engine [docs/reference/migrating-to-0.8.md:9]().

**Key Architectural Changes:**
1.  **Greenlet Interleaving**: Intervention code and model forwards run in cooperative, single-threaded coroutines via `greenlet`, replacing OS worker threads. The worker/model event protocol is managed via the `Event` enum.
2.  **Model Classes Refresh**: `TransformersModel` is the primary HuggingFace wrapper backed by `transformers.pipeline`. `DiffusionModel` wraps `diffusers` pipelines [src/nnsight/modeling/diffusion.py:49-90](), and `VLLM` handles vLLM runtime integration. `LanguageModel` and `VisionLanguageModel` are deprecated thin wrappers that delegate to `TransformersModel` [src/nnsight/modeling/vlm.py:33-54]().
3.  **`generate` vs `pipe`**: `model.generate(...)` generates through the model and returns token IDs on `tracer.result`, using the checkpoint's own `generation_config` [docs/reference/migrating-to-0.8.md:35-36](). `model.pipe(...)` runs the task pipeline and returns its records (decoded text, labels) [docs/reference/migrating-to-0.8.md:36-37]().
4.  **Guarded `.save()`**: Calling `nnsight.save(x)` or `x.save()` outside an active trace context now raises `ValueError` instead of being a silent no-op [docs/reference/migrating-to-0.8.md:38]().
5.  **Iteration Model**: Target occurrences are handled via `tracer.iter[...]` or `tracer.all()` (with loop forms like `for step in tracer.iter[...]`) [docs/reference/migrating-to-0.8.md:41]().

```mermaid
graph TD
    subgraph "Code Entity Space: Execution v0.8"
        ModelFWd["TransformersModel.forward()"]
        Greenlet["Interleaver/Mediator Worker"]
        EventProtocol["Event Protocol: VALUE / SWAP / SKIP / BARRIER"]
        ModelFWd -->|Yields Control| Greenlet
        Greenlet -->|Resumes| ModelFWd
    end
```
Sources: [docs/reference/migrating-to-0.8.md:35-37](), [docs/reference/migrating-to-0.8.md:38](), [docs/reference/migrating-to-0.8.md:41](), [src/nnsight/modeling/diffusion.py:49-90](), [src/nnsight/modeling/vlm.py:33-54]()

### Version 0.7.0 — Lazy Hooks and Performance

Version 0.7.0 introduced a lazy, one-shot hook system and expanded serving capabilities.
-   **Lazy Hook System**: Eliminated permanent forward hooks on wrapped modules; hooks are registered on-demand and self-remove after firing.
-   **`nnsight-serve`**: A FastAPI and vLLM-backed serving utility CLI for hosting persistent, intervention-capable model endpoints [pyproject.toml:77]().
-   **`eproperty` API**: Public descriptor for creating custom hookable attributes on `Envoy` instances.

Sources: [pyproject.toml:77]()

### Version 0.6.0 — Source Serialization and vLLM Expansion

Version 0.6.0 focused on remote execution reliability and runtime scaling.
-   **Source Serialization**: Serializes custom functions and local/editable packages by value using `cloudpickle` integration so remote NDIF servers can rebuild them dynamically [pyproject.toml:33]().
-   **vLLM Integration**: Added tensor parallelism (`VLLMBatcher`), Ray multi-node executors, and async streaming backends.

Sources: [pyproject.toml:33]()

---

## 2. The Deprecation Mechanism

To ensure that library users notice deprecated constructs regardless of where their calling code resides (such as inside helper packages, imported modules, or Jupyter notebooks), NNsight implements a custom deprecation architecture [src/nnsight/__init__.py:33-54]().

### `NNsightDeprecationWarning`

Python's default warning filter configuration ignores `DeprecationWarning` categories unless they originate directly from `__main__` [src/nnsight/__init__.py:33-54](). To bypass this limitation, NNsight defines all deprecation warnings under `NNsightDeprecationWarning`, which subclasses `FutureWarning` instead [src/nnsight/__init__.py:33-54]().

`FutureWarning` is specifically intended by Python for deprecations directed at library *users* rather than internal developers, and it is displayed by default across all module import depths [src/nnsight/__init__.py:33-54]().

```mermaid
graph TD
    subgraph "Code Entity Space: Warning Visibility Flow"
        CallSite["User Call Site<br/>(e.g., user_script.py)"] --> WarningClass["NNsightDeprecationWarning<br/>(Subclasses FutureWarning)"]
        WarningClass --> PythonDefaultFilter["Default Python Filter<br/>(Always Visible)"]
        PythonDefaultFilter --> UserStderr["Output to User Stderr"]
    end
```
Sources: [src/nnsight/__init__.py:33-54]()

Users can selectively silence NNsight deprecations in their scripts without affecting other libraries by filtering on the custom warning category [src/nnsight/__init__.py:46-48]():

```python
import warnings
import nnsight

warnings.filterwarnings("ignore", category=nnsight.NNsightDeprecationWarning)
```

Sources: [src/nnsight/__init__.py:46-48]()

---

## 3. Deprecated Aliases and API Inventory

The following table catalogs active deprecations in NNsight, their associated warning message patterns, and their recommended replacements.

| Deprecated Entity | Warning Match / Message Pattern | Recommended Replacement | Source Reference |
|-------------------|--------------------------------|-------------------------|------------------|
| `LanguageModel(repo_id)` | `LanguageModel is deprecated; use TransformersModel(repo_id, task='text-generation') instead.` | `TransformersModel(repo_id, task="text-generation")` | [src/nnsight/modeling/vlm.py:30]() |
| `VisionLanguageModel(repo_id)` | `VisionLanguageModel is deprecated; use TransformersModel(repo_id, task='image-text-to-text') instead.` | `TransformersModel(repo_id, task="image-text-to-text")` | [src/nnsight/modeling/vlm.py:33-54]() |
| `model.iter` | `model.iter is deprecated; use tracer.iter instead.` | `tracer.iter[...]` | [docs/reference/migrating-to-0.8.md:29]() |
| `model.all()` | `model.all() is deprecated; use tracer.all() instead.` | `tracer.all()` | [docs/reference/migrating-to-0.8.md:30]() |
| `with tracer.iter[...]:` | `The with tracer.iter[...] block form is deprecated; use for step in tracer.iter[...] instead.` | `for step in tracer.iter[...]:` | [docs/reference/migrating-to-0.8.md:31]() |
| `model.generator.output` | `model.generator.output is deprecated; use tracer.result instead.` | `tracer.result` | [docs/reference/migrating-to-0.8.md:32]() |
| `nnsight.ndif_status()` | `nnsight.ndif_status() is deprecated; use nnsight.status() instead.` | `nnsight.status()` | [docs/reference/migrating-to-0.8.md:33]() |

Sources: [docs/reference/migrating-to-0.8.md:26-33](), [src/nnsight/modeling/vlm.py:30](), [src/nnsight/modeling/vlm.py:33-54]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/concepts/index.md](docs/concepts/index.md)
- [docs/errors/index.md](docs/errors/index.md)
- [docs/index.md](docs/index.md)
- [docs/models/diffusion-model.md](docs/models/diffusion-model.md)
- [docs/models/index.md](docs/models/index.md)
- [docs/models/language-model.md](docs/models/language-model.md)
- [docs/models/nnsight-base.md](docs/models/nnsight-base.md)
- [docs/models/vision-language-model.md](docs/models/vision-language-model.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [docs/reference/index.md](docs/reference/index.md)
- [src/nnsight/intervention/envoy.py](src/nnsight/intervention/envoy.py)
- [src/nnsight/intervention/interleaver.py](src/nnsight/intervention/interleaver.py)
- [src/nnsight/modeling/base.py](src/nnsight/modeling/base.py)
- [src/nnsight/modeling/language.py](src/nnsight/modeling/language.py)
- [src/nnsight/modeling/mixins/loadable.py](src/nnsight/modeling/mixins/loadable.py)
- [src/nnsight/modeling/mixins/meta.py](src/nnsight/modeling/mixins/meta.py)

</details>



This page provides full technical definitions, architecture roles, and code pointers for codebase-specific terms, abbreviations, and domain concepts used throughout the `nnsight` library. It serves as an exhaustive reference for understanding the internal mechanics of the tracing, interleaving, batching, and remote execution systems.

---

## 1. Core System Entities & Proxies

### Envoy
A proxy class (`Envoy`) defined in `src/nnsight/intervention/envoy.py` that wraps a `torch.nn.Module` to mirror its submodule tree and expose its internal state (`input`, `output`, gradients) during a model run [src/nnsight/intervention/envoy.py:1-132](). Envoys intercept module boundaries and communicate with the shared `Interleaver` to coordinate deferred intervention code.

### Loadable
A mixin/base class (`Loadable`) defined in `src/nnsight/modeling/mixins/loadable.py` that handles model loading states, weights instantiation, and device placement (`dispatch=True` vs lazy meta builds) [src/nnsight/modeling/mixins/loadable.py:30-50](). It provides `_wrap` for already-instantiated modules and `_load` for building modules from arguments like repo IDs [src/nnsight/modeling/mixins/loadable.py:51-66]().

### Remotable
A serialization and execution trait (`Remotable`) defined in `src/nnsight/modeling/mixins/remotable.py` allowing model wrappers and associated states to be dispatched over network boundaries to remote backends.

### SourceEnvoy / OperationEnvoy
Specialized envoy wrappers created during source tracing (`.source`) that represent individual Python operations and statements inside a module's `forward` pass, rather than just module boundaries.

### eproperty
A descriptor class (`eproperty`) defined in `src/nnsight/intervention/eproperty.py` that defines hookable attributes on `Envoy` and model instances (e.g., `.output`, `.input`, `.inputs`, `tracer.result`) [src/nnsight/intervention/envoy.py:68](). Reading an `eproperty` issues a blocking request to the interleaver; assignment issues a `SWAP` event [src/nnsight/intervention/interleaver.py:69]().

Sources: [src/nnsight/intervention/envoy.py:1-132](), [src/nnsight/intervention/interleaver.py:69](), [src/nnsight/modeling/mixins/loadable.py:30-66]()

---

## 2. Execution, Interleaving, and Flow Control

### Interleaver
The model-side driver component (`Interleaver`) defined in `src/nnsight/intervention/interleaver.py` that instruments PyTorch modules with forward pre/post hooks, tracks active worker greenlets (`Mediator`), and handles runtime activation offerings via `handle()` [src/nnsight/intervention/interleaver.py:25-31](). It manages the mapping of module IDs to `Envoy` instances and installs controllers on modules [src/nnsight/intervention/envoy.py:155-161]().

### Mediator
A per-block execution controller (`Mediator`) defined in `src/nnsight/intervention/interleaver.py` that runs user intervention code inside a dedicated cooperative greenlet ("worker"), parking whenever it waits for an activation or barrier [src/nnsight/intervention/interleaver.py:118-134](). It holds at most one pending event at a time [src/nnsight/intervention/interleaver.py:33]().

### greenlet
A cooperative, single-threaded coroutine library (`greenlet`) used by NNsight to interleave intervention code with the model forward pass without OS thread overhead or locks [src/nnsight/intervention/interleaver.py:10-11](). Each `Mediator` runs in its own greenlet [src/nnsight/intervention/interleaver.py:122]().

### Event types (VALUE / SWAP / SKIP / BARRIER)
An enumeration (`Event`) defined in `src/nnsight/intervention/interleaver.py` defining what a parked worker is requesting from the model execution context:
* `VALUE`: Read an activation at a given location [src/nnsight/intervention/interleaver.py:68]().
* `SWAP`: Replace an activation value at a given location [src/nnsight/intervention/interleaver.py:69]().
* `SKIP`: Bypass a gated module execution entirely using a replacement value [src/nnsight/intervention/interleaver.py:70]().
* `BARRIER`: Synchronize execution across multiple concurrent invoke blocks without depending on a model location [src/nnsight/intervention/interleaver.py:71]().

### Pending
A named tuple (`Pending`) defined in `src/nnsight/intervention/interleaver.py` recording the exact state a worker is parked on, combining an `Event`, an optional provider location string, an occurrence iteration counter, and any associated payload value [src/nnsight/intervention/interleaver.py:73-96]().

### controller forward
The dynamic hook or wrapper installed on every instrumented module by the `Interleaver` [src/nnsight/intervention/envoy.py:160](). This controller intercepts live inputs and outputs, matching them against active worker requests by calling `Interleaver.handle(location, value)` [src/nnsight/intervention/interleaver.py:25-26]().

### deferred execution
The execution model where user code inside a `with model.trace():` block is captured as source/AST and compiled into a deferred function executed *after* the context block exits. This allows interventions to be specified declaratively and then executed in lockstep with the model.

### ExitTracingException
A control-flow exception raised internally when a trace context manager exits, preventing normal execution of the with-block in the main thread while passing the captured AST to the backend.

### BLOCKS
A memoization and caching mechanism used during source parsing and AST transformation of intervention code blocks. The result is memoized by code location.

### OutOfOrderError
An exception (`OutOfOrderError`) defined in `src/nnsight/intervention/interleaver.py` raised when intervention code requests an activation location that the model has already passed or never reached, violating the strict execution order [src/nnsight/intervention/interleaver.py:108-116](). This is thrown into the worker by `Interleaver.check_dangling_mediators` [src/nnsight/intervention/interleaver.py:114]().

Sources: [src/nnsight/intervention/envoy.py:155-161](), [src/nnsight/intervention/interleaver.py:10-134]()

**System Entity & Code Architecture Bridge Diagram**
This diagram bridges natural language system concepts to their concrete code entities in the `nnsight` codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Envoy["Module Proxy (Envoy)"]
        NL_Interleaver["Model Interleaver"]
        NL_Mediator["Worker Greenlet (Mediator)"]
        NL_Event["Runtime Event"]
        NL_OutOfOrder["Execution Order Violation"]
    end

    subgraph "CodeEntitySpace"
        CE_Envoy["Envoy src/nnsight/intervention/envoy.py"]
        CE_Interleaver["Interleaver src/nnsight/intervention/interleaver.py"]
        CE_Mediator["Mediator src/nnsight/intervention/interleaver.py"]
        CE_Event["Event src/nnsight/intervention/interleaver.py"]
        CE_OutOfOrderError["OutOfOrderError src/nnsight/intervention/interleaver.py"]
    end

    NL_Envoy --> CE_Envoy
    NL_Interleaver --> CE_Interleaver
    NL_Mediator --> CE_Mediator
    NL_Event --> CE_Event
    NL_OutOfOrder --> CE_OutOfOrderError
```
Sources: [src/nnsight/intervention/envoy.py:1-132](), [src/nnsight/intervention/interleaver.py:10-134]()

---

## 3. Batching, Tensor Slicing, and Parallelism

### Batcher
A management utility (`Batcher`) defined in `src/nnsight/intervention/batching.py` that combines inputs from multiple `invoke()` contexts into a single batched model forward pass and slices outputs back out per invoke.

### narrow / widen
Core batching helper functions defined in `src/nnsight/intervention/batching.py`: `narrow()` extracts a specific invoke's slice from a batched tensor using a batch group range; `widen()` (or `gather_skip()`) splices modified activations back into the correct rows of the batched tensor.

### Fragments
A tensor-parallelism submodule defined in `src/nnsight/intervention/fragments.py` handling distributed sharding, gathering, and splitting so that user interventions perceive unified, unsharded global tensors across tensor-parallel ranks.

### taps
Diagnostic or caching attachment points on models or runtimes that record intermediate activation states without altering forward control flow. Used in vLLM integration to collect NNsight data.

### slab / token span
Token-level memory layouts used in vLLM execution engines and batchers to track non-contiguous generation sequences and chunked prefill buffers.

### chunked task
An execution unit where long prompts or generation sequences are broken into smaller chunks to fit GPU memory constraints during prefill.

### CFG (Classifier-Free Guidance)
A conditioning technique used in diffusion models where conditional and unconditional forward passes are batched together, managed via diffusion batch layouts. For `DiffusionModel`, each invoke's denoiser view accounts for CFG doubling [docs/models/diffusion-model.md:144]().

Sources: [docs/models/diffusion-model.md:144]()

---

## 4. Tracing, Compilation, and Inspection Modes

### Source tracing
Interception of granular operations inside a module's `forward` method using AST transformation and custom accessors rather than module boundaries [src/nnsight/intervention/envoy.py:8-9]().

### dispatch
The action of loading real model weights onto a computation device. Models initialized with `dispatch=False` remain uninstantiated on the meta device until dispatched [src/nnsight/modeling/mixins/meta.py:147-149](). This is triggered on the first `interleave` that isn't a scan [src/nnsight/modeling/mixins/meta.py:148]().

### meta build
Constructing a model instance entirely from config files on the `meta` device to inspect architecture and shapes without consuming GPU RAM for weights [src/nnsight/modeling/mixins/meta.py:3-8](). The `MetaDevice` context manager forces tensors onto the meta device [src/nnsight/modeling/mixins/meta.py:58-61]().

### scan
A lightweight dry-run mode (`model.scan()`) that validates tensor shapes and intervention logic under `FakeTensorMode` without executing real computation or loading weights [src/nnsight/modeling/mixins/meta.py:19-20]().

### FakeTensorMode
A PyTorch dispatch mode used during scanning to track tensor shapes and devices symbolically without allocating memory. `scan` uses `ScanningTracer` which leverages `FakeTensorMode` [src/nnsight/modeling/mixins/meta.py:39]().

Sources: [src/nnsight/intervention/envoy.py:8-9](), [src/nnsight/modeling/mixins/meta.py:3-149]()

---

## 5. Remote Execution, Serialization, and Serving Runtimes

### NDIF
Neural Network Distributed Inference Framework; the remote infrastructure allowing users to execute `nnsight` traces on large-scale models hosted on remote cluster nodes.

### model key
An identifier string used by remote backends and server instances to route requests to the correct loaded model instance. For `LanguageModel` (deprecated), the task is part of the key [src/nnsight/modeling/language.py:55-58]().

### LocalSimulationBackend
A backend implementation that serializes and deserializes a trace locally in-process to validate payloads and mimic remote execution behavior (`remote="local"`).

### CustomCloudPickler
A specialized pickler subclassing `cloudpickle` that handles source code serialization, ensuring custom local functions, scripts, and registered packages are serialized as source code rather than object references.

### PYMOUNT / py_mount
A configuration option (`CONFIG.APP.PYMOUNT`) and C extension mechanism that mounts local code directories into execution environments so custom helper functions can be shipped dynamically to remote workers.

### nnsight-serve
An HTTP server application built on FastAPI and vLLM that exposes an endpoint for serving intervention-capable inference requests.

### collective RPC
Remote Procedure Call mechanisms used across tensor-parallel workers in vLLM to coordinate weight sharing, activation gathering, and gradient synchronization in distributed settings.

Sources: [src/nnsight/modeling/language.py:55-58]()

**Remote & Serving Architecture Bridge Diagram**
This diagram bridges remote execution concepts to their implementation files and classes.

```mermaid
graph TD
    subgraph "ConceptSpace"
        CS_Remote["Remote Client Backend"]
        CS_Pickler["Source Pickling"]
        CS_Mount["Code Mounting"]
        CS_Serve["HTTP Serving"]
        CS_ModelKey["Model Identifier"]
    end

    subgraph "ImplementationSpace"
        IS_Backend["RemoteBackend src/nnsight/intervention/backends/remote.py"]
        IS_Pickler["CustomCloudPickler src/nnsight/intervention/backends/remote.py"]
        IS_Mount["mount src/nnsight/__init__.py"]
        IS_Serve["serve src/nnsight/server/serve.py"]
        IS_ModelKey["_remoteable_class()._model_key()"]
    end

    CS_Remote --> IS_Backend
    CS_Pickler --> IS_Pickler
    CS_Mount --> IS_Mount
    CS_Serve --> IS_Serve
    CS_ModelKey --> IS_ModelKey
```
Sources: [src/nnsight/modeling/language.py:55-58]()