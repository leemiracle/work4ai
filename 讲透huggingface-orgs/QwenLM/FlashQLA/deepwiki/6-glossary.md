<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/FlashQLA · page 6 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flash_qla/ops/gated_delta_rule/chunk/__init__.py](flash_qla/ops/gated_delta_rule/chunk/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/__init__.py](flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/cp_context.py](flash_qla/ops/gated_delta_rule/chunk/cp_context.py)
- [flash_qla/utils/index.py](flash_qla/utils/index.py)
- [pytest.ini](pytest.ini)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the FlashQLA codebase. FlashQLA is a high-performance linear attention library specifically optimized for the **Gated Delta Rule (GDR)** on NVIDIA Hopper (SM90), Blackwell (SM100/SM103), and Blackwell Consumer/Server (SM120/SM121) architectures [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27]().

## Core Concepts

### Gated Delta Rule (GDR)
A specific linear attention formulation used in Qwen models. It extends the standard linear attention by incorporating a data-dependent gating mechanism and a delta-rule update for the hidden state.
*   **Mathematical Representation**: $h_t = g_t h_{t-1} + \beta_t (v_t - h_{t-1} k_t) k_t^T$.
*   **Implementation**: The logic is split into fused kernels in `flash_qla/ops/gated_delta_rule/chunk/hopper/`, `flash_qla/ops/gated_delta_rule/chunk/blackwell/`, and `flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/` [flash_qla/ops/gated_delta_rule/chunk/__init__.py:11-25]().

### Chunked Prefill
An algorithmic optimization where the sequence is divided into fixed-size "chunks". This allows for matrix-matrix multiplications (GEMMs) within chunks and a recursive update between chunks, significantly increasing Tensor Core utilization compared to token-by-token processing.
*   **Chunk Sizes**: Hopper (SM90) and Blackwell (SM100) use a `CHUNK_SIZE` of 64 [flash_qla/ops/gated_delta_rule/chunk/__init__.py:14-19](), while Blackwell SM120 uses 32 [flash_qla/ops/gated_delta_rule/chunk/__init__.py:25-25]().

### Intra-Card Context Parallelism (CP)
A technique to improve GPU SM utilization by splitting a single long sequence into multiple sub-sequences that are processed in parallel on the same GPU. FlashQLA uses a latency model to determine the optimal `max_local_chunks` [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:63-72]().
*   **Implementation**: Managed by `intra_card_cp_preprocess` [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:148-180]().
*   **State Correction**: Since CP breaks sequential dependency, "warmup chunks" approximate the initial state of split segments. These are handled by `correct_initial_states` and `correct_terminal_states` [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:25-26]().

---

## Codebase Terminology

| Term | Definition | Code Location |
| :--- | :--- | :--- |
| `cu_seqlens` | Cumulative sequence lengths tensor used for handling variable-length batches (packed sequences) without padding. | [flash_qla/utils/index.py:85-93]() |
| `A` (KKT Solve) | The intermediate tensor representing the solved KKT system for the delta rule update, computed via `kkt_solve`. | [flash_qla/ops/gated_delta_rule/chunk/__init__.py:53-58]() |
| `h0` | The initial hidden state of the linear attention recurrent cell, shape `[B, H, K, V]` or `[B, H, V, K]` depending on `state_v_first`. | [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:154-157]() |
| `dht` | The gradient of the final state, passed during the backward pass. | [flash_qla/ops/gated_delta_rule/chunk/__init__.py:99-99]() |
| `Hg` vs `H` | `Hg` refers to the number of Query/Key heads, while `H` refers to the number of Value heads (used in Grouped Query Attention). | [flash_qla/ops/gated_delta_rule/chunk/__init__.py:153-153]() |
| `state_v_first` | A boolean flag determining the layout of the hidden state tensor (Head x DV x DK vs Head x DK x DV). | [flash_qla/ops/gated_delta_rule/chunk/__init__.py:45-45]() |
| `Forward-only` | A mode specific to SM120 (RTX 5090/Pro 6000) where the backward pass is not implemented and raises `NotImplementedError`. | [flash_qla/ops/gated_delta_rule/chunk/__init__.py:107-111]() |

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Forward Pass
The following diagram maps the high-level forward pass stages to specific Python functions and TileLang kernels.

