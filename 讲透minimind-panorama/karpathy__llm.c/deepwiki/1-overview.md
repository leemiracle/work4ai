<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llm.c · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test_gpt2_fp32.cu](test_gpt2_fp32.cu)
- [train_gpt2.cu](train_gpt2.cu)
- [train_gpt2.py](train_gpt2.py)

</details>



This document provides a comprehensive introduction to the llm.c repository, a lightweight implementation of large language models (LLMs) in pure C/CUDA. The project focuses on creating an efficient, educational, and high-performance framework for training and inference of transformer-based models like GPT-2 and GPT-3, without requiring dependencies on heavyweight libraries like PyTorch or Python.

## Project Purpose and Goals

The llm.c repository has several key objectives:

1.  **Educational Value**: Provide a clean implementation of LLMs that serves as a resource for understanding transformer architectures and training dynamics.
2.  **Performance**: Achieve competitive training speeds, often exceeding PyTorch Nightly by approximately 7% [README.md:1-3]().
3.  **Simplicity**: Implement training in simple, pure C/CUDA without the need for 245MB of PyTorch or 107MB of cPython [README.md:1-3]().
4.  **Hardware Flexibility**: Support various tiers from CPU-only (OpenMP) to mixed-precision multi-GPU (NCCL/cuDNN) configurations [README.md:11-43]().

## Repository Organization

The following diagram maps the logical components of the system to their respective code entities and file locations.

**System Component Map**
```mermaid
graph TD
    subgraph "Primary Implementations"
        train_gpt2cu["train_gpt2.cu (Main CUDA)"]
        train_gpt2c["train_gpt2.c (CPU Reference)"]
        train_gpt2py["train_gpt2.py (PyTorch Reference)"] 
        train_llama["train_llama3.py (LLaMA)"]
    end
    
    subgraph "Testing & Verification"
        test_gpt2cu["test_gpt2.cu (CUDA Validation)"]
        test_gpt2_fp32["test_gpt2_fp32.cu (FP32 Legacy)"]
        check_tensor["check_tensor() utility"]
    end
    
    subgraph "Core CUDA Library (llmc/)"
        dataloader["dataloader.h (Data Pipeline)"]
        tokenizer["tokenizer.h (GPT-2 Tokenizer)"]
        zero["zero.cuh (Multi-GPU/ZeRO)"]
        layernorm["layernorm.cuh (Kernels)"]
        attention["attention.cuh (Self-Attention)"]
        matmul["matmul.cuh (GEMM/cuBLAS)"]
        adamw["adamw.cuh (Optimizer)"]
        mfu["mfu.h (MFU/FLOPS)"]
    end
    
    train_gpt2cu --> dataloader
    train_gpt2cu --> zero
    train_gpt2cu --> layernorm
    train_gpt2cu --> attention
    train_gpt2cu --> matmul
    train_gpt2cu --> adamw
    
    test_gpt2cu --> train_gpt2cu
    test_gpt2_fp32 --> check_tensor
    
    train_gpt2c --> dataloader
    train_gpt2c --> tokenizer
```
Sources: [README.md:1-115](), [train_gpt2.cu:12-71](), [test_gpt2_fp32.cu:5-25]()

## Implementation Tiers

The project maintains three primary implementation tiers to balance educational clarity and production performance:

| Tier | Implementation File | Features |
| :--- | :--- | :--- |
| **CPU C** | `train_gpt2.c` | ~1,000 lines of clean C, OpenMP parallelism, FP32 precision [README.md:3-38](). |
| **FP32 CUDA** | `train_gpt2_fp32.cu` | Legacy/Educational CUDA, single-GPU, simpler kernels without mixed-precision complexity [README.md:11-20](). |
| **Mixed-Precision** | `train_gpt2.cu` | Mainline production code, BF16/FP16 support, multi-GPU (NCCL), cuDNN Flash Attention [train_gpt2.cu:52-71](). |

## GPT-2 Model Architecture

The model is defined by `GPT2Config` [train_gpt2.cu:87-94]() and managed through two primary structures: `ParameterTensors` for weights and `ActivationTensors` for intermediate states.

**Code Entity Architecture**
```mermaid
graph TD
    subgraph "Model State (train_gpt2.cu)"
        config["GPT2Config (struct)"]
        params["ParameterTensors (struct)"]
        acts["ActivationTensors (struct)"]
    end
    
    subgraph "Transformer Block Logic"
        LN1["layernorm_forward()"]
        MHA["attention_forward() / attention_forward_cudnn()"]
        MatMul["matmul_forward() / matmul_cublaslt()"]
        GELU["gelu_forward()"]
        Final["fused_classifier()"]
    end
    
    config --> params
    params --> wte["wte (Embeddings)"]
    params --> qkvw["qkvw (Attention)"]
    params --> fcw["fcw (MLP)"]
    
    acts --> encoded["encoded (Activations)"]
    acts --> ln1["ln1 (Activations)"]
    
    wte --> LN1
    qkvw --> MHA
    fcw --> MatMul
    MatMul --> GELU
    GELU --> Final
```
Sources: [train_gpt2.cu:87-115](), [train_gpt2.cu:46-60](), [train_gpt2.cu:171-207]()

## Training Pipeline and Data Flow

The training process is orchestrated in `train_gpt2.cu` using a standard forward-backward-update loop.

1.  **Data Loading**: The `DataLoader` [llmc/dataloader.h]() reads tokenized `.bin` files (1024-byte header followed by `uint16` tokens) [README.md:94-95]().
2.  **Memory Allocation**: `malloc_and_point_parameters` allocates a single contiguous block of GPU memory for all parameters to enable efficient operations [train_gpt2.cu:147-168]().
3.  **Forward Pass**: `gpt2_forward` computes logits and loss [test_gpt2_fp32.cu:97]().
4.  **Backward Pass**: `gpt2_backward` computes gradients for all parameters [test_gpt2_fp32.cu:135]().
5.  **Optimization**: `adamw_kernel3` updates weights using the AdamW algorithm [train_gpt2.cu:61-62]().

## Verification and Testing

To ensure the C/CUDA implementations match the PyTorch reference, the repository includes a testing framework:
*   **State Export**: `train_gpt2.py` writes a `gpt2_124M_debug_state.bin` containing reference weights, activations, and gradients [test_gpt2_fp32.cu:58-90]().
*   **Logit Validation**: The C/CUDA code loads this state and compares its calculated logits against the reference [test_gpt2_fp32.cu:97-126]().
*   **Gradient Validation**: `check_tensor` compares the calculated gradients against the PyTorch-generated ground truth [test_gpt2_fp32.cu:5-25]().

Sources: [README.md:96-115](), [test_gpt2_fp32.cu:5-150]()

---

