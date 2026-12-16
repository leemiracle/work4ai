<!-- source: DeepWiki mcp.deepwiki.com · repo state-spaces/mamba · page 3 Selective State Space Operations · fetched 2026-11-19 -->

# Selective State Space Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/distributed/tensor_parallel.py](mamba_ssm/distributed/tensor_parallel.py)
- [mamba_ssm/ops/selective_scan_interface.py](mamba_ssm/ops/selective_scan_interface.py)
- [mamba_ssm/utils/torch.py](mamba_ssm/utils/torch.py)

</details>



Selective State Space Operations are the core computational primitives that power Mamba models. This page introduces the fundamental SSM operations, their mathematical foundation, and the operational hierarchy implemented in the `mamba_ssm.ops` module. For detailed API specifications, see child pages [Selective Scan Interface](#3.1), [State Update Operations](#3.2), [Chunk-based State Computation](#3.3), and [Combined SSD Operations](#3.4).

## Overview of Selective State Space Models

Selective State Space Models extend traditional state space models by making the state transition parameters input-dependent, allowing the model to selectively choose which information to remember or forget based on the input. This selective mechanism enables efficient long-range dependency modeling without the quadratic complexity of attention mechanisms.

The key innovation is that the time-step dependency parameter ($\Delta$ or delta) is computed as a function of the input, allowing the model to adapt its memory retention dynamically.

## Operation Hierarchy

The SSM operations are organized in a three-tier hierarchy, from high-level complete operations to low-level kernel primitives:

**Diagram: SSM Operation Stack**
```mermaid
graph TB
    subgraph "High-Level Operations"
        SSF["selective_scan_fn<br/>mamba_ssm/ops/selective_scan_interface.py"]
        MIF["MambaInnerFn<br/>mamba_ssm/ops/selective_scan_interface.py"]
    end
    
    subgraph "Mid-Level Combined Operations"
        CHUNK["MambaChunkScanCombinedFn<br/>ssd_combined.py"]
        STATE_UP["selective_state_update<br/>selective_state_update.py"]
    end
    
    subgraph "Low-Level Kernel Primitives"
        CUMSUM["_chunk_cumsum_fwd/bwd<br/>ssd_chunk_state.py"]
        CHUNK_STATE["_chunk_state_fwd/bwd<br/>ssd_chunk_state.py"]
        STATE_PASS["_state_passing_fwd/bwd<br/>ssd_chunk_state.py"]
    end
    
    subgraph "Backend Implementations"
        CUDA["selective_scan_cuda<br/>C++/CUDA Extensions"]
        TRITON["Triton JIT Kernels<br/>GPU Optimized"]
    end
    
    SSF --> CUDA
    MIF --> SSF
    MIF --> CUDA
    
    CHUNK --> CUMSUM
    CHUNK --> CHUNK_STATE
    CHUNK --> STATE_PASS
    
    STATE_UP --> TRITON
    
    CUMSUM --> TRITON
    CHUNK_STATE --> TRITON
    STATE_PASS --> TRITON
```

Sources: [mamba_ssm/ops/selective_scan_interface.py:23-57](), [mamba_ssm/ops/selective_scan_interface.py:106-112](), [mamba_ssm/ops/selective_scan_interface.py:184-248]()

**Diagram: SSM Data Flow to Code Entities**
```mermaid
graph LR
    subgraph "Input Tensors"
        U["u: Input<br/>(B, D, L)"]
        XZ["xz: Gated Input<br/>(B, 2*D, L)"]
    end
    
    subgraph "Core Function Logic"
        SSF_LOGIC["SelectiveScanFn.forward<br/>selective_scan_interface.py"]
        MIF_LOGIC["MambaInnerFn.forward<br/>selective_scan_interface.py"]
    end
    
    subgraph "Parameters"
        DELTA["delta: dt_proj.weight<br/>(B, D, L)"]
        B_PARAM["B: x_proj.weight<br/>(B, N, L)"]
        C_PARAM["C: x_proj.weight<br/>(B, N, L)"]
        A_PARAM["A: A_log<br/>(D, N)"]
    end
    
    subgraph "Execution"
        CUDA_FWD["selective_scan_cuda.fwd"]
    end
    
    U --> SSF_LOGIC
    XZ --> MIF_LOGIC
    MIF_LOGIC --> DELTA
    MIF_LOGIC --> B_PARAM
    MIF_LOGIC --> C_PARAM
    
    DELTA --> SSF_LOGIC
    B_PARAM --> SSF_LOGIC
    C_PARAM --> SSF_LOGIC
    A_PARAM --> SSF_LOGIC
    
    SSF_LOGIC --> CUDA_FWD
```

Sources: [mamba_ssm/ops/selective_scan_interface.py:26-46](), [mamba_ssm/ops/selective_scan_interface.py:188-248]()

## Mathematical Foundation

Selective State Space Models extend traditional linear state space models by making key parameters input-dependent, enabling selective information flow. The discrete-time formulation implemented in `selective_scan_ref` is:

**State Update:**
`h(t) = exp(Δ(x) ⊙ A) ⊙ h(t-1) + (Δ(x) ⊙ B(x)) ⊙ u(t)`

**Output Computation:**
`y(t) = C(x) ⊙ h(t) + D ⊙ u(t)`

**Parameter Definitions:**

| Parameter | Shape | Code Symbol | Description |
|-----------|-------|-------------|-------------|
| $u(t)$ | (B, D, L) | `u` | Input sequence |
| $h(t)$ | (B, D, N) | `x` (in loop) | Hidden state (N = `dstate`) |
| $\Delta(x)$ | (B, D, L) | `delta` | Time-step parameter, input-dependent |
| $A$ | (D, N) | `A` | State transition matrix, learned |
| $B(x)$ | (B, N, L) | `B` | Input projection matrix, selective |
| $C(x)$ | (B, N, L) | `C` | Output projection matrix, selective |
| $D$ | (D,) | `D` | Skip connection weight |

Sources: [mamba_ssm/ops/selective_scan_interface.py:115-181](), [mamba_ssm/ops/selective_scan_interface.py:188-248]()

## Core Operations Overview

The `mamba_ssm.ops` module provides several categories of SSM operations:

### 1. High-Level Complete Operations

**`selective_scan_fn(...)`**
- Primary SSM operation interface using `SelectiveScanFn` autograd.
- Takes pre-computed parameters (`u`, `delta`, `A`, `B`, `C`).
- Backend: Dispatches to `selective_scan_cuda.fwd` for high-performance sequence processing.
- Implementation: [mamba_ssm/ops/selective_scan_interface.py:106-112]()

**`MambaInnerFn`**
- Complete Mamba block operation fused into a single autograd function.
- Combines: 1D convolution → parameter projection → selective scan → output projection.
- Supports activation gating (`z`) and optional RMS normalization for `B` and `C`.
- Implementation: [mamba_ssm/ops/selective_scan_interface.py:184-368]()

### 2. State Update Operations

**`selective_state_update(...)`**
- Single-step state update for incremental inference (decoding).
- Updates hidden state in-place for one time step.
- Optimized for autoregressive generation where sequence length $L=1$.
- Implementation details: [State Update Operations](#3.2)

### 3. Chunk-based and Distributed Operations

**`MambaChunkScanCombinedFn`**
- Processes sequences in chunks for memory efficiency and parallelization.
- Enables training on long sequences by avoiding the full $O(L)$ scan materialization.
- Implementation details: [Chunk-based State Computation](#3.3)

**`ParallelLinearFunc`**
- Provides distributed primitives for Tensor Parallelism.
- Implements `all_gather_raw` and `reduce_scatter_raw` fused with linear layers.
- Implementation: [mamba_ssm/distributed/tensor_parallel.py:23-98]()

## Core Operation: Selective Scan

The `selective_scan_fn` function is the primary interface for the selective scan operation. It manages tensor contiguity and shape rearrangement (e.g., squeezing `B` and `C` if they are 3D) before calling the CUDA backend.

The function returns the output tensor and optionally the `last_state` of shape `(batch, dim, dstate)`. Note that the gradient of the last state is not considered in the backward pass.

Sources: [mamba_ssm/ops/selective_scan_interface.py:26-56](), [mamba_ssm/ops/selective_scan_interface.py:106-112]()

### Selective Scan Reference Implementation

For understanding the algorithm, the repository provides `selective_scan_ref`. This implementation shows the explicit recurrence:
1. Apply `delta_bias` and `F.softplus` to `delta` [mamba_ssm/ops/selective_scan_interface.py:133-136]().
2. Discretize $A$ and $B$ using the time-step $\Delta$: `deltaA = torch.exp(...)` [mamba_ssm/ops/selective_scan_interface.py:150]().
3. Loop through sequence length $L$:
   - `x = deltaA[:, :, i] * x + deltaB_u[:, :, i]` [mamba_ssm/ops/selective_scan_interface.py:163]().
   - `y = torch.einsum('bdn,bn->bd', x, C[:, :, i])` [mamba_ssm/ops/selective_scan_interface.py:168]().

## Distributed Integration

Mamba supports large-scale training via Tensor Parallelism (TP). The `ColumnParallelLinear` and `RowParallelLinear` classes utilize `ParallelLinearFunc` to split model weights across multiple GPUs.

- **ColumnParallelLinear**: Splits the output dimension. Performs `all_gather` on input if `sequence_parallel` is enabled [mamba_ssm/distributed/tensor_parallel.py:111-148]().
- **RowParallelLinear**: Splits the input dimension. Performs `reduce_scatter` or `all_reduce` on the output to aggregate results [mamba_ssm/distributed/tensor_parallel.py:151-180]().

Sources: [mamba_ssm/distributed/tensor_parallel.py:1-180]()

---

