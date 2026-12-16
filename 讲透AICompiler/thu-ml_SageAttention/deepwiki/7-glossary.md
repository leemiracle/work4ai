<!-- source: DeepWiki mcp.deepwiki.com · repo thu-ml/SageAttention · page 7 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [csrc/cp_async.cuh](csrc/cp_async.cuh)
- [csrc/math.cuh](csrc/math.cuh)
- [csrc/mma.cuh](csrc/mma.cuh)
- [csrc/numeric_conversion.cuh](csrc/numeric_conversion.cuh)
- [csrc/permuted_smem.cuh](csrc/permuted_smem.cuh)
- [sageattention/core.py](sageattention/core.py)
- [sageattention/sm80_compile.py](sageattention/sm80_compile.py)
- [sageattention/sm89_compile.py](sageattention/sm89_compile.py)
- [sageattention/sm90_compile.py](sageattention/sm90_compile.py)
- [sageattention3_blackwell/sageattn3/blackwell/api.cu](sageattention3_blackwell/sageattn3/blackwell/api.cu)
- [sageattention3_blackwell/setup.py](sageattention3_blackwell/setup.py)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the SageAttention library. It serves as a reference for understanding the quantization strategies, hardware-specific optimizations, and kernel naming conventions.

## Hardware Architectures

SageAttention employs architecture-specific kernels to leverage specialized hardware features like Tensor Cores and TMA (Tensor Memory Accelerator).

| Term | Architecture | Compute Capability | Key Features Used |
|:---|:---|:---|:---|
| **SM80** | Ampere | `sm80` | Tensor Cores (INT8/FP16), `ldmatrix` [csrc/mma.cuh:30-41](), `cp.async` [csrc/permuted_smem.cuh:27]() |
| **SM86** | Ampere (Consumer) | `sm86` | Optimized via Triton backend in SageAttention [sageattention/core.py:146-147]() |
| **SM89** | Ada Lovelace | `sm89` | FP8 Tensor Cores, FP8 accumulation [sageattention/core.py:148-149]() |
| **SM90** | Hopper | `sm90` | WGMMA (Warpgroup MMA), TMA, FP8 support [sageattention/core.py:150-151]() |
| **SM120** | Blackwell | `sm120` | FP4 Tensor Cores, Microscaling [sageattention3_blackwell/setup.py:66-68]() |

**Sources:** [sageattention/core.py:143-157](), [sageattention3_blackwell/setup.py:59-73](), [csrc/mma.cuh:28-54]()

---

## Quantization Terminology

SageAttention uses various quantization granularities to balance accuracy and hardware efficiency.

### Quantization Granularity
*   **Per-block:** Scales are calculated for each block of the tensor. This is the default for SageAttention V1 and Triton kernels [sageattention/core.py:20-25]().
*   **Per-warp:** Scales are calculated for each warp within a thread block, providing finer precision than per-block. Used in SM120/SM121 dispatch [sageattention/core.py:153-155]().
*   **Per-thread:** Introduced in SageAttention2 to offer even finer granularity while maintaining hardware efficiency [README.md:62](). Implemented in `per_thread_int8_triton` [sageattention/core.py:27]().
*   **Per-channel:** Typically used for FP8 quantization of the Value ($V$) tensor [sageattention/core.py:50]().

### Quantization Types
*   **INT8 Quantization:** Used for $Q$ and $K$ tensors to accelerate the $QK^\top$ matrix multiplication [README.md:27]().
*   **FP8 Quantization:** Used for $P$ (Softmax output) and $V$ tensors [README.md:28](). Supports `e4m3` and `e5m2` formats via PTX instructions [csrc/numeric_conversion.cuh:46-78]().
*   **Microscaling FP4:** A specialized quantization for Blackwell (SM120) that uses microscales to represent values in 4 bits [README.md:15-17]().

**Sources:** [README.md:23-30](), [sageattention/core.py:20-50](), [csrc/numeric_conversion.cuh:46-78]()

---

## Kernel Naming Conventions

The codebase uses a descriptive naming scheme for CUDA kernels registered via `torch.library`.

### Structure: `qk_[quant]_[pv_dtype]_accum_[accum_dtype]_[variant]`

