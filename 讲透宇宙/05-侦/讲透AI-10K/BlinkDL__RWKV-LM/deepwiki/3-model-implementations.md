<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/RWKV-LM · page 3 Model Implementations · fetched 2026-11-19 -->

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-v6.png](RWKV-v6.png)
- [RWKV-v7.png](RWKV-v7.png)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)

</details>



This page provides an overview of the different RWKV model implementations in the RWKV-LM repository. It covers the evolution of model versions, architectural differences, and key implementation details. For a detailed understanding of the RWKV architecture, refer to [Architecture](#2).

## Evolution of RWKV Model Versions

The RWKV-LM repository contains multiple generations of model implementations, each introducing improvements and new capabilities.

```mermaid
graph LR
    subgraph "RWKV Model Timeline"
        direction LR
        v4["RWKV-v4 / v4neo
        Stable production architecture"]
        v5["RWKV-v5 'Eagle'
        Multi-head support"]
        v6["RWKV-v6 'Finch'
        Dynamic mixing & WKV6"]
        v7["RWKV-v7 'Goose'
        Meta-in-context learning"]
        v8["RWKV-v8 'Heron'
        ROSA integration"]
        
        v4 --> v5
        v5 --> v6
        v6 --> v7
        v7 --> v8
    end
```

Sources: [README.md:1-15](), [README.md:68-73](), [README.md:102-117]()

## Implementation Modes

All RWKV models can operate in two modes, bridging the gap between parallel training and efficient inference:

```mermaid
graph TD
    subgraph "RWKV Implementation Modes"
        direction LR
        rwkv["RWKV Model Implementation"]
        
        rwkv --> gpt["GPT Mode
        - File: rwkv_v7_demo.py
        - Parallel processing
        - O(T) complexity"]
        
        rwkv --> rnn["RNN Mode
        - File: rwkv_v7_demo_rnn.py
        - Sequential processing
        - O(1) per token
        - Constant VRAM"]
    end
```

Sources: [README.md:108-112](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:39-64]()

## RWKV-v7 'Goose/Heron'

RWKV-v7 (codename 'Goose') is the latest production-ready architecture. It is characterized as a "meta-in-context learner" that performs test-time training on its state via in-context gradient descent at every token.

Key architectural features include:
- **Wind Backstepping**: A novel mechanism for state updates.
- **Value Residuals**: Integration of residuals within the WKV computation.
- **LoRA-based Mixing**: Extensive use of low-rank adaptation for time-decay and mixing parameters.

For details, see [RWKV-v7 'Goose/Heron'](#3.1).

Sources: [README.md:9-11](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:111-132]()

## RWKV-v8 with ROSA

RWKV-v8 (codename 'Heron') introduces **ROSA** (Rapid Online Suffix Automaton) integration. This version focuses on improving RNN capabilities and reasoning through community extensions and automaton-based state management.

For details, see [RWKV-v8 with ROSA](#3.2).

Sources: [README.md:68-72]()

## RWKV-v5 & v6 'Eagle/Finch'

RWKV-v5 and v6 introduced the multi-head WKV architecture, moving away from the single-head design of v4.
- **RWKV-v5 (Eagle)**: Introduced multi-head support and the `x052` variant.
- **RWKV-v6 (Finch)**: Introduced dynamic mixing where mixing weights are calculated based on input content (Time-MAA).

For details, see [RWKV-v5](#3.3).

Sources: [README.md:102-103](), [README.md:114-117]()

## RWKV-v4neo

RWKV-v4neo was the transition point to modern RWKV, providing a stable foundation for large-scale training on the Pile dataset. It features optimized CUDA kernels for the WKV operation and supports BFloat16.

For details, see [RWKV-v4neo](#3.4).

Sources: [README.md:358]() (implied by repository history)

## RWKV-v4 (Legacy)

RWKV-v4 was the first version to achieve performance parity with Transformers of similar scale. Earlier versions (v1, v2-RNN, v3) are preserved for historical reference and to document the evolution of the WKV formula.

For details, see [RWKV-v4 (Legacy)](#3.5).

Sources: [README.md:76]()

## CUDA Kernel Implementation

The efficiency of RWKV relies on custom CUDA kernels that implement the recurrent WKV operation in a parallelized fashion for training. The repository contains specialized kernels for different versions:
- **WKV5/6**: Multi-head kernels.
- **WKV7**: Fused kernels supporting Wind Backstepping.

For details, see [CUDA Kernel Implementation](#3.6).

Sources: [README.md:41](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:35-59]()

## Weight Structure and Initialization

A critical aspect of RWKV implementations is the "fancy initialization" and parameter-specific training settings.

### RWKV-v7 Weight Table (Example 1.5B)

| Component | Shape | Init Logic | Comment |
|-----------|-------|------------|---------|
| `emb.weight` | [65536, 2048] | See code | wdecay applied |
| `blocks.*.att.w0` | [1, 1, 2048] | See code | lr 2x |
| `blocks.*.att.w1` | [2048, 96] | 0 | LoRA for decay |
| `blocks.*.att.receptance.weight` | [2048, 2048] | ortho | wdecay applied |
| `blocks.*.ffn.key.weight` | [8192, 2048] | ortho | wdecay applied |

Sources: [RWKV-v7/train_temp/README.md:63-110](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:89-115]()

### Critical Implementation Rules
1. **PreLN**: Use `LayerNorm` before the block instead of `RMSNorm` for better initial state stability [README.md:47-48]().
2. **Selective Weight Decay**: Only apply weight decay to large projection matrices [README.md:49-50](), [RWKV-v7/train_temp/README.md:65]().
3. **Parameter-Specific LR**: Certain parameters like `w0` (time decay) often require different learning rates (e.g., 2x) for optimal convergence [RWKV-v7/train_temp/README.md:81]().

Sources: [README.md:47-56](), [RWKV-v7/train_temp/README.md:51-56]()

---

