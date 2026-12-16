<!-- source: DeepWiki mcp.deepwiki.com · repo google/flax · page 2 Flax Linen API · fetched 2026-11-17 -->

# Flax Linen API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/flax_fundamentals/flax_basics.ipynb](docs/guides/flax_fundamentals/flax_basics.ipynb)
- [docs/guides/flax_fundamentals/flax_basics.md](docs/guides/flax_fundamentals/flax_basics.md)
- [docs/linen_intro.ipynb](docs/linen_intro.ipynb)
- [docs/linen_intro.md](docs/linen_intro.md)
- [docs/quick_start.ipynb](docs/quick_start.ipynb)
- [docs/quick_start.md](docs/quick_start.md)
- [flax/core/axes_scan.py](flax/core/axes_scan.py)
- [flax/core/lift.py](flax/core/lift.py)
- [flax/core/scope.py](flax/core/scope.py)
- [flax/errors.py](flax/errors.py)
- [flax/linen/README.md](flax/linen/README.md)
- [flax/linen/module.py](flax/linen/module.py)
- [flax/linen/transforms.py](flax/linen/transforms.py)
- [tests/core/core_lift_test.py](tests/core/core_lift_test.py)
- [tests/core/core_scope_test.py](tests/core/core_scope_test.py)
- [tests/linen/linen_module_test.py](tests/linen/linen_module_test.py)
- [tests/linen/linen_transforms_test.py](tests/linen/linen_transforms_test.py)

</details>



## Purpose and Scope

The Flax Linen API is the original functional neural network library for JAX, providing an explicit state management approach through `Scope` objects and immutable `Module` definitions [flax/linen/module.py:983-1017](). Released as a comfortable evolution of early Flax APIs [flax/linen/README.md:1-5](), Linen allows users to define neural networks as Python dataclasses that remain stateless at the instance level, delegating all mutable state (parameters, batch statistics, intermediate activations, and PRNG streams) to an external functional core [flax/core/scope.py:15-58]().

