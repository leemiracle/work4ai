<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/FlashQLA · page 2 Core Architecture: Gated Delta Rule Operator · fetched 2026-11-18 -->

# Core Architecture: Gated Delta Rule Operator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_qla/ops/gated_delta_rule/__init__.py](flash_qla/ops/gated_delta_rule/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/__init__.py](flash_qla/ops/gated_delta_rule/chunk/__init__.py)

</details>



The `chunk_gated_delta_rule` operator is the primary computational engine of FlashQLA. It implements a hardware-optimized version of the Gated Delta Rule, designed specifically for NVIDIA Hopper (SM90), Blackwell (SM100/SM103), and Blackwell SM120 (e.g., RTX 5090) architectures. This operator bridges high-level PyTorch tensor operations with low-level TileLang kernels to achieve significant speedups over standard linear attention implementations.

The architecture is divided into three main layers:
1.  **The Autograd Interface**: A standard PyTorch `torch.autograd.Function` that manages the lifecycle of the operation and state persistence for backpropagation.
2.  **The Orchestration Layer**: Python logic that handles sequence pre-processing, context parallelism, and the dispatching of specialized kernels.
3.  **The TileLang Kernel Layer**: Highly optimized SM90/SM100/SM120-specific kernels that utilize Tensor Memory Accelerator (TMA), warp-specialization, and architecture-specific features like TMEM on Blackwell.

### Operator Control Flow

The following diagram illustrates the end-to-end execution flow of a forward pass, starting from the user-facing API call down to the specialized hardware kernels.

**Gated Delta Rule Forward Pass Flow**
```mermaid
graph TD
    User["User Code"] -- "calls" --> CGDR["chunk_gated_delta_rule()"]
    CGDR -- "applies" --> Autograd["ChunkGatedDeltaRuleFunction"]
    Autograd -- "calls" --> FwdOrch["chunk_gated_delta_rule_fwd()"]
    
    subgraph Orchestration ["flash_qla/ops/gated_delta_rule/chunk/__init__.py"]
        FwdOrch -- "1. Pre-process Gates" --> CLC["chunk_local_cumsum()"]
        FwdOrch -- "2. Solve Weights" --> KKT["kkt_solve()"]
        FwdOrch -- "3. Parallelize" --> CP["intra_card_cp_preprocess()"]
        FwdOrch -- "4. Compute Attention" --> FusedFwd["fused_gdr_fwd()"]
    end

    subgraph Hardware_Dispatch ["Hardware Dispatch Logic"]
        direction TB
        SM90["SM90 (Hopper)"]
        SM100["SM100 (Blackwell)"]
        SM120["SM120 (Blackwell RTX)"]
    end

    KKT -- "dispatch" --> Hardware_Dispatch
    FusedFwd -- "dispatch" --> Hardware_Dispatch
    
    Hardware_Dispatch -- "executes" --> TL_KKT["kkt_solve (TileLang)"]
    Hardware_Dispatch -- "executes" --> TL_FWD["fused_gdr_fwd (TileLang)"]
    
    subgraph Utils ["flash_qla/ops/utils/"]
        CLC -- "executes" --> TL_CLC["chunk_local_cumsum (TL)"]
    end
```
Sources: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:33-88](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:162-202]()

---

### 1. Autograd Integration and Orchestration Layer
The operator is exposed via `ChunkGatedDeltaRuleFunction`, which inherits from `torch.autograd.Function`. This layer ensures that the complex multi-kernel sequence is differentiable. It handles the saving of intermediate tensors (like the solved KKT weights `A` and the cumsum-processed gates `g`) to avoid redundant computations during the backward pass. The orchestration logic also manages architecture detection to select appropriate chunk sizes (e.g., 64 for SM90/100 vs 32 for SM120).

For details, see [Autograd Integration and Orchestration Layer](#2.1).

Sources: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:162-181]()

### 2. Fused Kernels: Hopper (SM90), Blackwell (SM100), and Blackwell SM120
The core computation is performed by specialized TileLang kernels. These kernels are designed to maximize throughput by using warp-specialized architectures and hardware-specific features like TMA. On SM120 (Blackwell RTX), the library currently supports only the forward pass, raising a `NotImplementedError` if a backward pass is attempted.

**Kernel Interaction Map**
| Kernel Symbol | Purpose | Architectures |
| :--- | :--- | :--- |
| `kkt_solve` | Computes the $A$ matrix for the delta rule. | SM90, SM100, SM120 |
| `fused_gdr_fwd` | Main forward pass (Q, K, V, G, A $\rightarrow$ O). | SM90, SM100, SM120 |
| `fused_gdr_bwd` | Main backward pass (dO $\rightarrow$ dQ, dK, dV, dG, dA). | SM90, SM100 (None on SM120) |
| `fused_gdr_h` | Reconstructs hidden states $h$ for the backward pass. | SM90, SM100, SM120 |
| `fused_gdr_dh` | Computes gradient of hidden states during CP backward. | SM90, SM100 (None on SM120) |

For details, see [Fused Kernels: Hopper (SM90), Blackwell (SM100/SM103), and Blackwell SM120](#2.2).

Sources: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:53-58](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:71-87](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:107-111](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:133-146]()

### 3. Intra-Card Context Parallelism (CP)
To handle extremely long sequences on a single GPU, FlashQLA employs "Intra-Card Context Parallelism." This optimization splits a single long sequence into smaller chunks that can be processed in parallel across different Streaming Multiprocessors (SMs). The `intra_card_cp_preprocess` function determines the optimal splitting strategy. Note that while forward CP is supported on SM120, backward CP is not available as `fused_gdr_dh` is undefined for that architecture.

For details, see [Intra-Card Context Parallelism (CP)](#2.3).

Sources: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:28-28](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:60-67](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:117-124]()

### 4. Operator Utility Kernels
Supporting the main GDR kernels are several utility operators. These include `chunk_local_cumsum`, which is used to pre-process the gate tensor `g` into a cumulative form (both forward and reverse), and `group_reduce_vector`, which handles head reduction in Grouped Query Attention (GQA) scenarios where the number of KV heads ($H_g$) is less than the number of Query heads ($H$).

For details, see [Operator Utility Kernels](#2.4).

Sources: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:8-8](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:48-52](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:154-156]()

---

