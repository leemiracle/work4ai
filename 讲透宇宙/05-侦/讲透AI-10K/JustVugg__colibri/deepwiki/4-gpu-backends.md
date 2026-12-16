<!-- source: DeepWiki mcp.deepwiki.com · repo JustVugg/colibri · page 4 GPU Backends · fetched 2026-11-19 -->

# GPU Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_BACKENDS.md](GPU_BACKENDS.md)
- [Makefile](Makefile)
- [c/tests/test_v4_cli.py](c/tests/test_v4_cli.py)
- [c/tests/test_v4_ownership.c](c/tests/test_v4_ownership.c)
- [c/tools/clean.py](c/tools/clean.py)
- [c/tools/run_tests.py](c/tools/run_tests.py)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/metal.md](docs/metal.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



The colibrì engine provides optional GPU acceleration backends to offload resident tensors and compute-intensive kernels. While the core engine is designed for high-performance CPU inference with streaming MoE, the GPU backends (CUDA/HIP, Metal, and Vulkan) enable significant speedups by keeping residual layers, attention mechanisms, and resident experts in VRAM.

### Overview of GPU Support

GPU support is opt-in via build-time flags (`CUDA=1`, `HIP=1`, `METAL=1`, or `VK=1`) [Makefile:1-4](). The architecture distinguishes between **Resident Tensors** (stored permanently in VRAM) and **IO Tensors** (streamed from NVMe to RAM).

| Backend | Platform | Primary Technologies | Key Files |
| :--- | :--- | :--- | :--- |
| **CUDA** | NVIDIA | NVCC, Tensor Cores, P2P | [backend_cuda.cu](), [backend_loader.c]() |
| **HIP** | AMD | ROCm, hipBLAS | [backend_cuda.cu]() (via [backend_gpu_compat.h]()) |
| **Metal** | Apple Silicon | Metal Shading Language (MSL) | [backend_metal.mm]() |
| **Vulkan** | Cross-platform | SPIR-V, Compute Shaders | [backend_vulkan.c]() |

---

### System Entity Mapping

The following diagrams bridge the natural language requirements for GPU acceleration to the specific code entities and data structures in the engine.

**Diagram: GPU Tensor Lifecycle and Dispatch**
```mermaid
graph TD
    subgraph "Host Space (colibri.c / quant.h)"
        A["struct QT (Quantized Tensor)"] --> B["QT.cuda (void* DevicePtr)"]
        A --> C["QT.fmt (F32/I4/E8/IQ3)"]
    end

    subgraph "Device Space (backend_cuda.cu / backend_vulkan.c)"
        B --> D["Device Buffer Allocation"]
        D --> E["Weights (Resident)"]
        D --> F["Scales/Zeros"]
    end

    subgraph "Kernel Execution"
        H["coli_cuda_matmul"] --> I["Quantized GEMM Kernels"]
        J["coli_cuda_expert_group"] --> K["Fused MoE Kernel"]
        L["coli_vk_attn_absorb"] --> M["Vulkan SPIR-V Shader"]
    end

    E -- "Dequant-on-use" --> I
    F -- "Scale Application" --> I
    K -- "Async Issue/Take" --> J
```
Sources: [docs/ENVIRONMENT.md:40-44](), [docs/cuda.md:3-7](), [docs/vulkan.md:43-50]()

**Diagram: Multi-GPU and Resident Pipeline**
```mermaid
graph LR
    subgraph "Device Contexts"
        CTX0["DeviceContext[0]"]
        CTX1["DeviceContext[1]"]
    end

    subgraph "Resident Pipeline (COLI_CUDA_PIPE)"
        P1["coli_cuda_pipe_router"]
        P2["pipe_rmsnorm"]
        P3["pipe_gemm"]
    end

    subgraph "Cross-Device Data"
        NC["P2P / Peer Access"]
    end

    CTX0 -- "On-Device Top-K" --> P1
    P1 -- "Residual Stream" --> P2
    CTX0 -- "Expert Accumulation" --> NC
    NC --> CTX1
```
Sources: [docs/cuda.md:120-130](), [docs/ENVIRONMENT.md:65-66](), [GPU_BACKENDS.md:129-135]()

---

### 4.1 CUDA and HIP Backend (backend_cuda.cu)
The NVIDIA/AMD backend provides high-performance kernels for quantized matrix multiplication and fused MoE operations. It supports multi-device setups with peer-to-peer (P2P) memory access for efficient expert accumulation across GPUs [docs/cuda.md:46-51]().

*   **Quantized GEMM:** Implements specialized kernels for `W4A4`, `W4A16`, and grouped `INT4` formats, including the `E8/IQ3` lattice format [docs/cuda.md:128-130]().
*   **Resident Pipeline:** The `COLI_CUDA_PIPE=2` mode keeps the residual stream on-device between layers, minimizing PCIe traffic [docs/cuda.md:120-125]().
*   **Windows DLL Loader:** On Windows, `backend_loader.c` decouples the MinGW-compiled engine from the MSVC-compiled CUDA/HIP DLLs, allowing for a seamless runtime link [GPU_BACKENDS.md:32-38]().

For details, see [CUDA and HIP Backend (backend_cuda.cu)](#4.1).

---

### 4.2 Metal Backend (backend_metal.mm)
The Metal backend is optimized for Apple Silicon and utilizes unified memory to perform zero-copy operations between the CPU and GPU [docs/metal.md:3-7]().

*   **Zero-Copy:** Wraps `malloc`'d slabs into `MTLBuffer` objects for direct GPU access [docs/metal.md:5-7]().
*   **Fused Attention:** Implements custom kernels for MLA (Multi-Head Latent Attention), including `a_qabs` and `a_rope` [docs/metal.md:6-7]().
*   **MoE Async API:** Uses `moe_block_begin/end` to overlap expert loading with GPU computation, improving token throughput [docs/metal.md:44-47]().

For details, see [Metal Backend (backend_metal.mm)](#4.2).

---

### 4.3 Vulkan Backend (backend_vulkan.c)
The Vulkan backend provides cross-platform compute acceleration, supporting hardware from various vendors, including older GPUs dropped by official stacks [docs/vulkan.md:3-7]().

*   **Device Selection:** Automatically picks the most capable discrete or integrated GPU [docs/vulkan.md:17-22]().
*   **VRAM Registry:** Experts are uploaded once at startup into a `VkWArena` suballocator [docs/vulkan.md:47]().
*   **Fused Shaders:** Combines gate, up-projection, and SiLU operations into a single SPIR-V shader pass [docs/vulkan.md:47-49]().

For details, see [Vulkan Backend (backend_vulkan.c)](#4.3).

---

### 4.4 Platform Compatibility and I/O Headers
The GPU backends rely on a suite of compatibility headers to handle cross-platform differences in memory management and file I/O.

*   **compat.h:** Provides shims for `mmap`, `mlock`, and `pread` across Windows, Linux, and macOS [docs/ENVIRONMENT.md:5-7]().
*   **st.h:** Manages `safetensors` shard indexing and prefetching, supporting `O_DIRECT` for high-speed streaming [docs/ENVIRONMENT.md:78-80]().
*   **uring.h:** Enables `io_uring` on Linux for asynchronous expert I/O, critical for maintaining GPU saturation [docs/ENVIRONMENT.md:77-79]().

For details, see [Platform Compatibility and I/O Headers](#4.4).

---

### Build and Linkage Configuration

The following table summarizes the build flags used in the `Makefile` to target different GPU environments.

| Flag | Effect | Toolchain Requirement |
| :--- | :--- | :--- |
| `CUDA=1` | Links `backend_cuda.o` (Linux) | `nvcc` |
| `HIP=1` | Compiles `.cu` as HIP (AMD Linux) | `hipcc` |
| `CUDA_DLL=1` | Builds `coli_cuda.dll` (Windows) | `nvcc` + `cl.exe` |
| `METAL=1` | Enables Metal backend (macOS) | Apple `clang` |
| `VK=1` | Enables Vulkan backend | `libvulkan` + `glslc` |

Sources: [Makefile:1-4](), [GPU_BACKENDS.md:16-20](), [docs/vulkan.md:9-11]()

---

