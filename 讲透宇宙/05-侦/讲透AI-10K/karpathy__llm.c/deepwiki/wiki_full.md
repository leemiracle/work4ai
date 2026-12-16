# Page: Overview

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

# Page: Architecture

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

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/test/test_outlier_detector.c](dev/test/test_outlier_detector.c)
- [llmc/adamw.cuh](llmc/adamw.cuh)
- [llmc/outlier_detector.h](llmc/outlier_detector.h)
- [llmc/schedulers.h](llmc/schedulers.h)
- [train_gpt2.c](train_gpt2.c)
- [train_gpt2.cu](train_gpt2.cu)
- [train_gpt2_fp32.cu](train_gpt2_fp32.cu)

</details>



This document explains the end-to-end training process in the `llm.c` codebase, from data loading to model parameter updates. It covers the core components of the training loop and how they interact to enable efficient large language model training without heavy frameworks.

## Overview of the Training Pipeline

The training pipeline in `llm.c` consists of several key components that work together to efficiently train large language models on both CPU and GPU hardware. The pipeline is designed with a focus on performance, memory efficiency, and hardware optimization.

### System Flow: From Code to Execution

The following diagram bridges the conceptual training steps with the specific code entities in `train_gpt2.cu`.

```mermaid
flowchart TD
    subgraph "Data & Configuration"
        [DataLoader] --> |"dataloader_next_batch"| [GPT2_Context]
        [GPT2Config] --> |"defines architecture"| [GPT2_Context]
    end

    subgraph "The Step Loop"
        [GPT2_Context] --> |"gpt2_forward"| [ForwardPass]
        [ForwardPass] --> |"fused_classifier"| [LossCalculation]
        [LossCalculation] --> |"gpt2_backward"| [BackwardPass]
        [BackwardPass] --> |"grad_accumulation"| [GradientSync]
        [GradientSync] --> |"adamw_update"| [OptimizerStep]
    end

    subgraph "Stability & Scheduling"
        [OptimizerStep] --> |"get_learning_rate"| [LRScheduler]
        [LossCalculation] --> |"update_detector"| [OutlierDetector]
        [BackwardPass] --> |"global_norm_squared"| [GradientClipping]
    end

    [LRScheduler] -.-> [llmc/schedulers.h]
    [OutlierDetector] -.-> [llmc/outlier_detector.h]
    [GPT2_Context] -.-> [train_gpt2.cu:struct_GPT2]
```
Sources: [train_gpt2.cu:87-394](), [train_gpt2.cu:1050-1200](), [llmc/dataloader.h:1-50](), [llmc/outlier_detector.h:18-24]()

## Data Loading and Preparation

The pipeline begins with the `DataLoader`, which handles loading tokenized data from binary shards.

### Data Loader Implementation
The `DataLoader` (and its multi-GPU counterpart `DistributedDataLoader`) manages:
1. **Sharding**: Loading `.bin` files that match a pattern [llmc/dataloader.h:18-20]().
2. **Batching**: Providing `inputs` ($B, T$) and `targets` ($B, T$) for each step via `dataloader_next_batch` [llmc/dataloader.h:18]().
3. **Resetting**: Returning to the start of the dataset after an epoch [llmc/dataloader.h:18]().

Sources: [llmc/dataloader.h:1-20](), [train_gpt2.cu:18-20]()

## Model Architecture and Memory

The model is represented by a `GPT2` struct which encapsulates the configuration, parameters, and activations.

### Parameter and Activation Tensors
Memory is managed as flat buffers to maximize cache locality and simplify CUDA kernels.
- **`ParameterTensors`**: Holds weights for `wte`, `wpe`, `ln`, `qkv`, `attproj`, `fc`, and `fcproj` [train_gpt2.cu:98-115]().
- **`ActivationTensors`**: Stores intermediate results needed for the backward pass, such as `ln1_mean`, `ln1_rstd`, and `atty` [train_gpt2.cu:171-200]().

The function `malloc_and_point_parameters` allocates a single large block of memory and sets the individual pointers within the `ParameterTensors` struct to their respective offsets [train_gpt2.cu:147-168]().

Sources: [train_gpt2.cu:87-115](), [train_gpt2.cu:147-200]()

## The Forward and Backward Pass

### Forward Pass Pipeline
The `gpt2_forward` function orchestrates the layer execution:
1. **Encoder**: Combines token and positional embeddings [llmc/encoder.cuh:46-47]().
2. **Blocks**: Iterates through $L$ transformer layers. Each block performs LayerNorm, Attention, and Feed-Forward operations [train_gpt2.cu:644-755]().
3. **Classifier**: Computes the final logits and cross-entropy loss using the `fused_classifier` kernel, which improves stability and performance by combining Softmax and Cross-Entropy [llmc/fused_classifier.cuh:59]().

### Backward Pass and Gradient Accumulation
The `gpt2_backward` function computes gradients in reverse order. To support large effective batch sizes on limited hardware, `llm.c` uses **Gradient Accumulation**:
- Gradients are accumulated into the `grads_memory` buffer using `+=` operations [train_gpt2_fp32.cu:5-12]().
- After $N$ accumulation steps, the optimizer performs a single update [train_gpt2.cu:1050-1100]().

Sources: [train_gpt2.cu:644-783](), [llmc/fused_classifier.cuh:59](), [train_gpt2_fp32.cu:5-12]()

## Optimization and Training Stability

### AdamW Optimizer
The `adamw_update` kernel implements the AdamW algorithm with:
- **Momentum ($m$ & $v$)**: First and second moment estimates [llmc/adamw.cuh:29-34]().
- **Weight Decay**: Applied directly to the parameter update [llmc/adamw.cuh:40]().
- **Stochastic Rounding**: Used when updating low-precision parameters from FP32 master weights to preserve accuracy [llmc/adamw.cuh:41-43]().

### Learning Rate Scheduling
The `LearningRateScheduler` struct supports several decay strategies, most notably **Cosine Decay** with linear warmup:
- **Warmup**: Linearly increases LR from 0 to max over a set number of iterations [llmc/schedulers.h:30-31]().
- **Cosine Decay**: Decays the LR following a cosine curve down to a `final_learning_rate_frac` [llmc/schedulers.h:32-39]().

### Training Stability Tools
1. **Gradient Clipping**: Uses `global_norm_squared` to calculate the total norm of all gradients and scales them down if they exceed a threshold, preventing "exploding gradients" [llmc/global_norm.cuh:63-64]().
2. **Outlier Detector**: The `OutlierDetector` tracks a window of loss values and calculates the **z-score** of new measurements. This allows the system to identify and log loss spikes or training instability [llmc/outlier_detector.h:1-70]().

```mermaid
graph LR
    subgraph "Optimizer Pipeline"
        [Grads] --> [GlobalNorm]
        [GlobalNorm] --> |"if norm > max"| [ClipGrads]
        [ClipGrads] --> [AdamWUpdate]
        [LRScheduler] --> |"new_lr"| [AdamWUpdate]
        [AdamWUpdate] --> [Params]
    end

    subgraph "Stability Monitor"
        [Loss] --> [OutlierDetector]
        [OutlierDetector] --> |"z-score"| [LogWarning]
    end
```
Sources: [llmc/adamw.cuh:18-62](), [llmc/schedulers.h:28-41](), [llmc/global_norm.cuh:63-64](), [llmc/outlier_detector.h:36-70]()

## Implementation Tier Differences

| Feature | CPU (`train_gpt2.c`) | FP32 CUDA (`train_gpt2_fp32.cu`) | Mixed Precision (`train_gpt2.cu`) |
| :--- | :--- | :--- | :--- |
| **Parallelism** | OpenMP Pragmas [train_gpt2.c:7-21]() | CUDA Kernels | CUDA + Tensor Cores |
| **Memory Layout** | Flat float arrays | Flat float arrays | `floatX` (BF16/FP16) [train_gpt2.cu:99]() |
| **Vectorization** | Naive loops [train_gpt2.c:42-57]() | `float4` Vectorization [train_gpt2_fp32.cu:76-90]() | `Packed128` / `floatX` |
| **Optimizer** | Simple SGD/Adam | FP32 AdamW | AdamW + Master Weights [llmc/adamw.cuh:50-62]() |

Sources: [train_gpt2.c:1-57](), [train_gpt2_fp32.cu:70-90](), [train_gpt2.cu:99](), [llmc/adamw.cuh:50-62]()

---

# Page: Multi-GPU Training

# Multi-GPU Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmc/utils.h](llmc/utils.h)
- [llmc/zero.cuh](llmc/zero.cuh)
- [scripts/multi_node/run_gpt2_124M_fs.sbatch](scripts/multi_node/run_gpt2_124M_fs.sbatch)
- [scripts/multi_node/run_gpt2_124M_mpi.sh](scripts/multi_node/run_gpt2_124M_mpi.sh)
- [scripts/multi_node/run_gpt2_124M_tcp.sbatch](scripts/multi_node/run_gpt2_124M_tcp.sbatch)
- [train_gpt2.cu](train_gpt2.cu)

</details>



This page documents the distributed training capabilities in `llm.c` that enable training across multiple GPUs. Multi-GPU training allows distributing computational workload and memory requirements across multiple devices, making it possible to train larger models faster. This document focuses on the implementation of ZeRO (Zero Redundancy Optimizer) techniques, communication methods between GPUs, and gradient synchronization.

## ZeRO Optimization Framework

The `llm.c` repository implements ZeRO optimization, a memory-efficient distributed training approach that reduces memory redundancy by sharding model states across GPUs.

### ZeRO Stages

ZeRO in `llm.c` is implemented with different stages, each providing different memory optimization levels:

```mermaid
graph TD
    subgraph "ZeRO_Stage_0_[Traditional_Data_Parallelism]"
        GPU0_S0["GPU 0"] 
        GPU1_S0["GPU 1"]
        
        subgraph "GPU_0_Memory"
            GPU0_P0["Full Model Parameters"]
            GPU0_G0["Full Gradients"]
            GPU0_O0["Full Optimizer States"]
        end
        
        subgraph "GPU_1_Memory"
            GPU1_P0["Full Model Parameters"]
            GPU1_G0["Full Gradients"]
            GPU1_O0["Full Optimizer States"]
        end
    end
    
    subgraph "ZeRO_Stage_1_[Optimizer_State_Sharding]"
        GPU0_S1["GPU 0"]
        GPU1_S1["GPU 1"]
        
        subgraph "GPU_0_Memory_S1"
            GPU0_P1["Full Model Parameters"]
            GPU0_G1["Full Gradients"]
            GPU0_O1["Optimizer States (Shard 0)"]
        end
        
        subgraph "GPU_1_Memory_S1"
            GPU1_P1["Full Model Parameters"]
            GPU1_G1["Full Gradients"]
            GPU1_O1["Optimizer States (Shard 1)"]
        end
    end
```

The implementation currently supports:

- **Stage 0**: Traditional data parallelism with no sharding. Each GPU maintains complete copies of model parameters, gradients, and optimizer states. [llmc/zero.cuh:67-68]()
- **Stage 1**: Optimizer State Sharding (OSS). Optimizer states (momentum and variance in Adam) are partitioned across GPUs, reducing memory requirements proportionally to the number of GPUs. [llmc/zero.cuh:68-71]()

Higher stages (2 and 3) are defined in the configuration but primarily serve as placeholders for future horizontal model sharding (FSDP). [llmc/zero.cuh:69-71]()

Sources: [llmc/zero.cuh:65-72](), [train_gpt2.cu:71]()

## Multi-GPU Configuration and Initialization

The multi-GPU system is managed through a central configuration structure and several initialization methods to establish the `ncclComm_t` communicator.

### MultiGpuConfig Structure

```mermaid
classDiagram
    class MultiGpuConfig {
        +int process_rank
        +int num_processes
        +int local_device_idx
        +int zero_stage
        +size_t shard_num_parameters
        +ncclComm_t nccl_comm
        +cudaStream_t nccl_stream
        +cudaEvent_t compute_nccl_sync
        +float* unified_buffer
    }
    
    MultiGpuConfig --|> "multi_gpu_config_init()" : "Initialized by"
    MultiGpuConfig --|> "set_zero_configs()" : "Configured by"
```

The `MultiGpuConfig` struct tracks critical information about the distributed training setup:
- `process_rank`: Unique identifier for each process (0 to `num_processes-1`). [llmc/zero.cuh:62]()
- `num_processes`: Total number of processes/GPUs in the system. [llmc/zero.cuh:63]()
- `nccl_comm`: The NCCL communication primitive used for collective multi-GPU work. [llmc/zero.cuh:74]()
- `nccl_stream`: A dedicated CUDA Stream to perform NCCL operations, enabling compute-communication overlap. [llmc/zero.cuh:75]()

Sources: [llmc/zero.cuh:61-79](), [train_gpt2.cu:66-71]()

### Initialization Methods

`llm.c` supports three primary methods to share the `ncclUniqueId` required for `ncclCommInitRank`.

| Method | Implementation | Use Case |
| :--- | :--- | :--- |
| **TCP** | `get_nccl_id_via_tcp` | Multi-node setups where rank 0 acts as a socket server. [llmc/zero.cuh:225-288]() |
| **Filesystem** | `get_nccl_id_via_fs` | Clusters with a shared filesystem (e.g., NFS, Lustre). [llmc/zero.cuh:308-348]() |
| **MPI** | `MPI_Bcast` | HPC environments where MPI handles process orchestration. [llmc/zero.cuh:431-436]() |

For TCP and FS methods, `llm.c` can be compiled without MPI dependency using `NO_USE_MPI=1`. [scripts/multi_node/run_gpt2_124M_tcp.sbatch:14]()

Sources: [llmc/zero.cuh:225-466](), [scripts/multi_node/run_gpt2_124M_tcp.sbatch:82-83]()

## Parameter Sharding and Gradient Communication

### Parameter Sharding Logic

In ZeRO Stage 1, the optimizer states are sharded. The `multi_gpu_get_shard_offset` function calculates the specific slice of the parameter array a process is responsible for updating.

```mermaid
flowchart TD
    subgraph "Sharding_Process"
        Input["Total Parameters (N)"] --> ShardFunc["multi_gpu_get_shard_offset()"]
        ShardFunc --> Offset["shard_offset = rank * (N/world_size)"]
        ShardFunc --> Size["shard_size = N/world_size"]
    end
```

This logic ensures that each GPU only processes a unique subset of the `AdamW` optimizer states, significantly reducing the memory footprint of the `m` (mean) and `v` (variance) buffers. [llmc/zero.cuh:496-507]()

### Gradient Aggregation Strategies

Synchronization occurs via `multi_gpu_async_reduce_gradient`, which selects the NCCL collective based on the ZeRO stage:

1.  **ZeRO-0 (AllReduce)**: Every GPU receives the fully averaged gradient for all parameters. [llmc/zero.cuh:534-535]()
2.  **ZeRO-1 (ReduceScatter)**: Each GPU receives only the averaged gradient for the shard of parameters it is responsible for updating. [llmc/zero.cuh:536-540]()

```mermaid
sequenceDiagram
    participant GPU_Compute as "Compute Stream"
    participant NCCL_Stream as "nccl_stream"
    
    GPU_Compute->>GPU_Compute: Backward Pass (Gradients)
    GPU_Compute->>NCCL_Stream: cudaEventRecord(compute_nccl_sync)
    NCCL_Stream->>NCCL_Stream: cudaStreamWaitEvent(compute_nccl_sync)
    Note over NCCL_Stream: ncclReduceScatter / ncclAllReduce
    NCCL_Stream->>GPU_Compute: Synchronization
```

Sources: [llmc/zero.cuh:514-553](), [train_gpt2.cu:929-937]()

## Multi-Node Execution

Multi-node training is facilitated by scripts in `scripts/multi_node/`. These scripts handle environment variables like `NCCL_IB_DISABLE` (to enable InfiniBand) and `NCCL_NET_GDR_LEVEL` (for GPUDirect RDMA). [scripts/multi_node/run_gpt2_124M_tcp.sbatch:42-43]()

Key SLURM/Run Parameters:
- `-pn`: Total number of tasks (processes). [scripts/multi_node/run_gpt2_124M_tcp.sbatch:79]()
- `-pr`: Process rank. [scripts/multi_node/run_gpt2_124M_tcp.sbatch:80]()
- `-ps`: Server IP for TCP initialization. [scripts/multi_node/run_gpt2_124M_tcp.sbatch:82]()

Sources: [scripts/multi_node/run_gpt2_124M_tcp.sbatch:79-83](), [scripts/multi_node/run_gpt2_124M_fs.sbatch:21]()

## Practical Considerations

| Consideration | Technical Detail |
| :--- | :--- |
| **Divisibility** | For ZeRO-1, the number of parameters must be divisible by the number of processes. [llmc/zero.cuh:500-503]() |
| **Memory Fallback** | `cudaMallocConditionallyManaged` is used to allow "spilling" to CPU memory if GPU VRAM is exceeded during allocation. [llmc/cuda_utils.cuh:133-146]() |
| **Precision** | NCCL operations use `ncclFloatX`, which maps to `ncclBfloat16`, `ncclHalf`, or `ncclFloat` based on build flags. [llmc/zero.cuh:28-34]() |

