<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · extra page Vector Quantization and Compression · fetched 2026-11-19 -->

# Vector Quantization and Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/repos/db/vector/cache/cache.go](adapters/repos/db/vector/cache/cache.go)
- [adapters/repos/db/vector/cache/sharded_lock_cache.go](adapters/repos/db/vector/cache/sharded_lock_cache.go)
- [adapters/repos/db/vector/cache/sharded_lock_cache_test.go](adapters/repos/db/vector/cache/sharded_lock_cache_test.go)
- [adapters/repos/db/vector/compressionhelpers/binary_quantization.go](adapters/repos/db/vector/compressionhelpers/binary_quantization.go)
- [adapters/repos/db/vector/compressionhelpers/binary_quantization_test.go](adapters/repos/db/vector/compressionhelpers/binary_quantization_test.go)
- [adapters/repos/db/vector/compressionhelpers/binary_rotational_quantization.go](adapters/repos/db/vector/compressionhelpers/binary_rotational_quantization.go)
- [adapters/repos/db/vector/compressionhelpers/binary_rotational_quantization_test.go](adapters/repos/db/vector/compressionhelpers/binary_rotational_quantization_test.go)
- [adapters/repos/db/vector/compressionhelpers/compression_distance_bag.go](adapters/repos/db/vector/compressionhelpers/compression_distance_bag.go)
- [adapters/repos/db/vector/compressionhelpers/compression_distance_bag_test.go](adapters/repos/db/vector/compressionhelpers/compression_distance_bag_test.go)
- [adapters/repos/db/vector/compressionhelpers/compression_test.go](adapters/repos/db/vector/compressionhelpers/compression_test.go)
- [adapters/repos/db/vector/compressionhelpers/fast_rotation.go](adapters/repos/db/vector/compressionhelpers/fast_rotation.go)
- [adapters/repos/db/vector/compressionhelpers/parallel_iterator.go](adapters/repos/db/vector/compressionhelpers/parallel_iterator.go)
- [adapters/repos/db/vector/compressionhelpers/parallel_iterator_test.go](adapters/repos/db/vector/compressionhelpers/parallel_iterator_test.go)
- [adapters/repos/db/vector/compressionhelpers/product_quantization.go](adapters/repos/db/vector/compressionhelpers/product_quantization.go)
- [adapters/repos/db/vector/compressionhelpers/product_quantization_test.go](adapters/repos/db/vector/compressionhelpers/product_quantization_test.go)
- [adapters/repos/db/vector/compressionhelpers/quantizer.go](adapters/repos/db/vector/compressionhelpers/quantizer.go)
- [adapters/repos/db/vector/compressionhelpers/rotational_quantization.go](adapters/repos/db/vector/compressionhelpers/rotational_quantization.go)
- [adapters/repos/db/vector/compressionhelpers/rotational_quantization_test.go](adapters/repos/db/vector/compressionhelpers/rotational_quantization_test.go)
- [adapters/repos/db/vector/compressionhelpers/scalar_quantization.go](adapters/repos/db/vector/compressionhelpers/scalar_quantization.go)
- [adapters/repos/db/vector/compressionhelpers/scalar_quantization_test.go](adapters/repos/db/vector/compressionhelpers/scalar_quantization_test.go)
- [adapters/repos/db/vector/datasets/datareader.go](adapters/repos/db/vector/datasets/datareader.go)
- [adapters/repos/db/vector/flat/quantizer.go](adapters/repos/db/vector/flat/quantizer.go)
- [adapters/repos/db/vector/hnsw/flat_search.go](adapters/repos/db/vector/hnsw/flat_search.go)
- [adapters/repos/db/vector/hnsw/heuristic.go](adapters/repos/db/vector/hnsw/heuristic.go)
- [adapters/repos/db/vector/hnsw/pools.go](adapters/repos/db/vector/hnsw/pools.go)
- [adapters/repos/db/vector/hnsw/search_with_max_dist.go](adapters/repos/db/vector/hnsw/search_with_max_dist.go)
- [adapters/repos/db/vector/testinghelpers/helpers.go](adapters/repos/db/vector/testinghelpers/helpers.go)
- [entities/interval/backoff.go](entities/interval/backoff.go)
- [entities/interval/backoff_test.go](entities/interval/backoff_test.go)
- [entities/vectorindex/hnsw/bq_config.go](entities/vectorindex/hnsw/bq_config.go)
- [test/acceptance_with_python/test_stats_hnsw.py](test/acceptance_with_python/test_stats_hnsw.py)

