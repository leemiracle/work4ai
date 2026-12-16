<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/CogDL · page 6 Performance and Optimization · fetched 2026-11-19 -->

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cogdl/layers/gat_layer.py](cogdl/layers/gat_layer.py)
- [cogdl/operators/edge_softmax.py](cogdl/operators/edge_softmax.py)
- [cogdl/operators/mhspmm.py](cogdl/operators/mhspmm.py)
- [cogdl/operators/spmm.py](cogdl/operators/spmm.py)
- [cogdl/operators/spmm/mhTranspose.cu](cogdl/operators/spmm/mhTranspose.cu)
- [cogdl/operators/spmm/multiheadSddmm.cu](cogdl/operators/spmm/multiheadSddmm.cu)
- [cogdl/operators/spmm/spmm_cpu.cpp](cogdl/operators/spmm/spmm_cpu.cpp)
- [cogdl/operators/spmm/spmm_kernel.cu](cogdl/operators/spmm/spmm_kernel.cu)
- [cogdl/utils/spmm_utils.py](cogdl/utils/spmm_utils.py)
- [third_party/README.md](third_party/README.md)

</details>



This page documents CogDL's performance optimization system, including specialized CUDA kernels, CPU optimizations, and third-party integrations that accelerate graph neural network training and inference. The system provides optimized implementations for core graph operations like sparse matrix-matrix multiplication (SPMM), edge operations, and attention mechanisms.