Sources: [llmc/zero.cuh:28-34](), [llmc/zero.cuh:500-503](), [llmc/cuda_utils.cuh:133-146]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/ci_gpu.yml](.github/workflows/ci_gpu.yml)
- [.github/workflows/ci_tests.yml](.github/workflows/ci_tests.yml)
- [README.md](README.md)
- [dev/data/hellaswag.py](dev/data/hellaswag.py)
- [dev/data/mmlu.py](dev/data/mmlu.py)
- [dev/loss_checker_ci.py](dev/loss_checker_ci.py)
- [dev/test/Makefile](dev/test/Makefile)
- [dev/test/device_file_io.cu](dev/test/device_file_io.cu)
- [llmc/dataloader.h](llmc/dataloader.h)
- [llmc/rand.h](llmc/rand.h)
- [test_gpt2.cu](test_gpt2.cu)
- [test_gpt2_fp32.cu](test_gpt2_fp32.cu)

</details>



## Purpose and Scope

The testing framework in `llm.c` is designed to validate the numerical correctness of model implementations against a trusted PyTorch reference. It ensures that the C and CUDA versions of GPT-2 produce identical logits, gradients, and optimization trajectories (loss progression) within acceptable floating-point tolerances. The framework covers multiple implementation tiers, including the CPU-only `test_gpt2.c`, the FP32-specific `test_gpt2_fp32.cu`, and the main mixed-precision `test_gpt2.cu`.

## Testing Architecture Overview

The testing system uses a "debug state" binary format to bridge the gap between the Python reference and the C/CUDA implementations.

### Natural Language to Code Entity Mapping: Verification Pipeline

```mermaid
graph TD
    subgraph "Python Reference Space (train_gpt2.py)"
        A["PyTorch GPT-2"] -- "write_state()" --> B["gpt2_124M_debug_state.bin"]
    end

    subgraph "C/CUDA Testing Space (test_gpt2.cu)"
        B -- "freadCheck()" --> C["expected_logits / expected_grads"]
        D["GPT2 model instance"] -- "gpt2_forward()" --> E["calculated_logits"]
        D -- "gpt2_backward()" --> F["calculated_grads"]
        
        C & E -- "check_tensor()" --> G["Logit Validation"]
        C & F -- "check_tensor()" --> H["Gradient Validation"]
        
        I["Optimization Loop (10 steps)"] -- "gpt2_update()" --> J["Loss Progression Check"]
    end

    style B stroke-dasharray: 5 5
```
Sources: [test_gpt2.cu:91-160](), [test_gpt2.cu:171-329]()

## Core Components

### 1. The Debug State Binary Format
The testing framework relies on `gpt2_124M_debug_state.bin`. This file contains a snapshot of a single training iteration from PyTorch, including:
- **Header**: Magic number `20240327` and version `2`. [test_gpt2.cu:130-135]()
- **Dimensions**: Batch size `B` and sequence length `T`. [test_gpt2.cu:136-137]()
- **Inputs**: Integer tokens `x` and targets `y`. [test_gpt2.cu:147-150]()
- **Reference Tensors**: FP32 values for logits, loss, and all parameter gradients. [test_gpt2.cu:152-159]()

### 2. `check_tensor` Utility
The `check_tensor` function is the primary validation tool. It performs element-wise comparison between a calculated tensor `a` and a reference tensor `b`.

```mermaid
flowchart TD
    Start["check_tensor(a, b, n, label)"] --> Loop["For i in 0 to n-1"]
    Loop --> CalcThresh["t_eff = threshold + |b[i]| * epsilon"]
    CalcThresh --> Diff["diff = |a[i] - b[i]|"]
    Diff --> Compare{"diff > t_eff?"}
    Compare -- "Yes" --> Fail["ok = 0"]
    Compare -- "No" --> Stats["Update max_diff & rel_error"]
    Stats --> Loop
    Loop -- "Done" --> Result["Print TENSOR OK/NOT OK"]
```
Sources: [test_gpt2.cu:5-46]()

### 3. Verification Pipeline (`test_gpt2.cu`)
The main test harness performs three distinct validation phases:
1. **Logit Validation**: Compares the output of `gpt2_forward` against `expected_logits`. [test_gpt2.cu:171-203]()
2. **Gradient Validation**: After `gpt2_backward`, it compares the gradients of every parameter (WTE, WPE, Conv1D weights, LayerNorm scales/biases) against the PyTorch reference. [test_gpt2.cu:210-290]()
3. **Optimization Loop**: Executes 10 steps of `gpt2_update` and compares the resulting loss values to ensure the AdamW optimizer implementation is correct. [test_gpt2.cu:292-329]()

## Implementation Variants

### test_gpt2.cu (Mixed Precision)
This is the primary test for the production CUDA code. It supports `BF16` and `FP16` precision modes. Because lower precision introduces numerical drift, it uses a dynamic epsilon (typically `0.079` for BF16) within `check_tensor`.
Sources: [test_gpt2.cu:14-18](), [test_gpt2.cu:102-106]()

### test_gpt2_fp32.cu (Legacy/Reference)
A simpler version of the test for the pure FP32 CUDA implementation. It disables `TF32` to ensure maximum numerical strictness during validation.
Sources: [test_gpt2_fp32.cu:41-45]()

### check_tensor Thresholds
Thresholds are adjusted based on the precision and the specific parameter type. For example, in mixed precision:
- **WTE (Embedding)**: `5.0e-1`
- **LN (LayerNorm)**: `1.0e-2`
- **FC (FeedForward)**: `1.0e-1`
Sources: [test_gpt2.cu:270-275]()

## CI Workflows

The repository uses GitHub Actions to automate testing across different platforms and hardware.

| Workflow File | Scope | Key Tasks |
| :--- | :--- | :--- |
| `.github/workflows/ci.yml` | CPU Validation | Builds `test_gpt2` on Ubuntu, macOS, and Windows. Tests with and without OpenMP. |
| `.github/workflows/ci_gpu.yml` | GPU Validation | Builds `test_gpt2cu` in FP32 and BF16. Tests `USE_CUDNN=1` paths. |
| `.github/workflows/ci_tests.yml` | Unit Tests | Runs `test_dataloader` and generates PTX/SASS logs for A100/H100. |

Sources: [.github/workflows/ci.yml:14-85](), [.github/workflows/ci_gpu.yml:14-119](), [.github/workflows/ci_tests.yml:14-29]()

### Loss Checker Utility
For CI runs that lack a full reference state file, `dev/loss_checker_ci.py` compares the stdout of a training run against hardcoded expected loss values for the first 10 steps of GPT-2 124M.
Sources: [dev/loss_checker_ci.py:58-63]()

## Data Loader Testing
The `dev/test/test_dataloader.c` utility validates the `DataLoader` struct defined in `llmc/dataloader.h`. It ensures that data sharding, shuffling, and multi-process offsets are handled correctly.
Sources: [llmc/dataloader.h:29-59](), [dev/test/Makefile:161-162]()

---

# Page: Core Components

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

# Page: CUDA GPT-2 Implementation

# CUDA GPT-2 Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/cuda/fused_residual_forward.cu](dev/cuda/fused_residual_forward.cu)
- [llmc/attention.cuh](llmc/attention.cuh)
- [llmc/encoder.cuh](llmc/encoder.cuh)
- [llmc/fused_classifier.cuh](llmc/fused_classifier.cuh)
- [llmc/gelu.cuh](llmc/gelu.cuh)
- [llmc/global_norm.cuh](llmc/global_norm.cuh)
- [llmc/layernorm.cuh](llmc/layernorm.cuh)
- [llmc/matmul.cuh](llmc/matmul.cuh)
- [train_gpt2.cu](train_gpt2.cu)

</details>



This document details the CUDA implementation of the GPT-2 transformer model in the `llm.c` codebase. It covers the architecture, memory management, forward/backward passes, and optimization strategies used to efficiently train and run GPT-2 models on NVIDIA GPUs.

## Overview

The CUDA GPT-2 implementation is a high-performance, memory-efficient training and inference system for GPT-2 language models. It leverages custom CUDA kernels for maximum GPU utilization and includes optimizations such as kernel fusion, tensor core acceleration, activation recomputation, and multi-GPU parallelism via ZeRO sharding.

```mermaid
graph TD
    subgraph "CUDA GPT-2 System (train_gpt2.cu)"
        ModelDef["GPT2Config Struct"]
        ParamMgmt["ParameterTensors Struct"]
        ActivMgmt["ActivationTensors Struct"]
        ForwardPass["gpt2_forward()"]
        BackwardPass["gpt2_backward()"]
        Optimizer["adamw_update()"]
        MultiGPU["zero.cuh (ZeRO-1)"]
        Build["gpt_build_from_checkpoint()"]
    end

    ModelDef --> ParamMgmt
    ModelDef --> ActivMgmt
    ParamMgmt --> ForwardPass
    ActivMgmt --> ForwardPass
    ForwardPass --> BackwardPass
    BackwardPass --> Optimizer
    MultiGPU --> BackwardPass
    MultiGPU --> Optimizer
    Build --> ParamMgmt
```

Sources: [train_gpt2.cu:87-116](), [train_gpt2.cu:170-206](), [train_gpt2.cu:644-831]()

## GPT-2 Model Definition

The GPT-2 model is defined through structures that represent its configuration, parameters, and activations.

### Model Configuration

The `GPT2Config` structure defines the core architectural parameters of the GPT-2 model:

```mermaid
classDiagram
    class GPT2Config {
        int max_seq_len
        int vocab_size
        int padded_vocab_size
        int num_layers
        int num_heads
        int channels
    }
```

The system calculates parameter sizes based on these fields in `fill_in_parameter_sizes`. Vocabulary size is often padded to a multiple of 128 for Tensor Core alignment.

Sources: [train_gpt2.cu:87-94](), [train_gpt2.cu:118-144]()

### Parameter Organization

The parameters of the model are organized in the `ParameterTensors` structure, which contains pointers to 16 distinct tensor types.

| Tensor Name | Shape | Description |
|------------|-------|-------------|
| `wte` | (V, C) | Token Embedding Matrix |
| `wpe` | (maxT, C) | Position Embedding Matrix |
| `ln1w`, `ln1b` | (L, C) | LayerNorm 1 Weights/Biases |
| `qkvw`, `qkvb` | (L, 3*C, C) | QKV Projection Weights/Biases |
| `attprojw`, `attprojb` | (L, C, C) | Attention Output Projection |
| `ln2w`, `ln2b` | (L, C) | LayerNorm 2 Weights/Biases |
| `fcw`, `fcb` | (L, 4*C, C) | MLP Hidden Layer Weights/Biases |
| `fcprojw`, `fcprojb` | (L, C, 4*C) | MLP Output Projection |
| `lnfw`, `lnfb` | (C) | Final LayerNorm Weights/Biases |

Sources: [train_gpt2.cu:98-115](), [train_gpt2.cu:118-139]()

## Memory Management

Memory management uses a flat allocation strategy to minimize fragmentation and improve `cudaMemcpy` performance.

### Parameter and Activation Layout

Parameters are allocated in a single contiguous memory block on the GPU via `cudaMalloc`. Pointers within the `ParameterTensors` structure are then assigned offsets into this block.

```mermaid
graph LR
    subgraph "Flat Memory Layout"
        MemBlock["Single cudaMalloc Block"]
        subgraph "Code Entities"
            wte_ptr["params->wte"]
            wpe_ptr["params->wpe"]
            ln1_ptr["params->ln1w"]
        end
    end
    
    MemBlock -->|Offset 0| wte_ptr
    MemBlock -->|Offset V*C| wpe_ptr
    MemBlock -->|Offset (V+maxT)*C| ln1_ptr
```

Sources: [train_gpt2.cu:147-168](), [train_gpt2.cu:219-254]()

### Activation Recomputation

To save memory during training, the implementation supports multiple `recompute` levels. This is controlled by the `ActivationTensors` layout, where certain buffers (like `ln1`, `ln2`, `fch`) are only allocated if recomputation is disabled.

1. **recompute=0**: Store all activations (fastest, high memory).
2. **recompute=1**: Recompute GELU activations (`fch` not stored).
3. **recompute=2**: Recompute GELU and LayerNorm (`ln1`, `ln2` not stored).

Sources: [train_gpt2.cu:170-206](), [train_gpt2.cu:256-283]()

## Forward-Backward Pipeline

The training process is orchestrated through `gpt2_forward` and `gpt2_backward`.

### Forward Pass

The forward pass utilizes fused kernels to reduce memory bandwidth:
- **Fused Residual**: `fused_residual_forward5` combines the residual addition with the subsequent LayerNorm.
- **Fused Classifier**: `fused_classifier` combines the final linear layer (projection to vocab), Softmax, and Cross-Entropy loss calculation. It avoids materializing the full (B, T, V) logit matrix when possible.

Sources: [train_gpt2.cu:644-755](), [llmc/layernorm.cuh:142-207](), [llmc/fused_classifier.cuh:68-133]()

### Backward Pass

The backward pass implements gradient accumulation. Activations are accessed in reverse order to maximize cache hits.
- **Stochastic Rounding**: Used when updating weights in BF16/FP16 modes to maintain precision without full FP32 master weights for all tensors.
- **Global Norm**: `global_norm_squared` calculates the total gradient norm across all parameters for gradient clipping.

Sources: [train_gpt2.cu:756-831](), [llmc/global_norm.cuh:15-46](), [llmc/encoder.cuh:108-116]()

## Mixed-Precision Modes

The implementation supports three primary precision modes:
- **FP32**: Traditional single-precision training.
- **BF16**: Brain Floating Point (default for modern GPUs).
- **FP16**: Standard half-precision.

In mixed-precision modes, the code uses the `floatX` typedef, which resolves to `__nv_bfloat16` or `half` depending on the build flags.

Sources: [llmc/cuda_common.h:28-34](), [train_gpt2.cu:431-495]()

## Key Interfaces

### gpt_build_from_descriptor

The `gpt_build_from_checkpoint` function (and its descriptor-based variant) initializes the `GPT2` context. It:
1. Reads the model header (magic numbers, version).
2. Sets hyperparameters in `GPT2Config`.
3. Allocates memory for parameters and activations.
4. Loads weights from disk into the GPU parameter block.

Sources: [train_gpt2.cu:562-638]()

### Fused Classifier

The `fused_classifier` is a performance-critical kernel. It implements the "Online Softmax" algorithm to calculate loss and logit gradients in a single pass over the vocabulary dimension, significantly reducing memory traffic.

```mermaid
graph TD
    subgraph "fused_classifier_kernel5"
        S1["Load Logits"]
        S2["prepare_softmax_blockwide3 (Online Max/Sum)"]
        S3["Calculate Loss (Target Prob)"]
        S4["Calculate Gradients (prob - indicator)"]
        S5["Store Logit Gradients (In-place)"]
    end
    S1 --> S2 --> S3 --> S4 --> S5
```

Sources: [llmc/fused_classifier.cuh:19-63](), [llmc/fused_classifier.cuh:68-133]()

---

# Page: PyTorch Reference Implementation

# PyTorch Reference Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_gpt2.py](train_gpt2.py)

</details>



This document describes the PyTorch reference implementation in the `llm.c` repository. It serves as the "ground truth" for the GPU-accelerated C/CUDA version, providing a clean, readable model that generates checkpoints, validation data, and expected outputs for testing.

## Purpose and Role

The PyTorch reference implementation (`train_gpt2.py`) is the primary tool for ensuring the correctness of the C/CUDA implementation. It handles model initialization, data loading, and training loop orchestration in a high-level environment.

```mermaid
flowchart LR
    subgraph "PyTorch Reference [train_gpt2.py]"
        PyModel["GPT Class"]
        PyTraining["Training Loop"]
        PyWrite["write_model() / write_state()"]
    end
    
    subgraph "C/CUDA Implementation [train_gpt2.cu]"
        CModel["GPT2 Context"]
        CTraining["train_gpt2.cu Loop"]
        CLoad["gpt2_build_from_checkpoint()"]
    end
    
    subgraph "Test Infrastructure [test_gpt2.cu]"
        TestSuite["test_gpt2.cu"]
        Compare["check_tensor()"]
    end
    
    PyModel --> PyTraining
    PyTraining --> PyWrite
    PyWrite --> |"gpt2_124M.bin"| CLoad
    PyWrite --> |"gpt2_124M_debug_state.bin"| TestSuite
    CLoad --> CModel
    CModel --> CTraining
    CModel --> TestSuite
    TestSuite --> Compare
```

Sources: [train_gpt2.py:1-17](), [test_gpt2.cu:1-46]()

## Model Architecture

The PyTorch implementation defines the GPT-2 architecture using standard `nn.Module` components. This structure is mirrored exactly in the C/CUDA implementation's memory layout.

### Core Components

The model is organized into a hierarchy of classes:

| Class | Description | Key Sub-modules |
|-------|-------------|-----------------|
| `GPT` | Main container | `transformer.wte`, `transformer.wpe`, `transformer.h`, `lm_head` |
| `Block` | Transformer layer | `ln_1`, `attn`, `ln_2`, `mlp` |
| `CausalSelfAttention` | Multi-head attention | `c_attn` (QKV), `c_proj` (Output) |
| `MLP` | Feed-forward network | `c_fc` (Up-proj), `c_proj` (Down-proj) |

Sources: [train_gpt2.py:48-143]()

### Weight Tying and Initialization
The implementation enforces weight tying between the token embedding (`wte`) and the language modeling head (`lm_head`) [train_gpt2.py:140-142](). It also implements the specialized GPT-2 initialization scheme where residual projections are scaled by $1/\sqrt{2 \times N_{layers}}$ [train_gpt2.py:151-152]().

