<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · page 4 Python Bindings (nccl namespace) · fetched 2026-11-22 -->

# Python Bindings (nccl namespace)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/nccl/_extensions/_runtime.py](python/nccl/_extensions/_runtime.py)
- [python/nccl/_extensions/bindings/_internal/nccl_m2n_linux.pyx](python/nccl/_extensions/bindings/_internal/nccl_m2n_linux.pyx)
- [python/nccl/ep/group.py](python/nccl/ep/group.py)
- [python/setup.py](python/setup.py)
- [python/tests/test_api_parity.py](python/tests/test_api_parity.py)

</details>



## Purpose and Scope

The `python/` package provides unified Python bindings for the `nccl-extensions` libraries, exposing `nccl_ep` (Expert Parallelism for MoE) and `nccl_m2n` (cross-group resharding) under a shared namespace [python/README.md:1-14](). 

This page serves as a high-level overview of the package layout, wheel and CUDA-variant packaging mechanisms, and the public facades. Detailed technical specifications for individual facades and build assets are delegated to child pages:
- [nccl.ep Python Facade](#4.1)
- [nccl.m2n Python Facade](#4.2)
- [Cython Bindings and Build Assets](#4.3)

---

## Namespace Layout and Package Architecture

The Python package installs directly into the `nccl` namespace without contributing a root `nccl/__init__.py` file [python/README.md:8-17](). It partitions functionality into three core sub-packages: `nccl.ep`, `nccl.m2n`, and `nccl._extensions` [python/README.md:19-24]().

```mermaid
graph TD
    Namespace["nccl Namespace"] --> EP["nccl.ep (Expert Parallelism Facade)"]
    Namespace --> M2N["nccl.m2n (Cross-Group Reshard Facade)"]
    Namespace --> Ext["nccl._extensions (Shared Bindings & Runtime)"]

    EP --> LibEP["python/nccl/ep/lib/cu{12,13}/libnccl_ep.so.0"]
    M2N --> LibM2N["python/nccl/m2n/lib/cu{12,13}/libnccl_m2n.so"]
    Ext --> CythonLayers["nccl._extensions.bindings.*"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Architectural mapping of the `nccl` Python namespace to internal package directories and shared libraries.*

Sources: [python/README.md:8-24]()

---

## Wheel Packaging and CUDA-Variant Selection

Packaging supports mutually exclusive CUDA variants (`cu12` or `cu13`) matching the installed `cuda.bindings` version [python/README.md:63-64](). During wheel construction, `setup.py` validates the presence of staged shared libraries under `nccl/ep/lib/` and `nccl/m2n/lib/` [python/setup.py:21-45]().

```mermaid
graph TD
    PipInstall["pip install python/"] --> SetupPy["python/setup.py"]
    SetupPy --> CheckLibs["_check_staged_libraries()"]
    CheckLibs --> Cythonize["cythonize() extensions"]
    
    RuntimeExec["Python Runtime Execution"] --> RuntimeMod["nccl._extensions._runtime.py"]
    RuntimeBindings["nccl._extensions.bindings._internal.*"] --> FindLib["_candidate_library_paths()"]
    FindLib --> Bundled["bundled_library() (cu12 / cu13)"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Build-time verification and runtime library resolution flow connecting `setup.py` and `_runtime.py`.*

At runtime, `nccl._extensions._runtime` inspects `cuda.bindings` to dynamically select the correct bundled CUDA version directory [python/nccl/_extensions/_runtime.py:18-32](). Fallback logic in Cython loader layers (such as `nccl_m2n_linux.pyx`) checks explicit environment overrides like `NCCL_M2N_LIBRARY` or `NCCL_M2N_HOME` before defaulting to the bundled shared library [python/nccl/_extensions/bindings/nccl_m2n_linux.pyx:34-60]().

Sources: [python/README.md:63-74](), [python/setup.py:21-45](), [python/nccl/_extensions/_runtime.py:18-32](), [python/nccl/_extensions/bindings/nccl_m2n_linux.pyx:34-60]()

---

## Facades for EP and M2N

The package exposes high-level Pythonic wrappers over the underlying C/C++ native functions:

- **`nccl.ep`**: Provides classes for `Group`, `GroupConfig`, `Handle`, `Tensor`, and quantization enums [python/nccl/ep/group.py:40-145](). It handles handle lifecycles (init, update, import) and active-mask fault tolerance mechanisms [python/README.md:79-155](). For details, see [nccl.ep Python Facade](#4.1).
- **`nccl.m2n`**: Provides Python objects for meshes, placements, distributed tensors, configurations, and the `reshard` API alongside JAX examples [python/README.md:22](). For details, see [nccl.m2n Python Facade](#4.2).
- **Cython Bindings & Build Assets**: Manages the generated `.pxd`/`.pyx` compilation layers, template configurations, and package manifests [python/README.md:156-159](). For details, see [Cython Bindings and Build Assets](#4.3).

Sources: [python/README.md:21-23](), [python/README.md:79-155](), [python/nccl/ep/group.py:40-145]()

---

