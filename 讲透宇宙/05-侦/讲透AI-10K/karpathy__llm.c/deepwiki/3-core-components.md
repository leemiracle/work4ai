<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llm.c · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/data/data_common.py](dev/data/data_common.py)
- [dev/data/fineweb.py](dev/data/fineweb.py)
- [train_gpt2.c](train_gpt2.c)
- [train_gpt2.cu](train_gpt2.cu)
- [train_gpt2.py](train_gpt2.py)
- [train_gpt2_fp32.cu](train_gpt2_fp32.cu)
- [train_llama3.py](train_llama3.py)

</details>



This page provides an overview of the main system components across the different implementation tiers in `llm.c`. It covers the fundamental data structures, memory management strategies, and the relationships between the CUDA, PyTorch, CPU, and LLaMA implementations.

For deep dives into specific implementations, see the following child pages:
- [CUDA GPT-2 Implementation](#3.1)
- [PyTorch Reference Implementation](#3.2)
- [CPU Implementation](#3.3)
- [LLaMA 3.1 Implementation](#3.4)

## Implementation Tiers

The repository maintains multiple implementations of the transformer architecture to serve different purposes, ranging from educational clarity to production performance.

| Tier | Primary Files | Purpose | Key Features |
|------|---------------|---------|--------------|
| **PyTorch Reference** | `train_gpt2.py`, `train_llama3.py` | Golden reference & data export | Flash Attention, DDP, binary weight export |
| **CPU (C/OpenMP)** | `train_gpt2.c` | Educational & portability | Clean C, OpenMP parallelism, no dependencies |
| **FP32 CUDA** | `train_gpt2_fp32.cu` | Optimization baseline | Vectorized loads (`float4`), simple kernels |
| **Mixed-Precision CUDA** | `train_gpt2.cu` | Production training | BF16/FP16, cuDNN, ZeRO-1, fused kernels |

Sources: [train_gpt2.cu:1-71](), [train_gpt2.py:1-17](), [train_gpt2.c:1-9](), [train_llama3.py:1-17]()

## Model Data Structures

The core model implementation revolves around unified structures that represent the model configuration, parameters, and activations.

### GPT2Config
The `GPT2Config` structure defines the architectural hyperparameters. In the CUDA implementation, it includes padding for efficiency.

```mermaid
classDiagram
    class "GPT2Config" {
        max_seq_len: int
        vocab_size: int
        padded_vocab_size: int
        num_layers: int
        num_heads: int
        channels: int
    }
```
Sources: [train_gpt2.cu:87-94](), [train_gpt2.py:120-127]()

### Parameter and Activation Management
To minimize memory fragmentation and overhead, `llm.c` uses a "flat" memory layout. All parameters are allocated in a single contiguous block, and a `ParameterTensors` struct points into this block.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        PT["struct ParameterTensors"]
        AT["struct ActivationTensors"]
    end
    subgraph "Natural Language / Memory Space"
        PM["params_memory (Contiguous GPU/CPU buffer)"]
        AM["acts_memory (Contiguous GPU/CPU buffer)"]
    end
    PT -- "points into" --> PM
    AT -- "points into" --> AM
```

The `ParameterTensors` struct includes pointers for weights like `wte` (token embeddings), `wpe` (positional), and layer-specific weights like `qkvw` and `fcw`.
Sources: [train_gpt2.cu:98-115](), [train_gpt2.cu:147-168](), [train_gpt2.c:537-554]()

## Core Component Overview

### CUDA GPT-2 Implementation
The primary production target. It uses `floatX` (typically `__nv_bfloat16`) for activations and weights, while maintaining `master_weights` in `float` (FP32) for optimizer updates. It features a highly optimized forward-backward pipeline and integrates with NCCL for multi-GPU training.
For details, see [CUDA GPT-2 Implementation](#3.1).
Sources: [train_gpt2.cu:301-315](), [train_gpt2.cu:1007-1015]()

### PyTorch Reference Implementation
Used to verify the correctness of the C/CUDA kernels. It includes scripts to save model weights (`write_model`) and training states into a custom binary format that the C code can initialize from. It supports both GPT-2 and LLaMA architectures.
For details, see [PyTorch Reference Implementation](#3.2).
Sources: [train_gpt2.py:128-143](), [train_gpt2.py:465-480]()

### CPU Implementation
A clean, readable C implementation designed for understanding the math without GPU complexity. It uses OpenMP for multi-core scaling. The `train_gpt2_fp32.cu` file serves as a bridge, applying basic CUDA optimizations (like `float4` vectorization) to this logic before moving to the complex mixed-precision version.
For details, see [CPU Implementation](#3.3).
Sources: [train_gpt2.c:1-9](), [train_gpt2_fp32.cu:70-90]()

### LLaMA 3.1 Implementation
Extends the core architecture to support modern LLM features. While GPT-2 uses absolute positional embeddings and LayerNorm, the LLaMA implementation introduces RoPE, RMSNorm, and SwiGLU.
For details, see [LLaMA 3.1 Implementation](#3.4).
Sources: [train_llama3.py:5-17](), [train_llama3.py:133-145]()

## Data Pipeline Integration

The system links raw data to model inputs through a specialized binary format.

```mermaid
flowchart TD
    Raw["HuggingFace/FineWeb Dataset"] --> Pre["dev/data/fineweb.py"]
    Pre --> Bin[".bin Shards (Header + Tokens)"]
    Bin --> DL["DataLoader (llmc/dataloader.h)"]
    DL --> Model["GPT2/LLaMA Model"]
```

Data is pre-tokenized into shards where each file starts with a 1024-byte header (256 `int32` values) containing magic numbers and versioning, followed by a stream of `uint16` (GPT-2) or `uint32` (LLaMA) tokens.
Sources: [dev/data/data_common.py:39-61](), [dev/data/fineweb.py:91-111]()

## Key System Interfaces

| Interface | File | Description |
|-----------|------|-------------|
| `gpt_build_from_descriptor` | `train_gpt2.cu` | High-level constructor for the GPT-2 model. |
| `dataloader_next_batch` | `llmc/dataloader.h` | Fetches the next sequence of tokens for training. |
| `adamw_update` | `llmc/adamw.cuh` | Updates parameters based on calculated gradients. |
| `write_datafile` | `dev/data/data_common.py` | Utility to export tensors to the `llm.c` binary format. |

Sources: [train_gpt2.cu:600-642](), [dev/data/data_common.py:39-45]()

---

