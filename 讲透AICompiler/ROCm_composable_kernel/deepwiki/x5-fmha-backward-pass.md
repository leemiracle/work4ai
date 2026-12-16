<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page FMHA Backward Pass · fetched 2026-11-17 -->

# FMHA Backward Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py](example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py)
- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py](example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py)
- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py](example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py)
- [example/ck_tile/01_fmha/codegen/ops/fmha_pagedkv_prefill.py](example/ck_tile/01_fmha/codegen/ops/fmha_pagedkv_prefill.py)
- [example/ck_tile/01_fmha/example_fmha_bwd.cpp](example/ck_tile/01_fmha/example_fmha_bwd.cpp)
- [example/ck_tile/01_fmha/fmha_bwd.hpp](example/ck_tile/01_fmha/fmha_bwd.hpp)
- [example/ck_tile/01_fmha/fmha_bwd_runner.hpp](example/ck_tile/01_fmha/fmha_bwd_runner.hpp)
- [example/ck_tile/01_fmha/generate.py](example/ck_tile/01_fmha/generate.py)
- [include/ck_tile/ops/fmha/kernel/fmha_bwd_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_bwd_kernel.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dot_do_o.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dot_do_o.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_kr_ktr_vr.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_kr_ktr_vr.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_kr_ktr_vr_iglp.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_kr_ktr_vr_iglp.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_selector.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_selector.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_trload_kr_ktr_vr.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_trload_kr_ktr_vr.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_trload_qr_qtr_dor.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_trload_qr_qtr_dor.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_problem.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_problem.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_trload_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_trload_default_policy.hpp)
- [library/src/tensor_operation_instance/gpu/mha/CMakeLists.txt](library/src/tensor_operation_instance/gpu/mha/CMakeLists.txt)
- [test/ck_tile/fmha/test_fmha_bwd.cpp](test/ck_tile/fmha/test_fmha_bwd.cpp)

</details>





## Purpose and Scope

This document explains the backward pass implementation of the Fused Multi-Head Attention (FMHA) operation in the Composable Kernel (CK) library. The FMHA backward pass computes gradients of the Query (dQ), Key (dK), and Value (dV) tensors based on the incoming gradient dO and other forward pass outputs. This page covers the three-stage kernel pipeline, workspace management, deterministic versus non-deterministic execution modes, kernel instance generation, and runtime dispatch logic.

For details on the FMHA forward pass, see [4.2.2 FMHA Forward Operations]. For the Python-based code generation system, see [4.2.1 FMHA Code Generation System]. Specialized attention variants are covered in [4.2.4 FMHA Specialized Variants].

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:1-50]()  
[example/ck_tile/01_fmha/fmha_bwd.hpp:1-172]()  
[include/ck_tile/ops/fmha/kernel/fmha_bwd_kernel.hpp:1-162]()

---

## Backward Pass Overview

The backward FMHA pass computes gradients (dQ, dK, dV) from forward inputs and the gradient of output (dO). It also optionally computes dBias when attention bias is present. The inputs and outputs are:

```plaintext
Inputs: Q, K, V, O, dO, LSE (log-sum-exp from forward pass)
Outputs: dQ, dK, dV, optional dBias
```

The backward computation logically performs:

1. Recompute scaled attention scores \( S = \frac{Q \times K^T}{\sqrt{hdim}} \)
2. Recover probabilities \( P = \text{softmax}(S) \) using stored LSE values
3. Compute gradients:
   - \( dV = P^T \times dO \)
   - \( dP = dO \times V^T \)
   - \( dS = \text{softmax backward calc}(dP, P) \)
   - \( dK = dS^T \times Q \)
   - \( dQ = dS \times K \)

To optimize memory usage, the forward \( S \) and \( P \) are not stored but recomputed. The backward kernel uses multiple GEMM (matrix multiplication) operations and per-row accumulations.

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:181-203]()  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:240-245]()  
[include/ck_tile/ops/fmha/kernel/fmha_bwd_kernel.hpp:41-51]()

---

## Three-Stage Pipeline Architecture

