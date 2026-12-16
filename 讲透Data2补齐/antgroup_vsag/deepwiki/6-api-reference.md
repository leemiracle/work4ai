<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/vsag · page 6 API Reference · fetched 2026-11-22 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/constants.h](include/vsag/constants.h)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hgraph_parameter.cpp](src/algorithm/hgraph_parameter.cpp)
- [src/algorithm/hgraph_parameter.h](src/algorithm/hgraph_parameter.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/constants.cpp](src/constants.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/inner_string_params.h](src/inner_string_params.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



This section provides comprehensive documentation of VSAG's public C++ API. The API is designed around three core concepts: the `Factory` for index creation, the `Index` interface for all index operations, and the `Dataset` structure for data exchange. All API methods return results wrapped in `tl::expected<T, Error>` for explicit error handling.

For language-specific integration, see [Getting Started](#1.1). For conceptual understanding of the API design, see [Core Concepts](#1.2).

## Purpose and Scope

This API reference covers the public interface exposed in the `include/vsag/` directory. Internal implementation details, index algorithm specifics, and optimization strategies are documented in their respective sections ([Index Algorithms](#2), [Performance Optimizations](#4)).

---

## API Architecture Overview

The VSAG API follows a layered architecture where the public `Index` interface delegates to concrete implementations through the `IndexImpl<T>` adapter pattern.

```mermaid
graph TB
    subgraph "Public API Layer (include/vsag/)"
        Factory["vsag::Factory<br/>Static CreateIndex()"]
        Index["vsag::Index<br/>Pure Virtual Interface"]
        Dataset["vsag::Dataset<br/>Data Container"]
        Error["vsag::Error<br/>Error Information"]
    end
    
    subgraph "Adapter Layer (src/index/)"
        IndexImpl["IndexImpl&lt;T&gt;<br/>Template Adapter<br/>Error Handling<br/>Validation"]
    end
    
    subgraph "Implementation Layer (src/algorithm/)"
        HGraph["HGraph"]
        HNSW["HNSW"]
        DiskANN["DiskANN"]
        IVF["IVF"]
        Others["Pyramid, SINDI,<br/>BruteForce"]
    end
    
    User["User Code"]
    
    User -->|"CreateIndex()"| Factory
    Factory -->|"creates"| Index
    Index -.->|"wraps"| IndexImpl
    IndexImpl -.->|"delegates to"| HGraph
    IndexImpl -.->|"delegates to"| HNSW
    IndexImpl -.->|"delegates to"| DiskANN
    IndexImpl -.->|"delegates to"| IVF
    IndexImpl -.->|"delegates to"| Others
    
    User -->|"Build/Search with"| Dataset
    Index -->|"returns<br/>tl::expected"| Error
```

**Sources**: [include/vsag/index.h:59-673](), [src/index/index_impl.h:29-50](), [src/algorithm/inner_index_interface.h:39-62]()

---

## Public API Components

### Factory Pattern

The `Factory` class provides static methods to create index instances from JSON parameter strings.

| Method | Signature | Purpose |
|--------|-----------|---------|
| `CreateIndex` | `static tl::expected<IndexPtr, Error> CreateIndex(const std::string& name, const std::string& parameters)` | Create index by type name and JSON config |

Supported index type names: `"hgraph"`, `"hnsw"`, `"diskann"`, `"fresh_hnsw"`, `"ivf"`, `"pyramid"`, `"sindi"`, `"brute_force"`

**Sources**: [include/vsag/index.h:59](), [src/algorithm/hgraph.cpp:45-58]()

---

### Index Interface Hierarchy

```mermaid
graph LR
    Index["vsag::Index<br/>(Pure Virtual)"]
    IndexImpl["IndexImpl&lt;T&gt;<br/>(Template)"]
    InnerIndexInterface["InnerIndexInterface<br/>(Base Class)"]
    HGraph["HGraph<br/>(Concrete)"]
    HNSW["HNSW<br/>(Concrete)"]
    
    Index -.->|"implemented by"| IndexImpl
    IndexImpl -.->|"wraps"| InnerIndexInterface
    InnerIndexInterface -->|"inherited by"| HGraph
    InnerIndexInterface -->|"inherited by"| HNSW
    
    IndexImpl -.->|"handles<br/>validation"| Validation["Empty Dataset Check<br/>Immutable Check<br/>Exception to Error"]
```

**Sources**: [include/vsag/index.h:59](), [src/index/index_impl.h:30-49](), [src/algorithm/inner_index_interface.h:62-70]()

---

### Error Handling Pattern

VSAG uses `tl::expected<T, Error>` for explicit error handling without exceptions:

```mermaid
graph TB
    Call["API Method Call"]
    Expected["tl::expected&lt;T, Error&gt;"]
    HasValue{"has_value()?"}
    Success["T value()"]
    Failure["Error error()"]
    
    Call --> Expected
    Expected --> HasValue
    HasValue -->|"true"| Success
    HasValue -->|"false"| Failure
    
    Failure --> ErrorType["error().type<br/>ErrorType enum"]
    Failure --> ErrorMsg["error().message<br/>std::string"]
```

| Error Type | Cause |
|------------|-------|
| `INVALID_ARGUMENT` | Invalid parameters or data |
| `NO_ENOUGH_MEMORY` | Memory allocation failure |
| `UNSUPPORTED_INDEX_OPERATION` | Operation not supported by index type |
| `READ_ERROR` / `WRITE_ERROR` | I/O operation failure |
| `INTERNAL_ERROR` | Unexpected internal condition |

**Sources**: [include/vsag/index.h:69-73](), [src/index/index_impl.h:51-64](), [include/vsag/errors.h]()

---

## Core Operation Categories

### Build Operations

Methods for constructing and populating indexes:

```mermaid
graph LR
    Build["Build(dataset)"]
    Train["Train(dataset)"]
    Add["Add(dataset)"]
    ContinueBuild["ContinueBuild(dataset, checkpoint)"]
    
    Empty["Empty Index"]
    Trained["Trained Model"]
    Populated["Populated Index"]
    
    Empty -->|"Train()"| Trained
    Empty -->|"Build()"| Populated
    Trained -->|"Add()"| Populated
    Populated -->|"Add()"| Populated
    Empty -->|"ContinueBuild()"| Populated
    
    Build -.->|"returns"| FailedIDs["vector&lt;int64_t&gt;<br/>Failed IDs"]
    ContinueBuild -.->|"returns"| Checkpoint["Checkpoint<br/>Intermediate Data"]
```

**Sources**: [include/vsag/index.h:69-118](), [src/index/index_impl.h:72-139]()

---

### Search Operations

Methods for querying the index:

```mermaid
graph TB
    subgraph "Search Methods"
        KnnSearch["KnnSearch(query, k, params)"]
        RangeSearch["RangeSearch(query, radius, params)"]
        SearchWithRequest["SearchWithRequest(request)"]
    end
    
    subgraph "Filtering Options"
        NoFilter["No Filter"]
        Bitset["BitsetPtr<br/>ID-based Blacklist"]
        Function["std::function&lt;bool(int64_t)&gt;<br/>Custom Filter"]
        FilterObj["FilterPtr<br/>Filter Interface"]
        Iterator["IteratorContext<br/>Multi-stage Filtering"]
    end
    
    KnnSearch --> NoFilter
    KnnSearch --> Bitset
    KnnSearch --> Function
    KnnSearch --> FilterObj
    KnnSearch --> Iterator
    
    RangeSearch --> NoFilter
    RangeSearch --> Bitset
    RangeSearch --> Function
    RangeSearch --> FilterObj
    
    Result["DatasetPtr<br/>IDs + Distances"]
    
    KnnSearch --> Result
    RangeSearch --> Result
    SearchWithRequest --> Result
```

**Sources**: [include/vsag/index.h:197-348](), [src/index/index_impl.h:251-381](), [tests/test_index.cpp:404-442]()

---

### Update Operations

Methods for modifying existing data:

| Method | Signature | Purpose | Thread-Safety |
|--------|-----------|---------|---------------|
| `UpdateId` | `tl::expected<bool, Error> UpdateId(int64_t old_id, int64_t new_id)` | Change vector ID | SUPPORT_UPDATE_ID_CONCURRENT |
| `UpdateVector` | `tl::expected<bool, Error> UpdateVector(int64_t id, const DatasetPtr& new_base, bool force_update)` | Replace vector data | SUPPORT_UPDATE_VECTOR_CONCURRENT |
| `UpdateAttribute` | `tl::expected<void, Error> UpdateAttribute(int64_t id, const AttributeSet& new_attrs)` | Update attributes | Index-specific |
| `UpdateExtraInfo` | `tl::expected<bool, Error> UpdateExtraInfo(const DatasetPtr& new_base)` | Update extra info | SUPPORT_UPDATE_EXTRA_INFO_CONCURRENT |
| `Remove` | `tl::expected<bool, Error> Remove(int64_t id)` | Delete vector | SUPPORT_DELETE_BY_ID |

**Sources**: [include/vsag/index.h:127-186](), [tests/test_index.cpp:91-285]()

---

### Serialization Operations

Methods for persistence:

```mermaid
graph LR
    subgraph "Serialization"
        SerializeBinarySet["Serialize()<br/>→ BinarySet"]
        SerializeStream["Serialize(ostream)"]
        SerializeFunc["Serialize(write_func)"]
    end
    
    subgraph "Deserialization"
        DeserializeBinarySet["Deserialize(BinarySet)"]
        DeserializeStream["Deserialize(istream)"]
        DeserializeReaderSet["Deserialize(ReaderSet)"]
    end
    
    Index["Index Instance"]
    Storage["Persistent Storage"]
    
    Index --> SerializeBinarySet
    Index --> SerializeStream
    Index --> SerializeFunc
    
    SerializeBinarySet --> Storage
    SerializeStream --> Storage
    SerializeFunc --> Storage
    
    Storage --> DeserializeBinarySet
    Storage --> DeserializeStream
    Storage --> DeserializeReaderSet
    
    DeserializeBinarySet --> Index
    DeserializeStream --> Index
    DeserializeReaderSet --> Index
```

**Sources**: [include/vsag/index.h:423-469](), [src/index/index_impl.h:389-402](), [src/algorithm/hgraph.cpp:776-908]()

---

## Dataset Structure

The `Dataset` class is VSAG's primary data container, using a builder pattern for construction:

```mermaid
graph TB
    Dataset["vsag::Dataset"]
    
    subgraph "Vector Data"
        Float32["Float32Vectors()<br/>float*"]
        Int8["Int8Vectors()<br/>int8_t*"]
        Sparse["SparseVectors()<br/>SparseVector*"]
    end
    
    subgraph "Metadata"
        IDs["Ids()<br/>int64_t*"]
        Distances["Distances()<br/>float*"]
        Dim["Dim()<br/>int64_t"]
        NumElements["NumElements()<br/>int64_t"]
    end
    
    subgraph "Optional Data"
        ExtraInfos["ExtraInfos()<br/>char*"]
        Attributes["AttributeSets()<br/>AttributeSet*"]
        Paths["Paths()<br/>int64_t*"]
        Statistics["Statistics()<br/>std::string"]
    end
    
    Dataset --> Float32
    Dataset --> Int8
    Dataset --> Sparse
    Dataset --> IDs
    Dataset --> Distances
    Dataset --> Dim
    Dataset --> NumElements
    Dataset --> ExtraInfos
    Dataset --> Attributes
    Dataset --> Paths
    Dataset --> Statistics
```

**Builder pattern example from code:**
```cpp
auto dataset = vsag::Dataset::Make();
dataset->NumElements(1000)
       ->Dim(128)
       ->Float32Vectors(vectors)
       ->Ids(ids)
       ->Owner(false);  // No memory management by Dataset
```

**Sources**: [include/vsag/dataset.h](), [tests/test_index.cpp:43-54](), [src/dataset_impl.h]()

---

## Feature Detection

Indexes expose capabilities through the `IndexFeature` enum:

```mermaid
graph TB
    CheckFeature["CheckFeature(feature)<br/>→ bool"]
    
    subgraph "Core Features"
        Build["SUPPORT_BUILD"]
        AddEmpty["SUPPORT_ADD_FROM_EMPTY"]
        AddAfter["SUPPORT_ADD_AFTER_BUILD"]
        KnnSearch["SUPPORT_KNN_SEARCH"]
        RangeSearch["SUPPORT_RANGE_SEARCH"]
    end
    
    subgraph "Filter Features"
        IDFilter["SUPPORT_KNN_SEARCH_WITH_ID_FILTER"]
        ExFilter["SUPPORT_KNN_SEARCH_WITH_EX_FILTER"]
        IterFilter["SUPPORT_KNN_ITERATOR_FILTER_SEARCH"]
    end
    
    subgraph "Update Features"
        UpdateID["SUPPORT_UPDATE_ID_CONCURRENT"]
        UpdateVec["SUPPORT_UPDATE_VECTOR_CONCURRENT"]
        Delete["SUPPORT_DELETE_BY_ID"]
    end
    
    subgraph "Utility Features"
        CalcDist["SUPPORT_CAL_DISTANCE_BY_ID"]
        CheckID["SUPPORT_CHECK_ID_EXIST"]
        EstimateMem["SUPPORT_ESTIMATE_MEMORY"]
        Merge["SUPPORT_MERGE_INDEX"]
    end
    
    CheckFeature --> Build
    CheckFeature --> AddEmpty
    CheckFeature --> AddAfter
    CheckFeature --> KnnSearch
    CheckFeature --> RangeSearch
    CheckFeature --> IDFilter
    CheckFeature --> ExFilter
    CheckFeature --> IterFilter
    CheckFeature --> UpdateID
    CheckFeature --> UpdateVec
    CheckFeature --> Delete
    CheckFeature --> CalcDist
    CheckFeature --> CheckID
    CheckFeature --> EstimateMem
    CheckFeature --> Merge
```

**Sources**: [include/vsag/index_features.h:20-84](), [src/index/index_impl.h:111-114](), [tests/test_index.cpp:60-61]()

---

## Memory Management

The API provides control over memory ownership and allocation:

```mermaid
graph TB
    subgraph "Dataset Memory"
        Owner["Dataset::Owner(bool, Allocator*)"]
        NoOwner["owner=false<br/>User Manages Memory"]
        WithOwner["owner=true<br/>Dataset Manages Memory"]
        
        Owner --> NoOwner
        Owner --> WithOwner
        WithOwner --> Allocator["Uses Provided<br/>Allocator"]
    end
    
    subgraph "Search Memory"
        SearchParam["SearchParam"]
        SearchAllocator["search_param.allocator"]
        DefaultAlloc["nullptr → Default"]
        CustomAlloc["Custom Allocator"]
        
        SearchParam --> SearchAllocator
        SearchAllocator --> DefaultAlloc
        SearchAllocator --> CustomAlloc
    end
    
    subgraph "Index Memory"
        EstimateMemory["EstimateMemory(num_elements)"]
        GetMemoryUsage["GetMemoryUsage()"]
        GetMemoryDetail["GetMemoryUsageDetail()"]
    end
```

**Sources**: [include/vsag/dataset.h](), [include/vsag/search_param.h](), [tests/test_index.cpp:659-738](), [src/algorithm/hgraph.cpp:432-479]()

---

## Index Lifecycle

The typical lifecycle of an index instance:

```mermaid
stateDiagram-v2
    [*] --> Created: Factory::CreateIndex()
    
    Created --> Trained: Train(dataset)
    Created --> Built: Build(dataset)
    Trained --> Built: Add(dataset)
    
    Built --> Querying: KnnSearch/RangeSearch
    Querying --> Querying
    
    Built --> Updated: Add/Remove/Update
    Updated --> Built
    Updated --> Querying
    
    Built --> Serialized: Serialize()
    Serialized --> Built: Deserialize()
    
    Built --> Immutable: SetImmutable()
    Immutable --> Querying
    
    Built --> Cloned: Clone()
    Cloned --> Built
    
    Built --> Merged: Merge()
    Merged --> Built
    
    note right of Immutable
        No further modifications
        allowed after SetImmutable()
    end note
    
    note right of Cloned
        Creates independent copy
        with optional new Allocator
    end note
```

**Sources**: [include/vsag/index.h:69-490](), [src/index/index_impl.h:72-460](), [tests/test_index.cpp:57-324]()

---

## Thread Safety

VSAG provides index-specific thread safety guarantees:

| Operation Category | Support Feature | Thread Safety |
|-------------------|----------------|---------------|
| Concurrent Reads | `SUPPORT_SEARCH_CONCURRENT` | Multiple threads can search simultaneously |
| Concurrent Writes | `SUPPORT_ADD_CONCURRENT` | Multiple threads can add simultaneously |
| Read + Write | `SUPPORT_ADD_SEARCH_CONCURRENT` | Add and search can happen concurrently |
| Update ID | `SUPPORT_UPDATE_ID_CONCURRENT` | ID updates are thread-safe |
| Update Vector | `SUPPORT_UPDATE_VECTOR_CONCURRENT` | Vector updates are thread-safe |
| Delete | `SUPPORT_DELETE_CONCURRENT` | Deletions are thread-safe |
| Mixed Operations | `SUPPORT_ADD_SEARCH_DELETE_CONCURRENT` | All operations can be concurrent |

Check feature support before assuming thread safety: `index->CheckFeature(SUPPORT_ADD_SEARCH_CONCURRENT)`

**Sources**: [include/vsag/index_features.h:52-62](), [tests/test_index.cpp:211-249](), [src/algorithm/hgraph.h:357-359]()

---

## Parameter System

Index behavior is configured via JSON parameters passed as strings:

```mermaid
graph TB
    JSONString["JSON Parameter String"]
    
    subgraph "Common Parameters"
        dtype["dtype: float32/int8/sparse"]
        metric["metric_type: l2/ip/cosine"]
        dim["dim: vector dimension"]
        extra["extra_info_size: bytes"]
    end
    
    subgraph "Index-Specific"
        IndexParam["index_param: {...}"]
        HGraphParam["HGraphParameter"]
        HNSWParam["HnswParameters"]
        DiskANNParam["DiskannParameters"]
    end
    
    subgraph "Search Parameters"
        SearchString["JSON Search String"]
        EfSearch["ef_search"]
        Factor["factor"]
        UseReorder["use_reorder"]
    end
    
    JSONString --> dtype
    JSONString --> metric
    JSONString --> dim
    JSONString --> extra
    JSONString --> IndexParam
    
    IndexParam --> HGraphParam
    IndexParam --> HNSWParam
    IndexParam --> DiskANNParam
    
    SearchString --> EfSearch
    SearchString --> Factor
    SearchString --> UseReorder
```

**Sources**: [tests/test_hgraph.cpp:136-250](), [src/algorithm/hgraph_parameter.h](), [include/vsag/constants.h]()

---

## Detailed API Documentation

For comprehensive details on specific API components, see:

- **[Factory and Index Creation](#6.1)**: `Factory::CreateIndex()`, index type strings, parameter JSON formats
- **[Index Operations](#6.2)**: Build, Add, Search, Update, Remove, Serialize/Deserialize methods
- **[Dataset and Data Types](#6.3)**: Dataset structure, vector types, metadata fields, builder pattern
- **[Parameters and Configuration](#6.4)**: Parameter classes, JSON schemas, constants, compatibility checking

**Sources**: Table of contents from prompt, [include/vsag/index.h:1-673](), [src/index/index_impl.h:1-460]()

---

