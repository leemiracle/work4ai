<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [thinc/__init__.py](thinc/__init__.py)
- [thinc/layers/strings2arrays.py](thinc/layers/strings2arrays.py)
- [thinc/tests/layers/test_basic_tagger.py](thinc/tests/layers/test_basic_tagger.py)
- [thinc/tests/layers/test_mnist.py](thinc/tests/layers/test_mnist.py)
- [thinc/tests/layers/test_with_debug.py](thinc/tests/layers/test_with_debug.py)
- [website/docs/_quickstart.json](website/docs/_quickstart.json)
- [website/docs/_tutorials.json](website/docs/_tutorials.json)
- [website/docs/_type_links.json](website/docs/_type_links.json)
- [website/docs/index.md](website/docs/index.md)
- [website/docs/install.md](website/docs/install.md)

</details>



This page describes what thinc is, its core design philosophy, and how its major subsystems are organized. It is intended as the entry point for the wiki. For detailed documentation of specific subsystems, follow the links to the relevant wiki pages.

---

## What Is Thinc

Thinc is a lightweight deep learning library built around a **functional, composition-based** model API. Rather than defining models by subclassing, every model in thinc is an instance of the single `Model` class (defined in [thinc/model.py]()), parameterized by its forward function, layers, parameters, and backend. This makes models easy to inspect, serialize, and compose without deep inheritance hierarchies.