The backward pass is split into three GPU kernel stages to improve performance and resource utilization:

```mermaid
graph LR
    subgraph stage1["Stage 1: dot_do_o"]
        D1i["Inputs: dO, O, LSE"]
        D1c["Compute row-wise dot product D[i] = sum_j(dO[i,j] * O[i,j])"]
        D1o["Output: D"]
        D1i --> D1c --> D1o
    end
    subgraph stage2["Stage 2: dq_dk_dv"]
        D2i["Inputs: Q, K, V, dO, D, LSE"]
        D2r["Recompute attention scores S and P"]
        D2c["Compute gradients dV, dP, dS, dK, dQ_acc (accumulator precision)"]
        D2o["Outputs: dK, dV, dQ_acc"]
        D2i --> D2r --> D2c --> D2o
    end
    subgraph stage3["Stage 3: convert_dq (optional)"]
        D3i["Input: dQ_acc (accumulator precision)"]
        D3c["Convert dQ_acc to dQ (output precision fp16/bf16)"]
        D3o["Output: dQ"]
        D3i --> D3c --> D3o
    end
    D1o -.-> D2i
    D2o -.-> D3i
```

- **Stage 1 (dot_do_o kernel):** Computes element-wise dot products of dO and O along feature dimension to produce per-row scalar \(D\), used for softmax gradient.
- **Stage 2 (dq_dk_dv kernel):** The core kernel which recomputes attention probabilities and runs 5 GEMMs to compute gradients:
  - dV, dP, dS, dK and dQ in accumulator (float) precision.
- **Stage 3 (convert_dq kernel):** Optional cast from high precision accumulator dQ to desired output precision.

This separation allows independent kernel optimization, efficient workspace allocation, and easy support for deterministic modes.

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:181-203]()  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:225-233]()  
[include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_selector.hpp:14-54]()

---

## Kernel Implementation and GEMM Operations

The main backward kernel (`fmha_bwd_dq_dk_dv`) performs 5 GEMM operations to compute gradients from recomputed softmax:

| GEMM ID | Operation               | Purpose                 | Dimensions                                   |
|---------|-------------------------|-------------------------|----------------------------------------------|
| 0       | \(Q \times K^T \to S\)  | Recompute scores        | \([seqlen_q, hdim_q]\times[seqlen_k, hdim_q]^T = [seqlen_q, seqlen_k]\) |
| 1       | \(P^T \times dO \to dV\)| Gradient of Value       | \([seqlen_k, seqlen_q]\times[seqlen_q, hdim_v] = [seqlen_k, hdim_v]\)   |
| 2       | \(dO \times V^T \to dP\)| Gradient of probability | \([seqlen_q, hdim_v]\times[hdim_v, seqlen_k] = [seqlen_q, seqlen_k]\)   |
| 3       | \(dS^T \times Q \to dK\)| Gradient of Key         | \([seqlen_k, seqlen_q]\times[seqlen_q, hdim_q] = [seqlen_k, hdim_q]\)   |
| 4       | \(dS \times K \to dQ\)  | Gradient of Query       | \([seqlen_q, seqlen_k]\times[seqlen_k, hdim_q] = [seqlen_q, hdim_q]\)   |

These GEMMs are orchestrated with warp division and block tiling strategies to maximize GPU efficiency.

### Tile Configuration

The kernel configurations are encapsulated in `FmhaBwdDQDKDVTileSize` structures describing block and warp tile sizes, vectorization, and occupancy. This tile size is fed into the `BlockFmhaBwdDQDKDVPipeline` class template which dispatches computation.

```mermaid
graph TB
    subgraph TileSizeConfig["FmhaBwdDQDKDVTileSize"]
        BlockTile["Block Tile Sizes:\n- F_bm0 (Q seqlen tile)\n- F_bn0 (K seqlen tile)\n- F_bk0..F_bk4 (GEMM unroll dims)\n- F_bhdq, F_bhdv (head dims)"]
        WarpConfig["Warp Config:\n- F_rm0,rn0,rk0 (GEMM0/2 warps)\n- F_rm1,rn1,rk1 (GEMM1/3 warps)\n- F_rm2,rn2,rk2 (GEMM4 warps)"]
        WarpTile["Warp Tile Sizes:\n - F_wm0,w_wn0,w_k0\n - F_wm1,w_wn1,w_k1"]
        Occupancy["Occupancy:\n- F_occupancy\n- Max sequence lengths"]
    end

    TileSizeConfig --> BlockFmhaBwdDQDKDVPipeline
    BlockFmhaBwdDQDKDVPipeline --> FmhaBwdDQDKDVKernel
```

