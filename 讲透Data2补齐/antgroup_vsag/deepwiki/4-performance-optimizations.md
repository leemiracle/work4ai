<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/vsag · page 4 Performance Optimizations · fetched 2026-11-22 -->

# Performance Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/quantization/computer.h](src/quantization/computer.h)
- [src/quantization/fp32_quantizer.h](src/quantization/fp32_quantizer.h)
- [src/quantization/fp32_quantizer_test.cpp](src/quantization/fp32_quantizer_test.cpp)
- [src/quantization/quantizer.h](src/quantization/quantizer.h)
- [src/quantization/quantizer_test.h](src/quantization/quantizer_test.h)
- [src/simd/CMakeLists.txt](src/simd/CMakeLists.txt)
- [src/simd/avx.cpp](src/simd/avx.cpp)
- [src/simd/avx2.cpp](src/simd/avx2.cpp)
- [src/simd/avx512.cpp](src/simd/avx512.cpp)
- [src/simd/fp32_simd.h](src/simd/fp32_simd.h)
- [src/simd/generic.cpp](src/simd/generic.cpp)
- [src/simd/simd.h](src/simd/simd.h)
- [src/simd/sse.cpp](src/simd/sse.cpp)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



VSAG achieves state-of-the-art performance through a comprehensive optimization strategy that spans multiple architectural layers. The system delivers over 2x throughput compared to the previous state-of-the-art (Glass) and over 4x compared to baseline implementations (HNSWLIB) at 90% recall on standard benchmarks.

This page provides an overview of the four primary optimization pillars that enable VSAG's performance characteristics. Each pillar is documented in detail in its respective subsection.

## Performance Architecture Overview

VSAG achieves high performance through a three-layer optimization stack, with additional partitioning and concurrency strategies applied at the index level.

**Three-Layer Optimization Stack:**

```mermaid
graph TB
    subgraph "Application Layer"
        Query["Query Vector"]
        Index["Index Algorithm<br/>HGraph, HNSW, IVF"]
    end
    
    subgraph "Layer 1: SIMD Compute Optimization"
        SimdDispatch["SimdComputeInterface<br/>Runtime dispatch"]
        AVX512["avx512::FP32ComputeIP<br/>avx512::FP32ComputeL2Sqr"]
        AVX2["avx2::FP32ComputeIP<br/>avx2::FP32ComputeL2Sqr"]
        SSE["sse::FP32ComputeIP<br/>sse::FP32ComputeL2Sqr"]
        Generic["generic::FP32ComputeIP<br/>generic::FP32ComputeL2Sqr"]
        
        SimdDispatch --> AVX512
        AVX512 -.fallback.-> AVX2
        AVX2 -.fallback.-> SSE
        SSE -.fallback.-> Generic
    end
    
    subgraph "Layer 2: Quantization/Compression"
        QuantizerInterface["Quantizer<T>"]
        FP32Quant["FP32Quantizer"]
        SQ8Quant["SQ8Quantizer"]
        SQ4Quant["SQ4Quantizer"]
        PQQuant["PQQuantizer"]
        RaBitQQuant["RaBitQQuantizer"]
        Computer["Computer<T><br/>distance computation"]
        
        QuantizerInterface --> FP32Quant
        QuantizerInterface --> SQ8Quant
        QuantizerInterface --> SQ4Quant
        QuantizerInterface --> PQQuant
        QuantizerInterface --> RaBitQQuant
        SQ8Quant --> Computer
        SQ4Quant --> Computer
    end
    
    subgraph "Layer 3: I/O and Memory Management"
        BasicIO["BasicIO<T> CRTP"]
        MemoryIO["MemoryIO<br/>Contiguous memory"]
        BlockIO["MemoryBlockIO<br/>Fixed-size blocks"]
        MMapIO["MMap<br/>File-backed memory"]
        BlockMgr["BlockManager<br/>power-of-2 allocation"]
        
        BasicIO --> MemoryIO
        BasicIO --> BlockIO
        BasicIO --> MMapIO
        BlockIO --> BlockMgr
    end
    
    subgraph "Cross-cutting Concerns"
        Partition["Partitioning<br/>IVFNearestPartition<br/>GNOIMIPartition<br/>See Section 4.2"]
        Concurrency["Concurrency<br/>PointsMutex<br/>SafeThreadPool<br/>See Section 4.4"]
    end
    
    Query --> Index
    Index --> SimdDispatch
    Index --> QuantizerInterface
    Index --> BasicIO
    Index --> Partition
    Index --> Concurrency
    
    Computer --> SimdDispatch
```

