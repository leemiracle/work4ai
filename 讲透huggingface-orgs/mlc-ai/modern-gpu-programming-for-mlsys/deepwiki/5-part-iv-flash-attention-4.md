<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/modern-gpu-programming-for-mlsys · page 5 Part IV: Flash Attention 4 · fetched 2026-11-18 -->

# Part IV: Flash Attention 4

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_flash_attention/index.md](chapter_flash_attention/index.md)
- [img/flash_attention_pipeline_v2.png](img/flash_attention_pipeline_v2.png)
- [img/flash_attention_pipeline_v2_zh.svg](img/flash_attention_pipeline_v2_zh.svg)
- [img/scripts/gen_flash_attention_pipeline.py](img/scripts/gen_flash_attention_pipeline.py)
- [img/scripts/gen_tmem_layout.py](img/scripts/gen_tmem_layout.py)
- [img/tmem_layout_v3.png](img/tmem_layout_v3.png)
- [zh/chapter_flash_attention/index.md](zh/chapter_flash_attention/index.md)

</details>



This section provides a high-level overview of the Flash Attention 4 (FA4) implementation. While previous chapters focused on the fundamental building blocks of General Matrix Multiplication (GEMM), Flash Attention introduces a more complex pipeline where two Matrix-Multiply-Accumulate (MMA) operations are interleaved with online softmax and rescaling logic [chapter_flash_attention/index.md:7-9]().

The FA4 kernel leverages the hardware primitives of the Blackwell architecture—specifically the Tensor Memory Accelerator (TMA), `tcgen05` Tensor Cores, and TMEM—to manage a streaming algorithm that never materializes the full attention score matrix in global memory [chapter_flash_attention/index.md:18-20]().

## The FA4 Pipeline: Score, Softmax, and Value

Unlike a standard GEMM which repeats a single MMA operation, Flash Attention 4 executes a two-phase MMA pipeline per iteration of the $K$ and $V$ blocks. This pipeline is designed to compute the attention formula $O = \text{softmax}(QK^{\top} / \sqrt{d})V$ while maintaining numerical stability through online softmax [chapter_flash_attention/index.md:12-16]().

The data flow for a single tile follows this path:
1.  **Load Phase**: $Q$, $K$, and $V$ tiles are loaded from GMEM to SMEM via TMA [chapter_flash_attention/index.md:20]().
2.  **Score MMA (QKᵀ MMA)**: $Q$ and $K$ are multiplied to produce the score tile $S = QK^\top$ in TMEM [chapter_flash_attention/index.md:20]().
3.  **Softmax Phase**: CUDA cores turn the score tile $S$ into the unnormalized attention-weight tile $P$ in TMEM. This involves `exp2` and row-wise reductions [chapter_flash_attention/index.md:20]().
4.  **Value MMA (PV MMA)**: The unnormalized weight tile $P$ (in TMEM) and the $V$ tile (in SMEM) are multiplied to update the output accumulator $O$ in TMEM [chapter_flash_attention/index.md:20]().