### Data Type Configuration

`FmhaBwdTypeConfig` associates input and output data types, accumulation types, and intermediate types. This supports flexible precision modes (fp32, fp16, bf16) and consistent handling of accumulator precision.

| Config Name           | Description                          |
|-----------------------|------------------------------------|
| QDataType, KDataType, VDataType | Input queries, keys, values          |
| GemmDataType          | GEMM computation type (accumulation) |
| LSEDataType           | Log-sum-exp type (softmax scale)  |
| AccDataType, DDataType | Accumulator types (float usually)  |
| BiasDataType, BiasGradDataType | Attention bias data and gradient type |
| ODataType, OGradDataType | Forward output and its gradient    |
| QGradDataType, KGradDataType, VGradDataType | Gradient output tensors            |

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:71-95]()  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:246-282]()  
[example/ck_tile/01_fmha/fmha_bwd.hpp:58-119]()

---

## Code Generation and Kernel Instantiation

Kernel instances for the backward pass are generated via the Python-based code generation system under `example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py`. The code generator produces backward kernels targeting diverse configurations based on:

- Data types (fp16, bf16, fp32)
- Head dimension sizes
- Padding (head dim padding flags)
- Bias and dropout enable/disable variants
- Masking modes (causal, generic masks)
- Deterministic vs. non-deterministic execution
- Usage of transpose-load (TR Load) instructions on gfx9.5+ architectures
- Execution mode (batch vs group)

```mermaid
graph TB
    subgraph PythonCodeGen["Code Generation"]
        GetTiles["get_dq_dk_dv_tiles() → TileSize list"]
        GetPipelines["get_pipelines() → Pipeline config list (pads, bias, mask, dropout)"]
        GetModes["Modes: batch/group"]
        GenerateInstances["generate_bwd_instances()"]
        GetTiles --> GenerateInstances
        GetPipelines --> GenerateInstances
        GetModes --> GenerateInstances
    end
    
    subgraph GeneratedOutput["Generated C++ Kernel Files"]
        DotDoOKernels["fmha_bwd_dot_do_o_*.cpp (Stage 1 kernels)"]
        DqDkDvKernels["fmha_bwd_dq_dk_dv_*.cpp (Stage 2 kernels)"]
        ConvertDqKernels["fmha_bwd_convert_dq_*.cpp (Stage 3 kernels)"]
        ApiFile["fmha_bwd_api.cpp (Runtime dispatch)"]
    end
    
    GenerateInstances --> DotDoOKernels
    GenerateInstances --> DqDkDvKernels
    GenerateInstances --> ConvertDqKernels
    GenerateInstances --> ApiFile
    
    subgraph RuntimeDispatch["Runtime Kernel Dispatch"]
        Traits["trait types per kernel:\n- fmha_bwd_dot_do_o_traits\n- fmha_bwd_dq_dk_dv_traits\n- fmha_bwd_convert_dq_traits"]
        Args["fmha_bwd_args (runtime tensor pointers, dim info, strides)"]
        DispatchFunc["fmha_bwd<2>() template dispatcher"]
        Traits --> DispatchFunc
        Args --> DispatchFunc
    end
    
    ApiFile --> DispatchFunc
```

**Kernel Filename Pattern:**

Backward kernels have names that encode parameterization, e.g.:

```
fmha_bwd_d128_fp16_batch_b32x128x64x32x64x32x32x64x64_pd8_nbias_ndbias_nmask_ndropout_ndeterministic_ntrload.cpp
```

**Trait Types:**

