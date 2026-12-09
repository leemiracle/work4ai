<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 1 Overview · fetched 2026-11-28 -->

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

