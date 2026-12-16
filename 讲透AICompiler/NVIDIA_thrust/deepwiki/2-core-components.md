<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/thrust · page 2 Core Components · fetched 2026-11-17 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/github_pages/releases.md](docs/github_pages/releases.md)
- [examples/version.cu](examples/version.cu)
- [testing/cuda/device_side_universal_vector.cu](testing/cuda/device_side_universal_vector.cu)
- [testing/vector.cu](testing/vector.cu)
- [thrust/detail/vector_base.h](thrust/detail/vector_base.h)
- [thrust/detail/vector_base.inl](thrust/detail/vector_base.inl)
- [thrust/device_vector.h](thrust/device_vector.h)
- [thrust/host_vector.h](thrust/host_vector.h)
- [thrust/system/cpp/detail/memory.inl](thrust/system/cpp/detail/memory.inl)
- [thrust/system/cpp/detail/vector.inl](thrust/system/cpp/detail/vector.inl)
- [thrust/system/cpp/memory.h](thrust/system/cpp/memory.h)
- [thrust/system/cpp/vector.h](thrust/system/cpp/vector.h)
- [thrust/system/cuda/detail/memory.inl](thrust/system/cuda/detail/memory.inl)
- [thrust/system/cuda/memory.h](thrust/system/cuda/memory.h)
- [thrust/system/cuda/vector.h](thrust/system/cuda/vector.h)
- [thrust/system/omp/detail/memory.inl](thrust/system/omp/detail/memory.inl)
- [thrust/system/omp/memory.h](thrust/system/omp/memory.h)
- [thrust/system/omp/vector.h](thrust/system/omp/vector.h)
- [thrust/system/tbb/detail/memory.inl](thrust/system/tbb/detail/memory.inl)
- [thrust/system/tbb/memory.h](thrust/system/tbb/memory.h)
- [thrust/system/tbb/vector.h](thrust/system/tbb/vector.h)
- [thrust/version.h](thrust/version.h)

</details>



This document provides an overview of the fundamental building blocks that make up the Thrust library. These core components form the essential framework that enables Thrust to function as a high-level parallel algorithms library with cross-platform capabilities.