- `fmha_bwd_dot_do_o_traits_<...>` — stage 1 specs  
- `fmha_bwd_dq_dk_dv_traits_<...>` — stage 2 specs including padding, bias, mask, dropout flags  
- `fmha_bwd_convert_dq_traits_<...>` — stage 3 specs including deterministic flag and tile sizes

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:285-403]()  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:121-133]()  
[example/ck_tile/01_fmha/fmha_bwd.hpp:129-171]()

---

## Pipeline Variants and Features

The FMHA backward pipeline supports various features controlled via template parameters:

| Feature           | Description                                                | Enabled Via                                   |
|-------------------|------------------------------------------------------------|-----------------------------------------------|
| Padding           | Handle cases with head dimension or sequence length not multiple of vector widths | `F_dpad`, `F_dvpad`                             |
| Bias Gradient     | Compute gradient of attention bias                         | `F_dbias` flag, `BiasGradDataType`             |
| Masking           | Attention mask types (causal, generic, window)            | `FmhaMask` template type                        |
| Dropout Gradient  | Gradient computation through dropout                       | `FmhaDropout` template type                     |
| Deterministic Execution | Enforce bit-exact reproducibility with atomic reductions | `deterministic=true` flag                       |
| Transpose-Load (TR Load) | Optimize loads of Q,K,V on gfx950+ hardware using special instructions | `F_trload` flag                                 |
| Group vs Batch Mode | Operation mode for packed batch/group inputs             | `kIsGroupMode`                                    |

### Deterministic Mode

- When `deterministic=true`, the kernel enforces atomic addition to accumulate gradients, ensuring reproducibility regardless of thread scheduling.
- Useful for debugging, validation, and compliance with certain training frameworks.
- Non-deterministic mode uses faster accumulation without atomics, possibly yielding minor floating point differences.

### Tile Size and Pipeline Selection by Data Type

Tile sizes and selected kernels vary by data type and hardware:

```mermaid
graph LR
    DataType["Input Data Type"]
    FP16_BF16["FP16/BF16 Tiles"]
    FP32["FP32 Tiles"]
    TRLOAD["TR Load Tiles (gfx950+)"]

    FP16_BF16 --> T16_1["32x128x32 tiles (small batch)"]
    FP16_BF16 --> T16_2["32x128x64 tiles (medium hdim)"]
    FP16_BF16 --> T16_3["16x128x128 tiles (large hdim)"]
    FP16_BF16 --> T16_4["16x64x256 tiles (very large hdim)"]

    FP32 --> T32_1["32x128x32 tiles (standard)"]
    FP32 --> T32_2["16x64x64 tiles (medium)"]
    FP32 --> T32_3["16x64x128 tiles (large)"]

    Hardware["GPU Hardware"]
    Hardware -->|gfx950+| TRLOAD
    TRLOAD --> TTR_1["32x128x64 warp tile 32"]
    TRLOAD --> TTR_2["32x128x128 warp tile 32"]
    TRLOAD --> TTR_3["32x16x64 occupancy 2"]
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:407-687]()  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:63-68]()

---

## Workspace Management

The backward pass requires both host-side and GPU-side workspace buffers for intermediate data:

- **Host Workspace:**
  - Arrays for per-batch splits and offsets (`nsplits`, `dq_acc_offsets`, etc.)
  - Per-CU dispatch state in group-mode deterministic persistent scheduling
- **GPU Workspace:**
  - `dq_acc`: intermediate accumulator tensor for dQ in float precision (optional)
  - Precomputed arrays for split counts and batch metadata (group mode deterministic)

The `FmhaBwdWorkspaceManager` template class manages workspace sizes, offsets, and pointers depending on compilation-time flags (`kIsGroupMode`, `kIsDeterministic`, `kUseQrQtrDorPipeline`).

Workspace size is aligned and padded to 4K pages to assist memory mapping.

Sources:  
[include/ck_tile/ops/fmha/kernel/fmha_bwd_kernel.hpp:90-161]()

---

## API Dispatch and Runtime Kernel Selection

At runtime, the FMHA backward dispatch (`fmha_bwd<2>()`) performs a cascading series of trait and capability checks to select the best kernel instance:

```mermaid
graph TB
    Entry["fmha_bwd<2>(traits, args, stream_config)"]
    HWCheck{"Supports TR Load?"}
    TypeCheck{"Data Type match?"}
    DimCheck{"hdim_q/v fit tile?"}
    ModeCheck{"Group Mode match?"}
    MaskCheck{"Mask Type match?"}
    BiasCheck{"Bias presence and dbias use?"}
    DropoutCheck{"Dropout enabled?"}
    PaddingCheck{"Sequence and Head Dimension padding?"}
    DeterministicCheck{"Deterministic mode?"}
    Launch["Launch 3-stage kernel (dot_do_o, dq_dk_dv, convert_dq)"]

    Entry --> HWCheck --> TypeCheck --> DimCheck --> ModeCheck --> MaskCheck --> BiasCheck --> DropoutCheck --> PaddingCheck --> DeterministicCheck --> Launch
