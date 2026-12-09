<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 10 Implementation Details · fetched 2026-11-28 -->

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