</details>



This page documents the implementations of vector quantization and compression techniques in Weaviate, specifically focusing on Product Quantization (PQ), Scalar Quantization (SQ), Binary Quantization (BQ), and Rotational Quantization (RQ). These techniques are implemented in multiple components: `compressionhelpers`, `distancers`, and vector caches. They reduce the memory footprint of vector data, enabling efficient storage and faster distance computations in high-dimensional spaces.

---

## Overview

Weaviate's vector indexes employ quantization schemes to compress vector data before storage and similarity search. Quantization transforms floating-point vectors into compact codes, often with reduced precision or dimensionality, supporting fast approximate nearest neighbor (ANN) search. The main quantization implementations covered here are:

- **Binary Quantization (BQ) and Binary Rotational Quantization (BRQ)**
- **Rotational Quantization (RQ)**
- **Product Quantization (PQ)**

These quantizers are integrated with distance computation and caching layers, allowing Weaviate to store compressed vectors efficiently, while supporting fast and accurate distance computations at query time.

---

## 1. Quantization Implementations

### 1.1 Binary Rotational Quantization

- Implemented as the `BinaryRotationalQuantizer` struct in `compressionhelpers/binary_rotational_quantization.go`.
- It applies multiple rounds of orthogonal rotation (`FastRotation`) to input vectors before binarizing.
- The encoded form stores vectors as packed bits in uint64 slices (`RQOneBitCode`), with additional metadata (e.g., squared norm and quantization step).
- The rotation helps decorrelate dimensions, improving binarization quality.
- Key methods:
  - `NewBinaryRotationalQuantizer(inputDim int, seed uint64, distancer distancer.Provider) (*BinaryRotationalQuantizer, error)` creates a new quantizer with random rotations.
  - `Encode(x []float32) []uint64` compresses input vectors to binary codes.
  - `Decode(compressed []uint64) []float32` reconstructs approximate vectors by unrotating the decoded bits.
  - Metadata stored in the compressed codes supports unbiased distance estimation.

```mermaid
flowchart LR
  subgraph BRQ["BinaryRotationalQuantizer (binary_rotational_quantization.go)"]
    BRQ_New["NewBinaryRotationalQuantizer()"]
    BRQ_Encode["Encode(x []float32) []uint64"]
    BRQ_Decode["Decode(compressed []uint64) []float32"]
    BRQ_Data["Data() compression.RQData"]
  end

  InputVector["Input Vector (float32[])"] --> BRQ_New
  BRQ_New --> BRQ_Encode
  BRQ_Encode --> CompressedCode["Compressed Binary Code (uint64[])"]
  CompressedCode --> BRQ_Decode
  BRQ_Decode --> ApproxVector["Output Approximate Vector (float32[])"]

```

Sources: `adapters/repos/db/vector/compressionhelpers/binary_rotational_quantization.go:31-225`()

---

### 1.2 Rotational Quantization (RQ)