### Flash Attention
The reference supports `Flash Attention` via `torch.nn.functional.scaled_dot_product_attention` when the `FLASH` global flag is enabled [train_gpt2.py:73-75](). If disabled, it falls back to a manual implementation that materializes the $(T, T)$ attention matrix [train_gpt2.py:77-82]().

Sources: [train_gpt2.py:46-86](), [train_gpt2.py:149-161]()

## PyTorch to C/CUDA Bridge

The bridge consists of binary export functions that translate PyTorch tensors into a flat format readable by C.

### write_model and write_state
The `write_model` function exports the model parameters to a `.bin` file. It includes a header with a magic number (`20240326`), version, and hyperparameters (`V, T, L, C`) [train_gpt2.py:431-450](). 

The `write_state` function exports a "debug state" containing:
1. Input tokens and target tokens [train_gpt2.py:489-490]()
2. Forward pass outputs (logits and loss) [train_gpt2.py:491-492]()
3. Backward pass gradients for every parameter [train_gpt2.py:494-500]()

```mermaid
flowchart TD
    subgraph "Serialization [train_gpt2.py]"
        direction TB
        M["write_model()"]
        S["write_state()"]
        H["write_tokenizer()"]
    end

    subgraph "Binary Format"
        Header["Header (int32 array)"]
        Payload["Flat Float/Bfloat16 Tensors"]
    end

    M --> Header
    M --> Payload
    S --> Payload
```

Sources: [train_gpt2.py:383-524]()

## Data Loading and DDP

The `DistributedDataLoader` is designed to be bit-compatible with the C `DataLoader`.

### Sharding Logic
In a distributed setting (`DDP`), the loader shards the data across processes. It loads `.bin` shards (tokenized datasets like FineWeb) and ensures each rank sees a unique subset of the data [train_gpt2.py:302-330]().

### Multi-GPU Coordination
The implementation uses `torch.distributed` for DDP training. It supports `ZeroRedundancyOptimizer` (ZeRO-1) to shard optimizer states across GPUs, reducing memory overhead [train_gpt2.py:34-35](), [train_gpt2.py:628-634]().

Sources: [train_gpt2.py:302-378](), [train_gpt2.py:596-640]()

## Training and Optimization

The PyTorch training loop serves as the reference for hyperparameter scheduling and optimization steps.

### Optimizer Configuration
The `configure_optimizers` method splits parameters into two groups:
1. **Decayed**: 2D weights (matmul weights) [train_gpt2.py:255-256]()
2. **Non-decayed**: 1D weights (biases and LayerNorm scales) [train_gpt2.py:257-258]()

### Training Loop Steps
For each iteration, the reference implementation:
1. Calculates the learning rate using a cosine schedule with warmup [train_gpt2.py:716-728]().
2. Performs a forward pass under `torch.amp.autocast` for mixed precision [train_gpt2.py:756-760]().
3. Executes `loss.backward()` and clips the global gradient norm to 1.0 [train_gpt2.py:773-775]().
4. Updates parameters via `optimizer.step()` [train_gpt2.py:777]().

Sources: [train_gpt2.py:241-270](), [train_gpt2.py:704-855]()

## Summary Table of Entities

| Entity | File | Description |
|--------|------|-------------|
| `GPTConfig` | `train_gpt2.py` | Holds `n_layer`, `n_head`, `n_embd`, etc. |
| `NewGELU` | `train_gpt2.py` | Exact GELU implementation used by OpenAI. |
| `write_model` | `train_gpt2.py` | Exports weights to `.bin` for C/CUDA consumption. |
| `write_state` | `train_gpt2.py` | Exports activation/gradient snapshots for testing. |
| `DistributedDataLoader` | `train_gpt2.py` | Reference data loader for sharded `.bin` datasets. |

Sources: [train_gpt2.py:40-43](), [train_gpt2.py:121-127](), [train_gpt2.py:302-302](), [train_gpt2.py:431-431](), [train_gpt2.py:483-483]()

---

# Page: CPU Implementation

# CPU Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_gpt2.c](test_gpt2.c)
- [train_gpt2.c](train_gpt2.c)
- [train_gpt2_fp32.cu](train_gpt2_fp32.cu)

</details>



This page details the CPU-only implementation of GPT-2 in `llm.c`. It covers the reference C implementation (`train_gpt2.c`) and the FP32 CUDA variant (`train_gpt2_fp32.cu`), which bridges the gap between simple C code and highly optimized mixed-precision kernels.

## Design Philosophy

The CPU implementation serves as the "gold standard" for correctness. It is designed to be:
1. **Readable**: Minimal use of complex abstractions or processor-specific intrinsics [train_gpt2.c:3-6]().
2. **Parallel**: Uses OpenMP pragmas to provide significant speedups on multi-core CPUs with minimal code complexity [train_gpt2.c:7-9]().
3. **Flat Memory Layout**: All parameters, gradients, and activations are stored in large, contiguous float arrays to simplify memory management and improve cache locality [train_gpt2.c:583-676]().

```mermaid
graph TD
    subgraph "Data Structures (train_gpt2.c)"
        GPT2["struct GPT2"]
        Config["struct GPT2Config"]
        Params["struct ParameterTensors"]
        Acts["struct ActivationTensors"]
    end

    subgraph "Functions"
        Forward["gpt2_forward()"]
        Backward["gpt2_backward()"]
        Update["gpt2_update()"]
    end

    GPT2 --> Config
    GPT2 --> Params
    GPT2 --> Acts

    Forward --> encoder_forward["encoder_forward()"]
    Forward --> layernorm_forward["layernorm_forward()"]
    Forward --> matmul_forward["matmul_forward()"]
    Forward --> attention_forward["attention_forward()"]

    Backward --> crossentropy_softmax_backward["crossentropy_softmax_backward()"]
    Backward --> matmul_backward["matmul_backward()"]
    Backward --> layernorm_backward["layernorm_backward()"]

    Update --> adamw_update["adamw_update()"]
```
Sources: [train_gpt2.c:31-33](), [train_gpt2.c:525-705](), [train_gpt2.c:765-1033]()

---

## Memory Layout Strategy

The implementation avoids fragmented allocations. Instead, it calculates the total size required for all tensors and performs a single large allocation.

- **Parameters (`params_memory`)**: Stores `wte`, `wpe`, and all layer weights/biases [train_gpt2.c:583-599]().
- **Gradients (`grads_memory`)**: Mirror of the parameter memory for storing `dL/dW` [train_gpt2.c:601-615]().
- **Activations (`acts_memory`)**: Stores intermediate values like `ln1`, `qkv`, and `atty` for the backward pass [train_gpt2.c:667-676]().

This layout allows the `adamw_update` function to iterate over the entire parameter/gradient memory as a single flat array [train_gpt2.c:1025-1032]().

---

## Transformer Block Pipeline

The core logic is contained within the forward and backward passes. The implementation follows the standard GPT-2 transformer architecture:

### Forward Pass Lifecycle
1. **Encoder**: Combines token and positional embeddings [train_gpt2.c:35-58]().
2. **Transformer Blocks**: Iterates through $L$ layers, each containing:
   - **Self-Attention**: `layernorm` $\rightarrow$ `matmul` (QKV) $\rightarrow$ `attention` $\rightarrow$ `matmul` (proj) $\rightarrow$ `residual` [train_gpt2.c:831-851]().
   - **Feed-Forward (MLP)**: `layernorm` $\rightarrow$ `matmul` (fc) $\rightarrow$ `gelu` $\rightarrow$ `matmul` (proj) $\rightarrow$ `residual` [train_gpt2.c:853-874]().
3. **Classifier**: Final `layernorm` followed by a `matmul` to produce logits [train_gpt2.c:877-883]().

### Backward Pass Lifecycle
The backward pass traverses the layers in reverse order. It uses the cached activations to compute gradients for both weights and inputs [train_gpt2.c:898-1005]().

Sources: [train_gpt2.c:765-1005]()

---

## FP32 CUDA Variant (`train_gpt2_fp32.cu`)

The `train_gpt2_fp32.cu` file introduces CUDA kernel optimizations while maintaining full 32-bit precision. It serves as an intermediate step toward the production mixed-precision code.

### Key Optimizations
- **Float4 Vectorization**: Kernels like `encoder_forward_kernel3` use `float4` to trigger 128-bit load/store instructions (LDG/STG), maximizing memory bandwidth [train_gpt2_fp32.cu:76-90]().
- **Cooperative Groups**: `layernorm_forward_kernel3` uses `cooperative_groups` for efficient warp-level reductions [train_gpt2_fp32.cu:116-161]().
- **Online Softmax**: The `softmax_forward_kernel3` implements the online softmax algorithm to reduce memory passes and improve numerical stability [train_gpt2_fp32.cu:358-406]().
- **Streaming Hints**: Uses `.cs` (cache streaming) hints via `__ldcs` and `__stcs` to prevent "polluting" the L2 cache with data that won't be immediately reused [train_gpt2_fp32.cu:137-159]().

```mermaid
graph LR
    subgraph "FP32 CUDA Kernels"
        EF["encoder_forward_kernel3"]
        LF["layernorm_forward_kernel3"]
        SF["softmax_forward_kernel3"]
    end

    subgraph "Hardware Features"
        F4["float4 (128-bit Vector)"]
        CG["Cooperative Groups"]
        CS["Streaming Cache Hints"]
    end

    EF --> F4
    LF --> CG
    LF --> CS
    SF --> CG
```
Sources: [train_gpt2_fp32.cu:70-90](), [train_gpt2_fp32.cu:116-161](), [train_gpt2_fp32.cu:358-406]()

---

## Training Loop Lifecycle

The training loop in `train_gpt2.c` orchestrates data loading, the model pass, and the optimizer update.

| Step | Function / Entity | Description |
| :--- | :--- | :--- |
| **Data Loading** | `dataloader_next_batch` | Fetches next $B \times T$ tokens from the shard [train_gpt2.c:1208-1209](). |
| **Zero Grads** | `gpt2_zero_grad` | Clears `grads_memory` before the backward pass [train_gpt2.c:1212](). |
| **Forward** | `gpt2_forward` | Computes activations and loss [train_gpt2.c:1215](). |
| **Backward** | `gpt2_backward` | Computes gradients via chain rule [train_gpt2.c:1218](). |
| **Update** | `gpt2_update` | Applies AdamW optimization step [train_gpt2.c:1221](). |

### Verification
The `test_gpt2.c` file provides a verification harness. It compares the C implementation's logits, loss, and gradients against a pre-computed `gpt2_124M_debug_state.bin` generated from PyTorch [test_gpt2.c:52-165]().

Sources: [train_gpt2.c:1200-1230](), [test_gpt2.c:39-165]()

---

# Page: LLaMA 3.1 Implementation

# LLaMA 3.1 Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/data/data_common.py](dev/data/data_common.py)
- [dev/data/fineweb.py](dev/data/fineweb.py)
- [train_llama3.py](train_llama3.py)

</details>



This page documents the implementation details of the LLaMA 3.1 model in the `llm.c` repository. It focuses on the PyTorch reference implementation which serves as a blueprint for the C/CUDA version, as well as the data pipeline specific to LLaMA 3.1. For information about the GPT-2 implementation, see [CUDA GPT-2 Implementation]().

## Overview

The LLaMA 3.1 implementation in this repository provides a reference model for training and inference that differs from GPT-2 in several key architectural aspects. This implementation closely follows Meta's design with three major differences:

1.  **RoPE (Rotary Positional Encoding)**: Relative positional encoding scheme.
2.  **GQA (Grouped Query Attention)**: Reduced number of attention heads for keys and values to optimize memory.
3.  **SwiGLU**: Swish-Gated Linear Unit activation function in the MLP layer.

Sources: [train_llama3.py:1-17]()

## Architecture

The LLaMA 3.1 model architecture follows the standard transformer architecture with specific modifications to normalization, attention, and activations.

Title: LLaMA 3.1 Architecture and Data Flow
```mermaid
flowchart TB
    subgraph "Natural_Language_Space"
        input_text["Input Text String"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        tokenizer["Tokenizer.encode (tiktoken/HF)"]
        
        subgraph "LLaMA_Model_Class"
            direction TB
            wte["nn.Embedding (wte)"]
            blocks["ModuleList of Block (h)"]
            ln_f["RMSNorm (ln_f)"]
            lm_head["nn.Linear (lm_head)"]
            
            subgraph "Block_Entity"
                direction TB
                ln_1["RMSNorm (ln_1)"]
                attn["CausalSelfAttention (attn)"]
                ln_2["RMSNorm (ln_2)"]
                mlp["MLP (mlp)"]
                resid1["Residual Add"]
                resid2["Residual Add"]
            end
        end
    end

    input_text --> tokenizer
    tokenizer --> wte
    wte --> ln_1
    ln_1 --> attn
    attn --> resid1
    resid1 --> ln_2
    ln_2 --> mlp
    mlp --> resid2
    resid2 --> blocks
    blocks --> ln_f
    ln_f --> lm_head
```

Sources: [train_llama3.py:245-269](), [train_llama3.py:271-323](), [train_llama3.py:146-203](), [train_llama3.py:228-240]()

## Key Components

### 1. RMSNorm
Unlike LayerNorm used in GPT-2, LLaMA 3.1 uses Root Mean Square Layer Normalization (`RMSNorm`). It normalizes by dividing by the RMS of the inputs and applies learned weights, omitting the bias term and mean subtraction.

Sources: [train_llama3.py:133-145]()

### 2. Rotary Positional Encoding (RoPE)
RoPE encodes positional information by rotating the Query and Key representations in the complex plane. This implementation supports frequency scaling for extended context lengths.

Title: RoPE Computation Flow
```mermaid
flowchart LR
    subgraph "precompute_freqs_cis"
        theta["theta (500,000)"] --> freqs["Calculate Base Freqs"]
        freqs --> scaling{"use_scaled?"}
        scaling -->|"Yes"| apply_scaling["apply_scaling (Grid Search Factors)"]
        scaling -->|"No"| polar["torch.polar"]
        apply_scaling --> polar
    end
    
    subgraph "apply_rotary_emb"
        polar --> broadcast["reshape_for_broadcast"]
        xq["Query (xq)"] --> complex_q["view_as_complex"]
        xk["Key (xk)"] --> complex_k["view_as_complex"]
        complex_q --> multiply["Complex Multiply"]
        complex_k --> multiply
        broadcast --> multiply
        multiply --> real["view_as_real"]
    end
```

Sources: [train_llama3.py:71-125](), [train_llama3.py:174-174]()

### 3. Grouped Query Attention (GQA)
GQA reduces memory bandwidth during inference by sharing Key and Value heads across multiple Query heads.

*   `n_head`: Total Query heads (e.g., 32).
*   `n_kv_head`: Number of KV heads (e.g., 8).
*   `n_rep`: The ratio `n_head // n_kv_head` (e.g., 4).

The `repeat_kv` function broadcasts KV heads to match the Query head count during the attention computation.

Sources: [train_llama3.py:59-69](), [train_llama3.py:152-155](), [train_llama3.py:182-183]()

### 4. SwiGLU Activation
The MLP uses a gated linear unit with SiLU (Sigmoid Linear Unit) activation. It involves three linear projections: `c_fc` (gate), `c_fc2` (up), and `c_proj` (down).

```python
# MLP Forward in train_llama3.py
x1 = self.c_fc(x)          # Gate projection
x2 = self.c_fc2(x)         # Up projection
x = x1 * F.silu(x2)        # SwiGLU gating
x = self.c_proj(x)         # Down projection
```

Sources: [train_llama3.py:205-226]()

## Model Configuration and Weight Adaptation

LLaMA 3.1 parameters are managed via `LlamaConfig`. The implementation provides bridges to load weights from Meta or HuggingFace formats, mapping keys like `model.layers.N.attention.wq.weight` to the internal `h.N.attn.c_attn.weight` structure.

| Parameter | Description | LLaMA 3.1 8B Default |
|-----------|-------------|---------------|
| `vocab_size` | Size of vocabulary | 128256 |
| `n_layer` | Number of transformer layers | 32 |
| `n_head` | Number of attention heads | 32 |
| `n_kv_head` | Number of key/value heads | 8 |
| `rope_theta` | Base frequency for RoPE | 500000.0 |

Sources: [train_llama3.py:245-269](), [train_llama3.py:324-422]()

## Data Pipeline: FineWeb

The repository includes a dedicated pipeline for the FineWeb dataset, adapted for LLaMA 3.1's tokenization and binary format requirements.

Title: FineWeb Data Preparation Pipeline
```mermaid
flowchart LR
    hf_ds["HuggingFace Datasets"] --> load["load_dataset (FineWeb/Edu)"]
    load --> mp_pool["multiprocessing.Pool"]
    
    subgraph "tokenize_llama"
        mp_pool --> auto_tok["AutoTokenizer (Llama-3.1-8B)"]
        auto_tok --> encode["encode (uint32)"]
        encode --> eot["Prepend <|endoftext|>"]
    end
    
    eot --> shard_write["write_datafile (.bin)"]
    
    subgraph "Binary_Format"
        shard_write --> header["256 int32 Header"]
        header --> magic["Magic: 20240801"]
        header --> version["Version: 7"]
        header --> tokens["uint32 Token Stream"]
    end
```

Sources: [dev/data/fineweb.py:67-77](), [dev/data/data_common.py:26-37](), [dev/data/data_common.py:49-60]()

## Inference and Sampling