Thinc is developed by [Explosion](https://explosion.ai) and is the engine underlying spaCy and Prodigy. Its design goals are:

- **Composition over inheritance**: models are assembled by combining functions and layer instances.
- **Type-checked interfaces**: custom array types and a `mypy` plugin catch shape and type mismatches at static analysis time.
- **Interoperability**: PyTorch, TensorFlow, and MXNet models can be wrapped and used as thinc layers via a shim interface.
- **Configurable**: a TOML-like config system with a function registry allows full model and hyperparameter specification from config files.
- **Hardware abstraction**: a backend (`Ops`) layer lets the same model code run on CPU or GPU.

Sources: [README.md:1-35](), [setup.cfg:1-10](), [website/docs/index.md:1-18]()

---

## The `thinc.api` Import Surface

All user-facing symbols are accessible through the single module `thinc.api` ([thinc/api.py]()). This is the only import path users need. Internal modules (`thinc.model`, `thinc.layers`, `thinc.backends`, etc.) are implementation detail and are re-exported from `thinc.api`.

The `thinc/__init__.py` module only exposes `registry` and `__version__` directly; everything else is in `thinc.api`.

Sources: [thinc/__init__.py:1-12](), [README.md:104-118]()

---

## Module Hierarchy

The table below maps each top-level thinc module to its role and the wiki page that documents it in detail.

| Module | File(s) | Role | Wiki Page |
|---|---|---|---|
| `thinc.api` | `thinc/api.py` | Unified import surface for all user code | — |
| `thinc.model` | `thinc/model.py` | The `Model` class; all models are instances of this | [3.1](#3.1) |
| `thinc.types` | `thinc/types.py` | Typed array aliases, `Ragged`, `Padded`, `ArgsKwargs` | [3.2](#3.2) |
| `thinc.layers` | `thinc/layers/` | 50+ layer implementations as factory functions | [6](#6) |
| `thinc.backends` | `thinc/backends/` | `Ops` base class; `NumpyOps`, `CupyOps` | [4](#4) |
| `thinc.config` | `thinc/config.py` | `registry` object, config parsing and validation | [5](#5) |
| `thinc.optimizers` | `thinc/optimizers.py` | `Adam`, `RAdam`, `SGD` optimizer factory functions | [7.1](#7.1) |
| `thinc.loss` | `thinc/loss.py` | `CategoricalCrossentropy`, `L2Distance`, etc. | [7.2](#7.2) |
| `thinc.schedules` | `thinc/schedules.py` | Learning rate schedule generators | [7.4](#7.4) |
| `thinc.shims` | `thinc/shims/` | Bridge interface to PyTorch, TensorFlow, MXNet | [8](#8) |
| `thinc.util` | `thinc/util.py` | Array predicates, tensor conversion, helpers | [9](#9) |
| `thinc.compat` | `thinc/compat.py` | Optional dependency detection (`has_torch`, etc.) | [2.3](#2.3) |

Sources: [README.md:104-118](), [thinc/__init__.py:1-12]()

---

## Top-Level Architecture

**Diagram: Module dependency graph anchored to code symbols**

```mermaid
graph TD
    UserCode["User Code"]
    api["thinc.api\nthinc/api.py"]

    model["thinc.model\nModel class"]
    layers["thinc.layers\n50+ layer factories"]
    backends["thinc.backends\nOps / NumpyOps / CupyOps"]
    config["thinc.config\nregistry + Config"]
    optimizers["thinc.optimizers\nAdam / RAdam / SGD"]
    loss["thinc.loss\nLoss subclasses"]
    schedules["thinc.schedules\nrate generators"]
    shims["thinc.shims\nPyTorchShim / TFShim / MXNetShim"]
    types["thinc.types\nFloatsXd / IntsXd / Ragged / Padded"]
    util["thinc.util\nhelper functions"]
    compat["thinc.compat\nhas_torch / has_tensorflow / has_cupy"]

    UserCode --> api
    api --> model
    api --> layers
    api --> backends
    api --> config
    api --> optimizers
    api --> loss
    api --> schedules
    api --> util

    model --> backends
    model --> types
    model --> shims
    layers --> model
    layers --> shims
    layers --> config
    optimizers --> config
    loss --> config
    schedules --> config
    backends --> compat
    util --> backends
```

Sources: [README.md:104-118](), [setup.cfg:38-52]()

---

## The `Model` Class

Every thinc model is an instance of `Model`, not a subclass. `Model` is generic over its input type and output type: `Model[InputType, OutputType]`. Its core lifecycle methods are:

| Method | Purpose |
|---|---|
| `Model.initialize(X, Y)` | Infer and set dimensions; allocate parameters |
| `Model.begin_update(X)` | Run forward pass; return `(output, backprop_fn)` |
| `Model.predict(X)` | Run forward pass only (no backprop allocation) |
| `Model.finish_update(optimizer)` | Apply accumulated gradients via optimizer |

Models carry named **parameters** (weight tensors), **dims** (integer dimension values), **attrs** (arbitrary metadata), and **layers** (child `Model` instances). They delegate all array operations to their `ops` attribute, which is an instance of an `Ops` backend.

For detailed documentation see [3.1](#3.1).

Sources: [README.md:106-119](), [thinc/tests/layers/test_mnist.py:91-123]()

---

## Functional Composition

Layers are ordinary Python functions that return a configured `Model` instance. Composition is done by calling combinator functions:

| Combinator | Operator shorthand | Effect |
|---|---|---|
| `chain(a, b, ...)` | `a >> b` | Sequential: output of `a` feeds into `b` |
| `concatenate(a, b, ...)` | `a \| b` | Parallel: concatenate outputs |
| `add(a, b, ...)` | — | Parallel: element-wise sum of outputs |
| `clone(layer, n)` | — | `n` copies of layer with independent weights |
| `residual(layer)` | — | Adds input to output of layer |

The `>>` and `|` shorthand operators are enabled by the `Model.define_operators` context manager.

**Diagram: Chain composition translated to Model graph**

```mermaid
graph LR
    Input["Input X"]
    HashEmbed["HashEmbed\nthinc/layers/hashembed.py"]
    ExpandWindow["expand_window\nthinc/layers/expand_window.py"]
    Relu1["Relu (1)\nthinc/layers/relu.py"]
    Relu2["Relu (2)\nthinc/layers/relu.py"]
    Softmax["Softmax\nthinc/layers/softmax.py"]
    Output["Output Yh"]

    Input --> HashEmbed --> ExpandWindow --> Relu1 --> Relu2 --> Softmax --> Output
```

Sources: [thinc/tests/layers/test_basic_tagger.py:26-35](), [website/docs/index.md:40-96]()

---

## Backend Abstraction

The `Ops` class ([thinc/backends/ops.py]()) defines the interface for all array operations. Concrete implementations are:

| Class | File | Hardware |
|---|---|---|
| `NumpyOps` | `thinc/backends/numpy_ops.pyx` | CPU, NumPy arrays, optional BLIS |
| `CupyOps` | `thinc/backends/cupy_ops.py` | GPU, CuPy arrays, cuBLAS |
| `AppleOps` | (external package `thinc-apple-ops`) | Apple Silicon, Accelerate framework |

The active backend is a process-wide singleton accessed via `get_current_ops()` and set via `set_current_ops()`. Models inherit the backend at construction time via `model.ops`.

For full backend documentation see [4](#4).

Sources: [README.md:116](), [setup.cfg:105-106]()

---

## Configuration and Registry

Thinc ships an integrated config system in [thinc/config.py]() built on top of the `confection` library. The `registry` object exposes named sub-registries:

| Sub-registry | Registered items |
|---|---|
| `registry.layers` | All layer factory functions (e.g. `"Linear.v1"`, `"HashEmbed.v1"`) |
| `registry.optimizers` | `"Adam.v1"`, `"RAdam.v1"`, `"SGD.v1"` |
| `registry.schedules` | `"warmup_linear.v1"`, `"compounding.v1"`, etc. |
| `registry.losses` | `"CategoricalCrossentropy.v1"`, etc. |
| `registry.initializers` | `"glorot_uniform_init.v1"`, etc. |

Config files use a TOML-like syntax where sections reference registered functions via `@registry_name`. For full documentation see [5](#5).

Sources: [thinc/layers/strings2arrays.py:14](), [README.md:99]()

---

## External Framework Integration

Thinc can wrap models from PyTorch, TensorFlow, and MXNet via a **shim** pattern. A shim ([thinc/shims/]()):

1. Holds the external model object.
2. Translates `ArgsKwargs` to the framework's native call convention.
3. Manages gradient flow across the framework boundary.
4. Handles serialization and device transfer.

The wrapper layer factories (`PyTorchWrapper`, `TensorFlowWrapper`, `MXNetWrapper`) in `thinc.layers` create a standard `Model` instance backed by the appropriate shim, making external models indistinguishable from native thinc layers for composition and training purposes.

**Diagram: Framework integration data flow**

```mermaid
graph TD
    chain_model["chain Model\n(thinc.layers.chain)"]
    native_layer["Native Thinc Layer\n(e.g. Linear)"]
    wrapper["PyTorchWrapper / TensorFlowWrapper\n(thinc.layers.pytorchwrapper)"]
    shim["PyTorchShim / TensorFlowShim\n(thinc.shims)"]
    ext_model["External Model\n(torch.nn.Module / keras.Model)"]
    ops["Ops backend\n(NumpyOps / CupyOps)"]

    chain_model --> native_layer
    chain_model --> wrapper
    wrapper --> shim
    shim --> ext_model
    native_layer --> ops
```

For detailed documentation see [8](#8).

Sources: [thinc/tests/layers/test_mnist.py:31-67](), [README.md:8-15](), [website/docs/index.md:42-49]()

---

## Runtime Dependencies

The mandatory runtime dependencies are declared in [setup.cfg:38-52]():

| Package | Purpose |
|---|---|
| `numpy` | Array operations on CPU |
| `blis` | Optimized BLAS for CPU GEMM |
| `murmurhash` | Hash functions for `HashEmbed` |
| `cymem`, `preshed` | Memory management (Cython utilities) |
| `srsly` | Serialization (msgpack/JSON) |
| `confection` | Config file parsing |
| `catalogue` | Function registry infrastructure |
| `pydantic` | Config schema validation |
| `packaging` | Version comparison utilities |
| `wasabi` | CLI output formatting |

Optional extras include CUDA variants (`cupy`), `torch`, `tensorflow`, `mxnet`, `thinc-apple-ops`, and `ml_datasets`. For installation details see [2.1](#2.1).

Sources: [setup.cfg:38-106](), [requirements.txt:1-16]()

---

## Python and Platform Support

- **Python**: 3.10–3.14 (`python_requires = >=3.10,<3.15` in [setup.cfg:29]())
- **Platforms**: Linux, macOS, Windows (including ARM variants)
- **Tested configurations**: see [2.4](#2.4) for the CI matrix

Sources: [setup.cfg:9-29](), [.github/workflows/tests.yml:58-65]()

---

