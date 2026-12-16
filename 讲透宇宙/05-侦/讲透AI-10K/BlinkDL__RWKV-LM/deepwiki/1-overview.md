<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/RWKV-LM · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [RWKV-eval.png](RWKV-eval.png)
- [RWKV-eval2.png](RWKV-eval2.png)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)
- [RWKV-vs-MHA.png](RWKV-vs-MHA.png)

</details>



## Purpose and Scope

This document provides a high-level introduction to the RWKV-LM repository, which implements the RWKV (Receptance Weighted Key Value) language model architecture. RWKV is a novel RNN architecture that achieves transformer-level performance while maintaining linear time and memory complexity during inference and training.

This overview covers:
- The core architectural innovation that distinguishes RWKV from traditional transformers.
- The repository's multi-version structure (v4 through v8).
- Main system components and their relationships.
- Guidance on which version to use for different purposes.

**Sources:** [README.md:1-64](), [RWKV-v7/train_temp/README.md:1-61]()

## Core Innovation: Linear Complexity RNN

RWKV fundamentally differs from transformer architectures by replacing quadratic-complexity attention mechanisms with linear-complexity recurrent operations. The key innovation is achieving transformer-like performance while maintaining $O(T)$ time complexity and $O(1)$ memory requirements per token during inference (no KV cache required).

### Complexity Comparison

| Aspect | Traditional Transformers | RWKV |
|--------|-------------------------|------|
| Time Complexity | $O(T^2)$ | $O(T)$ |
| Memory per Token | $O(T)$ (KV cache grows) | $O(1)$ (fixed state) |
| Training Parallelization | ✓ Yes | ✓ Yes |
| Inference Mode | Attention-based | RNN-based or hybrid |
| Context Length Scaling | Quadratic cost | Linear cost |

RWKV achieves this through its core WKV (Weighted Key-Value) operation, which maintains a fixed-size recurrent state that encodes context information. As stated in the README, RWKV-7 is a "meta-in-context learner," test-time-training its state on the context via in-context gradient descent at every token. [README.md:9-11]()

**Sources:** [README.md:1-13](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:35-64]()

## Repository Version Landscape

The repository contains multiple RWKV versions, each building upon previous iterations with architectural improvements and optimized CUDA kernels.

### Model Evolution Roadmap

```mermaid
graph TB
    subgraph Versions["RWKV Model Versions"]
        v4["RWKV-v4<br/>Basic WKV<br/>GPT class"]
        v4neo["RWKV-v4neo<br/>WKV5 CUDA<br/>BFloat16 support"]
        v5["RWKV-v5<br/>Multi-head<br/>WKV6/WKV6state"]
        v7["RWKV-v7 Goose/Heron<br/>Wind backstepping<br/>WKV7 CUDA<br/>x070 architecture"]
        v8["RWKV-v8 Heron<br/>ROSA integration<br/>Community extensions"]
    end
    
    subgraph Status["Current Status"]
        recommended["Recommended:<br/>v7 for production<br/>v8 for research"]
        legacy["Legacy:<br/>v4, v4neo<br/>for reference"]
    end
    
    v4 --> v4neo
    v4neo --> v5
    v5 --> v7
    v7 --> v8
    
    v7 --> recommended
    v4 --> legacy
    v4neo --> legacy
    
    style v7 stroke-width:3px
    style v8 stroke-width:3px
```

### Version Selection Guide

| Version | Status | Use Case | Key Features |
|---------|--------|----------|-------------|
| **RWKV-v7** | **Recommended** | Production training and inference | Strongest linear-time RNN; Wind backstepping; stable training. [README.md:9-11]() |
| RWKV-v8 | Research | Experimental features | ROSA (Rapid Online Suffix Automaton) integration. [README.md:68-72]() |
| RWKV-v5 | Maintained | Compatibility | Multi-head support; Eagle/Finch variants. [README.md:102-103]() |
| RWKV-v4neo | Legacy | Reference | Production-ready with BFloat16 optimization. |
| RWKV-v4 | Legacy | Historical | Original implementation. |

**Sources:** [README.md:9-13](), [README.md:68-72](), [RWKV-v7/train_temp/README.md:51-54]()

## Repository Structure Overview

The repository is organized by model version, with each version containing its own training scripts, model definitions, and CUDA kernels.

```mermaid
graph TB
    subgraph repo["RWKV-LM Repository"]
        readme["README.md<br/>Main documentation"]
        
        subgraph v7dir["RWKV-v7/"]
            v7train["train_temp/<br/>Reference Training scripts"]
            v7demo["Demo scripts:<br/>rwkv_v7_demo.py<br/>rwkv_v7_demo_rnn.py"]
            v7simple["rwkv7_train_simplified.py"]
        end
        
        subgraph v5dir["RWKV-v5/"]
            v5train["train.py<br/>Training pipeline"]
            v5demo["rwkv_v6_demo.py"]
        end
        
        subgraph v4neodir["RWKV-v4neo/"]
            v4train["train.py"]
        end
    end
    
    readme --> v7dir
    readme --> v5dir
    readme --> v4neodir
```

