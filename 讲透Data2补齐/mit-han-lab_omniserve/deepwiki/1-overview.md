<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/omniserve · page 1 Overview · fetched 2026-11-22 -->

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

