<!-- source: DeepWiki mcp.deepwiki.com · repo google/flax · page 1 Overview · fetched 2026-11-17 -->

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

