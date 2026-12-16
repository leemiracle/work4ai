# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



OmniServe is a unified and efficient inference engine designed for large-scale Large Language Model (LLM) serving. It integrates advancements in both low-bit quantization and long-context processing to deliver a comprehensive solution that addresses the dual challenges of computational complexity and memory overhead in LLM deployment.

This page provides a high-level overview of the OmniServe system, its key components, and core features. For detailed architecture information, refer to the [Architecture](#2) page. For implementation details and usage instructions, see the [Implementation](#3) and [Usage Guide](#4) pages respectively.

Sources: [README.md:1-5]()

## Core Components

OmniServe unifies two complementary optimization systems into a single framework:

1. **QServe**: A quantization system that implements W4A8KV4 quantization (4-bit weights, 8-bit activations, 4-bit KV cache) to reduce computational and memory requirements.

2. **LServe**: A unified sparse attention system that accelerates long-context processing through efficient attention mechanisms and hierarchical KV cache management.

```mermaid
flowchart TD
    subgraph "OmniServe System"
        direction LR
        QServe["QServe\nW4A8KV4 Quantization System"]
        LServe["LServe\nUnified Sparse Attention System"]
        InferenceEngine["Inference Engine Core"]
        
        QServe --- InferenceEngine
        LServe --- InferenceEngine
    end
    
    ModelZoo["OmniServe Model Zoo\n- Llama3\n- Llama2\n- Vicuna\n- Mistral\n- Yi\n- Qwen"]
    
    ModelZoo --> OmniServe
    
    OmniServe --> BatchInference["Offline Batch Inference"]
    OmniServe --> OnlineGeneration["Online Batched Generation"]
    OmniServe --> LongContextProcessing["Long-Context Processing"]
```

Sources: [README.md:5-16]()

## System Features

OmniServe combines the strengths of QServe and LServe to provide:

1. **Efficient Quantization**:
   - W4A8KV4 quantization (4-bit weights, 8-bit activations, 4-bit KV cache)
   - Progressive quantization to minimize dequantization overhead
   - SmoothAttention for accurate KV cache quantization
   - Compute-aware weight reordering

2. **Long-Context Processing**:
   - Unified sparse attention framework
   - Streaming attention heads (50% of heads)
   - Hierarchical KV cache management
   - Dynamic KV page pruning

3. **System Optimizations**:
   - In-flight batching for dynamic request handling
   - Paged attention for efficient memory management
   - CUDA-optimized kernels for quantized operations
   - Register-level parallelism

```mermaid
flowchart LR
    subgraph "QServe Core Features"
        direction TB
        QoQ["QoQ Algorithm\nW4A8KV4 Quantization"]
        SmoothAttn["SmoothAttention\nAccurate KV Cache Quantization"]
        WeightReorder["Compute-aware Weight Reordering"]
        RegParallel["Register-level Parallelism"]
    end
    
    subgraph "LServe Core Features"
        direction TB
        UnifiedSparse["Unified Sparse Attention"]
        StreamHeads["Streaming Attention Heads\n(50% of heads)"]
        HierKV["Hierarchical KV Cache"]
        DynamicPrune["Dynamic KV Page Pruning"]
    end
    
    subgraph "Inference Optimizations"
        direction TB
        IFB["In-Flight Batching"]
        PagedAttn["Paged Attention"]
        CUDAKernels["Optimized CUDA Kernels"]
        FusedOps["Fused Operations"]
    end
    
    QServe --- QoQ
    QServe --- SmoothAttn
    QServe --- WeightReorder
    QServe --- RegParallel
    
    LServe --- UnifiedSparse
    LServe --- StreamHeads
    LServe --- HierKV
    LServe --- DynamicPrune
    
    QServe --- Inference Optimizations
    LServe --- Inference Optimizations
```

Sources: [README.md:14-16](), [README.md:147-170](), [README.md:304-314]()

## Performance Benefits

OmniServe delivers significant performance improvements for LLM inference:

1. **Throughput Enhancement**:
   - 1.2x-1.4x higher throughput when serving Llama-3-8B compared to TensorRT-LLM
   - 2.4x-3.5x higher throughput when serving Qwen1.5-72B
   - Long-context speedups of up to 2.9x in prefill stage and 1.3-2.1x in decode stage

2. **Cost Efficiency**:
   - Enables L40S GPUs (3x cheaper) to match or exceed A100 GPU performance
   - Reduces infrastructure costs by up to 3x

3. **Accuracy Preservation**:
   - Maintains high accuracy despite aggressive quantization
   - Preserves long-context comprehension capabilities

| Model Family | QServe Throughput Increase | LServe Prefill Speedup | LServe Decode Speedup |
|--------------|----------------------------|------------------------|------------------------|
| Llama-3-8B   | 1.2x-1.4x                 | Up to 2.9x             | 1.3x-2.1x              |
| Llama-2-7B   | 1.13x-1.25x               | Up to 2.9x             | 1.3x-2.1x              |
| Mistral-7B   | 1.22x-1.47x               | Up to 2.9x             | 1.3x-2.1x              |
| Llama-2-13B  | 1.36x-3.02x               | Up to 2.9x             | 1.3x-2.1x              |
| Qwen1.5-72B  | 2.38x-3.47x               | Up to 2.9x             | 1.3x-2.1x              |

Sources: [README.md:150-154](), [README.md:314-316](), [README.md:245-281](), [README.md:389-405]()

## Technical Implementation

OmniServe is implemented as a PyTorch-based inference framework with optimized CUDA kernels for critical operations.

```mermaid
flowchart TD
    subgraph "OmniServe Technical Components"
        direction LR
        PyTorch["PyTorch Framework"]
        CUDAKernels["CUDA Kernels Module"]
        TokenizationDecoding["Tokenization & Decoding"]
        MemoryManager["Memory Management"]
    end
    
    subgraph "CUDA Kernels"
        W4A8GEMM["W4A8 GEMM Operations"]
        W8A8GEMM["W8A8 GEMM Operations"]
        KV4Attention["KV4 Attention"]
        FusedQuantOps["Fused Quantization Ops"]
        FlashAttn["Flash Attention-2"]
        BlockSparse["Block-Sparse-Attention"]
    end
    
    subgraph "Memory Management"
        PagedAttention["Paged Attention"]
        KVCacheManager["KV Cache Manager"]
        DynamicPruning["Dynamic KV Page Pruning"]
    end
    
    PyTorch --> CUDAKernels
    CUDAKernels --> W4A8GEMM
    CUDAKernels --> W8A8GEMM
    CUDAKernels --> KV4Attention
    CUDAKernels --> FusedQuantOps
    CUDAKernels --> FlashAttn
    CUDAKernels --> BlockSparse
    
    PyTorch --> MemoryManager
    MemoryManager --> PagedAttention
    MemoryManager --> KVCacheManager
    MemoryManager --> DynamicPruning
    
    PyTorch --> TokenizationDecoding
    TokenizationDecoding --> ModelZoo["Model Zoo Integration"]
```

Sources: [README.md:100-109](), [README.md:165-169]()

## Supported Models and Use Cases

OmniServe supports a wide range of models through its Model Zoo:

| Model Family | Supported Variants                                              |
|--------------|----------------------------------------------------------------|
| Llama3       | 8B, 70B (including Instruct variants)                          |
| Llama2       | 7B, 13B, 70B                                                   |
| Vicuna       | 7B, 13B, 30B                                                   |
| Mistral      | 7B                                                             |
| Yi           | 34B                                                            |
| Qwen         | 72B                                                            |

OmniServe is designed for:

1. **Offline Batch Inference**: Processing large batches of queries efficiently
2. **Online Batched Generation**: Handling dynamic user requests with in-flight batching
3. **Long-Context Processing**: Efficiently processing inputs with thousands of tokens

Sources: [README.md:113-135](), [README.md:172-214]()

## Installation and Setup

The OmniServe system requires:

1. Python environment setup with PyTorch
2. FlashAttention-2 and Block-Sparse-Attention installation
3. Compilation of CUDA kernels
4. Downloading pre-quantized models or quantizing custom models

For detailed installation instructions, see the [Installation](#4.1) page.

Sources: [README.md:43-112]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the high-level architecture of OmniServe, a unified LLM inference engine that integrates optimization techniques for both regular and long-context inference. It explains how the two main components—QServe (quantization system) and LServe (sparse attention system)—are integrated to form a comprehensive solution for efficient LLM serving. For a general introduction to OmniServe, see [Overview](#1). For detailed implementation specifics, see [Implementation](#3).

## System Overview

OmniServe is designed as a unified inference engine that addresses two major challenges in LLM serving:

1. **Computational efficiency**: Achieved through quantization techniques (QServe)
2. **Long-context processing**: Optimized through unified sparse attention (LServe)

The system provides a comprehensive solution that maximizes GPU throughput while minimizing infrastructure costs, achieving significant speedups in both prefill and decoding stages.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "OmniServe Inference Engine"
        direction LR
        CoreEngine["Inference Engine Core"]
        QServe["QServe: W4A8KV4 
                Quantization System"]
        LServe["LServe: Unified 
                Sparse Attention System"]
        
        QServe --> CoreEngine
        LServe --> CoreEngine
    end
    
    ModelLoader["Model Zoo Loader"] --> OmniServe
    
    subgraph "External Dependencies"
        direction LR
        FlashAttn["FlashAttention-2"]
        BlockSparse["Block-Sparse-Attention"]
        CUDAKernels["Custom CUDA Kernels"]
    end
    
    FlashAttn --> LServe
    BlockSparse --> LServe
    CUDAKernels --> QServe
    
    OmniServe --> BatchInference["Offline Batch Inference"]
    OmniServe --> OnlineGeneration["Online Batched Generation (IFB)"]
    OmniServe --> LongContextProcessing["Long-Context Processing"]
```

Sources: [README.md:1-41]()

## QServe System Architecture

QServe is the quantization component of OmniServe, designed to improve computational efficiency through W4A8KV4 quantization (4-bit weights, 8-bit activations, and 4-bit KV cache).

### QServe Components

```mermaid
flowchart TD
    subgraph "QServe System"
        direction TB
        
        subgraph "QoQ Algorithm"
            QuantAlgo["QoQ: W4A8KV4 Quantization"]
            ProgQuant["Progressive Quantization"]
            SmoothAttn["SmoothAttention"]
            
            QuantAlgo --> ProgQuant
            QuantAlgo --> SmoothAttn
        end
        
        subgraph "System Optimizations"
            WeightReorder["Compute-aware 
                          Weight Reordering"]
            RegParallel["Register-level 
                        Parallelism"]
            FusedAttn["Memory-bound 
                      Fused Attention"]
            
            WeightReorder --> QGEMM["Quantized GEMM Operations"]
            RegParallel --> QGEMM
            SmoothAttn --> FusedAttn
        end
        
        subgraph "CUDA Kernels"
            QGEMM
            FusedOps["Fused Quantization Operations"]
            KV4Attn["KV4 Attention Implementation"]
            
            QGEMM --> FusedOps
            FusedAttn --> KV4Attn
        end
    end
    
    DeepCompressor["DeepCompressor
                   (Fake-Quantization)"] --> QuantAlgo
    QuantizedModel["Quantized Model
                    Checkpoint"] --> QServe
```

Sources: [README.md:139-145](), [README.md:160-163]()

QServe's architecture specifically addresses the overhead of dequantization operations on GPU by:

1. Using progressive quantization to reduce dequantization overhead in W4A8 GEMM
2. Implementing SmoothAttention to mitigate accuracy degradation from 4-bit KV quantization
3. Applying compute-aware weight reordering to leverage register-level parallelism
4. Making fused attention memory-bound to harness performance gains from KV4 quantization

## LServe System Architecture

LServe is the long-context optimization component of OmniServe, designed to accelerate processing of long sequences through unified sparse attention.

### LServe Components

```mermaid
flowchart TD
    subgraph "LServe System"
        direction TB
        
        subgraph "Unified Sparse Attention"
            UnifiedSparse["Unified Sparse Attention Framework"]
            StaticSparse["Static Sparsity (Prefill)"]
            DynamicSparse["Dynamic Sparsity (Decoding)"]
            
            UnifiedSparse --> StaticSparse
            UnifiedSparse --> DynamicSparse
        end
        
        subgraph "Attention Optimization"
            StreamHeads["Streaming Attention Heads (50%)"]
            BlockSparseAttn["Block-Sparse Attention"]
            
            StaticSparse --> BlockSparseAttn
            UnifiedSparse --> StreamHeads
        end
        
        subgraph "Memory Management"
            HierKV["Hierarchical KV Cache Management"]
            DynamicPrune["Dynamic KV Page Pruning"]
            QueryCentric["Query-Centric Similarity Selection"]
            
            HierKV --> DynamicPrune
            DynamicPrune --> QueryCentric
            DynamicSparse --> HierKV
        end
    end
    
    FlashAttn2["FlashAttention-2"] --> UnifiedSparse
    BlockSparseLib["Block-Sparse-Attention Library"] --> BlockSparseAttn
    AttentionPatterns["Attention Patterns Analysis"] --> StreamHeads
```

Sources: [README.md:304-314](), [README.md:382-388]()

LServe accelerates long-context processing by:

1. Converting 50% of attention heads to streaming heads in both prefill and decoding stages
2. Implementing a hierarchical KV page selection policy for dynamic pruning
3. Using block-sparse attention patterns for efficient prefilling
4. Employing query-centric similarity for KV page selection

## Integration Architecture

The following diagram shows how QServe and LServe are integrated within the OmniServe framework to provide a unified inference solution:

```mermaid
flowchart TD
    subgraph "OmniServe Framework"
        direction TB
        
        subgraph "Model Loading" 
            LoadModel["Model Loader"]
            CheckpointConverter["Checkpoint Converter"]
            ModelZoo["OmniServe Model Zoo"]
            
            ModelZoo --> LoadModel
            CheckpointConverter --> LoadModel
        end
        
        subgraph "Inference Pipeline"
            Tokenizer["Tokenizer"]
            
            subgraph "QServe Pipeline"
                W4GEMM["W4A8 GEMM Operations"]
                KV4Cache["KV4 Cache Operations"]
            end
            
            subgraph "LServe Pipeline"
                SparseAttention["Sparse Attention"]
                StreamingHeads["Streaming Head Processing"]
                KVPruning["KV Page Pruning"]
            end
            
            Scheduler["Sequence Manager & Scheduler"]
            
            Tokenizer --> Scheduler
            Scheduler --> W4GEMM
            W4GEMM --> SparseAttention
            SparseAttention --> StreamingHeads
            KV4Cache --> KVPruning
        end
        
        subgraph "Output Generation"
            TokenGeneration["Token Generation"]
            IFB["In-Flight Batching"]
            
            TokenGeneration --> IFB
        end
        
        LoadModel --> Tokenizer
        Inference Pipeline --> TokenGeneration
    end
    
    Input["User Inputs"] --> Tokenizer
    IFB --> Output["Generated Responses"]
```

Sources: [README.md:14-15](), [README.md:135-137]()

## Inference Processing Modes

OmniServe supports multiple inference processing modes to handle different use cases:

| Mode | Description | Key Components |
|------|-------------|----------------|
| Offline Batch Inference | Processing batched inputs with fixed context and generation lengths | QServe W4A8KV4, Paged Attention |
| Online Batched Generation | Real-time generation with efficient batching of incoming requests | In-Flight Batching (IFB), Paged Attention |
| Long-Context Processing | Efficient processing of very long sequences | LServe Unified Sparse Attention, Hierarchical KV Management |

Sources: [README.md:174-202](), [README.md:320-347]()

## Technical Components Integration

The following diagram illustrates how the various technical components are integrated in OmniServe:

```mermaid
flowchart LR
    subgraph "OmniServe System"
        direction TB
        
        subgraph "CUDA Optimization Layer"
            CUDAKernels["Custom CUDA Kernels"]
            QGEMM["Quantized GEMM Operations"]
            FusedOperations["Fused Quantization Operations"]
            SparseKernels["Sparse Attention Kernels"]
            
            CUDAKernels --> QGEMM
            CUDAKernels --> FusedOperations
            CUDAKernels --> SparseKernels
        end
        
        subgraph "Memory Management Layer"
            PagedAttention["Paged Attention"]
            KVCache["KV Cache Management"]
            HierKVSelection["Hierarchical KV Selection"]
            
            PagedAttention --> KVCache
            KVCache --> HierKVSelection
        end
        
        subgraph "Execution Layer"
            Scheduler["Scheduler"]
            BatchProcessor["Batch Processor"]
            IFB["In-Flight Batching"]
            
            Scheduler --> BatchProcessor
            Scheduler --> IFB
        end
        
        CUDA Optimization Layer --> Memory Management Layer
        Memory Management Layer --> Execution Layer
    end
    
    PyTorch["PyTorch Framework"] --> OmniServe
    FlashAttn["FlashAttention-2"] --> OmniServe
    BlockSparseAttn["Block-Sparse-Attention"] --> OmniServe
```

Sources: [README.md:98-109](), [README.md:165-169]()

## Deployment Architecture

OmniServe can be deployed in various configurations depending on the intended use case:

```mermaid
flowchart TD
    subgraph "OmniServe Deployment"
        direction TB
        
        subgraph "Hardware Layer"
            GPU["NVIDIA GPUs (A100/L40S)"]
            Memory["GPU Memory"]
            
            GPU --> Memory
        end
        
        subgraph "OmniServe Stack"
            CoreSystem["OmniServe Core"]
            QServeModule["QServe Module"]
            LServeModule["LServe Module"]
            
            QServeModule --> CoreSystem
            LServeModule --> CoreSystem
        end
        
        subgraph "Application Layer"
            Benchmark["Benchmarking Application"]
            E2EGeneration["End-to-End Generation"]
            AccuracyEval["Accuracy Evaluation"]
            
            CoreSystem --> Benchmark
            CoreSystem --> E2EGeneration
            CoreSystem --> AccuracyEval
        end
        
        Hardware Layer --> OmniServe Stack
    end
    
    Users["End Users/Applications"] --> Application Layer
```

Sources: [README.md:43-111]()

## Model Zoo Integration

OmniServe maintains a model zoo with pre-quantized checkpoints for multiple model families. The architecture supports seamless integration with these models:

| Model Family | Supported Quantization | Recommended Hardware |
|--------------|------------------------|---------------------|
| Llama3 | W4A8-per-channel, W4A8-g128 | A100 (per-channel), L40S (per-group) |
| Llama2 | W4A8-per-channel, W4A8-g128 | A100 (per-channel), L40S (per-group) |
| Vicuna | W4A8-per-channel, W4A8-g128 | A100 (per-channel), L40S (per-group) |
| Mistral | W4A8-per-channel, W4A8-g128 | A100 (per-channel), L40S (per-group) |
| Yi | W4A8-per-channel, W4A8-g128 | A100 (per-channel), L40S (per-group) |
| Qwen | W4A8-per-channel, W4A8-g128 | A100 (per-channel), L40S (per-group) |

Sources: [README.md:113-137]()

## Summary

OmniServe's architecture provides a unified and flexible framework for efficient LLM serving by integrating:

1. **QServe**: Optimizing computational efficiency with W4A8KV4 quantization
2. **LServe**: Accelerating long-context processing through unified sparse attention

The architecture enables significant improvements in inference throughput while maintaining high response quality, allowing users to achieve performance on cheaper hardware (L40S) comparable to more expensive options (A100), reducing infrastructure costs by up to 3x.

---

# Page: QServe System

# QServe System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes QServe, OmniServe's W4A8KV4 quantization module for efficient LLM serving. QServe enables high-throughput, cost-effective LLM deployment through optimized 4-bit weight, 8-bit activation, and 4-bit KV cache quantization. For information about OmniServe's long-context processing capabilities, see [LServe System](#2.2).

## Introduction

QServe is a key component of OmniServe that addresses computational efficiency challenges in LLM serving through innovative quantization techniques. QServe implements the QoQ (quattuor-octo-quattuor) algorithm, a W4A8KV4 quantization approach that significantly reduces memory footprint and computational requirements while maintaining high accuracy. Unlike existing INT4 quantization methods that suffer from significant runtime overhead when dequantizing weights or partial sums on GPUs, QServe features specialized optimizations to minimize these overheads and achieve measurable speedups.

In production scenarios, QServe enables users to achieve A100-level throughput on 3x cheaper L40S GPUs, making large-scale LLM deployment more cost-effective.

Sources: [README.md:146-160]()

## QServe Architecture

QServe consists of several integrated components designed to optimize both the quantization algorithm and its execution on GPU hardware.

```mermaid
flowchart TD
    subgraph "QServe System"
        direction TB
        QoQ["QoQ Algorithm \n(W4A8KV4 Quantization)"]
        SmoothAttn["SmoothAttention"]
        WeightReorder["Compute-aware \nWeight Reordering"]
        RegParallel["Register-level \nParallelism"]
        FusedAttn["Memory-bound \nFused Attention"]
        
        QoQ --> SmoothAttn
        QoQ ---> WeightReorder
        QoQ ---> RegParallel
        SmoothAttn --> FusedAttn
    end
    
    ModelLoad["Model Loading"] --> QServe
    QServe --> Inference["Inference Execution"]
    
    subgraph "Execution Modes"
        BatchInf["Offline Batch Inference"]
        OnlineGen["Online Generation \n(In-flight Batching)"]
    end
    
    Inference --> Execution Modes
```

**QServe System Architecture Diagram**

Sources: [README.md:159-160](), [README.md:164-169]()

### Core Components

1. **QoQ Algorithm**: The foundational W4A8KV4 quantization algorithm that enables 4-bit weight, 8-bit activation, and 4-bit KV cache quantization.

2. **SmoothAttention**: A technique specifically designed to mitigate accuracy degradation caused by 4-bit KV quantization.

3. **Compute-aware Weight Reordering**: Optimizes weights to reduce dequantization latency.

4. **Register-level Parallelism**: Leverages GPU architecture for efficient dequantization operations.

5. **Memory-bound Fused Attention**: Harnesses the performance gain provided by KV4 quantization.

Sources: [README.md:159-160]()

## Technical Workflow

QServe's workflow integrates model preparation, quantization, and optimized inference execution.

```mermaid
flowchart LR
    subgraph "Model Preparation"
        OrigModel["Original HF Model"]
        DeepComp["DeepCompressor\n(Fake Quantization)"]
        CkptConv["Checkpoint Converter"]
        QServeCkpt["QServe Quantized\nCheckpoint"]
        
        OrigModel --> DeepComp
        DeepComp --> CkptConv
        CkptConv --> QServeCkpt
    end
    
    subgraph "QServe Runtime"
        ModelLoader["Model Loader"]
        W4A8GEMM["W4A8 GEMM Operations"]
        KV4Attn["KV4 Attention"]
        PagedAttn["Paged Attention"]
        IFB["In-Flight Batching"]
        
        ModelLoader --> W4A8GEMM
        ModelLoader --> KV4Attn
        KV4Attn --> PagedAttn
        PagedAttn --> IFB
    end
    
    QServeCkpt --> ModelLoader
    
    QServe Runtime --> OutputResults["Generation Results"]
```

**QServe Technical Workflow Diagram**

Sources: [README.md:136-144](), [README.md:172-202]()

### Quantization Process

The quantization workflow involves:

1. **Fake Quantization** using the DeepCompressor Library to analyze and prepare the model for quantization.

2. **Checkpoint Conversion** to transform the fake-quantized model into the real-quantized QServe format:
   ```bash
   python checkpoint_converter.py --model-path <hf-model-path> --quant-path <fake-quant-model-path> --group-size -1 --device cpu
   ```

3. **Loading and Execution** of the quantized model using QServe's optimized runtime for inference.

Sources: [README.md:136-144]()

## Technical Details

### QoQ Quantization Algorithm

QoQ (quattuor-octo-quattuor) is QServe's W4A8KV4 quantization algorithm that addresses both memory and computational efficiency:

- **W4**: 4-bit weight quantization reduces model size by 4x compared to FP16
- **A8**: 8-bit activation quantization maintains high accuracy while improving compute efficiency
- **KV4**: 4-bit KV cache quantization significantly reduces memory footprint during generation

The algorithm features progressive quantization strategies that allow for low dequantization overhead in W4A8 GEMM operations.

Sources: [README.md:159-160](), [README.md:146-160]()

### GPU Optimizations

QServe implements several GPU-specific optimizations:

1. **Compute-aware Weight Reordering**: Reorganizes weights to maximize computational efficiency on GPU architecture.

2. **Register-level Parallelism**: Takes advantage of GPU register architecture to process multiple operations in parallel, reducing dequantization latency.

3. **Memory-bound Fused Attention**: Optimizes attention operations to be memory-bound, leveraging the performance benefits of KV4 quantization.

4. **Optimized CUDA Kernels**: Implements efficient fused CUDA kernels for W4A8/W8A8 GEMM and KV4/KV8 attention operations.

Sources: [README.md:159-160](), [README.md:168]()

## Quantization Options

QServe supports various quantization precision configurations for different deployment scenarios:

| Precision | Description | Best For |
|-----------|-------------|----------|
| w4a8kv4 | 4-bit weights, 8-bit activations, 4-bit KV cache | Optimal performance, default setting |
| w4a8kv8 | 4-bit weights, 8-bit activations, 8-bit KV cache | When higher KV cache precision is needed |
| w8a8kv4 | 8-bit weights, 8-bit activations, 4-bit KV cache | When higher weight precision is needed |
| w8a8kv8 | 8-bit weights, 8-bit activations, 8-bit KV cache | Highest accuracy, lower efficiency |

QServe also supports two grouping strategies:
- **Per-channel quantization** (`--group-size -1`): Recommended for high-end datacenter GPUs like A100
- **Per-group quantization** (`--group-size 128`): Recommended for inference datacenter GPUs like L40S

Sources: [README.md:221-222](), [README.md:125-135]()

## Usage Examples

### Offline Speed Benchmarking

For benchmarking QServe with fixed context length (1024) and generation length (512):

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-QServe

GLOBAL_BATCH_SIZE=128 \
python qserve_benchmark.py \
  --model $MODEL_PATH \
  --benchmarking \
  --precision w4a8kv4 \
  --group-size -1
```

For larger batch sizes, you may need to adjust the `NUM_GPU_PAGE_BLOCKS` parameter:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-QServe

GLOBAL_BATCH_SIZE=256 \
NUM_GPU_PAGE_BLOCKS=6400 \
python qserve_benchmark.py \
  --model $MODEL_PATH \
  --benchmarking \
  --precision w4a8kv4 \
  --group-size -1
```

Sources: [README.md:176-200]()

### Online Generation with In-flight Batching

For real-time generation with in-flight batching and paged attention:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-Instruct-QServe

python qserve_e2e_generation.py \
  --model $MODEL_PATH \
  --ifb-mode \
  --precision w4a8kv4 \
  --quant-path $MODEL_PATH \
  --group-size -1
```

Sources: [README.md:202-213]()

### Key Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--model` | Path to HF model configs | - |
| `--quant-path` | Path to quantized checkpoints | - |
| `--precision` | Precision for GEMM operations | w4a8kv4 |
| `--group-size` | Group size for weight quantization (-1=per-channel, 128=per-group) | -1 |
| `--max-num-batched-tokens` | Maximum batched tokens per iteration | 262144 |
| `--max-num-seqs` | Maximum sequences per iteration | 256 |
| `--ifb-mode` | Enable in-flight batching | False |
| `--benchmarking` | Enable speed profiling | False |

Environment variables:
- `GLOBAL_BATCH_SIZE`: Batch size for offline benchmarking
- `NUM_GPU_PAGE_BLOCKS`: Number of GPU pages to allocate (auto-determined if not specified)

Sources: [README.md:215-231]()

## Performance Results

### Efficiency Benefits

QServe achieves significant throughput improvements compared to leading industry solutions:

- **1.2x-1.4x higher throughput** for Llama-3-8B on L40S and A100 GPUs
- **2.4x-3.5x higher throughput** for Qwen1.5-72B on L40S and A100 GPUs
- Enables L40S GPUs to match or exceed A100 performance at **3x lower cost**

#### Throughput Comparison (tokens/second)

| L40S (48G) | Llama-3-8B | Llama-2-7B | Mistral-7B | Llama-2-13B | Llama-30B | Yi-34B | Llama-2-70B | Qwen-1.5-72B |
|------------|------------|------------|------------|-------------|-----------|--------|-------------|--------------|
| TRT-LLM-FP16 | 1326 | 444 | 1566 | 92 | OOM | OOM | OOM | OOM |
| TRT-LLM-W4A16 | 1431 | 681 | 1457 | 368 | 148 | 313 | 119 | 17 |
| TRT-LLM-W8A8 | 2634 | 1271 | 2569 | 440 | 123 | 364 | OOM | OOM |
| QServe-W4A8KV4 | **3656** | **2394** | **3774** | **1327** | **504** | **869** | **286** | **59** |
| Throughput Increase | **1.39x** | **1.13x** | **1.47x** | **3.02x** | **3.41x** | **2.39x** | **2.40x** | **3.47x** |

Sources: [README.md:246-270]()

### Accuracy Preservation

QServe maintains high accuracy while delivering performance benefits. WikiText2 perplexity results (lower is better):

| Models | Precision | Llama-3 8B | Llama-2 7B | Llama-2 13B | Llama-2 70B |
|--------|-----------|------------|------------|-------------|-------------|
| FP16 | - | 6.14 | 5.47 | 4.88 | 3.32 |
| SmoothQuant | W8A8 | 6.28 | 5.54 | 4.95 | 3.36 |
| GPTQ-R | W4A16 g128 | 6.56 | 5.63 | 4.99 | 3.43 |
| AWQ | W4A16 g128 | 6.54 | 5.60 | 4.97 | 3.41 |
| QoQ | W4A8KV4 | 6.89 | 5.75 | 5.12 | 3.52 |
| QoQ | W4A8KV4 g128 | 6.76 | 5.70 | 5.08 | 3.47 |

Sources: [README.md:284-299]()

## Supported Models

QServe provides pre-quantized checkpoints for multiple model families with different quantization schemes:

| Models | W4A8-per-channel | W4A8-g128 |
|--------|------------------|-----------|
| Llama3 | ✅ 8B/70B | ✅ 8B/70B |
| Llama3-Instruct | ✅ 8B/70B | ✅ 8B/70B |
| Llama2 | ✅ 7B/13B/70B | ✅ 7B/13B/70B |
| Vicuna | ✅ 7B/13B/30B | ✅ 7B/13B/30B |
| Mistral | ✅ 7B | ✅ 7B |
| Yi | ✅ 34B | ✅ 34B |
| Qwen | ✅ 72B | ✅ 72B |

Sources: [README.md:125-135]()

## Conclusion

QServe represents a significant advancement in efficient LLM serving through its innovative W4A8KV4 quantization approach and system optimizations. By addressing the critical performance bottlenecks in traditional quantization methods, QServe achieves superior throughput while maintaining high accuracy, making large-scale LLM deployment more cost-effective. The system's integration within the broader OmniServe framework enables flexible deployment options for diverse application scenarios.

Sources: [README.md:146-160](), [README.md:159-160]()

---

# Page: LServe System

# LServe System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the LServe system, which is designed for efficient long-sequence LLM serving through unified sparse attention. LServe addresses the significant challenges in processing long-context inputs: the quadratic computational complexity in the prefilling stage and the large memory footprint of KV cache during the decoding stage. For information about complementary quantization techniques, see [QServe System](#2.1).

Sources: [README.md:304-308]()

## System Overview

LServe is a key component of the OmniServe inference engine, focusing on accelerating long-context processing through a unified sparse attention framework. The system implements hybrid sparse attention patterns that combine static and dynamic sparsity mechanisms to achieve multiplicative speedups in both prefilling and decoding phases.

```mermaid
flowchart TD
    subgraph "LServe System"
        direction TB
        USA["Unified Sparse Attention"]
        SH["Streaming Heads\n(50% of attention heads)"]
        HKVCM["Hierarchical KV Cache Management"]
        DKVP["Dynamic KV Page Pruning"]
        QCS["Query-Centric Similarity"]
        
        USA --> SH
        USA --> HKVCM
        HKVCM --> DKVP
        DKVP --> QCS
    end
    
    PS["Prefill Stage\n(Static Sparsity)"] --> USA
    DS["Decode Stage\n(Dynamic Sparsity)"] --> USA
    
    subgraph "External Components"
        BSA["Block-Sparse-Attention\n(For Static Sparsity)"]
        FA["FlashAttention-2"]
    end
    
    BSA --> PS
    FA --> USA
```

Sources: [README.md:304-314](), [README.md:75-91]()

## Core Technical Approach

LServe's efficiency comes from its innovative approach to handling attention mechanisms in large language models:

1. **Unified Sparse Attention Framework**: Combines different hardware-friendly, structured sparsity patterns for both prefilling and decoding stages
2. **Streaming Attention Heads**: Converts 50% of attention heads to streaming heads, making them computationally efficient
3. **Hierarchical KV Cache Management**: Optimizes memory usage by managing KV cache at different levels
4. **Dynamic Pruning**: Selectively prunes KV pages based on query-centric similarity

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        direction LR
        IP["Input Processing"] --> PS["Prefill Stage"]
        PS --> DS["Decode Stage"]
        DS --> OP["Output Generation"]
    end
    
    subgraph "Static Sparsity (Prefill)"
        BSP["Block-Sparse Pattern"]
        SA["Streaming Attention"]
    end
    
    subgraph "Dynamic Sparsity (Decode)"
        HKVS["Hierarchical KV Selection"]
        DPP["Dynamic Page Pruning"]
        QCS["Query-Centric Similarity"]
    end
    
    BSP --> PS
    SA --> PS
    SA --> DS
    HKVS --> DS
    DPP --> HKVS
    QCS --> DPP
```

Sources: [README.md:313-314](), [README.md:316-329]()

## Attention Mechanisms

### Static Sparsity (Prefill Stage)

During the prefill stage, LServe employs block-sparse attention patterns to reduce the quadratic computational complexity. This is particularly important for processing long input sequences efficiently.

Key features:
- Hardware-friendly block-sparse pattern implementation
- Integration with streaming attention heads for additional efficiency
- Configured through structured sparsity settings in benchmark scripts

### Dynamic Sparsity (Decode Stage)

In the decode stage, LServe implements dynamic sparsity through hierarchical KV cache management, which significantly reduces memory footprint while maintaining model accuracy.

Key components:
- **Hierarchical KV Page Selection**: Organizes KV cache in pages for efficient access and pruning
- **Dynamic KV Page Pruning**: Removes less important KV pages based on query relevance
- **Query-Centric Similarity**: Determines which KV pages are most relevant to current queries

```mermaid
flowchart TD
    subgraph "KV Cache Management"
        direction TB
        KVC["KV Cache"] --> PKV["Paged KV Structure"]
        PKV --> HM["Hierarchical Management"]
        HM --> DP["Dynamic Pruning"]
    end
    
    subgraph "Pruning Decision Process"
        QT["Query Tokens"] --> SIM["Similarity Calculator"]
        KVP["KV Pages"] --> SIM
        SIM --> TS["Token Selection"]
        TS --> PR["Page Retention"]
        PR --> REORG["KV Cache Reorganization"]
    end
    
    HM --> QT
    DP --> SIM
```

Sources: [README.md:313-314](), [README.md:328]()

## Streaming Attention Heads

A core innovation in LServe is the conversion of approximately 50% of attention heads into streaming heads. These heads process tokens in a streaming fashion, significantly reducing computational requirements.

Key characteristics:
- Focuses attention on recent tokens and specific attention sinks
- Nearly free in computational terms
- Maintains long-context capabilities while reducing computation
- Applied in both prefill and decode stages

Sources: [README.md:314]()

## Implementation Details

### System Requirements

LServe depends on specific components for optimal performance:

1. **Block-Sparse-Attention**: For efficient implementation of static sparsity patterns
2. **FlashAttention-2**: For accelerated attention computation
3. **CUDA Toolkit**: For GPU acceleration

Installation of these dependencies is crucial for proper functioning:

```bash
# FlashAttention-2 installation
pip install flash-attn --no-build-isolation

# Block-Sparse-Attention installation
pip install <block-sparse-attn-wheel> # Pre-built wheels available
# or build from source
git clone https://github.com/mit-han-lab/Block-Sparse-Attention.git --recursive
cd Block-Sparse-Attention
pip install packaging ninja
python setup.py install
```

Sources: [README.md:66-67](), [README.md:75-91]()

### Configuration Parameters

LServe can be configured with various parameters to optimize performance for specific models and hardware:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `static_sparsity` | Sparsity ratio for prefill stage | Model-dependent |
| `sparse_prefill_mode` | Mode for sparse prefill computation | "block" |
| `sparse_decode_mode` | Mode for sparse decode computation | "hier" |
| `dynamic_attn_budget` | Budget for dynamic attention | Model-dependent |
| `dynamic_select_interval` | Interval for KV page selection | 64 |
| `sub_chunk_per_block` | Number of sub-chunks per block | 8 |

Sources: [README.md:336-346]()

## Usage Examples

### End-to-End Generation

LServe provides scripts for end-to-end generation with long-context models:

```bash
bash scripts/lserve_e2e.sh
```

This script demonstrates LServe's capabilities on a simplified Needle-in-a-Haystack task, processing long input sequences and efficiently retrieving information.

### Benchmarking

For performance evaluation, LServe offers comprehensive benchmarking tools:

```bash
bash scripts/lserve_benchmark/launch.sh
```

Custom benchmark configurations can be specified:

```bash
bash scripts/lserve_benchmark/benchmark.sh \
    $model_path $attn_path \
    $batch_size $prefill_len $decode_len \
    $precision $kv_quant_granularity \
    $static_sparsity $sparse_prefill_mode \
    $sparse_decode_mode $dynamic_attn_budget $dynamic_select_interval $sub_chunk_per_block \
    $gpu_id
```

### Accuracy Evaluation

LServe includes scripts for evaluating accuracy on long-context benchmarks:

```bash
# Needle-in-a-Haystack evaluation
bash eval/scripts/needle/submit_niah.sh

# LongBench evaluation
bash eval/scripts/LongBench/submit_longbench.sh
```

Sources: [README.md:319-363]()

## Performance and Accuracy

### Efficiency Gains

LServe demonstrates significant performance improvements over baseline systems:

- **Prefill Stage**: Up to 2.9× speedup over vLLM
- **Decode Stage**: 1.3-2.1× speedup over vLLM

Benchmark results across different models:

| Model | Average Speedup over vLLM |
|-------|---------------------------|
| Llama-3-8B | 1.5× |
| Minitron-4B | 1.5× |
| Llama-2-7B | 2.0× |

### Accuracy Maintenance

Despite the efficiency optimizations, LServe maintains high accuracy on long-context benchmarks:

- **Needle-in-a-Haystack**: Maintains retrieval accuracy across various context lengths
- **LongBench**: Preserves performance on diverse long-context tasks

Sources: [README.md:387-405]()

## Integration with OmniServe

LServe functions as a key component within the larger OmniServe framework, complementing QServe's quantization capabilities. When combined, these systems provide a comprehensive solution for efficient LLM serving across various deployment scenarios.

```mermaid
flowchart TD
    subgraph "OmniServe"
        direction LR
        Core["Inference Engine Core"]
        QS["QServe\n(W4A8KV4 Quantization)"]
        LS["LServe\n(Unified Sparse Attention)"]
        
        QS --> Core
        LS --> Core
    end
    
    subgraph "Use Cases"
        BC["Batch Processing"]
        LCL["Long-Context Processing"]
        OBIFB["Online Batched\nIn-Flight Batching"]
    end
    
    Core --> BC
    Core --> LCL
    Core --> OBIFB
    
    subgraph "Hardware Targets"
        A100["NVIDIA A100"]
        L40S["NVIDIA L40S"]
    end
    
    BC --> A100
    BC --> L40S
    LCL --> A100
    LCL --> L40S
    OBIFB --> A100
    OBIFB --> L40S
```

Sources: [README.md:13-15](), [README.md:313-314]()

---

# Page: Technical Components

# Technical Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [kernels/csrc/fused.cpp](kernels/csrc/fused.cpp)
- [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu](kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu)
- [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h](kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h)

</details>



This page documents the core technical components that power OmniServe's efficient LLM inference capabilities. We focus on the low-level implementation details including CUDA kernels, memory management techniques, and optimization strategies that enable both efficient quantization and long-context processing. For information about the high-level architecture, see [Architecture](#2), and for details on QServe and LServe systems, refer to [QServe System](#2.1) and [LServe System](#2.2) respectively.

## Core Components Overview

OmniServe integrates several key technical components that work together to accelerate LLM inference through both efficient quantization and optimized long-context processing.

```mermaid
flowchart TB
    subgraph "OmniServe Technical Components"
        direction TB
        
        subgraph "CUDA Kernels"
            QGEMM["Quantized GEMM Operations"]
            FusedOps["Fused Quantization/Dequantization"]
            AttKernels["Attention Mechanism Kernels"]
        end
        
        subgraph "Memory Management"
            PagedAttn["Paged Attention"]
            KVCache["KV Cache Optimization"]
            HierKV["Hierarchical KV Cache Management"]
        end
        
        subgraph "Attention Mechanisms"
            FA2["FlashAttention-2"]
            BSA["Block-Sparse-Attention"]
            StreamHeads["Streaming Attention Heads"]
        end
        
        subgraph "Matrix Operations"
            W4A8["W4A8 Matrix Ops"]
            W8A8["W8A8 Matrix Ops"]
            KV4["KV4 Cache Ops"]
        end
    end
    
    QGEMM --> W4A8 & W8A8
    FusedOps --> W4A8 & W8A8 & KV4
    PagedAttn --> KVCache
    HierKV --> KVCache
    FA2 & BSA --> AttKernels
    StreamHeads --> AttKernels
```

Sources: [README.md:132-134](), [README.md:146-168]()

## CUDA Kernels and Optimized Matrix Operations

OmniServe implements highly optimized CUDA kernels for efficient matrix operations, which are crucial for LLM inference performance. The system supports multiple precision configurations, including W4A8KV4 (4-bit weights, 8-bit activations, 4-bit KV cache), W4A8KV8, W8A8KV4, and W8A8KV8.

### Quantized GEMM Operations

The core of OmniServe's computational efficiency comes from its optimized GEMM (General Matrix Multiplication) operations for quantized weights and activations. These operations utilize specialized CUDA kernels that maximize throughput while maintaining accuracy.

```mermaid
flowchart LR
    subgraph "W8A8 GEMM Operation"
        direction LR
        
        Input["Input Activations (8-bit)"] --> SharedMemA["Shared Memory A"]
        Weights["Weights (8-bit)"] --> SharedMemB["Shared Memory B"]
        
        SharedMemA --> RegA["Register Cache A"]
        SharedMemB --> RegB["Register Cache B"]
        
        RegA & RegB --> MMA["Matrix Multiply Accumulate"]
        
        MMA --> C["Accumulated Results (32-bit)"]
        
        C --> Dequant["Dequantization"]
        
        WScales["Weight Scales"] --> Dequant
        AScales["Activation Scales"] --> Dequant
        
        Dequant --> Output["Output Activations (FP16)"]
    end
```

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:19-584]()

The W8A8 GEMM implementation uses:
- Tensor core acceleration via `mma.sync.aligned` operations
- Pipeline execution with multiple stages
- Optimized shared memory usage with swizzled memory accesses
- Register-level parallelism for higher throughput

### Fused Operations for Quantization/Dequantization

OmniServe implements fused operations that combine quantization, dequantization, and other computations to reduce memory bandwidth overhead. These operations are critical for maintaining efficiency in quantized models.

```mermaid
flowchart LR
    subgraph "Fused Operations"
        direction TB
        
        subgraph "Dequantization Operations"
            DQ["invoke_dequant"]
            DQAR["invoke_dequant_add_residual"]
        end
        
        subgraph "Quantization Operations"
            Q["invoke_quant"]
            QFS["invoke_quant_fuse_sum"]
        end
    end
    
    INT8["INT8 Data"] --> DQ --> FP16["FP16 Data"]
    INT8 --> DQAR
    Residual["Residual Connection"] --> DQAR --> FP16Out["FP16 Output + Residual"]
    
    FP16 --> Q --> INT8Out["INT8 Output"]
    FP16 --> QFS
    QFS --> INT8Out
    QFS --> Sum["Sum (for normalization)"]
```

Sources: [kernels/csrc/fused.cpp:17-75]()

Key fused operations include:
- `invoke_dequant_add_residual`: Combines dequantization with residual addition
- `invoke_quant_fuse_sum`: Combines quantization with computing the sum for normalization
- Both single-scale and per-token scale variants are supported

## Memory Management Components

Efficient memory management is crucial for LLM inference, especially for long sequences. OmniServe implements several techniques to optimize memory usage and access patterns.

### Paged Attention

Paged attention is a key component that enables efficient processing of long sequences by organizing the KV cache into fixed-size blocks (pages) that can be accessed and managed independently.

```mermaid
flowchart TB
    subgraph "Paged Attention System"
        direction TB
        
        subgraph "Physical Memory Management"
            PhysPages["Physical KV Pages"]
            PageAllocator["Page Allocator"]
        end
        
        subgraph "Logical Memory Mapping"
            LogicalSeq["Logical Sequence"]
            BlockMap["Block-to-Page Mapping"]
        end
        
        subgraph "Attention Computation"
            Query["Query Vectors"]
            PagedKV["Paged K-V Cache"]
            AttentionOp["Attention Operation"]
        end
        
        PageAllocator --> PhysPages
        LogicalSeq --> BlockMap
        BlockMap --> PagedKV
        PhysPages --> PagedKV
        Query & PagedKV --> AttentionOp
        AttentionOp --> Output["Attention Output"]
    end
```

Sources: [README.md:56-59](), [README.md:229-231]()

### Hierarchical KV Cache Management

LServe implements a hierarchical KV cache management system that efficiently selects and prunes KV cache pages based on their relevance to the current query.

```mermaid
flowchart TB
    subgraph "Hierarchical KV Cache Management"
        direction TB
        
        Query["Query Vectors"] --> Similarity["Query-Centric Similarity"]
        
        subgraph "KV Cache Storage"
            KVPages["KV Cache Pages"]
            StreamHeads["Streaming Attention Heads"]
            LocalHeads["Local Attention Heads"]
        end
        
        Similarity --> DynamicPrune["Dynamic KV Page Pruning"]
        DynamicPrune --> SelectedPages["Selected KV Pages"]
        
        KVPages --> SelectedPages
        StreamHeads --> StrmAttn["Streaming Attention\n(Linear Complexity)"]
        LocalHeads & SelectedPages --> SparseAttn["Sparse Attention\n(Subquadratic Complexity)"]
        
        StrmAttn & SparseAttn --> CombinedAttn["Combined Attention Output"]
    end
```

Sources: [README.md:308-315]()

## Attention Mechanisms

OmniServe leverages several advanced attention mechanisms to achieve efficient inference, especially for long sequences.

### Unified Sparse Attention

LServe implements a unified sparse attention framework that combines different sparsity patterns for both prefill and decode stages.

```mermaid
flowchart TB
    subgraph "Unified Sparse Attention"
        direction LR
        
        subgraph "Prefill Stage"
            StaticSparsity["Static Block Sparsity"]
            BSA["Block-Sparse-Attention"]
        end
        
        subgraph "Decode Stage"
            DynamicSparsity["Dynamic KV Page Pruning"]
            StreamingHeads["Streaming Attention Heads (50%)"]
            LocalHeads["Local Attention Heads (50%)"]
        end
        
        StaticSparsity --> BSA
        DynamicSparsity --> PageSelection["Page Selection Policy"]
        StreamingHeads --> LinearComplexity["Linear Time Complexity"]
        LocalHeads --> SubquadraticComplexity["Subquadratic Complexity"]
        
        BSA & PageSelection & LinearComplexity & SubquadraticComplexity --> HybridAttention["Hybrid Sparse Attention"]
    end
```

Sources: [README.md:308-315]()

### Integration with External Libraries

OmniServe integrates with external libraries to leverage state-of-the-art attention implementations:

1. **FlashAttention-2**: Used for efficient attention computation with optimized memory access patterns
2. **Block-Sparse-Attention**: Used for sparse prefilling to accelerate processing of long sequences

## Hardware-Specific Optimizations

OmniServe implements specific optimizations for different GPU architectures to maximize performance across a range of hardware.

| GPU Type | Recommended Quantization | Key Optimizations |
|----------|--------------------------|-------------------|
| A100     | QServe-per-channel       | Higher memory bandwidth utilization, optimized for datacenter-class GPUs |
| L40S     | QServe-per-group         | Register-level parallelism, optimized for inference-focused GPUs |

Sources: [README.md:135-136]()

## Memory Efficiency and Scaling

OmniServe's technical components work together to enable efficient scaling with sequence length and batch size.

```mermaid
flowchart TB
    subgraph "Memory Optimization Strategies"
        direction TB
        
        W4A8KV4["W4A8KV4 Quantization"] --> ReducedMemory["75% Memory Reduction"]
        SparseAttn["Unified Sparse Attention"] --> SkippedComputation["Skipped Computation on Irrelevant Tokens"]
        StreamHeads["Streaming Attention Heads"] --> LinearScaling["Linear Scaling with Sequence Length"]
        DynamicPrune["Dynamic KV Page Pruning"] --> ConstantKV["Constant KV Memory Usage"]
        
        ReducedMemory & SkippedComputation & LinearScaling & ConstantKV --> ScalingCapability["Ability to Handle Long Context & Large Batches"]
    end
```

Sources: [README.md:156-162](), [README.md:308-315]()

## System Integration

The following table summarizes how the technical components are integrated into OmniServe's main subsystems:

| Component | QServe Usage | LServe Usage |
|-----------|--------------|--------------|
| CUDA Kernels | W4A8/W8A8 GEMM, Fused operations | Block-sparse attention, KV pruning |
| Memory Management | KV4 quantization, Paged attention | Hierarchical KV cache, Dynamic pruning |
| Attention Mechanisms | SmoothAttention for KV cache | Streaming heads, Unified sparse attention |
| External Libraries | FlashAttention-2 | FlashAttention-2, Block-Sparse-Attention |

Sources: [README.md:146-169](), [README.md:308-315]()

## Performance and Efficiency Considerations

The technical components in OmniServe are designed to achieve specific performance goals:

1. **Reduced Memory Footprint**: W4A8KV4 quantization reduces memory requirements by up to 75% compared to FP16
2. **Accelerated Prefill**: Unified sparse attention accelerates prefill by up to 2.9×
3. **Efficient Decoding**: Memory-bound fused attention and dynamic KV pruning accelerate decoding by 1.3-2.1×
4. **Cost Reduction**: The optimizations allow L40S GPUs to match or exceed A100 performance, reducing infrastructure costs by up to 3×

Sources: [README.md:149-155](), [README.md:314-315]()

---

# Page: Implementation

# Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides a technical overview of the implementation details of the OmniServe system. OmniServe is a unified LLM inference engine that integrates two main components: QServe for efficient quantization and LServe for efficient long-context processing. This page focuses on the concrete implementation aspects, including system architecture, CUDA optimizations, and technical components that power OmniServe's performance. For a higher-level overview of the architecture, please see [Architecture](#2).

## Core Implementation Architecture

OmniServe's implementation combines efficient quantization techniques and sparse attention mechanisms to create a high-performance inference engine for large language models. The system is implemented primarily in Python with PyTorch integration and CUDA kernels for performance-critical operations.

```mermaid
flowchart TD
    subgraph "OmniServe Implementation"
        direction TB
        CoreEngine["Core Inference Engine"]
        subgraph "QServe Module"
            direction TB
            QoQ["QoQ Quantization\nW4A8KV4"]
            CUDAKernels["CUDA Kernels\nQuantized Operations"]
            QoQ --> CUDAKernels
        end
        
        subgraph "LServe Module"
            direction TB
            SparseAttn["Unified Sparse Attention"]
            KVCache["Hierarchical KV Cache"]
            DynamicPrune["Dynamic KV Page Pruning"]
            SparseAttn --> KVCache
            KVCache --> DynamicPrune
        end
        
        QServe --> CoreEngine
        LServe --> CoreEngine
        
        subgraph "Memory Management"
            PagedAttn["Paged Attention"]
            IFB["In-Flight Batching"]
        end
        
        Memory Management <--> CoreEngine
    end
    
    HFModels["Hugging Face Models"] --> CheckpointConverter["Checkpoint Converter"]
    CheckpointConverter --> OmniServe Implementation
    
    OmniServe Implementation --> Inference["Inference API\nBenchmark & Generation"]
```

Sources: [README.md:1-140]()

## QServe Implementation

QServe implements W4A8KV4 quantization (4-bit weights, 8-bit activations, and 4-bit KV cache) with several technical optimizations to ensure both accuracy and performance. The implementation includes specialized algorithms and CUDA kernels designed to minimize dequantization overhead.

```mermaid
flowchart TD
    subgraph "QServe Implementation"
        direction TB
        QoQAlgo["QoQ Algorithm\nProgressive Quantization"]
        SmoothAttn["SmoothAttention\nKV Cache Quantization"]
        WeightReorder["Compute-aware\nWeight Reordering"]
        RegParallel["Register-level\nParallelism"]
        
        QoQAlgo --> SmoothAttn
        QoQAlgo --> WeightReorder
        QoQAlgo --> RegParallel
        
        subgraph "CUDA Kernels"
            W4A8GEMM["W4A8 GEMM Operations"]
            KV4Attention["KV4 Attention Operations"]
            FusedOps["Fused Quantization/Dequantization"]
        end
        
        WeightReorder --> CUDA Kernels
        RegParallel --> CUDA Kernels
        SmoothAttn --> KV4Attention
    end
    
    ModelZoo["Model Zoo\nPre-quantized Checkpoints"] --> QServe Implementation
    FakeQuantModel["Fake-Quantized Models\nDeepCompressor"] --> CheckpointConverter["checkpoint_converter.py"]
    CheckpointConverter --> QServe Implementation
    
    QServe Implementation --> QServeBenchmark["qserve_benchmark.py"]
    QServe Implementation --> QServeE2E["qserve_e2e_generation.py"]
```

Sources: [README.md:145-238]()

### Quantization Implementation

The quantization implementation in QServe is based on the QoQ (quattuor-octo-quattuor) algorithm, which achieves W4A8KV4 precision while maintaining model accuracy. Key implementation features include:

1. **Progressive Quantization**: Implemented to reduce dequantization overhead during W4A8 GEMM operations
2. **SmoothAttention**: A technique that mitigates accuracy degradation in 4-bit KV cache quantization
3. **Compute-aware Weight Reordering**: Optimizes memory access patterns for quantized weights

The checkpoint conversion process is handled by the checkpoint converter utility, which transforms pre-trained HuggingFace models (after fake-quantization with DeepCompressor) into the format required by QServe's inference engine.

Sources: [README.md:158-162]()

### CUDA Kernels for Quantized Operations

The core of QServe's performance comes from its optimized CUDA kernels for quantized operations:

| Kernel Type | Description | Implementation Focus |
|-------------|-------------|----------------------|
| W4A8 GEMM | 4-bit weight, 8-bit activation matrix multiplication | Minimizing dequantization overhead |
| W8A8 GEMM | 8-bit weight, 8-bit activation matrix multiplication | Efficient computation |
| KV4 Attention | 4-bit KV cache attention operations | Memory bandwidth optimization |
| Fused Operations | Combined quantization/dequantization steps | Reducing memory transfers |

The CUDA kernels are designed to leverage register-level parallelism, which significantly reduces dequantization latency. The implementation makes the fused attention operations memory-bound, taking full advantage of the KV4 quantization.

Sources: [README.md:158-162](), [README.md:100-109]()

## LServe Implementation

LServe implements a unified sparse attention framework that accelerates long-sequence processing in both prefill and decoding stages. The implementation combines static sparsity patterns for prefill and dynamic sparsity for decoding.

```mermaid
flowchart TD
    subgraph "LServe Implementation"
        direction TB
        UnifiedSparse["Unified Sparse Attention Framework"]
        
        subgraph "Prefill Stage"
            direction LR
            StaticSparsity["Static Block-Sparse\nAttention Patterns"]
            BlockSparseKernels["Block-Sparse-Attention\nCUDA Kernels"]
            StaticSparsity --> BlockSparseKernels
        end
        
        subgraph "Decode Stage"
            direction LR
            DynamicSparsity["Dynamic KV\nPage Selection"]
            QuerySimilarity["Query-Centric\nSimilarity Calculation"]
            DynamicSparsity --> QuerySimilarity
        end
        
        subgraph "Streaming Components"
            StreamHeads["Streaming Attention Heads\n(50% of heads)"]
            AttnSinks["Attention Sink\nImplementation"]
            StreamHeads --> AttnSinks
        end
        
        UnifiedSparse --> Prefill Stage
        UnifiedSparse --> Decode Stage
        UnifiedSparse --> Streaming Components
        
        subgraph "KV Cache Management"
            HierKV["Hierarchical KV\nCache Structure"]
            PagePruning["Dynamic KV\nPage Pruning"]
            TokenPromotion["Token Importance\nPromotion"]
            
            HierKV --> PagePruning
            PagePruning --> TokenPromotion
        end
        
        Decode Stage --> KV Cache Management
    end
    
    AttnPatterns["Attention Patterns\nIdentification"] --> StreamHeads
    LServe Implementation --> LServeBenchmark["LServe Benchmark Scripts"]
    LServe Implementation --> LServeE2E["LServe E2E Script"]
```

Sources: [README.md:304-384]()

### Unified Sparse Attention

The unified sparse attention framework in LServe implements a hybrid approach that combines different sparsity patterns:

1. **Static Block-Sparse Patterns**: Used during the prefill stage to reduce the quadratic complexity of attention
2. **Dynamic Sparsity**: Implemented for the decoding stage to efficiently manage the KV cache
3. **Streaming Attention Heads**: Converting 50% of attention heads to streaming heads for both prefill and decode stages

The implementation leverages the Block-Sparse-Attention library for efficient sparse attention computation during prefill, while using a custom dynamic pruning approach for decoding.

Sources: [README.md:310-314](), [README.md:75-81]()

### Hierarchical KV Cache Management

A key technical component of LServe is its hierarchical KV cache management system, which includes:

1. **KV Page Organization**: Organizing the KV cache into pages for efficient memory management
2. **Dynamic KV Page Pruning**: Selectively pruning less important KV pages based on query-centric similarity
3. **Page Selection Policy**: Implementation of an algorithm that determines which pages to keep and which to discard

The hierarchical approach allows LServe to maintain consistent performance regardless of context length by keeping only the most relevant information in the KV cache.

Sources: [README.md:314-318]()

## Technical Components and System Integration

OmniServe integrates several technical components to create a cohesive and efficient inference system:

```mermaid
flowchart LR
    subgraph "OmniServe Technical Stack"
        direction TB
        
        subgraph "Framework Integration"
            PyTorch["PyTorch Framework"]
            FlashAttn["FlashAttention-2\nIntegration"]
            BlockSparse["Block-Sparse-Attention\nIntegration"]
            
            PyTorch --> FlashAttn
            PyTorch --> BlockSparse
        end
        
        subgraph "CUDA Implementation"
            CUDAKernels["Custom CUDA Kernels"]
            QGEMMOps["Quantized GEMM\nOperations"]
            FusedOps["Fused Operations"]
            SparseAttnOps["Sparse Attention\nOperations"]
            
            CUDAKernels --> QGEMMOps
            CUDAKernels --> FusedOps
            CUDAKernels --> SparseAttnOps
        end
        
        subgraph "Memory Optimization"
            PagedAttn["Paged Attention\nImplementation"]
            KVCache["KV Cache\nOptimization"]
            DynamicPruning["Dynamic Pruning\nLogic"]
            
            PagedAttn --> KVCache
            KVCache --> DynamicPruning
        end
        
        subgraph "Inference Pipeline"
            TokenProcessing["Token Processing"]
            Prefilling["Prefilling Stage"]
            Decoding["Decoding Stage"]
            BatchedInference["Batched Inference"]
            
            TokenProcessing --> Prefilling
            Prefilling --> Decoding
            TokenProcessing --> BatchedInference
        end
        
        Framework Integration <--> CUDA Implementation
        CUDA Implementation <--> Memory Optimization
        Memory Optimization <--> Inference Pipeline
    end
    
    ModelLoader["Model Loading\nand Preparation"] --> OmniServe Technical Stack
    OmniServe Technical Stack --> API["User-facing API"]
```

Sources: [README.md:42-109](), [README.md:170-174]()

### CUDA Kernels Integration

OmniServe's CUDA kernels are compiled and integrated into the system through the setup process:

```mermaid
flowchart TD
    subgraph "CUDA Kernels Integration"
        direction TB
        
        KernelsDir["kernels/"]
        SetupPy["kernels/setup.py"]
        
        subgraph "CUDA Kernel Files"
            QGEMMKernels["Quantized GEMM\nKernels"]
            FusedOpKernels["Fused Operation\nKernels"]
            KVCacheKernels["KV Cache\nKernels"]
        end
        
        KernelsDir --> SetupPy
        SetupPy --> CUDA Kernel Files
        CUDA Kernel Files --> PyTorchBinding["PyTorch C++/CUDA\nBindings"]
        PyTorchBinding --> OmniServePython["OmniServe\nPython Interface"]
    end
    
    Installation["Installation Process"] --> CompileCmd["python setup.py install"]
    CompileCmd --> CUDA Kernels Integration
```

Sources: [README.md:100-109]()

### Inference Pipeline Implementation

The inference pipeline in OmniServe is implemented with different stages for prefill and decoding:

| Stage | Implementation | Key Optimizations |
|-------|---------------|-------------------|
| Prefill | Static block-sparse attention patterns | Block-Sparse-Attention library integration, FlashAttention-2 |
| Decode | Dynamic sparse attention with KV pruning | Hierarchical KV cache, streaming heads |
| Memory Management | Paged attention with dynamic pruning | Query-centric similarity for page selection |
| Batching | In-flight batching support | Efficient resource utilization |

The implementation allows for different modes of operation, including offline batch inference, online generation with in-flight batching, and specialized modes for long-context processing.

Sources: [README.md:172-200](), [README.md:325-341]()

## Checkpoint Conversion

The checkpoint conversion process is a critical implementation component that transforms pre-trained models into formats optimized for OmniServe:

```mermaid
flowchart LR
    subgraph "Checkpoint Conversion Process"
        direction TB
        
        HFModel["Hugging Face\nPre-trained Model"]
        DeepCompressor["DeepCompressor\nFake-Quantization"]
        ConverterScript["checkpoint_converter.py"]
        
        HFModel --> DeepCompressor
        DeepCompressor --> ModelPT["model.pt"]
        DeepCompressor --> ScalePT["scale.pt"]
        
        ModelPT & ScalePT --> ConverterScript
        ConverterScript --> QServeFormat["OmniServe\nQuantized Format"]
    end
    
    QServeFormat --> ModelZoo["OmniServe\nModel Zoo"]
    QServeFormat --> DirectUse["Direct Use\nin OmniServe"]
```

The checkpoint converter handles several tasks:

1. Converting fake-quantized models (from DeepCompressor) into real-quantized formats
2. Packing models into the appropriate format for OmniServe's inference engine
3. Supporting different quantization configurations (per-channel, per-group)

This enables users to either use pre-built models from the OmniServe Model Zoo or to create their own quantized models from existing HuggingFace models.

Sources: [README.md:136-143]()

## Summary

OmniServe's implementation combines advanced quantization techniques and sparse attention mechanisms through a carefully designed system architecture. The two main components, QServe and LServe, address complementary aspects of efficient LLM inference:

1. **QServe**: Implements W4A8KV4 quantization with optimized CUDA kernels to minimize dequantization overhead
2. **LServe**: Implements unified sparse attention with hierarchical KV cache management for efficient long-context processing

The integration of these components with optimized memory management techniques (paged attention, in-flight batching) creates a high-performance LLM inference engine capable of delivering significant speedups compared to existing solutions.

For more information about specific implementation aspects, please see the following pages:
- [Checkpoint Conversion](#3.1) for details on converting pre-trained models
- [CUDA Optimizations](#3.2) for in-depth information about the CUDA kernel implementations

Sources: [README.md:5-14]()

---

# Page: Checkpoint Conversion

# Checkpoint Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [scripts/ckpt_converter/checkpoint_converter.py](scripts/ckpt_converter/checkpoint_converter.py)

</details>



## Purpose and Scope

This document explains the process of converting pre-trained Hugging Face models to quantized formats suitable for efficient inference in OmniServe. The checkpoint conversion is a critical bridge between model training/quantization and deployment, transforming fake-quantized models generated by DeepCompressor into real-quantized models optimized for inference with OmniServe's runtime system.

For information about using the converted models for inference, see [Running Inference](#4.3).

## Overview of the Conversion Process

Checkpoint conversion is a necessary step in the OmniServe model deployment pipeline that transforms models from standard Hugging Face formats into optimized quantized formats that can take advantage of OmniServe's hardware-efficient inference capabilities.

```mermaid
flowchart LR
    subgraph "Model Preparation Flow"
        direction LR
        HFModel["Pre-trained Hugging Face Model"]
        QoQ["QoQ Quantization\n(DeepCompressor)"]
        FakeQuant["Fake-Quantized Model\n(model.pt, scale.pt)"]
        CkptConverter["checkpoint_converter.py"]
        RealQuant["Real-Quantized Model\n(QServe Format)"]
        
        HFModel --> QoQ
        QoQ --> FakeQuant
        FakeQuant --> CkptConverter
        HFModel -.Config Files.-> CkptConverter
        CkptConverter --> RealQuant
    end
    
    RealQuant --> QServe["QServe Runtime\n(Efficient W4A8KV4 Inference)"]
    RealQuant --> LServe["LServe Runtime\n(Long Sequence Processing)"]
```

Sources: [README.md:137-144](), [scripts/ckpt_converter/checkpoint_converter.py:1-165]()

## Quantization Types Supported

The checkpoint converter supports various quantization configurations:

| Weight Precision | Activation Precision | KV Cache Precision | Configuration Flag | Notes |
|------------------|----------------------|--------------------|--------------------|-------|
| 4-bit (W4)       | 8-bit (A8)           | 4-bit (KV4)        | `w4a8kv4`          | Default, best for efficiency |
| 4-bit (W4)       | 8-bit (A8)           | 8-bit (KV8)        | `w4a8kv8` or `w4a8`| Fallback option |
| 8-bit (W8)       | 8-bit (A8)           | 4-bit (KV4)        | `w8a8kv4`          | Higher accuracy |
| 8-bit (W8)       | 8-bit (A8)           | 8-bit (KV8)        | `w8a8kv8` or `w8a8`| Baseline |

The converter also supports two quantization granularity options:
- Per-channel quantization (`--group-size -1`): Recommended for high-end datacenter GPUs like A100
- Per-group quantization (`--group-size 128`): Recommended for inference-focused GPUs like L40S

Sources: [README.md:221-223](), [scripts/ckpt_converter/checkpoint_converter.py:40-46]()

## Checkpoint Converter Architecture

The checkpoint converter transforms fake-quantized models into real-quantized models through a structured process of weight transformation and metadata augmentation.

```mermaid
flowchart TD
    subgraph "Checkpoint Converter Internal Flow"
        direction TB
        Config["Load HF Config"]
        Tokenizer["Load Tokenizer"]
        CreateModel["Create Empty Model"]
        LoadFakeQuant["Load Fake-Quantized Checkpoint"]
        LoadScales["Load Quantization Scales"]
        
        Config --> CreateModel
        Tokenizer --> CreateModel
        CreateModel --> ProcessLayers
        LoadFakeQuant --> ProcessLayers
        LoadScales --> ProcessLayers
        
        subgraph ProcessLayers["Process Model Layers"]
            GetBlocks["Extract Transformer Blocks"]
            IterateBlocks["For Each Block"]
            GetLinears["Get Named Linear Layers"]
            ScaleActivs["Scale Activations"]
            ProcessLinear["For Each Linear Layer"]
            ExtractScales["Extract S1/S2 Scales & Zeros"]
            CreateQLinear["Create Quantized Linear Layer"]
            SetQLinear["Replace Original Linear"]
            
            GetBlocks --> IterateBlocks
            IterateBlocks --> GetLinears
            GetLinears --> ScaleActivs
            ScaleActivs --> ProcessLinear
            ProcessLinear --> ExtractScales
            ExtractScales --> CreateQLinear
            CreateQLinear --> SetQLinear
        end
        
        SyncOtherLayers["Sync Non-GEMM Layer Weights"]
        AddKVFactors["Add KV Scaling Factors (if per-tensor)"]
        SaveModel["Save Model State Dict"]
        OrganizeFiles["Organize Checkpoint and Config Files"]
        
        ProcessLayers --> SyncOtherLayers
        SyncOtherLayers --> AddKVFactors
        AddKVFactors --> SaveModel
        SaveModel --> OrganizeFiles
    end
```

Sources: [scripts/ckpt_converter/checkpoint_converter.py:18-165]()

## Key Components and Implementation

### Quantized Linear Layers

The converter transforms standard linear layers into specialized quantized linear layers:

- For W4A8 quantization: `W4A8OF16LinearDynamicInputScale`
- For W8A8 quantization: `W8A8OF16LinearDynamicInputScale`

These specialized layers implement efficient quantized matrix multiplication by leveraging:
- Precomputed quantization scales
- Activation scaling
- Optimized CUDA kernels for dequantization and GEMM operations

Sources: [scripts/ckpt_converter/checkpoint_converter.py:4-4]()

### Model Traversal and Transformation

The converter systematically processes the model's structure:

1. Gets all transformer blocks using `get_blocks`
2. For each block, identifies all linear layers using `get_named_linears`
3. Applies activation scaling with `scale_activations`
4. For each linear layer:
   - Extracts quantization scales and zero points
   - Creates a quantized linear layer replacement
   - Sets the quantized layer in place of the original

Sources: [scripts/ckpt_converter/checkpoint_converter.py:88-120]()

### KV Cache Quantization

For models using per-tensor KV cache quantization (`--kv-per-tensor`), the converter:

1. Loads calibration activation statistics from the fake-quantized model
2. Computes appropriate scaling factors for key and value projections
3. Adds these scale factors to the model state dictionary for use during inference

This enables efficient 4-bit KV cache quantization using the SmoothAttention technique described in the QServe paper.

Sources: [scripts/ckpt_converter/checkpoint_converter.py:134-151]()

## Usage Guide

### Prerequisites

Before using the checkpoint converter, you need:

1. A Hugging Face model you want to quantize
2. A fake-quantized version of the model created using [DeepCompressor Library](https://github.com/mit-han-lab/deepcompressor/tree/lmquant-v0.0.0-deprecated)

### Command Line Interface

To convert a fake-quantized model to OmniServe's real-quantized format:

```bash
python checkpoint_converter.py --model-path <hf-model-path> \
                              --quant-path <fake-quant-model-path> \
                              --group-size -1 \
                              --device cpu
```

#### Important Parameters

| Parameter | Description | Default | Examples |
|-----------|-------------|---------|----------|
| `--model-path` | Path to Hugging Face model | | `/data/llama-2-7b-hf/` |
| `--quant-path` | Path to fake-quantized model | | `/data/llama-2-7b-hf-fake-quant/` |
| `--w-bit` | Weight quantization bit width | 4 | 4, 8 |
| `--group-size` | Grouping for quantization | -1 | -1 (per-channel), 128 (per-group) |
| `--device` | Device for computation | `cuda` | `cpu`, `cuda` |
| `--kv-per-tensor` | Enable per-tensor KV quantization | False | |
| `--output-path` | Path to save output model | `../../qserve_checkpoints/` | |

Sources: [scripts/ckpt_converter/checkpoint_converter.py:18-62](), [README.md:137-144]()

### Output Structure

The converter organizes the output as follows:

1. Creates a directory with a name reflecting the model and quantization parameters
2. Saves the quantized model as `pytorch_model.bin`
3. Copies configuration JSON files from the original model
4. Copies the tokenizer model

Example output path format: `qserve_checkpoints/model-name-w4a8-per-channel/`

Sources: [scripts/ckpt_converter/checkpoint_converter.py:153-164]()

### Simplified Usage with Provided Scripts

For convenience, OmniServe also provides a script to run the checkpoint converter:

```bash
bash scripts/ckpt_converter/convert.sh
```

This script automates the conversion process with recommended settings.

Sources: [README.md:143-143]()

## Compatibility and Limitations

Currently, the checkpoint converter has the following limitations:

1. It only supports the LLaMA architecture family (includes Llama, Llama2, Vicuna, etc.)
2. For W8 quantization, only per-channel quantization is supported (group-size must be -1)
3. When using per-group quantization, the group size must be 128

Sources: [scripts/ckpt_converter/checkpoint_converter.py:65-67](), [scripts/ckpt_converter/checkpoint_converter.py:86-86]()

## Next Steps

After converting a model using the checkpoint converter, you can:

1. Use the converted model with QServe for efficient inference with W4A8KV4 quantization
2. Use the converted model with LServe for efficient long-context processing
3. Benchmark the model's performance and accuracy using OmniServe's benchmarking tools

For details on how to use the converted models, see [Running Inference](#4.3) and [Benchmarking](#4.4).

Sources: [README.md:171-241](), [README.md:318-345]()

---

# Page: CUDA Optimizations

# CUDA Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [kernels/csrc/fused.cpp](kernels/csrc/fused.cpp)
- [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu](kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu)
- [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h](kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h)

</details>



This page provides a technical overview of the CUDA optimization techniques implemented in OmniServe to achieve efficient large language model (LLM) inference. These optimizations are fundamental to both QServe's W4A8KV4 quantization system and LServe's unified sparse attention system. For specific details on quantized matrix operations, see [Quantized GEMM Operations](#3.2.1), and for fused quantization operations, see [Fused Quantization Operations](#3.2.2).

## Overview

OmniServe integrates several CUDA optimization techniques to maximize throughput and minimize latency for LLM serving. The system incorporates highly optimized CUDA kernels that leverage hardware-specific features of NVIDIA GPUs, particularly focusing on efficient execution of quantized operations.

```mermaid
flowchart TD
    subgraph "CUDA Optimizations in OmniServe"
        direction LR
        QGEMM["Quantized GEMM Operations\n(W4A8, W8A8)"]
        FusedOps["Fused Operations\n(Quantization/Dequantization)"]
        MemOpt["Memory Optimizations\n(Shared Memory, Cache Hints)"]
        RegParallel["Register-level Parallelism"]
    end
    
    QGEMM --> QServe["QServe\n(W4A8KV4 Quantization)"]
    FusedOps --> QServe
    MemOpt --> QServe
    RegParallel --> QServe
    
    QGEMM --> LServe["LServe\n(Unified Sparse Attention)"]
    FusedOps --> LServe
    MemOpt --> LServe
```

Sources: [README.md:1-468]()

## Key CUDA Optimization Techniques

### Optimized Matrix Operations

OmniServe implements highly efficient matrix operations that form the foundation of LLM inference. These include:

1. **W8A8 GEMM Operations**: Optimized General Matrix Multiply (GEMM) operations using 8-bit weights and 8-bit activations.
2. **W4A8 GEMM Operations**: Further optimized GEMM operations using 4-bit weights and 8-bit activations.
3. **KV4/KV8 Attention**: Specialized attention mechanisms for 4-bit and 8-bit KV cache formats.

The implementation leverages CUDA's tensor cores and provides significant speedups over traditional floating-point operations.

### Memory-level Optimizations

1. **Shared Memory Utilization**: Strategic use of shared memory for faster data access.
2. **Cache Optimizations**: L2 cache hints and memory access patterns designed for optimal cache utilization.
3. **Memory Pipeline**: Overlapping memory transfers with computation to hide latency.

### Compute-level Optimizations

1. **Register-level Parallelism**: Maximizing utilization of registers for parallel operations.
2. **Warp-level Operations**: Coordinated execution across warps for better efficiency.
3. **Compute-aware Weight Reordering**: Strategic organization of weights to maximize computational throughput.

### Fused Operations

1. **Quantization/Dequantization Fusion**: Combined operations to eliminate intermediate memory transfers.
2. **Residual Connection Fusion**: Directly adding residuals during dequantization.
3. **Scale Application Fusion**: Integrating scaling operations into the compute pipeline.

Sources: [README.md:160-166](), [kernels/csrc/fused.cpp:1-76]()

## GEMM Implementation Details

The core of OmniServe's performance comes from highly optimized GEMM implementations. The system uses a sophisticated pipeline to maximize throughput:

```mermaid
flowchart LR
    subgraph "GEMM Execution Pipeline"
        direction TB
        InitStage["Initialization\n- Setup shared memory\n- Initialize warps"]
        PrefetchStage["Prefetch Stage\n- Global to shared memory transfer\n- Pipeline commit"]
        ComputeLoop["Compute Loop\n- Shared to register transfer\n- MMA operations\n- Pipeline next iteration"]
        OutputStage["Output Stage\n- Synchronize results\n- Apply scales\n- Write to output"]
    end
    
    InitStage --> PrefetchStage
    PrefetchStage --> ComputeLoop
    ComputeLoop --> OutputStage
```

The W8A8 GEMM implementation in OmniServe uses the following key components:

1. **Matrix Multiply-Accumulate (MMA) Operations**: The kernel uses CUDA's MMA instructions to perform efficient matrix multiplications on tensor cores.
2. **Pipeline Operations**: Memory transfers and computation are pipelined to hide latency.
3. **Shared Memory Management**: Data is efficiently moved from global memory to shared memory to registers for optimal performance.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:1-583]()

## Memory Hierarchy and Data Flow

OmniServe's CUDA kernels implement a sophisticated memory management system to maximize performance:

```mermaid
flowchart TD
    subgraph "Memory Hierarchy and Data Flow"
        GlobalMem["Global Memory\n(Input features, Weights)"]
        L2Cache["L2 Cache\n(With cache hints)"]
        SharedMem["Shared Memory\n(A_shared, B_shared)"]
        RegMem["Register Memory\n(A_shared_warp, B_shared_warp)"]
        TensorCores["Tensor Cores\n(mma_m16n8k32)"]
        ResultRegs["Result Registers\n(C_warp)"]
        ScaledOut["Scaled Output\n(Apply scales and convert to FP16)"]
    end
    
    GlobalMem --> L2Cache
    L2Cache --> SharedMem
    SharedMem --> RegMem
    RegMem --> TensorCores
    TensorCores --> ResultRegs
    ResultRegs --> ScaledOut
    ScaledOut --> GlobalMem
```

The data flow in OmniServe's CUDA kernels is carefully orchestrated to minimize memory access latency:

1. **Global to Shared Memory Transfer**: Input data is loaded from global memory to shared memory using optimized access patterns.
2. **Shared to Register Transfer**: Data is transferred from shared memory to registers using `ldmatrix` instructions.
3. **Register to Tensor Core**: Registers feed data directly to tensor cores for computation.
4. **Result Accumulation**: Results are accumulated and then post-processed with scales.
5. **Output Writing**: Final results are written back to global memory.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:295-534]()

## Fused Operations for Efficiency

OmniServe implements several fused operations to minimize memory transfers and maximize computational efficiency:

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| `invoke_dequant_add_residual` | Dequantize values and add residual connections in one operation | CUDA kernel that reads quantized values once, applies scales, and adds residual |
| `invoke_quant` | Quantize floating-point values to integer format | CUDA kernel that applies scales and converts to integer format |
| `invoke_quant_fuse_sum` | Quantize values and compute their sum in a single pass | CUDA kernel that avoids redundant memory accesses |

These fused operations are critical for reducing the dequantization overhead that often limits the performance of quantized models.

Sources: [kernels/csrc/fused.cpp:17-49]()

## CUDA Kernel Configuration and Tuning

OmniServe's CUDA kernels use sophisticated configuration parameters to optimize performance across different GPU architectures:

```mermaid
flowchart TD
    subgraph "CUDA Kernel Configuration"
        ConstParams["Constant Parameters\n- OP_M, OP_N, OP_K\n- INTRIN_M, INTRIN_N, INTRIN_K\n- WARP_SIZE, PACK_SIZE"]
        KernelParams["Kernel Launch Parameters\n- CTA_M, CTA_N, CTA_K\n- WARP_M, WARP_N, WARP_K\n- STAGES"]
        MemoryParams["Memory Parameters\n- SMEM_PAD_A, SMEM_PAD_B\n- Shared memory size"]
        GridConfig["Grid Configuration\n- Block dimensions\n- Thread dimensions"]
    end
    
    ConstParams --> KernelParams
    KernelParams --> MemoryParams
    MemoryParams --> GridConfig
```

Key aspects of kernel tuning include:

1. **Tile Size Selection**: Different tile sizes (CTA_M, CTA_N, CTA_K) are selected based on input dimensions.
2. **Pipeline Stages**: The number of pipeline stages (STAGES) is tuned to balance latency hiding and register pressure.
3. **Shared Memory Allocation**: Shared memory usage is carefully managed to fit within device limits.
4. **Grid Dimensions**: The grid dimensions are calculated to efficiently distribute work across GPU resources.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:19-67](), [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:557-580]()

## Integration with OmniServe Components

The CUDA optimizations are integrated with both QServe and LServe components to provide a unified, efficient inference engine:

```mermaid
flowchart TD
    subgraph "OmniServe CUDA Integration"
        CUDA["CUDA Kernels\n- w8a8_gemm_cuda\n- w4a8_gemm_cuda\n- fused_ops"]
        
        subgraph QServe["QServe Component"]
            W4A8["W4A8 Quantization"]
            KV4["KV4 Cache Quantization"]
            SmoothAttn["SmoothAttention"]
        end
        
        subgraph LServe["LServe Component"]
            SparsePrefill["Static Sparse Prefill"]
            SparseDecode["Dynamic Sparse Decoding"]
            StreamHeads["Streaming Attention Heads"]
        end
        
        subgraph InferenceEngine["Inference Engine"]
            BatchInference["Batch Inference"]
            IFB["In-Flight Batching"]
            PagedAttn["Paged Attention"]
        end
    end
    
    CUDA --> QServe
    CUDA --> LServe
    QServe --> InferenceEngine
    LServe --> InferenceEngine
```

The integration enables:

1. **End-to-end Optimization**: CUDA kernels are optimized for the specific quantization formats and attention patterns used in OmniServe.
2. **Unified Performance**: Both quantization (QServe) and sparse attention (LServe) benefit from the same underlying CUDA optimizations.
3. **Flexible Configuration**: The system can be configured for different precision levels (W4A8KV4, W8A8KV8, etc.) based on requirements.

Sources: [README.md:213-231](), [README.md:330-346]()

## Compilation and Deployment

To use the CUDA optimizations in OmniServe, the CUDA kernels must be compiled for the target hardware:

1. Install required dependencies:
   ```
   pip install ninja
   ```

2. Compile the CUDA kernels:
   ```
   cd kernels
   python setup.py install
   ```

This compilation step ensures that the CUDA kernels are optimized for the specific GPU hardware being used.

Sources: [README.md:100-109]()

## Performance Impact

The CUDA optimizations in OmniServe have a significant impact on performance:

1. **Throughput Improvements**: Up to 1.2-1.4x higher throughput for Llama-3-8B and 2.4-3.5x for Qwen1.5-72B compared to TensorRT-LLM.
2. **Hardware Efficiency**: Enables L40S GPUs to match or exceed the performance of more expensive A100 GPUs, reducing infrastructure costs by up to 3x.
3. **Scalability**: Efficiently handles both large-batch and long-context inputs.

These performance improvements are achieved through the combination of algorithmic optimizations (W4A8KV4 quantization, unified sparse attention) and the CUDA optimizations described in this document.

Sources: [README.md:149-150](), [README.md:248-270](), [README.md:400-403]()

---

# Page: Quantized GEMM Operations

# Quantized GEMM Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu](kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu)
- [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h](kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h)

</details>



This page documents the implementation of 8-bit Weight, 8-bit Activation (W8A8) quantized General Matrix Multiplication (GEMM) operations in the OmniServe codebase. These operations are a critical component of the QServe quantization system that enables efficient LLM serving. For information about 4-bit quantization or other fused operations, see [Fused Quantization Operations](#3.2.2).

## Purpose and Overview

W8A8 GEMM operations provide efficient matrix multiplication for integer quantized weights and activations, significantly reducing memory bandwidth requirements and computation costs compared to floating-point operations. In OmniServe, these operations serve as the computational foundation for linear layers in quantized LLMs.

```mermaid
flowchart TD
    subgraph "QServe Component"
        direction LR
        QServePipeline["QServe Pipeline"]
        W8A8GEMM["W8A8 GEMM Operations"]
        W4A8GEMM["W4A8 GEMM Operations"]
        FusedOps["Fused Operations"]
        
        QServePipeline --> W8A8GEMM
        QServePipeline --> W4A8GEMM
        QServePipeline --> FusedOps
    end
    
    ModelLayers["Quantized LLM Layers"] --> QServePipeline
    QServePipeline --> InferenceResults["Inference Results"]
    
    subgraph "W8A8 GEMM Implementation"
        W8A8Kernel["w8a8_gemm_forward_cuda"]
        CUDAOptimizations["CUDA Optimizations"]
        TensorCores["Tensor Core Utilization"]
        
        W8A8Kernel --> CUDAOptimizations
        W8A8Kernel --> TensorCores
    end
    
    W8A8GEMM --> W8A8Kernel
```

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h:1-18](), [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:536-583]()

## Implementation Architecture

The W8A8 GEMM operation is implemented as a highly optimized CUDA kernel that performs matrix multiplication between quantized input features (activations) and quantized weights. The implementation includes special handling for quantization scales to maintain numerical precision.

```mermaid
flowchart TD
    subgraph "W8A8 GEMM Data Flow"
        direction LR
        InputFeatures["Input Features (int8)"]
        Weights["Weights (int8)"]
        WeightScales["Weight Scales (half2)"]
        ActivationScales["Activation Scales (half)"]
        GEMMKernel["GEMM Kernel Execution"]
        OutputFeatures["Output Features (half)"]
        
        InputFeatures --> GEMMKernel
        Weights --> GEMMKernel
        WeightScales --> GEMMKernel
        ActivationScales --> GEMMKernel
        GEMMKernel --> OutputFeatures
    end
    
    subgraph "GEMM Kernel Internals"
        direction TB
        GlobalToShared["Global to Shared Memory Transfer"]
        SharedToReg["Shared to Register Transfer"]
        MatrixMultiply["Matrix Multiply (MMA)"]
        ScaleResults["Scale and Convert Results"]
        
        GlobalToShared --> SharedToReg
        SharedToReg --> MatrixMultiply
        MatrixMultiply --> ScaleResults
    end
    
    GEMMKernel --> GlobalToShared
```

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:536-558]()

## Key Components

### Core Function Interface

The core interface is defined in `w8a8_gemm_forward_cuda` which takes the following parameters:

- `_in_feats`: Input features tensor (int8)
- `_kernel`: Weight tensor (int8)
- `_wscales`: Weight scales tensor (half2)
- `_ascales`: Activation scales tensor (half)
- `_out_feats`: Output features tensor (half)

This function is responsible for configuring and launching the appropriate CUDA kernel based on input dimensions.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:536-583]()

### Kernel Configuration and Launching

The implementation dynamically selects kernel configurations based on input dimensions to optimize performance:

| Input Features Size | CTA_M | CTA_N | CTA_K | WARP_M | WARP_N | WARP_K | STAGES |
|---------------------|-------|-------|-------|--------|--------|--------|--------|
| > 128               | 128   | 256   | 64    | 128    | 32     | 64     | 3      |
| ≤ 128               | 64    | 64    | 64    | 32     | 32     | 64     | 6      |

Where:
- CTA_M/N/K: Dimensions of the Cooperative Thread Array (CTA) tile
- WARP_M/N/K: Dimensions of the warp-level tile
- STAGES: Number of pipeline stages for memory loading and computation overlap

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:559-580]()

## CUDA Kernel Optimizations

### Tiled Execution Model

The GEMM kernel implements a tiled execution model to maximize data reuse in the GPU memory hierarchy:

```mermaid
flowchart TD
    subgraph "GEMM Tiled Execution"
        direction TB
        GlobalMemory["Global Memory (A, B matrices)"]
        SMem["Shared Memory Tiles"]
        Registers["Register Fragments"]
        ComputeUnits["Matrix Multiply Units"]
        
        GlobalMemory -->|"Load with cp.async"| SMem
        SMem -->|"Load with ldmatrix"| Registers
        Registers --> ComputeUnits
        ComputeUnits -->|"Accumulate"| Registers
    end
    
    subgraph "Tile Dimensions"
        direction LR
        CTATile["CTA Tile (CTA_M × CTA_N × CTA_K)"]
        WarpTile["Warp Tile (WARP_M × WARP_N × WARP_K)"]
        IntrinsicTile["MMA Intrinsic (INTRIN_M × INTRIN_N × INTRIN_K)"]
        
        CTATile --> WarpTile
        WarpTile --> IntrinsicTile
    end
```

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:19-29](), [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:272-534]()

### Memory Access Optimizations

The implementation includes several memory access optimizations:

1. **Pipelined Data Loading**: Uses CUDA's asynchronous copy (`cp.async`) when available to overlap memory transfers with computation across multiple stages.
2. **Shared Memory Layout**: Carefully designed shared memory layout with optional padding to avoid bank conflicts.
3. **Memory Swizzling**: Address shuffling to improve memory access patterns and reduce bank conflicts.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:120-232]()

### Matrix Multiplication Intrinsics

The kernel leverages CUDA's matrix multiplication assembly instructions for efficient computation:

1. **Data Loading**: Uses `ldmatrix` instructions to efficiently load data from shared memory to registers.
2. **Computation**: Uses `mma.sync.aligned.m16n8k32` instructions to perform matrix multiplication operations directly with tensor cores.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:95-117](), [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:134-150]()

## Quantization Handling

The implementation includes special handling for quantization scales:

1. Integer matrix multiplication is performed on the quantized values.
2. Results are then scaled using the weight scales and activation scales:
   ```
   output = (int_result * weight_scale * activation_scale)
   ```
3. The final output is converted to half-precision (FP16) format.

This approach maintains computational efficiency while preserving numerical accuracy.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:519-530]()

## Integration with OmniServe

The W8A8 GEMM operations are a fundamental building block for the QServe component in OmniServe. These operations enable efficient execution of LLM linear layers (which dominate computational costs) with quantized weights and activations, significantly reducing memory bandwidth requirements and accelerating inference.

```mermaid
flowchart LR
    subgraph "OmniServe Pipeline"
        direction TB
        ModelInputs["Model Inputs"]
        QuantizedWeights["Quantized Weights (W8A8)"]
        QuantizedActivations["Quantized Activations (A8)"]
        W8A8GEMM["w8a8_gemm_forward_cuda"]
        NextLayerActivations["Next Layer Activations"]
        
        ModelInputs --> QuantizedActivations
        QuantizedActivations --> W8A8GEMM
        QuantizedWeights --> W8A8GEMM
        W8A8GEMM --> NextLayerActivations
    end
    
    subgraph "W8A8 GEMM Implementation Details"
        Tensors["Input/Weight Tensors"]
        Scales["Quantization Scales"]
        CUDAKernel["CUDA Kernel"]
        OutputTensor["Output Tensor"]
        
        Tensors --> CUDAKernel
        Scales --> CUDAKernel
        CUDAKernel --> OutputTensor
    end
    
    W8A8GEMM --> Tensors
```

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h:1-18](), [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:536-583]()

---

# Page: Fused Quantization Operations

# Fused Quantization Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/csrc/fused.cpp](kernels/csrc/fused.cpp)

</details>



## Purpose and Scope

This document details the fused quantization operations implemented in OmniServe's CUDA kernel optimizations. These operations are critical components of the W4A8KV4 quantization system in QServe, combining multiple computational steps into single operations to reduce memory bandwidth and improve performance. For information about the overall QServe quantization system, see [QServe System](#2.1). For details about the implementation of optimized GEMM operations, see [Quantized GEMM Operations](#3.2.1).

## Overview of Fused Operations

Fused operations combine multiple computational steps into single, optimized CUDA kernels to minimize memory transfers and improve computational efficiency. OmniServe implements several fused operations specifically for quantization and dequantization processes.

```mermaid
flowchart LR
    subgraph "Conventional Approach"
        A1["Quantize"] --> B1["Store to Memory"]
        B1 --> C1["Load from Memory"]
        C1 --> D1["Matrix Operation"]
        D1 --> E1["Store Result to Memory"]
        E1 --> F1["Load from Memory"]
        F1 --> G1["Dequantize"]
    end
    
    subgraph "Fused Operations Approach"
        A2["Fused Quantize"] --> B2["Matrix Operation"]
        B2 --> C2["Fused Dequantize"]
    end
```

Sources: [kernels/csrc/fused.cpp:1-76]()

## Implemented Fused Operations

OmniServe implements four primary fused operations to accelerate quantized inference:

1. **Dequantization with Residual Addition** (`invoke_dequant_add_residual`)
2. **Standalone Dequantization** (`invoke_dequant`)
3. **Standalone Quantization** (`invoke_quant`)
4. **Quantization with Sum Calculation** (`invoke_quant_fuse_sum`)

Each operation has variants that support either uniform scaling (single scale value) or per-token scaling (tensor of scale values).

```mermaid
classDiagram
    class "FusedQuantOperations" {
        invoke_dequant_add_residual(out, input, residual, scale)
        invoke_dequant(out, input, scale)
        invoke_quant(out, input, scale)
        invoke_quant_fuse_sum(out, input, input_sum, scale)
    }
    
    class "ScaleTypes" {
        Uniform: at::Half
        Per-token: torch::Tensor
    }
    
    "FusedQuantOperations" --> "ScaleTypes": supports
```

Sources: [kernels/csrc/fused.cpp:17-49]()

## Operation Details

### Dequantization with Residual Addition

This operation converts quantized values back to their original precision and simultaneously adds a residual connection, which is common in transformer architectures.

```mermaid
flowchart LR
    A["Quantized Input"] --> B["Dequantization"]
    C["Residual"] --> D["Addition"]
    B --> D
    D --> E["Output"]
```

**Function Signatures:**
- `invoke_dequant_add_residual(out, input, residual, scale)` - Using uniform scaling
- `invoke_dequant_add_residual(out, input, residual, scale)` - Using per-token scaling

Sources: [kernels/csrc/fused.cpp:17-27]()

### Standalone Dequantization

Converts quantized values back to their original precision without any additional operations.

```mermaid
flowchart LR
    A["Quantized Input"] --> B["Dequantization"]
    B --> C["Dequantized Output"]
```

**Function Signature:**
- `invoke_dequant(out, input, scale)`

Sources: [kernels/csrc/fused.cpp:29-31]()

### Standalone Quantization

Converts full-precision values to their quantized representation.

```mermaid
flowchart LR
    A["Full-precision Input"] --> B["Quantization"]
    B --> C["Quantized Output"]
```

**Function Signatures:**
- `invoke_quant(out, input, scale)` - Using uniform scaling
- `invoke_quant(out, input, scale)` - Using per-token scaling

Sources: [kernels/csrc/fused.cpp:33-39]()

### Quantization with Sum Calculation

This operation performs quantization while simultaneously calculating the sum of the input values, which can be useful for normalization or other statistical operations.

```mermaid
flowchart LR
    A["Full-precision Input"] --> B["Quantization"]
    A --> C["Sum Calculation"]
    B --> D["Quantized Output"]
    C --> E["Input Sum"]
```

**Function Signatures:**
- `invoke_quant_fuse_sum(out, input, input_sum, scale)` - Using uniform scaling
- `invoke_quant_fuse_sum(out, input, input_sum, scale)` - Using per-token scaling

Sources: [kernels/csrc/fused.cpp:41-49]()

## Integration with OmniServe Architecture

These fused operations are integral to the QServe component of OmniServe, which focuses on W4A8KV4 quantization. The operations are exposed to Python through a PyBind11 module to enable seamless integration with the higher-level PyTorch-based implementation.

```mermaid
flowchart TB
    subgraph "OmniServe Architecture"
        A["PyTorch LLM Model"] --> B["QServe Quantization"]
        B --> C["Optimized CUDA Kernels"]
        C --> D["Fused Quantization Operations"]
        D --> E["Quantized GEMM Operations"]
    end
    
    subgraph "Python Interface"
        F["PyBind11 Module"] --> G["invoke_dequant_add_residual()"]
        F --> H["invoke_dequant()"]
        F --> I["invoke_quant()"]
        F --> J["invoke_quant_fuse_sum()"]
    end
    
    D <--> F
```

Sources: [kernels/csrc/fused.cpp:52-76]()

## Performance Benefits

The fused operations provide several key performance benefits:

| Operation | Memory Transfers (Conventional) | Memory Transfers (Fused) | Performance Gain |
|-----------|--------------------------------|-------------------------|-----------------|
| Dequantization + Residual | 3 transfers (load quant, load residual, store result) | 2 transfers (load inputs, store result) | Reduced memory bandwidth |
| Quantization with Sum | 2 operations (quantize, compute sum) | 1 operation (fused) | Reduced compute time |

Fusing operations minimizes data movement between GPU memory and computing units, which is particularly valuable for memory-bound operations in LLM inference. These optimizations contribute to OmniServe's ability to achieve efficient inference on more cost-effective hardware.

## Implementation Notes

The implementation is based on techniques from vLLM-SmoothQuant and TensorRT-LLM, but with modifications by OmniServe authors to support their W4A8KV4 quantization scheme. The operations are implemented in CUDA C++ and exposed to Python through PyBind11.

Each operation supports tensor shapes with arbitrary leading dimensions, with the last dimension expected to be the hidden size. This flexibility allows the operations to work efficiently with various batch sizes and sequence lengths.

Sources: [kernels/csrc/fused.cpp:1-13]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This guide provides comprehensive instructions for setting up and using OmniServe, a unified and efficient inference engine for large language models. OmniServe integrates QServe (efficient quantization) and LServe (unified sparse attention) to deliver optimal performance for both regular and long-context LLM serving. For details about the technical architecture, see [Architecture](#2).

## Installation

OmniServe requires proper environment setup with specific dependencies to achieve optimal performance. Follow these steps to install OmniServe:

### Environment Setup

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Conda Environment"]
    B --> C["Install Dependencies"]
    C --> D1["Install FlashAttention-2"]
    C --> D2["Install Block-Sparse-Attention"]
    D1 --> E["Compile CUDA Kernels"]
    D2 --> E
    E --> F["Installation Complete"]
```

1. Clone the repository and navigate to the folder:
   ```bash
   git clone https://github.com/mit-han-lab/OmniServe
   cd OmniServe
   ```

2. Create and activate a conda environment:
   ```bash
   conda create -n OmniServe python=3.10 -y
   conda activate OmniServe
   pip install --upgrade pip  # enable PEP 660 support
   
   # Optional: install CUDA toolkit if not using built-in nvcc
   conda install -c nvidia cuda-toolkit -y
   
   # Install OmniServe package
   pip install -e .
   ```

3. Install FlashAttention-2:
   ```bash
   pip install flash-attn --no-build-isolation
   ```
   
   Verify installation by running `import flash_attn` in Python. If installation fails, download pre-built wheels from [the FlashAttention-2 releases page](https://github.com/Dao-AILab/flash-attention/releases/tag/v2.5.8).

4. Install Block-Sparse-Attention:
   
   Use pre-built wheels from [the Block-Sparse-Attention releases page](https://github.com/mit-han-lab/Block-Sparse-Attention/releases) or build from source:
   ```bash
   git clone https://github.com/mit-han-lab/Block-Sparse-Attention.git --recursive
   cd Block-Sparse-Attention
   pip install packaging ninja
   python setup.py install
   ```
   
   Verify installation by running `import block_sparse_attn` in Python.

5. Compile CUDA kernels for OmniServe:
   ```bash
   cd OmniServe  # Return to OmniServe directory
   pip install ninja  # If not already installed
   cd kernels
   python setup.py install
   ```

Sources: [README.md:43-111]()

## Model Zoo

OmniServe provides pre-quantized models ready for efficient inference. These models are optimized with QServe's W4A8KV4 quantization technique.

### Downloading Pre-quantized Models

To use OmniServe's model zoo, ensure you have `git-lfs` installed, then download your desired model. For example:

```bash
mkdir -p qserve_checkpoints && cd qserve_checkpoints
git clone https://huggingface.co/mit-han-lab/Llama-3-8B-Instruct-QServe
```

### Supported Models

The following models are available in the OmniServe model zoo:

| Models | W4A8-per-channel | W4A8-g128 |
|--------|------------------|-----------|
| Llama3 | ✅ 8B/70B | ✅ 8B/70B |
| Llama3-Instruct | ✅ 8B/70B | ✅ 8B/70B |
| Llama2 | ✅ 7B/13B/70B | ✅ 7B/13B/70B |
| Vicuna | ✅ 7B/13B/30B | ✅ 7B/13B/30B |
| Mistral | ✅ 7B | ✅ 7B |
| Yi | ✅ 34B | ✅ 34B |
| Qwen | ✅ 72B | ✅ 72B |

For high-end GPUs like A100, use W4A8-per-channel models. For inference-optimized GPUs like L40S, use W4A8-g128 models.

### Creating Custom Quantized Models

If you want to create your own quantized model:

1. Use [DeepCompressor Library](https://github.com/mit-han-lab/deepcompressor/tree/lmquant-v0.0.0-deprecated) to run QoQ quantization and generate fake-quantized models
2. Convert the fake-quantized model to OmniServe format:
   ```bash
   python checkpoint_converter.py --model-path <hf-model-path> --quant-path <fake-quant-model-path> --group-size -1 --device cpu
   ```

Sources: [README.md:113-144]()

## Running Inference

OmniServe supports multiple inference modes including offline benchmarking and online batched generation. The system architecture for inference is shown below:

```mermaid
flowchart LR
    A["Input Sequences"] --> B["OmniServe Engine"]
    
    subgraph OmniServe["OmniServe Engine"]
        direction TB
        C1["QServe Component\n(W4A8KV4 Quantization)"] --- D["Inference Core"]
        C2["LServe Component\n(Unified Sparse Attention)"] --- D
    end
    
    B --> E1["Offline Batch Inference"]
    B --> E2["Online Batched Generation\n(In-Flight Batching)"]
    B --> E3["Long-Context Processing"]
```

### Common Parameters

OmniServe provides a unified interface with configurable parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model` | Path to model configs | - |
| `--quant-path` | Path to quantized checkpoints | - |
| `--precision` | Precision for GEMM operations | `w4a8kv4` |
| `--group-size` | Group size for weight quantization (-1 for per-channel) | `-1` |
| `--max-num-batched-tokens` | Maximum tokens per iteration | `262144` |
| `--max-num-seqs` | Maximum sequences per iteration | `256` |
| `--ifb-mode` | Enable in-flight batching | `False` |
| `--benchmarking` | Enable speed profiling | `False` |

Environment variables:
- `GLOBAL_BATCH_SIZE`: Batch size for offline benchmarking
- `NUM_GPU_PAGE_BLOCKS`: Number of GPU page blocks to allocate

### QServe Inference

#### Offline Benchmarking

For speed benchmarking with fixed context length (1024) and generation length (512):

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-QServe

GLOBAL_BATCH_SIZE=128 \
python qserve_benchmark.py \
  --model $MODEL_PATH \
  --benchmarking \
  --precision w4a8kv4 \
  --group-size -1
```

For larger batch sizes:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-QServe

GLOBAL_BATCH_SIZE=256 \
NUM_GPU_PAGE_BLOCKS=6400 \
python qserve_benchmark.py \
  --model $MODEL_PATH \
  --benchmarking \
  --precision w4a8kv4 \
  --group-size -1
```

#### Online Batched Generation

For in-flight batching with paged attention:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-Instruct-QServe

python qserve_e2e_generation.py \
  --model $MODEL_PATH \
  --ifb-mode \
  --precision w4a8kv4 \
  --quant-path $MODEL_PATH \
  --group-size -1
```

This demonstration samples conversations from the WildChat dataset and processes them efficiently through in-flight batching.

Sources: [README.md:172-202]()

### LServe Inference

LServe accelerates long-context processing using unified sparse attention techniques.

#### End-to-End Generation

For a demonstration of LServe's capabilities:

```bash
bash scripts/lserve_e2e.sh
```

This script simulates a Needle-in-a-Haystack task with the expected output being "eating a sandwich and sitting in Dolores Park on a sunny day."

```mermaid
flowchart TD
    A["Input Document"] --> B["LServe Sparse Processing"]
    
    subgraph LServe["LServe Processing Pipeline"]
        direction LR
        C1["Static Sparsity\n(Prefill Stage)"] --> D["Unified Sparse Attention"]
        C2["Dynamic Sparsity\n(Decode Stage)"] --> D
        D --> E1["Streaming Attention Heads\n(50% of heads)"]
        D --> E2["Hierarchical KV Cache"]
        E2 --> E3["Dynamic KV Page Pruning"]
    end
    
    B --> F["Generated Output"]
```

#### Performance Benchmarking

For performance evaluation with default settings:

```bash
bash scripts/lserve_benchmark/launch.sh
```

For custom benchmark configurations:

```bash
bash scripts/lserve_benchmark/benchmark.sh \
    $model_path $attn_path \
    $batch_size $prefill_len $decode_len \
    $precision $kv_quant_granularity \
    $static_sparsity $sparse_prefill_mode \
    $sparse_decode_mode $dynamic_attn_budget $dynamic_select_interval $sub_chunk_per_block \
    $gpu_id
```

Sources: [README.md:318-346]()

## Benchmarking

OmniServe provides comprehensive benchmarking tools to evaluate both performance and accuracy of your models.

### Performance Benchmarking

For QServe performance benchmarking, use:

```bash
./scripts/qserve_benchmark/benchmark_a100.sh  # For A100 GPUs
./scripts/qserve_benchmark/benchmark_l40s.sh  # For L40S GPUs
```

For LServe performance benchmarking, use:

```bash
bash scripts/lserve_benchmark/launch.sh
```

### Accuracy Evaluation

To evaluate LServe's accuracy on long-context tasks:

1. Needle-in-a-Haystack evaluation:
   ```bash
   bash eval/scripts/needle/submit_niah.sh
   ```
   Results will be updated in `eval/needle/img`.

2. LongBench evaluation:
   ```bash
   bash eval/scripts/LongBench/submit_longbench.sh
   ```
   Results can be found in `eval/LongBench/pred`.

For parallel evaluation across multiple GPUs/nodes, use the slurm scripts in `eval/scripts`.

Sources: [README.md:347-364]()

## Troubleshooting

### Common Installation Issues

1. **FlashAttention-2 Installation Failures:**
   - Make sure your PyTorch version exactly matches the one in the wheel filename
   - Try both `cxx11abiTRUE` and `cxx11abiFALSE` wheels if one doesn't work
   - Minor CUDA version mismatches (e.g., 12.1 vs 12.2) usually don't cause issues

2. **Block-Sparse-Attention Installation Failures:**
   - Follow the same version matching guidelines as with FlashAttention-2
   - Check that recursive cloning included all necessary submodules

3. **Memory Issues During Inference:**
   - Adjust `NUM_GPU_PAGE_BLOCKS` to a larger value if you observe low GPU memory utilization
   - Reduce batch size if you encounter out-of-memory errors

Sources: [README.md:66-92]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides detailed instructions for installing OmniServe, a unified and efficient inference engine for large-scale LLM serving. The guide covers setting up the necessary environment, installing dependencies, compiling CUDA kernels, and preparing for model downloads. For information on using OmniServe after installation, see [Running Inference](#4.3) and [Benchmarking](#4.4).

## Prerequisites

Before installing OmniServe, ensure your system meets the following requirements:

- **CUDA-enabled GPU**: OmniServe is optimized for NVIDIA GPUs such as A100 and L40S
- **CUDA Toolkit**: Version 11.8 or later (12.x recommended)
- **Python**: Version 3.10 recommended
- **Git**: For cloning the repository
- **Git LFS** (optional): Required only if you want to download models from the OmniServe Model Zoo

## Installation Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Conda Environment"]
    B --> C["Install OmniServe Package"]
    C --> D["Install Flash Attention"]
    C --> E["Install Block-Sparse-Attention"]
    D --> F["Compile CUDA Kernels"]
    E --> F
    F --> G["Install Git LFS (Optional)"]
    G --> H["Download Models (Optional)"]
```

Sources: [README.md:43-111]()

## Step-by-Step Installation

### 1. Clone the Repository

Start by cloning the OmniServe repository and navigating to the project directory:

```bash
git clone https://github.com/mit-han-lab/OmniServe
cd OmniServe
```

Sources: [README.md:45-49]()

### 2. Set Up Environment

Create and activate a dedicated Conda environment for OmniServe:

```bash
conda create -n OmniServe python=3.10 -y
conda activate OmniServe
pip install --upgrade pip  # enable PEP 660 support
```

Optionally, install CUDA Toolkit through Conda if you don't have it installed already:

```bash
conda install -c nvidia cuda-toolkit -y
```

Sources: [README.md:57-62]()

### 3. Install OmniServe and Dependencies

Install the OmniServe package in development mode and FlashAttention-2:

```bash
pip install -e .
pip install flash-attn --no-build-isolation
```

After installation, verify that FlashAttention-2 is installed correctly by running:

```python
import flash_attn
```

If the import fails, download pre-built wheels from the [FlashAttention-2 releases page](https://github.com/Dao-AILab/flash-attention/releases/tag/v2.5.8).

**Important notes for FlashAttention-2 installation:**
- PyTorch version must exactly match the version specified in the wheel filename
- Try both `cxx11abiTRUE` and `cxx11abiFALSE` wheels if one doesn't work
- Minor CUDA version mismatches (e.g., 12.1 vs 12.2) are usually acceptable

Sources: [README.md:64-73](), [pyproject.toml:1-34]()

### 4. Install Block-Sparse-Attention

Block-Sparse-Attention is required for sparse prefilling in LServe. You can install it using pre-built wheels or build from source.

#### Option 1: Install using pre-built wheels

Download the appropriate wheel from the [Block-Sparse-Attention releases page](https://github.com/mit-han-lab/Block-Sparse-Attention/releases) and install it with pip:

```bash
pip install <downloaded-wheel-file>
```

Verify the installation by running:

```python
import block_sparse_attn
```

The same version compatibility notes for FlashAttention-2 apply here as well.

#### Option 2: Build from source

```bash
git clone https://github.com/mit-han-lab/Block-Sparse-Attention.git --recursive
cd Block-Sparse-Attention
pip install packaging
pip install ninja
python setup.py install
```

Sources: [README.md:75-92]()

### 5. Compile CUDA Kernels

Return to the OmniServe directory and compile the custom CUDA kernels:

```bash
cd OmniServe  # If you're not already in the OmniServe directory
pip install ninja  # Install ninja if not already
cd kernels
python setup.py install
```

Sources: [README.md:100-109]()

### 6. Install Git LFS (Optional)

If you plan to download models from the OmniServe Model Zoo, make sure Git LFS is installed on your system:

```bash
# On Debian/Ubuntu
apt-get install git-lfs

# On macOS with Homebrew
brew install git-lfs

# On CentOS/RHEL
yum install git-lfs

# Initialize Git LFS
git lfs install
```

Sources: [README.md:111-113]()

## System Architecture and Dependencies

The following diagram illustrates how OmniServe components interact with external dependencies after installation:

```mermaid
flowchart TD
    subgraph "OmniServe System"
        direction TB
        QServe["QServe Module\n(W4A8KV4 Quantization)"]
        LServe["LServe Module\n(Unified Sparse Attention)"]
        CoreEngine["Inference Engine Core"]
        CustomKernels["CUDA Kernels\n(kernel module)"]
        
        QServe --> CoreEngine
        LServe --> CoreEngine
        CoreEngine --> CustomKernels
    end
    
    subgraph "External Dependencies"
        PyTorch["PyTorch 2.2.0"]
        FlashAttn["FlashAttention-2"]
        BlockSparse["Block-Sparse-Attention"]
        Transformers["Transformers 4.37.2"]
        CUDA["CUDA Toolkit"]
    end
    
    PyTorch --> CoreEngine
    FlashAttn --> LServe
    BlockSparse --> LServe
    Transformers --> CoreEngine
    CUDA --> CustomKernels
```

Sources: [README.md:13-16](), [pyproject.toml:15-28]()

## Dependency Details

OmniServe has the following key dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| PyTorch | 2.2.0 | Base deep learning framework |
| Transformers | 4.37.2 | Hugging Face model support |
| NumPy | 1.26.0 | Numerical computations |
| FlashAttention-2 | Latest | Efficient attention implementation |
| Block-Sparse-Attention | Latest | Sparse attention implementation |
| CUDA Toolkit | 11.8+ | GPU acceleration |

Sources: [pyproject.toml:15-28]()

## Troubleshooting

### FlashAttention Installation Issues

If you encounter problems installing FlashAttention-2:

1. Verify your PyTorch version matches exactly with the pre-built wheel version
2. Try both `cxx11abiTRUE` and `cxx11abiFALSE` versions
3. Check CUDA compatibility (minor version differences usually don't matter)
4. Ensure you have the CUDA toolkit installed and accessible

### Block-Sparse-Attention Installation Issues

Similar considerations apply to Block-Sparse-Attention installation:

1. Verify PyTorch version compatibility
2. Try alternative ABI versions if needed
3. When building from source, ensure all recursive submodules are properly cloned

### CUDA Kernel Compilation Issues

If you encounter errors compiling the CUDA kernels:

1. Verify CUDA toolkit is properly installed and in your PATH
2. Ensure the correct CUDA version is being used (OmniServe is tested with CUDA 11.8 and later)
3. Make sure you have the necessary build tools installed (including ninja)

Sources: [README.md:69-73](), [README.md:77-82]()

## Next Steps

After completing the installation, you can:

1. Download pre-quantized models as described in [Model Zoo](#4.2)
2. Run inference using the instructions in [Running Inference](#4.3)
3. Benchmark OmniServe's performance following the guide in [Benchmarking](#4.4)

Sources: [README.md:113-136]()

---

# Page: Model Zoo

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This documentation covers the OmniServe Model Zoo, a collection of pre-quantized large language models (LLMs) optimized for efficient inference with the OmniServe framework. The Model Zoo provides ready-to-use model checkpoints that leverage the W4A8KV4 quantization scheme and other optimizations to enable high-throughput, low-latency inference across different hardware platforms.

For details on how to run inference with these models, see [Running Inference](#4.3). For information about benchmarking model performance, see [Benchmarking](#4.4).

## Overview of the OmniServe Model Zoo

The OmniServe Model Zoo contains pre-quantized models that have been optimized using OmniServe's quantization techniques. These models are specifically designed to work with the OmniServe inference engine, enabling efficient serving of LLMs in production environments.

```mermaid
flowchart TB
    subgraph "OmniServe Model Zoo"
        direction LR
        subgraph "Quantization Types"
            W4A8PC["W4A8 per-channel"]
            W4A8G128["W4A8 group size 128<br>(g128)"]
        end
        
        subgraph "Model Families"
            Llama3["Llama-3<br>8B/70B"]
            Llama3I["Llama-3-Instruct<br>8B/70B"]
            Llama2["Llama-2<br>7B/13B/70B"]
            Vicuna["Vicuna<br>7B/13B/30B"]
            Mistral["Mistral<br>7B"]
            Yi["Yi<br>34B"]
            Qwen["Qwen<br>72B"]
        end
    end
    
    User(["User"]) --"Downloads via<br>git-lfs"--> OmniServeMZ["OmniServe Model Zoo"]
    
    OmniServeMZ --"Feeds into"--> InferenceEngine["OmniServe<br>Inference Engine"]
    
    InferenceEngine --"Enables"--> UseCases["Use Cases:<br>- Offline Batch Inference<br>- Online Generation<br>- Long-Context Processing"]
```

Sources: [README.md:113-136]()

## Supported Models and Quantization Formats

The Model Zoo supports multiple model architectures, with two primary quantization formats:

1. **W4A8-per-channel**: 4-bit weights, 8-bit activations with per-channel quantization (recommended for high-end datacenter GPUs like A100)
2. **W4A8-g128**: 4-bit weights, 8-bit activations with group size 128 quantization (recommended for inference-optimized GPUs like L40S)

Both formats also support 4-bit KV cache (KV4) to further optimize memory usage and performance.

### Available Model Checkpoints

The following table shows the currently available pre-quantized models in the OmniServe Model Zoo:

| Model Family | W4A8-per-channel | W4A8-g128 |
|--------------|------------------|-----------|
| Llama3 | 8B, 70B | 8B, 70B |
| Llama3-Instruct | 8B, 70B | 8B, 70B |
| Llama2 | 7B, 13B, 70B | 7B, 13B, 70B |
| Vicuna | 7B, 13B, 30B | 7B, 13B, 30B |
| Mistral | 7B | 7B |
| Yi | 34B | 34B |
| Qwen | 72B | 72B |

Sources: [README.md:125-133]()

## Downloading Model Checkpoints

The OmniServe Model Zoo uses Git LFS (Large File Storage) to efficiently manage and distribute large model checkpoints. Follow these steps to download a model:

1. Ensure that Git LFS is installed on your system
2. Create a directory for storing the checkpoints
3. Clone the specific model repository from Hugging Face

Example for downloading Llama-3-8B-Instruct:

```bash
# Create directory for checkpoints
mkdir -p qserve_checkpoints && cd qserve_checkpoints

# Clone the specific model repository
git clone https://huggingface.co/mit-han-lab/Llama-3-8B-Instruct-QServe
```

Sources: [README.md:115-121]()

## Model Selection Guide

```mermaid
flowchart TD
    Start["Select a Model"]
    GPU{"What type of GPU?"}
    Start --> GPU
    
    GPU -- "High-end datacenter<br>(A100, H100, etc.)" --> PC["Use W4A8-per-channel variant"]
    GPU -- "Inference-optimized<br>(L40S, L4, etc.)" --> G128["Use W4A8-g128 variant"]
    
    PC --> ModelSize{"Model size requirements?"}
    G128 --> ModelSize
    
    ModelSize -- "7-8B parameters" --> SmallModel["Options:<br>- Llama-3-8B<br>- Llama-2-7B<br>- Vicuna-7B<br>- Mistral-7B"]
    ModelSize -- "13-34B parameters" --> MediumModel["Options:<br>- Llama-2-13B<br>- Vicuna-13B<br>- Yi-34B"]
    ModelSize -- "70B+ parameters" --> LargeModel["Options:<br>- Llama-3-70B<br>- Llama-2-70B<br>- Qwen-72B"]
    
    SmallModel --> UseCase{"Use case?"}
    MediumModel --> UseCase
    LargeModel --> UseCase
    
    UseCase -- "Instruction following" --> InstructModel["Choose Instruct variant<br>(e.g., Llama-3-Instruct)"]
    UseCase -- "Base LLM capabilities" --> BaseModel["Choose base variant<br>(e.g., Llama-3)"]
```

Sources: [README.md:135-136]()

### GPU-Specific Recommendations

- **For A100 and similar high-end datacenter GPUs**: Use models with W4A8-per-channel quantization for optimal performance and accuracy
- **For L40S and inference-optimized GPUs**: Use models with W4A8-g128 quantization to balance performance and efficiency

The W4A8-g128 models on L40S GPUs can achieve comparable or even higher throughput than unquantized models on A100 GPUs, potentially reducing deployment costs by up to 3x.

Sources: [README.md:135-136]()

## Custom Checkpoint Generation

For users who want to create their own quantized checkpoints or quantize additional models, OmniServe provides a workflow that combines:

1. The DeepCompressor Library for initial quantization
2. A checkpoint converter script to prepare the model for OmniServe

```mermaid
flowchart LR
    subgraph "Checkpoint Generation Workflow"
        direction TB
        HF["Original HuggingFace<br>Model"]
        DC["DeepCompressor<br>(QoQ Quantization)"]
        FQ["Fake-Quantized<br>Model"]
        CC["Checkpoint Converter<br>(checkpoint_converter.py)"]
        QM["OmniServe Compatible<br>Quantized Model"]
        
        HF --> DC
        DC --> FQ
        FQ --> CC
        CC --> QM
    end
    
    QM --> ModelZoo["OmniServe<br>Model Zoo"]
    ModelZoo --> OmniServe["OmniServe<br>Inference Engine"]
```

Sources: [README.md:137-143]()

### Using the Checkpoint Converter

To convert a fake-quantized model generated by DeepCompressor to the OmniServe format:

```bash
python checkpoint_converter.py --model-path <hf-model-path> --quant-path <fake-quant-model-path> --group-size -1 --device cpu
```

Where:
- `<hf-model-path>` is the path to the original Hugging Face model
- `<fake-quant-model-path>` is the directory containing the fake-quantized model from DeepCompressor
- `--group-size -1` indicates per-channel quantization (use `--group-size 128` for group quantization)

OmniServe also provides a helper script `scripts/ckpt_converter/convert.sh` to streamline this process.

Sources: [README.md:139-143]()

## Performance Characteristics

The pre-quantized models in the OmniServe Model Zoo deliver significant performance improvements compared to their full-precision counterparts while maintaining acceptable accuracy.

### Throughput Comparison

On inference-optimized GPUs like L40S, OmniServe's quantized models show impressive throughput improvements:

- **Llama-3-8B**: 1.39x higher throughput vs. TensorRT-LLM
- **Mistral-7B**: 1.47x higher throughput vs. TensorRT-LLM
- **Llama-2-13B**: 3.02x higher throughput vs. TensorRT-LLM
- **Qwen-72B**: 3.47x higher throughput vs. TensorRT-LLM

On datacenter GPUs like A100, the improvements are also substantial:

- **Llama-3-8B**: 1.20x higher throughput vs. TensorRT-LLM
- **Llama-2-7B**: 1.25x higher throughput vs. TensorRT-LLM
- **Yi-34B**: 1.23x higher throughput vs. TensorRT-LLM
- **Qwen-72B**: 2.38x higher throughput vs. TensorRT-LLM

Sources: [README.md:246-281]()

### Accuracy Metrics

The W4A8KV4 quantization used in OmniServe models maintains good accuracy levels. For example, on the WikiText2 perplexity benchmark (lower is better):

| Model | FP16 | QoQ W4A8KV4 | QoQ W4A8KV4 g128 |
|-------|------|-------------|-----------------|
| Llama-3 8B | 6.14 | 6.89 | 6.76 |
| Llama-2 7B | 5.47 | 5.75 | 5.70 |
| Llama-2 13B | 4.88 | 5.12 | 5.08 |
| Mistral 7B | 5.25 | 5.45 | 5.42 |
| Yi 34B | 4.60 | 4.74 | 4.76 |

These figures demonstrate that OmniServe's quantized models maintain competitive accuracy while delivering substantially improved throughput.

Sources: [README.md:286-301]()

## Relationship to OmniServe Components

```mermaid
flowchart TD
    subgraph "OmniServe Framework"
        ModelZoo["OmniServe Model Zoo<br>(Pre-quantized LLMs)"]
        
        subgraph "Core Components"
            QServe["QServe<br>W4A8KV4 Quantization Module"]
            LServe["LServe<br>Unified Sparse Attention Module"]
            Engine["Inference Engine"]
        end
        
        ModelZoo --> QServe
        ModelZoo --> Engine
        QServe --> Engine
        LServe --> Engine
    end
    
    Users["End Users"] --> ModelZoo
    DeepCompressor["DeepCompressor Library<br>(Quantization)"] --> ModelZoo
    Engine --> Applications["Applications:<br>- Text Generation<br>- Chatbots<br>- Content Creation"]
```

Sources: [README.md:15-16]()

The OmniServe Model Zoo provides the pre-quantized models that serve as input to the OmniServe inference pipeline. These models are optimized using techniques from both QServe (for efficient quantization) and LServe (for efficient long-context processing), resulting in significantly improved performance for LLM serving.

When using a model from the Model Zoo, the OmniServe framework automatically applies the appropriate optimizations based on the model's quantization format, ensuring optimal performance across different hardware configurations.

---

# Page: Running Inference

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how to run inference with OmniServe, a unified LLM inference engine that integrates QServe (W4A8KV4 quantization) and LServe (unified sparse attention). The page covers different inference modes, including offline batch inference, online batched generation with in-flight batching, and long-context processing. For installation instructions, see [Installation](#4.1), and for information about available pre-quantized models, see [Model Zoo](#4.2).

## Inference Modes Overview

OmniServe supports three primary inference modes, each optimized for different use cases:

```mermaid
flowchart LR
    subgraph "OmniServe Inference Modes"
        direction TB
        OfflineMode["Offline Batch Inference"]
        OnlineMode["Online Batched Generation\nwith In-Flight Batching"]
        LongContextMode["Long-Context Processing"]
    end
    
    Models[/"OmniServe Models"/] --> OmniServe
    
    subgraph "OmniServe"
        direction TB
        QServe["QServe\nW4A8KV4 Quantization"]
        LServe["LServe\nUnified Sparse Attention"]
    end
    
    OmniServe --> OfflineMode
    OmniServe --> OnlineMode
    OmniServe --> LongContextMode
    
    OfflineMode --> BenchmarkingUse["Performance Benchmarking"]
    OnlineMode --> ProductionUse["Production Deployment"]
    LongContextMode --> LongContextUse["Long Document Processing"]
```

Sources: [README.md:147-153]()

## Running QServe Inference

QServe provides efficient inference with W4A8KV4 quantization (4-bit weights, 8-bit activations, and 4-bit KV cache). It supports both offline benchmarking and online generation with in-flight batching.

### QServe Offline Benchmarking

Offline benchmarking is useful for measuring maximum throughput and comparing different configurations with fixed context and generation lengths.

```mermaid
flowchart TD
    subgraph "QServe Offline Benchmarking Flow"
        direction LR
        LoadModel["Load Quantized Model"]
        SetBatch["Set Batch Size"]
        AllocateMemory["Allocate KV Cache"]
        RunPrefill["Prefill Stage"]
        RunDecode["Decode Stage"]
        MeasurePerf["Measure Performance"]
    end
    
    ModelZoo["QServe Model Zoo\n- Llama3\n- Llama2\n- Vicuna\n- Mistral\n- Yi\n- Qwen"] --> LoadModel
    
    LoadModel --> SetBatch
    SetBatch --> AllocateMemory
    AllocateMemory --> RunPrefill
    RunPrefill --> RunDecode
    RunDecode --> MeasurePerf
    
    EnvVars["Environment Variables\nGLOBAL_BATCH_SIZE\nNUM_GPU_PAGE_BLOCKS"] --> SetBatch
    EnvVars --> AllocateMemory
```

Sources: [README.md:174-200]()

To run QServe offline benchmarking:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-QServe
GLOBAL_BATCH_SIZE=128 \
python qserve_benchmark.py \
  --model $MODEL_PATH \
  --benchmarking \
  --precision w4a8kv4 \
  --group-size -1
```

For larger batch sizes, you may need to increase the number of GPU page blocks:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-QServe
GLOBAL_BATCH_SIZE=256 \
NUM_GPU_PAGE_BLOCKS=6400 \
python qserve_benchmark.py \
  --model $MODEL_PATH \
  --benchmarking \
  --precision w4a8kv4 \
  --group-size -1
```

Sources: [README.md:174-200]()

### QServe Online Generation with In-Flight Batching

For real-world applications, the in-flight batching mode allows efficient processing of inputs that arrive asynchronously. This mode supports paged attention and dynamic batching for higher throughput.

```mermaid
flowchart LR
    subgraph "QServe In-Flight Batching Flow"
        direction TB
        LoadModel["Load Quantized Model"]
        IncomingRequests["Incoming Requests"]
        Scheduler["Request Scheduler"]
        
        subgraph "Processing Loop"
            direction TB
            BatchPrefill["Batch Prefill"]
            PagedKVCache["Paged KV Cache"]
            BatchDecode["Batch Decode"]
            OutputTokens["Output Tokens"]
        end
    end
    
    LoadModel --> Scheduler
    IncomingRequests --> Scheduler
    Scheduler --> BatchPrefill
    BatchPrefill --> PagedKVCache
    PagedKVCache --> BatchDecode
    BatchDecode --> OutputTokens
    OutputTokens --"Not EOS"--> BatchDecode
    OutputTokens --"EOS"--> Scheduler
```

Sources: [README.md:202-213]()

To run QServe online generation with in-flight batching:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-Instruct-QServe
python qserve_e2e_generation.py \
  --model $MODEL_PATH \
  --ifb-mode \
  --precision w4a8kv4 \
  --quant-path $MODEL_PATH \
  --group-size -1
```

This command will randomly sample conversations from the WildChat dataset and process them efficiently through in-flight batching.

Sources: [README.md:202-213]()

### QServe Key Parameters

QServe offers a range of parameters to fine-tune inference behavior:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `--model` | Path to the model config directory | - | Can be the same as `--quant-path` if using the QServe model zoo |
| `--quant-path` | Path to quantized model checkpoints | - | - |
| `--precision` | GEMM precision in QServe | `w4a8kv4` | Options: `w4a8kv4`, `w4a8kv8`, `w4a8` (same as `w4a8kv8`), `w8a8kv4`, `w8a8kv8`, `w8a8` (same as `w8a8kv8`) |
| `--group-size` | Group size for weight quantization | -1 | -1 for per-channel quantization, 128 for group quantization |
| `--max-num-batched-tokens` | Maximum number of batched tokens per iteration | 262144 | - |
| `--max-num-seqs` | Maximum number of sequences per iteration | 256 | Increase for larger batch sizes |
| `--ifb-mode` | Enable in-flight batching mode | - | Recommended for end-to-end generation |
| `--benchmarking` | Enable speed profiling mode | - | Settings aligned with TensorRT-LLM |

Sources: [README.md:215-231]()

### QServe Environment Variables

Key environment variables that affect QServe inference:

| Variable | Description | Notes |
|----------|-------------|-------|
| `GLOBAL_BATCH_SIZE` | Batch size for offline benchmarking | - |
| `NUM_GPU_PAGE_BLOCKS` | Number of KV cache pages to allocate | If not specified, automatically determined based on available GPU memory |

Sources: [README.md:228-231]()

## Running LServe Inference

LServe implements unified sparse attention for efficient long-context processing. It offers specialized benchmarking and end-to-end generation options tuned for long sequences.

### LServe End-to-End Generation

LServe enables efficient processing of long documents through a combination of static and dynamic sparsity patterns.

```mermaid
flowchart TD
    subgraph "LServe Inference Flow"
        direction LR
        LoadModel["Load Model + Attn Pattern"]
        InputText["Long Input Text"]
        
        subgraph "Prefill Stage"
            direction TB
            StaticSparsity["Static Sparse Attention\n(Block-wise)"]
            StreamingHeads["Streaming Head Processing\n(50% of heads)"]
        end
        
        subgraph "Decode Stage"
            direction TB
            DynamicSparsity["Dynamic Sparse Attention"]
            HierKVCache["Hierarchical KV Cache"]
            PagePruning["Dynamic KV Page Pruning"]
        end
        
        OutputText["Generated Text"]
    end
    
    LoadModel --> Prefill
    InputText --> Prefill
    
    subgraph "Prefill"
        StaticSparsity
        StreamingHeads
    end
    
    subgraph "Decode"
        DynamicSparsity
        HierKVCache
        PagePruning
    end
    
    Prefill --> Decode
    Decode --> OutputText
```

Sources: [README.md:321-325]()

To run LServe end-to-end generation:

```bash
bash scripts/lserve_e2e.sh
```

This script simulates a simplified version of the Needle-in-a-Haystack task, demonstrating LServe's ability to handle long-context retrieval tasks.

Sources: [README.md:321-325]()

### LServe Benchmarking

LServe provides benchmarking scripts to measure performance across different sequence lengths and sparsity configurations.

To run LServe benchmarking:

```bash
bash scripts/lserve_benchmark/launch.sh
```

Or specify your own test configurations:

```bash
bash scripts/lserve_benchmark/benchmark.sh \
    $model_path $attn_path \
    $batch_size $prefill_len $decode_len \
    $precision $kv_quant_granularity \
    $static_sparsity $sparse_prefill_mode \
    $sparse_decode_mode $dynamic_attn_budget $dynamic_select_interval $sub_chunk_per_block \
    $gpu_id
```

Sources: [README.md:330-346]()

### LServe Accuracy Evaluation

LServe provides evaluation scripts for assessing accuracy on long-context benchmarks:

1. Needle-in-a-Haystack Evaluation:
```bash
bash eval/scripts/needle/submit_niah.sh
```

2. LongBench Evaluation:
```bash
bash eval/scripts/LongBench/submit_longbench.sh
```

Sources: [README.md:348-364]()

## One-Line Scripts

OmniServe provides convenient one-line scripts for both QServe and LServe:

### QServe Scripts:
- End-to-end generation: `./scripts/qserve_e2e.sh`
- Speed benchmarking (A100): `./scripts/qserve_benchmark/benchmark_a100.sh`
- Speed benchmarking (L40S): `./scripts/qserve_benchmark/benchmark_l40s.sh`

Note: These scripts should be executed from the OmniServe project root directory, not from within the `scripts` folder.

Sources: [README.md:232-239]()

## Performance Considerations

### Memory Management

Memory management is crucial for efficient inference, especially when running with large batch sizes or long sequences:

1. **GPU Page Blocks**: The `NUM_GPU_PAGE_BLOCKS` environment variable controls the number of KV cache pages to allocate. For large batch sizes or long sequences, you may need to increase this value manually.

2. **Group Size**: For flagship datacenter GPUs (A100), per-channel quantization (`--group-size -1`) is recommended. For inference datacenter GPUs (L40S), per-group quantization (`--group-size 128`) is recommended.

3. **Precision Mode**: The choice of precision mode (`w4a8kv4`, `w8a8`, etc.) affects both memory consumption and inference speed. The `w4a8kv4` mode typically offers the best balance between accuracy and performance.

```mermaid
flowchart LR
    subgraph "Memory Optimization Strategies"
        direction TB
        KVCache["KV Cache Management"]
        Quantization["Quantization Level"]
        SparsityPattern["Sparsity Patterns"]
        
        KVCache --> PagedKV["Paged KV Cache"]
        KVCache --> KV4["KV Cache Quantization"]
        
        Quantization --> W4A8["W4A8 (weights/activations)"]
        Quantization --> GroupSize["Group Size Selection"]
        
        SparsityPattern --> StaticSparse["Static Block Sparsity"]
        SparsityPattern --> DynamicSparse["Dynamic KV Pruning"]
    end
    
    PagedKV --> MemoryReduction["Reduced Memory Footprint"]
    KV4 --> MemoryReduction
    W4A8 --> MemoryReduction
    GroupSize --> MemoryReduction
    StaticSparse --> MemoryReduction
    DynamicSparse --> MemoryReduction
    
    MemoryReduction --> LargerBatch["Larger Batch Sizes"]
    MemoryReduction --> LongerContext["Longer Context Length"]
```

Sources: [README.md:134-136](), [README.md:228-231](), [README.md:276-282]()

### Batch Size Recommendations

Based on benchmarks for different models and GPU types:

| Device | Llama-3-8B | Llama-2-7B | Mistral-7B | Llama-2-13B | Llama-30B | Yi-34B | Llama-2-70B | Qwen-1.5-72B |
|--------|------------|------------|------------|-------------|-----------|--------|-------------|--------------|
| L40S   | 128        | 128        | 128        | 75          | 32        | 64     | 24          | 4            |
| A100   | 256        | 190        | 256        | 128         | 64        | 196    | 96          | 32           |

For optimal GPU page allocation, it's recommended to set `NUM_GPU_PAGE_BLOCKS` to approximately `25 * batch size` when using the standard benchmarking settings (context length of 1024 and generation length of 512).

Sources: [README.md:276-282]()

## Troubleshooting

### Common Issues

1. **Out of Memory Errors**: If you encounter OOM errors, try:
   - Reducing batch size
   - Using a more efficient precision mode (e.g., `w4a8kv4`)
   - Manually setting `NUM_GPU_PAGE_BLOCKS` to a smaller value

2. **Low GPU Utilization**: If GPU utilization is low, consider:
   - Increasing batch size
   - Increasing `NUM_GPU_PAGE_BLOCKS` for better KV cache utilization
   - Using in-flight batching mode for dynamic workloads

3. **Slow Inference**: For performance optimization:
   - Ensure you're using the appropriate quantization method for your GPU (per-channel for A100, per-group for L40S)
   - Enable sparse attention patterns for long sequences
   - Use the recommended batch sizes from the performance table

Sources: [README.md:228-231](), [README.md:276-282]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides a comprehensive guide on how to benchmark the OmniServe system, including both the QServe (quantization) and LServe (sparse attention) components. It covers performance benchmarking for throughput and latency, as well as accuracy evaluation using standard benchmarks. For information about running inference with OmniServe, see [Running Inference](#4.3).

## Overview of OmniServe Benchmarking

OmniServe provides a suite of benchmarking tools to evaluate both the performance and accuracy of the system across different hardware configurations and model architectures. Benchmarking is essential for:

1. Comparing OmniServe's performance against other LLM serving systems
2. Evaluating the impact of different quantization settings
3. Measuring the efficiency of sparse attention mechanisms
4. Verifying that optimizations maintain model accuracy

```mermaid
flowchart TD
    subgraph "OmniServe Benchmarking Framework"
        direction LR
        PerfBench["Performance Benchmarking"]
        AccBench["Accuracy Benchmarking"]
    end

    subgraph "Performance Metrics"
        Throughput["Throughput (tokens/sec)"]
        Latency["Latency (ms)"]
        BatchSize["Maximum Batch Size"]
        Memory["Memory Usage"]
    end

    subgraph "Accuracy Metrics"
        Perplexity["Perplexity (WikiText2)"]
        LongBench["LongBench Tasks"]
        NIAH["Needle-in-a-Haystack"]
    end

    PerfBench --> Throughput
    PerfBench --> Latency
    PerfBench --> BatchSize
    PerfBench --> Memory
    
    AccBench --> Perplexity
    AccBench --> LongBench
    AccBench --> NIAH
```

Sources: [README.md:221-235](), [README.md:390-396]()

## QServe Performance Benchmarking

QServe provides robust performance benchmarking capabilities through the `qserve_benchmark.py` script, which measures the throughput of model inference in tokens per second.

### Benchmarking Scripts

The primary script for QServe performance benchmarking is:

```
python qserve_benchmark.py --model <model_path> --benchmarking --precision w4a8kv4 --group-size -1
```

For convenience, OmniServe also provides shell scripts for benchmarking on specific GPU platforms:
- `scripts/qserve_benchmark/benchmark_a100.sh` - Optimized settings for A100 GPUs
- `scripts/qserve_benchmark/benchmark_l40s.sh` - Optimized settings for L40S GPUs

### Key Parameters

| Parameter | Description | Default | Example Values |
|-----------|-------------|---------|---------------|
| `--model` | Path to the quantized model | Required | `./qserve_checkpoints/Llama-3-8B-QServe` |
| `--benchmarking` | Enable benchmarking mode | False | Flag only (no value) |
| `--precision` | Precision for weights, activations, and KV cache | `w4a8kv4` | `w4a8kv4`, `w4a8kv8`, `w8a8kv4`, `w8a8kv8` |
| `--group-size` | Group size for weight quantization | `-1` (per-channel) | `-1` (per-channel), `128` (per-group) |
| `GLOBAL_BATCH_SIZE` (env var) | Batch size for benchmarking | Required | `128`, `256` |
| `NUM_GPU_PAGE_BLOCKS` (env var) | Number of pages to allocate on GPU | Auto | `6400` |

### Example Usage

For benchmarking Llama-3-8B on an A100 GPU with batch size 128:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-QServe
GLOBAL_BATCH_SIZE=128 python qserve_benchmark.py --model $MODEL_PATH --benchmarking --precision w4a8kv4 --group-size -1
```

For larger batch sizes, you may need to manually increase the number of GPU page blocks:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-QServe
GLOBAL_BATCH_SIZE=256 NUM_GPU_PAGE_BLOCKS=6400 python qserve_benchmark.py --model $MODEL_PATH --benchmarking --precision w4a8kv4 --group-size -1
```

Sources: [README.md:174-200]()

## LServe Performance Benchmarking

LServe provides benchmarking tools for evaluating the performance of sparse attention mechanisms for long-context processing.

### Benchmarking Scripts

LServe offers a benchmarking script that can be run with a one-line command:

```bash
bash scripts/lserve_benchmark/launch.sh
```

For custom configurations, you can use the more detailed benchmark script:

```bash
bash scripts/lserve_benchmark/benchmark.sh \
    $model_path $attn_path \
    $batch_size $prefill_len $decode_len \
    $precision $kv_quant_granularity \
    $static_sparsity $sparse_prefill_mode \
    $sparse_decode_mode $dynamic_attn_budget $dynamic_select_interval $sub_chunk_per_block \
    $gpu_id
```

### Key Parameters

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| `model_path` | Path to the model checkpoint | `./qserve_checkpoints/Llama-3-8B-QServe` |
| `attn_path` | Path to attention patterns | `./attn_patterns/llama3-8b.json` |
| `batch_size` | Number of sequences to process | `1`, `4`, `8` |
| `prefill_len` | Length of prefill sequence | `1024`, `4096`, `16384` |
| `decode_len` | Length of decode sequence | `128`, `512` |
| `precision` | Precision format | `w8a8kv8` |
| `static_sparsity` | Enable static sparsity | `True`, `False` |
| `sparse_prefill_mode` | Sparsity pattern for prefill | `block`, `stream` |
| `sparse_decode_mode` | Sparsity pattern for decode | `dynamic`, `window` |
| `dynamic_attn_budget` | Budget for dynamic attention | `0.5`, `0.75` |
| `gpu_id` | GPU device ID | `0`, `1` |

Sources: [README.md:330-346]()

## Accuracy Benchmarking

OmniServe provides tools to evaluate the accuracy of both QServe and LServe components to ensure that optimizations do not significantly degrade model performance.

```mermaid
flowchart TB
    subgraph "OmniServe Accuracy Evaluation"
        QServeAcc["QServe Accuracy"]
        LServeAcc["LServe Accuracy"]
    end
    
    subgraph "QServe Evaluations"
        direction LR
        Perplexity["WikiText2 Perplexity"]
    end
    
    subgraph "LServe Evaluations"
        direction LR
        NIAH["Needle-in-a-Haystack"]
        LongBench["LongBench Benchmark"]
    end
    
    QServeAcc --> Perplexity
    LServeAcc --> NIAH
    LServeAcc --> LongBench
    
    NIAH --> NIAHScript["eval/scripts/needle/submit_niah.sh"]
    LongBench --> LBScript["eval/scripts/LongBench/submit_longbench.sh"]
```

Sources: [README.md:284-301](), [README.md:353-363]()

### QServe Accuracy Evaluation

QServe evaluates the accuracy of quantized models using perplexity on the WikiText2 dataset. Lower perplexity indicates better model performance.

The README provides comprehensive perplexity results for various models and quantization settings, but doesn't specify the exact scripts for running these tests. However, you can compare your own quantized models against the reported baseline numbers.

### LServe Accuracy Evaluation

LServe provides scripts for evaluating the accuracy of sparse attention mechanisms on long-context benchmarks:

1. **Needle-in-a-Haystack Evaluation**:
   ```bash
   bash eval/scripts/needle/submit_niah.sh
   ```
   Results are saved to `eval/needle/img`.

2. **LongBench Evaluation**:
   ```bash
   bash eval/scripts/LongBench/submit_longbench.sh
   ```
   Results are saved to `eval/LongBench/pred`.

LServe also provides slurm scripts for parallel evaluation across multiple GPUs/nodes, located in the `eval/scripts` directory.

Sources: [README.md:353-363]()

## Benchmark Configuration and Hardware Setup

Proper hardware setup and configuration are essential for accurate and consistent benchmarking results.

```mermaid
flowchart LR
    subgraph "Hardware Platforms"
        A100["NVIDIA A100 (80GB)"]
        L40S["NVIDIA L40S (48GB)"]
    end
    
    subgraph "Benchmarking Configuration"
        BatchSizes["Appropriate Batch Sizes\nby Model & GPU"]
        PageAlloc["GPU Page Allocation"]
        PrecisionMode["Precision Settings"]
    end
    
    A100 --> RecommendedA100["Recommended:\nQServe-per-channel"]
    L40S --> RecommendedL40S["Recommended:\nQServe-per-group"]
    
    subgraph "QServe Configuration"
        direction TB
        ConfigParams["Configuration Parameters"]
        ConfigParams --> ModelParam["Model Path"]
        ConfigParams --> PrecisionParam["Precision (w4a8kv4, etc.)"]
        ConfigParams --> GroupSizeParam["Group Size (-1 or 128)"]
        ConfigParams --> BatchParam["Batch Size (env var)"]
        ConfigParams --> PageParam["GPU Page Blocks (env var)"]
    end
```

### GPU-Specific Considerations

1. **A100 GPUs (80GB)**:
   - Recommended to use QServe-per-channel quantization
   - Can generally support larger batch sizes
   - Typical max batch sizes: 
     - Llama-3-8B: 256
     - Qwen-1.5-72B: 32

2. **L40S GPUs (48GB)**:
   - Recommended to use QServe-per-group quantization
   - Supports smaller batch sizes than A100
   - Typical max batch sizes:
     - Llama-3-8B: 128
     - Qwen-1.5-72B: 4

### Memory Management

For optimal performance, set the `NUM_GPU_PAGE_BLOCKS` environment variable appropriately. A general rule of thumb is:

```
NUM_GPU_PAGE_BLOCKS = 25 * batch_size
```

This allocates approximately 25 pages per sequence in the batch, which is suitable for the default benchmarking setup with context length 1024 and generation length 512.

Sources: [README.md:135-136](), [README.md:276-282]()

## Understanding Benchmark Results

This section explains how to interpret the benchmarking results and compare them with baseline systems.

### Performance Metrics

The primary performance metric in OmniServe benchmarks is **throughput** measured in tokens per second. Higher values indicate better performance.

| Metric | Description |
|--------|-------------|
| Throughput | Number of tokens generated per second |
| Max Batch Size | Maximum number of sequences that can be processed in parallel |
| Memory Usage | GPU memory consumption during inference |

### Throughput Comparison Table

The table below shows how to organize and interpret throughput results when comparing OmniServe (QServe) with other systems:

| System | Llama-3-8B | Llama-2-7B | Mistral-7B | Llama-2-13B | Llama-2-70B | Qwen-1.5-72B |
|--------|------------|------------|------------|-------------|-------------|--------------|
| TRT-LLM-FP16 | X tokens/s | X tokens/s | X tokens/s | X tokens/s | X tokens/s | X tokens/s |
| TRT-LLM-W4A16 | X tokens/s | X tokens/s | X tokens/s | X tokens/s | X tokens/s | X tokens/s |
| OmniServe-W4A8KV4 | Y tokens/s | Y tokens/s | Y tokens/s | Y tokens/s | Y tokens/s | Y tokens/s |
| Speedup | Y/X | Y/X | Y/X | Y/X | Y/X | Y/X |

### Accuracy Metrics

For accuracy benchmarking, the following metrics are used:

| Benchmark | Metric | Interpretation |
|-----------|--------|----------------|
| WikiText2 | Perplexity | Lower is better |
| LongBench | Task-specific scores | Higher is better |
| Needle-in-a-Haystack | Retrieval accuracy | Higher is better |

Sources: [README.md:248-282](), [README.md:284-301](), [README.md:392-396]()

## Benchmarking Best Practices

To ensure consistent and reliable benchmarking results, follow these best practices:

1. **Warm-up Runs**: Always perform warm-up runs before measuring performance to ensure the GPU is properly utilized and caches are filled.

2. **Consistent Environment**: Keep the same hardware, driver version, and software stack across benchmark runs to ensure fair comparisons.

3. **Batch Size Selection**: Choose appropriate batch sizes based on your hardware. For reference, use the max batch sizes provided in the documentation.

4. **GPU Memory Management**: Set `NUM_GPU_PAGE_BLOCKS` appropriately to maximize GPU memory utilization without causing out-of-memory errors.

5. **Precision Configuration**: Use the recommended precision settings based on your hardware:
   - For A100 GPUs: Use QServe-per-channel quantization
   - For L40S GPUs: Use QServe-per-group quantization

6. **Multiple Runs**: Perform multiple benchmark runs and report the average results to account for run-to-run variations.

7. **Clean Environment**: Ensure no other GPU-intensive processes are running during benchmarking.

Sources: [README.md:135-136](), [README.md:276-282]()