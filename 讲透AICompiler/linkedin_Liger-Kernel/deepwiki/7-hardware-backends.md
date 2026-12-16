<!-- source: DeepWiki mcp.deepwiki.com · repo linkedin/Liger-Kernel · page 7 Hardware Backends · fetched 2026-11-17 -->

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/data/all_benchmark_data.csv](benchmark/data/all_benchmark_data.csv)
- [src/liger_kernel/ops/__init__.py](src/liger_kernel/ops/__init__.py)
- [src/liger_kernel/ops/backends/README.md](src/liger_kernel/ops/backends/README.md)
- [src/liger_kernel/ops/backends/__init__.py](src/liger_kernel/ops/backends/__init__.py)
- [src/liger_kernel/ops/backends/_ascend/__init__.py](src/liger_kernel/ops/backends/_ascend/__init__.py)
- [src/liger_kernel/ops/backends/registry.py](src/liger_kernel/ops/backends/registry.py)
- [src/liger_kernel/ops/cutile/__init__.py](src/liger_kernel/ops/cutile/__init__.py)
- [src/liger_kernel/transformers/functional.py](src/liger_kernel/transformers/functional.py)

</details>



Liger Kernel provides a multi-hardware support architecture that allows optimized kernels to run across different accelerators, including NVIDIA GPUs (CUDA), Ascend NPUs, and future platforms like ROCm and XPU. This is achieved through a modular backend dispatch system that separates the high-level operator logic from hardware-specific implementations.

## Backend Dispatch System

The core of Liger Kernel's multi-hardware support is the implementation registry and dispatch mechanism. This system allows the library to automatically select the most appropriate kernel implementation based on the detected hardware or user preference.

### Core Components

*   **`ImplInfo`**: A dataclass that stores metadata about a specific implementation, including its name, supported devices, and the module path for its operators [src/liger_kernel/ops/backends/registry.py:31-51]().
*   **`register_impl`**: A function used by backends to register themselves during module initialization [src/liger_kernel/ops/backends/registry.py:69-71]().
*   **`select_impl`**: The logic that determines which implementation to use. It first checks for an explicit override via the `LIGER_KERNEL_IMPL` environment variable, then falls back to auto-detection based on `default_devices` [src/liger_kernel/ops/backends/registry.py:74-108]().

### Dispatch Flow

The following diagram illustrates how the system bridges the "Natural Language Space" (user intent/hardware state) to the "Code Entity Space" (specific kernel modules).

**Backend Selection Logic**
```mermaid
graph TD
    A["Import liger_kernel.ops"] --> B["_discover_impls()"]
    B --> C["pkgutil.iter_modules(backends/)"]
    C --> D["register_impl(ImplInfo)"]
    D --> E["_replace_with_impl_ops()"]
    E --> F["infer_device()"]
    F --> G{"LIGER_KERNEL_IMPL set?"}
    G -- "Yes" --> H["select_impl(explicit=env)"]
    G -- "No" --> I["select_impl(default_devices)"]
    H --> J["Import module_path"]
    I --> J
    J --> K["Replace symbols in liger_kernel.ops"]
```
**Sources:** [src/liger_kernel/ops/__init__.py:108-120](), [src/liger_kernel/ops/backends/README.md:43-57](), [src/liger_kernel/ops/backends/registry.py:74-108]()

## Hardware Implementations

Liger Kernel supports two flavors of implementations: **Auto-applied** (hardware-specific defaults) and **Opt-in** (alternative DSLs for existing hardware) [src/liger_kernel/ops/backends/README.md:16-20]().

### Ascend NPU Backend
The Ascend backend is automatically applied when an NPU device is detected [src/liger_kernel/ops/backends/_ascend/__init__.py:7-14](). It includes specialized memory management for the Unified Buffer (UB) and custom tiling strategies to handle NPU-specific grid limits.

For details, see [Ascend NPU Backend](#7.1).

### NVIDIA CUDA Backends
While the default Triton kernels are the primary implementation for NVIDIA hardware, Liger Kernel supports high-performance alternatives:

*   **CuTe DSL and CuTile**: A CUDA-only backend using NVIDIA's Cutlass/CuTe DSL for SM90 (Hopper) and SM100 (Blackwell) specific optimizations [src/liger_kernel/ops/cutile/__init__.py:12-18]().
*   **LigerCute MoE**: Native kernels designed for Mixture of Experts (MoE) architectures, utilizing NVSHMEM for expert-parallelism on Blackwell and Hopper GPUs.

For details, see [CuTe DSL and CuTile Backends](#7.2) and [LigerCute MoE Native Kernels](#7.3).

### Megatron-Core Integration
Liger Kernel provides a dedicated integration layer for Megatron-Core, allowing users to apply optimized kernels (like RMSNorm and CrossEntropy) to Megatron models via monkey-patching or manual specification.

For details, see [Megatron-Core Integration](#7.4).

## Summary of Backend Registry

| Implementation Name | Target Devices | Default Status | Module Path |
| :--- | :--- | :--- | :--- |
| `ascend` | `npu` | Default on NPU | `liger_kernel.ops.backends._ascend.ops` |
| `cutile` | `cuda` | Opt-in | `liger_kernel.ops.cutile.ops` |
| `default` | `cuda`, `rocm`, `xpu` | Default on others | `liger_kernel.ops` |

**Sources:** [src/liger_kernel/ops/backends/_ascend/__init__.py:7-14](), [src/liger_kernel/ops/cutile/__init__.py:12-18](), [src/liger_kernel/ops/backends/README.md:21-41]()

## Implementation Mapping
This diagram shows how specific hardware backends map to the internal `IMPL_REGISTRY`.

**Code Entity Mapping**
```mermaid
classDiagram
    class IMPL_REGISTRY {
        <<dict>>
        "ascend": ImplInfo
        "cutile": ImplInfo
    }
    class ImplInfo {
        +name: str
        +devices: Tuple
        +default_devices: Tuple
        +module_path: str
    }
    class AscendOps {
        <<module>>
        liger_kernel.ops.backends._ascend.ops
    }
    class CuTileOps {
        <<module>>
        liger_kernel.ops.cutile.ops
    }

    IMPL_REGISTRY --> ImplInfo
    ImplInfo ..> AscendOps : module_path
    ImplInfo ..> CuTileOps : module_path
```
**Sources:** [src/liger_kernel/ops/backends/registry.py:31-66](), [src/liger_kernel/ops/backends/_ascend/__init__.py:7-14](), [src/liger_kernel/ops/cutile/__init__.py:12-18]()

---

