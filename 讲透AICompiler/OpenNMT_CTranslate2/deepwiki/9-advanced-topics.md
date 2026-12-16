<!-- source: DeepWiki mcp.deepwiki.com · repo OpenNMT/CTranslate2 · page 9 Advanced Topics · fetched 2026-11-17 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/decoding.md](docs/decoding.md)
- [docs/environment_variables.md](docs/environment_variables.md)
- [docs/performance.md](docs/performance.md)
- [include/ctranslate2/decoding.h](include/ctranslate2/decoding.h)
- [include/ctranslate2/translator.h](include/ctranslate2/translator.h)
- [src/cuda/allocator.cc](src/cuda/allocator.cc)
- [src/decoding.cc](src/decoding.cc)
- [src/translator.cc](src/translator.cc)
- [tests/translator_test.cc](tests/translator_test.cc)

</details>



This page documents advanced features in CTranslate2, focusing on four key areas: decoding strategies for controlling generation, batch processing for optimizing throughput, tensor parallelism for scaling to large models, and performance benchmarking for system tuning. These topics build on the core APIs described in [Core Components](#2) and the model representations in [Model Architecture](#3).

## Decoding Strategies

CTranslate2 implements multiple search strategies for sequence generation, controlled through the `DecodingOptions` struct [include/ctranslate2/decoding.h:139-166](). The primary strategies are beam search and greedy search, with additional sampling methods for randomized generation.

### Search Strategy Selection

The `SearchStrategy` interface [include/ctranslate2/decoding.h:32-52]() defines the contract for decoding algorithms. Strategy selection occurs in the `decode` function [src/decoding.cc:1066-1088]():

| Condition | Selected Strategy | Implementation |
|-----------|------------------|----------------|
| `beam_size == 1 && prefix_bias_beta == 0` | Greedy Search | `GreedySearch` [include/ctranslate2/decoding.h:107-136]() |
| `beam_size > 1 || prefix_bias_beta > 0` | Beam Search | `BeamSearch` [include/ctranslate2/decoding.h:54-86]() |

For details, see [Decoding Strategies](#9.1).

### Prefix Biasing and Constraints

Prefix biasing guides generation toward a target prefix via the `BiasedDecoder` [include/ctranslate2/decoding.h:88-104]() when `prefix_bias_beta > 0` [src/decoding.cc:476-482](). This allows for autocompletion and forced translation starts while still permitting the model to diverge if confidence is high [docs/decoding.md:82-115]().

Length constraints are enforced by disabling the end-of-sequence token in `apply_min_length` [src/decoding.cc:384-408]() and forcing termination in `is_last_step` [src/decoding.cc:377-382]().

Sources: [src/decoding.cc:377-408](), [include/ctranslate2/decoding.h:139-166](), [docs/decoding.md:82-115]()

## Batch Processing and Asynchronous Execution

CTranslate2's batch processing system balances throughput and latency through the `ReplicaPool` template and an asynchronous execution model.

### ReplicaPool Architecture

The `Translator` class inherits from `ReplicaPool<models::SequenceToSequenceReplica>` [include/ctranslate2/translator.h:26-28](), which manages a thread pool of model replicas. Each replica runs inference independently on assigned batches.

**Replica to Code Entity Mapping:**

```mermaid
graph TD
    "User API"["Translator::translate_batch_async"] --> "Helper"["ReplicaPoolHelper::post_examples"]
    "Helper" --> "Pool"["ReplicaPool<ReplicaT>::post"]
    "Pool" --> "Queue"["std::queue<Job>"]
    "Queue" --> "Worker"["Worker Thread"]
    "Worker" --> "Replica"["models::SequenceToSequenceReplica"]
    "Replica" --> "Run"["run_translation"]
```

### Synchronous vs Asynchronous APIs

Synchronous methods like `translate_batch` [src/translator.cc:62-73]() are blocking wrappers around `translate_batch_async` [src/translator.cc:15-28](). The asynchronous API returns a `std::future<TranslationResult>` [include/ctranslate2/translator.h:30-34](), allowing users to overlap input processing with model execution.

For details, see [Batch Processing and Asynchronous Execution](#9.2).

Sources: [src/translator.cc:15-73](), [include/ctranslate2/translator.h:26-34](), [include/ctranslate2/replica_pool.h]()

## Tensor Parallelism

Tensor parallelism distributes model weights across multiple GPUs using NCCL, enabling inference on models that exceed single-GPU memory capacity.

### Model Loading and Communication

When `device_index` contains multiple values, the model loader creates multiple replicas and initializes a `NCCLComm` [src/ops/nccl_ops.cc](). Weights are sharded across devices, typically splitting attention projections and FFN layers along their inner or outer dimensions.

**Tensor Parallel Execution Flow:**

```mermaid
sequenceDiagram
    participant B as "Input Batch"
    participant G0 as "GPU 0 (Rank 0)"
    participant G1 as "GPU 1 (Rank 1)"
    participant N as "NCCL AllReduce"
    
    B->>G0: Forward Shard 0
    B->>G1: Forward Shard 1
    G0->>N: partial_result_0
    G1->>N: partial_result_1
    N->>G0: combined_result
    N->>G1: combined_result
```

For details, see [Tensor Parallelism](#9.3).

Sources: [src/ops/nccl_ops.cc](), [include/ctranslate2/models/model.h](), [src/cuda/allocator.cc:125-137]()

## Performance Benchmarking and Profiling

CTranslate2 provides specialized tools and environment variables for tuning system performance across different hardware backends.

### Hardware Optimization

Performance can be tuned using environment variables:
- `CT2_CUDA_ALLOCATOR`: Selects between `cuda_malloc_async` and `cub_caching` [docs/environment_variables.md:16-22]().
- `CT2_FORCE_CPU_ISA`: Forces a specific instruction set (e.g., `AVX512`) [docs/environment_variables.md:54-62]().
- `CT2_PACKED_GEMM`: Enables weight pre-packing for Intel MKL [docs/environment_variables.md:67-70]().

### CPU and GPU Recommendations

For CPU, `int8` quantization and AVX512 are recommended [docs/performance.md:7-8](). For GPU, utilizing Tensor Cores (Compute Capability >= 7.0) and larger batch sizes is critical for throughput [docs/performance.md:15-17]().

For details, see [Performance Benchmarking and Profiling](#9.4).

Sources: [docs/performance.md:1-36](), [docs/environment_variables.md:1-90](), [src/cuda/allocator.cc:144-169]()

---