The implementation features a `generate` method supporting:
*   **KV-Caching**: Static allocation in `CausalSelfAttention` to store previous keys and values during autoregressive generation.
*   **Nucleus Sampling**: Top-p and temperature-based sampling implemented in `sample_top_p`.

Sources: [train_llama3.py:163-166](), [train_llama3.py:176-180](), [train_llama3.py:424-444](), [train_llama3.py:475-554]()

## Key Differences from GPT-2

| Feature | GPT-2 | LLaMA 3.1 |
|---------|-------|-----------|
| **Positional Encoding** | Absolute (Learned) | Rotary (RoPE) |
| **Attention** | Multi-head (MHA) | Grouped Query (GQA) |
| **Activation** | GELU | SwiGLU |
| **Normalization** | LayerNorm | RMSNorm |
| **Token DType** | `uint16` | `uint32` |
| **Header Magic** | `20240520` | `20240801` |

Sources: [train_llama3.py:5-8](), [dev/data/data_common.py:26-37]()

---

# Page: CUDA Kernel Library

# CUDA Kernel Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/cuda/Makefile](dev/cuda/Makefile)
- [dev/cuda/README.md](dev/cuda/README.md)
- [dev/cuda/benchmark_on_modal.py](dev/cuda/benchmark_on_modal.py)
- [dev/cuda/common.h](dev/cuda/common.h)
- [dev/cuda/global_norm.cu](dev/cuda/global_norm.cu)
- [dev/cuda/layernorm_backward.cu](dev/cuda/layernorm_backward.cu)
- [llmc/cuda_common.h](llmc/cuda_common.h)
- [llmc/cuda_utils.cuh](llmc/cuda_utils.cuh)

</details>



This page provides an overview of the CUDA Kernel Library in the `llm.c` codebase, which is responsible for the GPU acceleration that powers the efficient training of language models. This library includes highly optimized implementations of all the necessary neural network operations used in transformer architectures.

## Purpose and Design Philosophy

The CUDA Kernel Library provides the foundation for GPU-accelerated training in `llm.c` with these core design principles:

1.  **Performance-focused**: Each kernel is optimized for modern NVIDIA GPUs, often progressing from naive implementations to highly vectorized versions.
2.  **Educational Progression**: The `dev/cuda/` directory maintains a history of kernel optimizations (e.g., version 1 naive vs version 2 shared memory) to help developers understand the performance gains.
3.  **Precision Flexibility**: Native support for FP32, FP16, and BF16 (bfloat16) through the `floatX` abstraction.
4.  **Hardware Awareness**: Uses device properties (e.g., `cuda_num_SMs`, `cuda_threads_per_SM`) to calculate optimal grid sizes and fill the GPU efficiently.
5.  **128-bit Vectorization**: Extensive use of `Packed128` to force the compiler to use `LDG.128` and `STS.128` instructions for maximum bandwidth.

Sources: [dev/cuda/layernorm_backward.cu:7-12](), [dev/cuda/common.h:89-93](), [llmc/cuda_common.h:75-92]()

## Library Architecture

### Kernel Organization

The library is split between educational/development kernels and production-ready headers:

*   **Development Kernels (`dev/cuda/`)**: Standalone `.cu` files (e.g., `layernorm_forward.cu`, `matmul_forward.cu`) that include CPU references and multiple GPU kernel versions for benchmarking.
*   **Production Headers (`llmc/`)**: Optimized, reusable components like `llmc/cuda_common.h` and `llmc/cuda_utils.cuh` that are included in the main training orchestrator.

### Kernel Support Infrastructure

```mermaid
graph TD
    subgraph "Global Utilities [llmc/cuda_common.h]"
        Precision["PrecisionMode (FP32/FP16/BF16)"]
        ErrorCheck["cudaCheck / cublasCheck"]
        Nvtx["NvtxRange Profiling"]
    end
    
    subgraph "Device Utilities [llmc/cuda_utils.cuh]"
        Vector["Packed128 / load128 / store128"]
        Redux["warpReduceSum / blockReduce"]
        Cast["copy_and_cast_kernel"]
    end
    
    subgraph "Kernel Families"
        Attn["Attention Mechanisms (#4.1)"]
        LN["Layer Normalization (#4.2)"]
        MatMul["Matrix Multiplication (#4.3)"]
        Act["Activation Functions (#4.4)"]
    end

    Precision --> Vector
    Vector --> Attn
    Vector --> LN
    Redux --> LN
    Redux --> Act
    ErrorCheck --> MatMul
```

Sources: [llmc/cuda_common.h:75-79](), [llmc/cuda_utils.cuh:14-50](), [llmc/cuda_utils.cuh:146-184]()

## Core Components and Utilities

### Common Utilities (`common.h` / `cuda_common.h`)
These files provide the boilerplate for CUDA execution. Key features include:
*   **Warp/Block Reductions**: `warpReduceSum` uses `__shfl_xor_sync` for high-speed intra-warp communication, while `blockReduce` manages cross-warp synchronization via shared memory.
*   **Packed128**: A template struct `Packed128<ElementType>` aligned to 16 bytes. It forces 128-bit memory transactions, which is critical for saturating memory bandwidth in kernels like `layernorm` or `gelu`.
*   **Precision Abstraction**: `floatX` is used throughout the kernels to allow switching between `float`, `half`, and `__nv_bfloat16` without rewriting kernel logic.