- Implemented as the `RotationalQuantizer` struct in `compressionhelpers/rotational_quantization.go`.
- Extends the binary rotational quantization approach to multi-bit codes, parameterized by bits per entry.
- Also uses multiple rounds of orthogonal rotation before uniform quantization into discrete levels.
- Compressed vectors are represented as byte slices (`RQCode`), with metadata fields `Lower`, `Step`, `CodeSum`, and `Norm2` for efficient distance computations.
- Key functions:
  - `NewRotationalQuantizer(inputDim int, seed uint64, bits int, distancer distancer.Provider) *RotationalQuantizer` creates a new quantizer with a specified number of bits per dimension.
  - `Encode(x []float32) []byte` compresses input vectors into quantized byte codes.
  - `Decode(compressed []byte) []float32` reconstructs vectors by unrotating quantized codes.
  - Efficient dot products / distances are computed by combining the rotation and quantization metadata.

```mermaid
flowchart LR
  subgraph RQ["RotationalQuantizer (rotational_quantization.go)"]
    RQ_New["NewRotationalQuantizer()"]
    RQ_Encode["Encode(x []float32) []byte"]
    RQ_Decode["Decode(compressed []byte) []float32"]
    RQ_Metadata["RQCode Metadata (Lower, Step, CodeSum, Norm2)"]
  end

  InputVector2["Input Vector (float32[])"] --> RQ_New
  RQ_New --> RQ_Encode
  RQ_Encode --> CompressedCode2["Compressed Code (byte[]) + Metadata"]
  CompressedCode2 --> RQ_Decode
  RQ_Decode --> ApproxVector2["Output Approximate Vector (float32[])"]

```

Sources: `adapters/repos/db/vector/compressionhelpers/rotational_quantization.go:26-252`()

---

### 1.3 Product Quantization (PQ)

- Implemented in `compressionhelpers/product_quantization.go`.
- Splits input vectors into segments (sub-vectors) and quantizes each segment independently to its nearest centroid in a learned codebook.
- Each segment is represented by an 8-bit code corresponding to the centroid index.
- Uses precomputed lookup tables (`DistanceLookUpTable`) to compute distances efficiently without full decompression.
- Main struct: `ProductQuantizer` maintains centroids, segment count, and distance measure.
- Key interfaces:
  - `Encode(vec []float32) []byte` encodes input vector into PQ byte codes.
  - `DistanceLookUpTable` supports precomputing query-to-centroid distances for fast lookup.
  - `NewProductQuantizer(cfg ent.PQConfig, distance distancer.Provider, dimensions int, logger logrus.FieldLogger) (*ProductQuantizer, error)` initializes the PQ with training parameters and logger.

```mermaid
flowchart LR
  subgraph PQ["ProductQuantizer (product_quantization.go)"]
    PQ_New["NewProductQuantizer()"]
    PQ_Encode["Encode(vec []float32) []byte"]
    PQ_DistanceLUT["DistanceLookUpTable"]
    PQ_Prerun["PrecomputeTable(queryVec)"]
    PQ_LookUp["LookUp(encoded []byte) float32"]
  end

  InputVectorPQ["Input Vector (float32[])"] --> PQ_New
  PQ_New --> PQ_Encode
  PQ_Encode --> PQ_Compressed["Compressed PQ Codes (byte[])"]
  QueryVec["Query Vector"] --> PQ_Prerun
  PQ_Compressed --> PQ_LookUp
  PQ_Prerun --> PQ_LookUp
  PQ_LookUp --> Distance["Approximate Distance float32"]

```

Sources: `adapters/repos/db/vector/compressionhelpers/product_quantization.go:15-215`()

---

### 1.4 Scalar Quantization (SQ)

- Present but less detailed in the snapshot.
- Compresses vectors by quantizing each component individually without rotations.
- Implemented in package `compressionhelpers` alongside others.
- Used for scenarios requiring low-complexity compression.

---

## 2. Integration with Vector Caches and Distancers

Weaviate uses various caches and distancers to efficiently manage compressed vectors and compute distances during search.

### 2.1 Sharded Lock Caches for Compressed Vectors

