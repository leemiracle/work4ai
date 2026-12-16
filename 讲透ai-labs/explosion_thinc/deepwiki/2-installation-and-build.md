<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 2 Installation and Build · fetched 2026-11-19 -->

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