For information about specific parallel algorithms and their implementations, see [Algorithms](#3). For details on the build system and testing framework, see [Build System](#5) and [Testing Framework](#6) respectively.

## Overview of Core Components

Thrust is organized into several key components that work together to provide a flexible, efficient, and portable parallel programming library.

```mermaid
graph TD
    A["Vector Containers"] --> B["Memory Management"]
    C["Iterators"] --> B
    D["Algorithm Implementations"] --> C
    D --> A
    E["Functional Objects"] --> D
    F["Type System"] --> A
    F --> C
    F --> B
    G["Random Number Generation"] --> D
    H["Complex Numbers"] --> D
    
    classDef default font-size:14px;
```

Sources:
- README.md
- thrust/detail/vector_base.h
- thrust/detail/vector_base.inl
- thrust/device_vector.h
- thrust/host_vector.h

## Vector Containers

Thrust provides vector containers similar to `std::vector` in the C++ Standard Library but designed to work with different memory spaces:

- `thrust::host_vector<T>`: Resides in host memory (CPU)
- `thrust::device_vector<T>`: Resides in device memory (GPU)
- `thrust::universal_vector<T>`: Accessible from both host and device code

These containers derive from `thrust::detail::vector_base<T, Alloc>`, which implements common vector operations like resizing, insertion, element access, and iteration.

```mermaid
graph TD
    A["thrust::detail::vector_base<T, Alloc>"] --> B["thrust::host_vector<T, Alloc>"]
    A --> C["thrust::device_vector<T, Alloc>"]
    A --> D["thrust::universal_vector<T, Alloc>"]
    A --> E["thrust::system::cuda::vector<T, Alloc>"]
    A --> F["thrust::system::cpp::vector<T, Alloc>"]
    A --> G["thrust::system::omp::vector<T, Alloc>"]
    A --> H["thrust::system::tbb::vector<T, Alloc>"]
    
    classDef default font-size:14px;
```

Vector containers support operations like:
- Element access: `operator[]`, `at()`, `front()`, `back()`
- Iteration: `begin()`, `end()`, `rbegin()`, `rend()`
- Modification: `push_back()`, `pop_back()`, `insert()`, `erase()`
- Capacity management: `size()`, `resize()`, `reserve()`, `capacity()`

Sources:
- thrust/detail/vector_base.h
- thrust/device_vector.h
- thrust/host_vector.h
- thrust/system/cuda/vector.h
- thrust/system/cpp/vector.h
- thrust/system/omp/vector.h
- thrust/system/tbb/vector.h
- testing/vector.cu

## Memory Management

Thrust's memory management system provides abstractions for allocating, deallocating, and accessing memory in different memory spaces. This system enables the library to work seamlessly with both host and device memory.

```mermaid
graph TD
    A["Memory Management"] --> B["Allocators"]
    A --> C["Pointers"]
    A --> D["Memory Resources"]
    A --> E["Memory Operations"]
    
    B --> B1["device_allocator"]
    B --> B2["host_allocator"]
    B --> B3["universal_allocator"]
    
    C --> C1["device_ptr<T>"]
    C --> C2["raw_pointer_cast()"]
    
    D --> D1["device_memory_resource"]
    D --> D2["host_memory_resource"]
    D --> D3["universal_memory_resource"]
    
    E --> E1["malloc()"]
    E --> E2["free()"]
    
    classDef default font-size:14px;
```

Key components include:

- **Allocators**: 
  - `thrust::device_allocator<T>`: Allocates device memory
  - `thrust::host_allocator<T>`: Allocates host memory
  - `thrust::universal_allocator<T>`: Allocates unified memory accessible from both host and device

- **Pointers**:
  - `thrust::device_ptr<T>`: Wraps a raw device pointer
  - `thrust::raw_pointer_cast()`: Converts between wrapped pointers and raw pointers

- **Memory Operations**:
  - `thrust::cuda::malloc()`: Allocates device memory
  - `thrust::cuda::free()`: Frees device memory
  - System-specific variants (cpp, omp, tbb) for other backends

Sources:
- thrust/system/cuda/memory.h
- thrust/system/cpp/memory.h
- thrust/system/omp/memory.h
- thrust/system/tbb/memory.h
- thrust/system/cuda/detail/memory.inl
- thrust/system/cpp/detail/memory.inl
- thrust/system/omp/detail/memory.inl
- thrust/system/tbb/detail/memory.inl

## Iterators

Iterators in Thrust extend the C++ Standard Library iterator concept with additional features for parallel processing. They provide a way to traverse and manipulate data in containers.

```mermaid
graph TD
    A["Iterators"] --> B["Container Iterators"]
    A --> C["Fancy Iterators"]
    
    B --> B1["vector::iterator"]
    B --> B2["vector::const_iterator"]
    B --> B3["vector::reverse_iterator"]
    B --> B4["vector::const_reverse_iterator"]
    
    C --> C1["transform_iterator"]
    C --> C2["zip_iterator"]
    C --> C3["counting_iterator"]
    C --> C4["permutation_iterator"]
    C --> C5["discard_iterator"]
    C --> C6["constant_iterator"]
    
    classDef default font-size:14px;
```

The iterator system includes:

- **Container Iterators**: 
  - Standard iterators provided by vector containers
  - Support for forward, reverse, and const iteration

- **Fancy Iterators**: 
  - `transform_iterator`: Applies a function to elements while iterating
  - `zip_iterator`: Iterates over multiple ranges simultaneously
  - `counting_iterator`: Generates sequential values
  - `permutation_iterator`: Provides indirect access through an index array
  - `discard_iterator`: Discards assigned values
  - `constant_iterator`: Produces the same value repeatedly

Iterators are central to Thrust's algorithm implementation as they provide the interface between algorithms and data containers.

Sources:
- thrust/detail/vector_base.h
- thrust/iterator/iterator_traits.h

## Algorithm Implementations

Thrust provides a comprehensive set of parallel algorithms that operate on iterators, similar to the C++ Standard Library algorithms but designed for parallel execution across different backends.

```mermaid
graph TD
    A["Algorithms"] --> B["Transformations"]
    A --> C["Reductions"]
    A --> D["Scans"]
    A --> E["Sorting"]
    A --> F["Searching"]
    A --> G["Partitioning"]
    A --> H["Set Operations"]
    
    I["Execution Policies"] --> A
    I --> I1["seq"]
    I --> I2["host"]
    I --> I3["device"]
    I --> I4["cuda::par"]
    I --> I5["cuda::par_nosync"]
    
    classDef default font-size:14px;
```

Algorithm categories include:

- **Transformations**: `transform`, `for_each`
- **Reductions**: `reduce`, `reduce_by_key`, `transform_reduce`
- **Scans**: `inclusive_scan`, `exclusive_scan`, `transform_scan`
- **Sorting**: `sort`, `stable_sort`, `sort_by_key`
- **Searching**: `find`, `find_if`, `binary_search`
- **Partitioning**: `partition`, `partition_copy`
- **Set Operations**: `set_intersection`, `set_union`, `set_difference`

Execution policies determine where and how algorithms run:

- `thrust::seq`: Sequential execution
- `thrust::host`: Execute on the host system
- `thrust::device`: Execute on the device system
- `thrust::cuda::par`: Parallel execution on CUDA
- `thrust::cuda::par_nosync`: Parallel execution on CUDA without synchronization (added in version 1.16.0)

Sources:
- README.md
- CHANGELOG.md

## Functional Objects

Thrust provides functional objects similar to those in the C++ Standard Library. These objects define operations that can be applied in algorithms like `transform`, `reduce`, and `sort`.

Common functional objects include:

| Category | Examples |
|----------|----------|
| Arithmetic | `plus`, `minus`, `multiplies`, `divides`, `modulus`, `negate` |
| Comparison | `equal_to`, `not_equal_to`, `greater`, `less`, `greater_equal`, `less_equal` |
| Logical | `logical_and`, `logical_or`, `logical_not` |
| Bitwise | `bit_and`, `bit_or`, `bit_xor`, `bit_not` |

Users can also define custom functors for specialized operations. These functors can be passed to algorithms to customize their behavior.

Sources:
- README.md
- thrust/functional.h

## Type System

Thrust includes a type system that helps with template metaprogramming and ensuring type safety throughout the library. This system enables Thrust to be highly generic while maintaining type safety and optimizing for different types.

Key components include:

- **Type traits**: `iterator_traits`, `pointer_traits`, `allocator_traits`
- **Type transformations**: `remove_reference`, `add_const`, `is_same`, `enable_if`
- **System tags**: Define the execution system (`cuda::tag`, `cpp::tag`, `omp::tag`, `tbb::tag`)

The type system is extensively used internally to handle different types and ensure correct behavior across diverse hardware and software environments.

Sources:
- thrust/detail/type_traits.h
- thrust/iterator/iterator_traits.h

## Version Information

Thrust provides version information through macros that can be checked for compatibility:

```cpp
THRUST_VERSION          // Complete version number
THRUST_MAJOR_VERSION    // Major version
THRUST_MINOR_VERSION    // Minor version
THRUST_SUBMINOR_VERSION // Subminor version
THRUST_PATCH_NUMBER     // Patch number
```

These macros are defined in `thrust/version.h`, which is the only header guaranteed to change with every release.

Sources:
- thrust/version.h
- examples/version.cu

## Other Components

### Random Number Generation

Thrust includes facilities for generating random numbers in parallel, with engines and distributions similar to those in the C++ Standard Library's `<random>` header, but designed for parallel execution.

### Complex Numbers

Thrust provides a complex number implementation that works in both host and device code, supporting the full range of complex arithmetic operations.

### Universal Memory Support

As of Thrust 1.12.0, the library includes built-in support for CUDA's unified memory through `thrust::universal_vector` and `universal_allocator`, making it easier to write code that works efficiently across host and device.

Sources:
- CHANGELOG.md
- testing/cuda/device_side_universal_vector.cu

---