- The `shardedLockCache` generic struct in `cache/sharded_lock_cache.go` supports caching vectors of types `float32`, `byte`, or `uint64`.
- Different quantization representations are cached here:
  - `float32` vectors for decompressed vectors.
  - `byte` caches for PQ or RQ compressed byte codes.
  - `uint64` caches for BQ compressed uint64 codes.
- The cache maintains sharded locks for concurrent safe access, supports growth strategies, and background deletion routines.
- Methods:
  - `Preload(id uint64, vec []T)` adds vectors to the cache.
  - `Get(ctx context.Context, id uint64) ([]T, error)` retrieves cached decompressed or compressed vectors.
- The cache integrates with `VectorForID` functions to load from backing storage into cache on demand.

```mermaid
flowchart TB
  subgraph Cache["shardedLockCache[T]")]
    Cache_Preload["Preload(id uint64, vec []T)"]
    Cache_Get["Get(ctx, id uint64) ([]T, error)"]
  end

  BackendStorage["Backing Storage Vector Repository"] -->|Load on cache miss| Cache
  CompressedVectors["PQ/RQ/BQ Compressed Vectors"] --> Cache
  Cache --> Client["Vector Query & Search"]

```

Sources: `adapters/repos/db/vector/cache/sharded_lock_cache.go:33-200`()

---

### 2.2 Compression Distancers

- Each quantizer provides distancer implementations, which efficiently compute distance measures between compressed vectors and/or query vectors.
- For example:
  - `BQDistancer` for binary quantization.
  - `RQDistancer` for rotational quantization.
  - `PQDistancer` for product quantization.
- Distancers implement interfaces to:
  - Compute distance to float query vectors.
  - Compute distance between two compressed vectors.
- These distancers are instantiated for queries using quantizer methods such as `NewQuantizerDistancer()` and `NewCompressedQuantizerDistancer()`.

---

## 3. Data Flow: From Raw Vector to Search

The typical flow for vector quantization and compression in Weaviate includes:

1. **Encoding:**
   - Raw float32 vector input arrives at indexing.
   - The appropriate quantizer (PQ, RQ, or BQ) encodes the vector into compressed byte or bit representation.

2. **Storage and Caching:**
   - The compressed codes are stored in vector repositories (LSM-KV buckets).
   - On retrieval, the compressed vector codes are cached inside `shardedLockCache` typed caches, for fast in-memory access during search.

3. **Distance Computation:**
   - For search queries, query vectors use the quantizer's distancer for distance computations against cached compressed vectors.
   - Distance is computed approximately but efficiently, using precomputed quantizer metadata and lookup tables when applicable.

4. **Decoding (Optional):**
   - Sometimes the approximate vector reconstruction is required, e.g., for returning vectors or rescore steps.
   - Decoding involves un-rotating and dequantizing using quantizer methods.

```mermaid
sequenceDiagram
  participant API as API Layer
  participant Encoder as Quantizers (PQ/RQ/BQ)
  participant Storage as Vector Repository (LSM-KV)
  participant Cache as shardedLockCache
  participant Distancer as Compression Distancers
  participant Query as Search Query

  API->>Encoder: Receive raw vector
  Encoder->>Storage: Store compressed code
  Storage-->>Cache: Fetch compressed code on demand
  Query->>Distancer: Setup distancer with query vector
  Distancer->>Cache: Compute distance to cached compressed vectors
  Distancer-->>Query: Return approximate distances
  Query->>API: Return top results with distances
  
```

---

## 4. Mermaid Diagrams Connecting Concepts to Code Entities

### 4.1 Quantizer Components and Their Interfaces

