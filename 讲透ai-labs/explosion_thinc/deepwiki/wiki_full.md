# Page: Overview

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

# Page: Installation and Build

# Installation and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [thinc/__init__.py](thinc/__init__.py)
- [thinc/compat.py](thinc/compat.py)
- [thinc/layers/strings2arrays.py](thinc/layers/strings2arrays.py)
- [thinc/tests/layers/test_basic_tagger.py](thinc/tests/layers/test_basic_tagger.py)
- [thinc/tests/layers/test_mnist.py](thinc/tests/layers/test_mnist.py)
- [thinc/tests/layers/test_with_debug.py](thinc/tests/layers/test_with_debug.py)

</details>



This page covers the complete installation and build process for `thinc`: standard package installation, optional extras, the Cython extension compilation pipeline, the runtime compatibility layer, and the CI/CD test matrix. For details on how individual subsystems behave once installed, see the [Core Architecture](#3) and [Backends](#4) pages.

---

## Installing thinc

### Python Version Requirement

`thinc` requires Python **3.10 through 3.14** (exclusive). This is enforced by:

```
python_requires = >=3.10,<3.15
```

[setup.cfg:29]()

### Standard Installation

Install from PyPI using pip:

```
pip install thinc
```

### Runtime Dependencies

All packages below are declared in `install_requires` and are installed automatically with `pip install thinc`.

| Package | Version Constraint | Role |
|---|---|---|
| `blis` | `>=1.3.0,<1.4.0` | Fast BLAS-like CPU linear algebra |
| `murmurhash` | `>=1.0.2,<1.1.0` | Hashing for feature extraction |
| `cymem` | `>=2.0.2,<2.1.0` | Cython memory pool |
| `preshed` | `>=3.0.2,<3.1.0` | Cython hash table |
| `wasabi` | `>=0.8.1,<1.2.0` | Logging utilities |
| `srsly` | `>=2.4.0,<3.1.0` | Serialization (JSON/msgpack) |
| `catalogue` | `>=2.0.4,<2.1.0` | Function registry |
| `confection` | `>=0.0.1,<1.1.0` | Config file parser |
| `numpy` | `>=1.21.0,<3.0.0` | Array operations |
| `pydantic` | `>=2.0.0,<3.0.0` | Config schema validation |
| `packaging` | `>=20.0` | Version parsing |
| `setuptools` | (any) | Runtime package utilities |

[setup.cfg:38-52]()

### Optional Extras

Optional dependencies are grouped by feature. Install them using `pip install thinc[<extra>]`.

**GPU (CUDA) extras** — install the appropriate `cupy` variant for your CUDA version:

| Extra | Package Installed |
|---|---|
| `cuda` | `cupy>=5.0.0b4` |
| `cuda80` … `cuda117` | CUDA-version-specific `cupy-cudaXX` builds |
| `cuda11x` | `cupy-cuda11x>=11.0.0` |
| `cuda12x` | `cupy-cuda12x>=11.5.0` |
| `cuda-autodetect` | `cupy-wheel>=11.0.0` (auto-detects CUDA version) |

**Framework extras:**

| Extra | Package Installed | Notes |
|---|---|---|
| `torch` | `torch>=1.6.0` | PyTorch integration |
| `tensorflow` | `tensorflow>=2.0.0,<2.6.0` | TensorFlow/Keras integration |
| `mxnet` | `mxnet>=1.5.1,<1.6.0` | MXNet/Gluon integration |
| `apple` | `thinc-apple-ops>=1.0.0,<2.0.0` | Apple Silicon (Metal) acceleration |
| `datasets` | `ml_datasets>=0.2.0,<0.3.0` | Example dataset loaders |

[setup.cfg:58-106]()

> **Note:** TensorFlow and MXNet integrations are deprecated and will be removed in Thinc v9. See [MXNet Integration](#8.3) and [TensorFlow Integration](#8.2) for details.

---

## Build System and Cython Extensions

`thinc` includes several performance-critical modules written in Cython (`.pyx` files) that must be compiled to native C++ extensions before use. The build is orchestrated by [setup.py]() and declared to the build backend via [pyproject.toml]().

### Build Backend Declaration

[pyproject.toml:1-11]()

```
[build-system]
requires = ["setuptools", "cython>=3.0,<4.0", "murmurhash>=...", ...]
build-backend = "setuptools.build_meta"
```

Build-time requirements (needed only when compiling from source) are:

| Package | Version |
|---|---|
| `setuptools` | any |
| `cython` | `>=3.0,<4.0` |
| `numpy` | `>=2.0.0,<3.0.0` |
| `cymem` | `>=2.0.2,<2.1.0` |
| `preshed` | `>=3.0.2,<3.1.0` |
| `murmurhash` | `>=1.0.2,<1.1.0` |
| `blis` | `>=1.3.0,<1.4.0` |

[setup.cfg:31-36]()

### Compiled Cython Modules

The `MOD_NAMES` list in [setup.py:18-25]() defines which `.pyx` files are compiled to native extensions:

| Module | Source File | Role |
|---|---|---|
| `thinc.backends.cblas` | `thinc/backends/cblas.pyx` | C-level BLAS interface |
| `thinc.backends.linalg` | `thinc/backends/linalg.pyx` | Linear algebra kernels |
| `thinc.backends.numpy_ops` | `thinc/backends/numpy_ops.pyx` | CPU backend operations |
| `thinc.extra.search` | `thinc/extra/search.pyx` | Beam search |
| `thinc.layers.sparselinear` | `thinc/layers/sparselinear.pyx` | Sparse linear layer |
| `thinc.layers.premap_ids` | `thinc/layers/premap_ids.pyx` | ID remapping layer |

All extensions are compiled as **C++** (not C), as specified by `language="c++"` in the `Extension` constructor [setup.py:83]().

### Compiler Options

Compiler flags are selected based on the detected compiler type at build time:

| Compiler | Compile flags | Link flags |
|---|---|---|
| `msvc` (Windows) | `/Ox /EHsc` | _(none)_ |
| Other (GCC/Clang) | `-O3 -Wno-strict-prototypes -Wno-unused-function -std=c++11` | _(none)_ |

[setup.py:26-36]()

### Cython Compiler Directives

The following Cython-level directives are applied globally to all compiled modules:

| Directive | Value | Effect |
|---|---|---|
| `language_level` | `3` | Use Python 3 semantics |
| `embedsignature` | `True` | Embed function signatures in docstrings |
| `annotation_typing` | `False` | Ignore Python type annotations in Cython |
| `profile` | `True` (Python < 3.12) | Enable profiling support |

[setup.py:30-35]()

### The `setup_package()` Pipeline

**Build pipeline diagram:**

```mermaid
flowchart TD
    A["python setup.py / pip build"] --> B["setup_package()"]
    B --> C{"argv[1] == 'clean'?"}
    C -- "Yes" --> D["clean(root/thinc)\ndelete .so and .cpp files"]
    C -- "No" --> E["Read version from thinc/about.py"]
    E --> F["Build include_dirs\n(numpy.get_include, sysconfig get_path)"]
    F --> G["Create Extension objects\nfor each name in MOD_NAMES\nlanguage=c++"]
    G --> H["cythonize(ext_modules)\nwith COMPILER_DIRECTIVES"]
    H --> I["setup(...)\ncmdclass=build_ext_subclass"]
    I --> J["build_ext_subclass.build_extensions()"]
    J --> K["build_ext_options.build_options()\nselect COMPILE_OPTIONS by compiler type"]
    K --> L["Compile each .pyx -> .cpp -> .so/.pyd"]
```

Sources: [setup.py:62-101]()

### The `build_ext_subclass` Mechanism

The actual compiler type is only known after `finalize_options()` runs. To work around this, `setup.py` defines two classes:

- `build_ext_options` — a mixin with `build_options()` that inspects `self.compiler.compiler_type` and assigns the correct flags from `COMPILE_OPTIONS` and `LINK_OPTIONS` to each extension.
- `build_ext_subclass` — inherits from both `build_ext` (setuptools) and `build_ext_options`. Its `build_extensions()` method calls `build_options()` first, then delegates to the standard `build_ext.build_extensions()`.

[setup.py:42-59]()

### The `clean()` Utility

Running `python setup.py clean` triggers `clean(root / "thinc")`, which walks the `thinc/` directory tree and deletes all `.so` and `.cpp` files generated during compilation.

[setup.py:62-66]()

### Package Data

Beyond compiled extensions, `setup()` bundles these file types with the installed package:

```
*.pyx  *.pxd  *.pxi  *.cu  *.hh
```

This ensures that `.pyx` source and CUDA kernel files are distributed with the sdist and available for downstream packages that may need to compile against thinc's Cython declarations.

[setup.py:96]()

---

## Compatibility Layer

`thinc/compat.py` is the single place where optional framework imports are attempted. All other modules import availability flags from here rather than attempting direct imports.

### Import Behavior Diagram

**`thinc/compat.py` — module-level conditional imports:**

```mermaid
flowchart TD
    compat["thinc/compat.py"]

    compat --> cupy_try["try: import cupy, cupy.cublas, cupyx"]
    cupy_try -- "success" --> cupy_set["has_cupy = True\ncupy_version = Version(...)\nhas_cupy_gpu = (getDeviceCount succeeds)"]
    cupy_try -- "ImportError/AttributeError" --> cupy_none["cupy = None\nhas_cupy = False\nhas_cupy_gpu = False"]

    compat --> torch_try["try: import torch, torch.utils.dlpack"]
    torch_try -- "success" --> torch_set["has_torch = True\nhas_torch_cuda_gpu = ...\nhas_torch_mps = ...\nhas_torch_amp = ..."]
    torch_try -- "ImportError" --> torch_none["torch = None\nhas_torch = False"]

    compat --> tf_note["tensorflow: NOT imported at module load\nhas_tensorflow = False\ntensorflow = None"]
    compat --> mx_note["mxnet: NOT imported at module load\nhas_mxnet = False\nmxnet = None"]

    compat --> gpu_flag["has_gpu = has_cupy_gpu OR has_torch_mps_gpu"]
```

Sources: [thinc/compat.py:1-113]()

### Exported Variables

| Variable | Type | Description |
|---|---|---|
| `cupy` | module or `None` | CuPy module if available |
| `cupyx` | module or `None` | CuPy extensions module |
| `has_cupy` | `bool` | CuPy importable |
| `has_cupy_gpu` | `bool` | CuPy importable and a CUDA device is reachable |
| `cupy_version` | `Version` | Parsed CuPy version |
| `cupy_from_dlpack` | callable or `None` | `cupy.from_dlpack` (v10+) or `cupy.fromDlpack` |
| `torch` | module or `None` | PyTorch module if available |
| `has_torch` | `bool` | PyTorch importable |
| `has_torch_cuda_gpu` | `bool` | CUDA GPU visible to PyTorch |
| `has_torch_mps` | `bool` | MPS backend built in PyTorch |
| `has_torch_mps_gpu` | `bool` | Apple Silicon GPU available |
| `has_torch_amp` | `bool` | Automatic mixed precision available |
| `torch_version` | `Version` | Parsed PyTorch version |
| `tensorflow` | module or `None` | Set only after `enable_tensorflow()` is called |
| `has_tensorflow` | `bool` | Set only after `enable_tensorflow()` is called |
| `has_tensorflow_gpu` | `bool` | Set only after `enable_tensorflow()` is called |
| `mxnet` | module or `None` | Set only after `enable_mxnet()` is called |
| `has_mxnet` | `bool` | Set only after `enable_mxnet()` is called |
| `has_gpu` | `bool` | `has_cupy_gpu or has_torch_mps_gpu` |
| `h5py` | module or `None` | h5py if available |
| `os_signpost` | module or `None` | macOS signpost profiling if available |

[thinc/compat.py:1-124]()

### Deferred Framework Imports: `enable_tensorflow()` and `enable_mxnet()`

TensorFlow and MXNet are **not** imported at module load time. They must be explicitly activated by calling:

- `enable_tensorflow()` — imports `tensorflow` and `tensorflow.experimental.dlpack`, sets `has_tensorflow` and `has_tensorflow_gpu`.
- `enable_mxnet()` — imports `mxnet`, sets `has_mxnet`.

Both functions emit a `DeprecationWarning` indicating that built-in TensorFlow and MXNet support will be removed in Thinc v9.

[thinc/compat.py:59-95]()

---

## CI/CD Pipeline

### Test Matrix (GitHub Actions)

The tests workflow [.github/workflows/tests.yml]() runs on every push to `main`/`v8.3.x` and on every pull request.

**Operating systems and Python versions tested:**

| OS | Python Versions |
|---|---|
| `ubuntu-latest` | 3.10, 3.11, 3.12, 3.13 |
| `ubuntu-24.04-arm` | 3.10, 3.11, 3.12, 3.13 |
| `macos-15-intel` | 3.10, 3.11, 3.12, 3.13 |
| `macos-latest` (Apple Silicon) | 3.10, 3.11, 3.12, 3.13 |
| `windows-latest` | 3.10, 3.11, 3.12, 3.13 |
| `windows-11-arm` | 3.11, 3.12, 3.13 (3.10 excluded) |

[.github/workflows/tests.yml:56-68]()

### Test Job Steps

Each matrix job follows this sequence:

```mermaid
flowchart TD
    A["Checkout repo"] --> B["Setup Python (matrix version)"]
    B --> C["pip install build pip wheel"]
    C --> D["python -m build\n(produces sdist + wheel)"]
    D --> E["Delete source directory thinc/\n(forces test against installed wheel)"]
    E --> F["pip uninstall all packages"]
    F --> G["pip install dist/*.whl"]
    G --> H["python -c 'import thinc'\n(smoke test)"]
    H --> I["pip install -r requirements.txt"]
    I --> J["pytest --pyargs thinc\n(tests without extras)"]
    J --> K["pytest --pyargs thinc\n-p thinc.tests.enable_tensorflow\n-p thinc.tests.enable_mxnet\n(tests with extras plugins)"]
    K --> L{"macOS + Python 3.10?"}
    L -- "Yes" --> M["pip install thinc-apple-ops\npytest --pyargs thinc_apple_ops\npytest --pyargs thinc"]
    L -- "No" --> N["Done"]
```

[.github/workflows/tests.yml:74-156]()

### Wheel Building with `cibuildwheel`

The `[tool.cibuildwheel]` section in [pyproject.toml:13-62]() configures automated wheel building:

| Setting | Value |
|---|---|
| `build` | `*` (all Python versions) |
| `skip` | `cp38*`, `cp39*`, `cp3??t-*` (free-threaded), `cp310-win_arm64` |
| `archs` | `native` |
| Linux repair | `auditwheel repair` |
| macOS repair | `delocate-wheel` |
| manylinux image | `manylinux2014` |
| musllinux image | `musllinux_1_2` |

[pyproject.toml:13-62]()

### Validation Job

A separate `validate` job runs linting and type checking on Python 3.10 / ubuntu-latest:

| Tool | Command |
|---|---|
| `black` | `python -m black thinc --check` |
| `isort` | `python -m isort thinc --check` |
| `flake8` | Checks `E901,E999,F821,F822,F823,W605` |
| `mypy` | `python -m mypy thinc --no-implicit-reexport` |

[.github/workflows/tests.yml:23-51]()

---

## Dependency and Build Relationships

The following diagram maps the full dependency structure from user installation through to compiled artifacts:

```mermaid
flowchart TD
    pip["pip install thinc"] --> wheel["Pre-built wheel\n(PyPI)"]
    pip --> source["Source build\n(setup.py + pyproject.toml)"]

    source --> cython["Cython>=3.0,<4.0"]
    source --> numpy_build["numpy>=2.0.0 (build)"]
    source --> blis_build["blis>=1.3.0 (build+runtime)"]
    source --> cymem_build["cymem>=2.0.2 (build+runtime)"]
    source --> preshed_build["preshed>=3.0.2 (build+runtime)"]
    source --> murmurhash_build["murmurhash>=1.0.2 (build+runtime)"]

    source --> ext["Compiled extensions\n(cblas, linalg, numpy_ops,\nsearch, sparselinear, premap_ids)"]
    cython --> ext

    wheel --> runtime["Runtime deps\n(blis, cymem, preshed, murmurhash,\nwasabi, srsly, catalogue, confection,\nnumpy, pydantic, packaging)"]

    wheel --> extras["Optional extras"]
    extras --> cuda_extras["cuda / cuda11x / cuda12x\n-> cupy-cudaXX"]
    extras --> torch_extras["torch -> torch>=1.6.0"]
    extras --> tf_extras["tensorflow -> tensorflow>=2.0.0,<2.6.0"]
    extras --> mx_extras["mxnet -> mxnet>=1.5.1,<1.6.0"]
    extras --> apple_extras["apple -> thinc-apple-ops>=1.0.0"]
    extras --> data_extras["datasets -> ml_datasets>=0.2.0"]

    runtime --> compat["thinc/compat.py\ndetects has_cupy, has_torch,\nhas_tensorflow, has_mxnet at runtime"]
    cuda_extras --> compat
    torch_extras --> compat
```

Sources: [setup.cfg:31-106](), [pyproject.toml:1-11](), [thinc/compat.py:1-113]()

---

# Page: Installing thinc

# Installing thinc

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [thinc/__init__.py](thinc/__init__.py)
- [thinc/layers/strings2arrays.py](thinc/layers/strings2arrays.py)
- [thinc/tests/layers/test_basic_tagger.py](thinc/tests/layers/test_basic_tagger.py)
- [thinc/tests/layers/test_mnist.py](thinc/tests/layers/test_mnist.py)
- [thinc/tests/layers/test_with_debug.py](thinc/tests/layers/test_with_debug.py)

</details>



This page covers the runtime requirements, pip installation commands, and optional extras groups for thinc. It is derived primarily from [setup.cfg]() and [pyproject.toml]().

For details on how Cython extensions are compiled from source, see [Build System and Cython Extensions](#2.2). For how optional framework availability is detected at runtime, see [Compatibility Layer](#2.3).

---

## Python Version Requirement

thinc requires Python **3.10 through 3.14** (exclusive upper bound). This is declared in [setup.cfg:29]() as:

```
python_requires = >=3.10,<3.15
```

Supported interpreter versions as listed in the package classifiers ([setup.cfg:19-23]()):

| Python Version | Supported |
|---|---|
| 3.10 | ✓ |
| 3.11 | ✓ |
| 3.12 | ✓ |
| 3.13 | ✓ |

Free-threaded builds (`cp3??t-*`) and `cp310-win_arm64` are explicitly excluded from the wheel build matrix ([pyproject.toml:15]()).

---

## Standard Installation

### pip

```
pip install thinc
```

### conda

```
conda install -c conda-forge thinc
```

---

## Runtime Dependencies

These packages are installed automatically with any standard `pip install thinc`. They are declared under `install_requires` in [setup.cfg:38-52]().

**Runtime dependency map:**

```mermaid
graph TD
    thinc["thinc"]

    blis["blis >=1.3.0,<1.4.0"]
    murmurhash["murmurhash >=1.0.2,<1.1.0"]
    cymem["cymem >=2.0.2,<2.1.0"]
    preshed["preshed >=3.0.2,<3.1.0"]
    wasabi["wasabi >=0.8.1,<1.2.0"]
    srsly["srsly >=2.4.0,<3.1.0"]
    catalogue["catalogue >=2.0.4,<2.1.0"]
    confection["confection >=0.0.1,<1.1.0"]
    numpy["numpy >=1.21.0,<3.0.0"]
    pydantic["pydantic >=2.0.0,<3.0.0"]
    packaging["packaging >=20.0"]
    setuptools["setuptools"]

    thinc --> blis
    thinc --> murmurhash
    thinc --> cymem
    thinc --> preshed
    thinc --> wasabi
    thinc --> srsly
    thinc --> catalogue
    thinc --> confection
    thinc --> numpy
    thinc --> pydantic
    thinc --> packaging
    thinc --> setuptools
```

Sources: [setup.cfg:38-52]()

| Package | Version Range | Role |
|---|---|---|
| `blis` | `>=1.3.0,<1.4.0` | CPU BLAS kernels (GEMM) |
| `murmurhash` | `>=1.0.2,<1.1.0` | Hash functions for embeddings |
| `cymem` | `>=2.0.2,<2.1.0` | Cython memory pool |
| `preshed` | `>=3.0.2,<3.1.0` | Pre-allocated hash table |
| `wasabi` | `>=0.8.1,<1.2.0` | Logging/output utilities |
| `srsly` | `>=2.4.0,<3.1.0` | Serialization (JSON, msgpack) |
| `catalogue` | `>=2.0.4,<2.1.0` | Function registry backend |
| `confection` | `>=0.0.1,<1.1.0` | Config file parsing |
| `numpy` | `>=1.21.0,<3.0.0` | Array operations (CPU) |
| `pydantic` | `>=2.0.0,<3.0.0` | Config schema validation |
| `packaging` | `>=20.0` | Version parsing utilities |
| `setuptools` | (any) | Build metadata at runtime |

Sources: [setup.cfg:38-52]()

---

## Optional Extras

Optional dependency groups are declared under `[options.extras_require]` in [setup.cfg:58-106](). They are installed with the `pip install thinc[<extra>]` syntax.

**Extras dependency map:**

```mermaid
graph LR
    thinc["thinc"]

    cuda["cuda\ncupy >=5.0.0b4"]
    cuda11x["cuda11x\ncupy-cuda11x >=11.0.0"]
    cuda12x["cuda12x\ncupy-cuda12x >=11.5.0"]
    autodetect["cuda-autodetect\ncupy-wheel >=11.0.0"]
    torch["torch\ntorch >=1.6.0"]
    tensorflow["tensorflow\ntensorflow >=2.0.0,<2.6.0"]
    mxnet["mxnet\nmxnet >=1.5.1,<1.6.0"]
    apple["apple\nthinc-apple-ops >=1.0.0,<2.0.0"]
    datasets["datasets\nml_datasets >=0.2.0,<0.3.0"]

    thinc --> cuda
    thinc --> cuda11x
    thinc --> cuda12x
    thinc --> autodetect
    thinc --> torch
    thinc --> tensorflow
    thinc --> mxnet
    thinc --> apple
    thinc --> datasets
```

Sources: [setup.cfg:58-106]()

### CUDA / GPU Extras

thinc's GPU backend (`CupyOps`) requires a CuPy build that matches your installed CUDA toolkit version. Multiple version-pinned extras are provided.

| Extra | Package Installed | CUDA Version |
|---|---|---|
| `cuda` | `cupy>=5.0.0b4` | Generic (pre-built wheel) |
| `cuda80` | `cupy-cuda80>=5.0.0b4` | CUDA 8.0 |
| `cuda90` | `cupy-cuda90>=5.0.0b4` | CUDA 9.0 |
| `cuda91` | `cupy-cuda91>=5.0.0b4` | CUDA 9.1 |
| `cuda92` | `cupy-cuda92>=5.0.0b4` | CUDA 9.2 |
| `cuda100` | `cupy-cuda100>=5.0.0b4` | CUDA 10.0 |
| `cuda101` | `cupy-cuda101>=5.0.0b4` | CUDA 10.1 |
| `cuda102` | `cupy-cuda102>=5.0.0b4` | CUDA 10.2 |
| `cuda110` | `cupy-cuda110>=5.0.0b4` | CUDA 11.0 |
| `cuda111` | `cupy-cuda111>=5.0.0b4` | CUDA 11.1 |
| `cuda112` | `cupy-cuda112>=5.0.0b4` | CUDA 11.2 |
| `cuda113` | `cupy-cuda113>=5.0.0b4` | CUDA 11.3 |
| `cuda114` | `cupy-cuda114>=5.0.0b4` | CUDA 11.4 |
| `cuda115` | `cupy-cuda115>=5.0.0b4` | CUDA 11.5 |
| `cuda116` | `cupy-cuda116>=5.0.0b4` | CUDA 11.6 |
| `cuda117` | `cupy-cuda117>=5.0.0b4` | CUDA 11.7 |
| `cuda11x` | `cupy-cuda11x>=11.0.0` | CUDA 11.x (unified) |
| `cuda12x` | `cupy-cuda12x>=11.5.0` | CUDA 12.x (unified) |
| `cuda-autodetect` | `cupy-wheel>=11.0.0` | Auto-selects CuPy at install time |

Sources: [setup.cfg:59-96]()

For most users on CUDA 11.x or 12.x, the recommended extras are `cuda11x` or `cuda12x`. For automatic selection:

```
pip install thinc[cuda-autodetect]
```

### Framework Extras

These extras enable the shim-based wrappers for external deep learning frameworks. See [PyTorch Integration](#8.1), [TensorFlow Integration](#8.2), and [MXNet Integration](#8.3) for details on what these wrappers provide.

| Extra | Package Installed | Version Constraint |
|---|---|---|
| `torch` | `torch` | `>=1.6.0` |
| `tensorflow` | `tensorflow` | `>=2.0.0,<2.6.0` |
| `mxnet` | `mxnet` | `>=1.5.1,<1.6.0` |

```
pip install thinc[torch]
pip install thinc[tensorflow]
pip install thinc[mxnet]
```

Sources: [setup.cfg:99-104]()

### Apple Silicon Extra

The `apple` extra installs `thinc-apple-ops`, a separate package that provides an accelerated backend using Apple's Accelerate framework (replacing the default CPU BLAS path on Apple Silicon).

```
pip install thinc[apple]
```

| Extra | Package Installed | Version Constraint |
|---|---|---|
| `apple` | `thinc-apple-ops` | `>=1.0.0,<2.0.0` |

Sources: [setup.cfg:105-106]()

### Datasets Extra

The `datasets` extra installs `ml_datasets`, which provides access to benchmark datasets (e.g., MNIST, UD Ancora) used in example scripts and integration tests.

```
pip install thinc[datasets]
```

| Extra | Package Installed | Version Constraint |
|---|---|---|
| `datasets` | `ml_datasets` | `>=0.2.0,<0.3.0` |

Sources: [setup.cfg:97-98]()

---

## Combining Extras

Multiple extras can be combined in a single install command:

```
pip install thinc[cuda12x,torch,datasets]
```

---

## Build-Time Dependencies

When installing from source (sdist) rather than a pre-built wheel, additional packages must be present for Cython compilation. These are declared in [pyproject.toml:2-10]() and [setup.cfg:30-36]():

| Package | Version Range | Purpose |
|---|---|---|
| `setuptools` | (any) | Build backend |
| `cython` | `>=3.0,<4.0` | Compiles `.pyx` extensions |
| `numpy` | `>=2.0.0,<3.0.0` | C-API headers for Cython |
| `murmurhash` | `>=1.0.2,<1.1.0` | Cython `.pxd` headers |
| `cymem` | `>=2.0.2,<2.1.0` | Cython `.pxd` headers |
| `preshed` | `>=3.0.2,<3.1.0` | Cython `.pxd` headers |
| `blis` | `>=1.3.0,<1.4.0` | Cython `.pxd` headers |

The build process itself is documented in [Build System and Cython Extensions](#2.2).

Sources: [pyproject.toml:2-10](), [setup.cfg:30-36]()

---

## Extra-to-Backend Relationship

The following diagram maps each installation extra to the runtime component it unlocks inside the thinc module hierarchy.

```mermaid
graph TD
    subgraph "thinc.backends"
        NumpyOps["NumpyOps\n(always available)"]
        CupyOps["CupyOps\n(requires cupy)"]
        AppleOps["thinc_apple_ops.AppleOps\n(requires thinc-apple-ops)"]
    end

    subgraph "thinc.shims"
        PyTorchShim["PyTorchShim\n(requires torch)"]
        TensorFlowShim["TensorFlowShim\n(requires tensorflow)"]
        MXNetShim["MXNetShim\n(requires mxnet)"]
    end

    subgraph "thinc.compat"
        has_cupy["has_cupy"]
        has_torch["has_torch"]
        has_tensorflow["has_tensorflow"]
        has_mxnet["has_mxnet"]
    end

    subgraph "pip extras"
        ecuda["cuda / cuda11x / cuda12x\ncuda-autodetect"]
        etorch["torch"]
        etf["tensorflow"]
        emx["mxnet"]
        eapple["apple"]
    end

    ecuda --> CupyOps
    ecuda --> has_cupy
    etorch --> PyTorchShim
    etorch --> has_torch
    etf --> TensorFlowShim
    etf --> has_tensorflow
    emx --> MXNetShim
    emx --> has_mxnet
    eapple --> AppleOps
```

Sources: [setup.cfg:58-106](), [thinc/compat.py]()

---

# Page: Build System and Cython Extensions

# Build System and Cython Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmarks/mappers.py](examples/benchmarks/mappers.py)
- [setup.py](setup.py)
- [thinc/backends/cblas.pxd](thinc/backends/cblas.pxd)
- [thinc/backends/cblas.pyx](thinc/backends/cblas.pyx)
- [thinc/backends/linalg.pyx](thinc/backends/linalg.pyx)
- [thinc/compat.py](thinc/compat.py)
- [thinc/extra/search.pxd](thinc/extra/search.pxd)
- [thinc/extra/search.pyx](thinc/extra/search.pyx)
- [thinc/extra/tests/c_test_search.pyx](thinc/extra/tests/c_test_search.pyx)
- [thinc/layers/premap_ids.pyx](thinc/layers/premap_ids.pyx)
- [thinc/layers/sparselinear.pyx](thinc/layers/sparselinear.pyx)
- [thinc/tests/layers/test_mappers.py](thinc/tests/layers/test_mappers.py)

</details>



This page documents how thinc compiles its Cython extensions from source, covering `setup.py` in detail: the `setup_package()` pipeline, the modules compiled as C++ extensions, per-compiler flags, Cython compiler directives, the `build_ext_subclass` mechanism, and the `clean()` utility.

For information about runtime optional-dependency detection (CuPy, PyTorch, TensorFlow, MXNet), see [2.3](#2.3). For pip/conda installation without building from source, see [2.1](#2.1).

---

## Why Cython Extensions?

Several thinc subsystems require performance beyond what pure Python can deliver: BLAS-backed linear algebra, hashing-trick sparse operations, beam search with C-level state transitions, and fast integer ID remapping. These are implemented as `.pyx` Cython source files and compiled to C++ shared libraries at install time.

---

## The `setup_package()` Pipeline

The entry point is the `setup_package()` function in [setup.py:69-97](). It performs the following steps:

1. **Handle `clean` invocation** — if the first CLI argument is `clean`, delegate immediately to `clean()` and exit.
2. **Read version metadata** — executes `thinc/about.py` to populate the `about` dict.
3. **Collect include directories** — NumPy headers (`numpy.get_include()`) and the Python include path (`sysconfig.get_path("include")`).
4. **Build `Extension` objects** — one per name in `MOD_NAMES`, all compiled as C++.
5. **Cythonize** — calls `cythonize()` with `COMPILER_DIRECTIVES`.
6. **Invoke `setup()`** — passes extensions, the custom `build_ext_subclass` command, and package data globs.

**Build pipeline diagram**

```mermaid
flowchart TD
    A["python setup.py build_ext / pip install"] --> B["setup_package()"]
    B --> C{"sys.argv[1] == 'clean'?"}
    C -- "yes" --> D["clean(root/thinc)\ndelete *.so, *.cpp"]
    C -- "no" --> E["read thinc/about.py\nfor __version__"]
    E --> F["collect include_dirs\nnumpy.get_include()\nsysconfig.get_path('include')"]
    F --> G["build Extension objects\nfor each name in MOD_NAMES\nlanguage='c++'"]
    G --> H["cythonize(ext_modules,\nCOMPILER_DIRECTIVES)"]
    H --> I["setup()\nwith build_ext_subclass\nas cmdclass"]
```

Sources: [setup.py:69-101]()

---

## `MOD_NAMES`: Compiled Cython Modules

The six modules compiled to C++ extensions are listed in `MOD_NAMES` [setup.py:18-25]():

| Module name | Source file | Purpose |
|---|---|---|
| `thinc.backends.cblas` | `thinc/backends/cblas.pyx` | C-level BLAS function pointer holder (`CBlas` class) |
| `thinc.backends.linalg` | `thinc/backends/linalg.pyx` | Optional BLIS import shim |
| `thinc.backends.numpy_ops` | `thinc/backends/numpy_ops.pyx` | CPU backend Cython kernels (not shown in provided files) |
| `thinc.extra.search` | `thinc/extra/search.pyx` | Beam search: `Beam` and `MaxViolation` classes |
| `thinc.layers.sparselinear` | `thinc/layers/sparselinear.pyx` | `SparseLinear.v1`/`v2` layer with hash-trick scoring |
| `thinc.layers.premap_ids` | `thinc/layers/premap_ids.pyx` | `premap_ids.v1` layer using `PreshMap` for fast ID remapping |

Each source path is derived mechanically: dots in the module name are replaced with `/`, and `.pyx` is appended [setup.py:81-84]().

**Module dependency diagram**

```mermaid
graph LR
    cblas["thinc/backends/cblas.pyx\n(CBlas, BlasFuncs)"] --> blis_cy["blis.cy\n(external)"]
    linalg["thinc/backends/linalg.pyx"] --> blis_py["blis.py\n(optional import)"]
    numpy_ops["thinc/backends/numpy_ops.pyx\n(NumpyOps kernels)"] --> cblas
    numpy_ops --> linalg
    sparselinear["thinc/layers/sparselinear.pyx\n(SparseLinear.v1/v2)"] --> NumpyOps["thinc.backends.NumpyOps"]
    premap_ids["thinc/layers/premap_ids.pyx\n(premap_ids.v1)"] --> preshed["preshed.maps.PreshMap\n(external)"]
    search["thinc/extra/search.pyx\n(Beam, MaxViolation)"] --> cymem["cymem.cymem.Pool\n(external)"]
    search --> preshed
```

Sources: [setup.py:18-25](), [thinc/backends/cblas.pyx:1-42](), [thinc/extra/search.pyx:1-10](), [thinc/layers/sparselinear.pyx:1-13](), [thinc/layers/premap_ids.pyx:1-13]()

---

## Compiler and Linker Options

### `COMPILE_OPTIONS`

[setup.py:26-29]() defines per-compiler compile flags:

| Compiler key | Flags |
|---|---|
| `msvc` | `/Ox` (full optimization), `/EHsc` (C++ exception handling) |
| `other` (GCC / Clang) | `-O3`, `-Wno-strict-prototypes`, `-Wno-unused-function`, `-std=c++11` |

### `LINK_OPTIONS`

[setup.py:36]() defines linker flags. Both `msvc` and `other` are currently empty lists — no special linker flags are applied.

### How flags are applied: `build_ext_subclass`

The actual compiler identity is only known after `finalize_options()` completes, so flags cannot be set statically. thinc uses a two-class mixin pattern [setup.py:42-59]():

- `build_ext_options.build_options(self)` — called at build time; reads `self.compiler.compiler_type` to select the right flag set from `COMPILE_OPTIONS` and `LINK_OPTIONS`, then assigns them to each `Extension` object.
- `build_ext_subclass` — inherits from both `build_ext` (setuptools) and `build_ext_options`; overrides `build_extensions()` to call `build_options()` first, then the standard build.

```mermaid
classDiagram
    class build_ext {
        +build_extensions()
    }
    class build_ext_options {
        +build_options()
    }
    class build_ext_subclass {
        +build_extensions()
    }
    build_ext <|-- build_ext_subclass
    build_ext_options <|-- build_ext_subclass
    build_ext_subclass : "calls build_options() then super().build_extensions()"
```

Sources: [setup.py:42-59]()

---

## Cython `COMPILER_DIRECTIVES`

[setup.py:30-35]() sets directives passed to `cythonize()`:

| Directive | Value | Effect |
|---|---|---|
| `language_level` | `3` | Compile as Python 3 |
| `embedsignature` | `True` | Preserve call signatures in docstrings |
| `annotation_typing` | `False` | Do not treat Python type annotations as Cython types |
| `profile` | `True` if Python < 3.12, else `False` | Enable Cython profiling hooks (disabled on 3.12 due to compatibility issues) |

Note: `Options.docstrings = True` is also set globally [setup.py:14]() to preserve `__doc__` on functions and classes, independent of the `COMPILER_DIRECTIVES` dict.

Sources: [setup.py:12-35]()

---

## The `clean()` Utility

`clean(path)` [setup.py:62-66]() recursively walks the given directory and deletes any file whose suffix is `.so` (compiled extension) or `.cpp` (Cython-generated C++ source). It is invoked when `python setup.py clean` is run, before any other build step.

---

## Package Data

`setup()` is called with `package_data={"": ["*.pyx", "*.pxd", "*.pxi", "*.cu", "*.hh"]}` [setup.py:96](). This ensures that Cython declaration files (`.pxd`), include files (`.pxi`), and CUDA source files (`.cu`) are bundled into the sdist/wheel alongside the compiled extensions. This is necessary so that downstream packages can `cimport` from thinc's `.pxd` headers.

---

## Per-Module Implementation Notes

### `thinc.backends.cblas`

[thinc/backends/cblas.pyx:1-42]() defines the `CBlas` Cython extension class. It holds a `shared_ptr[BlasFuncs]` (a C++ struct wrapping function pointers for `daxpy`, `saxpy`, and `sgemm`). On construction it wires those pointers to the BLIS implementations from `blis.cy`. The companion header [thinc/backends/cblas.pxd:1-37]() forward-declares `BlasFuncs` as an opaque struct and exposes standalone `cdef` accessor functions (`daxpy()`, `saxpy()`, `sgemm()`, `set_daxpy()`, etc.) rather than class methods, explicitly to avoid ABI breakage from vtables.

### `thinc.backends.linalg`

[thinc/backends/linalg.pyx:1-6]() is a minimal shim that attempts to import `blis.py` at module load time, silently ignoring `ImportError`. Its main purpose is to be importable regardless of BLIS availability, providing a compilation unit for any linalg-related Cython declarations.

### `thinc.extra.search`

[thinc/extra/search.pyx:1-303]() implements `Beam` and `MaxViolation` as Cython extension types. `Beam` manages a fixed-width array of `_State` structs using `cymem.Pool` for memory, and exposes `cdef` methods `initialize`, `advance`, and `check_done` that accept C function pointers (`trans_func_t`, `init_func_t`, `finish_func_t`, `hash_func_t`) defined in [thinc/extra/search.pxd:16-24](). The beam advance step uses a C++ `priority_queue` for scoring. See [10](#10) for usage documentation.

### `thinc.layers.sparselinear`

[thinc/layers/sparselinear.pyx:1-216]() implements `SparseLinear.v1` and `SparseLinear.v2` as registered thinc layers. The core scoring kernel `set_scoresC` and gradient kernel `set_gradientC` are `cdef nogil` functions that operate directly on `float*` and `uint64_t*` pointers. Hashing uses an inlined MurmurHash3 variant (`MurmurHash3_x86_32_uint64`). See [6.5](#6.5) for usage documentation.

### `thinc.layers.premap_ids`

[thinc/layers/premap_ids.pyx:1-82]() implements the `premap_ids.v1` registered layer. The Cython-accelerated `lookup()` function performs fast `int64_t` key lookups against a `preshed.maps.PreshMap`, avoiding Python object overhead per key. See [6.5](#6.5) for usage documentation.

---

## Build Flow Summary

```mermaid
flowchart LR
    pyx["*.pyx source files\n(6 modules in MOD_NAMES)"] --> cythonize["Cython.Build.cythonize()\nCOMPILER_DIRECTIVES"]
    cythonize --> cpp["*.cpp files\n(generated C++)"]
    cpp --> compile["C++ compiler\nMSVC: /Ox /EHsc\nGCC/Clang: -O3 -std=c++11"]
    compile --> so["*.so / *.pyd\n(compiled extensions)"]
    pxd["*.pxd header files\n(shipped in package_data)"] --> so
    numpy_h["numpy.get_include()\nPython include path"] --> compile
```

Sources: [setup.py:1-101]()

---

# Page: Compatibility Layer

# Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [thinc/compat.py](thinc/compat.py)

</details>



This page documents `thinc/compat.py`, which is the single module responsible for detecting optional third-party libraries at import time and exposing their availability as boolean flags and module-level references. It is consumed by the backends, shims, and utility layers whenever they need to branch on whether a library is installed.

For how the GPU backend itself uses these flags, see [Backends](#4). For how the PyTorch, TensorFlow, and MXNet shims use them, see [External Framework Integration](#8).

---

## Purpose

`thinc/compat.py` performs all optional library detection once, at module load, so that the rest of the codebase never needs to repeat `try/except ImportError` blocks. Every consumer imports the flags directly:

```python
from thinc.compat import has_cupy, has_torch, torch
```

The module is imported by `thinc.backends` for the `CupyOps` backend (see [4.3](#4.3)) and by `thinc.util` for the tensor-conversion helpers (see [9](#9)).

Sources: [thinc/compat.py:1-124]()

---

## Detected Libraries

The table below summarises every library that `compat.py` handles, how it is loaded, and whether that loading can be deferred.

| Library | Loaded at | Load mechanism | Deprecated? |
|---|---|---|---|
| CuPy | Module import | `try/except ImportError` | No |
| PyTorch | Module import | `try/except ImportError` | No |
| TensorFlow | On demand | `enable_tensorflow()` call | Yes — removed in v9 |
| MXNet | On demand | `enable_mxnet()` call | Yes — removed in v9 |
| h5py | Module import | `try/except ImportError` | No |
| os_signpost | Module import | `try/except ImportError` | No |

Sources: [thinc/compat.py:5-113]()

---

## CuPy Detection

**Detection diagram — CuPy**

```mermaid
flowchart TD
    A["import cupy, cupy.cublas, cupyx"]
    A -->|"ImportError or AttributeError"| B["cupy = None\ncupyx = None\ncublas = None\nhas_cupy = False\nhas_cupy_gpu = False\ncupy_from_dlpack = None\ncupy_version = Version(0.0.0)"]
    A -->|"success"| C["has_cupy = True\ncupy_version = Version(cupy.__version__)"]
    C --> D{"cupy.cuda.runtime.getDeviceCount()"}
    D -->|"CUDARuntimeError"| E["has_cupy_gpu = False"]
    D -->|"success"| F["has_cupy_gpu = True"]
    C --> G{"cupy_version.major >= 10?"}
    G -->|"yes"| H["cupy_from_dlpack = cupy.from_dlpack"]
    G -->|"no"| I["cupy_from_dlpack = cupy.fromDlpack"]
```

Sources: [thinc/compat.py:5-31]()

The `cupy_from_dlpack` alias exists because `cupy.fromDlpack` was deprecated in CuPy v10.0.0 and replaced by `cupy.from_dlpack`. The module normalises this difference so callers need not check the version themselves.

### CuPy module-level variables

| Variable | Type | Description |
|---|---|---|
| `cupy` | module or `None` | The `cupy` module if installed |
| `cupyx` | module or `None` | The `cupyx` module if installed |
| `cublas` | module or `None` | `cupy.cublas` if installed |
| `cupy_version` | `packaging.version.Version` | Parsed CuPy version; `0.0.0` if absent |
| `cupy_from_dlpack` | callable or `None` | Version-normalised DLPack import function |
| `has_cupy` | `bool` | `True` if `import cupy` succeeded |
| `has_cupy_gpu` | `bool` | `True` if a CUDA device is reachable |

Sources: [thinc/compat.py:5-31]()

---

## PyTorch Detection

**Detection diagram — PyTorch**

```mermaid
flowchart TD
    A["import torch, torch.utils.dlpack"]
    A -->|"ImportError"| B["torch = None\nhas_torch = False\nhas_torch_cuda_gpu = False\nhas_torch_gpu = False\nhas_torch_mps = False\nhas_torch_mps_gpu = False\nhas_torch_amp = False\ntorch_version = Version(0.0.0)"]
    A -->|"success"| C["has_torch = True\ntorch_version = Version(torch.__version__)"]
    C --> D["has_torch_cuda_gpu = torch.cuda.device_count() != 0"]
    C --> E["has_torch_mps = hasattr(torch.backends, mps)\n            and torch.backends.mps.is_built()"]
    E --> F["has_torch_mps_gpu = has_torch_mps\n                   and torch.backends.mps.is_available()"]
    C --> G["has_torch_gpu = has_torch_cuda_gpu"]
    C --> H["has_torch_amp = torch_version >= 1.9.0\n              and not amp_definitely_not_available()"]
```

Sources: [thinc/compat.py:34-56]()

### PyTorch module-level variables

| Variable | Type | Description |
|---|---|---|
| `torch` | module or `None` | The `torch` module if installed |
| `torch_version` | `packaging.version.Version` | Parsed PyTorch version; `0.0.0` if absent |
| `has_torch` | `bool` | `True` if `import torch` succeeded |
| `has_torch_cuda_gpu` | `bool` | `True` if at least one CUDA device is visible |
| `has_torch_gpu` | `bool` | Alias for `has_torch_cuda_gpu` |
| `has_torch_mps` | `bool` | `True` if the MPS backend is compiled in |
| `has_torch_mps_gpu` | `bool` | `True` if an Apple Silicon GPU is available |
| `has_torch_amp` | `bool` | `True` if automatic mixed precision is available (PyTorch ≥ 1.9.0) |

Sources: [thinc/compat.py:34-56]()

---

## TensorFlow and MXNet — Deferred / Deprecated Loading

TensorFlow and MXNet are **not** imported at module load time. Instead, the module initialises their variables to sentinel values and exposes a function that the caller must invoke explicitly.

```
tensorflow = None        # thinc/compat.py:75
has_tensorflow = False   # thinc/compat.py:76
has_tensorflow_gpu = False  # thinc/compat.py:77

mxnet = None             # thinc/compat.py:94
has_mxnet = False        # thinc/compat.py:95
```

Both `enable_tensorflow()` and `enable_mxnet()` emit a `DeprecationWarning` stating that built-in support will be removed in Thinc v9. [thinc/compat.py:59-95]()

**`enable_tensorflow()`** [thinc/compat.py:59-72]()

1. Emits `DeprecationWarning`.
2. Imports `tensorflow` and `tensorflow.experimental.dlpack` into the global scope.
3. Sets `has_tensorflow = True`.
4. Sets `has_tensorflow_gpu = len(tensorflow.config.get_visible_devices("GPU")) > 0`.

**`enable_mxnet()`** [thinc/compat.py:80-95]()

1. Emits `DeprecationWarning`.
2. Imports `mxnet` into the global scope.
3. Sets `has_mxnet = True`.

The reason for the deferred approach is that TensorFlow and MXNet have significant import-time cost and side effects. Importing them unconditionally would penalise all users who don't need them.

---

## Other Libraries

### h5py

[thinc/compat.py:98-101]()

```
h5py = None   (if not installed)
```

`h5py` is used for HDF5 model serialisation. No `has_h5py` flag is exposed; callers check `if h5py is not None`.

### os_signpost

[thinc/compat.py:104-110]()

| Variable | Type | Description |
|---|---|---|
| `os_signpost` | module or `None` | macOS performance instrumentation |
| `has_os_signpost` | `bool` | `True` if the module is installed |

---

## Consolidated `has_gpu` Flag

[thinc/compat.py:113]()

```python
has_gpu = has_cupy_gpu or has_torch_mps_gpu
```

`has_gpu` is `True` whenever *any* supported GPU accelerator is reachable — either a CUDA GPU visible to CuPy, or an Apple Silicon GPU accessible through PyTorch's MPS backend. Note that `has_torch_cuda_gpu` is **not** included here because `has_cupy_gpu` already covers the CUDA case; CUDA GPUs are only usable through CuPy's backend in thinc.

---

## Full Variable Reference

**State diagram — all flags after module load**

```mermaid
flowchart LR
    subgraph "CuPy"
        cupy["cupy"]
        cupyx["cupyx"]
        cublas["cublas"]
        cupy_version["cupy_version"]
        cupy_from_dlpack["cupy_from_dlpack"]
        has_cupy["has_cupy"]
        has_cupy_gpu["has_cupy_gpu"]
    end
    subgraph "PyTorch"
        torch["torch"]
        torch_version["torch_version"]
        has_torch["has_torch"]
        has_torch_cuda_gpu["has_torch_cuda_gpu"]
        has_torch_gpu["has_torch_gpu"]
        has_torch_mps["has_torch_mps"]
        has_torch_mps_gpu["has_torch_mps_gpu"]
        has_torch_amp["has_torch_amp"]
    end
    subgraph "TF_MXNet (deferred)"
        tensorflow["tensorflow"]
        has_tensorflow["has_tensorflow"]
        has_tensorflow_gpu["has_tensorflow_gpu"]
        mxnet["mxnet"]
        has_mxnet["has_mxnet"]
        enable_tensorflow["enable_tensorflow()"]
        enable_mxnet["enable_mxnet()"]
        enable_tensorflow --> tensorflow
        enable_tensorflow --> has_tensorflow
        enable_tensorflow --> has_tensorflow_gpu
        enable_mxnet --> mxnet
        enable_mxnet --> has_mxnet
    end
    subgraph "Other"
        h5py["h5py"]
        os_signpost["os_signpost"]
        has_os_signpost["has_os_signpost"]
    end
    subgraph "Consolidated"
        has_gpu["has_gpu"]
    end
    has_cupy_gpu --> has_gpu
    has_torch_mps_gpu --> has_gpu
```

Sources: [thinc/compat.py:1-124]()

### Complete `__all__` export list

[thinc/compat.py:115-123]()

`__all__` exports the module references only, not the boolean flags. The flags are accessed as plain module attributes.

```
cupy, cupyx, torch, tensorflow, mxnet, h5py, os_signpost
```

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [thinc/__init__.py](thinc/__init__.py)
- [thinc/layers/strings2arrays.py](thinc/layers/strings2arrays.py)
- [thinc/tests/layers/test_basic_tagger.py](thinc/tests/layers/test_basic_tagger.py)
- [thinc/tests/layers/test_mnist.py](thinc/tests/layers/test_mnist.py)
- [thinc/tests/layers/test_with_debug.py](thinc/tests/layers/test_with_debug.py)

</details>



This page describes thinc's automated testing, validation, and wheel-building infrastructure. It covers the GitHub Actions workflow that runs on every push and pull request, the linting and type-checking steps, the OS/Python test matrix, how optional framework tests are gated, and the `cibuildwheel` configuration used to produce distributable wheels.

For details on what optional framework dependencies exist and how they are detected at runtime, see the Compatibility Layer page ([2.3](#2.3)). For the build system and Cython extension compilation, see [2.2](#2.2).

---

## Trigger Conditions

The workflow defined in [.github/workflows/tests.yml:1-14]() runs under three conditions:

| Trigger | Condition |
|---|---|
| `push` | Branches `main` or `v8.3.x`; ignores changes to `website/**` and `*.md` |
| `pull_request` | Any branch; ignores changes to `website/**` and `*.md` |
| `workflow_dispatch` | Manual trigger from the GitHub Actions UI |

A concurrency group keyed on `tests-${{ github.ref }}` is configured so that any previously queued or running workflow for the same branch is cancelled when a new run starts [.github/workflows/tests.yml:18-21]().

---

## Job Overview

**Workflow: `tests.yml`**

```mermaid
flowchart TD
    trigger["Push / PR / Manual"]
    validate["Job: validate\n(ubuntu-latest, Python 3.10)"]
    tests["Job: tests\n(matrix: 6 OS × 4 Python versions)"]

    trigger --> validate
    trigger --> tests

    validate --> black["black --check"]
    validate --> isort["isort --check"]
    validate --> flake8["flake8 (E901, E999, F821, F822, F823, W605)"]
    validate --> mypy["mypy --no-implicit-reexport"]

    tests --> build["python -m build (sdist + wheel)"]
    build --> install["pip install dist/*.whl"]
    install --> core_tests["pytest --pyargs thinc (no extras)"]
    core_tests --> extras_tests["pytest -p enable_tensorflow -p enable_mxnet"]
    extras_tests --> apple_tests["pytest thinc_apple_ops (macOS + py3.10 only)"]
```

Sources: [.github/workflows/tests.yml:22-156]()

---

## Validate Job

Runs once on `ubuntu-latest` with Python 3.10. It checks formatting, import ordering, syntax, and static types before any test matrix work begins.

| Step | Tool | Command |
|---|---|---|
| Format | `black` | `python -m black thinc --check` |
| Import order | `isort` | `python -m isort thinc --check` |
| Syntax/lint | `flake8` | selects `E901,E999,F821,F822,F823,W605` |
| Type checking | `mypy` | `python -m mypy thinc --no-implicit-reexport` |

Tool versions are pinned via `requirements.txt`:
- `flake8==5.0.4` [requirements.txt:21]()
- `mypy>=1.5.0,<1.6.0` (excluded on `aarch64`) [requirements.txt:22]()
- `black>=22.0,<23.0` [requirements.txt:31]()
- `isort>=5.0,<6.0` [requirements.txt:32]()

The `mypy` configuration in `setup.cfg` enables the `pydantic.mypy` and `thinc.mypy` plugins [setup.cfg:159]() and sets `ignore_missing_imports = True` and `no_implicit_optional = True` [setup.cfg:157-158]().

Sources: [.github/workflows/tests.yml:23-51](), [setup.cfg:156-165](), [requirements.txt:21-22](), [requirements.txt:31-32]()

---

## Test Matrix

The `tests` job uses `strategy.fail-fast: false`, meaning a failure on one combination does not cancel others [.github/workflows/tests.yml:55-68]().

### OS and Python Version Matrix

| OS | py3.10 | py3.11 | py3.12 | py3.13 |
|---|---|---|---|---|
| `ubuntu-latest` (x86-64) | ✓ | ✓ | ✓ | ✓ |
| `ubuntu-24.04-arm` (ARM64) | ✓ | ✓ | ✓ | ✓ |
| `macos-15-intel` (x86-64) | ✓ | ✓ | ✓ | ✓ |
| `macos-latest` (ARM64) | ✓ | ✓ | ✓ | ✓ |
| `windows-latest` (x86-64) | ✓ | ✓ | ✓ | ✓ |
| `windows-11-arm` (ARM64) | **excluded** | ✓ | ✓ | ✓ |

Sources: [.github/workflows/tests.yml:56-68]()

---

## Test Job Step Sequence

Each matrix cell executes these steps in order:

```mermaid
flowchart TD
    A["actions/checkout@v4"]
    B["actions/setup-python@v5\n(matrix python_version)"]
    C["pip install --upgrade build pip wheel"]
    D["python -m build\n(produces sdist + .whl in dist/)"]
    E["rm -rf thinc\n(remove source tree)"]
    F["pip freeze + pip uninstall -y -r installed.txt\n(clean environment)"]
    G["pip install dist/*.whl\n(install from built wheel only)"]
    H["python -c 'import thinc'\n(smoke test)"]
    I["pip install -r requirements.txt\n(test dependencies)"]
    J["ipykernel install --name thinc-notebook-tests\n(notebook kernel)"]
    K["pytest --pyargs thinc --cov=thinc\n(core tests)"]
    L["pytest --pyargs thinc -p thinc.tests.enable_tensorflow\n-p thinc.tests.enable_mxnet\n(extras tests)"]
    M["pip install thinc-apple-ops>=1.0.0,<2.0.0\npytest --pyargs thinc_apple_ops\n(macOS + py3.10 only)"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L --> M
```

The source deletion step (step `E`) ensures tests run against the installed wheel rather than the local source tree, catching missing files or packaging errors.

Sources: [.github/workflows/tests.yml:74-156]()

---

## Optional Framework Test Gating

### pytest Plugin Mechanism

The extras test step uses pytest's `-p` flag to load conftest-style plugins:

```
pytest --pyargs thinc -p thinc.tests.enable_tensorflow -p thinc.tests.enable_mxnet
```

These plugins activate framework-specific test fixtures. Individual tests within the suite use `has_torch` and `has_tensorflow` flags (from `thinc.compat`) as `skipif` conditions rather than failing outright:

```python
pytest.mark.skipif(not has_torch, reason="needs PyTorch")
pytest.mark.skipif(not has_tensorflow, reason="needs TensorFlow")
```

[thinc/tests/layers/test_mnist.py:73-76]()

### thinc-apple-ops

Apple-specific ops tests are conditional on both the OS and Python version [.github/workflows/tests.yml:148-156]():

```
if: runner.os == 'macOS' && matrix.python_version == '3.10'
```

This installs `thinc-apple-ops>=1.0.0,<2.0.0` and runs `pytest --pyargs thinc_apple_ops`, followed by a full thinc test run with the package active.

### Note on CUDA/GPU

No GPU runners are used in the CI matrix. CUDA-dependent code paths (`CupyOps`, custom CUDA kernels) are excluded from coverage reporting [setup.cfg:135-137]() and are not tested in automated CI.

Sources: [.github/workflows/tests.yml:144-156](), [thinc/tests/layers/test_mnist.py:73-76](), [setup.cfg:134-137]()

---

## pytest Configuration

pytest options are declared in `pyproject.toml` [pyproject.toml:67-81]():

| Option | Value |
|---|---|
| `addopts` | `--strict-markers --strict-config -v -r sxfE --color=yes --durations=10` |
| `xfail_strict` | `true` |
| Markers | `slow` (for long-running tests) |
| `filterwarnings` | Silences specific `CoverageWarning` entries from the extras test run |

The `slow` marker is declared in both `setup.cfg` [setup.cfg:127-128]() and `pyproject.toml` [pyproject.toml:70-72](). Tests marked `slow` are not excluded from the standard run by default — they run unless explicitly deselected.

Sources: [pyproject.toml:67-81](), [setup.cfg:126-128]()

---

## Coverage Configuration

Coverage is recorded during both test runs (`--cov=thinc --cov-report=term`). The Cython coverage plugin is active [setup.cfg:131]():

```
plugins = Cython.Coverage
```

Files excluded from coverage measurement [setup.cfg:132-138]():

| Excluded path | Reason |
|---|---|
| `**/tests/*` | Test files themselves |
| `thinc/types.py` | Type alias declarations only |
| `thinc/backends/cupy_ops.py` | Requires GPU |
| `thinc/backends/_custom_kernels.py` | Requires GPU |
| `thinc/backends/_cupy_allocators.py` | Requires GPU |
| `thinc/layers/staticvectors.py` | Not exercised in CI |

Sources: [setup.cfg:130-154]()

---

## Wheel Building with cibuildwheel

Wheel builds are configured in `pyproject.toml` under `[tool.cibuildwheel]` [pyproject.toml:13-63]().

### What is Built

```mermaid
flowchart LR
    cibw["cibuildwheel\nbuild = '*'"]
    skip["skip:\ncp38*, cp39*\ncp3??t-* (free-threaded)\ncp310-win_arm64"]
    linux["Linux\nmanylinux2014 + musllinux_1_2\nauditwheel repair"]
    macos["macOS\ndelocate-wheel repair"]
    windows["Windows\n(no repair command)"]

    cibw --> skip
    cibw --> linux
    cibw --> macos
    cibw --> windows
```

### cibuildwheel Settings Summary

| Setting | Value |
|---|---|
| `build` | `*` (all available interpreters) |
| `skip` | `cp38*`, `cp39*`, `cp3??t-*` (free-threaded), `cp310-win_arm64` |
| `archs` | `native` |
| `manylinux-*-image` | `manylinux2014` |
| `musllinux-*-image` | `musllinux_1_2` |
| Linux repair | `auditwheel repair -w {dest_dir} {wheel}` |
| macOS repair | `delocate-wheel --require-archs {delocate_archs} -w {dest_dir} -v {wheel}` |
| `test-command` | *(empty — no in-wheel test run)* |

Free-threaded CPython builds (`cp3??t-*`) are explicitly excluded. Python 3.8 and 3.9 are excluded, consistent with `python_requires = >=3.10,<3.15` in `setup.cfg` [setup.cfg:29]().

The `pyproject.toml` build backend is `setuptools.build_meta` [pyproject.toml:11](), with build-time requirements including `cython>=3.0,<4.0`, `numpy>=2.0.0,<3.0.0`, and the Cython-compiled Explosion packages (`cymem`, `preshed`, `murmurhash`, `blis`) [pyproject.toml:2-10]().

Sources: [pyproject.toml:1-63](), [setup.cfg:29]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [thinc/backends/__init__.py](thinc/backends/__init__.py)
- [thinc/model.py](thinc/model.py)
- [thinc/tests/layers/test_linear.py](thinc/tests/layers/test_linear.py)
- [thinc/tests/model/test_model.py](thinc/tests/model/test_model.py)
- [thinc/tests/model/test_validation.py](thinc/tests/model/test_validation.py)
- [thinc/tests/test_serialize.py](thinc/tests/test_serialize.py)
- [thinc/tests/test_types.py](thinc/tests/test_types.py)
- [thinc/types.py](thinc/types.py)
- [thinc/util.py](thinc/util.py)
- [website/docs/_quickstart.json](website/docs/_quickstart.json)
- [website/docs/_tutorials.json](website/docs/_tutorials.json)
- [website/docs/_type_links.json](website/docs/_type_links.json)
- [website/docs/index.md](website/docs/index.md)
- [website/docs/install.md](website/docs/install.md)

</details>



This page describes the three foundational abstractions that everything else in thinc is built on: the `Model` class, the `Ops` backend, and the type system. Understanding how these three components interact is essential to understanding any other part of the codebase.

- For detailed coverage of the `Model` class API, see [The Model Class](#3.1).
- For detailed coverage of the backend implementations, see [Backends](#4) and its subsections.
- For detailed coverage of the type system, see [Types and Data Structures](#3.2).

---

## The Three Central Abstractions

All computation in thinc passes through the interaction of three components:

| Abstraction | Primary File | Role |
|---|---|---|
| `Model` | `thinc/model.py` | A composable computation node that holds parameters, child layers, and a forward function |
| `Ops` | `thinc/backends/ops.py` | A backend object that executes array operations on CPU or GPU |
| Type system | `thinc/types.py` | Typed array aliases and structured data containers that all layers agree on |

The diagram below shows the static relationships between these three.

**Core Abstraction Relationships**

```mermaid
graph TD
    ModelCls["Model[InT, OutT]\nthinc/model.py"]
    OpsCls["Ops\nthinc/backends/ops.py"]
    TypesMod["thinc/types.py\nFloatsXd, IntsXd, Ragged, Padded, ArgsKwargs"]
    ParamServer["ParamServer\nthinc/backends/_param_server.py"]
    ShimCls["Shim\nthinc/shims/shim.py"]

    ModelCls -->|"model.ops"| OpsCls
    ModelCls -->|"model._params"| ParamServer
    ModelCls -->|"model._shims"| ShimCls
    ModelCls -->|"InT / OutT / FloatsXd"| TypesMod
    OpsCls -->|"operates on arrays matching"| TypesMod
    ParamServer -->|"stores FloatsXd"| TypesMod
```

Sources: [thinc/model.py:1-40](), [thinc/backends/__init__.py:1-30](), [thinc/types.py:40-60]()

---

## The `Model` Class

`Model` is a generic class parameterized by its input type `InT` and output type `OutT` [thinc/model.py:49]():

```
Model[InT, OutT]
```

Every layer in thinc — whether a simple linear transform or a composed pipeline — is an *instance* of `Model`, not a subclass. Layers are distinguished by the `name` string and the `forward` callable passed at construction time.

### Constructor Arguments

[thinc/model.py:85-123]()

| Argument | Type | Purpose |
|---|---|---|
| `name` | `str` | Human-readable identifier for the layer |
| `forward` | `Callable` | The forward function `(model, X, is_train) -> (Y, backprop)` |
| `init` | `Optional[Callable]` | Shape inference / parameter allocation callback |
| `dims` | `Dict[str, Optional[int]]` | Named integer dimensions (e.g. `nI`, `nO`) |
| `params` | `Dict[str, Optional[FloatsXd]]` | Named weight arrays |
| `layers` | `Sequence[Model]` | Child layers in the computation graph |
| `shims` | `List[Shim]` | Bridges to external frameworks (PyTorch, TF, MXNet) |
| `attrs` | `Dict[str, Any]` | Arbitrary per-model metadata (e.g. dropout rate) |
| `refs` | `Dict[str, Optional[Model]]` | Named references to other nodes in the tree |
| `ops` | `Optional[Union[NumpyOps, CupyOps]]` | Backend; defaults to `get_current_ops()` |

### Slots

`Model` uses `__slots__` to prevent accidental attribute assignment [thinc/model.py:70-83]():

```
name, id, ops, _func, init, _params, _dims, _attrs, _refs, _layers, _shims, _has_params
```

### Unique Identity

Each `Model` instance receives a globally unique integer `id` assigned from the class-level `global_id` counter under a `threading.Lock` [thinc/model.py:52-53, 115-117](). This ID is used as a key in `ParamServer` lookups and in `finish_update`.

### Lifecycle Methods

**Forward pass and training data flow**

```mermaid
sequenceDiagram
    participant "Caller" as C
    participant "Model._func" as F
    participant "Ops" as O

    C->>F: "begin_update(X)"
    F->>O: "array ops (gemm, relu, etc.)"
    O-->>F: "computed array"
    F-->>C: "(Y, backprop_callback)"
    C->>F: "backprop_callback(dY)"
    F-->>C: "dX"
    C->>F: "finish_update(optimizer)"
```

Sources: [thinc/model.py:321-349]()

| Method | Signature | Behavior |
|---|---|---|
| `__call__` | `(X, is_train) -> (Y, Callable)` | Delegates to `self._func` |
| `begin_update` | `(X) -> (Y, Callable)` | Calls `_func` with `is_train=True`; returns output and backprop callback |
| `predict` | `(X) -> Y` | Calls `_func` with `is_train=False`; returns only output |
| `initialize` | `(X=None, Y=None) -> Model` | Calls `self.init` for shape inference and parameter allocation |
| `finish_update` | `(optimizer) -> None` | Walks the tree; calls `optimizer(key, param, grad)` for every parameter with a gradient |

### Parameter and Gradient Management

Parameters are stored in a shared `ParamServer` instance keyed by `(model.id, param_name)`. All parameter access goes through the `Model` API rather than directly:

| Method | Description |
|---|---|
| `has_param(name)` | Returns `True` / `None` (registered but unset) / `False` |
| `get_param(name)` | Retrieves the array; raises `KeyError` if unset |
| `set_param(name, value)` | Sets the array in `ParamServer` |
| `maybe_get_param(name)` | Returns the array or `None` |
| `has_grad(name)` | Returns `True` if a non-zero gradient exists |
| `get_grad(name)` | Retrieves the gradient array |
| `set_grad(name, value)` | Sets the gradient |
| `inc_grad(name, value)` | Adds `value` to the existing gradient (accumulation) |
| `get_gradients()` | Returns `Dict[(id, name), (param, grad)]` for all non-zero gradients in the tree |

Sources: [thinc/model.py:218-276]()

### Dimension Management

Dimensions are named integers (`nI`, `nO`, etc.) that may be `None` before shape inference:

| Method | Description |
|---|---|
| `has_dim(name)` | `True` / `None` (registered, unset) / `False` |
| `get_dim(name)` | Returns the integer or raises |
| `set_dim(name, value, force=False)` | Sets the dimension; prevents changing after parameters exist |
| `maybe_get_dim(name)` | Returns value or `None` |

Sources: [thinc/model.py:176-216]()

### Graph Traversal

`Model.walk()` iterates all nodes in the computation tree [thinc/model.py:374-421]():

| Order | Method | Description |
|---|---|---|
| `"bfs"` (default) | `_walk_bfs` | Breadth-first, deduplicates shared nodes |
| `"dfs_pre"` | `_walk_dfs(post_order=False)` | Depth-first preorder |
| `"dfs_post"` | `_walk_dfs(post_order=True)` | Depth-first postorder |

`walk` is used internally by `finish_update`, `to_dict`, `from_dict`, `_to_ops`, and `get_gradients`.

### Operator Overloading

`Model.define_operators` is a class-method context manager that binds Python binary operators to arbitrary callables [thinc/model.py:162-174]():

```python
with Model.define_operators({">>": chain, "|": concatenate}):
    model = Relu(512) >> Relu(512) >> Softmax()
```

The active operator table is stored in a `ContextVar` (`context_operators`), making it thread-safe. All supported operators (`+`, `-`, `*`, `@`, `/`, `//`, `%`, `**`, `<<`, `>>`, `&`, `^`, `|`) delegate to this table [thinc/model.py:749-831]().

### Serialization

`Model` serializes to a structured dictionary with four aligned lists keyed to `self.walk()` order:

```
{ "nodes": [...], "attrs": [...], "params": [...], "shims": [...] }
```

| Method | Format |
|---|---|
| `to_dict()` / `from_dict(msg)` | Python dict |
| `to_bytes()` / `from_bytes(data)` | msgpack-encoded bytes (via `srsly`) |
| `to_disk(path)` / `from_disk(path)` | File containing `to_bytes()` output |
| `can_from_bytes(data, strict=True)` | Compatibility check without loading |
| `can_from_dict(msg, strict=True)` | Compatibility check against a dict |

References (cross-node pointers) are serialized as indices into the flat walk list, which is why references must point to nodes within the same tree [thinc/model.py:571-626]().

Attribute serialization uses a `singledispatch` mechanism. Custom types can register serializers via `@serialize_attr.register(MyType)` and deserializers via `@deserialize_attr.register(MyType)` [thinc/model.py:834-856]().

### Device Transfer

[thinc/model.py:527-548]()

| Method | Effect |
|---|---|
| `to_gpu(gpu_id)` | Replaces `node.ops` with `CupyOps()` and moves all params/grads to GPU |
| `to_cpu()` | Replaces `node.ops` with `NumpyOps()` and moves all params/grads to CPU |

Both delegate to `_to_ops(ops)`, which walks the tree and calls `ops.asarray_f` on every parameter and gradient.

---

## The `Ops` Backend

`Ops` is the abstract base class for all array computation. A model does not call NumPy or CuPy directly; it calls methods on `self.ops`. This makes the same layer code run on CPU or GPU without modification.

**How `Model` selects a backend**

```mermaid
flowchart TD
    A["Model.__init__(\n  ops=None\n)"]
    B["get_current_ops()\nthinc/backends/__init__.py"]
    C["context_ops ContextVar"]
    D["NumpyOps (default)\nthinc/backends/numpy_ops.pyx"]
    E["CupyOps\nthinc/backends/cupy_ops.py"]
    F["MPSOps\nthinc/backends/mps_ops.py"]

    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
```

Sources: [thinc/model.py:106](), [thinc/backends/__init__.py:134-138]()

### Backend Selection API

Defined in `thinc/backends/__init__.py` and `thinc/util.py`:

| Function | Effect |
|---|---|
| `get_current_ops()` | Returns the active `Ops` from `context_ops` ContextVar |
| `set_current_ops(ops)` | Sets `context_ops` and thread-local state |
| `use_ops(name)` | Context manager that temporarily switches the backend |
| `get_ops(name)` | Instantiates an `Ops` subclass by name (`"cpu"`, `"numpy"`, `"cupy"`) |
| `require_cpu()` | Forces the CPU backend |
| `prefer_gpu(gpu_id)` | Switches to GPU if available, otherwise stays on CPU |
| `require_gpu(gpu_id)` | Switches to GPU; raises if unavailable |

Sources: [thinc/backends/__init__.py:93-131](), [thinc/util.py:200-235]()

### Backend Dispatch

The `context_ops` value is a `ContextVar`, providing per-thread and per-async-task isolation. A thread-local shadow (`_GLOBAL_STATE`) is also maintained to detect Jupyter notebook cells that break async context propagation [thinc/backends/__init__.py:22-27]().

When `Model` is constructed, it captures the *current* backend at that moment. Switching backends after construction requires calling `model.to_gpu()` or `model.to_cpu()`, or rebuilding the model inside a `use_ops` context.

---

## The Type System

`thinc/types.py` defines the typed array abstractions that serve as the interface contract between layers, backends, and the broader system.

### Array Type Hierarchy

**Class hierarchy in `thinc/types.py`**

```mermaid
graph TD
    ArrayBase["_Array\n(abstract protocol)"]
    Floats["_Floats"]
    Ints["_Ints"]
    Array1d["_Array1d"]
    Array2d["_Array2d"]
    Array3d["_Array3d"]
    Array4d["_Array4d"]
    Floats1d["Floats1d"]
    Floats2d["Floats2d"]
    Floats3d["Floats3d"]
    Floats4d["Floats4d"]
    Ints1d["Ints1d"]
    Ints2d["Ints2d"]
    Ints3d["Ints3d"]
    Ints4d["Ints4d"]

    ArrayBase --> Floats
    ArrayBase --> Ints
    ArrayBase --> Array1d
    ArrayBase --> Array2d
    ArrayBase --> Array3d
    ArrayBase --> Array4d
    Array1d --> Floats1d
    Floats --> Floats1d
    Array1d --> Ints1d
    Ints --> Ints1d
    Array2d --> Floats2d
    Floats --> Floats2d
    Array2d --> Ints2d
    Ints --> Ints2d
    Array3d --> Floats3d
    Floats --> Floats3d
    Array3d --> Ints3d
    Ints --> Ints3d
    Array4d --> Floats4d
    Floats --> Floats4d
    Array4d --> Ints4d
    Ints --> Ints4d
```

Sources: [thinc/types.py:130-365]()

These are structural (Protocol-like) abstract classes. At runtime, actual `numpy.ndarray` or `cupy.ndarray` objects satisfy them via duck typing. Pydantic schema hooks are registered via `__get_pydantic_core_schema__` [thinc/types.py:132-134]().

### Type Aliases

[thinc/types.py:40-59]()

| Alias | Definition |
|---|---|
| `FloatsXd` | `Union[Floats1d, Floats2d, Floats3d, Floats4d]` |
| `IntsXd` | `Union[Ints1d, Ints2d, Ints3d, Ints4d]` |
| `ArrayXd` | `Union[FloatsXd, IntsXd]` |
| `Xp` | `Union[numpy, cupy]` — the array module |
| `DeviceTypes` | `Literal["cpu", "gpu", "tpu"]` |
| `DTypes` | Literal union of dtype strings (`"f"`, `"i"`, `"float32"`, etc.) |
| `Batchable` | `Union[Pairs, Ragged, Padded, ArrayXd, List, Tuple]` |

### Structured Sequence Containers

Beyond plain arrays, thinc defines two dataclasses for handling variable-length sequences:

**`Ragged`** — for packed, variable-length sequences [thinc/types.py]():

| Field | Type | Description |
|---|---|---|
| `data` | `ArrayXd` | All items concatenated along axis 0 |
| `lengths` | `Ints1d` | Number of items per sequence |

Used when all items need to be processed together (e.g. by `reduce_mean`, `reduce_sum`). Avoids padding overhead.

**`Padded`** — for uniformly padded sequences [thinc/types.py]():

| Field | Type | Description |
|---|---|---|
| `data` | `FloatsXd` | Shape `(max_len, batch, ...)` — padded to common length |
| `size_at_t` | `Ints1d` | Number of sequences still active at each time step |
| `lengths` | `Ints1d` | Original length per sequence |
| `indices` | `Ints1d` | Original sort order (sequences sorted longest-first) |

Used by LSTM layers and other recurrent computations that require fixed-length batches.

**`ArgsKwargs`** — a simple wrapper for passing arbitrary positional and keyword arguments through the graph, used primarily by framework shim layers (PyTorch, TensorFlow) [thinc/types.py]().

---

## How the Three Abstractions Interact

The following diagram maps the full data path for a single training step, associating each step with the class or function responsible.

**Training step data flow**

```mermaid
sequenceDiagram
    participant "Training Loop" as T
    participant "Model.begin_update" as BU
    participant "Model._func (forward)" as FF
    participant "model.ops (Ops subclass)" as OPS
    participant "backprop_callback" as BP
    participant "Model.finish_update" as FU
    participant "Optimizer.__call__" as OPT

    T->>BU: "X: FloatsXd / Ragged / Padded"
    BU->>FF: "model, X, is_train=True"
    FF->>OPS: "gemm / relu / softmax / ..."
    OPS-->>FF: "computed Y: FloatsXd"
    FF-->>BU: "(Y, backprop_callback)"
    BU-->>T: "(Y, backprop_callback)"
    T->>BP: "dY: FloatsXd"
    BP->>OPS: "gradient computations"
    BP-->>T: "dX: FloatsXd"
    T->>FU: "optimizer: Optimizer"
    FU->>OPT: "(node.id, name), param, grad"
    OPT-->>FU: "updated param"
    FU->>BU: "node.set_param(name, param)"
```

Sources: [thinc/model.py:321-349](), [thinc/model.py:336-349]()

### Key Design Properties

- **No subclassing.** All layers are instances of `Model` with different `forward` callables. There is no `Linear(Model)` subclass.
- **Backend-agnostic layers.** Layers call `self.ops.gemm(...)`, `self.ops.relu(...)`, etc. The `Ops` instance on `model.ops` determines whether execution happens on CPU or GPU.
- **Shared parameters.** Multiple `Model` nodes can share the same `ParamServer`. The `refs` mechanism allows one node to hold a named pointer to another node in the tree.
- **Thread safety.** `global_id` is incremented under `Model.global_id_lock`. The operator table and current backend use `ContextVar`, so each thread and async context gets its own state [thinc/model.py:52-54](), [thinc/backends/__init__.py:22-23]().

---

# Page: The Model Class

# The Model Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/__init__.py](thinc/backends/__init__.py)
- [thinc/model.py](thinc/model.py)
- [thinc/tests/layers/test_linear.py](thinc/tests/layers/test_linear.py)
- [thinc/tests/model/test_model.py](thinc/tests/model/test_model.py)
- [thinc/tests/model/test_validation.py](thinc/tests/model/test_validation.py)
- [thinc/tests/test_serialize.py](thinc/tests/test_serialize.py)
- [thinc/tests/test_types.py](thinc/tests/test_types.py)
- [thinc/types.py](thinc/types.py)
- [thinc/util.py](thinc/util.py)

</details>



## Purpose and Scope

This page documents the `Model` class defined in [thinc/model.py](), which is the central abstraction in thinc. Every layer, combinator, and neural network component is an instance of `Model`. This page covers construction, lifecycle, parameter management, graph traversal, serialization, device transfer, and operator overloading.

For the array types passed to and returned from models (`FloatsXd`, `Ragged`, `Padded`), see page [3.2](#3.2). For the `Ops` backend that models use to execute array operations, see page [4.1](#4.1). For the layer functions that construct `Model` instances, see page [6](#6).

---

## Overview

`Model` is a generic class parameterized by input type `InT` and output type `OutT`:

```
Model[InT, OutT]
```

Defined at [thinc/model.py:49-83](), it uses `__slots__` to prevent assignment to undeclared attributes. Every model holds:

- A **forward function** (`_func`) implementing the computation
- An **init function** (`init`) for shape inference and weight allocation
- A reference to a **backend** (`ops`) for array operations
- Dictionaries of **dims**, **params**, **attrs**, and **refs**
- Lists of **child layers** and **shims** (external framework wrappers)

**Model position in the overall system:**

```mermaid
graph TD
    UserCode["User Code"]
    API["thinc.api"]
    ModelClass["Model[InT, OutT]\nthinc/model.py"]
    ParamServer["ParamServer\nthinc/backends/_param_server.py"]
    Ops["Ops\nthinc/backends/ops.py"]
    Shim["Shim\nthinc/shims/"]
    Layers["Layer functions\nthinc/layers/"]
    Optimizer["Optimizer\nthinc/optimizers.py"]

    UserCode --> API
    API --> ModelClass
    Layers --> ModelClass
    ModelClass --> ParamServer
    ModelClass --> Ops
    ModelClass --> Shim
    ModelClass --> Optimizer
```

Sources: [thinc/model.py:1-83](), [thinc/backends/__init__.py:1-25]()

---

## Constructor

[thinc/model.py:85-122]()

```
Model(
    name,
    forward,
    *,
    init=None,
    dims={},
    params={},
    layers=[],
    shims=[],
    attrs={},
    refs={},
    ops=None
)
```

| Argument | Type | Description |
|---|---|---|
| `name` | `str` | Human-readable identifier, used in serialization and error messages |
| `forward` | `Callable` | The forward pass function: `(model, X, is_train) -> (Y, backprop)` |
| `init` | `Callable` or `None` | Called during `initialize()` for shape inference; defaults to a no-op |
| `dims` | `Dict[str, Optional[int]]` | Named integer dimensions (e.g. `{"nI": 64, "nO": None}`) |
| `params` | `Dict[str, Optional[FloatsXd]]` | Named weight arrays; `None` means registered but not yet allocated |
| `layers` | `Sequence[Model]` | Child model nodes |
| `shims` | `List[Shim]` | External framework wrappers (PyTorch, TensorFlow, MXNet modules) |
| `attrs` | `Dict[str, Any]` | Arbitrary non-parameter configuration values |
| `refs` | `Dict[str, Optional[Model]]` | Named references to nodes within the model tree |
| `ops` | `NumpyOps` or `CupyOps` or `None` | Backend to use; defaults to `get_current_ops()` |

If `ops` is not provided, the model captures whatever backend is currently active at construction time via `get_current_ops()`. This means the backend selection must happen before constructing models.

Each model receives a unique integer `id` that is atomically incremented from `Model.global_id` using `Model.global_id_lock` (a `threading.Lock`) to ensure thread safety [thinc/model.py:52-53, 114-117]().

Sources: [thinc/model.py:85-122]()

---

## The global_id Counter

`Model.global_id` is a class-level integer starting at `0`. Every new `Model` instance increments it under `Model.global_id_lock` and assigns the result to `self.id`. This `id` is used as the key component in the parameter server's storage: parameters are keyed by `(model.id, param_name)`.

Because IDs are assigned under a lock, they are unique even when models are created concurrently from multiple threads. See [thinc/tests/model/test_model.py:400-420]() for the multithreading uniqueness test.

Sources: [thinc/model.py:52-54, 114-117]()

---

## Lifecycle

The diagram below shows the normal lifecycle of a model from construction through a training step.

**Model lifecycle:**

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant Ops
    participant Optimizer

    User->>Model: "Model(name, forward, dims, params, ...)"
    Model->>Ops: "get_current_ops()"
    User->>Model: "initialize(X=sample_X, Y=sample_Y)"
    Model->>Model: "init(model, X=X, Y=Y)"
    Note over Model: "Allocates params via set_param()"

    loop "Training step"
        User->>Model: "begin_update(X)"
        Model-->>User: "(Y, backprop)"
        User->>User: "compute loss gradient dY"
        User->>Model: "backprop(dY)"
        Note over Model: "Accumulates grads via inc_grad()"
        User->>Model: "finish_update(optimizer)"
        Model->>Optimizer: "optimizer((id, name), param, grad)"
        Optimizer-->>Model: "(updated_param, updated_grad)"
        Model->>Model: "set_param(name, updated_param)"
    end
```

Sources: [thinc/model.py:312-350]()

### `__call__` and `begin_update`

Both `model(X, is_train)` ([thinc/model.py:307-310]()) and `model.begin_update(X)` ([thinc/model.py:321-328]()) call `self._func(self, X, is_train=True)` and return a `(Y, backprop)` tuple. The difference is that `__call__` accepts an explicit `is_train` flag, while `begin_update` always passes `is_train=True`.

### `predict`

`model.predict(X)` ([thinc/model.py:330-334]()) calls the forward function with `is_train=False` and returns only `Y`, discarding the backprop callback. Use this for inference.

### `initialize`

`model.initialize(X=None, Y=None)` ([thinc/model.py:312-319]()) calls `self.init(self, X=X, Y=Y)`. The init function typically uses sample data to infer missing dimensions and then allocates parameters. Returns `self` to allow chaining (e.g. `model.initialize().predict(X)`).

If `DATA_VALIDATION` context variable is `True`, the forward function's signature is validated against the provided samples before init runs. See [thinc/util.py:547-588]() for the validation implementation.

### `finish_update`

`model.finish_update(optimizer)` ([thinc/model.py:336-350]()) walks the entire model tree and for each node:

1. Calls `shim.finish_update(optimizer)` on all shims.
2. For each parameter name with a registered gradient, calls `optimizer((node.id, name), param, grad)` and stores the returned updated parameter with `set_param`.

Sources: [thinc/model.py:307-350]()

---

## Parameters and Gradients

Parameters are stored externally in a `ParamServer` instance (`self._params`) keyed by `(model_id, param_name)`. The `_has_params` dict tracks which parameter names are registered and whether they have been set.

**Parameter and gradient API:**

| Method | Signature | Description |
|---|---|---|
| `has_param` | `(name) -> Optional[bool]` | `True` if set, `None` if registered but unset, `False` if unknown |
| `get_param` | `(name) -> FloatsXd` | Retrieve parameter array; raises `KeyError` if unset |
| `set_param` | `(name, value)` | Store a parameter; `None` clears it |
| `maybe_get_param` | `(name) -> Optional[FloatsXd]` | Returns `None` instead of raising |
| `has_grad` | `(name) -> bool` | `True` if a non-zero gradient exists |
| `get_grad` | `(name) -> FloatsXd` | Retrieve gradient array |
| `set_grad` | `(name, value)` | Set a gradient array |
| `inc_grad` | `(name, value)` | Add `value` to the existing gradient |
| `maybe_get_grad` | `(name) -> Optional[FloatsXd]` | Returns `None` instead of raising |
| `get_gradients` | `() -> Dict[Tuple[int,str], Tuple[FloatsXd, FloatsXd]]` | All non-zero `(param, grad)` pairs across the whole tree |

Sources: [thinc/model.py:218-271, 466-476]()

---

## Dimensions

Dimensions are integer-valued named properties (e.g. `nI`, `nO`, `nP`) used for shape inference and parameter allocation. They map to `Dict[str, Optional[int]]` where `None` means "not yet known".

| Method | Description |
|---|---|
| `has_dim(name)` | `True` if set, `None` if registered but `None`, `False` if unknown |
| `get_dim(name)` | Returns integer value; raises `KeyError`/`ValueError` if unavailable |
| `set_dim(name, value, *, force=False)` | Sets a dimension; raises `ValueError` if trying to change an already-set dim while params exist |
| `maybe_get_dim(name)` | Returns the value or `None` |
| `dim_names` | Property; tuple of all registered dimension names |

The `force` flag on `set_dim` allows overwriting a dimension if no parameters have been allocated yet, which supports resizing a model before initialization [thinc/model.py:198-216]().

Sources: [thinc/model.py:176-216]()

---

## Attributes

`attrs` is a plain `Dict[str, Any]` for arbitrary non-weight configuration, such as dropout rates, activation function choices, or vocabulary sizes. It is exposed as a read-write property but cannot be reassigned as a whole. Access directly via `model.attrs["key"]`.

Attributes are serialized using the `serialize_attr` / `deserialize_attr` singledispatch functions [thinc/model.py:834-845](). By default these use `srsly.msgpack_dumps`. Custom serializers can be registered:

```python
@serialize_attr.register(MyType)
def _(default, value, name, model):
    return value.to_bytes()

@deserialize_attr.register(MyType)
def _(default, value, name, model):
    return MyType.from_bytes(value)
```

Sources: [thinc/model.py:136-141, 834-845](), [thinc/tests/test_serialize.py:79-98]()

---

## References (`refs`)

References are named pointers to other `Model` nodes in the same tree. They allow a model to hold a typed handle on a specific sublayer (e.g., a `tok2vec` component referenced by downstream layers).

A reference can only point to a node reachable via `walk()`. Attempting to set a reference to an out-of-tree node raises `ValueError` [thinc/model.py:298-305]().

| Method | Description |
|---|---|
| `has_ref(name)` | `True` / `None` / `False` (same pattern as `has_param`) |
| `get_ref(name)` | Returns the referenced `Model`; raises if absent or unset |
| `set_ref(name, value)` | Sets reference; must be in-tree or `None` |
| `maybe_get_ref(name)` | Returns `None` instead of raising |
| `ref_names` | Tuple of all registered reference names |

During serialization, references are stored as integer indices into the flattened node list produced by `walk()`. This is why out-of-tree references cannot be serialized.

Sources: [thinc/model.py:272-305, 583-599]()

---

## Graph Traversal

`model.walk()` iterates all nodes in the model tree using BFS by default [thinc/model.py:374-420]().

```
model.walk(order="bfs")       # breadth-first (default)
model.walk(order="dfs_pre")   # depth-first preorder
model.walk(order="dfs_post")  # depth-first postorder
```

Duplicate nodes (the same object appearing in multiple places in the tree) are visited only once. `walk()` is used internally by `finish_update`, `to_dict`, `_to_ops`, and others that need to operate on all nodes.

**Additional graph mutation methods:**

| Method | Description |
|---|---|
| `remove_node(node)` | Removes a node from all `layers` lists; clears refs that become dangling |
| `replace_node(old, new)` | Substitutes one node for another everywhere in the tree and updates refs; returns `bool` |
| `replace_callbacks(forward, init)` | Replaces `_func` and `init` in-place without constructing a new model |

Sources: [thinc/model.py:374-464]()

---

## `use_params` Context Manager

`model.use_params(params)` temporarily substitutes parameter values for the duration of a `with` block [thinc/model.py:351-372](). The `params` argument is a `Dict[(model_id, param_name), array]`. On exit, original values are restored. This is used for evaluating averaged parameters (e.g. from the optimizer's EMA) without permanently overwriting weights.

It recurses into child layers and shims via `ExitStack`.

Sources: [thinc/model.py:351-372]()

---

## Serialization

Serialization is implemented as a round-trip through a canonical dictionary format, then optionally encoded with msgpack.

**Serialization flow:**

```mermaid
graph LR
    ModelTree["Model tree\n(in memory)"]
    Dict["Dict\nnodes / attrs / params / shims"]
    Bytes["bytes\n(msgpack)"]
    Disk["file on disk"]

    ModelTree -- "to_dict()" --> Dict
    Dict -- "srsly.msgpack_dumps()" --> Bytes
    Bytes -- "to_disk()" --> Disk
    Disk -- "from_disk()" --> Bytes
    Bytes -- "srsly.msgpack_loads()" --> Dict
    Dict -- "from_dict()" --> ModelTree
```

### `to_dict` / `from_dict`

`to_dict()` [thinc/model.py:571-626]() produces a dict with four parallel lists, all aligned to the node order from `walk()`:

| Key | Contents |
|---|---|
| `nodes` | `{index, name, dims, refs}` per node |
| `attrs` | Serialized attribute dicts per node |
| `params` | Parameter arrays per node (or `None` if unset) |
| `shims` | List of `shim.to_bytes()` results per node |

References are stored as integer indices into the node list. During `from_dict()` [thinc/model.py:649-677](), the structure must match exactly: node count must be equal, and each position's parameter names must be compatible.

Arrays are converted to little-endian numpy before serialization via `convert_recursive(is_xp_array, to_numpy_le, msg)`.

### `to_bytes` / `from_bytes`

These wrap `to_dict` / `from_dict` with `srsly.msgpack_dumps` / `srsly.msgpack_loads` [thinc/model.py:550-638]().

### `to_disk` / `from_disk`

These wrap `to_bytes` / `from_bytes` with file I/O on a `Path` [thinc/model.py:563-647]().

### Compatibility checks

`can_from_bytes`, `can_from_disk`, `can_from_dict` [thinc/model.py:679-747]() provide non-destructive checks that validate structural compatibility before committing to loading.

Sources: [thinc/model.py:550-747](), [thinc/tests/test_serialize.py]()

---

## `copy`

`model.copy()` [thinc/model.py:478-525]() creates a deep copy of the model and all its child layers. The copy receives a new unique `id`. Shared nodes (the same object in multiple positions) are copied once and the sharing structure is preserved. Shims are also copied via `shim.copy()`.

Sources: [thinc/model.py:478-525]()

---

## Device Transfer

```
model.to_gpu(gpu_id: int)
model.to_cpu()
```

Both methods call the internal `_to_ops(ops)` [thinc/model.py:527-548]() which:

1. Walks all nodes and sets `node.ops` to the new backend.
2. Converts all parameter and gradient arrays using `ops.asarray_f(...)`.
3. Calls `shim.to_device(ops.device_type, ops.device_id)` on all shims.

`to_gpu` uses `CupyOps` and `to_cpu` uses `NumpyOps`.

Sources: [thinc/model.py:527-548]()

---

## Operator Overloading via `define_operators`

`Model.define_operators` is a class-method context manager that binds Python binary operators to arbitrary functions for the duration of the block [thinc/model.py:162-174](). This enables a DSL syntax for composing models.

```python
with Model.define_operators({">>": chain, "|": concatenate}):
    model = Relu(512) >> Relu(512) >> Softmax()
```

The supported operators are: `+`, `-`, `*`, `@`, `/`, `//`, `%`, `**`, `<<`, `>>`, `&`, `^`, `|`.

Operator bindings are stored in a `ContextVar[dict]` named `context_operators` [thinc/model.py:42](), making them thread-safe: each thread and async context has its own binding state. Nested `define_operators` blocks work correctly; on exit, the previous bindings are restored via `ContextVar.reset(token)`.

Using an operator that has not been bound raises `TypeError`.

**Operator binding mechanism:**

```mermaid
graph TD
    DefineOps["Model.define_operators(operators_dict)"]
    ContextVar["context_operators\nContextVar[dict]"]
    DunderMethod["__rshift__ / __or__ / etc.\nthinc/model.py"]
    BoundFunc["User-supplied function\ne.g. chain(a, b)"]

    DefineOps -- "sets" --> ContextVar
    DunderMethod -- "reads" --> ContextVar
    DunderMethod -- "calls" --> BoundFunc
    BoundFunc -- "returns" --> NewModel["Model"]
```

Sources: [thinc/model.py:42, 162-174, 749-831](), [thinc/tests/model/test_model.py:242-397]()

---

## Internal Slots

The `Model` class uses `__slots__` [thinc/model.py:70-83]() to lock attribute assignment. The declared slots are:

| Slot | Type | Description |
|---|---|---|
| `name` | `str` | Layer name |
| `id` | `int` | Unique model ID |
| `ops` | `Ops` | Active backend |
| `_func` | `Callable` | Forward function |
| `init` | `Callable` | Initialization function |
| `_params` | `ParamServer` | External parameter store |
| `_dims` | `Dict[str, Optional[int]]` | Named dimensions |
| `_attrs` | `Dict[str, Any]` | Arbitrary attributes |
| `_refs` | `Dict[str, Optional[Model]]` | Named node references |
| `_layers` | `List[Model]` | Child layers |
| `_shims` | `List[Shim]` | External framework shims |
| `_has_params` | `Dict[str, Optional[bool]]` | Parameter registration state |

Sources: [thinc/model.py:70-83]()

---

## Properties

| Property | Returns | Description |
|---|---|---|
| `layers` | `List[Model]` | Child layers (can be appended to) |
| `shims` | `List[Shim]` | Shim objects |
| `attrs` | `Dict[str, Any]` | Attribute dict |
| `param_names` | `Tuple[str, ...]` | All registered param names |
| `grad_names` | `Tuple[str, ...]` | Param names that currently have a gradient |
| `dim_names` | `Tuple[str, ...]` | All registered dim names |
| `ref_names` | `Tuple[str, ...]` | All registered ref names |

Sources: [thinc/model.py:124-160]()

---

## Summary of Key Methods

```mermaid
graph LR
    subgraph "Lifecycle"
        init["initialize(X, Y)"]
        begin["begin_update(X)"]
        predict["predict(X)"]
        finish["finish_update(optimizer)"]
        call["__call__(X, is_train)"]
    end

    subgraph "Parameters"
        gp["get_param(name)"]
        sp["set_param(name, value)"]
        hp["has_param(name)"]
        gg["get_grad(name)"]
        sg["set_grad(name, value)"]
        ig["inc_grad(name, value)"]
        get_grads["get_gradients()"]
    end

    subgraph "Serialization"
        td["to_dict()"]
        fd["from_dict(msg)"]
        tb["to_bytes()"]
        fb["from_bytes(data)"]
        tdk["to_disk(path)"]
        fdk["from_disk(path)"]
    end

    subgraph "Graph"
        walk["walk(order)"]
        remove["remove_node(node)"]
        replace["replace_node(old, new)"]
        copy["copy()"]
    end

    subgraph "Device"
        togpu["to_gpu(gpu_id)"]
        tocpu["to_cpu()"]
        toops["_to_ops(ops)"]
    end

    togpu --> toops
    tocpu --> toops
    tb --> td
    fb --> fd
    tdk --> tb
    fdk --> fb
```

Sources: [thinc/model.py]()

---

# Page: Types and Data Structures

# Types and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/__init__.py](thinc/backends/__init__.py)
- [thinc/tests/model/test_validation.py](thinc/tests/model/test_validation.py)
- [thinc/tests/test_types.py](thinc/tests/test_types.py)
- [thinc/types.py](thinc/types.py)
- [thinc/util.py](thinc/util.py)

</details>



This page documents `thinc/types.py`: the array type protocols, type aliases, and container dataclasses that form the data-passing contract across the entire library. These types appear in layer signatures, backend method signatures, and forward function type annotations.

For how these types flow through a model's `forward` function, see the `Model` class documentation in [3.1](). For how backend methods allocate and manipulate these array types, see [4.1]().

---

## Overview

`thinc/types.py` provides three categories of definitions:

| Category | What it defines |
|---|---|
| Array protocol classes | Abstract structural types for N-dimensional arrays |
| Type aliases | Union shortcuts (`FloatsXd`, `IntsXd`, `ArrayXd`, etc.) |
| Container dataclasses | `Ragged`, `Padded`, `ArgsKwargs`, `SizedGenerator` |

These types are backend-agnostic: a `Floats2d` is satisfied by both a `numpy.ndarray` and a `cupy.ndarray`. The protocols describe the interface, not the implementation.

---

## Array Type System

### Class Hierarchy

The array types form a two-axis hierarchy: *element type* (float vs. int) × *number of dimensions* (1–4).

**Array type class hierarchy**

```mermaid
graph TD
    A["_Array\n(Sized, Container)\nthinc/types.py:130"]
    B["_Floats\nthinc/types.py:345"]
    C["_Ints\nthinc/types.py:356"]
    D1["_Array1d\nthinc/types.py:384"]
    D2["_Array2d\nthinc/types.py:552"]
    D3["_Array3d\nthinc/types.py:710"]
    D4["_Array4d\nthinc/types.py:880"]
    F1["Floats1d\nthinc/types.py:449"]
    F2["Floats2d\nthinc/types.py:612"]
    F3["Floats3d\nthinc/types.py:762"]
    F4["Floats4d\nthinc/types.py:924"]
    I1["Ints1d\nthinc/types.py:500"]
    I2["Ints2d\nthinc/types.py:663"]
    I3["Ints3d\nthinc/types.py:821"]
    I4["Ints4d\nthinc/types.py:994"]

    A --> B
    A --> C
    A --> D1
    A --> D2
    A --> D3
    A --> D4
    D1 & B --> F1
    D1 & C --> I1
    D2 & B --> F2
    D2 & C --> I2
    D3 & B --> F3
    D3 & C --> I3
    D4 & B --> F4
    D4 & C --> I4
```

Sources: [thinc/types.py:130-365](), [thinc/types.py:449-1061]()

---

### The `_Array` Base Class

`_Array` [thinc/types.py:130-343]() is an abstract class (inheriting `Sized` and `Container`) that declares the full array interface: shape, dtype, ndim, strides, standard arithmetic operators, indexing, and reduction methods like `sum`, `max`, `min`. Concrete subclasses provide overloads that encode the exact return type depending on indexing mode. For example, indexing a `Floats2d` with a scalar pair returns `float`; indexing with a slice returns `Floats2d`.

`_Floats` [thinc/types.py:345-364]() and `_Ints` [thinc/types.py:356-364]() specialize `_Array` by constraining `dtype` to `DTypesFloat` or `DTypesInt` respectively.

---

### Concrete Array Classes

| Class | Dimensions | Dtype | `shape` type |
|---|---|---|---|
| `Floats1d` | 1 | float | `Tuple[int]` |
| `Floats2d` | 2 | float | `Tuple[int, int]` |
| `Floats3d` | 3 | float | `Tuple[int, int, int]` |
| `Floats4d` | 4 | float | `Tuple[int, int, int, int]` |
| `Ints1d` | 1 | int | `Tuple[int]` |
| `Ints2d` | 2 | int | `Tuple[int, int]` |
| `Ints3d` | 3 | int | `Tuple[int, int, int]` |
| `Ints4d` | 4 | int | `Tuple[int, int, int, int]` |

All eight classes are abstract protocols, not runtime types. At runtime, they are satisfied by `numpy.ndarray` or `cupy.ndarray` with matching dimensionality and dtype. The classes carry `__get_pydantic_core_schema__` (for 1d and 2d) or `__get_validators__` (for 3d and 4d) methods for pydantic integration, though runtime validation is currently disabled pending pydantic v2 compatibility work [thinc/tests/test_types.py:22-56]().

Sources: [thinc/types.py:449-1061]()

---

### Type Aliases

[thinc/types.py:40-59]() defines a flat set of Union aliases for use in function signatures:

```
FloatsXd  = Union[Floats1d, Floats2d, Floats3d, Floats4d]
IntsXd    = Union[Ints1d,   Ints2d,   Ints3d,   Ints4d  ]
ArrayXd   = Union[FloatsXd, IntsXd]

Array1d   = Union[Floats1d, Ints1d]
Array2d   = Union[Floats2d, Ints2d]
...

List1d    = Union[List[Floats1d], List[Ints1d]]
...

Batchable = Union[Ragged, Padded, ArrayXd, List, Tuple]
```

`ArrayXd` is the catch-all for any array value passed between layers. `FloatsXd` is used specifically where gradients or weights are expected. `IntsXd` is used for indices and integer labels.

Additional scalar-type aliases:

| Alias | Definition |
|---|---|
| `DTypes` | `Literal["f", "i", "float16", "float32", "float64", "int32", "int64", "uint32", "uint64"]` |
| `DTypesFloat` | subset of `DTypes` for floats |
| `DTypesInt` | subset of `DTypes` for ints |
| `Shape` | `Tuple[int, ...]` |
| `DeviceTypes` | `Literal["cpu", "gpu", "tpu"]` |
| `Xp` | `Union[numpy, cupy]` |

Sources: [thinc/types.py:40-59]()

---

## Container Dataclasses

Beyond raw arrays, thinc defines three structured containers for passing batched data through layers.

**Container data structures and their fields**

```mermaid
classDiagram
    class Ragged {
        +data: FloatsXd | IntsXd
        +lengths: Ints1d
        +dataXd
    }
    class Padded {
        +data: FloatsXd
        +size_at_t: Ints1d
        +lengths: Ints1d
        +indices: Ints1d
    }
    class ArgsKwargs {
        +args: Tuple
        +kwargs: Dict
        +from_items(items) ArgsKwargs
        +items() List
    }
```

Sources: [thinc/types.py:1093-1200]()

---

### `Ragged`

`Ragged` is a dataclass for representing a batch of **variable-length sequences** where sequences have different numbers of rows but the same number of columns.

**Fields:**

| Field | Type | Description |
|---|---|---|
| `data` | `FloatsXd` or `IntsXd` | All sequences concatenated row-by-row into one 2D array |
| `lengths` | `Ints1d` | Number of rows belonging to each sequence; `lengths.sum() == len(data)` |

**Memory layout:**

```mermaid
graph LR
    subgraph "Ragged.data shape: (sum_of_lengths, features)"
        R1["seq0_row0\nseq0_row1"]
        R2["seq1_row0"]
        R3["seq2_row0\nseq2_row1\nseq2_row2"]
    end
    L["Ragged.lengths\n[2, 1, 3]"] --> R1
    L --> R2
    L --> R3
```

**When to use `Ragged`:** Pass `Ragged` between layers that process token-level or word-level representations where documents or sentences have different numbers of tokens. Layers like `reduce_mean`, `reduce_max`, and `reduce_sum` accept `Ragged` and pool over each sub-sequence, outputting a 2D array (one row per sequence). The `list2ragged` and `ragged2list` layers convert between `List[Floats2d]` and `Ragged`.

Sources: [thinc/types.py:1109-1160](), [thinc/util.py:288-313]()

---

### `Padded`

`Padded` is a dataclass for representing a batch of **fixed-length, zero-padded sequences**, sorted in descending order by length. It is the input/output format for RNN layers.

**Fields:**

| Field | Type | Description |
|---|---|---|
| `data` | `FloatsXd` | Shape `(steps, batch, features)` — time-major ordering |
| `size_at_t` | `Ints1d` | `size_at_t[t]` is the number of sequences active at timestep `t`; used to slice `data[:, :size_at_t[t]]` |
| `lengths` | `Ints1d` | Original lengths of each sequence, sorted descending |
| `indices` | `Ints1d` | Original position of each sequence before sorting, for inverse reordering |

**Memory layout:**

```mermaid
graph TB
    subgraph "Padded.data shape: (max_len, batch, features)"
        T0["t=0: all 3 seqs"]
        T1["t=1: 2 seqs (size_at_t[1]=2)"]
        T2["t=2: 1 seq  (size_at_t[2]=1)"]
    end
    S["size_at_t = [3, 2, 1]"] --> T0
    S --> T1
    S --> T2
    L["lengths = [3, 2, 1]"] --- S
    I["indices = [orig positions]"] --- L
```

**When to use `Padded`:** Used with LSTM layers (`LSTM.v1`, `PyTorchLSTM.v1`). The `list2padded` backend method (also exposed as `ops.list2padded`) converts a list of variable-length 2D arrays into a `Padded` object. The reverse is `ops.padded2list`. The `with_padded` layer adapter wraps any model to accept `Padded` input.

Sources: [thinc/types.py:1110-1180](), [thinc/util.py:288-313]()

---

### Conversion Between `Ragged` and `Padded`

Both `Ragged` and `Padded` represent batches of variable-length sequences. The key difference is the memory layout and use case:

| Property | `Ragged` | `Padded` |
|---|---|---|
| Memory layout | Packed (no padding) | Time-major 3D with zero padding |
| Order of sequences | Arbitrary | Sorted descending by length |
| Primary use | Token-level pooling layers | Recurrent (LSTM) layers |
| Batch axis | Implicit, encoded in `lengths` | `data[:, batch_idx, :]` |

**Conversion path:**

```mermaid
flowchart LR
    LL["List[Floats2d]"]
    R["Ragged\n(via list2ragged)"]
    P["Padded\n(via ops.list2padded)"]
    LL -->|"ops.list2ragged"| R
    LL -->|"ops.list2padded"| P
    R -->|"ragged2list + list2padded"| P
    P -->|"ops.padded2list"| LL
```

The `get_width` utility function [thinc/util.py:288-313]() handles all three container types, delegating to `get_width(X.data)` for both `Ragged` and `Padded`.

Sources: [thinc/util.py:288-313]()

---

### `ArgsKwargs`

`ArgsKwargs` [thinc/types.py:1064-1107]() is a dataclass that bundles positional and keyword arguments together. It is used primarily in the PyTorch and other external framework integrations (see [8.1]()) to pass heterogeneous inputs through a shim.

**Fields:**

| Field | Type | Description |
|---|---|---|
| `args` | `Tuple[Any, ...]` | Positional arguments |
| `kwargs` | `Dict[str, Any]` | Keyword arguments |

**Key methods:**

- `from_items(items)` — class method that reconstructs an `ArgsKwargs` from the output of `items()`
- `items()` — returns `args` and `kwargs` in a traversable form

`convert_recursive` and `iterate_recursive` in `thinc/util.py` [thinc/util.py:337-380]() have native support for `ArgsKwargs`, allowing tensor conversion functions to be applied recursively through nested `ArgsKwargs` structures during cross-framework tensor transfer.

Sources: [thinc/types.py:1064-1107](), [thinc/util.py:337-380]()

---

## Supporting Types

| Type | Location | Description |
|---|---|---|
| `Generator` | [thinc/types.py:1076-1090]() | Custom `Iterator` subclass; pydantic-validatable |
| `SizedGenerator` | [thinc/types.py:1093-1107]() | Generator with a known `__len__`; stores a factory callable and a length |
| `Batchable` | [thinc/types.py:41]() | Union alias covering all batch-passable types |
| `Decorator` | [thinc/types.py:1067-1070]() | Protocol for registry decorator functions |
| `Pairs` | thinc/types.py | Container for paired input/output data |

---

## Pydantic Schema Integration

Each concrete array class implements `__get_pydantic_core_schema__` (for `Floats1d`, `Floats2d`, `Ints1d`, `Ints2d`) or the older `__get_validators__` (for 3d and 4d variants), enabling use of these types in pydantic models and the thinc configuration system. Validation checks `ndim` and `dtype` prefix (`"f"` for float, `"i"` for int).

As of the current codebase state, runtime validation via pydantic v2 is disabled pending a compatibility fix [thinc/tests/test_types.py:22-56](). The `validate_fwd_input_output` function in `thinc/util.py` [thinc/util.py:547-588]() also has its type-checking body commented out for the same reason.

Sources: [thinc/types.py:130-136](), [thinc/types.py:384-390](), [thinc/tests/test_types.py:22-56](), [thinc/util.py:547-588]()

---

# Page: Backends

# Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/__init__.py](thinc/backends/__init__.py)
- [thinc/backends/_custom_kernels.cu](thinc/backends/_custom_kernels.cu)
- [thinc/backends/_custom_kernels.py](thinc/backends/_custom_kernels.py)
- [thinc/backends/cpu_kernels.hh](thinc/backends/cpu_kernels.hh)
- [thinc/backends/cupy_ops.py](thinc/backends/cupy_ops.py)
- [thinc/backends/numpy_ops.pxd](thinc/backends/numpy_ops.pxd)
- [thinc/backends/numpy_ops.pyx](thinc/backends/numpy_ops.pyx)
- [thinc/backends/ops.py](thinc/backends/ops.py)
- [thinc/tests/backends/test_ops.py](thinc/tests/backends/test_ops.py)
- [thinc/tests/model/test_validation.py](thinc/tests/model/test_validation.py)
- [thinc/tests/test_types.py](thinc/tests/test_types.py)
- [thinc/types.py](thinc/types.py)
- [thinc/util.py](thinc/util.py)
- [website/docs/api-backends.md](website/docs/api-backends.md)

</details>



This page introduces thinc's hardware-abstraction layer: the `Ops` class hierarchy, the concrete CPU and GPU backend implementations, and the API for selecting and switching backends at runtime. The information here is a summary; detailed documentation for each topic is in the sub-pages:

- For the full `Ops` method reference, see [The Ops Interface](#4.1).
- For CPU-specific kernels and BLIS integration, see [NumpyOps: CPU Backend](#4.2).
- For GPU-specific CUDA kernels and CuPy integration, see [CupyOps: GPU Backend](#4.3).
- For backend selection functions and context managers, see [Backend Management](#4.4).

---

## Purpose

Every `Model` in thinc performs array operations through an `Ops` instance attached to it as `model.ops`. The `Ops` abstraction decouples layer code from the underlying hardware: a layer that calls `model.ops.gemm(...)` works identically whether the model is running on a CPU with NumPy or a GPU with CuPy. The backend system also manages which backend is active globally, and provides utilities for switching between them.

---

## Class Hierarchy

**Diagram: Ops class hierarchy and their source files**

```mermaid
graph TD
    Ops["Ops\nthinc/backends/ops.py\nBase class"]
    NumpyOps["NumpyOps\nthinc/backends/numpy_ops.pyx\nCPU backend"]
    CupyOps["CupyOps\nthinc/backends/cupy_ops.py\nCUDA GPU backend"]
    MPSOps["MPSOps\nthinc/backends/mps_ops.py\nApple MPS backend"]
    AppleOps["AppleOps\nthinc_apple_ops (external)\nApple CPU backend"]

    Ops --> NumpyOps
    Ops --> CupyOps
    Ops --> MPSOps
    NumpyOps --> AppleOps
```

Sources: [thinc/backends/ops.py:60-66](), [thinc/backends/numpy_ops.pyx:47-63](), [thinc/backends/cupy_ops.py:20-31](), [thinc/backends/__init__.py:82-112]()

| Class | File | Device | Array Module |
|---|---|---|---|
| `Ops` | `thinc/backends/ops.py` | base/CPU | `numpy` |
| `NumpyOps` | `thinc/backends/numpy_ops.pyx` | CPU | `numpy` |
| `CupyOps` | `thinc/backends/cupy_ops.py` | CUDA GPU | `cupy` |
| `MPSOps` | `thinc/backends/mps_ops.py` | Apple MPS | `numpy`/torch |
| `AppleOps` | `thinc_apple_ops` (plugin) | Apple CPU | `numpy` |

---

## The `Ops` Base Class

`Ops` is defined in [thinc/backends/ops.py:60-66](). It sets two class-level attributes:

- `name = "base"` — a string identifier used by the registry.
- `xp = numpy` — the array module. Subclasses override this (`cupy` for `CupyOps`).

Every method on `Ops` has a default implementation that uses `self.xp`. Subclasses selectively override methods to provide faster implementations using Cython, BLIS, or CUDA kernels.

**Diagram: How Models access and use the Ops interface**

```mermaid
flowchart LR
    ModelInstance["model.ops\nOps instance"]
    xp["ops.xp\nnumpy or cupy"]
    alloc["ops.alloc / ops.alloc2f\narray allocation"]
    gemm["ops.gemm\nmatrix multiply"]
    activations["ops.relu / ops.gelu\n/ ops.softmax / ..."]
    seq["ops.seq2col\n/ ops.flatten\n/ ops.pad"]
    batch["ops.minibatch\n/ ops.multibatch"]

    ModelInstance --> xp
    ModelInstance --> alloc
    ModelInstance --> gemm
    ModelInstance --> activations
    ModelInstance --> seq
    ModelInstance --> batch
```

Sources: [thinc/backends/ops.py:60-265]()

### Key Method Categories

| Category | Representative Methods |
|---|---|
| Allocation | `alloc`, `alloc1f`, `alloc2f`, `alloc3f`, `alloc4f`, `alloc_f`, `alloc1i`, `alloc2i` |
| Array conversion | `asarray`, `asarray2f`, `asarray1i`, `as_contig`, `to_numpy` |
| Linear algebra | `gemm`, `affine` |
| Activations (forward) | `relu`, `gelu`, `gelu_approx`, `softmax`, `sigmoid`, `mish`, `swish`, `dish`, `maxout` |
| Activations (backward) | `backprop_relu`, `backprop_gelu`, `backprop_softmax`, `backprop_mish`, ... |
| Sequence ops | `seq2col`, `backprop_seq2col`, `flatten`, `unflatten`, `pad`, `unpad` |
| Padded sequences | `list2padded`, `padded2list` |
| Reduction | `reduce_mean`, `reduce_sum`, `reduce_max`, `reduce_first`, `reduce_last` |
| Batching | `minibatch`, `multibatch` |
| Misc | `get_dropout_mask`, `hash`, `scatter_add`, `gather_add`, `adam`, `position_encode` |

---

## NumpyOps: CPU Backend

`NumpyOps` is compiled from [thinc/backends/numpy_ops.pyx](). It overrides performance-critical methods with:

1. **BLIS** — single-threaded GEMM via `blis.py.gemm`, activated when `use_blis=True` (the default). Controlled by the `use_blis` attribute. Falls back to `super().gemm()` if BLIS is unavailable.
2. **Cython kernels** — typed, low-level implementations of `relu`, `backprop_relu`, `mish`, `backprop_mish`, `maxout`, `backprop_maxout`, `seq2col`, `backprop_seq2col`, `reduce_mean`, `reduce_sum`, `reduce_max`, `hash`.
3. **C++ kernels** — the Cython code calls into [thinc/backends/cpu_kernels.hh](), a templated C++ header with functions like `cpu_relu`, `cpu_mish`, `cpu_maxout`, `cpu_reduce_mean`, `seq2col`, etc.

The `cblas()` method returns a `CBlas` object (from [thinc/backends/cblas.pyx]()), which provides a table of C BLAS function pointers used in the sparse linear layer.

**Diagram: NumpyOps kernel dispatch**

```mermaid
flowchart TD
    NumpyOpsMethod["NumpyOps method\ne.g. relu, gemm, seq2col"]
    dtypeCheck{"dtype == float32\nor float64?"}
    BlisCheck{"use_blis == True?"}
    CythonKernel["Cython kernel\nnumpy_ops.pyx"]
    CppKernel["C++ template\ncpu_kernels.hh"]
    BlisGemm["blis.py.gemm"]
    BaseOps["Ops base class\nnumpy fallback"]

    NumpyOpsMethod --> dtypeCheck
    dtypeCheck -- yes --> BlisCheck
    dtypeCheck -- no --> BaseOps
    BlisCheck -- gemm + yes --> BlisGemm
    BlisCheck -- other methods --> CythonKernel
    CythonKernel --> CppKernel
    BlisCheck -- gemm + no --> BaseOps
```

Sources: [thinc/backends/numpy_ops.pyx:91-103](), [thinc/backends/numpy_ops.pyx:104-116](), [thinc/backends/cpu_kernels.hh:1-50]()

---

## CupyOps: GPU Backend

`CupyOps` is defined in [thinc/backends/cupy_ops.py:20-31](). It sets `xp = cupy` and overrides methods to dispatch to custom CUDA kernels when the input dtype is `float32` or `float64`. For other dtypes it falls back to `super()` (i.e., the `Ops` base).

Custom CUDA kernels are written in [thinc/backends/_custom_kernels.cu]() and compiled via `cupy.RawModule` in [thinc/backends/_custom_kernels.py:64-70](). Each kernel is wrapped by a `LazyKernel` object that defers compilation to first use.

**Diagram: CupyOps kernel dispatch**

```mermaid
flowchart TD
    CupyOpsMethod["CupyOps method\ne.g. gelu, maxout, seq2col"]
    dtypeCheck{"dtype in\nfloat32 / float64?"}
    CustomKernel["cupy.RawKernel\n_custom_kernels.cu"]
    LazyKernel["LazyKernel wrapper\n_custom_kernels.py"]
    BaseOps["Ops base class\ncupy fallback"]
    CublasNorm["cublas.nrm2\nfor clip_gradient"]

    CupyOpsMethod --> dtypeCheck
    dtypeCheck -- yes --> LazyKernel
    LazyKernel --> CustomKernel
    dtypeCheck -- no --> BaseOps
    CupyOpsMethod -- clip_gradient --> CublasNorm
```

Sources: [thinc/backends/cupy_ops.py:46-284](), [thinc/backends/_custom_kernels.py:73-172](), [thinc/backends/_custom_kernels.cu:1-60]()

### Kernels provided by `_custom_kernels.cu`

| Kernel | Forward | Backward |
|---|---|---|
| `seq2col` | ✓ | ✓ |
| `pad` | ✓ | — |
| `gather_add` | ✓ | — |
| `maxout` | ✓ | ✓ |
| `clipped_linear` | ✓ | ✓ |
| `dish` | ✓ | ✓ |
| `gelu` | ✓ | ✓ |
| `mish` | ✓ | ✓ |
| `swish` | ✓ | ✓ |
| `hard_swish` | — | ✓ |
| `hard_swish_mobilenet` | — | ✓ |
| `reduce_sum` | ✓ | ✓ |
| `reduce_mean` | ✓ | ✓ |
| `reduce_max` | ✓ | ✓ |

`CupyOps` also uses cuBLAS via the `cublas` import for computing the Frobenius norm inside `clip_gradient` [thinc/backends/cupy_ops.py:254-264]().

The `adam` optimizer step is implemented as a `cupy.ElementwiseKernel` defined at [thinc/backends/cupy_ops.py:351-358]().

---

## Backend Management

The active backend is stored in a `ContextVar` called `context_ops` defined in [thinc/backends/__init__.py:22](). All functions for inspecting or changing the backend live in [thinc/backends/__init__.py]() and [thinc/util.py]().

**Diagram: Backend management function relationships**

```mermaid
flowchart LR
    get_current_ops["get_current_ops()\nreturns active Ops"]
    set_current_ops["set_current_ops(ops)\nsets context_ops ContextVar"]
    get_ops["get_ops(name)\nlooks up by ops.name in registry"]
    use_ops["use_ops(name)\ncontext manager, restores on exit"]
    require_cpu["require_cpu()\nsets NumpyOps as active"]
    prefer_gpu["prefer_gpu(gpu_id)\nuses GPU if available"]
    require_gpu["require_gpu(gpu_id)\nraises if no GPU"]
    set_active_gpu["set_active_gpu(gpu_id)\nsets cupy + torch device"]
    context_ops["context_ops\nContextVar[Optional[Ops]]"]

    get_current_ops --> context_ops
    set_current_ops --> context_ops
    get_ops --> registry["registry.ops\n(all registered backends)"]
    use_ops --> get_ops
    use_ops --> set_current_ops
    require_cpu --> set_current_ops
    require_gpu --> set_current_ops
    require_gpu --> set_active_gpu
    prefer_gpu --> require_gpu
```

Sources: [thinc/backends/__init__.py:93-143](), [thinc/util.py:200-235]()

### Function Reference

| Function | Location | Description |
|---|---|---|
| `get_current_ops()` | `thinc/backends/__init__.py` | Returns the currently active `Ops` instance. Initializes to CPU if not set. |
| `set_current_ops(ops)` | `thinc/backends/__init__.py` | Sets the active `Ops` instance in the `ContextVar`. |
| `get_ops(name)` | `thinc/backends/__init__.py` | Instantiates an `Ops` by name. The special name `"cpu"` returns the best CPU backend (including `AppleOps` if installed). |
| `use_ops(name)` | `thinc/backends/__init__.py` | Context manager that temporarily sets the active backend and restores it on exit. |
| `require_cpu()` | `thinc/util.py` | Forces CPU execution. |
| `prefer_gpu(gpu_id)` | `thinc/util.py` | Enables GPU if available, returns `True`/`False`. |
| `require_gpu(gpu_id)` | `thinc/util.py` | Enables GPU, raises `ValueError` if unavailable. |
| `set_active_gpu(gpu_id)` | `thinc/util.py` | Sets the active CUDA device in both CuPy and PyTorch. |
| `get_array_ops(arr)` | `thinc/backends/__init__.py` | Returns `CupyOps` for a CuPy array, `NumpyOps` otherwise. |

### GPU Memory Allocators

When running PyTorch and CuPy together, their separate memory pools can cause out-of-memory errors. Two functions in [thinc/backends/__init__.py:44-79]() route CuPy's allocator through PyTorch or TensorFlow:

- `use_pytorch_for_gpu_memory()` — sets `cupy.cuda.set_allocator` to a PyTorch-backed pool (`cupy_pytorch_allocator` from `thinc/backends/_cupy_allocators.py`).
- `use_tensorflow_for_gpu_memory()` — sets `cupy.cuda.set_allocator` to a TensorFlow-backed pool.
- `set_gpu_allocator("pytorch" | "tensorflow")` — dispatches to one of the above.

---

## Backend Registration

All concrete `Ops` subclasses are registered in `registry.ops` using the `@registry.ops("Name")` decorator. This means `get_ops("numpy")` will return a `NumpyOps()` instance, and `get_ops("cupy")` will return a `CupyOps()` instance.

```
@registry.ops("NumpyOps")   # thinc/backends/numpy_ops.pyx:47
class NumpyOps(Ops): ...

@registry.ops("CupyOps")   # thinc/backends/cupy_ops.py:20
class CupyOps(Ops): ...
```

The `get_ops("cpu")` function also checks for optionally-installed backends by name, preferring `"apple"` or `"bigendian"` over plain `"numpy"` when they are present [thinc/backends/__init__.py:93-112]().

---

## How Models Pick Up the Backend

When a `Model` is constructed, it receives the `Ops` instance that was current at construction time. After construction, the model's `ops` attribute is fixed to that instance. Device transfer methods (`to_gpu`, `to_cpu`) replace the `ops` attribute and move parameter arrays to the target device.

This means `set_current_ops` (or `require_gpu`) should be called *before* constructing models if GPU execution is desired. See [The Model Class](#3.1) for how `model.ops` is set and used.

Sources: [thinc/backends/__init__.py:22-28](), [thinc/backends/ops.py:60-70]()

---

# Page: The Ops Interface

# The Ops Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/_custom_kernels.cu](thinc/backends/_custom_kernels.cu)
- [thinc/backends/_custom_kernels.py](thinc/backends/_custom_kernels.py)
- [thinc/backends/cpu_kernels.hh](thinc/backends/cpu_kernels.hh)
- [thinc/backends/cupy_ops.py](thinc/backends/cupy_ops.py)
- [thinc/backends/numpy_ops.pxd](thinc/backends/numpy_ops.pxd)
- [thinc/backends/numpy_ops.pyx](thinc/backends/numpy_ops.pyx)
- [thinc/backends/ops.py](thinc/backends/ops.py)
- [thinc/tests/backends/test_ops.py](thinc/tests/backends/test_ops.py)
- [website/docs/api-backends.md](website/docs/api-backends.md)

</details>



This page documents the `Ops` base class defined in [thinc/backends/ops.py](), which is the hardware-abstraction layer for all array operations in thinc. `Ops` defines the contract that every backend must fulfill. Concrete implementations — `NumpyOps` for CPU and `CupyOps` for GPU — are covered in pages [4.2](#4.2) and [4.3](#4.3) respectively. For information on selecting and switching backends at runtime, see [4.4](#4.4). For the array type aliases (`FloatsXd`, `Padded`, `Ragged`, etc.) used throughout the method signatures, see [3.2](#3.2).

---

## Role in the System

Every `Model` instance holds a reference to an `Ops` object at `model.ops`. Layers use `model.ops` to allocate arrays, run matrix multiplications, apply activations, and pack/unpack sequences — without knowing whether execution is happening on CPU or GPU. The `Ops` class is the single interface point that makes this possible.

**Class hierarchy overview:**

```mermaid
graph TD
    ops_py["thinc/backends/ops.py\n(Ops)"]
    numpy_ops["thinc/backends/numpy_ops.pyx\n(NumpyOps)"]
    cupy_ops["thinc/backends/cupy_ops.py\n(CupyOps)"]
    model["thinc/model.py\n(Model.ops)"]

    ops_py --> numpy_ops
    ops_py --> cupy_ops
    model --> ops_py
    model --> numpy_ops
    model --> cupy_ops
```

Sources: [thinc/backends/ops.py:60-66](), [thinc/backends/numpy_ops.pyx:48-63](), [thinc/backends/cupy_ops.py:21-29]()

---

## Class Attributes

The `Ops` class is defined at [thinc/backends/ops.py:60-68]() and exposes four core attributes:

| Attribute | Type | Description |
|---|---|---|
| `name` | `str` | Backend identifier. `"base"` on `Ops`, `"numpy"` on `NumpyOps`, `"cupy"` on `CupyOps`. |
| `xp` | `Xp` | The numpy-like array module — `numpy` or `cupy`. Used by layer code as `ops.xp`. |
| `device_type` | `DeviceTypes` | One of `"cpu"`, `"gpu"`, or `"tpu"`. Set in `__init__`. |
| `device_id` | `int` | Device index. `-1` for CPU. |

The `xp` attribute is the key that lets most layer code be hardware-agnostic: any operation available on `numpy` is also available on `cupy` under the same name, so writing `ops.xp.exp(X)` works on both CPU and GPU.

Sources: [thinc/backends/ops.py:60-68](), [website/docs/api-backends.md:55-63]()

---

## Method Categories

The methods on `Ops` fall into seven functional categories. The table below maps category names to the specific methods that implement them.

| Category | Methods |
|---|---|
| **Allocation** | `alloc`, `alloc1f/2f/3f/4f`, `alloc_f`, `alloc1i/2i/3i/4i`, `alloc_i` |
| **Array conversion** | `asarray`, `asarray1f/2f/3f/4f`, `asarray_f`, `asarray1i/2i/3i/4i`, `asarray_i`, `as_contig`, `to_numpy` |
| **Reshape** | `reshape`, `reshape1/2/3/4`, `reshape1f/2f/3f/4f`, `reshape_f`, `reshape1i/2i/3i/4i`, `reshape_i` |
| **Linear algebra** | `gemm`, `affine`, `tile` |
| **Activations** | `relu`, `sigmoid`, `softmax`, `maxout`, `mish`, `gelu`, `gelu_approx`, `swish`, `dish`, `hard_sigmoid`, `hard_tanh`, `hard_swish`, `hard_swish_mobilenet`, `relu_k`, `clipped_linear` |
| **Sequence packing** | `flatten`, `unflatten`, `pad`, `unpad`, `list2padded`, `padded2list`, `seq2col`, `backprop_seq2col` |
| **Training utilities** | `get_dropout_mask`, `adam`, `clip_gradient`, `minibatch`, `multibatch` |

Each activation method also has a paired `backprop_*` method for use in the backward pass (e.g., `backprop_relu`, `backprop_softmax`, `backprop_gelu`).

**Method category to code symbol map:**

```mermaid
graph LR
    subgraph "Ops (thinc/backends/ops.py)"
        alloc["alloc / alloc1f / alloc2f ..."]
        asarray["asarray / as_contig"]
        reshape["reshape / reshape2f ..."]
        gemm["gemm / affine"]
        acts["relu / sigmoid / softmax\ngelu / mish / swish / dish\nhard_sigmoid / hard_tanh\nhard_swish / clipped_linear / maxout"]
        seq["flatten / unflatten\npad / unpad\nlist2padded / padded2list\nseq2col / backprop_seq2col"]
        train["get_dropout_mask / adam\nminibatch / multibatch"]
    end
```

Sources: [thinc/backends/ops.py:499-615](), [thinc/backends/ops.py:235-265](), [thinc/backends/ops.py:267-430](), [thinc/backends/ops.py:773-900]()

---

## Allocation Methods

`alloc` is the primary method for creating zero-initialized arrays:

```python
# Signature
def alloc(self, shape: Shape, *, dtype: Optional[DTypes] = "float32", zeros: bool = True) -> Any
```

The typed convenience wrappers eliminate the need to cast:

| Method | Default dtype | Return type |
|---|---|---|
| `alloc1f(d0)` | `float32` | `Floats1d` |
| `alloc2f(d0, d1)` | `float32` | `Floats2d` |
| `alloc3f(d0, d1, d2)` | `float32` | `Floats3d` |
| `alloc4f(d0, d1, d2, d3)` | `float32` | `Floats4d` |
| `alloc_f(shape)` | `float32` | `FloatsXd` |
| `alloc1i(d0)` | `int32` | `Ints1d` |
| `alloc2i(d0, d1)` | `int32` | `Ints2d` |
| `alloc_i(shape)` | `int32` | `IntsXd` |

The `zeros=False` keyword is available on all variants and produces an uninitialized array via `xp.empty`.

Sources: [thinc/backends/ops.py:499-615]()

---

## Array Conversion Methods

`asarray` ensures data is in the correct array type for the current backend:

```python
def asarray(self, data, *, dtype: Optional[DTypes] = None) -> ArrayXd
```

In the base `Ops`, this falls back to `xp.array(data)`. `NumpyOps` additionally handles PyTorch tensors (via `.numpy()`) and CuPy arrays (via `.get()`). `CupyOps` adds handling for CUDA tensors from PyTorch, TensorFlow, and MXNet.

`as_contig` ensures C-contiguous memory layout, which is required by many BLAS and Cython kernel calls:

```python
def as_contig(self, data: ArrayT, dtype: Optional[DTypes] = None) -> ArrayT
```

It returns the input unchanged if it is already contiguous and the dtype matches.

Typed convenience wrappers follow the same pattern as `alloc`: `asarray1f`, `asarray2f`, `asarray_f`, `asarray1i`, `asarray2i`, etc.

Sources: [thinc/backends/ops.py:741-771](), [thinc/backends/numpy_ops.pyx:65-79](), [thinc/backends/cupy_ops.py:86-102]()

---

## Linear Algebra: `gemm` and `affine`

`gemm` performs General Matrix Multiplication (GeMM):

```python
def gemm(self, x: Floats2d, y: Floats2d, out: Optional[Floats2d] = None,
         trans1: bool = False, trans2: bool = False) -> Floats2d
```

The base implementation uses `xp.dot`. `NumpyOps` overrides it to call BLIS when `use_blis=True`. `CupyOps` overrides it to call cuBLAS via `cupy.dot` and raises an error if numpy arrays are passed accidentally.

`affine` is a thin wrapper over `gemm` that adds a bias vector:

```python
def affine(self, X: Floats2d, W: Floats2d, b: Floats1d) -> Floats2d
# Computes: Y = X @ W.T + b
```

Sources: [thinc/backends/ops.py:235-265](), [thinc/backends/numpy_ops.pyx:91-102](), [thinc/backends/cupy_ops.py:70-84]()

---

## Activation Functions

Every activation has a forward method and a corresponding `backprop_*` method. The `inplace` parameter, when `True`, writes the result into the input array to avoid an allocation.

**Activation functions defined on `Ops`:**

| Forward | Backward | Notes |
|---|---|---|
| `relu(X, inplace)` | `backprop_relu(dY, Y, inplace)` | `max(0, x)` |
| `sigmoid(X, inplace)` | `backprop_sigmoid(dY, Y, inplace)` | Clamps input to `[-20, 20]` |
| `softmax(x, inplace, axis, temperature)` | `backprop_softmax(Y, dY, axis, temperature)` | Per-row normalization |
| `softmax_sequences(Xs, lengths, ...)` | `backprop_softmax_sequences(dY, Y, lengths)` | Sequence-aware softmax |
| `maxout(X)` | `backprop_maxout(dY, which, P)` | Returns `(best, which)` |
| `relu_k(X, n, inplace)` | `backprop_relu_k(dY, X, n, inplace)` | Clipped ReLU (default n=6) |
| `gelu(X, inplace)` | `backprop_gelu(dY, X, inplace)` | Gaussian Error Linear Unit |
| `gelu_approx(X, inplace)` | `backprop_gelu_approx(dY, X, inplace)` | Tanh-based GELU approximation |
| `mish(X, threshold, inplace)` | `backprop_mish(dY, X, threshold, inplace)` | `x * tanh(softplus(x))` |
| `swish(X, inplace)` | `backprop_swish(dY, X, Y, inplace)` | `x * sigmoid(x)` |
| `dish(X, inplace)` | `backprop_dish(dY, X, inplace)` | DIsh activation |
| `hard_sigmoid(X, inplace)` | `backprop_hard_sigmoid(dY, X, inplace)` | `clip(0.2x + 0.5, 0, 1)` |
| `hard_tanh(X, inplace)` | `backprop_hard_tanh(dY, X, inplace)` | `clip(x, -1, 1)` |
| `hard_swish(X, inplace)` | `backprop_hard_swish(dY, X, inplace)` | `x * hard_sigmoid(x)` |
| `hard_swish_mobilenet(X, inplace)` | `backprop_hard_swish_mobilenet(dY, X, inplace)` | MobileNet variant |
| `clipped_linear(X, slope, offset, min_val, max_val, inplace)` | `backprop_clipped_linear(...)` | Parameterized base for `hard_*` |

The `clipped_linear` method is the generalized base — `hard_sigmoid`, `hard_tanh`, `relu_k`, and related activations are all implemented as calls to it.

Sources: [thinc/backends/ops.py:773-1055](), [thinc/backends/ops.py:888-897](), [thinc/backends/ops.py:914-972]()

---

## Sequence Packing Operations

Thinc frequently needs to convert between flat arrays and batches of variable-length sequences. The `Ops` class provides a complete set of paired operations for this.

**Sequence operation pairs:**

```mermaid
graph LR
    list_of_arrays["List[Array2d]"]
    flat_array["ArrayXd (concatenated)"]
    padded_3d["Array3d (padded)"]
    padded_obj["Padded (dataclass)"]
    col_array["Floats2d (windowed)"]

    list_of_arrays -- "flatten(X, pad, dtype)" --> flat_array
    flat_array -- "unflatten(X, lengths, pad)" --> list_of_arrays

    list_of_arrays -- "pad(seqs, round_to)" --> padded_3d
    padded_3d -- "unpad(padded, lengths)" --> list_of_arrays

    list_of_arrays -- "list2padded(seqs)" --> padded_obj
    padded_obj -- "padded2list(padded)" --> list_of_arrays

    flat_array -- "seq2col(seq, nW, lengths)" --> col_array
    col_array -- "backprop_seq2col(dY, nW, lengths)" --> flat_array
```

### `flatten` and `unflatten`

`flatten` concatenates a list of arrays into one. The optional `pad` argument inserts zero rows between items. `unflatten` reconstructs the list given the original lengths.

[thinc/backends/ops.py:319-379]()

### `pad` and `unpad`

`pad` takes a list of 2D arrays and produces a 3D array of shape `(batch, max_len, features)`, zero-filling shorter sequences. The `round_to` parameter pads the time dimension to the nearest multiple, which can improve GPU efficiency. `unpad` is the inverse.

[thinc/backends/ops.py:389-429]()

### `list2padded` and `padded2list`

These convert between a list of arrays and the `Padded` dataclass (see [3.2](#3.2)). `list2padded` sorts sequences by length (longest first, as required by LSTM implementations), pads them, and constructs the `size_at_t` lookup table. `padded2list` inverts the sort order using the stored indices.

[thinc/backends/ops.py:431-483]()

### `seq2col` and `backprop_seq2col`

`seq2col` transforms an `(M, N)` sequence into `(M, N*(nW*2+1))` by concatenating a sliding window of `nW` preceding and `nW` succeeding vectors around each position. This is used in convolutional-style text encoders. The optional `lengths` argument introduces sequence boundaries, preventing context from leaking across sequence boundaries in a packed batch.

[thinc/backends/ops.py:194-233]()

Sources: [thinc/backends/ops.py:194-483]()

---

## Minibatching

`minibatch` and `multibatch` handle splitting data into batches for training:

```python
def minibatch(
    self,
    size: Union[int, Generator],
    sequence: Batchable,
    *,
    shuffle: bool = False,
    buffer: int = 1,
) -> SizedGenerator
```

Both return a `SizedGenerator`, which exposes `__len__` so the caller can estimate epoch length. The `size` argument can be an integer or a generator of integers (useful with learning rate schedules). If `shuffle=True`, a shuffled index array is generated and used to slice the data, keeping pairs aligned when batching `X` and `Y` together via `multibatch`.

`multibatch` is identical but accepts multiple parallel sequences, yielding one batch per sequence in each step.

Sources: [thinc/backends/ops.py:84-173]()

---

## Training Utilities

| Method | Signature | Purpose |
|---|---|---|
| `get_dropout_mask` | `(shape, drop) -> FloatsXd` | Inverted-dropout mask. Returns all-ones if `drop <= 0`. |
| `adam` | `(weights, gradient, mom1, mom2, beta1, beta2, eps, learn_rate) -> tuple` | In-place Adam update. Zeros gradient after update. |
| `clip_gradient` | `(gradient, threshold) -> gradient` | Gradient norm clipping. |
| `position_encode` | `(N, D, period, out) -> FloatsXd` | Sinusoidal position encoding. |

Sources: [thinc/backends/ops.py:485-497](), [thinc/backends/numpy_ops.pyx:495-510](), [thinc/backends/cupy_ops.py:332-343]()

---

## LSTM Operations

The `Ops` class also contains the LSTM forward and backward passes, keeping them device-agnostic:

| Method | Description |
|---|---|
| `lstm_forward_training(params, H0, C0, X, size_at_t)` | Forward pass, returns `(Y, fwd_state)`. State needed for backward. |
| `lstm_forward_inference(params, H0, C0, X, size_at_t)` | Forward pass only, discards intermediate state. |
| `backprop_lstm(dY, lengths, params, fwd_state)` | Backward pass, returns `(dX, d_params)`. |

Sources: [thinc/backends/ops.py:858-886](), [thinc/backends/numpy_ops.pyx:135-163]()

---

## How Models Access Ops

When a `Model` is constructed, it receives an `Ops` instance. If none is provided explicitly, it picks up the currently active global backend (see [4.4](#4.4)):

```mermaid
flowchart TD
    user["User code: model.ops.alloc2f(10, 2)"]
    model_ops["Model.ops attribute"]
    ops_class["Ops subclass\n(NumpyOps or CupyOps)"]
    xp["ops.xp\n(numpy or cupy module)"]
    kernel["Backend kernel\n(Cython / CUDA / numpy)"]

    user --> model_ops
    model_ops --> ops_class
    ops_class --> xp
    ops_class --> kernel
```

Layer code should always use `model.ops` rather than importing `numpy` directly. This ensures that:

1. Array allocations use the correct device memory.
2. Custom kernels (Cython for CPU, CUDA for GPU) are dispatched correctly.
3. Backend switching (e.g., `use_ops("cpu")`) transparently affects all layers.

Sources: [website/docs/api-backends.md:6-18]()

---

## Subclass Consistency Contract

The test suite enforces a strict contract: every public method on `NumpyOps` and `CupyOps` must also exist on `Ops`, with identical parameter names and default values. This is verified in [thinc/tests/backends/test_ops.py:133-159]().

Subclasses are free to override any method for performance reasons (e.g., `NumpyOps.gemm` uses BLIS, `CupyOps.gelu` uses a custom CUDA kernel), but they may not add new public methods or change signatures.

Sources: [thinc/tests/backends/test_ops.py:133-159]()

---

# Page: NumpyOps: CPU Backend

# NumpyOps: CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmarks/mappers.py](examples/benchmarks/mappers.py)
- [thinc/backends/_custom_kernels.cu](thinc/backends/_custom_kernels.cu)
- [thinc/backends/_custom_kernels.py](thinc/backends/_custom_kernels.py)
- [thinc/backends/cblas.pxd](thinc/backends/cblas.pxd)
- [thinc/backends/cblas.pyx](thinc/backends/cblas.pyx)
- [thinc/backends/cpu_kernels.hh](thinc/backends/cpu_kernels.hh)
- [thinc/backends/cupy_ops.py](thinc/backends/cupy_ops.py)
- [thinc/backends/linalg.pyx](thinc/backends/linalg.pyx)
- [thinc/backends/numpy_ops.pxd](thinc/backends/numpy_ops.pxd)
- [thinc/backends/numpy_ops.pyx](thinc/backends/numpy_ops.pyx)
- [thinc/backends/ops.py](thinc/backends/ops.py)
- [thinc/extra/search.pxd](thinc/extra/search.pxd)
- [thinc/extra/search.pyx](thinc/extra/search.pyx)
- [thinc/extra/tests/c_test_search.pyx](thinc/extra/tests/c_test_search.pyx)
- [thinc/layers/premap_ids.pyx](thinc/layers/premap_ids.pyx)
- [thinc/layers/sparselinear.pyx](thinc/layers/sparselinear.pyx)
- [thinc/tests/backends/test_ops.py](thinc/tests/backends/test_ops.py)
- [thinc/tests/layers/test_mappers.py](thinc/tests/layers/test_mappers.py)
- [website/docs/api-backends.md](website/docs/api-backends.md)

</details>



This page documents `NumpyOps`, thinc's CPU-only backend. It covers the class definition, the optional BLIS integration for matrix multiplication, the Cython-compiled kernels in `numpy_ops.pyx`, the `CBlas` function-pointer table, and the C++ template kernels in `cpu_kernels.hh`.

For the abstract interface that `NumpyOps` implements, see [The Ops Interface (4.1)](#4.1). For the GPU-side counterpart, see [CupyOps: GPU Backend (4.3)](#4.3). For how to select and switch between backends at runtime, see [Backend Management (4.4)](#4.4).

---

## Overview

`NumpyOps` is a Cython class defined in [thinc/backends/numpy_ops.pyx:47-63]() that subclasses `Ops`. It uses `numpy` as its array module (`xp = numpy`) and executes all operations on CPU. Many of its methods replace the pure-Python base-class implementations in `Ops` with Cython-compiled loops or delegations to C++ kernels in `cpu_kernels.hh`. For GEMM, it optionally delegates to BLIS via the `use_blis` flag.

**Source files:**

| File | Role |
|---|---|
| `thinc/backends/numpy_ops.pyx` | `NumpyOps` class and all Cython kernels |
| `thinc/backends/numpy_ops.pxd` | Cython declarations and C++ extern declarations |
| `thinc/backends/cblas.pyx` | `CBlas` BLAS function-pointer table (Cython class) |
| `thinc/backends/cblas.pxd` | `CBlas` Cython header declarations |
| `thinc/backends/cpu_kernels.hh` | C++ template kernels included via Cython `extern` |
| `thinc/backends/linalg.pyx` | Thin wrapper attempting to import `blis.py` |
| `thinc/backends/ops.py` | `Ops` base class providing default implementations |

Sources: [thinc/backends/numpy_ops.pyx:1-63](), [thinc/backends/cblas.pyx:1-42](), [thinc/backends/cpu_kernels.hh:1-50]()

---

## Class Structure and Registration

**NumpyOps class relationships:**

```mermaid
graph TD
    OpsBase["Ops\nthinc/backends/ops.py\nname='base', xp=numpy"]
    NumpyOps["NumpyOps\nthinc/backends/numpy_ops.pyx\nname='numpy', xp=numpy\nuse_blis: bool"]
    CBlas["CBlas\nthinc/backends/cblas.pyx\nBLAS function-pointer table"]
    BLIS["blis.py / blis.cy\nExternal package"]
    CPPKernels["cpu_kernels.hh\nC++ template kernels\ncpu_maxout, cpu_relu,\nseq2col, reduce_sum, ..."]
    Linalg["linalg.pyx\nthinc/backends/linalg.pyx\n(minimal blis.py import wrapper)"]

    OpsBase --> NumpyOps
    NumpyOps --> CBlas
    NumpyOps --> CPPKernels
    CBlas --> BLIS
    CBlas --> Linalg
    NumpyOps --> BLIS
```

Sources: [thinc/backends/numpy_ops.pyx:47-63](), [thinc/backends/cblas.pyx:1-42](), [thinc/backends/linalg.pyx:1-6]()

`NumpyOps` is registered in thinc's registry under the name `"NumpyOps"` via the decorator `@registry.ops("NumpyOps")` at [thinc/backends/numpy_ops.pyx:47](). This means it can be instantiated by name through the registry system (see [The Registry (5.1)](#5.1)).

### Constructor

```
NumpyOps(device_type="cpu", device_id=-1, *, use_blis=True)
```

- `device_type`: Always `"cpu"` for this backend.
- `device_id`: Always `-1` for CPU.
- `use_blis`: If `True`, GEMM operations are routed through BLIS. If `blis` is not installed, constructing with `use_blis=True` raises `ValueError`. Defaults to `True`.

[thinc/backends/numpy_ops.pyx:52-63]()

---

## BLIS Integration

BLIS (Basic Linear Algebra Subprograms) is an optional single-threaded, highly optimized BLAS implementation. thinc ships with `cython-blis`, which provides Cython bindings to BLIS.

### `use_blis` and `gemm`

When `use_blis=True`, `NumpyOps.gemm` delegates to `blis.py.gemm` instead of `numpy.dot`. The function ensures both input arrays are C-contiguous before calling BLIS.

[thinc/backends/numpy_ops.pyx:91-102]()

```
# Simplified logic of NumpyOps.gemm:
if not self.use_blis:
    return super().gemm(x, y, out=out, trans1=trans1, trans2=trans2)
x = self.as_contig(x)
y = self.as_contig(y)
return blis.py.gemm(x, y, out=out, trans1=trans1, trans2=trans2, beta=0.)
```

The base `Ops.gemm` uses `numpy.dot`, which internally may use a multi-threaded BLAS (OpenBLAS, MKL). BLIS is always single-threaded; when thinc runs parallel processes, using BLIS avoids thread-count conflicts between inner BLAS threads and outer process-level parallelism.

In tests, both modes are exercised: `NumpyOps()` (with BLIS, the default) and `NumpyOps(use_blis=False)` (NumPy dot). See [thinc/tests/backends/test_ops.py:33-34]().

### Detecting BLIS Availability

At module load time in `numpy_ops.pyx`, the code attempts to import `blis.py` and sets `has_blis = True` or `False` [thinc/backends/numpy_ops.pyx:28-32](). The constructor validates this at instantiation time.

---

## CBlas: BLAS Function-Pointer Table

`CBlas` is a Cython extension type that packages BLAS function pointers so that C-level kernels can call BLAS routines without going through Python.

**CBlas structure:**

```mermaid
graph LR
    CBlas["CBlas (cblas.pyx)\nshared_ptr to BlasFuncs"]
    BlasFuncs["BlasFuncs struct\n(cblas.pyx, opaque)\ndaxpy_ptr daxpy\nsaxpy_ptr saxpy\nsgemm_ptr sgemm"]
    BLIS_daxpy["blis.cy.daxpy"]
    BLIS_saxpy["blis.cy.saxpy"]
    BLIS_sgemm["blis.cy.sgemm"]

    CBlas --> BlasFuncs
    BlasFuncs --> BLIS_daxpy
    BlasFuncs --> BLIS_saxpy
    BlasFuncs --> BLIS_sgemm
```

Sources: [thinc/backends/cblas.pyx:7-41](), [thinc/backends/cblas.pxd:1-37]()

The `BlasFuncs` struct holds three function pointers:

| Pointer type | Signature | Default (BLIS) |
|---|---|---|
| `daxpy_ptr` | `void(N, alpha, X, incX, Y, incY)` double | `blis.cy.daxpy` |
| `saxpy_ptr` | `void(N, alpha, X, incX, Y, incY)` float | `blis.cy.saxpy` |
| `sgemm_ptr` | `void(transA, transB, M, N, K, alpha, A, lda, B, ldb, beta, C, ldc)` | `blis.cy.sgemm` |

The function pointer table is intentionally accessed via standalone free functions (`daxpy()`, `saxpy()`, `sgemm()`, `set_daxpy()`, etc.) rather than as methods, to prevent Cython from generating a vtable. This keeps the ABI stable if new BLAS functions are added later. See [thinc/backends/cblas.pxd:26-37]().

`NumpyOps.cblas()` instantiates and returns a `CBlas` object [thinc/backends/numpy_ops.pyx:88-89](). Kernels like `gather_add` retrieve the function table and pass `saxpy`/`daxpy` pointers directly into C++ template functions [thinc/backends/numpy_ops.pyx:460-475]().

---

## Cython-Compiled Kernels in `numpy_ops.pyx`

Most `NumpyOps` method overrides follow a pattern: check the input dtype, then branch into a Cython or C++ path. For unsupported dtypes, the call falls through to the base `Ops` implementation via `super()`.

**Method dispatch pattern:**

```mermaid
flowchart TD
    Call["NumpyOps.method(X, ...)"]
    DTypeCheck{"X.dtype == float32\nor float64?"}
    CythonPath["Cython / C++ kernel\n(direct pointer arithmetic)"]
    SuperPath["super().method(X, ...)\n(Ops base class, uses xp)"]

    Call --> DTypeCheck
    DTypeCheck -- "yes" --> CythonPath
    DTypeCheck -- "no" --> SuperPath
```

Sources: [thinc/backends/numpy_ops.pyx:104-133](), [thinc/backends/numpy_ops.pyx:198-226]()

### Method Coverage

The table below lists all methods overridden in `NumpyOps` with the kernel each dispatches to:

| Method | Cython/C++ target | Fallback (base `Ops`) |
|---|---|---|
| `gemm` | `blis.py.gemm` (if `use_blis`) | `numpy.dot` |
| `relu` | `cpu_relu<float/double>` (`cpu_kernels.hh`) | `Ops.relu` |
| `backprop_relu` | inline Cython loop (float32 only) | `Ops.backprop_relu` |
| `lstm_forward_training` | `lstm_forward_training` (local) | — |
| `lstm_forward_inference` | `lstm_forward_training` (local) | — |
| `backprop_lstm` | `backprop_lstm` (local) | — |
| `maxout` | `cpu_maxout<float/double>` | `Ops.maxout` |
| `backprop_maxout` | `cpu_backprop_maxout<float/double>` | `Ops.backprop_maxout` |
| `mish` | `cpu_mish<float/double>` | `Ops.mish` |
| `backprop_mish` | `cpu_backprop_mish<float/double>` | `Ops.backprop_mish` |
| `seq2col` | `seq2col<float/double>` (`cpu_kernels.hh`) | `Ops.seq2col` |
| `backprop_seq2col` | `backprop_seq2col<float/double>` | `Ops.backprop_seq2col` |
| `hash` | `MurmurHash3_x86_128_uint64` (Cython) | — |
| `reduce_mean` | `cpu_reduce_mean<float/double>` | — |
| `backprop_reduce_mean` | `cpu_backprop_reduce_mean<float/double>` | — |
| `reduce_sum` | `cpu_reduce_sum<float/double>` | — |
| `backprop_reduce_sum` | `cpu_backprop_reduce_sum<float/double>` | — |
| `reduce_max` | `cpu_reduce_max<float/double>` | — |
| `backprop_reduce_max` | `cpu_backprop_reduce_max<float/double>` | — |
| `gather_add` | `cpu_gather_add` (with `saxpy`/`daxpy`) | `Ops.gather_add` |
| `scatter_add` | `cpu_scatter_add` (float32 fast path) | `numpy.add.at` |
| `adam` | `_adam_momentum` (Cython, float32 only) | `Ops.adam` |
| `ngrams` | `hash64` (MurmurHash) | — |
| `position_encode` | `cpu_position_encode` (C, nogil) | — |
| `asarray` | dtype conversion + `.get()` / `.numpy()` | — |
| `alloc` | `numpy.zeros` / `numpy.empty` | — |
| `cblas` | `CBlas()` | raises `NotImplementedError` |

Sources: [thinc/backends/numpy_ops.pyx:65-532]()

### Key Implementation Details

**`seq2col` / `backprop_seq2col`**

These methods require C-contiguous 2D input (enforced via `flags.c_contiguous` check). They accept an optional `lengths` parameter that allows multiple logical sequences to be packed into the same batch, with sequence-boundary padding. The `check_seq2col_lengths` helper normalizes `None` lengths to `[B]` (treating the whole batch as one sequence) [thinc/backends/numpy_ops.pyx:535-542]().

**`adam`**

Only supports `float32` arrays. The optimizer update calls the Cython function `_adam_momentum` followed by `VecVec.add_i` from `linalg`. Gradient array is zeroed via `memset` [thinc/backends/numpy_ops.pyx:495-510]().

**`gather_add`**

Uses `cpu_gather_add` from `cpu_kernels.hh`, passing in either `saxpy` (float32) or `daxpy` (float64) retrieved from the `CBlas` table [thinc/backends/numpy_ops.pyx:460-475]().

**`scatter_add`**

Has a fast path for float32, int32-indexed, 2D C-contiguous arrays calling `cpu_scatter_add`. All other cases fall back to `numpy.add.at` [thinc/backends/numpy_ops.pyx:477-493]().

---

## C++ Template Kernels: `cpu_kernels.hh`

The file `thinc/backends/cpu_kernels.hh` defines C++ template functions that are included and called from `numpy_ops.pyx` via Cython `extern from`. These functions operate directly on raw typed pointers and are templated on the floating-point type (`float` or `double`) and often on the integer type for index arrays.

The Cython declarations for all these kernels live in `numpy_ops.pxd` [thinc/backends/numpy_ops.pxd:23-51]().

### Notable Kernels

**`cpu_maxout` / `cpu_backprop_maxout`**

`cpu_maxout` contains an unrolled argmax for `P=2` and `P=3` (common pool sizes) to avoid the loop overhead for the typical case. For `P >= 4`, it falls back to the general loop [thinc/backends/cpu_kernels.hh:101-122]().

**`seq2col` / `backprop_seq2col`**

These template functions implement the sliding-window feature extraction across packed sequences. The `lengths` array controls the sequence boundaries, preventing context from crossing sequence boundaries [thinc/backends/cpu_kernels.hh]().

**`cpu_gather_add`**

Takes an `axpy` function pointer (typed as `axpy<F>::ptr`), allowing it to work for both float and double without duplicating logic [thinc/backends/cpu_kernels.hh]().

---

## `linalg.pyx`

`thinc/backends/linalg.pyx` is a minimal Cython module that simply attempts to import `blis.py` [thinc/backends/linalg.pyx:1-6](). It does not define its own classes. Historically it contained `Vec` and `VecVec` vector operation helpers, which `numpy_ops.pyx` imports via `from .linalg cimport Vec, VecVec`.

---

## Fused Types and Dtype Dispatch

`numpy_ops.pxd` defines Cython fused types [thinc/backends/numpy_ops.pxd:10-20]():

| Fused type | Covers |
|---|---|
| `reals2d_ft` | `float2d_t` (float32), `double2d_t` (float64) |
| `reals3d_ft` | `float3d_t`, `double3d_t` |
| `ints2d_ft` | `int2d_t` (int32), `uint2d_t` (uint32) |

These fused types allow Cython to generate specialized code for each dtype at compile time. Methods like `maxout`, `reduce_mean`, `reduce_sum`, `reduce_max`, and `gather_add` are declared with fused type parameters, so a single Cython function body produces separate compiled versions for float32 and float64.

---

## Full Method Dispatch Map

The diagram below maps key `NumpyOps` methods to their ultimate execution targets:

```mermaid
graph LR
    NumpyOps["NumpyOps"]

    gemm_m["gemm()"]
    relu_m["relu()"]
    mish_m["mish()"]
    seq2col_m["seq2col()"]
    maxout_m["maxout()"]
    reduce_sum_m["reduce_sum()"]
    gather_add_m["gather_add()"]
    adam_m["adam()"]
    hash_m["hash()"]

    blis_gemm["blis.py.gemm"]
    numpy_dot["numpy.dot"]
    cpu_relu["cpu_relu (cpu_kernels.hh)"]
    cpu_mish["cpu_mish (cpu_kernels.hh)"]
    seq2col_cpp["seq2col (cpu_kernels.hh)"]
    cpu_maxout["cpu_maxout (cpu_kernels.hh)"]
    cpu_reduce_sum["cpu_reduce_sum (cpu_kernels.hh)"]
    cpu_gather["cpu_gather_add + saxpy/daxpy"]
    adam_momentum["_adam_momentum (Cython)"]
    murmur["MurmurHash3_x86_128_uint64"]

    NumpyOps --> gemm_m
    NumpyOps --> relu_m
    NumpyOps --> mish_m
    NumpyOps --> seq2col_m
    NumpyOps --> maxout_m
    NumpyOps --> reduce_sum_m
    NumpyOps --> gather_add_m
    NumpyOps --> adam_m
    NumpyOps --> hash_m

    gemm_m -- "use_blis=True" --> blis_gemm
    gemm_m -- "use_blis=False" --> numpy_dot
    relu_m --> cpu_relu
    mish_m --> cpu_mish
    seq2col_m --> seq2col_cpp
    maxout_m --> cpu_maxout
    reduce_sum_m --> cpu_reduce_sum
    gather_add_m --> cpu_gather
    adam_m --> adam_momentum
    hash_m --> murmur
```

Sources: [thinc/backends/numpy_ops.pyx:88-532](), [thinc/backends/numpy_ops.pxd:23-51](), [thinc/backends/cblas.pyx:1-42]()

---

## Usage Example

The `NumpyOps` backend is the default when no GPU is configured. It can also be instantiated directly for testing or for disabling BLIS:

```python
from thinc.api import NumpyOps

# Default: BLIS-backed GEMM
ops = NumpyOps()

# Disable BLIS, use numpy.dot instead
ops_no_blis = NumpyOps(use_blis=False)

# Allocate and use
X = ops.alloc2f(10, 5)
W = ops.alloc2f(3, 5)
Y = ops.gemm(X, W, trans2=True)  # shape (10, 3)
```

In the test suite, both configurations are explicitly created and checked for numerical equivalence [thinc/tests/backends/test_ops.py:33-35]().

---

# Page: CupyOps: GPU Backend

# CupyOps: GPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/_cupy_allocators.py](thinc/backends/_cupy_allocators.py)
- [thinc/backends/_custom_kernels.cu](thinc/backends/_custom_kernels.cu)
- [thinc/backends/_custom_kernels.py](thinc/backends/_custom_kernels.py)
- [thinc/backends/cpu_kernels.hh](thinc/backends/cpu_kernels.hh)
- [thinc/backends/cupy_ops.py](thinc/backends/cupy_ops.py)
- [thinc/backends/numpy_ops.pxd](thinc/backends/numpy_ops.pxd)
- [thinc/backends/numpy_ops.pyx](thinc/backends/numpy_ops.pyx)
- [thinc/backends/ops.py](thinc/backends/ops.py)
- [thinc/layers/pytorchwrapper.py](thinc/layers/pytorchwrapper.py)
- [thinc/shims/pytorch.py](thinc/shims/pytorch.py)
- [thinc/shims/pytorch_grad_scaler.py](thinc/shims/pytorch_grad_scaler.py)
- [thinc/tests/backends/test_ops.py](thinc/tests/backends/test_ops.py)
- [thinc/tests/layers/test_pytorch_wrapper.py](thinc/tests/layers/test_pytorch_wrapper.py)
- [thinc/tests/shims/__init__.py](thinc/tests/shims/__init__.py)
- [thinc/tests/shims/test_pytorch_grad_scaler.py](thinc/tests/shims/test_pytorch_grad_scaler.py)
- [website/docs/api-backends.md](website/docs/api-backends.md)

</details>



`CupyOps` is thinc's GPU backend. It implements the `Ops` interface using [CuPy](https://cupy.dev/) arrays and dispatches performance-critical operations to custom CUDA kernels compiled at runtime. This page covers the `CupyOps` class itself, the custom kernel infrastructure in `_custom_kernels.cu` and `_custom_kernels.py`, cuBLAS integration, and the GPU memory allocator interop layer.

For the `Ops` base interface that `CupyOps` conforms to, see [4.1](#4.1). For the CPU-side counterpart, see [4.2](#4.2). For how to activate `CupyOps` as the current backend, see [4.4](#4.4).

---

## Class Overview

`CupyOps` is defined in [thinc/backends/cupy_ops.py]() and registered in the `registry.ops` registry under the name `"CupyOps"`.

| Attribute | Value |
|---|---|
| `name` | `"cupy"` |
| `xp` | `cupy` module (class attribute) |
| `_xp2` | `cupyx` module (class attribute) |
| Default `device_type` | `"gpu"` |
| Default `device_id` | `0` |

The class-level `xp = cupy` assignment means all inherited `Ops` methods that call `self.xp` automatically use CuPy arrays without any per-method changes. Methods are only overridden when a specialized CUDA implementation exists.

CuPy availability is checked at import time via `thinc/compat.py`. If CuPy is not installed, `cupy` is `None` and `CupyOps` cannot be instantiated. See [2.3](#2.3) for details on the compatibility layer.

**Diagram: CupyOps in the Backend Hierarchy**

```mermaid
graph TD
    Ops["Ops\nthinc/backends/ops.py"]
    NumpyOps["NumpyOps\nthinc/backends/numpy_ops.pyx"]
    CupyOps["CupyOps\nthinc/backends/cupy_ops.py"]
    CustomKernels["_custom_kernels module\nthinc/backends/_custom_kernels.py\n+ _custom_kernels.cu"]
    CuPy["cupy / cupyx"]
    cuBLAS["cublas\n(via thinc.compat)"]
    Allocators["_cupy_allocators\nthinc/backends/_cupy_allocators.py"]

    Ops -->|"subclass"| NumpyOps
    Ops -->|"subclass"| CupyOps
    CupyOps -->|"delegates to"| CustomKernels
    CupyOps -->|"xp = cupy"| CuPy
    CupyOps -->|"clip_gradient"| cuBLAS
    Allocators -->|"set_gpu_allocator"| CuPy
```

Sources: [thinc/backends/cupy_ops.py:1-25](), [thinc/backends/ops.py:60-65]()

---

## Initialization and Device Selection

The constructor [thinc/backends/cupy_ops.py:26-30]() accepts `device_type` (default `"gpu"`) and `device_id` (default `0`). These are stored as instance attributes and used by the backend management layer (see [4.4](#4.4)) when selecting a device via `set_active_gpu`.

CuPy itself determines which GPU device is active at the process level. `CupyOps` does not call `cupy.cuda.Device` in its constructor; device selection is handled by the higher-level `set_active_gpu` function.

---

## Custom CUDA Kernels

### Source and Compilation

The CUDA kernel source lives in `thinc/backends/_custom_kernels.cu`. The Python-side wrapper and compilation logic are in `thinc/backends/_custom_kernels.py`.

At module import time, `_custom_kernels.py` reads the entire `.cu` file and compiles it into a `cupy.RawModule` [thinc/backends/_custom_kernels.py:13-70]():

```
KERNELS_SRC = (PWD / "_custom_kernels.cu").read_text(encoding="utf8")
KERNELS = cupy.RawModule(code=KERNELS_SRC, options=("--std=c++11",), name_expressions=KERNELS_LIST)
```

`KERNELS_LIST` enumerates all template instantiations to compile, covering both `float` and `double` variants of every kernel [thinc/backends/_custom_kernels.py:14-63]().

`KERNELS` is `None` when CuPy is not available, so all downstream checks guard against this.

### LazyKernel

The `LazyKernel` class [thinc/backends/_custom_kernels.py:73-110]() wraps a `cupy.RawKernel` and defers its retrieval from the `RawModule` until the first call. This avoids triggering JIT compilation at import time.

| Method | Behavior |
|---|---|
| `__init__(name, compile_callback=None)` | Stores kernel name; sets `_kernel = None` |
| `__call__(*args, **kwargs)` | Calls `_compile_kernel()`, then invokes `_kernel` |
| `_compile_kernel()` | Fetches kernel from `KERNELS` or calls `compile_callback` |

The murmur3 hash kernel uses a separate `compile_callback` because it lives in `_murmur3.cu`, not `_custom_kernels.cu` [thinc/backends/_custom_kernels.py:113-116]().

### Kernel Inventory

All kernels use the **grid-stride loop** pattern [thinc/backends/_custom_kernels.cu:1-6](), which ensures correctness regardless of the launch configuration.

The kernels are templated on element type (`float` or `double`):

| Kernel | Forward | Backward |
|---|---|---|
| `gather_add` | ✓ | — |
| `seq2col` | ✓ | `backprop_seq2col` |
| `pad` | ✓ | — |
| `maxout` | ✓ | `backprop_maxout` |
| `clipped_linear` | ✓ | `backprop_clipped_linear` |
| `dish` | ✓ | `backprop_dish` |
| `gelu` | ✓ | `backprop_gelu` |
| `mish` | ✓ | `backprop_mish` |
| `swish` | ✓ | `backprop_swish` |
| `reduce_sum` | ✓ | `backprop_reduce_sum` |
| `reduce_mean` | — | `backprop_reduce_mean` |
| `reduce_max` | ✓ | `backprop_reduce_max` |
| `hard_swish` | — | `backprop_hard_swish` |
| `hard_swish_mobilenet` | — | `backprop_hard_swish_mobilenet` |
| `hash_data` (murmur3) | ✓ | — |
| `pad` (`int`, `long long` variants) | ✓ | — |

**Diagram: Kernel Dispatch Flow**

```mermaid
graph LR
    CupyOps_method["CupyOps.method(X, ...)"]
    dtype_check{"X.dtype in\nfloat32/float64?"}
    custom["_custom_kernels.method(X, ...)"]
    LazyKernel_call["LazyKernel.__call__\n(grid, block, args)"]
    RawKernel["cupy.RawKernel\n(CUDA device)"]
    super_call["super().method(X, ...)\n(Ops base class)"]

    CupyOps_method --> dtype_check
    dtype_check -->|"yes"| custom
    dtype_check -->|"no"| super_call
    custom --> LazyKernel_call
    LazyKernel_call --> RawKernel
```

Sources: [thinc/backends/cupy_ops.py:40-284](), [thinc/backends/_custom_kernels.py:73-172](), [thinc/backends/_custom_kernels.cu:1-121]()

---

## Method-by-Method Override Notes

### `gemm`

[thinc/backends/cupy_ops.py:70-84]()

Calls `cupy.dot`, which dispatches to cuBLAS under the hood. Raises a `ValueError` if either operand is a NumPy array — this is the primary guard against accidentally using CPU arrays with the GPU backend.

### `asarray`

[thinc/backends/cupy_ops.py:86-102]()

Performs zero-copy conversions where possible:

| Input type | Conversion path |
|---|---|
| CuPy array | `cupy.asarray` (no copy if dtype matches) |
| PyTorch CUDA tensor | `torch2xp(data)` |
| TensorFlow GPU tensor | `tensorflow2xp(data)` |
| MXNet GPU array | `mxnet2xp(data)` |
| Everything else | `cupy.array(data, dtype=dtype)` (host-to-device copy) |

### `clip_gradient`

[thinc/backends/cupy_ops.py:254-264]()

Uses `cublas.nrm2` directly rather than `cupy.linalg.norm`. The comment notes that CuPy's norm uses a single CUDA block for scalar reduction, making it significantly slower than the cuBLAS implementation.

### `scatter_add`

[thinc/backends/cupy_ops.py:329-330]()

Delegates to `cupyx.scatter_add` (stored in `self._xp2`). This is the CuPy extension library function equivalent to NumPy's `np.add.at`.

### `adam`

[thinc/backends/cupy_ops.py:332-343](), [thinc/backends/cupy_ops.py:351-360]()

The Adam update step is implemented as a `cupy.ElementwiseKernel`, defined once at module load time:

```
m += one_minus_beta1 * (grad - m);
v += one_minus_beta2 * (grad * grad - v);
param -= lr * m / (sqrt(v) + eps);
```

This is a fused kernel — all three update equations execute in a single GPU pass over the parameter arrays, avoiding intermediate allocations. The `adam_kernel` variable is `None` when CuPy is unavailable.

### `position_encode`

[thinc/backends/cupy_ops.py:345-347]()

Delegates computation to `NumpyOps().position_encode`, then transfers the result to the GPU via `self.asarray`. Positional encoding is computed only once, so CPU computation is acceptable.

### `to_numpy`

[thinc/backends/cupy_ops.py:32-38]()

Calls `data.get()` to copy a CuPy array from GPU memory to a NumPy array on the CPU. This is the standard CuPy API for device-to-host transfer.

### `pad`

[thinc/backends/cupy_ops.py:104-128]()

Uses the custom CUDA kernel only when all input arrays are C-contiguous and have dtype `float32`, `float64`, `int32`, or `int64`. Otherwise falls back to the `Ops` base implementation. The kernel receives raw device pointers extracted from each CuPy array [thinc/backends/_custom_kernels.py:189-245]().

---

## GPU Memory Allocator Integration

When thinc is used alongside PyTorch or TensorFlow on the GPU, each framework maintains its own memory pool by default. This can cause out-of-memory errors even when sufficient GPU memory is available but held by the other framework's pool.

The module `thinc/backends/_cupy_allocators.py` provides two allocator functions:

| Function | Allocates via |
|---|---|
| `cupy_pytorch_allocator` | `torch.zeros(...)`, returns `cupy.cuda.memory.MemoryPointer` |
| `cupy_tensorflow_allocator` | `tensorflow.zeros(...)`, returns `cupy.cuda.memory.MemoryPointer` |

Both functions allocate a tensor in the target framework and wrap its raw device pointer in CuPy's `UnownedMemory` class, so CuPy can use the memory without trying to free it independently.

**Diagram: PyTorch Memory Allocator Integration**

```mermaid
sequenceDiagram
    participant PyTorchShim as "PyTorchShim.__init__\n(thinc/shims/pytorch.py)"
    participant BackendCheck as "get_current_ops()"
    participant SetAlloc as "set_gpu_allocator(\"pytorch\")"
    participant CuPy as "cupy.cuda.set_allocator"
    participant Allocator as "cupy_pytorch_allocator\n(thinc/backends/_cupy_allocators.py)"

    PyTorchShim->>BackendCheck: check if CupyOps active
    BackendCheck-->>PyTorchShim: CupyOps instance
    PyTorchShim->>SetAlloc: set allocator if not set
    SetAlloc->>CuPy: register cupy_pytorch_allocator
    Note over CuPy,Allocator: All future cupy.zeros() calls go through PyTorch allocator
    CuPy->>Allocator: on each allocation request
    Allocator-->>CuPy: MemoryPointer into torch tensor
```

Sources: [thinc/backends/_cupy_allocators.py:1-46](), [thinc/shims/pytorch.py:85-91]()

The activation happens automatically in `PyTorchShim.__init__` [thinc/shims/pytorch.py:85-91](): when `CupyOps` is the current backend and no `"pytorch"` allocator has been registered yet, it calls `set_gpu_allocator("pytorch")` and frees existing CuPy blocks before the allocator switch.

---

## Dependency on `thinc.compat`

`cupy_ops.py` imports `cublas`, `cupy`, and `cupyx` from `thinc.compat` [thinc/backends/cupy_ops.py:4](). If CuPy is not installed, all three are `None`. The `adam_kernel` definition at the bottom of the file guards against this:

```python
if cupy is not None:
    adam_kernel = cupy.ElementwiseKernel(...)
else:
    adam_kernel = None
```

Similarly, `_custom_kernels.py` sets `KERNELS = None` when `has_cupy_gpu` is false [thinc/backends/_custom_kernels.py:64-70]().

---

## Runtime Behavior Summary

**Diagram: CupyOps method dispatch — code-level view**

```mermaid
graph TD
    CupyOps["CupyOps\nthinc/backends/cupy_ops.py"]

    subgraph "Custom CUDA Kernels"
        seq2col_k["seq2col / backprop_seq2col"]
        reduce_k["reduce_sum/mean/max\nand backprops"]
        activation_k["gelu, mish, swish, dish,\nclipped_linear and backprops"]
        maxout_k["maxout / backprop_maxout"]
        gather_k["gather_add"]
        pad_k["pad"]
        hash_k["hash (murmur3)"]
    end

    subgraph "CuPy built-ins"
        dot["cupy.dot\n(cuBLAS GEMM)"]
        scatter["cupyx.scatter_add"]
        nrm2["cublas.nrm2\n(clip_gradient)"]
    end

    subgraph "ElementwiseKernel"
        adam_k["adam_kernel\ncupy.ElementwiseKernel"]
    end

    subgraph "NumpyOps delegation"
        pos_enc["position_encode"]
    end

    CupyOps --> seq2col_k
    CupyOps --> reduce_k
    CupyOps --> activation_k
    CupyOps --> maxout_k
    CupyOps --> gather_k
    CupyOps --> pad_k
    CupyOps --> hash_k
    CupyOps --> dot
    CupyOps --> scatter
    CupyOps --> nrm2
    CupyOps --> adam_k
    CupyOps --> pos_enc
```

Sources: [thinc/backends/cupy_ops.py:40-367](), [thinc/backends/_custom_kernels.py:119-172](), [thinc/backends/_custom_kernels.cu:1-350]()

---

# Page: Backend Management

# Backend Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/__init__.py](thinc/backends/__init__.py)
- [thinc/backends/_custom_kernels.cu](thinc/backends/_custom_kernels.cu)
- [thinc/backends/_custom_kernels.py](thinc/backends/_custom_kernels.py)
- [thinc/backends/cpu_kernels.hh](thinc/backends/cpu_kernels.hh)
- [thinc/backends/cupy_ops.py](thinc/backends/cupy_ops.py)
- [thinc/backends/numpy_ops.pxd](thinc/backends/numpy_ops.pxd)
- [thinc/backends/numpy_ops.pyx](thinc/backends/numpy_ops.pyx)
- [thinc/backends/ops.py](thinc/backends/ops.py)
- [thinc/tests/backends/test_ops.py](thinc/tests/backends/test_ops.py)
- [thinc/tests/model/test_validation.py](thinc/tests/model/test_validation.py)
- [thinc/tests/test_types.py](thinc/tests/test_types.py)
- [thinc/types.py](thinc/types.py)
- [thinc/util.py](thinc/util.py)
- [website/docs/api-backends.md](website/docs/api-backends.md)

</details>



This page documents the backend selection and switching API in thinc: the global backend state, the functions used to read and change it, and how `Model` instances acquire a backend at construction time.

For documentation on what each backend provides (method implementations, BLAS, CUDA kernels), see the individual backend pages: [NumpyOps](#4.2) and [CupyOps](#4.3). For the `Ops` base class interface, see [The Ops Interface](#4.1).

---

## Overview

Every thinc `Model` holds a reference to an `Ops` instance (`model.ops`). The `Ops` object determines which device computations run on and which array library (`numpy` or `cupy`) is used. The backend is selected globally via a process-level `ContextVar`, and models capture it at construction time.

The management layer lives in two files:

| File | Responsibility |
|---|---|
| `thinc/backends/__init__.py` | `ContextVar` state, `get_current_ops`, `set_current_ops`, `use_ops`, `get_ops`, GPU allocators |
| `thinc/util.py` | `require_cpu`, `prefer_gpu`, `require_gpu`, `set_active_gpu` |

Both are re-exported from `thinc.api`, so user code only needs a single import surface.

Sources: [thinc/backends/__init__.py:1-30](), [thinc/util.py:57-235]()

---

## Global Backend State

**Backend state storage diagram**

```mermaid
graph TD
    A["context_ops\nContextVar[Optional[Ops]]"]
    B["_GLOBAL_STATE\n{ops: None}"]
    C["thread.__local\n(threading.local)"]
    D["get_current_ops()"]
    E["set_current_ops(ops)"]

    E -->|"context_ops.set(ops)"| A
    E -->|"_get_thread_state().ops = ops"| C
    D -->|"context_ops.get()"| A
    B -->|"initializes"| C
```

Sources: [thinc/backends/__init__.py:22-28](), [thinc/backends/__init__.py:134-162]()

The backend is stored in two places in parallel:

1. **`context_ops`** — a `ContextVar` defined at [thinc/backends/__init__.py:22](), providing asyncio-safe and per-task isolation. Its default is `None`.
2. **`_GLOBAL_STATE` / thread-local** — a dictionary at [thinc/backends/__init__.py:27]() that is used to seed per-thread state objects. This detects cases (e.g., Jupyter notebooks) where `ContextVar` state is not propagated across cells.

`set_current_ops` writes to both stores; `get_current_ops` reads from the `ContextVar` only.

---

## Core Functions

### `get_current_ops` and `set_current_ops`

Defined in [thinc/backends/__init__.py:134-144]().

| Function | Signature | Behavior |
|---|---|---|
| `get_current_ops` | `() -> Ops` | Returns the active `Ops` instance. If none is set, calls `require_cpu()` first. |
| `set_current_ops` | `(ops: Ops) -> None` | Sets both the `ContextVar` and the thread-local store. |

`get_current_ops` will initialize a CPU backend on first call if no backend has been set, making it safe to use before any explicit backend selection.

### `get_ops`

Defined in [thinc/backends/__init__.py:93-112]().

```
get_ops(name: str, **kwargs) -> Ops
```

Constructs and returns a new `Ops` instance by name. The name `"cpu"` is special: it queries the `registry.ops` registry for all registered backends and selects the best available CPU backend in priority order:

1. `NumpyOps` (default)
2. `AppleOps` (if `thinc_apple_ops` is installed)
3. `BigEndianOps` (if `thinc_bigendian_ops` is installed)

Any other name (e.g. `"cupy"`, `"numpy"`) looks up the class directly in the registry. All additional keyword arguments are forwarded to the backend constructor.

The `_import_extra_cpu_backends()` helper at [thinc/backends/__init__.py:82-90]() performs a soft import of these optional packages to populate the registry before the name lookup occurs.

### `get_array_ops`

Defined in [thinc/backends/__init__.py:115-120]().

```
get_array_ops(arr) -> Ops
```

Returns `CupyOps()` if `arr` is a CuPy array, `NumpyOps()` otherwise. Used internally when a layer needs to match the ops to an existing array without changing the global state.

---

## Context Manager: `use_ops`

Defined in [thinc/backends/__init__.py:123-131]().

```
use_ops(name: str, **kwargs)  # context manager
```

Temporarily replaces the current backend for the duration of a `with` block. The previous backend is always restored on exit, even if an exception is raised.

Internally it calls `get_current_ops()` to save the previous backend, then `set_current_ops(get_ops(name, **kwargs))` to apply the new one.

**Use case:** Switching to a specific backend for a test or for a subsection of a training loop without affecting the rest of the program.

Sources: [thinc/backends/__init__.py:123-131]()

---

## Device Selection Functions

These functions are defined in `thinc/util.py` and re-exported from `thinc.api`.

**Device selection call graph**

```mermaid
flowchart TD
    RC["require_cpu()"]
    PG["prefer_gpu(gpu_id=0)"]
    RG["require_gpu(gpu_id=0)"]
    SAG["set_active_gpu(gpu_id)"]
    SCO["set_current_ops(ops)"]
    GO["get_ops('cpu')"]
    CO["CupyOps()"]
    MO["MPSOps()"]
    HG["has_gpu\n(compat flag)"]

    RC --> GO
    RC --> SCO
    PG -->|"if has_gpu"| RG
    PG -->|"else returns False"| HG
    RG -->|"has_cupy_gpu"| CO
    RG -->|"Darwin + has_torch_mps"| MO
    RG --> SCO
    RG --> SAG
    SAG -->|"cupy.cuda.device.Device(gpu_id).use()"| cupy_device["cupy.cuda.Device"]
    SAG -->|"torch.cuda.set_device(gpu_id)"| torch_device["torch.cuda"]
```

Sources: [thinc/util.py:186-235]()

| Function | Behavior | Returns |
|---|---|---|
| `require_cpu()` | Sets backend to best available CPU ops via `get_ops("cpu")`. | `True` |
| `prefer_gpu(gpu_id=0)` | Calls `require_gpu` if a GPU is detected; otherwise does nothing. | `True` if GPU was selected, `False` otherwise |
| `require_gpu(gpu_id=0)` | Sets backend to `CupyOps` (NVIDIA) or `MPSOps` (Apple Silicon). Raises `ValueError` if no GPU is available or the required library is missing. | `True` |
| `set_active_gpu(gpu_id)` | Calls `cupy.cuda.device.Device(gpu_id).use()` and `torch.cuda.set_device(gpu_id)` if available. Returns the `cupy.cuda.Device`. | `cupy.cuda.Device` |

`prefer_gpu` is the standard choice for production code: it uses a GPU if present and silently falls back to CPU without raising an error.

`require_gpu` is appropriate when a GPU is mandatory and the process should not continue without one.

Sources: [thinc/util.py:200-235]()

---

## Platform-Specific GPU Dispatch

`require_gpu` contains platform detection logic at [thinc/util.py:217-234]():

```
Darwin + has_torch_mps   →  MPSOps()   (Apple Silicon, via PyTorch MPS)
Darwin + no MPS          →  ValueError
non-Darwin + has_cupy_gpu →  CupyOps() (NVIDIA CUDA)
non-Darwin + no cupy     →  ValueError
no GPU detected          →  ValueError
```

`MPSOps` is a separate backend class defined in `thinc/backends/mps_ops.py` and exported from `thinc/backends/__init__.py`.

Sources: [thinc/util.py:217-234](), [thinc/backends/__init__.py:18-19]()

---

## How Models Acquire a Backend

**Backend acquisition at model construction**

```mermaid
sequenceDiagram
    participant "User Code" as U
    participant "Model.__init__" as M
    participant "get_current_ops()" as GCO
    participant "context_ops (ContextVar)" as CV

    U->>M: "Model(name, forward, ...)"
    M->>GCO: "get_current_ops()"
    GCO->>CV: "context_ops.get()"
    CV-->>GCO: "Ops instance (or None)"
    GCO-->>M: "Ops instance"
    M-->>U: "model.ops = <Ops instance>"
```

The `Model` class reads the current backend via `get_current_ops()` at construction time and stores it as `self.ops`. After construction, the model's `ops` attribute is fixed unless explicitly changed via `model.to_gpu()` or `model.to_cpu()`.

This means that `require_gpu()` or `prefer_gpu()` must be called **before** any models are created if you want those models to run on GPU by default.

Sources: [thinc/util.py:57-72](), [thinc/backends/__init__.py:134-138]()

---

## GPU Memory Allocator Management

When both CuPy and PyTorch (or TensorFlow) are used in the same process, each library manages its own GPU memory pool. This can cause out-of-memory errors when both pools are holding onto memory independently.

Defined in [thinc/backends/__init__.py:30-79]().

| Function | Effect |
|---|---|
| `set_gpu_allocator("pytorch")` | Routes CuPy allocations through PyTorch's memory pool |
| `set_gpu_allocator("tensorflow")` | Routes CuPy allocations through TensorFlow's memory pool |
| `use_pytorch_for_gpu_memory()` | Direct call; creates a `cupy.cuda.MemoryPool` backed by `cupy_pytorch_allocator` |
| `use_tensorflow_for_gpu_memory()` | Direct call; creates a `cupy.cuda.MemoryPool` backed by `cupy_tensorflow_allocator` |

The allocator pools are stored in a `ContextVar` named `context_pools` at [thinc/backends/__init__.py:23](), keyed by `"pytorch"` or `"tensorflow"`. Pools are created lazily on first use and reused on subsequent calls.

The allocator implementations themselves are in `thinc/backends/_cupy_allocators.py`.

**Allocator routing diagram**

```mermaid
graph LR
    cupy_alloc["cupy memory allocation"]
    set_gpu_allocator["set_gpu_allocator(name)"]
    pytorch_pool["context_pools['pytorch']\ncupy.cuda.MemoryPool"]
    tf_pool["context_pools['tensorflow']\ncupy.cuda.MemoryPool"]
    pytorch_alloc["cupy_pytorch_allocator"]
    tf_alloc["cupy_tensorflow_allocator"]
    torch_pool["PyTorch CUDA memory pool"]
    tf_native["TensorFlow GPU memory pool"]

    set_gpu_allocator -->|"pytorch"| pytorch_pool
    set_gpu_allocator -->|"tensorflow"| tf_pool
    pytorch_pool --> pytorch_alloc
    tf_pool --> tf_alloc
    pytorch_alloc --> torch_pool
    tf_alloc --> tf_native
    cupy_alloc -->|"cupy.cuda.set_allocator"| pytorch_pool
    cupy_alloc -->|"cupy.cuda.set_allocator"| tf_pool
```

Sources: [thinc/backends/__init__.py:30-79]()

---

## Backend Registry

Backend classes are registered under `registry.ops`. Each subclass of `Ops` is decorated with `@registry.ops("Name")`:

| Decorator | Class | File |
|---|---|---|
| `@registry.ops("NumpyOps")` | `NumpyOps` | `thinc/backends/numpy_ops.pyx` |
| `@registry.ops("CupyOps")` | `CupyOps` | `thinc/backends/cupy_ops.py` |

`get_ops` reads `registry.ops.get_all()` to build its name→class mapping at [thinc/backends/__init__.py:98](), which means third-party backends can register themselves in the same way and be selected by name.

Sources: [thinc/backends/numpy_ops.pyx:47-48](), [thinc/backends/cupy_ops.py:20-21](), [thinc/backends/__init__.py:93-112]()

---

## Thread Safety and ContextVar Semantics

The use of `ContextVar` (from `contextvars`) means:

- Each `asyncio` task or thread starts with the `ContextVar` value it inherited from its creator.
- Changes made inside a task do not propagate back to the parent context.
- `set_current_ops` writes to both the `ContextVar` and a thread-local (`_get_thread_state()`), because some environments (notably Jupyter) do not reliably propagate `ContextVar` changes between cells.

`contextvars_eq_thread_ops()` at [thinc/backends/__init__.py:147-152]() compares the two stores and can be used to detect this desync.

Sources: [thinc/backends/__init__.py:22-27](), [thinc/backends/__init__.py:147-162]()

---

## Complete Function Reference

| Symbol | Location | Description |
|---|---|---|
| `get_current_ops` | `thinc/backends/__init__.py` | Get the active `Ops` instance |
| `set_current_ops` | `thinc/backends/__init__.py` | Set the active `Ops` instance |
| `use_ops` | `thinc/backends/__init__.py` | Context manager: temporarily switch backend |
| `get_ops` | `thinc/backends/__init__.py` | Factory: construct an `Ops` by name |
| `get_array_ops` | `thinc/backends/__init__.py` | Return `CupyOps` or `NumpyOps` based on an array |
| `set_gpu_allocator` | `thinc/backends/__init__.py` | Route CuPy allocations through PyTorch or TensorFlow |
| `require_cpu` | `thinc/util.py` | Switch to best CPU backend |
| `prefer_gpu` | `thinc/util.py` | Switch to GPU if available, else stay on CPU |
| `require_gpu` | `thinc/util.py` | Switch to GPU; raise if unavailable |
| `set_active_gpu` | `thinc/util.py` | Select a specific GPU device ID for CuPy and PyTorch |
| `context_ops` | `thinc/backends/__init__.py` | The `ContextVar` storing the current `Ops` |
| `context_pools` | `thinc/backends/__init__.py` | The `ContextVar` storing GPU allocator pools |

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/about.py](thinc/about.py)
- [thinc/config.py](thinc/config.py)
- [thinc/optimizers.py](thinc/optimizers.py)
- [thinc/tests/test_config.py](thinc/tests/test_config.py)

</details>



This section covers thinc's declarative configuration system: how components are registered, how config files are written and loaded, and how registered functions are resolved into live Python objects. The configuration system is the mechanism that lets entire training setups be described in text files and reconstructed without custom Python glue code.

For details on the specific objects that are registered through this system, see:
- Optimizers — page [7.1](#7.1)
- Loss functions — page [7.2](#7.2)
- Learning rate schedules — page [7.4](#7.4)
- Layers — page [6](#6)

---

## Architecture Overview

Thinc's configuration system is built on two third-party libraries:

| Library | Role |
|---|---|
| `confection` | Base `registry` class, `Config` parser, `ConfigValidationError`, `Promise`, `VARIABLE_RE` |
| `catalogue` | Per-namespace function catalog with optional Python entry point discovery |

Thinc extends these with its own `registry` class defined in [thinc/config.py]() and re-exports the `Config` and related symbols through `thinc.api`.

**Diagram: Configuration System Module Relationships**

```mermaid
graph TD
    A["thinc.api"]
    B["thinc/config.py\nregistry, Config, ConfigValidationError"]
    C["confection\nconfection.registry, Config, Promise"]
    D["catalogue\ncatalogue.create()"]

    A -->|"re-exports"| B
    B -->|"extends"| C
    B -->|"uses"| D

    E["thinc/optimizers.py"]
    F["thinc/schedules.py (rates.py)"]
    G["thinc/layers/"]
    H["thinc/loss.py"]

    E -->|"@registry.optimizers"| B
    F -->|"@registry.schedules"| B
    G -->|"@registry.layers"| B
    H -->|"@registry.losses"| B
```

Sources: [thinc/config.py:1-30]()

---

## The `registry` Class

[thinc/config.py:8-27]() defines the `registry` class as a subclass of `confection.registry`. It does not override the resolution or validation logic — it only adds thinc-specific sub-registries as class-level attributes.

### Built-in Sub-registries

Each sub-registry is created via `catalogue.create()` with `entry_points=True`, meaning registered functions can also be discovered from installed packages that declare the appropriate Python entry points.

| Attribute | `catalogue` namespace | Typical contents |
|---|---|---|
| `registry.optimizers` | `thinc.optimizers` | `Adam.v1`, `RAdam.v1`, `SGD.v1` |
| `registry.schedules` | `thinc.schedules` | `warmup_linear.v1`, `compounding.v1`, etc. |
| `registry.layers` | `thinc.layers` | `Linear.v1`, `Relu.v1`, `chain.v1`, etc. |
| `registry.losses` | `thinc.losses` | `CategoricalCrossentropy.v1`, etc. |
| `registry.initializers` | `thinc.initializers` | `glorot_uniform_init.v1`, etc. |
| `registry.datasets` | `thinc.datasets` | (user-defined) |
| `registry.ops` | `thinc.ops` | Custom `Ops` implementations |

Sources: [thinc/config.py:9-16]()

### Adding Custom Sub-registries

`registry.create()` adds a new attribute to the class at runtime. It raises `ValueError` if the name already exists.

```
registry.create("my_registry", entry_points=False)
# now accessible as registry.my_registry
```

You can also subclass `registry` directly to add custom registries as class attributes, which is the pattern used in the test suite:

[thinc/tests/test_config.py:91-92]()

Sources: [thinc/config.py:19-27](), [thinc/tests/test_config.py:91-92]()

---

## Registering Functions

Functions are registered with a versioned string name using the sub-registry as a decorator. This versioning convention (`Name.v1`, `Name.v2`, …) allows multiple versions of the same component to coexist in the same registry.

**Diagram: Registration Pattern for Optimizers**

```mermaid
graph LR
    decorator["@registry.optimizers(&quot;Adam.v1&quot;)"]
    fn["def Adam(learn_rate, beta1, ...) -> Optimizer"]
    catalog["catalogue store\n&quot;thinc&quot; / &quot;optimizers&quot; / &quot;Adam.v1&quot;"]

    decorator --> fn
    fn -->|"stored in"| catalog
    catalog -->|"resolved by"| resolver["registry.resolve()"]
```

For example, `Adam.v1` is registered in [thinc/optimizers.py:56-78]() and `RAdam.v1` in [thinc/optimizers.py:31-53]().

When a config block references `@optimizers = "Adam.v1"`, the resolver looks up `"Adam.v1"` in the `thinc.optimizers` catalogue namespace, inspects the function signature, maps config keys to arguments, and calls the function.

Sources: [thinc/optimizers.py:31-98](), [thinc/config.py:8-17]()

---

## Config File Format

Config files use a TOML-inspired syntax processed by `confection`. The key concepts are:

### Sections and Subsections

Each `[section]` or `[section.subsection]` block defines a nested dictionary. A block with a `@registry_name` key is treated as a **Promise**: instead of a plain dict, it resolves to the return value of the registered function.

```toml
[optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9
beta2 = 0.999
use_averages = true
```

### Nested Promises

A sub-block of a Promise block becomes an argument to the outer function. In the example below, `learn_rate` receives the return value of `warmup_linear.v1`, not a dict:

```toml
[optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9

[optimizer.learn_rate]
@schedules = "warmup_linear.v1"
initial_rate = 0.1
warmup_steps = 10000
total_steps = 100000
```

Sources: [thinc/tests/test_config.py:23-88]()

### Variable Interpolation

Values can reference other config values with `${section.subsection:key}` syntax. The variable is substituted before the config is resolved.

```toml
[pipeline.parser.model]
@layers = "spacy.ParserModel.v1"
token_vector_width = 128

[pipeline.parser.model.tok2vec]
@layers = "Tok2Vec.v1"
width = ${pipeline.parser.model:token_vector_width}
```

The `VARIABLE_RE` pattern from `confection` defines the interpolation syntax and is re-exported from [thinc/config.py:30]().

Sources: [thinc/tests/test_config.py:48-55]()

### Positional Arguments

For functions that accept `*args`, use a `*` sub-block, where each key under `*` is an ordered positional argument. The order in the config file is preserved:

```toml
[model]
@layers = "chain.v1"

[model.*.layer1]
@layers = "HashEmbed.v1"
nO = 8

[model.*.layer2]
@layers = "expand_window.v1"
window_size = 1
```

Sources: [thinc/tests/test_config.py:206-229]()

---

## Loading and Resolving Configs

**Diagram: Config Resolution Pipeline**

```mermaid
flowchart TD
    A["Config file on disk\n(.cfg / .ini)"]
    B["Config().from_disk(path)\nor Config().from_str(string)"]
    C["Config object\n(nested dict with Promise nodes)"]
    D["registry.resolve(cfg)\nor registry.resolve(cfg, schema=...)"]
    E["Pydantic validation\n(ConfigValidationError on failure)"]
    F["Resolved Python objects\n(Optimizer, Model, schedule, ...)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

### `Config` Object

`Config` (from `confection`, re-exported by thinc) is a dict subclass that supports:

| Method | Description |
|---|---|
| `Config().from_str(text)` | Parse a config string |
| `Config().from_disk(path)` | Load a config file from disk |
| `Config().to_str()` | Serialize back to string |
| `Config().to_disk(path)` | Write to disk |

### `registry.resolve()`

`registry.resolve(config)` walks the nested config dict, identifies Promise nodes (those with a `@registry_name` key), looks up the registered function, validates arguments against the function signature (and optionally a Pydantic schema), and returns fully instantiated objects.

- On type mismatch or unknown arguments, a `ConfigValidationError` is raised.
- Resolution is recursive: nested Promises are resolved before outer ones.

Sources: [thinc/config.py:1-30](), [thinc/tests/test_config.py:143-229]()

---

## Subclassing `registry` for Custom Namespaces

External projects (such as spaCy) can subclass `registry` to add their own sub-registries while still having access to all thinc built-ins. The test suite demonstrates this pattern:

[thinc/tests/test_config.py:91-93]()

```
class my_registry(thinc.config.registry):
    cats = catalogue.create("thinc", "tests", "cats", entry_points=False)
```

Calling `my_registry.resolve(config)` resolves all standard thinc namespaces **plus** `@cats` references.

Sources: [thinc/tests/test_config.py:91-135]()

---

## Exported Symbols

[thinc/config.py:30]() lists the public exports from this module:

| Symbol | Origin | Purpose |
|---|---|---|
| `Config` | `confection` | Parse, load, and serialize config files |
| `registry` | `thinc/config.py` | Register and resolve thinc components |
| `ConfigValidationError` | `confection` | Raised on schema or type violations |
| `Promise` | `confection` | Represents an unresolved registered component reference |
| `VARIABLE_RE` | `confection` | Regex for `${...}` interpolation expressions |

All five are available directly from `thinc.api`.

Sources: [thinc/config.py:1-30]()

---

# Page: The Registry

# The Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/about.py](thinc/about.py)
- [thinc/config.py](thinc/config.py)
- [thinc/optimizers.py](thinc/optimizers.py)
- [thinc/tests/test_config.py](thinc/tests/test_config.py)

</details>



## Purpose and Scope

This page documents the `registry` class defined in [thinc/config.py](), which is thinc's central mechanism for mapping string names to Python functions. It is used to register and retrieve optimizers, layers, schedules, loss functions, initializers, backends, and datasets by name.

The registry enables the config system to instantiate components from plain text configuration. For the TOML-like config syntax and how registered functions are referenced from config files, see [Config Files](#5.2).

---

## Overview

The `registry` class extends `confection.registry` and adds a fixed set of named sub-registries, each backed by a `catalogue.Registry` instance. Each sub-registry holds a mapping from string names to callables. When a config block references `@layers = "Linear.v1"`, the registry resolves `"Linear.v1"` by looking it up in `registry.layers` and calling the found function with the block's parameters.

**Architecture: registry and its sub-registries**

```mermaid
graph TD
    confection_registry["confection.registry\n(base class)"]
    registry["registry\nthinc/config.py"]
    optimizers["registry.optimizers\ncatalogue registry\n'thinc.optimizers'"]
    schedules["registry.schedules\ncatalogue registry\n'thinc.schedules'"]
    layers["registry.layers\ncatalogue registry\n'thinc.layers'"]
    losses["registry.losses\ncatalogue registry\n'thinc.losses'"]
    initializers["registry.initializers\ncatalogue registry\n'thinc.initializers'"]
    datasets["registry.datasets\ncatalogue registry\n'thinc.datasets'"]
    ops["registry.ops\ncatalogue registry\n'thinc.ops'"]

    confection_registry --> registry
    registry --> optimizers
    registry --> schedules
    registry --> layers
    registry --> losses
    registry --> initializers
    registry --> datasets
    registry --> ops
```

Sources: [thinc/config.py:1-30]()

---

## Sub-Registries

Each attribute on the `registry` class is a `catalogue.Registry` instance, created via `catalogue.create("thinc", "<name>", entry_points=True)`. The `entry_points=True` flag means third-party packages can register functions into any of these namespaces via Python package entry points without modifying thinc itself.

| Attribute | Catalogue namespace | Typical contents |
|---|---|---|
| `registry.optimizers` | `thinc.optimizers` | `Adam.v1`, `RAdam.v1`, `SGD.v1` |
| `registry.schedules` | `thinc.schedules` | `warmup_linear.v1`, `compounding.v1`, `decaying.v1` |
| `registry.layers` | `thinc.layers` | `Linear.v1`, `Relu.v1`, `chain.v1`, `HashEmbed.v1`, … |
| `registry.losses` | `thinc.losses` | `CategoricalCrossentropy.v3`, `L2Distance.v1`, … |
| `registry.initializers` | `thinc.initializers` | `glorot_uniform_init.v1`, `he_normal_init.v1`, … |
| `registry.datasets` | `thinc.datasets` | (external datasets, typically third-party) |
| `registry.ops` | `thinc.ops` | Custom `Ops` subclass registrations |

Sources: [thinc/config.py:9-16]()

---

## Registering Functions

Functions are registered by applying the sub-registry as a decorator, passing the versioned name string.

**Pattern:**

```
@registry.<sub_registry>("<FunctionName>.<vN>")
def <function_name>(...) -> ...:
    ...
```

The versioned suffix (e.g., `.v1`, `.v2`) is a thinc convention that allows multiple versions of the same logical component to coexist in the registry simultaneously. Configs can pin to a specific version.

**Example from the optimizer module:**

```python
@registry.optimizers("Adam.v1")
def Adam(learn_rate, *, L2, beta1, beta2, eps, grad_clip, L2_is_weight_decay, use_averages):
    ...

@registry.optimizers("RAdam.v1")
def RAdam(...):
    ...

@registry.optimizers("SGD.v1")
def SGD(...):
    ...
```

Sources: [thinc/optimizers.py:31-98]()

The decorator style also accepts `register` as an explicit call:

```python
@registry.optimizers.register("my_optimizer.v1")
def make_my_optimizer(learn_rate, beta1):
    ...
```

Both forms are equivalent. Sources: [thinc/tests/test_config.py:177-183]()

---

## Versioning Convention

The `.vN` suffix is a naming convention, not enforced by the registry infrastructure. It provides stable references: a config that says `@optimizers = "Adam.v1"` will always resolve to the same function even after `Adam.v2` is introduced. Old versions remain registered indefinitely.

```mermaid
graph LR
    subgraph "registry.layers"
        v1["\"Linear.v1\"\n→ Linear_v1_fn"]
        v2["\"Linear.v2\"\n→ Linear_v2_fn"]
    end
    config_v1["config: @layers = \"Linear.v1\""] --> v1
    config_v2["config: @layers = \"Linear.v2\""] --> v2
```

Sources: [thinc/config.py:1-30](), [thinc/tests/test_config.py:119-134]()

---

## Resolution Flow

When `registry.resolve(config)` is called (inherited from `confection.registry`), it traverses the config dictionary and for each block containing a `@<sub_registry>` key, it:

1. Looks up the name in the appropriate sub-registry.
2. Recursively resolves any nested blocks (which may themselves be registered components).
3. Calls the resolved function with the resolved arguments.
4. Returns the constructed object in place of the block.

**Resolution flow diagram**

```mermaid
sequenceDiagram
    participant User as "User code"
    participant confection as "confection.registry.resolve()"
    participant catalogue as "catalogue.Registry"
    participant fn as "Registered function"

    User->>confection: "resolve(config_dict)"
    confection->>confection: "detect @key in block"
    confection->>catalogue: "get('Adam.v1')"
    catalogue-->>confection: "Adam function"
    confection->>confection: "resolve nested blocks recursively"
    confection->>fn: "Adam(learn_rate=..., beta1=..., ...)"
    fn-->>confection: "Optimizer instance"
    confection-->>User: "{'optimizer': <Optimizer>}"
```

Sources: [thinc/config.py:1-30](), [thinc/tests/test_config.py:164-188]()

---

## Creating Custom Registries

`registry.create()` adds a new sub-registry as a class attribute on `registry`. This is the supported way for application code or plugins to define new registry namespaces that integrate with the same config resolution mechanism.

```python
registry.create("my_components", entry_points=False)

@registry.my_components("encoder.v1")
def make_encoder(width: int, depth: int):
    ...
```

The method checks for name collisions and raises `ValueError` if the registry already exists. It calls `catalogue.create("thinc", registry_name, entry_points=entry_points)` internally, so the namespace is still scoped under `"thinc"`.

Sources: [thinc/config.py:19-27]()

The test suite demonstrates subclassing `registry` directly as an alternative pattern for test isolation:

```python
class my_registry(thinc.config.registry):
    cats = catalogue.create("thinc", "tests", "cats", entry_points=False)
```

Sources: [thinc/tests/test_config.py:91-93]()

---

## Entry Points Integration

All built-in sub-registries are created with `entry_points=True`. This means that when a third-party package declares a Python entry point in its `setup.cfg` or `pyproject.toml` under the corresponding namespace (e.g., `thinc_layers`), that function is automatically available in `registry.layers` without any import in the calling code. This is the mechanism by which spaCy registers its layers into thinc's registry.

Sources: [thinc/config.py:10-16]()

---

## Public API Surface

The following names are exported from `thinc/config.py` and re-exported via `thinc.api`:

| Name | Type | Description |
|---|---|---|
| `registry` | `class` | The registry class with all sub-registries |
| `Config` | `class` | TOML config loader (from `confection`) |
| `ConfigValidationError` | `exception` | Raised on schema validation failure |
| `Promise` | `class` | Represents an unresolved config reference |
| `VARIABLE_RE` | `re.Pattern` | Regex for `${section:key}` interpolation |

Sources: [thinc/config.py:1-30]()

---

## Relationship to the Rest of thinc

```mermaid
graph TD
    config_py["thinc/config.py\nregistry class"]
    optimizers_py["thinc/optimizers.py\n@registry.optimizers(...)"]
    schedules_py["thinc/schedules.py\n@registry.schedules(...)"]
    layers_pkg["thinc/layers/\n@registry.layers(...)"]
    loss_py["thinc/loss.py\n@registry.losses(...)"]
    init_py["thinc/initializers.py\n@registry.initializers(...)"]
    confection["confection\n(resolve, Config, Promise)"]
    catalogue["catalogue\n(per-namespace dict)"]
    api["thinc.api\n(re-exports registry, Config)"]

    confection --> config_py
    catalogue --> config_py
    config_py --> optimizers_py
    config_py --> schedules_py
    config_py --> layers_pkg
    config_py --> loss_py
    config_py --> init_py
    config_py --> api
```

Sources: [thinc/config.py:1-30](), [thinc/optimizers.py:1-10]()

---

# Page: Config Files

# Config Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [thinc/__init__.py](thinc/__init__.py)
- [thinc/about.py](thinc/about.py)
- [thinc/config.py](thinc/config.py)
- [thinc/layers/strings2arrays.py](thinc/layers/strings2arrays.py)
- [thinc/optimizers.py](thinc/optimizers.py)
- [thinc/tests/layers/test_basic_tagger.py](thinc/tests/layers/test_basic_tagger.py)
- [thinc/tests/layers/test_mnist.py](thinc/tests/layers/test_mnist.py)
- [thinc/tests/layers/test_with_debug.py](thinc/tests/layers/test_with_debug.py)
- [thinc/tests/test_config.py](thinc/tests/test_config.py)

</details>



This page covers the TOML-like config file syntax used by thinc, how config files are loaded and resolved into live Python objects, and how validation errors are reported. Config files are the declarative interface into the registry system. For documentation on the registry itself — how functions are registered and how sub-registries are defined — see [The Registry](#5.1).

---

## Overview

Thinc's config system is provided by the [`confection`](https://github.com/explosion/confection) library and re-exported from [`thinc/config.py`](thinc/config.py). The three main exported symbols are:

| Symbol | Origin | Purpose |
|---|---|---|
| `Config` | `confection.Config` | Reads, writes, and stores config data |
| `ConfigValidationError` | `confection.ConfigValidationError` | Raised when schema validation fails |
| `VARIABLE_RE` | `confection.VARIABLE_RE` | Regex used to detect interpolation variables |

The `registry` class (also in [`thinc/config.py`](thinc/config.py)) knows how to resolve config data into live Python objects by looking up registered functions.

---

## Config File Syntax

A config file is a plain text file using a syntax that resembles TOML. It is divided into named **sections** and **subsections**, where each subsection is a dotted extension of its parent section name.

### Sections and Scalar Values

A section is declared with a `[name]` header. Key-value pairs beneath it are scalar fields.

```
[optimizer]
beta1 = 0.9
beta2 = 0.999
use_averages = true
```

Supported scalar types:

| Type | Example |
|---|---|
| Integer | `512` |
| Float | `0.001` |
| Boolean | `true` / `false` |
| String | `"Adam.v1"` |

### Registry References (`@registry_name`)

A section can declare that it should be resolved by a registered factory function using a key of the form `@<registry_name>`. The value is the registered name of the function.

```
[optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9
```

When the config is resolved, thinc looks up `"Adam.v1"` in `registry.optimizers` and calls it with the remaining key-value pairs as keyword arguments.

### Nested Components (Subsections)

A subsection nested under a registry-referenced section is passed as a keyword argument to the parent's factory function. The subsection's key is the last segment of the dotted path.

```
[optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9

[optimizer.learn_rate]
@schedules = "warmup_linear.v1"
initial_rate = 0.1
warmup_steps = 10000
total_steps = 100000
```

Here, `learn_rate` is passed to `Adam.v1` as a keyword argument. Its value is the object returned by resolving `warmup_linear.v1`.

**Diagram: Section nesting maps to factory function calls**

```mermaid
graph TD
    A["[optimizer]\n@optimizers = Adam.v1\nbeta1 = 0.9"] -->|"resolves via registry.optimizers"| B["Adam(beta1=0.9, learn_rate=<resolved>)"]
    C["[optimizer.learn_rate]\n@schedules = warmup_linear.v1\ninitial_rate = 0.1"] -->|"resolves via registry.schedules"| D["warmup_linear(initial_rate=0.1, ...)"]
    D -->|"passed as kwarg learn_rate"| B
```

Sources: [thinc/tests/test_config.py:23-88]()

### Positional Arguments (`*`)

Factory functions that accept positional arguments (e.g., `chain.v1` which takes a variable number of sublayers) use the special `*` key in the section path. The order in which subsections appear in the file is preserved.

```
[model.chain]
@layers = "chain.v1"

[model.chain.*.hashembed]
@layers = "HashEmbed.v1"
nO = 8

[model.chain.*.expand_window]
@layers = "expand_window.v1"
window_size = 1
```

The sub-sections under `model.chain.*` are collected in file order and passed as positional arguments to `chain.v1`. The test at [thinc/tests/test_config.py:206-229]() explicitly validates that argument order is preserved and not silently sorted.

---

## Variable Interpolation

Config values can reference other config values using the syntax `${section.path:key}`. The part before `:` is the dot-separated path to the section; the part after `:` is the key within that section.

```
[pipeline.parser.model]
@layers = "spacy.ParserModel.v1"
token_vector_width = 128

[pipeline.parser.model.tok2vec]
@layers = "Tok2Vec.v1"
width = ${pipeline.parser.model:token_vector_width}
```

At load time, `${pipeline.parser.model:token_vector_width}` is replaced with `128` before resolution occurs.

**Diagram: Variable interpolation resolution flow**

```mermaid
flowchart LR
    raw["Raw config string\n(with interpolation variables)"]
    loaded["Config object\n(variables substituted)"]
    resolved["Resolved objects\n(registry calls made)"]

    raw -->|"Config.from_str() / Config.from_disk()"| loaded
    loaded -->|"registry.resolve()"| resolved
```

Sources: [thinc/tests/test_config.py:48-73](), [thinc/config.py:1-31]()

---

## Loading a Config

### From a String

```python
from thinc.api import Config

cfg = Config().from_str(config_string)
```

`from_str` parses the text and substitutes all interpolation variables. The return value is a `Config` object, which behaves like a nested dictionary.

### From a File

```python
cfg = Config().from_disk("/path/to/config.cfg")
```

Both methods are inherited from `confection.Config` and re-exported via [`thinc/config.py:3`]().

### As a Plain Dict

Config data can also be passed as a Python dict directly to `registry.resolve()`. This is useful for programmatic construction of configs:

```python
cfg = {
    "optimizer": {
        "@optimizers": "Adam.v1",
        "learn_rate": 0.001
    }
}
```

See [thinc/tests/test_config.py:143-161]() for a full example including nested dicts and the `*` positional argument pattern.

---

## Resolving a Config

After loading, call `registry.resolve(cfg)` to walk the config tree, look up registered factory functions, and return a dict of instantiated objects.

```python
from thinc.api import Config
from thinc.config import registry

cfg = Config().from_str(config_string)
resolved = registry.resolve(cfg)
optimizer = resolved["optimizer"]
```

**Diagram: How `registry.resolve()` processes a config dict**

```mermaid
flowchart TD
    cfg["Config dict\n(nested, with @keys)"]
    walk["Walk sections recursively"]
    check["Section has @registry_name key?"]
    lookup["Look up function in\ncatalogue registry"]
    call["Call function with\nresolved kwargs"]
    scalar["Return scalar value"]
    result["Resolved Python objects"]

    cfg --> walk
    walk --> check
    check -->|"yes"| lookup
    lookup --> call
    call --> result
    check -->|"no"| scalar
    scalar --> result
```

Sources: [thinc/config.py:1-31](), [thinc/tests/test_config.py:164-188]()

---

## Schema Validation

Thinc uses [Pydantic](https://docs.pydantic.dev/) for optional schema validation during resolution. A Pydantic `BaseModel` subclass can be passed to `registry.resolve()` as a schema, which enforces types and rejects unexpected keys.

When validation fails, a `ConfigValidationError` is raised. This exception is imported from `confection` and re-exported from [`thinc/config.py:3`]().

Example schemas from the test suite:

```python
class HelloIntsSchema(BaseModel):
    hello: int
    world: int

    class Config:
        extra = "forbid"
```

[thinc/tests/test_config.py:95-109]()

The `extra = "forbid"` setting causes `ConfigValidationError` to be raised if the config contains any key not declared in the schema.

---

## Complete Example

Below is the full `EXAMPLE_CONFIG` from the test suite, annotated to show the different features in use:

```
[optimizer]
@optimizers = "Adam.v1"          # registry reference
beta1 = 0.9
beta2 = 0.999
use_averages = true

[optimizer.learn_rate]            # nested component, passed as kwarg
@schedules = "warmup_linear.v1"
initial_rate = 0.1
warmup_steps = 10000
total_steps = 100000

[pipeline.parser.model]
@layers = "spacy.ParserModel.v1"
token_vector_width = 128

[pipeline.parser.model.tok2vec]
@layers = "Tok2Vec.v1"
width = ${pipeline.parser.model:token_vector_width}   # interpolation

[pipeline.parser.model.tok2vec.embed.hidden]
@layers = "MLP.v1"
outputs = ${pipeline.parser.model.tok2vec.embed:width} # deeper interpolation
```

Sources: [thinc/tests/test_config.py:23-74]()

---

## Relationship to the Registry

The config system and the registry are tightly coupled. Config files are only useful if the referenced factory functions exist in the appropriate sub-registry (e.g., `registry.optimizers`, `registry.layers`). The `@key` in a config section must exactly match the name under which a function was registered.

```mermaid
flowchart LR
    cfg["Config file\n@optimizers = Adam.v1"]
    reg["registry.optimizers\n(catalogue registry)"]
    fn["Adam() factory function\n(thinc/optimizers.py)"]
    obj["Optimizer instance"]

    cfg -->|"key lookup"| reg
    reg -->|"registered as Adam.v1"| fn
    fn -->|"called with config kwargs"| obj
```

Sources: [thinc/config.py:8-17](), [thinc/optimizers.py:56-78]()

For details on how functions are registered and how to add custom registries, see [The Registry](#5.1).

---

# Page: Layers

# Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/api.py](thinc/api.py)
- [thinc/layers/__init__.py](thinc/layers/__init__.py)
- [thinc/layers/embed.py](thinc/layers/embed.py)
- [thinc/layers/hashembed.py](thinc/layers/hashembed.py)
- [thinc/layers/linear.py](thinc/layers/linear.py)
- [thinc/layers/lstm.py](thinc/layers/lstm.py)
- [thinc/layers/maxout.py](thinc/layers/maxout.py)
- [thinc/layers/mish.py](thinc/layers/mish.py)
- [thinc/layers/relu.py](thinc/layers/relu.py)
- [thinc/layers/remap_ids.py](thinc/layers/remap_ids.py)
- [thinc/layers/softmax.py](thinc/layers/softmax.py)
- [thinc/tests/layers/test_layers_api.py](thinc/tests/layers/test_layers_api.py)
- [website/docs/api-layers.md](website/docs/api-layers.md)

</details>



This page covers the `thinc.layers` package: the general pattern by which all layers are constructed, the five major layer categories, and how they integrate with the rest of the system. Detailed documentation for each category lives in the subsections:

- Weight-bearing dense layers → [Weight Layers](#6.1)
- Lookup and hash-based embeddings → [Embedding Layers](#6.2)
- Sequential recurrent models → [Recurrent Layers](#6.3)
- Model composition functions → [Combinators](#6.4)
- Pooling and data-shape adapters → [Reduction and Data Transformation Layers](#6.5)

For the `Model` class itself (the object every layer returns) see [The Model Class](#3.1). For external-framework wrappers such as `PyTorchWrapper` and `TensorFlowWrapper`, see [External Framework Integration](#8).

---

## Package Structure

All layers are implemented as individual modules under `thinc/layers/` and re-exported through `thinc/layers/__init__.py` [thinc/layers/__init__.py:1-170](). The entire collection is then re-exported again through `thinc/api.py` [thinc/api.py:23-105](), making `from thinc.api import <LayerName>` the standard import pattern.

**Layer category overview**

| Category | Representative functions | Subsection |
|---|---|---|
| Weight layers | `Linear`, `Relu`, `Mish`, `Maxout`, `Softmax`, `Gelu`, `Dish`, `LayerNorm`, `Dropout` | [6.1](#6.1) |
| Embedding layers | `Embed`, `HashEmbed` | [6.2](#6.2) |
| Recurrent layers | `LSTM`, `PyTorchLSTM` | [6.3](#6.3) |
| Combinators | `chain`, `concatenate`, `add`, `clone`, `residual`, `bidirectional`, `map_list`, `tuplify`, `expand_window` | [6.4](#6.4) |
| Reduction & transforms | `reduce_mean`, `reduce_max`, `reduce_sum`, `reduce_first`, `reduce_last`, `with_array`, `with_padded`, `with_ragged`, `strings2arrays`, `remap_ids`, `SparseLinear` | [6.5](#6.5) |
| Framework wrappers | `PyTorchWrapper`, `TensorFlowWrapper`, `MXNetWrapper`, `TorchScriptWrapper_v1` | [8](#8) |

---

## The Layer-Creation Pattern

Every layer in `thinc.layers` follows the same three-function structure:

**Layer structure diagram**

```mermaid
graph TD
    subgraph "thinc/layers/linear.py (example)"
        A["Linear() - creation function\n@registry.layers('Linear.v1')"]
        B["forward(model, X, is_train)\n→ Tuple[OutT, Callable]"]
        C["init(init_W, init_b, model, X, Y)\n→ None"]
    end

    A -->|"constructs Model with\nforward=forward\ninit=partial(init,...)"| D["Model[Floats2d, Floats2d]"]
    B -->|"closes over intermediate values\nfor use in backprop"| E["backprop(dY) → InT"]
    C -->|"calls model.set_dim()\nmodel.set_param()"| D
    D -->|"registered under"| F["registry.layers"]
```

Sources: [thinc/layers/linear.py:1-62](), [thinc/layers/relu.py:1-71](), [thinc/layers/mish.py:1-77](), [thinc/layers/maxout.py:1-83]()

### Creation function

Each public function (e.g. `Linear`, `Relu`, `Mish`) is decorated with `@registry.layers("Name.vN")`. It:
1. Resolves any `None` defaults for `init_W` and `init_b` to standard initializers.
2. Constructs and returns a `Model` instance via `Model(name, forward, init=..., dims={...}, params={...}, attrs={...})`.
3. Optionally wraps the result in `chain(...)` to append `LayerNorm` or `Dropout` when the `normalize` or `dropout` arguments are provided.

### Forward function

The `forward` function has the signature `forward(model, X, is_train) -> Tuple[output, backprop_fn]`. It:
- Reads parameters with `model.get_param(...)`.
- Computes the output using `model.ops.*` methods (e.g. `model.ops.gemm`, `model.ops.affine`, `model.ops.relu`).
- Defines and returns a `backprop` closure that accumulates gradients via `model.inc_grad(...)`.

### Init function

The `init` function has the signature `init(model, X=None, Y=None)` (often partially applied with initializer callables). It:
- Infers missing dimensions from sample data using `get_width(X)` / `get_width(Y)`.
- Allocates parameters by calling `model.set_param("W", init_W(model.ops, shape))`.

---

## Layer Anatomy: Detailed Data Flow

**Forward and backward pass data flow**

```mermaid
graph LR
    X["X\n(input array)"] --> FWD["forward(model, X, is_train)"]
    FWD --> Y["Y\n(output array)"]
    FWD --> BP["backprop(dY) closure\n(captures X, Y, W, mask, etc.)"]
    dY["dY\n(upstream gradient)"] --> BP
    BP --> dX["dX\n(input gradient)"]
    BP -->|"model.inc_grad('W', dW)"| GRAD["model._grads\n(accumulated gradients)"]
    PARAMS["model._params\n(W, b, E, LSTM, ...)"] -->|"model.get_param('W')"| FWD
```

Sources: [thinc/layers/linear.py:35-46](), [thinc/layers/relu.py:44-56](), [thinc/layers/lstm.py:118-156]()

---

## Registry Integration

Every creation function is registered under `registry.layers` from [thinc/config.py](#5.1), using versioned names. This enables layers to be instantiated from config files.

```toml
# Config file example
[model]
@layers = "Linear.v1"
nO = 128
nI = 64
```

The versioning convention (`v1`, `v2`) allows breaking changes to a layer's interface without removing the original. For example, `Softmax.v1` and `Softmax_v2` (registered as `"Softmax.v2"`) exist side by side in [thinc/layers/softmax.py]() [thinc/layers/softmax.py:13-60]().

---

## Layer Dependency Map

**Module-level import topology for thinc.layers**

```mermaid
graph TD
    API["thinc.api"] -->|"re-exports all"| INIT["thinc/layers/__init__.py"]

    INIT --> WL["Weight layers\nlinear.py  relu.py  mish.py\nmaxout.py  softmax.py  gelu.py\ndish.py  swish.py  layernorm.py\ndropout.py  sigmoid.py  clipped_linear.py\nhard_swish.py  hard_swish_mobilenet.py"]

    INIT --> EL["Embedding layers\nembed.py  hashembed.py"]

    INIT --> RL["Recurrent layers\nlstm.py"]

    INIT --> CB["Combinators\nchain.py  add.py  clone.py\nconcatenate.py  residual.py\nbidirectional.py  map_list.py\ntuplify.py  expand_window.py"]

    INIT --> DT["Reduction & transforms\nreduce_mean.py  reduce_max.py\nreduce_sum.py  reduce_first.py  reduce_last.py\nwith_array.py  with_padded.py  with_ragged.py\nstrings2arrays.py  remap_ids.py\nsparselinear.py  list2ragged.py  ragged2list.py\nlist2padded.py  padded2list.py"]

    INIT --> FW["Framework wrappers\npytorchwrapper.py  tensorflowwrapper.py\nmxnetwrapper.py  torchscriptwrapper.py\nlstm.py (PyTorchLSTM)"]

    WL --> MODEL["thinc.model.Model"]
    EL --> MODEL
    RL --> MODEL
    CB --> MODEL
    DT --> MODEL
    FW --> MODEL
    FW --> SHIMS["thinc.shims\n(PyTorchShim, TensorFlowShim, ...)"]
```

Sources: [thinc/layers/__init__.py:1-170](), [thinc/api.py:23-105]()

---

## Common Parameters

Many weight-bearing layers share a consistent set of constructor parameters:

| Parameter | Type | Description |
|---|---|---|
| `nO` | `Optional[int]` | Output vector width. Inferred from data if `None`. |
| `nI` | `Optional[int]` | Input vector width. Inferred from data if `None`. |
| `init_W` | `Optional[Callable]` | Initializer for the weights matrix `W`. Defaults vary by activation. |
| `init_b` | `Optional[Callable]` | Initializer for the bias vector `b`. Defaults to `zero_init`. |
| `dropout` | `Optional[float]` | When set, appends a `Dropout` layer via `chain`. |
| `normalize` | `bool` | When `True`, appends a `LayerNorm` layer via `chain`. |

The `normalize` and `dropout` parameters are present on `Relu`, `Mish`, `Maxout`, `Gelu`, `Swish`, `Dish`, and related activation layers. When both are set, the chain becomes: `[core layer] >> LayerNorm >> Dropout`.

Sources: [thinc/layers/relu.py:17-41](), [thinc/layers/mish.py:17-44](), [thinc/layers/maxout.py:17-42]()

---

## Dimension Inference

Dimensions (`nO`, `nI`) can be left as `None` at construction time and filled in lazily during `model.initialize(X, Y)`. The `init` function receives sample `X` and `Y` values and calls `model.set_dim("nI", get_width(X))` and `model.set_dim("nO", get_width(Y))` to populate them.

This means the following is valid:

```python
# nO and nI resolved from X and Y during initialize()
model = chain(Linear(), Relu(), Softmax())
model.initialize(X=sample_X, Y=sample_Y)
```

Combinators such as `chain` propagate dimension information between layers during initialization. See [Combinators](#6.4) for details.

Sources: [thinc/layers/linear.py:49-61](), [thinc/layers/relu.py:59-71](), [thinc/layers/maxout.py:69-82]()

---

# Page: Weight Layers

# Weight Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/api.py](thinc/api.py)
- [thinc/layers/__init__.py](thinc/layers/__init__.py)
- [thinc/layers/embed.py](thinc/layers/embed.py)
- [thinc/layers/hashembed.py](thinc/layers/hashembed.py)
- [thinc/layers/linear.py](thinc/layers/linear.py)
- [thinc/layers/lstm.py](thinc/layers/lstm.py)
- [thinc/layers/maxout.py](thinc/layers/maxout.py)
- [thinc/layers/mish.py](thinc/layers/mish.py)
- [thinc/layers/relu.py](thinc/layers/relu.py)
- [thinc/layers/remap_ids.py](thinc/layers/remap_ids.py)
- [thinc/layers/softmax.py](thinc/layers/softmax.py)
- [thinc/tests/layers/test_layers_api.py](thinc/tests/layers/test_layers_api.py)
- [website/docs/api-layers.md](website/docs/api-layers.md)

</details>



This page documents the weight-carrying and closely related layers in `thinc.layers`. These are layers that maintain internal parameter tensors (`W`, `b`, `G`, etc.) used during the forward pass. Activation-only wrappers (`sigmoid_activation`, `softmax_activation`) and normalization helpers (`LayerNorm`, `Dropout`) are also covered here because they are tightly integrated into the dense-layer construction pattern.

For embedding lookup layers (`Embed`, `HashEmbed`) see page [6.2](). For recurrent layers (`LSTM`, `PyTorchLSTM`) see page [6.3](). For combinators such as `chain` and `concatenate` see page [6.4](). For reduction and data transformation layers see page [6.5]().

All layers described here are importable directly from `thinc.api` (see [thinc/api.py:23-105]()).

---

## Common Architecture Pattern

Almost all dense weight layers in thinc follow the same two-phase structure:

**Layer Architecture: affine transform → activation**

```mermaid
flowchart LR
    X["X\n(Floats2d, batch × nI)"]
    affine["affine\nY = X @ W.T + b"]
    act["activation\n(relu, mish, softmax, ...)"]
    Y["Y\n(Floats2d, batch × nO)"]
    X --> affine --> act --> Y
```

The `forward` function in each layer module calls `model.ops.affine` or `model.ops.gemm`, then applies the activation via the `Ops` backend (see page [4.1]()). The backpropagation closure accumulates gradients into `W` and `b` via `model.inc_grad`.

Layers that accept `normalize=True` or a `dropout` argument wrap themselves using `chain()` with `LayerNorm` or `Dropout` respectively:

**Normalize and Dropout Wrapping Pattern**

```mermaid
flowchart LR
    core["CoreLayer\n(e.g. Relu)"]
    ln["LayerNorm\n(if normalize=True)"]
    drop["Dropout\n(if dropout != None)"]
    out["Model returned\nto caller"]
    core --> ln --> drop --> out
```

This wrapping is performed internally by the creation function using `chain(model, LayerNorm(nI=nO))` and `chain(model, Dropout(dropout))` — see for example [thinc/layers/relu.py:37-41]() or [thinc/layers/maxout.py:38-42]().

Sources: [thinc/layers/relu.py](), [thinc/layers/mish.py](), [thinc/layers/maxout.py](), [thinc/layers/linear.py](), [thinc/layers/softmax.py]()

---

## Common Parameters

Most dense layers share the following constructor parameters:

| Parameter   | Type                   | Default                  | Description                                                     |
|-------------|------------------------|--------------------------|-----------------------------------------------------------------|
| `nO`        | `Optional[int]`        | `None`                   | Output vector width. Inferred from data during `initialize`.    |
| `nI`        | `Optional[int]`        | `None`                   | Input vector width. Inferred from data during `initialize`.     |
| `init_W`    | `Optional[Callable]`   | varies (see table below) | Initializer function for the weight matrix `W`.                  |
| `init_b`    | `Optional[Callable]`   | `zero_init`              | Initializer function for the bias vector `b`.                    |
| `dropout`   | `Optional[float]`      | `None`                   | If set, appends a `Dropout` layer via `chain`.                  |
| `normalize` | `bool`                 | `False`                  | If `True`, appends a `LayerNorm` layer via `chain`.             |

Initializer functions have the signature `(ops: Ops, shape: tuple) -> FloatsXd`. See page [7.3]() for available initializers.

The weight matrix `W` has shape `(nO, nI)` and bias `b` has shape `(nO,)`, unless otherwise noted (e.g. `Maxout` uses a 3D `W`).

Sources: [thinc/layers/linear.py](), [thinc/layers/relu.py](), [thinc/layers/mish.py](), [thinc/layers/maxout.py](), [thinc/layers/softmax.py]()

---

## Layer Registry Map

**Registry names to source files**

```mermaid
graph LR
    subgraph "thinc/layers/"
        linear_f["linear.py\nLinear.v1"]
        relu_f["relu.py\nRelu.v1"]
        mish_f["mish.py\nMish.v1"]
        maxout_f["maxout.py\nMaxout.v1"]
        softmax_f["softmax.py\nSoftmax.v1 / Softmax.v2"]
        sigmoid_f["sigmoid.py\nSigmoid.v1"]
        logistic_f["logistic.py\nLogistic.v1"]
        gelu_f["gelu.py\nGelu.v1"]
        swish_f["swish.py\nSwish.v1"]
        dish_f["dish.py\nDish.v1"]
        clipped_f["clipped_linear.py\nClippedLinear.v1\nReluK.v1\nHardSigmoid.v1\nHardTanh.v1"]
        hardswish_f["hard_swish.py\nHardSwish.v1"]
        hardswishm_f["hard_swish_mobilenet.py\nHardSwishMobilenet.v1"]
        multisoftmax_f["multisoftmax.py\nMultiSoftmax.v1"]
        layernorm_f["layernorm.py\nLayerNorm.v1"]
        dropout_f["dropout.py\nDropout.v1"]
        pa_f["parametricattention.py\nParametricAttention.v1"]
        pa2_f["parametricattention_v2.py\nParametricAttention.v2"]
        sigact_f["sigmoid_activation.py\nsigmoid_activation.v1"]
        softact_f["softmax_activation.py\nsoftmax_activation.v1"]
    end
```

Sources: [thinc/layers/__init__.py](), [thinc/api.py:23-105]()

---

## Dense Weight Layers

### `Linear`

**Registry name:** `Linear.v1`  
**File:** [thinc/layers/linear.py]()

Multiplies inputs by weight matrix `W` and adds bias `b`: `Y = X @ W.T + b`. No activation function is applied. Equivalent to PyTorch's `nn.Linear` or Keras's `Dense`.

| Parameter | Type              | Default               |
|-----------|-------------------|-----------------------|
| `nO`      | `Optional[int]`   | `None`                |
| `nI`      | `Optional[int]`   | `None`                |
| `init_W`  | `Optional[Callable]` | `glorot_uniform_init` |
| `init_b`  | `Optional[Callable]` | `zero_init`           |

- **Params:** `W` (nO × nI), `b` (nO,)
- **Input/Output:** `Floats2d → Floats2d`
- **Does not** support `normalize` or `dropout` arguments — use `chain(Linear(...), Dropout(...))` explicitly if needed.

Sources: [thinc/layers/linear.py]()

---

### `Relu`

**Registry name:** `Relu.v1`  
**File:** [thinc/layers/relu.py]()

Dense layer followed by the ReLU activation (`max(0, x)`). Supports optional `normalize` and `dropout` chaining.

| Parameter   | Type              | Default               |
|-------------|-------------------|-----------------------|
| `nO`        | `Optional[int]`   | `None`                |
| `nI`        | `Optional[int]`   | `None`                |
| `init_W`    | `Optional[Callable]` | `glorot_uniform_init` |
| `init_b`    | `Optional[Callable]` | `zero_init`           |
| `dropout`   | `Optional[float]` | `None`                |
| `normalize` | `bool`            | `False`               |

- **Params:** `W` (nO × nI), `b` (nO,)
- **Input/Output:** `Floats2d → Floats2d`
- **Backend call:** `model.ops.relu(Y)`, `model.ops.backprop_relu(dY, Y)`

Sources: [thinc/layers/relu.py]()

---

### `Mish`

**Registry name:** `Mish.v1`  
**File:** [thinc/layers/mish.py]()

Dense layer followed by the Mish activation (`x * tanh(softplus(x))`), as described in [Misra 2019](https://arxiv.org/pdf/1908.08681.pdf). Shares the same parameter signature as `Relu`.

| Parameter   | Type              | Default               |
|-------------|-------------------|-----------------------|
| `nO`        | `Optional[int]`   | `None`                |
| `nI`        | `Optional[int]`   | `None`                |
| `init_W`    | `Optional[Callable]` | `glorot_uniform_init` |
| `init_b`    | `Optional[Callable]` | `zero_init`           |
| `dropout`   | `Optional[float]` | `None`                |
| `normalize` | `bool`            | `False`               |

- **Params:** `W` (nO × nI), `b` (nO,)
- **Input/Output:** `Floats2d → Floats2d`
- **Backend calls:** `model.ops.mish(Y_pre_mish)`, `model.ops.backprop_mish(dY, Y_pre_mish)`

Sources: [thinc/layers/mish.py]()

---

### `Gelu`

**Registry name:** `Gelu.v1`  
**File:** [thinc/layers/gelu.py]()

Dense layer with the Gaussian Error Linear Unit activation (`x * Φ(x)`, where Φ is the Gaussian CDF). Commonly used in transformer feed-forward blocks. Thinc computes the exact GELU, not an approximation.

| Parameter   | Type              | Default            |
|-------------|-------------------|--------------------|
| `nO`        | `Optional[int]`   | `None`             |
| `nI`        | `Optional[int]`   | `None`             |
| `init_W`    | `Optional[Callable]` | `he_normal_init` |
| `init_b`    | `Optional[Callable]` | `zero_init`      |
| `dropout`   | `Optional[float]` | `None`             |
| `normalize` | `bool`            | `False`            |

- **Params:** `W` (nO × nI), `b` (nO,)
- **Input/Output:** `Floats2d → Floats2d`

Sources: [thinc/layers/__init__.py:21](), [website/docs/api-layers.md:418-451]()

---

### `Swish`

**Registry name:** `Swish.v1`  
**File:** [thinc/layers/swish.py]()

Dense layer with the Swish activation (`x * σ(x)`), also known as SiLU. Similar to `Gelu` but uses the logistic CDF instead of the Gaussian CDF.

| Parameter   | Type              | Default            |
|-------------|-------------------|--------------------|
| `nO`        | `Optional[int]`   | `None`             |
| `nI`        | `Optional[int]`   | `None`             |
| `init_W`    | `Optional[Callable]` | `he_normal_init` |
| `init_b`    | `Optional[Callable]` | `zero_init`      |
| `dropout`   | `Optional[float]` | `None`             |
| `normalize` | `bool`            | `False`            |

- **Params:** `W` (nO × nI), `b` (nO,)
- **Input/Output:** `Floats2d → Floats2d`

Sources: [thinc/layers/__init__.py:65](), [website/docs/api-layers.md:385-416]()

---

### `Dish`

**Registry name:** `Dish.v1`  
**File:** [thinc/layers/dish.py]()

Dense layer with the Dish ("Daniël's Swish-like") activation. A non-monotonic activation similar in shape to GELU and Swish, but avoids `exp` and `erf` computations, making it faster in practice.

| Parameter   | Type              | Default            |
|-------------|-------------------|--------------------|
| `nO`        | `Optional[int]`   | `None`             |
| `nI`        | `Optional[int]`   | `None`             |
| `init_W`    | `Optional[Callable]` | `he_normal_init` |
| `init_b`    | `Optional[Callable]` | `zero_init`      |
| `dropout`   | `Optional[float]` | `None`             |
| `normalize` | `bool`            | `False`            |

- **Params:** `W` (nO × nI), `b` (nO,)
- **Input/Output:** `Floats2d → Floats2d`

Sources: [thinc/layers/__init__.py:13](), [website/docs/api-layers.md:47-78]()

---

### `Sigmoid`

**Registry name:** `Sigmoid.v1`  
**File:** [thinc/layers/sigmoid.py]()

Dense layer followed by the sigmoid activation. Typically used as an output layer for multi-label classification (multiple classes can be active simultaneously, in contrast to `Softmax`).

| Parameter | Type              | Default               |
|-----------|-------------------|-----------------------|
| `nO`      | `Optional[int]`   | `None`                |
| `nI`      | `Optional[int]`   | `None`                |
| `init_W`  | `Optional[Callable]` | `glorot_uniform_init` |
| `init_b`  | `Optional[Callable]` | `zero_init`           |

- **Params:** `W` (nO × nI), `b` (nO,)
- **Input/Output:** `Floats2d → Floats2d`

Sources: [thinc/layers/__init__.py:59](), [website/docs/api-layers.md:244-268]()

---

### `Logistic`

**Registry name:** `Logistic.v1`  
**File:** [thinc/layers/logistic.py]()

A dense layer with logistic (sigmoid) output activation. Similar to `Sigmoid` but may differ in parameter naming conventions. Both map `Floats2d → Floats2d`.

Sources: [thinc/layers/__init__.py:28](), [thinc/tests/layers/test_layers_api.py:66]()

---

### `Maxout`

**Registry name:** `Maxout.v1`  
**File:** [thinc/layers/maxout.py]()

Dense layer with the maxout activation ([Goodfellow et al., 2013](https://arxiv.org/abs/1302.4389)). Maxout requires a 3D weight tensor because it maintains `nP` "pieces" per output unit and selects the maximum across pieces:

```
W shape:  (nO, nP, nI)
b shape:  (nO, nP)
Z shape:  (batch, nO, nP)
output:   argmax over nP dim  →  (batch, nO)
```

| Parameter   | Type              | Default               |
|-------------|-------------------|-----------------------|
| `nO`        | `Optional[int]`   | `None`                |
| `nI`        | `Optional[int]`   | `None`                |
| `nP`        | `Optional[int]`   | `3`                   |
| `init_W`    | `Optional[Callable]` | `glorot_uniform_init` |
| `init_b`    | `Optional[Callable]` | `zero_init`           |
| `dropout`   | `Optional[float]` | `None`                |
| `normalize` | `bool`            | `False`               |

- **Params:** `W` (nO × nP × nI), `b` (nO × nP)
- **Input/Output:** `Floats2d → Floats2d`
- **Backend calls:** `model.ops.maxout(Z)`, `model.ops.backprop_maxout(d_best, which, nP)`

Sources: [thinc/layers/maxout.py]()

---

## Clipped and Hard Activation Layers

These layers use activation functions that are computationally cheaper than their smooth counterparts because they avoid transcendental functions. All are defined in [thinc/layers/clipped_linear.py]() (for `ClippedLinear`, `ReluK`, `HardSigmoid`, `HardTanh`) or dedicated files for `HardSwish` and `HardSwishMobilenet`.

### Activation function summary

| Layer name             | Registry name            | Activation formula                                              |
|------------------------|--------------------------|------------------------------------------------------------------|
| `ClippedLinear`        | `ClippedLinear.v1`       | `clip(x, min_val, max_val)` (hard clip)                         |
| `ReluK`                | `ReluK.v1`               | `clip(x, 0, k)` — ReLU with an upper bound                     |
| `HardSigmoid`          | `HardSigmoid.v1`         | `clip(x/6 + 0.5, 0, 1)` — piecewise linear sigmoid approx.     |
| `HardTanh`             | `HardTanh.v1`            | `clip(x, -1, 1)` — piecewise linear tanh approximation         |
| `HardSwish`            | `HardSwish.v1`           | `x * HardSigmoid(x)`                                           |
| `HardSwishMobilenet`   | `HardSwishMobilenet.v1`  | `x * clip(x + 3, 0, 6) / 6` — MobileNetV3 variant             |

All layers in this group:
- Accept `nO`, `nI`, `init_W`, `init_b`, `dropout`, `normalize` parameters.
- Produce `Floats2d → Floats2d`.
- Default `init_W` varies by layer; `init_b` defaults to `zero_init`.

Sources: [thinc/layers/__init__.py:10](), [thinc/layers/__init__.py:18-19](), [thinc/tests/layers/test_layers_api.py:78-90](), [website/docs/api-layers.md:453-580]()

---

## Output Layers

### `Softmax`

**Registry name:** `Softmax.v1`  
**File:** [thinc/layers/softmax.py:13-32]()

A linear projection followed by a softmax normalization. Intended as an output layer for single-label classification. Both `init_W` and `init_b` default to `zero_init` (unlike hidden layers which use `glorot_uniform_init`).

| Parameter | Type              | Default     |
|-----------|-------------------|-------------|
| `nO`      | `Optional[int]`   | `None`      |
| `nI`      | `Optional[int]`   | `None`      |
| `init_W`  | `Optional[Callable]` | `zero_init` |
| `init_b`  | `Optional[Callable]` | `zero_init` |

- **Attrs:** `softmax_normalize=True`, `softmax_temperature=1.0`
- **Params:** `W` (nO × nI), `b` (nO,)
- **Input/Output:** `Floats2d → Floats2d`

---

### `Softmax_v2`

**Registry name:** `Softmax.v2`  
**File:** [thinc/layers/softmax.py:35-60]()

Extends `Softmax.v1` with explicit control over normalization and temperature. The `normalize_outputs` flag allows the layer to produce raw logits instead of probabilities (note: backprop raises `ValueError` if `normalize_outputs=False`). Temperature scaling divides logits before softmax.

| Parameter          | Type              | Default     |
|--------------------|-------------------|-------------|
| `nO`               | `Optional[int]`   | `None`      |
| `nI`               | `Optional[int]`   | `None`      |
| `init_W`           | `Optional[Callable]` | `zero_init` |
| `init_b`           | `Optional[Callable]` | `zero_init` |
| `normalize_outputs`| `bool`            | `True`      |
| `temperature`      | `float`           | `1.0`       |

- **Validation:** `temperature` must be positive (`validate_temperature` at [thinc/layers/softmax.py:112-115]()).

Sources: [thinc/layers/softmax.py]()

---

### `MultiSoftmax`

**Registry name:** `MultiSoftmax.v1`  
**File:** [thinc/layers/multisoftmax.py]()

Applies multiple softmax outputs over different segments of the output vector. The output width is `sum(nOs)`. Useful for tasks with multiple independent categorical outputs per example.

| Parameter | Type              | Description                        |
|-----------|-------------------|------------------------------------|
| `nOs`     | `Tuple[int, ...]` | Sizes of each softmax output group |
| `nI`      | `Optional[int]`   | Input width                        |

- **Input/Output:** `Floats2d → Floats2d`

Sources: [thinc/layers/__init__.py:33](), [thinc/tests/layers/test_layers_api.py:129]()

---

## Normalization and Regularization

### `LayerNorm`

**Registry name:** `LayerNorm.v1`  
**File:** [thinc/layers/layernorm.py]()

Applies layer normalization ([Ba et al., 2016](https://arxiv.org/abs/1607.06450)) to its input. This layer does not change the dimensionality of the input. It is the layer appended when `normalize=True` is passed to dense layers.

| Parameter | Type              | Description                |
|-----------|-------------------|----------------------------|
| `nI`      | `Optional[int]`   | Input (and output) width   |

- **Params:** `b` (nI,) — bias, `G` (nI,) — scale/gain
- **Input/Output:** `Floats2d → Floats2d` (same shape)
- When used as an optional component, it is wired via `chain(model, LayerNorm(nI=nO))` inside each dense layer's creation function.

Sources: [thinc/layers/__init__.py:21](), [thinc/layers/relu.py:38](), [thinc/layers/maxout.py:39](), [website/docs/api-layers.md:182-204]()

---

### `Dropout`

**Registry name:** `Dropout.v1`  
**File:** [thinc/layers/dropout.py]()

Zeros input cells with probability `dropout_rate` during training and rescales the remaining cells. During inference (when `is_train=False`), no dropout is applied. Operates generically over `ArrayXd`, `Sequence[ArrayXd]`, `Ragged`, and `Padded` inputs.

| Parameter      | Type    | Default | Description                                           |
|----------------|---------|---------|-------------------------------------------------------|
| `dropout_rate` | `float` | `0.0`   | Probability of zeroing a cell. Values ~0.2 are common.|

- **No weight parameters.** Stores `dropout_rate` as an attribute.
- **Input/Output:** `T → T` (same type and shape as input)
- The dropout mask is obtained via `model.ops.get_dropout_mask`. No mask is applied when `dropout_rate <= 0` or during prediction.
- When dense layers accept a `dropout` argument, they internally call `chain(model, Dropout(dropout))` after constructing the core layer.

To adjust the rate after construction (e.g. to anneal dropout), access the attribute directly:

```python
for node in model.walk():
    if node.name == "dropout":
        node.attrs["dropout_rate"] = new_rate
```

Sources: [thinc/layers/__init__.py:14](), [thinc/tests/layers/test_layers_api.py:178-185](), [website/docs/api-layers.md:80-116]()

---

## Attention Layers

### `ParametricAttention`

**Registry name:** `ParametricAttention.v1`  
**File:** [thinc/layers/parametricattention.py]()

Computes a weighted sum over a `Ragged` sequence, where the scalar attention weights are derived from a learned parameter vector applied to each token representation. Useful for sequence-level aggregation without a full attention mechanism.

| Parameter | Type            | Description    |
|-----------|-----------------|----------------|
| `nO`      | `Optional[int]` | Sequence width |

- **Input/Output:** `Ragged → Ragged`

---

### `ParametricAttention_v2`

**Registry name:** `ParametricAttention.v2`  
**File:** [thinc/layers/parametricattention_v2.py]()

An updated version of `ParametricAttention` that accepts an optional `key_transform` layer applied to input representations before computing attention scores. This allows non-linear projections as part of the attention mechanism.

| Parameter       | Type                          | Description                                           |
|-----------------|-------------------------------|-------------------------------------------------------|
| `nO`            | `Optional[int]`               | Sequence width                                        |
| `key_transform` | `Optional[Model[Floats2d, Floats2d]]` | Optional transformation applied before scoring |

- **Input/Output:** `Ragged → Ragged`
- `key_transform` can be specified from config using the `@layers` registry key, e.g.:
  ```toml
  [model]
  @layers = "ParametricAttention.v2"

  [model.key_transform]
  @layers = "Gelu.v1"
  ```

Sources: [thinc/layers/__init__.py:37-38](), [thinc/tests/layers/test_layers_api.py:131-133]()

---

## Activation-Only Layers (No Weights)

These layers apply an activation function element-wise with no projection. They are useful when you want to compose your own affine transform separately.

### `sigmoid_activation`

**Registry name:** `sigmoid_activation.v1`  
**File:** [thinc/layers/sigmoid_activation.py]()

Applies the sigmoid logistic function to its input. No parameters.

- **Input/Output:** `FloatsXd → FloatsXd`

### `softmax_activation`

**Registry name:** `softmax_activation.v1`  
**File:** [thinc/layers/softmax_activation.py]()

Applies softmax normalization to its input. No parameters.

- **Input/Output:** `FloatsXd → FloatsXd`

Sources: [thinc/layers/__init__.py:61-62](), [thinc/tests/layers/test_layers_api.py:94-95]()

---

## Summary Table

| Layer                  | Registry name              | Activation        | `normalize` | `dropout` | Default `init_W`      |
|------------------------|----------------------------|-------------------|--------------|-----------|-----------------------|
| `Linear`               | `Linear.v1`                | none              | ✗            | ✗         | `glorot_uniform_init` |
| `Relu`                 | `Relu.v1`                  | ReLU              | ✓            | ✓         | `glorot_uniform_init` |
| `Mish`                 | `Mish.v1`                  | Mish              | ✓            | ✓         | `glorot_uniform_init` |
| `Gelu`                 | `Gelu.v1`                  | GELU              | ✓            | ✓         | `he_normal_init`      |
| `Swish`                | `Swish.v1`                 | Swish (SiLU)      | ✓            | ✓         | `he_normal_init`      |
| `Dish`                 | `Dish.v1`                  | Dish              | ✓            | ✓         | `he_normal_init`      |
| `Sigmoid`              | `Sigmoid.v1`               | Sigmoid           | ✗            | ✗         | `glorot_uniform_init` |
| `Logistic`             | `Logistic.v1`              | Logistic          | ✗            | ✗         | varies                |
| `Maxout`               | `Maxout.v1`                | Maxout            | ✓            | ✓         | `glorot_uniform_init` |
| `ClippedLinear`        | `ClippedLinear.v1`         | clip(x, lo, hi)   | ✓            | ✓         | `glorot_uniform_init` |
| `ReluK`                | `ReluK.v1`                 | clip(x, 0, k)     | ✓            | ✓         | `glorot_uniform_init` |
| `HardSigmoid`          | `HardSigmoid.v1`           | Hard sigmoid      | ✓            | ✓         | `glorot_uniform_init` |
| `HardTanh`             | `HardTanh.v1`              | clip(x, -1, 1)    | ✓            | ✓         | `glorot_uniform_init` |
| `HardSwish`            | `HardSwish.v1`             | Hard swish        | ✓            | ✓         | `glorot_uniform_init` |
| `HardSwishMobilenet`   | `HardSwishMobilenet.v1`    | MobileNet swish   | ✓            | ✓         | `glorot_uniform_init` |
| `Softmax`              | `Softmax.v1`               | Softmax           | ✗            | ✗         | `zero_init`           |
| `Softmax_v2`           | `Softmax.v2`               | Softmax (±temp)   | ✗            | ✗         | `zero_init`           |
| `MultiSoftmax`         | `MultiSoftmax.v1`          | Softmax × groups  | ✗            | ✗         | `zero_init`           |
| `LayerNorm`            | `LayerNorm.v1`             | normalization     | n/a          | ✗         | n/a                   |
| `Dropout`              | `Dropout.v1`               | none (mask)       | ✗            | n/a       | n/a                   |
| `ParametricAttention`  | `ParametricAttention.v1`   | learned attention | ✗            | ✗         | varies                |
| `ParametricAttention_v2` | `ParametricAttention.v2` | learned attention | ✗            | ✗         | varies                |
| `sigmoid_activation`   | `sigmoid_activation.v1`    | Sigmoid (no W)    | ✗            | ✗         | n/a                   |
| `softmax_activation`   | `softmax_activation.v1`    | Softmax (no W)    | ✗            | ✗         | n/a                   |

Sources: [thinc/layers/__init__.py](), [thinc/tests/layers/test_layers_api.py:60-105](), [website/docs/api-layers.md]()

---

## Using Layers from Config

All layers registered under `registry.layers` (e.g. `Relu.v1`, `Softmax.v2`) can be instantiated from config files using the `@layers` key. See page [5.1]() for the registry system and page [5.2]() for config file syntax.

```toml
[model]
@layers = "Mish.v1"
nO = 128
nI = 64
normalize = true
dropout = 0.1
```

When `nO` and `nI` are omitted, they are inferred from example data passed to `model.initialize(X, Y)`. The `init` function in each layer module calls `model.set_dim("nI", get_width(X))` and `model.set_dim("nO", get_width(Y))` when dimensions are not already set.

Sources: [thinc/layers/relu.py:59-71](), [thinc/layers/linear.py:49-61](), [thinc/layers/maxout.py:69-83]()

---

# Page: Embedding Layers

# Embedding Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/api.py](thinc/api.py)
- [thinc/layers/__init__.py](thinc/layers/__init__.py)
- [thinc/layers/embed.py](thinc/layers/embed.py)
- [thinc/layers/hashembed.py](thinc/layers/hashembed.py)
- [thinc/layers/linear.py](thinc/layers/linear.py)
- [thinc/layers/lstm.py](thinc/layers/lstm.py)
- [thinc/layers/maxout.py](thinc/layers/maxout.py)
- [thinc/layers/mish.py](thinc/layers/mish.py)
- [thinc/layers/relu.py](thinc/layers/relu.py)
- [thinc/layers/remap_ids.py](thinc/layers/remap_ids.py)
- [thinc/layers/softmax.py](thinc/layers/softmax.py)
- [thinc/tests/layers/test_layers_api.py](thinc/tests/layers/test_layers_api.py)
- [website/docs/api-layers.md](website/docs/api-layers.md)

</details>



This page documents the two embedding layer implementations in thinc: `Embed` and `HashEmbed`. Both convert integer IDs to dense float vectors and are the standard mechanism for mapping discrete tokens (words, characters, feature codes) into a continuous representation that can feed into downstream layers.

For context on how these layers fit into the broader layer taxonomy, see [6 - Layers](). For information on the weight-carrying dense layers they are typically chained with, see [6.1 - Weight Layers](). For data transformation adapters that commonly precede embedding layers, see [6.5 - Reduction and Data Transformation Layers]().

---

## Overview

Both layers share the same interface contract:

- **Input:** integer IDs — either `Ints1d` (a flat array) or `Ints2d` (a 2D feature matrix, with a column selected via the `column` parameter)
- **Output:** `Floats2d` of shape `(n, nO)`
- **Trainable parameter:** `E`, the embedding table of shape `(nV, nO)`

The two layers differ in how they map an input ID to a row in `E`:

| Layer | Registry name | Lookup strategy | Hash functions |
|---|---|---|---|
| `Embed` | `Embed.v1` | Direct index: `E[id]` | None |
| `HashEmbed` | `HashEmbed.v1` | Hash → multiple buckets → sum | 4 (with distinct seeds) |

Both are importable from `thinc.api` and registered under `registry.layers`.

Sources: [thinc/layers/embed.py:1-85](), [thinc/layers/hashembed.py:1-102](), [thinc/api.py:29-35]()

---

## Embed

**File:** [thinc/layers/embed.py]()  
**Registry name:** `Embed.v1`

`Embed` implements a fixed-size lookup table. Given an integer index, it retrieves the corresponding row from the embedding matrix `E`. This is the simplest and most direct embedding strategy.

### Parameters and Attributes

| Argument | Type | Description |
|---|---|---|
| `nO` | `Optional[int]` | Size of each output vector (embedding dimension) |
| `nV` | `Optional[int]` | Number of rows in the embedding table (vocabulary size) |
| `column` | `Optional[int]` | If set, selects this column from a 2D input array before lookup |
| `initializer` | `Optional[Callable]` | Weight initializer; defaults to `uniform_init` |
| `dropout` | `Optional[float]` | Dropout rate applied to the output dimension during training |

The model stores one parameter:

- `E`: shape `(nV, nO)` — the embedding table

And two dims:

- `nO`: output vector width
- `nV`: vocabulary size

### Forward Pass

[thinc/layers/embed.py:48-72]()

1. Retrieve `E` from model parameters.
2. Look up rows: `output = vectors[ids]` — a direct index into the table.
3. If `is_train` and `dropout_rate` is set, apply a dropout mask over the `nO` dimension.

The backprop closure:
1. Applies the same dropout mask (if any) to the upstream gradient.
2. Initializes a zero gradient table `d_vectors` of shape `(nV, nO)`.
3. Calls `model.ops.scatter_add(d_vectors, ids, d_output)` to accumulate per-row gradients.
4. Calls `model.inc_grad("E", d_vectors)` to register the gradient.
5. Returns a zero `Ints1d` of length `nN` (no gradient flows back to integer inputs).

### Initialization

[thinc/layers/embed.py:75-84]()

The `init` function:
- If `Y` is provided, infers `nO` from `get_width(Y)`.
- Allocates `E` of shape `(nV, nO)` using the initializer (default: `uniform_init`).

### Column Selection

When `column` is not `None`, the `Embed` constructor wraps the base model in a `chain` with `ints_getitem((slice(0, None), column))`. This means the externally returned model is actually `chain(ints_getitem(...), embed_model)`. The `column` attribute is still stored on the outer model for inspection.

[thinc/layers/embed.py:38-45]()

---

## HashEmbed

**File:** [thinc/layers/hashembed.py]()  
**Registry name:** `HashEmbed.v1`

`HashEmbed` uses the "hashing trick" to map arbitrary integer keys to a compact embedding table. Instead of requiring one row per unique ID (which demands knowing the vocabulary size in advance), it hashes each key four times with distinct seeds, retrieves four rows from the table, and sums them into the output vector.

### Parameters and Attributes

| Argument | Type | Description |
|---|---|---|
| `nO` | `int` | Size of each output vector |
| `nV` | `int` | Number of rows in the embedding table (hash buckets) |
| `seed` | `Optional[int]` | Seed for hashing; defaults to `model.id` if not provided |
| `column` | `Optional[int]` | If set, selects this column from a 2D input array before lookup |
| `initializer` | `Optional[Callable]` | Weight initializer; defaults to `uniform_init` |
| `dropout` | `Optional[float]` | Dropout rate applied to the output dimension during training |

The model stores one parameter:

- `E`: shape `(nV, nO)` — the hash bucket table

And three dims:

- `nO`: output vector width
- `nV`: number of hash buckets
- `nI`: unused (set to `None`)

### Forward Pass

[thinc/layers/hashembed.py:59-91]()

1. Retrieve `E` from model parameters.
2. Cast input IDs to `uint64`.
3. Compute `keys = model.ops.hash(ids, seed) % nV`. This produces a 2D array of shape `(nN, 4)` — four bucket indices per input ID.
4. Compute `output = model.ops.gather_add(vectors, keys)` — for each input, sum the four rows indicated by `keys`.
5. If `is_train` and `dropout_rate` is set, apply a dropout mask over the `nO` dimension.

The backprop closure:
1. Applies the dropout mask (if any) to the upstream gradient.
2. Initializes a zero gradient table `dE` of shape `(nV, nO)`.
3. Transposes `keys` to shape `(4, nN)` and calls `model.ops.scatter_add(dE, keysT[i], d_vectors)` once per hash function.
4. Calls `model.inc_grad("E", dE)` to accumulate the gradient.
5. Returns a zero `Ints1d` (no gradient to integer inputs).

### Initialization

[thinc/layers/hashembed.py:94-101]()

The `init` function allocates `E` of shape `(nV, nO)` using the initializer. Unlike `Embed`, there is no inference of dimensions from data — `nO` and `nV` are required at construction time.

### Seed Behavior

If `seed` is not provided at construction time, the model falls back to `model.id` (the global unique integer assigned at construction). This ensures that two independently constructed `HashEmbed` models use different hash functions by default, which is critical when combining multiple `HashEmbed` layers via concatenation.

[thinc/layers/hashembed.py:47-48]()

---

## Data Flow Diagrams

### Embed: Forward Pass

```mermaid
flowchart TD
    input["Input\n(Ints1d or Ints2d)"]
    col["ints_getitem\n(column slice)\nonly if column set"]
    ids["Ints1d ids"]
    E["Parameter E\nshape (nV, nO)"]
    lookup["vectors[ids]\ndirect index"]
    drop["dropout mask\nnO-dim\ntraining only"]
    output["Floats2d\nshape (n, nO)"]

    input --> col
    col --> ids
    ids --> lookup
    E --> lookup
    lookup --> drop
    drop --> output
```

Sources: [thinc/layers/embed.py:48-72]()

---

### HashEmbed: Forward Pass

```mermaid
flowchart TD
    input["Input\n(Ints1d or Ints2d)"]
    col["ints_getitem\n(column slice)\nonly if column set"]
    ids["Ints1d ids\n(cast to uint64)"]
    hash["model.ops.hash(ids, seed)\nshape (n, 4)"]
    mod["% nV\nkeys shape (n, 4)"]
    E["Parameter E\nshape (nV, nO)"]
    gather["model.ops.gather_add(E, keys)\nsum 4 rows per input"]
    drop["dropout mask\nnO-dim\ntraining only"]
    output["Floats2d\nshape (n, nO)"]

    input --> col
    col --> ids
    ids --> hash
    hash --> mod
    mod --> gather
    E --> gather
    gather --> drop
    drop --> output
```

Sources: [thinc/layers/hashembed.py:59-91]()

---

### Backprop Comparison: Embed vs HashEmbed

```mermaid
flowchart LR
    subgraph "Embed backprop"
        dout1["d_output\nFloats2d (n, nO)"]
        sa1["scatter_add(dE, ids, d_output)\n1 scatter per sample"]
        grad1["inc_grad(E, dE)"]
        dout1 --> sa1 --> grad1
    end

    subgraph "HashEmbed backprop"
        dout2["d_output\nFloats2d (n, nO)"]
        keys2["keysT\nshape (4, n)"]
        sa2["scatter_add(dE, keysT[i], d_output)\nrepeated 4 times"]
        grad2["inc_grad(E, dE)"]
        dout2 --> sa2
        keys2 --> sa2
        sa2 --> grad2
    end
```

Sources: [thinc/layers/embed.py:62-71](), [thinc/layers/hashembed.py:80-89]()

---

## Model Structure and Registry

**Diagram: Code entities for embedding layers**

```mermaid
graph TD
    api["thinc.api\nEmbed, HashEmbed"]
    layersinit["thinc/layers/__init__.py\nre-exports Embed, HashEmbed"]
    embedpy["thinc/layers/embed.py\nEmbed() → Model[InT, Floats2d]\nforward()\ninit()"]
    hashembedpy["thinc/layers/hashembed.py\nHashEmbed() → Model[InT, Floats2d]\nforward()\ninit()"]
    ints_getitem["thinc/layers/array_getitem.py\nints_getitem()\ncolumn selector"]
    chainpy["thinc/layers/chain.py\nchain()"]
    modelclass["thinc/model.py\nModel\nparams: E\ndims: nO, nV"]
    ops["thinc/backends/ops.py\nOps\nhash()\ngather_add()\nscatter_add()\nget_dropout_mask()"]
    registry["registry.layers\nEmbed.v1\nHashEmbed.v1"]

    api --> layersinit
    layersinit --> embedpy
    layersinit --> hashembedpy
    embedpy --> modelclass
    hashembedpy --> modelclass
    embedpy --> ints_getitem
    hashembedpy --> ints_getitem
    embedpy --> chainpy
    hashembedpy --> chainpy
    modelclass --> ops
    embedpy --> registry
    hashembedpy --> registry
```

Sources: [thinc/layers/embed.py:1-85](), [thinc/layers/hashembed.py:1-102](), [thinc/layers/__init__.py:15-20](), [thinc/api.py:29-35]()

---

## Choosing Between Embed and HashEmbed

| Consideration | `Embed` | `HashEmbed` |
|---|---|---|
| Vocabulary size known in advance | Yes — `nV` must equal the number of unique IDs | No — any key maps into the fixed `nV` buckets |
| Memory | Proportional to exact vocabulary size | Proportional to `nV`, which can be small |
| Collision handling | No collisions (each ID has its own row) | Collisions possible, but 4 hash functions make distinct keys very unlikely to produce identical outputs |
| Out-of-vocabulary tokens | Undefined behavior (index error) | Handled naturally — OOV tokens map to existing buckets |
| Gradient accumulation | One `scatter_add` per forward pass | Four `scatter_add` calls per forward pass |
| Use case | Small, closed vocabularies with known IDs | Large or open vocabularies, feature hashing |

A typical pipeline using `HashEmbed` with a downstream dense layer:

```python
# Example usage from test suite (do not reproduce; illustrative only)
# thinc/tests/layers/test_layers_api.py line 127
("HashEmbed.v1", {"nO": 1, "nV": int(array2dint.max()), "column": 0, "dropout": 0.2}, array2dint, array2d)
```

Sources: [thinc/tests/layers/test_layers_api.py:125-128](), [thinc/layers/embed.py:23-45](), [thinc/layers/hashembed.py:16-56]()

---

## Dropout Behavior

Both layers apply dropout identically:
- A mask is generated by `model.ops.get_dropout_mask((nO,), dropout)` — a 1D mask over the output dimension (not per-row).
- The mask is applied during training only (`is_train=True`).
- The same mask is reused in the backprop closure to zero the corresponding gradient positions.
- During inference (`model.predict()`), the mask is not generated, so full output is returned.

[thinc/layers/embed.py:56-60](), [thinc/layers/hashembed.py:73-78]()

---

## Configuration System Integration

Both layers are registered with `registry.layers` and can be instantiated from config files. See [5 - Configuration System]() for the general config mechanism.

Example config snippet:

```toml
[model]
@layers = "HashEmbed.v1"
nO = 64
nV = 1000
seed = 42
column = 0
dropout = 0.1
```

```toml
[model]
@layers = "Embed.v1"
nO = 64
nV = 5000
column = 0
```

Sources: [thinc/layers/embed.py:15](), [thinc/layers/hashembed.py:15](), [thinc/tests/layers/test_layers_api.py:143-162]()

---

# Page: Recurrent Layers

# Recurrent Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/_cupy_allocators.py](thinc/backends/_cupy_allocators.py)
- [thinc/layers/embed.py](thinc/layers/embed.py)
- [thinc/layers/hashembed.py](thinc/layers/hashembed.py)
- [thinc/layers/linear.py](thinc/layers/linear.py)
- [thinc/layers/lstm.py](thinc/layers/lstm.py)
- [thinc/layers/maxout.py](thinc/layers/maxout.py)
- [thinc/layers/mish.py](thinc/layers/mish.py)
- [thinc/layers/pytorchwrapper.py](thinc/layers/pytorchwrapper.py)
- [thinc/layers/relu.py](thinc/layers/relu.py)
- [thinc/layers/softmax.py](thinc/layers/softmax.py)
- [thinc/shims/pytorch.py](thinc/shims/pytorch.py)
- [thinc/shims/pytorch_grad_scaler.py](thinc/shims/pytorch_grad_scaler.py)
- [thinc/tests/layers/test_pytorch_wrapper.py](thinc/tests/layers/test_pytorch_wrapper.py)
- [thinc/tests/shims/__init__.py](thinc/tests/shims/__init__.py)
- [thinc/tests/shims/test_pytorch_grad_scaler.py](thinc/tests/shims/test_pytorch_grad_scaler.py)

</details>



This page covers the two LSTM layer implementations available in thinc: the native `LSTM.v1` (implemented entirely in Thinc's backend layer) and `PyTorchLSTM.v1` (which delegates to `torch.nn.LSTM` via the shim system). Both accept and return `Padded` sequences.

For background on the `Padded` and `Ragged` data structures, see [Types and Data Structures](#3.2). For how PyTorch models are wrapped in general, see [PyTorch Integration](#8.1). For the `with_padded` adapter that converts between sequence formats at the boundary, see [Reduction and Data Transformation Layers](#6.5).

---

## Overview

Both implementations live in [thinc/layers/lstm.py]() and are registered under `registry.layers` so they can be referenced in config files. Their shared signature produces a `Model[Padded, Padded]`.

| Registry name | Function | Backend |
|---|---|---|
| `LSTM.v1` | `LSTM` | Thinc native (`Ops`) |
| `PyTorchLSTM.v1` | `PyTorchLSTM` | `torch.nn.LSTM` via `PyTorchRNNWrapper` |

**Constructor parameters (both variants):**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `nO` | `int` | `None` | Total output width (across all directions) |
| `nI` | `int` | `None` | Input feature width |
| `bi` | `bool` | `False` | Bidirectional; sets `dirs = 2` |
| `depth` | `int` | `1` | Number of stacked LSTM layers |
| `dropout` | `float` | `0.0` | Dropout rate (applied differently per variant) |
| `init_W` | `Callable` | `glorot_uniform_init` | Weight matrix initializer (`LSTM.v1` only) |
| `init_b` | `Callable` | `zero_init` | Bias vector initializer (`LSTM.v1` only) |

> For `LSTM.v1`, `depth=0` raises a `ValueError`. For `PyTorchLSTM.v1`, `depth=0` returns a `noop()` model.

---

## LSTM.v1 — Native Thinc Implementation

**Source:** [thinc/layers/lstm.py:13-40]()

### Model Dimensions and Parameters

`LSTM.v1` constructs a `Model` with the following declared dims and params:

```
dims:   {"nO": nO, "nI": nI, "depth": depth, "dirs": 1 + int(bi)}
params: {"LSTM": None, "HC0": None}
attrs:  {"registry_name": "LSTM.v1", "dropout_rate": dropout}
```

- **`LSTM`**: a flat `Floats1d` vector that concatenates all weight matrices and biases for all layers and directions.
- **`HC0`**: initial hidden and cell states, shaped `(2, depth, dirs, nH)`, where `nH = nO // dirs`.

### Weight Layout

[thinc/layers/lstm.py:65-115]()

The `init` function allocates weights in the exact order expected by the backend's LSTM kernel. For each `(layer, direction)` pair, the following are concatenated in sequence:

1. Four input-to-gate weight matrices: shape `(nH, layer_nI)` — one per gate (input, forget, cell, output)
2. Four input-to-gate bias vectors: shape `(nH,)`
3. Four hidden-to-gate weight matrices: shape `(nH, nH)`
4. Four hidden-to-gate bias vectors: shape `(nH,)`

For layer 0, `layer_nI = nI`. For subsequent layers, `layer_nI = nH * dirs` (the output of the previous layer).

All arrays are ravelled and concatenated into a single 1D parameter `LSTM`. The initial `HC0` is always zero-initialised regardless of `init_b`.

### Forward Pass and Weight Dropout

[thinc/layers/lstm.py:118-156]()

The `forward` function performs the following steps:

1. Convert `Padded` input to packed `Ragged` via `_padded_to_packed`.
2. Retrieve the flat `LSTM` parameter and `HC0` initial states.
3. During training, apply a dropout **mask to the weight vector** (not to activations). This is the variational/AWD-LSTM strategy: because recurrent activations are highly autocorrelated, masking activations is less effective. The mask is generated via `model.ops.get_dropout_mask`.
4. Call `model.ops.lstm_forward_training` (training) or `model.ops.lstm_forward_inference` (inference) with the packed data and sequence lengths.
5. Convert the packed `Ragged` output back to `Padded` via `_packed_to_padded`.

During backprop, the same dropout mask is reapplied to `dLSTM` before the gradient is accumulated with `model.inc_grad("LSTM", dLSTM)`. Input gradients are returned as a `Padded`.

### Padded ↔ Ragged Conversion

[thinc/layers/lstm.py:159-182]()

The LSTM backend kernels operate on packed (ragged) representations, not padded tensors. Two private helpers handle the conversion:

- **`_padded_to_packed(ops, Xp)`**: strips padding by copying `size_at_t[t]` rows from timestep `t` of the padded tensor into a flat 2D array. Returns a `Ragged` with `lengths = Xp.size_at_t`.
- **`_packed_to_padded(ops, Xr, Xp)`**: copies rows from the flat `Ragged` data back into the padded layout, using the original `Xp` shape metadata for allocation.

**Data flow diagram — LSTM.v1 forward pass:**

```mermaid
flowchart LR
    InputPadded["Input: Padded\ndata(T,B,nI)\nsize_at_t\nlengths\nindices"]
    PaddedToPacked["_padded_to_packed\nthinc/layers/lstm.py:159"]
    PackedRagged["Packed Ragged\ndata(N,nI)\nlengths=size_at_t"]
    LSTMKernel["ops.lstm_forward_training\nor ops.lstm_forward_inference"]
    OutputPacked["Output Ragged\ndata(N,nO)\nlengths"]
    PackedToPadded["_packed_to_padded\nthinc/layers/lstm.py:174"]
    OutputPadded["Output: Padded\ndata(T,B,nO)"]

    InputPadded --> PaddedToPacked --> PackedRagged --> LSTMKernel --> OutputPacked --> PackedToPadded --> OutputPadded
```

Sources: [thinc/layers/lstm.py:118-156](), [thinc/layers/lstm.py:159-182]()

---

## PyTorchLSTM.v1 — PyTorch-Backed Implementation

**Source:** [thinc/layers/lstm.py:43-62]()

`PyTorchLSTM.v1` delegates all computation to `torch.nn.LSTM`. It does **not** manage its own weight tensors through Thinc's param system; those are owned by the underlying PyTorch module and updated via `PyTorchShim.finish_update`.

### Bidirectional Hidden Size

PyTorch's `torch.nn.LSTM` takes `hidden_size` per direction. To keep the API consistent with `LSTM.v1` (where `nO` is the total output width), `PyTorchLSTM.v1` computes:

```
nH = nO // 2  if bi else nO
```

So when `bi=True`, each direction produces `nO // 2` outputs, concatenated to `nO` total.

### Internal Structure

`PyTorchLSTM.v1` composes two layers:

1. **`PyTorchRNNWrapper`** ([thinc/layers/pytorchwrapper.py:18-36]()): wraps the `torch.nn.LSTM` module using specialised I/O converters for RNN data.
2. **`with_padded`**: an adapter layer that presents the `PyTorchRNNWrapper` (which already handles `Padded` natively) through the standard `Padded` interface.

### RNN Input/Output Conversion

[thinc/layers/pytorchwrapper.py:292-319]()

`PyTorchRNNWrapper` uses two conversion functions instead of the generic `convert_pytorch_default_inputs` / `convert_pytorch_default_outputs`:

**`convert_rnn_inputs(model, Xp, is_train)`**
- Receives a `Padded` object.
- Converts `Xp.data` to a PyTorch tensor via `xp2torch`, preserving `size_at_t`, `lengths`, and `indices` in a closure.
- Returns an `ArgsKwargs` with `args=(data_tensor, None)` — the `None` is the initial hidden state, letting PyTorch default to zeros.
- The backward closure wraps the gradient tensor back into a `Padded`.

**`convert_rnn_outputs(model, inputs_outputs, is_train)`**
- `torch.nn.LSTM` returns `(output, (h_n, c_n))`; the `_` discards the final hidden/cell states.
- Converts `output` (the per-timestep output tensor) back to a NumPy/CuPy array via `torch2xp`.
- Wraps it into a `Padded` reusing `Xp.size_at_t`, `Xp.lengths`, `Xp.indices`.

**Architectural diagram — PyTorchLSTM.v1 composition:**

```mermaid
flowchart TD
    PyTorchLSTM["PyTorchLSTM\nregistry: PyTorchLSTM.v1\nthinc/layers/lstm.py:43"]
    with_padded["with_padded\nthinc/layers/with_padded.py"]
    PyTorchRNNWrapper["PyTorchRNNWrapper\nregistry: PyTorchRNNWrapper.v1\nthinc/layers/pytorchwrapper.py:18"]
    PyTorchWrapper["PyTorchWrapper\nthinc/layers/pytorchwrapper.py:39"]
    PyTorchShim["PyTorchShim\nthinc/shims/pytorch.py"]
    torchLSTM["torch.nn.LSTM\n(Python object)"]
    convert_rnn_inputs["convert_rnn_inputs\nthinc/layers/pytorchwrapper.py:292"]
    convert_rnn_outputs["convert_rnn_outputs\nthinc/layers/pytorchwrapper.py:309"]

    PyTorchLSTM --> with_padded
    with_padded --> PyTorchRNNWrapper
    PyTorchRNNWrapper --> PyTorchWrapper
    PyTorchWrapper --> PyTorchShim
    PyTorchShim --> torchLSTM
    PyTorchRNNWrapper --> convert_rnn_inputs
    PyTorchRNNWrapper --> convert_rnn_outputs
```

Sources: [thinc/layers/lstm.py:43-62](), [thinc/layers/pytorchwrapper.py:18-36](), [thinc/layers/pytorchwrapper.py:292-319]()

---

## Comparing the Two Implementations

| Property | `LSTM.v1` | `PyTorchLSTM.v1` |
|---|---|---|
| Registry name | `LSTM.v1` | `PyTorchLSTM.v1` |
| Weight storage | `model.params["LSTM"]` (flat `Floats1d`) | PyTorch module state dict |
| Weight update | `model.inc_grad` + Thinc optimizer | `PyTorchShim.finish_update` + Thinc optimizer |
| Dropout | Applied to **weights** (variational/AWD-LSTM) | Applied to **inter-layer activations** (PyTorch default) |
| `depth=0` | Raises `ValueError` | Returns `noop()` |
| `nI` required at construction | No (inferred at `initialize`) | Yes (positional argument) |
| Requires PyTorch | No | Yes (`import torch.nn` at call time) |
| Serialization | Thinc native (`to_bytes`/`from_bytes`) | Via `PyTorchShim.to_bytes`/`from_bytes` (msgpack + `torch.save`) |

---

## Data Format: Padded Sequences

Both LSTM variants require `Padded` input (see [Types and Data Structures](#3.2)). The `Padded` dataclass carries:

- `data`: a 3D array of shape `(T, B, nI)` where `T` = max sequence length, `B` = batch size
- `size_at_t`: 1D int array of length `T`; how many sequences are active at each timestep
- `lengths`: 1D int array of per-sequence lengths
- `indices`: original indices before length-based sorting

Sequences must be sorted longest-first before being placed in a `Padded` container (this is required by both the native backend kernels and `torch.nn.LSTM` with `PackedSequence`). The `with_padded` combinator handles converting other formats to `Padded` when needed.

---

## Initialization

**`LSTM.v1` init** [thinc/layers/lstm.py:65-115]()

The `init` function is called on the first `model.initialize(X, Y)` call. It:

1. Infers `nI` from `get_width(X)` and `nO` from `get_width(Y)` if not provided at construction.
2. Allocates individual weight and bias arrays using `init_W` and `init_b` respectively.
3. Concatenates all arrays with `.ravel()` into the single `LSTM` param.
4. Allocates `HC0` as zeros with shape `(2, depth, dirs, nH)`.
5. Validates the total parameter count against the expected formula.

**`PyTorchLSTM.v1` init**

Handled by PyTorch's own parameter initialization inside `torch.nn.LSTM`. Thinc's `initialize` call does not need to explicitly shape or populate weights.

---

## Config File Usage

Both layers are registered and can be instantiated from config files:

```ini
[model]
@layers = "LSTM.v1"
nO = 128
nI = 64
bi = true
depth = 2
dropout = 0.2
```

```ini
[model]
@layers = "PyTorchLSTM.v1"
nO = 128
nI = 64
bi = true
depth = 2
dropout = 0.1
```

For details on config file syntax and the registry system, see [The Registry](#5.1) and [Config Files](#5.2).

---

# Page: Combinators

# Combinators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/api.py](thinc/api.py)
- [thinc/layers/__init__.py](thinc/layers/__init__.py)
- [thinc/layers/add.py](thinc/layers/add.py)
- [thinc/layers/chain.py](thinc/layers/chain.py)
- [thinc/layers/concatenate.py](thinc/layers/concatenate.py)
- [thinc/layers/dropout.py](thinc/layers/dropout.py)
- [thinc/layers/remap_ids.py](thinc/layers/remap_ids.py)
- [thinc/layers/tuplify.py](thinc/layers/tuplify.py)
- [thinc/tests/layers/test_combinators.py](thinc/tests/layers/test_combinators.py)
- [thinc/tests/layers/test_layers_api.py](thinc/tests/layers/test_layers_api.py)
- [thinc/tests/layers/test_with_transforms.py](thinc/tests/layers/test_with_transforms.py)
- [thinc/tests/util.py](thinc/tests/util.py)
- [website/docs/api-layers.md](website/docs/api-layers.md)

</details>



Combinators are functions in `thinc.layers` that compose two or more existing `Model` instances into a new `Model`, defining how inputs and gradients flow between the sub-layers. This page documents each combinator's semantics, signature, forward pass behavior, and backpropagation strategy.

This page covers structural composition. For information on the individual weight-bearing layers that combinators compose, see [Weight Layers (6.1)](), [Embedding Layers (6.2)](), and [Recurrent Layers (6.3)](). For data-type adapters (e.g. `with_array`, `with_ragged`), see [Reduction and Data Transformation Layers (6.5)](). For the `Model` class lifecycle on which combinators are built, see [The Model Class (3.1)]().

---

## The Combinator Pattern

Each combinator is a plain Python function that accepts one or more `Model` instances and returns a new `Model`. The returned model stores the children in its `layers` list and delegates to them during `forward` and backpropagation.

All combinators are importable from `thinc.api` and are registered under `registry.layers` so they can also be referenced from config files (see [Config Files (5.2)]()).

**Combinator-to-registry mapping:**

| Python function | Registry name | Operator shortcut |
|---|---|---|
| `chain` | `chain.v1` | `>>` |
| `concatenate` | `concatenate.v1` | `\|` |
| `add` | `add.v1` | — |
| `clone` | — | — |
| `residual` | `residual.v1` | — |
| `bidirectional` | — | — |
| `map_list` | — | — |
| `tuplify` | `tuplify.v1` | `&` |
| `expand_window` | `expand_window.v1` | — |
| `noop` | — | — |

Sources: [thinc/layers/__init__.py:1-50](), [thinc/api.py:60-91]()

---

## Operator Syntax via `define_operators`

`Model.define_operators` is a class-level context manager that temporarily binds Python binary operators to combinator functions. Inside the context, the operator is patched onto the `Model` class. Outside, it is removed.

```python
with Model.define_operators({">>": chain, "|": concatenate, "&": tuplify}):
    model = embed >> linear1 >> linear2
    features = embed_a | embed_b
    paired = layer_a & layer_b
```

> **Note on operator chaining:** The `>>` and `&` operators follow standard Python left-associativity, so `a >> b >> c` resolves as `(a >> b) >> c`. This produces a nested two-layer model, not a flat three-layer model. Calling `chain(a, b, c)` directly produces a flat three-layer model. The `|` operator for `concatenate` and the `+` path for `add` both detect when the first argument is already the same combinator and flatten the structure.

Sources: [thinc/tests/layers/test_combinators.py:119-135](), [thinc/tests/layers/test_combinators.py:182-196]()

---

## Data Flow Diagrams

**Combinator taxonomy and code entities:**

```mermaid
graph TD
    subgraph "Sequential"
        chain["chain()\nthinc/layers/chain.py\nregistered: chain.v1\noperator: >>"]
    end
    subgraph "Fan-out / Merge"
        concatenate["concatenate()\nthinc/layers/concatenate.py\nregistered: concatenate.v1\noperator: |"]
        add["add()\nthinc/layers/add.py\nregistered: add.v1"]
        tuplify["tuplify()\nthinc/layers/tuplify.py\nregistered: tuplify.v1\noperator: &"]
    end
    subgraph "Replication"
        clone["clone()\nthinc/layers/clone.py"]
        residual["residual()\nthinc/layers/residual.py\nregistered: residual.v1"]
        bidirectional["bidirectional()\nthinc/layers/bidirectional.py"]
    end
    subgraph "Sequence / Context"
        map_list["map_list()\nthinc/layers/map_list.py"]
        expand_window["expand_window()\nthinc/layers/expand_window.py\nregistered: expand_window.v1"]
    end
    subgraph "Passthrough"
        noop["noop()\nthinc/layers/noop.py"]
    end
```

Sources: [thinc/layers/__init__.py:1-170](), [thinc/api.py:60-91]()

**Forward and backward data flow for core combinators:**

```mermaid
graph LR
    subgraph "chain(f, g)"
        X1["X"] --> f1["f"]
        f1 --> mid["mid"]
        mid --> g1["g"]
        g1 --> Y1["Y"]
        Y1 -->|"dY"| bwd_g["backprop g"]
        bwd_g -->|"dMid"| bwd_f["backprop f"]
        bwd_f -->|"dX"| dX1["dX"]
    end
    subgraph "concatenate(f, g)"
        X2["X"] --> f2["f"]
        X2 --> g2["g"]
        f2 --> Yf["Yf"]
        g2 --> Yg["Yg"]
        Yf --> hstack["hstack"]
        Yg --> hstack
        hstack --> Y2["Y"]
        Y2 -->|"dY[:, :wf]"| bwd2f["backprop f"]
        Y2 -->|"dY[:, wf:]"| bwd2g["backprop g"]
        bwd2f -->|"dXf"| sum2["dX = dXf + dXg"]
        bwd2g -->|"dXg"| sum2
    end
    subgraph "add(f, g)"
        X3["X"] --> f3["f"]
        X3 --> g3["g"]
        f3 -->|"Yf"| plus["Yf + Yg"]
        g3 -->|"Yg"| plus
        plus --> Y3["Y"]
        Y3 -->|"dY"| bwd3f["backprop f"]
        Y3 -->|"dY"| bwd3g["backprop g"]
        bwd3f -->|"dXf"| sum3["dX = dXf + dXg"]
        bwd3g -->|"dXg"| sum3
    end
```

Sources: [thinc/layers/chain.py:48-64](), [thinc/layers/concatenate.py:56-93](), [thinc/layers/add.py:32-48]()

---

## `chain`

**File:** [thinc/layers/chain.py]()  
**Registry:** `chain.v1`  
**Operator:** `>>`

`chain(layer1, layer2, *layers)` composes two or more models sequentially into a feed-forward pipeline. The output of each layer becomes the input to the next.

**Signature:**

```
chain(layer1: Model[InT, MidT], layer2: Model[MidT, OutT], *layers) -> Model[InT, OutT]
```

**Forward pass:** Each layer is called in order; intermediate outputs are passed as inputs to the next layer. All backprop callbacks are collected and called in reverse order during backpropagation. [thinc/layers/chain.py:48-64]()

**Initialization:** The `init` function calls each layer's `initialize` with data threaded forward through the chain. If a layer's `nO` is unknown, the final `Y` is passed to it. `nI` is set from the first layer and `nO` from the last. [thinc/layers/chain.py:67-103]()

**Model name:** The resulting model is named by joining all sub-layer names with `>>`, e.g. `"linear>>dropout>>linear"`. [thinc/layers/chain.py:38-44]()

**Minimum arguments:** Requires at least 2 layers; `chain()` and `chain(single_layer)` raise `TypeError`.

| Parameter | Type | Description |
|---|---|---|
| `layer1` | `Model[InT, MidT]` | First layer in the sequence |
| `layer2` | `Model[MidT, OutT]` | Second layer |
| `*layers` | `Model[Any, Any]` | Additional layers appended to the sequence |
| **Returns** | `Model[InT, OutT]` | Combined sequential model |

Sources: [thinc/layers/chain.py:1-103](), [thinc/tests/layers/test_combinators.py:103-169]()

---

## `concatenate`

**File:** [thinc/layers/concatenate.py]()  
**Registry:** `concatenate.v1`  
**Operator:** `|`

`concatenate(*layers)` runs all sub-layers on the same input and horizontally stacks (`hstack`) their outputs.

**Signature:**

```
concatenate(*layers: Model[InT, OutT]) -> Model[InT, OutT]
```

**Output width:** `nO` is the sum of `nO` from all sub-layers. [thinc/layers/concatenate.py:154-155]()

**Input types supported:** The forward function dispatches on output type:

- **Plain arrays (`Array2d`):** outputs are stacked with `xp.hstack`. [thinc/layers/concatenate.py:69-93]()
- **`Ragged`:** data arrays are stacked; lengths are taken from the first sub-layer. [thinc/layers/concatenate.py:96-116]()
- **`List[Array2d]`:** arrays are concatenated along axis 0, stacked, then unflattened. [thinc/layers/concatenate.py:119-140]()

**Backpropagation:** The upstream gradient is sliced along the feature dimension by sub-layer widths. Each slice is sent to the corresponding sub-layer's callback. The resulting `dX` values are summed. [thinc/layers/concatenate.py:75-91]()

**Flattening behavior:** If the first layer passed to `concatenate` is already a `concatenate` model (i.e. its `_func` is the `forward` function of this module), additional layers are appended to its `layers` list rather than creating a new wrapper. This means chaining `|` in a `define_operators` block produces a flat structure. [thinc/layers/concatenate.py:38-39]()

**Edge cases:** `concatenate()` with no arguments returns `noop()`. `concatenate(single_layer)` returns that layer unchanged.

| Parameter | Type | Description |
|---|---|---|
| `*layers` | `Model[InT, OutT]` | Sub-layers to fan out across |
| **Returns** | `Model[InT, OutT]` | Combined concatenation model |

Sources: [thinc/layers/concatenate.py:1-156](), [thinc/tests/layers/test_combinators.py:172-196]()

---

## `add`

**File:** [thinc/layers/add.py]()  
**Registry:** `add.v1`

`add(layer1, layer2, *layers)` runs all sub-layers on the same input and element-wise sums their outputs. All sub-layers must produce outputs with the same shape.

**Signature:**

```
add(layer1: Model[InT, OutT], layer2: Model[InT, OutT], *layers) -> Model[InT, OutT]
```

**Forward pass:** The first layer's output initializes `Y`; each subsequent layer's output is added to `Y` in place (`Y += layer_Y`). [thinc/layers/add.py:35-40]()

**Backpropagation:** `dY` is sent to every sub-layer's callback. All returned `dX` values are summed. [thinc/layers/add.py:42-46]()

**Flattening behavior:** Like `concatenate`, if the first argument is already an `add` model, subsequent layers are appended to it. [thinc/layers/add.py:20-21]()

**Edge case:** When `model.layers` is empty (possible if `_layers` is cleared externally), the model passes through `X` unchanged and returns an identity backprop. [thinc/tests/layers/test_combinators.py:259-268]()

| Parameter | Type | Description |
|---|---|---|
| `layer1` | `Model[InT, OutT]` | First sub-layer |
| `layer2` | `Model[InT, OutT]` | Second sub-layer |
| `*layers` | `Model` | Additional sub-layers |
| **Returns** | `Model[InT, OutT]` | Element-wise sum model |

Sources: [thinc/layers/add.py:1-68](), [thinc/tests/layers/test_combinators.py:241-268]()

---

## `clone`

**File:** `thinc/layers/clone.py`

`clone(layer, n)` creates `n` copies of `layer`, each with independently initialized weights, and chains them sequentially. Each copy receives a new `global_id` and its own parameter storage.

**Signature:**

```
clone(orig: Model, n: int) -> Model
```

**Key behaviors:**
- With `n=0`, returns a `noop()` model.
- Each copy is a deep copy of the original model structure, but parameters are reinitialized independently so the copies diverge during training.
- The resulting model contains exactly `n` layers.

```
clone(Linear(64), 3)
# equivalent structure to:
chain(Linear(64), Linear(64), Linear(64))
# but with distinct weight initializations per copy
```

From tests:

- `clone(Linear(nH), 5)` produces a model with 5 layers, all with distinct `model.id` values. [thinc/tests/layers/test_combinators.py:209-216]()
- After initialization, the cloned model produces different predictions from the original layer, confirming independent weights. [thinc/tests/layers/test_combinators.py:199-206]()

| Parameter | Type | Description |
|---|---|---|
| `orig` | `Model` | The model to clone |
| `n` | `int` | Number of copies to create |
| **Returns** | `Model` | Chained model of `n` copies, or `noop()` if `n=0` |

Sources: [thinc/tests/layers/test_combinators.py:199-228]()

---

## `residual`

**File:** `thinc/layers/residual.py`  
**Registry:** `residual.v1`

`residual(layer)` wraps a single layer so that its output is added to its input (a skip connection). Requires that the layer's input and output dimensions are the same (`nI == nO`).

**Semantics:** `residual(f)(x) = x + f(x)`

This is compatible with all data types supported by `add`: plain arrays, `Ragged`, and `Padded`.

From the registry test suite, `residual.v1` works with every summable layer (all layers that map `Floats2d -> Floats2d` with preserved shape). [thinc/tests/layers/test_layers_api.py:165-175]()

| Parameter | Type | Description |
|---|---|---|
| `layer` | `Model[T, T]` | The wrapped layer; must have `nI == nO` |
| **Returns** | `Model[T, T]` | Model computing `x + layer(x)` |

Sources: [thinc/tests/layers/test_layers_api.py:165-175]()

---

## `bidirectional`

**File:** `thinc/layers/bidirectional.py`

`bidirectional(layer)` wraps a recurrent layer (typically `LSTM`) so that it processes the sequence in both the forward and reverse directions, then concatenates the two outputs.

This is semantically equivalent to `concatenate(layer, reverse(layer))` for sequence models. The resulting output width is doubled (`nO = 2 * layer.nO`).

It is used internally by `LSTM` when the `bi=True` parameter is set (see [Recurrent Layers (6.3)]()).

| Parameter | Type | Description |
|---|---|---|
| `layer` | `Model[Padded, Padded]` | A recurrent layer to run bidirectionally |
| **Returns** | `Model[Padded, Padded]` | Bidirectional wrapper |

Sources: [thinc/layers/__init__.py:7](), [thinc/api.py:62]()

---

## `map_list`

**File:** `thinc/layers/map_list.py`

`map_list(layer)` applies a single layer (with shared weights) to each element in a `List[Array2d]` input, returning a `List[Array2d]` of results.

**Signature:**

```
map_list(layer: Model[InT, OutT]) -> Model[List[InT], List[OutT]]
```

**Semantics:** `map_list(f)([x1, x2, ...]) = [f(x1), f(x2), ...]`

The wrapped layer's weights are shared across all elements. Gradients from all positions are accumulated back into the single layer's parameters.

From tests: The predictions for each element match what the inner layer predicts independently on that element. [thinc/tests/layers/test_combinators.py:281-298]()

| Parameter | Type | Description |
|---|---|---|
| `layer` | `Model[InT, OutT]` | The layer to apply element-wise |
| **Returns** | `Model[List[InT], List[OutT]]` | Element-wise application model |

Sources: [thinc/tests/layers/test_combinators.py:281-298](), [thinc/layers/__init__.py:30]()

---

## `tuplify`

**File:** [thinc/layers/tuplify.py]()  
**Registry:** `tuplify.v1`  
**Operator:** `&`

`tuplify(layer1, layer2, *layers)` sends the same input to each sub-layer and packages the outputs into a `tuple`. This is useful when a downstream layer needs multiple representations of the same input.

**Signature:**

```
tuplify(layer1, layer2, *layers) -> Model[InT, Tuple]
```

**Forward pass:** Each sub-layer receives the same `X`. Outputs are collected into a `tuple`. [thinc/layers/tuplify.py:32-47]()

**Backpropagation:** `dYs` is a tuple matching the sub-layer count. Each element is passed to its corresponding callback. The returned `dX` values are summed. [thinc/layers/tuplify.py:40-46]()

**Model name:** Named `"tuple(name1, name2, ...)"`. [thinc/layers/tuplify.py:23-24]()

**Operator nesting:** Unlike `concatenate` and `add`, `tuplify` does not flatten when chained via `&`. `a & b & c` produces a nested structure where the outer model has two layers (one of which is itself a `tuplify`). [thinc/tests/layers/test_combinators.py:94-100]()

**Minimum arguments:** Requires at least 2 layers; `tuplify()` and `tuplify(single)` raise `TypeError`. [thinc/tests/layers/test_combinators.py:54-62]()

| Parameter | Type | Description |
|---|---|---|
| `layer1` | `Model[InT, Any]` | First sub-layer |
| `layer2` | `Model[InT, Any]` | Second sub-layer |
| `*layers` | `Model[InT, Any]` | Additional sub-layers |
| **Returns** | `Model[InT, Tuple]` | Fan-out to tuple model |

Sources: [thinc/layers/tuplify.py:1-70](), [thinc/tests/layers/test_combinators.py:54-100]()

---

## `expand_window`

**File:** `thinc/layers/expand_window.py`  
**Registry:** `expand_window.v1`

`expand_window(window_size=1)` adds surrounding context to each token's feature vector by concatenating neighboring rows. For a window size of `w`, each row in the output is the horizontal concatenation of the `w` rows before it, the row itself, and the `w` rows after it. The output width becomes `(2*w + 1) * nI`.

**Supported input types:** `Array2d` and `Ragged`. [thinc/tests/layers/test_layers_api.py:123-124]()

| Parameter | Type | Description |
|---|---|---|
| `window_size` | `int` | Number of positions to look left and right (default: `1`) |
| **Returns** | `Model` | Model that expands each row with context |

Sources: [thinc/tests/layers/test_layers_api.py:123-124](), [thinc/layers/__init__.py:16]()

---

## `noop`

**File:** `thinc/layers/noop.py`

`noop(*layers)` is a pass-through layer that accepts optional child layers but ignores them. It returns its input unchanged and returns an identity backprop function.

**Use cases:**
- Returned by `clone(layer, 0)` and `concatenate()` as a safe empty model.
- Used in tests to verify that transform wrappers (`with_array`, `with_padded`, etc.) do not alter values when wrapping a no-op.

From tests: `noop(Linear(), Linear())` still passes `X` through unchanged. [thinc/tests/layers/test_combinators.py:231-238]()

| Parameter | Type | Description |
|---|---|---|
| `*layers` | `Model` | Optional child layers (not called during forward) |
| **Returns** | `Model[T, T]` | Pass-through model |

Sources: [thinc/tests/layers/test_combinators.py:231-238](), [thinc/layers/__init__.py:35]()

---

## Summary: Combinator Behaviors

```mermaid
graph TD
    subgraph "Input X"
        X["X"]
    end

    subgraph "chain(f, g)"
        X --> cf["f(X)"] --> cg["g(f(X))"] --> cY["Y"]
    end

    subgraph "concatenate(f, g)"
        X --> af["f(X)"]
        X --> ag["g(X)"]
        af --> hs["hstack"] --> aY["Y  (wider)"]
        ag --> hs
    end

    subgraph "add(f, g)"
        X --> bf["f(X)"]
        X --> bg["g(X)"]
        bf --> plus["f(X) + g(X)"] --> bY["Y  (same shape)"]
        bg --> plus
    end

    subgraph "tuplify(f, g)"
        X --> tf["f(X)"]
        X --> tg["g(X)"]
        tf --> tup["(f(X), g(X))"] --> tY["Y  (tuple)"]
        tg --> tup
    end

    subgraph "residual(f)"
        X --> rf["f(X)"]
        rf --> rp["X + f(X)"] --> rY["Y  (same shape)"]
        X --> rp
    end

    subgraph "map_list(f)"
        Xs["[X1, X2, ...]"] --> mf["f applied to each"]
        mf --> mY["[f(X1), f(X2), ...]"]
    end
```

Sources: [thinc/layers/chain.py:48-64](), [thinc/layers/concatenate.py:56-93](), [thinc/layers/add.py:32-48](), [thinc/layers/tuplify.py:32-47](), [thinc/tests/layers/test_combinators.py:1-298]()

---

## Using Combinators in Config Files

All combinators registered under `registry.layers` can be composed in config files. The `@layers` key selects the registered function, and sublayers are themselves config subsections.

```toml
[model]
@layers = "chain.v1"

[model.layer1]
@layers = "Mish.v1"
nO = 64
nI = 32

[model.layer2]
@layers = "Softmax.v1"
nO = 10
nI = 64
```

The `clone.v1` entry is not available in the registry (the function is not decorated); `clone` can only be used programmatically. Similarly, `bidirectional` and `map_list` are not registered.

For more on the config and registry system, see [The Registry (5.1)]() and [Config Files (5.2)]().

Sources: [thinc/layers/chain.py:13-15](), [thinc/layers/concatenate.py:28-29](), [thinc/layers/add.py:12-13](), [thinc/layers/tuplify.py:10-11]()

---

# Page: Reduction and Data Transformation Layers

# Reduction and Data Transformation Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [examples/benchmarks/mappers.py](examples/benchmarks/mappers.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [thinc/__init__.py](thinc/__init__.py)
- [thinc/api.py](thinc/api.py)
- [thinc/backends/cblas.pxd](thinc/backends/cblas.pxd)
- [thinc/backends/cblas.pyx](thinc/backends/cblas.pyx)
- [thinc/backends/linalg.pyx](thinc/backends/linalg.pyx)
- [thinc/extra/search.pxd](thinc/extra/search.pxd)
- [thinc/extra/search.pyx](thinc/extra/search.pyx)
- [thinc/extra/tests/c_test_search.pyx](thinc/extra/tests/c_test_search.pyx)
- [thinc/layers/__init__.py](thinc/layers/__init__.py)
- [thinc/layers/premap_ids.pyx](thinc/layers/premap_ids.pyx)
- [thinc/layers/remap_ids.py](thinc/layers/remap_ids.py)
- [thinc/layers/sparselinear.pyx](thinc/layers/sparselinear.pyx)
- [thinc/layers/strings2arrays.py](thinc/layers/strings2arrays.py)
- [thinc/tests/layers/test_basic_tagger.py](thinc/tests/layers/test_basic_tagger.py)
- [thinc/tests/layers/test_layers_api.py](thinc/tests/layers/test_layers_api.py)
- [thinc/tests/layers/test_mappers.py](thinc/tests/layers/test_mappers.py)
- [thinc/tests/layers/test_mnist.py](thinc/tests/layers/test_mnist.py)
- [thinc/tests/layers/test_with_debug.py](thinc/tests/layers/test_with_debug.py)
- [website/docs/api-layers.md](website/docs/api-layers.md)

</details>



## Purpose and Scope

This page covers two groups of layers in `thinc.layers`:

1. **Reduction layers** — pool variable-length sequences stored in `Ragged` containers into per-sequence fixed-size vectors: `reduce_mean`, `reduce_max`, `reduce_sum`, `reduce_first`, `reduce_last`.
2. **Data transformation layers** — convert between representations without learnable weights. This includes type adapter wrappers (`with_array`, `with_padded`, `with_ragged`, etc.), format converters (`list2ragged`, `padded2list`, etc.), ID mapping layers (`strings2arrays`, `remap_ids`, `premap_ids`), and the sparse linear projection layer (`SparseLinear`).

For combinators that compose models structurally (`chain`, `concatenate`, `residual`, etc.), see [6.4](#6.4). For the `Ragged` and `Padded` container types, see [3.2](#3.2). For weight-bearing layers (`Linear`, `Relu`, etc.), see [6.1](#6.1).

All layers are importable from `thinc.api` and are registered under `registry.layers` for use in config files.

---

## Reduction Layers

Reduction layers aggregate a batch of variable-length sequences, packed in a `Ragged` container, into one fixed-size vector per sequence. All five share the signature `Model[Ragged, Floats2d]` and carry no parameters.

**Pooling: Ragged sequences → per-sequence Floats2d**

```mermaid
graph LR
    subgraph "Ragged input (B sequences)"
        D["data: Floats2d\ntotal_tokens x width"]
        L["lengths: Ints1d\nshape (B,)"]
    end
    D --> RL["reduce_mean\nreduce_max\nreduce_sum\nreduce_first\nreduce_last"]
    L --> RL
    RL --> O["Floats2d\nshape B x width"]
```

Sources: [thinc/layers/__init__.py:48-53](), [thinc/tests/layers/test_layers_api.py:118-120]()

### Layer Reference

| Function | Registry name | Aggregation strategy | Backprop behavior |
|---|---|---|---|
| `reduce_mean` | `reduce_mean.v1` | Arithmetic mean | Gradient divided by length, distributed to each token |
| `reduce_max` | `reduce_max.v1` | Element-wise maximum | Gradient sent only to the max-producing token |
| `reduce_sum` | `reduce_sum.v1` | Element-wise sum | Full gradient broadcast to every token |
| `reduce_first` | `reduce_first.v1` | First token | Gradient sent to first token only |
| `reduce_last` | `reduce_last.v1` | Last token | Gradient sent to last token only |

Source files: `thinc/layers/reduce_mean.py`, `thinc/layers/reduce_max.py`, `thinc/layers/reduce_sum.py`, `thinc/layers/reduce_first.py`, `thinc/layers/reduce_last.py`.

No parameters are stored. Input and output width (`nO`) are inferred during `model.initialize()`.

---

## Type Adapter Wrappers (`with_*`)

The `with_*` functions wrap an inner `Model` to accept a different outer data type. The type conversion is applied in the forward pass and reversed during backpropagation, so gradients propagate correctly and the inner model's implementation stays type-simple.

**The with_* wrapper pattern**

```mermaid
graph LR
    OuterIn["Outer input type\ne.g. List[Floats2d]"]
    Conv["Forward type conversion\ne.g. concatenate + record lengths"]
    Inner["Inner Model\ne.g. Model[Floats2d, Floats2d]"]
    RevConv["Reverse conversion\ne.g. split by lengths"]
    OuterOut["Outer output type\ne.g. List[Floats2d]"]

    OuterIn --> Conv
    Conv --> Inner
    Inner --> RevConv
    RevConv --> OuterOut
```

Sources: [thinc/layers/__init__.py:70-82](), [thinc/tests/layers/test_basic_tagger.py:27-35]()

### Adapter Reference

| Function | Registry | Inner model signature | Outer type accepted | File |
|---|---|---|---|---|
| `with_array` | `with_array.v1` | `Model[Floats2d, Floats2d]` | `List[Floats2d]` | `thinc/layers/with_array.py` |
| `with_array2d` | `with_array2d.v1` | `Model[Floats2d, ...]` | `ArrayXd` (any rank) | `thinc/layers/with_array2d.py` |
| `with_ragged` | `with_ragged.v1` | `Model[Ragged, Ragged]` | `List[Floats2d]` | `thinc/layers/with_ragged.py` |
| `with_padded` | `with_padded.v1` | `Model[Padded, Padded]` | `List[Floats2d]` | `thinc/layers/with_padded.py` |
| `with_list` | `with_list.v1` | `Model[List, ...]` | `Ragged` or `Padded` | `thinc/layers/with_list.py` |
| `with_flatten` | `with_flatten.v1` | `Model[Floats2d, ...]` | `List[Floats2d]` | `thinc/layers/with_flatten.py` |
| `with_flatten_v2` | `with_flatten.v2` | `Model[Floats2d, ...]` | `List[Floats2d]` | `thinc/layers/with_flatten_v2.py` |
| `with_reshape` | `with_reshape.v1` | `Model[ArrayXd, ...]` | `ArrayXd` (reshaped) | `thinc/layers/with_reshape.py` |
| `with_getitem` | `with_getitem.v1` | `Model[Any, ...]` | `Tuple` or `list` | `thinc/layers/with_getitem.py` |

#### `with_array`

The most common adapter in NLP pipelines. Forward pass:

1. Records the lengths of each array in the input list.
2. Concatenates all arrays into one `Floats2d` batch.
3. Calls the inner model on the combined batch.
4. Splits the output back into per-sequence arrays using the recorded lengths.

This lets a model designed for a single 2D array operate on variable-length sequences without internal changes. The pattern is used extensively in the tagger example at [thinc/tests/layers/test_basic_tagger.py:27-35](), where a chain from `HashEmbed` through `Softmax` is wrapped with `with_array` to accept a list of per-sentence token arrays.

#### `with_ragged`

Converts `List[Floats2d]` to `Ragged` by stacking the data and recording lengths, calls the inner model, then splits back to a list. Used when the inner model (e.g., `ParametricAttention`) requires `Ragged` input directly.

#### `with_padded`

Converts `List[Floats2d]` to `Padded`: sequences are sorted by decreasing length, padded with zeros to the maximum length, and stacked into a 3D array. The inner model (e.g., `LSTM.v1`) operates on this uniform-shape `Padded` input. On output, padding is stripped and sequences are reordered to the original order. This is the standard adapter for using `LSTM.v1` in a list-of-sequences context.

### Utility and Instrumentation Adapters

| Function | Registry | Purpose | File |
|---|---|---|---|
| `with_cpu` | `with_cpu.v1` | Transfer input to CPU, run inner model, return result | `thinc/layers/with_cpu.py` |
| `with_debug` | `with_debug.v1

---

**Note: This wiki page content was truncated due to reaching the token limit.**

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/about.py](thinc/about.py)
- [thinc/config.py](thinc/config.py)
- [thinc/initializers.py](thinc/initializers.py)
- [thinc/loss.py](thinc/loss.py)
- [thinc/optimizers.py](thinc/optimizers.py)
- [thinc/tests/conftest.py](thinc/tests/conftest.py)
- [thinc/tests/layers/test_lstm.py](thinc/tests/layers/test_lstm.py)
- [thinc/tests/test_config.py](thinc/tests/test_config.py)
- [thinc/tests/test_initializers.py](thinc/tests/test_initializers.py)
- [thinc/tests/test_loss.py](thinc/tests/test_loss.py)
- [thinc/tests/test_util.py](thinc/tests/test_util.py)

</details>



This page describes the four subsystems used during model training in thinc: **optimizers**, **loss functions**, **weight initializers**, and **learning rate schedules**. These components work together to define how a model's parameters are updated after each forward pass.

This page covers the high-level relationships between these systems. Detailed reference material for each subsystem is covered in sub-pages: [Optimizers](#7.1), [Loss Functions](#7.2), [Weight Initializers](#7.3), and [Learning Rate Schedules](#7.4).

For information about the `Model` class methods involved in training (`begin_update`, `finish_update`, `initialize`), see [The Model Class](#3.1). For how these components are declared in config files, see [Config Files](#5.2).

---

## Overview

The training subsystem in thinc is composed of four cooperating components. None of them is embedded in the `Model` class itself — they are all standalone objects that are passed into or called alongside a model during a training loop.

**Training Loop Data Flow:**

```mermaid
flowchart TD
    I["Initializer\nthinc/initializers.py"] -->|"sets initial param values"| M["Model\nthinc/model.py"]
    M -->|"begin_update(X)"| FWD["forward pass\n→ guesses, backprop_fn"]
    FWD --> LF["Loss\nthinc/loss.py\nget_grad / get_loss"]
    LF -->|"gradient"| BP["backprop_fn(gradient)"]
    BP -->|"accumulates grads in model"| MU["model.finish_update(optimizer)"]
    S["Schedule\nthinc/schedules.py"] -->|"FloatOrSeq"| OPT["Optimizer\nthinc/optimizers.py"]
    MU --> OPT
    OPT -->|"updates weights"| M
```

Sources: [thinc/optimizers.py:1-10](), [thinc/loss.py:27-47](), [thinc/initializers.py:1-20](), [thinc/config.py:1-30]()

---

## Component Roles

| Component | Module | Base Class / Type | Registry Key |
|---|---|---|---|
| Optimizer | `thinc/optimizers.py` | `Optimizer` | `registry.optimizers` |
| Loss | `thinc/loss.py` | `Loss` (generic ABC) | `registry.losses` |
| Initializer | `thinc/initializers.py` | `Callable[[Ops, Shape], FloatsXd]` | `registry.initializers` |
| Schedule | `thinc/schedules.py` | `Generator` / `List[float]` | `registry.schedules` |

All four registries are declared in `thinc/config.py` as attributes of the `registry` class, which extends `confection.registry` [thinc/config.py:8-17]().

---

## Registry Integration

Each training component is registered under a versioned name (e.g., `"Adam.v1"`, `"CategoricalCrossentropy.v3"`) using the `@registry.<sub-registry>` decorator. This allows them to be instantiated from config files without writing Python.

**Relationship between registry sub-registries and concrete types:**

```mermaid
graph TD
    R["registry\nthinc/config.py"]

    R -->|"registry.optimizers"| AO["Adam.v1\nRAdam.v1\nSGD.v1\n→ Optimizer"]
    R -->|"registry.losses"| AL["CategoricalCrossentropy.v1/v2/v3\nSequenceCategoricalCrossentropy.v1/v2/v3\nL2Distance.v1\nCosineDistance.v1\n→ Loss subclass"]
    R -->|"registry.initializers"| AI["glorot_uniform_init.v1\nglorot_normal_init.v1\nhe_uniform_init.v1\nhe_normal_init.v1\nlecun_uniform_init.v1\nlecun_normal_init.v1\nzero_init.v1\nuniform_init.v1\nnormal_init.v1\n→ Callable[[Ops, Shape], FloatsXd]"]
    R -->|"registry.schedules"| AS["warmup_linear.v1\ncompounding.v1\ndecaying.v1\nslanted.v1\ncyclic_triangular.v1\n→ Generator"]
```

Sources: [thinc/config.py:8-17](), [thinc/optimizers.py:31-98](), [thinc/loss.py:171-408](), [thinc/initializers.py:23-109]()

---

## The Standard Training Loop Pattern

The pattern used across thinc examples and tests follows these steps:

1. **Initialize the model** — `model.initialize(X=X, Y=Y)`. Initializers run here, setting parameter values.
2. **Forward pass** — `model.begin_update(X)` returns `(guesses, backprop)`.
3. **Compute gradient** — call a `Loss` object: `gradient, loss = loss_fn(guesses, truths)`.
4. **Backward pass** — `backprop(gradient)` accumulates parameter gradients inside the model.
5. **Optimizer step** — `model.finish_update(optimizer)` calls the optimizer for each parameter.
6. **Step schedules** — `optimizer.step_schedules()` advances any scheduled hyperparameters.

Steps 2–6 repeat each batch. This pattern is illustrated in tests such as [thinc/tests/layers/test_lstm.py:99-125]() and [thinc/tests/test_config.py:143-161]().

---

## Hyperparameter Scheduling

The `Optimizer` class supports scheduled hyperparameters via the `FloatOrSeq` type alias:

```
FloatOrSeq = Union[float, List[float], Generator]
```

Any hyperparameter (e.g. `learn_rate`, `beta1`, `grad_clip`) can be passed as a plain `float`, a pre-computed `List[float]`, or a `Generator` from `registry.schedules`. When a sequence or generator is supplied, the optimizer stores it in `self.schedules` and advances it each call to `step_schedules()`.

See [Optimizers](#7.1) and [Learning Rate Schedules](#7.4) for full details.

Sources: [thinc/optimizers.py:10-10](), [thinc/optimizers.py:142-207]()

---

## Config Example

The following config snippet (from [thinc/tests/test_config.py:76-88]()) shows how an optimizer with a scheduled learning rate is declared:

```toml
[optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9
beta2 = 0.999
use_averages = true

[optimizer.learn_rate]
@schedules = "warmup_linear.v1"
initial_rate = 0.1
warmup_steps = 10000
total_steps = 100000
```

`registry.resolve()` instantiates the schedule generator first, then passes it as the `learn_rate` argument to `Adam.v1`, which wraps it in the `Optimizer.schedules` dict.

Sources: [thinc/tests/test_config.py:76-88](), [thinc/optimizers.py:142-207]()

---

# Page: Optimizers

# Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/about.py](thinc/about.py)
- [thinc/config.py](thinc/config.py)
- [thinc/optimizers.py](thinc/optimizers.py)
- [thinc/tests/test_config.py](thinc/tests/test_config.py)

</details>



This page documents the optimizer system in thinc: the `Optimizer` class, the three registered factory functions (`Adam.v1`, `RAdam.v1`, `SGD.v1`), and the `FloatOrSeq` mechanism that allows hyperparameters to be driven by schedules. All of this lives in [thinc/optimizers.py]().

For the schedule generators that produce iterators compatible with `FloatOrSeq`, see the [Learning Rate Schedules](#7.4) page. For how the registry and config system instantiates optimizers from config files, see [The Registry](#5.1) and [Config Files](#5.2).

---

## Purpose

The optimizer system handles parameter updates during training. A `Model.finish_update(optimizer)` call iterates over all parameters and gradients in the model graph, passing each to the optimizer's `__call__` method. The optimizer applies momentum, L2 regularization, gradient clipping, and optionally a rectified adaptive term (RAdam), then returns updated weights and a zeroed gradient.

---

## Module Structure

**Diagram: optimizers.py module layout**

```mermaid
graph TD
    optimizers["thinc/optimizers.py"]

    FloatOrSeq["\"FloatOrSeq\"\nUnion[float, List[float], Generator]"]
    KeyT["\"KeyT\"\nTuple[int, str]"]

    ADAM_DEFAULTS["\"ADAM_DEFAULTS\"\ndict of default hyperparams"]
    SGD_DEFAULTS["\"SGD_DEFAULTS\"\ndict of default hyperparams"]

    OptimizerClass["\"Optimizer\" class\n__call__, _adam, _radam,\nstep_schedules"]

    AdamFn["\"Adam.v1\"\nfactory function\nregistered in registry.optimizers"]
    RAdamFn["\"RAdam.v1\"\nfactory function\nregistered in registry.optimizers"]
    SGDFn["\"SGD.v1\"\nfactory function\nregistered in registry.optimizers"]

    AdamFn --> OptimizerClass
    RAdamFn --> OptimizerClass
    SGDFn --> OptimizerClass

    ADAM_DEFAULTS --> AdamFn
    ADAM_DEFAULTS --> RAdamFn
    SGD_DEFAULTS --> SGDFn

    OptimizerClass --> FloatOrSeq
    OptimizerClass --> KeyT
```

Sources: [thinc/optimizers.py:1-15]()

---

## Factory Functions

Three factory functions are registered in `registry.optimizers`. Each constructs and returns an `Optimizer` instance with fixed defaults appropriate to that algorithm.

| Registry key | Function | `use_radam` | `b1` / `b2` | Notes |
|---|---|---|---|---|
| `Adam.v1` | `Adam(...)` | `False` | `0.9` / `0.999` | Standard Adam |
| `RAdam.v1` | `RAdam(...)` | `True` | `0.9` / `0.999` | Rectified Adam |
| `SGD.v1` | `SGD(...)` | `False` | `0.0` / `0.0` | Vanilla SGD (no momentum buffers) |

All three share the same signature pattern:

| Parameter | Type | Default (Adam) | Default (SGD) |
|---|---|---|---|
| `learn_rate` | `FloatOrSeq` | `0.001` | required |
| `L2` | `FloatOrSeq` | `0.0` | `0.0` |
| `beta1` | `FloatOrSeq` | `0.9` | — |
| `beta2` | `FloatOrSeq` | `0.999` | — |
| `eps` | `FloatOrSeq` | `1e-8` | — |
| `grad_clip` | `FloatOrSeq` | `1.0` | `1.0` |
| `L2_is_weight_decay` | `bool` | `True` | `True` |
| `use_averages` | `bool` | `True` | `True` |

Sources: [thinc/optimizers.py:31-98]()

---

## The `FloatOrSeq` Type

```
FloatOrSeq = Union[float, List[float], Generator]
```

Every numeric hyperparameter on the optimizer can be a plain float, a Python list of floats, or a generator (e.g., a schedule from `thinc.schedules`). This is handled in `Optimizer._set_attr_or_schedule`:

- If the value is a `float`, `int`, or `bool`, it is stored directly as an attribute.
- If it is a `list` or `Generator`, it is stored in `self.schedules` under the attribute name, and the first value from the iterator is consumed immediately to set the initial attribute value.

`step_schedules()` must be called once per training step to advance all active schedule iterators and update the corresponding attributes.

Sources: [thinc/optimizers.py:10-11](), [thinc/optimizers.py:188-207]()

### Example config using a scheduled `learn_rate`

```toml
[optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9
beta2 = 0.999
use_averages = true

[optimizer.learn_rate]
@schedules = "warmup_linear.v1"
initial_rate = 0.1
warmup_steps = 10000
total_steps = 100000
```

Sources: [thinc/tests/test_config.py:76-88]()

---

## The `Optimizer` Class

### Attributes

The `Optimizer` class uses `__slots__` to enforce a closed attribute set:

| Attribute | Type | Description |
|---|---|---|
| `learn_rate` | `float` | Current learning rate |
| `b1` | `float` | First-order moment decay (`beta1`) |
| `b2` | `float` | Second-order moment decay (`beta2`) |
| `eps` | `float` | Numerical stability term |
| `L2` | `float` | L2 regularization coefficient |
| `grad_clip` | `float` | Gradient clipping threshold |
| `use_radam` | `bool` | Whether to apply the RAdam correction |
| `L2_is_weight_decay` | `bool` | Interpret `L2` as AdamW-style weight decay |
| `mom1` | `Dict[KeyT, FloatsXd]` | First-moment buffers, keyed by `(node_id, param_name)` |
| `mom2` | `Dict[KeyT, FloatsXd]` | Second-moment buffers |
| `averages` | `Optional[Dict[KeyT, FloatsXd]]` | Exponential moving average of weights; `None` if disabled |
| `schedules` | `Dict[str, Generator]` | Active schedule iterators keyed by attribute name |
| `nr_update` | `Dict[KeyT, int]` | Per-parameter update count, used for bias correction |
| `last_seen` | `Dict[KeyT, int]` | Last step at which each parameter was updated |
| `_radam_buffer` | `List` | Cached RAdam step-size computations (ring buffer of 10) |

Sources: [thinc/optimizers.py:101-140]()

### The `KeyT` Parameter Key

`KeyT = Tuple[int, str]` — a pair of `(model.id, param_name)`. This uniquely identifies each parameter tensor across the entire model graph so that momentum buffers and update counts are maintained separately per parameter.

Sources: [thinc/optimizers.py:9]()

---

## Update Flow: `__call__`

**Diagram: Optimizer.__call__ execution path**

```mermaid
flowchart TD
    A["\"__call__(key, weights, gradient, lr_scale=1.0)\""]
    B["\"nr_update[key] += 1\""]
    C{"\"L2 != 0 and\nnot L2_is_weight_decay\""}
    D["\"gradient += L2 * weights\n(L2 penalty on gradient)\""]
    E{"\"grad_clip > 0\""}
    F["\"ops.clip_gradient(gradient, grad_clip)\""]
    G{"\"use_radam?\""}
    H["\"_radam(ops, weights, gradient, ...)\""]
    I{"\"b1>0 and b2>0?\""}
    J["\"_adam(ops, weights, gradient, ...)\""]
    K["\"weights -= lr_scale * learn_rate * gradient\n(SGD)\""]
    L["\"gradient *= 0\""]
    M{"\"L2 != 0 and\nL2_is_weight_decay\""}
    N["\"weights -= lr_scale * learn_rate * L2 * weights\n(weight decay)\""]
    O{"\"averages is not None\""}
    P["\"ops.update_averages(averages[key], weights, nr_upd)\""]
    Q["\"return weights, gradient\""]

    A --> B --> C
    C -- "yes" --> D --> E
    C -- "no" --> E
    E -- "yes" --> F --> G
    E -- "no" --> G
    G -- "yes" --> H --> L
    G -- "no" --> I
    I -- "yes" --> J --> L
    I -- "no" --> K --> L
    L --> M
    M -- "yes" --> N --> O
    M -- "no" --> O
    O -- "yes" --> P --> Q
    O -- "no" --> Q
```

Sources: [thinc/optimizers.py:209-248]()

### L2 Regularization vs. Weight Decay

The `L2_is_weight_decay` flag controls two different regularization modes:

| Mode | When applied | Formula |
|---|---|---|
| L2 penalty (`L2_is_weight_decay=False`) | Before parameter update, added to gradient | `gradient += L2 * weights` |
| Weight decay (`L2_is_weight_decay=True`) | After parameter update, directly on weights | `weights -= lr * L2 * weights` |

Weight decay (AdamW-style) is the default in all three factory functions.

Sources: [thinc/optimizers.py:225-243]()

---

## Adam and RAdam Internals

### `_adam`

Standard Adam update with bias-corrected learning rate. Calls `ops.adam(weights_1D, gradient_1D, mom1, mom2, b1, b2, eps, lr)` — the actual computation is dispatched to the backend's `Ops.adam` method.

Bias correction factors: `fix1 = 1 - b1^t`, `fix2 = 1 - b2^t`. The effective learning rate becomes `lr * sqrt(fix2) / fix1`.

Sources: [thinc/optimizers.py:328-352]()

### `_radam`

Rectified Adam. Computes the maximum length of the SMA (`N_sma_max = 2/(1-b2) - 1`) and the current approximation `N_sma`. When `N_sma >= 5`, a variance-corrected adaptive step is taken; otherwise it degenerates to SGD-like behavior (`step_size = 1 / (1 - b1^t)`). Step sizes for each global step index are cached in `_radam_buffer` (a ring buffer of 10 entries) to avoid redundant computation.

Sources: [thinc/optimizers.py:250-326]()

---

## Exponential Moving Averages

When `use_averages=True` (the default), the optimizer maintains a shadow copy of each parameter tensor in `self.averages`. After every weight update, `ops.update_averages(averages[key], weights, nr_upd)` is called. The resulting averaged weights can be swapped in for inference to stabilize model quality.

`averages` is `None` when `use_averages=False`, which disables the tracking entirely.

Sources: [thinc/optimizers.py:170-174](), [thinc/optimizers.py:244-247]()

---

## `step_schedules()`

```python
optimizer.step_schedules()
```

Must be called once per training batch (or epoch, depending on the schedule). Advances every iterator stored in `self.schedules` by one step and assigns the new value to the corresponding attribute. If a schedule iterator is exhausted, the last value is retained.

Sources: [thinc/optimizers.py:201-207]()

---

## Relationship to the Config and Training Systems

**Diagram: Optimizer in the training pipeline**

```mermaid
graph LR
    Config["\"Config file\n@optimizers = Adam.v1\""]
    Registry["\"registry.optimizers\"\nthinc/config.py"]
    AdamFn["\"Adam()\"\nthinc/optimizers.py"]
    OptimizerInst["\"Optimizer instance\"\nlearn_rate, b1, b2, schedules, ..."]
    Model["\"Model.finish_update(optimizer)\"\nthinc/model.py"]
    Shims["\"Shim.finish_update(optimizer)\"\nthinc/shims/"]
    WeightUpdate["\"optimizer(key, weights, gradient)\"\nreturns updated weights"]

    Config --> Registry --> AdamFn --> OptimizerInst
    Model --> WeightUpdate
    Shims --> WeightUpdate
    OptimizerInst --> WeightUpdate
```

Sources: [thinc/config.py:10](), [thinc/optimizers.py:56-78](), [thinc/tests/test_config.py:23-74]()

The `Optimizer` instance is passed directly to `Model.finish_update(optimizer)`, which walks the model graph and calls `optimizer(key, weights, gradient)` for each parameter. External framework shims (PyTorch, TensorFlow, MXNet) receive the same optimizer instance in their own `finish_update` methods so that a single optimizer object manages the entire parameter space.

For learning rate schedule generators that integrate with `FloatOrSeq`, see [Learning Rate Schedules](#7.4). For how to register a custom optimizer under `registry.optimizers`, see [The Registry](#5.1).

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/initializers.py](thinc/initializers.py)
- [thinc/loss.py](thinc/loss.py)
- [thinc/tests/conftest.py](thinc/tests/conftest.py)
- [thinc/tests/layers/test_lstm.py](thinc/tests/layers/test_lstm.py)
- [thinc/tests/test_initializers.py](thinc/tests/test_initializers.py)
- [thinc/tests/test_loss.py](thinc/tests/test_loss.py)
- [thinc/tests/test_util.py](thinc/tests/test_util.py)

</details>



This page documents the loss function classes in `thinc/loss.py`: their interfaces, concrete implementations, configuration options, and how they integrate with the registry. Loss functions are used during training to compute the gradient signal passed back through a model via `finish_update`. For information about optimizers that consume those gradients, see [7.1](#7.1). For the weight initializers used at model setup time, see [7.3](#7.3).

---

## Overview

All loss classes live in [thinc/loss.py]() and are exported through `thinc.api`. Each class computes two things from a pair of (guesses, truths):

- **gradient** (`get_grad`) — the array passed back into the model during backpropagation
- **loss scalar** (`get_loss`) — a float used for monitoring training progress

The four concrete implementations are:

| Class | Input type | Use case |
|---|---|---|
| `CategoricalCrossentropy` | `Floats2d` guesses, `Ints1d`/`Floats2d`/`List[str]` truths | Single-item classification |
| `SequenceCategoricalCrossentropy` | `Sequence[Floats2d]` guesses and truths | Per-token sequence labeling |
| `L2Distance` | `Floats2d` guesses and truths | Regression / vector matching |
| `CosineDistance` | `Floats2d` guesses and truths | Directional vector similarity |

---

## The `Loss` Base Class

[thinc/loss.py:27-46]()

`Loss` is a generic abstract base class parameterized by four type variables:

```
Loss[GuessT, TruthT, GradT, LossT]
```

| Method | Signature | Description |
|---|---|---|
| `get_grad` | `(guesses: GuessT, truths: TruthT) -> GradT` | Returns the gradient array |
| `get_loss` | `(guesses: GuessT, truths: TruthT) -> LossT` | Returns the scalar loss |
| `__call__` | `(guesses, truths) -> Tuple[GradT, LossT]` | Returns `(get_grad(...), get_loss(...))` |

Both `get_grad` and `get_loss` are decorated with `@abstractmethod`. The `__call__` default implementation delegates to both methods.

**Class hierarchy diagram:**

```mermaid
classDiagram
    class Loss {
        +get_grad(guesses, truths) GradT
        +get_loss(guesses, truths) LossT
        +__call__(guesses, truths) Tuple
    }
    class CategoricalCrossentropy {
        +normalize bool
        +names Sequence[str]
        +missing_value Optional[str or int]
        +neg_prefix Optional[str]
        +label_smoothing float
        +convert_truths(truths, guesses) Tuple[Floats2d, Floats2d]
        +get_grad(guesses, truths) Floats2d
        +get_loss(guesses, truths) float
        -_get_loss_from_grad(d_truth) float
    }
    class SequenceCategoricalCrossentropy {
        +cc CategoricalCrossentropy
        +normalize bool
        +get_grad(guesses, truths) List[Floats2d]
        +get_loss(guesses, truths) float
    }
    class L2Distance {
        +normalize bool
        +get_grad(guesses, truths) Floats2d
        +get_loss(guesses, truths) float
    }
    class CosineDistance {
        +normalize bool
        +ignore_zeros bool
        +get_similarity(guesses, truths) float
        +get_grad(guesses, truths) Floats2d
        +get_loss(guesses, truths) float
    }
    Loss <|-- CategoricalCrossentropy
    Loss <|-- SequenceCategoricalCrossentropy
    Loss <|-- L2Distance
    Loss <|-- CosineDistance
    SequenceCategoricalCrossentropy --> CategoricalCrossentropy : "delegates to cc"
```

Sources: [thinc/loss.py:27-46]()

---

## `CategoricalCrossentropy`

[thinc/loss.py:49-168]()

Used for single-sample multi-class classification where model outputs are probability scores in `[0, 1]`. Guesses must be a `Floats2d` of shape `(n_samples, n_classes)`.

### Constructor Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `normalize` | `bool` | `True` | Divide gradient by batch size |
| `names` | `Optional[Sequence[str]]` | `None` | Class name list enabling string label input |
| `missing_value` | `Optional[Union[str, int]]` | `None` | Label value indicating no annotation; row is masked out |
| `neg_prefix` | `Optional[str]` | `None` | String prefix marking a negative annotation (e.g. `"!"`) |
| `label_smoothing` | `float` | `0.0` | Smoothing factor applied during one-hot encoding |

### Truth Input Formats

`convert_truths` [thinc/loss.py:73-136]() normalizes the truths argument into a `Floats2d` target and a `Floats2d` mask before gradient computation. It accepts:

- `Ints1d` — integer class indices, converted via `to_categorical`
- `Floats2d` — pre-computed one-hot or soft-label distributions (label smoothing not permitted here)
- `List[int]` — same as `Ints1d` with optional `missing_value` detection
- `List[str]` — requires `names` to be set; negative annotations use `neg_prefix`

**Truth conversion flow:**

```mermaid
flowchart TD
    Input["truths input"]
    IsListStr["isinstance list of str?"]
    IsListInt["isinstance list of int?"]
    IsInts1d["truths.ndim == 1?"]
    HasNames["names is set?"]
    NegPrefix["neg_prefix check → build negatives_mask"]
    MapToInt["map name → index via _name_to_i"]
    MakeMaskByValue["_make_mask_by_value(truths, guesses, missing_value)"]
    MakeMask["_make_mask(guesses, missing)"]
    ToCategorical["to_categorical(truths, n_classes, label_smoothing)"]
    LabelSmoothError["raise ValueError: label smoothing not for Floats2d"]
    ApplyNegMask["truths *= negatives_mask"]
    ReturnPair["return truths, mask"]

    Input --> IsListStr
    IsListStr -- yes --> HasNames
    HasNames -- no --> Error["raise ValueError"]
    HasNames -- yes --> NegPrefix --> MapToInt --> MakeMask
    IsListStr -- no --> IsListInt
    IsListInt -- yes --> MakeMask
    IsListInt -- no --> MakeMaskByValue
    MakeMask --> IsInts1d
    MakeMaskByValue --> IsInts1d
    IsInts1d -- "1D int" --> ToCategorical
    IsInts1d -- "2D float" --> LabelSmoothError
    ToCategorical --> ApplyNegMask
    LabelSmoothError --> ReturnPair
    ApplyNegMask --> ReturnPair
```

Sources: [thinc/loss.py:73-136]()

### Gradient and Loss Computation

[thinc/loss.py:144-168]()

- **Gradient**: `difference = guesses - target`, masked, optionally divided by `guesses.shape[0]`
- **Loss**: sum of squared gradients — `(d_truth ** 2).sum()`

The gradient assumes the upstream model outputs probabilities (scores in `[0, 1]`). Values outside this range raise a `ValueError`.

### Negative Annotations

When `neg_prefix` is set, a truth label like `"!dog"` means "this sample is definitely *not* dog". In `convert_truths`:

1. The label is mapped to the corresponding class index.
2. That class gets a `−1` in `negatives_mask`, zeroing out all *other* classes for that row so only the negative signal propagates.

[thinc/loss.py:101-135]()

### Label Smoothing

When `label_smoothing > 0`, one-hot encoding is softened via `to_categorical` (from `thinc.util`). For `n_classes` classes and smoothing factor `ε`:

- The correct class gets `1 − ε`
- All other classes get `ε / (n_classes − 1)`

Only applies when truths are provided as integer indices or string names, not as pre-built `Floats2d`.

---

## `SequenceCategoricalCrossentropy`

[thinc/loss.py:217-267]()

A wrapper over `CategoricalCrossentropy` for sequence labeling tasks, where each sample is a variable-length sequence and guesses/truths are lists of `Floats2d`/`IntsOrFloatsOrStrs` arrays.

### Constructor Parameters

Same as `CategoricalCrossentropy`. Internally constructs a `CategoricalCrossentropy` instance (stored as `self.cc`) with `normalize=False`, applying per-sequence normalization itself.

### Behavior

- `get_grad` iterates over `zip(guesses, truths)`, calls `self.cc.get_grad` per pair, and optionally divides each result by the number of sequences `n`.
- `get_loss` sums per-sequence losses computed from the per-sequence gradients.

```mermaid
sequenceDiagram
    participant Caller
    participant SCCE as "SequenceCategoricalCrossentropy"
    participant CCE as "CategoricalCrossentropy (self.cc)"

    Caller->>SCCE: get_grad(guesses, truths)
    loop "for yh, y in zip(guesses, truths)"
        SCCE->>CCE: get_grad(yh, y)
        CCE-->>SCCE: d_yh
        SCCE->>SCCE: if normalize: d_yh /= n
    end
    SCCE-->>Caller: List[Floats2d]
```

Sources: [thinc/loss.py:217-267]()

---

## `L2Distance`

[thinc/loss.py:307-329]()

Computes element-wise squared error between two `Floats2d` arrays of the same shape.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `normalize` | `bool` | `True` | Divide by batch size |

- **Gradient**: `guesses - truths`, optionally divided by `guesses.shape[0]`
- **Loss**: `(gradient ** 2).sum()`

Both arrays must have matching shapes; a mismatch raises `ValueError`.

**Example loss values** from the test suite [thinc/tests/test_loss.py:238-252]():

| Input | `normalize` | Loss |
|---|---|---|
| `[[1,2],[8,9]]` vs `[[1,2],[10,5]]` | `False` | 20.0 |
| `[[1,2],[8,9]]` vs `[[1,2],[10,5]]` | `True` | 5.0 |

---

## `CosineDistance`

[thinc/loss.py:337-401]()

Measures loss as `|cosine_similarity(guesses, truths) − 1|`. Suitable for embedding space tasks where direction matters more than magnitude.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `normalize` | `bool` | `True` | Divide by batch size |
| `ignore_zeros` | `bool` | `False` | Skip rows where the truth vector is all zeros |

### Methods

- `get_similarity(guesses, truths)` — returns per-row cosine similarities as a column vector
- `get_grad(guesses, truths)` — analytical gradient of cosine similarity w.r.t. guesses; negated since we minimize distance
- `get_loss(guesses, truths)` — sum of `|cosine − 1|` per row

Both inputs are offset by `1e-8` before norm computation to avoid division by zero.

**Gradient formula** [thinc/loss.py:378]():

```
d_yh = (y / mul_norms) − (cosine * (yh / norm_yh²))
```

The returned gradient is the negation of this (we want to minimize `1 − cosine`).

**Example loss values** from tests [thinc/tests/test_loss.py:255-287]():

| Vectors | `normalize` | Loss |
|---|---|---|
| Orthogonal (`[0,2]` vs `[8,0]`) × 2 rows | `False` | 2.0 |
| Orthogonal | `True` | 1.0 |
| Identical direction | `True` | ~0.0 |

---

## Registry Registration

All four classes are registered in `registry.losses` [thinc/loss.py:171-408]() under versioned names. The version history reflects progressive feature additions:

```mermaid
flowchart LR
    subgraph "registry.losses"
        CCv1["CategoricalCrossentropy.v1\n(normalize, names, missing_value)"]
        CCv2["CategoricalCrossentropy.v2\n(+ neg_prefix)"]
        CCv3["CategoricalCrossentropy.v3\n(+ label_smoothing)"]
        SCCv1["SequenceCategoricalCrossentropy.v1\n(normalize, names)"]
        SCCv2["SequenceCategoricalCrossentropy.v2\n(+ neg_prefix)"]
        SCCv3["SequenceCategoricalCrossentropy.v3\n(+ missing_value, label_smoothing)"]
        L2v1["L2Distance.v1\n(normalize)"]
        CDv1["CosineDistance.v1\n(normalize, ignore_zeros)"]
    end
    CCv1 --> CCv2 --> CCv3
    SCCv1 --> SCCv2 --> SCCv3
```

To instantiate from the registry, use `registry.resolve`:

```python
cfg = {"loss": {"@losses": "CategoricalCrossentropy.v3", "label_smoothing": 0.1}}
loss = registry.resolve(cfg)["loss"]
```

[thinc/tests/test_loss.py:322-332]()

Sources: [thinc/loss.py:171-214](), [thinc/loss.py:270-304](), [thinc/loss.py:332-408]()

---

## Helper Functions

[thinc/loss.py:411-431]()

Two internal mask-building helpers are used by `CategoricalCrossentropy.convert_truths`:

| Function | When called | Behavior |
|---|---|---|
| `_make_mask(guesses, missing)` | When truths are list/`Ints1d` | Sets rows at `missing` indices to 0 |
| `_make_mask_by_value(truths, guesses, missing_value)` | When truths are `Floats2d`/`Ints1d` array | Sets rows where truth equals `missing_value` to 0 (uses `argmax` for 2D truths) |

The mask is a `Floats2d` of ones/zeros matching `guesses.shape`. It is element-multiplied with the computed gradient to zero out contributions from unannotated examples.

Sources: [thinc/loss.py:411-431]()

---

## `to_categorical` and One-Hot Encoding

[thinc/loss.py:116-121](), [thinc/tests/test_util.py:80-150]()

When integer truths need to be converted to one-hot form, `CategoricalCrossentropy.convert_truths` calls `to_categorical` from `thinc.util`. Its signature:

```
to_categorical(y: Ints1d, n_classes: Optional[int] = None, label_smoothing: float = 0.0) -> FloatsXd
```

- `n_classes` is inferred as `max(y) + 1` if not supplied
- With `label_smoothing=ε`: correct class → `1 − ε`, others → `ε / (n_classes − 1)`
- `label_smoothing` must be in `[0, 0.5)` and requires `n_classes ≥ 2`

---

## Typical Training Loop Integration

The loss object sits between the model's forward pass output and the backward pass gradient input:

```mermaid
sequenceDiagram
    participant TrainLoop as "Training Loop"
    participant Model as "Model"
    participant Loss as "Loss (e.g. CategoricalCrossentropy)"
    participant Optimizer as "Optimizer"

    TrainLoop->>Model: begin_update(X)
    Model-->>TrainLoop: guesses, backprop_fn
    TrainLoop->>Loss: __call__(guesses, truths)
    Loss-->>TrainLoop: d_guesses, loss_scalar
    TrainLoop->>Model: backprop_fn(d_guesses)
    TrainLoop->>Model: finish_update(optimizer)
```

The `d_guesses` gradient returned by the loss is passed directly to the backprop callback returned by `Model.begin_update`. The `loss_scalar` is used only for logging.

Sources: [thinc/loss.py:37-46](), [thinc/tests/test_loss.py:29-36]()

---

# Page: Weight Initializers

# Weight Initializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/initializers.py](thinc/initializers.py)
- [thinc/loss.py](thinc/loss.py)
- [thinc/tests/conftest.py](thinc/tests/conftest.py)
- [thinc/tests/layers/test_lstm.py](thinc/tests/layers/test_lstm.py)
- [thinc/tests/test_initializers.py](thinc/tests/test_initializers.py)
- [thinc/tests/test_loss.py](thinc/tests/test_loss.py)
- [thinc/tests/test_util.py](thinc/tests/test_util.py)

</details>



## Overview

This page documents the weight initializer functions in `thinc/initializers.py`. Initializers are small functions responsible for producing an initial weight array of a given shape at the start of model training. They are used by weight-carrying layers (such as `Linear`, `Relu`, `Embed`) when populating their parameter tensors during model initialization.

This page covers the function signatures, the mathematical formulas behind each built-in initializer, how they are registered in `registry.initializers`, and how to use them from config files. For the layers that consume initializers via `init_W` and `init_b` parameters, see [Weight Layers](#6.1). For the registry system itself, see [The Registry](#5.1).

---

## The Initializer Signature

Every initializer in thinc follows this calling convention:

```
(ops: Ops, shape: Shape) -> FloatsXd
```

- `ops` — the active `Ops` backend instance (e.g. `NumpyOps`, `CupyOps`). Used to allocate or transfer the resulting array to the correct device.
- `shape` — a tuple of integers describing the desired output shape. For weight matrices, `shape[0]` is `fan_out` (number of output units) and `shape[1]` is `fan_in` (number of input units).

All built-in initializers perform the random draw using NumPy directly, then transfer the result to the active backend via `ops.asarray_f()` or `ops.alloc_f()`. This ensures that the randomization behavior is backend-independent.

[thinc/initializers.py:14-20]()

Sources: `thinc/initializers.py`

---

## How Initializers Fit Into the Model Lifecycle

**Diagram: Initializer Call Flow**

```mermaid
flowchart TD
    A["model.initialize()"] --> B["layer init function\ne.g. Linear forward init callback"]
    B --> C["init_W(model.ops, shape)\ncalls the initializer"]
    C --> D["numpy.random.*\n(fan_in / fan_out scale computed)"]
    D --> E["ops.asarray_f(array)\ntransfer to active backend"]
    E --> F["model.set_param('W', array)"]
```

Sources: `thinc/initializers.py`, page [3.1](#3.1), page [6.1](#6.1)

---

## Built-in Initializers Reference

All built-in initializers are defined in `thinc/initializers.py` and registered under the `registry.initializers` sub-registry. The table below uses `fan_in = shape[1]` and `fan_out = shape[0]`.

| Function | Registry Name | Distribution | Scale Formula |
|---|---|---|---|
| `glorot_uniform_init` | `glorot_uniform_init.v1` | Uniform `[-s, s]` | `s = sqrt(6 / (fan_in + fan_out))` |
| `glorot_normal_init` | `glorot_normal_init.v1` | Normal `N(0, s)` | `s = sqrt(2 / (fan_in + fan_out))` |
| `he_uniform_init` | `he_uniform_init.v1` | Uniform `[-s, s]` | `s = sqrt(6 / fan_in)` |
| `he_normal_init` | `he_normal_init.v1` | Normal `N(0, s)` | `s = sqrt(2 / fan_in)` |
| `lecun_uniform_init` | `lecun_uniform_init.v1` | Uniform `[-s, s]` | `s = sqrt(3 / fan_in)` |
| `lecun_normal_init` | `lecun_normal_init.v1` | Normal `N(0, s)` | `s = sqrt(1 / fan_in)` |
| `zero_init` | `zero_init.v1` | All zeros | — |
| `uniform_init` | `uniform_init.v1` | Uniform `[lo, hi]` | `lo=-0.1`, `hi=0.1` (configurable) |
| `normal_init` | `normal_init.v1` | Normal `N(0, mean)` | `mean=0` (configurable) |

Sources: `thinc/initializers.py`

### Glorot / Xavier Initializers

The Glorot initializers scale weights based on both `fan_in` and `fan_out`, making them suitable for layers where the variance should be preserved across both forward and backward passes. Typically used with `tanh` or sigmoid activations.

[thinc/initializers.py:38-75]()

### He Initializers

He initializers scale only by `fan_in`, with a larger constant factor. They are designed for layers with ReLU-family activations, where half the neurons are zeroed out.

[thinc/initializers.py:28-55]()

### LeCun Initializers

LeCun initializers scale by `fan_in` with a smaller constant. They are the original "efficient backprop" initialization and work well for SELU activations.

[thinc/initializers.py:18-65]()

### zero\_init

Returns a zero-filled array via `ops.alloc_f(shape)`. Typically used for bias vectors (`init_b`).

[thinc/initializers.py:78-84]()

### uniform\_init

Draws from a uniform distribution over `[lo, hi]`. The bounds are configurable parameters, defaulting to `lo=-0.1` and `hi=0.1`.

[thinc/initializers.py:87-98]()

### normal\_init

Draws from a normal distribution with standard deviation equal to `mean`. Note the parameter name `mean` is used as the `scale` argument to `numpy.random.normal`, so it actually controls the spread, not the center (the center is always 0).

[thinc/initializers.py:101-110]()

---

## Registry Integration

**Diagram: Registry Pattern for Initializers**

```mermaid
flowchart LR
    subgraph "thinc/initializers.py"
        f1["glorot_uniform_init(ops, shape)"]
        f2["he_normal_init(ops, shape)"]
        f3["zero_init(ops, shape)"]
        f4["uniform_init(ops, shape, lo, hi)"]
        f5["normal_init(ops, shape, mean)"]
        c1["configure_glorot_uniform_init()\nreturns partial(glorot_uniform_init)"]
        c2["configure_he_normal_init()\nreturns partial(he_normal_init)"]
        c3["configure_zero_init()\nreturns partial(zero_init)"]
        c4["configure_uniform_init(lo, hi)\nreturns partial(uniform_init, lo=lo, hi=hi)"]
        c5["configure_normal_init(mean)\nreturns partial(normal_init, mean=mean)"]
    end

    subgraph "registry.initializers"
        r1["glorot_uniform_init.v1"]
        r2["he_normal_init.v1"]
        r3["zero_init.v1"]
        r4["uniform_init.v1"]
        r5["normal_init.v1"]
    end

    c1 -- "@registry.initializers" --> r1
    c2 -- "@registry.initializers" --> r2
    c3 -- "@registry.initializers" --> r3
    c4 -- "@registry.initializers" --> r4
    c5 -- "@registry.initializers" --> r5

    c1 --> f1
    c2 --> f2
    c3 --> f3
    c4 --> f4
    c5 --> f5
```

Each `configure_*` factory function is decorated with `@registry.initializers("name.v1")` and returns a `partial` of the underlying initializer. The `partial` pre-binds any hyperparameters (such as `lo`, `hi`, or `mean`) while leaving `ops` and `shape` as positional arguments to be supplied by the layer at initialization time.

[thinc/initializers.py:23-110]()

Sources: `thinc/initializers.py`, `thinc/tests/test_initializers.py`

---

## Using Initializers from Config

Initializers can be referenced by name from config files using the `@initializers` key. Below is an example of specifying a `Linear` layer with a custom weight initializer:

```toml
[model]
@layers = "Linear.v1"
nO = 128
nI = 64

[model.init_W]
@initializers = "glorot_uniform_init.v1"

[model.init_b]
@initializers = "zero_init.v1"
```

For an initializer with configurable parameters:

```toml
[model.init_W]
@initializers = "uniform_init.v1"
lo = -0.05
hi = 0.05
```

The config system resolves the entry under `@initializers` by calling the registered factory function with the supplied kwargs. The factory returns a `partial` of the initializer, which the layer's init callback later calls with `(ops, shape)`.

[thinc/tests/test_initializers.py:24-38]()

Sources: `thinc/tests/test_initializers.py`, `thinc/initializers.py`

---

## Implementation Notes

**Backend neutrality.** All statistical draws use `numpy.random` directly, regardless of the active backend. The comment in the source makes this explicit: the backend is not allowed to affect the random number generation. After sampling, the array is transferred to the correct device using `ops.asarray_f()`. This means results are reproducible across CPU and GPU backends, given the same NumPy random state.

[thinc/initializers.py:14-16]()

**Shape convention.** For 2D weight matrices, the scale formulas treat `shape[0]` as `fan_out` and `shape[1]` as `fan_in`. This is consistent with weight matrices stored in row-major order where each row corresponds to an output unit.

**`zero_init` uses `ops.alloc_f`.** Unlike the other initializers that go through `numpy` and then `ops.asarray_f`, `zero_init` calls `ops.alloc_f(shape)` directly, which allocates a zero array natively on the backend device.

[thinc/initializers.py:78-79]()

**`partial` wrapper.** The `partial` used throughout `thinc/initializers.py` is imported from `thinc.util`, not the standard library. It behaves similarly but is compatible with thinc's type annotations.

[thinc/initializers.py:8]()

Sources: `thinc/initializers.py`

---

# Page: Learning Rate Schedules

# Learning Rate Schedules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [thinc/about.py](thinc/about.py)
- [thinc/compat.py](thinc/compat.py)
- [thinc/config.py](thinc/config.py)
- [thinc/optimizers.py](thinc/optimizers.py)
- [thinc/tests/test_config.py](thinc/tests/test_config.py)

</details>



This page covers the schedule generators in `thinc/rates.py` that are registered under `registry.schedules`, and explains how they integrate with the `Optimizer` class through the `FloatOrSeq` mechanism. For documentation of the `Optimizer` class itself (Adam, RAdam, SGD) and their hyperparameters, see [7.1](#7.1). For the registry system that maps schedule names to factory functions, see [5.1](#5.1).

---

## How Schedules Integrate with the Optimizer

The `Optimizer` class in [thinc/optimizers.py]() accepts any hyperparameter (not just `learn_rate`) as either a plain float or a sequence. This is expressed by the `FloatOrSeq` type alias:

```
FloatOrSeq = Union[float, List[float], Generator]
```

[thinc/optimizers.py:10]()

When an `Optimizer` is constructed, every hyperparameter is handled by `_set_attr_or_schedule`. If the value is a plain number, it is stored as a scalar attribute. If it is a `list` or generator, it is stored in `self.schedules` under the attribute name, and the first value is immediately consumed to initialize the scalar attribute.

[thinc/optimizers.py:188-199]()

Each training step, the caller should invoke `step_schedules()` to advance all active generators by one position:

[thinc/optimizers.py:201-207]()

If a generator is exhausted, `step_schedules()` leaves the attribute at its last value rather than raising an error.

**Flow diagram: schedule consumption lifecycle**

```mermaid
sequenceDiagram
    participant "Caller" as caller
    participant "Optimizer.__init__" as init
    participant "_set_attr_or_schedule" as setter
    participant "schedules dict" as sched
    participant "step_schedules()" as step

    caller->>"Optimizer.__init__": "learn_rate=warmup_linear(...)"
    "Optimizer.__init__"->>setter: "_set_attr_or_schedule('learn_rate', generator)"
    setter->>sched: "schedules['learn_rate'] = generator"
    setter->>"Optimizer.__init__": "self.learn_rate = next(generator)"
    Note over caller: "Training loop"
    caller->>step: "optimizer.step_schedules()"
    step->>sched: "next(schedules['learn_rate'])"
    step->>"Optimizer.__init__": "self.learn_rate = new_value"
```

Sources: [thinc/optimizers.py:10](), [thinc/optimizers.py:188-207]()

---

## Registry Registration

All schedule factory functions are registered in `registry.schedules`, which is a `catalogue` registry defined in:

[thinc/config.py:11]()

```
schedules: Decorator = catalogue.create("thinc", "schedules", entry_points=True)
```

This means:
- Functions are registered with `@registry.schedules("name.vN")`.
- Third-party packages can register custom schedules via Python entry points under the group `thinc_schedules`.
- Schedules can be referenced by name in TOML config files (see below).

The schedule factory functions live in `thinc/rates.py` and are all re-exported through `thinc.api`.

**Diagram: schedules registry wiring**

```mermaid
graph TD
    ratesfile["thinc/rates.py\n(schedule factory functions)"]
    configfile["thinc/config.py\nregistry.schedules"]
    optimizerfile["thinc/optimizers.py\nOptimizer._set_attr_or_schedule"]
    apifile["thinc/api.py\n(re-exports)"]
    user["User / Config file"]

    ratesfile -- "@registry.schedules('name.vN')" --> configfile
    configfile -- "FloatOrSeq argument" --> optimizerfile
    ratesfile --> apifile
    user -- "registry.resolve()" --> configfile
    user --> apifile
```

Sources: [thinc/config.py:11](), [thinc/optimizers.py:188-199]()

---

## Available Schedules

All schedules are registered under versioned names and return a `Generator` (an infinite or finite iterator of `float` values). The table below summarizes the built-in schedules from `thinc/rates.py`:

| Registered name | Factory function | Key parameters | Shape |
|---|---|---|---|
| `compounding.v1` | `compounding` | `start`, `stop`, `compound` | Grows or shrinks multiplicatively per step |
| `decaying.v1` | `decaying` | `base_rate`, `decay`, `t` | Decays as `base_rate / (1 + decay * t)` |
| `warmup_linear.v1` | `warmup_linear` | `initial_rate`, `warmup_steps`, `total_steps` | Linear warmup then linear decay to zero |
| `slanted_triangular.v1` | `slanted_triangular` | `max_rate`, `num_steps`, `cut_frac`, `ratio`, `decay` | Short steep warmup, long gradual decay |
| `cyclic_triangular.v1` | `cyclic_triangular` | `min_lr`, `max_lr`, `period` | Oscillates between min and max over a fixed period |
| `constant.v1` | `constant` | `rate` | Emits `rate` on every step (no change) |
| `constant_then.v1` | `constant_then` | `rate`, `steps`, `schedule` | Holds `rate` for N steps, then delegates to another schedule |

> **Note:** `entry_points=True` on the registry means third-party packages may add additional schedules that will appear alongside these built-ins.

---

## Schedule Behavior Diagrams

**`warmup_linear.v1` — shape over steps**

```mermaid
xychart-beta
    title "warmup_linear: rate over steps"
    x-axis ["0", "warmup_steps", "total_steps"]
    y-axis "learning rate" 0 --> 1
    line [0, 1, 0]
```

**`slanted_triangular.v1` — short warmup, long decay**

```mermaid
xychart-beta
    title "slanted_triangular: rate over steps"
    x-axis ["0", "cut_frac*num_steps", "num_steps"]
    y-axis "learning rate" 0 --> 1
    line [0, 1, 0.07]
```

**`cyclic_triangular.v1` — oscillating between min and max**

```mermaid
xychart-beta
    title "cyclic_triangular: rate over steps"
    x-axis ["0", "period/2", "period", "3*period/2", "2*period"]
    y-axis "learning rate" 0 --> 1
    line [0, 1, 0, 1, 0]
```

---

## Applying Schedules via Config Files

Schedules are most commonly applied through `thinc`'s TOML-style config system. A schedule is nested inside the optimizer block using the `@schedules` key, which is resolved and passed as the `learn_rate` argument. The same pattern works for any `FloatOrSeq` parameter (`beta1`, `beta2`, `grad_clip`, etc.).

```toml
[optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9
beta2 = 0.999
use_averages = true

[optimizer.learn_rate]
@schedules = "warmup_linear.v1"
initial_rate = 0.001
warmup_steps = 10000
total_steps = 100000
```

This config pattern is exercised in the test suite:

[thinc/tests/test_config.py:76-88]()

When `registry.resolve()` processes this config block, it calls `warmup_linear(initial_rate=0.001, warmup_steps=10000, total_steps=100000)` and passes the resulting generator as the `learn_rate` argument to `Adam.v1`.

---

## Applying Schedules Directly in Python

Schedules can also be constructed directly and passed to any optimizer:

```python
# Direct constructor usage (no config file)
from thinc.api import Adam, warmup_linear

schedule = warmup_linear(0.001, warmup_steps=500, total_steps=5000)
optimizer = Adam(learn_rate=schedule)

# Training loop
for batch in batches:
    model.finish_update(optimizer)
    optimizer.step_schedules()  # advance all active generators by one step
```

The `step_schedules()` call must happen once per update to advance each registered generator. Missing a call leaves the current value unchanged for that step.

---

## Composing Schedules with `constant_then`

`constant_then.v1` enables composing two schedules: hold a fixed rate for a number of steps, then hand off to an arbitrary second schedule. This is useful when combined with another generator:

```toml
[optimizer.learn_rate]
@schedules = "constant_then.v1"
rate = 0.005
steps = 1000

[optimizer.learn_rate.schedule]
@schedules = "decaying.v1"
base_rate = 0.005
decay = 0.01
t = 0
```

---

## Type Contract for Custom Schedules

Any Python generator (or object implementing `__next__`) can serve as a schedule. The minimum contract is:

- Must be accepted by `iter()` or already be an iterator (i.e., has `__next__`).
- Must yield `float` values.
- When exhausted, `step_schedules()` silently retains the last value — so finite sequences are allowed.

A custom schedule can be registered for use in config files:

```python
@registry.schedules("my_schedule.v1")
def my_schedule(base_rate: float, repeat: int):
    return iter(repeat * [base_rate])
```

[thinc/tests/test_config.py:164-188]()

The registered function is called with keyword arguments from the config block and must return a `Generator` or `List[float]`.

Sources: [thinc/optimizers.py:188-207](), [thinc/config.py:11](), [thinc/tests/test_config.py:164-188]()

---

# Page: External Framework Integration

# External Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/_cupy_allocators.py](thinc/backends/_cupy_allocators.py)
- [thinc/layers/mxnetwrapper.py](thinc/layers/mxnetwrapper.py)
- [thinc/layers/pytorchwrapper.py](thinc/layers/pytorchwrapper.py)
- [thinc/layers/tensorflowwrapper.py](thinc/layers/tensorflowwrapper.py)
- [thinc/shims/mxnet.py](thinc/shims/mxnet.py)
- [thinc/shims/pytorch.py](thinc/shims/pytorch.py)
- [thinc/shims/pytorch_grad_scaler.py](thinc/shims/pytorch_grad_scaler.py)
- [thinc/shims/shim.py](thinc/shims/shim.py)
- [thinc/shims/tensorflow.py](thinc/shims/tensorflow.py)
- [thinc/tests/layers/test_mxnet_wrapper.py](thinc/tests/layers/test_mxnet_wrapper.py)
- [thinc/tests/layers/test_pytorch_wrapper.py](thinc/tests/layers/test_pytorch_wrapper.py)
- [thinc/tests/layers/test_tensorflow_wrapper.py](thinc/tests/layers/test_tensorflow_wrapper.py)
- [thinc/tests/shims/__init__.py](thinc/tests/shims/__init__.py)
- [thinc/tests/shims/test_pytorch_grad_scaler.py](thinc/tests/shims/test_pytorch_grad_scaler.py)

</details>



This page describes the design pattern thinc uses to wrap models from external deep learning frameworks—PyTorch, TensorFlow (Keras), and MXNet—so they participate in the standard thinc `Model` lifecycle. The two-layer structure (a **Shim** class and a **Wrapper** factory function) is explained here. For full per-framework details, see the child pages: PyTorch ([8.1](#8.1)), TensorFlow ([8.2](#8.2)), and MXNet ([8.3](#8.3)).

For general information about the `Model` class lifecycle, see [3.1](#3.1). For information about array type utilities used during conversion, see [9](#9).

---

## The Problem Being Solved

thinc's `Model` class manages parameter storage, gradient tracking, serialization, and device placement using its own abstractions. External frameworks (PyTorch, TensorFlow, MXNet) have their own parameter and gradient systems. Directly subclassing `Model` for each framework would duplicate a large amount of interface code and couple the core thinc API to each framework's internals.

Instead, thinc introduces the **Shim** pattern: a thin adapter object that speaks the thinc protocol on one side and the framework's native API on the other. A lightweight **Wrapper** factory function then constructs a standard `Model` instance that holds the shim as a member.

---

## The `Shim` Base Class

**File:** [thinc/shims/shim.py]()

`Shim` is an abstract base class that defines the protocol any framework adapter must implement. It is **not** a subclass of `Model`.

### Required interface

| Method | Signature | Purpose |
|---|---|---|
| `__call__` | `(inputs, is_train) -> (output, backprop_fn)` | Dispatch to `begin_update` or `predict` |
| `predict` | `(fwd_args) -> output` | Inference-only forward pass |
| `begin_update` | `(fwd_args) -> (output, backprop_fn)` | Training forward pass, returns backprop callback |
| `finish_update` | `(optimizer)` | Apply accumulated gradients via thinc `Optimizer` |
| `to_device` | `(device_type, device_id)` | Move wrapped model to CPU or GPU |
| `to_bytes` | `() -> bytes` | Serialize the wrapped model's state |
| `from_bytes` | `(bytes_data) -> Shim` | Deserialize into this shim |

### Default implementations

| Method | Default behavior |
|---|---|
| `use_params(params)` | Context manager; base implementation is a no-op |
| `copy()` | `copy.deepcopy(self)` |
| `to_disk(path)` | Calls `to_bytes()`, writes to file |
| `from_disk(path)` | Reads file, calls `from_bytes()` |

### Identity tracking

Each `Shim` instance is assigned a unique integer `id` at construction via a thread-safe class-level counter (`global_id`, `global_id_lock`). This id is used as part of the optimizer key when updating parameters, e.g. `(self.id, "parameter_name")`.

[thinc/shims/shim.py:1-75]()

---

## Two-Layer Architecture

The integration of any external framework requires two components working together:

**Diagram: Shim and Wrapper Architecture**

```mermaid
graph TD
    UserCode["User Code"]
    WrapperFn["Wrapper factory function\n(e.g. PyTorchWrapper)"]
    ThincModel["Model instance\n(standard thinc.model.Model)"]
    ShimInstance["Shim instance\n(e.g. PyTorchShim)\nstored in Model.shims[0]"]
    ExtModel["External model\n(e.g. torch.nn.Module)\nstored in Shim._model"]
    ConvertInputs["convert_inputs attr\nxp array -> framework tensor"]
    ConvertOutputs["convert_outputs attr\nframework tensor -> xp array"]
    Optimizer["thinc Optimizer\nused in finish_update"]

    UserCode -->|"calls"| WrapperFn
    WrapperFn -->|"constructs"| ThincModel
    WrapperFn -->|"constructs"| ShimInstance
    ThincModel -->|"Model.shims[0]"| ShimInstance
    ShimInstance -->|"Shim._model"| ExtModel
    ThincModel -->|"Model.attrs"| ConvertInputs
    ThincModel -->|"Model.attrs"| ConvertOutputs
    ConvertInputs -->|"used in forward()"| ShimInstance
    ConvertOutputs -->|"used in forward()"| ShimInstance
    ShimInstance -->|"calls"| Optimizer
```

Sources: [thinc/shims/shim.py](), [thinc/layers/pytorchwrapper.py](), [thinc/layers/tensorflowwrapper.py](), [thinc/layers/mxnetwrapper.py]()

---

## Concrete Shim Implementations

All three concrete shims follow the same structural pattern, adapting to each framework's autograd system.

**Diagram: Shim class hierarchy and module locations**

```mermaid
graph TD
    Shim["Shim\nthinc/shims/shim.py"]
    PyTorchShim["PyTorchShim\nthinc/shims/pytorch.py"]
    TensorFlowShim["TensorFlowShim\nthinc/shims/tensorflow.py"]
    MXNetShim["MXNetShim\nthinc/shims/mxnet.py"]
    PyTorchGradScaler["PyTorchGradScaler\nthinc/shims/pytorch_grad_scaler.py"]

    Shim --> PyTorchShim
    Shim --> TensorFlowShim
    Shim --> MXNetShim
    PyTorchShim -->|"uses"| PyTorchGradScaler
```

Sources: [thinc/shims/shim.py](), [thinc/shims/pytorch.py](), [thinc/shims/tensorflow.py](), [thinc/shims/mxnet.py]()

| Shim class | Wrapped type | Autograd mechanism | Gradient apply |
|---|---|---|---|
| `PyTorchShim` | `torch.nn.Module` | `torch.autograd.backward` | `optimizer(key, param, grad)` per named parameter |
| `TensorFlowShim` | `tf.keras.Model` | `tf.GradientTape` | `optimizer(key, flat_params, flat_grads)` for all variables |
| `MXNetShim` | Gluon model | `mx.autograd.backward` | `optimizer(key, flat_params, flat_grads)` for all params |

---

## Wrapper Factory Functions

Each framework has a corresponding factory function in `thinc/layers/` that accepts the native model object and returns a standard `Model`. These are registered in `registry.layers` so they can be referenced from config files.

| Factory function | Registry name | File |
|---|---|---|
| `PyTorchWrapper` | `PyTorchWrapper.v1` | `thinc/layers/pytorchwrapper.py` |
| `PyTorchWrapper_v2` | `PyTorchWrapper.v2` | `thinc/layers/pytorchwrapper.py` |
| `PyTorchWrapper_v3` | `PyTorchWrapper.v3` | `thinc/layers/pytorchwrapper.py` |
| `TensorFlowWrapper` | — | `thinc/layers/tensorflowwrapper.py` |
| `MXNetWrapper` | `MXNetWrapper.v1` | `thinc/layers/mxnetwrapper.py` |

Each wrapper stores:
- The shim in `Model.shims[0]`
- `convert_inputs` and `convert_outputs` callables in `Model.attrs`

[thinc/layers/pytorchwrapper.py:39-76](), [thinc/layers/tensorflowwrapper.py:88-114](), [thinc/layers/mxnetwrapper.py:10-48]()

---

## The Forward Pass Pattern

All three wrapper forward functions follow the same protocol, defined by the `forward` function in each layer module:

**Diagram: Forward and backward data flow through a wrapper**

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant forward as "forward() in wrapper layer"
    participant convert_inputs as "convert_inputs()"
    participant shim as "Shim.__call__()"
    participant ext as "External Model"
    participant convert_outputs as "convert_outputs()"

    Caller->>forward: "X (xp array), is_train"
    forward->>convert_inputs: "model, X, is_train"
    convert_inputs-->>forward: "X_framework (ArgsKwargs), get_dX"
    forward->>shim: "X_framework, is_train"
    shim->>ext: "forward pass"
    ext-->>shim: "Y_framework"
    shim-->>forward: "Y_framework, backprop_fn"
    forward->>convert_outputs: "model, Y_framework, is_train"
    convert_outputs-->>forward: "Y (xp array), get_dY_framework"
    forward-->>Caller: "Y, backprop closure"

    Note over Caller,convert_outputs: "Backward pass (called later)"
    Caller->>forward: "backprop(dY)"
    forward->>convert_outputs: "get_dY_framework(dY)"
    convert_outputs-->>forward: "dY_framework"
    forward->>shim: "backprop_fn(dY_framework)"
    shim->>ext: "autograd backward"
    ext-->>shim: "dX_framework"
    shim-->>forward: "dX_framework (ArgsKwargs)"
    forward->>convert_inputs: "get_dX(dX_framework)"
    convert_inputs-->>forward: "dX (xp array)"
    forward-->>Caller: "dX"
```

Sources: [thinc/layers/pytorchwrapper.py:217-234](), [thinc/layers/tensorflowwrapper.py:117-136](), [thinc/layers/mxnetwrapper.py:51-68]()

### The `ArgsKwargs` contract

The shims expect inputs packaged as `ArgsKwargs` (see [3.2](#3.2)). The default `convert_inputs` functions handle four input shapes automatically:

| Input type | Converted to `ArgsKwargs` as |
|---|---|
| Single array | `ArgsKwargs(args=(array,), kwargs={})` |
| `list` or `tuple` | `ArgsKwargs(args=tuple(arrays), kwargs={})` |
| `dict` | `ArgsKwargs(args=(), kwargs=dict)` |
| `ArgsKwargs` | passed through unchanged |

The `ArgsKwargs` is unpacked directly into the external model's forward method as `model(*args, **kwargs)`.

[thinc/layers/pytorchwrapper.py:240-272](), [thinc/layers/tensorflowwrapper.py:145-174](), [thinc/layers/mxnetwrapper.py:74-105]()

---

## The `finish_update` Protocol

After backpropagation, the thinc training loop calls `model.finish_update(optimizer)` on the wrapper `Model`. The `Model` class delegates this call to each shim in `model.shims`. Inside the shim's `finish_update`, the parameters and gradients from the external framework are extracted, passed to the thinc `Optimizer`, and the updated parameters are written back.

**For `PyTorchShim`:** iterates `model.named_parameters()`, calls `optimizer((shim_id, name), param, grad)` per parameter, writes the result back via `xp2torch`. ([thinc/shims/pytorch.py:172-188]())

**For `TensorFlowShim`:** concatenates all trainable variable parameters and gradients into flat arrays, calls `optimizer((shim_id, "tensorflow-shim"), flat_params, flat_grads)`, then writes slices back to each variable. ([thinc/shims/tensorflow.py:133-162]())

**For `MXNetShim`:** same flat concatenation approach as TensorFlow, using `mxnet.current_context()` to gather parameters. ([thinc/shims/mxnet.py:61-84]())

---

## Serialization

The `Model` class treats shims differently from regular sublayers. Rather than msgpack-serializing shim state, it calls `shim.to_bytes()` / `shim.from_bytes()`.

| Shim | Serialization approach |
|---|---|
| `PyTorchShim` | `torch.save(model.state_dict(), BytesIO())`, wrapped in msgpack with config. Supports custom `serialize_model` / `deserialize_model` callbacks (v3). |
| `TensorFlowShim` | Attempts `model.save(h5py_file, save_format="h5")`; falls back to a catalogue-name + weights tuple for subclassed models. |
| `MXNetShim` | Uses `model.save_parameters(tempfile)`, reads bytes, wraps in msgpack. |

The default PyTorch serialize/deserialize functions are `default_serialize_torch_model` and `default_deserialize_torch_model` in [thinc/shims/pytorch.py:228-263]().

---

## GPU Memory Sharing

When both thinc's `CupyOps` backend and a framework are used together on GPU, they each maintain separate memory pools, which can cause out-of-memory errors. thinc solves this with custom CuPy allocators in [thinc/backends/_cupy_allocators.py]():

| Allocator function | Delegates allocation to |
|---|---|
| `cupy_pytorch_allocator` | PyTorch (`torch.zeros` on GPU) |
| `cupy_tensorflow_allocator` | TensorFlow (`tensorflow.zeros`, converted via dlpack) |

`PyTorchShim.__init__` automatically activates `cupy_pytorch_allocator` via `set_gpu_allocator("pytorch")` when both CuPy and PyTorch are detected. [thinc/shims/pytorch.py:85-91]()

---

## `use_params` Context Manager

Each shim implements `use_params(params)`, which temporarily swaps in a different set of parameters (typically optimizer averages) during the context, then restores the originals:

- `PyTorchShim.use_params`: loads a filtered subset of `params` dict into `model.state_dict()`, restores on exit. [thinc/shims/pytorch.py:190-203]()
- `TensorFlowShim.use_params`: uses `layer.set_weights()` / `_create_state_dict()`. [thinc/shims/tensorflow.py:184-204]()
- `MXNetShim`: inherits the no-op from `Shim` base.

---

## Summary of Module Locations

| Component | Module |
|---|---|
| `Shim` base class | `thinc/shims/shim.py` |
| `PyTorchShim` | `thinc/shims/pytorch.py` |
| `PyTorchGradScaler` | `thinc/shims/pytorch_grad_scaler.py` |
| `TensorFlowShim` | `thinc/shims/tensorflow.py` |
| `MXNetShim` | `thinc/shims/mxnet.py` |
| `PyTorchWrapper` / `PyTorchWrapper_v2` / `PyTorchWrapper_v3` | `thinc/layers/pytorchwrapper.py` |
| `TensorFlowWrapper` / `keras_subclass` | `thinc/layers/tensorflowwrapper.py` |
| `MXNetWrapper` | `thinc/layers/mxnetwrapper.py` |
| CuPy memory allocators | `thinc/backends/_cupy_allocators.py` |
| Framework availability flags | `thinc/compat.py` (see [2.3](#2.3)) |

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/_cupy_allocators.py](thinc/backends/_cupy_allocators.py)
- [thinc/layers/pytorchwrapper.py](thinc/layers/pytorchwrapper.py)
- [thinc/shims/pytorch.py](thinc/shims/pytorch.py)
- [thinc/shims/pytorch_grad_scaler.py](thinc/shims/pytorch_grad_scaler.py)
- [thinc/tests/layers/test_pytorch_wrapper.py](thinc/tests/layers/test_pytorch_wrapper.py)
- [thinc/tests/shims/__init__.py](thinc/tests/shims/__init__.py)
- [thinc/tests/shims/test_pytorch_grad_scaler.py](thinc/tests/shims/test_pytorch_grad_scaler.py)

</details>



This page covers the mechanism by which thinc wraps `torch.nn.Module` objects as standard thinc `Model` instances. It describes the `PyTorchWrapper` layer factory, the `PyTorchShim` bridge class, the `PyTorchGradScaler` for mixed-precision training, the data conversion protocol, and model serialization.

For the general Shim interface pattern that all external framework integrations follow, this page assumes familiarity with the `Model` class ([3.1](#3.1)). For TensorFlow and MXNet equivalents, see [8.2](#8.2) and [8.3](#8.3). For the utility functions (`xp2torch`, `torch2xp`) used throughout, see [9](#9).

---

## Architecture Overview

The integration spans two layers: a **layer factory** in `thinc/layers/pytorchwrapper.py` that creates a thinc `Model`, and a **shim** in `thinc/shims/pytorch.py` that holds the `torch.nn.Module` and handles the PyTorch-specific lifecycle.

**PyTorch Integration Component Map**

```mermaid
graph TD
    UserCode["User Code"]
    PyTorchWrapper["PyTorchWrapper / PyTorchWrapper_v2 / PyTorchWrapper_v3\nthinc/layers/pytorchwrapper.py"]
    Model["Model\n(name='pytorch', shims=[PyTorchShim])"]
    ForwardFn["forward()\nthinc/layers/pytorchwrapper.py"]
    ConvertIn["convert_inputs callable\n(default: convert_pytorch_default_inputs)"]
    ConvertOut["convert_outputs callable\n(default: convert_pytorch_default_outputs)"]
    PyTorchShim["PyTorchShim\nthinc/shims/pytorch.py"]
    TorchModule["torch.nn.Module\n(user-provided)"]
    GradScaler["PyTorchGradScaler\nthinc/shims/pytorch_grad_scaler.py"]
    CupyAllocator["cupy_pytorch_allocator\nthinc/backends/_cupy_allocators.py"]

    UserCode --> PyTorchWrapper
    PyTorchWrapper --> Model
    Model --> ForwardFn
    ForwardFn --> ConvertIn
    ForwardFn --> PyTorchShim
    ForwardFn --> ConvertOut
    PyTorchShim --> TorchModule
    PyTorchShim --> GradScaler
    PyTorchShim -.->|"GPU only"| CupyAllocator
```

Sources: [thinc/layers/pytorchwrapper.py:39-76](), [thinc/shims/pytorch.py:23-226](), [thinc/shims/pytorch_grad_scaler.py:1-182](), [thinc/backends/_cupy_allocators.py:25-46]()

---

## PyTorchWrapper: Layer Factory

`PyTorchWrapper` and its versioned variants are registered layer factory functions. They accept a `torch.nn.Module` and return a thinc `Model` with `name="pytorch"`, two `dims` (`nI`, `nO`), and a single shim entry (`model.shims[0]` is a `PyTorchShim`).

### Versions

| Registered Name | Function | New Parameters vs Previous |
|---|---|---|
| `PyTorchWrapper.v1` | `PyTorchWrapper` | `pytorch_model`, `convert_inputs`, `convert_outputs` |
| `PyTorchWrapper.v2` | `PyTorchWrapper_v2` | + `mixed_precision`, `grad_scaler`, `device` |
| `PyTorchWrapper.v3` | `PyTorchWrapper_v3` | + `serialize_model`, `deserialize_model` |
| `PyTorchRNNWrapper.v1` | `PyTorchRNNWrapper` | Calls `PyTorchWrapper` with RNN-specific converters |

Sources: [thinc/layers/pytorchwrapper.py:18-214]()

### Parameters

| Parameter | Type | Description |
|---|---|---|
| `pytorch_model` | `torch.nn.Module` | The module to wrap |
| `convert_inputs` | `Callable \| None` | Maps thinc input to `ArgsKwargs` of torch tensors; returns a backward callback |
| `convert_outputs` | `Callable \| None` | Maps torch output back to thinc arrays; returns a backward callback |
| `mixed_precision` | `bool` | Enable `torch.autocast` during forward pass (v2+) |
| `grad_scaler` | `PyTorchGradScaler \| None` | Custom gradient scaler instance (v2+) |
| `device` | `torch.device \| None` | Target device; defaults to active thinc ops device (v2+) |
| `serialize_model` | `Callable[[Module], bytes] \| None` | Custom serializer (v3+) |
| `deserialize_model` | `Callable[[Module, bytes, device], Module] \| None` | Custom deserializer (v3+) |

When `convert_inputs` or `convert_outputs` is `None`, the defaults `convert_pytorch_default_inputs` and `convert_pytorch_default_outputs` are used.

Sources: [thinc/layers/pytorchwrapper.py:39-214]()

---

## Forward Pass Data Flow

The `forward` function in `pytorchwrapper.py` is the thinc `Model`'s forward implementation. It follows a three-step conversion protocol:

**Forward Pass Sequence**

```mermaid
sequenceDiagram
    participant TC as "Thinc Model.begin_update"
    participant FWD as "forward() pytorchwrapper.py"
    participant CI as "convert_inputs()"
    participant SHIM as "PyTorchShim.__call__()"
    participant PT as "torch.nn.Module.forward()"
    participant CO as "convert_outputs()"

    TC->>FWD: "X (thinc arrays), is_train"
    FWD->>CI: "model, X, is_train"
    CI-->>FWD: "Xtorch (ArgsKwargs), get_dX"
    FWD->>SHIM: "Xtorch, is_train"
    SHIM->>PT: "*args, **kwargs from ArgsKwargs"
    PT-->>SHIM: "output tensor(s)"
    SHIM-->>FWD: "Ytorch, torch_backprop"
    FWD->>CO: "model, (X, Ytorch), is_train"
    CO-->>FWD: "Y (thinc arrays), get_dYtorch"
    FWD-->>TC: "Y, backprop callback"
```

The returned `backprop` callback chains the three reverse operations: `get_dYtorch(dY)` → `torch_backprop(dYtorch)` → `get_dX(dXtorch)`.

Sources: [thinc/layers/pytorchwrapper.py:217-234]()

---

## PyTorchShim

`PyTorchShim` in `thinc/shims/pytorch.py` is a subclass of `Shim`. It holds the `torch.nn.Module` under `self._model` and manages training-mode toggling, gradient computation, and parameter updates.

### Constructor Behaviour

[thinc/shims/pytorch.py:48-91]()

1. If `device` is `None`, `get_torch_default_device()` is called to determine the active device.
2. The module is moved to the device via `model.to(device)`.
3. A `PyTorchGradScaler` is created if not provided.
4. On GPU (`CupyOps` active), if no `"pytorch"` pool exists in `context_pools`, `set_gpu_allocator("pytorch")` is called and CuPy's default memory pool is freed to avoid OOM conflicts.

### `predict`

[thinc/shims/pytorch.py:107-121]()

Sets the module to `eval()` mode, calls it inside `torch.no_grad()` and (optionally) `torch.autocast`, then restores `train()` mode. Returns raw torch output without array conversion.

### `begin_update`

[thinc/shims/pytorch.py:123-170]()

Sets the module to `train()` mode and runs the forward pass under `torch.autocast` if `mixed_precision=True`. Returns the raw torch output and a `backprop` closure.

The `backprop` closure:
1. Scales incoming gradients via `PyTorchGradScaler.scale()`.
2. Calls `torch.autograd.backward()` with the scaled gradients.
3. Unscales all parameter and input gradients via `PyTorchGradScaler.unscale()`.
4. If overflow was detected (`found_inf`), zeros out all gradients.
5. Returns gradients extracted from `.grad` attributes of input tensors.

### `finish_update`

[thinc/shims/pytorch.py:172-188]()

Iterates over `self._model.named_parameters()`. For each parameter with a non-`None` `.grad`:
- If no overflow was detected, calls the thinc `Optimizer` with the key `(self.id, name)`, passing `torch2xp`-converted weight and gradient arrays.
- Writes the updated weight back via `xp2torch`.
- Zeros the `.grad` regardless of overflow.
- Calls `self._grad_scaler.update()` to adjust the scale factor.

### `use_params`

[thinc/shims/pytorch.py:190-203]()

A context manager that temporarily loads a parameter snapshot (keyed by `pytorch_{shim_id}_{param_name}`) into the module's state dict, then restores the original state dict on exit.

### `to_device`

[thinc/shims/pytorch.py:205-212]()

Calls `self._model.cpu()` or `self._model.cuda(device_id)` depending on `device_type`.

---

## Input/Output Conversion Functions

### Default Input Converter: `convert_pytorch_default_inputs`

[thinc/layers/pytorchwrapper.py:240-272]()

Accepts thinc inputs and produces an `ArgsKwargs` of torch tensors. The conversion uses `convert_recursive(is_xp_array, xp2torch_, X)` where `xp2torch_` sets `requires_grad=is_train` and places tensors on the shim's device. Input type handling:

| Input type | ArgsKwargs layout | Backward output |
|---|---|---|
| `ArgsKwargs` | Passed through directly | `dXtorch` as `ArgsKwargs` |
| `dict` | `args=(), kwargs=dict` | `dX.kwargs` |
| `tuple` or `list` | `args=tuple(items), kwargs={}` | `dX.args` |
| scalar/array | `args=(item,), kwargs={}` | `dX.args[0]` |

### Default Output Converter: `convert_pytorch_default_outputs`

[thinc/layers/pytorchwrapper.py:275-286]()

Converts torch output to xp arrays via `convert_recursive(is_torch_array, torch2xp, Ytorch)`. The backward callback wraps the incoming gradient in an `ArgsKwargs` with `args=((Ytorch,),)` and `kwargs={"grad_tensors": dYtorch}`, which is the format `torch.autograd.backward` expects.

### RNN Converters

`convert_rnn_inputs` and `convert_rnn_outputs` handle `Padded` sequences for the `PyTorchRNNWrapper`:

- `convert_rnn_inputs`: Extracts `Padded.data`, converts to torch tensor with `requires_grad=True`, returns `ArgsKwargs(args=(tensor, None), kwargs={})`.
- `convert_rnn_outputs`: Expects a `(Ytorch, _)` tuple from an RNN, wraps `Ytorch` into `Padded`, returns a backward that wraps `dYp.data` as a torch tensor.

Sources: [thinc/layers/pytorchwrapper.py:292-319]()

---

## Mixed-Precision Training: `PyTorchGradScaler`

`PyTorchGradScaler` in `thinc/shims/pytorch_grad_scaler.py` implements gradient scaling for FP16 mixed-precision training.

**Why gradient scaling is needed:** Half-precision (FP16) has a limited dynamic range. Small gradients underflow to zero. Scaling the gradients up before backprop and back down after prevents this, while overflow detection prevents corrupted updates.

**Placement in the shim:** Rather than scaling the loss (the typical pattern), the shim scales the incoming backpropagated gradients before passing them to `torch.autograd.backward`. This is equivalent by the chain rule and avoids requiring thinc layers to be aware of mixed precision.

### Constructor Parameters

| Parameter | Default | Description |
|---|---|---|
| `enabled` | `False` | Whether scaling is active |
| `init_scale` | `2**16` | Starting scale factor |
| `backoff_factor` | `0.5` | Scale multiplier on overflow |
| `growth_factor` | `2.0` | Scale multiplier on clean interval |
| `growth_interval` | `2000` | Steps without overflow before scaling up |

### Key Methods

| Method | Description |
|---|---|
| `scale(tensors)` | Multiply each tensor by the current scale; cache per-device |
| `unscale(tensors)` | Divide each tensor by scale in-place; detect `inf`/`nan` via `torch._amp_foreach_non_finite_check_and_unscale_` |
| `update()` | Adjust scale factor for next step; reset `found_inf` |
| `to_(device)` | Move internal state tensors to a device |
| `found_inf` (property) | Whether the last `unscale()` detected overflow |

Sources: [thinc/shims/pytorch_grad_scaler.py:7-181]()

---

## Serialization

**Default serialization** is handled by `default_serialize_torch_model` and `default_deserialize_torch_model` in `thinc/shims/pytorch.py`.

- `default_serialize_torch_model`: Saves `model.state_dict()` to a `BytesIO` buffer via `torch.save`.
- `default_deserialize_torch_model`: Loads state dict from bytes via `torch.load(..., map_location=device)` then calls `model.to(device)`.

`PyTorchShim.to_bytes` packages the config and model state bytes into a msgpack payload via `srsly.msgpack_dumps`. `PyTorchShim.from_bytes` reverses this using `srsly.msgpack_loads`.

`PyTorchWrapper_v3` allows replacing these defaults by supplying `serialize_model` and `deserialize_model` callables directly to the shim.

**Serialization Flow**

```mermaid
flowchart LR
    A["model.to_bytes()"]
    B["PyTorchShim.to_bytes()"]
    C["_serialize_model(self._model)\n→ default_serialize_torch_model"]
    D["torch.save(state_dict, BytesIO)"]
    E["srsly.msgpack_dumps({'config':..., 'state':...})"]

    A --> B --> C --> D
    B --> E

    F["model.from_bytes(bytes)"]
    G["PyTorchShim.from_bytes(bytes_data)"]
    H["srsly.msgpack_loads(bytes_data)"]
    I["_deserialize_model(model, state_bytes, device)\n→ default_deserialize_torch_model"]
    J["torch.load(BytesIO, map_location=device)"]

    F --> G --> H --> I --> J
```

Sources: [thinc/shims/pytorch.py:214-263]()

---

## CuPy Memory Allocator Integration

When both CuPy and PyTorch are active on the same GPU, each library maintains its own memory pool. Without coordination, one library may claim all GPU memory, causing OOM errors in the other.

`PyTorchShim.__init__` detects this scenario: if the current ops is `CupyOps` and no `"pytorch"` allocator pool exists yet, it calls `set_gpu_allocator("pytorch")` and frees CuPy's default memory pool.

The allocator itself is `cupy_pytorch_allocator` in `thinc/backends/_cupy_allocators.py`. It satisfies CuPy allocation requests by allocating a `torch.zeros` tensor on the correct device, then returning a `cupy.cuda.memory.UnownedMemory` pointer into that tensor's data. This means PyTorch's caching allocator manages all GPU memory.

Sources: [thinc/shims/pytorch.py:85-91](), [thinc/backends/_cupy_allocators.py:25-46]()

---

## Full Lifecycle Diagram

**PyTorchShim Training Step**

```mermaid
sequenceDiagram
    participant Trainer as "Training Loop"
    participant TModel as "Model (thinc)"
    participant Shim as "PyTorchShim"
    participant PTModel as "torch.nn.Module"
    participant Scaler as "PyTorchGradScaler"
    participant Opt as "Optimizer (thinc)"

    Trainer->>TModel: "begin_update(X)"
    TModel->>Shim: "begin_update(ArgsKwargs)"
    Shim->>PTModel: "forward(*args, **kwargs)"
    PTModel-->>Shim: "output tensors"
    Shim-->>TModel: "output, backprop_fn"
    TModel-->>Trainer: "Y, get_dX"

    Trainer->>TModel: "get_dX(dY)"
    TModel->>Shim: "backprop(dYtorch)"
    Shim->>Scaler: "scale(grad_tensors)"
    Shim->>PTModel: "torch.autograd.backward()"
    Shim->>Scaler: "unscale(all_grads)"
    Scaler-->>Shim: "found_inf"
    Shim-->>TModel: "dX (ArgsKwargs)"

    Trainer->>TModel: "finish_update(optimizer)"
    TModel->>Shim: "finish_update(optimizer)"
    Shim->>Opt: "optimizer((id, name), weights, grads)"
    Opt-->>Shim: "updated param, grad"
    Shim->>PTModel: "load updated weights"
    Shim->>Scaler: "update()"
```

Sources: [thinc/shims/pytorch.py:93-188](), [thinc/layers/pytorchwrapper.py:217-234]()

---

# Page: TensorFlow Integration

# TensorFlow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/layers/mxnetwrapper.py](thinc/layers/mxnetwrapper.py)
- [thinc/layers/tensorflowwrapper.py](thinc/layers/tensorflowwrapper.py)
- [thinc/shims/mxnet.py](thinc/shims/mxnet.py)
- [thinc/shims/shim.py](thinc/shims/shim.py)
- [thinc/shims/tensorflow.py](thinc/shims/tensorflow.py)
- [thinc/tests/layers/test_mxnet_wrapper.py](thinc/tests/layers/test_mxnet_wrapper.py)
- [thinc/tests/layers/test_tensorflow_wrapper.py](thinc/tests/layers/test_tensorflow_wrapper.py)

</details>



This page documents how thinc wraps TensorFlow/Keras models so they participate in the standard thinc training loop. It covers `TensorFlowWrapper`, `TensorFlowShim`, the `keras_subclass` decorator, `maybe_handshake_model`, and the `xp2tensorflow`/`tensorflow2xp` conversion utilities.

For the analogous PyTorch integration, see [8.1](#8.1). For MXNet, see [8.3](#8.3). For the base `Shim` interface that `TensorFlowShim` extends, see [8](#8).

---

## Architecture Overview

The TensorFlow integration is split across two layers: a **layer factory** (`TensorFlowWrapper`) that produces a standard thinc `Model`, and a **shim** (`TensorFlowShim`) that owns the Keras model object and handles all TensorFlow-specific operations.

**Component relationship diagram**

```mermaid
graph TD
    UserCode["User Code"]
    TFWrapper["TensorFlowWrapper()\nthinc/layers/tensorflowwrapper.py"]
    Model["Model\nthinc/model.py"]
    TFShim["TensorFlowShim\nthinc/shims/tensorflow.py"]
    Shim["Shim (base)\nthinc/shims/shim.py"]
    KerasModel["tf.keras.models.Model\n(user-supplied)"]
    GradTape["tf.GradientTape\n(backprop)"]
    ConvIn["_convert_inputs()\nthinc/layers/tensorflowwrapper.py"]
    ConvOut["_convert_outputs()\nthinc/layers/tensorflowwrapper.py"]
    Handshake["maybe_handshake_model()\nthinc/shims/tensorflow.py"]

    UserCode --> TFWrapper
    TFWrapper --> Handshake
    Handshake --> KerasModel
    TFWrapper --> Model
    Model --> TFShim
    TFShim --> Shim
    TFShim --> KerasModel
    TFShim --> GradTape
    Model --> ConvIn
    Model --> ConvOut
```

Sources: [thinc/layers/tensorflowwrapper.py:88-114](), [thinc/shims/tensorflow.py:63-132](), [thinc/shims/shim.py:8-74]()

---

## TensorFlowWrapper

`TensorFlowWrapper` is the public entry point, defined in [thinc/layers/tensorflowwrapper.py:88-114](). It accepts a `tf.keras.models.Model` and returns a thinc `Model` instance.

### Function Signature

| Parameter | Type | Default | Description |
|---|---|---|---|
| `tensorflow_model` | `tf.keras.models.Model` | required | The Keras model to wrap |
| `convert_inputs` | `Callable` or `None` | `None` | Custom input conversion function; defaults to `_convert_inputs` |
| `convert_outputs` | `Callable` or `None` | `None` | Custom output conversion function; defaults to `_convert_outputs` |
| `optimizer` | Any or `None` | `None` | Optional TF optimizer passed through to the shim |
| `model_class` | `Type[Model]` | `Model` | Allows substituting a `Model` subclass |
| `model_name` | `str` | `"tensorflow"` | Sets `model.name` |

**Validation:** `TensorFlowWrapper` raises `ValueError` if the supplied object is not an instance of `tf.keras.models.Model`. It calls `maybe_handshake_model` on the model before wrapping.

**What it returns:** A `Model` instance whose `shims[0]` is a `TensorFlowShim`, and whose `attrs` contains `convert_inputs` and `convert_outputs` callables.

Sources: [thinc/layers/tensorflowwrapper.py:88-114](), [thinc/tests/layers/test_tensorflow_wrapper.py:86-93]()

---

## TensorFlowShim

`TensorFlowShim` [thinc/shims/tensorflow.py:63-278]() extends `Shim` and is the object that directly owns and operates the Keras model. The thinc `Model` class treats shims as opaque sub-components and delegates serialization, device transfer, and parameter updates to them.

### Key Attributes

| Attribute | Type | Description |
|---|---|---|
| `_model` | `tf.keras.models.Model` | The wrapped Keras model |
| `gradients` | `Optional[List[tf.Tensor]]` | Accumulated gradients between `begin_update` calls; `None` before first backprop or after `finish_update` |
| `id` | `int` | Inherited from `Shim`; unique integer used as optimizer key |

---

## Forward Pass

**Data flow diagram: forward and backward**

```mermaid
sequenceDiagram
    participant UC as "User Code"
    participant M as "Model.forward()\ntensorflowwrapper.py"
    participant CI as "_convert_inputs()"
    participant SH as "TensorFlowShim"
    participant GT as "tf.GradientTape"
    participant KM as "tf.keras.Model"
    participant CO as "_convert_outputs()"

    UC->>M: "X (numpy/xp array)"
    M->>CI: "X"
    CI-->>M: "X_tensorflow (ArgsKwargs of tf.Tensor), get_dX"
    M->>SH: "X_tensorflow, is_train=True"
    SH->>GT: "tape.__enter__(); tape.watch(X.args)"
    SH->>KM: "model(*X.args, **X.kwargs)"
    KM-->>SH: "output (tf.Tensor)"
    SH-->>M: "output, backprop_fn"
    M->>CO: "output"
    CO-->>M: "Y (numpy array), get_dY_tensorflow"
    M-->>UC: "Y, backprop closure"

    UC->>M: "backprop(dY)"
    M->>CO: "get_dY_tensorflow(dY)"
    CO-->>M: "dY_tensorflow"
    M->>SH: "backprop_fn(dY_tensorflow)"
    SH->>GT: "tape.__exit__(); tape.gradient(...)"
    GT-->>SH: "gradients for inputs + trainable_variables"
    SH-->>M: "dX_tensorflow (ArgsKwargs)"
    M->>CI: "get_dX(dX_tensorflow)"
    CI-->>M: "dX (numpy)"
    M-->>UC: "dX"
```

Sources: [thinc/layers/tensorflowwrapper.py:117-136](), [thinc/shims/tensorflow.py:99-131]()

### `TensorFlowShim.begin_update`

[thinc/shims/tensorflow.py:99-131]()

- Opens a `tf.GradientTape` context and calls `tape.watch(X.args)` to track input tensors.
- Calls `self._model(*X.args, **X.kwargs)` inside the tape.
- Returns `(output, backprop)` where `backprop` is a closure.
- **Inside `backprop`:**
  - Exits the tape.
  - Computes `tape.gradient(output, wrt_tensors, output_gradients=d_output)` where `wrt_tensors` covers both the input and all `trainable_variables`.
  - Splits the resulting gradient list into input gradients (`dX`) and parameter gradients (`opt_grads`).
  - **Gradient accumulation:** if `self.gradients` is already set (from a previous call), adds new gradients with `assign_add`. Otherwise, creates new `tf.Variable` objects from the gradients.
  - Returns `dX` as an `ArgsKwargs`.

### `TensorFlowShim.predict`

[thinc/shims/tensorflow.py:92-97]()

Sets `tf.keras.backend.learning_phase()` to `0` (inference mode) before calling the model, and restores the old phase afterward.

---

## Gradient Accumulation and Parameter Updates

### `finish_update`

[thinc/shims/tensorflow.py:133-162]()

Applies accumulated gradients through the thinc optimizer. The sequence is:

1. Flattens all trainable parameter arrays and their gradients into 1-D numpy vectors.
2. Concatenates them into a single flat array.
3. Calls `optimizer((self.id, "tensorflow-shim"), flat_params, flat_grads)` to get updated `flat_params`.
4. Slices `flat_params` back into per-variable shapes and calls `variable.assign(param)` on each `tf.Variable`.
5. Sets `self.gradients = None`.

> **Note:** `finish_update` raises `ValueError` if called before any `begin_update`/backprop has been performed (i.e., `self.gradients is None`).

Sources: [thinc/shims/tensorflow.py:133-162]()

---

## Input and Output Conversion

The conversion functions translate between numpy/xp arrays (thinc's native format) and `tf.Tensor` objects.

### `xp2tensorflow` and `tensorflow2xp`

These are general utilities from `thinc/util.py`, imported in [thinc/layers/tensorflowwrapper.py:10-17](). `xp2tensorflow` wraps an array as a `tf.Tensor`, optionally with gradient tracking. `tensorflow2xp` returns it as a numpy array.

### Default conversion functions

| Function | Direction | Logic |
|---|---|---|
| `_convert_inputs` | xp → tf | Recursively converts all xp arrays in the input using `convert_recursive(is_xp_array, xp2tensorflow_, X)` |
| `_convert_outputs` | tf → xp | Recursively converts all tf tensors in the output using `convert_recursive(is_tensorflow_array, tensorflow2xp, Ytf)` |

Both functions also return a **reverse conversion callback** used in the backward pass.

**Input type dispatch in `_convert_inputs`:**

```
ArgsKwargs  → passes through as-is (ArgsKwargs of tf.Tensor)
dict        → ArgsKwargs(args=(), kwargs=converted)
tuple/list  → ArgsKwargs(args=converted, kwargs={})
scalar/ndarray → ArgsKwargs(args=(converted,), kwargs={})
```

This means `TensorFlowWrapper` accepts a wide variety of input formats: single arrays, lists, tuples, dicts, or `ArgsKwargs`.

Sources: [thinc/layers/tensorflowwrapper.py:145-183](), [thinc/tests/layers/test_tensorflow_wrapper.py:378-397]()

---

## Keras Subclass Model Support

TensorFlow's `tf.keras.Sequential` and functional API models support `get_config()` and are straightforwardly serializable. **Keras subclassed models** (`class MyModel(tf.keras.Model)`) do not implement `get_config()`, which breaks thinc's serialization path.

The `keras_subclass` decorator solves this.

### `keras_subclass` Decorator

Defined in [thinc/layers/tensorflowwrapper.py:26-85]().

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `name` | `str` | Unique registry name for this model class (e.g. `"foo.v1"`) |
| `X` | array | Sample input for the forward pass during re-initialization |
| `Y` | array | Sample target for compile/build steps |
| `input_shape` | `Tuple[int, ...]` | Shape passed to `model.build()` |
| `compile_args` | `dict` or `None` | Arguments for `model.compile()`. Defaults to `{"optimizer": "adam", "loss": "mse"}` |

**What it does to the decorated class:**

1. Adds class properties: `catalogue_name`, `eg_shape`, `eg_compile`, `eg_x`, `eg_y`.
2. Registers a factory function under `name` in the `keras_model_fns` catalogue ([thinc/shims/tensorflow.py:18]()).
3. Replaces `__init__` to capture and validate constructor args/kwargs as a JSON-serializable `ArgsKwargs`, stored as `self.eg_args`.

If constructor arguments are not JSON-serializable, `__init__` raises `ValueError` immediately.

Sources: [thinc/layers/tensorflowwrapper.py:26-85](), [thinc/tests/layers/test_tensorflow_wrapper.py:162-297]()

---

## Initialization Sequence: `maybe_handshake_model`

[thinc/shims/tensorflow.py:21-60]()

Called by `TensorFlowWrapper` before creating the shim. Handles the Keras subclass model bootstrapping problem: subclassed models do not create their layers and weights until the first call, so `set_weights` would fail on a freshly instantiated model.

```mermaid
flowchart TD
    A["maybe_handshake_model(keras_model)"]
    B{"keras_model.get_config()\nsucceeds?"}
    C["Return model as-is\n(Sequential / Functional API)"]
    D{"Has catalogue_name,\neg_x, eg_y, eg_shape?"}
    E["Raise ValueError\n(undecorated subclass)"]
    F["Determine device\n(CPU or GPU)"]
    G["model.compile(**eg_compile)"]
    H["model.build(eg_shape)"]
    I["model.predict(eg_x)"]
    J["model.make_train_function()"]
    K["Return initialized model"]

    A --> B
    B -- "yes" --> C
    B -- "no" --> D
    D -- "no" --> E
    D -- "yes" --> F
    F --> G --> H --> I --> J --> K
```

Sources: [thinc/shims/tensorflow.py:21-60]()

---

## Serialization

### `to_bytes` / `from_bytes`

[thinc/shims/tensorflow.py:233-277]()

`TensorFlowShim` uses two different serialization strategies depending on the model type:

| Model type | `to_bytes` output | `from_bytes` input |
|---|---|---|
| Sequential / Functional | Raw bytes (HDF5 via `h5py`) written with `model.save(f, save_format="h5")` | Raw bytes; `tf.keras.models.load_model(f)` |
| Subclassed (with `@keras_subclass`) | `(catalogue_name, model.get_weights())` tuple | Recreates model via catalogue factory, calls `model.set_weights()` |

When deserializing a subclassed model, if `self._model` is `None`, `from_bytes` looks up the factory from `keras_model_fns` using `catalogue_name` and calls `maybe_handshake_model` on the newly created instance before applying weights.

If `eg_args` is present on the model (constructor args were captured), those are passed to the factory function.

### `to_disk` / `from_disk`

Inherited from `Shim` [thinc/shims/shim.py:58-68](). They delegate to `to_bytes`/`from_bytes`.

Sources: [thinc/shims/tensorflow.py:233-277](), [thinc/tests/layers/test_tensorflow_wrapper.py:322-343]()

---

## Model State and `use_params`

[thinc/shims/tensorflow.py:184-204]()

`use_params` is a context manager that temporarily substitutes model weights from an external params dict (typically `optimizer.averages`). It:

1. Extracts entries from `params` whose key starts with `f"tensorflow_{self.id}_"`.
2. Saves the current weights via `_create_state_dict()`.
3. Loads the external weights via `_load_weights_from_state_dict(state_dict)`.
4. Yields.
5. Restores the original weights on exit.

The internal helpers `_create_state_dict` and `_load_weights_from_state_dict` [thinc/shims/tensorflow.py:164-182]() operate on a `{weight_name: numpy_array}` dict, iterating over `model.layers` and `layer.weights`.

Sources: [thinc/shims/tensorflow.py:184-204](), [thinc/tests/layers/test_tensorflow_wrapper.py:346-363]()

---

## Device Transfer

[thinc/shims/tensorflow.py:225-231]()

`TensorFlowShim.to_device(device_type, device_id)` clones the model to the target device via `_clone_model()`:

1. Serializes the model to JSON config with `model.to_json()`.
2. Clears the Keras session with `tf.keras.backend.clear_session()`.
3. Reconstructs the model with `tf.keras.models.model_from_json()` inside a `tf.device(...)` context.
4. Reloads weights via `_load_weights_from_state_dict()`.

> **Note:** This path uses JSON config, so it only works for Sequential and Functional API models. Subclassed models must use a different strategy.

Sources: [thinc/shims/tensorflow.py:206-231]()

---

## `__str__` and Model Summary

[thinc/shims/tensorflow.py:77-84]()

`str(model.shims[0])` returns the Keras model summary as a string, captured by passing a collector function to `self._model.summary(print_fn=accumulate)`. This summary includes layer names, parameter counts (total, trainable, non-trainable).

Sources: [thinc/tests/layers/test_tensorflow_wrapper.py:309-317]()

---

## Complete Data Flow Summary

**Full training step data flow diagram**

```mermaid
flowchart LR
    subgraph "thinc domain"
        X["X\n(numpy / xp array)"]
        Y_out["Y\n(numpy / xp array)"]
        dY["dY\n(numpy / xp array)"]
        dX["dX\n(numpy / xp array)"]
        Opt["Optimizer.__call__()\nthinc/optimizers.py"]
    end

    subgraph "TensorFlowWrapper forward()\ntensorflowwrapper.py"
        ConvIn["_convert_inputs()"]
        ConvOut["_convert_outputs()"]
        FwdFn["forward()"]
    end

    subgraph "TensorFlowShim\nthinc/shims/tensorflow.py"
        BeginUpd["begin_update()"]
        GradTape["tf.GradientTape"]
        FinishUpd["finish_update()"]
        Grads["self.gradients\n(List[tf.Variable])"]
    end

    subgraph "Keras model"
        KM["tf.keras.Model.__call__()"]
    end

    X --> ConvIn
    ConvIn --> BeginUpd
    BeginUpd --> GradTape
    GradTape --> KM
    KM --> BeginUpd
    BeginUpd --> ConvOut
    ConvOut --> Y_out

    dY --> ConvOut
    ConvOut --> GradTape
    GradTape --> Grads
    GradTape --> ConvIn
    ConvIn --> dX

    Grads --> FinishUpd
    FinishUpd --> Opt
    Opt --> FinishUpd
    FinishUpd --> KM
```

Sources: [thinc/layers/tensorflowwrapper.py:117-183](), [thinc/shims/tensorflow.py:86-162]()

---

# Page: MXNet Integration

# MXNet Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/layers/mxnetwrapper.py](thinc/layers/mxnetwrapper.py)
- [thinc/layers/tensorflowwrapper.py](thinc/layers/tensorflowwrapper.py)
- [thinc/shims/mxnet.py](thinc/shims/mxnet.py)
- [thinc/shims/shim.py](thinc/shims/shim.py)
- [thinc/shims/tensorflow.py](thinc/shims/tensorflow.py)
- [thinc/tests/layers/test_mxnet_wrapper.py](thinc/tests/layers/test_mxnet_wrapper.py)
- [thinc/tests/layers/test_tensorflow_wrapper.py](thinc/tests/layers/test_tensorflow_wrapper.py)

</details>



This page covers thinc's MXNet integration: the `MXNetWrapper` layer factory, the `MXNetShim` bridge class, the array conversion utilities, and the forward/backward/serialization mechanics. This integration follows the same shim pattern used for PyTorch and TensorFlow — for those, see [PyTorch Integration](#8.1) and [TensorFlow Integration](#8.2). For the base `Shim` interface, see [External Framework Integration](#8). For availability detection (`has_mxnet`), see [Compatibility Layer](#2.3).

---

## Architecture Overview

The MXNet integration has two layers: a public-facing **layer factory** registered in thinc's registry, and an internal **shim** that mediates between thinc's training loop and MXNet's Gluon autograd system.

**Figure: MXNet integration component map**

```mermaid
graph TD
    UserCode["User Code"]
    MXNetWrapper["MXNetWrapper\nthinc/layers/mxnetwrapper.py\n@registry.layers(MXNetWrapper.v1)"]
    ModelInstance["Model instance\n(name=mxnet)"]
    MXNetShim["MXNetShim\nthinc/shims/mxnet.py"]
    Shim["Shim base class\nthinc/shims/shim.py"]
    GluonModel["mx.gluon.Block\n(user-provided)"]
    ConvertInputs["convert_mxnet_default_inputs\nthinc/layers/mxnetwrapper.py"]
    ConvertOutputs["convert_mxnet_default_outputs\nthinc/layers/mxnetwrapper.py"]
    xp2mxnet["xp2mxnet\nthinc/util.py"]
    mxnet2xp["mxnet2xp\nthinc/util.py"]
    Optimizer["thinc Optimizer\nthinc/optimizers.py"]

    UserCode --> MXNetWrapper
    MXNetWrapper --> ModelInstance
    ModelInstance -->|"shims[0]"| MXNetShim
    ModelInstance -->|"attrs[convert_inputs]"| ConvertInputs
    ModelInstance -->|"attrs[convert_outputs]"| ConvertOutputs
    MXNetShim --> Shim
    MXNetShim -->|"self._model"| GluonModel
    ConvertInputs --> xp2mxnet
    ConvertOutputs --> mxnet2xp
    MXNetShim -->|"finish_update"| Optimizer
```

Sources: [thinc/layers/mxnetwrapper.py:1-48](), [thinc/shims/mxnet.py:1-20](), [thinc/shims/shim.py:1-75]()

---

## `MXNetWrapper`: The Layer Factory

`MXNetWrapper` is registered as `MXNetWrapper.v1` in `registry.layers` and is the primary entry point for wrapping a Gluon model.

**Signature** ([thinc/layers/mxnetwrapper.py:10-48]()):

```
MXNetWrapper(
    mxnet_model,
    convert_inputs: Optional[Callable] = None,
    convert_outputs: Optional[Callable] = None,
    model_class: Type[Model] = Model,
    model_name: str = "mxnet",
) -> Model[Any, Any]
```

| Parameter | Purpose |
|---|---|
| `mxnet_model` | Any `mx.gluon.Block` (typically `mx.gluon.nn.Sequential` or a subclass). Must already be initialized with `.initialize()`. |
| `convert_inputs` | Maps thinc input arrays → `ArgsKwargs` of MXNet tensors. Defaults to `convert_mxnet_default_inputs`. |
| `convert_outputs` | Maps MXNet output tensors → thinc arrays. Defaults to `convert_mxnet_default_outputs`. |
| `model_class` | Allows substituting a `Model` subclass (e.g. for custom methods). |
| `model_name` | Sets `model.name`; defaults to `"mxnet"`. |

The returned `Model` stores:
- `shims=[MXNetShim(mxnet_model)]`
- `attrs={"convert_inputs": ..., "convert_outputs": ...}`

Sources: [thinc/layers/mxnetwrapper.py:10-48]()

---

## Forward and Backward Pass

**Figure: Data flow through a wrapped MXNet model**

```mermaid
sequenceDiagram
    participant Caller as "Caller (model.__call__)"
    participant fwd as "forward()\nmxnetwrapper.py"
    participant ci as "convert_inputs"
    participant shim as "MXNetShim"
    participant gluon as "mx.gluon.Block"
    participant co as "convert_outputs"

    Caller->>fwd: "X (xp arrays), is_train"
    fwd->>ci: "model, X, is_train"
    ci-->>fwd: "Xmxnet (ArgsKwargs), get_dX"
    fwd->>shim: "Xmxnet, is_train"
    shim->>gluon: "*args, **kwargs"
    gluon-->>shim: "Ymxnet"
    shim-->>fwd: "Ymxnet, mxnet_backprop"
    fwd->>co: "model, (X, Ymxnet), is_train"
    co-->>fwd: "Y (xp arrays), get_dYmxnet"
    fwd-->>Caller: "Y, backprop()"
    Note over Caller,fwd: "--- backward pass ---"
    Caller->>fwd: "backprop(dY)"
    fwd->>co: "get_dYmxnet(dY)"
    co-->>fwd: "dYmxnet (ArgsKwargs)"
    fwd->>shim: "mxnet_backprop(dYmxnet)"
    shim->>gluon: "mx.autograd.backward()"
    gluon-->>shim: "input .grad attributes"
    shim-->>fwd: "dXmxnet (ArgsKwargs)"
    fwd->>ci: "get_dX(dXmxnet)"
    ci-->>fwd: "dX (xp arrays)"
    fwd-->>Caller: "dX"
```

The `forward` function in [thinc/layers/mxnetwrapper.py:51-68]() orchestrates this flow. The `backprop` closure is built during the forward pass and captures `mxnet_backprop`, `get_dYmxnet`, and `get_dX`.

---

## `MXNetShim`: The Autograd Bridge

`MXNetShim` ([thinc/shims/mxnet.py:20-124]()) extends `Shim` and wraps the interaction with MXNet's `mx.autograd` system.

### `predict`

[thinc/shims/mxnet.py:31-40]()

Runs the Gluon model in inference mode. Uses `mx.autograd.pause()` as a context manager and calls `mx.autograd.set_training(train_mode=False)` before the forward pass, restoring `train_mode=True` after.

### `begin_update`

[thinc/shims/mxnet.py:42-58]()

Runs the Gluon model in training mode. Calls `mx.autograd.set_recording(True)` to enable gradient tracking. Returns the output and a `backprop` closure.

The `backprop` closure ([thinc/shims/mxnet.py:52-58]()):
1. Sets `mx.autograd.set_recording(False)`
2. Calls `mx.autograd.backward(*grads.args, **grads.kwargs)` with the upstream gradient
3. Collects input gradients from each input tensor's `.grad` attribute via `convert_recursive`

### `finish_update`

[thinc/shims/mxnet.py:61-83]()

Applies a thinc `Optimizer` to the model's parameters. The process:

1. Iterates over `self._model.collect_params().items()`
2. Extracts each parameter with `value.data(ctx)` and its gradient with `value.grad(ctx)`, converting both via `mxnet2xp`
3. Flattens and concatenates all parameters and gradients
4. Calls `optimizer((self.id, "mxnet-shim"), flat_params, flat_grads)` to get updated flat parameters
5. Slices the updated flat parameters back to each original shape
6. Writes updated values back with `value.set_data(xp2mxnet(param))` and zeros gradients with `value.zero_grad()`

This means thinc's own optimizer (Adam, RAdam, SGD) manages the update step — MXNet's built-in optimizer is not used.

---

## Array Conversion Utilities

Two functions in `thinc/util.py` handle conversion between NumPy/CuPy arrays and MXNet `NDArray` objects. They are imported by both the layer and the shim.

| Function | Direction | Notes |
|---|---|---|
| `xp2mxnet(x, requires_grad=False)` | xp → `mx.nd.NDArray` | Sets `requires_grad` to allow gradient accumulation during `begin_update` |
| `mxnet2xp(x)` | `mx.nd.NDArray` → xp | Returns NumPy or CuPy depending on current backend |
| `is_mxnet_array(x)` | predicate | Used in `convert_recursive` calls |

### Default Input Conversion

`convert_mxnet_default_inputs` ([thinc/layers/mxnetwrapper.py:74-105]()) uses `convert_recursive` to walk the input structure and apply `xp2mxnet` to every array. The resulting structure is then normalized into an `ArgsKwargs` object:

| Input type | Becomes |
|---|---|
| `ArgsKwargs` | Passed through as-is |
| `dict` | `ArgsKwargs(args=(), kwargs=converted)` |
| `tuple` or `list` | `ArgsKwargs(args=tuple(converted), kwargs={})` |
| single array | `ArgsKwargs(args=(converted,), kwargs={})` |

Each branch also defines a `reverse_conversion` function that converts MXNet gradient arrays back to xp arrays using `mxnet2xp`.

### Default Output Conversion

`convert_mxnet_default_outputs` ([thinc/layers/mxnetwrapper.py:108-116]()) receives a `(X, Ymxnet)` tuple. It:
1. Converts `Ymxnet` to xp using `convert_recursive(is_mxnet_array, mxnet2xp, Ymxnet)`
2. Returns a `reverse_conversion` that wraps the upstream gradient `dY` into `ArgsKwargs(args=((Ymxnet,),), kwargs={"head_grads": dYmxnet})`, which matches the signature expected by `mx.autograd.backward`

Sources: [thinc/layers/mxnetwrapper.py:74-116](), [thinc/shims/mxnet.py:14-16]()

---

## Serialization

`MXNetShim` implements `to_bytes` / `from_bytes` using MXNet's native `save_parameters` / `load_parameters` API, which requires a file path. Since thinc's protocol is byte-based, a temporary file is used as an intermediary.

**`to_bytes`** ([thinc/shims/mxnet.py:104-111]()):
1. Opens a temp file
2. Calls `self._model.save_parameters(temp.name)`
3. Reads the file contents back as bytes
4. Packs `{"config": self.cfg, "state": weights_bytes}` with `srsly.msgpack_dumps`

**`from_bytes`** ([thinc/shims/mxnet.py:113-123]()):
1. Unpacks with `srsly.msgpack_loads`
2. Restores `self.cfg`
3. Calls `_load_params(msg["state"])`, which writes the bytes to a temp file and calls `self._model.load_parameters(temp.name, ctx=mx.current_context())`

`to_disk` and `from_disk` are inherited from the base `Shim` class ([thinc/shims/shim.py:58-68]()) and delegate to `to_bytes`/`from_bytes`.

---

## Device Transfer

`to_device` ([thinc/shims/mxnet.py:95-103]()) copies the model to the specified context:

- `device_type="cpu"` → calls `self.copy(mx.cpu())`
- `device_type="gpu"` → calls `self.copy(mx.gpu())`
- Any other value raises `ValueError`

The `copy` method ([thinc/shims/mxnet.py:86-93]()):
1. Calls `mx.current_context()` if no context is specified
2. Serializes via `to_bytes()`
3. `copy.deepcopy(self)` to clone the shim
4. Calls `copied._model.initialize(ctx=ctx)` on the new context
5. Calls `copied.from_bytes(model_bytes)` to restore weights

---

## Usage Pattern

The typical pattern for creating and training a wrapped MXNet model:

```
# Create a Gluon model
mx_model = mx.gluon.nn.Sequential()
mx_model.add(mx.gluon.nn.Dense(128), mx.gluon.nn.Dense(10, activation="softrelu"))
mx_model.initialize()

# Wrap it as a thinc Model
model = MXNetWrapper(mx_model)

# Training loop
optimizer = Adam()
for X_batch, Y_batch in batches:
    guesses, backprop = model(X_batch, is_train=True)
    dguesses = guesses - Y_batch
    backprop(dguesses)
    model.finish_update(optimizer)

# Serialization
model_bytes = model.to_bytes()
model.from_bytes(model_bytes)
```

Sources: [thinc/tests/layers/test_mxnet_wrapper.py:58-76](), [thinc/tests/layers/test_mxnet_wrapper.py:115-127]()

---

## Method Reference

### `MXNetShim` method summary

| Method | Signature | Purpose |
|---|---|---|
| `__call__` | `(inputs, is_train)` | Dispatches to `begin_update` or `predict` |
| `predict` | `(inputs: ArgsKwargs)` | Inference-only forward pass; gradient recording off |
| `begin_update` | `(inputs: ArgsKwargs)` | Training forward pass; returns `(output, backprop)` |
| `finish_update` | `(optimizer: Optimizer)` | Applies thinc optimizer to collected params/grads |
| `copy` | `(ctx=None)` | Deep-copies shim to a given MXNet context |
| `to_device` | `(device_type, device_id)` | Moves model to `"cpu"` or `"gpu"` |
| `to_bytes` | `()` | Serializes config + weights to msgpack bytes |
| `from_bytes` | `(bytes_data)` | Restores config + weights from msgpack bytes |

Sources: [thinc/shims/mxnet.py:20-124]()

### `MXNetWrapper` attribute layout

| Attribute | Value |
|---|---|
| `model.name` | `"mxnet"` (default) or `model_name` argument |
| `model.shims[0]` | `MXNetShim` instance holding the Gluon model |
| `model.attrs["convert_inputs"]` | `convert_mxnet_default_inputs` or custom |
| `model.attrs["convert_outputs"]` | `convert_mxnet_default_outputs` or custom |

Sources: [thinc/layers/mxnetwrapper.py:39-48]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/__init__.py](thinc/backends/__init__.py)
- [thinc/tests/model/test_validation.py](thinc/tests/model/test_validation.py)
- [thinc/tests/test_types.py](thinc/tests/test_types.py)
- [thinc/types.py](thinc/types.py)
- [thinc/util.py](thinc/util.py)

</details>



This page documents `thinc/util.py`, which provides cross-cutting helper functions used throughout the thinc codebase: array type detection predicates, framework tensor conversion routines, device management helpers, data transformation utilities, and internal infrastructure for validation and profiling.

For backend selection and the `Ops` abstraction, see [Backends](#4). For the type aliases (`FloatsXd`, `IntsXd`, `Ragged`, `Padded`) that many of these utilities operate on, see [Types and Data Structures](#3.2). For how framework shims use the conversion functions, see [External Framework Integration](#8).

---

## Overview

`thinc/util.py` is a flat module — it exports plain functions and a few small classes. All public symbols are re-exported through `thinc.api`, so user code typically accesses them from there.

**Functional groups:**

| Group | Functions |
|---|---|
| Array type predicates | `is_xp_array`, `is_numpy_array`, `is_cupy_array`, `is_torch_array`, `is_tensorflow_array`, `is_mxnet_array`, and GPU-specific variants |
| Framework conversions | `xp2torch`, `torch2xp`, `xp2tensorflow`, `tensorflow2xp`, `xp2mxnet`, `mxnet2xp` |
| Device management | `require_cpu`, `prefer_gpu`, `require_gpu`, `set_active_gpu`, `get_torch_default_device` |
| Array utilities | `copy_array`, `to_categorical`, `get_width`, `get_array_module`, `to_numpy` |
| Reproducibility | `fix_random_seed` |
| Recursive traversal | `convert_recursive`, `iterate_recursive` |
| Partial application | `partial` |
| Validation | `DataValidationError`, `validate_fwd_input_output`, `data_validation` |
| Profiling | `use_nvtx_range` |
| Internal | `ArrayInfo`, `make_tempfile`, `DATA_VALIDATION` |

Sources: [thinc/util.py:642-667]()

---

## Array Type Predicates

These functions answer "what framework does this array belong to?" Each function gracefully returns `False` if the corresponding library is not installed.

**Dependency diagram:**

```mermaid
graph TD
    is_xp_array["is_xp_array(obj)"]
    is_numpy_array["is_numpy_array(obj)"]
    is_cupy_array["is_cupy_array(obj)"]
    is_torch_array["is_torch_array(obj)"]
    is_torch_cuda_array["is_torch_cuda_array(obj)"]
    is_torch_mps_array["is_torch_mps_array(obj)"]
    is_torch_gpu_array["is_torch_gpu_array(obj)"]
    is_tensorflow_array["is_tensorflow_array(obj)"]
    is_tensorflow_gpu_array["is_tensorflow_gpu_array(obj)"]
    is_mxnet_array["is_mxnet_array(obj)"]
    is_mxnet_gpu_array["is_mxnet_gpu_array(obj)"]

    is_xp_array --> is_numpy_array
    is_xp_array --> is_cupy_array
    is_torch_cuda_array --> is_torch_array
    is_torch_mps_array --> is_torch_array
    is_torch_gpu_array --> is_torch_cuda_array
    is_torch_gpu_array --> is_torch_mps_array
    is_tensorflow_gpu_array --> is_tensorflow_array
    is_mxnet_gpu_array --> is_mxnet_array
```

Sources: [thinc/util.py:107-174]()

| Function | Returns `True` when |
|---|---|
| `is_xp_array` | numpy or cupy array |
| `is_numpy_array` | `isinstance(obj, numpy.ndarray)` |
| `is_cupy_array` | `has_cupy` and `isinstance(obj, cupy.ndarray)` |
| `is_torch_array` | `has_torch` and `isinstance(obj, torch.Tensor)` |
| `is_torch_cuda_array` | torch tensor with `.is_cuda == True` |
| `is_torch_mps_array` | torch tensor with `.is_mps == True` |
| `is_torch_gpu_array` | CUDA or MPS torch tensor |
| `is_tensorflow_array` | `has_tensorflow` and `isinstance(obj, tf.Tensor)` |
| `is_tensorflow_gpu_array` | TF tensor whose `.device` contains `"GPU:"` |
| `is_mxnet_array` | `has_mxnet` and `isinstance(obj, mx.nd.NDArray)` |
| `is_mxnet_gpu_array` | MXNet array on non-CPU context |

Sources: [thinc/util.py:107-174]()

---

## Framework Tensor Conversion

Six paired functions convert between numpy/cupy arrays and framework-specific tensors. All conversion functions call the corresponding `assert_*_installed()` guard before proceeding.

**Conversion flow:**

```mermaid
graph LR
    xp["numpy / cupy\n(ArrayXd)"]
    torch_tensor["torch.Tensor"]
    tf_tensor["tf.Tensor / tf.Variable"]
    mx_tensor["mx.nd.NDArray"]

    xp -- "xp2torch()" --> torch_tensor
    torch_tensor -- "torch2xp()" --> xp
    xp -- "xp2tensorflow()" --> tf_tensor
    tf_tensor -- "tensorflow2xp()" --> xp
    xp -- "xp2mxnet()" --> mx_tensor
    mx_tensor -- "mxnet2xp()" --> xp
```

Sources: [thinc/util.py:383-511]()

### `xp2torch` / `torch2xp`

[thinc/util.py:383-429]()

`xp2torch(xp_tensor, requires_grad=False, device=None)` converts a numpy or cupy array to a `torch.Tensor`. The conversion strategy:

1. If the array has `.toDlpack()` (older cupy), use `torch.utils.dlpack.from_dlpack`.
2. If the array has `.__dlpack__()` (newer DLPack protocol), use `torch.utils.dlpack.from_dlpack`.
3. Otherwise, fall back to `torch.from_numpy`.

The device defaults to `get_torch_default_device()`, which inspects the currently active `Ops` backend: `CupyOps` → `cuda:<id>`, `MPSOps` → `mps`, otherwise `cpu`.

`torch2xp(torch_tensor, ops=None)` converts back:
- CUDA tensor + `NumpyOps` → `.detach().cpu().numpy()`
- CUDA tensor + other → `cupy_from_dlpack(...)`
- CPU tensor + `NumpyOps` or `ops=None` → `.detach().cpu().numpy()`
- CPU tensor + other → `cupy.asarray(...)`

### `xp2tensorflow` / `tensorflow2xp`

[thinc/util.py:431-476]()

`xp2tensorflow(xp_tensor, requires_grad=False, as_variable=False)` converts a numpy/cupy array to a TF tensor. Supports the DLPack protocol for GPU-resident cupy arrays. Optionally wraps in `tf.Variable` (for trainable parameters) or applies `tf.stop_gradient`.

`tensorflow2xp(tf_tensor, ops=None)` converts back. For GPU TF tensors, uses `tf.experimental.dlpack.to_dlpack` if the target is cupy, otherwise calls `.numpy()`.

### `xp2mxnet` / `mxnet2xp`

[thinc/util.py:479-510]()

`xp2mxnet(xp_tensor, requires_grad=False)` converts a numpy/cupy array to an MXNet NDArray using DLPack if available, otherwise `mx.nd.from_numpy`.

`mxnet2xp(mx_tensor, ops=None)` converts back, using DLPack for GPU arrays or `.asnumpy()` for CPU.

---

## Device Management

These functions manage which hardware backend is active. They are documented in more detail in [Backend Management](#4.4); they are implemented here in `util.py` and re-exported.

```mermaid
graph TD
    require_cpu["require_cpu()"]
    prefer_gpu["prefer_gpu(gpu_id)"]
    require_gpu["require_gpu(gpu_id)"]
    set_active_gpu["set_active_gpu(gpu_id)"]
    get_torch_default_device["get_torch_default_device()"]

    set_current_ops["backends.set_current_ops(ops)"]
    get_current_ops["backends.get_current_ops()"]

    require_cpu --> set_current_ops
    prefer_gpu --> require_gpu
    require_gpu --> set_current_ops
    require_gpu --> set_active_gpu
    get_torch_default_device --> get_current_ops
```

Sources: [thinc/util.py:57-235]()

| Function | Behaviour |
|---|---|
| `require_cpu()` | Sets backend to best available CPU ops via `get_ops("cpu")` |
| `prefer_gpu(gpu_id=0)` | Calls `require_gpu` if `has_gpu`, otherwise does nothing; returns `bool` |
| `require_gpu(gpu_id=0)` | Asserts GPU is available; sets `CupyOps` (Linux/Windows) or `MPSOps` (macOS); raises `ValueError` on failure |
| `set_active_gpu(gpu_id)` | Calls `cupy.cuda.device.Device(gpu_id).use()` and `torch.cuda.set_device(gpu_id)` if torch is available |
| `get_torch_default_device()` | Inspects the current `Ops` instance to return the matching `torch.device` |

Sources: [thinc/util.py:57-235]()

---

## Array Utilities

### `copy_array`

[thinc/util.py:238-245]()

`copy_array(dst, src)` copies data from `src` into the pre-allocated `dst` in-place. Dispatches:
- Both numpy: `dst[:] = src`
- `dst` is cupy: `cupy.copyto(dst, cupy.array(src, copy=False))`
- Otherwise: `numpy.copyto(dst, src)`

### `to_categorical`

[thinc/util.py:248-285]()

`to_categorical(Y, n_classes=None, *, label_smoothing=0.0)` converts an integer class array to a float one-hot matrix.

- `Y`: `IntsXd` — array of class indices.
- `n_classes`: if `None`, inferred as `max(Y) + 1`.
- `label_smoothing`: distributes `label_smoothing / (n_classes - 1)` probability mass to non-gold classes and assigns `1 - label_smoothing` to the gold class.

Raises `ValueError` if `label_smoothing < 0`, or if `label_smoothing >= (n_classes - 1) / n_classes`, or if `n_classes <= 1` when smoothing is enabled.

Implementation: builds an `n_classes × n_classes` label distribution matrix once, then indexes it with `Y`.

### `get_width`

[thinc/util.py:288-313]()

`get_width(X, *, dim=-1)` infers the feature width of a batch, accepting any of the common thinc batch types:

| Input type | Returns |
|---|---|
| `Ragged` | `get_width(X.data, dim=dim)` |
| `Padded` | `get_width(X.data, dim=dim)` |
| Array with `.shape` | `X.shape[dim]` (or `0` for 0-d, `max + 1` for 1-d) |
| `list` / `tuple` | `get_width(X[0], dim=dim)` |

### `get_array_module`

[thinc/util.py:75-86]()

`get_array_module(arr)` returns `numpy` for numpy arrays and `cupy` for cupy arrays. Raises `ValueError` for other types.

### `to_numpy`

[thinc/util.py:177-183]()

`to_numpy(data)` converts a cupy array to numpy via `.get()`, passes numpy arrays through unchanged, and falls back to `numpy.array(data)` for other types.

### `fix_random_seed`

[thinc/util.py:93-103]()

`fix_random_seed(seed=0)` sets random seeds across all active frameworks:
- `random.seed(seed)`
- `numpy.random.seed(seed)`
- `torch.manual_seed(seed)` (if torch available)
- `cupy.random.seed(seed)` (if CuPy GPU available)
- `torch.cuda.manual_seed_all(seed)` + deterministic cuDNN flags (if both torch CUDA and cupy GPU available)

---

## Recursive Traversal

These two functions walk arbitrarily nested Python data structures (lists, tuples, dicts, and `ArgsKwargs`) and apply a predicate.

### `convert_recursive`

[thinc/util.py:337-362]()

```
convert_recursive(is_match, convert_item, obj) -> obj (same structure)
```

If `is_match(obj)` is true, returns `convert_item(obj)`. Otherwise recursively descends into dicts, lists, tuples, and `ArgsKwargs`, rebuilding the container of the same type with converted leaves.

Used by framework shims (e.g. `PyTorchShim`) to convert all arrays inside an `ArgsKwargs` batch.

### `iterate_recursive`

[thinc/util.py:365-380]()

```
iterate_recursive(is_match, obj) -> generator of matching items
```

Yields all items anywhere in the nested structure for which `is_match` returns `True`. Same traversal rules as `convert_recursive`.

---

## `partial`

[thinc/util.py:517-525]()

A thin wrapper around `functools.partial` that copies the original function's `__doc__` onto the partial object. This preserves docstrings when layer factory functions create specialised variants of generic layers.

---

## Validation Infrastructure

### `DataValidationError`

[thinc/util.py:528-544]()

A `ValueError` subclass raised when model forward pass input/output types fail validation. The constructor formats a table of field-level errors using `wasabi.table`. Fields:

| Argument | Description |
|---|---|
| `name` | Model name string |
| `X` | Input object (used for `type(X)` display) |
| `Y` | Output object |
| `errors` | List of dicts with `loc` and `msg` keys (Pydantic error format) |

### `validate_fwd_input_output`

[thinc/util.py:547-588]()

Called during `Model.initialize` to check that the forward function signature has exactly 3 parameters (`model, X, is_train`). The type-annotation validation against actual data is currently disabled pending Pydantic v2 compatibility work (see comments at [thinc/util.py:561-587]()).

### `data_validation` context manager

[thinc/util.py:599-605]()

`data_validation(validation: bool)` is a thread-safe context manager that temporarily sets the `DATA_VALIDATION` context variable. When `True`, models attempt to validate forward pass types. Backed by a `ContextVar[bool]` named `"DATA_VALIDATION"`.

### `ArrayInfo`

[thinc/util.py:620-638]()

A `@dataclass` holding a `shape` and `dtype`. Used during backpropagation to assert that the gradient array matches the forward output's shape and dtype. Methods:

- `ArrayInfo.from_array(arr)` — construct from an existing array.
- `check_consistency(arr)` — raises `ValueError` if shape or dtype differs.

---

## Profiling

### `use_nvtx_range`

[thinc/util.py:608-617]()

`use_nvtx_range(message, id_color=-1)` is a context manager that, when CuPy is available, wraps the enclosed code in an NVTX range marker using `cupy.cuda.nvtx.RangePush` / `RangePop`. NVTX ranges appear as labelled regions in CUDA profiling tools (Nsight Systems, nvprof). When CuPy is not installed, the context manager is a no-op.

---

## Internal Helpers

### `make_tempfile`

[thinc/util.py:591-596]()

`make_tempfile(mode="r")` is a context manager that creates a named temporary file, yields it, then closes and deletes it. Used in serialisation tests.

### `DATA_VALIDATION` context variable

[thinc/util.py:46]()

A `ContextVar[bool]` initialised to `False`. Controls whether runtime type validation is active. Manipulated through the `data_validation` context manager.

---

## Dependency Map

The diagram below shows how `util.py` relates to other thinc modules and external libraries.

```mermaid
graph TD
    util["thinc/util.py"]

    compat["thinc/compat.py\nhas_cupy, has_torch,\ncupy, torch, tf, mx"]
    backends["thinc/backends/__init__.py\nget_current_ops\nset_current_ops\nget_ops"]
    types["thinc/types.py\nArrayXd, FloatsXd,\nIntsXd, Ragged, Padded,\nArgsKwargs"]
    api["thinc/api.py\n(re-exports util symbols)"]

    numpy_lib["numpy"]
    cupy_lib["cupy"]
    torch_lib["torch"]
    tf_lib["tensorflow"]
    mx_lib["mxnet"]

    util --> compat
    util --> backends
    util --> types
    util --> numpy_lib
    api --> util

    is_cupy_array["is_cupy_array()"] --> cupy_lib
    xp2torch["xp2torch()"] --> torch_lib
    xp2tensorflow["xp2tensorflow()"] --> tf_lib
    xp2mxnet["xp2mxnet()"] --> mx_lib

    util --> is_cupy_array
    util --> xp2torch
    util --> xp2tensorflow
    util --> xp2mxnet
```

Sources: [thinc/util.py:1-54](), [thinc/backends/__init__.py:1-20]()

---

# Page: Beam Search and Sparse Operations

# Beam Search and Sparse Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmarks/mappers.py](examples/benchmarks/mappers.py)
- [thinc/backends/cblas.pxd](thinc/backends/cblas.pxd)
- [thinc/backends/cblas.pyx](thinc/backends/cblas.pyx)
- [thinc/backends/linalg.pyx](thinc/backends/linalg.pyx)
- [thinc/extra/search.pxd](thinc/extra/search.pxd)
- [thinc/extra/search.pyx](thinc/extra/search.pyx)
- [thinc/extra/tests/c_test_search.pyx](thinc/extra/tests/c_test_search.pyx)
- [thinc/layers/premap_ids.pyx](thinc/layers/premap_ids.pyx)
- [thinc/layers/sparselinear.pyx](thinc/layers/sparselinear.pyx)
- [thinc/tests/layers/test_mappers.py](thinc/tests/layers/test_mappers.py)

</details>



This page documents the lower-level, performance-critical subsystems in the `thinc/extra` and related modules: the `Beam` and `MaxViolation` Cython classes used for structured prediction, the `CBlas` Cython interface to the BLIS linear algebra library, the `SparseLinear` Cython layer, and the `premap_ids` utility layer. These components are compiled as C++ extensions at build time (see page [2.2](#2.2) for build details). For the general layer API and higher-level combinators, see page [6](#6).

---

## Overview

The modules covered here share a common theme: they are implemented in Cython for performance-critical paths that pure Python or NumPy would not handle efficiently. They are used in structured prediction pipelines (beam search), sparse feature-weight scoring (SparseLinear), integer remapping (premap_ids), and low-level BLAS dispatch (CBlas).

**Module map:**

```mermaid
graph TD
    subgraph "thinc/extra"
        search["search.pyx\nBeam, MaxViolation"]
    end
    subgraph "thinc/layers"
        sparselinear["sparselinear.pyx\nSparseLinear.v1, SparseLinear.v2"]
        premap["premap_ids.pyx\npremap_ids.v1"]
    end
    subgraph "thinc/backends"
        cblas["cblas.pyx / cblas.pxd\nCBlas"]
        numpyops["numpy_ops.pyx\nNumpyOps"]
    end
    cblas --> numpyops
    sparselinear --> registry["thinc.config.registry"]
    premap --> registry
```

Sources: [thinc/extra/search.pyx:1-10](), [thinc/layers/sparselinear.pyx:1-12](), [thinc/layers/premap_ids.pyx:1-12](), [thinc/backends/cblas.pyx:1-10]()

---

## Beam Search

### Data Structures

The beam search implementation lives in `thinc/extra/search.pyx` and its header `thinc/extra/search.pxd`. The key C-level types are:

| Type | Definition | Purpose |
|------|-----------|---------|
| `weight_t` | `float` | Score type for states and transitions |
| `class_t` | `uint64_t` | Class/action identifier |
| `hash_t` | `uint64_t` | State hash type for deduplication |
| `Entry` | `pair[weight_t, size_t]` | Priority queue entry (score, move_id) |
| `Queue` | `priority_queue[Entry]` | Max-heap for candidate expansions |
| `_State` | C struct | Single beam state: `content`, `score`, `loss`, `is_done`, `hist` |

The `_State` struct holds a `void* content` pointer, meaning the actual problem state is opaque to the `Beam` class and is managed by caller-supplied function pointers.

Function pointer typedefs control the lifecycle and transitions of states:

| Typedef | Signature | Role |
|---------|-----------|------|
| `init_func_t` | `(Pool, int n, void* extra) -> void*` | Allocate and initialize a state |
| `del_func_t` | `(Pool, void* state, void* extra) -> int` | Deallocate a state |
| `trans_func_t` | `(void* dest, void* src, class_t clas, void* extra) -> int` | Apply a transition |
| `finish_func_t` | `(void* state, void* extra) -> int` | Check if state is terminal |
| `hash_func_t` | `(void* state, void* extra) -> hash_t` | Hash a state for deduplication |

Sources: [thinc/extra/search.pxd:1-30]()

---

### The `Beam` Class

`Beam` [thinc/extra/search.pxd:37-72]() is a Cython extension class that maintains a fixed-width collection of candidate states during structured prediction decoding.

**Constructor parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `nr_class` | `class_t` | Number of possible actions/classes per step |
| `width` | `class_t` | Maximum number of states in the beam |
| `min_density` | `weight_t` | If > 0, prune candidates below this probability mass |

**Key attributes (Python-readable):**

- `score` — score of the best (top) state
- `min_score` — score of the worst state in the beam
- `loss` — loss of the top state
- `probs` — softmax of all state scores
- `histories` — list of action sequences leading to each state
- `is_done` — whether all states are terminal
- `size` — current number of active states

**Internal memory layout:**

The beam allocates two pools of `_State` arrays (`_states` and `_parents`) and three 2D arrays indexed `[beam_slot][class]`:

- `scores[i][j]` — score for applying class `j` at slot `i`
- `is_valid[i][j]` — whether class `j` is a valid action at slot `i`
- `costs[i][j]` — cost of applying class `j` at slot `i` (for training)

Sources: [thinc/extra/search.pyx:12-35](), [thinc/extra/search.pxd:37-52]()

---

### Beam Lifecycle

**Diagram: Beam Step Sequence**

```mermaid
sequenceDiagram
    participant "Caller" as caller
    participant "Beam" as beam
    participant "_fill()" as fill
    participant "Queue" as queue

    caller->>beam: "initialize(init_func, del_func, n, extra)"
    Note over beam: "Allocates _states and _parents\nvia init_func"
    loop "Each decoding step"
        caller->>beam: "set_cell / set_row / set_table\n(populate scores, is_valid, costs)"
        caller->>beam: "advance(transition_func, hash_func, extra)"
        beam->>fill: "_fill(queue, scores, is_valid)"
        fill->>queue: "Push score+class pairs"
        queue-->>beam: "Pop top-k candidates"
        Note over beam: "Swap _states/_parents\nApply transition_func\nDeduplicate via hash_func\nAppend clas to histories[i]"
        caller->>beam: "check_done(finish_func, extra)"
        Note over beam: "Sets _states[i].is_done\nSets beam.is_done if all done"
    end
```

Sources: [thinc/extra/search.pyx:78-168]()

---

### `initialize`

[thinc/extra/search.pyx:78-82]()

```
cdef int initialize(self, init_func_t init_func, del_func_t del_func, int n, void* extra_args)
```

Calls `init_func` for each slot in `_states` and `_parents`, allocating `2 * width` state objects total. Stores `del_func` for use in `__dealloc__`.

---

### `advance`

[thinc/extra/search.pyx:89-155]()

The core beam step. Swaps `_states` ↔ `_parents`, then:

1. Calls `_fill()` to build a max-heap of (score, move_id) pairs from the current states.
2. Pops candidates in order. For each, decodes the parent slot (`move_id / nr_class`) and class (`move_id % nr_class`).
3. If the parent is already done, copies it forward unchanged.
4. Otherwise, applies `transition_func(dest, src, clas, extra)` to produce a new state, computes its hash, skips duplicates, and records the action in `histories[i]`.
5. Accumulates `loss` from `costs[p_i][clas]`.
6. Resets score/cost/is_valid tables to zero for the next step.

---

### `_fill` and `min_density` Pruning

[thinc/extra/search.pyx:169-215]()

`_fill` populates the priority queue. If `min_density == 0.0`, all valid candidates are enqueued without pruning. If `min_density > 0`, a softmax is computed over all candidate scores, and only candidates whose probability exceeds `(1/Z) * min_density` are enqueued. This is a density-based beam pruning strategy.

For already-finished states, the score is boosted by `score + score/t` (path average, following the TACL '13 paper convention).

Sources: [thinc/extra/search.pyx:169-215]()

---

### `check_done`

[thinc/extra/search.pyx:157-167]()

Iterates over all active states and calls `finish_func(state.content, extra)` for each that is not already marked done. Sets `beam.is_done = True` if all states are terminal.

---

### The `MaxViolation` Class

`MaxViolation` [thinc/extra/search.pxd:75-90]() implements the **maximum violation** update rule for structured perceptron/beam training. It tracks the largest margin violation between a predicted beam and a gold beam across decoding steps.

**Key attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `p_score` | `weight_t` | Best predicted state score at max violation |
| `g_score` | `weight_t` | Best gold state score at max violation |
| `delta` | `weight_t` | Score difference (p_score - g_score) at max violation |
| `cost` | `weight_t` | Loss at the max violation step |
| `p_hist` | `list` | Action history of the best predicted state |
| `g_hist` | `list` | Action history of the best gold state |
| `Z` / `gZ` | `double` | Partition functions for probability computation |
| `p_probs` / `g_probs` | `list` | Per-state probabilities (for CRF variant) |

**Methods:**

- `check(pred: Beam, gold: Beam)` — Updates if the best predicted state has nonzero loss and the current margin exceeds the stored delta. Computes `Z` from all high-loss predicted states plus zero-loss gold states.
- `check_crf(pred: Beam, gold: Beam)` — CRF variant that collects distributions over all losing predicted states and all gold states, computing gradients as `P(model) - P(truth)`.

Sources: [thinc/extra/search.pyx:218-303](), [thinc/extra/search.pxd:75-90]()

---

## The `CBlas` Interface

### Purpose

`thinc/backends/cblas.pyx` and its header `thinc/backends/cblas.pxd` provide a stable, ABI-safe Cython wrapper around BLAS function pointers. Rather than calling into BLIS directly from every Cython module, `CBlas` centralizes pointer dispatch and allows external callers (e.g. PyTorch's allocator integration) to replace individual BLAS functions.

### `BlasFuncs` Struct

[thinc/backends/cblas.pyx:7-11]()

The internal C struct holds three function pointers:

| Field | Type | BLAS Operation |
|-------|------|---------------|
| `daxpy` | `daxpy_ptr` | Double-precision `y = alpha*x + y` |
| `saxpy` | `saxpy_ptr` | Single-precision `y = alpha*x + y` |
| `sgemm` | `sgemm_ptr` | Single-precision matrix multiply |

### `CBlas` Class

[thinc/backends/cblas.pxd:22-24]()

```cython
cdef class CBlas:
    cdef shared_ptr[BlasFuncs] ptr
```

The `CBlas` constructor initializes the struct with BLIS implementations (`blis.cy.daxpy`, `blis.cy.saxpy`, `blis.cy.sgemm`) wrapped in a `shared_ptr<BlasFuncs>`. The `shared_ptr` allows safe sharing of the struct across Cython modules without ownership ambiguity.

### Standalone Accessor Functions

[thinc/backends/cblas.pxd:32-37]()

Rather than exposing `daxpy`, `saxpy`, and `sgemm` as methods on `CBlas`, they are standalone `cdef` functions:

```
cdef daxpy_ptr daxpy(CBlas cblas) noexcept nogil
cdef saxpy_ptr saxpy(CBlas cblas) noexcept nogil
cdef sgemm_ptr sgemm(CBlas cblas) noexcept nogil
cdef void set_daxpy(CBlas cblas, daxpy_ptr daxpy) noexcept nogil
cdef void set_saxpy(CBlas cblas, saxpy_ptr saxpy) noexcept nogil
cdef void set_sgemm(CBlas cblas, sgemm_ptr sgemm) noexcept nogil
```

**Why standalone?** If these were methods, Cython would generate a vtable. Adding new BLAS functions in the future would change the vtable layout and break the ABI. Standalone functions avoid this. See [thinc/backends/cblas.pxd:26-31]() for the comment explaining this design.

**Diagram: CBlas Architecture**

```mermaid
graph TD
    blis["blis.cy\n(BLIS Python bindings)"]
    BlasFuncs["BlasFuncs struct\n{daxpy_ptr, saxpy_ptr, sgemm_ptr}"]
    shared_ptr["shared_ptr[BlasFuncs]"]
    CBlas["CBlas\n(Cython class)\ncblas.pyx"]
    accessors["Standalone cdef functions\ndaxpy(CBlas), saxpy(CBlas), sgemm(CBlas)\nset_daxpy(), set_saxpy(), set_sgemm()"]
    NumpyOps["NumpyOps\nnumpy_ops.pyx"]

    blis --> BlasFuncs
    BlasFuncs --> shared_ptr
    shared_ptr --> CBlas
    CBlas --> accessors
    accessors --> NumpyOps
```

Sources: [thinc/backends/cblas.pyx:1-42](), [thinc/backends/cblas.pxd:1-37]()

---

## SparseLinear Layer

### Overview

`thinc/layers/sparselinear.pyx` implements a sparse linear layer that maps sparse feature vectors (represented as `(keys, values, lengths)` tuples) to dense output scores. This is useful for NLP pipelines where features are high-dimensional hash-trick bags of words. For the dense embedding alternatives, see page [6.2](#6.2).

### Input Format

The layer accepts a tuple `(keys, values, lengths)`:

| Array | dtype | Shape | Description |
|-------|-------|-------|-------------|
| `keys` | `uint64` | `(total_features,)` | Feature identifiers (hashed) |
| `values` | `float32` | `(total_features,)` | Feature weights |
| `lengths` | `int32` | `(batch_size,)` | Number of features per item |

This packed format mirrors the `Ragged` type described in page [3.2](#3.2).

### Registered Versions

Two versions are registered under `registry.layers`:

| Name | Function | `v1_indexing` | Notes |
|------|----------|--------------|-------|
| `SparseLinear.v1` | `SparseLinear` | `True` | Bug-compatible; weight index uses bitwise AND, restricts effective weight range |
| `SparseLinear.v2` | `SparseLinear_v2` | `False` | Corrected; weight index uses modulo, uses full weight matrix |

The `v1_indexing` attribute controls how the hashed key is mapped to a weight matrix index. See [thinc/layers/sparselinear.pyx:127-128]() for the original bug note (issue #752).

### Parameters and Dimensions

| Parameter/Dim | Description |
|--------------|-------------|
| `W` | Weight matrix, shape `(nO * length,)` (flat) |
| `b` | Bias vector, shape `(nO,)` |
| `nO` | Output width |
| `length` | Weight table size (default `2**18 = 262144`) |

### Forward Pass

[thinc/layers/sparselinear.pyx:48-94]()

The forward function dispatches on whether `keys` is a GPU (CuPy) array or CPU (NumPy) array:

- **CPU path** (`_begin_cpu_update`): Calls the C-level `set_scoresC` function directly.
- **GPU path** (`_begin_gpu_update`): Copies arrays to CPU, runs `_begin_cpu_update`, then moves results back to GPU. No GPU-native implementation exists.

**Diagram: SparseLinear Forward Pass**

```mermaid
flowchart TD
    input["Input:\nkeys uint64, values float32, lengths int32"]
    dispatch{"is_cupy_array(keys)?"}
    gpu["_begin_gpu_update()\nkeys.get(), values.get(), lengths.get()"]
    cpu["_begin_cpu_update()\nnp.ndarray keys, values, lengths"]
    setScoresC["set_scoresC() noexcept nogil\nMurmurHash3 x2 per key\nAccumulates W[idx1+clas]*val + W[idx2+clas]*val"]
    bias["scores += b"]
    output["Output: scores float32 shape (batch, nO)"]
    backprop["_finish_linear_update callable\nsetGradientC() + inc_grad(W, b)"]

    input --> dispatch
    dispatch -- "yes" --> gpu
    dispatch -- "no" --> cpu
    gpu --> cpu
    cpu --> setScoresC
    cpu --> bias
    setScoresC --> output
    output --> backprop
```

Sources: [thinc/layers/sparselinear.pyx:48-94]()

### Hashing

[thinc/layers/sparselinear.pyx:189-216]()

Each key is hashed **twice** with `MurmurHash3_x86_32_uint64(key, seed=0)` and `MurmurHash3_x86_32_uint64(key, seed=1)`. The two hash values are mapped to weight indices, and both contributions are accumulated into the output score. This double-hashing reduces collisions.

**v2 indexing** (correct):
```
idx1 = hash1 % nr_weight
scores[clas] += weights[(clas * nr_weight) + idx1] * value
```

**v1 indexing** (legacy, restricted range):
```
idx1 = hash1 & (nr_weight - 1)
scores[clas] += weights[idx1 + clas] * value
```

### Backpropagation

[thinc/layers/sparselinear.pyx:97-124]()

`_finish_linear_update` is a callable class (not a closure, to avoid pickle errors) that stores references to `model`, `keys`, `values`, and `lengths`. On call with `d_scores`:

1. Calls `set_gradientC` to compute sparse weight gradients.
2. Accumulates bias gradients by summing `d_scores` over the batch.
3. Calls `model.inc_grad("W", d_weights)` and `model.inc_grad("b", d_bias)`.
4. Returns `(keys, values, lengths)` as the upstream gradient (the input representation is treated as fixed).

---

## `premap_ids` Layer

### Purpose

[thinc/layers/premap_ids.pyx:36-59]()

`premap_ids` is a `Model` layer registered as `premap_ids.v1` that remaps integer inputs through a fixed dictionary before they reach an embedding layer. It is a faster alternative to `remap_ids` for `Dict[int, int]` mappings, using a Cython `PreshMap` instead of Python dict lookup.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `mapping_table` | `Mapping[int, int]` | Integer-to-integer remapping |
| `default` | `int` | Value for keys not in the table (default `0`) |
| `column` | `Optional[int]` | If set, selects a column from a 2D input array |

### Forward Pass

[thinc/layers/premap_ids.pyx:62-81]()

1. Extracts the relevant input (full array, or a single column if `column` is set).
2. Converts to NumPy via `to_numpy` (CuPy arrays are copied to CPU).
3. Calls the Cython `lookup` function which iterates over the key array and looks each up in the `PreshMap`.
4. Reshapes the result to `(-1, 1)` and converts back to the model's array type.

The backward pass returns an empty array of the same shape as `dY` — the layer has no trainable parameters and no meaningful upstream gradient.

### Relationship to `remap_ids`

`premap_ids.v1` and `remap_ids_v2` produce identical outputs. The performance difference is that `premap_ids` uses `PreshMap` (a Cython hash map) for lookups and is compiled, while `remap_ids_v2` uses a Python dict. See [thinc/tests/layers/test_mappers.py:35-43]() for the equivalence test.

Sources: [thinc/layers/premap_ids.pyx:1-81](), [thinc/tests/layers/test_mappers.py:1-57]()

---

## Component Summary

**Diagram: Key Classes and Their Locations**

```mermaid
graph LR
    subgraph "thinc/extra/search.pyx"
        Beam["Beam\nnr_class, width, min_density\ninitialize(), advance(), check_done()"]
        MaxViolation["MaxViolation\ncheck(), check_crf()\np_hist, g_hist, delta, Z, gZ"]
        _State["_State (C struct)\ncontent, score, loss, is_done"]
        Beam --> _State
        MaxViolation --> Beam
    end
    subgraph "thinc/backends/cblas.pyx"
        CBlas["CBlas\nshared_ptr[BlasFuncs]"]
        BlasFuncs["BlasFuncs (C struct)\ndaxpy_ptr, saxpy_ptr, sgemm_ptr"]
        CBlas --> BlasFuncs
    end
    subgraph "thinc/layers/sparselinear.pyx"
        SL1["SparseLinear.v1\nv1_indexing=True"]
        SL2["SparseLinear.v2\nv1_indexing=False"]
        fwd["forward()\n_begin_cpu_update / _begin_gpu_update"]
        finish["_finish_linear_update\ninc_grad(W, b)"]
        SL1 --> fwd
        SL2 --> fwd
        fwd --> finish
    end
    subgraph "thinc/layers/premap_ids.pyx"
        premap["premap_ids.v1\nPreshMap lookup"]
    end
```

Sources: [thinc/extra/search.pyx:1-303](), [thinc/backends/cblas.pyx:1-42](), [thinc/layers/sparselinear.pyx:1-216](), [thinc/layers/premap_ids.pyx:1-81]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [examples/00_intro_to_thinc.ipynb](examples/00_intro_to_thinc.ipynb)
- [examples/01_intro_model_definition_methods.ipynb](examples/01_intro_model_definition_methods.ipynb)
- [examples/02_transformers_tagger_bert.ipynb](examples/02_transformers_tagger_bert.ipynb)
- [examples/03_pos_tagger_basic_cnn.ipynb](examples/03_pos_tagger_basic_cnn.ipynb)
- [examples/03_textcat_basic_neural_bow.ipynb](examples/03_textcat_basic_neural_bow.ipynb)
- [examples/04_configure_gpu_memory.ipynb](examples/04_configure_gpu_memory.ipynb)
- [examples/05_benchmarking_layers.ipynb](examples/05_benchmarking_layers.ipynb)
- [examples/05_visualizing_models.ipynb](examples/05_visualizing_models.ipynb)
- [examples/06_predicting_like_terms.ipynb](examples/06_predicting_like_terms.ipynb)
- [examples/benchmarks/lstm_tagger.py](examples/benchmarks/lstm_tagger.py)
- [examples/transformers_tagger.py](examples/transformers_tagger.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [thinc/__init__.py](thinc/__init__.py)
- [thinc/layers/strings2arrays.py](thinc/layers/strings2arrays.py)
- [thinc/tests/layers/test_basic_tagger.py](thinc/tests/layers/test_basic_tagger.py)
- [thinc/tests/layers/test_mnist.py](thinc/tests/layers/test_mnist.py)
- [thinc/tests/layers/test_transforms.py](thinc/tests/layers/test_transforms.py)
- [thinc/tests/layers/test_with_debug.py](thinc/tests/layers/test_with_debug.py)
- [website/docs/_quickstart.json](website/docs/_quickstart.json)
- [website/docs/_tutorials.json](website/docs/_tutorials.json)
- [website/docs/_type_links.json](website/docs/_type_links.json)
- [website/docs/index.md](website/docs/index.md)
- [website/docs/install.md](website/docs/install.md)

</details>



This page documents the runnable examples and tutorial notebooks in the `examples/` directory of the thinc repository. Each entry describes what the example demonstrates, which thinc APIs it exercises, and where the relevant source is located. For documentation of the underlying subsystems—`Model`, `Ops`, the config registry, layers, optimizers, and framework integrations—see pages [3](#3), [4](#4), [5](#5), [6](#6), [7](#7), and [8](#8) respectively.

---

## Overview of Available Examples

The `examples/` directory contains Jupyter notebooks (`.ipynb`) and standalone Python scripts (`.py`). They are designed to be run interactively or as scripts. Most notebooks install their own dependencies via `!pip install` cells.

| File | Format | Topic |
|---|---|---|
| `examples/00_intro_to_thinc.ipynb` | Notebook | MNIST model, config system, framework wrappers |
| `examples/01_intro_model_definition_methods.ipynb` | Notebook | `Model` API, combinators, dimension inference |
| `examples/02_transformers_tagger_bert.ipynb` | Notebook | BERT POS tagger via Hugging Face + PyTorch |
| `examples/03_pos_tagger_basic_cnn.ipynb` | Notebook | CNN POS tagger, three config approaches |
| `examples/03_textcat_basic_neural_bow.ipynb` | Notebook | Neural bag-of-words text classifier |
| `examples/04_configure_gpu_memory.ipynb` | Notebook | Shared CuPy + PyTorch/TensorFlow memory pool |
| `examples/04_parallel_training_ray.ipynb` | Notebook | Parallel training with Ray |
| `examples/05_benchmarking_layers.ipynb` | Notebook | Custom `benchmark` layer, execution timing |
| `examples/05_visualizing_models.ipynb` | Notebook | Graphviz/pydot model visualization |
| `examples/06_predicting_like_terms.ipynb` | Notebook | Regression model on math expressions |
| `examples/transformers_tagger.py` | Script | Script version of BERT tagger |
| `examples/benchmarks/lstm_tagger.py` | Script | LSTM vs. PyTorchLSTM speed benchmark |

Sources: [README.md:62-90](), [website/docs/_tutorials.json:1-58]()

---

## Notebook Map: APIs Exercised

The following diagram shows which thinc API components each major example directly exercises.

**Notebook-to-API dependency map**

```mermaid
graph TD
    N00["00_intro_to_thinc"]
    N01["01_intro_model_definition_methods"]
    N02["02_transformers_tagger_bert"]
    N03cnn["03_pos_tagger_basic_cnn"]
    N03bow["03_textcat_basic_neural_bow"]
    N04gpu["04_configure_gpu_memory"]
    N05bench["05_benchmarking_layers"]
    N05viz["05_visualizing_models"]
    N06["06_predicting_like_terms"]

    chain["chain()"]
    Model["Model class"]
    Config["Config / registry"]
    PyTorchWrapper["PyTorchWrapper"]
    prefer_gpu["prefer_gpu / require_gpu"]
    use_pytorch_for_gpu_memory["use_pytorch_for_gpu_memory"]
    Adam["Adam"]
    HashEmbed["HashEmbed"]
    strings2arrays["strings2arrays"]
    with_array["with_array"]
    reduce_mean["reduce_mean / reduce_sum"]
    Embed["Embed"]
    list2ragged["list2ragged"]
    Softmax["Softmax"]
    Relu["Relu"]
    Mish["Mish"]

    N00 --> chain
    N00 --> Config
    N00 --> PyTorchWrapper
    N00 --> prefer_gpu
    N00 --> Adam
    N00 --> Relu
    N00 --> Softmax

    N01 --> Model
    N01 --> chain
    N01 --> Embed
    N01 --> Relu

    N02 --> PyTorchWrapper
    N02 --> Config
    N02 --> prefer_gpu
    N02 --> use_pytorch_for_gpu_memory
    N02 --> with_array
    N02 --> Softmax

    N03cnn --> HashEmbed
    N03cnn --> strings2arrays
    N03cnn --> with_array
    N03cnn --> Config
    N03cnn --> Relu
    N03cnn --> Softmax

    N03bow --> Embed
    N03bow --> list2ragged
    N03bow --> reduce_mean
    N03bow --> Config

    N04gpu --> prefer_gpu
    N04gpu --> use_pytorch_for_gpu_memory

    N05bench --> Model
    N05bench --> chain

    N05viz --> Model
    N05viz --> chain

    N06 --> Embed
    N06 --> Mish
    N06 --> list2ragged
    N06 --> reduce_sum
```

Sources: [examples/00_intro_to_thinc.ipynb:1-400](), [examples/01_intro_model_definition_methods.ipynb:1-230](), [examples/02_transformers_tagger_bert.ipynb:1-500](), [examples/03_pos_tagger_basic_cnn.ipynb:1-394](), [examples/03_textcat_basic_neural_bow.ipynb:1-273](), [examples/04_configure_gpu_memory.ipynb:1-139](), [examples/05_benchmarking_layers.ipynb:1-220](), [examples/05_visualizing_models.ipynb:1-130](), [examples/06_predicting_like_terms.ipynb:1-350]()

---

## `00_intro_to_thinc.ipynb` — Introductory MNIST Tutorial

**File:** [examples/00_intro_to_thinc.ipynb:1-400]()

This is the primary getting-started tutorial. It trains a two-hidden-layer ReLU network on MNIST and covers four topics sequentially.

### 1. Model definition and training loop

Constructs a model using `chain`, `Relu`, and `Softmax` from `thinc.api`. Calls `model.initialize(X=..., Y=...)` to trigger dimension inference, then runs a manual training loop using `model.begin_update`, `model.finish_update`, and `model.predict`. Batching is handled by `model.ops.multibatch`. The optimizer is created with `Adam(0.001)`.

Key methods in the training loop:
- `model.begin_update(X)` → returns `(Yh, backprop)`
- `backprop(Yh - Y)` → computes gradients
- `model.finish_update(optimizer)` → applies weight updates
- `model.predict(X)` → forward pass only

### 2. Operator overloading

Demonstrates `Model.define_operators({">>" : chain})` so that the `>>` infix operator becomes equivalent to `chain`. The same model is expressed as:

```
Relu(...) >> Relu(...) >> Softmax()
```

### 3. Config system

Shows `Config().from_str(CONFIG)` to parse TOML-like config strings, followed by `registry.resolve(config)` to construct all registered objects. Demonstrates:
- `@optimizers = "Adam.v1"` with `learn_rate`
- `@schedules = "warmup_linear.v1"` as a nested block under `optimizer.learn_rate`
- Variable interpolation with `${hyper_params:learn_rate}`
- Positional arguments to `chain` using `[model.*.relu1]` notation

### 4. Custom registry functions and framework wrappers

Registers a custom model factory using `@thinc.registry.layers("MNIST.v1")` and a dataset loader using `@thinc.registry.datasets("mnist_data.v1")`. Also covers wrapping PyTorch, TensorFlow, and MXNet models (using `PyTorchWrapper`, `TensorFlowWrapper`).

Sources: [examples/00_intro_to_thinc.ipynb:160-400]()

---

## `01_intro_model_definition_methods.ipynb` — Model API Reference

**File:** [examples/01_intro_model_definition_methods.ipynb:1-230]()

Focuses on the `Model` class API without full training loops. Topics include:

| Topic | Constructs used |
|---|---|
| Explicit dimension specification | `Linear(nI=16, nO=10)` |
| Dimension inference from data | `model.initialize(X=X, Y=Y)`, `model.get_dim("nI")` |
| Sequential composition | `chain(Linear(128), Linear())` |
| Parallel composition | `concatenate(Linear(n_hidden), Linear(n_hidden))` |
| Deep networks via cloning | `clone(Linear(), 5)`, `model.layers[0].set_dim("nO", n_hidden)` |
| Input/output transformation | `with_array(Linear(4, 2))` |
| Operator overloading | `Model.define_operators({">>" : chain, "|": concatenate, "+": add, "**": clone})` |
| Forward/backward pass | `model.begin_update(X)`, `backprop(dY)` |
| Parameter introspection | `model.get_param("W")`, `model.has_param("W")` |
| Gradient management | `model.get_grad("W")`, `model.inc_grad("W", dW)` |

Sources: [examples/01_intro_model_definition_methods.ipynb:1-230]()

---

## `02_transformers_tagger_bert.ipynb` — BERT Part-of-Speech Tagger

**File:** [examples/02_transformers_tagger_bert.ipynb:1-500]()

**Also available as a script:** [examples/transformers_tagger.py:1-219]()

Trains a POS tagger on the Universal Dependencies AnCora corpus using BERT via Hugging Face `transformers` and thinc's `PyTorchWrapper`. The notebook version uses a revised API with explicit wordpiece alignment; the script version is a simplified standalone.

**Architecture registered as `"TransformersTagger.v1"`:**

```
TransformersTokenizer  →  Transformer  →  with_array(Softmax(n_tags))
List[List[str]]           TokensPlus     List[Floats2d]
```

**Key data structures:**

- `TokensPlus` dataclass: holds `input_ids`, `attention_mask`, `token_type_ids` (PyTorch tensors), and `tok2wp` (alignment from tokens to first wordpiece index).
- `convert_transformer_inputs`: maps `TokensPlus` → `ArgsKwargs` for `PyTorchWrapper`.
- `convert_transformer_outputs`: maps PyTorch outputs → `List[Floats2d]` using `torch2xp`.

**Training specifics:**

- Uses `RAdam.v1` optimizer with `warmup_linear.v1` schedule.
- Separates logical batch size (number of examples) from physical batch size (words per sub-batch) via `minibatch_by_words`.
- Calls `optimizer.step_schedules()` after each outer batch to advance the learning rate schedule.
- Saves checkpoints with `model.to_disk(out_dir / f"{epoch}.bin")`.

**Config structure:**

```ini
[model]
@layers = "TransformersTagger.v1"
starter = "bert-base-multilingual-cased"

[optimizer]
@optimizers = "RAdam.v1"
weight_decay = 1e-8

[optimizer.learn_rate]
@schedules = "warmup_linear.v1"
initial_rate = 0.01
warmup_steps = 3000
total_steps = 6000

[training]
batch_size = 128
words_per_subbatch = 2000
n_epoch = 10
```

Sources: [examples/02_transformers_tagger_bert.ipynb:1-500](), [examples/transformers_tagger.py:1-219]()

---

## `03_pos_tagger_basic_cnn.ipynb` — CNN POS Tagger (Three Config Approaches)

**File:** [examples/03_pos_tagger_basic_cnn.ipynb:1-394]()

Trains a CNN-based POS tagger on AnCora. Demonstrates three different ways to define and configure the same model architecture.

**Model architecture:**

```
strings2arrays()  →  with_array(
    HashEmbed(nO=width, nV=vector_width, column=0)
    >> expand_window(window_size=1)
    >> Relu(nO=width, nI=width*3)
    >> Relu(nO=width, nI=width)
    >> Softmax(nO=17, nI=width)
)
```

**Three workflows compared:**

| Approach | Description |
|---|---|
| **Code only** | Model defined directly in Python using `Model.define_operators` and `>>`. |
| **Config only** | Full model tree expressed in config using `[model.*.with_array.layer.*.hashembed]` etc. Not recommended for production. |
| **Code + config (recommended)** | Model definition wrapped in `@thinc.registry.layers("cnn_tagger.v1")`. Config references only top-level hyperparameters. |

The recommended approach registers the model factory function with typed arguments so the config system validates types before calling it:

```python
@thinc.registry.layers("cnn_tagger.v1")
def create_cnn_tagger(width: int, vector_width: int, nr_classes: int = 17):
    ...
```

Sources: [examples/03_pos_tagger_basic_cnn.ipynb:1-394]()

---

## `03_textcat_basic_neural_bow.ipynb` — Bag-of-Words Text Classifier

**File:** [examples/03_textcat_basic_neural_bow.ipynb:1-273]()

Implements a neural text classifier on the DBPedia Ontology dataset using a bag-of-words architecture.

**Registered as `"EmbedPoolTextcat.v1"`:**

```python
with_array(embed) >> list2ragged() >> reduce_mean() >> Softmax()
```

The `embed` argument is a `Model` passed in as a named argument in the config block, and stored as a ref via `model.set_ref("embed", embed)`. After loading data, the embedding's `nV` dimension (vocabulary size) is set dynamically:

```python
model.get_ref("embed").set_dim("nV", len(vocab) + 1)
```

This pattern—using `set_ref` / `get_ref` to expose inner layers for post-hoc configuration—is useful when a dimension depends on runtime data.

Sources: [examples/03_textcat_basic_neural_bow.ipynb:1-273]()

---

## `04_configure_gpu_memory.ipynb` — Shared GPU Memory Pool

**File:** [examples/04_configure_gpu_memory.ipynb:1-139]()

Explains the GPU memory fragmentation problem when combining thinc (CuPy) with PyTorch or TensorFlow, and shows how to resolve it.

**Problem:** Each framework maintains its own memory pool. Using two frameworks together causes unexpected OOM errors.

**Solution:** Route CuPy allocations through PyTorch's allocator.

```python
from thinc.api import require_gpu, use_pytorch_for_gpu_memory
require_gpu()
use_pytorch_for_gpu_memory()
```

After calling `use_pytorch_for_gpu_memory`, all CuPy memory allocations are serviced by PyTorch's memory pool. The notebook demonstrates this by tracking `torch.cuda.max_memory_allocated()` before and after allocating CuPy arrays. A similar mechanism exists for TensorFlow.

The functions used are defined in `thinc/backends/__init__.py` and re-exported from `thinc.api`.

Sources: [examples/04_configure_gpu_memory.ipynb:1-139]()

---

## `05_benchmarking_layers.ipynb` — Custom Benchmark Layer

**File:** [examples/05_benchmarking_layers.ipynb:1-220]()

Shows how to write a debugging wrapper layer that logs the timing of initialization, forward pass, and backward pass for any wrapped layer.

**The `benchmark` function signature:**

```python
def benchmark(layer, name=None) -> Model
```

It constructs a `Model` with a custom `forward` function that:
1. Starts a timer before calling `layer(X, is_train=is_train)`.
2. Stops it and logs the result.
3. Returns a custom backprop callback that also times the backward call.

The `benchmark` layer can be mapped to an operator (e.g. `@`) via `Model.define_operators`:

```python
with Model.define_operators({">>": chain, "@": benchmark}):
    model = (Linear(1) @ "first" >> Linear(1)) @ "outer"
```

This demonstrates operator overloading for a non-combinator function where the right-hand operand is a string (the `name` argument).

Sources: [examples/05_benchmarking_layers.ipynb:1-220]()

---

## `05_visualizing_models.ipynb` — Graphviz Model Visualization

**File:** [examples/05_visualizing_models.ipynb:1-130]()

Shows how to render a thinc `Model` graph using `pydot` and Graphviz. Requires `pydot` and `graphviz` packages (also listed in `requirements.txt`).

**Approach:**

1. Iterate over `model.layers`.
2. For each layer, extract `layer.name`, `layer.get_dim("nO")`, `layer.get_dim("nI")` (using `layer.has_dim` to handle unset dims).
3. Create `pydot.Node` objects and connect them with `pydot.Edge`.
4. Render to SVG with `dot.create_svg()`.

Shape labels only appear after `model.initialize(X=X, Y=Y)` has been called, since uninitialized dims return `None` from `layer.get_dim`.

The function `get_label(layer)` produces strings like `"relu|(32, 784)"`. Node IDs use `layer.id` (the `global_id` counter on `Model`).

Sources: [examples/05_visualizing_models.ipynb:1-130]()

---

## `06_predicting_like_terms.ipynb` — Math Expression Regression

**File:** [examples/06_predicting_like_terms.ipynb:1-350]()

Trains a regression model to count "like terms" in polynomial expressions (e.g. `4x + 2x - x + 7` → 3 like terms). Uses the external `mathy_core` package for problem generation and term counting.

**Input encoding:** Each character in the expression is mapped to a vocabulary index via `encode_input`, producing an `Ints2d` array (one row per character, one column with the index).

**Model (registered as `build_model`):**

```
with_array(Embed(n_hidden, vocab_size, column=0) >> Mish(n_hidden, dropout=0.1))
>> list2ragged()
>> reduce_sum()
>> residual(Mish(n_hidden, normalize=True)) ** 4
>> Mish(1)
```

Output shape is `(batch_size, 1)` — a scalar prediction per input.

Uses `L2Distance` for loss calculation and demonstrates that custom regression tasks can be addressed entirely with thinc's built-in layers.

Sources: [examples/06_predicting_like_terms.ipynb:1-350]()

---

## Script: `examples/transformers_tagger.py`

**File:** [examples/transformers_tagger.py:1-219]()

A self-contained command-line script (uses `typer`) implementing the transformers tagger. It registers:

- `"TransformersTagger.v1"` via `@thinc.registry.layers`
- `"transformers_tokenizer.v1"` via `@thinc.registry.layers`
- `"transformers_model.v1"` via `@thinc.registry.layers`

The `TokensPlus` dataclass [examples/transformers_tagger.py:94-102]() holds tokenizer outputs. The `minibatch_by_words` function [examples/transformers_tagger.py:197-214]() sorts batches by length and groups them by word count to avoid padding waste.

Data is loaded from `ml_datasets.ud_ancora_pos_tags()`. Model output is saved to disk using `model.to_disk`.

Sources: [examples/transformers_tagger.py:1-219]()

---

## Script: `examples/benchmarks/lstm_tagger.py`

**File:** [examples/benchmarks/lstm_tagger.py:1-163]()

Compares LSTM implementations by running forward and forward+backward passes on dummy sequence data.

**Architecture registered as `"LSTMTagger.v1"`:**

```
with_array(embed) → with_padded(encode) → with_array(predict) → list2padded()
```

Where:
- `embed`: `Embed.v1` layer
- `encode`: `LSTM.v1` or `PyTorchLSTM.v1` (swapped by the `--pytorch` flag)
- `predict`: `Linear.v1`

The script accepts `--numpy`, `--pytorch`, and `--generic` flags to select backends and LSTM implementations, and an optional `--gpu-id` to run on GPU. Config is inlined as a string and parsed with `registry.resolve(Config().from_str(CONFIG))`.

Reported results (from the file's docstring): PyTorchLSTM is approximately 3× faster than the NumpyOps LSTM on CPU.

Sources: [examples/benchmarks/lstm_tagger.py:1-163]()

---

## End-to-End Test Coverage

Two test files run integration tests that mirror example notebooks:

**`thinc/tests/layers/test_mnist.py`** [thinc/tests/layers/test_mnist.py:1-123]()

Tests `test_small_end_to_end` with three model variants:
- `create_relu_softmax`: uses `chain(clone(Relu(...), 2), Softmax(...))`
- `create_wrapped_pytorch`: wraps a `torch.nn.Module` via `PyTorchWrapper`
- `create_wrapped_tensorflow`: wraps a Keras `Sequential` via `TensorFlowWrapper`

**`thinc/tests/layers/test_basic_tagger.py`** [thinc/tests/layers/test_basic_tagger.py:1-86]()

Tests `create_embed_relu_relu_softmax` using `strings2arrays`, `with_array`, `HashEmbed`, `expand_window`, `Relu`, `Softmax`, loaded from `ml_datasets.ud_ancora_pos_tags`.

Both tests are marked `@pytest.mark.slow` and require `ml_datasets` to be installed (guarded with `pytest.importorskip`).

---

## Dependency Requirements for Examples

The following packages are needed to run specific examples, beyond the base thinc install:

| Package | Required for |
|---|---|
| `ml_datasets>=0.2.0` | MNIST, AnCora, DBPedia data loading |
| `transformers` | `02_transformers_tagger_bert`, `transformers_tagger.py` |
| `torch` | PyTorch wrapper examples, BERT tagger |
| `cupy` | GPU examples (`04_configure_gpu_memory`) |
| `tensorflow>=2.0` | TensorFlow wrapper examples |
| `pydot`, `graphviz` | `05_visualizing_models` |
| `mathy_core` | `06_predicting_like_terms` |
| `tqdm` | Training loop progress bars |
| `typer` | `transformers_tagger.py`, `benchmarks/lstm_tagger.py` |
| `syntok` | `03_textcat_basic_neural_bow` |

These are captured in [requirements.txt:1-32]() for the dev environment, and some are referenced in [setup.cfg:58-106]() as optional extras.