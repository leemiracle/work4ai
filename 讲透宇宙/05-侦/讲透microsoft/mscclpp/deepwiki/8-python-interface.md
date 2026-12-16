<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 8 Python Interface · fetched 2026-11-24 -->

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [VERSION](VERSION)
- [docs/quickstart.md](docs/quickstart.md)
- [pyproject.toml](pyproject.toml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/mscclpp/__init__.py](python/mscclpp/__init__.py)
- [python/test/CMakeLists.txt](python/test/CMakeLists.txt)

</details>



This document covers the Python bindings for MSCCL++, providing a high-level Python API for GPU-driven collective communications. The Python interface exposes core MSCCL++ functionality through `nanobind`-generated bindings, enabling seamless integration with Python-based machine learning frameworks and applications.

The Python interface is organized into several modules that handle communication primitives, GPU resource management, and high-level collective definitions. For detailed information on specific subsystems, refer to the child pages linked below.

## Python API Structure

The MSCCL++ Python package is structured to provide both low-level bindings to C++ entities and high-level Pythonic abstractions.

```mermaid
graph TD
    subgraph "Python Package (mscclpp)"
        init["__init__.py"]
        core["_core module"]
        mscclpp_bin["_mscclpp (Native Bindings)"]
    end

    subgraph "High-Level API"
        CommGroup["CommGroup"]
        GpuBuffer["GpuBuffer"]
        Algorithm["Algorithm"]
    end

    subgraph "Native Entities (C++)"
        CppComm["CppCommunicator"]
        CppConn["CppConnection"]
        CppRegMem["CppRegisteredMemory"]
        CppBootstrap["CppTcpBootstrap"]
    end

    init --> core
    init --> mscclpp_bin
    core --> Algorithm
    core --> CommGroup
    mscclpp_bin --> CppComm
    mscclpp_bin --> CppConn
    mscclpp_bin --> CppRegMem
    mscclpp_bin --> CppBootstrap
```

The `mscclpp` package exports key classes like `Communicator`, `Connection`, and `TcpBootstrap` which are aliased from their native C++ counterparts prefix with `Cpp`.

**Sources:** [python/mscclpp/__init__.py:23-57](), [python/mscclpp/__init__.py:59-103]()

---

## Child Pages

### [Core Python API](#8.1)
Details the Python bindings for fundamental MSCCL++ components. This includes:
* **Bootstrap & Coordination**: Using `TcpBootstrap` for rank discovery and initial synchronization.
* **Communication Entities**: `Communicator`, `Context`, and `Connection` management.
* **Memory Management**: `RegisteredMemory` for RDMA and IPC-ready buffers.
* **Synchronization**: `Fifo` and `Semaphore` (Host-to-Device, Host-to-Host, and Device-to-Device) bindings.

### [MSCCL++ DSL (Domain-Specific Language)](#8.2)
Covers the Python-based DSL used to author custom collective algorithms.
* **Algorithm Definition**: Using `CollectiveProgram`, `Rank`, and `Channel` to define data movement.
* **Compilation**: The `DslCompiler` (aliased as `mscclpp.compile`) which transforms DSL code into MSCCL++ IR/DAGs.
* **Native Compilation**: `NativeCodeCompiler` for generating optimized CUDA/HIP kernels from algorithm definitions.

### [GPU Utilities and NVLS Python Bindings](#8.3)
Explains the utility layer for GPU resource management and specialized hardware support.
* **Memory Utilities**: `RawGpuBuffer` and `GpuBuffer` for allocation and DLPack-based tensor interoperability.
* **NVLS Integration**: Detection via `is_nvls_supported` and specialized connection methods like `connect_nvls_collective`.
* **System Discovery**: NUMA-aware allocation and topology utilities.

### [PyTorch Integration](#8.4)
Focuses on how MSCCL++ integrates with the PyTorch ecosystem.
* **Tensor Interop**: Zero-copy data sharing between `torch.Tensor` and MSCCL++ buffers.
* **Integration Patterns**: Using default algorithms, DSL-defined custom collectives, or native C++/CUDA extensions within PyTorch workflows.
* **Algorithm Selection**: Using `AlgorithmCollectionBuilder` to manage sets of optimized collectives.

---

## Installation and Setup

MSCCL++ can be installed from source using `pip`, which triggers a `cmake` build via `scikit-build-core`.

| Requirement | Details |
| :--- | :--- |
| **Python Version** | >= 3.8 |
| **Build System** | `scikit-build-core`, `setuptools-scm` |
| **C++ Compiler** | `g++` (NVIDIA) or `hipcc` (AMD) |
| **CMake** | >= 3.25 |

To install the Python module from the repository root:
```bash
# For NVIDIA platforms
python -m pip install .

# For AMD platforms
CXX=/opt/rocm/bin/hipcc python -m pip install .
```

**Sources:** [pyproject.toml:4-15](), [docs/quickstart.md:97-107]()

## Versioning and Metadata

The Python interface provides access to versioning information and library paths for downstream integration (e.g., when building custom C++ extensions that link against MSCCL++).

* `mscclpp.__version__`: The current version string (e.g., `0.8.0`).
* `mscclpp.get_include()`: Returns the path to MSCCL++ header files.
* `mscclpp.get_lib()`: Returns the path to the MSCCL++ shared libraries.

**Sources:** [python/mscclpp/__init__.py:106-113](), [VERSION:1-1]()

---