```

- The dispatch validates hardware support, data types, dimensions, mode, mask, bias, dropout, padding, and determinism.
- It first tries specialized kernels with padding handling and specific tile sizes.
- If no kernel matches, it falls back to more generic or smaller tile size kernels.
- The dispatch triggers a sequence of launches for the three backward kernels in order.

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:215-233]()  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:226-227]()  
[example/ck_tile/01_fmha/fmha_bwd.hpp:129-171]()  

---

## Memory Layout and Strides

The FMHA backward pass supports two execution modes affecting tensor memory layout:

- **Batch Mode:**
  - Fixed batch size with regular 4D tensors:
    ```
    Q:  [batch, seqlen_q, nhead_q, hdim_q]  or  [batch, nhead_q, seqlen_q, hdim_q]
    K:  [batch, seqlen_k, nhead_k, hdim_q]  or  [batch, nhead_k, seqlen_k, hdim_q]
    V:  [batch, seqlen_k, nhead_k, hdim_v]  or  [batch, nhead_k, seqlen_k, hdim_v]
    O:  [batch, seqlen_q, nhead_q, hdim_v]  or  [batch, nhead_q, seqlen_q, hdim_v]
    dO: [batch, seqlen_q, nhead_q, hdim_v]  or  [batch, nhead_q, seqlen_q, hdim_v]

    dQ, dK, dV outputs use the same layouts respectively.
    ```
- **Group Mode:**
  - Concatenated sequences with sequence start pointers (`seqstart_q_ptr`, `seqstart_k_ptr`) defining variable lengths and padding.
  - Allows packing sequences of variable length per batch.
  
Stride configuration for each tensor is passed in `fmha_bwd_args` structure, defining:

- Element strides (inner dimension)
- Head dimension strides (nhead separation)
- Batch strides (for batch mode)

This supports flexible layouts and branching logic for padding.

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:34-94]()  
[example/ck_tile/01_fmha/fmha_bwd.hpp:129-172]()

---

## Performance Optimizations

The backward pass involves high arithmetic intensity and careful balance between memory bandwidth and compute:

- **LDS Usage:**  
  Shared local memory holds intermediate matrices for recomputing softmax, enabling fast reuse and warp-level synchronization.

- **Register Pressure:**  
  Running 5 GEMMs in tandem places demands on register count. Tiling and warp distribution minimize spilling.

- **Memory Bandwidth:**  
  Multiple reads of Q, K, V, dO tensors are necessary; caching and prefetching improve performance.

- **Occupancy Control:**  
  `F_occupancy` parameter allows tuning waves per Compute Unit. Typical values range from 1 (low) to 4 (high).

Optimization is hardware-aware, with certain pipelines disabled or enabled based on gfx9.5 vs gfx11/12 architectural features.

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:272-281]()  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:407-760]()

---

# Summary Diagram: Natural Language Concepts to Code Entities

```mermaid
graph LR
    Concept1["FMHA Backward Pass"]
    Process1["3-Stage Kernel Pipeline"]
    Stage1["Stage 1: dot_do_o kernel"]
    Stage2["Stage 2: dq_dk_dv kernel"]
    Stage3["Stage 3: convert_dq kernel (optional)"]    
    Workspace["Workspace Management"]
    Generation["Kernel Generation (Python)"]
    Dispatch["Runtime Dispatch fmha_bwd<2>()"]

    Concept1 --> Process1
    Process1 --> Stage1
    Process1 --> Stage2
    Process1 --> Stage3

    Concept1 --> Workspace
    Concept1 --> Generation
    Concept1 --> Dispatch

    Stage1 -.->|fmha_bwd_dot_do_o_traits_<>| Generation
    Stage2 -.->|fmha_bwd_dq_dk_dv_traits_<>| Generation
    Stage3 -.->|fmha_bwd_convert_dq_traits_<>| Generation

    Workspace -.->|FmhaBwdWorkspaceManager| Stage2

    Dispatch -.->|Kernel selection based on traits| Stage1
    Dispatch -.->|Kernel selection based on traits| Stage2
    Dispatch -.->|Kernel selection based on traits| Stage3