*   **`qk_int8`**: $Q$ and $K$ are INT8 quantized.
*   **`sv_f16` / `sv_f8`**: $S$ (Softmax output, also referred to as $P$) and $V$ are FP16 or FP8.
*   **`accum_f16` / `accum_f32`**: The accumulation register precision for the $PV$ (or $SV$) product.
*   **`inst_buf`**: Indicates the kernel uses an "instant buffer" or specialized shared memory management for accumulation.
*   **`fuse_v_scale`**: Indicates the $V$ tensor's quantization scales are fused into the attention computation [sageattention/sm89_compile.py:5-23]().
*   **`fuse_v_mean`**: Indicates that the mean of $V$ (used in SageAttention2 smoothing) is subtracted and fused into the kernel [sageattention/sm80_compile.py:74-95]().

**Sources:** [sageattention/sm80_compile.py:5-95](), [sageattention/sm89_compile.py:5-66](), [sageattention/sm90_compile.py:5-73]()

---

## Data Layout and Accumulation

### Tensor Layouts
*   **HND**: `(batch, head, seq, dim)`. The internal default layout [sageattention/core.py:83-111]().
*   **NHD**: `(batch, seq, head, dim)`. Common in some transformer implementations; handled by the dispatch layer [sageattention/core.py:109-110]().

### Accumulation Strategies
*   **Two-level Accumulation:** Used in SageAttention2++ to improve accuracy in FP8 MMA and WGMMA by using a mix of FP32 and FP16/FP32 buffers [README.md:29]().
*   **`pv_accum_dtype`**: A parameter in the API to select the strategy:
    *   `fp32`: Standard high-precision accumulation [sageattention/core.py:145]().
    *   `fp32+fp16`: SageAttention2++ strategy for SM89 [sageattention/core.py:149]().
    *   `fp32+fp32`: High-precision strategy for SM90 [sageattention/core.py:151]().

**Sources:** [README.md:29](), [sageattention/core.py:83-157]()

---

## System Mapping Diagrams

### Architecture Dispatch Mapping
This diagram maps the high-level GPU architecture detection to the specific CUDA and Triton kernel implementations.

```mermaid
graph TD
    subgraph "Natural Language / Hardware Space"
        A["Ampere (A100)"]
        B["Ampere (RTX 3090)"]
        C["Ada (RTX 4090)"]
        D["Hopper (H100)"]
        E["Blackwell (B200)"]
    end

    subgraph "Code Entity Space (sageattention/core.py)"
        F["sageattn_qk_int8_pv_fp16_cuda"]
        G["sageattn_qk_int8_pv_fp16_triton"]
        H["sageattn_qk_int8_pv_fp8_cuda"]
        I["sageattn_qk_int8_pv_fp8_cuda_sm90"]
        J["sageattn3_blackwell (Package)"]
    end

    A -->|"arch == 'sm80'"| F
    B -->|"arch == 'sm86'"| G
    C -->|"arch == 'sm89'"| H
    D -->|"arch == 'sm90'"| I
    E -->|"arch == 'sm120'"| J
```
**Sources:** [sageattention/core.py:143-157](), [README.md:34-36]()

### Quantization API Mapping
This diagram maps the logical quantization concepts to the internal functions and CUDA extensions.

```mermaid
graph LR
    subgraph "Quantization Logic"
        Q1["Per-Block INT8"]
        Q2["Per-Thread INT8"]
        Q3["Per-Channel FP8"]
        Q4["Microscaling FP4"]
    end

    subgraph "Implementation Entities"
        F1["quant.py: per_block_int8"]
        F2["triton/quant_per_thread.py"]
        F3["quant.py: per_channel_fp8"]
        F4["fp4quant_cuda (Extension)"]
    end

    Q1 --> F1
    Q2 --> F2
    Q3 --> F3
    Q4 --> F4
```
**Sources:** [sageattention/core.py:20-50](), [sageattention3_blackwell/setup.py:133-146]()

---

## Low-level Components

### Math and MMA Utilities
*   **`ptx_exp2` / `ptx_log2`**: PTX wrappers for hardware-accelerated exponential and logarithm functions used in softmax [csrc/math.cuh:43-57]().
*   **`ldmatrix_m8n8x4`**: Loads data from shared memory to registers in a layout compatible with Tensor Cores [csrc/mma.cuh:94-103]().
*   **`SwizzleMode`**: Defines how shared memory is permuted (`k32B`, `k64B`, `k128B`) to avoid bank conflicts [csrc/permuted_smem.cuh:30-34]().
*   **`floatx4_to_e4m3x4`**: Fused conversion of four floats to four FP8 (E4M3) values using PTX `cvt` instructions [csrc/numeric_conversion.cuh:46-61]().

**Sources:** [csrc/math.cuh:43-57](), [csrc/mma.cuh:94-103](), [csrc/permuted_smem.cuh:30-34](), [csrc/numeric_conversion.cuh:46-61]()