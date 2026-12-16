<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MSA · page 6 Glossary · fetched 2026-12-14 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [python/fmha_sm100/api.py](python/fmha_sm100/api.py)
- [python/fmha_sm100/csrc/fmha_sm100_inst.jinja](python/fmha_sm100/csrc/fmha_sm100_inst.jinja)
- [python/fmha_sm100/csrc/fmha_sm100_params.h](python/fmha_sm100/csrc/fmha_sm100_params.h)
- [python/fmha_sm100/csrc/fmha_sm100_reduction.cu](python/fmha_sm100/csrc/fmha_sm100_reduction.cu)
- [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja](python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja)
- [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp](python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp)
- [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp](python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp)
- [python/fmha_sm100/csrc/sparse_topk_select.cu](python/fmha_sm100/csrc/sparse_topk_select.cu)
- [python/fmha_sm100/cute/src/common/tile_scheduler.py](python/fmha_sm100/cute/src/common/tile_scheduler.py)
- [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py](python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py)
- [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py](python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu](python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/tile_scheduler.py](python/fmha_sm100/cute/src/sm100/fwd_decode/tile_scheduler.py)
- [python/fmha_sm100/jit.py](python/fmha_sm100/jit.py)
- [python/fmha_sm100/sparse.py](python/fmha_sm100/sparse.py)
- [scripts/warmup_fmha_sm100.py](scripts/warmup_fmha_sm100.py)

</details>



This page provides definitions for codebase-specific terms, hardware concepts, and data formats used within the MiniMax Sparse Attention (MSA) library. It serves as a technical reference for onboarding engineers to navigate the dual-stack architecture (csrc JIT and CuTe-DSL).

## Core Concepts

### csrc JIT Stack
The JIT-compiled stack focused on dense FMHA and the `sparse_topk_select` indexer. It uses Jinja2 templates to generate C++/CUDA source code at runtime, which is then compiled using `nvcc` and `ninja` [python/fmha_sm100/jit.py:12-22]().

### CuTe-DSL Stack
A stack built using the NVIDIA CuTe Domain Specific Language (via `nvidia-cutlass-dsl`). It implements block-sparse attention kernels for prefill and decode, supporting advanced quantization formats like NVFP4 and FP4 [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:4-14]().

### Proxy-to-Sparse Pipeline
A two-stage execution flow:
1.  **Proxy Pass**: A dense attention pass on a low-dimension "proxy" slice of Query/Key to compute block-level scores (`max_score`) [README.md:78-90]().
2.  **Sparse Pass**: Uses the top-K selected indices from the proxy pass to perform full-dimension attention only on relevant KV blocks [README.md:97-108]().

---

## Hardware & Compilation Terms

| Term | Definition | Code Reference |
|:---|:---|:---|
| **SM100** | NVIDIA Blackwell architecture (SM10.0). The primary target for MSA kernels. | [README.md:28-29]() |
| **TMEM** | Transactional Memory. A Blackwell-specific hardware memory used for storing intermediate attention results (S and O matrices) during MMA operations. | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:145-161]() |
| **TMA** | Tensor Memory Accelerator. Hardware unit for asynchronous multidimensional data movement between Global Memory and Shared Memory/TMEM. | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:40-53]() |
| **JIT Cache** | Directory where compiled `.so` variants are stored (typically `~/.cache/minfer/fmha_sm100`). | [python/fmha_sm100/jit.py:24-39]() |
| **Warp Specialization** | A design pattern where different warps within a CTA are assigned specific roles (e.g., Load, MMA, Softmax, Epilogue) to maximize hardware utilization. | [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp:53-74]() |

**Sources:** [README.md](), [python/fmha_sm100/jit.py](), [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py](), [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp]()

---

## Data Formats & Metadata

### CSR (Compressed Sparse Row)
The CuTe-DSL stack uses CSR metadata to represent block-sparse patterns.
*   `k2q_row_ptr`: Pointers into the indices array for each KV block.
*   `k2q_q_indices`: The indices of Q blocks that attend to a specific KV block.

