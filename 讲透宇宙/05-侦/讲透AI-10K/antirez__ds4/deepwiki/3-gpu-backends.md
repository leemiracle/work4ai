<!-- source: DeepWiki mcp.deepwiki.com · repo antirez/ds4 · page 3 GPU Backends · fetched 2026-11-19 -->

# GPU Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_gpu.h](ds4_gpu.h)

</details>



The GPU acceleration layer in `ds4` provides high-performance inference across Apple Silicon, NVIDIA, and AMD hardware. It unifies Metal, CUDA, and ROCm execution behind a common C interface defined in `ds4_gpu.h` [ds4_gpu.h:1-12](), allowing the core inference engine in `ds4.c` to remain platform-agnostic while executing hardware-optimized kernels.

Sources: [ds4_gpu.h:1-12]()

---

## Shared GPU Interface (`ds4_gpu.h`)

The shared abstraction layer manages device memory allocation, command queue scheduling, and weight mapping. Tensors (`ds4_gpu_tensor`) remain resident on the device across the entire prefill and decode sequence [ds4_gpu.h:17-25](). Key functions include tensor lifecycle management (`ds4_gpu_tensor_alloc`, `ds4_gpu_tensor_alloc_managed`) [ds4_gpu.h:72-73](), command batching (`ds4_gpu_begin_commands`, `ds4_gpu_flush_commands`) [ds4_gpu.h:102-104](), and specialized operations like `ds4_gpu_moe_handoff_pack_tensor` [ds4_gpu.h:87-93]() for Mixture-of-Experts (MoE) streaming and tensor parallelism.

#### Code Entity Map: Unified GPU Abstraction

```mermaid
graph TD
    subgraph "Core Engine Space"
        A["ds4_engine_forward"] --> B["ds4_gpu_begin_commands"]
        B --> C["ds4_gpu_tensor_alloc"]
        C --> D["ds4_gpu_moe_handoff_pack_tensor"]
        D --> E["ds4_gpu_flush_commands"]
    end

    subgraph "Interface Space (ds4_gpu.h)"
        B_IF["ds4_gpu_begin_commands"]
        C_IF["ds4_gpu_tensor_alloc"]
        D_IF["ds4_gpu_moe_handoff_pack_tensor"]
        E_IF["ds4_gpu_flush_commands"]
    end

    subgraph "Backend Runtime Space"
        M["ds4_metal.m"]
        CU["ds4_cuda.cu"]
        RO["ds4_rocm.cu"]
    end

    B --- B_IF
    C --- C_IF
    D --- D_IF
    E --- E_IF

    B_IF --> M
    C_IF --> M
    D_IF --> M
    E_IF --> M

    B_IF --> CU
    C_IF --> CU
    D_IF --> CU
    E_IF --> CU

    B_IF --> RO
    C_IF --> RO
    D_IF --> RO
    E_IF --> RO
```
Sources: [ds4_gpu.h:46-105]()

---

## Metal Runtime and Tensor API

The Metal backend (`ds4_metal.m` / `ds4_metal.h`) provides the acceleration layer for Apple Silicon using Objective-C and Metal compute shaders. It handles device and command-queue initialization, zero-copy GGUF weight mapping via Metal buffers, expert streaming caches for MoE models, and timeline profiling hooks. Specific Metal-only features include `ds4_gpu_v41_off` for DeepSeek V4.1 fast path opt-outs [ds4_gpu.h:49-63]() and parallel FFN execution functions like `ds4_gpu_parallel_ffn_start` [ds4_gpu.h:110-124](). Shaders are organized into dedicated files covering attention (`flash_attn.metal`), quantization (`dsv4_kv.metal`, `dsv4_rope.metal`), MoE (`moe.metal`), dense projections (`dense.metal`), and utilities (`norm.metal`, `softmax.metal`).

For details, see [Metal Runtime and Tensor API](#3.1).

Sources: [ds4_gpu.h:48-70](), [ds4_gpu.h:107-169]()

---

## CUDA Backend

The CUDA backend (`ds4_cuda.cu`) supports NVIDIA hardware with specialized lifecycle management, device/managed/pinned allocation tiers, and zero-copy weight mapping via `cudaHostRegister`. It includes optimized prefill and decode attention kernels, YaRN RoPE scaling, MoE router top-k operations, and decode-island graph capture. Multi-GPU tensor parallelism and expert parallelism are orchestrated through dedicated placement tables, alongside vendored `llama.cpp` MMQ prefill routines (`cuda/mmq/`).

For details, see [CUDA Backend](#3.2).

---

## ROCm / HIP Backend

The ROCm backend (`ds4_rocm.cu`) targets AMD Linux environments—most notably Strix Halo (`gfx1151`) APUs—using a CUDA-to-HIP compatibility shim (`ds4_rocm.h`). It integrates `rocBLAS`, `hipBLASLt`, and `rocWMMA` primitives for high-throughput matrix multiplication and quantized execution, while adapting custom MoE routers, KV compressors, and GLM 5.3 KDA recurrent kernels.

For details, see [ROCm / HIP Backend](#3.3).

---

#### Backend Capability Matrix

```mermaid
graph LR
    subgraph "Backend Capabilities"
        M["Metal (Apple Silicon)"] --> |"Unified Memory & Zero-Copy"| T1["Graph Batching & TP"]
        M --> FFN["Parallel FFN (ds4_gpu_parallel_ffn_start)"]
        CU["CUDA (NVIDIA Linux)"] --> |"Graph Capture & P2P RDMA"| T2["MMQ / Multi-GPU TP"]
        RO["ROCm (AMD Strix Halo)"] --> |"hipBLASLt & rocWMMA"| T3["gfx1151 Tuning"]
    end
```
Sources: [ds4_gpu.h:107-169]()

---