This page serves as a high-level parent overview of the Flax Linen subsystem. For deep technical implementations, refer to the child pages:
- Core abstractions and state management: [Module and Scope System](#2.1)
- Built-in layers and combinators: [Neural Network Layers](#2.2)
- State-aware JAX transformations: [Lifted Transformations](#2.3)
- Distributed sharding and axes: [SPMD Parallelism](#2.4)
- Lifecycle hooks and debugging: [Module Lifecycle and Introspection](#2.5)

**Sources:** [flax/linen/module.py:983-1017](), [flax/core/scope.py:15-58](), [flax/linen/README.md:1-5]()

---

## Architecture and Code Entity Mapping

Linen bridges high-level neural network concepts to precise JAX and Flax code entities. The diagram below maps natural language architectural components to their concrete implementation classes and functions across the codebase.

Title: Linen Architectural Entity Mapping
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Concepts"]
        M["Module Definition"]
        S["State Container"]
        T["State-Aware JAX Transform"]
        V["Variable Collections"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ModuleClass["flax.linen.module.Module"]
        ScopeClass["flax.core.scope.Scope"]
        LiftModule["flax.linen.transforms (jit, vmap, scan)"]
        FrozenDictClass["flax.core.frozen_dict.FrozenDict"]
    end

    M --> ModuleClass
    S --> ScopeClass
    T --> LiftModule
    V --> FrozenDictClass
```
**Sources:** [flax/linen/module.py:983-1053](), [flax/core/scope.py:400-477](), [flax/linen/transforms.py:15-65]()

---

## Core Design Philosophy

Linen enforces a strict separation between network structure (defined by subclasses of `flax.linen.module.Module`) and network state (managed as nested dictionaries of arrays via `flax.core.scope.Scope`) [flax/linen/module.py:983-1017](). By externalizing state, forward passes become pure functions wrapped by `init()` and `apply()`, rendering them fully compatible with JAX transformations like `jit`, `vmap`, `grad`, and `scan` [flax/linen/transforms.py:15-24]().

Title: Linen Execution Flow
```mermaid
graph LR
    User["User Code"] -->|Model(features=10).init| Init["flax.linen.module.Module.init()"]
    User -->|Model(features=10).apply| Apply["flax.linen.module.Module.apply()"]
    Init --> ScopeInit["flax.core.scope.Scope (mutable='params')"]
    Apply --> ScopeApply["flax.core.scope.Scope (variables dict)"]
    ScopeInit --> Vars["flax.core.frozen_dict.FrozenDict"]
    Vars --> Apply
```
**Sources:** [flax/linen/module.py:1290-1405](), [flax/core/scope.py:400-480]()

---

## Child Page Overviews

### 2.1 Module and Scope System
The foundation of Linen rests on the `Module` base class (`flax.linen.module.Module`) and the `Scope` class (`flax.core.scope.Scope`) [flax/linen/module.py:983](). A `Module` represents a configured layer or network component, while a `Scope` tracks parameter hierarchies, mutable collections (`params`, `batch_stats`, `intermediates`), and named PRNG sequences (`flax.core.scope.Scope`) [flax/core/scope.py:400-477](). For detailed mechanics of variable creation (`self.param()`, `self.variable()`) and functional core internals, see [Module and Scope System](#2.1).

**Sources:** [flax/linen/module.py:983-1053](), [flax/core/scope.py:400-477]()

### 2.2 Neural Network Layers
Flax provides a comprehensive library of built-in neural network components, including linear layers (`Dense`, `Conv`, `Embed`), normalization layers (`BatchNorm`, `LayerNorm`), attention mechanisms (`MultiHeadAttention`), recurrent cells (`LSTMCell`, `GRUCell`), pooling operations, activation functions, and weight initializers [docs/quick_start.ipynb:109-125](). These layers inherit from `Module` and utilize compact or setup definitions. For a complete catalog of built-in layers and fp8 operations, see [Neural Network Layers](#2.2).

**Sources:** [tests/linen/linen_module_test.py:76-86](), [docs/quick_start.ipynb:109-125]()

### 2.3 Lifted Transformations
Because JAX transformations operate strictly on pure functions, Flax implements **lifted transformations** (`flax.linen.transforms`) to wrap stateful modules [flax/linen/transforms.py:15-24](). Utilities like `nn.jit`, `nn.vmap`, `nn.remat`, and `nn.scan` automatically manage scope splitting, variable collection re-routing, and RNG distribution across batched or scanned axes [tests/linen/linen_transforms_test.py:62-84](). For details on the split/merge mechanism and transformation decorators, see [Lifted Transformations](#2.3).

**Sources:** [flax/linen/transforms.py:15-65](), [tests/linen/linen_transforms_test.py:62-84]()

### 2.4 SPMD Parallelism
For multi-device and distributed training, Linen integrates with JAX's Single Program, Multiple Data (SPMD) infrastructure [flax/core/axes_scan.py:15-58](). It provides logical axis rules via `with_logical_constraint`, automated sharding annotation helpers, and the `AxisMetadata` system to partition parameter collections across TPU/GPU mesh topologies [tests/linen/linen_transforms_test.py:28](). For sharding syntax and axis rules, see [SPMD Parallelism](#2.4).

**Sources:** [flax/core/axes_scan.py:15-58](), [tests/linen/linen_transforms_test.py:28]()

### 2.5 Module Lifecycle and Introspection
Linen modules follow a structured lifecycle: definition via dataclass attributes, optional initialization in `setup()` or inline execution under `@compact`, instantiation via `init()`, and execution via `apply()` [flax/linen/README.md:1-8](). Furthermore, Flax offers introspection tools such as `Module.tabulate()` to inspect layer shapes, parameter counts, and FLOPs prior to execution [docs/quick_start.ipynb:132-135](). For lifecycle specifications and summary utilities, see [Module Lifecycle and Introspection](#2.5).

**Sources:** [flax/linen/module.py:477-502](), [docs/quick_start.ipynb:132-135]()

---

