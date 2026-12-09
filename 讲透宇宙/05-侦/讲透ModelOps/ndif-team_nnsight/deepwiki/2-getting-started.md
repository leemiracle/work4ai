<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 2 Getting Started · fetched 2026-11-28 -->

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