### NVFP4 / FP4
4-bit floating point formats used for KV cache compression.
*   **NVFP4**: NVIDIA's 4-bit format, often requiring specific dequantization logic in the MMA pipeline [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:74-77]().
*   **128x4 Tiled Layout**: A specific memory layout for scales used in Blackwell 4-bit quantization [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:11-12]().

### Pack Factor
A technique to optimize Grouped Query Attention (GQA) by packing multiple Query heads into a single hardware coordinate when the Q-to-KV ratio is high [python/fmha_sm100/api.py:110-120]().

---

## Software Entities & Scheduling

### Tile Schedulers
Components responsible for mapping hardware CTAs to logical work tiles (batch, head, sequence-block).

*   **Static Scheduler**: Fixed grid-stride assignment.
*   **CLC (Cluster Launch Control)**: Hardware-assisted dynamic scheduling for SM100, using an asynchronous pipeline to fetch the next work tile [python/fmha_sm100/cute/src/common/tile_scheduler.py:35-48]().
*   **Split-KV**: A scheduling mode where the KV sequence is split across multiple CTAs, requiring a final reduction step to merge partial results [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:23-32]().

### Diagram: Execution Pipeline to Code Entities
This diagram maps the conceptual "Proxy-to-Sparse" flow to the specific classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["1. Plan Dense Proxy"]
        B["2. Run Dense Proxy"]
        C["3. Select Top-K"]
        D["4. Plan Sparse Attention"]
        E["5. Run Sparse Attention"]
    end

    subgraph "Code Entity Space"
        A --> FA["fmha_sm100_plan() [python/fmha_sm100/api.py]"]
        B --> FB["fmha_sm100() [python/fmha_sm100/api.py]"]
        C --> FC["sparse_topk_select() [python/fmha_sm100/api.py]"]
        D --> FD["fmha_sm100_plan(kv_block_num=topk)"]
        E --> FE["sparse_fmha() [python/fmha_sm100/sparse_fmha_adapter.py]"]
        
        FB -.-> JIT["FMHAVariantRun [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja]"]
        FE -.-> DSL["SparseAttentionForwardSm100 [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py]"]
    end
```
**Sources:** [python/fmha_sm100/api.py](), [python/fmha_sm100/sparse_fmha_adapter.py](), [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja](), [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py]()

---

## Internal Components Reference

| Entity | Role | File Pointer |
|:---|:---|:---|
| `FMHAVariantManager` | Manages Jinja2 template rendering and Ninja build process for the csrc stack. | [python/fmha_sm100/jit.py:104]() |
| `Sm100FmhaReductionKernel` | CUDA kernel for merging Split-KV partials (O and LSE). | [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:32]() |
| `build_decode_schedule` | GPU kernel that computes the work partition for paged decode. | [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu:98]() |
| `ClcState` | Manages hardware CLC response buffers and mbarrier synchronization. | [python/fmha_sm100/cute/src/common/tile_scheduler.py:35]() |
| `SoftmaxSm100` | DSL-based implementation of the online softmax algorithm for Blackwell. | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:34]() |

### Diagram: Tile Scheduling Data Flow
How the system decides which CTA processes which block of data.

```mermaid
graph LR
    subgraph "Input Metadata"
        SEQ["seqused_k [int32]"]
        Q_LEN["qo_segment_lens [int32]"]
    end

    subgraph "Scheduling Logic"
        SCHED["build_decode_schedule_gpu_kernel [build_decode_schedule.cu]"]
        LPT["SingleTileLPTScheduler [tile_scheduler.py]"]
    end

    subgraph "Output Work Info"
        TILE["WorkTileInfo (block, head, batch, split)"]
        PARAM["FMHACutlassSM100Params [fmha_sm100_params.h]"]
    end

    SEQ --> SCHED
    Q_LEN --> LPT
    SCHED --> TILE
    LPT --> TILE
    TILE --> PARAM
```
**Sources:** [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu](), [python/fmha_sm100/cute/src/common/tile_scheduler.py](), [python/fmha_sm100/csrc/fmha_sm100_params.h]()