<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/vsag · page 7 Usage Examples · fetched 2026-11-22 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hnswlib/algorithm_interface.h](src/algorithm/hnswlib/algorithm_interface.h)
- [src/algorithm/hnswlib/hnswalg.cpp](src/algorithm/hnswlib/hnswalg.cpp)
- [src/algorithm/hnswlib/hnswalg.h](src/algorithm/hnswlib/hnswalg.h)
- [src/algorithm/hnswlib/hnswalg_static.h](src/algorithm/hnswlib/hnswalg_static.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/hnsw.cpp](src/index/hnsw.cpp)
- [src/index/hnsw.h](src/index/hnsw.h)
- [src/index/hnsw_test.cpp](src/index/hnsw_test.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/fixtures/fixtures.cpp](tests/fixtures/fixtures.cpp)
- [tests/fixtures/fixtures.h](tests/fixtures/fixtures.h)
- [tests/fixtures/test_dataset.cpp](tests/fixtures/test_dataset.cpp)
- [tests/fixtures/test_dataset.h](tests/fixtures/test_dataset.h)
- [tests/fixtures/test_dataset_pool.cpp](tests/fixtures/test_dataset_pool.cpp)
- [tests/fixtures/test_dataset_pool.h](tests/fixtures/test_dataset_pool.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_index_old.cpp](tests/test_index_old.cpp)

</details>



This document provides practical examples demonstrating how to use the vsag library for vector similarity search. It covers common usage patterns from basic index operations to advanced features and performance optimization techniques.