**Optimization Layer Responsibilities:**

| Layer | Purpose | Key Components | Performance Impact |
|-------|---------|----------------|-------------------|
| **SIMD** | Vectorized distance computation | `FP32ComputeIP`, `FP32ComputeL2Sqr`, batch operations | 4-16x throughput vs scalar |
| **Quantization** | Memory compression, fast approximate search | `SQ8Quantizer`, `SQ4Quantizer`, `PQQuantizer`, `RaBitQQuantizer` | 4-32x memory reduction |
| **I/O** | Data layout and access patterns | `MemoryIO`, `MemoryBlockIO`, `BlockManager` | Cache-line alignment, reduced fragmentation |

Sources: [src/simd/simd.h:22-36](), [src/quantization/quantizer.h:28-46](), [src/algorithm/hgraph.cpp:59-103](), [src/simd/CMakeLists.txt:78-86]()

## Benchmark Results

VSAG's optimizations translate to significant performance improvements on standard benchmarks:

| Comparison | Dataset | Configuration | Performance Improvement |
|------------|---------|---------------|------------------------|
| VSAG vs Glass | GIST-960-euclidean | 90% recall, --parallelism 31 | **2x QPS** |
| VSAG vs HNSWLIB | GIST-960-euclidean | 90% recall, --parallelism 31 | **4x QPS** |

