<!-- source: DeepWiki mcp.deepwiki.com · repo state-spaces/mamba · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mamba_ssm/__init__.py](mamba_ssm/__init__.py)
- [mamba_ssm/distributed/tensor_parallel.py](mamba_ssm/distributed/tensor_parallel.py)
- [mamba_ssm/modules/mamba3.py](mamba_ssm/modules/mamba3.py)
- [mamba_ssm/ops/selective_scan_interface.py](mamba_ssm/ops/selective_scan_interface.py)
- [mamba_ssm/ops/triton/ssd_combined.py](mamba_ssm/ops/triton/ssd_combined.py)
- [mamba_ssm/utils/torch.py](mamba_ssm/utils/torch.py)
- [setup.py](setup.py)

</details>



This glossary provides definitions for codebase-specific terms, mathematical abbreviations, and architectural concepts used within the Mamba repository. It serves as a technical reference for onboarding engineers to navigate the intersection of State Space Model (SSM) theory and high-performance GPU implementation.

## Core SSM Terminology

The following terms refer to the underlying mathematical framework of Structured State Space Models as implemented in the `mamba_ssm` package.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **$A$** | The state transition matrix (often diagonal). It governs how the previous hidden state $h_{t-1}$ evolves to $h_t$. | [mamba_ssm/ops/selective_scan_interface.py:115-120]() |
| **$B$** | The input-to-state projection matrix. In Mamba, this is "selective" (input-dependent). | [mamba_ssm/ops/selective_scan_interface.py:138-142]() |
| **$C$** | The state-to-output projection matrix. Also selective in Mamba. | [mamba_ssm/ops/selective_scan_interface.py:143-144]() |
| **$\Delta$ (Delta)** | The discretization step size. It transforms continuous-time SSM parameters into discrete-time parameters. | [mamba_ssm/ops/selective_scan_interface.py:132-136]() |
| **Selective Scan** | A parallelizable prefix sum operation that computes the hidden states of an SSM across a sequence. | [mamba_ssm/ops/selective_scan_interface.py:23-56]() |
| **Discretization** | The process of converting $(A, B)$ into $(\overline{A}, \overline{B})$ using $\Delta$. Mamba typically uses Zero-Order Hold (ZOH). | [mamba_ssm/ops/selective_scan_interface.py:150-158]() |

## Mamba-Specific Concepts

### Model Generations
*   **Mamba (v1):** The original selective SSM architecture using a specialized CUDA scan kernel. Defined in `Mamba` class [mamba_ssm/modules/mamba_simple.py:4]().
*   **Mamba-2 (SSD):** Introduces **State Space Duality**, connecting SSMs to structured attention. Uses chunk-based Triton kernels for higher throughput. Defined in `Mamba2` class [mamba_ssm/modules/mamba2.py:5]().
*   **Mamba-3:** An "inference-first" design incorporating **RoPE** (Rotary Position Embeddings) directly into the state transitions via complex angle states. Defined in `Mamba3` class [mamba_ssm/modules/mamba3.py:20]().

### Architectural Components
*   **SISO vs. MIMO:** 
    *   **SISO (Single-Input Single-Output):** The standard mode where each head processes its own state independently.
    *   **MIMO (Multi-Input Multi-Output):** Introduced in Mamba-3, allowing cross-talk between dimensions within a head via a `mimo_rank` projection [mamba_ssm/modules/mamba3.py:58-62]().
*   **SSD (State Space Dual):** A reformulation of the SSM that allows it to be computed using block-matrix multiplications, significantly improving training speed on GPUs.
*   **Angle States:** In Mamba-3, these represent the rotation applied to the hidden state to implement RoPE-like behavior within the recurrence [mamba_ssm/modules/mamba3.py:77-80]().

## Kernel and Backend Jargon

The codebase relies on several high-performance backends to execute SSM operations efficiently.

### Mapping Concepts to Code Entities
The following diagram illustrates how high-level SSM operations are dispatched to specific code implementations.

**SSM Operation Dispatch Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SCAN["Selective Scan (v1)"]
        CHUNK["Chunked SSD (v2)"]
        M3_STEP["Mamba-3 Inference Step"]
    end

    subgraph "Code Entity Space"
        SS_CUDA["selective_scan_cuda.fwd"]
        COMBINED["mamba_chunk_scan_combined"]
        CUTE_STEP["mamba3_step_fn (CuTe)"]
    end

    SCAN -->|Calls| SS_CUDA
    CHUNK -->|Calls| COMBINED
    M3_STEP -->|Calls| CUTE_STEP

    style SS_CUDA stroke-dasharray: 5 5
    style COMBINED stroke-dasharray: 5 5
    style CUTE_STEP stroke-dasharray: 5 5
```
Sources: [mamba_ssm/ops/selective_scan_interface.py:46](), [mamba_ssm/ops/triton/ssd_combined.py:1](), [mamba_ssm/modules/mamba3.py:18]()

### Glossary of Backend Terms
*   **CuTe:** A C++ library (part of CUTLASS) used for defining hierarchical layouts and tiling. Used in Mamba-3 for optimized inference steps [mamba_ssm/modules/mamba3.py:18]().
*   **Triton:** A language and compiler for writing custom GPU kernels in Python. Most Mamba-2 and Mamba-3 training kernels are written in Triton [mamba_ssm/ops/triton/ssd_combined.py:16-17]().
*   **TileLang:** A DSL for tiling-based kernels, used for Mamba-3 MIMO training kernels [mamba_ssm/modules/mamba3.py:12]().
*   **Autotuning:** The process where Triton evaluates multiple `BLOCK_SIZE` configurations to find the fastest one for the current GPU hardware [mamba_ssm/ops/triton/ssd_combined.py:78-91]().

## CI/CD and Build Vocabulary

*   **MAMBA_FORCE_BUILD:** Environment variable to bypass pre-built wheel checks and compile CUDA extensions locally [setup.py:41]().
*   **MAMBA_SKIP_CUDA_BUILD:** Used in CI to generate source distributions (`sdist`) without requiring a GPU/NVCC [setup.py:42]().
*   **Sequence Parallelism:** A distributed training technique where the sequence dimension is split across multiple GPUs using `all_gather` and `reduce_scatter` [mamba_ssm/distributed/tensor_parallel.py:26-40]().
*   **Tensor Parallelism (TP):** Splitting weight matrices across GPUs. Mamba supports `ColumnParallelLinear` and `RowParallelLinear` [mamba_ssm/distributed/tensor_parallel.py:111-151]().

## Data Flow: From Input to State

The following diagram traces the transformation of data through a Mamba-3 block, highlighting the interaction between projection layers and the core SSM state.

**Mamba-3 Data Flow and Parameterization**
```mermaid
graph LR
    U["Input (u)"] --> IN_PROJ["in_proj (Linear)"]
    
    subgraph "Parameter Split"
        IN_PROJ --> Z["Gate (z)"]
        IN_PROJ --> X["Input (x)"]
        IN_PROJ --> BC["B & C (Selective)"]
        IN_PROJ --> DT_A["Delta & A"]
        IN_PROJ --> ANG["Angles (RoPE)"]
    end

    X --> SSM["SSM Core (mamba3_siso/mimo)"]
    BC --> SSM
    DT_A --> SSM
    ANG --> SSM
    
    SSM --> NORM["B/C Norm (RMSNormGated)"]
    NORM --> OUT["Output Projection"]
    Z -->|Gating| OUT
```
Sources: [mamba_ssm/modules/mamba3.py:148-158](), [mamba_ssm/modules/mamba3.py:97-98](), [mamba_ssm/modules/mamba3.py:179]()