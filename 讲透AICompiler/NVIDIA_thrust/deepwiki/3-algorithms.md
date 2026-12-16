<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/thrust · page 3 Algorithms · fetched 2026-11-17 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/github_pages/releases.md](docs/github_pages/releases.md)
- [examples/version.cu](examples/version.cu)
- [testing/cuda/scan.cu](testing/cuda/scan.cu)
- [testing/cuda/transform_scan.cu](testing/cuda/transform_scan.cu)
- [testing/reduce.cu](testing/reduce.cu)
- [testing/replace.cu](testing/replace.cu)
- [testing/scan.cu](testing/scan.cu)
- [testing/transform.cu](testing/transform.cu)
- [testing/transform_reduce.cu](testing/transform_reduce.cu)
- [testing/transform_scan.cu](testing/transform_scan.cu)
- [thrust/system/cuda/detail/adjacent_difference.h](thrust/system/cuda/detail/adjacent_difference.h)
- [thrust/system/cuda/detail/async/exclusive_scan.h](thrust/system/cuda/detail/async/exclusive_scan.h)
- [thrust/system/cuda/detail/async/inclusive_scan.h](thrust/system/cuda/detail/async/inclusive_scan.h)
- [thrust/system/cuda/detail/copy_if.h](thrust/system/cuda/detail/copy_if.h)
- [thrust/system/cuda/detail/extrema.h](thrust/system/cuda/detail/extrema.h)
- [thrust/system/cuda/detail/partition.h](thrust/system/cuda/detail/partition.h)
- [thrust/system/cuda/detail/reduce.h](thrust/system/cuda/detail/reduce.h)
- [thrust/system/cuda/detail/reduce_by_key.h](thrust/system/cuda/detail/reduce_by_key.h)
- [thrust/system/cuda/detail/scan.h](thrust/system/cuda/detail/scan.h)
- [thrust/system/cuda/detail/scan_by_key.h](thrust/system/cuda/detail/scan_by_key.h)
- [thrust/system/cuda/detail/set_operations.h](thrust/system/cuda/detail/set_operations.h)
- [thrust/system/cuda/detail/sort.h](thrust/system/cuda/detail/sort.h)
- [thrust/system/cuda/detail/transform_scan.h](thrust/system/cuda/detail/transform_scan.h)
- [thrust/system/cuda/detail/unique.h](thrust/system/cuda/detail/unique.h)
- [thrust/system/cuda/detail/unique_by_key.h](thrust/system/cuda/detail/unique_by_key.h)
- [thrust/system/detail/generic/transform_scan.inl](thrust/system/detail/generic/transform_scan.inl)
- [thrust/version.h](thrust/version.h)

</details>



The Thrust library provides a comprehensive collection of parallel algorithms that operate on containers and iterators, similar to the C++ Standard Library algorithms but designed for parallel execution on both GPU and CPU. These algorithms include transformations, reductions, scans, sorting, and more, enabling developers to write high-performance parallel code without managing low-level details of parallel execution.

