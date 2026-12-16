<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · page 9 Additional APIs and Utilities · fetched 2026-11-19 -->

# Additional APIs and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/linalg.rst](docs/src/python/linalg.rst)
- [mlx/backend/cpu/CMakeLists.txt](mlx/backend/cpu/CMakeLists.txt)
- [mlx/io/load.cpp](mlx/io/load.cpp)
- [mlx/io/load.h](mlx/io/load.h)
- [mlx/io/safetensors.cpp](mlx/io/safetensors.cpp)
- [mlx/linalg.cpp](mlx/linalg.cpp)
- [mlx/linalg.h](mlx/linalg.h)
- [python/src/linalg.cpp](python/src/linalg.cpp)
- [python/src/load.cpp](python/src/load.cpp)
- [python/src/load.h](python/src/load.h)
- [python/tests/test_linalg.py](python/tests/test_linalg.py)
- [python/tests/test_load.py](python/tests/test_load.py)
- [tests/linalg_tests.cpp](tests/linalg_tests.cpp)

</details>



This page provides a high-level overview of supplementary APIs and utilities available in MLX, covering I/O and serialization, model export, linear algebra, Fast Fourier Transforms (FFT), einsum, random number generation, distributed computing, optimizers, training utilities, and memory/stream management. Each section briefly introduces the core functionality and links to dedicated child pages for in-depth documentation.

## I/O, Serialization and Export

MLX provides robust capabilities for saving and loading array data and models, supporting formats like NumPy's `.npy` and `.npz`, as well as specialized formats like `safetensors` and `GGUF`. Furthermore, computation graphs and functions can be exported and imported using serialization hooks [python/tests/test_export_import.py:33-36]().

The core `save` and `load` APIs manage single arrays in `.npy` format [mlx/io/load.cpp:144-226](), while collections of arrays are handled via `.npz` [python/src/load.cpp:215-239](). Model weights and metadata are efficiently serialized using `safetensors` [mlx/io/safetensors.cpp:111-214]() and `GGUF`.

Title: Serialization and I/O Code Entity Flow
```mermaid
graph TD
    "save" --> "mlx::core::save"
    "load" --> "mlx::core::load"
    "save_safetensors" --> "mlx::core::load_safetensors"
    "export_function" --> "mlx::core::export_function"
```

For details, see [I/O, Serialization and Export](#9.1).

Sources:
- [mlx/io/load.cpp:144-226]()
- [mlx/io/safetensors.cpp:111-214]()
- [python/src/load.cpp:215-239]()
- [python/tests/test_export_import.py:33-36]()

## Linear Algebra, FFT, Einsum and Random

The `mlx.core.linalg` submodule implements comprehensive linear algebra routines, including matrix decompositions, norms, solvers, and factorizations [mlx/linalg.h:26-118](). Supported operations include singular value decomposition (`svd`) [mlx/linalg.h:66-70](), QR factorization (`qr`) [mlx/linalg.h:64](), matrix inversion (`inv`) [mlx/linalg.h:72](), Cholesky factorization (`cholesky`) [mlx/linalg.h:78](), and eigenvalue solvers (`eigh`) [mlx/linalg.h:112-113]().

Additionally, MLX provides Fast Fourier Transforms (`fft`, `ifft`, `rfft`, `irfft`), einsum path optimization, and random number generation utilities (`mlx.core.random`) for sampling from uniform, normal, and other statistical distributions.

Title: Linear Algebra Submodule Routing
```mermaid
graph TD
    "norm" --> "mlx::core::linalg::norm"
    "qr" --> "mlx::core::linalg::qr"
    "svd" --> "mlx::core::linalg::svd"
    "inv" --> "mlx::core::linalg::inv"
```

For details, see [Linear Algebra, FFT, Einsum and Random](#9.2).

Sources:
- [mlx/linalg.h:26-118]()
- [python/src/linalg.cpp:23-58]()

## Distributed Computing

MLX supports distributed computing paradigms to scale training and inference workloads across multiple devices and nodes. This infrastructure relies on collective communication primitives to synchronize arrays and gradients efficiently.

Communication backends include MPI, NCCL, and custom ring or JACCL implementations. Multi-process launch utilities coordinate distributed execution across cluster topologies.

For details, see [Distributed Computing](#9.3).

Sources:
- [mlx/backend/cuda/cuda.h:7-8]()

## Optimizers and Training Utilities

The `mlx.optimizers` module offers standard optimization algorithms used to update model parameters during training, such as SGD and Adam. These are paired with learning rate schedulers to dynamically scale step sizes.

The `mlx.utils` namespace provides auxiliary tree manipulation functions (such as `tree_map` and `tree_flatten`) and training helpers like gradient clipping and checkpointing wrappers.

For details, see [Optimizers and Training Utilities](#9.4).

Sources:
- [mlx/utils.h:10-10]()

## Memory Management and Streams API

MLX exposes fine-grained control over memory allocation and execution streams via Python and C++ APIs. The underlying allocator manages buffer reuse, and users can inspect or set memory limits using functions like `mx.set_memory_limit` and `mx.clear_cache`.

Execution streams and devices can be explicitly manipulated to manage concurrency, synchronization fences, and multi-stream data dependencies.

For details, see [Memory Management and Streams API](#9.5).

Sources:
- [mlx/utils.h:10-10]()

---

