<!-- source: DeepWiki mcp.deepwiki.com · repo bitsandbytes-foundation/bitsandbytes · page 6 Optimizers · fetched 2026-11-28 -->

# Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/optim/ademamix.py](bitsandbytes/optim/ademamix.py)
- [bitsandbytes/optim/optimizer.py](bitsandbytes/optim/optimizer.py)
- [tests/test_optim.py](tests/test_optim.py)

</details>



This page provides a high-level overview of the 8-bit and paged optimizers in `bitsandbytes`, which enable memory-efficient training by quantizing optimizer states and managing memory via paging [bitsandbytes/optim/optimizer.py:117-136](). For deep technical details on individual optimizer variants, quantization maps, and block-wise algorithms, see [8-bit and Paged Optimizers](#6.1). For details on per-parameter configuration overrides, see [GlobalOptimManager](#6.2).

## Introduction

`bitsandbytes` provides memory-efficient optimizer implementations that reduce memory consumption during training by quantizing optimizer states to 8-bit precision using block-wise quantization [bitsandbytes/optim/optimizer.py:117-156](). These optimizers maintain accuracy comparable to standard 32-bit optimizers while requiring a fraction of the memory footprint. The library supports both standard and paged variants, where paged optimizers enable training of models that exceed GPU memory capacity [bitsandbytes/optim/optimizer.py:120-135]().

Sources: [bitsandbytes/optim/optimizer.py:117-156]()

## Overview of 8-bit and Paged Optimizers

The 8-bit optimizers implement block-wise quantization with a blocksize of 256 elements to independently quantize each block of optimizer states, reducing outlier effects and improving training stability [bitsandbytes/optim/ademamix.py:165-174](). Paged optimizers leverage unified memory paging to offload inactive optimizer states from GPU to CPU memory automatically [bitsandbytes/optim/optimizer.py:135-136]().

For detailed documentation on supported optimizer implementations (such as `Adam8bit`, `Lion8bit`, `AdEMAMix8bit`, `LARS`, `LAMB`, `RMSprop`, `SGD`, and `Adagrad`) and paged memory management, see [8-bit and Paged Optimizers](#6.1).

Sources: [bitsandbytes/optim/optimizer.py:117-136](), [bitsandbytes/optim/ademamix.py:165-174]()

## Configuration and GlobalOptimManager

Optimizers support flexible per-parameter configuration through the `GlobalOptimManager` singleton [bitsandbytes/optim/optimizer.py:26-48](). This component allows developers to register parameters and override default optimizer hyperparameters—such as precision bits (`optim_bits`), learning rates, or betas—on a per-parameter basis [bitsandbytes/optim/optimizer.py:50-115]().

For details on how to use `GlobalOptimManager` for custom configuration overrides, see [GlobalOptimManager](#6.2).

Sources: [bitsandbytes/optim/optimizer.py:26-115]()

## Optimizer Architecture

The optimizer system builds on standard PyTorch optimizers, wrapping state allocation and update loops with quantization and paging primitives [bitsandbytes/optim/optimizer.py:117-136]().

```mermaid
graph TB
    TorchOptimizer["torch.optim.Optimizer"]
    Optimizer8bit["Optimizer8bit<br/>bitsandbytes/optim/optimizer.py"]
    ChildOptimizers["8-bit & Paged Optimizers<br/>Adam, Lion, AdEMAMix, SGD, etc.<br/>See section 6.1"]
    Manager["GlobalOptimManager<br/>bitsandbytes/optim/optimizer.py"]
    
    TorchOptimizer --> Optimizer8bit
    Optimizer8bit --> ChildOptimizers
    Optimizer8bit -.uses.-> Manager
```

Sources: [bitsandbytes/optim/optimizer.py:26-136]()

---

