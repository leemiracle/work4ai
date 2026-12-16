<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/omniserve · page 2 Architecture · fetched 2026-11-22 -->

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