### Global Norm and Reductions
For operations like gradient clipping, the library implements `global_norm.cu`. It demonstrates "grid-stride loops" where a fixed number of blocks (matching the GPU's SM count) iterate over the data to minimize tail effect and maximize occupancy.

```mermaid
flowchart TD
    subgraph "Reduction Hierarchy"
        T["Thread Accumulation"] --> W["Warp Reduce (__shfl_xor_sync)"]
        W --> B["Block Reduce (Shared Mem)"]
        B --> G["Global Atomic (atomicAdd)"]
    end
    
    subgraph "Code Entities"
        K1["norm_kernel1"] -- "Uses" --> CG["cooperative_groups"]
        K3["norm_kernel3"] -- "Uses" --> BR["blockReduce<warpReduceSum>"]
    end
```

Sources: [dev/cuda/common.h:16-54](), [llmc/cuda_utils.cuh:15-50](), [dev/cuda/global_norm.cu:94-106]()

## Kernel Families

The library is organized into specialized families, each covered in detail in their respective child pages:

*   **[Attention Mechanisms](#4.1)**: Covers `attention_forward.cu` and `attention_backward.cu`, including integration with cuDNN Flash Attention for production performance.
*   **[Layer Normalization](#4.2)**: Details the progression from naive `layernorm_forward` to optimized versions using shared memory and vectorized `f128` loads.
*   **[Matrix Multiplication](#4.3)**: Focuses on `matmul_forward` and `matmul_backward`, primarily leveraging `cuBLAS` and `cuBLASLt` for high-performance GEMM operations.
*   **[Activation Functions](#4.4)**: Includes element-wise operations like `gelu_forward`, `softmax_forward` (implementing the online softmax algorithm), and fused kernels like `fused_residual_forward`.

Sources: [dev/cuda/Makefile:33-73]()

## Benchmarking and Development

The library includes a `Makefile` in `dev/cuda/` to build individual kernel tests. These tests typically compare GPU results against a CPU reference (e.g., `layernorm_forward_cpu`) and report execution time in milliseconds.

For developers without local high-end GPUs, the `benchmark_on_modal.py` script allows running these kernels on cloud-based H100 or A100 instances using the Modal platform.

Sources: [dev/cuda/Makefile:1-33](), [dev/cuda/layernorm_backward.cu:27-67](), [dev/cuda/benchmark_on_modal.py:37-46]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/cuda/attention_backward.cu](dev/cuda/attention_backward.cu)
- [dev/cuda/attention_forward.cu](dev/cuda/attention_forward.cu)
- [dev/cuda/classifier_fused.cu](dev/cuda/classifier_fused.cu)
- [dev/cuda/nccl_all_reduce.cu](dev/cuda/nccl_all_reduce.cu)
- [dev/cuda/trimat_forward.cu](dev/cuda/trimat_forward.cu)
- [llmc/attention.cuh](llmc/attention.cuh)
- [llmc/cudnn_att.cpp](llmc/cudnn_att.cpp)
- [llmc/cudnn_att.h](llmc/cudnn_att.h)
- [llmc/encoder.cuh](llmc/encoder.cuh)
- [llmc/matmul.cuh](llmc/matmul.cuh)

</details>



This document provides a detailed explanation of the attention mechanisms implemented in `llm.c`, focusing on the CUDA kernels, optimizations, and architecture. Attention is a core component of transformer-based language models, enabling the model to focus on relevant parts of the input sequence when producing outputs.

## 1. Attention Overview

In transformer models, attention mechanisms compute weighted combinations of input elements. The `llm.c` repository implements causal self-attention with several optimizations for GPU acceleration, ranging from naive implementations to high-performance cuDNN integrations.

```mermaid
graph TD
    subgraph "Attention Mechanism"
        Input["Input Tensor (B,T,C)"] --> |"Linear projections"| QKV["Query, Key, Value (B,T,3C)"]
        QKV --> |"Reshape & transpose"| Reshaped["QKV matrices (B,NH,T,HS)"]
        Reshaped --> |"MatMul Q,K"| Scores["Attention Scores (B,NH,T,T)"]
        Scores --> |"Scale by 1/sqrt(HS)"| Scaled["Scaled Scores"]
        Scaled --> |"Apply causal mask"| Masked["Masked Scores"]
        Masked --> |"Softmax"| Weights["Attention Weights"]
        Weights --> |"MatMul with V"| Context["Context Vectors (B,NH,T,HS)"]
        Context --> |"Reshape & transpose"| Output["Output Tensor (B,T,C)"]
    end
```

Where:
- B: Batch size
- T: Sequence length
- C: Model dimension
- NH: Number of heads
- HS: Head size (C/NH)

Sources: [dev/cuda/attention_forward.cu:1-45](), [dev/cuda/attention_forward.cu:83-91]()

## 2. Mathematical Formulation

The attention mechanism in `llm.c` implements the following operations:

1. Project input to query, key, and value matrices.
2. Calculate attention scores as dot product of queries and keys: `Scores = Q · K^T`.
3. Scale the scores: `ScaledScores = Scores / sqrt(head_size)`.
4. Apply causal masking (for autoregressive models) by setting future positions to `-INFINITY`.
5. Apply softmax to get attention weights: `Weights = softmax(ScaledScores)`.
6. Calculate the output as weighted sum of values: `Output = Weights · V`.

```mermaid
graph TD
    subgraph "Self-Attention Mathematics"
        direction LR
        Q["Query (Q)"]
        K["Key (K)"]
        V["Value (V)"]
        QK["Q·K^T"]
        Scale["/ sqrt(d_k)"]
        Mask["Mask(upper triangular)"]
        SM["Softmax()"]
        Out["Output"]
        
        Q --> QK
        K --> QK
        QK --> Scale
        Scale --> Mask
        Mask --> SM
        SM --> Out
        V --> Out
    end
```

Sources: [dev/cuda/attention_forward.cu:83-155](), [dev/cuda/attention_backward.cu:48-121]()

## 3. Forward Pass Implementations

The codebase provides multiple implementations of the attention forward pass, each with different optimizations:

| Version | Description | Performance |
|---------|-------------|-------------|
| 1 | Naive port from CPU code, parallelizing over batch, time, heads | Baseline |
| 2 | Naive Flash attention implementation | ~3x slower than naive |
| 3 | cuBLAS for `QK^T` + custom softmax kernel | ~20x faster than v1 |
| 4 | Fused scale operation, autoregressive softmax, online softmax algorithm | Further optimized |
| 5 | FP16/BF16 version of kernel 4 | Memory efficient |
| 10 | cuDNN Flash Attention using FP16 or BF16 | Highest performance |

### Data Flow and Permutation
Standard attention kernels often require a "permute" step to transform the input from `(B, T, 3, NH, HS)` to separate `Q, K, V` tensors of shape `(B, NH, T, HS)`. This allows `cuBLAS` to perform strided batched GEMMs.

```mermaid
flowchart TD
    Input["Input tensor (B,T,3C)"] --> Permute["permute_kernel [llmc/attention.cuh:14-33]\nReshapes to (B,NH,T,HS)"]
    Permute --> MatMul1["cublasSgemmStridedBatched\nQ·K^T calculation"]
    MatMul1 --> Softmax["softmax_forward_kernel5 [llmc/attention.cuh:85-150]\nFuses scale + online softmax"]
    Softmax --> MatMul2["cublasSgemmStridedBatched\nWeights·V calculation"]
    MatMul2 --> Unpermute["unpermute_kernel [llmc/attention.cuh:54-69]\nReshapes to (B,T,C)"]
    Unpermute --> Output["Output tensor"]
```

Sources: [dev/cuda/attention_forward.cu:14-45](), [llmc/attention.cuh:14-69](), [llmc/attention.cuh:85-150]()

## 4. cuDNN Flash Attention Integration

The production implementation leverages the `cuDNN` frontend for Scaled Dot Product Attention (SDPA). This is implemented in `llmc/cudnn_att.cpp` and `llmc/cudnn_att.h`.

- **Forward**: `attention_forward_cudnn` builds a cuDNN graph that executes the entire attention block in a single fused operation, significantly reducing memory bandwidth pressure. It takes input in `(B, T, 3, NH, HS)` format and outputs `(B, T, NH, HS)`.
- **Backward**: `attention_backward_cudnn` handles the gradient computation, requiring the `stats` tensor generated during the forward pass for numerical stability in softmax backpropagation.
- **Graph Caching**: To avoid the high cost of cuDNN graph building, `llm.c` uses a `std::map` to cache graphs based on tensor dimensions `(B, NH, T, HS)`.

Sources: [llmc/cudnn_att.cpp:60-135](), [llmc/cudnn_att.cpp:137-210](), [llmc/cudnn_att.h:12-19]()

## 5. Key Optimization Techniques

### 5.1 Online Softmax and Fusion
The `softmax_forward_kernel5` uses the **Online Softmax** algorithm to compute the normalizer in a single pass over the row, avoiding the need to store the intermediate `QK^T` matrix in full. It also fuses the `1/sqrt(HS)` scaling directly into the exponentiation.

Sources: [llmc/attention.cuh:85-115](), [dev/cuda/classifier_fused.cu:108-142]()

### 5.2 Warp-Level Operations
The kernels use `cooperative_groups` and shuffle instructions for efficient parallel reductions within warps.
- `warpReduceMax`: Uses `__shfl_xor_sync` to find the maximum value across 32 threads.
- `warpReduceSum`: Computes the sum of values across a warp.

Sources: [dev/cuda/classifier_fused.cu:97-103](), [llmc/attention.cuh:138-142]()

### 5.3 Vectorized Memory Access
The implementation uses `Packed128` (or `float4`/`int4`) to load and store 128-bit chunks, maximizing DRAM throughput.

```cpp
// Example of 128-bit load from attention.cuh
x128 packed_out;
x128 wte128 = load128cs(wte_ix); // load128 with streaming cache hint
```

Sources: [llmc/encoder.cuh:37-39](), [llmc/attention.cuh:116-120]()

## 6. Backward Pass and Gradients

The backward pass computes gradients for `Q`, `K`, and `V`. In the manual implementation (non-cuDNN), this involves:
1. **Softmax Backward**: `softmax_autoregressive_backward_inplace_kernel` computes gradients through the softmax and scaling operations.
2. **Value Gradient**: `datt · V^T`.
3. **Query/Key Gradients**: `dPreAtt · K` and `dPreAtt^T · Q`.
4. **Permute Backward**: `permute_kernel_backward` reshuffles gradients back to the `(B, T, 3C)` input format.

Sources: [llmc/attention.cuh:35-52](), [llmc/attention.cuh:152-185](), [dev/cuda/attention_backward.cu:126-184]()

## 7. Multi-GPU Synchronization

In multi-GPU settings, the attention gradients (and all other layer gradients) must be synchronized. `llm.c` uses `ncclAllReduce` to aggregate gradients across all participating GPUs.

- **Initialization**: `multi_gpu_config_init` sets up the NCCL communicator.
- **Reduction**: Gradients are summed using `ncclSum` to ensure all GPUs have the same global gradient for the optimizer step.

Sources: [dev/cuda/nccl_all_reduce.cu:60-65](), [dev/cuda/nccl_all_reduce.cu:106-127](), [dev/cuda/nccl_all_reduce.cu:171-173]()

## 8. Summary of Utilities

| Utility | File | Purpose |
|---------|------|---------|
| `permute_kernel` | `llmc/attention.cuh` | Transforms QKV from interleaved to head-major format. |
| `unpermute_kernel` | `llmc/attention.cuh` | Transforms attention output back to sequence-major format. |
| `trimul_cpu` | `dev/cuda/trimat_forward.cu` | Reference CPU implementation for triangular matrix multiplication. |
| `prepare_softmax` | `dev/cuda/classifier_fused.cu` | Device function for online softmax normalizer calculation. |
| `attention_forward_cudnn` | `llmc/cudnn_att.cpp` | Entry point for high-performance fused attention. |

Sources: [llmc/attention.cuh:14-83](), [dev/cuda/trimat_forward.cu:66-105](), [dev/cuda/classifier_fused.cu:113-142](), [llmc/cudnn_att.cpp:12-15]()

---

# Page: Layer Normalization

# Layer Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/cuda/common.h](dev/cuda/common.h)
- [dev/cuda/fused_residual_forward.cu](dev/cuda/fused_residual_forward.cu)
- [dev/cuda/layernorm_backward.cu](dev/cuda/layernorm_backward.cu)
- [dev/cuda/layernorm_forward.cu](dev/cuda/layernorm_forward.cu)
- [doc/layernorm/layernorm.c](doc/layernorm/layernorm.c)
- [doc/layernorm/layernorm.md](doc/layernorm/layernorm.md)
- [doc/layernorm/layernorm.py](doc/layernorm/layernorm.py)
- [llmc/gelu.cuh](llmc/gelu.cuh)
- [llmc/layernorm.cuh](llmc/layernorm.cuh)

</details>



This document explains the Layer Normalization implementation in the `llm.c` codebase, focusing on both the mathematical principles and the CUDA kernel optimizations. Layer Normalization is a critical component in transformer architectures, stabilizing hidden state dynamics by normalizing activations across the feature dimension.

## 1. Overview of Layer Normalization

Layer Normalization normalizes the activations within each layer independently for each training example. Unlike Batch Normalization which normalizes across the batch dimension, Layer Normalization operates across the feature dimension, making it well-suited for sequence models like transformers where batch sizes may be small and sequence lengths variable.

### Mathematical Formulation

For an input tensor of shape `(B, T, C)` where:
- `B` is the batch size
- `T` is the sequence length 
- `C` is the hidden dimension (feature size)

Layer Normalization computes:

```
y = ((x - μ) / √(σ² + ε)) * γ + β
```

Where:
- `μ` (mean) is the average of the features.
- `σ²` (variance) is the average squared deviation from the mean.
- `ε` (epsilon) is a small constant (typically `1e-5f`) for numerical stability [dev/cuda/layernorm_forward.cu:38]().
- `γ` (weight) and `β` (bias) are learnable parameters of shape `(C)`.

Sources: [dev/cuda/layernorm_forward.cu:35-70](), [doc/layernorm/layernorm.md:63-67]()

## 2. Implementation in llm.c

The repository implements both forward and backward passes of Layer Normalization, with a progression from simple CPU references to highly optimized CUDA kernels.

### Forward Pass Implementation

The forward pass calculates the mean and variance for each "fiber" (the $C$ dimension) of the input tensor.

1. **Mean Calculation**: Sum elements along $C$ and divide by $C$ [dev/cuda/layernorm_forward.cu:42-48]().
2. **Variance Calculation**: Sum $(x - \mu)^2$ along $C$ and divide by $C$ [dev/cuda/layernorm_forward.cu:49-55]().
3. **Normalization**: Compute reciprocal standard deviation `rstd = 1.0f / sqrtf(v + eps)` [dev/cuda/layernorm_forward.cu:57]().
4. **Scale and Shift**: Multiply by `weight[i]` and add `bias[i]` [dev/cuda/layernorm_forward.cu:62]().
5. **Caching**: Store `mean` and `rstd` (reciprocal standard deviation) for the backward pass to avoid recomputation [dev/cuda/layernorm_forward.cu:66-67]().

Sources: [dev/cuda/layernorm_forward.cu:35-70](), [llmc/layernorm.cuh:20-65]()

### Backward Pass Overview

The backward pass computes gradients for the input (`dinp`), weights (`dweight`), and biases (`dbias`). Mathematically, the gradient for the input involves three terms derived from the chain rule applied to the normalization formula [doc/layernorm/layernorm.md:80]().

Sources: [dev/cuda/layernorm_backward.cu:69-110](), [doc/layernorm/layernorm.md:70-83]()

## 3. CUDA Kernel Evolution

The codebase provides multiple CUDA kernel implementations with progressive optimizations, documented in the `dev/cuda` directory.

### Forward Kernel Progression
- **Kernel 1**: Naive port parallelizing over $B \times T$, looping over $C$ [dev/cuda/layernorm_forward.cu:76-111]().
- **Kernel 2**: Parallelizes over $B, T, C$ using multiple kernels (mean, rstd, normalization) [dev/cuda/layernorm_forward.cu:113-179]().
- **Kernel 3**: Uses `cooperative_groups` and warp-level reductions (`cg::reduce`) to process one row per warp [dev/cuda/layernorm_forward.cu:181-224]().
- **Kernel 4**: Implements the online variance estimation formula: $var(x) = mean(x^2) - mean(x)^2$, allowing a single pass over the data [dev/cuda/layernorm_forward.cu:16-18]().
- **Kernel 6**: Production-grade kernel using `load128`/`store128` for vectorized access and shared memory for weights/biases [llmc/layernorm.cuh:67-140]().

### Backward Kernel Progression
- **Kernel 1**: Naive port using `atomicAdd` for weight and bias gradients [dev/cuda/layernorm_backward.cu:143-185]().
- **Kernel 2**: Uses shared memory for reductions within a block to minimize global memory atomics [dev/cuda/layernorm_backward.cu:188-267]().

Sources: [dev/cuda/layernorm_forward.cu:1-22](), [dev/cuda/layernorm_backward.cu:7-12](), [llmc/layernorm.cuh:1-140]()

## 4. Key Optimization Techniques

### Vectorized Memory Access
The code uses a custom `Packed128` data structure (aliased as `f128` for floats or `x128` for `floatX`) to force the compiler to use 128-bit instructions (`LDG.128` and `STS.128`). This is achieved via `alignas(16)` and `int4` reinterpretation.

```mermaid
graph TD
    subgraph "Vectorized Access Pattern"
        A["load128cs(inp + c)"] --> B["Packed128 Structure"]
        B --> C["Process 4x float or 8x BF16"]
        C --> D["store128cs(out + c)"]
    end
    
    subgraph "Instruction Space"
        E["LDG.128 (Streaming)"]
        F["STS.128 (Streaming)"]
    end
    
    A --- E
    D --- F
```
Sources: [dev/cuda/common.h:103-179](), [llmc/layernorm.cuh:97-103]()

### Shared Memory and Streaming Hints
- **Shared Memory**: In `layernorm_forward_kernel6`, weights and biases are loaded into `__shared__` memory once per block to reduce global memory pressure [llmc/layernorm.cuh:72-86]().
- **Streaming Hints**: The use of `__ldcs` (load cached streaming) and `__stcs` (store cached streaming) signals to the GPU that the activation data should not pollute the L1/L2 caches, as it is typically read once and then discarded [llmc/layernorm.cuh:59-64]().

### Atomic Reductions for BF16
Since standard `atomicAdd` is not available for `__nv_bfloat16` on all architectures, `llm.c` implements `atomicAddX`. This function uses a 32-bit `atomicAdd` on a `__nv_bfloat162` by masking the address and preparing a half-zeroed 32-bit word.

Sources: [dev/cuda/layernorm_backward.cu:115-126](), [llmc/cuda_utils.cuh:1-50]()

## 5. Fused Residual Connections

In the transformer architecture, LayerNorm often follows a residual addition ($x = x + shortcut$). To improve memory bandwidth, `llm.c` provides `fused_residual_forward_kernel5`.

```mermaid
graph LR
    subgraph "Standard Implementation"
        Add["Residual Add"] --> Mem1["Write to VRAM"]
        Mem1 --> LN["LayerNorm"]
    end

    subgraph "llm.c Fused Kernel"
        In1["Input 1"] & In2["Input 2"] --> Fused["Fused Kernel"]
        Fused --> OutRes["Residual Output"]
        Fused --> OutNorm["Normed Output"]
    end
```
This fusion saves one round-trip to global memory by performing the addition and normalization in a single kernel pass [llmc/layernorm.cuh:142-205]().

Sources: [llmc/layernorm.cuh:142-205](), [dev/cuda/fused_residual_forward.cu:116-157]()

## 6. Educational Tutorial: doc/layernorm

The repository includes a standalone tutorial in `doc/layernorm/` to bridge the gap between PyTorch and C/CUDA implementations.

| File | Purpose |
| :--- | :--- |
| `layernorm.py` | Reference implementation using PyTorch and manual math derivation [doc/layernorm/layernorm.py:5-32](). |
| `layernorm.c` | Pure C implementation matching the Python math [doc/layernorm/layernorm.c:9-87](). |
| `layernorm.md` | Detailed walkthrough of the LayerNorm gradient derivation [doc/layernorm/layernorm.md:1-83](). |

### Gradient Derivation
The tutorial emphasizes that while PyTorch Autograd is convenient, manual derivation allows for optimized C/CUDA code. The backward pass for input $x$ is simplified to:
`dx = rstd * (dnorm - mean(dnorm) - norm * mean(dnorm * norm))`
where `dnorm = dout * w` [doc/layernorm/layernorm.md:79-81]().

Sources: [doc/layernorm/layernorm.md:1-83](), [doc/layernorm/layernorm.py:1-71](), [doc/layernorm/layernorm.c:1-176]()

## 7. Implementation Mapping

```mermaid
classDiagram
    class LayerNormKernels {
        +layernorm_forward_kernel3()
        +layernorm_forward_kernel6()
        +fused_residual_forward_kernel5()
    }
    class CommonUtilities {
        +warpReduceSum()
        +blockReduce()
        +load128()
        +store128()
    }
    class CPULayerNorm {
        +layernorm_forward_cpu()
        +layernorm_backward_cpu()
    }

    LayerNormKernels ..> CommonUtilities : uses
    LayerNormKernels --|> CPULayerNorm : optimized version of
```

Sources: [llmc/layernorm.cuh:20-205](), [dev/cuda/common.h:16-179](), [dev/cuda/layernorm_forward.cu:35-70]()

---

# Page: Matrix Multiplication

# Matrix Multiplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/cuda/encoder_forward.cu](dev/cuda/encoder_forward.cu)
- [dev/cuda/gelu_backward.cu](dev/cuda/gelu_backward.cu)
- [dev/cuda/matmul_backward.cu](dev/cuda/matmul_backward.cu)
- [dev/cuda/matmul_backward_bias.cu](dev/cuda/matmul_backward_bias.cu)
- [dev/cuda/matmul_forward.cu](dev/cuda/matmul_forward.cu)
- [llmc/attention.cuh](llmc/attention.cuh)
- [llmc/cuda_common.h](llmc/cuda_common.h)
- [llmc/cuda_utils.cuh](llmc/cuda_utils.cuh)
- [llmc/encoder.cuh](llmc/encoder.cuh)
- [llmc/matmul.cuh](llmc/matmul.cuh)

</details>



This page explores the matrix multiplication kernels and bias gradient calculations within the `llm.c` repository. It covers the progression from naive implementations to high-performance production headers, including integration with NVIDIA libraries like cuBLAS and cuBLASLt.

## Overview of Matrix Operations

In the GPT-2 architecture, matrix multiplications (MatMul) are the primary computational bottleneck. They occur in the Linear layers of the Transformer block (Attention projections and MLP expansions). The codebase implements these in three phases:
1.  **Forward Pass**: $Y = XW^T + b$
2.  **Backward Pass (Data)**: $dX = dY \cdot W$
3.  **Backward Pass (Weights/Bias)**: $dW = dY^T \cdot X$ and $db = \sum dY$

```mermaid
graph TD
    subgraph "Forward Path"
        INP["Input (B, T, C)"] -- "matmul_forward" --> OUT["Output (B, T, OC)"]
        W["Weight (OC, C)"] -- "matmul_forward" --> OUT
        B["Bias (OC)"] -- "matmul_forward" --> OUT
    end

    subgraph "Backward Path"
        DOUT["dOutput (B, T, OC)"] -- "matmul_backward (Data)" --> DINP["dInput (B, T, C)"]
        DOUT -- "matmul_backward (Weights)" --> DW["dWeight (OC, C)"]
        DOUT -- "matmul_backward_bias" --> DB["dBias (OC)"]
    end

    style INP stroke-dasharray: 5 5
    style DINP stroke-dasharray: 5 5
```
Sources: [dev/cuda/matmul_forward.cu:29-50](), [dev/cuda/matmul_backward.cu:20-60]()

## Forward Pass Implementation

The forward pass is implemented across several tiers of optimization in `dev/cuda/matmul_forward.cu`.

### Naive and Handwritten Kernels
*   **Kernel 1**: A basic port where each thread calculates one output element by looping over the inner dimension `C`. [dev/cuda/matmul_forward.cu:56-73]()
*   **Kernel 4**: A semi-efficient handwritten kernel using `float4` vectorization and shared memory tiling (128x128 blocks) to reduce global memory pressure. [dev/cuda/matmul_forward.cu:97-167]()

### Library Integration (cuBLAS/cuBLASLt)
For production, `llm.c` relies on `cublasLtMatmul` to leverage Tensor Cores.
*   **cuBLASLt**: The `matmul_cublaslt` wrapper in `llmc/matmul.cuh` handles complex configurations including epilogue fusion (e.g., GELU activation fused into the MatMul). [llmc/matmul.cuh:109-224]()
*   **Bias Fusion**: While naive kernels add bias manually [dev/cuda/matmul_forward.cu:78-85](), `cuBLASLt` allows fusing the bias addition into the MatMul epilogue for better memory bandwidth utilization. [llmc/matmul.cuh:115-116]()

## Backward Pass and Bias Gradients

The backward pass is more complex as it requires calculating gradients for both weights and inputs.

### Data and Weight Gradients
In `matmul_backward1`, `cublasSgemm` is used to perform the two necessary matrix multiplications for $dX$ and $dW$. A key detail is setting `beta = 1.0f` to ensure gradients are accumulated (added) rather than overwritten, which is required for gradient accumulation across steps or branching paths. [dev/cuda/matmul_backward.cu:110-162]()

### Bias Gradient Kernels (`matmul_backward_bias`)
Calculating the bias gradient $db$ is a reduction of the output gradient $dY$ over the $B$ (batch) and $T$ (time) dimensions.

| Kernel | Strategy | Technical Detail |
| :--- | :--- | :--- |
| **Kernel 2** | Warp-level reduction | Uses `cooperative_groups` to partition a block into warps, each handling one output channel. [dev/cuda/matmul_backward_bias.cu:100-121]() |
| **Kernel 4** | Column-wise reduction | Employs blocks to reduce along 32 columns simultaneously to ensure coalesced memory access. [dev/cuda/matmul_backward_bias.cu:161-205]() |
| **Kernel 9** | Production Two-Phase | Splits the reduction into a local phase (writing to an auxiliary buffer) and a global reduction phase. [llmc/matmul.cuh:17-81]() |

```mermaid
graph LR
    subgraph "matmul_backward_bias_kernel9"
        D_OUT["dout (B, T, OC)"] --> REG_ACC["Register Accumulators"]
        REG_ACC --> WARP_SHFL["Warp Shuffle Reduce"]
        WARP_SHFL --> SMEM_RED["Shared Memory Block Reduce"]
        SMEM_RED --> AUX["Aux Buffer / Global dbias"]
    end
```
Sources: [llmc/matmul.cuh:17-81](), [dev/cuda/matmul_backward_bias.cu:100-205]()

## Encoder and Positional Embeddings

The "Encoder" in GPT-2 consists of the Token Embedding (`wte`) and Positional Embedding (`wpe`). These are technically lookups, but their backward pass involves specialized MatMul-like reductions.

### Forward Pass
The `encoder_forward` kernel combines `wte` and `wpe` by adding them element-wise for each token in the sequence. Optimization is achieved through `x128` (128-bit) vectorized loads. [llmc/encoder.cuh:19-44]()

### Backward Pass (WTE/WPE)
*   **WTE Backward**: Since multiple tokens in a batch might share the same ID, the gradient for `wte` must be accumulated. To remain deterministic without slow `atomicAdd`, `llm.c` uses a "bucket" strategy where inputs are pre-sorted by token ID on the CPU. [llmc/encoder.cuh:47-117]()
*   **WPE Backward**: Each position in the sequence has a unique embedding, so the reduction is simpler (summing gradients across the batch dimension $B$ for each position $T$). [llmc/encoder.cuh:119-152]()

```mermaid
graph TD
    subgraph "Encoder Space (llmc/encoder.cuh)"
        FWD["encoder_forward"] -- "Uses" --> LOAD128["load128cs"]
        BW_WTE["wte_backward_kernel"] -- "Uses" --> BUCKETS["bucket_info"]
        BW_WPE["wpe_backward_kernel"] -- "Reduces" --> B_DIM["Batch Dimension"]
    end

    subgraph "Data Entities"
        WTE["Weight Token Embedding"]
        WPE["Weight Position Embedding"]
        INP["Input Tokens (B, T)"]
    end

    FWD --> WTE
    FWD --> WPE
    FWD --> INP
    BW_WTE --> WTE
    BW_WPE --> WPE
```
Sources: [llmc/encoder.cuh:19-152](), [dev/cuda/encoder_forward.cu:49-116]()

## Core Utilities for Matrix Kernels

The efficiency of these kernels relies on common primitives defined in the library headers:
*   **Packed128 (`x128`)**: A struct that forces 128-bit loads (`LDG.128`) and stores, critical for saturating memory bandwidth in element-wise and reduction kernels. [llmc/cuda_utils.cuh:15-50]()
*   **blockReduce**: A template for performing reductions across a whole thread block using a combination of warp shuffles and shared memory. [llmc/cuda_utils.cuh:165-184]()
*   **Stochastic Rounding**: Used in embedding backward kernels to maintain precision when accumulating into BF16 weights. [llmc/encoder.cuh:114](), [llmc/encoder.cuh:149]()

Sources: [llmc/cuda_utils.cuh:1-184](), [llmc/cuda_common.h:75-92]()

---

# Page: Activation Functions

# Activation Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/cuda/adamw.cu](dev/cuda/adamw.cu)
- [dev/cuda/crossentropy_forward.cu](dev/cuda/crossentropy_forward.cu)
- [dev/cuda/crossentropy_softmax_backward.cu](dev/cuda/crossentropy_softmax_backward.cu)
- [dev/cuda/gelu_forward.cu](dev/cuda/gelu_forward.cu)
- [dev/cuda/residual_forward.cu](dev/cuda/residual_forward.cu)
- [dev/cuda/softmax_forward.cu](dev/cuda/softmax_forward.cu)
- [llmc/fused_classifier.cuh](llmc/fused_classifier.cuh)
- [llmc/global_norm.cuh](llmc/global_norm.cuh)

</details>



This page documents the activation functions, normalization, and classification layers implemented in the `llm.c` codebase. It covers GELU (Gaussian Error Linear Unit), Softmax, Residual connections, Cross-Entropy loss, and the high-performance Fused Classifier.

## Overview of Activation and Classification

Activation functions and loss computations are critical components of the Transformer architecture. In `llm.c`, these are implemented as highly optimized CUDA kernels that often use vectorization (128-bit loads/stores) and kernel fusion to minimize memory bandwidth bottlenecks.

```mermaid
graph TD
    subgraph "Forward Pass Data Flow"
        FFN_IN["FFN Input"] --> MATMUL1["Matmul 1"]
        MATMUL1 --> GELU["gelu_forward"]
        GELU --> MATMUL2["Matmul 2"]
        MATMUL2 --> RESID["fused_residual_forward"]
        RESID --> CLS["fused_classifier"]
    end

    subgraph "Fused Classifier Detail"
        CLS --> SOFT["prepare_softmax_blockwide"]
        SOFT --> LOSS["Cross Entropy Loss"]
        LOSS --> BWD["Backward (Logit Gradients)"]
    end
```
Sources: [llmc/fused_classifier.cuh:1-6](), [dev/cuda/gelu_forward.cu:1-17](), [dev/cuda/residual_forward.cu:1-11]()

## GELU Implementation

GELU is the primary non-linearity used in the GPT-2 Feed-Forward Network. It is implemented using a tanh approximation.

### GELU Formula
$GELU(x) = 0.5x(1 + \tanh(\sqrt{2/\pi}(x + 0.044715x^3)))$

### GPU Optimizations
The implementation in `dev/cuda/gelu_forward.cu` provides two versions:
1.  **`gelu_forward_kernel1`**: A naive element-wise port [dev/cuda/gelu_forward.cu:43-50]().
2.  **`gelu_forward_kernel2`**: A vectorized version using `x128` (Packed128). It loads 128-bit chunks (4 `float` or 8 `bfloat16` values) using `load128cs` (cache-streaming load) to maximize bandwidth [dev/cuda/gelu_forward.cu:53-67]().

Sources: [dev/cuda/gelu_forward.cu:29-37](), [dev/cuda/gelu_forward.cu:53-67]()

## Softmax and Online Softmax

Softmax is used in the attention mechanism to normalize scores. `llm.c` implements several versions, including the "Online Softmax" algorithm which improves numerical stability and reduces memory passes.

### Online Softmax Algorithm
Unlike the standard 3-pass softmax (max, sum, normalize), the online version computes the running max and sum in a single pass over the data.
*   **CPU Reference**: `softmax_forward_online_cpu` [dev/cuda/softmax_forward.cu:71-94]().
*   **GPU Kernels**: Versions 5, 6, and 8 in `softmax_forward.cu` implement this on hardware. Version 8 uses warp-level reductions (`warpReduceMax`, `warpReduceSum`) for high efficiency [dev/cuda/softmax_forward.cu:511-564]().

### Warp-Level Reductions
The kernels utilize `__shfl_down_sync` to perform reductions within a 32-thread warp without using shared memory [dev/cuda/softmax_forward.cu:176-181]().

Sources: [dev/cuda/softmax_forward.cu:71-94](), [dev/cuda/softmax_forward.cu:176-181](), [dev/cuda/softmax_forward.cu:511-564]()

## Residual Connections

Residual connections ($Output = Input_1 + Input_2$) are memory-bandwidth bound.
*   **`residual_forward_kernel2`**: Uses 128-bit vectorized loads (`load128cs`) and stores (`store128`) to saturate the GPU memory bus [dev/cuda/residual_forward.cu:40-52]().

Sources: [dev/cuda/residual_forward.cu:40-52]()

## Fused Classifier (Softmax + Cross-Entropy)

The Fused Classifier is a production-grade kernel used in `llmc/fused_classifier.cuh`. It combines the final Softmax, Cross-Entropy loss calculation, and the start of the backward pass into a single kernel to avoid materializing the massive $B \times T \times V$ logit matrix in global memory.

### Implementation Logic
1.  **`prepare_softmax_blockwide3`**: Computes softmax normalization constants (max and sum) for a row using block-wide reductions [llmc/fused_classifier.cuh:19-63]().
2.  **Loss Calculation**: Thread 0 of each block calculates the negative log-likelihood for the target token [llmc/fused_classifier.cuh:83-86]().
3.  **Gradient Update**: The kernel overwrites the input logits with their gradients ($p_i - \text{indicator}$) to save memory bandwidth during the backward pass [llmc/fused_classifier.cuh:102-117]().

```mermaid
flowchart TD
    subgraph "fused_classifier_kernel5"
        L_IN["Load Logits (x128)"] --> SOFT["prepare_softmax_blockwide3"]
        SOFT --> MAX_SUM["Block Max/Sum Reduction"]
        MAX_SUM --> LOSS["Compute Loss (Target Index)"]
        LOSS --> GRAD["Compute Gradients (prob - indicator)"]
        GRAD --> L_OUT["Store Gradients to Logit Memory"]
    end
```
Sources: [llmc/fused_classifier.cuh:19-63](), [llmc/fused_classifier.cuh:69-133]()

## Global Norm and Gradient Clipping

For training stability, `llm.c` implements a global norm kernel used in gradient clipping.

1.  **`global_norm_squared_kernel`**: Each block computes a partial sum of squares for a range of parameters [llmc/global_norm.cuh:27-36]().
2.  **`global_norm_aggregate_kernel`**: A second, small kernel launch that aggregates the partial sums from all blocks into a single final norm [llmc/global_norm.cuh:38-46]().

Sources: [llmc/global_norm.cuh:27-46](), [llmc/global_norm.cuh:69-89]()

## Optimizer: AdamW

The AdamW optimizer is implemented as a fused kernel to update parameters, moments, and apply weight decay in one pass.
*   **`adamw_kernel2`**: Uses `lerp` (linear interpolation) for faster moment updates and loads data into registers to minimize global memory access [dev/cuda/adamw.cu:82-98]().
*   **`lerp` utility**: Implements `fma` (fused multiply-add) for efficiency [dev/cuda/adamw.cu:61-63]().

Sources: [dev/cuda/adamw.cu:61-63](), [dev/cuda/adamw.cu:82-98]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/ci_tests.yml](.github/workflows/ci_tests.yml)
- [dev/data/README.md](dev/data/README.md)
- [dev/data/data_common.py](dev/data/data_common.py)
- [dev/data/fineweb.py](dev/data/fineweb.py)
- [dev/data/hellaswag.py](dev/data/hellaswag.py)
- [dev/data/mmlu.py](dev/data/mmlu.py)
- [dev/data/tinyshakespeare.py](dev/data/tinyshakespeare.py)
- [dev/data/tinystories.py](dev/data/tinystories.py)
- [dev/eval/README.md](dev/eval/README.md)
- [dev/eval/export_hf.py](dev/eval/export_hf.py)
- [dev/eval/run_eval.sh](dev/eval/run_eval.sh)
- [dev/eval/summarize_eval.py](dev/eval/summarize_eval.py)
- [dev/test/Makefile](dev/test/Makefile)
- [llmc/dataloader.h](llmc/dataloader.h)
- [llmc/rand.h](llmc/rand.h)
- [requirements.txt](requirements.txt)
- [train_llama3.py](train_llama3.py)

</details>



This page documents the data processing system in `llm.c`, explaining how data is tokenized, stored, and loaded for training large language models. We'll cover the data formats, processing utilities, dataset-specific scripts, and the `DataLoader` implementation that efficiently handles training and evaluation data.

## Overview

The data processing pipeline in `llm.c` consists of two main stages:

1.  **Preprocessing**: Raw text data is tokenized and stored in a binary format using Python scripts.
2.  **Data loading**: During training, data is loaded efficiently by C/CUDA code with support for batching, distributed training, and shuffling.

```mermaid
flowchart LR
    subgraph "Raw Data Sources"
        TS["TinyStories"]
        TS_sh["TinyShakespeare"]
        FW["FineWeb"]
        Eval["Evaluation Datasets"]
    end
    
    subgraph "Preprocessing Scripts"
        TS_py["tinystories.py"]
        TS_sh_py["tinyshakespeare.py"]
        FW_py["fineweb.py"]
        DC["data_common.py"]
    end
    
    subgraph "Tokenized Data"
        Bin["Binary (.bin) Files"]
    end
    
    subgraph "Training Infrastructure"
        DL["DataLoader"]
        EL["EvalLoader"]
        Train["Training Loop"]
    end
    
    TS --> TS_py
    TS_sh --> TS_sh_py
    FW --> FW_py
    
    TS_py --> Bin
    TS_sh_py --> Bin
    FW_py --> Bin
    
    DC --> TS_py
    DC --> TS_sh_py
    DC --> FW_py
    
    Eval --> DC
    
    Bin --> DL
    Bin --> EL
    
    DL --> Train
    EL --> Train
```

Sources: [llmc/dataloader.h:1-5]() , [dev/data/tinystories.py:1-26]() , [dev/data/tinyshakespeare.py:1-22]() , [dev/data/fineweb.py:1-21]() , [dev/data/data_common.py:1-3]()

## Binary Data Format

The `llm.c` codebase uses a custom binary format for storing tokenized data efficiently. This format allows for fast loading during training and avoids the overhead of parsing text.

### Training Data Format

Each binary file for training data follows this structure:

```mermaid
flowchart LR
    subgraph "Binary File Structure"
        H["Header (256 int32s)"]
        T["Tokens (uint16/uint32)"]
    end
    
    subgraph "Header Contents"
        Magic["Magic Number"]
        Version["Version"]
        NTokens["Number of Tokens"]
        Reserved["Reserved Fields"]
    end
    
    H --> Magic
    H --> Version
    H --> NTokens
    H --> Reserved
```

1.  **Header (1024 bytes)**:
    *   256 `int32` values (4 bytes each). [dev/data/data_common.py:49-49]()
    *   Magic number: `20240520` (GPT-2) or `20240801` (LLaMA-3). [dev/data/data_common.py:28-34]()
    *   Version: `1` (GPT-2) or `7` (LLaMA-3). [dev/data/data_common.py:29-35]()
    *   Number of tokens in the file (at index 2). [dev/data/data_common.py:52-52]()
    *   Remaining fields reserved for future use. [dev/data/data_common.py:49-49]()

2.  **Token data**:
    *   For GPT-2: Sequence of `uint16` values. [dev/data/data_common.py:30-30]()
    *   For LLaMA-3: Sequence of `uint32` values. [dev/data/data_common.py:35-35]()
    *   Special tokens (like `<|endoftext|>`) mark document boundaries. [dev/data/fineweb.py:72-72]()

Sources: [dev/data/data_common.py:26-61]() , [llmc/dataloader.h:27-27]()

### Evaluation Data Format

For multiple-choice evaluation datasets (like HellaSwag), a different format is used:

```mermaid
flowchart TD
    subgraph "Evaluation File Structure"
        H["Header (256 int32s)"]
        E1["Example 1"]
        E2["Example 2"]
        EN["..."]
    end
    
    subgraph "Example Structure"
        START["START_EXAMPLE (65535)"]
        BYTES["EXAMPLE_BYTES"]
        INDEX["EXAMPLE_INDEX"]
        LABEL["Correct Label (0-3)"]
        NUM_COMPL["Number of Completions (4)"]
        CTX["Context Tokens"]
        COMPL1["Completion 1 Tokens"]
        COMPL2["Completion 2 Tokens"]
        COMPL3["Completion 3 Tokens"]
        COMPL4["Completion 4 Tokens"]
    end
    
    H --> E1
    H --> E2
    H --> EN
    
    E1 --> START
    START --> BYTES
    BYTES --> INDEX
    INDEX --> LABEL
    LABEL --> NUM_COMPL
    NUM_COMPL --> CTX
    CTX --> COMPL1
    COMPL1 --> COMPL2
    COMPL2 --> COMPL3
    COMPL3 --> COMPL4
```

*   The header includes a magic number (`20240522`), version (`1`), and the number of examples. [dev/data/data_common.py:78-80]()
*   Each example contains:
    *   A delimiter (`65535`). [dev/data/data_common.py:89-89]()
    *   The example byte size (for efficient skipping). [dev/data/data_common.py:109-109]()
    *   Example index, correct label, and number of completions. [dev/data/data_common.py:91-95]()
    *   Context tokens followed by tokens for each possible completion. [dev/data/data_common.py:97-105]()

Sources: [dev/data/data_common.py:62-122]()

## Data Loaders

The `llmc/dataloader.h` file defines two primary data loading structures:

### DataLoader

The `DataLoader` struct is responsible for loading token sequences for training. It supports distributed training by calculating offsets based on `process_rank` and `num_processes`. [llmc/dataloader.h:29-59]()

```mermaid
classDiagram
    class DataLoader {
        +int process_rank
        +int num_processes
        +size_t B
        +size_t T
        +size_t num_tokens
        +glob_t glob_result
        +FILE* tokens_file
        +uint16_t* buffer
        +int* inputs
        +int* targets
        +mt19937_state shuffle_rng
        +int* shard_indices
        +int* intra_shard_indices
        +dataloader_init()
        +dataloader_next_batch()
        +dataloader_reset()
        +dataloader_free()
    }
```

Key elements:
*   **Sharding**: Uses `glob` to find all files matching a pattern. [llmc/dataloader.h:160-160]()
*   **Batch loading**: `dataloader_next_batch` reads `B * T` tokens and sets up `inputs` and `targets` (shifted by 1).
*   **Shuffling**: Supports both shard-level shuffling and intra-shard sample shuffling using `mt19937_state`. [llmc/dataloader.h:114-122]()

Sources: [llmc/dataloader.h:29-180]() , [llmc/rand.h:98-104]()

### EvalLoader

The `EvalLoader` class loads evaluation data from multiple-choice datasets:

```mermaid
classDiagram
    class EvalLoader {
        +int process_rank
        +int num_processes
        +size_t B
        +size_t T
        +FILE* eval_file
        +uint16_t* buffer
        +int num_examples
        +int* inputs
        +int* targets
        +char* mask
        +int* label
        +evalloader_init()
        +evalloader_next_batch()
        +evalloader_stat_losses()
        +evalloader_free()
    }
```

Key features:
*   Supports multiple-choice format with context and completions. [llmc/dataloader.h:251-255]()
*   Uses a `mask` to identify completion tokens for loss calculation.
*   Distributes examples across processes for parallel evaluation.

Sources: [llmc/dataloader.h:251-300]()

## Dataset Preprocessing

### TinyStories

Processes the TinyStories dataset of simple stories. [dev/data/tinystories.py:1-26]()

```python
# Key processing steps
def download():
    # Download from HuggingFace and extract tar.gz
    
def process_shard(shard_index, shard_filename, model_desc):
    # Tokenize stories with either GPT-2 or LLaMA-3 tokenizer
    # Adds EOT token to delimit documents
```

Sources: [dev/data/tinystories.py:43-96]()

### TinyShakespeare

Processes the TinyShakespeare dataset, a collection of Shakespeare's works. [dev/data/tinyshakespeare.py:1-22]()

```python
def tokenize(model_desc):
    # Split text into sections by "\n\n"
    # Tokenize and save first 32,768 tokens as val split
```

Sources: [dev/data/tinyshakespeare.py:47-77]()

### FineWeb

Processes the FineWeb dataset, a high-quality web corpus. [dev/data/fineweb.py:1-21]()

*   Supports `edu` (FineWeb-EDU) and `classic` types. [dev/data/fineweb.py:47-53]()
*   Uses `multiprocessing.Pool` for parallel tokenization. [dev/data/fineweb.py:97-98]()
*   Tokenizes with `tiktoken` (GPT-2) or `AutoTokenizer` (LLaMA-3). [dev/data/fineweb.py:67-89]()

Sources: [dev/data/fineweb.py:37-144]()

## Data Usage in Training

The data loaders feed data into the training loops:

```mermaid
sequenceDiagram
    participant TP as Training Process
    participant DL as DataLoader
    participant Model as Model

    TP->>DL: dataloader_init(pattern, B, T, rank, size, shuffle)
    TP->>DL: dataloader_next_batch()
    DL->>DL: fseek to local_batch_offset_bytes
    DL->>DL: fread tokens into buffer
    DL->>TP: Return inputs/targets pointers
    TP->>Model: Forward pass(inputs)
    TP->>Model: Loss(targets)
    TP->>DL: Request next batch
```

Key interactions:
1.  `dataloader_init` sets up file pointers and calculates shard counts. [llmc/dataloader.h:142-168]()
2.  `dataloader_next_batch` handles shard transitions via `dataloader_advance_`. [llmc/dataloader.h:125-140]()
3.  Each process reads its slice of the batch based on `local_batch_offset_bytes`. [llmc/dataloader.h:157-157]()

Sources: [llmc/dataloader.h:61-180]()

## Distributed Training Support

The data loaders support distributed training with multiple processes:

```mermaid
flowchart TD
    subgraph "Shard Distribution"
        S1["Shard 1"]
        S2["Shard 2"]
    end
    
    subgraph "Process 0"
        P0["DataLoader rank 0"]
        B0["Local Batch Offset: 0"]
    end
    
    subgraph "Process 1"
        P1["DataLoader rank 1"]
        B1["Local Batch Offset: B*T*2 bytes"]
    end
    
    S1 --> P0
    S1 --> P1
    P0 --> B0
    P1 --> B1
```

Each process calculates `total_batch_size_bytes` as `(num_processes * B * T) * sizeof(uint16_t)`. [llmc/dataloader.h:156-156]() This ensures that the global batch is distributed without overlap across all workers.

Sources: [llmc/dataloader.h:142-158]()

## File Format Tables

### Training Data File Headers

| Offset | Size | Description | GPT-2 Value | LLaMA-3 Value |
| :--- | :--- | :--- | :--- | :--- |
| 0 | 4 | Magic number | `20240520` | `20240801` |
| 4 | 4 | Version | `1` | `7` |
| 8 | 4 | Token count | (varies) | (varies) |
| 12 | 1012 | Reserved | 0 | 0 |

Sources: [dev/data/data_common.py:26-37]() , [dev/data/data_common.py:49-53]()

### Evaluation Data File Headers

| Offset | Size | Description | Value |
| :--- | :--- | :--- | :--- |
| 0 | 4 | Magic number | `20240522` |
| 4 | 4 | Version | `1` |
| 8 | 4 | Example count | (varies) |
| 12 | 4 | Max example bytes | (varies) |

Sources: [dev/data/data_common.py:77-81]()

## Tokenization Utilities

Both GPT-2 and LLaMA-3 tokenizers are supported via `data_common.py`:

*   **GPT-2**: Uses `tiktoken` with `uint16` tokens. [dev/data/data_common.py:30-30]()
*   **LLaMA-3**: Uses `transformers` with `uint32` tokens. [dev/data/data_common.py:35-35]()

Common utility `write_datafile` handles the header construction and binary writing. [dev/data/data_common.py:39-61]()

## Random Utilities

The `llmc/rand.h` file provides a Mersenne Twister implementation (`mt19937_state`) that is numerically identical to PyTorch. [llmc/rand.h:1-2]()

*   `manual_seed`: Initializes the MT state. [llmc/rand.h:106-116]()
*   `randint32`: Generates 32-bit random integers. [llmc/rand.h:134-146]()
*   `normal_`: Fills a buffer with Gaussian distributed numbers using the Box-Muller transform. [llmc/rand.h:167-195]()

Sources: [llmc/rand.h:1-240]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [llmc/mfu.h](llmc/mfu.h)
- [profile_gpt2.cu](profile_gpt2.cu)
- [profile_gpt2cu.py](profile_gpt2cu.py)

</details>



This page covers the performance optimization strategies and tools in the `llm.c` repository, focusing on how to maximize training efficiency and hardware utilization. For information about the core training pipeline architecture, see [Training Pipeline](#2.1).

## Profiling Framework

The repository includes specialized profiling tools for analyzing CUDA kernel performance during LLM training. These tools help identify bottlenecks and validate optimization efforts.

### Profile GPT-2 CUDA Tool

The `profile_gpt2.cu` file provides a dedicated profiling environment that exercises all important kernels while using a minimal model configuration (e.g., overriding `num_layers` to 1) to make profiling more manageable:

```mermaid
flowchart TD
    subgraph "ProfilingProcess[Profiling Process]"
        direction LR
        A["BuildProfiler[Build Profiler<br>make profile_gpt2cu]"] --> B["RunNCU[Run NVIDIA Nsight Compute<br>ncu]"]
        B --> C["GenRep[Generate profile.ncu-rep]"]
        C --> D["AnalyzeResults[Parse and analyze results<br>profile_gpt2cu.py]"]
    end
    
    subgraph "MetricsCollected[Metrics Collected]"
        direction TB
        M1["Time[Execution time ms]"] 
        M2["DRAM[DRAM bandwidth GB/s]"]
        M3["L2[L2 cache traffic]"]
        M4["TCU[Tensor core utilization %]"]
        M5["Inst[Instruction count]"]
    end
    
    D --> M1
    D --> M2
    D --> M3
    D --> M4
    D --> M5
```

The profiling workflow can be run with:

```bash
make profile_gpt2cu NO_MULTI_GPU=1
sudo ncu --set full --import-source yes -o profile -f ./profile_gpt2cu
python profile_gpt2cu.py  # For analysis
```

This identifies performance bottlenecks by:
- Breaking down kernel execution time.
- Monitoring memory bandwidth utilization via `dram__bytes_read.sum` and `dram__bytes_write.sum`.
- Calculating tensor core efficiency using `sm__pipe_tensor_op_hmma_cycles_active`.

Sources: [profile_gpt2.cu:1-25](), [profile_gpt2.cu:57-58](), [profile_gpt2cu.py:36-44]()

### Python Analyzer Tool

The `profile_gpt2cu.py` script automates the collection and interpretation of metrics. It classifies kernels into training phases (Forward, Backward, Optimizer) and calculates a "roofline" efficiency heuristic based on the maximum achieved DRAM bandwidth or Tensor Core utilization.

For details, see [Profiling and Benchmarking](#6.1).

Sources: [profile_gpt2cu.py:76-94](), [profile_gpt2cu.py:124-151]()

## Build System and Configuration

The `Makefile` in `llm.c` implements numerous optimizations that affect the performance of the compiled code, including hardware autodetection and precision toggles.

### Compiler Flags and Autodetection

The build system attempts to detect the local GPU's compute capability using `nvidia-smi` to generate optimized code for the specific architecture.

| Flag | Description | Impact |
|------|-------------|--------|
| `-Ofast` | Aggressive CFLAGS | Maximum CPU performance [Makefile:2]() |
| `--use_fast_math` | CUDA fast math | Faster but less precise math [Makefile:19]() |
| `GPU_COMPUTE_CAPABILITY` | Architecture detection | Targeted PTX/SASS generation [Makefile:54-62]() |
| `USE_CUDNN` | cuDNN Integration | Enables Flash Attention kernels [Makefile:113-127]() |

### Precision Modes

The codebase supports FP32, FP16, and BF16. The choice of precision impacts the `ncclDataType_t` used for multi-GPU synchronization and the Model Flops Utilization (MFU) calculations.

```mermaid
flowchart LR
    subgraph "PrecisionConfig[Precision Configuration]"
        direction TB
        
        PM["PrecisionFlag[PRECISION Mode]"] --> CHK["Validation[Valid precision check]"]
        CHK --> FP32["FP32[PRECISION=FP32]"]
        CHK --> FP16["FP16[PRECISION=FP16]"]
        CHK --> BF16["BF16[PRECISION=BF16]"]
        
        FP32 --> MFU["MFUCalc[llmc/mfu.h]"]
        FP16 --> MFU
        BF16 --> MFU
    end
```

For details, see [Build System and Configuration](#6.2).

Sources: [Makefile:19-26](), [llmc/mfu.h:15-17](), [llmc/mfu.h:131-136]()

## Runtime Optimizations

### ZeRO Optimizer

ZeRO (Zero Redundancy Optimizer) Stage 1 is implemented to shard optimizer states across GPUs, reducing the memory footprint per rank.

The implementation in `llmc/zero.cuh` handles:
- **Optimizer State Sharding**: Partitioning AdamW states.
- **Collective Communication**: Using `ncclReduceScatter` and `ncclAllGather` (or `ncclAllReduce` for Stage 0) to synchronize gradients.

Sources: [llmc/zero.cuh:59-65](), [llmc/zero.cuh:510-553]()

### Multi-GPU Scalability

Efficient scaling is achieved through `multi_gpu_config` which manages NCCL communicators and synchronization streams. It supports multiple initialization methods including MPI, TCP, and shared filesystem (FS).

Sources: [profile_gpt2.cu:31-37](), [llmc/zero.cuh:410-466]()

## Performance Monitoring

### Model Flops Utilization (MFU)

The `llmc/mfu.h` utility calculates MFU by comparing measured throughput against the theoretical peak of the hardware. It includes a `gpu_db` database of NVIDIA GPUs (Volta, Ampere, Hopper, Ada architectures) and their promised TFLOPS for various precisions.

```mermaid
flowchart TD
    subgraph "MFUMonitoring[MFU Monitoring System]"
        direction TB
        DB["gpu_db[GPU Hardware Database]"] --> FLOPS["get_flops_promised[Theoretical Peak]"]
        NVML["USE_NVML[NVML Telemetry]"] --> UTIL["GPUUtilization[Clock/Power/Temp]"]
        
        FLOPS --> CALC["MFU_Calculation[Efficiency Metric]"]
        UTIL --> CALC
    end
    
    subgraph "TelemetryMetrics[Telemetry Metrics]"
        M1["Clock[Clock Speed MHz]"]
        M2["Power[Power Draw W]"]
        M3["Throt[Throttle Reason]"]
    end
    
    UTIL --> M1
    UTIL --> M2
    UTIL --> M3
```

Key structures include:
- `PerfData`: Stores peak TFLOPS for different precisions (e.g., `TF_32`, `BF_16_32`).
- `GPUEntry`: Maps device names (e.g., "NVIDIA GeForce RTX 4090") to performance profiles.
- `GPUUtilInfo`: Captures real-time telemetry like `temp_slowdown` and `gpu_utilization` using NVML.

Sources: [llmc/mfu.h:30-46](), [llmc/mfu.h:56-95](), [llmc/mfu.h:154-166]()

### NVML Integration

If `nvml.h` is available, the system can lazily initialize a handle via `nvml_get_device()` to query hardware health and performance limiters during training runs.

Sources: [llmc/mfu.h:7-12](), [llmc/mfu.h:170-175]()

---

# Page: Profiling and Benchmarking

# Profiling and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/cuda/Makefile](dev/cuda/Makefile)
- [dev/cuda/README.md](dev/cuda/README.md)
- [dev/cuda/benchmark_on_modal.py](dev/cuda/benchmark_on_modal.py)
- [dev/cuda/global_norm.cu](dev/cuda/global_norm.cu)
- [dev/vislog.ipynb](dev/vislog.ipynb)
- [llmc/cublas_common.h](llmc/cublas_common.h)
- [llmc/logger.h](llmc/logger.h)
- [llmc/sampler.h](llmc/sampler.h)
- [llmc/tokenizer.h](llmc/tokenizer.h)
- [profile_gpt2.cu](profile_gpt2.cu)
- [profile_gpt2cu.py](profile_gpt2cu.py)

</details>



This page details the profiling tools and benchmarking methodology used in the `llm.c` repository. It covers the execution harnesses, automation scripts for NVIDIA Nsight Compute, and cloud-based benchmarking infrastructure.

## Overview

The `llm.c` repository provides a suite of tools to measure and optimize the performance of CUDA kernels and the full training pipeline. These tools are designed to provide high-fidelity telemetry on hardware utilization, including Tensor Core activity and DRAM bandwidth.

Sources: [profile_gpt2.cu:1-25](), [profile_gpt2cu.py:1-5](), [dev/cuda/README.md:1-7]()

## Profiling Tools

### profile_gpt2.cu Execution Harness
The `profile_gpt2.cu` file is a specialized version of the training loop designed for profiling. It includes `train_gpt2.cu` but overrides certain configurations to streamline analysis:
- **Layer Reduction**: It sets `model.config.num_layers = 1` because transformer layers repeat the same kernels; profiling one layer is sufficient to characterize the model [profile_gpt2.cu:57-58]().
- **State Allocation**: It initializes a GPT-2 model from a checkpoint (e.g., `gpt2_124M_bf16.bin`) and allocates state for a specific batch size `B` and sequence length `T` [profile_gpt2.cu:43-61]().
- **Single Step Execution**: It performs exactly one forward pass, one backward pass, and one update step to capture the full training lifecycle [profile_gpt2.cu:62-67]().
- **Synchronization**: It calls `cudaDeviceSynchronize()` before exiting to ensure all GPU work is completed and timings are accurate [profile_gpt2.cu:68]().

### profile_gpt2cu.py Automation
The `profile_gpt2cu.py` script automates the interaction with NVIDIA Nsight Compute (`ncu`). It handles the compilation, execution, and data extraction process.

1. **Compilation**: It triggers `make profile_gpt2cu NO_MULTI_GPU=1 USE_CUDNN=1` [profile_gpt2cu.py:18]().
2. **Profiling Execution**: It runs `ncu` with the `--set full` flag to collect a comprehensive set of metrics, including hardware performance counters [profile_gpt2cu.py:27]().
3. **Metric Collection**: It specifically targets metrics such as `gpu__time_duration.sum` (total time), `dram__bytes_read.sum` (DRAM traffic), and `sm__pipe_tensor_op_hmma_cycles_active.avg.pct_of_peak_sustained_active` (Tensor Core utilization) [profile_gpt2cu.py:36-44]().

Sources: [profile_gpt2.cu:40-74](), [profile_gpt2cu.py:11-46]()

## Profiling Workflow and Data Flow

The following diagram illustrates how the profiling tools bridge the source code to performance reports.

```mermaid
graph TD
    subgraph "Code Space"
        A["profile_gpt2.cu"] -- "includes" --> B["train_gpt2.cu"]
        C["profile_gpt2cu.py"] -- "calls" --> D["Makefile"]
    end

    subgraph "Execution Space"
        D -- "compiles" --> E["profile_gpt2cu binary"]
        C -- "executes" --> F["ncu (Nsight Compute)"]
        F -- "instruments" --> E
    end

    subgraph "Data Space"
        F -- "outputs" --> G["profile.ncu-rep"]
        C -- "parses" --> G
        C -- "calculates" --> H["Kernel Statistics Table"]
    end

    E -- "calls" --> K1["gpt2_forward"]
    E -- "calls" --> K2["gpt2_backward_and_reduce"]
    E -- "calls" --> K3["gpt2_update"]
```

Sources: [profile_gpt2.cu:27-28](), [profile_gpt2cu.py:18-32](), [profile_gpt2.cu:63-67]()

## Performance Metrics and Analysis

### Kernel Classification by Training Phase
The `profile_gpt2cu.py` script classifies kernels into phases to provide a structured breakdown of training time [profile_gpt2cu.py:125-151]():
- **enc**: Encoder kernels (e.g., `encoder_forward`).
- **fwd**: Forward pass kernels for the transformer blocks.
- **cls**: Classifier kernels (e.g., `fused_classifier`).
- **bwd**: Backward pass kernels.
- **opt**: Optimizer kernels (e.g., `adamw`, `global_norm`).

### Efficiency Heuristics
The script calculates an **Efficiency** metric for each kernel, defined as the maximum of its DRAM bandwidth utilization or its Tensor Core (HMMA) utilization [profile_gpt2cu.py:174](). This follows a "roofline" heuristic: a kernel is efficient if it is either saturating memory bandwidth or saturating compute throughput.

| Metric | Description | Code Symbol |
| :--- | :--- | :--- |
| **DRAM BW** | `(read + write) / time` | `dram_bw` [profile_gpt2cu.py:120]() |
| **Tensor Core %** | Peak HMMA cycle utilization | `tensor` [profile_gpt2cu.py:118]() |
| **L2 Traffic** | Sectors read/written * 32B | `l2_read`, `l2_write` [profile_gpt2cu.py:171-172]() |
| **Instruction Count** | Millions of instructions | `inst` [profile_gpt2cu.py:119]() |

Sources: [profile_gpt2cu.py:109-189]()

## Benchmarking Infrastructure

### Local Kernel Benchmarking
The `dev/cuda/` directory contains standalone benchmarking files for individual kernels (e.g., `layernorm_forward.cu`, `matmul_forward.cu`). These files follow a standard pattern:
1. Implement a CPU reference for correctness validation [dev/cuda/global_norm.cu:21-28]().
2. Implement multiple GPU kernel versions (from naive to optimized) [dev/cuda/global_norm.cu:31-136]().
3. Use a `main` function that accepts a kernel version ID as an argument, checks for correctness, and benchmarks execution time across different block sizes [dev/cuda/README.md:19-31]().

### Cloud Benchmarking with Modal
The `dev/cuda/benchmark_on_modal.py` script allows running these benchmarks on cloud GPUs (H100, A100, A10G) [dev/cuda/benchmark_on_modal.py:37-41]().

```mermaid
sequenceDiagram
    participant User
    participant Modal as Modal Platform
    participant Container as CUDA Container
    participant Vol as Modal Volume (cuda-env)

    User->>Modal: modal run benchmark_on_modal.py
    Modal->>Container: Launch with GPU_CONFIG (e.g. H100)
    Container->>Container: git clone & make
    Container->>Container: Run benchmark/nsys profile
    Container->>Vol: Save .nsys-rep reports
    Vol-->>User: Download via 'modal volume get'
```

Sources: [dev/cuda/benchmark_on_modal.py:45-79](), [dev/cuda/benchmark_on_modal.py:103-116]()

### Visualization
Training logs generated by the `Logger` [llmc/logger.h:14-17]() can be visualized using `dev/vislog.ipynb`. This notebook parses `main.log` to plot training/validation loss and HellaSwag accuracy against OpenAI GPT-2/3 baselines [dev/vislog.ipynb:26-53](), [dev/vislog.ipynb:105-142]().

Sources: [llmc/logger.h:19-56](), [dev/vislog.ipynb:67-84]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [dev/cuda/Makefile](dev/cuda/Makefile)
- [dev/cuda/README.md](dev/cuda/README.md)
- [dev/cuda/benchmark_on_modal.py](dev/cuda/benchmark_on_modal.py)
- [dev/cuda/global_norm.cu](dev/cuda/global_norm.cu)
- [llmc/mfu.h](llmc/mfu.h)
- [scripts/README.md](scripts/README.md)
- [scripts/pyrun_gpt2_124M.sh](scripts/pyrun_gpt2_124M.sh)
- [scripts/run_gpt2_124M.sh](scripts/run_gpt2_124M.sh)
- [scripts/run_gpt2_1558M.sh](scripts/run_gpt2_1558M.sh)
- [scripts/run_gpt2_350M.sh](scripts/run_gpt2_350M.sh)
- [scripts/run_gpt2_774M.sh](scripts/run_gpt2_774M.sh)
- [scripts/run_gpt3_125M.sh](scripts/run_gpt3_125M.sh)

</details>



This document describes the build system and configuration options in the `llm.c` repository. It covers the compilation process, available build targets, hardware-specific optimizations, and configuration options that affect training performance and capabilities.

## Build System Overview

The `llm.c` project uses a `Makefile`-based build system that supports building for CPU and GPU (CUDA) environments. The build system automatically detects hardware capabilities and available libraries to enable appropriate optimizations.

```mermaid
flowchart TD
    subgraph "Build System Components"
        makefile["Makefile"]
        compiler["Compiler Detection\n(CC/NVCC)"]
        flags["Build Flags\nGeneration"]
        targets["Build Targets"]
        detect["Hardware/Library\nDetection"]
    end

    subgraph "Hardware Detection"
        gpu_detect["GPU Compute Capability\n(nvidia-smi)"]
        openmp["OpenMP Detection"]
        mpi["MPI Detection"]
        cudnn["cuDNN Detection"]
        nccl["NCCL Detection"]
    end

    subgraph "Build Products"
        cpu_impl["CPU Implementation\n(train_gpt2, test_gpt2)"]
        cuda_impl["CUDA Implementation\n(train_gpt2cu, test_gpt2cu)"]
        fp32_cuda["FP32 CUDA Implementation\n(train_gpt2fp32cu)"]
        profile["Profiling Tools\n(profile_gpt2cu)"]
    end

    makefile --> compiler
    makefile --> detect
    compiler --> flags
    detect --> flags
    flags --> targets
    
    detect --> gpu_detect
    detect --> openmp
    detect --> mpi
    detect --> cudnn
    detect --> nccl
    
    targets --> cpu_impl
    targets --> cuda_impl
    targets --> fp32_cuda
    targets --> profile
```

Sources: [Makefile:1-291](), [dev/cuda/Makefile:1-94]()

## Build Targets

The build system provides several targets for different use cases. The primary production targets are located in the root `Makefile`, while educational kernels are managed in `dev/cuda/Makefile`.

### Top-Level Targets
| Target | Description | Source File |
|--------|-------------|-------------|
| `train_gpt2cu` | Main CUDA training entry point with mixed precision | `train_gpt2.cu` |
| `test_gpt2cu` | Correctness verification suite for CUDA kernels | `test_gpt2.cu` |
| `profile_gpt2cu` | Performance profiling harness | `profile_gpt2.cu` |
| `train_gpt2` | CPU-only C implementation | `train_gpt2.c` |

### Educational Kernel Targets (`dev/cuda/`)
The `dev/cuda/Makefile` allows building individual kernels for isolated testing and optimization [dev/cuda/Makefile:33-72](). Targets include:
*   `matmul_forward`, `matmul_backward` [dev/cuda/Makefile:51-62]()
*   `attention_forward`, `attention_backward` [dev/cuda/Makefile:40-55]()
*   `layernorm_forward`, `layernorm_backward` [dev/cuda/Makefile:45-59]()
*   `adamw`, `global_norm` [dev/cuda/Makefile:65-66]()

Sources: [Makefile:247-287](), [dev/cuda/Makefile:33-72]()

## Compilation Configuration

The build system automatically detects available features and configures the build accordingly. It can be overridden with command-line flags.

### Key Build Flags
*   `PRECISION`: Sets the floating-point mode (`FP32`, `FP16`, or `BF16`). Defaults to `BF16` on supported hardware [Makefile:15-17]().
*   `USE_CUDNN`: Enables cuDNN frontend integration for Flash Attention. Disabled by default (`0`) to keep compile times low [Makefile:25-26]().
*   `NO_MULTI_GPU`: Disables NCCL and MPI support for single-GPU environments [Makefile:197-230]().
*   `GPU_COMPUTE_CAPABILITY`: Manually sets the architecture version (e.g., `80` for A100). If not provided, it is autodetected via `nvidia-smi` [Makefile:49-56]().

### Hardware Autodetection
The `Makefile` uses a shell query to determine the lowest compute capability among available GPUs to ensure the binary is compatible with the entire local cluster [Makefile:54]().

```mermaid
flowchart LR
    A["nvidia-smi query"] --> B["sed 's/\.//g'"]
    B --> C["sort -n"]
    C --> D["head -n 1"]
    D --> E["GPU_COMPUTE_CAPABILITY"]
    E --> F["--generate-code arch=compute_XX"]
```

Sources: [Makefile:49-63](), [Makefile:109-151](), [Makefile:197-230]()

## Hardware-Specific Optimizations

### MFU Calculation and gpu_db
The system calculates Model Flops Utilization (MFU) by comparing measured performance against theoretical peaks stored in a hardware database [llmc/mfu.h:56-95]().
*   **`PerfData`**: Struct containing peak TFLOPS for different precisions (`TF_32`, `BF_16_32`, etc.) and hardware specs (`CLOCK`, `CORES`) [llmc/mfu.h:30-39]().
*   **`gpu_db`**: A static array of `GPUEntry` objects mapping device names (e.g., "NVIDIA GeForce RTX 4090") to their architecture family and specific core/clock counts [llmc/mfu.h:56-95]().
*   **`get_flops_promised`**: Function that performs a linear search in `gpu_db` and adjusts peak performance based on the specific SKU's clock speed [llmc/mfu.h:97-152]().

### NVML Telemetry
When `nvml.h` is available, the build enables `USE_NVML` [llmc/mfu.h:7-12](). This allows `llm.c` to report:
*   Real-time GPU and Memory utilization [llmc/mfu.h:163-164]().
*   Power consumption and thermal throttling status [llmc/mfu.h:157-165]().
*   Core and Memory clock frequencies [llmc/mfu.h:155-156]().

Sources: [llmc/mfu.h:7-166]()

## Educational Kernel Development

The `dev/cuda/` directory serves as a scratchpad for kernel development [dev/cuda/README.md:1-5](). 
1.  **Reference Comparison**: Kernels in this directory first execute a CPU reference implementation, then the CUDA version, and compare results for numerical correctness [dev/cuda/README.md:19-23]().
2.  **Profiling**: The `Makefile` includes targets for generating PTX and SASS assembly code via `cuobjdump` for deep performance analysis [dev/cuda/Makefile:74-80]().
3.  **Modal Integration**: A Python script `benchmark_on_modal.py` is provided to run these benchmarks on cloud GPUs (H100/A100) for users without local hardware [dev/cuda/benchmark_on_modal.py:37-45]().

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant MK as dev/cuda/Makefile
    participant K as Kernel (.cu)
    participant CD as cuobjdump
    Dev->>MK: make all_sass
    MK->>K: nvcc compile
    MK->>CD: dump-sass
    CD-->>Dev: kernel.sass (Assembly)
```

Sources: [dev/cuda/Makefile:74-80](), [dev/cuda/README.md:1-40](), [dev/cuda/benchmark_on_modal.py:1-29]()

## Multi-Node and Distributed Configuration

Training is typically orchestrated via `mpirun` [scripts/run_gpt2_124M.sh:23]().
*   **`mpirun -np 8`**: Launches 8 processes (one per GPU) [scripts/run_gpt2_1558M.sh:21]().
*   **Optimizer Sharding**: The `-z 1` flag enables ZeRO-1 optimizer state sharding to reduce memory footprint [scripts/run_gpt2_774M.sh:32]().
*   **Recomputation**: The `-r 1` flag enables activation recomputation (gradient checkpointing) for larger models or smaller VRAM [scripts/README.md:15-18]().

Sources: [scripts/run_gpt2_124M.sh:23-39](), [scripts/run_gpt2_1558M.sh:21-40](), [scripts/README.md:13-41]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [dev/cuda/common.h](dev/cuda/common.h)
- [dev/cuda/layernorm_backward.cu](dev/cuda/layernorm_backward.cu)
- [dev/data/data_common.py](dev/data/data_common.py)
- [dev/data/fineweb.py](dev/data/fineweb.py)
- [llmc/mfu.h](llmc/mfu.h)
- [llmc/utils.h](llmc/utils.h)
- [llmc/zero.cuh](llmc/zero.cuh)
- [test_gpt2_fp32.cu](test_gpt2_fp32.cu)
- [train_gpt2.c](train_gpt2.c)
- [train_gpt2.cu](train_gpt2.cu)
- [train_gpt2.py](train_gpt2.py)
- [train_gpt2_fp32.cu](train_gpt2_fp32.cu)
- [train_llama3.py](train_llama3.py)

</details>



This page provides a technical glossary of terms, abbreviations, and implementation-specific jargon used throughout the `llm.c` codebase. It serves as a bridge between high-level LLM concepts and their specific C/CUDA implementations.

## Tensor and Dimension Abbreviations

The codebase uses a consistent set of single-letter or short abbreviations for tensor dimensions and loops.

| Abbreviation | Definition | Description |
| :--- | :--- | :--- |
| **B** | Batch Size | Number of independent sequences processed in parallel. |
| **T** | Sequence Length | Number of tokens in a single sequence (also called `block_size` or `max_seq_len`). |
| **C** | Channels | The embedding dimensionality (e.g., 768 for GPT-2 small). |
| **V** | Vocab Size | Number of unique tokens in the tokenizer. |
| **Vp** | Padded Vocab Size | `V` rounded up to a multiple (e.g., 128) for kernel efficiency. |
| **L** | Layers | Number of transformer blocks in the model. |
| **NH** | Number of Heads | Number of attention heads. |
| **HS** | Head Size | Dimensionality of each head (`C / NH`). |
| **OC** | Output Channels | Used in matmuls to denote the output feature dimension. |

**Sources:** [train_gpt2.cu:87-94](), [train_gpt2.c:33-33]()

---

## Data Structures and Memory Layout

### ParameterTensors vs. ActivationTensors
The model state is split into two primary structs in the CUDA implementation to manage memory efficiently.

*   **`ParameterTensors`**: Holds the weights and biases of the model. These are typically persistent and updated by the optimizer. [train_gpt2.cu:98-115]()
*   **`ActivationTensors`**: Holds the intermediate values (hidden states) produced during the forward pass. These are required for the backward pass to calculate gradients. [train_gpt2.cu:170-193]()

### Flat Memory Layout
Unlike framework-based implementations that use complex objects, `llm.c` often allocates one large contiguous block of memory and points individual tensor pointers into it. This minimizes allocation overhead and simplifies serialization.

**Diagram: Memory Allocation to Code Entity Space**

```mermaid
graph TD
    subgraph "Allocation Logic"
        M1["cudaMalloc (Total Bytes)"] -- "Contiguous Block" --> M2["params_memory"]
    end

    subgraph "Code Entity Space (ParameterTensors)"
        M2 --> P1["wte: (V, C)"]
        M2 --> P2["wpe: (maxT, C)"]
        M2 --> P3["ln1w: (L, C)"]
        M2 --> P4["...others"]
    end

    subgraph "Functions"
        F1["malloc_and_point_parameters"] -- "initializes" --> P1
        F1 -- "initializes" --> P2
    end
```
**Sources:** [train_gpt2.cu:147-168](), [train_gpt2.cu:243-268]()

---

## Precision Modes and Types

The codebase supports multiple precision levels, toggled via `PRECISION` flags in the `Makefile`.

*   **`floatX`**: A type alias used throughout the kernels. It resolves to `float` (FP32), `__nv_bfloat16` (BF16), or `half` (FP16) depending on the build configuration. [dev/cuda/common.h:186-187]()
*   **`floatN`**: Typically used for "Native" precision, often matching `floatX` but sometimes used for master weights in mixed-precision training.
*   **Mixed Precision**: Training where activations and gradients are in 16-bit (BF16/FP16) while the optimizer states and master weights remain in 32-bit (FP32) for stability. [train_gpt2.cu:315-325]()

**Sources:** [dev/cuda/common.h:184-192](), [Makefile:109-127]()

---

## Distributed Training (ZeRO)

`llm.c` implements Zero Redundancy Optimizer (ZeRO) techniques to scale training across multiple GPUs using NCCL.

*   **`MultiGpuConfig`**: A struct containing the process rank, total processes, and NCCL communicators. [llmc/zero.cuh:61-79]()
*   **ZeRO-1 (OSS)**: Optimizer State Sharding. Each GPU only stores and updates a fraction (1/N) of the optimizer states (m, v) and master weights. [llmc/zero.cuh:68-68]()
*   **ReduceScatter / AllGather**: Collective operations used to synchronize gradients and weights across shards. [llmc/zero.cuh:70-70]()

**Sources:** [llmc/zero.cuh:61-83](), [train_gpt2.cu:65-71]()

---

## Kernel Optimization Techniques

### Packed128 / Vectorization
A technique to force the CUDA compiler to use 128-bit load/store instructions (`LDG.128`, `STS.128`).
*   **`Packed128<T>`**: A struct aligned to 16 bytes that wraps multiple elements of type `T`. [dev/cuda/common.h:108-150]()
*   **`load128` / `store128`**: Inline functions to perform vectorized memory access. [dev/cuda/common.h:156-174]()

### Warp and Block Reductions
Efficiently summing values across threads without global memory bottlenecks.
*   **`warpReduceSum`**: Uses `__shfl_xor_sync` to sum values within a 32-thread warp. [dev/cuda/common.h:16-21]()
*   **`blockReduce`**: A template function that combines warp-level shuffles with shared memory to reduce an entire thread block. [dev/cuda/common.h:29-54]()

### Streaming Hints
*   **`.cs` (Streaming Cache Hint)**: Used in `__ldcs` and `__stcs` to tell the GPU that data is accessed once and should not pollute the L1/L2 caches, preserving cache for frequently reused data like weights. [train_gpt2_fp32.cu:155-160]()

**Sources:** [dev/cuda/common.h:108-174](), [dev/cuda/common.h:16-54](), [train_gpt2_fp32.cu:155-160]()

---

## Model Architecture Components

### Positional Embeddings
*   **WTE (Weight Token Embedding)**: Map token IDs to vectors. [train_gpt2.c:40-40]()
*   **WPE (Weight Positional Embedding)**: Map token positions to vectors (used in GPT-2). [train_gpt2.c:41-41]()
*   **RoPE (Rotary Positional Embedding)**: A relative encoding scheme used in LLaMA-3.1 that rotates query/key vectors. [train_llama3.py:6-6](), [train_llama3.py:104-114]()

### Attention Variants
*   **Causal Self-Attention**: Standard attention with a triangular mask to prevent looking at future tokens. [train_gpt2.py:48-86]()
*   **GQA (Grouped Query Attention)**: Used in LLaMA-3.1 where multiple query heads share a single key/value head to reduce memory bandwidth. [train_llama3.py:7-7](), [train_llama3.py:59-68]()
*   **Flash Attention**: An IO-aware attention algorithm. `llm.c` integrates this via `cuDNN`. [train_gpt2.cu:52-54](), [README.md:120-121]()

**Sources:** [train_gpt2.c:35-58](), [train_llama3.py:104-114](), [train_llama3.py:159-180]()

---

## Data Pipeline Conventions

### Binary Shard Format
Data is stored in `.bin` files with a specific header:
1.  **Magic Number**: `0x4c4c4d43` (LLMC in ASCII).
2.  **Version**: Integer version of the format.
3.  **Header**: 1024 bytes containing metadata (token count, etc.).
4.  **Tokens**: Contiguous stream of `uint16_t` (GPT-2) or `uint32_t` (LLaMA) token IDs.

**Sources:** [dev/data/fineweb.py:91-94](), [README.md:94-94]()

**Diagram: Data Flow from Raw Text to Training Tokens**

```mermaid
graph LR
    subgraph "Preprocessing (Python)"
        T1["Raw Text (FineWeb)"] -- "tiktoken / AutoTokenizer" --> T2["Token IDs"]
        T2 -- "write_datafile" --> T3["Shard .bin Files"]
    end

    subgraph "Loading (C/CUDA)"
        T3 -- "fopenCheck / freadCheck" --> L1["DataLoader"]
        L1 -- "dataloader_next_batch" --> L2["GPU Input Buffer (inp)"]
    end

    subgraph "Training Loop"
        L2 --> K1["encoder_forward"]
        K1 --> K2["Transformer Blocks"]
    end
```
**Sources:** [dev/data/fineweb.py:79-90](), [llmc/dataloader.h:28-29](), [train_gpt2.cu:17-20]()