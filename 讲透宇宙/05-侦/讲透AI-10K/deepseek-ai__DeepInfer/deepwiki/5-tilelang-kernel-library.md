<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepInfer · page 5 TileLang Kernel Library · fetched 2026-11-19 -->

# TileLang Kernel Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/layers/tilelang_ops/__init__.py](deepinfer/model_executor/layers/tilelang_ops/__init__.py)
- [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py](deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py)

</details>



The TileLang Kernel Library located under `deepinfer/model_executor/layers/tilelang_ops` provides a collection of hardware-accelerated, JIT-compiled kernels implemented using TileLang and `tile_kernels`. It supports heterogeneous hardware backends—specifically NVIDIA CUDA and Huawei Ascend NPU—via a dynamic dispatch mechanism that exposes unified Python interfaces to the model execution layers.

Sources: [deepinfer/model_executor/layers/tilelang_ops/__init__.py:1-1]()

---

## 1. Kernel Dispatch Pattern and Backend Architecture

The kernel library uses a wrapper-and-dispatcher design pattern. High-level model layers import `ops` from `deepinfer.model_executor.layers.tilelang_ops` and invoke functions ending in `_tl`. The dispatcher inspects the active platform configuration and dynamically imports either the `cuda/` or `asc/` backend package, registering all compatible kernel factories into the global namespace.

If a kernel is requested but unavailable on the active backend, the dispatcher raises a `KernelUnavailableError` (subclassing `AttributeError`), which test suites intercept to gracefully skip platform-unsupported tests.

### Dispatch Architecture

```mermaid
graph TD
    ModelLayer["ModelLayer"] -->|Calls ops.xxx_tl| Dispatcher["deepinfer/model_executor/layers/tilelang_ops/ops.py"]
    Dispatcher -->|Reads PLATFORM.tilelang_ops_backend| Selector{Backend}
    Selector -->|cuda| CudaBackend["deepinfer/model_executor/layers/tilelang_ops/cuda/"]
    Selector -->|asc| AscBackend["deepinfer/model_executor/layers/tilelang_ops/asc/"]
    CudaBackend -->|norm_tl| CudaNorm["deepinfer/model_executor/layers/tilelang_ops/cuda/norm.py"]
    AscBackend -->|norm_tl| AscNorm["deepinfer/model_executor/layers/tilelang_ops/asc/norm.py"]
```
*Diagram 1: Dispatch pattern routing model execution requests to hardware-specific backends.*

Sources: [deepinfer/model_executor/layers/tilelang_ops/__init__.py:1-1](), [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py:1-1]()

---

## 2. Kernel Wrapper and Reference Implementations

Each tilelang operation exposes a high-level PyTorch wrapper (such as `norm`) that performs shape normalization, contiguous tensor layout validation, auxiliary buffer allocation, and invocation of the underlying JIT-compiled `_tl` primitive.

### Wrapper Invocation Flow

```mermaid
graph TD
    PyTorchCall["norm() in deepinfer/model_executor/layers/tilelang_ops/norm.py"] --> Validate["_check_vectorized_strides()"]
    Validate --> Alloc["_alloc_fp8_sf()"]
    Alloc --> JitInvoke["ops.norm_tl() JIT Kernel"]
    JitInvoke -->|CUDA Target| CudaImpl["deepinfer/model_executor/layers/tilelang_ops/cuda/norm.py"]
    JitInvoke -->|Ascend Target| AscImpl["deepinfer/model_executor/layers/tilelang_ops/asc/norm.py"]
```
*Diagram 2: Flow from high-level PyTorch wrapper to hardware-specific JIT kernel execution.*

Sources: [deepinfer/model_executor/layers/tilelang_ops/__init__.py:1-1](), [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py:1-1]()

---

## 3. Sub-Topics and Child Pages

For detailed implementation specifics, memory layouts, and benchmark tests, refer to the following child pages:

- **KV Cache Index and Paged Cache Kernels**: For details on sequence indexing, sparse attention indexing, and paged KV cache loading and storage, see [KV Cache Index and Paged Cache Kernels](#5.1).
- **Normalization, Quantization and Fused Transforms**: For details on RMSNorm with FP8 casts, scale factor allocation, and fused multi-operation blocks, see [Normalization, Quantization and Fused Transforms](#5.2).
- **Sampling Kernels**: For details on batch-invariant sampling routines, random number generation, and probability reduction kernels, see [Sampling Kernels](#5.3).

Sources: [deepinfer/model_executor/layers/tilelang_ops/__init__.py:1-1](), [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py:1-1]()

---