For a detailed breakdown of the three-stage producer-consumer pipeline and the synchronization barriers used to manage it, see **[FA4 Architecture: Pipeline, TMEM Aliasing, and Synchronization](#5.1)**.

### Tile-Primitive Mapping
The following diagram maps the logical stages of the Flash Attention algorithm to the specific TIRx primitives and hardware engines used in the implementation.

**Diagram: Algorithm to Hardware Mapping**
```mermaid
graph TD
    subgraph ["Global Memory (GMEM)"]
        Q_GMEM["Q Tile"]
        K_GMEM["K Tile"]
        V_GMEM["V Tile"]
    end

    subgraph ["Shared Memory (SMEM)"]
        Q_SMEM["Q_tile_smem"]
        K_SMEM["K_tile_smem"]
        V_SMEM["V_tile_smem"]
    end

    subgraph ["Tensor Memory (TMEM)"]
        S_TMEM["Score Tile (S)"]
        P_TMEM["Numerator Tile (P)"]
        O_TMEM["Output Accumulator (O)"]
    end

    Q_GMEM -- "Tx.copy_async(dispatch='tma')" --> Q_SMEM
    K_GMEM -- "Tx.copy_async(dispatch='tma')" --> K_SMEM
    V_GMEM -- "Tx.copy_async(dispatch='tma')" --> V_SMEM

    Q_SMEM & K_SMEM -- "tcgen05.mma (QK MMA)" --> S_TMEM
    S_TMEM -- "tcgen05.ld (TMEM to RF)" --> RF["Registers (Softmax Logic)"]
    RF -- "tcgen05.st (RF to TMEM)" --> P_TMEM
    P_TMEM & V_SMEM -- "tcgen05.mma (PV MMA)" --> O_TMEM
```
Sources: [chapter_flash_attention/index.md:18-22](), [img/scripts/gen_flash_attention_pipeline.py:106-116]()

## Key Features and Optimizations

Flash Attention 4 incorporates several advanced features to ensure high throughput and support for modern transformer architectures:

*   **Online Softmax and Conditional Rescaling**: The kernel maintains running `row_max`, `row_sum`, and `O` states. FA4 introduces **conditional rescaling**: it only rescales the accumulated $O$ if the gap between the old reference and new maximum (`delta`) exceeds a threshold (typically 8), reducing TMEM traffic [chapter_flash_attention/index.md:54-76]().
*   **TMEM Aliasing**: To save space, the kernel aliases different regions of TMEM. For example, `P0` (fp16) aliases physical columns of `S0` (fp32) [img/scripts/gen_tmem_layout.py:78-98]().
*   **Causal Masking**: The kernel supports causal masking by applying masks during the softmax phase, ensuring tokens only attend to preceding tokens [chapter_flash_attention/index.md:118-120]().
*   **Grouped Query Attention (GQA)**: The kernel supports GQA where multiple query heads share the same $K/V$ tiles [chapter_flash_attention/index.md:18-19]().
*   **Role Assignment**: The implementation uses a specialized warpgroup configuration (e.g., WG3 for TMA, WG0/1 for Softmax, WG2 for Correction) to maximize pipeline overlap [img/scripts/gen_flash_attention_pipeline.py:94-101]().

For details on these features, including the scheduling logic and masking implementation, see **[FA4 Features: Online Softmax, Causal Masking, GQA, and Scheduling](#5.2)**.

## Role-Based Execution Model

The FA4 kernel is "warp-specialized," meaning different warpgroups within a CTA perform different tasks. This allows the kernel to overlap the heavy compute of the Tensor Cores with the memory movement of the TMA and the scalar/vector work of the CUDA cores.

**Diagram: Warpgroup Role Assignment and Timeline**
```mermaid
graph TD
    subgraph ["WG3: TMA Unit"]
        TMA_L["TMA Load (Q, K, V)"]
        TMA_S["TMA Store (O)"]
    end

    subgraph ["WG0 & WG1: Softmax Units"]
        S_MATH["Softmax (S to P)"]
    end

    subgraph ["WG2: Correction & Epilogue"]
        O_SCALE["Rescale O (if needed)"]
        O_NORM["Normalize O (O/row_sum)"]
    end

    TMA_L -- "SMEM Ready" --> MMA["MMA Warp (QK & PV MMA)"]
    MMA -- "S Ready" --> S_MATH
    S_MATH -- "P Ready" --> MMA
    MMA -- "O Update" --> O_SCALE
    O_NORM -- "O Final" --> TMA_S
```
Sources: [chapter_flash_attention/index.md:20-22](), [img/scripts/gen_flash_attention_pipeline.py:94-101]()

## Child Pages
- **[FA4 Architecture: Pipeline, TMEM Aliasing, and Synchronization](#5.1)**: Deep dive into the three-stage pipeline, the 96+32 column TMEM split for overlapping $S$ and $P$ tiles, and the specific use of `TMABar`, `TCGen05Bar`, and `MBarrier`.
- **[FA4 Features: Online Softmax, Causal Masking, GQA, and Scheduling](#5.2)**: Technical details on the online softmax correction math, the `mask_r2p` implementation for causal masks, and how `FlashAttentionLinearScheduler` balances work across the GPU.

---

