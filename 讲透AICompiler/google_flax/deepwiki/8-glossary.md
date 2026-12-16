<!-- source: DeepWiki mcp.deepwiki.com · repo google/flax · page 8 Glossary · fetched 2026-11-17 -->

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