<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepInfer · page 7 Platform Abstraction and Native Extensions · fetched 2026-11-19 -->

# Platform Abstraction and Native Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/pybind.cpp](csrc/pybind.cpp)
- [deepinfer/_C/__init__.pyi](deepinfer/_C/__init__.pyi)

</details>



This page provides an architectural overview of how DeepInfer abstracts target hardware platforms—specifically NVIDIA GPUs and Huawei Ascend NPUs—through the `Platform` interface (`deepinfer/platform.py`), unified native C++ extensions (`_C`), IPC memory management, and thread-safe synchronization guards.

For deep technical details, refer to the child pages:
- [Device Memory, IPC and Sync Guards](#7.1)
- [Ascend NPU Backend](#7.2)
- [Profiling and Timers](#7.3)

---

## 1. Platform Dispatch and Environment Configuration (`platform.py`)

DeepInfer detects and manages the target accelerator via `PlatformEnum` and concrete implementations like `PlatformGPU` and `PlatformNPU` defined in `deepinfer/platform.py`. These classes configure backend-specific distributed frameworks (`nccl` vs `hccl`), TileLang compilation targets, FP8 scaling factor data types (`torch.int32` vs `torch.int16`), and environment variables for workers (`deepinfer/worker/runtime_config.py`).

Title: Platform Dispatch and Configuration Flow
```mermaid
graph TD
  A["Entrypoint"] --> B["platform.py"]
  B --> C["PlatformGPU"]
  B --> D["PlatformNPU"]
  C --> E["torch.cuda / nccl"]
  D --> F["torch_npu / hccl / npu_ops"]
  D --> G["libascendcl.so"]
```
Sources: [deepinfer/platform.py:14-182](), [deepinfer/worker/runtime_config.py:29-52]()

---

## 2. Device Memory, IPC and Synchronization Guards

To bypass PyTorch's caching allocator overhead for large tensor allocations (such as KV cache buffers) and to support cross-process peer transfers (Context Parallelism / EP fan-out), DeepInfer provides custom C++ memory routines (`alloc_tensor`, `export_ipc_tensor`, `import_ipc_tensor`) across CUDA and Ascend backends. Additionally, thread-safe sync debug arbiters (`forbid_cuda_sync` and `allow_cuda_sync`) monitor unintended CPU-GPU synchronization bottlenecks.

For comprehensive details, see [Device Memory, IPC and Sync Guards](#7.1).

Title: Memory IPC and Sync Arbiter Architecture
```mermaid
graph TD
  subgraph "Python Layer"
    U["utils.py"] --> F["forbid_cuda_sync"]
    U --> AA["allow_cuda_sync"]
    U --> CW["CudaIPCWrapper"]
  end
  subgraph "Sync Arbiter"
    F --> SA["_SyncDebugArbiter"]
    AA --> SA
    SA --> TC["torch.cuda.set_sync_debug_mode"]
  end
  subgraph "Native C++ Extensions (_C)"
    CW --> CU["cuda_utils.cpp"]
    CW --> AU["asc_utils.cpp"]
    CU --> CM["cuMemAlloc / cudaIpcGetMemHandle"]
    AU --> AM["aclrtMalloc / aclrtIpcMemGetExportKey"]
  end
```
Sources: [deepinfer/utils.py:52-141](), [csrc/cuda_utils.cpp:13-109](), [csrc/asc_utils.cpp:14-115]()

---

## 3. Ascend NPU Backend Abstraction

When running on Huawei Ascend NPUs, `PlatformNPU` patches standard torch behaviors, maps CUDA stream properties to NPU streams, loads `libascendcl.so` dynamically for host memory registration (`aclrtHostRegisterV2`), and directs TileLang operations to the `asc` backend.

For comprehensive details, see [Ascend NPU Backend](#7.2).

Sources: [deepinfer/platform.py:86-182](), [csrc/asc_utils.cpp:1-115]()

---

## 4. Native Extensions Build and Pybind11 Integration (`_C`)

DeepInfer exposes low-level hardware utilities, asynchronous memory copies, and profiling graph timers via compiled C++ stubs (`_C`) built using Pybind11. The core entry point `csrc/pybind.cpp` defines the extension module `TORCH_EXTENSION_NAME` and binds three primary submodules: `cuda_utils`, `engine`, and `graph_timer` [csrc/pybind.cpp:7-16](). Type stubs are defined in `deepinfer/_C/__init__.pyi` to ensure static analysis and autocompletion support [deepinfer/_C/__init__.pyi:1-5]().

For comprehensive details on profiling infrastructure and timer implementations, see [Profiling and Timers](#7.3).

Title: Pybind11 Native Extension Registration
```mermaid
graph TD
  A["csrc/pybind.cpp"] --> B["TORCH_EXTENSION_NAME"]
  B --> C["cuda_utils submodule"]
  B --> D["engine submodule"]
  B --> E["graph_timer submodule"]
  C --> F["deepinfer/_C/__init__.pyi"]
  D --> F
  E --> F
```
Sources: [csrc/pybind.cpp:1-17](), [deepinfer/_C/__init__.pyi:1-5]()

---

