# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs_nnx/guides/index.rst](docs_nnx/guides/index.rst)
- [docs_nnx/index.rst](docs_nnx/index.rst)
- [docs_nnx/key_concepts.ipynb](docs_nnx/key_concepts.ipynb)
- [docs_nnx/key_concepts.md](docs_nnx/key_concepts.md)
- [docs_nnx/migrating/nnx_010_to_nnx_011.rst](docs_nnx/migrating/nnx_010_to_nnx_011.rst)
- [docs_nnx/nnx_glossary.rst](docs_nnx/nnx_glossary.rst)
- [docs_nnx/why.rst](docs_nnx/why.rst)
- [examples/README.md](examples/README.md)
- [flax/__init__.py](flax/__init__.py)
- [flax/testing/__init__.py](flax/testing/__init__.py)
- [flax/testing/benchmark.py](flax/testing/benchmark.py)
- [flax/training/__init__.py](flax/training/__init__.py)
- [flax/version.py](flax/version.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to Flax, a neural network library and ecosystem designed for JAX. It covers the library's design philosophy, its dual-API architecture (Linen and NNX), core capabilities, and system organization. 

As a parent page, this overview outlines the high-level concepts and links to detailed child pages for specific architectural and structural topics:
- **High-Level Architecture**: For details on the overall system architecture, shared infrastructure, and framework integrations, see [High-Level Architecture](#1.1).
- **API Selection & Migration**: For a detailed comparison between Linen and NNX, state management philosophies, and migration guidance, see [Linen vs NNX: Choosing an API](#1.2).
- **Documentation Layout**: For details on the documentation tree, Sphinx configurations, guides, and API reference generation, see [Documentation and Guides Layout](#1.3).

For detailed information about specific functional subsystems, see:
- **Linen API details**: [Flax Linen API](#2)
- **NNX API details**: [Flax NNX API](#3)
- **Training utilities**: [Training Infrastructure](#4)
- **Core data structures**: [Core Utilities](#5)
- **Practical examples**: [Example Training Loops](#6)

Sources: [README.md:1-172](), [docs/index.rst:1-329]()

---

## What is Flax

Flax is a high-performance neural network library and ecosystem for JAX designed for **flexibility**. Released initially in 2020 as Flax Linen by engineers at Google Brain, Flax introduced a second API called Flax NNX in 2024 to provide Python-native reference semantics alongside the original functional API.

Flax enables researchers to:
- Build neural networks using either functional (`flax.linen`) or object-oriented (`flax.nnx`) programming paradigms
- Leverage JAX's transformations (`jit`, `vmap`, `grad`, `pmap`) seamlessly with stateful models
- Fork and modify training loops directly rather than adding features to a monolithic framework
- Scale from single-device prototypes to multi-host distributed training

The library is used by major projects including Gemini, Imagen, Scenic, Big Vision, Hugging Face, and hundreds of other open-source and internal Google projects.

**Current version**: `0.12.9` (defined in [flax/version.py:16]())

Sources: [README.md:5-56](), [docs/index.rst:17-35](), [flax/version.py:16]()

---

## Design Philosophy

Flax follows several core design principles:

| Principle | Description | Implementation |
|-----------|-------------|----------------|
| **Flexibility** | Modify training by forking examples, not framework features | Loose coupling between components |
| **Safety** | Immutability and explicit state management reduce JAX-related bugs | `flax.linen.Module` with separated state |
| **Power** | Full access to JAX transformations | Lifted transforms: `nn.jit`, `nn.vmap`, `nn.scan` |
| **Composability** | Mix functional and OO styles | Bridge layer between Linen and NNX |
| **Explicitness** | No hidden state or magic | Explicit `init()`/`apply()` in Linen, graph operations in NNX |

Sources: [README.md:52-56](), [docs/index.rst:44-91]()

---

## Overall Architecture

**Flax System Architecture**

```mermaid
graph TB
    subgraph "User-Facing APIs"
        LinenAPI["flax.linen<br/>flax/linen/module.py<br/>Module class"]
        NNXAPI["flax.nnx<br/>flax/nnx/module.py<br/>Module class"]
    end
    
    subgraph "Core State Management"
        Scope["flax.core.scope<br/>flax/core/scope.py<br/>Scope, Variable"]
        GraphDef["flax.nnx.graph<br/>flax/nnx/graph.py<br/>GraphDef, State"]
        FrozenDict["flax.core.frozen_dict<br/>flax/core/frozen_dict.py<br/>FrozenDict"]
    end
    
    subgraph "Layer Implementations"
        LinenLinear["flax/linen/linear.py<br/>Dense, Conv, Einsum"]
        LinenNorm["flax/linen/normalization.py<br/>BatchNorm, LayerNorm, RMSNorm"]
        LinenAttn["flax/linen/attention.py<br/>MultiHeadDotProductAttention"]
        LinenRNN["flax/linen/recurrent.py<br/>LSTMCell, GRUCell"]
    end
    
    subgraph "Transformations"
        LinenTrans["flax/linen/transforms.py<br/>lift transformations"]
        NNXTrans["flax/nnx/transforms/<br/>jit, grad, vmap, scan"]
    end
    
    subgraph "Training & Checkpointing"
        TrainState["flax/training/train_state.py<br/>TrainState class"]
        Checkpoint["flax/training/checkpoints.py<br/>save_checkpoint, restore_checkpoint"]
        Serial["flax/serialization.py<br/>to_bytes, from_bytes"]
    end
    
    subgraph "SPMD & Distribution"
        LinenSPMD["flax/linen/spmd.py<br/>with_logical_constraint"]
        CoreSPMD["flax/core/spmd.py<br/>logical_axis_rules"]
        NNXSPMD["flax/nnx/spmd.py<br/>Partitioned, with_partitioning"]
    end
    
    subgraph "External Dependencies"
        JAX["jax<br/>jit, vmap, grad, pmap"]
        Optax["optax<br/>GradientTransformation"]
        Orbax["orbax-checkpoint<br/>PyTreeCheckpointHandler"]
    end
    
    LinenAPI --> Scope
    LinenAPI --> LinenLinear
    LinenAPI --> LinenNorm
    LinenAPI --> LinenAttn
    LinenAPI --> LinenRNN
    LinenAPI --> LinenTrans
    LinenAPI --> LinenSPMD
    
    NNXAPI --> GraphDef
    NNXAPI --> LinenLinear
    NNXAPI --> LinenNorm
    NNXAPI --> LinenAttn
    NNXAPI --> NNXTrans
    NNXAPI --> NNXSPMD
    
    Scope --> FrozenDict
    GraphDef --> FrozenDict
    
    TrainState --> LinenAPI
    TrainState --> Checkpoint
    
    Checkpoint --> Orbax
    Checkpoint --> Serial
    
    LinenSPMD --> CoreSPMD
    NNXSPMD --> CoreSPMD
    
    LinenTrans --> JAX
    NNXTrans --> JAX
    TrainState --> Optax
    CoreSPMD --> JAX
```

This architecture highlights the dual-API design of Flax. For a comprehensive breakdown of how these components relate to shared infrastructure, checkpointing, and external frameworks like Optax and Orbax, see [High-Level Architecture](#1.1).

Sources: [README.md:15-65](), [flax/linen/module.py](), [flax/nnx/module.py](), [flax/core/scope.py](), [flax/nnx/graph.py](), [flax/training/checkpoints.py]()

---

## The Two-API System

Flax provides two primary APIs to accommodate diverse user preferences:

### Flax Linen (Functional API)
The mature, functional API emphasizing immutability and explicit state management via `init()` and `apply()`. For details, see [Linen vs NNX: Choosing an API](#1.2).

### Flax NNX (Object-Oriented API)
The modern Python-native API with mutable state and reference semantics, offering direct attribute access and seamless inspection. For details, see [Linen vs NNX: Choosing an API](#1.2).

Sources: [README.md:15-151](), [docs/index.rst:117-135]()

---

## Code Organization and Documentation Tree

**Flax Directory Structure and Key Files**

```mermaid
graph TB
    subgraph "flax/"
        LinenDir["linen/"]
        NNXDir["nnx/"]
        CoreDir["core/"]
        TrainingDir["training/"]
        Struct["struct.py"]
        Serial["serialization.py"]
        VersionFile["version.py"]
    end
    
    subgraph "docs/"
        DocsSphinx["conf.py<br/>Sphinx configuration"]
        DocsIndex["index.rst<br/>Linen docs root"]
    end

    subgraph "docs_nnx/"
        NNXDocsIndex["index.rst<br/>NNX docs root"]
        NNXGuides["guides/<br/>Guides and tutorials"]
    end

    subgraph "flax/linen/"
        LinenMod["module.py<br/>Module, compact, setup"]
        LinenLinear["linear.py<br/>Dense, Conv, DenseGeneral"]
    end
    
    subgraph "flax/nnx/"
        NNXMod["module.py<br/>Module, Variable, GraphDef"]
        NNXGraph["graph.py<br/>split, merge, GraphState"]
    end
    
    subgraph "flax/core/"
        CoreScope["scope.py<br/>Scope, Variable, Collection"]
        CoreFrozen["frozen_dict.py<br/>FrozenDict, freeze"]
    end
    
    LinenDir --> LinenMod
    LinenDir --> LinenLinear
    NNXDir --> NNXMod
    NNXDir --> NNXGraph
    CoreDir --> CoreScope
    CoreDir --> CoreFrozen
    DocsIndex --> DocsSphinx
    NNXDocsIndex --> NNXGuides
```

The codebase is organized into modular directories supporting core infrastructure, Linen, NNX, and training utilities. For a detailed map of the `docs/` and `docs_nnx/` trees, Sphinx setup, and API reference generation, see [Documentation and Guides Layout](#1.3).

Sources: [flax/linen/module.py](), [flax/nnx/module.py](), [flax/core/scope.py](), [docs/index.rst](), [docs_nnx/index.rst]()

---

## Core Capabilities

### Neural Network Layers
Both APIs provide comprehensive built-in layer implementations (`Dense`/`Linear`, `Conv`, `BatchNorm`/`LayerNorm`, `MultiHeadAttention`, `LSTMCell`, `Dropout`).

### Training Support
Flax provides robust utilities for training state (`TrainState` in Linen, `nnx.Optimizer` in NNX), checkpointing via Orbax, and metric logging.

### JAX Integration
Deep integration with JAX transformations (`jit`, `vmap`, `grad`, `pmap`) ensures high performance and composability.

Sources: [README.md:61-63](), [pyproject.toml:17-21]()

---

## Dependencies and Installation

### Core Dependencies
Key dependencies include `jax`, `numpy`, `optax`, `orbax-checkpoint`, `msgpack`, and `tensorstore`.

### Installation
```bash
pip install flax
```
For latest development builds or optional features (`pip install "flax[all]"`), refer to the quick install guidelines.

Sources: [README.md:67-88](), [pyproject.toml:6-36]()

---

## Versioning and Community

- **Current stable version**: `0.12.9` ([flax/version.py:16]())
- **Changelog**: Maintained in `CHANGELOG.md` with structured release notes.
- **Resources**: GitHub repository (`https://github.com/google/flax`), discussion forums, and documentation portals.

Sources: [flax/version.py:16](), [CHANGELOG.md:1-100](), [README.md:42-172]()

---

# Page: High-Level Architecture

# High-Level Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [examples/README.md](examples/README.md)
- [flax/core/axes_scan.py](flax/core/axes_scan.py)
- [flax/core/lift.py](flax/core/lift.py)
- [flax/core/scope.py](flax/core/scope.py)
- [flax/errors.py](flax/errors.py)
- [flax/linen/module.py](flax/linen/module.py)
- [flax/linen/transforms.py](flax/linen/transforms.py)
- [flax/nnx/__init__.py](flax/nnx/__init__.py)
- [flax/nnx/graph.py](flax/nnx/graph.py)
- [flax/nnx/graphlib.py](flax/nnx/graphlib.py)
- [flax/nnx/helpers.py](flax/nnx/helpers.py)
- [flax/nnx/module.py](flax/nnx/module.py)
- [flax/nnx/pytreelib.py](flax/nnx/pytreelib.py)
- [flax/version.py](flax/version.py)
- [tests/core/core_lift_test.py](tests/core/core_lift_test.py)
- [tests/core/core_scope_test.py](tests/core/core_scope_test.py)
- [tests/linen/linen_module_test.py](tests/linen/linen_module_test.py)
- [tests/linen/linen_transforms_test.py](tests/linen/linen_transforms_test.py)
- [tests/nnx/graph_utils_test.py](tests/nnx/graph_utils_test.py)
- [tests/nnx/helpers_test.py](tests/nnx/helpers_test.py)
- [tests/nnx/module_test.py](tests/nnx/module_test.py)
- [tests/nnx/partitioning_test.py](tests/nnx/partitioning_test.py)

</details>



## Purpose and Scope

This document describes the overall architecture of Flax, a neural network library for JAX. It covers the dual-API structure (Flax Linen and Flax NNX), their core abstractions, state management philosophies, and how both APIs integrate with shared infrastructure and external libraries (JAX, Optax, Orbax).

For detailed information about choosing between APIs, see [Linen vs NNX: Choosing an API](#1.2). For Linen-specific details, see [Flax Linen API](#2). For NNX-specific details, see [Flax NNX API](#3).

Sources: [README.md:1-172](), [flax/version.py:1-16]()

## Dual-API Architecture

Flax provides two distinct APIs for building neural network models, each addressing state management differently:

* **Flax Linen**: The original functional API utilizing explicit state management through `flax.core.scope.Scope` objects and immutable variable dictionaries (`flax.core.frozen_dict.FrozenDict`).
* **Flax NNX**: A modern Pythonic API utilizing reference semantics, mutable objects, and automatic state tracking via `flax.nnx.module.Module` and `flax.nnx.graphlib.GraphDef`.

### API Structure Overview

```mermaid
graph TB
    subgraph "Natural Language Space to Code Entity Space"
        UserAPI1["Functional User API<br/>flax.linen.*"] --> LinenCoreCode["Scope-based Module System<br/>flax.linen.module.Module<br/>flax.core.scope.Scope"]
        UserAPI2["Pythonic User API<br/>flax.nnx.*"] --> NNXCoreCode["Reference-based Module System<br/>flax.nnx.module.Module<br/>flax.nnx.graphlib.GraphDef"]
    end
    
    subgraph "Shared Infrastructure Layer"
        LinenCoreCode --> Layers["Neural Network Layers<br/>flax.linen.linear<br/>flax.linen.normalization"]
        NNXCoreCode --> Layers
        
        LinenCoreCode --> Training["Training Utilities<br/>flax.training.train_state.TrainState"]
        NNXCoreCode --> Training
        
        LinenCoreCode --> SPMD["SPMD Parallelism<br/>flax.core.spmd<br/>flax.linen.spmd"]
        NNXCoreCode --> SPMD
    end
    
    subgraph "External Ecosystem"
        Training --> Optax["Optax Optimizer Library"]
        Training --> Orbax["Orbax Checkpointing<br/>orbax.checkpoint.PyTreeCheckpointHandler"]
        LinenCoreCode --> JAX["JAX Core<br/>jax.jit, jax.grad, jax.vmap"]
        NNXCoreCode --> JAX
    end
```

Sources: [flax/linen/module.py:1-100](), [flax/nnx/__init__.py:1-200](), [README.md:1-172]()

## Core Abstractions

Both APIs rely on specialized core classes to manage model definitions, parameters, and random number generators.

### Linen Core Abstractions

```mermaid
graph TB
    subgraph "Linen Code Entities"
        ModuleClass["flax.linen.module.Module<br/>Stateless Dataclass Base"]
        ScopeObj["flax.core.scope.Scope<br/>State Manager & Context"]
        VarDict["flax.core.frozen_dict.FrozenDict<br/>Immutable Variable Storage"]
        RNGSeq["flax.core.scope.LazyRng<br/>Hierarchical PRNG State"]
    end
    
    subgraph "Lifecycle Methods"
        SetupMethod["setup()<br/>Initialization Hook"]
        CallMethod["__call__()<br/>Forward Pass"]
        InitMethod["init()<br/>Variable Generator"]
        ApplyMethod["apply()<br/>Pure Execution Wrapper"]
    end
    
    ModuleClass -->|"binds to"| ScopeObj
    ScopeObj -->|"allocates"| VarDict
    ScopeObj -->|"manages"| RNGSeq
    ModuleClass --> SetupMethod
    SetupMethod --> CallMethod
    InitMethod --> SetupMethod
    ApplyMethod --> CallMethod
```

The `flax.linen.module.Module` class serves as the stateless base class. Instantiated modules must be bound to a `flax.core.scope.Scope` object during `init()` or `apply()` execution.

Sources: [flax/linen/module.py:983-1053](), [flax/core/scope.py:400-477]()

### NNX Core Abstractions

```mermaid
graph TB
    subgraph "NNX Code Entities"
        NNXModule["flax.nnx.module.Module<br/>Stateful Python Object"]
        NNXVar["flax.nnx.variablelib.Variable<br/>Typed Variable Base (Param, BatchStat)"]
        GraphDefObj["flax.nnx.graphlib.GraphDef<br/>Static Graph Structure"]
        StateObj["flax.nnx.statelib.State<br/>Dynamic Values Container"]
    end
    
    subgraph "Graph Transformations"
        SplitOp["flax.nnx.graphlib.split()<br/>Extracts GraphDef & State"]
        MergeOp["flax.nnx.graphlib.merge()<br/>Rebuilds Stateful Module"]
    end
    
    NNXModule -->|"contains attributes"| NNXVar
    NNXModule -->|"transforms via"| SplitOp
    SplitOp --> GraphDefObj
    SplitOp --> StateObj
    GraphDefObj --> MergeOp
    StateObj --> MergeOp
    MergeOp --> NNXModule
```

NNX modules inherit from `flax.nnx.module.Module`, directly maintaining stateful `flax.nnx.variablelib.Variable` instances as attributes.

Sources: [flax/nnx/module.py:1-200](), [flax/nnx/variablelib.py:230-600](), [flax/nnx/__init__.py:31-78]()

## State Management Comparison

### Linen State Flow

In Linen, state is explicitly managed via `flax.core.scope.Scope`. During initialization (`Module.init()`), a mutable scope collects parameters and auxiliary collections. During execution (`Module.apply()`), variables are passed explicitly as a nested dictionary (`FrozenDict`).

Sources: [flax/linen/module.py:1200-1350](), [flax/core/scope.py:748-834]()

### NNX State Flow

In NNX, state is implicit and mutation happens via reference semantics on attributes. For JAX transformations, `flax.nnx.graphlib.split()` separates the module graph into a static `GraphDef` and a mutable `State` PyTree, which are then merged back using `flax.nnx.graphlib.merge()`.

Sources: [flax/nnx/module.py:1-200](), [flax/nnx/variablelib.py:290-350](), [flax/nnx/__init__.py:54-58]()

## Transformations

Flax provides lifted equivalents of JAX transformations (`jit`, `vmap`, `scan`, `grad`, `remat`) to seamlessly interact with model state.

* **Linen Transformations**: Implemented in `flax.linen.transforms` using `flax.core.lift.pack` and `flax.core.lift.repack` to manage scopes across JAX transformation boundaries [flax/linen/transforms.py:1-100](), [flax/core/lift.py:125-335]().
* **NNX Transformations**: Implemented via automatic graph extraction (`flax.nnx.graphlib.split` / `merge`) inside `flax.nnx.jit`, `flax.nnx.grad`, and related utilities [README.md:1-172](), [flax/nnx/__init__.py:172-189]().

Sources: [flax/linen/transforms.py:1-100](), [flax/core/lift.py:125-335](), [flax/nnx/__init__.py:172-189]()

## Shared Infrastructure

Both APIs utilize a unified set of underlying layers, training helpers, and distribution utilities.

* **Neural Network Layers**: Built-in primitives such as `flax.linen.linear.Dense`, `flax.linen.linear.Conv`, `flax.linen.normalization.BatchNorm`, and attention modules are shared across both ecosystems [README.md:61](), [flax/nnx/__init__.py:118-134]().
* **Training State**: `flax.training.train_state.TrainState` acts as a common container wrapping parameters, optimizer states, and training step counters.
* **SPMD Parallelism**: Partitioning utilities in `flax.core.spmd` and `flax.nnx.spmd` integrate with JAX's `jax.sharding.NamedSharding` for distributed data and model parallelism [flax/core/spmd.py](), [flax/nnx/__init__.py:144-148]().

Sources: [README.md:61](), [flax/nnx/__init__.py:118-148](), [flax/training/train_state.py]()

## Integration with External Libraries

Flax bridges JAX transformations with downstream ecosystem packages:

* **JAX**: Relies entirely on `jax.Array`, `jax.random`, and transformation primitives.
* **Optax**: Integrates tightly with `TrainState` for gradient updates and optimization schedules.
* **Orbax**: Serves as the modern checkpointing backend via `orbax.checkpoint.PyTreeCheckpointHandler` in `flax.training.checkpoints` [CHANGELOG.md:174]().

Sources: [CHANGELOG.md:174](), [flax/training/train_state.py](), [README.md:1-172]()

## Summary

| Architectural Dimension | Flax Linen API | Flax NNX API | Shared Infrastructure |
|-------------------------|----------------|--------------|-----------------------|
| **Module Representation** | Stateless dataclass | Stateful Python object | Layer definitions |
| **State Management** | Explicit via `Scope` | Implicit via `Variable` attributes | `TrainState` |
| **Transformation Mechanism**| `flax.core.lift.pack` / `repack` | `flax.nnx.split` / `merge` | JAX core primitives |
| **Serialization / Checkpointing** | `flax.serialization`, Orbax | Orbax `PyTreeCheckpointHandler` | Orbax backend |
| **Distributed Parallelism** | `flax.core.spmd`, `Partitioned` | `flax.nnx.spmd`, `NamedSharding` | JAX Sharding APIs |

Sources: [README.md:1-172](), [flax/version.py:16]()

---

# Page: Linen vs NNX: Choosing an API

# Linen vs NNX: Choosing an API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs_nnx/api_reference/flax.nnx/transforms.rst](docs_nnx/api_reference/flax.nnx/transforms.rst)
- [docs_nnx/conf.py](docs_nnx/conf.py)
- [docs_nnx/guides/demo.ipynb](docs_nnx/guides/demo.ipynb)
- [docs_nnx/guides/demo.md](docs_nnx/guides/demo.md)
- [docs_nnx/guides/performance.ipynb](docs_nnx/guides/performance.ipynb)
- [docs_nnx/guides/performance.md](docs_nnx/guides/performance.md)
- [docs_nnx/guides/pytree.ipynb](docs_nnx/guides/pytree.ipynb)
- [docs_nnx/guides/pytree.md](docs_nnx/guides/pytree.md)
- [docs_nnx/guides/randomness.ipynb](docs_nnx/guides/randomness.ipynb)
- [docs_nnx/guides/randomness.md](docs_nnx/guides/randomness.md)
- [docs_nnx/migrating/haiku_to_flax.rst](docs_nnx/migrating/haiku_to_flax.rst)
- [docs_nnx/migrating/index.rst](docs_nnx/migrating/index.rst)
- [docs_nnx/migrating/pytorch_to_jax_flax.rst](docs_nnx/migrating/pytorch_to_jax_flax.rst)
- [docs_nnx/nnx_basics.ipynb](docs_nnx/nnx_basics.ipynb)
- [docs_nnx/nnx_basics.md](docs_nnx/nnx_basics.md)
- [examples/README.md](examples/README.md)
- [flax/version.py](flax/version.py)

</details>



This guide provides a detailed technical comparison between Flax's two neural network APIs: **Linen** (`flax.linen`), the original functional API introduced in 2020, and **NNX** (`flax.nnx`), the modern Pythonic API introduced in 2024. Both APIs are fully supported and production-ready.

---

## Quick Comparison

| Aspect | Flax Linen | Flax NNX |
|--------|------------|----------|
| **State Model** | External functional (`FrozenDict` variables) | Internal stateful (object attributes & `Variable` types) |
| **Base Class** | `flax.linen.Module` [flax/linen/module.py:1001-1016]() | `flax.nnx.Module` [flax/nnx/module.py:49-78]() |
| **Python Semantics** | Immutable, pure functions | Mutable, reference semantics |
| **Execution Pattern** | Two-phase: `Module.init()` then `Module.apply()` | Direct instantiation and invocation |
| **Variable Access** | Via `Scope` methods (`self.param()`) [flax/linen/module.py:477-502]() | Direct attribute access (`self.weight = nnx.Param(...)`) [README.md:101-106]() |
| **JAX Integration** | Native functional transformation | Via `nnx.split()` / `nnx.merge()` or lifted transforms [flax/nnx/graph.py:21]() |

Sources: [README.md:14-31](), [flax/linen/module.py:1001-1016](), [flax/nnx/module.py:49-78]()

---

## Core Philosophical Differences

### Execution Flow and Architecture

Title: Execution Flow Architecture

```mermaid
graph TB
    subgraph LinenSpace["flax/linen/module.py"]
        LinenModule["flax.linen.Module"]
        LinenInit["Module.init()"]
        LinenApply["Module.apply()"]
        LinenModule --> LinenInit
        LinenInit --> LinenApply
    end
    subgraph NNXSpace["flax/nnx/module.py"]
        NNXModule["flax.nnx.Module"]
        NNXInit["Module.__init__()"]
        NNXCall["Module.__call__()"]
        NNXModule --> NNXInit
        NNXInit --> NNXCall
    end
```

Sources: [flax/linen/module.py:1001-1016](), [flax/nnx/module.py:49-78](), [README.md:98-110]()

### State Management Philosophy

**Linen: External Functional State**
In Linen, modules are stateless dataclasses. All parameters, batch statistics, and intermediate activations are held externally in `FrozenDict` structures managed by `Scope` objects [flax/linen/module.py:477-502](). Transformations operate on pure functions where variables are passed explicitly.

**NNX: Internal Reference State**
In NNX, modules are stateful Python objects that store their variables (such as `nnx.Param` and `nnx.BatchStat`) directly as attributes [README.md:101-106](). This enables Python reference sharing, mutability, and direct inspection without separate initialization dictionaries.

Sources: [flax/linen/module.py:477-502](), [flax/nnx/module.py:49-78](), [README.md:98-110]()

---

## JAX Integration Patterns

### Graph Transformation and Split Pattern

Title: Graph Transformation and Split Pattern

```mermaid
graph LR
    subgraph GraphLib["flax/nnx/graph.py"]
        SplitFunc["flax.nnx.split()"]
        MergeFunc["flax.nnx.merge()"]
        GraphDefType["flax.nnx.GraphDef"]
        StateType["flax.nnx.State"]
        SplitFunc --> GraphDefType
        SplitFunc --> StateType
        GraphDefType --> MergeFunc
        StateType --> MergeFunc
    end
    subgraph TransformLib["flax/nnx/transforms/transforms.py"]
        NNXJit["flax.nnx.jit"]
        NNXGrad["flax.nnx.grad"]
    end
```

Sources: [flax/nnx/graph.py:21](), [flax/nnx/graph.py:21](), [flax/nnx/transforms/transforms.py:1-50]()

### Linen Functional Integration
Linen integrates natively with JAX transformations because its execution is inherently functional. Variables are separated from code and passed as standard PyTrees:

```python
@jax.jit
def train_step(variables, x, y):
    def loss_fn(vars):
        preds = model.apply(vars, x)
        return jnp.mean((preds - y) ** 2)
    grads = jax.grad(loss_fn)(variables)
    return grads
```
[flax/linen/module.py:1175-1266]()

### NNX Split/Merge Integration
NNX bridges stateful Python graphs with JAX's functional core using `nnx.split()` to separate structural definitions (`GraphDef`) from tensor data (`State`), or by using lifted transforms (`nnx.jit`, `nnx.grad`) that manage splitting and merging automatically [flax/nnx/graph.py:21]().

Sources: [flax/linen/module.py:1175-1266](), [flax/nnx/graph.py:21](), [flax/nnx/transforms/transforms.py:1-50]()

---

## When to Use Which API

### Use Linen When:
1. Working within an established Linen codebase [README.md:21-23]().
2. Requiring strict adherence to pure functional programming paradigms.
3. Interfacing directly with raw JAX primitives where explicit state pytrees are preferred.

### Use NNX When:
1. Starting new projects that benefit from standard object-oriented Python semantics [README.md:15-19]().
2. Prioritizing simplified debugging, inspection (`nnx.display`), and model surgery [docs_nnx/nnx_basics.md:48-57,114-116]().
3. Coming from PyTorch or Keras backgrounds where stateful layers are standard [docs_nnx/nnx_basics.md:13-14]().

Sources: [README.md:14-31](), [docs_nnx/nnx_basics.md:13-57]()

---

## Code Pattern Comparison

### Parameter Declaration

* **Linen:** Parameters are declared inside `setup()` or `@compact` methods via `self.param()` [flax/linen/module.py:477-502]().
* **NNX:** Parameters are instantiated explicitly as `nnx.Param` objects inside `__init__()` [README.md:101-106]().

Sources: [flax/linen/module.py:477-502](), [README.md:101-106]()

---

## Interoperability and Migration

### Bridge Wrappers
Flax provides interoperability utilities under `flax.nnx.bridge` to allow mixing Linen and NNX modules:
* `nnx.bridge.ToNNX`: Wraps a Linen module to be consumed as an NNX module [flax/nnx/bridge/wrappers.py:90-198]().
* `nnx.bridge.ToLinen`: Wraps an NNX module to be consumed within a Linen model [flax/nnx/bridge/wrappers.py:233-380]().

### Migration Strategy

Title: Linen to NNX Migration Path

```mermaid
graph TB
    LinenCode["Existing Linen Codebase"]
    
    subgraph MigrationApproach["Migration Workflow"]
        Wrap["Wrap with ToNNX / ToLinen"]
        Hybrid["Mixed Hybrid Codebase"]
        Rewrite["Native NNX Refactoring"]
    end
    
    NNXCode["Final NNX Codebase"]
    
    LinenCode --> Wrap
    Wrap --> Hybrid
    Hybrid --> Rewrite
    Rewrite --> NNXCode
```

Sources: [flax/nnx/bridge/wrappers.py:90-380](), [README.md:14-31]()

---

## Performance and Design Trade-offs

| Aspect | Linen | NNX | Bridge |
|--------|-------|-----|--------|
| **Memory Overhead** | Lower (stateless modules) | Higher (stateful graph holding variables) | Moderate |
| **JAX Transformations** | Native functional execution | Requires explicit splits or lifted transforms | Automatic via wrappers |
| **Debugging Complexity** | High (external scope traversal) | Low (direct attribute inspection) | Moderate |

Sources: [README.md:14-31](), [flax/nnx/bridge/wrappers.py:90-380]()

---

# Page: Documentation and Guides Layout

# Documentation and Guides Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.readthedocs.yml](.readthedocs.yml)
- [contributing.md](contributing.md)
- [docs/.readthedocs.yaml](docs/.readthedocs.yaml)
- [docs/README.md](docs/README.md)
- [docs/_ext/codediff.py](docs/_ext/codediff.py)
- [docs/_ext/codediff_test.py](docs/_ext/codediff_test.py)
- [docs/_static/css/flax_theme.css](docs/_static/css/flax_theme.css)
- [docs/conf.py](docs/conf.py)
- [docs/flip/0000-template.md](docs/flip/0000-template.md)
- [docs/flip/README.md](docs/flip/README.md)
- [docs/guides/flax_fundamentals/index.rst](docs/guides/flax_fundamentals/index.rst)
- [docs/guides/index.rst](docs/guides/index.rst)
- [docs/guides/quantization/fp8_basics.ipynb](docs/guides/quantization/fp8_basics.ipynb)
- [docs/guides/quantization/fp8_basics.md](docs/guides/quantization/fp8_basics.md)
- [docs/guides/quantization/index.rst](docs/guides/quantization/index.rst)
- [docs_nnx/.readthedocs.yaml](docs_nnx/.readthedocs.yaml)
- [docs_nnx/api_reference/flax.nnx/transforms.rst](docs_nnx/api_reference/flax.nnx/transforms.rst)
- [docs_nnx/conf.py](docs_nnx/conf.py)
- [docs_nnx/migrating/haiku_to_flax.rst](docs_nnx/migrating/haiku_to_flax.rst)
- [docs_nnx/migrating/index.rst](docs_nnx/migrating/index.rst)
- [docs_nnx/migrating/pytorch_to_jax_flax.rst](docs_nnx/migrating/pytorch_to_jax_flax.rst)

</details>



## Purpose and Scope

This document details the architectural layout, configuration, and build infrastructure of Flax's documentation systems located under the `docs/` (Linen API, deprecated) and `docs_nnx/` (NNX API, modern) directory trees. It covers Sphinx configuration (`conf.py`), custom build extensions (`docs/_ext/codediff.py`), the organization of guides, Flax Improvement Proposals (`docs/flip/`), API reference generation via `autosummary`, and ReadTheDocs deployment mechanics.

---

## Sphinx Configuration and Build System (`conf.py`)

Flax maintains dual documentation directories: `docs/` for the legacy Linen API and `docs_nnx/` for the modern NNX API. Both use Sphinx with the `sphinx_book_theme`. 

The configuration files set up Python path resolution by inserting the parent directory into `sys.path` and appending local custom extensions (`docs/_ext`) [docs/conf.py:32-38](), [docs_nnx/conf.py:32-38](). The NNX build configuration additionally sets the `FLAX_DOC_BUILD` environment variable [docs_nnx/conf.py:39-40]().

Both configurations load a standard set of Sphinx extensions including autodoc, autosummary, intersphinx, mathjax, napoleon, viewcode, `myst_nb` (for MyST markdown and Jupyter notebooks), `codediff`, `flax_module`, and `sphinx_design` [docs/conf.py:53-66](), [docs_nnx/conf.py:55-68]().

```mermaid
graph TD
    sub5["Sphinx Build Process"]
    A["docs/conf.py or docs_nnx/conf.py"] --> B["sys.path.insert(0, os.path.abspath('..'))"]
    B --> C["sys.path.append(os.path.abspath('./_ext'))"]
    C --> D["Extensions Loaded: myst_nb, codediff, flax_module, sphinx_ext.autodoc"]
    D --> E["Source Processing: .rst, .ipynb, .md via source_suffix"]
    E --> F["Notebook Execution & doctest_global_setup"]
    F --> G["HTML Output via sphinx_book_theme"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [docs/conf.py:32-66](), [docs_nnx/conf.py:32-68]()*

Notebook execution and cell timeouts are controlled via `myst_nb` configurations, which exclude specific unstable or long-running notebooks (such as `quick_start.ipynb` or `mnist_tutorial.ipynb`) from automated CI execution [docs/conf.py:141-156](), [docs_nnx/conf.py:143-160](). Furthermore, `doctest_global_setup` configures global imports (`jax`, `jax.numpy`, `flax.nnx`) and custom log filtering to prevent absl logging warnings from breaking doctests [docs/conf.py:166-190](), [docs_nnx/conf.py:170-195]().

---

## Custom Sphinx Extensions (`docs/_ext/`)

Flax implements custom Sphinx directives to enhance code documentation, notably `codediff.py` which provides side-by-side or tabbed code comparison tables [docs/_ext/codediff.py:15-27]().

The extension consists of two primary classes:
- `CodeDiffParser`: Parses multi-tab code blocks separated by `---` (or a custom separator), extracts line highlights (`#!`), and formats them into Sphinx `.. tab-set::` directives and hidden `testcode` nodes [docs/_ext/codediff.py:39-170]().
- `CodeDiffDirective`: A subclass of `SphinxDirective` that reads block contents, invokes `CodeDiffParser`, and injects docutils nodes into the document [docs/_ext/codediff.py:172-202]().

```mermaid
graph TD
    sub6["CodeDiff Extension Pipeline"]
    H["CodeDiffDirective.run()"] --> I["CodeDiffParser.parse()"]
    I --> J["Split by code_sep '---'"]
    J --> K["Generate tab-set nodes and code-block with emphasize-lines"]
    I --> L["Create hidden nodes: nodes.comment(testnodetype='testcode')"]
    L --> M["Sphinx Doctest Builder executes code groups"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [docs/_ext/codediff.py:39-202](), [docs/_ext/codediff_test.py:21-67]()*

---

## Guides and Content Layout (`docs/guides/`, `docs_nnx/migrating/`)

Guides and tutorials are organized hierarchically using reStructuredText (`.rst`) and Markdown (`.md` / `.ipynb`) files. For instance, `docs/guides/index.rst` defines the top-level table of contents for fundamentals, data preprocessing, training techniques, parallel training, model inspection, upgrading, quantization, and sharp bits [docs/guides/index.rst:1-14]().

Migration guides like `docs_nnx/migrating/pytorch_to_jax_flax.rst` illustrate paradigm shifts between PyTorch (eager, mutable) and JAX/Flax (functional, immutable, explicit state management) using tab sets [docs_nnx/migrating/pytorch_to_jax_flax.rst:1-14]().

```mermaid
graph TD
    sub7["Documentation Guide Tree Structure"]
    N["docs/guides/index.rst"] --> O["flax_fundamentals/index"]
    N --> P["data_preprocessing/index"]
    N --> Q["training_techniques/index"]
    N --> R["parallel_training/index"]
    N --> S["model_inspection/index"]
    N --> T["converting_and_upgrading/index"]
    N --> U["quantization/index"]
    N --> V["flax_sharp_bits.rst"]
    
    W["docs_nnx/migrating/index.rst"] --> X["pytorch_to_jax_flax.rst"]
    W --> Y["haiku_to_flax.rst"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [docs/guides/index.rst:1-14](), [docs_nnx/migrating/pytorch_to_jax_flax.rst:1-14]()`*

---

## API Reference Generation and Autosummary

API reference pages rely heavily on Sphinx's `autosummary` extension and directives like `.. automodule::`, `.. currentmodule::`, `.. autofunction::`, and `.. autoclass::` [docs_nnx/api_reference/flax.nnx/transforms.rst:1-21]().

For example, `docs_nnx/api_reference/flax.nnx/transforms.rst` exposes core functional transformations (`grad`, `jit`, `shard_map`, `remat`, `scan`, `vmap`, `cond`, etc.) directly from the `flax.nnx` module namespace [docs_nnx/api_reference/flax.nnx/transforms.rst:1-21]().

---

## ReadTheDocs and Hosting Setup

Flax utilizes ReadTheDocs to host separate documentation sites for the legacy Linen API (`https://flax-linen.readthedocs.io/`) and the modern NNX API (`https://flax-nnx.readthedocs.io/`) [docs/README.md:5-7](), [docs/conf.py:115-122](), [docs_nnx/conf.py:117-124]().

Banner announcements embedded in `conf.py` inject cross-links between the two documentation versions to guide users toward the active NNX standard or legacy Linen reference [docs/conf.py:115-122](), [docs_nnx/conf.py:117-124](). Building documentation locally requires installing development dependencies with `uv pip install -e .[docs]` and running `make html` within the respective documentation folder [docs/README.md:9-15]().

---

# Page: Flax Linen API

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

# Page: Module and Scope System

# Module and Scope System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/linen_design_test/attention_simple.py](examples/linen_design_test/attention_simple.py)
- [flax/core/axes_scan.py](flax/core/axes_scan.py)
- [flax/core/lift.py](flax/core/lift.py)
- [flax/core/nn/attention.py](flax/core/nn/attention.py)
- [flax/core/nn/linear.py](flax/core/nn/linear.py)
- [flax/core/nn/normalization.py](flax/core/nn/normalization.py)
- [flax/core/scope.py](flax/core/scope.py)
- [flax/core/tracers.py](flax/core/tracers.py)
- [flax/errors.py](flax/errors.py)
- [flax/linen/module.py](flax/linen/module.py)
- [flax/linen/transforms.py](flax/linen/transforms.py)
- [flax/nnx/tracers.py](flax/nnx/tracers.py)
- [tests/core/core_lift_test.py](tests/core/core_lift_test.py)
- [tests/core/core_scope_test.py](tests/core/core_scope_test.py)
- [tests/core/design/core_tied_autoencoder_test.py](tests/core/design/core_tied_autoencoder_test.py)
- [tests/core/design/core_weight_std_test.py](tests/core/design/core_weight_std_test.py)
- [tests/linen/linen_module_test.py](tests/linen/linen_module_test.py)
- [tests/linen/linen_transforms_test.py](tests/linen/linen_transforms_test.py)

</details>



## Purpose and Scope

This document explains the foundational abstractions of the Flax Linen API: the `Module` class and the `Scope` system. These components provide the core mechanism for defining neural network layers with stateful parameters while maintaining compatibility with JAX's functional programming model.

For information about:
- NNX's alternative module system with reference semantics, see [Module and Variable System](#3.1)
- Lifted transformations that work with Modules, see [Lifted Transformations](#2.3)
- Training utilities built on top of Modules, see [TrainState and Optimization](#4.1)

Sources: [flax/linen/module.py:15-68](), [flax/core/scope.py:15-58]()

---

## Core Abstractions

### Module: The User-Facing Class

The `Module` class is the base class for all neural network components in Linen. It provides a stateless, functional interface where:

- Modules are Python dataclasses with automatic initialization
- State (parameters, batch statistics) is managed externally through `Scope` objects
- Methods can be marked with `@compact` for inline submodule definition
- The module itself contains no mutable state—it acts as a template

**Key Characteristics:**
- **Stateless**: Module instances don't store parameters directly inside the module object instances.
- **Dataclass-based**: Automatic initialization and field management handled via [flax/linen/module.py:1034-1125]().
- **Hierarchical**: Modules can contain submodules in tree structures.
- **Method wrapping**: User methods are automatically wrapped for state management via [flax/linen/module.py:677-704]().

```mermaid
graph TB
    User["User Code"]
    Module["Module<br/>(Stateless Template)"]
    Scope["Scope<br/>(Stateful Container)"]
    Variables["Variable Collections<br/>params, batch_stats, etc."]
    
    User -->|"defines"| Module
    User -->|"init() / apply()"| Scope
    Module -->|"binds to during execution"| Scope
    Scope -->|"manages"| Variables
    
    Module -.->|"parent attribute"| Scope
```

**Diagram: Module and Scope Relationship**

Sources: [flax/linen/module.py:677-704](), [flax/linen/module.py:1034-1125](), [flax/core/scope.py:400-410]()

### Scope: The Functional Core

The `Scope` class is the functional core that manages all stateful operations [flax/core/scope.py:414-447](). Each `Scope` object:

- Holds variable collections (nested dictionaries)
- Manages PRNG sequences for random number generation
- Controls mutability via collection filters
- Forms a tree structure mirroring the module hierarchy

**Scope Structure:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_variables` | `MutableVariableDict` | Nested dict of all variables |
| `rngs` | `dict[str, LazyRng]` | PRNG key sequences |
| `mutable` | `CollectionFilter` | Controls which collections can be modified |
| `parent` | `Scope \| None` | Parent scope in hierarchy |
| `path` | `tuple[str, ...]` | Path from root (e.g., `('Dense_0', 'kernel')`) |
| `rng_counters` | `dict` | Tracks RNG usage to generate deterministic keys |

Sources: [flax/core/scope.py:414-447]()

---

## Variable Collections and Management

### Collection Organization

Variables in Flax are organized into named collections. Each collection is a nested dictionary structure:

```python
variables = {
  'params': {
    'Dense_0': {
      'kernel': array(...),
      'bias': array(...)
    }
  },
  'batch_stats': {
    'BatchNorm_0': {
      'mean': array(...),
      'var': array(...)
    }
  }
}
```

**Common Collections:**
- `params` — Trainable parameters (weights, biases)
- `batch_stats` — Batch normalization running statistics
- `intermediates` — Captured intermediate activations
- `cache` — Autoregressive decoder caching

Sources: [flax/core/scope.py:288-318]()

### Collection Filters

Collection filters control which variables can be accessed or modified. Filters can be:

| Filter Type | Example | Matches |
|-------------|---------|---------|
| Boolean | `True` | All collections |
| Boolean | `False` | No collections |
| String | `'params'` | Single collection |
| Sequence | `['params', 'batch_stats']` | Multiple collections |
| DenyList | `DenyList(['params'])` | All except specified |

**Filter Operations:**

```mermaid
graph LR
    FilterA["Filter A"]
    FilterB["Filter B"]
    Union["union_filters()"]
    Intersect["intersect_filters()"]
    Subtract["subtract_filters()"]
    
    FilterA --> Union
    FilterB --> Union
    Union --> Result1["A ∪ B"]
    
    FilterA --> Intersect
    FilterB --> Intersect
    Intersect --> Result2["A ∩ B"]
    
    FilterA --> Subtract
    FilterB --> Subtract
    Subtract --> Result3["A - B"]
```

**Diagram: Collection Filter Operations**

Sources: [flax/core/scope.py:143-286]()

### Variable Access Patterns

**Creating Variables:**

Variables are created using `Scope.param()` or `Scope.variable()`:

```python
# In module's compact method or setup()
kernel = self.param('kernel', init_fn, shape)
counter = self.variable('state', 'counter', lambda: 0)
```

The `Scope.param()` method [flax/core/scope.py:917-973]() performs the following:
1. Reserves the variable name to prevent collisions [flax/core/scope.py:941]()
2. Checks if the variable exists [flax/core/scope.py:942]()
3. If it exists, validates that the shape matches [flax/core/scope.py:951-963]()
4. If it does not exist, calls `init_fn` and stores the resulting value [flax/core/scope.py:969-970]()

**Accessing Variables:**

The `Variable` class provides mutable access to stored values:

| Method | Purpose |
|--------|---------|
| `variable.value` (get) | Read current value [flax/core/scope.py:345-348]() |
| `variable.value = x` (set) | Update value [flax/core/scope.py:351-363]() |
| `variable.is_mutable()` | Check if collection is mutable [flax/core/scope.py:365-367]() |

Sources: [flax/core/scope.py:321-368](), [flax/core/scope.py:917-973]()

---

## RNG Management

Flax uses a sophisticated RNG system to ensure deterministic random number generation across module boundaries while avoiding expensive key splitting.

### LazyRng: Efficient Key Generation

The `LazyRng` class defers expensive hash-based key derivation until needed:

```mermaid
graph LR
    BaseRNG["PRNGKey"]
    LazyRNG1["LazyRng<br/>(rng, suffix1)"]
    LazyRNG2["LazyRng<br/>(rng, suffix2)"]
    ActualKey1["Actual Key 1"]
    ActualKey2["Actual Key 2"]
    
    BaseRNG -->|"LazyRng.create()"| LazyRNG1
    BaseRNG -->|"LazyRng.create()"| LazyRNG2
    LazyRNG1 -.->|"as_jax_rng()<br/>(deferred)"| ActualKey1
    LazyRNG2 -.->|"as_jax_rng()<br/>(deferred)"| ActualKey2
```

**Diagram: LazyRng Creation and Materialization**

The `LazyRng` maintains a tuple of hashable suffixes (strings, integers) that are folded into the base key only when `as_jax_rng()` is called [flax/core/scope.py:87-108]().

Sources: [flax/core/scope.py:87-141]()

### RNG Sequences and Scope Hierarchy

Each `Scope` maintains RNG counters to generate unique keys:

**Key Methods:**

| Method | Description | Location |
|--------|-------------|----------|
| `has_rng(name)` | Check if RNG sequence exists | [flax/core/scope.py:732-734]() |
| `make_rng(name)` | Generate next key in sequence | [flax/core/scope.py:736-746]() |
| `LazyRng.create(rng, *suffix)` | Create lazy RNG with suffix | [flax/core/scope.py:97-103]() |
| `_fold_in_static(rng, data)` | Hash static data into key | [flax/core/scope.py:110-141]() |

Sources: [flax/core/scope.py:87-141](), [flax/core/scope.py:732-746]()

---

## Module Lifecycle

### Initialization Phase

The `Module.init()` method creates variables by running the module in a special initialization scope:

```mermaid
sequenceDiagram
    participant User
    participant Module
    participant Scope
    participant Variables
    
    User->>Module: init(rngs, *args)
    Module->>Scope: Create root Scope<br/>mutable=['params']
    Module->>Module: Bind to Scope<br/>(set parent attribute)
    Module->>Module: __call__(*args)
    Module->>Scope: param('kernel', init_fn, shape)
    Scope->>Scope: Check if 'kernel' exists
    Scope->>Scope: Call init_fn(rng)
    Scope->>Variables: Store in _variables['params']['kernel']
    Module->>User: Return variables dict
```

**Diagram: Module Initialization Flow**

Sources: [flax/linen/module.py:1496-1550]()

### Application Phase

The `Module.apply()` method runs the module with existing variables:

```mermaid
sequenceDiagram
    participant User
    participant Module
    participant Scope
    participant Variables
    
    User->>Module: apply(variables, *args,<br/>mutable=False)
    Module->>Scope: Create root Scope<br/>with variables<br/>mutable=False
    Module->>Module: Bind to Scope
    Module->>Module: __call__(*args)
    Module->>Scope: param('kernel', init_fn, shape)
    Scope->>Variables: Get existing 'kernel'
    Scope->>Scope: Validate shape matches
    Scope->>Module: Return kernel value
    Module->>User: Return outputs
```

**Diagram: Module Application Flow**

Sources: [flax/linen/module.py:1603-1661](), [flax/core/scope.py:917-973]()

### Setup vs Compact Methods

Flax offers two patterns for defining modules:

**Setup Pattern:**
```python
class MyModule(nn.Module):
    def setup(self):
        self.dense1 = nn.Dense(10)
        self.dense2 = nn.Dense(5)
    
    def __call__(self, x):
        x = self.dense1(x)
        return self.dense2(x)
```

**Compact Pattern:**
```python
class MyModule(nn.Module):
    @nn.compact
    def __call__(self, x):
        x = nn.Dense(10)(x)
        return nn.Dense(5)(x)
```

| Aspect | Setup | Compact |
|--------|-------|---------|
| Submodule definition | In `setup()` method | Inline in any method |
| Attribute assignment | Required (`self.layer = ...`) | Not needed |
| Variable creation | In `setup()` only | Anywhere in method |
| Use case | Complex, reusable submodules | Simple, inline layers |

The `@compact` decorator [flax/linen/module.py:477-502]() marks methods as allowing inline submodule and variable creation.

Sources: [flax/linen/module.py:477-502]()

---

## Scope Hierarchy and Child Scopes

### Parent-Child Relationships

Scopes form a tree structure that mirrors the module hierarchy:

```mermaid
graph TB
    Root["Root Scope<br/>path=()"]
    Dense0["Dense_0 Scope<br/>path=('Dense_0',)"]
    Dense1["Dense_1 Scope<br/>path=('Dense_1',)"]
    BatchNorm["BatchNorm_0 Scope<br/>path=('Dense_0', 'BatchNorm_0')"]
    
    Root -->|"push('Dense_0')"| Dense0
    Root -->|"push('Dense_1')"| Dense1
    Dense0 -->|"push('BatchNorm_0')"| BatchNorm
```

**Diagram: Scope Hierarchy Tree**

### Creating Child Scopes

The `Scope.push()` method creates child scopes [flax/core/scope.py:600-638](). Name reservation tracks submodules and variables to prevent collisions [flax/core/scope.py:549-582]().

Sources: [flax/core/scope.py:549-582](), [flax/core/scope.py:600-638]()

---

## Code Reference Map

### Key Classes and Their Locations

| Class/Function | File | Lines | Purpose |
|----------------|------|-------|---------|
| `Module` | flax/linen/module.py | 983-1762 | Base class for neural network modules |
| `Scope` | flax/core/scope.py | 400-1025 | Functional core managing variables and RNGs |
| `Variable` | flax/core/scope.py | 321-368 | Mutable accessor for variables |
| `LazyRng` | flax/core/scope.py | 87-108 | Deferred RNG key generation |
| `@compact` | flax/linen/module.py | 477-502 | Decorator for inline submodule definition |

Sources: [flax/linen/module.py:477-502](), [flax/core/scope.py:87-368]()

---

# Page: Neural Network Layers

# Neural Network Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api_reference/flax.linen/layers.rst](docs/api_reference/flax.linen/layers.rst)
- [flax/linen/__init__.py](flax/linen/__init__.py)
- [flax/linen/activation.py](flax/linen/activation.py)
- [flax/linen/attention.py](flax/linen/attention.py)
- [flax/linen/combinators.py](flax/linen/combinators.py)
- [flax/linen/experimental/layers_with_named_axes.py](flax/linen/experimental/layers_with_named_axes.py)
- [flax/linen/fp8_ops.py](flax/linen/fp8_ops.py)
- [flax/linen/initializers.py](flax/linen/initializers.py)
- [flax/linen/linear.py](flax/linen/linear.py)
- [flax/linen/normalization.py](flax/linen/normalization.py)
- [flax/linen/pooling.py](flax/linen/pooling.py)
- [flax/linen/recurrent.py](flax/linen/recurrent.py)
- [flax/training/train_state.py](flax/training/train_state.py)
- [tests/linen/initializers_test.py](tests/linen/initializers_test.py)
- [tests/linen/linen_activation_test.py](tests/linen/linen_activation_test.py)
- [tests/linen/linen_attention_test.py](tests/linen/linen_attention_test.py)
- [tests/linen/linen_combinators_test.py](tests/linen/linen_combinators_test.py)
- [tests/linen/linen_linear_test.py](tests/linen/linen_linear_test.py)
- [tests/linen/linen_test.py](tests/linen/linen_test.py)

</details>



## Purpose and Scope

This page documents the built-in neural network layer implementations in the Flax Linen API. These are pre-implemented `Module` subclasses that provide common neural network building blocks such as linear transformations, convolutions, normalization, attention mechanisms, and recurrent cells.

For information about the `Module` base class and Scope system that underlies all layers, see [Module and Scope System](#2.1). For information about how layers are composed and transformed, see [Lifted Transformations](#2.3). For the NNX API's approach to layers, see [Neural Network Layers](#3.3).

## Layer Architecture Overview

All Linen layers are `Module` subclasses that follow the same lifecycle and state management patterns. Layers are organized into functional categories based on their computational purpose.

```mermaid
graph TB
    Module["nn.Module<br/>(flax/linen/module.py)"]
    
    subgraph Linear["Linear Layers"]
        Dense["nn.Dense<br/>(flax/linen/linear.py)"]
        DenseGeneral["nn.DenseGeneral<br/>(flax/linen/linear.py)"]
        Einsum["nn.Einsum<br/>(flax/linen/linear.py)"]
    end
    
    subgraph Conv["Convolutional Layers"]
        ConvLayer["nn.Conv<br/>(flax/linen/linear.py)"]
        ConvTranspose["nn.ConvTranspose<br/>(flax/linen/linear.py)"]
        ConvLocal["nn.ConvLocal<br/>(flax/linen/linear.py)"]
    end
    
    subgraph Norm["Normalization Layers"]
        BatchNorm["nn.BatchNorm<br/>(flax/linen/normalization.py)"]
        LayerNorm["nn.LayerNorm<br/>(flax/linen/normalization.py)"]
        GroupNorm["nn.GroupNorm<br/>(flax/linen/normalization.py)"]
        RMSNorm["nn.RMSNorm<br/>(flax/linen/normalization.py)"]
    end
    
    subgraph Attn["Attention Layers"]
        MHDPA["nn.MultiHeadDotProductAttention<br/>(flax/linen/attention.py)"]
        MHA["nn.MultiHeadAttention<br/>(flax/linen/attention.py)"]
        SelfAttention["nn.SelfAttention<br/>(flax/linen/attention.py)"]
    end
    
    subgraph RNN["Recurrent Layers"]
        LSTMCell["nn.LSTMCell<br/>(flax/linen/recurrent.py)"]
        GRUCell["nn.GRUCell<br/>(flax/linen/recurrent.py)"]
        ConvLSTMCell["nn.ConvLSTMCell<br/>(flax/linen/recurrent.py)"]
    end
    
    subgraph Stoch["Stochastic Layers"]
        Dropout["nn.Dropout<br/>(flax/linen/stochastic.py)"]
    end
    
    subgraph Other["Other Layers"]
        Embed["nn.Embed<br/>(flax/linen/linear.py)"]
    end
    
    Module --> Dense
    Module --> DenseGeneral
    Module --> Einsum
    Module --> ConvLayer
    Module --> ConvTranspose
    Module --> ConvLocal
    Module --> BatchNorm
    Module --> LayerNorm
    Module --> GroupNorm
    Module --> RMSNorm
    Module --> MHDPA
    Module --> MHA
    Module --> SelfAttention
    Module --> LSTMCell
    Module --> GRUCell
    Module --> ConvLSTMCell
    Module --> Dropout
    Module --> Embed
```

**Sources:** [flax/linen/module.py:983-1018](), [flax/linen/__init__.py:18-168]()

## Linear Layers

Linear layers perform affine transformations (matrix multiplications with optional bias) on input tensors. They are the fundamental building blocks for feedforward networks.

### Dense Layer

The `Dense` layer applies a linear transformation to the last dimension of the input: `y = xW + b`.

| Attribute | Type | Description |
|-----------|------|-------------|
| `features` | `int` | Number of output features |
| `use_bias` | `bool` | Whether to add a bias term (default: `True`) |
| `dtype` | `Dtype \| None` | Computation dtype (default: infer from input) |
| `param_dtype` | `Dtype` | Parameter initialization dtype (default: `float32`) |
| `precision` | `PrecisionLike` | JAX precision for dot product (default: `None`) |
| `kernel_init` | `Initializer` | Kernel weight initializer (default: `lecun_normal()`) |
| `bias_init` | `Initializer` | Bias initializer (default: `zeros_init()`) |

```mermaid
graph LR
    Input["Input<br/>[..., in_features]"]
    Kernel["kernel<br/>[in_features, features]"]
    Bias["bias<br/>[features]"]
    DotProduct["lax.dot_general"]
    Add["+"]
    Output["Output<br/>[..., features]"]
    
    Input --> DotProduct
    Kernel --> DotProduct
    DotProduct --> Add
    Bias --> Add
    Add --> Output
```

**Key Implementation Details:**

- Kernel shape is inferred from input: `(input.shape[-1], features)`
- Uses `lax.dot_general` for the matrix multiplication
- Supports custom dot_general implementations via `dot_general_cls`
- Parameters are created with `self.param()` in the `@compact` `__call__` method

**Sources:** [flax/linen/linear.py:64-191](), [tests/linen/linen_linear_test.py:33-66]()

### DenseGeneral Layer

`DenseGeneral` extends `Dense` to support transformations over arbitrary axes, including multiple output feature dimensions.

| Attribute | Type | Description |
|-----------|------|-------------|
| `features` | `int \| Sequence[int]` | Output feature dimension(s) |
| `axis` | `int \| Sequence[int]` | Input axes to apply transformation (default: `-1`) |
| `batch_dims` | `Sequence[int]` | Batch dimensions to preserve (default: `()`) |

**Example configurations:**
- `DenseGeneral(features=4)` - Equivalent to `Dense(4)`
- `DenseGeneral(features=(4, 5))` - Produces output shape `[..., 4, 5]`
- `DenseGeneral(features=(4, 5), axis=(1, -1))` - Transforms axes 1 and -1

**Sources:** [flax/linen/linear.py:64-191]()

### Einsum Layer

The `Einsum` layer provides a learnable kernel for Einstein summation operations, enabling arbitrary tensor contractions.

| Attribute | Type | Description |
|-----------|------|-------------|
| `shape` | `Shape` | Shape of the learnable kernel |
| `einsum_str` | `str \| None` | Einstein summation equation (e.g., `"abc,cde->abde"`) |
| `use_bias` | `bool` | Whether to add a bias (default: `True`) |

**Sources:** [flax/linen/__init__.py:92-100]()

## Convolutional Layers

Convolutional layers perform spatial transformations using learnable kernels that slide over the input.

### Conv Layer

The `Conv` layer implements N-dimensional convolution with flexible padding and stride options.

| Attribute | Type | Description |
|-----------|------|-------------|
| `features` | `int` | Number of output channels |
| `kernel_size` | `Sequence[int] \| int` | Convolution kernel size |
| `strides` | `Sequence[int] \| int` | Stride values (default: `1`) |
| `padding` | `PaddingLike` | Padding mode: `'SAME'`, `'VALID'`, or explicit (default: `'SAME'`) |
| `input_dilation` | `Sequence[int] \| int` | Input dilation factor (default: `1`) |
| `kernel_dilation` | `Sequence[int] \| int` | Kernel dilation (default: `1`) |
| `feature_group_count` | `int` | Number of feature groups for grouped convolution (default: `1`) |
| `use_bias` | `bool` | Whether to add bias (default: `True`) |

```mermaid
graph LR
    Input["Input<br/>[batch, spatial..., in_channels]"]
    Kernel["kernel<br/>[kernel_size..., in_channels, features]"]
    ConvOp["lax.conv_general_dilated"]
    Bias["bias<br/>[features]"]
    Add["+"]
    Output["Output<br/>[batch, spatial..., features]"]
    
    Input --> ConvOp
    Kernel --> ConvOp
    ConvOp --> Add
    Bias --> Add
    Add --> Output
```

**Supported Dimensions:** The same `Conv` class handles 1D, 2D, 3D, and higher-dimensional convolutions based on the input shape.

**Sources:** [flax/linen/__init__.py:92-100]()

### ConvTranspose Layer

`ConvTranspose` implements transposed (deconvolution) operations, commonly used in upsampling and generative models.

| Attribute | Type | Description |
|-----------|------|-------------|
| `features` | `int` | Number of output channels |
| `kernel_size` | `Sequence[int] \| int` | Convolution kernel size |
| `strides` | `Sequence[int] \| int` | Stride values (default: `1`) |
| `padding` | `PaddingLike` | Padding mode (default: `'SAME'`) |
| `kernel_dilation` | `Sequence[int] \| int` | Kernel dilation (default: `1`) |

**Sources:** [flax/linen/__init__.py:92-100]()

### ConvLocal Layer

`ConvLocal` implements locally connected layers where each spatial location has independent weights (no weight sharing).

**Sources:** [flax/linen/__init__.py:92-100]()

## Normalization Layers

Normalization layers stabilize training by normalizing activations across specified axes.

### Layer Types Comparison

| Layer | Normalization Axes | Learnable Parameters | Use Case |
|-------|-------------------|---------------------|----------|
| `BatchNorm` | Batch + spatial | scale, bias | CNNs, general purpose |
| `LayerNorm` | Feature dimension | scale, bias | Transformers, RNNs |
| `GroupNorm` | Channel groups | scale, bias | Small batch sizes |
| `RMSNorm` | Feature dimension | scale | Efficient alternative to LayerNorm |
| `InstanceNorm` | Spatial per-instance | scale, bias | Style transfer |

```mermaid
graph TB
    Input["Input Tensor"]
    
    subgraph BatchNorm["BatchNorm"]
        BN_Stats["Compute mean/var<br/>over batch + spatial"]
        BN_Norm["Normalize:<br/>(x - mean) / sqrt(var + eps)"]
        BN_Affine["Affine:<br/>scale * x + bias"]
        BN_EMA["Update EMA<br/>batch_stats"]
    end
    
    subgraph LayerNorm["LayerNorm"]
        LN_Stats["Compute mean/var<br/>over features"]
        LN_Norm["Normalize"]
        LN_Affine["Affine transform"]
    end
    
    subgraph GroupNorm["GroupNorm"]
        GN_Group["Split channels<br/>into groups"]
        GN_Stats["Compute mean/var<br/>per group"]
        GN_Norm["Normalize"]
        GN_Affine["Affine transform"]
    end
    
    Input --> BN_Stats
    Input --> LN_Stats
    Input --> GN_Group
    
    BN_Stats --> BN_Norm
    BN_Norm --> BN_Affine
    BN_Affine --> BN_EMA
    
    LN_Stats --> LN_Norm
    LN_Norm --> LN_Affine
    
    GN_Group --> GN_Stats
    GN_Stats --> GN_Norm
    GN_Norm --> GN_Affine
```

**Sources:** [flax/linen/normalization.py:1-188]()

### BatchNorm

`BatchNorm` normalizes over the batch dimension and maintains running statistics for inference.

| Attribute | Type | Description |
|-----------|------|-------------|
| `use_running_average` | `bool \| None` | Use running stats (None=auto-detect) |
| `axis` | `int` | Feature axis to normalize (default: `-1`) |
| `momentum` | `float` | EMA momentum for running stats (default: `0.99`) |
| `epsilon` | `float` | Numerical stability constant (default: `1e-5`) |
| `use_bias` | `bool` | Apply bias (default: `True`) |
| `use_scale` | `bool` | Apply scale (default: `True`) |
| `axis_name` | `str \| None` | Axis name for distributed sync |

**Key Feature:** BatchNorm maintains `batch_stats` collection containing running mean and variance:

```python
# During training (mutable=['batch_stats'])
y, updates = model.apply(variables, x, 
                         use_running_average=False,
                         mutable=['batch_stats'])

# During inference
y = model.apply(variables, x, use_running_average=True)
```

**Sources:** [flax/linen/normalization.py:1-188](), [tests/linen/linen_test.py:193-224]()

### LayerNorm

`LayerNorm` normalizes over feature dimensions, commonly used in Transformers.

| Attribute | Type | Description |
|-----------|------|-------------|
| `epsilon` | `float` | Numerical stability (default: `1e-6`) |
| `use_bias` | `bool` | Apply bias (default: `True`) |
| `use_scale` | `bool` | Apply scale (default: `True`) |
| `reduction_axes` | `Axes` | Axes to normalize over (default: `-1`) |

**Sources:** [flax/linen/__init__.py:117-125]()

### GroupNorm

`GroupNorm` divides channels into groups and normalizes within each group, independent of batch size.

| Attribute | Type | Description |
|-----------|------|-------------|
| `num_groups` | `int` | Number of groups to divide channels into |
| `group_size` | `int \| None` | Alternative: specify size per group |
| `epsilon` | `float` | Numerical stability (default: `1e-6`) |

**Sources:** [flax/linen/__init__.py:117-125]()

### RMSNorm

`RMSNorm` (Root Mean Square Normalization) is a simplified LayerNorm variant that only normalizes by RMS without centering.

**Formula:** `y = x / RMS(x) * scale` where `RMS(x) = sqrt(mean(x^2))`

**Sources:** [flax/linen/__init__.py:117-125]()

## Attention Layers

Attention mechanisms enable models to focus on relevant parts of the input sequence through learned attention weights.

### MultiHeadDotProductAttention

The core attention layer implementing scaled dot-product attention with multiple heads.

| Attribute | Type | Description |
|-----------|------|-------------|
| `num_heads` | `int` | Number of attention heads |
| `qkv_features` | `int \| None` | Dimension for Q, K, V projections |
| `out_features` | `int \| None` | Output dimension |
| `dropout_rate` | `float` | Dropout rate on attention weights (default: `0.0`) |
| `deterministic` | `bool \| None` | Disable dropout if `True` |
| `use_bias` | `bool` | Add bias to QKV projections (default: `True`) |
| `broadcast_dropout` | `bool` | Broadcast dropout mask (default: `True`) |
| `kernel_init` | `Initializer` | Weight initializer |
| `bias_init` | `Initializer` | Bias initializer |

```mermaid
graph TB
    Query["Query<br/>[batch, q_len, features]"]
    Key["Key<br/>[batch, kv_len, features]"]
    Value["Value<br/>[batch, kv_len, features]"]
    
    Q_Proj["query projection<br/>DenseGeneral"]
    K_Proj["key projection<br/>DenseGeneral"]
    V_Proj["value projection<br/>DenseGeneral"]
    
    Q_Split["Split into heads<br/>[batch, q_len, num_heads, head_dim]"]
    K_Split["Split into heads<br/>[batch, kv_len, num_heads, head_dim]"]
    V_Split["Split into heads<br/>[batch, kv_len, num_heads, head_dim]"]
    
    Attn["Attention Weights<br/>softmax(QK^T / sqrt(d))"]
    Drop["Dropout"]
    Weighted["Weighted Values<br/>Attn @ V"]
    
    Concat["Concatenate heads"]
    Out_Proj["output projection<br/>DenseGeneral"]
    Output["Output<br/>[batch, q_len, out_features]"]
    
    Query --> Q_Proj --> Q_Split
    Key --> K_Proj --> K_Split
    Value --> V_Proj --> V_Split
    
    Q_Split --> Attn
    K_Split --> Attn
    Attn --> Drop --> Weighted
    V_Split --> Weighted
    
    Weighted --> Concat --> Out_Proj --> Output
```

**Key Methods:**

- `__call__(inputs_q, inputs_kv=None, mask=None, deterministic=None)` - Main forward pass
- Supports self-attention (when `inputs_kv=None`) and cross-attention

**Sources:** [flax/linen/attention.py:47-179]()

### Helper Functions

| Function | Purpose |
|----------|---------|
| `dot_product_attention_weights()` | Computes attention weights from Q and K |
| `dot_product_attention()` | Complete attention computation including value weighting |
| `make_attention_mask()` | Creates binary attention masks |
| `make_causal_mask()` | Creates causal (autoregressive) masks |
| `combine_masks()` | Combines multiple mask arrays |

**Sources:** [flax/linen/attention.py:47-179]()

## Recurrent Layers

Recurrent layers process sequential data by maintaining hidden state across time steps.

### RNN Cell Base Class

All recurrent cells inherit from `RNNCellBase` which defines the interface:

```mermaid
classDiagram
    class RNNCellBase {
        +initialize_carry(rng, input_shape)
        +num_feature_axes: int
        +__call__(carry, inputs)
    }
    
    class LSTMCell {
        +features: int
        +gate_fn: Callable
        +__call__(carry, inputs)
    }
    
    class GRUCell {
        +features: int
        +gate_fn: Callable
        +__call__(carry, inputs)
    }
    
    class ConvLSTMCell {
        +features: int
        +kernel_size: Sequence[int]
        +__call__(carry, inputs)
    }
    
    class OptimizedLSTMCell {
        +features: int
        +__call__(carry, inputs)
    }
    
    RNNCellBase <|-- LSTMCell
    RNNCellBase <|-- GRUCell
    RNNCellBase <|-- ConvLSTMCell
    RNNCellBase <|-- OptimizedLSTMCell
```

**Sources:** [flax/linen/recurrent.py:57-79]()

### LSTMCell

Standard Long Short-Term Memory cell with input, forget, and output gates.

| Attribute | Type | Description |
|-----------|------|-------------|
| `features` | `int` | Number of output features |
| `gate_fn` | `Callable` | Activation for gates (default: `sigmoid`) |
| `activation_fn` | `Callable` | Activation for cell state (default: `tanh`) |
| `kernel_init` | `Initializer` | Weight initializer |
| `recurrent_kernel_init` | `Initializer` | Recurrent weight initializer |
| `bias_init` | `Initializer` | Bias initializer |

**Mathematical Formulation:**

```
i = σ(W_ii @ x + W_hi @ h + b_i)  # Input gate
f = σ(W_if @ x + W_hf @ h + b_f)  # Forget gate
g = tanh(W_ig @ x + W_hg @ h + b_g)  # Cell candidate
o = σ(W_io @ x + W_ho @ h + b_o)  # Output gate
c' = f ⊙ c + i ⊙ g              # New cell state
h' = o ⊙ tanh(c')                # New hidden state
```

**Usage Pattern:**

```python
cell = nn.LSTMCell(features=32)
carry = cell.initialize_carry(rng, input_shape=(batch_size, input_dim))

# Process sequence using nn.scan
lstm = nn.scan(
    nn.LSTMCell,
    variable_broadcast='params',
    split_rngs={'params': False}
)(features=32)

final_carry, outputs = lstm(carry, sequence_inputs)
```

**Sources:** [flax/linen/recurrent.py:81-198]()

### GRUCell

Gated Recurrent Unit with reset and update gates (simpler than LSTM).

| Attribute | Type | Description |
|-----------|------|-------------|
| `features` | `int` | Number of output features |
| `gate_fn` | `Callable` | Activation for gates (default: `sigmoid`) |
| `activation_fn` | `Callable` | Activation for hidden state (default: `tanh`) |

**Sources:** [flax/linen/__init__.py:127-137]()

### ConvLSTMCell

LSTM variant that replaces matrix multiplications with convolutions, suitable for spatial data.

| Attribute | Type | Description |
|-----------|------|-------------|
| `features` | `int` | Number of output channels |
| `kernel_size` | `Sequence[int]` | Convolution kernel size |
| `strides` | `Sequence[int] \| None` | Convolution strides |
| `padding` | `PaddingLike` | Padding mode (default: `'SAME'`) |

**Sources:** [flax/linen/__init__.py:127-137]()

## Stochastic Layers

### Dropout

`Dropout` randomly zeros elements of the input during training for regularization.

| Attribute | Type | Description |
|-----------|------|-------------|
| `rate` | `float` | Probability of dropping an element (default: `0.5`) |
| `broadcast_dims` | `Sequence[int]` | Dimensions to broadcast dropout mask |
| `deterministic` | `bool \| None` | If `True`, no dropout is applied |

**Usage Pattern:**

```python
class Model(nn.Module):
    @nn.compact
    def __call__(self, x, training=False):
        x = nn.Dense(128)(x)
        x = nn.Dropout(rate=0.5, deterministic=not training)(x)
        return nn.Dense(10)(x)

# Training
y = model.apply(variables, x, training=True, rngs={'dropout': dropout_rng})

# Inference
y = model.apply(variables, x, training=False)
```

**Sources:** [flax/linen/__init__.py:146]()

## Pooling Operations

Pooling operations downsample spatial dimensions by aggregating values within windows.

| Function | Operation | Description |
|----------|-----------|-------------|
| `max_pool` | Maximum | Takes max value in each window |
| `avg_pool` | Average | Computes mean in each window |
| `pool` | Custom | User-defined reduction function |

**Common Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `inputs` | `Array` | Input tensor |
| `window_shape` | `Sequence[int]` | Pooling window size |
| `strides` | `Sequence[int] \| None` | Stride values (default: same as window) |
| `padding` | `str` | `'VALID'` or `'SAME'` (default: `'VALID'`) |

**Sources:** [flax/linen/__init__.py:126]()

## Embedding Layers

### Embed

`Embed` creates learnable embeddings for discrete tokens, commonly used as the first layer in language models.

| Attribute | Type | Description |
|-----------|------|-------------|
| `num_embeddings` | `int` | Size of vocabulary |
| `features` | `int` | Embedding dimension |
| `dtype` | `Dtype \| None` | Embedding dtype (default: `float32`) |
| `param_dtype` | `Dtype` | Parameter dtype (default: `float32`) |
| `embedding_init` | `Initializer` | Embedding matrix initializer |

**Usage:**

```python
# Create embedding layer for vocabulary of 10000 tokens with 512-d embeddings
embed = nn.Embed(num_embeddings=10000, features=512)

# Forward pass with token indices
token_ids = jnp.array([[1, 42, 3, 7], [5, 2, 8, 0]])  # [batch, seq_len]
embeddings = embed(token_ids)  # [batch, seq_len, features]
```

**Sources:** [flax/linen/__init__.py:92-100]()

## Common Usage Patterns

### Compact Layer Definition

Most built-in layers use the `@compact` decorator to define parameters inline:

```python
class Dense(Module):
    features: int
    
    @compact
    def __call__(self, inputs):
        kernel = self.param('kernel', 
                           self.kernel_init, 
                           (inputs.shape[-1], self.features))
        y = jnp.dot(inputs, kernel)
        if self.use_bias:
            bias = self.param('bias', self.bias_init, (self.features,))
            y += bias
        return y
```

**Sources:** [flax/linen/linear.py:117-191]()

### Parameter Initialization

All layers support customizable initialization via `flax.linen.initializers`.

**Sources:** [flax/linen/__init__.py:86-91]()

### FP8 Quantization Support

Some layers support FP8 low-precision computation through specialized ops in `flax.linen.fp8_ops`:

| Class | Purpose |
|-------|---------|
| `Fp8DotGeneral` | FP8 dot product for Dense layers |
| `Fp8Einsum` | FP8 Einstein summation |

**Sources:** [flax/linen/fp8_ops.py:1-192]()

---

# Page: Lifted Transformations

# Lifted Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flax/core/axes_scan.py](flax/core/axes_scan.py)
- [flax/core/lift.py](flax/core/lift.py)
- [flax/core/scope.py](flax/core/scope.py)
- [flax/errors.py](flax/errors.py)
- [flax/linen/module.py](flax/linen/module.py)
- [flax/linen/transforms.py](flax/linen/transforms.py)
- [tests/core/core_lift_test.py](tests/core/core_lift_test.py)
- [tests/core/core_scope_test.py](tests/core/core_scope_test.py)
- [tests/core/design/core_attention_test.py](tests/core/design/core_attention_test.py)
- [tests/core/design/core_auto_encoder_test.py](tests/core/design/core_auto_encoder_test.py)
- [tests/core/design/core_big_resnets_test.py](tests/core/design/core_big_resnets_test.py)
- [tests/core/design/core_custom_vjp_test.py](tests/core/design/core_custom_vjp_test.py)
- [tests/core/design/core_dense_test.py](tests/core/design/core_dense_test.py)
- [tests/core/design/core_flow_test.py](tests/core/design/core_flow_test.py)
- [tests/core/design/core_resnet_test.py](tests/core/design/core_resnet_test.py)
- [tests/core/design/core_scan_test.py](tests/core/design/core_scan_test.py)
- [tests/core/design/core_vmap_test.py](tests/core/design/core_vmap_test.py)
- [tests/linen/linen_module_test.py](tests/linen/linen_module_test.py)
- [tests/linen/linen_transforms_test.py](tests/linen/linen_transforms_test.py)

</details>



## Purpose and Scope

This page explains how the Flax Linen API enables JAX transformations (`jax.jit`, `jax.vmap`, `jax.lax.scan`, `jax.vjp`, etc.) to operate on stateful `Module` instances and functional `Scope` objects. Because JAX transformations require pure, side-effect-free functions operating on JAX pytrees, Flax implements **lifted transformations** via `flax.core.lift` [flax/core/lift.py:1-37]() and `flax.linen.transforms` [flax/linen/transforms.py:15-24](). This system uses a split-and-merge mechanism (`_partial_pack`), scope deduplication, and placeholder types to manage state variables and PRNG sequences transparently.

---

## 1. Overview of Linen Lifted Transformations

Standard JAX transformations cannot directly inspect or mutate Python objects or side-channel states like parameters, batch statistics, or PRNG keys. Flax bridges this gap by intercepting the user function, extracting all variable collections and RNG states from the `Scope` tree into pure PyTree arrays, passing them through the JAX transform, and reconstructing the `Scope` and `Module` hierarchy inside the transformed execution.

```mermaid
graph TB
    UserCall["User Call<br/>nn.jit(Model().apply)(variables, x)"]
    GetScopes["get_module_scopes()<br/>flax/linen/transforms.py"]
    Pack["_partial_pack()<br/>flax/core/lift.py"]
    JaxTransform["JAX Transform<br/>jax.jit / jax.vmap / jax.lax.scan"]
    ScopeFn["scope_fn<br/>rebuilds Scope & Variables"]
    UserBody["Module Method Execution<br/>__call__ / setup"]
    
    UserCall --> GetScopes
    GetScopes --> Pack
    Pack -->|"pure variable arrays & RNGs"| JaxTransform
    JaxTransform --> ScopeFn
    ScopeFn --> UserBody
    UserBody -->|"updated variables"| ScopeFn
    ScopeFn -->|"repacked outputs"| JaxTransform
```

Sources: [flax/core/lift.py:125-215](), [flax/linen/transforms.py:118-193]()

---

## 2. The Split and Merge Mechanism: `_partial_pack`

The foundational building block for all lifted transformations in Flax is `_partial_pack` defined in `flax/core/lift.py` [flax/core/lift.py:125-215](). It decouples the stateful scope tree from the functional execution core.

### Architecture of State Packing

```mermaid
graph LR
    subgraph "Extraction Phase"
      ScopeTree["Scope Tree<br/>flax.core.Scope"] --> Dedup["_dedup_scopes()<br/>flax/core/lift.py"]
      Dedup --> Filter["group_collections()<br/>in_variable_filters / rng_filters"]
      Filter --> VariableGroups["Variable Groups & RNG Groups<br/>Tuple of FrozenDicts"]
    end
    
    subgraph "Execution & Re-entry"
      VariableGroups --> ScopeFn["scope_fn()<br/>flax/core/lift.py"]
      ScopeFn --> Rebuild["Reconstruct Scopes<br/>scope.push() / variables update"]
      Rebuild --> InnerFn["Inner Transformed Function"]
    end
```

### Key Steps in `_partial_pack`
1. **Scope Flattening and Deduplication (`_dedup_scopes`)**: Flattens the tree of `Scope` objects and deduplicates shared references while preserving evaluation order [flax/core/lift.py:87-106]().
2. **Collection Grouping (`group_collections`)**: Groups variables into input/output collections based on collection filters (e.g., `params`, `batch_stats`) [flax/core/lift.py:152-156]().
3. **Immutability Enforcement**: Automatically freezes variable collections that are designated as input-only (not present in `out_variable_filters`) to catch accidental mutations inside transformed blocks [flax/core/lift.py:161-170]().
4. **`scope_fn` Generation**: Returns a pure function (`scope_fn`) that accepts the packed variable and RNG groups, reconstructs the nested `Scope` hierarchy, and executes the inner body [flax/core/lift.py:179-215]().

Sources: [flax/core/lift.py:87-215]()

---

## 3. Module Argument Lifting and Placeholders

When modules or variables are passed as arguments or attributes to transformed methods, Flax uses placeholder mechanisms (`VariablePlaceholder` and `InstancePlaceholder`) to maintain JAX pytree compatibility.

### Key Components

- **`VariablePlaceholder`** [flax/linen/transforms.py:81-88](): A JAX-compatible struct marking a `Variable` instance during argument traversal.
- **`InstancePlaceholder`** [flax/linen/transforms.py:90-97](): Marks a bound `Module` instance and its attributes when passed into a transformed boundary.
- **`get_module_scopes()`** [flax/linen/transforms.py:118-193](): Recursively scans a bound `Module`, its dataclass attributes (including nested submodules and pytrees), and any positional/keyword arguments to extract all associated `Scope` objects [flax/linen/transforms.py:144-192]().
- **`set_module_scopes()`** [flax/linen/transforms.py:195-250](): Rehydrates modules and placeholders with active scopes after a JAX transform returns.

```mermaid
graph TB
    ModuleArg["Module / Variable Instance<br/>passed to transformed method"]
    CheckType["isinstance(x, Variable or Module)"]
    ExtractScope["Extract Scope reference<br/>scope.append(x.scope)"]
    CreatePlaceholder["Replace with VariablePlaceholder<br/>or InstancePlaceholder"]
    JaxCompatible["JAX PyTree Compatible Arguments"]
    
    ModuleArg --> CheckType
    CheckType -->|Yes| ExtractScope
    ExtractScope --> CreatePlaceholder
    CreatePlaceholder --> JaxCompatible
    CheckType -->|No| JaxCompatible
```

Sources: [flax/linen/transforms.py:81-193]()

---

## 4. Specific Lifted Transformations

Flax provides lifted equivalents for standard JAX transformations in `flax.core.lift` and `flax.linen`.

### Compilation (`jit`)
`lift.jit` (exposed as `nn.jit`) wraps `jax.jit`. It packs module scopes and variables into positional arguments, compiles the underlying `scope_fn`, and re-assigns outputs to the module structure [flax/core/lift.py]() [tests/linen/linen_transforms_test.py:93-128]().

### Vectorization (`vmap`)
`lift.vmap` (exposed as `nn.vmap`) extends `jax.vmap` to handle axis mapping across state variables and RNG keys. Through `variable_axes` and `split_rngs`, users specify which parameter collections are batched along specific axes and which RNG streams are split per batch element [tests/core/core_lift_test.py:30-36]().

### Sequential Iteration (`scan`)
Flax implements `scan` in `flax/core/axes_scan.py` [flax/core/axes_scan.py:60-113]() and `flax.core.lift`. It wraps `jax.lax.scan` to support stateful recurrent updates (e.g., in RNN cells or Transformer layers) where loop carries include variable collections and intermediate activations.

```mermaid
graph LR
    ScanInput["Broadcast Inputs & Carry Variables"] --> ScanFn["scan_fn<br/>flax/core/axes_scan.py"]
    ScanFn --> TransposeFront["transpose_to_front()<br/>Align scan axes"]
    TransposeFront --> JaxScan["jax.lax.scan()<br/>Loop body execution"]
    JaxScan --> BodyFn["body_fn<br/>Updates Scope & Carry"]
    BodyFn --> TransposeBack["transpose_from_front()<br/>Restore output shapes"]
    TransposeBack --> ScanOutput["Final Carry & Scanned Outputs"]
```

Sources: [flax/core/axes_scan.py:60-144](), [tests/core/core_lift_test.py:124-179]()

### Automatic Differentiation (`vjp`, `jvp`, `grad`)
Lifted autodiff transformations (`lift.vjp`, `lift.jvp`, and `lift.custom_vjp`) allow gradients to flow through stateful parameter collections. They track parameter scopes during the forward pass and return gradient dictionaries matching the nested structure of the `params` collection [flax/core/lift.py]() [tests/core/core_lift_test.py:81-123]().

---

## Summary of Lifted Transform Functions

| Transformation | Core Function / Module | Purpose | Key File Pointers |
|----------------|------------------------|---------|-------------------|
| **JIT Compilation** | `lift.jit` / `nn.jit` | Compiles stateful module methods with JAX tracer caching | [flax/core/lift.py]() |
| **Vectorization** | `lift.vmap` / `nn.vmap` | Maps module execution across batch/device axes | [flax/core/lift.py]() |
| **Sequential Scan** | `scan` / `nn.scan` | Efficient recurrent loops with state carry and broadcast support | [flax/core/axes_scan.py:60-113]() |
| **Gradients (VJP/JVP)** | `lift.vjp`, `lift.jvp` | Computes vector-Jacobian and Jacobian-vector products over parameters | [flax/core/lift.py:81-123]() |
| **Control Flow** | `lift.cond`, `lift.while_loop` | Stateful conditional branches and while loops | [flax/core/lift.py:124-205]() |

Sources: [flax/core/lift.py](), [flax/core/axes_scan.py:60-113](), [flax/linen/transforms.py:15-24]()

---

# Page: SPMD Parallelism

# SPMD Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/flip/2396-rnn.md](docs/flip/2396-rnn.md)
- [docs/flip/2434-general-metadata.md](docs/flip/2434-general-metadata.md)
- [examples/nnx_toy_examples/10_fsdp_and_optimizer.py](examples/nnx_toy_examples/10_fsdp_and_optimizer.py)
- [flax/core/meta.py](flax/core/meta.py)
- [flax/core/spmd.py](flax/core/spmd.py)
- [flax/linen/partitioning.py](flax/linen/partitioning.py)
- [flax/linen/spmd.py](flax/linen/spmd.py)
- [flax/nnx/spmd.py](flax/nnx/spmd.py)
- [tests/core/core_meta_test.py](tests/core/core_meta_test.py)
- [tests/linen/linen_meta_test.py](tests/linen/linen_meta_test.py)
- [tests/linen/partitioning_test.py](tests/linen/partitioning_test.py)
- [tests/nnx/optimizer_test.py](tests/nnx/optimizer_test.py)
- [tests/nnx/spmd_test.py](tests/nnx/spmd_test.py)

</details>



This document describes Linen's SPMD (Single Program, Multiple Data) parallelism system, which enables distributed training across multiple devices using logical axis annotations. The system provides an abstraction layer between model definitions and physical device meshes through "logical axis names" that are mapped to actual mesh dimensions at runtime.

For NNX's SPMD features, see [SPMD Parallelism](#3.5). For general distributed training utilities, see [Distributed Training Utilities](#4.3).

## Overview

Linen's SPMD system separates the concerns of model architecture from device topology. Instead of hard-coding mesh axis names (like `'data'`, `'model'`) directly into parameter specifications, you define **logical axis names** (like `'embed'`, `'heads'`, `'mlp'`) that describe the semantic meaning of each dimension. These logical names are then mapped to physical mesh axes through configurable **axis rules**.

**Core Components:**

Diagram: Linen SPMD Core Architecture
```mermaid
graph TB
    subgraph "Model Definition"
        Init["with_logical_partitioning()<br/>Initializer Wrapper<br/>flax/linen/spmd.py"]
        Param["Parameter with<br/>Partitioned Metadata<br/>flax/core/meta.py"]
        Init --> Param
    end
    
    subgraph "Axis Mapping"
        Rules["logical_axis_rules()<br/>Context Manager<br/>flax/core/spmd.py"]
        LogicalNames["Logical Axis Names<br/>('embed', 'heads')"]
        MeshNames["Mesh Axis Names<br/>('data', 'model')"]
        Rules --> LogicalNames
        LogicalNames --> Converter["logical_to_mesh_axes()<br/>flax/linen/spmd.py"]
        Converter --> MeshNames
    end
    
    subgraph "Runtime Constraint"
        Constraint["with_logical_constraint()<br/>flax/linen/spmd.py"]
        PartitionSpec["jax.sharding.PartitionSpec"]
        Constraint --> PartitionSpec
    end
    
    Param --> LogicalNames
    MeshNames --> PartitionSpec
```

Sources: [flax/linen/spmd.py:1-25](), [flax/core/meta.py:228-338](), [flax/core/spmd.py:19-58]()

## Logical Axis Names and Rules

### Defining Axis Rules

Axis rules map logical dimension names to physical mesh axis names. Rules are defined as tuples of `(logical_name, mesh_name)` pairs and are processed in priority order.

Diagram: Logical-to-Mesh Rule Resolution Flow
```mermaid
graph LR
    subgraph "Rule Priority"
        R1["('batch', 'data')"]
        R2["('embed', 'model')"]
        R3["('heads', 'model')"]
        R4["('mlp', 'model')"]
    end
    
    subgraph "Array Dimensions"
        A1["batch: 32"]
        A2["seq_len: 128"]
        A3["embed: 512"]
    end
    
    subgraph "Mapping Result"
        M1["PartitionSpec('data', None, 'model')"]
    end
    
    R1 --> M1
    R2 --> M1
    A1 --> M1
    A2 --> M1
    A3 --> M1
```

**Setting Rules:**

The `logical_axis_rules()` context manager establishes the mapping for a code block [flax/core/spmd.py:125-133]():

```python
from flax.linen import spmd

rules = [
    ('batch', 'data'),
    ('embed', 'model'),
    ('heads', 'model'),
    ('mlp', 'model'),
]

with spmd.logical_axis_rules(rules):
    # Code here uses these rules
    variables = model.init(...)
```

Rules can be retrieved with `get_logical_axis_rules()` [flax/core/spmd.py:119-121]().

### Rule Resolution Algorithm

The `logical_to_mesh_axes()` function converts logical names to mesh axes [flax/linen/spmd.py:114-158]() via `_logical_to_mesh_axes()` [flax/linen/spmd.py:76-111]():

1. Initialize result array with `_unassigned_axis` sentinels for string names, keeping `None` and special values as-is [flax/linen/spmd.py:98-102]().
2. Iterate through rules in priority order [flax/linen/spmd.py:103]().
3. For each rule `(rule_model_name, rule_mesh_names)` [flax/linen/spmd.py:103]():
   - If `rule_model_name` appears in `array_dim_names` [flax/linen/spmd.py:104]().
   - And the mesh assignment is free (`_mesh_assignment_free`) [flax/linen/spmd.py:107]().
   - And the position is still `_unassigned_axis` [flax/linen/spmd.py:108]().
   - Assign `rule_mesh_names` to that position [flax/linen/spmd.py:110]().
4. Replace remaining `_unassigned_axis` with `None` (unsharded) and return a `jax.sharding.PartitionSpec` [flax/linen/spmd.py:157-158]().

**Example:**

```python
# Array with dimensions: ('batch', 'length', 'heads', 'features')
# Rules: [('batch', 'X'), ('features', 'X'), ('heads', 'Y'), ('batch', 'Z')]

logical_names = ('batch', 'length', 'heads', 'features')
result = logical_to_mesh_axes(logical_names)
# Result: PartitionSpec('X', None, 'Y', None)
```

Sources: [flax/linen/spmd.py:76-158](), [flax/linen/spmd.py:65-74]()

## The Partitioned Metadata System

### AxisMetadata Base Class

`AxisMetadata` is an abstract base class defined in `flax/core/meta.py` for attaching metadata to variables across lifted transformations [flax/core/meta.py:39-107]():

Diagram: AxisMetadata Hierarchy
```mermaid
classDiagram
    class AxisMetadata {
        <<abstract>>
        +unbox() A
        +replace_boxed(val) AxisMetadata
        +add_axis(index, params) AxisMetadata
        +remove_axis(index, params) AxisMetadata
    }
    
    class Partitioned {
        -value: A
        -names: LogicalNames
        -mesh: jax.sharding.Mesh
        -unbox() A
        +replace_boxed(val) Partitioned
        +add_axis(index, params) Partitioned
        +remove_axis(index, params) Partitioned
        +get_partition_spec() PartitionSpec
        +with_mesh(mesh) Partitioned
    }
    
    class LogicallyPartitioned {
        -value: A
        -names: LogicalNames
        -unbox() A
        +replace_boxed(val) LogicallyPartitioned
        +add_axis(index, params) LogicallyPartitioned
        +remove_axis(index, params) LogicallyPartitioned
    }
    
    AxisMetadata <|-- Partitioned
    AxisMetadata <|-- LogicallyPartitioned
```

Sources: [flax/core/meta.py:39-107](), [flax/core/meta.py:228-338](), [flax/linen/spmd.py:217-248]()

### Partitioned Class

The `Partitioned` class wraps parameter values with sharding metadata [flax/core/meta.py:228-338]().

**Key Methods:**
- `unbox()`: Returns the wrapped value [flax/core/meta.py:246-247]().
- `get_partition_spec()`: Converts logical names to `PartitionSpec` using current axis rules [flax/core/meta.py:249-262]().
- `add_axis(index, params)`: Inserts a new axis name when transformations like `vmap` add dimensions [flax/core/meta.py:264-275]().
- `remove_axis(index, params)`: Removes an axis name when transformations like `scan` remove dimensions [flax/core/meta.py:277-287]().

**Transformation Compatibility:**

The `add_axis` and `remove_axis` methods enable `Partitioned` metadata to work correctly with lifted transformations [flax/core/meta.py:88-129]():

Diagram: Transformation Axis Propagation
```mermaid
graph TD
    Original["Partitioned(value, ('batch', 'embed'))"]
    
    VMap["nn.vmap adds axis at index 0"]
    AfterVMap["Partitioned(value, ('layers', 'batch', 'embed'))"]
    
    Scan["nn.scan removes axis at index 0"]
    AfterScan["Partitioned(value, ('batch', 'embed'))"]
    
    Original --> VMap
    VMap --> AfterVMap
    AfterVMap --> Scan
    Scan --> AfterScan
```

Sources: [flax/core/meta.py:39-107](), [flax/core/meta.py:228-338]()

### LogicallyPartitioned Class

`LogicallyPartitioned` is a simpler variant for Linen that stores logical axis names alongside model variables without requiring an explicit mesh context during initialization [flax/linen/spmd.py:217-248]().

Sources: [flax/linen/spmd.py:217-248]()

## Annotating Parameters

### with_logical_partitioning Wrapper

The `with_logical_partitioning()` function wraps parameter initializers to attach logical axis names [flax/linen/spmd.py:251-272]().

**Usage Example:**

```python
import flax.linen as nn
from flax.linen import spmd

class TransformerBlock(nn.Module):
    features: int
    num_heads: int
    
    @nn.compact
    def __call__(self, x):
        qkv_kernel = self.param(
            'qkv_kernel',
            spmd.with_logical_partitioning(
                nn.initializers.lecun_normal(),
                names=('embed', 'heads', 'kv')
            ),
            (self.features, 3, self.num_heads, self.features // self.num_heads)
        )
        return x @ qkv_kernel
```

Diagram: Initializer Wrapping Process
```mermaid
sequenceDiagram
    participant User
    participant Wrapper as with_logical_partitioning
    participant Init as Initializer Function
    participant Param as Parameter
    
    User->>Wrapper: Call with (init_fn, names)
    Wrapper->>Init: Execute init_fn(rng, shape, dtype)
    Init->>Wrapper: Return initialized array
    Wrapper->>Param: Wrap in LogicallyPartitioned(array, names)
    Param->>User: Return partitioned parameter
```

Sources: [flax/linen/spmd.py:251-272]()

## Applying Sharding Constraints

### with_logical_constraint Function

The `with_logical_constraint()` function applies JAX sharding constraints based on logical axis names [flax/linen/spmd.py:181-214]().

**Internal Process:**

Diagram: Sharding Constraint Application
```mermaid
graph TB
    Input["Input Array + Logical Names"]
    
    Convert["logical_to_mesh_axes()"]
    PartitionSpec["PartitionSpec"]
    
    JAXConstraint["_with_sharding_constraint() / lax.with_sharding_constraint()"]
    Output["Constrained Array"]
    
    Input --> Convert
    Convert --> PartitionSpec
    PartitionSpec --> JAXConstraint
    Input --> JAXConstraint
    JAXConstraint --> Output
```

**Usage Example:**

```python
@nn.compact
def __call__(self, x):
    x = spmd.with_logical_constraint(
        x,
        ('batch', None, 'embed')
    )
    return nn.Dense(features=self.features)(x)
```

Sources: [flax/linen/spmd.py:181-214](), [flax/linen/spmd.py:114-158]()

## Complete Workflow Example

Diagram: End-to-End Distributed Training Sequence
```mermaid
sequenceDiagram
    participant Setup as Setup Phase
    participant Init as Initialization
    participant Apply as Apply Phase
    participant JAX as JAX/XLA
    
    Setup->>Setup: Define logical_axis_rules
    Setup->>Setup: Create jax.sharding.Mesh
    
    Init->>Init: Call model.init()
    Init->>Init: Execute with_logical_partitioning
    Init->>Init: Parameters wrapped in LogicallyPartitioned
    
    Apply->>Apply: Call model.apply()
    Apply->>Apply: Extract parameters
    Apply->>Apply: Convert LogicallyPartitioned -> Partitioned
    Apply->>Apply: Call logical_to_mesh_axes
    Apply->>JAX: with_sharding_constraint()
    JAX->>JAX: Compile with sharding
    JAX->>Apply: Return sharded computation
```

Sources: [flax/linen/spmd.py:1-272](), [flax/core/spmd.py:19-58]()

## Utility Functions

### logical_to_mesh and logical_to_mesh_sharding

- `logical_to_mesh(tree, rules)`: Applies `logical_to_mesh_axes()` to pytrees of logical `PartitionSpec`s [flax/linen/spmd.py:161-167]().
- `logical_to_mesh_sharding(tree, mesh, rules)`: Converts pytrees of logical `PartitionSpec`s to `jax.sharding.NamedSharding` objects [flax/linen/spmd.py:170-178]().

Sources: [flax/linen/spmd.py:161-178]()

## Summary Table

| Component | Purpose | Key Functions/Classes |
|-----------|---------|----------------------|
| Axis Rules | Map logical names to mesh names | `logical_axis_rules()`, `get_logical_axis_rules()` [flax/core/spmd.py:114-133]() |
| Metadata System | Attach sharding info to parameters | `AxisMetadata`, `Partitioned`, `LogicallyPartitioned` [flax/core/meta.py:39-107](), [flax/linen/spmd.py:217-248]() |
| Initializer Wrapper | Annotate parameters during init | `with_logical_partitioning()` [flax/linen/spmd.py:251-272]() |
| Constraint Application | Apply sharding at runtime | `with_logical_constraint()` [flax/linen/spmd.py:181-214]() |
| Conversion Utilities | Transform logical specs to mesh specs | `logical_to_mesh_axes()`, `logical_to_mesh()` [flax/linen/spmd.py:114-167]() |

Sources: [flax/linen/spmd.py:1-272](), [flax/core/spmd.py:1-58](), [flax/core/meta.py:1-338]()

---

# Page: Module Lifecycle and Introspection

# Module Lifecycle and Introspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer_notes/module_lifecycle.rst](docs/developer_notes/module_lifecycle.rst)
- [docs/glossary.rst](docs/glossary.rst)
- [docs/guides/converting_and_upgrading/convert_pytorch_to_flax.rst](docs/guides/converting_and_upgrading/convert_pytorch_to_flax.rst)
- [docs/guides/flax_fundamentals/rng_guide.ipynb](docs/guides/flax_fundamentals/rng_guide.ipynb)
- [docs/guides/flax_fundamentals/rng_guide.md](docs/guides/flax_fundamentals/rng_guide.md)
- [docs/guides/flax_sharp_bits.ipynb](docs/guides/flax_sharp_bits.ipynb)
- [docs/guides/flax_sharp_bits.md](docs/guides/flax_sharp_bits.md)
- [flax/core/axes_scan.py](flax/core/axes_scan.py)
- [flax/core/lift.py](flax/core/lift.py)
- [flax/core/scope.py](flax/core/scope.py)
- [flax/errors.py](flax/errors.py)
- [flax/linen/module.py](flax/linen/module.py)
- [flax/linen/summary.py](flax/linen/summary.py)
- [flax/linen/transforms.py](flax/linen/transforms.py)
- [tests/core/core_lift_test.py](tests/core/core_lift_test.py)
- [tests/core/core_scope_test.py](tests/core/core_scope_test.py)
- [tests/linen/linen_module_test.py](tests/linen/linen_module_test.py)
- [tests/linen/linen_transforms_test.py](tests/linen/linen_transforms_test.py)
- [tests/linen/summary_test.py](tests/linen/summary_test.py)

</details>



This page documents the lifecycle phases of a Flax Linen `Module`, from class definition through initialization and execution (`setup()`, `@compact`, `init()`, and `apply()`). It also covers module introspection tools such as `tabulate()` / model summaries, and keyword-only dataclasses (`kw_only`).

---

## Purpose and Scope

The Flax Linen API uses a functional core (`flax.core`) wrapped in an object-oriented `Module` abstraction. Understanding the lifecycle of a `Module`—how it transitions from an unbound Python class definition to a bound, stateful entity during `init()` or `apply()`—is essential for building robust neural network architectures and debugging tracing errors. Furthermore, introspection utilities like `nn.tabulate()` allow developers to inspect intermediate activation shapes, parameter counts, and FLOPs without allocating runtime memory.

Sources: [flax/linen/module.py:15-52](), [flax/linen/summary.py:15-50]()

---

## Module Lifecycle Phases

A Linen `Module` progresses through distinct lifecycle phases:

| Phase | Trigger | Purpose | Key Methods |
|-------|---------|---------|-------------|
| **Class Definition** | Class creation | Transform class into dataclass, wrap methods | `__init_subclass__` |
| **Instantiation** | Constructor call | Create module instance with attributes | `__init__` (generated by dataclass) |
| **Binding** | First method call or explicit `bind()` | Attach scope, run `setup()` | `setup()` |
| **Initialization** | `init()` call | Create and initialize variables | `init()`, parameter/variable creation |
| **Application** | `apply()` call | Execute with existing variables | `apply()`, computation |

Sources: [flax/linen/module.py:983-1165](), [flax/linen/module.py:1167-1301](), [flax/linen/module.py:1478-1624]()

### Module Lifecycle Flow Diagram

```mermaid
graph TB
    ClassDef["Class Definition<br/>(MyModule inherits nn.Module)"]
    InitSubclass["__init_subclass__()"]
    DataclassTransform["_customized_dataclass_transform()"]
    WrapMethods["_wrap_module_attributes()"]
    
    Instantiation["Module Instantiation<br/>(MyModule(args))"]
    Instance["Module Instance<br/>(unbound)"]
    
    FirstCall["First Method Call<br/>or init()/apply()"]
    TrySetup["_try_setup()"]
    SetupCheck{"setup_called?"}
    SetupMethod["setup()"]
    BoundModule["Bound Module<br/>(has scope)"]
    
    InitPath["init() path"]
    InitScope["Create scope with<br/>mutable=['params']"]
    CallMethod["Execute method"]
    CollectVars["Collect variables"]
    ReturnInit["Return variables"]
    
    ApplyPath["apply() path"]
    ApplyScope["Create scope with<br/>existing variables"]
    Execute["Execute method"]
    ReturnOutput["Return output"]
    
    ClassDef --> InitSubclass
    InitSubclass --> DataclassTransform
    InitSubclass --> WrapMethods
    DataclassTransform --> Instantiation
    WrapMethods --> Instantiation
    
    Instantiation --> Instance
    Instance --> FirstCall
    
    FirstCall --> TrySetup
    TrySetup --> SetupCheck
    SetupCheck -->|No| SetupMethod
    SetupCheck -->|Yes| BoundModule
    SetupMethod --> BoundModule
    
    BoundModule --> InitPath
    BoundModule --> ApplyPath
    
    InitPath --> InitScope
    InitScope --> CallMethod
    CallMethod --> CollectVars
    CollectVars --> ReturnInit
    
    ApplyPath --> ApplyScope
    ApplyScope --> Execute
    Execute --> ReturnOutput
```

Sources: [flax/linen/module.py:1033-1165](), [flax/linen/module.py:1167-1301](), [flax/linen/module.py:1478-1624]()

---

## Keyword-Only Dataclasses (`kw_only`)

Flax Linen modules are implemented as customized dataclasses [flax/linen/module.py:1033-1053](). By default, dataclass fields can be passed positionally or via keyword arguments. However, complex neural network layers often evolve by adding configuration fields, where positional arguments become brittle.

Flax supports keyword-only arguments via the `kw_only` parameter in `__init_subclass__` or through `flax.linen.kw_only_dataclasses`:

```python
class MyLayer(nn.Module, kw_only=True):
    features: int
    use_bias: bool = True

    @nn.compact
    def __call__(self, x):
        return nn.Dense(self.features, use_bias=self.use_bias)(x)

# Instantiation requires keyword arguments:
layer = MyLayer(features=64, use_bias=False)
```

Sources: [flax/linen/module.py:61-61](), [flax/linen/module.py:1033-1053]()

---

## Module Introspection and Tabulation (`tabulate()`)

Flax provides rich introspection utilities to inspect module hierarchies, parameter counts, input/output shapes, and FLOPs without executing real computations. The primary entry point for this is `nn.tabulate()` in `flax/linen/summary.py` [flax/linen/summary.py:174-186]().

### How `tabulate` Works

`nn.tabulate` wraps a `Module` initialization and forward pass using `jax.eval_shape` under the hood. This runs the tracing and shape inference logic without allocating physical device memory or executing floating-point arithmetic (unless FLOP counting is requested via custom interpreters).

```python
import flax.linen as nn
import jax
import jax.numpy as jnp

class Foo(nn.Module):
    @nn.compact
    def __call__(self, x):
        h = nn.Dense(4)(x)
        return nn.Dense(2)(h)

x = jnp.ones((16, 9))
tabulate_fn = nn.tabulate(
    Foo(), jax.random.key(0), compute_flops=True, compute_vjp_flops=True
)
print(tabulate_fn(x))
```

### Table and Row Data Structures

The tabulation system populates a `Table` consisting of `Row` dataclass instances [flax/linen/summary.py:104-134]():

- `path`: Tuple of strings representing the submodule path (e.g., `('block1', 'conv')`).
- `module_copy`: A shallow copy of the module instance at that node.
- `method`: The module method called (e.g., `'__call__'`).
- `inputs`: Captured inputs to the module method.
- `outputs`: Captured outputs (or intermediates via `sow()`).
- `module_variables`: Local variables defined directly within the module.
- `counted_variables`: Variables included according to the summary depth.
- `flops`: Estimated FLOPs cost for the forward pass.
- `vjp_flops`: Estimated FLOPs cost for the backward pass.

Sources: [flax/linen/summary.py:104-173](), [flax/linen/summary.py:174-186]()

### Tabulation Data Flow Diagram

```mermaid
graph TB
    TabulateCall["nn.tabulate(module, rngs, ...)"]
    EvalShape["jax.eval_shape() trace"]
    CaptureIntermediates["Capture inputs, outputs, variables"]
    BuildRow["Construct Row objects"]
    BuildTable["Assemble Table (List[Row])"]
    RenderRich["Render Rich Console Table"]
    
    TabulateCall --> EvalShape
    EvalShape --> CaptureIntermediates
    CaptureIntermediates --> BuildRow
    BuildRow --> BuildTable
    BuildTable --> RenderRich
```

Sources: [flax/linen/summary.py:174-220]()

---

## Summary of Key Classes and Methods

| Class/Method | File Location | Purpose |
|--------------|---------------|---------|
| `Module.__init_subclass__` | [flax/linen/module.py:1033-1053]() | Transform subclass to dataclass, wrap methods |
| `Module.setup()` | [flax/linen/module.py:1303-1322]() | User-defined structure initialization |
| `Module.init()` | [flax/linen/module.py:1478-1552]() | Create and initialize variables |
| `Module.apply()` | [flax/linen/module.py:1554-1624]() | Execute with existing variables |
| `@compact` | [flax/linen/module.py:477-503]() | Decorator for inline submodule definition |
| `nn.tabulate` | [flax/linen/summary.py:174-186]() | Generate tabular summary of module structure and shapes |
| `Row` | [flax/linen/summary.py:104-134]() | Represents a single row in the summary table |
| `_ModuleInternalState` | [flax/linen/module.py:787-837]() | Tracks ephemeral module execution state |

Sources: [flax/linen/module.py:1-2653](), [flax/linen/summary.py:1-776]()

---

# Page: Flax NNX API

# Flax NNX API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_nnx/guides/demo.ipynb](docs_nnx/guides/demo.ipynb)
- [docs_nnx/guides/demo.md](docs_nnx/guides/demo.md)
- [docs_nnx/guides/performance.ipynb](docs_nnx/guides/performance.ipynb)
- [docs_nnx/guides/performance.md](docs_nnx/guides/performance.md)
- [docs_nnx/guides/pytree.ipynb](docs_nnx/guides/pytree.ipynb)
- [docs_nnx/guides/pytree.md](docs_nnx/guides/pytree.md)
- [docs_nnx/guides/randomness.ipynb](docs_nnx/guides/randomness.ipynb)
- [docs_nnx/guides/randomness.md](docs_nnx/guides/randomness.md)
- [docs_nnx/nnx_basics.ipynb](docs_nnx/nnx_basics.ipynb)
- [docs_nnx/nnx_basics.md](docs_nnx/nnx_basics.md)
- [flax/nnx/__init__.py](flax/nnx/__init__.py)
- [flax/nnx/graph.py](flax/nnx/graph.py)
- [flax/nnx/graphlib.py](flax/nnx/graphlib.py)
- [flax/nnx/helpers.py](flax/nnx/helpers.py)
- [flax/nnx/module.py](flax/nnx/module.py)
- [flax/nnx/pytreelib.py](flax/nnx/pytreelib.py)
- [tests/nnx/graph_utils_test.py](tests/nnx/graph_utils_test.py)
- [tests/nnx/helpers_test.py](tests/nnx/helpers_test.py)
- [tests/nnx/module_test.py](tests/nnx/module_test.py)
- [tests/nnx/partitioning_test.py](tests/nnx/partitioning_test.py)

</details>



The Flax NNX API is a modern, Pythonic neural network framework built on JAX that provides first-class support for **reference semantics**, **mutability**, and **automatic state tracking**. Designed to make model development, debugging, and analysis more intuitive, NNX allows users to express neural networks using standard Python objects and PyGraphs rather than pure functional pytrees, while remaining fully compatible with JAX transformations (`jit`, `grad`, `vmap`, etc.).

For detailed information on specific NNX components, refer to the child pages linked below.

---

## Key Design Principles

### Python Reference Semantics and Mutability
Unlike the original Flax Linen functional approach where state is explicitly threaded through `Scope` objects, NNX modules are stateful Python objects. Layers and parameters can be modified in place, shared via object references, and inspected directly using standard Python tooling.

**Diagram: NNX Reference Semantics vs Linen Functional State**

```mermaid
graph TB
    subgraph "NNXApproach"
        NNXMod["nnx.Module<br/>Stateful Python object"]
        NNXMod -->|"contains"| NNXVars["nnx.Variable instances<br/>mutable, direct access"]
        NNXVars -->|"wraps"| Arrays1["jax.Array"]
    end
    
    subgraph "LinenApproach"
        LinenMod["nn.Module<br/>Stateless class"]
        LinenMod -->|"binds to"| Scope["Scope<br/>external state container"]
        Scope -->|"manages"| Collections["Variable collections"]
    end
```

Sources: [docs_nnx/nnx_basics.md:13-16](), [flax/nnx/module.py:54-83]()

### Automatic State Decomposition
NNX separates model structure from dynamic state using a `GraphDef`/`State` split. This enables pure functional JAX transformations to wrap stateful object graphs seamlessly.

**Diagram: AutomaticStateDecomposition**

```mermaid
graph LR
    Module["nnx.Module<br/>model = nnx.Linear(...)"]
    
    Module -->|"nnx.split()"| GraphDef["GraphDef<br/>Static structure & metadata"]
    Module -->|"nnx.split()"| State["State<br/>Dynamic variable values"]
    
    GraphDef -.->|"cache key"| JAXJit["jax.jit"]
    State -.->|"functional inputs"| JAXTransforms["JAX transforms"]
```

Sources: [flax/nnx/graphlib.py:31-36](), [flax/nnx/module.py:30-31]()

---

## Sub-Topics and Child Pages

### 3.1 Module and Variable System
NNX provides the base classes `nnx.Module` and `nnx.Pytree` to construct graph-based neural networks. Dynamic states are encapsulated inside subclasses of `nnx.Variable`, such as `nnx.Param`, `nnx.BatchStat`, and `nnx.Intermediate`. Random number generation is managed explicitly via `nnx.Rngs`, which organizes streams (`params`, `dropout`, etc.) into dynamic counters and keys.

For details, see [Module and Variable System](#3.1).

Sources: [flax/nnx/module.py:54-83](), [flax/nnx/variablelib.py:1-50](), [docs_nnx/guides/randomness.md:46-60]()

### 3.2 Graph State Management
To bridge mutable Python object graphs with JAX's functional core, NNX uses a dual-representation system consisting of `GraphDef` (static graph topology) and `State` (mutable leaf values). Traversal utilities like `RefMap` and `IndexMap`, alongside state filters, allow fine-grained manipulation of variables, supported by an optional C++ acceleration layer (`flaxlib`).

For details, see [Graph State Management](#3.2).

Sources: [flax/nnx/graphlib.py:157-224](), [tests/nnx/graph_utils_test.py:43-56]()

### 3.3 Neural Network Layers
NNX includes a rich library of built-in neural network layers mirroring standard deep learning primitives, such as `Linear`, `Conv`, `MultiHeadAttention`, normalization layers (`BatchNorm`, `LayerNorm`, `RMSNorm`), recurrent cells (`LSTMCell`), and stochastic primitives (`Dropout`, `LoRA`). These layers operate directly as stateful modules.

For details, see [Neural Network Layers](#3.3).

Sources: [flax/nnx/__init__.py:115-145](), [docs_nnx/nnx_basics.md:36-44]()

### 3.4 Transformations
NNX lifted transformations (`nnx.jit`, `nnx.grad`, `nnx.vmap`, `nnx.scan`, `nnx.cond`) automatically handle stateful object graphs. They extract mutable state into pure pytrees before invoking JAX primitives and merge the modified state back into the object graph upon completion.

For details, see [Transformations](#3.4).

Sources: [docs_nnx/nnx_basics.md:144-147](), [flax/nnx/module.py:28-31]()

### 3.5 SPMD Parallelism
For distributed training, NNX integrates with JAX's SPMD sharding capabilities. Using `nnx.with_partitioning` and sharding metadata attached directly to `Variable` instances, models can express eager sharding rules and integrate seamlessly with `NamedSharding` across multi-device topologies.

For details, see [SPMD Parallelism](#3.5).

Sources: [flax/nnx/__init__.py:15-15](), [tests/nnx/partitioning_test.py:1-30]()

### 3.6 NNX Bridge and Linen Interop
To facilitate gradual migration between APIs, `flax.nnx.bridge` provides wrappers to embed Linen modules inside NNX (`ToNNX`) and NNX modules inside Linen (`ToLinen`). This system handles automatic variable type conversion and bridging between functional scopes and reference semantics.

For details, see [NNX Bridge and Linen Interop](#3.6).

Sources: [flax/nnx/bridge/__init__.py:1-20](), [flax/nnx/__init__.py:22-22]()

### 3.7 NNX Introspection and Surgery
NNX models support powerful interactive debugging, inspection, and manipulation tools. Utilities like `nnx.display`, `nnx.summary`, and custom `reprlib` renderers (powered by Treescope) make model debugging straightforward. Furthermore, modules support structural "model surgery" (swapping out layers or weights dynamically) and state checkpointing.

For details, see [NNX Introspection and Surgery](#3.7).

Sources: [docs_nnx/nnx_basics.md:59-61](), [docs_nnx/nnx_basics.md:114-116]()

---

## Comparison: Linen vs NNX

| Feature | Flax Linen | Flax NNX |
|---------|------------|----------|
| **API Paradigm** | Functional / Stateless with explicit Scope | Object-oriented / Stateful with reference semantics |
| **State Management** | External collection dictionaries (`params`, `batch_stats`) | Internal `Variable` containers held directly by `Module` |
| **Initialization** | Deferred via `setup()` or `__call__` shape inference | Eager initialization in `__init__` with explicit shapes |
| **JAX Transformation** | Native pytree transformations | Lifted transforms (`nnx.jit`, `nnx.grad`) via `GraphDef`/`State` split |
| **Model Surgery** | Requires recompilation / functional transformation | Direct in-place attribute assignment and mutation |

Sources: [docs_nnx/nnx_basics.md:29-34](), [flax/nnx/module.py:54-83]()

---

# Page: Module and Variable System

# Module and Variable System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_nnx/api_reference/flax.nnx/graph.rst](docs_nnx/api_reference/flax.nnx/graph.rst)
- [docs_nnx/hijax/hijax.ipynb](docs_nnx/hijax/hijax.ipynb)
- [docs_nnx/hijax/hijax.md](docs_nnx/hijax/hijax.md)
- [examples/nnx_toy_examples/hijax_basic.py](examples/nnx_toy_examples/hijax_basic.py)
- [examples/nnx_toy_examples/hijax_demo.py](examples/nnx_toy_examples/hijax_demo.py)
- [flax/nnx/rnglib.py](flax/nnx/rnglib.py)
- [flax/nnx/statelib.py](flax/nnx/statelib.py)
- [flax/nnx/variablelib.py](flax/nnx/variablelib.py)
- [tests/nnx/integration_test.py](tests/nnx/integration_test.py)
- [tests/nnx/mutable_array_test.py](tests/nnx/mutable_array_test.py)
- [tests/nnx/rngs_test.py](tests/nnx/rngs_test.py)
- [tests/nnx/state_test.py](tests/nnx/state_test.py)
- [tests/nnx/variable_test.py](tests/nnx/variable_test.py)

</details>



The NNX Module and Variable system provides a stateful, object-oriented approach to building neural networks in JAX. Unlike Linen's functional design, NNX modules are standard Python objects with mutable state stored in `Variable` instances (`flax/nnx/variablelib.py:1-63`()). This enables natural Python reference semantics, in-place mutations, and straightforward module composition.

The two core abstractions are:
- **`nnx.Module`**: Base class for neural network layers with mutable state (`flax/nnx/module.py:51-80`()).
- **`nnx.Variable`**: Containers for array values with metadata (`Param`, `BatchStat`, `Intermediate`, etc.) (`flax/nnx/variablelib.py:1086-1187`()).

Sources: [flax/nnx/module.py:51-80](), [flax/nnx/variablelib.py:1-63]()

## Module Base Class and Pytree Integration

The `nnx.Module` class inherits from `nnx.Pytree` and serves as the foundation for all neural network layers in NNX (`flax/nnx/pytreelib.py:1-100`()). Attributes assigned to a Module that are `Variable` instances, submodules, or registered data types are automatically tracked as part of the PyTree structure.

```mermaid
classDiagram
    class Pytree["flax.nnx.pytreelib.Pytree"] {
        +_pytree__state: dict
        +__init_subclass__()
    }
    class Module["flax.nnx.module.Module"] {
        +sow(variable_type, name, value)
        +perturb(name, value)
        +set_attributes(**kwargs)
        +train()
        +eval()
    }
    class Variable["flax.nnx.variablelib.Variable"] {
        +get_value()
        +set_value(value)
    }
    Pytree <|-- Module
    Module --> Variable : "owns state"
```

Sources: [flax/nnx/module.py:45-80](), [flax/nnx/pytreelib.py:1-100]()

## Variable Types and Metadata System

Variables wrap underlying JAX arrays or references and store metadata such as sharding specifications, mutability flags, and tracking state (`flax/nnx/variablelib.py:292-300`()).

```mermaid
classDiagram
    class Variable["flax.nnx.variablelib.Variable"] {
        +raw_value: Any
        +get_metadata(key)
        +set_metadata(**kwargs)
    }
    class Param["flax.nnx.variablelib.Param"] {
        "<<trainable>>"
    }
    class BatchStat["flax.nnx.variablelib.BatchStat"] {
        "<<statistic>>"
    }
    class Intermediate["flax.nnx.variablelib.Intermediate"] {
        "<<intermediate>>"
    }
    class RngKey["flax.nnx.rnglib.RngKey"] {
        "<<rng_state>>"
    }
    class RngCount["flax.nnx.rnglib.RngCount"] {
        "<<rng_count>>"
    }
    Variable <|-- Param
    Variable <|-- BatchStat
    Variable <|-- Intermediate
    Variable <|-- RngKey
    Variable <|-- RngCount
```

| Variable Subclass | Purpose | Code Reference |
|-------------------|---------|----------------|
| `Param` | Trainable parameters (weights, biases) | `flax/nnx/variablelib.py` |
| `BatchStat` | Running statistics (BatchNorm mean/variance) | `flax/nnx/variablelib.py` |
| `Cache` | Cached computations (attention decoding keys) | `flax/nnx/variablelib.py` |
| `Intermediate` | Captured values via `sow()` | `flax/nnx/module.py:82-191` |
| `RngKey` / `RngCount` | Random number generation state and step counters | `flax/nnx/rnglib.py:85-93` |

Sources: [flax/nnx/variablelib.py:292-300](), [flax/nnx/rnglib.py:85-93]()

## Hijax and Reference-Backed Variables

NNX supports advanced JAX autodiff and mutation semantics through two mechanisms managed by `flax/nnx/variablelib.py` (`flax/nnx/variablelib.py:52-193`()):

1. **Hijax (`hijax=True`)**: Utilizes JAX's experimental custom effects (`jax.experimental.hijax`) to track state reads (`get_variable`) and writes (`set_variable`) inside JAX transformations like `jax.jit` and `jax.grad` (`docs_nnx/hijax/hijax.md:41-60`()).
2. **Reference-Backed Variables (`ref=True`)**: Wraps JAX reference types (`jax.Ref` or `ArrayRef`) to perform in-place updates natively under JAX transformations (`flax/nnx/variablelib.py:52-63()`, `tests/nnx/mutable_array_test.py:116-144`()).

```mermaid
flowchart TD
    VariableCreation["Variable(value, hijax=True, ref=True)"] --> VarDefaults["flax.nnx.variablelib.var_defaults()"]
    VarDefaults --> VariableContext["flax.nnx.variablelib.VariableContext"]
    VariableContext --> StackCheck["Check Stack State"]
    StackCheck -->|Hijax Enabled| HijaxEffect["jax.experimental.hijaxEffects"]
    StackCheck -->|Ref Enabled| JAXRef["jax.Ref / ArrayRef"]
```

Sources: [flax/nnx/variablelib.py:52-193](), [docs_nnx/hijax/hijax.md:41-60]()

## RNG Management via rnglib

Random number generation in NNX is managed through `flax/nnx/rnglib.py`, featuring structured streams (`RngStream`), key storage (`RngKey`), and automated counter tracking (`RngCount`) (`flax/nnx/rnglib.py:98-141`()).

```mermaid
flowchart TD
    Rngs["flax.nnx.rnglib.Rngs"] --> RngStream["flax.nnx.rnglib.RngStream"]
    RngStream --> RngKey["flax.nnx.rnglib.RngKey<br/>(Variable)"]
    RngStream --> RngCount["flax.nnx.rnglib.RngCount<br/>(Variable)"]
    RngStream --> FoldIn["jax.random.fold_in(key, count)"]
    FoldIn --> NextKey["Generated Key"]
    RngCount --> Increment["Increment Count [+1]"]
```

Each `RngStream` call automatically folds the current `RngCount` into the `RngKey` using `jax.random.fold_in` and increments the count, preventing duplicate random keys during model execution (`flax/nnx/rnglib.py:120-124()`):

```python
# Example stream usage pattern
rngs = nnx.Rngs(params=0, dropout=1)
key = rngs.params() # Increments RngCount for 'params' stream
```

Sources: [flax/nnx/rnglib.py:98-141](), [tests/nnx/rngs_test.py:42-56]()

## Variable Metadata and Eager Sharding

Variables support fine-grained metadata management via `get_metadata()` and `set_metadata()` (`tests/nnx/variable_test.py:137-207`()). Additionally, eager sharding can be globally configured or controlled using `use_eager_sharding` contexts (`flax/nnx/variablelib.py:75-131()`):

```python
with nnx.use_eager_sharding(True):
    var = nnx.Variable(jnp.ones((2, 3)))
```

Sources: [flax/nnx/variablelib.py:75-131](), [tests/nnx/variable_test.py:137-207]()

---

# Page: Graph State Management

# Graph State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_nnx/guides/filters_guide.ipynb](docs_nnx/guides/filters_guide.ipynb)
- [docs_nnx/guides/filters_guide.md](docs_nnx/guides/filters_guide.md)
- [flax/nnx/__init__.py](flax/nnx/__init__.py)
- [flax/nnx/filterlib.py](flax/nnx/filterlib.py)
- [flax/nnx/graph.py](flax/nnx/graph.py)
- [flax/nnx/graphlib.py](flax/nnx/graphlib.py)
- [flax/nnx/helpers.py](flax/nnx/helpers.py)
- [flax/nnx/module.py](flax/nnx/module.py)
- [flax/nnx/pytreelib.py](flax/nnx/pytreelib.py)
- [flax/nnx/traversals.py](flax/nnx/traversals.py)
- [flaxlib_src/pyproject.toml](flaxlib_src/pyproject.toml)
- [flaxlib_src/src/flaxlib/__init__.py](flaxlib_src/src/flaxlib/__init__.py)
- [flaxlib_src/src/flaxlib/flaxlib_cpp.pyi](flaxlib_src/src/flaxlib/flaxlib_cpp.pyi)
- [flaxlib_src/src/lib.cc](flaxlib_src/src/lib.cc)
- [tests/nnx/graph_utils_test.py](tests/nnx/graph_utils_test.py)
- [tests/nnx/helpers_test.py](tests/nnx/helpers_test.py)
- [tests/nnx/module_test.py](tests/nnx/module_test.py)
- [tests/nnx/partitioning_test.py](tests/nnx/partitioning_test.py)

</details>



## Purpose and Scope

Graph State Management is the core subsystem in Flax NNX (`flax.nnx`) that handles the conversion between stateful, reference-based Python object graphs (such as `Module`, `List`, `Dict`, and `Variable`) and functional, JAX-compatible pytrees (`GraphDef` and `State`). This subsystem bridges object-oriented mutable modules with JAX's functional transformation requirements (like `jax.jit`, `jax.grad`, and `jax.vmap`). 

This document details the architecture of the `GraphDef`/`State` split, identity-based traversal using `RefMap` and `IndexMap`, the variable management abstractions in `statelib`, filtering logic via `filterlib`, tree traversals, and the `flaxlib` C++ native acceleration layer.

Sources: `[flax/nnx/__init__.py:31-33]()`, `[flax/nnx/graphlib.py:1-50]()`

---

## The GraphDef/State Split

Flax NNX splits any stateful object graph into two distinct components during functional boundaries:
1. **`GraphDef`**: A static description of the object graph's topology, node types, attributes, and structural metadata. It acts as a static JAX pytree auxiliary data structure.
2. **`State`**: A collection of dynamic leaf values (such as `Param`, `BatchStat`, arrays, and references) structured mirroring the graph or grouped by collection type.

```mermaid
graph TD
    Module["flax.nnx.Module<br/>(Mutable Object Graph)"]
    
    subgraph SplitProcess ["flax.nnx.graphlib.split()"]
        Module --> GraphDef["flax.nnx.GraphDef<br/>(Static Topology)"]
        Module --> State["flax.nnx.State<br/>(Dynamic Leaf Variables)"]
    end
    
    subgraph MergeProcess ["flax.nnx.graphlib.merge()"]
        GraphDef --> Reconstructed["flax.nnx.Module<br/>(Reconstructed Object)"]
        State --> Reconstructed
    end
    
    GraphDef --> JAX["JAX Core Transforms<br/>jit, grad, vmap"]
    State --> JAX
```
*Diagram: Code entity mapping for the `split()` and `merge()` pipeline bridging mutable NNX modules to functional JAX components.*

Sources: `[flax/nnx/graphlib.py:558-617]()`, `[flax/nnx/graphlib.py:674-713]()`

---

## Graphlib Traversal with RefMap and IndexMap

To handle arbitrary object graphs containing shared references, self-referential cycles, and duplicate submodules, `flax.nnx.graphlib` implements identity-based tracking collections: `RefMap` and `IndexMap`.

### RefMap (`flax.nnx.graphlib.RefMap`)
`RefMap` is a mutable mapping that indexes objects by their Python identity (`id(obj)`) rather than value equality or standard hashing [flax/nnx/graphlib.py:170-175](). This ensures that if the same `Variable` or `Module` instance is referenced multiple times within a model graph, it is serialized exactly once and represented as a `NodeRef` in subsequent positions [flax/nnx/graphlib.py:408-415]().

### IndexMap (`flax.nnx.graphlib.IndexMap`)
During the `unflatten` phase, `IndexMap` maps integer sequence indices back to instantiated Python object references, ensuring that shared submodules and tied weights preserve identity upon reconstruction [flax/nnx/graphlib.py:157-160]().

```mermaid
graph TD
    Flatten["flax.nnx.graphlib.flatten()"] --> RefMap["flax.nnx.graphlib.RefMap<br/>(Identity Tracking id obj)"]
    RefMap --> GraphDef["flax.nnx.GraphDef"]
    
    Unflatten["flax.nnx.graphlib.unflatten()"] --> IndexMap["flax.nnx.graphlib.IndexMap<br/>(Integer-to-Object Mapping)"]
    IndexMap --> ReconstructedModule["Reconstructed Module Graph"]
```
*Diagram: Relationship between `RefMap` and `IndexMap` during graph serialization and deserialization.*

Sources: `[flax/nnx/graphlib.py:109-223]()`, `[tests/nnx/graph_utils_test.py:43-72]()`

---

## State Management with `statelib`

The `flax.nnx.statelib` module defines the container types and helper utilities responsible for managing partitioned variable collections.

### Key Abstractions in `statelib`
- **`State`**: A mapping structure that holds variable values organized by collection paths and types [flax/nnx/graphlib.py:35]().
- **`FlatState`**: A flattened representation of state variables mapped across their path keys [flax/nnx/graphlib.py:150]().
- **`map_state`**: A utility to apply transformations over state leaves [flax/nnx/graphlib.py:35]().

Sources: `[flax/nnx/statelib.py:1-100]()`, `[flax/nnx/graphlib.py:35]()`

---

## Filter System with `filterlib`

Flax NNX uses `flax.nnx.filterlib` to select subsets of variables or states during operations like `nnx.split`, `nnx.state`, and stateful transformations [docs_nnx/guides/filters_guide.ipynb:8-10]().

### Filter Predicate Protocol
A filter is evaluated as a predicate function conforming to the signature [docs_nnx/guides/filters_guide.ipynb:77-80]()`:
```python
(path: tuple[Key, ...], value: Any) -> bool
```

### Built-in Filters and DSL Literals
| DSL Literal | Callable Class | Description |
|---|---|---|
| `...` or `True` | `Everything()` | Matches all values [docs_nnx/guides/filters_guide.ipynb:157]() |
| `None` or `False` | `Nothing()` | Matches no values [docs_nnx/guides/filters_guide.ipynb:158]() |
| `type` | `OfType(type)` | Matches values that are instances of `type` [docs_nnx/guides/filters_guide.ipynb:159]() |
| `'{filter}'` (str) | `WithTag('{filter}')` | Matches values with matching string tags [docs_nnx/guides/filters_guide.ipynb:161]() |
| `(*filters)` | `Any(*filters)` | Matches values matching any inner filter [docs_nnx/guides/filters_guide.ipynb:162]() |
| - | `All(*filters)` | Matches values matching all inner filters [docs_nnx/guides/filters_guide.ipynb:163]() |
| - | `Not(filter)` | Negates an inner filter [docs_nnx/guides/filters_guide.ipynb:164]() |

Sources: `[flax/nnx/filterlib.py:32-214]`, `[docs_nnx/guides/filters_guide.ipynb:1-165]()`

---

## Tree Traversals (`traversals.py`)

`flax.nnx.traversals` provides traversal logic for inspecting, querying, and updating nested module structures and pytrees without explicit manual recursion. It supports path-based lookups and structural transformations compatible with JAX's tree utilities.

Sources: `[flax/nnx/traversals.py:1-50]()`

---

## C++ Acceleration with `flaxlib`

For performance-critical graph operations, Flax NNX integrates with `flaxlib`, an optional C++/pybind extension module [flax/nnx/graphlib.py:163-167]().

When `config.flax_use_flaxlib` is enabled, Python implementations of core graph primitives are dynamically replaced with optimized C++ versions [flax/nnx/graphlib.py:163-167]`:
- `flaxlib.RefMap` replaces `flax.nnx.graphlib.PythonRefMap` [flax/nnx/graphlib.py:217-223]()
- `flaxlib.IndexMap` replaces Python `IndexMap` [flax/nnx/graphlib.py:163-167]()

Sources: `[flax/nnx/graphlib.py:163-174]`, `[flax/nnx/graphlib.py:219-223]()`

---

# Page: Neural Network Layers

# Neural Network Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.github/zizmor.yml](.github/.github/zizmor.yml)
- [docs_nnx/api_reference/flax.nnx/nn/dtypes.rst](docs_nnx/api_reference/flax.nnx/nn/dtypes.rst)
- [docs_nnx/api_reference/flax.nnx/nn/index.rst](docs_nnx/api_reference/flax.nnx/nn/index.rst)
- [docs_nnx/api_reference/flax.nnx/nn/lora.rst](docs_nnx/api_reference/flax.nnx/nn/lora.rst)
- [docs_nnx/api_reference/flax.nnx/nn/normalization.rst](docs_nnx/api_reference/flax.nnx/nn/normalization.rst)
- [docs_nnx/api_reference/flax.nnx/nn/pooling.rst](docs_nnx/api_reference/flax.nnx/nn/pooling.rst)
- [docs_nnx/api_reference/flax.nnx/nn/recurrent.rst](docs_nnx/api_reference/flax.nnx/nn/recurrent.rst)
- [flax/core/nn/__init__.py](flax/core/nn/__init__.py)
- [flax/linen/dtypes.py](flax/linen/dtypes.py)
- [flax/nnx/nn/activations.py](flax/nnx/nn/activations.py)
- [flax/nnx/nn/attention.py](flax/nnx/nn/attention.py)
- [flax/nnx/nn/linear.py](flax/nnx/nn/linear.py)
- [flax/nnx/nn/lora.py](flax/nnx/nn/lora.py)
- [flax/nnx/nn/normalization.py](flax/nnx/nn/normalization.py)
- [flax/nnx/nn/recurrent.py](flax/nnx/nn/recurrent.py)
- [flax/typing.py](flax/typing.py)
- [tests/linen/linen_dtypes_test.py](tests/linen/linen_dtypes_test.py)
- [tests/nnx/nn/attention_test.py](tests/nnx/nn/attention_test.py)
- [tests/nnx/nn/conv_test.py](tests/nnx/nn/conv_test.py)
- [tests/nnx/nn/linear_test.py](tests/nnx/nn/linear_test.py)
- [tests/nnx/nn/lora_test.py](tests/nnx/nn/lora_test.py)
- [tests/nnx/nn/normalization_test.py](tests/nnx/nn/normalization_test.py)
- [tests/nnx/nn/recurrent_test.py](tests/nnx/nn/recurrent_test.py)

</details>



## Purpose and Scope

This page documents the neural network layers provided by the Flax NNX API (`flax.nnx.nn`). These modules offer an object-oriented, Pythonic interface with reference semantics and automatic state tracking. Unlike functional Linen layers—which rely on explicit `Scope` objects, immutable variable dictionaries, and functional transformations—NNX layers encapsulate their parameters, running statistics, and random number generators directly as attributes (`nnx.Param`, `nnx.BatchStat`, `nnx.Rngs`) inside `nnx.Module` instances.

For information on the NNX module and variable system, see [3.1 Module and Variable System](). For details on Graph state management (`GraphDef` and `State`), see [3.2 Graph State Management]().

Sources: [docs_nnx/api_reference/flax.nnx/nn/index.rst:1-20]()

---

## NNX Layer Architecture and Code Entities

NNX layers inherit from `nnx.Module` and utilize mutable variables (`variablelib.Variable` subclasses) to store weights and states. During initialization, layer attributes are instantiated using an explicit `nnx.Rngs` stream. 

The following diagram bridges natural language concepts of neural layers to their exact code entities and classes in `flax.nnx`:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LinearLayer["LinearTransformation"]
        NormLayer["NormalizationLayer"]
        AttnLayer["AttentionMechanism"]
        LoraLayer["ParameterEfficientLoRA"]
    end

    subgraph "CodeEntitySpace"
        LinearGeneral["flax.nnx.nn.linear.LinearGeneral"]
        Linear["flax.nnx.nn.linear.Linear"]
        BatchNorm["flax.nnx.nn.normalization.BatchNorm"]
        LayerNorm["flax.nnx.nn.normalization.LayerNorm"]
        MultiHeadAttention["flax.nnx.nn.attention.MultiHeadAttention"]
        LoRA["flax.nnx.nn.lora.LoRA"]
        LoRALinear["flax.nnx.nn.lora.LoRALinear"]
    end

    LinearLayer --> LinearGeneral
    LinearLayer --> Linear
    NormLayer --> BatchNorm
    NormLayer --> LayerNorm
    AttnLayer --> MultiHeadAttention
    LoraLayer --> LoRA
    LoraLayer --> LoRALinear
```

**Sources:** [flax/nnx/nn/linear.py:97-190](), [flax/nnx/nn/normalization.py:1-200](), [flax/nnx/nn/attention.py:15-50](), [flax/nnx/nn/lora.py:40-190]()

---

## Linear Layers

Linear layers perform affine transformations by combining inputs with learnable weight matrices and optional biases.

### LinearGeneral and Linear

`LinearGeneral` provides a flexible linear transformation over arbitrary axes [flax/nnx/nn/linear.py:97-124](). `nnx.Linear` is a specialized subclass or wrapper configured for standard matrix multiplication.

| Attribute / Parameter | Type | Description |
|-----------------------|------|-------------|
| `in_features` | `Size \| Sequence[Size]` | Number of input features |
| `out_features` | `Size \| Sequence[Size]` | Number of output features |
| `axis` | `Axis \| Sequence[Axis]` | Input axes to apply transformation (default: `-1`) |
| `use_bias` | `bool` | Whether to add a bias term (default: `True`) |
| `kernel_init` | `Initializer` | Initializer for weights (default: `lecun_normal()`) |
| `bias_init` | `Initializer` | Initializer for bias (default: `zeros_init()`) |
| `rngs` | `rnglib.Rngs` | Random number generator streams |

**Data Flow and Initialization:**
```mermaid
graph LR
    Input["InputTensor"] --> MatMul["jax.lax.dot_general"]
    Kernel["nnx.Param(kernel)"] --> MatMul
    MatMul --> AddBias["+ nnx.Param(bias)"]
    AddBias --> Output["OutputTensor"]
```

**Sources:** [flax/nnx/nn/linear.py:97-190](), [tests/nnx/nn/linear_test.py:30-72]()

---

## Convolutional Layers

NNX provides spatial convolution modules equivalent to Linen's convolution operations but integrated with reference-backed variables.

- **`Conv`**: N-dimensional convolution with support for strides, padding, input/kernel dilation, and feature groups.
- **`ConvTranspose`**: Transposed convolution for upsampling operations.

**Sources:** [docs_nnx/api_reference/flax.nnx/nn/index.rst:1-20]()

---

## Normalization Layers

Normalization layers stabilize training dynamics by normalizing activations across feature or batch dimensions.

### Core Normalization Modules

| Class | Normalization Scope | State Collected |
|-------|---------------------|-----------------|
| `nnx.BatchNorm` | Batch and spatial axes | `Param` (scale, bias), `BatchStat` (mean, var) |
| `nnx.LayerNorm` | Feature dimensions | `Param` (scale, bias) |
| `nnx.RMSNorm` | Root-mean-square feature norm | `Param` (scale) |
| `nnx.GroupNorm` | Divided channel groups | `Param` (scale, bias) |

```mermaid
graph TB
    subgraph "NormalizationExecution"
        Input["x: Array"] --> ComputeStats["_compute_stats<br/>flax/nnx/nn/normalization.py"]
        ComputeStats --> Normalize["_normalize<br/>flax/nnx/nn/normalization.py"]
        Normalize --> ApplyAffine["Scale and Bias<br/>nnx.Param"]
        ApplyAffine --> Output["Normalized Output"]
    end
```

**Sources:** [flax/nnx/nn/normalization.py:50-184](), [tests/nnx/nn/normalization_test.py:28-125]()

---

## Attention Layers

Attention mechanisms allow models to dynamically weight input tokens.

### MultiHeadAttention

`MultiHeadAttention` implements multi-head dot-product attention, supporting self-attention, cross-attention, grouped-query attention (GQA), and autoregressive decoding cache management [tests/nnx/nn/attention_test.py:40-114]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_heads` | `int` | Number of attention heads |
| `in_features` | `int \| Sequence[int]` | Input feature dimension |
| `qkv_features` | `int \| None` | Query/Key/Value projection dimension |
| `out_features` | `int \| None` | Output projection dimension |
| `decode` | `bool` | Enable autoregressive caching (default: `False`) |

```mermaid
graph TB
    subgraph "MultiHeadAttentionExecution"
        QKV_Input["Query, Key, Value"] --> Proj["DenseGeneral Projections"]
        Proj --> Split["Head Reshaping<br/>[batch, length, heads, dim]"]
        Split --> AttnWeights["dot_product_attention_weights<br/>flax/nnx/nn/attention.py"]
        AttnWeights --> Softmax["Softmax & Optional Dropout"]
        Softmax --> DotV["Contraction with Value"]
        DotV --> OutProj["Output Projection"]
    end
```

**Sources:** [flax/nnx/nn/attention.py:63-179](), [tests/nnx/nn/attention_test.py:40-114]()

---

## Recurrent Cells

Recurrent neural network modules maintain a hidden state across sequential time steps [flax/nnx/nn/recurrent.py:47-89]().

- **`RNNCellBase`**: Abstract base protocol defining `initialize_carry()` and `__call__()` [flax/nnx/nn/recurrent.py:47-89]().
- **`LSTMCell`**: Long Short-Term Memory cell with configurable gate and activation functions (`gate_fn`, `activation_fn`) [flax/nnx/nn/recurrent.py:95-208]().

**Sources:** [flax/nnx/nn/recurrent.py:47-208](), [tests/nnx/nn/recurrent_test.py:27-100]()

---

## LoRA Layers

Parameter-efficient fine-tuning is supported via Low-Rank Adaptation (LoRA) modules [flax/nnx/nn/lora.py:40-134]().

- **`LoRA`**: Standalone layer or wrapper around an existing `base_module` that computes `x @ lora_a @ lora_b` [flax/nnx/nn/lora.py:40-134]().
- **`LoRALinear`**: Specialized `Linear` layer integrated with a LoRA path [flax/nnx/nn/lora.py:135-190]().

**Sources:** [flax/nnx/nn/lora.py:40-190](), [tests/nnx/nn/lora_test.py:31-76]()

---

## Stochastic Layers

Stochastic layers introduce randomness during training, such as `nnx.Dropout`, which randomly zeroes tensor elements based on a dropout rate and an active RNG stream.

**Sources:** [docs_nnx/api_reference/flax.nnx/nn/index.rst:1-20]()

---

## How NNX Layers Differ from Linen Layers

| Feature / Concept | Flax Linen API | Flax NNX API |
|-------------------|----------------|--------------|
| **State Management** | Functional; variables stored in immutable dictionaries (`VariableDict`) passed via `Scope`. | Object-oriented; state variables (`Param`, `BatchStat`) are attributes on `Module` instances with reference semantics. |
| **Random Number Generation** | Explicit `rngs` dictionary passed into `.init()` and `.apply()`. | Managed via `nnx.Rngs` streams held directly by modules or passed explicitly. |
| **Initialization** | Separated into `.init()` calls that return variable dicts. | Eagerly initialized in `__init__` using provided `rngs`. |
| **Interoperability** | Functional transforms (`jit`, `grad`) wrap pure functions operating on state dicts. | Transformations wrap stateful objects using graph extraction (`nnx.split`, `nnx.update`). |

**Sources:** [tests/nnx/nn/linear_test.py:73-132](), [tests/nnx/nn/normalization_test.py:28-125]()

---

# Page: Transformations

# Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_nnx/api_reference/flax.nnx/compat.rst](docs_nnx/api_reference/flax.nnx/compat.rst)
- [docs_nnx/api_reference/flax.nnx/index.rst](docs_nnx/api_reference/flax.nnx/index.rst)
- [docs_nnx/flip/5310-tree-mode-nnx.md](docs_nnx/flip/5310-tree-mode-nnx.md)
- [examples/nnx_toy_examples/06_scan_over_layers.py](examples/nnx_toy_examples/06_scan_over_layers.py)
- [flax/configurations.py](flax/configurations.py)
- [flax/nnx/compat.py](flax/nnx/compat.py)
- [flax/nnx/extract.py](flax/nnx/extract.py)
- [flax/nnx/transforms/autodiff.py](flax/nnx/transforms/autodiff.py)
- [flax/nnx/transforms/compilation.py](flax/nnx/transforms/compilation.py)
- [flax/nnx/transforms/iteration.py](flax/nnx/transforms/iteration.py)
- [flax/nnx/transforms/transforms.py](flax/nnx/transforms/transforms.py)
- [tests/nnx/nnx_compat_test.py](tests/nnx/nnx_compat_test.py)
- [tests/nnx/transforms_test.py](tests/nnx/transforms_test.py)

</details>



This page documents NNX's lifted transformations and the extract system that bridges mutable graph nodes (`Module`, `Variable`) with JAX's functional transformation paradigm. NNX provides reference-aware versions of standard JAX transforms (`jit`, `grad`, `vmap`, `scan`, `cond`, etc.) that automatically handle state extraction, updating, and merging.

## Graph vs Tree Mode and Configuration Flags

NNX supports two operating modes for transformations and graph operations: **Graph Mode** and **Tree Mode** (introduced via FLIP 5310). These modes control whether arbitrary graph structures (shared references, circular references, graph updates) or strict tree structures are assumed.

The mode is controlled via the `graph` and `graph_updates` arguments on transformations, or globally through configuration flags defined in `flax/configurations.py` [flax/configurations.py:32-33]():
- `nnx_graph_mode`: When `True`, supports graph structures and shared references. When `False`, enforces tree structures and relies on `jax.tree.*` APIs.
- `nnx_graph_updates`: When `True`, propagates structural modifications or static updates made inside transformed functions back to the object graph. When `False`, only variable values are updated.

```python
from flax import nnx

# Query or modify global mode via config flags or context managers
print(nnx.set_graph_mode.current_value())
print(nnx.set_graph_updates.current_value())

with nnx.set_graph_mode(False):
  # Runs in tree mode
  pass
```

Sources: [flax/configurations.py:32-33](), [docs_nnx/flip/5310-tree-mode-nnx.md:31-60]()

---

## Extract System: Bridging Mutable and Functional Paradigms

NNX's core mechanism for interfacing mutable Python objects with JAX is the **extract system** (`flax/nnx/extract.py`). It serializes module graphs into flat pytrees of state (`State`) alongside structural metadata (`GraphDef`), allowing JAX transforms to execute purely functionally.

### Extract System Architecture

Title: "Extract System Code Entity Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MutableModule["Stateful Module Object"]
        FunctionalJAX["JAX Transform Function"]
    end

    subgraph "CodeEntitySpace"
        ToTree["flax.nnx.extract.to_tree()"]
        NodeStates["flax.nnx.extract.NodeStates"]
        FromTree["flax.nnx.extract.from_tree()"]
        Snapshot["flax.nnx.extract.snapshot()"]
        GetUpdates["flax.nnx.extract.get_updates()"]
        ApplyUpdates["flax.nnx.extract.apply_updates()"]
    end

    MutableModule --> ToTree
    ToTree --> NodeStates
    NodeStates --> FunctionalJAX
    FunctionalJAX --> NodeStates
    NodeStates --> FromTree
    FromTree --> MutableModule
    
    Snapshot --> GetUpdates
    GetUpdates --> ApplyUpdates
```

Sources: [flax/nnx/extract.py:1-200](), [flax/nnx/transforms/compilation.py:103-149]()

### NodeStates and State Structures

The `NodeStates` dataclass packages structural and numerical components for transformations:
- `graphdef`: Contains structural metadata and node constructors (`GraphDef`).
- `states`: A tuple of `State` mapping path parts to `Variable` instances (`statelib.State`).
- `metadata`: Optional mapping or prefix specification (e.g., `StateSharding`, `StateAxes`, `DiffState`).

Sources: [flax/nnx/extract.py:145-192](), [flax/nnx/transforms/compilation.py:103-107]()

---

## Compiling with `nnx.jit`

`nnx.jit` wraps `jax.jit` to accept NNX `Module` instances and graph nodes directly. It extracts mutable state before entering the compiled JAX boundary and re-applies updated states upon exit.

### JIT Execution Flow

Title: "JIT Transformation Flow"
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        JitWrapped["flax.nnx.transforms.compilation.jit()"]
        JitFn["flax.nnx.transforms.compilation.JitFn"]
        ToTree["flax.nnx.extract.to_tree()"]
        FromTree["flax.nnx.extract.from_tree()"]
    end

    subgraph "JAX Boundary"
        JaxJit["jax.jit()"]
    end

    Args["Arguments (Module, Array)"] --> JitWrapped
    JitWrapped --> ToTree
    ToTree --> JitFn
    JitFn --> JaxJit
    JaxJit --> FromTree
    FromTree --> UserFunc["User Function f(*args)"]
```

Sources: [flax/nnx/transforms/compilation.py:116-149](), [flax/nnx/transforms/compilation.py:185-215]()

### StateSharding for Distributed Compilation

`StateSharding` implements `PrefixMapping` to allow granular specification of JAX `Sharding` or `PartitionSpec` across substate paths using filters.

```python
state_sharding = nnx.StateSharding({
    nnx.PathContains('kernel'): jax.sharding.PartitionSpec('data', 'model'),
    nnx.PathContains('bias'): jax.sharding.PartitionSpec('model'),
})

@nnx.jit(in_shardings=(state_sharding,))
def train_step(model, x):
  return model(x)
```

Sources: [flax/nnx/transforms/compilation.py:53-101](), [tests/nnx/transforms_test.py:70-78]()

---

## Gradient Computation with `nnx.grad`

`nnx.grad` computes gradients with respect to graph nodes or specific variables using `jax.grad` or `jax.value_and_grad`.

### Autodiff Architecture

Title: "Grad Transformation Flow"
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        GradWrapper["flax.nnx.transforms.autodiff._grad_general()"]
        SimpleGradFn["flax.nnx.transforms.autodiff.SimpleGradFn"]
        GradFn["flax.nnx.transforms.autodiff.GradFn"]
        DiffState["flax.nnx.transforms.autodiff.DiffState"]
        Snapshot["flax.nnx.extract.snapshot()"]
        GetUpdates["flax.nnx.extract.get_updates()"]
    end

    UserCall["Model and Inputs"] --> GradWrapper
    GradWrapper --> Snapshot
    Snapshot --> SimpleGradFn
    SimpleGradFn --> JaxGrad["jax.grad / jax.value_and_grad"]
    JaxGrad --> GetUpdates
```

Sources: [flax/nnx/transforms/autodiff.py:60-136](), [flax/nnx/transforms/autodiff.py:137-220]()

### Differentiability Control via `DiffState`

By default, `nnx.grad` differentiates parameters (`nnx.Param`). Using `DiffState`, users can target specific arguments and filters:

```python
# Differentiate only weights matching PathContains('kernel')
diff_spec = nnx.DiffState(0, nnx.PathContains('kernel'))
grad_fn = nnx.grad(loss_fn, argnums=diff_spec)
grads, updates = grad_fn(model, x, y)
```

Sources: [flax/nnx/transforms/autodiff.py:60-68](), [tests/nnx/transforms_test.py:798-814]()

---

## Vectorization and Iteration: `nnx.vmap` and `nnx.scan`

`nnx.vmap` and `nnx.scan` lift JAX vectorization and scanning primitives over stateful modules.

### `StateAxes` in `nnx.vmap`

`StateAxes` maps module variables to batch axes (`int`), broadcast (`None`), or carry (`Carry`).

```python
state_axes = nnx.StateAxes({
    nnx.Param: None,      # Shared across batch elements
    nnx.BatchStat: 0,     # Batched along axis 0
})

@nnx.vmap(in_axes=(state_axes, 0))
def batch_forward(model, x):
  return model(x)
```

Sources: [flax/nnx/transforms/iteration.py:163-227]()

### `nnx.scan` for Sequential Modules

`nnx.scan` facilitates scanning over layers or time steps while threading mutated state or carrying accumulator variables (`nnx.Carry`).

```python
@nnx.scan(in_axes=(nnx.Carry, 0), length=5)
def scan_fn(carry, x):
  return carry, x * 2
```

Sources: [flax/nnx/transforms/iteration.py:57-60](), [tests/nnx/transforms_test.py:1251-1279]()

---

## General Transforms: `nnx.cond`, `nnx.switch`, and Helper Utilities

NNX provides lifted counterparts for control flow (`cond`, `switch`) and shape evaluation (`eval_shape`), implemented via `flax.nnx.transforms.transforms` and `flax.nnx.transforms.general`.

- `nnx.cond`: Conditional branch execution handling stateful graph updates across branches.
- `resolve_kwargs`: Utility to bind positional and keyword arguments before extraction [flax/nnx/transforms/transforms.py:57-95]().
- `_resolve_bound_callable` / `_raise_bound_method_error`: Detects bound methods on NNX modules and raises descriptive errors when decorators are misused [flax/nnx/transforms/transforms.py:102-155]().

Sources: [flax/nnx/compat.py:68-71](), [flax/nnx/transforms/transforms.py:57-155]()

---

# Page: SPMD Parallelism

# SPMD Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_nnx/flip/4844-var-eager-sharding.md](docs_nnx/flip/4844-var-eager-sharding.md)
- [docs_nnx/guides/flax_gspmd.ipynb](docs_nnx/guides/flax_gspmd.ipynb)
- [docs_nnx/guides/flax_gspmd.md](docs_nnx/guides/flax_gspmd.md)
- [docs_nnx/guides/transforms.ipynb](docs_nnx/guides/transforms.ipynb)
- [docs_nnx/guides/transforms.md](docs_nnx/guides/transforms.md)
- [examples/nnx_toy_examples/10_fsdp_and_optimizer.py](examples/nnx_toy_examples/10_fsdp_and_optimizer.py)
- [flax/core/meta.py](flax/core/meta.py)
- [flax/core/spmd.py](flax/core/spmd.py)
- [flax/linen/spmd.py](flax/linen/spmd.py)
- [flax/nnx/spmd.py](flax/nnx/spmd.py)
- [flax/nnx/training/optimizer.py](flax/nnx/training/optimizer.py)
- [tests/nnx/optimizer_test.py](tests/nnx/optimizer_test.py)
- [tests/nnx/spmd_test.py](tests/nnx/spmd_test.py)

</details>



## Purpose and Scope
This section covers SPMD (Single Program, Multiple Data) parallelism in the Flax NNX API. It details how NNX integrates with JAX's distributed programming infrastructure—specifically automatic sharding (`jax.jit` with `AxisType.Auto` or explicit meshes), sharding metadata on `nnx.Variable` instances, eager sharding (`nnx.use_eager_sharding`), parameter partitioning via `nnx.with_partitioning`, optimizer state sharding, and `NamedSharding` integration.

Sources: [docs_nnx/guides/flax_gspmd.md:1-18](), [flax/nnx/spmd.py:1-30]()

---

## Overview of NNX SPMD Architecture
NNX provides high-level utilities in `flax.nnx.spmd` to annotate model variables with sharding requirements without writing manual sharding constraints across every layer. When operating in automatic sharding mode (or under an active device mesh context), variables created with sharding annotations are immediately constrained or sharded across the mesh.

```mermaid
graph TB
    subgraph "Model Initialization"
        Mesh["jax.set_mesh()"] --> Var["nnx.Param with out_sharding"]
        Var --> Eager["nnx.use_eager_sharding()"]
    end
    
    subgraph "Sharding Enforcement"
        Eager --> ShardVal["flax.nnx.spmd.shard_value()"]
        ShardVal --> Constraint["jax.lax.with_sharding_constraint() or jax.sharding.reshard()"]
    end
    
    subgraph "Optimizer Integration"
        Var --> OptState["flax.nnx.training.optimizer.to_opt_state()"]
        OptState --> OptSharding["optimizer_sharding metadata"]
    end
```
Sources: [flax/nnx/spmd.py:119-148](), [flax/nnx/training/optimizer.py:49-65](), [docs_nnx/guides/flax_gspmd.md:46-68]()

---

## Variable Sharding Metadata and Eager Sharding

### Sharding Metadata on Variables
`nnx.Variable` subclasses (such as `nnx.Param`) accept metadata attributes during initialization. The primary attributes governing SPMD placement are `out_sharding`, `mesh`, and `optimizer_sharding` [docs_nnx/guides/flax_gspmd.md:72-88]().

- `out_sharding`: A tuple or `PartitionSpec` indicating how each dimension of the variable's array maps to device mesh axes.
- `mesh`: An optional `jax.sharding.Mesh` associated with the variable.

### Eager Sharding
Introduced via FLIP 4844, eager sharding enables model variables to be sharded immediately upon creation when a global mesh context is active, removing the need for manual `nnx.split`, `nnx.get_partition_spec`, and `with_sharding_constraint` boilerplate [docs_nnx/flip/4844-var-eager-sharding.md:4-38]().

```python
from flax import nnx
import jax
import jax.numpy as jnp

# Enable eager sharding globally
nnx.use_eager_sharding(True)

auto_mesh = jax.make_mesh((2, 4), ('data', 'model'))

with jax.set_mesh(auto_mesh):
  # Created and immediately sharded according to out_sharding
  w = nnx.Param(
    jnp.ones((4, 8)),
    out_sharding=(None, 'model')
  )
```
Sources: [docs_nnx/guides/flax_gspmd.md:50-88](), [docs_nnx/flip/4844-var-eager-sharding.md:4-67]()

---

## The `with_partitioning` Helper
To apply sharding annotations cleanly when initializing modules and layers, `flax.nnx.with_partitioning` wraps standard initializers [flax/nnx/spmd.py:119-131]().

```mermaid
sequenceDiagram
    participant User
    participant WithPart as flax.nnx.with_partitioning
    participant Init as Initializer (e.g. lecun_normal)
    participant Var as nnx.Param
    
    User->>WithPart: Call with (initializer, sharding=('data', 'model'))
    WithPart->>Init: Execute initializer(key, shape, dtype)
    Init->>WithPart: Return raw jax.Array
    WithPart->>Var: Instantiate Variable with out_sharding metadata
    Var->>User: Return sharded variable
```

**Usage Example:**
```python
@jax.jit
def init_sharded_linear(key):
  init_fn = nnx.nn.linear.default_kernel_init
  return nnx.Linear(
      4, 8,
      use_bias=False,
      rngs=nnx.Rngs(key),
      kernel_init=nnx.with_partitioning(init_fn, (None, 'model'))
  )
```
Sources: [flax/nnx/spmd.py:119-131](), [docs_nnx/guides/flax_gspmd.md:92-108]()

---

## Optimizer State Sharding
When training distributed models, optimizer states (such as Adam's first and second moments `mu` and `nu`) also require sharding. NNX propagates sharding metadata from model parameters to optimizer states using `optimizer_sharding` or `opt_sharding` metadata fields [flax/nnx/training/optimizer.py:49-65]().

```python
model = nnx.Linear(
    4, 2,
    rngs=nnx.Rngs(0),
    kernel_metadata={'optimizer_sharding': ('row', 'col')}
)
optimizer = nnx.Optimizer(model, optax.adam(1e-3), wrt=nnx.Param)
```
During `to_opt_state()`, any `optimizer_sharding` found on a `Variable` is mapped to `out_sharding` on the corresponding `OptVariable` state container [flax/nnx/training/optimizer.py:49-65]().

Sources: [flax/nnx/training/optimizer.py:49-65](), [tests/nnx/spmd_test.py:95-149]()

---

## Transformation Integration (`add_axis` and `remove_axis`)
When higher-order transformations like `nnx.vmap` or `nnx.scan` introduce or eliminate dimensions on variables, sharding metadata and partition specs must be adjusted accordingly. NNX implements `add_axis()` and `remove_axis()` hooks on variables and transform utilities [flax/nnx/spmd.py:36-100]().

```mermaid
graph LR
    Sub["Variable with out_sharding=('din', 'dout')"] --> VMap["nnx.vmap adds axis (index=0)"]
    VMap --> Transformed["Variable with out_sharding=('layers', 'din', 'dout')"]
    Transformed --> Scan["nnx.scan removes axis (index=0)"]
    Scan --> Restored["Variable with out_sharding=('din', 'dout')"]
```

- `flax.nnx.spmd.add_axis()`: Inserts a partition name into `out_sharding` at the specified axis index [flax/nnx/spmd.py:36-64]().
- `flax.nnx.spmd.remove_axis()`: Validates and removes a partition name from `out_sharding` at the given index [flax/nnx/spmd.py:66-99]().

Sources: [flax/nnx/spmd.py:36-100](), [tests/nnx/spmd_test.py:150-206]()

---

## Abstract Evaluation and Sharding (`as_abstract`)
When models are traced using `eval_shape`, variables are represented as abstract structures (`jax.ShapeDtypeStruct`) which may lose sharding information under auto-mesh configurations. The `as_abstract` helper inspects abstract variables and attaches a `NamedSharding` derived from their `out_sharding` and mesh metadata [flax/nnx/spmd.py:186-243]().

```python
def get_abstract_model(init_fn, mesh, *, graph: bool | None = None):
  with jax.set_mesh(mesh):
    abs_model = eval_shape(init_fn, graph=graph)
    gdef, abs_state = graphlib.split(abs_model, graph=graph)
    abs_state = jax.tree.map(
      lambda a, s: jax.ShapeDtypeStruct(a.shape, a.dtype, sharding=s),
      abs_state, get_named_sharding(abs_state, mesh)
    )
  return gdef, abs_state
```
Sources: [flax/nnx/spmd.py:175-243]()

---

## Summary Table

| Component | Purpose | Key Functions / Classes |
|-----------|---------|-------------------------|
| Eager Sharding | Immediately shard variables upon creation under a mesh | `nnx.use_eager_sharding()`, `nnx.using_eager_sharding()` |
| Initializer Wrapper | Attach sharding annotations to parameter initializers | `flax.nnx.with_partitioning` |
| Partition Inspection | Extract partition specs and named shardings from variables | `flax.nnx.spmd.get_partition_spec()`, `flax.nnx.spmd.get_named_sharding()` |
| Optimizer Sharding | Track distinct sharding rules for optimizer states | `flax.nnx.training.optimizer.to_opt_state()`, `OptVariable` |
| Transformation Hooks | Propagate sharding annotations across vmap/scan | `flax.nnx.spmd.add_axis()`, `flax.nnx.spmd.remove_axis()` |
| Abstract Evaluation | Attach shardings to shape-dtype structures during eval_shape | `flax.nnx.spmd.as_abstract()`, `flax.nnx.spmd.get_abstract_model()` |

Sources: [flax/nnx/spmd.py:1-243](), [flax/nnx/training/optimizer.py:31-65](), [tests/nnx/spmd_test.py:29-206]()

---

# Page: NNX Bridge and Linen Interop

# NNX Bridge and Linen Interop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_nnx/api_reference/flax.nnx/variables.rst](docs_nnx/api_reference/flax.nnx/variables.rst)
- [docs_nnx/guides/bridge_guide.ipynb](docs_nnx/guides/bridge_guide.ipynb)
- [docs_nnx/guides/bridge_guide.md](docs_nnx/guides/bridge_guide.md)
- [flax/nnx/bridge/__init__.py](flax/nnx/bridge/__init__.py)
- [flax/nnx/bridge/interop.py](flax/nnx/bridge/interop.py)
- [flax/nnx/bridge/module.py](flax/nnx/bridge/module.py)
- [flax/nnx/bridge/variables.py](flax/nnx/bridge/variables.py)
- [flax/nnx/bridge/wrappers.py](flax/nnx/bridge/wrappers.py)
- [tests/nnx/bridge/module_test.py](tests/nnx/bridge/module_test.py)
- [tests/nnx/bridge/wrappers_test.py](tests/nnx/bridge/wrappers_test.py)

</details>



The `flax.nnx.bridge` module provides seamless interoperability between Flax Linen (the legacy functional API utilizing explicit `Scope` objects and lazy initialization) and Flax NNX (the modern object-oriented API featuring reference semantics and eager state tracking). This bridge enables gradual, incremental migrations of large codebases from Linen to NNX or vice versa, and integrates third-party components written in either style.

---

## 1. Wrapping Architecture: `ToNNX` and `ToLinen`

To bridge the fundamental semantic gap between Linen (stateless modules, separate variable dicts) and NNX (stateful modules where variables are instance attributes), the bridge introduces two primary wrapper classes: `ToNNX` and `ToLinen`.

* `ToNNX`: Wraps a `flax.linen.Module` inside an `nnx.Module` subclass `[flax/nnx/bridge/wrappers.py:98]`. It exposes Linen's parameters and state as standard NNX `Variable` attributes (e.g., `nnx.Param`), translating calls to the underlying Linen `init`/`apply` lifecycle.
* `ToLinen` / `to_linen`: Wraps an NNX module or factory inside a Linen `Module` structure, allowing NNX components to be embedded natively within legacy Linen training loops `[flax/nnx/bridge/__init__.py:20]`.

```mermaid
graph TD
    subgraph "NNX Domain"
        A["nnx.Module"] -->|Wrapped via ToNNX| B["bridge.ToNNX"]
        B -->|Delegates to| C["linen.Module"]
    end
    subgraph "Linen Domain"
        D["linen.Module"] -->|Wrapped via ToLinen| E["bridge.ToLinen"]
        E -->|Delegates to| F["nnx.Module"]
    end
```
*Sources: `flax/nnx/bridge/wrappers.py:98-126`, `docs_nnx/guides/bridge_guide.md:47-54`*

---

## 2. Lazy Initialization and Functional Wrappers

Because Linen modules defer variable allocation until they observe input shapes (lazy by default), converted NNX modules (`ToNNX`) require a shape-based initialization pass before execution. 

### `lazy_init` and `Functional`
* `flax.nnx.bridge.lazy_init`: Executes an arbitrary method of an NNX module (or the module itself) in an initializing context (`_set_initializing(module, True)`), forcing the underlying Linen module to invoke its `init` path using sample inputs `[flax/nnx/bridge/wrappers.py:68-90]`.
* `flax.nnx.bridge.Functional`: Provides a functional API wrapper around NNX modules, mimicking Linen's `.init()` and `.apply()` semantics for state-functional transformations `[flax/nnx/bridge/wrappers.py:40-60]`.

```mermaid
graph LR
    A["ToNNX Module Instance"] -->|Pass Sample Input x| B["bridge.lazy_init"]
    B -->|Sets initializing=True| C["Linen init_with_output"]
    C -->|Allocates Variables| D["NNX Variables Created"]
    D -->|Ready for Eager Calls| E["Model Execution y = model(x)"]
```
*Sources: `flax/nnx/bridge/wrappers.py:68-166`, `tests/nnx/bridge/wrappers_test.py:47-61`*

---

## 3. Variable Translation and Partitioning

Variable representation differs significantly between APIs: Linen stores variables in nested `FrozenDict` collections categorized by type (e.g., `params`, `batch_stats`), while NNX stores variables as graph-tracked attributes wrapped in subclasses of `nnx.Variable`.

### Variable Translation Helpers (`flax.nnx.bridge.variables`)
* `NNXMeta`: A subclass of `meta.AxisMetadata` used to box `nnx.Variable` instances so they can be parsed and manipulated inside Linen's metadata-aware infrastructure `[flax/nnx/bridge/variables.py:43-55]`.
* `to_linen_var` / `to_nnx_var`: Convert individual NNX variables to Linen-compatible metadata boxes and vice versa `[flax/nnx/bridge/variables.py:89-120]`.
* `linen_vars_to_nnx_attrs` / `nnx_attrs_to_linen_vars`: Bulk converters that map entire dictionary trees between Linen collection structures and NNX attribute trees `[flax/nnx/bridge/variables.py:130-163]`.
* `with_partitioning`: Mirrors Linen's SPMD partitioning API while forwarding calls to NNX's underlying sharding infrastructure (`flax.nnx.spmd`) `[flax/nnx/bridge/variables.py:167-174]`.

```mermaid
graph TD
    A["Linen Variable Dict (FrozenDict)"] -->|linen_vars_to_nnx_attrs| B["NNX Attribute Tree"]
    B -->|nnx_attrs_to_linen_vars| A
    C["nnx.Variable w/ Metadata"] -->|to_linen_var| D["NNXMeta (AxisMetadata)"]
    D -->|to_nnx_var| C
```
*Sources: `flax/nnx/bridge/variables.py:43-164`, `tests/nnx/bridge/wrappers_test.py:151-182`*

---

## 4. Bridge Modules and Scopes

To support hybrid codebases where bridge modules need native access to both paradigms, `flax.nnx.bridge.module` supplies specialized base classes and thread-local context trackers `[flax/nnx/bridge/module.py:53-60]`.

### Key Classes and Functions
* `bridge.Module`: A hybrid module class inheriting from `nnx_module.Module` that accepts Linen-style compact definitions via `@bridge.compact` and maintains a compatibility `Scope` `[flax/nnx/bridge/module.py:70-202]`.
* `bridge.Scope`: Wraps `Rngs` and collection filters to replicate Linen scoping mechanics within NNX graph structures `[flax/nnx/bridge/module.py:70-78]`.
* `nnx_in_bridge_mdl`: Embeds a pure NNX module inside a bridge module, automatically managing RNG distribution and abstract shape evaluations (`nnx_eval_shape`) during initialization `[flax/nnx/bridge/interop.py:26-66]`.
* `linen_in_bridge_mdl`: Embeds a Linen module inside a bridge module using `ToNNX` under the hood `[flax/nnx/bridge/interop.py:69-89]`.

```mermaid
graph TD
    A["bridge.Module"] -->|Maintains| B["bridge.Scope"]
    B -->|Contains| C["Rngs & CollectionFilter"]
    A -->|Embeds NNX via| D["nnx_in_bridge_mdl"]
    A -->|Embeds Linen via| E["linen_in_bridge_mdl"]
    D --> F["nnx.Module"]
    E --> G["ToNNX Module"]
```
*Sources: `flax/nnx/bridge/module.py:44-112`, `flax/nnx/bridge/interop.py:26-90`*

---

## 5. Migration Workflows

The bridge allows teams to migrate models using either a **Top-Down** or **Bottom-Up** strategy without rewriting the entire network simultaneously.

1. **Top-Down Migration**: 
   * Start at the root model by converting it into an NNX module or `bridge.Module`.
   * Wrap legacy submodules using `bridge.ToNNX(...)`.
   * Gradually replace `ToNNX` wrappers with native NNX modules as inner components are rewritten.
2. **Bottom-Up Migration**:
   * Rewrite leaf layers into native NNX modules.
   * Wrap them using `bridge.ToLinen` or embed them inside bridge containers.
   * Propagate upwards until the entire training pipeline operates entirely in NNX.

*Sources: `docs_nnx/guides/bridge_guide.md:43-57`*

---

# Page: NNX Introspection and Surgery

# NNX Introspection and Surgery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_nnx/api_reference/flax.nnx/module.rst](docs_nnx/api_reference/flax.nnx/module.rst)
- [docs_nnx/api_reference/flax.nnx/summary.rst](docs_nnx/api_reference/flax.nnx/summary.rst)
- [docs_nnx/guides/checkpointing.ipynb](docs_nnx/guides/checkpointing.ipynb)
- [docs_nnx/guides/checkpointing.md](docs_nnx/guides/checkpointing.md)
- [docs_nnx/guides/extracting_intermediates.ipynb](docs_nnx/guides/extracting_intermediates.ipynb)
- [docs_nnx/guides/extracting_intermediates.md](docs_nnx/guides/extracting_intermediates.md)
- [docs_nnx/guides/surgery.ipynb](docs_nnx/guides/surgery.ipynb)
- [docs_nnx/guides/surgery.md](docs_nnx/guides/surgery.md)
- [docs_nnx/guides/view.ipynb](docs_nnx/guides/view.ipynb)
- [docs_nnx/guides/view.md](docs_nnx/guides/view.md)
- [docs_nnx/guides_advanced.rst](docs_nnx/guides_advanced.rst)
- [flax/nnx/nn/stochastic.py](flax/nnx/nn/stochastic.py)
- [flax/nnx/reprlib.py](flax/nnx/reprlib.py)
- [flax/nnx/summary.py](flax/nnx/summary.py)
- [tests/nnx/containers_test.py](tests/nnx/containers_test.py)
- [tests/nnx/nn/stochastic_test.py](tests/nnx/nn/stochastic_test.py)
- [tests/nnx/summary_test.py](tests/nnx/summary_test.py)

</details>



This section covers the technical architecture and APIs for inspecting, debugging, modifying, and checkpointing Flax NNX models. It details how the `reprlib` and `summary` subsystems format modules, how values and intermediates can be extracted, how runtime and abstract model surgery are performed, and how state management interfaces with checkpointing backends like Orbax.

---

## 1. Introspection: Representation, Display, and Tabulation

Flax NNX provides structured inspection tools to examine module parameters, buffer sizes, structural layouts, and execution graphs without relying solely on standard Python `repr()`.

### The `reprlib` Subsystem
The low-level representation engine resides in `flax/nnx/reprlib.py`. It defines a `Representable` base class and a descriptor protocol (`__nnx_repr__`) that yields `Object` configuration nodes and `Attr` elements [flax/nnx/reprlib.py:158-163](). 

* `Representable`: Mixin class providing custom serialization-like representation formatting [flax/nnx/reprlib.py:158]().
* `Object`: Configures container framing (types, start/end delimiters, key-value separators, indentation, and comments) [flax/nnx/reprlib.py:133-146]().
* `Attr`: Represents key-value pairs inside an `Object` scope [flax/nnx/reprlib.py:148-156]().
* `colorized()`: Applies terminal or IPython syntax highlighting colors based on active `ReprContext` settings and platform color support [flax/nnx/reprlib.py:26-130]().

```mermaid
graph TD
    A["Representable"] -->|Implements __nnx_repr__| B["get_repr"]
    B -->|Yields configuration| C["Object"]
    B -->|Yields elements| D["Attr"]
    C -->|Uses formatting| E["colorized"]
    D -->|Formats values| E
    
    classDef default stroke:#000,fill:none;
```
*Sources: [flax/nnx/reprlib.py:26-237]()*

### Model Summaries and Tabulation (`nnx.tabulate`)
To inspect layer hierarchies, parameter counts, and FLOP estimates, NNX provides `nnx.tabulate` (and underlying collection functions in `flax/nnx/summary.py`). 

The tabulation engine collects runtime metrics through `_collect_stats`, building an `ObjectInfo` structure that tracks variable paths, variable groups (`Param`, `BatchStat`, etc.), and `SizeBytes` metrics for each sub-module [flax/nnx/summary.py:61-120]().

```mermaid
graph TD
    M["nnx.tabulate(model, *args)"] -->|Traverses graph| C["_collect_stats"]
    C -->|Extracts metadata| OI["ObjectInfo"]
    OI -->|Calculates sizes| SB["SizeBytes"]
    OI -->|Groups variables| VG["Variable Groups (Param, BatchStat)"]
    VG -->|Renders via Rich| RT["Rich Table Output"]

    classDef default stroke:#000,fill:none;
```
*Sources: [flax/nnx/summary.py:61-120](), [tests/nnx/summary_test.py:24-76]()*

---

## 2. Extracting Intermediates

Extracting intermediate tensor values from a running NNX model can be achieved by utilizing custom collections, state collection via `nnx.Variable` subclasses (such as `Intermediate`), or recording activations during the forward pass. Because NNX variables are explicitly stored within the module graph or state dictionaries, sub-modules can record intermediate computations into designated non-parameter collections or state streams without breaking functional transformation boundaries (`jax.jit`, `jax.grad`).

*Sources: [docs_nnx/guides_advanced.rst:1-13]() *

---

## 3. Model Surgery

Model surgery refers to modifying an existing neural network's graph structure, sub-modules, or parameters after definition. NNX supports three primary paradigms for surgery: Pythonic object manipulation, abstract shape evaluation, and checkpoint restructuring.

### Pythonic `nnx.Module` Manipulation
Because NNX modules follow Python reference semantics rather than functional scopes, you can directly mutate attributes, swap sub-modules, perform weight-tying, or apply monkey-patching on instantiated models [docs_nnx/guides/surgery.md:13-90]().

```python
# Example operations supported natively on nnx.Module instances:
# 1. Sub-Module Swapping
model.linear1, model.linear2 = model.linear2, model.linear1

# 2. Module Sharing (Weight/Computation Tying)
model.linear2 = model.linear1

# 3. Variable Sharing (Tying specific weights, e.g., kernels)
model.linear1.kernel = model.linear2.kernel
```

### Abstract Models and State Manipulation (`nnx.eval_shape`)
To perform structural surgery or migrate checkpoints without allocating massive device memory, NNX allows creating abstract representations via `nnx.eval_shape` [docs_nnx/guides/surgery.md:92-107]().

```mermaid
graph TD
    F["Model Definition Function"] -->|Passed to| ES["nnx.eval_shape"]
    ES -->|Returns abstract model| AM["Abstract nnx.Module"]
    AM -->|Split via nnx.split| AS["Abstract State (ShapeDtypeStruct)"]
    AS -->|Manipulate / Patch| PS["Processed State PyTree"]
    PS -->|Updated via nnx.update| AM
    
    classDef default stroke:#000,fill:none;
```
*Sources: [docs_nnx/guides/surgery.md:92-120](), [docs_nnx/guides/surgery.ipynb:113-181]()*

### Checkpoint Surgery
When upgrading model architectures or changing naming conventions (e.g., renaming `linear1` to `layer1`), raw dictionary manipulation on restored checkpoints can be performed before updating the model state [docs_nnx/guides/surgery.md:121-169]().

```python
# Flattening and unflattening raw checkpoint dicts for key renaming
raw_dict = checkpointer.restore('/tmp/nnx-surgery-state')
raw_dict['layer1'] = raw_dict.pop('linear1')
```
*Sources: [docs_nnx/guides/surgery.md:121-169]()*

---

## 4. Checkpointing NNX State

Checkpointing in NNX involves serializing the decoupled components of an NNX model: the static graph structure (`GraphDef`) and the dynamic data (`State`). 

* **State Splitting**: `nnx.split(model)` divides the model into a stateless graph definition (`GraphDef`) and a pure PyTree of mutable/immutable variables (`State`) [flax/nnx/summary.py:168]().
* **Orbax Integration**: The `State` PyTree can be saved directly using `orbax.checkpoint.PyTreeCheckpointer` [docs_nnx/guides/surgery.md:130-133]().
* **Restoration and Re-merging**: Restored states are re-combined with the `GraphDef` using `nnx.merge(graphdef, state)` or injected into existing modules via `nnx.update(model, state)` [flax/nnx/summary.py:170](), [docs_nnx/guides/surgery.md:117]().

```mermaid
graph LR
    M["nnx.Module"] -->|nnx.split| S["State (PyTree)"]
    M -->|nnx.split| G["GraphDef (Static)"]
    S -->|Orbax Checkpointer| O["Disk / Storage"]
    O -->|Restore state| R["Restored State"]
    R -->|nnx.merge / nnx.update| M2["Updated nnx.Module"]
    G -->|nnx.merge| M2

    classDef default stroke:#000,fill:none;
```
*Sources: [flax/nnx/summary.py:168-172](), [docs_nnx/guides/surgery.md:130-133]()*

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api_reference/flax.training.rst](docs/api_reference/flax.training.rst)
- [flax/__init__.py](flax/__init__.py)
- [flax/core/partial_eval.py](flax/core/partial_eval.py)
- [flax/jax_utils.py](flax/jax_utils.py)
- [flax/testing/__init__.py](flax/testing/__init__.py)
- [flax/testing/benchmark.py](flax/testing/benchmark.py)
- [flax/training/__init__.py](flax/training/__init__.py)
- [flax/training/common_utils.py](flax/training/common_utils.py)

</details>



## Purpose and Scope

This section provides an overview of Flax training utilities shared by both the Linen and NNX APIs, covering state management, optimizers, checkpoints, distributed helpers, metrics, and logging. As a parent page, this document outlines the high-level architecture and points to dedicated child pages for deep technical details.

Sources: [flax/jax_utils.py:15-184](), [flax/training/common_utils.py:15-108]()

---

## 4.1 TrainState and Optimization

Flax provides standard abstractions for tracking training progress, parameters, and optimizer states. For Linen models, `TrainState` encapsulates the step count, model parameters, apply function, and optimizer state (integrated with Optax). For NNX models, `nnx.Optimizer` handles state updates natively via reference semantics. Additionally, training pipelines frequently incorporate exponential moving average (EMA) of weights, early stopping logic, and dynamic loss scaling for mixed-precision training.

For details, see [TrainState and Optimization](#4.1).

```mermaid
graph TD
    subgraph "Optimization Components"
        TS["TrainState(flax/training/train_state.py)"] --> Opt["Optax Integration"]
        OptNC["nnx.Optimizer(flax/nnx)"] --> Optax["optax.GradientTransformation"]
    end
    
    subgraph "Utilities"
        ES["EarlyStopping"]
        EMA["Exponential Moving Average"]
    end
    
    TS --> ES
    TS --> EMA
```

Sources: [docs/api_reference/flax.training.rst:35-50]()

---

## 4.2 Checkpointing with Orbax

State persistence during and after training is managed through a robust checkpointing infrastructure that supports both legacy mechanisms and modern Orbax integration. Checkpoint systems handle saving and restoring nested PyTrees, multiprocess arrays across distributed cluster environments, and automated retention policies (keeping the top $N$ checkpoints or intervals).

For details, see [Checkpointing with Orbax](#4.2).

```mermaid
graph TD
    subgraph "Checkpoint System"
        SC["save_checkpoint()"] --> OCP["orbax.checkpoint.Checkpointer"]
        RC["restore_checkpoint()"] --> OCP
        MP["save_checkpoint_multiprocess()"] --> GDA["GlobalAsyncCheckpointManager"]
    end
    
    OCP --> HND["ocp.PyTreeCheckpointHandler"]
```

Sources: [docs/api_reference/flax.training.rst:5-21]()

---

## 4.3 Distributed Training Utilities

To facilitate multi-device data-parallel training (via `jax.pmap` or multi-host setups), Flax provides helpers in `jax_utils` and `common_utils`. These utilities manage array replication (`replicate`, `unreplicate`), local device sharding (`shard`, `shard_prng_key`), metric gathering (`get_metrics`), and eager device prefetching (`prefetch_to_device`) to overlap host data loading with device compute.

For details, see [Distributed Training Utilities](#4.3).

```mermaid
graph TD
    subgraph "Distributed Training Utilities"
        JU["flax.jax_utils"] --> REP["replicate()"]
        JU --> PREF["prefetch_to_device()"]
        CU["flax.training.common_utils"] --> SHARD["shard()"]
        CU --> MET["get_metrics()"]
    end
```

Sources: [flax/jax_utils.py:34-184](), [flax/training/common_utils.py:26-88]()

---

## 4.4 Metrics and Logging

Model monitoring and experiment tracking rely on serialization tools and event loggers. Flax incorporates the TensorBoard `SummaryWriter` wrapper alongside file system abstractions (`flax.io`) supporting local disks and cloud storage buckets. These primitives streamline the logging of scalars, histograms, images, text, and hyperparameter dictionaries during training loops.

For details, see [Metrics and Logging](#4.4).

```mermaid
graph TD
    subgraph "Logging Infrastructure"
        SW["SummaryWriter(flax.metrics.tensorboard)"] --> TB["TensorBoard Event Files"]
        IO["flax.io"] --> GFILE["Cloud & Local File System Abstraction"]
    end
```

Sources: [flax/testing/benchmark.py:35-43]()

---

# Page: TrainState and Optimization

# TrainState and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_nnx/api_reference/flax.nnx/training/ema.rst](docs_nnx/api_reference/flax.nnx/training/ema.rst)
- [docs_nnx/api_reference/flax.nnx/training/index.rst](docs_nnx/api_reference/flax.nnx/training/index.rst)
- [docs_nnx/flip/4844-var-eager-sharding.md](docs_nnx/flip/4844-var-eager-sharding.md)
- [docs_nnx/guides/flax_gspmd.ipynb](docs_nnx/guides/flax_gspmd.ipynb)
- [docs_nnx/guides/flax_gspmd.md](docs_nnx/guides/flax_gspmd.md)
- [docs_nnx/guides/optimization_cookbook.ipynb](docs_nnx/guides/optimization_cookbook.ipynb)
- [docs_nnx/guides/optimization_cookbook.md](docs_nnx/guides/optimization_cookbook.md)
- [docs_nnx/guides/transforms.ipynb](docs_nnx/guides/transforms.ipynb)
- [docs_nnx/guides/transforms.md](docs_nnx/guides/transforms.md)
- [flax/linen/fp8_ops.py](flax/linen/fp8_ops.py)
- [flax/nnx/training/ema.py](flax/nnx/training/ema.py)
- [flax/nnx/training/metrics.py](flax/nnx/training/metrics.py)
- [flax/nnx/training/optimizer.py](flax/nnx/training/optimizer.py)
- [flax/traceback_util.py](flax/traceback_util.py)
- [flax/training/dynamic_scale.py](flax/training/dynamic_scale.py)
- [flax/training/early_stopping.py](flax/training/early_stopping.py)
- [flax/training/train_state.py](flax/training/train_state.py)
- [tests/early_stopping_test.py](tests/early_stopping_test.py)
- [tests/linen/linen_linear_test.py](tests/linen/linen_linear_test.py)
- [tests/nnx/ema_test.py](tests/nnx/ema_test.py)
- [tests/nnx/metrics_test.py](tests/nnx/metrics_test.py)

</details>



## Purpose and Scope

This page documents the training infrastructure shared across Flax's APIs, focusing on parameter state management, optimization, metrics tracking, early stopping, and numerical stability utilities. It covers both the traditional functional `TrainState` pattern used primarily with the Linen API and `nnx.Optimizer` used with the NNX API, along with Optax integration, `DynamicScale`, `EarlyStopping`, and `nnx.metrics`.

For checkpoint storage of training states, see [Checkpointing with Orbax](#4.2). For distributed execution helpers, see [Distributed Training Utilities](#4.3).

## TrainState Overview (Linen API)

`TrainState` is defined in [flax/training/train_state.py]() and serves as a immutable PyTree dataclass container for functional training loops. It encapsulates the model's trainable parameters, optimizer configuration, optimizer state, training step count, and model application function.

```mermaid
graph TB
    subgraph "Code-Space Entities"
        TS["TrainState<br/>flax/training/train_state.py"]
        TX["optax.GradientTransformation<br/>optax"]
        ApplyFn["apply_fn<br/>model.apply"]
        Params["params<br/>core.FrozenDict"]
        OptState["opt_state<br/>optax.OptState"]
        Step["step<br/>int | jax.Array"]
    end
    
    TS -->|contains| Params
    TS -->|contains| TX
    TS -->|contains| OptState
    TS -->|contains| Step
    TS -->|contains| ApplyFn
    
    subgraph "Update Flow"
        Grads["grads"] -->|passed to| ApplyGrad["TrainState.apply_gradients()<br/>flax/training/train_state.py:81"]
        ApplyGrad -->|calls| TxUpdate["tx.update()"]
        TxUpdate -->|returns| Updates["updates, new_opt_state"]
        Updates -->|applied via| ApplyUpdates["optax.apply_updates()"]
        ApplyUpdates -->|produces| NewParams["new_params"]
        NewParams -->|replaces| TS
    end
```

### Creating and Using TrainState

A `TrainState` instance is initialized via `TrainState.create()` and updated using `.apply_gradients()` [flax/training/train_state.py:81-140]().

```python
state = TrainState.create(
    apply_fn=model.apply,
    params=variables['params'],
    tx=tx
)
state = state.apply_gradients(grads=grads)
```

**Sources:** [flax/training/train_state.py:25-140]()

---

## Optimization in NNX (`nnx.Optimizer`)

The NNX API manages mutable state using reference semantics, eliminating the need to manually thread parameter dictionaries through a functional state container. The `nnx.Optimizer` class in [flax/nnx/training/optimizer.py]() wraps an NNX `Module` and an Optax gradient transformation to handle gradient updates in place.

```mermaid
graph TB
    subgraph "Code Entities"
        Module["nnx.Module"]
        Optimizer["nnx.Optimizer<br/>flax/nnx/training/optimizer.py:94"]
        Filter["filterlib.Filter<br/>wrt=nnx.Param"]
        Tx["optax.GradientTransformation"]
        OptState["optimizer.opt_state<br/>OptVariable / OptArray"]
    end
    
    Module -->|filtered by| Filter
    Optimizer -->|wraps| Tx
    Optimizer -->|tracks| OptState
    
    subgraph "Update Execution"
        Grads["grads"] -->|passed to| OptUpdate["optimizer.update(model, grads)<br/>flax/nnx/training/optimizer.py:178"]
        OptUpdate -->|mutates| Module
        OptUpdate -->|updates| OptState
    end
```

### Key Features of `nnx.Optimizer`
- **Reference Semantics**: Unlike functional `TrainState`, `nnx.Optimizer.update()` mutates the model parameters in place [flax/nnx/training/optimizer.py:178-244]().
- **Variable Filtering**: The `wrt` argument specifies which variables (e.g., `nnx.Param`) are optimized [flax/nnx/training/optimizer.py:131-167]().
- **Optax Integration**: Wraps standard Optax gradient transformations directly [flax/nnx/training/optimizer.py:131-167]().

**Sources:** [flax/nnx/training/optimizer.py:31-244]()

---

## Exponential Moving Average (EMA)

Exponential Moving Average (EMA) is used to maintain a smoothed copy of model weights during training, which often improves evaluation stability and generalization.

### Implementation Overview
EMA tracks parameter trajectories by computing a running exponential average:

$$\theta_{\text{ema}} \leftarrow \beta \theta_{\text{ema}} + (1 - \beta) \theta$$

where $\beta$ is the decay factor. In the Flax NNX ecosystem, EMA utilities manage these shadow parameters alongside standard updates.

**Sources:** [flax/nnx/training/ema.py]() (cluster file), [docs_nnx/api_reference/flax.nnx/training/ema.rst]() (cluster file)

---

## Metrics Infrastructure (`nnx.metrics`)

Flax provides stateful metrics tracking via `nnx.metrics` to accumulate evaluation and training statistics (such as loss, accuracy, and streaming descriptive statistics) across batches [flax/nnx/training/metrics.py:35-187]().

```mermaid
graph TB
    subgraph "Metric Code Hierarchy"
        BaseMetric["nnx.metrics.Metric<br/>flax/nnx/training/metrics.py:35"]
        Average["nnx.metrics.Average<br/>flax/nnx/training/metrics.py:58"]
        Welford["nnx.metrics.Welford<br/>flax/nnx/training/metrics.py:141"]
        MultiMetric["nnx.MultiMetric"]
    end
    
    BaseMetric -->|subclassed by| Average
    BaseMetric -->|subclassed by| Welford
    BaseMetric -->|aggregates| MultiMetric
    
    subgraph "Operations"
        Update["metric.update(**kwargs)"]
        Compute["metric.compute()"]
        Reset["metric.reset()"]
    end
    
    Average --> Update
    Average --> Compute
    Welford --> Update
    Welford --> Compute
```

### Key Metric Classes
- `Average`: Accumulates running totals and counts to compute streaming averages [flax/nnx/training/metrics.py:58-132]().
- `Welford`: Computes mean, variance, and standard error of streaming data numerically stably using Welford's algorithm [flax/nnx/training/metrics.py:141-187]().
- `MultiMetric`: Combines multiple metric objects into a single container that can be updated and queried concurrently [tests/nnx/metrics_test.py:112-132]().

**Sources:** [flax/nnx/training/metrics.py:29-187](), [tests/nnx/metrics_test.py:27-168]()

---

## Early Stopping and Dynamic Loss Scaling

### Early Stopping
The `EarlyStopping` class [flax/training/early_stopping.py:22-95]() monitors evaluation metrics (such as validation loss) to halt training when improvement stagnates over a given `patience` interval.

```python
early_stop = EarlyStopping(min_delta=1e-3, patience=2)
early_stop = early_stop.update(val_loss)
if early_stop.should_stop:
  break
```

**Sources:** [flax/training/early_stopping.py:22-95]()

### Dynamic Loss Scaling
For mixed-precision training (e.g., `float16`), numerical underflow or overflow can corrupt gradients. `DynamicScale` [flax/training/dynamic_scale.py:36-163]() automatically adjusts the loss scale factor to maximize precision without causing overflow.

```python
dyn_scale = DynamicScale(growth_interval=2000)
dyn_scale, is_fin, loss, grad = dyn_scale.value_and_grad(loss_fn)(params)
```

**Sources:** [flax/training/dynamic_scale.py:36-163]()

---

# Page: Checkpointing with Orbax

# Checkpointing with Orbax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/converting_and_upgrading/orbax_upgrade_guide.rst](docs/guides/converting_and_upgrading/orbax_upgrade_guide.rst)
- [docs/guides/parallel_training/flax_on_pjit.ipynb](docs/guides/parallel_training/flax_on_pjit.ipynb)
- [docs/guides/parallel_training/flax_on_pjit.md](docs/guides/parallel_training/flax_on_pjit.md)
- [docs/guides/training_techniques/use_checkpointing.ipynb](docs/guides/training_techniques/use_checkpointing.ipynb)
- [docs/guides/training_techniques/use_checkpointing.md](docs/guides/training_techniques/use_checkpointing.md)
- [flax/training/checkpoints.py](flax/training/checkpoints.py)
- [flax/training/orbax_utils.py](flax/training/orbax_utils.py)
- [tests/checkpoints_test.py](tests/checkpoints_test.py)

</details>



## Purpose and Scope

This page documents Flax's checkpoint system for saving and restoring model state during training, covering the transition to the modern Orbax-based checkpoint backend, legacy msgpack support, handling of multiprocess arrays in distributed training via `GlobalAsyncCheckpointManager`, asynchronous checkpointing (`AsyncManager`), and checkpoint lifecycle management including retention policies and upgrade workflows.

Sources: [flax/training/checkpoints.py:15-20](), [docs/guides/training_techniques/use_checkpointing.md:13-24]()

---

## Architecture Overview

Flax's checkpoint system provides two backends controlled by configuration flags: a modern Orbax-based implementation and a legacy msgpack-based system. The system handles both single-host and multi-process environments, utilizing `orbax.checkpoint` (`ocp`) alongside JAX's array serialization layers.

```mermaid
graph TB
    subgraph "User API Entrypoints"
        SaveCkpt["checkpoints.save_checkpoint()"]
        SaveCkptMP["checkpoints.save_checkpoint_multiprocess()"]
        RestoreCkpt["checkpoints.restore_checkpoint()"]
        LatestCkpt["checkpoints.latest_checkpoint()"]
    end
    
    subgraph "Backend Router"
        ConfigFlag["config.flax_use_orbax_checkpointing"]
        OrbaxParam["orbax_checkpointer"]
    end
    
    subgraph "Orbax Backend Classes"
        OcCheckpointer["ocp.Checkpointer"]
        PyTreeHandler["ocp.PyTreeCheckpointHandler"]
        AsyncCheckpointer["ocp.AsyncCheckpointer"]
        CheckpointManager["ocp.CheckpointManager"]
    end
    
    subgraph "Legacy Serialization Layer"
        ToBytes["serialization.to_bytes()"]
        Msgpack["msgpack serialization"]
        FileIO["io.GFile"]
    end
    
    subgraph "Distributed Utilities"
        IsMPA["_is_multiprocess_array()"]
        SplitMPA["_split_mp_arrays()"]
        GlobalAsyncManager["GlobalAsyncCheckpointManager"]
    end
    
    SaveCkpt --> ConfigFlag
    SaveCkptMP --> ConfigFlag
    ConfigFlag --> OcCheckpointer
    ConfigFlag --> ToBytes
    OrbaxParam --> OcCheckpointer
    
    OcCheckpointer --> PyTreeHandler
    OcCheckpointer --> AsyncCheckpointer
    CheckpointManager --> OcCheckpointer
    
    ToBytes --> Msgpack
    Msgpack --> FileIO
    
    SaveCkptMP --> IsMPA
    IsMPA --> SplitMPA
    SplitMPA --> GlobalAsyncManager
    
    RestoreCkpt --> LatestCkpt
```

**System Architecture and Code Entity Mapping**

Sources: [flax/training/checkpoints.py:34-46](), [flax/training/checkpoints.py:126-132](), [flax/training/checkpoints.py:580-605]()

---

## Saving and Restoring Checkpoints

### Single-Host and Multi-Process Saving

The `save_checkpoint` function handles writing model state, optimizer states, and configuration metadata to disk. When `flax_use_orbax_checkpointing` is enabled, it delegates to Orbax handlers. Otherwise, it uses legacy msgpack serialization or `GlobalAsyncCheckpointManager` for distributed arrays.

```python
from flax.training import checkpoints

checkpoints.save_checkpoint(
    ckpt_dir='/tmp/checkpoints',
    target={'params': params, 'opt_state': opt_state},
    step=1000,
    keep=3
)
```

Sources: [flax/training/checkpoints.py:580-645](), [docs/guides/training_techniques/use_checkpointing.md:119-146]()

### Restoration Logic

The `restore_checkpoint` function detects whether a checkpoint is stored in Orbax format (checking for files like `checkpoint`, `_METADATA`, or `manifest.ocdbt`) or legacy format, invoking the appropriate deserializer.

```mermaid
graph TB
    Start["restore_checkpoint()"]
    CheckDir{"is_directory(path)?"}
    GetLatest["latest_checkpoint()"]
    CheckExists{"io.exists(path)?"}
    IsOrbax{"_is_orbax_checkpoint()"}
    
    OrbaxRestore["ocp.Checkpointer.restore()"]
    LegacyRestore["serialization.msgpack_restore()"]
    RestoreMPA["_restore_mpas()"]
    ReturnTarget["Return target pytree"]
    
    Start --> CheckDir
    CheckDir -->|Yes| GetLatest
    CheckDir -->|No| CheckExists
    GetLatest --> CheckExists
    CheckExists -->|No| ReturnTarget
    CheckExists -->|Yes| IsOrbax
    
    IsOrbax -->|True| OrbaxRestore
    IsOrbax -->|False| LegacyRestore
    
    OrbaxRestore --> RestoreMPA
    LegacyRestore --> RestoreMPA
    RestoreMPA --> ReturnTarget
```

**Restoration Flow and Code Entities**

Sources: [flax/training/checkpoints.py:126-132](), [flax/training/checkpoints.py:1001-1050]()

---

## Multiprocess Arrays and Distributed Checkpointing

Distributed arrays (such as `jax.Array` instances that are not fully addressable locally) require specialized handling across multi-host setups.

### Detection and Separation

`_is_multiprocess_array` inspects whether a value is a partitioned `jax.Array` distributed across multiple hosts:

```python
def _is_multiprocess_array(value: Any) -> bool:
  if isinstance(value, jax.Array):
    return not value.is_fully_addressable
  return False
```

`_split_mp_arrays` scans the target pytree, extracts non-fully-addressable arrays, replaces them with `MP_ARRAY_PH` placeholders (`//GDAPlaceholder:`), and routes them to a separate `_gda` directory structure [flax/training/checkpoints.py:90-95](), [flax/training/checkpoints.py:167-186]().

Sources: [flax/training/checkpoints.py:90-95](), [flax/training/checkpoints.py:167-186]()

---

## Orbax Integration Utilities

The `flax.training.orbax_utils` module provides helper functions bridging Flax structures with Orbax checkpointing APIs.

| Function | Description |
|----------|-------------|
| `is_multi_device_array()` | Returns `True` if a `jax.Array` is not fully replicated, instructing Orbax to save via Tensorstore [flax/training/orbax_utils.py:28-32]() |
| `save_args_from_target()` | Generates a pytree of `ocp.SaveArgs` matching the target structure [flax/training/orbax_utils.py:35-37]() |
| `restore_args_from_target()` | Inspects sharding attributes on target arrays to construct `ocp.RestoreArgs` or `ArrayRestoreArgs` [flax/training/orbax_utils.py:52-97]() |

**Example using `orbax_utils`:**
```python
from flax.training import orbax_utils
import orbax.checkpoint as ocp

save_args = orbax_utils.save_args_from_target(ckpt)
restore_args = orbax_utils.restore_args_from_target(target, mesh=None)
```

Sources: [flax/training/orbax_utils.py:1-97]()

---

## Retention Policies, Lifecycles, and Async Checkpointing

### Asynchronous Checkpointing via `AsyncManager`

`AsyncManager` wraps a `thread.ThreadPoolExecutor` to execute saving tasks asynchronously, avoiding blocking training steps [flax/training/checkpoints.py:134-165]().

```python
class AsyncManager:
  def __init__(self, max_workers: int = 1):
    self.executor = thread.ThreadPoolExecutor(max_workers=max_workers)
    self.save_future = None

  def wait_previous_save(self):
    if self.save_future and not self.save_future.done():
      self.save_future.result()

  def save_async(self, task: Callable[[], Any]):
    self.wait_previous_save()
    self.save_future = self.executor.submit(task)
```

Sources: [flax/training/checkpoints.py:134-165]()

### Retention and Cleanup Logic

Checkpoint retention is managed via `keep`, `overwrite`, and `keep_every_n_steps` arguments. The cleanup routine (`_remove_invalid_ckpts`) inspects existing checkpoint directories, enforces the maximum number of retained checkpoints, and honors periodic checkpoint intervals [flax/training/checkpoints.py:383-442]().

Sources: [flax/training/checkpoints.py:383-442]()

---

## Migration and Upgrade Guides

To migrate legacy `flax.training.checkpoints` calls to Orbax:

1. **Global Backend Flag**: Set `flax.config.update('flax_use_orbax_checkpointing', True)` to transparently route legacy checkpoint calls through Orbax [docs/guides/training_techniques/use_checkpointing.md:36]().
2. **Top-Level `CheckpointManager`**: Use `orbax.checkpoint.CheckpointManager` combined with `CheckpointManagerOptions` for advanced versioning and retention [docs/guides/converting_and_upgrading/orbax_upgrade_guide.rst:55-63]().
3. **Stateless `Checkpointer`**: For lightweight saves without a manager, use `ocp.Checkpointer(ocp.PyTreeCheckpointHandler())` [docs/guides/converting_and_upgrading/orbax_upgrade_guide.rst:108-137]().

Sources: [docs/guides/converting_and_upgrading/orbax_upgrade_guide.rst:1-137](), [docs/guides/training_techniques/use_checkpointing.md:26-40]()

---

# Page: Distributed Training Utilities

# Distributed Training Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api_reference/flax.training.rst](docs/api_reference/flax.training.rst)
- [docs/guides/converting_and_upgrading/haiku_migration_guide.rst](docs/guides/converting_and_upgrading/haiku_migration_guide.rst)
- [docs/guides/converting_and_upgrading/linen_upgrade_guide.rst](docs/guides/converting_and_upgrading/linen_upgrade_guide.rst)
- [docs/guides/converting_and_upgrading/optax_update_guide.rst](docs/guides/converting_and_upgrading/optax_update_guide.rst)
- [docs/guides/converting_and_upgrading/regular_dict_upgrade_guide.rst](docs/guides/converting_and_upgrading/regular_dict_upgrade_guide.rst)
- [docs/guides/converting_and_upgrading/rnncell_upgrade_guide.rst](docs/guides/converting_and_upgrading/rnncell_upgrade_guide.rst)
- [docs/guides/flax_fundamentals/setup_or_nncompact.rst](docs/guides/flax_fundamentals/setup_or_nncompact.rst)
- [docs/guides/model_inspection/extracting_intermediates.rst](docs/guides/model_inspection/extracting_intermediates.rst)
- [docs/guides/parallel_training/ensembling.rst](docs/guides/parallel_training/ensembling.rst)
- [docs/guides/training_techniques/batch_norm.rst](docs/guides/training_techniques/batch_norm.rst)
- [docs/guides/training_techniques/dropout.rst](docs/guides/training_techniques/dropout.rst)
- [flax/core/partial_eval.py](flax/core/partial_eval.py)
- [flax/jax_utils.py](flax/jax_utils.py)
- [flax/training/common_utils.py](flax/training/common_utils.py)
- [tests/jax_utils_test.py](tests/jax_utils_test.py)

</details>



## Purpose and Scope

This document covers Flax's utilities for distributed data-parallel training using `jax.pmap`. These utilities handle common operations like sharding data across devices (`flax.training.common_utils.shard`), replicating model state (`flax.jax_utils.replicate`), synchronizing gradients, and prefetching data to overlap computation with data transfer (`flax.jax_utils.prefetch_to_device`).

For model state management and optimization, see [TrainState and Optimization](#4.1). For saving and loading distributed checkpoints, see [Checkpointing with Orbax](#4.2).

Sources: [flax/jax_utils.py:34-184](), [flax/training/common_utils.py:26-91]()

---

## Data Parallel Training with pmap

Flax provides utilities to work with `jax.pmap`, which replicates computation across multiple devices (GPUs or TPU cores) in a data-parallel fashion. Each device processes a shard of the batch and synchronizes gradients across devices.

### Basic pmap Pattern

```mermaid
graph TB
    subgraph "Host"
        BatchData["BatchData"]
        TrainState["TrainState"]
    end
    
    subgraph "Device Operations"
        Shard["common_utils.shard()"]
        Replicate["jax_utils.replicate()"]
        
        subgraph "pmap Computation"
            Device0["Device0_Forward_Backward"]
            Device1["Device1_Forward_Backward"]
            DeviceN["DeviceN_Forward_Backward"]
            
            Sync["lax.pmean()"]
        end
        
        Unreplicate["jax_utils.unreplicate()"]
    end
    
    BatchData --> Shard
    TrainState --> Replicate
    
    Shard --> Device0
    Shard --> Device1
    Shard --> DeviceN
    
    Replicate --> Device0
    Replicate --> Device1
    Replicate --> DeviceN
    
    Device0 --> Sync
    Device1 --> Sync
    DeviceN --> Sync
    
    Sync --> Unreplicate
```
*Figure 1: Data flow connecting `flax.training.common_utils.shard` and `flax.jax_utils.replicate` with `jax.pmap` and `flax.jax_utils.unreplicate`.*

Sources: [flax/jax_utils.py:34-74](), [flax/training/common_utils.py:26-38]()

---

## Data Sharding Utilities

### common_utils.shard()

The `shard()` function [flax/training/common_utils.py:26-38]() reshapes a batch to split it across local devices. It takes arrays with shape `(batch_size, ...)` and reshapes them to `(local_device_count, batch_per_device, ...)`.

```python
# Input:  (128, 224, 224, 3)  - batch of 128 images
# Output: (8, 16, 224, 224, 3) - 8 devices, 16 images each
sharded_batch = common_utils.shard(batch)
```

The function works on pytrees via `jax.tree_util.tree_map`, automatically sharding all arrays [flax/training/common_utils.py:36-38]():

```python
batch = {
    'image': images,      # (128, 224, 224, 3)
    'label': labels,      # (128,)
}
sharded = common_utils.shard(batch)
```

Sources: [flax/training/common_utils.py:26-38]()

---

## State Management Across Devices

### Replicating State

`jax_utils.replicate()` [flax/jax_utils.py:34-54]() copies the training state to all devices using a `jax.sharding.Mesh` and `jax.NamedSharding`.

```python
state = jax_utils.replicate(state)
```

Sources: [flax/jax_utils.py:34-54]()

### Unreplicating Results

`jax_utils.unreplicate()` [flax/jax_utils.py:57-74]() extracts a single copy from replicated arrays, checking for fully replicated arrays or extracting via `addressable_shards[0].data`.

```python
metrics = jax_utils.unreplicate(metrics)
```

Sources: [flax/jax_utils.py:57-74]()

### Aggregating Metrics

`common_utils.get_metrics()` [flax/training/common_utils.py:71-87]() aggregates metrics collected over multiple training steps by unreplicating and stacking them using `stack_forest`.

Sources: [flax/training/common_utils.py:71-87]()

---

## Device Prefetching

### prefetch_to_device()

The `prefetch_to_device()` function [flax/jax_utils.py:132-183]() takes an iterator and returns a new iterator that fills an on-device prefetch buffer using a `collections.deque`. Eager prefetching overlaps compute and data transfer, particularly on GPUs.

```python
train_iter = jax_utils.prefetch_to_device(train_iter, size=2)
for batch in train_iter:
    state, metrics = p_train_step(state, batch)
```

Sources: [flax/jax_utils.py:132-183]()

---

## Handling Variable Batch Sizes

```mermaid
graph LR
    subgraph "Input Processing"
        Input["InputBatch"]
        Pad["PadBatch"]
        Shard["common_utils.shard()"]
    end
    
    subgraph "Computation"
        Compute["jax.pmap()"]
    end
    
    subgraph "Output Processing"
        Unshard["GatherDevices"]
        Unpad["UnpadResults"]
        Output["FinalOutput"]
    end
    
    Input --> Pad
    Pad --> Shard
    Shard --> Compute
    Compute --> Unshard
    Unshard --> Unpad
    Unpad --> Output
```
*Figure 2: Workflow mapping batch padding, sharding via `common_utils.shard`, execution via `jax.pmap`, and un-padding.*

Sources: [flax/jax_utils.py:30-184](), [flax/training/common_utils.py:26-38]()

---

## Common Training Loop Patterns

### Multi-Device Training Loop Integration

Training loops combine `common_utils.shard()`, `jax_utils.replicate()`, and `jax_utils.prefetch_to_device()` to execute synchronized gradient updates across devices:

```python
state = jax_utils.replicate(state)
p_train_step = jax.pmap(train_step, axis_name='batch')

for batch in prefetch_to_device(train_iter, size=2):
    state, metrics = p_train_step(state, batch)
```

Sources: [flax/jax_utils.py:34-183](), [flax/training/common_utils.py:26-38]()

---

## Utility Functions Reference

### Data Sharding

| Function | Module | Purpose |
|----------|--------|---------|
| `shard(xs)` | `flax.training.common_utils` | Reshape pytree to `(n_devices, batch_per_device, ...)` [flax/training/common_utils.py:26-38]() |
| `shard_prng_key(key)` | `flax.training.common_utils` | Split PRNG key across devices [flax/training/common_utils.py:41-54]() |

### State Management

| Function | Module | Purpose |
|----------|--------|---------|
| `replicate(tree, devices=None)` | `flax.jax_utils` | Replicate pytree to all devices [flax/jax_utils.py:34-54]() |
| `unreplicate(tree)` | `flax.jax_utils` | Extract single copy from device [flax/jax_utils.py:57-74]() |
| `get_metrics(device_metrics)` | `flax.training.common_utils` | Unreplicate and stack metrics [flax/training/common_utils.py:71-87]() |

### Data Transfer

| Function | Module | Purpose |
|----------|--------|---------|
| `prefetch_to_device(iterator, size, ...)` | `flax.jax_utils` | Prefetch batches to device memory [flax/jax_utils.py:132-183]() |

Sources: [flax/jax_utils.py:34-183](), [flax/training/common_utils.py:26-87]()

---

# Page: Metrics and Logging

# Metrics and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/nlp_seq/input_pipeline.py](examples/nlp_seq/input_pipeline.py)
- [examples/nlp_seq/input_pipeline_test.py](examples/nlp_seq/input_pipeline_test.py)
- [flax/io.py](flax/io.py)
- [flax/metrics/tensorboard.py](flax/metrics/tensorboard.py)
- [tests/io_test.py](tests/io_test.py)
- [tests/tensorboard_test.py](tests/tensorboard_test.py)

</details>



The purpose of this page is to document Flax's metrics tracking infrastructure via the TensorBoard `SummaryWriter` located in `flax.metrics.tensorboard` [flax/metrics/tensorboard.py:15-85](), the cloud-compatible file system abstraction layer in `flax.io` [flax/io.py:15-18](), and how these tools integrate into training loops and examples.

---

## 1. TensorBoard SummaryWriter (`flax.metrics.tensorboard`)

Flax provides a lightweight wrapper around TensorFlow's summary writing capabilities, enabling seamless logging of scalars, images, histograms, audio, text, and hyperparameter configurations to TensorBoard event files without requiring a full TensorFlow runtime for core computations.

### Key Classes and Functions

- `SummaryWriter`: The primary entry point class [flax/metrics/tensorboard.py:82-85]() for recording event and summary protos. It initializes a file writer and configures automatic flushing.
- `_flatten_dict()`: A utility function [flax/metrics/tensorboard.py:29-39]() that recursively flattens nested dictionaries (such as `ConfigDict` objects) into flat key-value pairs compatible with TensorBoard's hparams plugin.
- `_as_default()`: A context manager [flax/metrics/tensorboard.py:67-80]() managing the active summary writer scope and handling conditional flushing behavior.

```mermaid
title "TensorBoard Logging Data Flow"
graph TD
    A["Training Loop / Model Step"] -->| "scalar, image, histogram, text" | B["SummaryWriter" flax/metrics/tensorboard.py:82-85]
    B -->| "Flatten / Validate Types" | C["_flatten_dict" flax/metrics/tensorboard.py:29-39]
    B -->| "Check Directory / Create" | D["flax.io" flax/io.py:15-18]
    B -->| "As Default Context" | E["_as_default" flax/metrics/tensorboard.py:67-80]
    E -->| "Write Protocol Buffer" | F["tf.summary Writers" flax/metrics/tensorboard.py:98]
    F -->| "Flush Event File" | G["tfevents on Disk" tests/tensorboard_test.py:70-83]
```
Sources: [flax/metrics/tensorboard.py:15-123](), [tests/tensorboard_test.py:69-89]()

### Summary Methods

The `SummaryWriter` class exposes several logging methods:

- `scalar(tag, value, step)` [flax/metrics/tensorboard.py:112-123](): Logs scalar numeric values (loss, learning rate, accuracy) for a given training step.
- `image(tag, image, step, max_outputs)` [flax/metrics/tensorboard.py:124-155](): Logs 2D, 3D, or 4D NumPy arrays as RGB or grayscale images. Automatically rescales or expands dimensions to fit `[k, h, w, 3]`.
- `audio(tag, audiodata, step, sample_rate, max_outputs)` [flax/metrics/tensorboard.py:156-185](): Saves audio waveforms clipped to `[-1.0, 1.0]` as WAV encoded summaries.
- `histogram(tag, values, step, bins)` [flax/metrics/tensorboard.py:186-199](): Flattens input arrays and computes distribution histograms.
- `text(tag, textdata, step)` [flax/metrics/tensorboard.py:200-202](): Records string text summaries.

Sources: [flax/metrics/tensorboard.py:82-202]()

---

## 2. IO Abstraction Layer (`flax.io`)

The `flax.io` module provides an abstraction layer over file system operations [flax/io.py:15-18](). Its primary objective is to avoid requiring TensorFlow as a mandatory open-source dependency solely for `tensorflow.io.gfile` functions, while gracefully falling back to standard library operations (`os`, `shutil`, `glob`) or leveraging `tensorflow.io.gfile` when TensorFlow is present (which is required for cloud storage paths like `gs://`).

### Backend Modes and Shim Operations

- `BackendMode`: An enumeration defining the underlying file system provider (`DEFAULT` or `TF`) [flax/io.py:33-36]().
- `override_mode(override)`: A context manager [flax/io.py:69-83]() used primarily in testing to temporarily force a specific `BackendMode`.
- `GFile(name, mode)` [flax/io.py:97-107](): Opens files using either Python's built-in `open` or `gfile.GFile`.
- Directory and file manipulation shims: `listdir`, `isdir`, `copy`, `rename`, `exists`, `makedirs`, `glob`, `remove`, `rmtree`, and `getsize` [flax/io.py:109-206]().

```mermaid
title "IO Abstraction Routing Architecture"
graph TD
    A["File Operation Request (e.g., makedirs, GFile)" flax/io.py:97-165] --> B{"Check io_mode" flax/io.py:38}
    B -->| "BackendMode.DEFAULT" | C["Python Built-ins (os, shutil, open)" flax/io.py:100-161]
    B -->| "BackendMode.TF" | D["tensorflow.io.gfile" flax/io.py:42]
    C --> E["Local File System / POSIX" flax/io.py:160]
    D --> F["Cloud Storage (gs://) / GFile" flax/io.py:104]
```
Sources: [flax/io.py:15-206](), [tests/io_test.py:30-105]()

---

## 3. Logging Patterns in Training Examples

In Flax training loops (such as NLP sequence tagging or image classification models), metrics and logging follow a consistent pattern combining `flax.metrics.tensorboard.SummaryWriter` and `flax.io`:

1. **Initialization**: At the start of training, a `SummaryWriter` instance is instantiated pointing to the designated logging directory (often combined with `flax.io.makedirs`).
2. **Step-wise Scalar Logging**: Inside the training loop, metrics returned by the training step function (loss, gradient norm, learning rate) are logged periodically using `summary_writer.scalar()`.
3. **Evaluation and Artifact Logging**: Periodically during validation phases, aggregate metrics, validation images, or generated text samples are recorded with corresponding step integers.
4. **Context Cleanup**: The `SummaryWriter.close()` method is invoked at the end of training to ensure all buffered event records are flushed to disk.

Sources: [flax/metrics/tensorboard.py:82-123](), [flax/io.py:159-165]()

---

# Page: Core Utilities

# Core Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/api_reference/flax.core.frozen_dict.rst](docs/api_reference/flax.core.frozen_dict.rst)
- [flax/core/__init__.py](flax/core/__init__.py)
- [flax/core/frozen_dict.py](flax/core/frozen_dict.py)
- [flax/linen/stochastic.py](flax/linen/stochastic.py)
- [flax/serialization.py](flax/serialization.py)
- [flax/struct.py](flax/struct.py)
- [flax/traverse_util.py](flax/traverse_util.py)
- [tests/core/core_frozen_dict_test.py](tests/core/core_frozen_dict_test.py)
- [tests/serialization_test.py](tests/serialization_test.py)
- [tests/struct_test.py](tests/struct_test.py)
- [tests/traverse_util_test.py](tests/traverse_util_test.py)

</details>



## Purpose and Scope

Core Utilities provide the foundational infrastructure used across both the Linen and NNX APIs in Flax. These utilities encompass data structures, traversal tools, configuration management, error handling, and serialization mechanisms that ensure seamless integration with JAX transformations and Python semantics.

The utilities are organized into two primary categories:
1. **Data Structures and Serialization** (`flax.core.frozen_dict`, `flax.struct`, `flax.traverse_util`, and `flax.serialization`) — Immutable collections, JAX-compatible dataclasses, dictionary flattening/traversal utilities, and msgpack-based serialization. For details, see [Data Structures and Serialization](#5.1).
2. **Configuration, Errors and Typing** (`flax.configurations`, `flax.errors`, `flax.typing`) — Feature flags, structured error reporting, typing definitions, and traceback filtering utilities. For details, see [Configuration, Errors and Typing](#5.2).

**Sources:** [flax/core/__init__.py:1-55](), [flax/struct.py:1-240](), [flax/core/frozen_dict.py:1-360](), [flax/serialization.py:1-465](), [flax/traverse_util.py:1-225]()

## System Architecture

```mermaid
graph TB
    subgraph JAX["JAX Foundation"]
    TreeUtil["jax.tree_util<br/>tree_flatten/unflatten"]
    Transforms["JAX Transformations<br/>jit, vmap, grad"]
    end

    subgraph Core["Core Utilities (Section 5)"]
    subgraph DS["Data Structures & Serialization"]
    FrozenDict["FrozenDict<br/>flax.core.frozen_dict"]
    StructDC["struct.dataclass<br/>flax.struct"]
    Traversal["traverse_util<br/>flatten_dict/cursor"]
    Serialization["Serialization System<br/>msgpack_serialize()"]
    end

    subgraph CET["Config, Errors & Typing"]
    Config["flax.configurations<br/>feature flags"]
    Errors["flax.errors<br/>structured errors"]
    Typing["flax.typing<br/>type aliases"]
    end
    end

    FrozenDict -->|"registers with"| TreeUtil
    StructDC -->|"registers with"| TreeUtil
    Traversal -->|"operates on"| FrozenDict
    Serialization -->|"encodes/decodes"| StructDC
    Config -->|"configures"| Core
    Errors -->|"raises"| Core
    TreeUtil -->|"enables"| Transforms
```

**Diagram: Core Utilities System Architecture** - Overview of foundational utilities bridging data structures, configuration, serialization, and JAX transformations.

**Sources:** [flax/struct.py:146-147](), [flax/core/frozen_dict.py:53-183](), [flax/serialization.py:29-138](), [flax/traverse_util.py:81-142]()

## Data Structures and Serialization

Flax provides specialized data structures designed to work natively with JAX's functional programming model and pytree registry. `FrozenDict` offers an immutable mapping used extensively in Linen for variable collections, while `struct.dataclass` and `PyTreeNode` enable user-defined classes and training states (such as `TrainState`) to participate in JAX transformations like `jax.jit` and `jax.grad`.

Additionally, `traverse_util` provides utilities for flattening, unflattening, and mapping over nested dictionaries [flax/traverse_util.py:81-208](), and the `serialization` module implements a registry-based state dictionary conversion layer backed by msgpack for robust model checkpointing [flax/serialization.py:29-138]().

For deep technical details, implementations, and code examples, see [Data Structures and Serialization](#5.1).

**Sources:** [flax/core/frozen_dict.py:54-183](), [flax/struct.py:49-188](), [flax/traverse_util.py:81-208](), [flax/serialization.py:29-138]()

## Configuration, Errors and Typing

To maintain consistency and robust developer experience, Flax includes auxiliary systems for configuration flags, typing definitions, and error handling. The `flax.configurations` subsystem manages global feature flags and configuration toggles. The `flax.errors` module defines descriptive, structured exceptions with path tracking for deserialization and model execution. Finally, `flax.typing` supplies unified type aliases (such as `Array`, `PRNGKey`, and `PathParts`) used across both Linen and NNX codebases, alongside traceback filtering helpers.

For deep technical details, implementations, and code examples, see [Configuration, Errors and Typing](#5.2).

**Sources:** [flax/core/__init__.py:53-55](), [flax/serialization.py:32-54]()

---

# Page: Data Structures and Serialization

# Data Structures and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/api_reference/flax.core.frozen_dict.rst](docs/api_reference/flax.core.frozen_dict.rst)
- [docs/api_reference/flax.cursor.rst](docs/api_reference/flax.cursor.rst)
- [docs/api_reference/index.rst](docs/api_reference/index.rst)
- [flax/core/__init__.py](flax/core/__init__.py)
- [flax/core/frozen_dict.py](flax/core/frozen_dict.py)
- [flax/cursor.py](flax/cursor.py)
- [flax/linen/stochastic.py](flax/linen/stochastic.py)
- [flax/serialization.py](flax/serialization.py)
- [flax/struct.py](flax/struct.py)
- [flax/traverse_util.py](flax/traverse_util.py)
- [tests/core/core_frozen_dict_test.py](tests/core/core_frozen_dict_test.py)
- [tests/cursor_test.py](tests/cursor_test.py)
- [tests/serialization_test.py](tests/serialization_test.py)
- [tests/struct_test.py](tests/struct_test.py)
- [tests/traverse_util_test.py](tests/traverse_util_test.py)

</details>



This page documents Flax's core data structures and serialization system, which provides JAX-compatible immutable data structures, efficient tree traversal tools, interactive cursor modifications, and serialization capabilities. These utilities enable safe functional programming patterns with JAX transformations while supporting model checkpointing and state persistence.

The core components include `FrozenDict` for immutable dictionaries, `struct.dataclass` and `struct.PyTreeNode` for creating JAX-compatible classes, `traverse_util` for structural manipulation, `cursor` for ergonomic deep-updates, and a comprehensive serialization system that converts Python objects to/from bytes using msgpack encoding.

For training utilities that use these data structures (like `TrainState`), see [Training Infrastructure](#4).

## Data Structure Architecture

The Flax data structures are designed to integrate seamlessly with JAX's pytree system while providing immutability guarantees, traversal helpers, and serialization capabilities.

```mermaid
graph TB
    subgraph "JAX Integration"
        PyTree["jax.tree_util<br/>PyTree System"]
        TreeMap["jax.tree_util.tree_map"]
        TreeFlatten["jax.tree_util.tree_flatten"]
    end
    
    subgraph "Flax Data Structures"
        FrozenDict["FrozenDict<br/>Immutable Dictionary"]
        DataClass["@struct.dataclass<br/>Decorator"]
        PyTreeNode["struct.PyTreeNode<br/>Base Class"]
        Field["struct.field()<br/>Field Specification"]
    end
    
    subgraph "Traversal & Cursor"
        TraverseUtil["traverse_util<br/>flatten_dict / unflatten_dict"]
        CursorAPI["flax.cursor<br/>Ergonomic Deep Updates"]
    end
    
    subgraph "Serialization System"
        StateDict["to_state_dict()<br/>from_state_dict()"]
        ByteSerialization["to_bytes()<br/>from_bytes()"]
        Registry["_STATE_DICT_REGISTRY<br/>Type Registration"]
    end
    
    PyTree --> FrozenDict
    PyTree --> DataClass
    PyTree --> PyTreeNode
    
    DataClass --> Field
    PyTreeNode --> Field
    
    FrozenDict --> StateDict
    DataClass --> StateDict
    PyTreeNode --> StateDict
    
    StateDict --> ByteSerialization
    StateDict --> Registry
    
    TreeMap --> FrozenDict
    TreeFlatten --> FrozenDict
    
    FrozenDict --> TraverseUtil
    DataClass --> CursorAPI
```

*Sources: [flax/struct.py:15-240](), [flax/core/frozen_dict.py:15-360](), [flax/serialization.py:15-465](), [flax/traverse_util.py:15-208]()*, [docs/api_reference/flax.cursor.rst:5-58]()

## FrozenDict - Immutable Dictionaries

`FrozenDict` provides an immutable variant of Python dictionaries that integrates with JAX's pytree system and supports nested operations.

### Core FrozenDict Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Creation | `FrozenDict(dict)` | Create from regular dict |
| Access | `frozen_dict[key]` | Get value, returns `FrozenDict` for nested dicts |
| Copy | `frozen_dict.copy(updates)` | Create new instance with updates |
| Remove | `frozen_dict.pop(key)` | Remove key, returns `(new_dict, value)` tuple |
| Convert | `frozen_dict.unfreeze()` | Convert back to regular dict |

```mermaid
graph LR
    RegularDict["dict<br/>{'a': 1, 'b': {'c': 2}}"]
    FreezeFunc["freeze()"]
    FrozenDictObj["FrozenDict<br/>Immutable"]
    UnfreezeFunc["unfreeze()"]
    NewDict["dict<br/>Deep Copy"]
    
    RegularDict --> FreezeFunc
    FreezeFunc --> FrozenDictObj
    FrozenDictObj --> UnfreezeFunc
    UnfreezeFunc --> NewDict
    
    subgraph "FrozenDict Methods"
        Copy["copy(updates)"]
        Pop["pop(key)"]
        PrettyRepr["pretty_repr()"]
    end
    
    FrozenDictObj --> Copy
    FrozenDictObj --> Pop
    FrozenDictObj --> PrettyRepr
```

*Sources: [flax/core/frozen_dict.py:54-235](), [flax/core/frozen_dict.py:198-267]()*

### JAX PyTree Integration

`FrozenDict` automatically registers itself as a JAX pytree via `@jax.tree_util.register_pytree_with_keys_class`, enabling use with JAX transformations:

```python
# Example from tests
frozen = freeze({'a': 1, 'b': {'c': 2}})
result = jax.tree_util.tree_map(lambda x: x + x, frozen)
# Result: FrozenDict({'a': 2, 'b': {'c': 4}})
```

The tree flattening preserves key ordering for deterministic behavior across device compilations [flax/core/frozen_dict.py:167-182]().

*Sources: [flax/core/frozen_dict.py:53-183](), [tests/core/core_frozen_dict_test.py:29-33]()*

## Struct Dataclasses and PyTreeNode

The `@struct.dataclass` decorator creates JAX-compatible dataclasses with automatic pytree registration and serialization support.

### Dataclass Features

```mermaid
graph TB
    subgraph "struct.dataclass Features"
        Immutable["Immutable by Default<br/>frozen=True"]
        PyTreeReg["Automatic PyTree<br/>Registration"]
        Serialization["Automatic Serialization<br/>Registration"]
        FieldControl["Field Control<br/>pytree_node=True/False"]
    end
    
    subgraph "Field Types"
        DataField["Data Fields<br/>pytree_node=True"]
        MetaField["Metadata Fields<br/>pytree_node=False"]
    end
    
    subgraph "Methods Generated"
        Replace["replace(**updates)"]
        ToStateDict["to_state_dict()"]
        FromStateDict["from_state_dict()"]
    end
    
    PyTreeReg --> DataField
    PyTreeReg --> MetaField
    FieldControl --> DataField
    FieldControl --> MetaField
    
    Serialization --> ToStateDict
    Serialization --> FromStateDict
    Immutable --> Replace
```

*Sources: [flax/struct.py:32-187](), [flax/struct.py:140-182]()*

### PyTreeNode Base Class

`PyTreeNode` provides an alternative base class approach to the decorator, avoiding static analysis and type checking issues:

```python
class Model(struct.PyTreeNode):
    params: Any
    apply_fn: Callable = struct.field(pytree_node=False)
    
    def __apply__(self, *args):
        return self.apply_fn(*args)
```

*Sources: [flax/struct.py:190-240](), [tests/struct_test.py:30-35]()*

## Traversal and Cursor Utilities

Flax provides tools for navigating, flattening, and updating deeply nested immutable structures without manual nesting boilerplate.

### Traverse Utilities (`traverse_util`)

`traverse_util` provides dictionary flattening (`flatten_dict`), unflattening (`unflatten_dict`), and path-aware mapping (`path_aware_map`) over nested structures like parameter dictionaries [flax/traverse_util.py:104-208]().

```python
from flax import traverse_util

xs = {'foo': 1, 'bar': {'a': 2, 'b': {}}}
flat_xs = traverse_util.flatten_dict(xs)
# {('foo',): 1, ('bar', 'a'): 2}

nested_xs = traverse_util.unflatten_dict(flat_xs)
```

*Sources: [flax/traverse_util.py:81-208](), [tests/traverse_util_test.py:151-195]()*

### Cursor API (`flax.cursor`)

The Cursor API provides an ergonomic solution for performing partial updates on deeply nested immutable datastructures (such as complex pytrees and dataclasses) without writing repetitive `.replace()` calls [docs/api_reference/flax.cursor.rst:5-8]().

```python
from flax.cursor import cursor

# Given a deeply nested immutable structure
a3 = cursor(a).x.x.x.x.x.x.x.set(1)
```

The `Cursor` object records navigation steps and applies accumulated changes when `.set()` or `.build()` is called [docs/api_reference/flax.cursor.rst:48-58]().

*Sources: [docs/api_reference/flax.cursor.rst:5-58]()

## Serialization System

The serialization system provides two levels of abstraction: state dictionaries for structural conversion of complex python objects into numpy-compatible trees, and byte serialization for disk persistence.

### Serialization Flow

```mermaid
graph TD
    PythonObject["Python Object<br/>(FrozenDict, dataclass, etc.)"]
    ToStateDict["to_state_dict()"]
    StateDict["State Dictionary<br/>Nested dict with arrays"]
    ToBytes["msgpack_serialize()"]
    Bytes["Serialized Bytes<br/>msgpack format"]
    
    FromBytes["msgpack_restore()"]
    FromStateDict["from_state_dict()"]
    
    PythonObject --> ToStateDict
    ToStateDict --> StateDict
    StateDict --> ToBytes
    ToBytes --> Bytes
    
    Bytes --> FromBytes
    FromBytes --> StateDict
    StateDict --> FromStateDict
    FromStateDict --> PythonObject
    
    subgraph "Registry System"
        Register["register_serialization_state()"]
        Registry["_STATE_DICT_REGISTRY"]
    end
    
    Register --> Registry
    Registry --> ToStateDict
    Registry --> FromStateDict
```

*Sources: [flax/serialization.py:96-111](), [flax/serialization.py:454-465]()*

### Type Registration System

Types register serialization handlers to participate in the serialization framework:

| Function | Purpose | Arguments |
|----------|---------|-----------|
| `register_serialization_state()` | Register type for serialization | `(type, to_fn, from_fn)` |
| `to_state_dict()` | Convert object to state dict | `(target)` |
| `from_state_dict()` | Restore object from state dict | `(target, state_dict)` |

Built-in registrations include:
- `dict`, `list`, `tuple` - Basic Python collections [flax/serialization.py:210-218]()
- `FrozenDict` - Flax frozen dictionaries [flax/core/frozen_dict.py:24-25]()
- `jax.tree_util.Partial` - JAX partial functions [tests/serialization_test.py:164-168]()
- Named tuples - Via duck typing detection [flax/serialization.py:56-65]()

*Sources: [flax/serialization.py:119-138](), [flax/serialization.py:210-234]()*

### Msgpack Binary Format

Binary serialization uses `msgpack` with custom extensions for JAX/NumPy arrays, complex numbers, and chunking for arrays larger than 2GB (`MAX_CHUNK_SIZE`) [flax/serialization.py:249-465]().

*Sources: [flax/serialization.py:249-465]()

## Practical Usage Patterns

### Creating JAX-Compatible Classes

```python
@struct.dataclass
class TrainState:
    params: Any
    opt_state: Any
    step: int = struct.field(pytree_node=False)
    
    def apply_gradients(self, grads):
        return self.replace(
            params=optax.apply_updates(self.params, grads),
            step=self.step + 1
        )
```

*Sources: [flax/struct.py:32-187]()

### Working with FrozenDict

```python
variables = freeze({'params': {...}, 'batch_stats': {...}})
new_variables, params = variables.pop('params')
updated_variables = variables.copy({'cache': {...}})
```

*Sources: [flax/core/frozen_dict.py:123-157]()

### Custom Serialization

```python
@struct.dataclass
class CustomState:
    value: int
    
def to_state_dict(obj):
    return {'custom_value': obj.value}
    
def from_state_dict(obj, state):
    return obj.replace(value=state['custom_value'])

serialization.register_serialization_state(
    CustomState, to_state_dict, from_state_dict
)
```

*Sources: [tests/serialization_test.py:40-63]()

### Error Handling and Validation

The serialization system tracks context paths during recursive descent, generating informative error messages upon mismatch:

```python
# Example error: 
# "Missing field 'x' in state dict while restoring an instance of Point, at path ./params/dense"
```

*Sources: [flax/serialization.py:32-53](), [flax/serialization.py:161-177]()

---

# Page: Configuration, Errors and Typing

# Configuration, Errors and Typing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_nnx/api_reference/flax.config.rst](docs_nnx/api_reference/flax.config.rst)
- [docs_nnx/api_reference/flax.traverse_util.rst](docs_nnx/api_reference/flax.traverse_util.rst)
- [flax/core/axes_scan.py](flax/core/axes_scan.py)
- [flax/core/lift.py](flax/core/lift.py)
- [flax/core/scope.py](flax/core/scope.py)
- [flax/errors.py](flax/errors.py)
- [flax/linen/dtypes.py](flax/linen/dtypes.py)
- [flax/linen/module.py](flax/linen/module.py)
- [flax/linen/transforms.py](flax/linen/transforms.py)
- [flax/nnx/nn/linear.py](flax/nnx/nn/linear.py)
- [flax/typing.py](flax/typing.py)
- [tests/configurations_test.py](tests/configurations_test.py)
- [tests/core/core_lift_test.py](tests/core/core_lift_test.py)
- [tests/core/core_scope_test.py](tests/core/core_scope_test.py)
- [tests/linen/linen_dtypes_test.py](tests/linen/linen_dtypes_test.py)
- [tests/linen/linen_module_test.py](tests/linen/linen_module_test.py)
- [tests/linen/linen_transforms_test.py](tests/linen/linen_transforms_test.py)
- [tests/nnx/nn/conv_test.py](tests/nnx/nn/conv_test.py)
- [tests/nnx/nn/linear_test.py](tests/nnx/nn/linear_test.py)

</details>



This page documents the foundational core utilities in Flax responsible for global configuration management (`flax.config`), structured error handling (`flax.errors`), static typing and type definitions (`flax.typing`), and traceback filtering (`traceback_util`). These subsystems provide a consistent runtime environment, clear debugging feedback, and rigorous type safety across both the Linen and NNX APIs.

---

## 1. Configuration and Feature Flags (`flax.config`)

Flax provides a centralized configuration system built around flags and feature toggles. The configuration module controls global behaviors such as profiling wrappers, random number generator (RNG) verification strictness, and experimental features.

### Implementation and Flag Management
Configuration options are managed via global configuration accessors and context managers. For instance, the `config` module allows updating flags dynamically or via environment variables [tests/linen/linen_module_test.py:60-66]().

Key configuration flags include:
* `flax_profile`: Controls automatic `jax.named_scope` wrapping for profiling Linen and NNX operations in tools like TensorBoard [flax/linen/module.py:227-230]().
* `flax_fix_rng_separator`: Controls whether collection hashing separates string entries with null bytes to prevent hash collisions [flax/core/scope.py:143-145]().

```mermaid
graph TD
    A["User Code / Env Var"] --> B["flax.config (config.update)"]
    B --> C["Config State"]
    C --> D["flax.linen.module (flax_profile)"]
    C --> E["flax.core.scope (flax_fix_rng_separator)"]

    subclass-mapping style bridge
    classDef codeClass fill:none,stroke:none;
    style B classCode
    style D classCode
    style E classCode
```
*Title: "Configuration System Data Flow"*
Sources: `flax/linen/module.py`, `flax/core/scope.py`, `tests/linen/linen_module_test.py`

---

## 2. Error Handling System (`flax.errors`)

Flax implements a structured error hierarchy rooted in `FlaxError` [flax/errors.py:52-61](). Rather than raising generic Python exceptions, Flax defines domain-specific error classes that automatically append documentation and API reference URLs to exception messages.

### Key Error Classes and Design Patterns
* **`FlaxError`**: Base exception class. Automatically injects the corresponding Sphinx documentation URL and error anchor based on the exception class name and module [flax/errors.py:52-61]().
* **`InvalidRngError`**: Raised when required PRNG keys are missing or improperly structured during `Module.init()` or `Module.apply()` [flax/errors.py:113-172]().
* **`ApplyScopeInvalidVariablesStructureError`**: Thrown when the variable dictionary passed to `apply()` has an incorrect nesting structure (e.g., an extra `'params'` layer) [flax/errors.py:189-199](), [tests/core/core_scope_test.py:145-149]().
* **`LazyInitError`**: Triggered when `lazy_init()` encounters data-dependent shapes that cannot be evaluated statically [flax/errors.py:81-105]().

```mermaid
graph TD
    A["User Exception Condition"] --> B["flax.errors.FlaxError"]
    B --> C["flax.errors.InvalidRngError"]
    B --> D["flax.errors.ApplyScopeInvalidVariablesStructureError"]
    B --> E["flax.errors.LazyInitError"]
    C --> F["Sphinx URL Injection"]
    D --> F
    E --> F

    classDef codeClass fill:none,stroke:none;
    style B classCode
    style C classCode
    style D classCode
    style E classCode
```
*Title: "Error Hierarchy and Documentation Mapping"*
Sources: `flax/errors.py`, `tests/core/core_scope_test.py`

---

## 3. Type Definitions and Annotations (`flax.typing`)

Flax provides a comprehensive set of typing constructs and type aliases in `flax.typing` to support static type checkers (such as Pyright and mypy) across JAX arrays, variables, and initializers.

### Common Type Aliases
* **`PRNGKey` / `PRNGSequences`**: Represent JAX pseudorandom number generator keys and nested dictionaries of keys [flax/linen/module.py:62-67]().
* **`VariableDict` / `FrozenVariableDict`**: Dictionaries containing model parameters, batch statistics, and intermediate collections, structured as mutable or frozen dictionaries (`FrozenDict`) [flax/core/scope.py:43-53]().
* **`Shape`, `Dtype`, `Initializer`**: Standard aliases wrapping JAX shapes, data types, and weight initialization callables [flax/nnx/nn/linear.py:30-41]().

Sources: `flax/typing.py`, `flax/linen/module.py`, `flax/core/scope.py`, `flax/nnx/nn/linear.py`

---

## 4. Traceback Filtering Utilities (`flax.traceback_util`)

Deep learning frameworks built on top of JAX often produce excessively long tracebacks containing internal execution frames from traversal, transformation lifting, and scope management. Flax uses `flax.traceback_util` to clean up and filter out these internal frames.

### Mechanism
Modules and internal files register themselves with traceback exclusion hooks during import time [flax/linen/module.py:69](), [flax/core/scope.py:58]():

```python
traceback_util.register_exclusion(__file__)
```

When an exception occurs during model execution, the traceback filtering utility strips out frames originating from registered framework internals, presenting users with a clean stack trace pointing directly to their model definitions and training loops.

```mermaid
graph TD
    A["Raw Python Exception"] --> B["flax.traceback_util"]
    B --> C["Check registered exclusions (__file__)"]
    C --> D["Filter out framework frames: flax/core/scope.py"]
    C --> E["Filter out framework frames: flax/linen/module.py"]
    D --> F["Clean User-Facing Traceback"]
    E --> F

    classDef codeClass fill:none,stroke:none;
    style B classCode
    style D classCode
    style E classCode
```
*Title: "Traceback Filtering Pipeline"*
Sources: `flax/linen/module.py`, `flax/core/scope.py`, `flax/transforms.py`

---

# Page: Example Training Loops

# Example Training Loops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/imagenet/requirements.txt](examples/imagenet/requirements.txt)
- [examples/imagenet/train.py](examples/imagenet/train.py)
- [examples/lm1b/requirements.txt](examples/lm1b/requirements.txt)
- [examples/lm1b/train.py](examples/lm1b/train.py)
- [examples/mnist/requirements.txt](examples/mnist/requirements.txt)
- [examples/nlp_seq/README.md](examples/nlp_seq/README.md)
- [examples/nlp_seq/models.py](examples/nlp_seq/models.py)
- [examples/nlp_seq/requirements.txt](examples/nlp_seq/requirements.txt)
- [examples/nlp_seq/train.py](examples/nlp_seq/train.py)
- [examples/ogbg_molpcba/requirements.txt](examples/ogbg_molpcba/requirements.txt)
- [examples/ppo/requirements.txt](examples/ppo/requirements.txt)
- [examples/seq2seq/requirements.txt](examples/seq2seq/requirements.txt)
- [examples/sst2/requirements.txt](examples/sst2/requirements.txt)
- [examples/wmt/requirements.txt](examples/wmt/requirements.txt)
- [examples/wmt/train.py](examples/wmt/train.py)

</details>



## Purpose and Scope

This section documents the complete end-to-end training examples provided in the Flax repository. These examples demonstrate best practices for training neural networks with Flax, covering different model architectures (LSTMs, CNNs, Transformers, LLMs) and training paradigms (single-device, multi-device with `pmap`, SPMD sharding). Each example illustrates data loading, model initialization, training loops, evaluation, checkpointing, and metric logging.

For information about the `TrainState` abstraction used across examples, see [TrainState and Optimization](#4.1). For checkpointing details, see [Checkpointing with Orbax](#4.2). For distributed training utilities, see [Distributed Training Utilities](#4.3).

Sources: [examples/imagenet/train.py:1-428](), [examples/wmt/train.py:1-701](), [examples/lm1b/train.py:1-608]()

## Overview of Training Examples

The Flax repository provides a wide range of training examples, each demonstrating specific architectural patterns and training strategies across both Linen and NNX APIs:

| Example | API / Paradigm | Task | Key Features | Primary Source |
|---------|---------------|------|--------------|----------------|
| **seq2seq** | Linen / Single Device | Addition (toy task) | Teacher forcing, RNG management, simple loop | `examples/seq2seq/train.py` |
| **imagenet** | Linen / Multi-Device | Image Classification (ResNet-50) | Multi-device `pmap`, mixed precision, batch stats | [examples/imagenet/train.py:15-18]() |
| **wmt** | Linen / Multi-Device | Machine Translation (Transformer) | Beam search decoding, packed sequences, learning rate schedules | [examples/imagenet/train.py:15-18](), [examples/wmt/train.py:15-18]() |
| **lm1b** | Linen / SPMD | Language Modeling | Autoregressive generation, device mesh, temperature sampling | [examples/lm1b/train.py:15-18]() |
| **gemma** | NNX / Multi-Device | LLM Training & Inference | NNX modules, sampling, tokenization, config variants | `examples/nnx/gemma/` |
| **other** | Linen/NNX Mix | VAE, PPO, Graph Nets, NLP | Variational autoencoders, reinforcement learning, graph convolutions | `examples/` |

Sources: [examples/imagenet/train.py:15-18](), [examples/wmt/train.py:15-18](), [examples/lm1b/train.py:15-18]()

## Training Example Architecture

```mermaid
graph TB
    subgraph "Training Examples"
        Seq2Seq["\"seq2seq/train.py\""]
        ImageNet["\"imagenet/train.py\""]
        WMT["\"wmt/train.py\""]
        LM1B["\"lm1b/train.py\""]
        Gemma["\"nnx/gemma/\""]
    end
    
    subgraph "Infrastructure"
        TS["\"TrainState / Optimizer\""]
        TrainStep["\"train_step()\""]
        EvalStep["\"eval_step()\""]
        Checkpoint["\"Orbax Checkpointing\""]
    end
    
    subgraph "Core Modules"
        Models["\"models.py\""]
        InputPipe["\"input_pipeline.py\""]
    end
    
    Seq2Seq --> TS
    ImageNet --> TS
    WMT --> TS
    LM1B --> TS
    Gemma --> TS
    
    TS --> TrainStep
    TS --> EvalStep
    
    Seq2Seq --> Models
    ImageNet --> Models
    WMT --> Models
    LM1B --> Models
    Gemma --> Models
    
    Seq2Seq --> InputPipe
    ImageNet --> InputPipe
    WMT --> InputPipe
    LM1B --> InputPipe
```

**Diagram: Training Example Architecture**

This diagram depicts how diverse training examples share common infrastructure components such as `TrainState`, optimization loops, and input pipelines while implementing specialized model architectures.

Sources: [examples/imagenet/train.py:28-44](), [examples/wmt/train.py:30-47](), [examples/lm1b/train.py:29-44]()

---

## 6.1 Training Loop Patterns

Flax examples follow a consistent structure centered around `ml_collections` configurations, modular directory layouts (`main.py`, `models.py`, `input_pipeline.py`), and standard training step execution. Training loops manage iteration over prefetched iterators, periodic evaluation, checkpoint saving via Orbax, and metric logging via `clu.metric_writers`.

For details, see [Training Loop Patterns](#6.1).

Sources: [examples/imagenet/train.py:21-45](), [examples/wmt/train.py:27-48]()

---

## 6.2 Sequence-to-Sequence (LSTM Addition)

The sequence-to-sequence addition example demonstrates basic sequence processing using an encoder-decoder architecture built with LSTM cells. It covers character-level tokenization (`CharacterTable`), teacher forcing during training, and proper PRNG key management for stochastic operations.

For details, see [Sequence-to-Sequence (LSTM Addition)](#6.2).

Sources: [examples/seq2seq/train.py:1-161]()

---

## 6.3 Image Classification (ResNet on ImageNet)

The ImageNet example implements a ResNet-50 image classification pipeline using Flax Linen. It showcases multi-device scaling with `jax.pmap`, dynamic loss scaling for mixed-precision training on GPUs, batch normalization state management (`batch_stats`), and dataset preprocessing with TensorFlow Datasets.

For details, see [Image Classification (ResNet on ImageNet)](#6.3).

Sources: [examples/imagenet/train.py:15-218]()

---

## 6.4 Transformer Models (Translation and Language Modeling)

The WMT translation and LM1B language modeling examples cover Transformer architectures configured for sequence tasks. They demonstrate packed datasets, custom learning rate schedules (warmup + inverse square root), beam search decoding, and SPMD device mesh sharding using `NamedSharding`.

For details, see [Transformer Models (Translation and Language Modeling)](#6.4).

Sources: [examples/wmt/train.py:15-264](), [examples/lm1b/train.py:15-218]()

---

## 6.5 Gemma Implementation

The Gemma example illustrates how to implement large language models using the modern Flax NNX API. It features NNX module structures, custom samplers, tokenizers, state manipulation via variable filters, and distributed training setup scripts.

For details, see [Gemma Implementation](#6.5).

Sources: [examples/nlp_seq/models.py:26-45]()

---

## 6.6 Other Examples (VAE, PPO, SST2, OGBG, NLP-Seq, NNX Toys)

The repository includes several specialized examples covering variational autoencoders (VAE), Proximal Policy Optimization (PPO) reinforcement learning, SST2 text classification, OGBG graph neural networks, Universal Dependencies sequence tagging (`nlp_seq`), and standalone NNX toy examples.

For details, see [Other Examples (VAE, PPO, SST2, OGBG, NLP-Seq, NNX Toys)](#6.6).

Sources: [examples/nlp_seq/train.py:15-41](), [examples/nlp_seq/models.py:26-45]()

---

# Page: Training Loop Patterns

# Training Loop Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cloud/README.md](examples/cloud/README.md)
- [examples/cloud/launch_gce.py](examples/cloud/launch_gce.py)
- [examples/cloud/startup_script.sh](examples/cloud/startup_script.sh)
- [examples/imagenet/README.md](examples/imagenet/README.md)
- [examples/imagenet/configs/default.py](examples/imagenet/configs/default.py)
- [examples/imagenet/configs/tpu.py](examples/imagenet/configs/tpu.py)
- [examples/imagenet/configs/v100_x8.py](examples/imagenet/configs/v100_x8.py)
- [examples/imagenet/configs/v100_x8_mixed_precision.py](examples/imagenet/configs/v100_x8_mixed_precision.py)
- [examples/imagenet/imagenet_benchmark.py](examples/imagenet/imagenet_benchmark.py)
- [examples/imagenet/main.py](examples/imagenet/main.py)
- [examples/lm1b/main.py](examples/lm1b/main.py)
- [examples/mnist/README.md](examples/mnist/README.md)
- [examples/mnist/configs/default.py](examples/mnist/configs/default.py)
- [examples/mnist/main.py](examples/mnist/main.py)
- [examples/mnist/mnist.ipynb](examples/mnist/mnist.ipynb)
- [examples/mnist/mnist_benchmark.py](examples/mnist/mnist_benchmark.py)
- [examples/mnist/train.py](examples/mnist/train.py)
- [examples/mnist/train_test.py](examples/mnist/train_test.py)
- [examples/ogbg_molpcba/main.py](examples/ogbg_molpcba/main.py)
- [examples/sst2/main.py](examples/sst2/main.py)
- [examples/wmt/configs/default.py](examples/wmt/configs/default.py)
- [examples/wmt/main.py](examples/wmt/main.py)

</details>



This section explains the common architectural patterns used across Flax training examples. Flax examples follow a modular structure that separates hyperparameter configuration (`configs/default.py`), execution entrypoints (`main.py`), and core training logic libraries (`train.py`), enabling robust testing, interactive exploration in Jupyter notebooks, and seamless cloud scaling.

---

## Architecture of Flax Examples

Flax examples enforce a clear separation of concerns across files. Command-line invocation begins in `main.py`, which loads hyperparameters via `ml_collections` and invokes the training library function located in `train.py`.

```mermaid
graph TB
    subgraph NaturalLanguage["User Interface & Configuration"]
        CLI["CLI Command / Notebook"]
        ConfigFile["Hyperparameter Spec configs/default.py"]
    end
    
    subgraph CodeEntity["Code Architecture Space"]
        Main["Entrypoint main.py"]
        TrainLib["Training Library train.py"]
        ModelClass["nnx.Module CNN"]
        TrainStep["Function train_step()"]
        EvalStep["Function eval_step()"]
        Loop["Imperative Loop train_and_evaluate()"]
    end
    
    CLI --> Main
    ConfigFile --> Main
    Main --> TrainLib
    TrainLib --> ModelClass
    TrainLib --> TrainStep
    TrainLib --> EvalStep
    TrainLib --> Loop
```

**Architecture Components**

| Component | Role in Codebase | Source Reference |
| :--- | :--- | :--- |
| **Config File** | Defines hyperparameter ConfigDict | `[examples/imagenet/configs/default.py:19-50]()`, `[examples/mnist/train.py:88-119]()` |
| **Entrypoint** | Parses flags, sets platform status, avoids TF GPU conflicts | `[examples/mnist/main.py:21-69]()`, `[examples/lm1b/main.py:21-69]()`, `[examples/wmt/main.py:21-70]()` |
| **Library** | Contains model definition, loss function, and training loop | `[examples/mnist/train.py:39-195]()` |

Sources: `[examples/mnist/main.py:21-69]()`, `[examples/mnist/train.py:39-195]()`, `[examples/imagenet/configs/default.py:19-50]()`

---

## Hyperparameter Configuration and Entrypoints

Flax examples use `ml_collections` to manage configurations and `absl.app` with `absl.flags` for command-line parsing.

The entrypoint script `main.py` performs environment setup before invoking training:
1. Hides GPU devices from TensorFlow to prevent memory reservation conflicts with JAX (`[examples/mnist/main.py:47-50]()`).
2. Logs JAX process and local device information (`[examples/mnist/main.py:51-52]()`).
3. Creates platform work unit artifacts for tracking experiment directories (`[examples/mnist/main.py:56-62]()`).
4. Invokes the core training routine `train.train_and_evaluate(FLAGS.config, FLAGS.workdir)` (`[examples/mnist/main.py:64]()`).

Sources: `[examples/mnist/main.py:21-69](), [examples/lm1b/main.py:21-69](), [examples/wmt/main.py:21-70]()`

---

## Data Pipeline Pattern

Data loading and preprocessing are encapsulated in dedicated pipeline functions (e.g., `get_datasets` in `[examples/mnist/train.py:88-119]()`). 

The standard data pipeline steps include:
1. **Loading**: Fetching datasets via `tfds.load()` or `tfds.builder()` (`[examples/mnist/train.py:93-94]()`).
2. **Preprocessing & Normalization**: Casting and scaling inputs (`[examples/mnist/train.py:96-107]()`).
3. **Shuffling & Batching**: Buffering with `.shuffle()` and batching via `.batch(drop_remainder=True)` (`[examples/mnist/train.py:109-117]()`).
4. **Prefetching**: Overlapping data transfer with execution using `.prefetch(1)` (`[examples/mnist/train.py:114-117]()`).

Sources: `[examples/mnist/train.py:88-119]()`

---

## Training and Evaluation Step Functions

Training loops rely on pure loss functions paired with stateful step updates (using the NNX API pattern or `TrainState`).

```mermaid
graph TB
    subgraph StepExecution["Step Execution Flow"]
        Batch["Batch Dictionary"] --> LossFn["loss_fn()"]
        Model["nnx.Module CNN"] --> LossFn
        LossFn --> GradFn["nnx.value_and_grad()"]
        GradFn --> Grads["Compute Gradients"]
        Grads --> OptUpdate["optimizer.update()"]
        LossFn --> MetricsUpdate["metrics.update()"]
        OptUpdate --> UpdatedState["Updated Model Parameters"]
    end
```

**Step Function Implementations**

- **Loss Calculation**: `loss_fn` evaluates model logits and computes cross-entropy loss against batch labels (`[examples/mnist/train.py:63-68]()`).
- **Training Step**: `train_step` computes gradients via `nnx.value_and_grad()`, updates metrics in-place, and applies optimizer parameter updates (`[examples/mnist/train.py:71-78]()`).
- **Evaluation Step**: `eval_step` evaluates validation batches without gradient computation (`[examples/mnist/train.py:82-86]()`).

Sources: `[examples/mnist/train.py:63-87]()`

---

## Metric Logging and Checkpointing

Flax training loops integrate metric writers and TensorBoard logging to monitor training progress across epochs.

```mermaid
graph LR
    subgraph Monitoring["Logging & Export"]
        TrainEpoch["Training Epoch Loop"] --> TrainStep["train_step()"]
        TrainStep --> Metrics["nnx.MultiMetric"]
        Metrics --> SummaryWriter["tensorboard.SummaryWriter"]
        SummaryWriter --> Disk["Summary Files / Workdir"]
    end
```

Key logging practices demonstrated in examples:
- Initializing `tensorboard.SummaryWriter(workdir)` and recording hyperparameters (`[examples/mnist/train.py:137-138]()`).
- Resetting and computing multi-metrics (`nnx.MultiMetric`) after training and evaluation epochs (`[examples/mnist/train.py:143-170]()`).
- Writing scalar metrics like `train_loss`, `train_accuracy`, `test_loss`, and `test_accuracy` at each epoch (`[examples/mnist/train.py:185-188]()`).

Sources: `[examples/mnist/train.py:137-190]()`

---

## Cloud Launch Scripts and Distributed Training

For large-scale training jobs on Google Cloud Platform (GCP), Flax provides automated launch scripts (`examples/cloud/launch_gce.py` and `examples/cloud/startup_script.sh`).

**Cloud Infrastructure Flow**

```mermaid
graph TB
    subgraph CloudAutomation["Cloud Provisioning & Execution"]
        Launch["launch_gce.py"] --> CreateVM["gcloud compute instances create"]
        CreateVM --> Startup["startup_script.sh"]
        Startup --> Tmux["tmux session setup"]
        Tmux --> Train["Clone repo & run main.py"]
        Train --> Rsync["gcloud storage rsync workdir"]
        Rsync --> GCS["Google Cloud Storage Bucket"]
    end
```

- **VM Provisioning**: `launch_gce.py` configures GCP instances, allocates accelerators (GPUs/TPUs), mounts SSD boot disks, and injects startup metadata (`[examples/cloud/launch_gce.py:15-187]()`).
- **Startup Script Execution**: `startup_script.sh` establishes a `tmux` session with monitoring panes (`htop`, `nvidia-smi`), clones the Flax repository, sets up a `conda` environment, installs package requirements, and executes training with `--workdir` pointed to local directories (`[examples/cloud/startup_script.sh:1-77]()`).
- **Artifact Syncing**: A background `tmux` pane continuously synchronizes training logs and checkpoints to a Google Cloud Storage (`GCS`) bucket via `gcloud storage rsync` (`[examples/cloud/startup_script.sh:71-77](), [examples/cloud/README.md:1-120]()`).

Sources: `[examples/cloud/launch_gce.py:15-187]()`, `[examples/cloud/startup_script.sh:1-77](), [examples/cloud/README.md:1-120]()`

---

# Page: Sequence-to-Sequence (LSTM Addition)

# Sequence-to-Sequence (LSTM Addition)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/seq2seq/input_pipeline.py](examples/seq2seq/input_pipeline.py)
- [examples/seq2seq/models.py](examples/seq2seq/models.py)
- [examples/seq2seq/train.py](examples/seq2seq/train.py)
- [examples/seq2seq/train_test.py](examples/seq2seq/train_test.py)
- [examples/sst2/models_test.py](examples/sst2/models_test.py)
- [tests/linen/linen_recurrent_test.py](tests/linen/linen_recurrent_test.py)

</details>



## Purpose and Scope

This document describes the sequence-to-sequence addition example located in `examples/seq2seq/`. This example demonstrates how to build an encoder-decoder architecture using LSTM cells in Flax Linen to learn the task of adding two numbers presented as character sequences. The example showcases:

- Building recurrent neural networks with `nn.LSTMCell` and `nn.RNN`
- Implementing encoder-decoder architectures with teacher forcing
- Custom RNN cells (`DecoderLSTMCell`) that integrate sampling
- Character-level sequence generation with one-hot encoding
- Training loops with dynamic data generation

For general information about training loop patterns, see [Training Loop Patterns](#6.1). For other Flax examples, see [Image Classification (ResNet on ImageNet)](#6.3) and [Transformer Models (Translation and Language Modeling)](#6.4).

Sources: `examples/seq2seq/train.py:1-232()`

---

## Problem Overview: Addition as Sequence-to-Sequence

The task is to train a model that learns to add two integers by treating the problem as a character-level sequence-to-sequence translation. The model receives inputs like `"14+381"` and must produce outputs like `"=395"`.

### Input/Output Format

| Component | Format | Example |
|-----------|--------|---------|
| **Input Query** | `digit1+digit2<eos>` | `"14+381<eos>"` |
| **Target Answer** | `=result<eos>` | `"=395<eos>"` |
| **Character Set** | Digits, operators, padding | `'0123456789+= '` |

The model must learn:
1. To parse the input expression character-by-character
2. To perform addition
3. To generate the result character-by-character

Sources: `examples/seq2seq/input_pipeline.py:117-128()`

---

## CharacterTable: Encoding and Decoding

The `CharacterTable` class handles all conversions between string representations and one-hot encoded tensors suitable for neural network processing.

### CharacterTable Architecture

```mermaid
graph TB
    subgraph "CharacterTable API"
        CT["CharacterTable"]
        
        Vocab["vocab_size"]
        EOS["eos_id=1, pad_id=0"]
        
        EncodeStr["encode"]
        DecodeInt["decode"]
        
        EncodeOH["encode_onehot"]
        DecodeOH["decode_onehot"]
        
        GenBatch["get_batch"]
        GenEx["generate_examples"]
    end
    
    subgraph "Internal State"
        CharSet["_chars"]
        C2I["_char_indices"]
        I2C["_indices_char"]
        MaxLen["_max_len_query_digit"]
    end
    
    CT --> Vocab
    CT --> EOS
    CT --> EncodeStr
    CT --> DecodeInt
    CT --> EncodeOH
    CT --> DecodeOH
    CT --> GenBatch
    CT --> GenEx
    
    CT -.-> CharSet
    CT -.-> C2I
    CT -.-> I2C
    CT -.-> MaxLen
    
    GenEx --> EncodeOH
    EncodeStr --> EncodeOH
    DecodeInt --> DecodeOH
```
Sources: `examples/seq2seq/input_pipeline.py:27-137()`

### Key Methods

The `CharacterTable` class (`[examples/seq2seq/input_pipeline.py:27-156]()`) provides:

| Method | Purpose | Input → Output |
|--------|---------|----------------|
| `encode(inputs: str)` | String to integer IDs | `"14+3"` → `[3, 4, 12, 5, 1]` |
| `decode(inputs: Array)` | Integer IDs to string | `[3, 4, 12, 5]` → `"14+3"` |
| `one_hot(tokens: ndarray)` | IDs to one-hot vectors | `[3, 4]` → `[[0,0,0,1,...], [0,0,0,0,1,...]]` |
| `encode_onehot(batch_inputs, max_len)` | Strings to padded one-hot batch | `["14+3", "2+5"]` → `[batch, seq, vocab]` |
| `decode_onehot(batch_inputs)` | One-hot batch to strings | `[batch, seq, vocab]` → `["14+3", "2+5"]` |
| `generate_examples(n)` | Generate random addition problems | → `[("14+381", "=395"), ...]` |
| `get_batch(batch_size)` | Get training batch | → `{'query': [...], 'answer': [...]}` |

### Special Tokens

- **`pad_id = 0`**: Padding token for variable-length sequences (`[examples/seq2seq/input_pipeline.py:39-40]()`)
- **`eos_id = 1`**: End-of-sequence marker (`[examples/seq2seq/input_pipeline.py:43-44]()`)
- **Character indices**: Start at 2, mapping sorted characters to integers (`[examples/seq2seq/input_pipeline.py:32-33]`)

### Sequence Length Calculation

Two utility functions work with one-hot encoded sequences:

**`get_sequence_lengths(sequence_batch, eos_id)`** (`[examples/seq2seq/input_pipeline.py:146-156]()`)
- Finds the position of the EOS token in each sequence
- Returns actual lengths including EOS
- Used for computing masked losses

**`mask_sequences(sequence_batch, lengths)`** (`[examples/seq2seq/input_pipeline.py:139-143]()`)
- Zeros out positions beyond each sequence's length
- Prevents padding tokens from affecting loss computation

Sources: `examples/seq2seq/input_pipeline.py:27-157()`, `examples/seq2seq/train.py:34-36()`

---

## Model Architecture

The model implements a classic encoder-decoder architecture with LSTM cells. The core model is the `Seq2seq` class (`[examples/seq2seq/models.py:69-138]()`) which orchestrates an encoder and decoder.

### Seq2seq Module Structure

```mermaid
graph TB
    subgraph "Seq2seq Module"
        S2S["Seq2seq"]
        
        Params["Attributes: teacher_force, hidden_size, vocab_size, eos_id"]
        
        Call["__call__"]
        
        GetLen["get_seq_lengths"]
    end
    
    subgraph "Encoder"
        EncRNN["nn.RNN"]
        EncOut["encoder_state"]
    end
    
    subgraph "Decoder"
        DecCell["DecoderLSTMCell"]
        DecRNN["nn.RNN"]
        DecOut["logits, predictions"]
    end
    
    S2S --> Params
    S2S --> Call
    S2S --> GetLen
    
    Call --> EncRNN
    EncRNN --> EncOut
    
    EncOut --> DecRNN
    Call --> DecRNN
    DecRNN --> DecCell
    DecRNN --> DecOut
    
    DecOut --> Call
```
Sources: `examples/seq2seq/models.py:69-139()`

### Encoder Implementation

The encoder is a standard LSTM that processes the input sequence (`[examples/seq2seq/models.py:110-123]()`):

```python
encoder = nn.RNN(
    nn.LSTMCell(self.hidden_size), 
    return_carry=True, 
    name='encoder'
)

encoder_state, _ = encoder(encoder_inputs, seq_lengths=seq_lengths)
```

- **Input:** `encoder_inputs` with shape `[batch_size, max_input_len, vocab_size]`
- **Cell:** `nn.LSTMCell(hidden_size)` processes sequences (`[examples/seq2seq/models.py:111]()`)
- **Output:** `encoder_state` — the final LSTM hidden state `(h, c)` tuple (`[examples/seq2seq/models.py:123]()`)
- **Sequence lengths:** Computed from EOS token positions to handle variable-length inputs (`[examples/seq2seq/models.py:121]()`)

### Decoder Implementation: DecoderLSTMCell

The decoder is implemented as a custom RNN cell class `DecoderLSTMCell` (`[examples/seq2seq/models.py:31-67]()`) that extends `nn.RNNCellBase`:

```mermaid
graph TB
    subgraph "DecoderLSTMCell"
        Cell["DecoderLSTMCell"]
        
        Attrs["Attributes: features, teacher_force, vocab_size"]
        
        CallMethod["__call__"]
        
        TF{"teacher_force?"}
        UseX["Use teacher input"]
        UsePred["Use last_prediction"]
        
        LSTM["nn.LSTMCell"]
        Dense["nn.Dense"]
        Sample["jax.random.categorical"]
        OneHot["jax.nn.one_hot"]
    end
    
    Cell --> Attrs
    Cell --> CallMethod
    CallMethod --> TF
    TF -->|Yes| UseX
    TF -->|No| UsePred
    UseX --> LSTM
    UsePred --> LSTM
    LSTM --> Dense
    Dense --> Sample
    Sample --> OneHot
    OneHot --> CallMethod
    Dense --> CallMethod
```
Sources: `examples/seq2seq/models.py:31-67()`

**Key Implementation Details:**

1. **Carry State:** Tuple of `(lstm_state, last_prediction)` (`[examples/seq2seq/models.py:48]()`)
   - `lstm_state`: LSTM hidden state `(h, c)`
   - `last_prediction`: One-hot encoded previous token

2. **Teacher Forcing:** (`[examples/seq2seq/models.py:48-50]()`)
   ```python
   if not self.teacher_force:
       x = last_prediction
   ```
   - When `teacher_force=True`: Use ground truth tokens as input
   - When `teacher_force=False`: Use model's own predictions (autoregressive)

3. **Token Sampling:** (`[examples/seq2seq/models.py:55-60]()`)
   - Sample from logits using categorical distribution
   - Convert to one-hot encoding for next step
   - Uses separate RNG stream `'lstm'` (`[examples/seq2seq/models.py:55]()`)

4. **Output:** Returns `((new_lstm_state, prediction), (logits, prediction))` (`[examples/seq2seq/models.py:62]()`)
   - First tuple: New carry for next timestep
   - Second tuple: Outputs collected by `nn.RNN`

Sources: `examples/seq2seq/models.py:31-67()`, `examples/seq2seq/models.py:110-127()`

### Complete Forward Pass

The `Seq2seq.__call__` method (`[examples/seq2seq/models.py:87-129]()`) orchestrates the full sequence:

1. **Get sequence lengths:** (`[examples/seq2seq/models.py:121]()`)
   ```python
   seq_lengths = self.get_seq_lengths(encoder_inputs)
   ```

2. **Encode input:** (`[examples/seq2seq/models.py:123]()`)
   ```python
   encoder_state, _ = encoder(encoder_inputs, seq_lengths=seq_lengths)
   ```

3. **Initialize decoder:** (`[examples/seq2seq/models.py:124-127]()`)
   ```python
   logits, predictions = decoder(
       decoder_inputs[:, :-1],  # Remove last token
       initial_carry=(encoder_state, decoder_inputs[:, 0])  # Use first token "="
   )
   ```

4. **Return outputs:**
   - `logits`: Shape `[batch_size, max_output_len-1, vocab_size]`
   - `predictions`: Shape `[batch_size, max_output_len-1, vocab_size]` (one-hot)

Sources: `examples/seq2seq/models.py:87-129()`

---

## Training Process

### Training State Initialization

The training state is created using `get_train_state` (`[examples/seq2seq/train.py:96-104]()`):

```python
def get_train_state(rng: PRNGKey, ctable: CTable) -> train_state.TrainState:
    model = get_model(ctable)
    params = get_initial_params(model, rng, ctable)
    tx = optax.adam(FLAGS.learning_rate)
    state = train_state.TrainState.create(
        apply_fn=model.apply, params=params, tx=tx
    )
    return state
```

**Components:**
- **Model:** `Seq2seq` with `teacher_force=True` for training (`[examples/seq2seq/train.py:74-80]()`)
- **Optimizer:** Adam with learning rate 0.003 (default) (`[examples/seq2seq/train.py:100]()`)
- **Initialization:** Separate RNG keys for params and LSTM (`[examples/seq2seq/train.py:87-93]()`)

### Training Step

The `train_step` function (`[examples/seq2seq/train.py:136-161]()`) implements a single training iteration:

```mermaid
graph TB
    subgraph "train_step Flow"
        Input["Inputs: state, batch, lstm_rng, eos_id"]
        
        Labels["Extract labels"]
        
        FoldRNG["Fold step into RNG"]
        
        LossFn["Define loss_fn"]
        
        Forward["model.apply"]
        
        CE["cross_entropy_loss"]
        
        Grad["jax.value_and_grad"]
        
        Update["state.apply_gradients"]
        
        Metrics["compute_metrics"]
        
        Output["Returns: new_state, metrics"]
    end
    
    Input --> Labels
    Labels --> FoldRNG
    FoldRNG --> LossFn
    LossFn --> Forward
    Forward --> CE
    CE --> Grad
    Grad --> Update
    Forward --> Metrics
    Update --> Output
    Metrics --> Output
```
Sources: `examples/seq2seq/train.py:136-161()`

**Key Steps:**

1. **Label preparation:** (`[examples/seq2seq/train.py:141]()`)
   - Remove first token (the "=" symbol) from target
   - Model predicts remaining characters

2. **RNG management:** (`[examples/seq2seq/train.py:142]()`)
   ```python
   lstm_key = jax.random.fold_in(lstm_rng, state.step)
   ```
   - Ensures different sampling per step during training

3. **Loss function:** (`[examples/seq2seq/train.py:144-154]()`)
   - Cross-entropy over logits
   - Masked to ignore padding positions
   - Returns both loss and logits (auxiliary output)

4. **Gradient computation:** (`[examples/seq2seq/train.py:156-157]()`)
   ```python
   grad_fn = jax.value_and_grad(loss_fn, has_aux=True)
   (_, logits), grads = grad_fn(state.params)
   ```

5. **Parameter update:** (`[examples/seq2seq/train.py:158]()`)
   ```python
   state = state.apply_gradients(grads=grads)
   ```

Sources: `examples/seq2seq/train.py:136-161()`

### Loss and Metrics

**Cross-Entropy Loss** (`[examples/seq2seq/train.py:107-113]()`):
```python
def cross_entropy_loss(logits: Array, labels: Array, lengths: Array) -> jax.Array:
    xe = jnp.sum(nn.log_softmax(logits) * labels, axis=-1)
    masked_xe = jnp.mean(mask_sequences(xe, lengths))
    return -masked_xe
```

**Metrics Computation** (`[examples/seq2seq/train.py:116-133]()`):
- **Loss:** Cross-entropy over valid positions (`[examples/seq2seq/train.py:121]()`)
- **Accuracy:** Sequence-level accuracy (all tokens correct) (`[examples/seq2seq/train.py:125-128]()`)
  - Token predictions: `jnp.argmax(logits, -1)` (`[examples/seq2seq/train.py:124]()`)
  - Sequence correct: All tokens match within sequence length

### Training Loop

The `train_and_evaluate` function (`[examples/seq2seq/train.py:206-223]()`) runs the main training loop:

```python
def train_and_evaluate(workdir: str) -> train_state.TrainState:
    ctable = CTable('0123456789+= ', FLAGS.max_len_query_digit)
    rng = jax.random.key(0)
    state = get_train_state(rng, ctable)
    
    writer = metric_writers.create_default_writer(workdir)
    for step in range(FLAGS.num_train_steps):
        batch = ctable.get_batch(FLAGS.batch_size)
        state, metrics = train_step(state, batch, rng, ctable.eos_id)
        if step and step % FLAGS.decode_frequency == 0:
            writer.write_scalars(step, metrics)
            batch = ctable.get_batch(5)
            decode_batch(state, batch, rng, ctable)
    
    return state
```

**Training Configuration:**
- **Batch size:** 128 (default) (`[examples/seq2seq/train.py:51]()`)
- **Hidden size:** 512 (default) (`[examples/seq2seq/train.py:53-55]()`)
- **Training steps:** 10,000 (default) (`[examples/seq2seq/train.py:57-59]()`)
- **Decode frequency:** Every 200 steps (`[examples/seq2seq/train.py:61-65]()`)
- **Data generation:** Fresh batches generated on-the-fly each step (`[examples/seq2seq/train.py:216]()`)

Sources: `examples/seq2seq/train.py:206-223()`, `examples/seq2seq/train.py:43-71()`

---

## Inference and Decoding

For inference, a separate model instance is created with `teacher_force=False` to enable autoregressive generation.

### Decode Function

The `decode` function (`[examples/seq2seq/train.py:172-185]()`) performs inference:

```mermaid
graph TB
    subgraph "Decode Process"
        Inputs["Inputs: params, inputs, decode_rng, ctable"]
        
        InitDec["Initialize decoder inputs"]
        
        Model["Create model: teacher_force=False"]
        
        Apply["model.apply"]
        
        Pred["Extract predictions"]
        
        Output["Returns: predictions array"]
    end
    
    Inputs --> InitDec
    InitDec --> Model
    Model --> Apply
    Apply --> Pred
    Pred --> Output
```
Sources: `examples/seq2seq/train.py:172-185()`

**Key Implementation Details:**

1. **Decoder initialization:** (`[examples/seq2seq/train.py:177-180]()`)
   ```python
   init_decoder_input = ctable.one_hot(ctable.encode('=')[0:1])
   init_decoder_inputs = jnp.tile(
       init_decoder_input, (inputs.shape[0], ctable.max_output_len, 1)
   )
   ```
   - All decoder inputs are the "=" symbol
   - Only the first token is actually used (rest ignored when `teacher_force=False`)

2. **Model creation:** (`[examples/seq2seq/train.py:181]()`)
   ```python
   model = get_model(ctable, teacher_force=False)
   ```
   - Creates model with autoregressive sampling enabled

3. **Prediction:** (`[examples/seq2seq/train.py:182-184]()`)
   - Returns `(logits, predictions)` tuple
   - Predictions are one-hot encoded sampled tokens

### Batch Decoding and Logging

The `decode_batch` function (`[examples/seq2seq/train.py:188-203]()`) decodes and logs results:

```python
def decode_batch(state, batch, decode_rng, ctable):
    inputs, outputs = batch['query'], batch['answer'][:, 1:]
    decode_rng = jax.random.fold_in(decode_rng, state.step)
    inferred = decode(state.params, inputs, decode_rng, ctable)
    questions = ctable.decode_onehot(inputs)
    infers = ctable.decode_onehot(inferred)
    goldens = ctable.decode_onehot(outputs)
    
    for question, inferred, golden in zip(questions, infers, goldens):
        log_decode(question, inferred, golden)
```

**Logging format:** (`[examples/seq2seq/train.py:164-169]()`)
```
INFO:absl:DECODE: 14+381 = 395 (CORRECT)
INFO:absl:DECODE: 0+807 = 707 (INCORRECT) correct=807
```

Sources: `examples/seq2seq/train.py:172-203()`

---

## Data Flow Summary

```mermaid
graph LR
    subgraph "Data Generation"
        Gen["generate_examples"]
        Batch["get_batch"]
    end
    
    subgraph "Encoding"
        E1["encode_onehot"]
        E2["Shape: [batch, seq, vocab]"]
    end
    
    subgraph "Model"
        Enc["Encoder LSTM"]
        Dec["Decoder LSTM"]
        Out["logits, predictions"]
    end
    
    subgraph "Training"
        Loss["cross_entropy_loss"]
        Grad["compute gradients"]
        Update["apply_gradients"]
    end
    
    subgraph "Evaluation"
        Metrics["accuracy, loss"]
        Decode["decode_batch"]
        Log["log results"]
    end
    
    Gen --> Batch
    Batch --> E1
    E1 --> E2
    E2 --> Enc
    Enc --> Dec
    Dec --> Out
    Out --> Loss
    Loss --> Grad
    Grad --> Update
    Out --> Metrics
    Update --> Decode
    Decode --> Log
```
Sources: `examples/seq2seq/train.py:206-223()`, `examples/seq2seq/models.py:87-129()`, `examples/seq2seq/input_pipeline.py:130-136()`

---

## Key Configuration Parameters

The example is configurable via command-line flags (`[examples/seq2seq/train.py:43-71]()`):

| Flag | Default | Description |
|------|---------|-------------|
| `learning_rate` | 0.003 | Adam optimizer learning rate (`[examples/seq2seq/train.py:45-49]()`) |
| `batch_size` | 128 | Training batch size (`[examples/seq2seq/train.py:51]()`) |
| `hidden_size` | 512 | LSTM hidden state dimension (`[examples/seq2seq/train.py:53-55]()`) |
| `num_train_steps` | 10,000 | Total training steps (`[examples/seq2seq/train.py:57-59]()`) |
| `decode_frequency` | 200 | Steps between decode evaluations (`[examples/seq2seq/train.py:61-65]()`) |
| `max_len_query_digit` | 3 | Maximum digits per number (e.g., 999) (`[examples/seq2seq/train.py:67-71]()`) |

Sources: `examples/seq2seq/train.py:43-71()`

---

## Testing

The example includes comprehensive tests in `[examples/seq2seq/train_test.py:1-107]()`:

| Test | Purpose |
|------|---------|
| `test_character_table` | Verify encoding/decoding round-trip (`[examples/seq2seq/train_test.py:53-60]()`) |
| `test_mask_sequences` | Validate sequence masking (`[examples/seq2seq/train_test.py:62-68]()`) |
| `test_get_sequence_lengths` | Check EOS detection (`[examples/seq2seq/train_test.py:70-85]()`) |
| `test_train_one_step` | Ensure training step executes (`[examples/seq2seq/train_test.py:87-97]()`) |
| `test_decode_batch` | Validate inference (`[examples/seq2seq/train_test.py:98-103]()`) |

Sources: `examples/seq2seq/train_test.py:1-108()`

---

# Page: Image Classification (ResNet on ImageNet)

# Image Classification (ResNet on ImageNet)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/imagenet/input_pipeline.py](examples/imagenet/input_pipeline.py)
- [examples/imagenet/models.py](examples/imagenet/models.py)
- [examples/imagenet/models_test.py](examples/imagenet/models_test.py)
- [examples/imagenet/train.py](examples/imagenet/train.py)
- [examples/imagenet/train_test.py](examples/imagenet/train_test.py)
- [examples/lm1b/train.py](examples/lm1b/train.py)
- [examples/nlp_seq/README.md](examples/nlp_seq/README.md)
- [examples/nlp_seq/models.py](examples/nlp_seq/models.py)
- [examples/nlp_seq/train.py](examples/nlp_seq/train.py)
- [examples/wmt/train.py](examples/wmt/train.py)

</details>



This page documents the Image Classification example in Flax, focusing on the implementation of a ResNet-50 model trained on the ImageNet dataset (`[examples/imagenet/train.py:15-19]()`). This example demonstrates how to train a large-scale vision model using Flax's Linen API, JAX's vectorization and compilation primitives (`jax.pmap`), mixed-precision support (`[examples/imagenet/train.py:50-60]()`), and TensorFlow Datasets (`[examples/imagenet/input_pipeline.py:187-203]()`).

---

## 1. System Overview

The ImageNet classification pipeline coordinates data loading, model definition, multi-device distribution via `jax.pmap`, metric accumulation, and checkpointing (`[examples/imagenet/train.py:15-70]`).

```mermaid
flowchart TB
    subgraph CodeEntitySpace["Code Entity Space"]
      tfds["tfds.builder(\"imagenet\")"] --> create_split["input_pipeline.create_split()"]
      create_split --> create_input_iter["train.create_input_iter()"]
      create_input_iter --> prepare_tf_data["train.prepare_tf_data()"]
      
      model_cls["models.ResNet50"] --> create_model["train.create_model()"]
      create_model --> initialized["train.initialized()"]
      
      initialized --> state_init["TrainState Initialization"]
      prepare_tf_data --> train_step["train.train_step()"]
      state_init --> train_step
      
      train_step --> compute_metrics["train.compute_metrics()"]
      train_step --> eval_step["train.eval_step()"]
    end

    subgraph NaturalLanguageSpace["Pipeline Phases"]
      tfds --> data_pipe["Data Augmentation & Prefetching"]
      model_cls --> model_arch["ResNet-50 Architecture"]
      train_step --> parallel_train["Multi-Device Training (pmap)"]
      eval_step --> evaluation["Model Evaluation"]
    end
```
Sources: `[examples/imagenet/train.py:15-70]`, `[examples/imagenet/input_pipeline.py:187-203]`

---

## 2. Model Architecture (ResNet V1.5)

The ResNet architecture is implemented using Flax Linen (`[examples/imagenet/models.py:15-15]()`). It supports multiple variants including ResNet-18, ResNet-34, ResNet-50, ResNet-101, ResNet-152, and ResNet-200 (`[examples/imagenet/models.py:139-152]()`).

```mermaid
flowchart TB
    subgraph "models.py Classes"
      ResNet["ResNet (nn.Module)"] --> ResNetBlock["ResNetBlock"]
      ResNet --> BottleneckResNetBlock["BottleneckResNetBlock"]
      
      BottleneckResNetBlock --> conv1["Conv(1x1) + BatchNorm + Act"]
      conv1 --> conv2["Conv(3x3) + BatchNorm + Act"]
      conv2 --> conv3["Conv(1x1) + BatchNorm (Zero Init)"]
      conv3 --> add["Residual Addition"]
    end
```
Sources: `[examples/imagenet/models.py:30-100]`

The base `ResNet` module constructs initial convolutions, batch normalization layers, max pooling, four primary sequential stages of blocks, global average pooling, and a final dense classification layer (`[examples/imagenet/models.py:90-136]()`).

```python
# Model initialization logic adapting precision to hardware
def create_model(*, model_cls, half_precision, **kwargs):
  platform = jax.local_devices()[0].platform
  if half_precision:
    model_dtype = jnp.bfloat16 if platform == 'tpu' else jnp.float16
  else:
    model_dtype = jnp.float32
  return model_cls(num_classes=NUM_CLASSES, dtype=model_dtype, **kwargs)
```
Sources: `[examples/imagenet/train.py:50-59]`

---

## 3. Data Pipeline & Augmentation

The input pipeline loads data using TensorFlow Datasets (`[examples/imagenet/input_pipeline.py:187-203]()`), applying distortions, crops, normalization, and prefetching.

```mermaid
flowchart TB
    subgraph "input_pipeline.py Flow"
      tfds_load["Dataset Builder"] --> train_eval_check{"train == True?"}
      train_eval_check -->|Yes| train_prep["preprocess_for_train()"]
      train_eval_check -->|No| eval_prep["preprocess_for_eval()"]
      
      train_prep --> crop["distorted_bounding_box_crop()"]
      crop --> flip["tf.image.random_flip_left_right()"]
      flip --> norm["normalize_image()"]
      
      eval_prep --> center_crop["_decode_and_center_crop()"]
      center_crop --> norm
      
      norm --> batch["Batching & Zero-Copy Numpy Conversion"]
      batch --> prefetch["jax_utils.prefetch_to_device()"]
    end
```
Sources: `[examples/imagenet/input_pipeline.py:28-185]`, `[examples/imagenet/train.py:180-217]`

---

## 4. Training State, Optimization & Mixed Precision

Training state management utilizes an extended `TrainState` container [examples/imagenet/train.py:32]() holding parameters, batch statistics (`batch_stats`), optimizer states, and optional dynamic scaling for float16 mixed-precision training.

```mermaid
flowchart LR
    subgraph "train.py State & Schedule"
      config["ml_collections.ConfigDict"] --> lr_fn["create_learning_rate_fn()"]
      lr_fn --> warmup["optax.linear_schedule (Warmup)"]
      lr_fn --> cosine["optax.cosine_decay_schedule"]
      warmup --> joined["optax.join_schedules"]
      cosine --> joined
      
      joined --> train_step["train_step()"]
      state["TrainState"] --> train_step
      dynamic_scale["DynamicScale (fp16)"] --> train_step
    end
```
Sources: `[examples/imagenet/train.py:90-110]`, `[examples/imagenet/train.py:112-171]`

Weight decay is explicitly applied to parameter leaves with dimensions greater than 1 (`[examples/imagenet/train.py:123-129]()`).

Sources: `[examples/imagenet/train.py:90-171]`

---

## 5. Distributed Training with `pmap` and Step Functions

Data-parallel multi-device execution is orchestrated via `jax.pmap`. The `train_step` function computes losses, gradients, updates batch statistics across replicas, and averages metrics using `lax.pmean` (`[examples/imagenet/train.py:112-171]()`).

```mermaid
flowchart TB
    subgraph "CodeEntitySpace Execution Flow"
      batch_iter["Input Iterator"] --> prep["train.prepare_tf_data()"]
      prep --> pmap_call["jax.pmap(train.train_step)"]
      
      pmap_call --> loss_fn["loss_fn(params)"]
      loss_fn --> forward["state.apply_fn()"]
      forward --> grad_comp["jax.value_and_grad() / dynamic_scale"]
      
      grad_comp --> pmean["lax.pmean(grads, 'batch')"]
      pmean --> apply_grads["state.apply_gradients()"]
      apply_grads --> metrics["train.compute_metrics()"]
    end
```
Sources: `[examples/imagenet/train.py:112-177]`, `[examples/imagenet/train.py:180-192]`

Evaluation is executed similarly via `eval_step`, running the model with `train=False` and running average batch statistics (`[examples/imagenet/train.py:174-177]()`).

Sources: `[examples/imagenet/train.py:112-177]`

---

## 6. Checkpointing and Logging

Checkpoints are managed using `orbax.checkpoint` (`[examples/imagenet/train.py:39]()`), storing parameters, optimizer states, step counts, and running batch norms. Metrics are logged via `clu.metric_writers` [examples/imagenet/train.py:26]().

Sources: `[examples/imagenet/train.py:25-40]`, `[examples/imagenet/train.py:281-285]`

---

## 7. Testing Infrastructure

The pipeline is verified using unit and integration tests under `examples/imagenet/` (`[examples/imagenet/train_test.py:37-87]()`, `[examples/imagenet/models_test.py:29-53]()`). Mock data from `tensorflow_datasets` is utilized to validate full training and evaluation loops without needing full ImageNet downloads (`[examples/imagenet/train_test.py:68-87]()`).

Sources: `[examples/imagenet/train_test.py:37-90]`, `[examples/imagenet/models_test.py:29-57]`

---

# Page: Transformer Models (Translation and Language Modeling)

# Transformer Models (Translation and Language Modeling)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lm1b/README.md](examples/lm1b/README.md)
- [examples/lm1b/configs/default.py](examples/lm1b/configs/default.py)
- [examples/lm1b/input_pipeline.py](examples/lm1b/input_pipeline.py)
- [examples/lm1b/input_pipeline_test.py](examples/lm1b/input_pipeline_test.py)
- [examples/lm1b/models.py](examples/lm1b/models.py)
- [examples/lm1b/temperature_sampler.py](examples/lm1b/temperature_sampler.py)
- [examples/lm1b/temperature_sampler_test.py](examples/lm1b/temperature_sampler_test.py)
- [examples/lm1b/tokenizer.py](examples/lm1b/tokenizer.py)
- [examples/lm1b/train_test.py](examples/lm1b/train_test.py)
- [examples/sst2/input_pipeline_test.py](examples/sst2/input_pipeline_test.py)
- [examples/wmt/README.md](examples/wmt/README.md)
- [examples/wmt/bleu.py](examples/wmt/bleu.py)
- [examples/wmt/decode.py](examples/wmt/decode.py)
- [examples/wmt/input_pipeline.py](examples/wmt/input_pipeline.py)
- [examples/wmt/input_pipeline_test.py](examples/wmt/input_pipeline_test.py)
- [examples/wmt/models.py](examples/wmt/models.py)
- [examples/wmt/tokenizer.py](examples/wmt/tokenizer.py)
- [examples/wmt/train_test.py](examples/wmt/train_test.py)
- [flax/training/prefetch_iterator.py](flax/training/prefetch_iterator.py)

</details>



This page covers the machine translation and language modeling examples in Flax, detailing how to train Transformer models for sequence-to-sequence translation (WMT) and autoregressive language generation (LM1B). 

**Scope**: This page explores the WMT machine translation example using encoder-decoder Transformers with beam search decoding, and the LM1B language modeling example using decoder-only Transformers with temperature sampling. For text classification, see [Gemma Implementation](#6.5). For general training loops, see [Training Loop Patterns](#6.1).

---

## WMT Machine Translation

The WMT example trains a Transformer encoder-decoder model for German-English translation on the WMT17 dataset [examples/wmt/README.md:1-4](). It demonstrates sequence-to-sequence modeling with attention, beam search decoding, and BLEU evaluation.

### Model Architecture

The core architecture is a standard Transformer with separate encoder and decoder stacks configured via `TransformerConfig` [examples/wmt/models.py:33-55]().

```mermaid
graph TB
    subgraph "Code Entity Space: WMT Model"
        Input["Source Tokens<br/>inputs"] --> InputEmbed["nn.Embed<br/>vocab_size → emb_dim"]
        Target["Target Tokens<br/>targets"] --> TargetEmbed["nn.Embed<br/>vocab_size → emb_dim"]
        
        InputEmbed --> AddPos1["AddPositionEmbs<br/>examples/wmt/models.py:95"]
        TargetEmbed --> AddPos2["AddPositionEmbs<br/>examples/wmt/models.py:95"]
        
        AddPos1 --> Encoder["Encoder<br/>num_layers × Encoder1DBlock"]
        AddPos2 --> Decoder["Decoder<br/>num_layers × EncoderDecoder1DBlock"]
        
        Encoder --> |"encoded representations"| Decoder
        Decoder --> LogitDense["nn.Dense<br/>output_vocab_size logits"]
    end
```

**Sources**: [examples/wmt/models.py:33-55](), [examples/wmt/models.py:95-156]()

The `TransformerConfig` dataclass centralizes hyperparameter configurations:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `vocab_size` | - | Source vocabulary size |
| `output_vocab_size` | - | Target vocabulary size |
| `emb_dim` | 512 | Embedding dimension |
| `num_heads` | 8 | Number of attention heads |
| `num_layers` | 6 | Number of encoder/decoder layers |
| `qkv_dim` | 512 | Query/key/value dimension |
| `mlp_dim` | 2048 | Feed-forward hidden dimension |
| `max_len` | 2048 | Maximum sequence length |
| `dropout_rate` | 0.1 | Dropout rate |
| `attention_dropout_rate` | 0.1 | Attention dropout rate |
| `dtype` | `jnp.float32` | Model dtype (`float32`/`bfloat16`/`float16`) |

**Sources**: [examples/wmt/models.py:33-55]()

### Training Pipeline

The training pipeline follows standard Flax idioms with `pmap` for multi-device training.

```mermaid
graph TB
    subgraph "Training Pipeline Architecture"
        Dataset["TFDS Dataset<br/>wmt17_translate/de-en"] --> RawData["get_raw_dataset()<br/>examples/wmt/input_pipeline.py:46"]
        RawData --> Tokenize["TokenizeOp<br/>SentencePiece encoder"]
        Tokenize --> Pack["pack_dataset()<br/>examples/wmt/input_pipeline.py:79"]
        Pack --> Batch["padded_batch()"]
        
        Batch --> TrainStep["train_step()<br/>examples/wmt/train.py:178"]
        TrainStep --> TrainState["TrainState<br/>params, opt_state"]
        TrainState --> TrainStep
        
        Batch --> EvalStep["eval_step()<br/>examples/wmt/train.py:267"]
        Batch --> PredictStep["beam_search()<br/>examples/wmt/decode.py:175"]
        PredictStep --> BLEU["complete_bleu()<br/>examples/wmt/bleu.py:179"]
    end
```

**Sources**: [examples/wmt/input_pipeline.py:46-76](), [examples/wmt/input_pipeline.py:79-160](), [examples/wmt/decode.py:175-197]()

### Beam Search Decoding

Beam search is implemented in `examples/wmt/decode.py` for autoregressive decoding during inference [examples/wmt/decode.py:15-15]().

```mermaid
graph TB
    subgraph "Beam Search Control Flow"
        Init["beam_init()<br/>examples/wmt/decode.py:147"] --> WhileLoop["lax.while_loop()<br/>examples/wmt/decode.py:359"]
        WhileLoop --> Cond["beam_search_loop_cond_fn"]
        Cond --> Body["beam_search_loop_body_fn"]
        Body --> Model["tokens_to_logits()<br/>decoder step"]
        Model --> TopK["lax.top_k()<br/>select top 2×beam_size"]
        TopK --> Gather["gather_beams()<br/>examples/wmt/decode.py:79"]
        Gather --> Update["Update BeamState"]
        Update --> Cond
    end
```

**Sources**: [examples/wmt/decode.py:79-103](), [examples/wmt/decode.py:147-169](), [examples/wmt/decode.py:175-398]()

The `BeamState` dataclass holds the active decoding tracking structures [examples/wmt/decode.py:128-144]():

| Field | Type | Description |
|-------|------|-------------|
| `cur_index` | `jax.Array` | Current decoding position index |
| `live_logprobs` | `[batch, beam]` | Log probabilities of active sequences |
| `finished_scores` | `[batch, beam]` | Scores of completed sequences |
| `live_seqs` | `[batch, beam, len]` | Active sequences being extended |
| `finished_seqs` | `[batch, beam, len]` | Completed sequences |
| `finished_flags` | `[batch, beam]` | Boolean flags for completed slots |
| `cache` | PyTree | Autoregressive attention cache |

**Sources**: [examples/wmt/decode.py:128-144]()

### BLEU Evaluation

BLEU evaluation is split across hosts to aggregate n-gram match statistics efficiently [examples/wmt/bleu.py:1-224]().

**Sources**: [examples/wmt/bleu.py:1-224](), [examples/wmt/train.py:350-366]()

---

## LM1B Language Modeling

The LM1B example trains a decoder-only Transformer on the One Billion Word Benchmark dataset [examples/lm1b/README.md:1-17]().

### Model Architecture

The language model reuses components from the translation encoder-decoder setup configured as a causal decoder [examples/lm1b/models.py:15-18]().

```mermaid
graph TB
    subgraph "LM1B Decoder-Only Model"
        Input["Input Text Tokens"] --> Shift["shift_inputs()<br/>examples/lm1b/models.py:70"]
        Shift --> Embed["nn.Embed<br/>with logical partitioning"]
        Embed --> Pos["AddPositionEmbs<br/>examples/lm1b/models.py:108"]
        Pos --> DecoderStack["Decoder Stack<br/>EncoderDecoder1DBlock"]
        DecoderStack --> Logits["nn.Dense<br/>vocab_size logits"]
    end
```

**Sources**: [examples/lm1b/models.py:60-77](), [examples/lm1b/models.py:108-169](), [examples/lm1b/models.py:377-429]()

### SPMD Parallelism

LM1B utilizes JAX SPMD sharding rules mapping logical axes to physical meshes [examples/lm1b/configs/default.py:121-149]().

| Tensor | Logical Axes | Physical Mapping |
|--------|--------------|------------------|
| Embeddings | `('vocab', 'embed')` | Sharded across model/tensor axes |
| Dense input→hidden | `('embed', 'mlp')` | Sharded across tensor parallel axis |
| Dense hidden→output | `('mlp', 'embed')` | Sharded across tensor parallel axis |
| LayerNorm | `('embed',)` | Replicated |
| Data batches | `('data',)` | Sharded across data axis |

**Sources**: [examples/lm1b/configs/default.py:121-149](), [examples/lm1b/models.py:190-210]()

### Temperature Sampling

For text generation, LM1B employs temperature and top-k logit sampling [examples/lm1b/temperature_sampler.py:27-127]().

```mermaid
graph LR
    subgraph "Temperature Sampling Loop"
        Prompt["prompt_inputs"] --> Loop["lax.while_loop()<br/>examples/lm1b/temperature_sampler.py:121"]
        Loop --> Step["tokens_to_logits()"]
        Step --> Temp["logits / temperature"]
        Temp --> TopK["lax.top_k()<br/>examples/lm1b/temperature_sampler.py:93"]
        TopK --> Sample["random.categorical()<br/>examples/lm1b/temperature_sampler.py:95"]
        Sample --> Update["lax.dynamic_update_slice()"]
        Update --> Loop
    end
```

**Sources**: [examples/lm1b/temperature_sampler.py:27-127]()

---

## Shared Components

Both WMT and LM1B share standard input pipelines and tokenization utilities.

### SentencePiece Tokenization

Subword tokenization is handled via SentencePiece integration (`tokenizer.py`) [examples/lm1b/tokenizer.py:15-121]().

**Sources**: [examples/lm1b/tokenizer.py:15-121](), [examples/wmt/tokenizer.py:1-100]()

### Data Packing

To avoid padded waste on TPU/GPU, sequences are packed on-the-fly using `pack_dataset` [examples/wmt/input_pipeline.py:79-160](), [examples/lm1b/input_pipeline.py:69-150](). It appends segmentation and position indices to track boundaries.

**Sources**: [examples/wmt/input_pipeline.py:79-160](), [examples/lm1b/input_pipeline.py:69-150]()

---

# Page: Gemma Implementation

# Gemma Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gemma/README.md](examples/gemma/README.md)
- [examples/gemma/configs/default.py](examples/gemma/configs/default.py)
- [examples/gemma/configs/gemma3_270m_sow.py](examples/gemma/configs/gemma3_270m_sow.py)
- [examples/gemma/configs/gemma3_4b.py](examples/gemma/configs/gemma3_4b.py)
- [examples/gemma/configs/small.py](examples/gemma/configs/small.py)
- [examples/gemma/configs/tiny.py](examples/gemma/configs/tiny.py)
- [examples/gemma/helpers.py](examples/gemma/helpers.py)
- [examples/gemma/helpers_test.py](examples/gemma/helpers_test.py)
- [examples/gemma/input_pipeline.py](examples/gemma/input_pipeline.py)
- [examples/gemma/input_pipeline_grain.py](examples/gemma/input_pipeline_grain.py)
- [examples/gemma/input_pipeline_test.py](examples/gemma/input_pipeline_test.py)
- [examples/gemma/layers.py](examples/gemma/layers.py)
- [examples/gemma/layers_test.py](examples/gemma/layers_test.py)
- [examples/gemma/main.py](examples/gemma/main.py)
- [examples/gemma/modules.py](examples/gemma/modules.py)
- [examples/gemma/modules_test.py](examples/gemma/modules_test.py)
- [examples/gemma/requirements.txt](examples/gemma/requirements.txt)
- [examples/gemma/sampler.py](examples/gemma/sampler.py)
- [examples/gemma/sampler_test.py](examples/gemma/sampler_test.py)
- [examples/gemma/sow_lib.py](examples/gemma/sow_lib.py)
- [examples/gemma/tokenizer.py](examples/gemma/tokenizer.py)
- [examples/gemma/train.py](examples/gemma/train.py)
- [examples/gemma/train_cfg.py](examples/gemma/train_cfg.py)
- [examples/gemma/transformer.py](examples/gemma/transformer.py)
- [examples/gemma/transformer_test.py](examples/gemma/transformer_test.py)
- [examples/sst2/models.py](examples/sst2/models.py)

</details>



This page documents the NNX Gemma example located in `examples/gemma/`, which implements a Gemma transformer model using Flax's NNX API [examples/gemma/README.md:6()]. It covers the transformer architecture and modules, the generation sampler, tokenization pipelines, intermediate activation sowing (`sow_lib`), configuration variants, and the end-to-end training and evaluation scripts.

---

## 1. Transformer Modules and Architecture

The Gemma implementation is built around modular NNX components located in `examples/gemma/`. The primary entry point is the `Transformer` class in `examples/gemma/transformer.py`, which coordinates token embedding, transformer blocks, and output normalization.

### Architecture Overview

```mermaid
graph TD
    A["InputTokens"] --> B["ScaledEmbed\n(examples/gemma/transformer.py)"]
    B --> C["RMSNorm / Attention / MLP Blocks\n(examples/gemma/modules.py)"]
    C --> D["Final RMSNorm\n(examples/gemma/layers.py)"]
    D --> E["Logits Softcap\n(examples/gemma/transformer.py)"]
    E --> F["OutputLogits"]

    subgraph "Sow & Cache Mechanics"
    G["SowConfig\n(examples/gemma/sow_lib.py)"] -.- C
    H["LayerCache\n(examples/gemma/modules.py)"] -.- C
    end
```
*Sources: [examples/gemma/transformer.py:73-144](), [examples/gemma/modules.py:43-155](), [examples/gemma/sow_lib.py:117-146]()*

### Key Components

- **`Transformer`**: Defined in `examples/gemma/transformer.py`, manages the full network, handles caching via `init_cache()`, and supports weights loading from Linen via `from_params()` [examples/gemma/transformer.py:73-96, 202-211()].
- **`ScaledEmbed`**: Extends `nnx.Embed` by scaling embeddings by the square root of the hidden dimension (`jnp.sqrt(x.shape[-1])`) [examples/gemma/modules.py:43-48()].
- **`Attention`**: Supports multi-head and grouped-query attention (GQA), Rotary Position Embeddings (RoPE), QK normalization, and sliding window attention [examples/gemma/modules.py:59-171()].
- **`RMSNorm`**: Root Mean Square Normalization layer implemented in `examples/gemma/layers.py` [examples/gemma/layers.py:31-60()].

---

## 2. Tokenizer and Data Pipeline

The data pipeline utilizes SentencePiece tokenization and Grain/TFDS data loading for language modeling tasks like `lm1b` [examples/gemma/README.md:2-14()].

```mermaid
graph TD
    A["RawDataset\n(LM1B)"] --> B["load_or_train_tokenizer\n(examples/gemma/tokenizer.py)"]
    B --> C["SentencePieceProcessor\n(sentencepiece)"]
    C --> D["TokenizeOpNumpy\n(examples/gemma/tokenizer.py)"]
    D --> E["Packed Datasets / Grain Iterators\n(examples/gemma/input_pipeline.py)"]
```
*Sources: [examples/gemma/tokenizer.py:143-187](), [examples/gemma/README.md:11-14()]*

- **`load_or_train_tokenizer`**: Automatically trains or loads a SentencePiece vocabulary model if none exists at `vocab_path` [examples/gemma/tokenizer.py:143-173()].
- **`TokenizeOpNumpy`**: Encodes string inputs/targets using `SentencePieceProcessor` and wraps them with beginning-of-sequence (`bos_id`) and end-of-sequence (`eos_id`) tokens [examples/gemma/tokenizer.py:175-187()].

---

## 3. Autoregressive Sampler

The generation sampler in `examples/gemma/sampler.py` handles batched token generation, top-p sampling, temperature scaling, causal attention mask computation, and KV cache management.

```mermaid
graph TD
    A["Sampler Input Strings\n(examples/gemma/sampler.py)"] --> B["Vocab Encoding"]
    B --> C["_sample_step\n(examples/gemma/sampler.py)"]
    C --> D["Transformer Forward + KV Cache\n(examples/gemma/transformer.py)"]
    D --> E["Top-P / Temperature Sampling\n(examples/gemma/sampler.py)"]
    E --> F["SamplerOutput\n(text, logits, tokens)"]
```
*Sources: [examples/gemma/sampler.py:41-53, 127-213()]*

- **`Sampler`**: Encapsulates model state and a JIT-compiled `_sample_fn` to execute token generation steps iteratively [examples/gemma/sampler.py:144-168()].
- **`_sample_top_p`**: Implements nucleus (top-p) filtering and categorical sampling [examples/gemma/sampler.py:41-53()].

---

## 4. Intermediate Activation Sowing (`sow_lib`)

`examples/gemma/sow_lib.py` provides configuration utilities and data structures (`SowConfig`, `LayerIntermediates`, `TransformerIntermediates`) to capture and inspect intermediate activations during forward passes.

```mermaid
graph TD
    A["SowConfig\n(examples/gemma/sow_lib.py)"] -->|Configures Flags| B["Module.sow()\n(nnx.Intermediate)"]
    B --> C["TransformerIntermediates\n(examples/gemma/sow_lib.py)"]
    C --> D["LayerIntermediates\n(examples/gemma/sow_lib.py)"]
```
*Sources: [examples/gemma/sow_lib.py:26-146]()*

- **`SowConfig`**: Flags what activations to record (embeddings, residual streams after attention/FFW, MLP hidden top-k, attention logits top-k) [examples/gemma/sow_lib.py:117-146()].
- **`TransformerIntermediates`**: Aggregates layer-wise activations and provides `.merge()` and `.trim()` methods for step-by-step decoding collection [examples/gemma/sow_lib.py:77-115()].

---

## 5. Configuration Variants and Training Scripts

The example provides several predefined configuration files and entry points for launching training runs.

### Configuration Variants

| Config File | Target Model / Scale | Description |
| :--- | :--- | :--- |
| `configs/tiny.py` | Tiny / Smoke test | Small dimensions for quick debugging and testing |
| `configs/small.py` | Small transformer | Reduced layer count and hidden dimensions |
| `configs/default.py` | Gemma3-1B [examples/gemma/README.md:88()] | Default 1B parameter scale configuration |
| `configs/gemma3_4b.py` | Gemma3-4B [examples/gemma/README.md:94()] | Larger 4B parameter scale configuration |
| `configs/gemma3_270m_sow.py` | 270M + Sowing | Medium-small scale with activation sowing enabled |

*Sources: [examples/gemma/README.md:85-95]()*

### Training Infrastructure

- **`main.py`**: Entry point handling configuration parsing via `ml_collections`, workdir setup, and launching training loops.
- **`train.py`**: Implements `jax_train_step`, learning rate schedules (`create_learning_rate_schedule`), weighted cross-entropy loss computation (`compute_weighted_cross_entropy`), and Orbax checkpointing integration [examples/gemma/train.py:75-208()].

```mermaid
graph TD
    A["main.py\n(Entrypoint)"] --> B["TrainConfig / TransformerConfig\n(examples/gemma/train_cfg.py)"]
    B --> C["train.py\n(Training Loop)"]
    C --> D["jax_train_step\n(examples/gemma/train.py)"]
    D --> E["Optax Optimizer / Orbax Checkpointer\n(examples/gemma/train.py)"]
```
*Sources: [examples/gemma/train.py:46-50, 142-208()]*

---

## Sources
- [examples/gemma/transformer.py]()
- [examples/gemma/modules.py]()
- [examples/gemma/sampler.py]()
- [examples/gemma/sampler_test.py]()
- [examples/gemma/modules_test.py]()
- [examples/gemma/transformer_test.py]()
- [examples/gemma/tokenizer.py]()
- [examples/gemma/sow_lib.py]()
- [examples/gemma/train.py]()
- [examples/gemma/layers.py]()
- [examples/gemma/README.md]()

---

# Page: Other Examples (VAE, PPO, SST2, OGBG, NLP-Seq, NNX Toys)

# Other Examples (VAE, PPO, SST2, OGBG, NLP-Seq, NNX Toys)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/linen_design_test/autoencoder.py](examples/linen_design_test/autoencoder.py)
- [examples/linen_design_test/dense.py](examples/linen_design_test/dense.py)
- [examples/linen_design_test/linear_regression.py](examples/linen_design_test/linear_regression.py)
- [examples/linen_design_test/mlp_explicit.py](examples/linen_design_test/mlp_explicit.py)
- [examples/linen_design_test/mlp_inline.py](examples/linen_design_test/mlp_inline.py)
- [examples/linen_design_test/mlp_lazy.py](examples/linen_design_test/mlp_lazy.py)
- [examples/ogbg_molpcba/configs/default.py](examples/ogbg_molpcba/configs/default.py)
- [examples/ogbg_molpcba/configs/default_graph_net.py](examples/ogbg_molpcba/configs/default_graph_net.py)
- [examples/ogbg_molpcba/configs/hparam_sweep.py](examples/ogbg_molpcba/configs/hparam_sweep.py)
- [examples/ogbg_molpcba/configs/test.py](examples/ogbg_molpcba/configs/test.py)
- [examples/ogbg_molpcba/input_pipeline.py](examples/ogbg_molpcba/input_pipeline.py)
- [examples/ogbg_molpcba/input_pipeline_test.py](examples/ogbg_molpcba/input_pipeline_test.py)
- [examples/ogbg_molpcba/train.py](examples/ogbg_molpcba/train.py)
- [examples/ogbg_molpcba/train_test.py](examples/ogbg_molpcba/train_test.py)
- [examples/ppo/README.md](examples/ppo/README.md)
- [examples/ppo/agent.py](examples/ppo/agent.py)
- [examples/ppo/env_utils.py](examples/ppo/env_utils.py)
- [examples/ppo/models.py](examples/ppo/models.py)
- [examples/ppo/ppo_lib.py](examples/ppo/ppo_lib.py)
- [examples/ppo/ppo_lib_test.py](examples/ppo/ppo_lib_test.py)
- [examples/ppo/ppo_main.py](examples/ppo/ppo_main.py)
- [examples/ppo/seed_rl_atari_preprocessing.py](examples/ppo/seed_rl_atari_preprocessing.py)
- [examples/ppo/test_episodes.py](examples/ppo/test_episodes.py)
- [examples/sst2/README.md](examples/sst2/README.md)
- [examples/sst2/build_vocabulary.py](examples/sst2/build_vocabulary.py)
- [examples/sst2/configs/default.py](examples/sst2/configs/default.py)
- [examples/sst2/input_pipeline.py](examples/sst2/input_pipeline.py)
- [examples/sst2/train.py](examples/sst2/train.py)
- [examples/sst2/train_test.py](examples/sst2/train_test.py)
- [examples/sst2/vocabulary.py](examples/sst2/vocabulary.py)
- [examples/vae/README.md](examples/vae/README.md)
- [examples/vae/configs/default.py](examples/vae/configs/default.py)
- [examples/vae/input_pipeline.py](examples/vae/input_pipeline.py)
- [examples/vae/main.py](examples/vae/main.py)
- [examples/vae/models.py](examples/vae/models.py)
- [examples/vae/requirements.txt](examples/vae/requirements.txt)
- [examples/vae/results/.gitignore](examples/vae/results/.gitignore)
- [examples/vae/train.py](examples/vae/train.py)
- [examples/vae/utils.py](examples/vae/utils.py)
- [pylintrc](pylintrc)

</details>



This page surveys the remaining auxiliary examples in the Flax codebase (`examples/`), covering variational autoencoders (VAE), reinforcement learning via Proximal Policy Optimization (PPO), SST2 text classification, OGBG graph neural networks, sequence tasks, and NNX toy/design examples. These reference implementations demonstrate how Flax integrates with JAX, Optax, TensorFlow Datasets, and custom simulation environments.

---

## 1. Variational Autoencoder (VAE)

The VAE example implements the Auto-Encoding Variational Bayes framework [examples/vae/README.md:1-3] using Flax Linen modules. It models binarized MNIST digits [examples/vae/train.py:91] by mapping input images to a latent Gaussian distribution and reconstructing them.

### Implementation and Data Flow

The architecture is split into encoder and decoder submodules [examples/vae/models.py:1-40]. The training script `examples/vae/train.py` orchestrates the loss function incorporating binary cross-entropy and Kullback-Leibler (KL) divergence [examples/vae/train.py:32-48].

```mermaid
graph TD
    A["InputImages" --> B["models.model" / examples/vae/models.py]]
    B --> C["Encoder" / examples/vae/models.py]
    C --> D["LatentParams mean, logvar" / examples/vae/train.py]
    D --> E["kl_divergence" / examples/vae/train.py]
    D --> F["reparameterization" / examples/vae/models.py]
    F --> G["Decoder" / examples/vae/models.py]
    G --> H["ReconstructedImages" / examples/vae/train.py]
    H --> I["binary_cross_entropy_with_logits" / examples/vae/train.py]
    E --> J["TotalLoss" / examples/vae/train.py]
    I --> J
```
*Sources: [examples/vae/train.py:32-65]*, [examples/vae/models.py:1-45]*

The core loss calculation uses `jax.vmap` for vectorizing KL divergence and binary cross-entropy across batch dimensions [examples/vae/train.py:32-48]:
* `kl_divergence`: computes `-0.5 * jnp.sum(1 + logvar - jnp.square(mean) - jnp.exp(logvar))` [examples/vae/train.py:33-34].
* `train_step`: computes gradients via `jax.grad` on `loss_fn` and updates the `TrainState` [examples/vae/train.py:51-64].

Sources: [examples/vae/train.py:1-135](), [examples/vae/models.py:1-50]()

---

## 2. Proximal Policy Optimization (PPO)

The PPO example implements reinforcement learning for Atari games using an actor-critic architecture [examples/ppo/README.md:1-4]. It features asynchronous environment collection via multiprocessing pipes [examples/ppo/agent.py:55-70] and Generalized Advantage Estimation (GAE) [examples/ppo/ppo_lib.py:37-79].

### Architecture and Advantage Computation

```mermaid
graph TD
    A["RemoteSimulator" / examples/ppo/agent.py] -->| "Environment Step" | B["env_utils.create_env" / examples/ppo/env_utils.py]
    B -->| "State Observation" | C["policy_action" / examples/ppo/agent.py]
    C -->| "Log Probs & Values" | D["get_experience" / examples/ppo/ppo_lib.py]
    D -->| "Trajectories" | E["gae_advantages" / examples/ppo/ppo_lib.py]
    E --> F["train_step" / examples/ppo/ppo_lib.py]
    F -->| "Minibatches" | G["loss_fn" / examples/ppo/ppo_lib.py]
    G -->| "Gradients" | H["TrainState.apply_gradients" / examples/ppo/ppo_lib.py]
```
*Sources: [examples/ppo/agent.py:55-94]*, [examples/ppo/ppo_lib.py:37-177]*

* **Experience Collection**: `RemoteSimulator` runs separate processes for each Atari environment instance, exchanging states and actions via multiprocessing pipes [examples/ppo/agent.py:55-70].
* **GAE Calculation**: `gae_advantages` computes advantage estimates using a vectorized backward pass over rewards and values [examples/ppo/ppo_lib.py:37-79].
* **PPO Loss**: `loss_fn` combines the clipped surrogate objective, value function squared error loss, and entropy bonus [examples/ppo/ppo_lib.py:81-131].

Sources: [examples/ppo/ppo_lib.py:1-180](), [examples/ppo/agent.py:1-93]()

---

## 3. SST2 Text Classification

The SST2 example provides a text classification pipeline using the GLUE SST-2 dataset [examples/sst2/input_pipeline.py:180]. It utilizes token embeddings, recurrent or feed-forward sentence encoders, and a binary classifier head [examples/sst2/train.py:90-101].

### Input Pipeline and Training Loop

* **Bucketed Batches**: `input_pipeline.py` builds padded batches grouped by sequence length using `tf.data.experimental.bucket_by_sequence_length` to minimize padding overhead [examples/sst2/input_pipeline.py:61-134].
* **Train Step**: `train_step` applies sequence token IDs and lengths to `TextClassifier`, computes sigmoid cross-entropy with logits, and updates the Optax optimizer state [examples/sst2/train.py:104-138].

```mermaid
graph TD
    A["TFDS glue/sst2" / examples/sst2/input_pipeline.py] --> B["TextDataset" / examples/sst2/input_pipeline.py]
    B --> C["get_bucketed_batches" / examples/sst2/input_pipeline.py]
    C --> D["train_step" / examples/sst2/train.py]
    D --> E["TextClassifier.apply" / examples/sst2/models.py]
    E --> F["sigmoid_cross_entropy_with_logits" / examples/sst2/train.py]
    F --> G["TrainState.apply_gradients" / examples/sst2/train.py]
```
*Sources: [examples/sst2/input_pipeline.py:61-134]*, [examples/sst2/train.py:104-138]*

Sources: [examples/sst2/train.py:1-206](), [examples/sst2/input_pipeline.py:1-190]()

---

## 4. OGBG Graph Neural Networks

The Open Graph Benchmark Graph (OGBG) example (`examples/ogbg_molpcba/`) demonstrates graph-structured data modeling for molecular property prediction.

* **Input Pipeline**: Processes graph datasets containing node features, edge features, edge indices, and graph batch indicators [examples/ogbg_molpcba/input_pipeline.py].
* **Graph Convolution**: Implements message passing and aggregation layers using JAX operations combined with Flax parameter management.
* **Training Infrastructure**: Leverages standard `TrainState` configurations paired with Optax optimizers to execute batched graph training steps [examples/ogbg_molpcba/train.py].

Sources: [examples/ogbg_molpcba/train.py](), [examples/ogbg_molpcba/input_pipeline.py]()

---

## 5. NLP Sequence Modeling and Toy Examples

The repository includes lightweight demonstration scripts and architectural tests under `examples/linen_design_test/` and sequence tasks.

### Linen Design Tests

These modules validate alternative API usages and internal patterns:
* `examples/linen_design_test/autoencoder.py`: Minimal autoencoder demonstrating Scope variable collections.
* `examples/linen_design_test/dense.py`: Custom implementation of dense linear layers without built-in shortcuts.
* `examples/linen_design_test/mlp_explicit.py` vs `mlp_lazy.py`: Compares explicit shape declaration against lazy shape inference during initialization.

```mermaid
graph TD
    A["linen_design_test" / examples/linen_design_test/] --> B["autoencoder.py" / examples/linen_design_test/autoencoder.py]
    A --> C["dense.py" / examples/linen_design_test/dense.py]
    A --> D["mlp_explicit.py" / examples/linen_design_test/mlp_explicit.py]
    A --> E["mlp_lazy.py" / examples/linen_design_test/mlp_lazy.py]
    B --> F["Scope & Variables" / flax/core/]
    C --> F
    D --> F
    E --> F
```
*Sources: [examples/linen_design_test/autoencoder.py]*, [examples/linen_design_test/dense.py]*, [examples/linen_design_test/mlp_explicit.py]*, [examples/linen_design_test/mlp_lazy.py]*

Sources: [examples/linen_design_test/autoencoder.py](), [examples/linen_design_test/dense.py](), [examples/linen_design_test/mlp_explicit.py](), [examples/linen_design_test/mlp_lazy.py]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/flax_test.yml](.github/workflows/flax_test.yml)
- [contributing.md](contributing.md)
- [docs/README.md](docs/README.md)
- [flax/linen/kw_only_dataclasses.py](flax/linen/kw_only_dataclasses.py)
- [pyproject.toml](pyproject.toml)
- [tests/download_dataset_metadata.sh](tests/download_dataset_metadata.sh)
- [tests/linen/kw_only_dataclasses_test.py](tests/linen/kw_only_dataclasses_test.py)
- [tests/run_all_tests.sh](tests/run_all_tests.sh)

</details>



This page covers the development infrastructure, build system, testing framework, benchmarks, native extensions, and repository governance supporting the Flax neural network library. 

This is a parent page providing a high-level overview of development processes. For detailed documentation, please refer to the child pages:
- [Build Configuration and Dependencies](#7.1) — Project configuration (`pyproject.toml`), dependency management with `uv`, and publishing workflows.
- [Testing Infrastructure](#7.2) — Test organization (`tests/`), test runner execution (`tests/run_all_tests.sh`), CI workflows, and pre-commit hooks.
- [Benchmarks and flaxlib Native Extension](#7.3) — Performance benchmarks (`benchmarks/`) and the C++/pybind acceleration library (`flaxlib_src`).
- [Repository Analytics and Governance](#7.4) — Analytics scripts, issue/PR templates, and the FLIP design-proposal process.

Sources: [pyproject.toml:1-38](), [tests/run_all_tests.sh:1-159](), [.github/workflows/flax_test.yml:1-165]()

## Development Infrastructure and Build System

Flax uses a modern Python packaging stack configured via `pyproject.toml` [pyproject.toml:1-38]() and dependency resolution handled by `uv` [.github/workflows/flax_test.yml:73-78](). The build backend relies on `setuptools` combined with `setuptools-scm` for dynamic versioning [pyproject.toml:1-34]().

### Build System and Configuration Mapping

```mermaid
graph TB
    subgraph "Code Entity Space"
        PyProj[""pyproject.toml""]
        SetuptoolsMeta[""setuptools.build_meta""]
        TestScript[""tests/run_all_tests.sh""]
        CIWorkflow[".github/workflows/flax_test.yml"]
    end

    subgraph "Natural Language Space"
        BuildSystem["Build & Packaging Configuration"]
        DepManagement["Dependency Resolution (uv)"]
        TestOrchestration["Test Orchestration"]
        CIService["Continuous Integration"]
    end

    BuildSystem --> PyProj
    BuildSystem --> SetuptoolsMeta
    DepManagement --> PyProj
    TestOrchestration --> TestScript
    CIService --> CIWorkflow
```

Sources: [pyproject.toml:1-38](), [tests/run_all_tests.sh:1-50](), [.github/workflows/flax_test.yml:1-25]()

For comprehensive details on pyproject options, optional dependency groups (testing, docs, dev), and tool configurations, see [Build Configuration and Dependencies](#7.1).

## Testing Infrastructure and CI/CD

Testing in Flax is coordinated by the test runner script `tests/run_all_tests.sh` [tests/run_all_tests.sh:1-50](), which manages doctests, unit tests via `pytest`, and static type checking through `mypy` and `pytype` [tests/run_all_tests.sh:87-156](). Continuous integration is enforced using GitHub Actions workflows `.github/workflows/flax_test.yml` [.github/workflows/flax_test.yml:1-20]().

### Testing and CI Architecture Mapping

```mermaid
graph TB
    subgraph "Code Entity Space"
        RunScript[""tests/run_all_tests.sh""]
        Workflow["".github/workflows/flax_test.yml""]
        PytestConfig[""tool.pytest.ini_options""]
        KwOnlyTest[""tests/linen/kw_only_dataclasses_test.py""]
    end

    subgraph "Natural Language Space"
        TestRunner["Test Runner Script"]
        CIAction["GitHub Actions Pipeline"]
        TestOptions["Pytest Configuration"]
        UnitTesting["Unit & Dataclass Tests"]
    end

    TestRunner --> RunScript
    CIAction --> Workflow
    TestOptions --> PytestConfig
    UnitTesting --> KwOnlyTest
```

Sources: [tests/run_all_tests.sh:1-159](), [.github/workflows/flax_test.yml:83-134](), [pyproject.toml:158-194](), [tests/linen/kw_only_dataclasses_test.py:25-47]()

For details on test organization, test execution flags, coverage reports, and pre-commit hooks, see [Testing Infrastructure](#7.2).

## Benchmarks and flaxlib Native Extension

Flax includes dedicated performance benchmarking utilities under the `benchmarks/` directory to measure graph overhead, training iterations, and tracing speeds. Additionally, `flaxlib_src` provides a C++ and pybind-based acceleration library designed to optimize NNX graph operations and state manipulation.

For details on graph benchmarks, training throughput tests, and the `flaxlib` extension compilation, see [Benchmarks and flaxlib Native Extension](#7.3).

Sources: [pyproject.toml:100-103]()

## Repository Analytics and Governance

To maintain code health and structured contributions, Flax utilizes GitHub issue and pull request templates (such as `.github/pull_request_template.md`), automated analytics scripts, and the Flax Improvement Proposal (FLIP) governance framework.

For details on contribution guidelines, pull request limits, analytics scripts, and governance workflows, see [Repository Analytics and Governance](#7.4).

Sources: [.github/pull_request_template.md:1-25](), [contributing.md:1-3]()

---

# Page: Build Configuration and Dependencies

# Build Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/flax_publish.yml](.github/workflows/flax_publish.yml)
- [.github/workflows/flax_test.yml](.github/workflows/flax_test.yml)
- [.github/workflows/flaxlib_publish.yml](.github/workflows/flaxlib_publish.yml)
- [flax/linen/kw_only_dataclasses.py](flax/linen/kw_only_dataclasses.py)
- [pyproject.toml](pyproject.toml)
- [tests/download_dataset_metadata.sh](tests/download_dataset_metadata.sh)
- [tests/linen/kw_only_dataclasses_test.py](tests/linen/kw_only_dataclasses_test.py)
- [tests/run_all_tests.sh](tests/run_all_tests.sh)

</details>



## Purpose and Scope

This page documents the build configuration, dependency management, tool settings, and publishing workflows for the Flax codebase. It covers the structure of `pyproject.toml`, the usage of `uv` for fast dependency resolution and synchronization, optional dependency groups (`testing`, `docs`, `dev`), static analysis and test configurations, and the CI/CD release pipelines defined in GitHub Actions (`.github/workflows/flax_publish.yml` and `.github/workflows/flaxlib_publish.yml`).

Sources: [pyproject.toml:1-250](), [.github/workflows/flax_publish.yml:1-69]()

---

## Build System and `pyproject.toml` Configuration

Flax uses a modern packaging setup defined in [pyproject.toml:1-35](), leveraging `setuptools` as the build backend (`setuptools.build_manager`) alongside `setuptools-scm` for dynamic versioning derived from Git tags. The project targets Python `>=3.12` [pyproject.toml:7]().

The core runtime dependencies are defined in [pyproject.toml:13-25](), ensuring compatibility with modern JAX, NumPy, optimization primitives, and serialization backends.

```mermaid
graph TD
    subgraph "Natural Language Space: Build Infrastructure"
        PyProject["Project Manifest [pyproject.toml:1-35]"]
        BuildSys["Build Backend [setuptools.build_meta]"]
        VersionSCM["Versioning [setuptools-scm]"]
    end

    subgraph "Code Entity Space: Package Metadata & Core Deps"
        FlaxName["Package Name [pyproject.toml:6]"]
        PyReq["Python Requirement [pyproject.toml:7]"]
        CoreDeps["Core Dependencies [pyproject.toml:13-25]"]
        VersionAttr["Version Attribute [pyproject.toml:110]"]
    end

    PyProject --> BuildSys
    PyProject --> VersionSCM
    BuildSys --> FlaxName
    PyReq --> CoreDeps
    VersionSCM --> VersionAttr
```

*Diagram 1: Mapping the build configuration manifest `pyproject.toml` to package metadata and core dependencies.*

Sources: [pyproject.toml:1-35]()

---

## Dependency Management with `uv`

Dependency synchronization and installation across local development and GitHub Actions CI pipelines (`.github/workflows/flax_test.yml`) are managed using Astral's `uv` tool. 

In the CI workflow [.github/workflows/flax_test.yml:73-78](), `uv` is set up via the official action and used to synchronize standalone and optional dependencies:
- Standalone synchronization: `uv sync` [.github/workflows/flax_test.yml:78]()
- Full testing/docs environment synchronization: `uv sync --extra testing --extra docs` [.github/workflows/flax_test.yml:113]()
- Fast package installation: `uv pip install -U jax jaxlib` [.github/workflows/flax_test.yml:117]()
- Isolated execution: `uv run --no-sync` [tests/run_all_tests.sh:1-159]()

```mermaid
graph LR
    subgraph "Natural Language Space: CI Pipeline Setup"
        CIWorkflow["GitHub Actions Workflow [.github/workflows/flax_test.yml:73-78]"]
        TestRunner["Test Runner [tests/run_all_tests.sh:1-160]"]
    end

    subgraph "Code Entity Space: uv Execution Commands"
        SetupUV["Setup uv Action [.github/workflows/flax_test.yml:73-75]"]
        UVSync["Sync Environment [uv sync]"]
        UVPip["Install JAX [uv pip install]"]
        UVRun["Execute Test Script [uv run tests/run_all_tests.sh]"]
    end

    CIWorkflow --> SetupUV
    SetupUV --> UVSync
    UVSync --> UVPip
    UVPip --> TestRunner
    TestRunner --> UVRun
```

*Diagram 2: Integration of `uv` workflow execution between GitHub Actions and test scripts.*

Sources: [.github/workflows/flax_test.yml:73-134](), [tests/run_all_tests.sh:1-159]()

---

## Optional Dependency Groups

Optional dependencies are specified in [pyproject.toml:36-103]() under `[project.optional-dependencies]`. They are categorized into three distinct groups:

1. **`testing`** ([pyproject.toml:37-71]()): Includes testing frameworks (`pytest`, `pytest-cov`, `pytest-xdist`, `pytest-custom_exit_code`), type checkers (`mypy`, `pytype`, `jaxtyping`), reinforcement learning environments (`gymnasium[atari]`, `ale-py`), dataset pipelines (`grain`, `tensorflow_datasets`), and machine learning libraries (`torch`, `tensorflow`, `clu`, `jraph`, `ml-collections`).
2. **`docs`** ([pyproject.toml:72-98]()): Contains documentation generation dependencies (`sphinx==6.2.1`, `sphinx-book-theme`, `myst_nb`, `jupytext`, `dm-haiku`, `kagglehub`, `ipywidgets`, `orbax-export`).
3. **`dev`** ([pyproject.toml:99-103]()): Houses development utilities such as `nanobind`, `pre-commit`, and `scikit-build-core`.

Sources: [pyproject.toml:36-103]()

---

## Tool Configurations and Code Quality Frameworks

Flax configures several static analysis, formatting, and testing tools inside `pyproject.toml`.

- **Mypy Type Checking** ([pyproject.toml:126-157]()): Configured with `show_error_codes = true`, `no_implicit_optional = true`, and ignore overrides for third-party libraries and `flax.nnx.examples`.
- **Pytype Type Checking** ([pyproject.toml:121-124]()): Disables `pyi-error` for root initialization files.
- **Pytest Options** ([pyproject.toml:158-194]()): Defines strict warning filters (`filterwarnings = ["error", ...]`) to catch deprecation warnings from JAX, NumPy, and internal legacy modules.
- **Yapf Formatting** ([pyproject.toml:118-120]()).

Sources: [pyproject.toml:118-194]()

---

## Publishing Workflows

Package distribution and publishing are automated through GitHub Actions workflows:

1. **Flax Package Publishing** ([.github/workflows/flax_publish.yml:1-69]()): Triggered on GitHub releases (`types: [published]`). It builds sdist and wheel distributions using `pipx run build` [.github/workflows/flax_publish.yml:17]() and uploads them to PyPI using trusted publishing (`pypa/gh-action-pypi-publish`) [.github/workflows/flax_publish.yml:43-44](), followed by a Discord webhook notification [.github/workflows/flax_publish.yml:65-69]().
2. **Flaxlib C++ Extension Publishing** ([.github/workflows/flaxlib_publish.yml:1-94]()): Builds multi-platform binary wheels (`ubuntu-latest`, `windows-latest`, `macos-13`, `macos-14`) via `cibuildwheel` and Rust toolchains [.github/workflows/flaxlib_publish.yml:19-47](), and publishes them to PyPI via `twine` [.github/workflows/flaxlib_publish.yml:94]().

Sources: [.github/workflows/flax_publish.yml:1-69](), [.github/workflows/flaxlib_publish.yml:1-94]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/flax_test.yml](.github/workflows/flax_test.yml)
- [.github/workflows/jax_nightly.yml](.github/workflows/jax_nightly.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs_nnx/README.md](docs_nnx/README.md)
- [examples/imagenet/imagenet.ipynb](examples/imagenet/imagenet.ipynb)
- [examples/ogbg_molpcba/README.md](examples/ogbg_molpcba/README.md)
- [examples/ogbg_molpcba/ogbg_molpcba.ipynb](examples/ogbg_molpcba/ogbg_molpcba.ipynb)
- [examples/seq2seq/README.md](examples/seq2seq/README.md)
- [examples/seq2seq/seq2seq.ipynb](examples/seq2seq/seq2seq.ipynb)
- [examples/sst2/sst2.ipynb](examples/sst2/sst2.ipynb)
- [flax/linen/kw_only_dataclasses.py](flax/linen/kw_only_dataclasses.py)
- [pyproject.toml](pyproject.toml)
- [tests/colab_tpu_jax_version.ipynb](tests/colab_tpu_jax_version.ipynb)
- [tests/core/design/core_attention_test.py](tests/core/design/core_attention_test.py)
- [tests/core/design/core_auto_encoder_test.py](tests/core/design/core_auto_encoder_test.py)
- [tests/core/design/core_big_resnets_test.py](tests/core/design/core_big_resnets_test.py)
- [tests/core/design/core_custom_vjp_test.py](tests/core/design/core_custom_vjp_test.py)
- [tests/core/design/core_dense_test.py](tests/core/design/core_dense_test.py)
- [tests/core/design/core_flow_test.py](tests/core/design/core_flow_test.py)
- [tests/core/design/core_resnet_test.py](tests/core/design/core_resnet_test.py)
- [tests/core/design/core_scan_test.py](tests/core/design/core_scan_test.py)
- [tests/core/design/core_vmap_test.py](tests/core/design/core_vmap_test.py)
- [tests/download_dataset_metadata.sh](tests/download_dataset_metadata.sh)
- [tests/import_test.ipynb](tests/import_test.ipynb)
- [tests/linen/kw_only_dataclasses_test.py](tests/linen/kw_only_dataclasses_test.py)
- [tests/run_all_tests.sh](tests/run_all_tests.sh)

</details>



## Purpose and Scope

This document describes Flax's testing infrastructure, including test organization (`tests/`, `tests/core/design`), execution scripts (`tests/run_all_tests.sh`), CI/CD pipelines (`.github/workflows/flax_test.yml`, `.github/workflows/jax_nightly.yml`), pre-commit hooks (`.pre-commit-config.yaml`), and configuration (`pyproject.toml`). For information about build configuration and dependencies, see [Build Configuration and Dependencies](#7.1). For information about examples that include tests, see [Example Training Loops](#6).

## Test Organization

Flax's testing infrastructure is organized into several layers across the repository:

| Component | Location | Purpose |
|-----------|----------|---------|
| Core Unit Tests | `tests/` | General library features and modules |
| Design & Core Tests | `tests/core/design/` | Advanced core design patterns (e.g., `core_resnet_test.py`, `core_attention_test.py`) |
| Docstring Tests | `flax/` modules | Inline documentation examples executed via pytest |
| Documentation Tests | `docs/`, `docs_nnx/` | Sphinx documentation code blocks and notebooks |
| Example Tests | `examples/*/` | End-to-end training verification |

```mermaid
graph TB
    subgraph "Test Organization Space"
        TestsDir["tests/"]
        CoreDesignDir["tests/core/design/"]
        FlaxCode["flax/"]
        DocsDir["docs/ & docs_nnx/"]
        ExamplesDir["examples/"]
    end

    subgraph "Code Entity Execution"
        RunScript["tests/run_all_tests.sh"]
        PytestRunner["pytest"]
        SphinxBuild["sphinx-build"]
    end

    TestsDir --> PytestRunner
    CoreDesignDir --> PytestRunner
    FlaxCode --> SphinxBuild
    DocsDir --> SphinxBuild
    ExamplesDir --> PytestRunner

    RunScript --> PytestRunner
    RunScript --> SphinxBuild
```

**Sources:** [tests/run_all_tests.sh:1-159](), [pyproject.toml:158-209]()

## Test Execution Script (`run_all_tests.sh`)

The main test runner script is `tests/run_all_tests.sh`, which orchestrates doctests, unit tests, type checkers (`pytype`, `mypy`), and example validation.

### Script Architecture & Execution Flow

```mermaid
graph LR
    Script["tests/run_all_tests.sh"]
    
    subgraph "CLI Flags"
        WithCov["--with-cov"]
        OnlyDoctest["--only-doctest"]
        OnlyPytest["--only-pytest"]
        OnlyPytype["--only-pytype"]
        OnlyMypy["--only-mypy"]
        UseVenv["--use-venv"]
    end
    
    subgraph "Execution Functions & Phases"
        DownloadMeta["tests/download_dataset_metadata.sh"]
        DoctestPhase["Sphinx & Doctest<br/>sphinx-build + pytest"]
        PytestPhase["Pytest Phase<br/>tests/ & examples/"]
        PytypePhase["Pytype Phase<br/>pytype flax/"]
        MypyPhase["Mypy Phase<br/>mypy flax/"]
    end
    
    WithCov --> PytestPhase
    OnlyDoctest --> DoctestPhase
    OnlyPytest --> PytestPhase
    OnlyPytype --> PytypePhase
    OnlyMypy --> MypyPhase
    
    Script --> DownloadMeta
    DownloadMeta --> DoctestPhase
    DoctestPhase --> PytestPhase
    PytestPhase --> PytypePhase
    PytypePhase --> MypyPhase
```

**Sources:** [tests/run_all_tests.sh:1-157](), [tests/download_dataset_metadata.sh:1-26]()

### Command-Line Options and Environment

The script supports selective test execution flags [tests/run_all_tests.sh:11-41]():
- `--with-cov`: Appends pytest coverage parameters (`--cov=flax --cov-report=xml --cov-report=term`).
- `--only-doctest`: Runs Sphinx doctests and docstring tests [tests/run_all_tests.sh:21-23]().
- `--only-pytest`: Executes `tests/` unit tests and example tests [tests/run_all_tests.sh:24-26]().
- `--only-pytype` / `--only-mypy`: Runs static type verification [tests/run_all_tests.sh:27-32]().
- `--use-venv`: Activates the cached virtual environment `.venv/bin/activate` [tests/run_all_tests.sh:33-35]().

Before running tests, the script exports key environment variables [tests/run_all_tests.sh:109-110]():
```bash
export JAX_NUMPY_RANK_PROMOTION=raise
export FLAX_PROFILE=1
```

**Sources:** [tests/run_all_tests.sh:11-110]()

## Pre-commit Hooks

Flax utilizes `pre-commit` to ensure code formatting, linting, and syntax validity before commits are finalized. The configuration is stored in `.pre-commit-config.yaml`.

```mermaid
graph TB
    subgraph "Pre-Commit Configuration (.pre-commit-config.yaml)"
        JupytextHook["jupytext<br/>id: jupytext"]
        FilesHook["pre-commit-hooks<br/>id: check-toml, trailing-whitespace"]
        NbstripoutHook["nbstripout<br/>id: nbstripout"]
        RuffHook["ruff<br/>id: ruff"]
        PyupgradeHook["pyupgrade<br/>id: pyupgrade"]
    end

    subgraph "Target Files"
        Notebooks["notebooks (.ipynb)"]
        TomlFiles["pyproject.toml"]
        PythonFiles["flax/**/*.py"]
    end

    Notebooks --> JupytextHook
    Notebooks --> NbstripoutHook
    TomlFiles --> FilesHook
    PythonFiles --> RuffHook
    PythonFiles --> PyupgradeHook
```

Key hooks configured in [.pre-commit-config.yaml:1-52]():
- `jupytext`: Synchronizes notebooks (`--sync`) [.pre-commit-config.yaml:11-15]().
- `check-toml` & `trailing-whitespace`: Validates TOML syntax and trims trailing whitespace [.pre-commit-config.yaml:21-26]().
- `nbstripout`: Strips execution outputs from notebooks outside `examples/` [.pre-commit-config.yaml:27-37]().
- `ruff`: Fast linter executed with `--fix --exit-non-zero-on-fix` [.pre-commit-config.yaml:38-44]().
- `pyupgrade`: Automatically upgrades syntax for Python 3.10+ [.pre-commit-config.yaml:48-52]().

**Sources:** [.pre-commit-config.yaml:1-52]()

## CI Workflows

Continuous Integration is managed via GitHub Actions workflows in `.github/workflows/flax_test.yml` and `.github/workflows/jax_nightly.yml`.

### Primary Test Workflow (`flax_test.yml`)

```mermaid
graph TB
    subgraph "CI Workflows Space (.github/workflows/flax_test.yml)"
        PreCommitJob["Job: pre-commit<br/>pre-commit run"]
        CommitCountJob["Job: commit-count<br/>Max 5 commits check"]
        TestImportJob["Job: test-import<br/>uv sync + import flax"]
        TestsJob["Job: tests<br/>Matrix: Python, JAX, Test Type"]
        Python314Job["Job: tests-python314<br/>Python 3.14 compatibility"]
    end

    subgraph "Actions Execution"
        RunScriptEntity["tests/run_all_tests.sh"]
        CodecovAction["codecov/codecov-action"]
        GitHubStatus["GitHub Status API"]
    end

    PreCommitJob --> TestsJob
    CommitCountJob --> TestsJob
    TestsJob --> RunScriptEntity
    TestsJob --> CodecovAction
    TestsJob --> GitHubStatus
```

**Sources:** [.github/workflows/flax_test.yml:1-185]()

### JAX Nightly Workflow (`jax_nightly.yml`)

The nightly workflow (`.github/workflows/jax_nightly.yml`) runs daily at 12:00 UTC (and can be triggered via `workflow_dispatch` or pull requests affecting the workflow file) to test Flax against the latest pre-release JAX builds [.github/workflows/jax_nightly.yml:1-16]():

- Installs dependencies via `uv sync --extra testing --extra docs` [.github/workflows/jax_nightly.yml:38-40]().
- Installs latest pre-release JAX/JAXlib from the OSS artifacts package repository [.github/workflows/jax_nightly.yml:41-43]():
  ```bash
  uv pip install -U --pre jax jaxlib -i https://us-python.pkg.dev/ml-oss-artifacts-published/jax/simple/
  ```
- Executes the test suite using `tests/run_all_tests.sh --only-pytest` [.github/workflows/jax_nightly.yml:44-47]().
- Automatically opens or notifies via `jayqi/failed-build-issue-action` if builds fail [.github/workflows/jax_nightly.yml:48-52]().

**Sources:** [.github/workflows/jax_nightly.yml:1-52]()

## Pytest and Coverage Configuration

Configured in `pyproject.toml`, pytest handles warning filters and strict test execution standards [pyproject.toml:158-209]():
```toml
[tool.pytest.ini_options]
filterwarnings = [
    "error",
    "ignore:No GPU/TPU found, falling back to CPU.*:UserWarning",
    # ...
]
```

Coverage report exclusions are defined under `[tool.coverage.report]` to omit abstract methods and `NotImplementedError` stubs [pyproject.toml:211-215]().

**Sources:** [pyproject.toml:158-215]()

---

# Page: Benchmarks and flaxlib Native Extension

# Benchmarks and flaxlib Native Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/nnx_graph_overhead.py](benchmarks/nnx_graph_overhead.py)
- [benchmarks/nnx_simple_training.py](benchmarks/nnx_simple_training.py)
- [benchmarks/nnx_state_traversal.py](benchmarks/nnx_state_traversal.py)
- [benchmarks/tracing/gemma.py](benchmarks/tracing/gemma.py)
- [benchmarks/tracing/imagenet.py](benchmarks/tracing/imagenet.py)
- [benchmarks/tracing/lm1b.py](benchmarks/tracing/lm1b.py)
- [benchmarks/tracing/mnist.py](benchmarks/tracing/mnist.py)
- [benchmarks/tracing/nlp_seq.py](benchmarks/tracing/nlp_seq.py)
- [benchmarks/tracing/ogbg_molpcba.py](benchmarks/tracing/ogbg_molpcba.py)
- [benchmarks/tracing/ppo.py](benchmarks/tracing/ppo.py)
- [benchmarks/tracing/seq2seq.py](benchmarks/tracing/seq2seq.py)
- [benchmarks/tracing/sst2.py](benchmarks/tracing/sst2.py)
- [benchmarks/tracing/tracing_benchmark.py](benchmarks/tracing/tracing_benchmark.py)
- [benchmarks/tracing/vae.py](benchmarks/tracing/vae.py)
- [flax/nnx/traversals.py](flax/nnx/traversals.py)
- [flaxlib_src/pyproject.toml](flaxlib_src/pyproject.toml)
- [flaxlib_src/src/flaxlib/__init__.py](flaxlib_src/src/flaxlib/__init__.py)
- [flaxlib_src/src/flaxlib/flaxlib_cpp.pyi](flaxlib_src/src/flaxlib/flaxlib_cpp.pyi)
- [flaxlib_src/src/lib.cc](flaxlib_src/src/lib.cc)

</details>



This page covers the benchmarking infrastructure located in `benchmarks/` and the high-performance C++/pybind acceleration library `flaxlib_src` designed for NNX graph operations in Flax.

---

## 1. Benchmarks Suite (`benchmarks/`)

The Flax benchmarking suite evaluates graph overhead, training performance, JAX tracing times, and lowering latencies across various model architectures (e.g., MLP, CNN, Transformers, VAE, PPO, Graph Neural Networks).

### 1.1 Graph Overhead and Execution Modes (`benchmarks/nnx_graph_overhead.py`)

To measure the runtime overhead introduced by different execution strategies in NNX, `[benchmarks/nnx_graph_overhead.py:15-169]()` benchmarks three modes:
- **`nnx`**: Standard NNX JIT compilation (`[benchmarks/nnx_graph_overhead.py:95-104]()`).
- **`jit_partial`**: Partial JIT compilation avoiding full graph reconstruction on every step (`[benchmarks/nnx_graph_overhead.py:120-130]()`).
- **`jax`**: Pure JAX function execution using `nnx.split()` and `nnx.merge()` explicitly (`[benchmarks/nnx_graph_overhead.py:149-165]()`).

```mermaid
graph TD
    A["nnx_graph_overhead.py main()"] -->|Mode: nnx| B["step_nnx() with @nnx.jit"]
    A -->|Mode: jit_partial| C["step_partial_jit()"]
    A -->|Mode: jax| D["step_jax() with Split/State"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `[benchmarks/nnx_graph_overhead.py:15-169]()`

### 1.2 Simple Training & Profiling (`benchmarks/nnx_simple_training.py`)

`[benchmarks/nnx_simple_training.py:16-227]()` provides end-to-end training loop benchmarks over an MLP with synthetic data. It includes optional profiling integration via `cProfile` and `pstats` to diagnose performance bottlenecks in training steps (`train_step_nnx`, `train_step_fn`) and test evaluations (`test_step_nnx`).

```mermaid
graph TD
    A["dataset() Generator"] -->|Batches X, Y| B["train_step_nnx() / train_step_fn()"]
    B -->|Computes Loss & Grads| C["nnx.grad(loss_fn)"]
    C -->|Updates Weights| D["optimizer.update()"]
    B -->|Periodic Evaluation| E["test_step_nnx()"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `[benchmarks/nnx_simple_training.py:16-227]()`

### 1.3 Tracing and Lowering Benchmarks (`benchmarks/tracing/`)

The `benchmarks/tracing/` directory measures JAX tracing and HLO lowering performance across various benchmark modules using `google_benchmark`.

Shared utilities are implemented in `[benchmarks/tracing/tracing_benchmark.py:16-96]`:
- **`benchmark_tracing`**: Measures time taken by `apply_fn.trace(*args, **kwargs)` with cache clearing between iterations (`[benchmarks/tracing/tracing_benchmark.py:40-52]()`).
- **`benchmark_lowering`**: Measures time taken to lower a traced function into HLO via `traced.lower()` (`[benchmarks/tracing/tracing_benchmark.py:54-68]()`).
- **`run_single_example`**: Runs a single example for profiling or inspecting generated HLO text (`[benchmarks/tracing/tracing_benchmark.py:70-88]()`).

Supported benchmark examples include:
- `[benchmarks/tracing/ppo.py:16-131]()`: PPO reinforcement learning model benchmarks (`test_flax_ppo_trace`, `test_flax_ppo_lower`).
- `[benchmarks/tracing/vae.py:16-98]()`: Variational Autoencoder tracing benchmarks.
- `[benchmarks/tracing/ogbg_molpcba.py:1-211]()`: Graph Neural Network (OGBG-MolPCBA) benchmarks.
- `[benchmarks/tracing/lm1b.py:1-254]()`: LM1B Transformer language model benchmarks.
- `[benchmarks/tracing/gemma.py:1-258]()`: Gemma LLM model benchmarks.
- `[benchmarks/tracing/mnist.py:1-97]()`: MNIST CNN model benchmarks.
- `[benchmarks/tracing/nlp_seq.py:1-242]()`: NLP sequence tagging benchmarks.
- `[benchmarks/tracing/imagenet.py:1-255]()`: ResNet ImageNet training step benchmarks.

```mermaid
graph TD
    A["tracing_benchmark.run_benchmarks()"] -->|Executes| B["benchmark_tracing()"]
    A -->|Executes| C["benchmark_lowering()"]
    B -->|Calls apply_fn.trace| D["Example Modules\nppo.py, mnist.py, gemma.py, etc."]
    C -->|Calls traced.lower| D
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `[benchmarks/tracing/tracing_benchmark.py:16-96]`, `[benchmarks/tracing/ppo.py:114-128]()`, `[benchmarks/tracing/vae.py:81-95]()`

---

## 2. Flaxlib C++ Native Extension (`flaxlib_src/`)

`flaxlib_src` is the high-performance C++ extension library built to accelerate NNX graph traversal, state management, and tree operations.

### 2.1 Acceleration Layer Architecture (`flaxlib_src/src/lib.cc`)

The C++ core located in `[flaxlib_src/src/lib.cc:1-50]()` uses `pybind11` to expose high-speed graph operation primitives directly to Python. It optimizes recursive state flattening, reference tracking, and node mapping which would otherwise incur Python interpreter overhead during graph splits and merges.

```mermaid
graph TD
    A["Python NNX Graph API\nflax/nnx/"] -->|Invokes Bindings| B["Pybind11 Module\nflaxlib_src/src/lib.cc"]
    B -->|Executes C++ Routines| C["C++ Graph Traversal & State Manipulation"]
    C -->|Returns Flattened PyTrees| A
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `[flaxlib_src/src/lib.cc:1-50]()`

### 2.2 Pybind11 Integration and Python Interface (`flaxlib_src/src/flaxlib/`)

The Python package wrapping the compiled extension provides type stubs and initializers:
- **`flaxlib_src/src/flaxlib/__init__.py`**: Exposes the compiled C++ functions to the rest of the Flax library.
- **`flaxlib_src/src/flaxlib/flaxlib_cpp.pyi`**: Type annotation stub file defining the signatures of C++ acceleration routines for IDE integration and static type checking.

Sources: `[flaxlib_src/src/flaxlib/__init__.py:1-19]()`, `[flaxlib_src/src/flaxlib/flaxlib_cpp.pyi:1-30]()`

---

# Page: Repository Analytics and Governance

# Repository Analytics and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/analytics/README.md](.github/analytics/README.md)
- [.github/analytics/get_repo_metrics.py](.github/analytics/get_repo_metrics.py)
- [.github/analytics/issue_activity_since_date.gql](.github/analytics/issue_activity_since_date.gql)
- [.github/analytics/pr_data_query.gql](.github/analytics/pr_data_query.gql)
- [.github/analytics/requirements.txt](.github/analytics/requirements.txt)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [contributing.md](contributing.md)
- [docs/README.md](docs/README.md)
- [docs/flip/0000-template.md](docs/flip/0000-template.md)
- [docs/flip/1009-optimizer-api.md](docs/flip/1009-optimizer-api.md)
- [docs/flip/README.md](docs/flip/README.md)

</details>



## Purpose and Scope
This page documents the repository analytics infrastructure, issue and pull request governance mechanisms, the Flax Improvement Proposal (FLIP) design process, and documentation/contribution guidelines implemented in the Flax codebase. It details the scripts used to extract metrics from GitHub, the governance templates enforced on contributions, and the lifecycle of architectural changes.

---

## 1. Repository Analytics Infrastructure

The `.github/analytics/` directory contains tools designed to fetch and analyze repository metrics, including issue velocities, pull request lead times, and review cycles, utilizing the GitHub GraphQL API v4.

### GraphQL Queries and Python Scripting
The analytics runner relies on two primary GraphQL query definitions:
- `[.github/analytics/pr_data_query.gql:1-71]()`: Queries pull requests, tracking their state, author, merge timestamps, review nodes, and timeline items (`LABELED_EVENT`, `ASSIGNED_EVENT`, `MERGED_EVENT`, `READY_FOR_REVIEW_EVENT`, `CLOSED_EVENT`).
- `[.github/analytics/issue_activity_since_date.gql:1-60]`: Queries issues, tracking creation/closure times, label associations, and timeline items (`CONVERTED_TO_DISCUSSION_EVENT`, `ISSUE_COMMENT`, `CLOSED_EVENT`, `LABELED_EVENT`).

The execution logic is housed in `[.github/analytics/get_repo_metrics.py]()`, which implements pagination handling, template substitution, and data parsing.

```
Diagram: GitHub Analytics Data Flow
+-------------------------------------------------------------+
|              .github/analytics/get_repo_metrics.py          |
|  - load_query_from_file()                                   |
|  - send_query()                                             |
+-------------------------------------------------------------+
                               |
                               v (HTTP POST with Bearer Token)
+-------------------------------------------------------------+
|                GitHub GraphQL API v.4                       |
|  - Endpoint: https://api.github.com/graphql                 |
+-------------------------------------------------------------+
         |                                           |
         v                                           v
+-----------------------------+             +-------------------------------+
| .github/analytics/          |             | .github/analytics/            |
| pr_data_query.gql           |             | issue_activity_since_date.gql |
+-----------------------------+             +-------------------------------+
         |                                           |
         +-------------------+-----------------------+
                             |
                             v (JSON response payload parsed)
+-------------------------------------------------------------+
|             GithubGrabber and Metrics Processing            |
|  - get_all_responses()                                      |
|  - parse_single_query()                                     |
|  - _get_issues_features()                                   |
+-------------------------------------------------------------+
                             |
                             v (DataFrames & Matplotlib Plots)
                      [Pandas / Plots]
```
Sources: `[.github/analytics/get_repo_metrics.py:1-440]()`, `[.github/analytics/pr_data_query.gql:1-71]()`, `[.github/analytics/issue_activity_since_date.gql:1-60]()`

### Key Functions and Classes in Analytics
- `load_query_from_file(fname, repo_owner, repo_name)`: `[.github/analytics/get_repo_metrics.py:38-44]()` reads a `.gql` query template and replaces `_REPO_OWNER_` and `_REPO_NAME_`.
- `send_query(query, query_type, cursor)`: `[.github/analytics/get_repo_metrics.py:47-90]()` injects pagination cursors and executes HTTP POST requests against `https://api.github.com/graphql`.
- `get_all_responses(query, query_type)`: `[.github/analytics/get_repo_metrics.py:93-106]()` bypasses GitHub's GraphQL node limit by iteratively fetching pages until `total_count` is reached.
- `GithubGrabber`: `[.github/analytics/get_repo_metrics.py:129-169]()` initializes and executes the data retrieval pipeline for a target repository.

| Dependency Package | Role in Analytics | Cited File |
| :--- | :--- | :--- |
| `pandas` | Tabular data manipulation of issue/PR metrics | `[.github/analytics/requirements.txt:1-1]()` |
| `requests` | HTTP communication with GitHub GraphQL API | `[.github/analytics/requirements.txt:3-3]()` |
| `matplotlib` | Plotting historical velocity and trends | `[.github/analytics/requirements.txt:4-4]()` |
| `absl-py` | Command-line flag and application parsing | `[.github/analytics/requirements.txt:2-2]()` |

Sources: `[.github/analytics/get_repo_metrics.py:1-441]`, `[.github/analytics/requirements.txt:1-4]()`

---

## 2. Issue and Pull Request Governance

Repository governance relies on standardized templates to enforce bug report clarity and pull request validation checklists.

### Templates Structure
- **Bug Reports**: Enforced via `[.github/ISSUE_TEMPLATE/bug_report.md:1-31]()`, which mandates OS specifications, package versions (`flax`, `jax`, `jaxlib`), minimum reproducible examples (Colab links preferred), and error logs.
- **Pull Requests**: Enforced via `[.github/pull_request_template.md:1-25]()`, which requires linking an underlying issue and completing a pre-merge checklist.

```
Diagram: Pull Request Governance Lifecycle
+-------------------------------------------------------------+
|                  Contributor Submits PR                     |
|         (.github/pull_request_template.md)                  |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                     Pre-Merge Checklist                     |
|  - Fixes minor issue / docs vs code change                  |
|  - Discussed in GitHub Issue / Discussion                   |
|  - Adheres to docs/README.md guidelines                     |
|  - Includes high-coverage tests                             |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                  Maintainer Code Review                     |
|         (Approval & Automated CI Test Suite)                |
+-------------------------------------------------------------+
```
Sources: `[.github/ISSUE_TEMPLATE/bug_report.md:1-31]()`, `[.github/pull_request_template.md:1-25]()`

---

## 3. Flax Improvement Proposal (FLIP) Process

Major architectural additions, breaking API changes, or scope expansions require a design proposal known as a FLIP (`docs/flip/`).

### FLIP Lifecycle and Structure
1. **Initiation**: Create an issue on GitHub tagged with the `FLIP label` (`[docs/flip/README.md:23-32]()`).
2. **Proposal PR**: Submit a pull request containing a copy of `[docs/flip/0000-template.md:1-25]()` renamed to `%04d-{short-title}.md` matching the issue number (`[docs/flip/README.md:29-31]()`).
3. **Template Sections**:
   - `Summary`: One-paragraph overview (`[docs/flip/0000-template.md:7-10]()`).
   - `Motivation`: Target use cases and expected outcomes (`[docs/flip/0000-template.md:12-15]()`).
   - `Implementation`: Technical design (`[docs/flip/0000-template.md:17-20]()`).
   - `Discussion`: Summary of community and reviewer feedback (`[docs/flip/0000-template.md:22-25]()`).

Real-world examples, such as `[docs/flip/1009-optimizer-api.md:1-171]()`, document major migrations (e.g., transitioning from `flax.optim` to Optax).

Sources: `[docs/flip/README.md:1-32]()`, `[docs/flip/0000-template.md:1-25]()`, `[docs/flip/1009-optimizer-api.md:1-171]()`

---

## 4. Contribution Guidelines and Documentation Standards

Code documentation and contribution standards are maintained through Sphinx-compatible reStructuredText guidelines and inline doctests (`docs/README.md`).

### Documentation Rules
- **Docstrings**: Encouraged to be comprehensive, providing clear attribute definitions (`Attributes:`), argument listings (`Args:`), and inline code examples (`[docs/README.md:37-150]()`).
- **Doctest Validation**: Embedded code examples must follow standard Python doctest notation and are executed during CI builds via `make doctest` (`[docs/README.md:17-23]()`, `[docs/README.md:46-65]()`).
- **Cross-References**: Objects are cross-referenced using Sphinx roles, such as `:class:`flax.linen.Module`` or `:meth:`Module.apply() <flax.linen.Module.apply>`` (`[docs/README.md:77-101]()`).

Sources: `[docs/README.md:1-150]()`, `[contributing.md:1-3]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer_notes/module_lifecycle.rst](docs/developer_notes/module_lifecycle.rst)
- [docs/glossary.rst](docs/glossary.rst)
- [docs/guides/converting_and_upgrading/convert_pytorch_to_flax.rst](docs/guides/converting_and_upgrading/convert_pytorch_to_flax.rst)
- [docs/guides/flax_fundamentals/rng_guide.ipynb](docs/guides/flax_fundamentals/rng_guide.ipynb)
- [docs/guides/flax_fundamentals/rng_guide.md](docs/guides/flax_fundamentals/rng_guide.md)
- [docs/guides/flax_sharp_bits.ipynb](docs/guides/flax_sharp_bits.ipynb)
- [docs/guides/flax_sharp_bits.md](docs/guides/flax_sharp_bits.md)
- [docs_nnx/api_reference/flax.nnx/graph.rst](docs_nnx/api_reference/flax.nnx/graph.rst)
- [docs_nnx/guides/index.rst](docs_nnx/guides/index.rst)
- [docs_nnx/index.rst](docs_nnx/index.rst)
- [docs_nnx/key_concepts.ipynb](docs_nnx/key_concepts.ipynb)
- [docs_nnx/key_concepts.md](docs_nnx/key_concepts.md)
- [docs_nnx/migrating/nnx_010_to_nnx_011.rst](docs_nnx/migrating/nnx_010_to_nnx_011.rst)
- [docs_nnx/nnx_glossary.rst](docs_nnx/nnx_glossary.rst)
- [docs_nnx/why.rst](docs_nnx/why.rst)
- [flax/core/axes_scan.py](flax/core/axes_scan.py)
- [flax/core/lift.py](flax/core/lift.py)
- [flax/core/scope.py](flax/core/scope.py)
- [flax/errors.py](flax/errors.py)
- [flax/linen/module.py](flax/linen/module.py)
- [flax/linen/transforms.py](flax/linen/transforms.py)
- [flax/nnx/__init__.py](flax/nnx/__init__.py)
- [flax/nnx/graph.py](flax/nnx/graph.py)
- [flax/nnx/graphlib.py](flax/nnx/graphlib.py)
- [flax/nnx/helpers.py](flax/nnx/helpers.py)
- [flax/nnx/module.py](flax/nnx/module.py)
- [flax/nnx/pytreelib.py](flax/nnx/pytreelib.py)
- [flax/nnx/statelib.py](flax/nnx/statelib.py)
- [flax/nnx/variablelib.py](flax/nnx/variablelib.py)
- [tests/core/core_lift_test.py](tests/core/core_lift_test.py)
- [tests/core/core_scope_test.py](tests/core/core_scope_test.py)
- [tests/linen/linen_module_test.py](tests/linen/linen_module_test.py)
- [tests/linen/linen_transforms_test.py](tests/linen/linen_transforms_test.py)
- [tests/nnx/graph_utils_test.py](tests/nnx/graph_utils_test.py)
- [tests/nnx/helpers_test.py](tests/nnx/helpers_test.py)
- [tests/nnx/integration_test.py](tests/nnx/integration_test.py)
- [tests/nnx/module_test.py](tests/nnx/module_test.py)
- [tests/nnx/mutable_array_test.py](tests/nnx/mutable_array_test.py)
- [tests/nnx/partitioning_test.py](tests/nnx/partitioning_test.py)
- [tests/nnx/state_test.py](tests/nnx/state_test.py)
- [tests/nnx/variable_test.py](tests/nnx/variable_test.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural jargon, and core abstractions used across the Flax library. It bridges high-level neural network concepts with their concrete implementations in both the functional **Linen** API (`flax.linen`) and the object-oriented **NNX** API (`flax.nnx`), providing direct code pointers and technical explanations for each term.

---

## 1. Core Abstractions & Terminology

### Module
- **Definition**: The base building block for neural network layers and models in Flax. 
- **Linen (`flax/linen/module.py`)**: Inherits from `Module`, representing a purely declarative definition where parameters and states are managed externally via a functional `Scope`. Submodules and parameters are defined during execution or inside `setup()` [tests/linen/linen_module_test.py:217-222] and operated on via `@compact` [tests/linen/linen_module_test.py:69-73] or explicit setup.
- **NNX (`flax/nnx/module.py`)**: Inherits from `nnx.Module` (and Python's object model with reference semantics), where modules encapsulate both their Python state (variables, parameters, submodules) and methods directly, tracking mutations automatically.
- **Sources**: `flax/linen/module.py:1-246]`, `flax/nnx/__init__.py:50-52]()`

### Scope
- **Definition**: The central runtime context container in the functional **Linen** API (`flax/core/scope.py`). It manages hierarchical tree namespaces, variable collections (such as `params`), and pseudorandom number generator (PRNG) streams (`PRNGKey`). 
- **Implementation**: Scopes form a tree structure mirroring the module hierarchy. During `init` or `apply`, a `Scope` is passed down to submodules, tracking variable reads and writes inside JAX's functional core [flax/core/scope.py:1-60]().
- **Sources**: `flax/core/scope.py:1-60]()`

### Collection
- **Definition**: A named dictionary category within a Linen `Scope` or an NNX state split that groups variables by their semantic role (e.g., `params`, `batch_stats`, `intermediates`, `cache`).
- **Implementation**: Collections separate trainable weights from auxiliary state like batch normalization running statistics [tests/nnx/graph_utils_test.py:182-195] or intermediate activations. They can be selectively filtered during `apply` or transformation steps using collection filters [flax/core/scope.py:181-205]().
- **Sources**: `flax/core/scope.py:181-205]`, `flax/core/lift.py:134-170]()`

### GraphDef
- **Definition**: The static structural definition of an NNX graph (`flax/nnx/graphlib.py`), separating structure and metadata from dynamic runtime state (`State`).
- **Implementation**: Analogous to JAX's `jax.tree_util.PyTreeDef`, `GraphDef` stores node types, static attributes, and graph topology. When combined with a `State` object via `nnx.merge()`, it reconstructs the living object graph [tests/nnx/graph_utils_test.py:73-81]().
- **Sources**: `flax/nnx/__init__.py:31]`, `tests/nnx/graph_utils_test.py:43-71]()`

### State / GraphState / PureState
- **Definition**: The container holding all mutable and immutable dynamic leaf data (such as `Param`, `BatchStat`, and arrays) of an NNX model graph.
- **Implementation**: Extracted from an NNX module graph via `nnx.split()` [tests/nnx/graph_utils_test.py:186-187], `State` (or `GraphState`) maps paths or references to their array values, allowing functional transformations like `jax.jit` and `jax.grad` to operate over NNX models.
- **Sources**: `flax/nnx/__init__.py:32-33]`, `tests/nnx/graph_utils_test.py:186-195]()`

### FrozenDict
- **Definition**: An immutable dictionary implementation (`flax/core/frozen_dict.py`) used throughout Linen to store variable collections safely.
- **Implementation**: Inherits from mapping types and prevents in-place mutation, ensuring that JAX functional purity guarantees are maintained across module invocations. It can be temporarily unthawed using `unfreeze()` for internal manipulation before re-freezing.
- **Sources**: `flax/core/scope.py:56]`, `flax/core/lift.py:38()`

### Lifted Transform
- **Definition**: An extension of JAX transformations (`jax.jit`, `jax.vmap`, `jax.grad`, `jax.scan`) that natively understands Flax stateful constructs and PRNG key splitting [flax/linen/transforms.py:15-24].
- **Implementation**: Implemented via `_partial_pack` and scope re-entry mechanisms in `flax/core/lift.py` [flax/core/lift.py:125-157] and `flax/linen/transforms.py`, lifted transforms extract variable collections and RNG sequences from Linen modules, pass them into pure JAX transforms, and repack them upon return.
- **Sources**: `flax/linen/transforms.py:15-24]`, `flax/core/lift.py:125-215]()`

### Compact
- **Definition**: A decorator (`@compact`) in Linen (`flax/linen/module.py`) that allows defining variables and submodules inline within a method (such as `__call__`) rather than requiring a separate `setup()` method [tests/linen/linen_module_test.py:69-86].
- **Implementation**: Automatically intercepts parameter creation calls on first invocation and registers them under the module's scope path.
- **Sources**: `tests/linen/linen_module_test.py:49-86]()`

### Hijax
- **Definition**: An experimental JAX effect-handling and referencing mechanism (`jax.experimental.hijax` / `flax/nnx/variablelib.py`) utilized to support reference semantics in NNX.
- **Implementation**: Enables Python-native in-place mutation syntax (e.g., `self.count[...] += 1`) [tests/nnx/graph_utils_test.py:34-39] inside JAX transformations by intercepting operations on `Variable` refs.
- **Sources**: `flax/nnx/variablelib.py:32-34]`, `flax/nnx/variablelib.py:134-169]()`

### Filter
- **Definition**: A selection predicate (`CollectionFilter` in Linen, `flax.nnx.filterlib` in NNX) used to target specific variables, collections, or object types based on type, path, or tags [flax/core/scope.py:63-98].
- **Implementation**: Filters like `nnx.Param`, `nnx.BatchStat`, `PathContains`, or `OfType` determine which variables are modified, optimized, or sharded during functional splits and optimizer updates.
- **Sources**: `flax/core/scope.py:63-98]`, `flax/nnx/__init__.py:23-30]()`

### Logical Axis Rules
- **Definition**: Sharding rules (`flax/core/spmd.py`) mapping logical axis names (e.g., `('data', 'model')`) to physical JAX mesh axes for SPMD parallelism.
- **Implementation**: Used alongside `with_logical_constraint` or NNX partitioning helpers to distribute tensor computations across TPU/GPU device meshes.
- **Sources**: `flax/nnx/__init__.py:15]`, `flax/core/scope.py:28()`

### Partitioned
- **Definition**: A container descriptor used in SPMD contexts to couple arrays with their sharding metadata (`AxisMetadata`).
- **Implementation**: Ensures distributed array placements and sharding specifications are preserved across transforms and checkpoint serialization.
- **Sources**: `tests/linen/linen_transforms_test.py:28]()`

### TrainState
- **Definition**: A boilerplate reduction utility (`flax.training.train_state.py` / `nnx.TrainState`) combining optimization state, model parameters (or `GraphDef`/`State`), step count, and apply functions into a single PyTree.
- **Sources**: `flax/nnx/__init__.py:49]()`

### Orbax
- **Definition**: The standard checkpointing library utilized by Flax for saving and restoring complex model states, PyTrees, and distributed arrays asynchronously.
- **Sources**: Documentation layouts and training integration suites.

### Bridge
- **Definition**: The interoperability layer (`flax.nnx.bridge`) allowing cross-usage between the Linen and NNX APIs [flax/nnx/__init__.py:22()].
- **Implementation**: Provides wrappers such as `ToNNX` (wrapping a Linen module inside an NNX module) and `ToLinen` (wrapping an NNX module inside a Linen module), converting variable representations on the fly.
- **Sources**: `flax/nnx/__init__.py:22]()`

### Tree Mode vs Graph Mode
- **Definition**: Execution and representation modes for NNX objects (`flax/nnx/graphlib.py`).
- **Implementation**: **Tree mode** treats NNX objects as standard JAX PyTrees where variables are leaves, whereas **Graph mode** preserves reference sharing, cycles, and mutable container identities via explicit `GraphDef` and `State` splitting.
- **Sources**: `flax/nnx/__init__.py:86-87]()`

---

## 2. Natural Language to Code Entity Mappings

### Linen Architecture Mapping
The following diagram maps high-level Linen conceptual terms to their underlying code entities and modules:

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Model Definition"]
        B["Runtime State Context"]
        C["Immutable Storage"]
        D["Stateful Transformation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        E["flax.linen.module.Module"]
        F["flax.core.scope.Scope"]
        G["flax.core.frozen_dict.FrozenDict"]
        H["flax.core.lift and flax.linen.transforms"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    style NaturalLanguage fill=none,stroke=#000,stroke-width:2px
    style CodeSpace fill=none,stroke=#000,stroke-width:2px
```
**Sources:** `flax/linen/module.py:15-52]`, `flax/core/scope.py:15-57]`, `flax/core/lift.py:15-45]()`

### NNX Architecture Mapping
The following diagram maps high-level NNX conceptual terms to their underlying code entities and modules:

```mermaid
graph TD
    subgraph NLNNX["Natural Language Space"]
        J["Object-Oriented Module"]
        K["Topology Definition"]
        L["Variable State Storage"]
        M["Interoperability Wrapper"]
    end

    subgraph CodeNNX["Code Entity Space"]
        N["flax.nnx.module.Module"]
        O["flax.nnx.graphlib.GraphDef"]
        P["flax.nnx.graphlib.GraphState"]
        Q["flax.nnx.bridge.wrappers"]
    end

    J --> N
    K --> O
    L --> P
    M --> Q

    style NLNNX fill=none,stroke=#000,stroke-width:2px
    style CodeNNX fill=none,stroke=#000,stroke-width:2px
```
**Sources:** `flax/nnx/__init__.py:22-52]`, `flax/nnx/graphlib.py:1-21]()`