For information about general model architectures, see [Models](#4). For dataset handling optimizations, see [Data Loading and Sampling](#3.3).

## Core Optimization Architecture

CogDL's performance optimizations operate through a layered architecture where high-level operations automatically select the most efficient implementation based on hardware availability and tensor properties.

```mermaid
graph TB
    subgraph "High-Level Layer"
        GAT[GATLayer]
        MODELS[Other GNN Models]
        PIPELINE[Pipeline APIs]
    end
    
    subgraph "Optimization Interface Layer"
        SPMM_UTILS[spmm_utils.py<br/>Configuration & Dispatch]
        EDGE_SOFT[EdgeSoftmax]
        MH_SPMM[MultiHeadSpMM]
        FUSED_GAT[FusedGATOp]
    end
    
    subgraph "Implementation Layer"
        CUDA_SPMM[CUDA SPMM<br/>spmm.py]
        CPU_SPMM[CPU SPMM<br/>spmm_cpu.cpp]
        EDGE_CUDA[Edge Softmax CUDA<br/>edge_softmax.py]
        MHSPMM_CUDA[Multi-Head SPMM CUDA<br/>mhspmm.py]
    end
    
    subgraph "Kernel Layer"
        SPMM_KERNELS[SPMM Kernels<br/>spmm_kernel.cu]
        EDGE_KERNELS[Edge Softmax Kernels<br/>edge_softmax.cu]
        MH_KERNELS[Multi-Head Kernels<br/>multiheadSpmm.cu]
    end
    
    subgraph "Third-Party Layer"
        ACTNN[ActNN<br/>Memory Compression]
        DGNN[dgNN<br/>Fast GAT Training]
        FASTMOE[FastMoE<br/>Mixture of Experts]
    end
    
    GAT --> EDGE_SOFT
    GAT --> MH_SPMM
    GAT --> FUSED_GAT
    MODELS --> SPMM_UTILS
    PIPELINE --> SPMM_UTILS
    
    SPMM_UTILS --> CUDA_SPMM
    SPMM_UTILS --> CPU_SPMM
    EDGE_SOFT --> EDGE_CUDA
    MH_SPMM --> MHSPMM_CUDA
    
    CUDA_SPMM --> SPMM_KERNELS
    EDGE_CUDA --> EDGE_KERNELS
    MHSPMM_CUDA --> MH_KERNELS
    
    CUDA_SPMM --> ACTNN
    GAT --> DGNN
    MODELS --> FASTMOE

    style SPMM_UTILS fill:#f9f9f9
    style SPMM_KERNELS fill:#e8e8e8
```

Sources: [cogdl/utils/spmm_utils.py:1-275](), [cogdl/operators/spmm.py:1-134](), [cogdl/layers/gat_layer.py:1-90](), [third_party/README.md:1-28]()

## SPMM Operations

Sparse Matrix-Matrix Multiplication (SPMM) is the core computational primitive for most graph neural networks. CogDL provides highly optimized SPMM implementations that automatically select the best kernel based on matrix dimensions and hardware capabilities.

### SPMM Implementation Selection

```mermaid
graph TD
    START[spmm Function Call]
    CHECK_DEVICE{Device Type?}
    CHECK_CUDA_AVAIL{CUDA Available?}
    CHECK_GRAD{Requires Grad?}
    CHECK_DIMS{Matrix Dimensions?}
    
    CUDA_FAST[Fast CUDA SPMM<br/>csrspmm]
    CPU_FAST[Fast CPU SPMM<br/>spmm_cpu]
    FALLBACK[Scatter-Add Fallback<br/>spmm_scatter]
    
    SIMPLE_KERNEL[topoSimpleSPMMKernel<br/>k < 32]
    CACHE_KERNEL[topoCacheSPMMKernel<br/>k < 64]
    COARSEN_KERNEL[topoCacheCoarsenSPMMKernel<br/>k >= 64]
    
    START --> CHECK_DEVICE
    CHECK_DEVICE -->|GPU| CHECK_CUDA_AVAIL
    CHECK_DEVICE -->|CPU| CHECK_GRAD
    
    CHECK_CUDA_AVAIL -->|Yes| CUDA_FAST
    CHECK_CUDA_AVAIL -->|No| FALLBACK
    
    CHECK_GRAD -->|No| CPU_FAST
    CHECK_GRAD -->|Yes| FALLBACK
    
    CUDA_FAST --> CHECK_DIMS
    CHECK_DIMS -->|k < 32| SIMPLE_KERNEL
    CHECK_DIMS -->|32 <= k < 64| CACHE_KERNEL
    CHECK_DIMS -->|k >= 64| COARSEN_KERNEL

    style CUDA_FAST fill:#f9f9f9
    style CPU_FAST fill:#f9f9f9
    style FALLBACK fill:#ffe6e6
```

The SPMM operation selection logic in `spmm` function handles multiple scenarios:

| Condition | Implementation | Performance Characteristics |
|-----------|----------------|---------------------------|
| GPU + CUDA kernels available | `csrspmm` with optimized kernels | Highest performance, memory efficient |
| CPU + no gradients required | `spmm_cpu` with OpenMP | Multi-threaded CPU execution |
| Fallback scenarios | `spmm_scatter` with PyTorch ops | Compatible but slower |

Sources: [cogdl/utils/spmm_utils.py:85-124](), [cogdl/operators/spmm.py:24-27](), [cogdl/operators/spmm/spmm_kernel.cu:155-594]()

### CUDA Kernel Optimization Strategies

The CUDA SPMM kernels use different optimization strategies based on the feature dimension `k`:

**Simple Kernel (k < 32)**: Direct computation without shared memory caching
```
topoSimpleSPMMKernel: Each thread handles one element directly
Block size: (k, row_per_block) where row_per_block = 128/k
```

**Cache Kernel (32 ≤ k < 64)**: Uses shared memory to cache column indices
```
topoCacheSPMMKernel: 32 threads cooperatively load indices
Shared memory: 128 * sizeof(int) for caching
```

**Coarsened Kernel (k ≥ 64)**: Processes multiple outputs per thread
```
topoCacheCoarsenSPMMKernel: Each thread computes 2 output elements
Shared memory: 8 * 32 * sizeof(int) for larger cache
```

Sources: [cogdl/operators/spmm/spmm_kernel.cu:136-190](), [cogdl/operators/spmm/spmm_kernel.cu:77-134](), [cogdl/operators/spmm/spmm_kernel.cu:7-75]()

### ActNN Integration

CogDL integrates with ActNN for memory-efficient training through activation compression:

```mermaid
graph LR
    INPUT[Input Features]
    FORWARD[Forward Pass<br/>SPMMFunction]
    COMPRESS[Quantize Activation<br/>quantize_activation]
    STORE[Store Quantized<br/>in ctx.backward_csc]
    
    BACKWARD[Backward Pass<br/>ActSPMMFunction.backward]
    DECOMPRESS[Dequantize Activation<br/>dequantize_activation]
    COMPUTE_GRAD[Compute Gradients]
    
    INPUT --> FORWARD
    FORWARD --> COMPRESS
    COMPRESS --> STORE
    STORE --> BACKWARD
    BACKWARD --> DECOMPRESS
    DECOMPRESS --> COMPUTE_GRAD

    style COMPRESS fill:#f9f9f9
    style DECOMPRESS fill:#f9f9f9
```

The `ActSPMMFunction` compresses activations during forward pass and decompresses them during backward pass, reducing memory footprint significantly.

Sources: [cogdl/operators/spmm.py:89-133](), [cogdl/operators/spmm.py:83-86]()

## Specialized Graph Operations

### Edge Softmax

Edge softmax operations are critical for attention mechanisms in GAT and other attention-based models. CogDL provides optimized implementations that avoid materializing full attention matrices.

```mermaid
graph TB
    subgraph "Edge Softmax Operation Flow"
        EDGE_VAL[Edge Values<br/>shape: E x H]
        CHECK_DEVICE{Device == GPU?}
        CHECK_KERNEL{CUDA Kernel Available?}
        
        CUDA_SOFTMAX[csr_edge_softmax<br/>Optimized CUDA kernel]
        FALLBACK_SOFTMAX[edge_softmax_val<br/>PyTorch fallback]
        
        RESULT[Softmax Edge Values<br/>shape: E x H]
    end
    
    EDGE_VAL --> CHECK_DEVICE
    CHECK_DEVICE -->|Yes| CHECK_KERNEL
    CHECK_DEVICE -->|No| FALLBACK_SOFTMAX
    
    CHECK_KERNEL -->|Yes| CUDA_SOFTMAX
    CHECK_KERNEL -->|No| FALLBACK_SOFTMAX
    
    CUDA_SOFTMAX --> RESULT
    FALLBACK_SOFTMAX --> RESULT

    style CUDA_SOFTMAX fill:#f9f9f9
    style FALLBACK_SOFTMAX fill:#ffe6e6
```

Sources: [cogdl/utils/spmm_utils.py:172-189](), [cogdl/operators/edge_softmax.py:17-39]()

### Multi-Head SPMM

Multi-head sparse matrix multiplication is essential for multi-head attention mechanisms. The optimization handles multiple attention heads efficiently without materializing intermediate tensors.

**Optimized Path**: Uses `csrmhspmm` kernel for GPU execution with multiple heads
**Fallback Path**: Iterates through heads individually using standard SPMM

```mermaid
graph LR
    subgraph "Multi-Head SPMM Components"
        ATTENTION[Attention Weights<br/>E x H]
        FEATURES[Node Features<br/>N x H x F]
        
        MH_KERNEL[csrmhspmm<br/>CUDA kernel]
        INDIVIDUAL[Per-head SPMM<br/>Loop over heads]
        
        OUTPUT[Output Features<br/>N x HF]
    end
    
    ATTENTION --> MH_KERNEL
    FEATURES --> MH_KERNEL
    MH_KERNEL --> OUTPUT
    
    ATTENTION --> INDIVIDUAL
    FEATURES --> INDIVIDUAL
    INDIVIDUAL --> OUTPUT

    style MH_KERNEL fill:#f9f9f9
    style INDIVIDUAL fill:#ffe6e6
```

Sources: [cogdl/utils/spmm_utils.py:201-227](), [cogdl/operators/mhspmm.py:34-35]()

### Fused GAT Operations

For symmetric graphs with no dropout, CogDL provides fused GAT operations that combine attention computation and message passing into a single kernel.

**Conditions for Fused GAT**:
- `dropout.p == 0.0`
- `graph.is_symmetric() == True` 
- `check_fused_gat() == True`

When conditions are met, `fused_gat_op` is used instead of separate edge softmax and multi-head SPMM operations.

Sources: [cogdl/layers/gat_layer.py:68-70](), [cogdl/utils/spmm_utils.py:251-264]()

## CPU Optimizations

CogDL provides OpenMP-accelerated CPU implementations for scenarios where CUDA is not available or when processing smaller graphs.

### CPU SPMM Implementation

The CPU SPMM kernel uses OpenMP for parallel processing:

```cpp
#pragma omp parallel for schedule(dynamic)
for (int i = 0; i < m; ++i) {
    int row_start = rowptr_ptr[i], row_end = rowptr_ptr[i + 1];
    // Process row i in parallel
}
```

**Key Features**:
- Dynamic scheduling for load balancing
- Vectorized inner loops for better cache utilization
- Separate entry point `csr_spmm_cpu` with type checking

Sources: [cogdl/operators/spmm/spmm_cpu.cpp:24-36](), [cogdl/utils/spmm_utils.py:55-72]()

## Configuration System

CogDL uses a global configuration system to manage optimization states and avoid redundant initializations.

### Configuration Structure

```mermaid
graph TB
    subgraph "CONFIGS Dictionary"
        FAST_SPMM[fast_spmm<br/>CUDA SPMM function]
        CSRMHSPMM[csrmhspmm<br/>Multi-head SPMM function]
        CSR_EDGE_SOFTMAX[csr_edge_softmax<br/>Edge softmax function]
        FUSED_GAT_FUNC[fused_gat_func<br/>Fused GAT function]
        FAST_SPMM_CPU[fast_spmm_cpu<br/>CPU SPMM function]
    end
    
    subgraph "Flags"
        SPMM_FLAG[spmm_flag<br/>SPMM initialized]
        MH_SPMM_FLAG[mh_spmm_flag<br/>Multi-head initialized]
        FUSED_GAT_FLAG[fused_gat_flag<br/>Fused GAT initialized]
        SPMM_CPU_FLAG[spmm_cpu_flag<br/>CPU SPMM initialized]
    end
    
    subgraph "Initialize Functions"
        INIT_SPMM[initialize_spmm]
        INIT_EDGE_SOFT[initialize_edge_softmax]
        INIT_FUSED_GAT[initialize_fused_gat]
        INIT_SPMM_CPU[initialize_spmm_cpu]
    end
    
    INIT_SPMM --> FAST_SPMM
    INIT_SPMM --> SPMM_FLAG
    
    INIT_EDGE_SOFT --> CSRMHSPMM
    INIT_EDGE_SOFT --> CSR_EDGE_SOFTMAX
    INIT_EDGE_SOFT --> MH_SPMM_FLAG
    
    INIT_FUSED_GAT --> FUSED_GAT_FUNC
    INIT_FUSED_GAT --> FUSED_GAT_FLAG
    
    INIT_SPMM_CPU --> FAST_SPMM_CPU
    INIT_SPMM_CPU --> SPMM_CPU_FLAG

    style FAST_SPMM fill:#f9f9f9
    style CSRMHSPMM fill:#f9f9f9
    style CSR_EDGE_SOFTMAX fill:#f9f9f9
```

This system ensures that:
- CUDA extensions are compiled only once
- Failed compilations don't cause repeated attempts
- Runtime checks determine which optimizations are available

Sources: [cogdl/utils/spmm_utils.py:4-14](), [cogdl/utils/spmm_utils.py:21-41]()

## Third-Party Integrations

CogDL integrates with several third-party libraries to enhance performance and capabilities.

### Available Integrations

| Library | Purpose | Integration Point |
|---------|---------|------------------|
| **ActNN** | Memory-efficient training through activation compression | [ActSPMMFunction](#core-optimization-architecture) |
| **dgNN** | Fast GAT training with reduced GPU memory usage | GAT layer optimizations |
| **FastMoE** | Mixture of Experts for large-scale GNN models | Model architecture extensions |

### Installation and Setup

Each third-party library requires separate installation:

```bash
# dgNN installation
cd third_party/dgNN
python setup.py install

# ActNN installation  
cd third_party/actnn/actnn
pip install -v -e .

# FastMoE installation
cd third_party/fastmoe
python setup.py install
```

The libraries are included as git submodules and provide optional performance enhancements when available.

Sources: [third_party/README.md:9-27](), [.gitmodules:1-16]()

---