**Sources:** [README.md:106-117](), [RWKV-v7/train_temp/README.md:1-35]()

## Main System Components

### Training Pipeline

The training infrastructure is built on PyTorch Lightning (version 1.9.5 is strictly required) and supports DeepSpeed integration. [README.md:120-126]()

**Critical Training Principles:**
1. **PreLN LayerNorm:** RWKV uses PreLN LayerNorm instead of RMSNorm to facilitate better initial states. [README.md:47-48]()
2. **Selective Weight Decay:** Weight decay must only be applied to large matrix parameters (projections) such as `emb.weight`, `receptance.weight`, `key.weight`, `value.weight`, `output.weight`, and `head.weight`. [RWKV-v7/train_temp/README.md:65-110]()
3. **Initialization:** Custom "fancy initialization" is required for stability. [README.md:50-54]()

**Sources:** [README.md:37-54](), [RWKV-v7/train_temp/README.md:1-54]()

### Model Architecture Components (RWKV-v7)

The following diagram maps high-level architectural components to their specific code entities and weight names used in `RWKV-v7`.

```mermaid
graph TB
    subgraph model["RWKV-v7 Architecture (Code Entity Space)"]
        emb["emb.weight<br/>[vocab_size, n_embd]"]
        
        subgraph blocks["Block Modules (L layers)"]
            direction TB
            ln1["blocks.*.ln1<br/>Pre-Attention LN"]
            
            subgraph att["Time-Mixing (RWKV_Tmix_x070)"]
                tm_params["x_r, x_w, x_k, x_v, x_a, x_g<br/>Time-shift mix parameters"]
                wkv_kern["WindBackstepping.apply<br/>(WKV7 CUDA Kernel)"]
                proj_qkv["receptance, key, value<br/>Linear projections"]
                lnx["blocks.*.att.ln_x<br/>GroupNorm(H, C)"]
            end
            
            ln2["blocks.*.ln2<br/>Pre-FFN LN"]
            
            subgraph ffn["Channel-Mixing (RWKV_CMix_x070)"]
                ffn_k["blocks.*.ffn.key.weight"]
                ffn_v["blocks.*.ffn.value.weight"]
            end
        end
        
        head["head.weight<br/>Output projection"]
    end
    
    emb --> ln1
    ln1 --> att
    att --> ln2
    ln2 --> ffn
    ffn --> head
    
    wkv_kern -.-> |accelerates| att
```

**Sources:** [RWKV-v7/train_temp/rwkv7_train_simplified.py:66-145](), [RWKV-v7/train_temp/README.md:67-110]()

### CUDA Acceleration Space

The repository relies on custom CUDA kernels to achieve performance. The `WindBackstepping` class in RWKV-v7 interfaces directly with the compiled CUDA operators.

```mermaid
graph LR
    subgraph PythonSpace["Python (PyTorch)"]
        WBS["class WindBackstepping<br/>(torch.autograd.Function)"]
        R7G["RUN_CUDA_RWKV7g"]
    end
    
    subgraph CppSpace["C++ / CUDA"]
        WBS_CPP["cuda/wkv7_op_fp32.cpp<br/>(PyTorch Bindings)"]
        WBS_CU["cuda/wkv7_cuda_fp32.cu<br/>(Forward/Backward Kernels)"]
    end
    
    R7G --> WBS
    WBS --> WBS_CPP
    WBS_CPP --> WBS_CU
```

**Sources:** [RWKV-v7/train_temp/rwkv7_train_simplified.py:35-64]()

### Inference Modes

RWKV supports multiple generation modes:
- **GPT Mode:** Parallelizable training/prefill ($O(T)$ for sequence). [README.md:108]()
- **RNN Mode:** Sequential generation with constant speed and VRAM ($O(1)$ per token). [README.md:110]()
- **Fast Mode:** Optimized implementation using both modes. [README.md:112]()

**Sources:** [README.md:27-31](), [README.md:106-112]()

## Getting Started

For training RWKV-7 on MiniPile:
1. Use Python 3.10+, Torch 2.5+, and CUDA 12.4+.
2. Ensure `pytorch-lightning==1.9.5` is installed.
3. Run `sh ./demo-training-prepare.sh` to generate initial weights.
4. Run `sh ./demo-training-run.sh` to start the training process.

**Sources:** [README.md:118-136](), [RWKV-v7/train_temp/README.md:1-35]()

---