classDef cls fill:#fff,stroke:#000,stroke-width:0.5px;
class Concept1,Process1,Stage1,Stage2,Stage3,Workspace,Generation,Dispatch cls
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:1-150]()  
[example/ck_tile/01_fmha/fmha_bwd.hpp:120-171]()  
[include/ck_tile/ops/fmha/kernel/fmha_bwd_kernel.hpp:90-161]()  
[example/ck_tile/01_fmha/fmha_bwd_runner.hpp:79-106]()

---

# Summary Diagram: Key Code Entities and Their Relations in FMHA Backward Pass

```mermaid
graph TB
    subgraph PythonGen["Python CodeGen (example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py)"]
        Tiles["get_dq_dk_dv_tiles()"]
        Pipelines["get_pipelines()"]
        Instances["generate_bwd_instances()"]
        TraitsFile["fmha_bwd_traits.hpp (Generated)"]
        CppCode["Backward Kernels (fmha_bwd_*.cpp)"]
        ApiCpp["fmha_bwd_api.cpp"]
    end

    subgraph KernelCode["Kernel Implementation (include/ck_tile/ops/fmha)"]
        KernelClass["FmhaBwdDQDKDVKernel"]
        PipelineSelector["BlockFmhaBwdDQDKDVPipelineSelector"]
        WorkspaceManager["FmhaBwdWorkspaceManager"]
        TraitsStruct["fmha_bwd_dq_dk_dv_traits_<...>"]
    end

    subgraph HostApi["Runtime Host API"]
        DispatchFunc["fmha_bwd<2> dispatcher (fmha_bwd.hpp)"]
        RunFunc["fmha_bwd_run() (fmha_bwd_runner.hpp)"]
    end

    Tiles --> Instances
    Pipelines --> Instances
    Instances --> TraitsFile
    Instances --> CppCode
    Instances --> ApiCpp

    TraitsFile --> KernelClass
    TraitsFile --> PipelineSelector
    KernelClass --> WorkspaceManager
    PipelineSelector --> KernelClass
    TraitsStruct --> KernelClass

    DispatchFunc --> TraitsStruct
    DispatchFunc --> KernelClass
    DispatchFunc --> WorkspaceManager
    RunFunc --> DispatchFunc
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:10-150]()  
[include/ck_tile/ops/fmha/kernel/fmha_bwd_kernel.hpp:1-162]()  
[include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_selector.hpp:5-59]()  
[example/ck_tile/01_fmha/fmha_bwd_runner.hpp:53-106]()  
[example/ck_tile/01_fmha/fmha_bwd.hpp:129-171]()

---

# References

- `example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py`
- `example/ck_tile/01_fmha/fmha_bwd.hpp`
- `include/ck_tile/ops/fmha/kernel/fmha_bwd_kernel.hpp`
- `include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_selector.hpp`
- `example/ck_tile/01_fmha/fmha_bwd_runner.hpp`
- `test/ck_tile/fmha/test_fmha_bwd.cpp` (for test coverage and correctness validation)

---

This concludes the detailed technical overview of FMHA backward pass in the Composable Kernel library.

---

