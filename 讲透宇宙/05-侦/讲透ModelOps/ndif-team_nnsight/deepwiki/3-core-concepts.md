<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 3 Core Concepts · fetched 2026-11-28 -->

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