**Scope**: This page focuses on code-level usage patterns and API examples. For detailed API documentation, see [API Reference](#6). For understanding the underlying architecture, see [Core Concepts](#1.2) and [Index Algorithms](#2).

**Related Pages**:
- [Getting Started](#1.1) - Initial setup and installation
- [Parameters and Configuration](#6.4) - Comprehensive parameter reference
- [Index Algorithms](#2) - Detailed algorithm documentation

---

## Basic Index Operations Workflow

The following diagram illustrates the typical lifecycle of working with a vsag index, mapping to the actual API methods:

```mermaid
flowchart TB
    Start["Application Start"]
    CreateIndex["Factory::CreateIndex()<br/>Create Index Instance"]
    Train["Index::Train()<br/>(Optional for some types)"]
    Build["Index::Build()<br/>Bulk Insert Vectors"]
    Add["Index::Add()<br/>Incremental Insert"]
    Search["Index::KnnSearch()<br/>Query Similar Vectors"]
    Serialize["Index::Serialize()<br/>Save to Disk"]
    Deserialize["Index::Deserialize()<br/>Load from Disk"]
    End["Application End"]
    
    Start --> CreateIndex
    CreateIndex --> Train
    Train --> Build
    CreateIndex --> Deserialize
    Build --> Search
    Build --> Add
    Add --> Search
    Search --> Search
    Search --> Serialize
    Deserialize --> Search
    Serialize --> End
    Search --> End
    
    style CreateIndex fill:#f9f9f9
    style Build fill:#f9f9f9
    style Search fill:#f9f9f9
```

Sources: [include/vsag/index.h:59-436](), [src/index/index_impl.h:30-50]()

---

## Creating and Building an Index

### Factory Pattern for Index Creation

The vsag library uses the `Factory::CreateIndex()` method to instantiate indexes. Parameters are provided as JSON strings that map to internal configurations.

**Index Creation Pattern** (from test code):

```cpp
// Parameter structure used in tests
auto index_parameters = R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "base_quantization_type": "sq8"
    }
})";

// Factory method creates the index
auto index = vsag::Factory::CreateIndex("hgraph", index_parameters);
```

Sources: [tests/test_hgraph.cpp:475-478](), [tests/test_index.cpp:48-55]()

### Parameter Mapping Architecture

The following shows how external JSON parameters are mapped to internal parameter objects:

```mermaid
flowchart LR
    UserJSON["User JSON String<br/>{dim, metric_type, index_param}"]
    Factory["Factory::CreateIndex()"]
    Mapping["CheckAndMappingExternalParam()"]
    InternalParam["Internal Parameter Objects<br/>HGraphParameter<br/>HnswParameters"]
    IndexImpl["IndexImpl&lt;T&gt;<br/>Template Wrapper"]
    InnerIndex["InnerIndexInterface<br/>Actual Implementation"]
    
    UserJSON --> Factory
    Factory --> Mapping
    Mapping --> InternalParam
    InternalParam --> IndexImpl
    IndexImpl --> InnerIndex
    
    style Mapping fill:#f9f9f9
    style InternalParam fill:#f9f9f9
```

**Key Parameter Mapping Methods**:
- `HGraph::CheckAndMappingExternalParam()` [src/algorithm/hgraph.cpp:133-505]()
- `HNSW::CheckAndMappingExternalParam()` [src/index/hnsw.cpp:656-830]()

Sources: [src/index/index_impl.h:35-40](), [src/algorithm/hgraph.h:50-52]()

---

## Building Index with Vectors

### Build Operation Flow

The `Build()` method performs bulk insertion of vectors. The actual implementation varies by index type:

| Index Type | Build Method | Train Required | Supports Concurrent Build |
|------------|--------------|----------------|---------------------------|
| HGraph | `HGraph::Build()` | Optional | Yes (controlled by `build_thread_count`) |
| HNSW | `HNSW::build()` | No | No |
| IVF | `IVF::Build()` | Yes (for clustering) | Yes |
| Pyramid | `Pyramid::Build()` | No | Yes |
| BruteForce | `BruteForce::Build()` | No | No |

**Build Pattern from Tests**:

```cpp
// Dataset preparation
auto base = vsag::Dataset::Make();
base->NumElements(num_vectors)
    ->Dim(dim)
    ->Ids(ids.get())
    ->Float32Vectors(vectors.get())
    ->Owner(false);

// Build returns failed IDs
auto result = index->Build(base);
if (result.has_value()) {
    auto failed_ids = result.value();  // IDs that failed to insert
    // Check if index has expected number of elements
    assert(index->GetNumElements() == num_vectors - failed_ids.size());
}
```

Sources: [tests/test_index.cpp:58-71](), [src/algorithm/hgraph.cpp:117-130]()

### Training Before Build

Some index types (e.g., quantized indexes) benefit from training:

```cpp
// Optional training step
index->Train(training_dataset);

// Then build with actual data
index->Build(base_dataset);
```

Sources: [tests/test_index.cpp:342-343](), [src/algorithm/hgraph.cpp:105-114]()

---

## Incremental Insertion

### Add Operation

The `Add()` method supports incremental insertion after index construction:

**Supported Index Types**:
- HGraph: ✓ (supports `SUPPORT_ADD_AFTER_BUILD`)
- HNSW: ✓ (supports `SUPPORT_ADD_AFTER_BUILD`)
- IVF: Limited
- Pyramid: ✓
- BruteForce: ✓

**Add Pattern**:

```cpp
// Add single vector
auto data_one = vsag::Dataset::Make();
data_one->Dim(dim)
    ->Ids(ids + j)
    ->NumElements(1)
    ->Float32Vectors(vectors + j * dim)
    ->Owner(false);

auto add_result = index->Add(data_one);
if (add_result.has_value()) {
    auto failed = add_result.value();
    // Check for duplicates or errors
}
```

Sources: [tests/test_index.cpp:308-323](), [src/algorithm/hgraph.cpp:652-738]()

### Continue Add Pattern

The following diagram shows the typical pattern for building an index incrementally:

```mermaid
flowchart TB
    Dataset["Full Dataset<br/>N vectors"]
    Split["Split Dataset<br/>temp_count = N/2"]
    BuildFirst["Build with First Half<br/>index->Build(temp_dataset)"]
    Loop["For each remaining vector"]
    AddOne["Add Single Vector<br/>index->Add(data_one)"]
    CheckCount["Verify Count<br/>index->GetNumElements()"]
    
    Dataset --> Split
    Split --> BuildFirst
    BuildFirst --> Loop
    Loop --> AddOne
    AddOne --> CheckCount
    CheckCount --> Loop
    
    style BuildFirst fill:#f9f9f9
    style AddOne fill:#f9f9f9
```

Sources: [tests/test_index.cpp:289-325]()

---

## Search Operations

### KNN Search

The `KnnSearch()` method retrieves the k nearest neighbors for a query vector.

**Search Parameter Structure**:

| Index Type | Key Parameters | Default Values |
|------------|----------------|----------------|
| HGraph | `ef_search` | 100 |
| HNSW | `ef_search` | 100 |
| IVF | `nprobe` | 10 |
| Pyramid | `ef_search` | 100 |

**Basic Search Pattern**:

```cpp
// Prepare query
auto query = vsag::Dataset::Make();
query->NumElements(1)
    ->Dim(dim)
    ->Float32Vectors(query_vector)
    ->Owner(false);

// Search parameters
std::string search_params = R"({
    "hgraph": {
        "ef_search": 200
    }
})";

// Perform search
int64_t k = 10;
auto result = index->KnnSearch(query, k, search_params);

if (result.has_value()) {
    auto dataset = result.value();
    const int64_t* result_ids = dataset->GetIds();
    const float* distances = dataset->GetDistances();
    int64_t result_count = dataset->GetDim();
}
```

Sources: [tests/test_index.cpp:405-442](), [src/algorithm/hgraph.cpp:741-761]()

### Range Search

Range search retrieves all vectors within a specified distance radius:

```cpp
// Range search with radius
float radius = 0.5;
int64_t limited_size = 100;  // Max results, -1 for unlimited

auto result = index->RangeSearch(query, radius, search_params, limited_size);

if (result.has_value()) {
    auto dataset = result.value();
    // Process results within radius
}
```

Sources: [tests/test_index.cpp:446-489](), [src/algorithm/hgraph.cpp:997-1048]()

---

## Filtering and Attribute Search

### Filter Types Hierarchy

```mermaid
flowchart TB
    Filter["vsag::Filter<br/>Base Interface"]
    BlackListFilter["BlackListFilter<br/>ID-based filtering"]
    InnerIdWrapperFilter["InnerIdWrapperFilter<br/>External→Internal ID mapping"]
    ExtraInfoWrapperFilter["ExtraInfoWrapperFilter<br/>Extra info filtering"]
    AttributeFilter["AttributeInvertedInterface<br/>Attribute-based filtering"]
    
    Filter --> BlackListFilter
    Filter --> InnerIdWrapperFilter
    Filter --> ExtraInfoWrapperFilter
    Filter --> AttributeFilter
    
    LambdaFilter["Lambda: std::function&lt;bool(int64_t)&gt;"]
    BitsetFilter["Bitset: BitsetPtr"]
    
    LambdaFilter -.wraps.-> BlackListFilter
    BitsetFilter -.wraps.-> BlackListFilter
    
    style Filter fill:#f9f9f9
    style BlackListFilter fill:#f9f9f9
```

Sources: [include/vsag/filter.h:20-56](), [src/impl/filter/filter_headers.h:1-30]()

### ID-Based Filtering

**Lambda Filter Pattern**:

```cpp
// Define filter function
auto filter_function = [](int64_t id) -> bool {
    // Return true if ID should be EXCLUDED
    return (id % 2 == 0);  // Filter out even IDs
};

// Search with filter
auto result = index->KnnSearch(query, k, search_params, filter_function);
```

**Filter Object Pattern**:

```cpp
class CustomFilter : public vsag::Filter {
public:
    bool CheckValid(int64_t id) const override {
        // Return true if ID is VALID (should be included)
        return id % 2 == 1;  // Include only odd IDs
    }
    
    float ValidRatio() const override {
        return 0.5;  // Hint: ~50% of vectors are valid
    }
};

auto filter = std::make_shared<CustomFilter>();
auto result = index->KnnSearch(query, k, search_params, filter);
```

Sources: [tests/test_index.cpp:492-524](), [tests/test_index.cpp:599-656]()

### Attribute-Based Search

HGraph and Pyramid support attribute-based filtering when `use_attribute_filter` is enabled:

**Configuration**:

```cpp
auto params = R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "use_attribute_filter": true
    }
})";
```

**Using Attributes**:

```cpp
// Add vectors with attributes
vsag::AttributeSet attr_set;
attr_set.attr1 = 100;
attr_set.attr2 = 200;

auto base = vsag::Dataset::Make();
base->NumElements(1)
    ->Dim(dim)
    ->Ids(&id)
    ->Float32Vectors(vector)
    ->AttributeSets(&attr_set)
    ->Owner(false);

index->Add(base);

// Update attributes
vsag::AttributeSet new_attrs;
new_attrs.attr1 = 150;
index->UpdateAttribute(id, new_attrs);
```

Sources: [src/algorithm/inner_index_interface.h:171-174](), [src/datacell/attribute_inverted_interface.h:25-50]()

---

## Iterator Filter Search

Iterator filter search allows incremental result retrieval with filtering:

### Iterator Search Flow

```mermaid
sequenceDiagram
    participant User
    participant Index
    participant IterCtx as IteratorFilterContext
    participant Search as search_one_graph()
    
    User->>Index: KnnSearch(k1, filter, iter_ctx=null)
    Index->>IterCtx: Create new context
    Index->>Search: Search with ef_search
    Search->>IterCtx: Store candidates
    IterCtx-->>Index: Top k1 results
    Index-->>User: Return k1 results
    
    User->>Index: KnnSearch(k2, filter, iter_ctx=existing)
    Index->>IterCtx: Reuse context
    IterCtx-->>Index: Next k2 results
    Index-->>User: Return k2 results
    
    User->>Index: KnnSearch(k3, filter, iter_ctx, is_last=true)
    Index->>IterCtx: Final retrieval
    IterCtx-->>Index: Final k3 results
    Index-->>User: Return k3 results
    User->>IterCtx: Delete context
```

**Iterator Pattern**:

```cpp
// First search - creates context
vsag::IteratorContext* filter_ctx = nullptr;
int64_t first_k = 10;

auto res1 = index->KnnSearch(query, first_k, search_params, 
                              filter, filter_ctx, false);

// Second search - reuses context
int64_t second_k = 10;
auto res2 = index->KnnSearch(query, second_k, search_params,
                              filter, filter_ctx, false);

// Final search
int64_t third_k = 10;
auto res3 = index->KnnSearch(query, third_k, search_params,
                              filter, filter_ctx, true);  // is_last=true

// Clean up
delete filter_ctx;
```

Sources: [tests/test_index.cpp:527-595](), [src/algorithm/hgraph.cpp:764-894]()

---

## Serialization and Deserialization

### Serialization Methods

vsag supports multiple serialization approaches:

| Method | Use Case | Key Class |
|--------|----------|-----------|
| BinarySet | In-memory serialization | `BinarySet` |
| File Stream | Direct file I/O | `std::ofstream` / `std::ifstream` |
| ReaderSet | Custom I/O backends | `ReaderSet` |
| Write Function | Callback-based writing | `WriteFuncType` |

### BinarySet Pattern

```cpp
// Serialize to BinarySet
auto binary_set = index->Serialize();
if (binary_set.has_value()) {
    auto bs = binary_set.value();
    // BinarySet contains multiple Binary objects
    // Can be stored, transmitted, etc.
}

// Deserialize from BinarySet
auto new_index = vsag::Factory::CreateIndex("hgraph", params);
auto deserialize_result = new_index->Deserialize(bs);

// Verify deserialized index
assert(new_index->GetNumElements() == original_count);
```

Sources: [src/algorithm/inner_index_interface.cpp:128-148](), [src/algorithm/inner_index_interface.cpp:160-194]()

### File Stream Pattern

```cpp
// Serialize to file
std::ofstream out_file("index.bin", std::ios::binary);
auto serialize_result = index->Serialize(out_file);

// Deserialize from file
std::ifstream in_file("index.bin", std::ios::binary);
auto new_index = vsag::Factory::CreateIndex("hgraph", params);
auto deserialize_result = new_index->Deserialize(in_file);
```

Sources: [src/algorithm/inner_index_interface.cpp:199-216]()

### ReaderSet Pattern

The ReaderSet approach allows custom I/O backends (e.g., distributed storage, database):

```cpp
// Custom reader implementation
class CustomReader : public vsag::Reader {
public:
    void Read(uint64_t offset, uint64_t len, void* dest) override {
        // Custom read logic (e.g., from database)
    }
    uint64_t Size() const override {
        // Return total size
    }
};

// Create ReaderSet
vsag::ReaderSet reader_set;
reader_set.Set("hgraph", std::make_shared<CustomReader>());

// Deserialize
auto deserialize_result = index->Deserialize(reader_set);
```

Sources: [src/algorithm/inner_index_interface.cpp:218-241](), [include/vsag/readerset.h:1-50]()

---

## Update Operations

### Update ID

Changes the external ID of a vector without modifying the vector data:

```cpp
int64_t old_id = 100;
int64_t new_id = 200;

auto result = index->UpdateId(old_id, new_id);
if (result.has_value() && result.value()) {
    // Update successful
    assert(index->CheckIdExist(old_id) == false);
    assert(index->CheckIdExist(new_id) == true);
}
```

**Update ID Constraints**:
- Old ID must exist
- New ID must not exist (unless same as old ID)
- Supported by HGraph and HNSW

Sources: [tests/test_index.cpp:92-172](), [src/algorithm/hgraph.cpp:1335-1350]()

### Update Vector

Modifies the vector data while preserving the ID:

```cpp
// Prepare new vector data
auto new_base = vsag::Dataset::Make();
new_base->NumElements(1)
    ->Dim(dim)
    ->Float32Vectors(new_vector_data)
    ->Owner(false);

// Update without force (checks connectivity)
auto result = index->UpdateVector(id, new_base, false);

// Force update (skips connectivity check)
auto force_result = index->UpdateVector(id, new_base, true);
```

**Update Vector Behavior**:
- `force_update=false`: Checks if new vector maintains good graph connectivity
- `force_update=true`: Always updates, may degrade graph quality
- Returns false if update would harm connectivity (when `force_update=false`)

Sources: [tests/test_index.cpp:175-286](), [src/algorithm/hgraph.cpp:1352-1436]()

---

## Advanced Features

### Distance Calculation by ID

Calculate distance between a query vector and vectors in the index by ID:

**Single ID**:

```cpp
float* query_vector = /* ... */;
int64_t target_id = 42;

auto dist_result = index->CalcDistanceById(query_vector, target_id);
if (dist_result.has_value()) {
    float distance = dist_result.value();
}
```

**Batch IDs**:

```cpp
int64_t ids[] = {10, 20, 30, 40, 50};
int64_t count = 5;

auto result = index->CalDistanceById(query_vector, ids, count);
if (result.has_value()) {
    auto dataset = result.value();
    const float* distances = dataset->GetDistances();
    // distances[i] is distance to ids[i]
}
```

Sources: [tests/test_index.cpp:742-773](), [tests/test_index.cpp:777-801]()

### Retrieve Raw Vectors by ID

Retrieve the actual vector data stored in the index:

```cpp
int64_t ids[] = {1, 2, 3, 4, 5};
int64_t count = 5;

auto result = index->GetVectorByIds(ids, count);
if (result.has_value()) {
    auto dataset = result.value();
    const float* vectors = dataset->GetFloat32Vectors();
    int64_t dim = dataset->GetDim();
    // vectors contains count * dim float values
}
```

**Note**: Raw vector retrieval is only available if `store_raw_vector: true` is configured or the index uses uncompressed storage (FP32).

Sources: [src/algorithm/inner_index_interface.cpp:320-348]()

### Extra Info Management

Attach and retrieve arbitrary metadata with vectors:

**Adding with Extra Info**:

```cpp
int64_t extra_info_size = 128;  // bytes per vector

// Configure index
auto params = R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "extra_info_size": 128,
    "index_param": { }
})";

// Add vectors with extra info
char extra_info[128] = {/* metadata */};
auto base = vsag::Dataset::Make();
base->NumElements(1)
    ->Dim(dim)
    ->Ids(&id)
    ->Float32Vectors(vector)
    ->ExtraInfos(extra_info)
    ->Owner(false);

index->Build(base);
```

**Retrieving Extra Info**:

```cpp
int64_t ids[] = {1, 2, 3};
int64_t count = 3;
char* extra_infos = new char[count * extra_info_size];

index->GetExtraInfoByIds(ids, count, extra_infos);
// extra_infos now contains metadata for each ID
```

Sources: [src/algorithm/inner_index_interface.cpp:361-371]()

---

## Performance Tuning

### Index Type Selection Matrix

Choose the appropriate index type based on your requirements:

| Index | Accuracy | Speed | Memory | Updates | Quantization | Best For |
|-------|----------|-------|--------|---------|--------------|----------|
| **HGraph** | ★★★★★ | ★★★★ | ★★★★ | ✓ | SQ8/PQ/RaBitQ | Large-scale, high accuracy |
| **HNSW** | ★★★★ | ★★★★★ | ★★★ | ✓ | None | Fast search, moderate memory |
| **IVF** | ★★★ | ★★★ | ★★★★★ | Limited | SQ8/PQ | Memory constrained |
| **Pyramid** | ★★★★ | ★★★ | ★★★ | ✓ | None | Hierarchical data |
| **BruteForce** | ★★★★★ | ★ | ★★★★★ | ✓ | None | Small datasets, baselines |
| **SINDI** | ★★★★ | ★★★★ | ★★★★ | ✓ | None | Sparse vectors |

Sources: [src/algorithm/hgraph.h:48-384](), [src/index/hnsw.h:61-300]()

### Critical Parameters by Index Type

#### HGraph Parameters

**Build Parameters**:

| Parameter | Default | Range | Impact |
|-----------|---------|-------|--------|
| `max_degree` | 64 | 16-128 | Graph connectivity, search speed vs memory |
| `ef_construction` | 400 | 100-1000 | Build quality vs build time |
| `base_quantization_type` | "fp32" | fp32/sq8/sq4/pq/rabitq | Memory vs accuracy |
| `use_reorder` | false | true/false | Accuracy boost via rerank |
| `build_thread_count` | 10 | 1-100 | Parallel build speed |

**Search Parameters**:

```cpp
std::string search_params = R"({
    "hgraph": {
        "ef_search": 200     // 100-1000, higher = better accuracy
    }
})";
```

Sources: [src/algorithm/hgraph.cpp:416-498](), [tests/test_hgraph.cpp:137-249]()

#### HNSW Parameters

**Build Parameters**:

| Parameter | Default | Range | Impact |
|-----------|---------|-------|--------|
| `max_degree` (M) | 16 | 8-48 | Graph connectivity |
| `ef_construction` | 200 | 100-500 | Build quality |
| `use_conjugate_graph` | false | true/false | Improved recall |

**Search Parameters**:

```cpp
std::string search_params = R"({
    "hnsw": {
        "ef_search": 100,           // Higher = better recall
        "use_conjugate_graph_search": true
    }
})";
```

Sources: [src/index/hnsw.cpp:656-830](), [src/index/hnsw.h:63-76]()

### Quantization Selection

#### Quantization Types Comparison

```mermaid
graph TB
    FP32["FP32<br/>No compression<br/>100% accuracy<br/>4 bytes/dim"]
    SQ8["SQ8<br/>8-bit scalar<br/>~95% accuracy<br/>1 byte/dim"]
    SQ4["SQ4<br/>4-bit scalar<br/>~90% accuracy<br/>0.5 bytes/dim"]
    PQ["PQ<br/>Product quantization<br/>~90% accuracy<br/>configurable"]
    RaBitQ["RaBitQ<br/>Binary residual<br/>~85% accuracy<br/>very low memory"]
    FP16["FP16<br/>Half precision<br/>~98% accuracy<br/>2 bytes/dim"]
    BF16["BF16<br/>Brain float<br/>~98% accuracy<br/>2 bytes/dim"]
    
    Choice{"Memory<br/>Constraints?"}
    AccReq{"Accuracy<br/>Requirement?"}
    DimCheck{"Dimension<br/>> 960?"}
    
    Choice -->|"None"| FP32
    Choice -->|"Some"| AccReq
    AccReq -->|"High >95%"| SQ8
    AccReq -->|"Medium >90%"| PQ
    AccReq -->|"Low >85%"| DimCheck
    DimCheck -->|"Yes"| RaBitQ
    DimCheck -->|"No"| SQ4
    
    style FP32 fill:#f9f9f9
    style SQ8 fill:#f9f9f9
    style RaBitQ fill:#f9f9f9
```

**Quantization Configuration**:

```cpp
// SQ8 (8-bit scalar quantization)
auto params_sq8 = R"({
    "index_param": {
        "base_quantization_type": "sq8"
    }
})";

// PQ (Product Quantization)
auto params_pq = R"({
    "index_param": {
        "base_quantization_type": "pq",
        "base_pq_dim": 64  // subvector dimension
    }
})";

// RaBitQ (requires dim >= 960)
auto params_rabitq = R"({
    "index_param": {
        "base_quantization_type": "rabitq",
        "rabitq_pca_dim": 256,
        "rabitq_bits_per_dim_query": 8
    }
})";
```

Sources: [tests/test_hgraph.cpp:97-109](), [src/quantization/]()

#### Reordering for Accuracy

Enable reordering to improve accuracy by storing high-precision vectors:

```cpp
auto params_with_reorder = R"({
    "index_param": {
        "use_reorder": true,
        "base_quantization_type": "sq8",      // Low precision for search
        "precise_quantization_type": "fp32"   // High precision for rerank
    }
})";
```

**Reordering Trade-offs**:
- Memory: +100% (stores both base and precise codes)
- Latency: +10-20% (rerank top-k results)
- Accuracy: +5-10% improvement

Sources: [src/algorithm/hgraph.cpp:62-81](), [src/impl/reorder/flatten_reorder.h:1-50]()

### SIMD Optimization

vsag automatically detects and uses the best available SIMD instruction set:

**SIMD Hierarchy** (highest to lowest priority):
1. AVX-512 (16 floats per operation)
2. AVX2 (8 floats per operation)
3. AVX (8 floats per operation)
4. SSE (4 floats per operation)
5. Generic (scalar fallback)

**Dimension Optimization**:

Aligning dimensions to SIMD boundaries improves performance:

| Dimension Range | Optimal For | Operations |
|----------------|-------------|------------|
| Multiple of 16 | AVX-512 | Full vectorization |
| Multiple of 8 | AVX2/AVX | Full vectorization |
| Multiple of 4 | SSE | Full vectorization |
| Other | Generic | Partial vectorization |

Sources: [src/simd/](), [tests/fixtures/fixtures.cpp:58-78]()

### Memory Estimation

Estimate memory requirements before building:

```cpp
uint64_t num_vectors = 1000000;
auto estimated_bytes = index->EstimateMemory(num_vectors);

// For HGraph, estimation includes:
// - Base codes (dim * code_size * num_vectors)
// - Graph structure (max_degree * sizeof(InnerIdType) * num_vectors)
// - Precise codes (if use_reorder)
// - Label map overhead
// - Route graphs
```

Sources: [src/algorithm/hgraph.cpp:897-944](), [tests/test_index.cpp:254-256]()

### Concurrent Operations

#### Thread Safety Levels

| Operation | HGraph | HNSW | Thread Safety |
|-----------|--------|------|---------------|
| KnnSearch | ✓ | ✓ | Fully concurrent |
| Add | ✓ | ✓ | Serialized with locks |
| Build | ✓ | ✓ | Single-threaded entry |
| UpdateId | ✓ | ✓ | Serialized |
| UpdateVector | ✓ | ✓ | Serialized |

**Concurrent Search Pattern**:

```cpp
// Multiple threads can search simultaneously
std::vector<std::thread> threads;
for (int t = 0; t < num_threads; ++t) {
    threads.emplace_back([&, t]() {
        for (int i = t; i < query_count; i += num_threads) {
            auto query = get_query(i);
            auto result = index->KnnSearch(query, k, search_params);
            // Process result
        }
    });
}

for (auto& thread : threads) {
    thread.join();
}
```

Sources: [tests/test_index.cpp:211-244](), [src/algorithm/hgraph.h:363-365]()

---

## Memory-Constrained Scenarios

### Block Size Configuration

Control memory allocation granularity:

```cpp
// Set block size before creating index
vsag::Options::Instance().set_block_size_limit(2 * 1024 * 1024);  // 2MB blocks

// Create index - will use specified block size
auto index = vsag::Factory::CreateIndex("hgraph", params);
```

Smaller block sizes reduce peak memory usage but may increase allocation overhead.

Sources: [tests/test_hgraph.cpp:500-527](), [src/algorithm/hgraph.cpp:72-102]()

### External Storage I/O

Use file-backed storage for vectors and graphs:

```cpp
auto params = R"({
    "index_param": {
        "base_io_type": "memory_block_io",        // or "mmap"
        "base_file_path": "/path/to/base.bin",
        "graph_io_type": "memory_block_io",
        "graph_file_path": "/path/to/graph.bin"
    }
})";
```

**I/O Type Options**:
- `memory_io`: In-memory (fastest)
- `memory_block_io`: Blocked memory allocation
- `mmap`: Memory-mapped files (OS-managed paging)

Sources: [src/algorithm/hgraph.cpp:183-236](), [src/io/]()

---

This completes the usage examples documentation. For more detailed parameter descriptions, see [Parameters and Configuration](#6.4). For algorithm-specific details, see the individual index algorithm pages under [Index Algorithms](#2).

---