**Test Environment:**
- Hardware: AWS r6i.16xlarge instance
- Configuration: Single CPU, hyperthreading disabled, parallelism=31
- Benchmark framework: [ann-benchmarks.com](https://ann-benchmarks.com/)

Sources: [README.md:25-31]()

## Layer 1: SIMD Compute Optimization

VSAG achieves computational efficiency through vectorized SIMD (Single Instruction, Multiple Data) instructions. The system implements a hierarchical fallback chain that automatically selects the optimal instruction set based on runtime CPU detection.

**SIMD Function Dispatch Hierarchy:**

```mermaid
graph TB
    subgraph "Runtime Dispatch"
        GetSIMDStatus["GetSIMDStatus()<br/>CPU detection via cpuinfo"]
        DispatchTable["Function Pointer Table<br/>L2Sqr, InnerProduct, etc."]
    end
    
    subgraph "AVX512 Implementation"
        AVX512IP["avx512::FP32ComputeIP<br/>__m512 sum (16 floats)<br/>_mm512_fmadd_ps<br/>Loop unroll: 4 accumulators"]
        AVX512L2["avx512::FP32ComputeL2Sqr<br/>__m512 sum (16 floats)<br/>_mm512_sub_ps + _mm512_fmadd_ps"]
        AVX512Batch["avx512::FP32ComputeIPBatch4<br/>Process 4 vectors simultaneously"]
    end
    
    subgraph "AVX2 Implementation"
        AVX2IP["avx2::FP32ComputeIP<br/>__m256 sum (8 floats)<br/>_mm256_fmadd_ps"]
        AVX2L2["avx2::FP32ComputeL2Sqr<br/>__m256 sum (8 floats)"]
        AVX2Batch["avx2::FP32ComputeIPBatch4"]
    end
    
    subgraph "SSE Implementation"
        SSEIP["sse::FP32ComputeIP<br/>__m128 sum (4 floats)<br/>_mm_mul_ps + _mm_add_ps"]
        SSEL2["sse::FP32ComputeL2Sqr<br/>__m128 sum (4 floats)"]
    end
    
    subgraph "Generic Fallback"
        GenericIP["generic::FP32ComputeIP<br/>Scalar loop: result += query[i] * codes[i]"]
        GenericL2["generic::FP32ComputeL2Sqr<br/>Scalar loop: result += val * val"]
    end
    
    GetSIMDStatus --> DispatchTable
    
    DispatchTable --> AVX512IP
    AVX512IP -.dim_lt_16.-> AVX2IP
    AVX2IP -.dim_lt_8.-> SSEIP
    SSEIP -.fallback.-> GenericIP
    
    DispatchTable --> AVX512L2
    AVX512L2 -.dim_lt_16.-> AVX2L2
    AVX2L2 -.dim_lt_8.-> SSEL2
    SSEL2 -.fallback.-> GenericL2
    
    DispatchTable --> AVX512Batch
    AVX512Batch -.fallback.-> AVX2Batch
```

**Core SIMD Functions by Category:**

| Category | Function | AVX512 File | Generic Fallback |
|----------|----------|-------------|------------------|
| **Distance** | `FP32ComputeIP` | [src/simd/avx512.cpp:81-127]() | [src/simd/generic.cpp:97-104]() |
| **Distance** | `FP32ComputeL2Sqr` | [src/simd/avx512.cpp:130-185]() | [src/simd/generic.cpp:107-114]() |
| **Batch** | `FP32ComputeIPBatch4` | [src/simd/avx512.cpp:188-242]() | [src/simd/generic.cpp:117-133]() |
| **Batch** | `FP32ComputeL2SqrBatch4` | [src/simd/avx512.cpp:245-301]() | [src/simd/generic.cpp:136-152]() |
| **Quantization** | `SQ8ComputeIP` | [src/simd/sq8_simd.cpp]() | fallback chain |
| **Quantization** | `SQ4ComputeIP` | [src/simd/sq4_simd.cpp]() | fallback chain |
| **RaBitQ** | `RaBitQFloatBinaryIP` | [src/simd/rabitq_simd.cpp]() | fallback chain |

**SIMD Optimization Techniques:**

1. **Loop Unrolling with Multiple Accumulators:** AVX512 implementations use 4 separate `__m512` accumulators to maximize instruction-level parallelism [src/simd/avx512.cpp:86-109]()

2. **Fused Multiply-Add (FMA):** `_mm512_fmadd_ps(a, b, sum)` performs `sum += a * b` in a single instruction, reducing latency [src/simd/avx512.cpp:105]()

3. **Dimension-based Fallback:** If `dim < 16`, AVX512 functions fall back to AVX2 to avoid overhead [src/simd/avx512.cpp:83-84]()

4. **Batch Processing:** `FP32ComputeIPBatch4` processes 4 code vectors against 1 query simultaneously, amortizing memory loads [src/simd/avx512.cpp:209-220]()

**Performance Characteristics:**

- **AVX512**: 16 floats per operation, ~16x throughput vs scalar
- **AVX2**: 8 floats per operation, ~8x throughput vs scalar  
- **SSE**: 4 floats per operation, ~4x throughput vs scalar
- **Batch operations**: Reduce function call overhead and improve cache locality

For detailed SIMD implementation documentation, see [Section 4.1: SIMD Optimizations](#4.1).

Sources: [src/simd/avx512.cpp:81-127](), [src/simd/avx512.cpp:188-242](), [src/simd/avx2.cpp:109-131](), [src/simd/sse.cpp:109-147](), [src/simd/generic.cpp:97-104](), [src/simd/simd.h:22-36]()

## Layer 2: Quantization and Compression

VSAG employs quantization to reduce memory footprint and enable fast approximate distance computation. The `Quantizer<T>` template provides a uniform interface for different quantization schemes, each with different compression ratios and accuracy trade-offs.

**Quantizer Architecture:**

```mermaid
graph TB
    subgraph "Quantizer Interface"
        QuantizerBase["Quantizer<T> base class<br/>EncodeOne, EncodeBatch<br/>DecodeOne, DecodeBatch<br/>Train, ProcessQuery"]
    end
    
    subgraph "Quantizer Implementations"
        FP32Q["FP32Quantizer<br/>No compression<br/>code_size = dim * 4 bytes"]
        FP16Q["FP16Quantizer<br/>2x compression<br/>code_size = dim * 2 bytes"]
        BF16Q["BF16Quantizer<br/>2x compression<br/>code_size = dim * 2 bytes"]
        SQ8Q["SQ8Quantizer<br/>4x compression<br/>code_size = dim + 8 bytes"]
        SQ4Q["SQ4Quantizer<br/>8x compression<br/>code_size = dim/2 + 8 bytes"]
        PQQ["PQQuantizer<br/>8-32x compression<br/>code_size = pq_dim * 1 byte"]
        RaBitQQ["RaBitQQuantizer<br/>32x compression<br/>code_size = dim/8 bytes"]
    end
    
    subgraph "Computer for Distance Computation"
        ComputerInterface["Computer<T><br/>template instantiated per quantizer"]
        ComputeImpl["ComputeWithCodes(query, codes, count)<br/>Uses SIMD functions:<br/>SQ8ComputeIP, SQ4ComputeIP, etc."]
    end
    
    QuantizerBase --> FP32Q
    QuantizerBase --> FP16Q
    QuantizerBase --> BF16Q
    QuantizerBase --> SQ8Q
    QuantizerBase --> SQ4Q
    QuantizerBase --> PQQ
    QuantizerBase --> RaBitQQ
    
    SQ8Q --> ComputerInterface
    SQ4Q --> ComputerInterface
    PQQ --> ComputerInterface
    RaBitQQ --> ComputerInterface
    ComputerInterface --> ComputeImpl
```

**Quantization Methods:**

| Quantizer | Compression Ratio | Code Size Formula | Training Required | SIMD Support |
|-----------|------------------|-------------------|-------------------|--------------|
| `FP32Quantizer` | 1x (baseline) | `dim * 4` | No | Yes |
| `FP16Quantizer` | 2x | `dim * 2` | No | Yes |
| `BF16Quantizer` | 2x | `dim * 2` | No | Yes |
| `SQ8Quantizer` | 4x | `dim + 8` | Yes (min/max) | Yes |
| `SQ4Quantizer` | 8x | `dim/2 + 8` | Yes (min/max) | Yes |
| `PQQuantizer` | 8-32x | `pq_dim * 1` | Yes (k-means) | Yes |
| `RaBitQQuantizer` | 32x | `dim/8` | Yes (PCA, FHT) | Yes |

**Quantizer Workflow:**

```mermaid
graph LR
    subgraph "Training Phase"
        TrainData["Training Vectors<br/>Train(data, count)"]
        LearnParams["Learn Parameters<br/>SQ8: min/max<br/>PQ: codebook<br/>RaBitQ: rotation matrix"]
        TrainData --> LearnParams
    end
    
    subgraph "Encoding Phase"
        OrigVector["Original Vector<br/>float32[dim]"]
        EncodeOne["EncodeOne(vector, codes)<br/>Quantize to compressed format"]
        CompressedCode["Compressed Code<br/>uint8_t[code_size]"]
        OrigVector --> EncodeOne
        EncodeOne --> CompressedCode
    end
    
    subgraph "Search Phase"
        QueryVector["Query Vector"]
        ProcessQuery["ProcessQuery(query)<br/>Preprocess for fast computation"]
        ProcessedQuery["Processed Query<br/>e.g., SQ8: quantized query"]
        ComputeDist["Computer::ComputeWithCodes<br/>Batch distance computation<br/>Uses SIMD: SQ8ComputeIP, etc."]
        Distances["Distance Results"]
        
        QueryVector --> ProcessQuery
        ProcessQuery --> ProcessedQuery
        ProcessedQuery --> ComputeDist
        CompressedCode --> ComputeDist
        ComputeDist --> Distances
    end
```

**Two-Tier Strategy in HGraph:**

HGraph uses a two-tier quantization strategy to balance search speed and accuracy:

1. **Base Codes** (`basic_flatten_codes_`): Fast approximate search
   - Typically SQ8 or SQ4 for 4-8x compression
   - Used during graph traversal
   - Referenced in [src/algorithm/hgraph.cpp:60-61]()

2. **Precise Codes** (`high_precise_codes_`): High-accuracy reordering
   - Typically FP32 or FP16
   - Used for final top-k reranking
   - Referenced in [src/algorithm/hgraph.cpp:63-65]()

**Quantizer Key Methods:**

| Method | Purpose | Code Reference |
|--------|---------|----------------|
| `Train(data, count)` | Learn quantization parameters from training data | [src/quantization/quantizer.h:44-46]() |
| `EncodeOne(vector, codes)` | Compress single vector to quantized representation | [src/quantization/quantizer.h:52-54]() |
| `EncodeBatch(vectors, codes, count)` | Batch encode multiple vectors | [src/quantization/quantizer.h:62-64]() |
| `DecodeOne(codes, vector)` | Decompress code back to approximate vector | [src/quantization/quantizer.h:73-75]() |
| `ProcessQuery(query, processed)` | Preprocess query for fast distance computation | [src/quantization/quantizer.h:81-83]() |

**Computer Class for Distance Computation:**

The `Computer<T>` class provides optimized batch distance computation for quantized codes:

```cpp
Computer<QuantizerType> computer(quantizer, allocator);
computer.ComputeWithCodes(
    processed_query,  // Preprocessed query
    codes,            // Batch of quantized codes
    count,            // Number of codes
    results           // Output distances
);
```

Implementation reference: [src/quantization/computer.h:38-60]()

Sources: [src/quantization/quantizer.h:28-130](), [src/quantization/computer.h:38-60](), [src/algorithm/hgraph.cpp:60-65](), [tests/test_hgraph.cpp:98-109]()

## Layer 3: I/O and Memory Management

VSAG implements specialized I/O abstractions and memory management to optimize cache utilization, reduce allocation overhead, and support different storage backends.

**I/O Abstraction Hierarchy:**

```mermaid
graph TB
    subgraph "BasicIO CRTP Template"
        BasicIOTemplate["BasicIO<T> CRTP base<br/>read(offset, buf)<br/>write(offset, buf)<br/>resize(new_size)"]
    end
    
    subgraph "Concrete I/O Implementations"
        MemoryIO["MemoryIO<br/>Single contiguous allocation<br/>std::vector<uint8_t> data"]
        BlockIO["MemoryBlockIO<br/>Fixed-size blocks (e.g., 2MB)<br/>std::vector<Block*> blocks"]
        MMapIO["MMap<br/>File-backed memory mapping<br/>mmap() system call"]
    end
    
    subgraph "Storage Use Cases"
        FlattenInterface["FlattenInterface<br/>Vector storage<br/>Uses BasicIO for codes"]
        GraphInterface["GraphInterface<br/>Graph neighbor arrays<br/>Uses BasicIO for edges"]
        ExtraInfoInterface["ExtraInfoInterface<br/>Metadata storage"]
    end
    
    subgraph "Block Management"
        BlockManager["BlockManager<br/>Power-of-2 allocation<br/>resize_increase_count_bit_"]
        BlockAlloc["Allocate blocks in batches<br/>Reduce malloc() calls"]
    end
    
    BasicIOTemplate --> MemoryIO
    BasicIOTemplate --> BlockIO
    BasicIOTemplate --> MMapIO
    
    MemoryIO --> FlattenInterface
    BlockIO --> FlattenInterface
    BlockIO --> GraphInterface
    MMapIO --> FlattenInterface
    
    BlockIO --> BlockManager
    BlockManager --> BlockAlloc
```

**I/O Implementation Comparison:**

| Implementation | Memory Layout | Allocation Strategy | Use Case | Resizing |
|----------------|---------------|---------------------|----------|----------|
| `MemoryIO` | Single contiguous buffer | One `malloc()` | Small datasets, simple access | Copy entire buffer |
| `MemoryBlockIO` | Array of fixed-size blocks | Batch `malloc()` per block | Large dynamic datasets | Allocate new blocks |
| `MMap` | File-backed mapping | `mmap()` system call | Persistent storage, large datasets | Extend file, remap |

**Power-of-2 Block Allocation:**

HGraph uses power-of-2 allocation to reduce fragmentation and optimize for dynamic growth:

```mermaid
graph LR
    subgraph "Resize Strategy"
        CurrentSize["Current Size<br/>e.g., 1000 vectors"]
        CalcNextSize["next_multiple_of_power_of_two<br/>resize_increase_count_bit_ = 10<br/>increase = 2^10 = 1024"]
        NextSize["Next Size<br/>= 2048 vectors (2 * 1024)"]
        AllocBlocks["Allocate Blocks<br/>block_size = 2MB<br/>allocate enough blocks"]
        
        CurrentSize --> CalcNextSize
        CalcNextSize --> NextSize
        NextSize --> AllocBlocks
    end
```

**HGraph Block Size Calculation:**

The block size is determined by the maximum of all component sizes:

```cpp
auto block_size_per_vector = basic_flatten_codes_->code_size_;
block_size_per_vector = std::max(
    block_size_per_vector,
    static_cast<uint32_t>(bottom_graph_->maximum_degree_ * sizeof(InnerIdType))
);
if (use_reorder_) {
    block_size_per_vector = std::max(block_size_per_vector, high_precise_codes_->code_size_);
}
```

Reference: [src/algorithm/hgraph.cpp:73-80]()

**Cache Optimization Techniques:**

1. **Cache-line Alignment:** 64-byte alignment for AVX512 operations
   - Macro: `PORTABLE_ALIGN64` [src/simd/avx512.cpp:24-25]()
   - Ensures vectors align with CPU cache lines

2. **Software Prefetch:** Explicit prefetch instructions
   - Used in graph traversal to prefetch neighbors
   - Reduces memory access latency

3. **Contiguous Storage:** Block-based allocation maintains locality
   - Vectors within a block are contiguous
   - Improves sequential access performance

**Memory Estimation:**

HGraph provides memory estimation for capacity planning:

```cpp
uint64_t EstimateMemory(uint64_t num_elements) const;
```

Calculation includes:
- Base codes: `basic_flatten_codes_->code_size_ * element_count`
- Bottom graph: `(bottom_graph_->maximum_degree_ + 1) * sizeof(InnerIdType) * element_count`
- Precise codes (if reordering): `high_precise_codes_->code_size_ * element_count`
- Label map: `element_count * (sizeof(std::pair<LabelType, InnerIdType>) + 2 * sizeof(void*))`

Reference: [src/algorithm/hgraph.cpp:897-944]()

For detailed memory management documentation, see [Section 4.3: Memory Management](#4.3).

Sources: [src/algorithm/hgraph.cpp:73-103](), [src/algorithm/hgraph.cpp:897-944](), [src/simd/avx512.cpp:24-25]()

## Cross-Cutting Optimization: Partitioning Strategies

Beyond the three core optimization layers, VSAG employs intelligent partitioning strategies to reduce search space and improve query performance. These strategies are index-specific optimizations that work in conjunction with the three layers.

**Partitioning Approaches in VSAG:**

```mermaid
graph TB
    subgraph "IVF Partitioning Classes"
        PartitionInterface["Partition base interface<br/>ClassifyDatas(vectors, partitions)<br/>GetClusterDistance(query)"]
        NearestPartition["IVFNearestPartition<br/>Assign to nearest centroid<br/>Uses L2 or IP distance"]
        GNOIMIPartition["GNOIMIPartition<br/>Multi-assignment strategy<br/>Vector in multiple buckets"]
    end
    
    subgraph "IVF Bucket Structure"
        Centroids["Cluster Centroids<br/>Learned via k-means<br/>num_clusters = nlist"]
        Buckets["Buckets (Inverted Lists)<br/>bucket_id -> vector_ids<br/>Store quantized codes"]
        Search["Bucket Selection<br/>Select top nprobe buckets<br/>by distance to query"]
    end
    
    subgraph "SINDI Window Partitioning"
        SINDIIndex["SINDI sparse index"]
        Windows["Windows<br/>Partition by term ranges<br/>window_size parameter"]
        InvertedLists["Term Inverted Lists<br/>term_id -> posting list<br/>SparseTermDataCell"]
    end
    
    PartitionInterface --> NearestPartition
    PartitionInterface --> GNOIMIPartition
    NearestPartition --> Centroids
    Centroids --> Buckets
    Buckets --> Search
    
    SINDIIndex --> Windows
    Windows --> InvertedLists
```

**IVF Partition Parameters:**

| Parameter | Purpose | Impact on Performance | Typical Values |
|-----------|---------|----------------------|----------------|
| `nlist` | Number of clusters/buckets | More partitions = finer granularity | 256-4096 |
| `nprobe` | Number of buckets to search | Higher = better recall, slower search | 8-128 |
| `partition_type` | Assignment strategy | Nearest vs. multi-assignment | `nearest`, `gnoimi` |

**SINDI Partition Parameters:**

| Parameter | Purpose | Impact on Performance | Typical Values |
|-----------|---------|----------------------|----------------|
| `window_size` | Terms per window | Larger = more candidates per query | 4-16 |
| `term_limit` | Max terms to process | Controls recall-latency trade-off | 100-1000 |

**Partitioning Search Flow:**

```mermaid
graph LR
    subgraph "IVF Search"
        Query["Query Vector"]
        ComputeDist["Compute distances to centroids<br/>FP32ComputeIP(query, centroid)"]
        SelectBuckets["Select top nprobe buckets<br/>by distance"]
        ScanBuckets["Scan selected buckets<br/>distance computation on codes"]
        Results["Top-k results"]
        
        Query --> ComputeDist
        ComputeDist --> SelectBuckets
        SelectBuckets --> ScanBuckets
        ScanBuckets --> Results
    end
```

**Performance Impact:**

- **Complexity Reduction:** Reduces search space from O(N) to O(N/nlist * nprobe)
- **Cache Efficiency:** Scanning fewer buckets improves cache hit rate
- **Parallelization:** Independent bucket scans can be parallelized
- **Memory Access:** Clustered data improves memory access patterns

**Integration with Three-Layer Stack:**

1. **SIMD Layer:** Centroid distance computation uses `FP32ComputeIP`
2. **Quantization Layer:** Bucket vectors stored as quantized codes (SQ8, PQ)
3. **I/O Layer:** Buckets stored using `MemoryBlockIO` for efficient access

For detailed partitioning implementation documentation, see [Section 4.2: Partitioning Strategies](#4.2).

Sources: High-level system diagrams (Diagram 2), [README.md:116-118]()

## Performance Testing and Benchmarking

VSAG includes comprehensive benchmarking infrastructure to validate and measure performance improvements:

### SIMD Benchmark Framework

The testing framework in [src/simd/rabitq_simd_test.cpp]() provides systematic performance evaluation:

- Accuracy testing across all SIMD implementations
- Performance benchmarks using Catch2 benchmark framework
- Cross-platform validation (x86, ARM, generic)
- Automated testing of optimization correctness

**Benchmark Example Structure:**
```cpp
BENCHMARK_ADVANCED("avx512::RaBitQFloatBinaryIP") {
    for (int i = 0; i < count; ++i) {
        avx512::RaBitQFloatBinaryIP(query, bits, dim, inv_sqrt_d);
    }
    return;
}
```

Sources: [src/simd/rabitq_simd_test.cpp:176-204](), [src/simd/rabitq_simd_test.cpp:87-116]()

---