```mermaid
graph TD
  A["Vector Quantization"]
  A --> B["BinaryRotationalQuantizer (binary_rotational_quantization.go)"]
  A --> C["RotationalQuantizer (rotational_quantization.go)"]
  A --> D["ProductQuantizer (product_quantization.go)"]

  B -.->|Produces| E["Compressed uint64 codes (RQOneBitCode)"]
  C -.->|Produces| F["Compressed byte codes (RQCode)"]
  D -.->|Produces| G["Compressed PQ byte codes"]

  subgraph Distancers
    B -- NewQuantizerDistancer --> H["BQDistancer"]
    C -- NewQuantizerDistancer --> I["RQDistancer"]
    D -- NewQuantizerDistancer --> J["PQDistancer"]
  end

  E --> H
  F --> I
  G --> J

  H --> K["DistanceBetweenCompressedVectors()"]
  I --> K
  J --> K
```

### 4.2 Cache Usage in Vector Indexes

```mermaid
graph TD
  Cache["shardedLockCache (cache/sharded_lock_cache.go)"]
  PQ["ProductQuantizer (compressionhelpers/product_quantization.go)"]
  RQ["RotationalQuantizer (compressionhelpers/rotational_quantization.go)"]
  BRQ["BinaryRotationalQuantizer (compressionhelpers/binary_rotational_quantization.go)"]
  HNSW["hnsw Vector Index (adapters/repos/db/vector/hnsw)"]
  Search["Vector Search Execution"]

  HNSW --> Cache
  Cache --> PQ
  Cache --> RQ
  Cache --> BRQ
  Search --> Cache
  Search --> PQ
  Search --> RQ
  Search --> BRQ
```

---

## 5. Key Classes and Functions

| Component                                | Key Structs / Functions                     | Purpose                                                                                   | Location                                      |
|-----------------------------------------|--------------------------------------------|-------------------------------------------------------------------------------------------|-----------------------------------------------|
| Binary Rotational Quantization           | `BinaryRotationalQuantizer`, `NewBinaryRotationalQuantizer()`, `Encode()`, `Decode()` | Applies fast rotations and encodes vectors into 1-bit binary codes for compression.        | `compressionhelpers/binary_rotational_quantization.go` [31-225]() |
| Rotational Quantization (RQ)             | `RotationalQuantizer`, `NewRotationalQuantizer()`, `Encode()`, `Decode()`                 | Multi-bit quantization with precomputed metadata for approximate decoding and distances.   | `compressionhelpers/rotational_quantization.go` [26-252]()          |
| Product Quantization (PQ)                 | `ProductQuantizer`, `Encode()`, `DistanceLookUpTable`, `PrecomputeTable()`, `LookUp()`   | Segment-wise quantization using centroids, optimized for fast approximate distance lookup.| `compressionhelpers/product_quantization.go` [12-215]()             |
| Cache                                   | `shardedLockCache[T]`, `NewShardedFloat32LockCache()`, `Get()`, `Preload()`               | Thread-safe caching layer for compressed and decompressed vectors with sharded locking.    | `cache/sharded_lock_cache.go` [33-200]()                           |
| Compression Distancer Interfaces        | `quantizerDistancer`, `NewQuantizerDistancer()`, `Distance()`, `DistanceToFloat()`       | Interface implementations for different quantizers to compute approximate vector distances.| `compressionhelpers/quantizer.go` [15-154]()                      |

---

## Summary

Weaviate's vector compression system uses advanced vector quantization algorithms, including binary and rotational quantizers, and product quantization, to compress high-dimensional vectors efficiently. These are integrated tightly with caching layers and distancers that compute approximate distances without full decompression. This enables Weaviate to maintain high recall in vector search while significantly reducing storage and I/O.

---

Sources:  
- `adapters/repos/db/vector/compressionhelpers/binary_rotational_quantization.go:1-225`  
- `adapters/repos/db/vector/compressionhelpers/rotational_quantization.go:1-252`  
- `adapters/repos/db/vector/compressionhelpers/product_quantization.go:1-215`  
- `adapters/repos/db/vector/cache/sharded_lock_cache.go:1-200`  
- `adapters/repos/db/vector/compressionhelpers/quantizer.go:1-154`()

---

