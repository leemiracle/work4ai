<!-- source: DeepWiki mcp.deepwiki.com · repo google/flax · page 3 Flax NNX API · fetched 2026-11-17 -->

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

