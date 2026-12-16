<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llm.c · page 2 Architecture · fetched 2026-11-26 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_tests.yml](.github/workflows/ci_tests.yml)
- [dev/test/Makefile](dev/test/Makefile)
- [llmc/dataloader.h](llmc/dataloader.h)
- [llmc/rand.h](llmc/rand.h)
- [llmc/utils.h](llmc/utils.h)
- [llmc/zero.cuh](llmc/zero.cuh)
- [train_gpt2.cu](train_gpt2.cu)

</details>



This document provides a comprehensive overview of the core architectural design of the llm.c repository. It explains the high-level system components, their relationships, and the overall organization of the codebase. For details about specific subsystems like the training pipeline, multi-GPU training, or the verification suite, see the child pages:

*   **[Training Pipeline](#2.1)** — End-to-end training process from data loading to AdamW updates.
*   **[Multi-GPU Training](#2.2)** — Distributed training via NCCL and ZeRO optimization.
*   **[Testing Framework](#2.3)** — Validation against PyTorch reference implementations.

## High-Level System Overview

The llm.c project is a high-performance framework for training large language models (LLMs) in C/CUDA. Its architecture balances performance optimization with code readability by minimizing external dependencies.

```mermaid
graph TD
    subgraph "Core Components"
        ModelDef["Model Definition (GPT2Config)"]
        Training["Training Infrastructure"]
        GPU["GPU Acceleration (llmc/*.cuh)"]
        DataProcessing["Data Processing (DataLoader)"]
        Testing["Testing Framework (test_gpt2.cu)"]
    end

    subgraph "Implementation Tiers"
        CUDA["CUDA Implementation<br>(train_gpt2.cu)"]
        CPU["CPU Implementation<br>(train_gpt2.c)"]
        PyTorch["PyTorch Reference<br>(train_gpt2.py)"]
    end

    ModelDef --> CUDA
    ModelDef --> CPU
    ModelDef --> PyTorch
    
    Training --> CUDA
    Training --> CPU
    Training --> PyTorch

    GPU --> CUDA
    DataProcessing --> CUDA
    DataProcessing --> CPU
    DataProcessing --> PyTorch
    
    Testing --> CUDA
    Testing --> CPU
```

Sources: [train_gpt2.cu:1-72](), [llmc/dataloader.h:29-59](), [llmc/utils.h:1-15]()

## Model Definition and Data Structures

At the core of llm.c is a modular definition of GPT-2 and GPT-3 style transformer models using flat memory layouts for efficiency.

```mermaid
graph TD
    subgraph "GPT-2 Code Entities"
        GPT2Config["GPT2Config (Struct)"]
        ParamTensors["ParameterTensors (Struct)"]
        ActTensors["ActivationTensors (Struct)"]
    end

    GPT2Config --> |"Defines"| MaxSeq["max_seq_len"]
    GPT2Config --> |"Defines"| Vocab["padded_vocab_size"]
    GPT2Config --> |"Defines"| Layers["num_layers"]

    ParamTensors --> |"Pointer to"| WTE["wte (Weights)"]
    ParamTensors --> |"Pointer to"| QKVW["qkvw (Weights)"]
    
    ActTensors --> |"Pointer to"| Encoded["encoded (Activations)"]
    ActTensors --> |"Pointer to"| LN1["ln1 (Activations)"]

    subgraph "Memory Orchestration"
        MallocPoint["malloc_and_point_parameters()"]
        FillSizes["fill_in_parameter_sizes()"]
    end

    FillSizes --> GPT2Config
    MallocPoint --> ParamTensors
```

Sources: [train_gpt2.cu:87-94](), [train_gpt2.cu:98-115](), [train_gpt2.cu:118-144](), [train_gpt2.cu:147-168](), [train_gpt2.cu:170-207]()

## Memory Management Architecture

The system uses a contiguous memory allocation strategy to minimize fragmentation and allow for efficient sharding in multi-GPU environments.

*   **Contiguous Blocks**: Parameters, activations, and gradients are each allocated as single large blocks of memory via `cudaMalloc` [train_gpt2.cu:155]().
*   **Pointer Offsetting**: Individual tensors (e.g., `wte`, `ln1w`) are simply pointers into these large blocks, calculated by `malloc_and_point_parameters` [train_gpt2.cu:147-168]().
*   **Precision Modes**: The architecture supports `FP32`, `FP16`, and `BF16` (default) via the `floatX` typedef [llmc/zero.cuh:28-34]().

Sources: [train_gpt2.cu:147-168](), [llmc/zero.cuh:28-34](), [llmc/cuda_utils.cuh:40-41]()

## GPU Acceleration and Kernel Library

The CUDA implementation leverages specialized headers for each component of the transformer block.

```mermaid
graph TD
    subgraph "llmc/ Kernel Headers"
        Encoder["encoder.cuh"]
        LayerNorm["layernorm.cuh"]
        MatMul["matmul.cuh"]
        Attention["attention.cuh / cudnn_att.h"]
        Fused["fused_classifier.cuh"]
        AdamW["adamw.cuh"]
    end

    subgraph "External Libraries"
        cuBLAS["cuBLAS / cuBLASLt"]
        cuDNN["cuDNN (Flash Attention)"]
        NCCL["NCCL (Distributed)"]
    end

    Encoder --> |"Forward/Backward"| train_gpt2cu["train_gpt2.cu"]
    LayerNorm --> |"Forward/Backward"| train_gpt2cu
    MatMul --> |"cublas_compute"| cuBLAS
    Attention --> |"Flash Attention"| cuDNN
    NCCL --> |"ncclCheck"| ZeRO["zero.cuh"]
```

Sources: [train_gpt2.cu:45-64](), [llmc/cublas_common.h:42-44](), [llmc/zero.cuh:36-42]()

## Multi-GPU and ZeRO Architecture

For distributed training, llm.c implements the Zero Redundancy Optimizer (ZeRO) to shard state across multiple GPUs.

*   **NCCL Integration**: Uses `ncclComm_t` for high-speed collective communication [llmc/zero.cuh:74]().
*   **Sharding**: Supports Optimizer State Sharding (ZeRO-1) to reduce memory footprint per rank [llmc/zero.cuh:66-71]().
*   **Distributed Data Loading**: The `DataLoader` handles file sharding and intra-shard shuffling across processes [llmc/dataloader.h:29-59]().

For details, see [Multi-GPU Training](#2.2).

Sources: [llmc/zero.cuh:61-80](), [llmc/dataloader.h:142-148]()

## Testing and Verification

Correctness is maintained by a multi-tiered testing framework that validates C/CUDA outputs against PyTorch references.

*   **Binary Interchange**: Models and gradients are exported from PyTorch to a custom binary format for ingestion by C tests.
*   **Precision Validation**: `test_gpt2.cu` performs bit-wise or epsilon-based comparisons for every layer's forward and backward pass.
*   **CI Integration**: GitHub Actions automate dataloader tests and PTX/SASS generation for different GPU architectures (A100, H100) [.github/workflows/ci_tests.yml:1-100]().

For details, see [Testing Framework](#2.3).

Sources: [.github/workflows/ci_tests.yml:13-29](), [dev/test/Makefile:1-167]()

---

