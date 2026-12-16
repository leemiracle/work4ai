<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/thrust · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/github_pages/releases.md](docs/github_pages/releases.md)
- [examples/version.cu](examples/version.cu)
- [thrust/version.h](thrust/version.h)

</details>



This document provides an introduction to Thrust, a powerful C++ parallel algorithms library for CUDA. Thrust serves as a high-level interface for GPU and CPU parallel programming, offering performance portability and programmer productivity across different hardware architectures.

For detailed information about specific components, see [Core Components](#2) or [Algorithms](#3).

## What is Thrust?

Thrust is the C++ parallel algorithms library that inspired the introduction of parallel algorithms to the C++ Standard Library. It provides a collection of high-level parallel algorithms and data structures that greatly enhance programmer productivity while enabling performance portability between GPUs and multicore CPUs.

Thrust builds on top of established parallel programming frameworks (such as CUDA, TBB, and OpenMP) and provides a number of general-purpose facilities similar to those found in the C++ Standard Library. It is included in the NVIDIA HPC SDK and CUDA Toolkit.

Sources: [README.md:11-23]()

## Design Philosophy

Thrust's design is centered around several key principles:

1. **High-level abstraction**: Thrust provides a high-level interface that abstracts away the details of parallel hardware, allowing developers to focus on algorithms rather than hardware-specific optimizations.

2. **Performance portability**: Code written with Thrust can run efficiently across different parallel architectures, including NVIDIA GPUs and multicore CPUs.

3. **Familiar programming model**: Thrust's API is modeled after the C++ Standard Template Library (STL), making it intuitive for C++ programmers to adopt.

4. **Header-only library**: Thrust is a header-only library, meaning there is no need to build or install separate binaries.

Sources: [README.md:11-18](), [README.md:124-126]()

## High-Level Architecture

Thrust consists of several core components that work together to provide a comprehensive parallel programming environment.

```mermaid
graph TD
    subgraph "Thrust Core Components"
        A["Parallel Algorithms"] --> B["Vector Containers"]
        A --> C["Iterators"]
        A --> D["Memory Management"]
        A --> E["Type System"]
        A --> F["Functional Objects"]
    end
    
    subgraph "Backend Systems"
        G["CUDA Backend"] 
        H["CPP Backend"]
        I["OpenMP Backend"]
        J["TBB Backend"]
    end
    
    A --> G
    A --> H
    A --> I
    A --> J
    
    K["Applications"] --> A
```

Sources: [README.md:11-24]()

The core architecture of Thrust can be broken down into:

1. **Parallel Algorithms**: A rich set of parallel algorithms including sorting, transformations, reductions, and scans.

2. **Vector Containers**: Data structures like `thrust::host_vector` and `thrust::device_vector` that manage memory allocation and data transfer.

3. **Iterators**: Various iterator types that control how algorithms traverse and manipulate data.

4. **Memory Management**: Systems for allocating and deallocating memory on the host and device.

5. **Backends**: Different execution systems (CUDA, CPP, OpenMP, TBB) that Thrust algorithms can be executed on.

## Example Usage

Thrust is best learned through examples. Here's a simple example that demonstrates sorting random numbers using Thrust:

```cpp
// Generate random numbers on the host
thrust::host_vector<int> h_vec(1000);
thrust::generate(h_vec.begin(), h_vec.end(), rand);

// Transfer data to the device
thrust::device_vector<int> d_vec = h_vec;

// Sort data on the device
thrust::sort(d_vec.begin(), d_vec.end());

// Transfer data back to host
thrust::copy(d_vec.begin(), d_vec.end(), h_vec.begin());
```

This example demonstrates several core features of Thrust:
- Using vector containers for memory management
- Automatic data transfer between host and device
- Invoking parallel algorithms with a simple, STL-like syntax

Sources: [README.md:30-56]()

## Execution Model

Thrust uses an execution policy model to determine where and how algorithms are executed. The execution policy is specified as the first argument to algorithm calls.

```mermaid
graph LR
    subgraph "Thrust Execution Policies"
        A["thrust::host"] ----> B["CPP/OpenMP/TBB"]
        C["thrust::device"] ----> D["CUDA"]
        E["thrust::cuda::par"] ----> D
        F["thrust::cuda::par_nosync"] ----> D
        G["thrust::omp::par"] ----> H["OpenMP"]
        I["thrust::tbb::par"] ----> J["TBB"]
    end
```

Sources: [README.md:148-153]()

Key execution policies include:
- `thrust::host`: Executes algorithms on the CPU using the selected host system
- `thrust::device`: Executes algorithms on the GPU (when using the CUDA backend)
- `thrust::cuda::par`: Explicit CUDA parallel execution
- `thrust::cuda::par_nosync`: CUDA execution without synchronization (introduced in Thrust 1.16.0)

Thrust will use the CPP (serial) host system and CUDA device system by default if not otherwise specified via compiler definitions.

## Memory Management 

Thrust provides comprehensive memory management facilities across different memory spaces.

```mermaid
graph TD
    subgraph "Memory Management System"
        A["Vector Containers"] --> B["host_vector"]
        A --> C["device_vector"]
        A --> D["universal_vector"]
        
        E["Memory Resources"] --> F["host_memory_resource"]
        E --> G["device_memory_resource"]
        E --> H["universal_memory_resource"]
        
        I["Allocators"] --> J["host allocators"]
        I --> K["device allocators"]
        I --> L["universal allocators"]
    end
    
    A --> E
    A --> I
```

Sources: [README.md:40-54]()

Thrust provides several vector types that manage memory in different spaces:
- `thrust::host_vector`: Manages memory on the host (CPU)
- `thrust::device_vector`: Manages memory on the device (GPU)
- `thrust::universal_vector`: Manages unified memory accessible from both host and device

These containers handle memory allocation, deallocation, and data transfer automatically, simplifying GPU programming.

## Algorithms

Thrust provides a wide range of parallel algorithms that mirror many of those found in the C++ Standard Library, but with parallel execution capabilities.

```mermaid
graph TD
    subgraph "Algorithm Categories"
        A["Thrust Algorithms"] --> B["Transformations"]
        A --> C["Reductions"]
        A --> D["Scans"]
        A --> E["Sorting"]
        A --> F["Searching"]
        A --> G["Partitioning"]
        
        B --> B1["transform"]
        C --> C1["reduce"]
        C --> C2["reduce_by_key"]
        D --> D1["inclusive_scan"]
        D --> D2["exclusive_scan"]
        E --> E1["sort"]
        E --> E2["stable_sort"]
        F --> F1["find"]
        F --> F2["binary_search"]
        G --> G1["partition"]
    end
```

Sources: [README.md:61-81](), [README.md:87-118]()

Some key algorithm categories include:
- **Transformations**: Apply operations to each element in a sequence
- **Reductions**: Combine elements of a sequence into a single value
- **Scans**: Compute prefix sums or other cumulative operations
- **Sorting**: Order elements according to specified criteria
- **Searching**: Find elements in a sequence
- **Partitioning**: Divide sequences into groups based on predicates

Thrust also provides asynchronous variants of many algorithms in the `thrust::async` namespace that return `thrust::future` objects, enabling non-blocking operations.

## Iterators

Thrust provides a variety of iterators that control how algorithms access and interpret data.

```mermaid
graph TD
    subgraph "Iterator System"
        A["Thrust Iterators"] --> B["Container Iterators"]
        A --> C["Fancy Iterators"]
        
        B --> B1["vector::iterator"]
        B --> B2["vector::const_iterator"]
        
        C --> C1["counting_iterator"]
        C --> C2["transform_iterator"]
        C --> C3["zip_iterator"]
        C --> C4["permutation_iterator"]
        C --> C5["constant_iterator"]
    end
```

Sources: [README.md:61-118]()

Key iterator types include:
- **Container Iterators**: Basic iterators for Thrust containers
- **Fancy Iterators**: Special-purpose iterators that provide additional functionality:
  - `counting_iterator`: Produces a sequence of increasing values
  - `transform_iterator`: Applies a function to elements as they are accessed
  - `zip_iterator`: Combines multiple iterators into one
  - `permutation_iterator`: Rearranges elements according to a map

## Version and Compatibility

Thrust uses a versioning scheme with major, minor, and subminor versions. The version information is encoded in the following macros:

```cpp
THRUST_VERSION          // Combined version number (MMNNSS format)
THRUST_MAJOR_VERSION    // Major version number
THRUST_MINOR_VERSION    // Minor version number
THRUST_SUBMINOR_VERSION // Subminor version number
THRUST_PATCH_NUMBER     // Patch number (legacy, set to 0)
```

Sources: [thrust/version.h:42-75](), [examples/version.cu:1-14]()

Current compatibility requirements:
- C++03 is no longer supported as of Thrust 1.10.0
- C++11 is deprecated
- Minimum supported compilers: GCC 5, Clang 6, MSVC 2017

Sources: [CHANGELOG.md:572-588]()

## Integration with Other Libraries

Thrust is designed to integrate with other CUDA libraries and components of the CUDA ecosystem.

```mermaid
graph TD
    subgraph "CUDA Ecosystem Integration"
        A["Thrust"] --- B["CUB"]
        A --- C["CUDA Runtime API"]
        A --- D["C++ STL"]
        A --- E["libcu++"]
    end
```

Sources: [CHANGELOG.md:44-56](), [README.md:16-18]()

Key integrations include:
- **CUB**: A low-level CUDA primitives library that Thrust uses for implementing some algorithms
- **CUDA Runtime API**: Thrust interacts with the CUDA runtime for device management, memory allocation, and kernel execution
- **libcu++**: NVIDIA's C++ Standard Library implementation that Thrust depends on

## Release History

Thrust has a long history of development alongside the CUDA Toolkit.

| Version | Included In |
|---------|-------------|
| 2.0.1   | CUDA Toolkit 12.0 |
| 1.15.0  | CUDA Toolkit 11.6 |
| 1.13.1  | CUDA Toolkit 11.5 |
| 1.12.1  | CUDA Toolkit 11.4 |
| 1.11.0  | CUDA Toolkit 11.3 |
| 1.10.0  | CUDA Toolkit 11.2 |
| 1.9.10-1| CUDA Toolkit 11.1 |
| 1.9.9   | CUDA Toolkit 11.0 |

Sources: [docs/github_pages/releases.md:1-60](), [CHANGELOG.md:1-806]()

## Summary

Thrust is a powerful, flexible library that brings high-level parallel programming to C++. By providing familiar STL-like interfaces and abstractions over different parallel architectures, Thrust enables developers to write efficient parallel code without dealing with the complexities of GPU programming directly.

Thrust's comprehensive feature set includes vector containers, iterators, algorithms, memory management facilities, and backend support for different execution platforms, making it a complete solution for parallel programming in C++.

---