```mermaid
graph TD
    subgraph "Python Orchestration"
        API["chunk_gated_delta_rule"] -- calls --> GDR_FN["ChunkGatedDeltaRuleFunction.forward"]
        GDR_FN -- calls --> FWD_WRAP["chunk_gated_delta_rule_fwd"]
        FWD_WRAP -- "1. Preprocess Gate" --> C_CSUM["chunk_local_cumsum"]
        FWD_WRAP -- "2. Solve Delta" --> KKT["kkt_solve"]
        FWD_WRAP -- "3. Parallelize" --> CP_PRE["intra_card_cp_preprocess"]
    end

    subgraph "Hardware Dispatch (SM90/100/120)"
        KKT -- "TL Kernel" --> TL_KKT["flash_qla.ops.gated_delta_rule.chunk.ARCH.kkt_solve"]
        FWD_WRAP -- "4. Main Compute" --> FWD_K["fused_gdr_fwd"]
        FWD_K -- "Dispatch" --> TL_FWD["flash_qla.ops.gated_delta_rule.chunk.ARCH.fused_gdr_fwd"]
    end

    subgraph "CP Logic"
        CP_PRE -- "State Correction" --> WARM["get_warmup_chunks"]
        CP_PRE -- "Final Correction" --> CORR["correct_initial_states"]
    end

    style TL_FWD stroke-width:4px
    style TL_KKT stroke-width:4px
```
**Sources**: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-88](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:162-201]()

### Data Flow: Intra-Card Context Parallelism (Backward)
This diagram associates the CP data flow with specific code entities used to manage sequence reordering and gradient propagation. Note: SM120 does not support this path.

```mermaid
graph LR
    subgraph "Input Space"
        DO["do (Gradient Output)"]
        DHT["dht (State Gradient)"]
        RAW_CU["raw_cu_seqlens"]
    end

    subgraph "Transformation Logic"
        CP_BWD_PRE["intra_card_cp_preprocess_bwd"]
        MAP_R2C["seq_map_r2c"]
    end

    subgraph "Gradient Recovery"
        F_BWD["fused_gdr_bwd"]
        DH0_REMAP["dh0[seq_map_r2c]"]
    end

    DO --> CP_BWD_PRE
    DHT --> CP_BWD_PRE
    RAW_CU --> CP_BWD_PRE
    CP_BWD_PRE --> MAP_R2C
    CP_BWD_PRE --> F_BWD
    F_BWD --> DH0_REMAP
    DH0_REMAP --> FINAL_DH0["dh0 (Corrected Gradient)"]

```
**Sources**: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:117-159]()

---

## Hardware & Optimization Terms

### SM90, SM100, SM120
NVIDIA GPU architectures targeted by FlashQLA:
*   **SM90 (Hopper)**: H100/H200. Uses TMA and WGMMA [README.md:28-28]().
*   **SM100/SM103 (Blackwell)**: GB200. Features TMEM and tcgen05 for higher throughput [flash_qla/ops/gated_delta_rule/chunk/__init__.py:15-15]().
*   **SM120/SM121 (Blackwell)**: RTX 5090 and RTX PRO 6000. Supported in **forward-only** mode [flash_qla/ops/gated_delta_rule/chunk/__init__.py:20-25]().

### Warp-Specialization
A programming technique where different warps within a thread block are assigned different roles (Producers vs. Consumers). Producers handle data movement (TMA/TMEM), while Consumers handle computation (Tensor Cores).
*   **Implementation**: Utilized in the `fused_gdr_dh_ws` (Warp-Specialized) kernels for CP backward [flash_qla/ops/gated_delta_rule/chunk/__init__.py:13-18]().

### L2 Norm
A normalization step applied to Query (Q) and Key (K) tensors to stabilize linear attention training.
*   **Implementation**: Integrated into the autograd function via `l2norm_fwd` and `l2norm_bwd` [flash_qla/ops/gated_delta_rule/chunk/__init__.py:183-185]().

### Tensor Cache
A utility to avoid redundant computation of indexing tensors (like `cu_seqlens` or `chunk_offsets`) by caching results based on input tensor identities [flash_qla/utils/index.py:11-76]().

**Sources**:
- [flash_qla/ops/gated_delta_rule/chunk/__init__.py:1-201]()
- [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:1-180]()
- [flash_qla/utils/index.py:1-107]()
- [README.md:1-138]()