For information about the containers and memory management that these algorithms operate on, see [Vector Containers](#2.1) and [Memory Management](#2.2). For details on iterators that algorithms use, see [Iterators and Adaptors](#2.3).

## Overview of Algorithm Categories

Thrust's algorithms can be broadly categorized into several functional groups:

```mermaid
graph TD
    A["Algorithm Categories"]
    A --> B["Transformations"]
    A --> C["Reductions"]
    A --> D["Scans"]
    A --> E["Sorting"]
    A --> F["Searching"]
    A --> G["Partitioning"]
    A --> H["Set Operations"]
    A --> I["Stream Compaction"]
    A --> J["Merge Operations"]
    A --> K["Unique Operations"]
    A --> L["Other Miscellaneous"]

    B --> B1["transform"]
    B --> B2["transform_if"]
    B --> B3["transform_reduce"]
    B --> B4["transform_scan"]

    C --> C1["reduce"]
    C --> C2["reduce_by_key"]
    C --> C3["transform_reduce"]
    
    D --> D1["inclusive_scan"]
    D --> D2["exclusive_scan"]
    D --> D3["scan_by_key"]
    D --> D4["transform_scan"]
    
    E --> E1["sort"]
    E --> E2["stable_sort"]
    E --> E3["sort_by_key"]
    
    F --> F1["find"]
    F --> F2["binary_search"]
    F --> F3["lower_bound/upper_bound"]
    
    G --> G1["partition"]
    G --> G2["stable_partition"]
    
    H --> H1["set_intersection"]
    H --> H2["set_union"]
    H --> H3["set_difference"]
    
    I --> I1["copy_if"]
    I --> I2["remove/remove_if"]
    
    J --> J1["merge"]
    J --> J2["merge_by_key"]
    
    K --> K1["unique"]
    K --> K2["unique_by_key"]
    
    L --> L1["adjacent_difference"]
    L --> L2["replace"]
    L --> L3["fill"]
    L --> L4["gather/scatter"]
```

Sources: 
- [README.md:30-55]()
- [thrust/system/cuda/detail/reduce.h:52-66]()
- [thrust/system/cuda/detail/scan.h:50-61]()
- [thrust/system/cuda/detail/sort.h:493-533]()
- [thrust/system/cuda/detail/adjacent_difference.h:60-70]()
- [thrust/system/cuda/detail/copy_if.h:50-70]()
- [thrust/system/cuda/detail/unique.h:53-81]()

## Execution Model

Thrust algorithms follow an execution policy model that determines where and how an algorithm runs. This abstraction allows the same algorithm code to be executed either on the host (CPU) or device (GPU) based on the policy.

```mermaid
graph TD
    A["Execution Policies"] --> B["thrust::host"]
    A --> C["thrust::device"]
    A --> D["thrust::cuda::par"]
    A --> E["thrust::cuda::par_nosync"]
    
    B --> B1["Sequential execution on CPU"]
    C --> C1["Parallel execution on default device"]
    D --> D1["Parallel execution on CUDA with synchronization"]
    E --> E1["Parallel execution on CUDA without synchronization"]
    
    F["Algorithm Invocation"] --> G["Algorithm Dispatch"]
    G --> H{"Policy Type?"}
    H --> I["Host Implementation"]
    H --> J["Device Implementation"]
    J --> K["CUDA"]
    J --> L["TBB (optional)"]
    J --> M["OpenMP (optional)"]
    
    I --> N["C++ Standard Library"]
    K --> O["CUB Primitives"]
    K --> P["Custom CUDA Implementation"]
```

Sources:
- [thrust/system/cuda/detail/par_to_seq.h]()
- [thrust/system/cuda/detail/cdp_dispatch.h]()
- [thrust/system/cuda/detail/reduce.h:66-91]()
- [README.md:187-229]()

## Transformation Algorithms

Transformation algorithms apply a function to each element in a sequence, optionally conditionally or combined with another sequence.

### transform

The `transform` algorithm applies a unary or binary function to each element in a sequence and stores the result in another sequence.

```cpp
// Example: Negate all values in a vector
thrust::transform(vec.begin(), vec.end(), vec.begin(), thrust::negate<int>());
```

### transform_if

`transform_if` applies a function only to elements that satisfy a predicate.

```cpp
// Example: Negate only non-zero values
thrust::transform_if(vec.begin(), vec.end(), vec.begin(), 
                    thrust::negate<int>(), thrust::identity<int>());
```

Sources:
- [testing/transform.cu:11-29]()
- [testing/transform.cu:80-102]()

## Reduction Algorithms

Reduction algorithms combine elements in a sequence to produce a single result.

### reduce

The `reduce` algorithm applies a binary operation cumulatively to the elements in a sequence. The default operation is addition.

```cpp
// Example: Sum all elements
int sum = thrust::reduce(vec.begin(), vec.end(), 0);

// Example: Find the product of all elements
int product = thrust::reduce(vec.begin(), vec.end(), 1, thrust::multiplies<int>());
```

### reduce_by_key

The `reduce_by_key` algorithm performs a segmented reduction where segments are identified by keys.

```cpp
// Example: Sum values with the same key
thrust::reduce_by_key(keys.begin(), keys.end(), values.begin(), 
                      keys_output.begin(), values_output.begin());
```

Sources:
- [testing/reduce.cu:25-38]()
- [testing/reduce.cu:79-94]()
- [thrust/system/cuda/detail/reduce.h:69-138]()
- [thrust/system/cuda/detail/reduce_by_key.h:62-76]()

## Scan Algorithms

Scan algorithms compute a running total (prefix sum) of elements in a sequence.

### inclusive_scan

The `inclusive_scan` algorithm computes a running total where each output includes the corresponding input element.

```cpp
// Example: Compute running sum
thrust::inclusive_scan(vec.begin(), vec.end(), result.begin());
```

### exclusive_scan

The `exclusive_scan` algorithm computes a running total where each output excludes the corresponding input element.

```cpp
// Example: Compute running sum with an initial value
thrust::exclusive_scan(vec.begin(), vec.end(), result.begin(), 0);
```

### scan_by_key

The `scan_by_key` algorithms perform segmented scans where segments are identified by keys.

Sources:
- [testing/scan.cu:25-106]()
- [thrust/system/cuda/detail/scan.h:50-204]()
- [thrust/system/cuda/detail/scan_by_key.h:60-103]()

## Sorting Algorithms

Thrust provides various sorting algorithms for ordering elements based on comparison criteria.

### sort and stable_sort

The `sort` algorithm rearranges elements into ascending order. `stable_sort` maintains the relative order of equal elements.

```cpp
// Example: Sort a vector
thrust::sort(vec.begin(), vec.end());

// Example: Sort in descending order
thrust::sort(vec.begin(), vec.end(), thrust::greater<int>());
```

### sort_by_key

The `sort_by_key` algorithm sorts keys and rearranges the corresponding values.

```cpp
// Example: Sort keys and values
thrust::sort_by_key(keys.begin(), keys.end(), values.begin());
```

Thrust's sort implementation automatically selects between radix sort (for arithmetic types) and merge sort based on the key type and comparison operation.

Sources:
- [thrust/system/cuda/detail/sort.h:387-443]()
- [thrust/system/cuda/detail/sort.h:493-533]()

## Implementation Architecture

Thrust's algorithms use a layered approach, with high-level algorithm templates delegating to backend-specific implementations. For CUDA, many algorithms leverage CUB (CUDA Unbound) primitives for maximum performance.

```mermaid
graph TD
    A["Thrust Algorithm API"] --> B["Backend Dispatch"]
    B --> C["Host Backend"]
    B --> D["Device Backend"]
    
    C --> C1["CPP Implementation"]
    C --> C2["TBB Implementation"]
    C --> C3["OpenMP Implementation"]
    
    D --> D1["CUDA Implementation"]
    
    D1 --> E["CUB Primitives"]
    D1 --> F["Custom CUDA Kernels"]
    
    E --> E1["Device-wide Primitives"]
    E --> E2["Block-level Primitives"]
    E --> E3["Warp-level Primitives"]
    
    G["Example Algorithms"] --> G1["thrust::sort()"]
    G --> G2["thrust::reduce()"]
    G --> G3["thrust::scan()"]
    
    G1 --> H1["CUB::DeviceRadixSort/DeviceMergeSort"]
    G2 --> H2["CUB::DeviceReduce"]
    G3 --> H3["CUB::DeviceScan"]
```

Sources:
- [thrust/system/cuda/detail/reduce.h:66-152]()
- [thrust/system/cuda/detail/sort.h:387-443]()
- [thrust/system/cuda/detail/scan.h:44-121]()
- [README.md:511-517]()

## Performance Considerations

### Selecting Appropriate Algorithms

Choosing the right algorithm for your task can significantly impact performance:

1. Use specialized algorithms when available:
   - `reduce_by_key` instead of multiple `reduce` calls
   - `transform_reduce` instead of separate `transform` and `reduce`
   - `copy_if` instead of `transform` + `remove_if`

2. Consider fusing operations:
   - `transform_scan` instead of separate `transform` and `scan`
   - `sort_by_key` instead of separate sorting and reordering

### Execution Policy Selection

The choice of execution policy affects both performance and behavior:

| Policy | Synchronization | Use Case |
|--------|----------------|----------|
| `thrust::host` | Synchronous | CPU-only computation |
| `thrust::device` | Synchronous | Default GPU execution |
| `thrust::cuda::par` | Synchronous | Explicit CUDA execution |
| `thrust::cuda::par_nosync` | Asynchronous | Performance-critical code paths that manage their own synchronization |

The `par_nosync` policy (introduced in Thrust 1.16.0) can offer significant performance benefits by eliminating unnecessary synchronizations when launching multiple kernels.

Sources:
- [CHANGELOG.md:195-232]()
- [README.md:217-229]()

## Algorithm Implementation Details

Thrust algorithms dynamically select the most efficient implementation based on input types and size. For example, sorting uses different strategies:

1. For numeric types: Radix sort (via CUB's DeviceRadixSort)
2. For custom types or custom comparators: Merge sort (via CUB's DeviceMergeSort)

Similarly, reduction operations leverage CUB's DeviceReduce implementation internally, which selects an appropriate tile size and thread configuration.

```mermaid
graph TD
    A["thrust::sort"] --> B{"Key Type?"}
    B -->|"Numeric + Default Comparator"| C["CUB::DeviceRadixSort"]
    B -->|"Other"| D["CUB::DeviceMergeSort"]
    
    E["thrust::reduce"] --> F["CUB::DeviceReduce"]
    F --> G["Tuned Implementation"]
    G --> G1["Block Size & Items Per Thread"]
    G --> G2["Memory Access Pattern"]
    G --> G3["Warp-level Reduction"]
    
    H["thrust::scan"] --> I["CUB::DeviceScan"]
    I --> J["Tuned Implementation"]
    J --> J1["Block-level Scan Primitive"]
    J --> J2["Multi-block Cooperation"]
```

Sources:
- [thrust/system/cuda/detail/sort.h:207-304]()
- [thrust/system/cuda/detail/reduce.h:102-145]()
- [thrust/system/cuda/detail/scan.h:64-98]()

## Using Asynchronous Algorithms

Thrust 1.9.0+ provides asynchronous versions of many algorithms in the `thrust::async` namespace. These return `thrust::future` objects that can be waited on or chained with other operations:

```cpp
// Example: Asynchronous scan
thrust::device_vector<int> d_vec(1000);
thrust::device_future<void> f = thrust::async::fill(thrust::device, 
                                                   d_vec.begin(), 
                                                   d_vec.end(), 
                                                   1);

// Chain dependent operation
thrust::device_future<int> sum_future = 
    thrust::async::reduce(thrust::device.after(f),
                         d_vec.begin(), 
                         d_vec.end());

// Get result
int sum = sum_future.get();
```

As of Thrust 2.0.0, asynchronous algorithms require C++14 or newer.

Sources:
- [CHANGELOG.md:460-465]()
- [README.md:78-118]()

## Conclusion

Thrust's algorithms provide a high-level interface for parallel computing that strikes a balance between programmer productivity and performance. By abstracting the details of parallel implementation while leveraging optimized backends like CUB, Thrust enables developers to write efficient parallel code that can run on multiple hardware architectures.

For further details on specific algorithms, refer to their individual sections in this document and the corresponding header files in the Thrust library.

---

