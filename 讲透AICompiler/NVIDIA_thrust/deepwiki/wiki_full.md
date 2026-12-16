# Page: Overview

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

# Page: Core Components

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

# Page: Vector Containers

# Vector Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/cuda/device_side_universal_vector.cu](testing/cuda/device_side_universal_vector.cu)
- [testing/vector.cu](testing/vector.cu)
- [thrust/detail/vector_base.h](thrust/detail/vector_base.h)
- [thrust/detail/vector_base.inl](thrust/detail/vector_base.inl)
- [thrust/device_vector.h](thrust/device_vector.h)
- [thrust/host_vector.h](thrust/host_vector.h)
- [thrust/system/cpp/detail/vector.inl](thrust/system/cpp/detail/vector.inl)

</details>



This document describes the vector container types provided by the Thrust library. Vector containers are dynamic arrays that can resize at runtime, similar to `std::vector` in the C++ Standard Library. Thrust implements specialized vector containers for both host (CPU) and device (GPU) memory spaces, enabling developers to manage data efficiently across heterogeneous computing environments. For information about memory management that underlies these containers, see [Memory Management](#2.2).

## Overview

Vector containers in Thrust are designed to provide a familiar interface similar to `std::vector` while handling the complexities of CUDA memory management. They allow developers to allocate memory, transfer data between host and device, and perform operations with minimal boilerplate code.

```mermaid
graph TD
    subgraph "Vector Containers"
        A["vector_base (detail)"]
        B["host_vector"]
        C["device_vector"]
        D["universal_vector"]
        
        A --> B
        A --> C
        A --> D
    end
    
    subgraph "Memory System"
        E["Allocators"]
        F["Memory Resources"]
    end
    
    B --> E
    C --> E
    D --> E
    E --> F
```

Sources: [thrust/detail/vector_base.h:40-565](), [thrust/host_vector.h:52-518](), [thrust/device_vector.h:51-496]()

### Vector Container Types

Thrust provides three main vector container types:

1. **host_vector**: Stores elements in host (CPU) memory
2. **device_vector**: Stores elements in device (GPU) memory
3. **universal_vector**: Stores elements in managed memory accessible from both host and device

All of these containers are built on a common implementation base class called `vector_base`, which defines most of the functionality.

```mermaid
classDiagram
    class vector_base {
        -storage_type m_storage
        -size_type m_size
        +vector_base()
        +vector_base(size_type n)
        +size_type size()
        +bool empty()
        +void resize()
        +void reserve()
        +reference operator[](size_type)
        +iterator begin()
        +iterator end()
        +void push_back(value_type)
        +void pop_back()
        +void swap(vector_base&)
    }
    
    class host_vector {
        +host_vector()
        +host_vector(size_type n)
        +host_vector(InputIterator first, InputIterator last)
    }
    
    class device_vector {
        +device_vector()
        +device_vector(size_type n)
        +device_vector(InputIterator first, InputIterator last)
    }
    
    vector_base <|-- host_vector
    vector_base <|-- device_vector
```

Sources: [thrust/detail/vector_base.h:40-565](), [thrust/host_vector.h:52-68](), [thrust/device_vector.h:51-68]()

## Common Vector Interface

All Thrust vector containers implement a common interface similar to `std::vector`. This makes it easy to switch between different memory spaces without changing code structure.

### Construction

Vectors can be constructed in several ways:

```cpp
// Default constructor
thrust::host_vector<int> h1;
thrust::device_vector<int> d1;

// Size constructor
thrust::host_vector<int> h2(10);  // Creates a vector with 10 default-initialized elements
thrust::device_vector<int> d2(10);

// Size and value constructor
thrust::host_vector<int> h3(10, 42);  // Creates a vector with 10 elements initialized to 42
thrust::device_vector<int> d3(10, 42);

// Copy constructor
thrust::host_vector<int> h4 = h3;     // Copies from another host_vector
thrust::device_vector<int> d4 = d3;   // Copies from another device_vector

// Cross-space copy constructor
thrust::device_vector<int> d5 = h3;   // Copies from host to device
thrust::host_vector<int> h5 = d3;     // Copies from device to host

// From standard containers
std::vector<int> std_vec(10, 42);
thrust::host_vector<int> h6 = std_vec;
thrust::device_vector<int> d6 = std_vec;

// From iterator range
thrust::host_vector<int> h7(h3.begin(), h3.end());
thrust::device_vector<int> d7(d3.begin(), d3.end());

// With initializer lists (C++11 and later)
thrust::host_vector<int> h8{1, 2, 3, 4, 5};
thrust::device_vector<int> d8{1, 2, 3, 4, 5};
```

Sources: [thrust/host_vector.h:69-258](), [thrust/device_vector.h:68-235](), [testing/vector.cu:15-238]()

### Element Access

Vectors provide various methods for accessing elements:

```cpp
thrust::device_vector<int> d_vec(5, 42);

// Using operator[]
int element = d_vec[2];

// Using front() and back()
int first = d_vec.front();
int last = d_vec.back();

// Using data() to get a pointer to the first element
int* ptr = d_vec.data();

// Iterators
thrust::device_vector<int>::iterator it = d_vec.begin();
thrust::device_vector<int>::iterator end = d_vec.end();
```

Sources: [thrust/detail/vector_base.h:261-401](), [testing/vector.cu:68-107]()

### Size and Capacity

Vectors provide methods to query and manipulate their size and capacity:

```cpp
thrust::device_vector<int> d_vec(10);

// Query size
size_t size = d_vec.size();
bool is_empty = d_vec.empty();

// Query capacity
size_t capacity = d_vec.capacity();
size_t max_size = d_vec.max_size();

// Modify size
d_vec.resize(15);           // Resize to 15 elements
d_vec.resize(20, 99);       // Resize to 20 elements, new elements initialized to 99

// Reserve capacity
d_vec.reserve(100);         // Reserve space for 100 elements

// Shrink to fit
d_vec.shrink_to_fit();      // Reduce capacity to match size
```

Sources: [thrust/detail/vector_base.h:209-252](), [thrust/detail/vector_base.inl:337-443](), [testing/vector.cu:587-710]()

### Modifiers

Vectors provide methods to add, remove, and modify elements:

```cpp
thrust::device_vector<int> d_vec;

// Add elements
d_vec.push_back(42);                // Add an element to the end

// Remove elements
d_vec.pop_back();                   // Remove the last element
d_vec.erase(d_vec.begin() + 2);     // Remove the element at index 2
d_vec.erase(d_vec.begin(), d_vec.begin() + 3);  // Remove a range of elements
d_vec.clear();                      // Remove all elements

// Insert elements
d_vec.insert(d_vec.begin(), 99);    // Insert an element at the beginning
d_vec.insert(d_vec.begin() + 2, 3, 55);  // Insert 3 copies of 55 at index 2

// Assign new content
d_vec.assign(5, 77);                // Assign 5 copies of value 77
d_vec.assign(other_vec.begin(), other_vec.end());  // Assign from range

// Swap content
thrust::device_vector<int> other_vec(10, 33);
d_vec.swap(other_vec);              // Swap content with another vector
```

Sources: [thrust/detail/vector_base.h:402-489](), [thrust/detail/vector_base.inl:642-736](), [testing/vector.cu:374-459]()

## Memory Management

Thrust vector containers handle memory management differently depending on their type:

```mermaid
graph TD
    A["host_vector"]
    B["device_vector"]
    C["universal_vector"]
    
    A -->|"Allocates in"| D["Host Memory (RAM)"]
    B -->|"Allocates in"| E["Device Memory (GPU)"]
    C -->|"Allocates in"| F["Unified Memory (Accessible from host & device)"]
    
    G["vector_base"]
    G -->|"Uses"| H["contiguous_storage"]
    H -->|"Uses"| I["Allocator"]
    
    A -->|"Inherits from"| G
    B -->|"Inherits from"| G
    C -->|"Inherits from"| G
```

Sources: [thrust/detail/vector_base.h:44-45](), [thrust/host_vector.h:52-54](), [thrust/device_vector.h:51-56]()

### Internal Storage

All vector containers use a `contiguous_storage` class to manage memory, which in turn uses an allocator. The key difference between `host_vector` and `device_vector` is the allocator they use:

- `host_vector` uses `std::allocator` by default
- `device_vector` uses `thrust::device_allocator` by default
- `universal_vector` uses a unified memory allocator

When data is transferred between host and device vectors (for example, when constructing a `device_vector` from a `host_vector`), Thrust handles the memory copies automatically.

Sources: [thrust/detail/vector_base.h:44-45](), [thrust/host_vector.h:52-54](), [thrust/device_vector.h:51-56]()

## Implementation Details

The implementation of vector containers in Thrust follows a layered approach:

```mermaid
graph TD
    A["User Code"]
    B["host_vector / device_vector"]
    C["vector_base"]
    D["contiguous_storage"]
    E["allocator"]
    F["Memory System"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

The `vector_base` class implements most of the functionality, including:

1. Size and capacity management
2. Element access
3. Iterators
4. Memory management operations (allocation, deallocation, construction, destruction)
5. Element insertion and erasure

The `host_vector` and `device_vector` classes are thin wrappers around `vector_base` that primarily specify the allocator to use.

Sources: [thrust/detail/vector_base.h:40-565](), [thrust/detail/vector_base.inl:35-1255]()

### Copy Semantics

Vector containers support deep copying of elements between memory spaces. When copying between vectors in different memory spaces, such as from `host_vector` to `device_vector`, Thrust automatically performs the necessary memory transfers.

```cpp
// Initialize a host_vector
thrust::host_vector<int> h_vec(10, 42);

// Copy to device_vector (data transferred from host to device)
thrust::device_vector<int> d_vec = h_vec;

// Modify on device
thrust::transform(d_vec.begin(), d_vec.end(), d_vec.begin(), 
                 thrust::constant_iterator<int>(2), thrust::multiplies<int>());

// Copy back to host (data transferred from device to host)
h_vec = d_vec;
```

Sources: [thrust/host_vector.h:126-169](), [thrust/device_vector.h:118-155](), [testing/vector.cu:260-353]()

### Move Semantics

In C++11 and later, vector containers also support move semantics, which can avoid unnecessary copying:

```cpp
// Move a host_vector (no data copying occurs)
thrust::host_vector<int> h_vec1(1000000, 42);
thrust::host_vector<int> h_vec2 = std::move(h_vec1);  // h_vec1 is now empty

// Move a device_vector (no data copying occurs)
thrust::device_vector<int> d_vec1(1000000, 42);
thrust::device_vector<int> d_vec2 = std::move(d_vec1);  // d_vec1 is now empty
```

Sources: [thrust/host_vector.h:138-169](), [thrust/device_vector.h:128-155](), [testing/vector.cu:789-838]()

## Performance Considerations

When using vector containers in Thrust, consider the following performance aspects:

1. **Memory Transfers**: Copying between `host_vector` and `device_vector` involves memory transfers, which can be expensive. Minimize these transfers when possible.

2. **Resizing**: When a vector grows beyond its capacity, it needs to allocate new memory, copy existing elements, and deallocate the old memory. This is particularly expensive for device memory. Use `reserve()` to preallocate memory when you know the approximate size in advance.

3. **Temporary Vectors**: When temporary vectors are needed for an algorithm, consider using vector iterators directly with Thrust algorithms instead of creating intermediate vectors.

4. **Memory Layout**: Vector containers store elements contiguously, which is optimal for many Thrust algorithms. However, for complex structures, consider using "structure of arrays" (SoA) instead of "array of structures" (AoS) for better memory access patterns on GPUs.

5. **Allocators**: Custom allocators can be used to optimize memory allocation strategies for specific use cases.

Sources: [thrust/detail/vector_base.inl:390-425](), [thrust/detail/vector_base.inl:866-914]()

## Common Usage Patterns

### Interoperability with Standard Library

Thrust vector containers can interoperate seamlessly with standard library containers:

```cpp
// Initialize with data from std::vector
std::vector<float> std_vec(100, 3.14f);
thrust::device_vector<float> d_vec(std_vec.begin(), std_vec.end());

// Process on the device
thrust::transform(d_vec.begin(), d_vec.end(), d_vec.begin(), thrust::negate<float>());

// Copy back to std::vector
std::vector<float> result(d_vec.size());
thrust::copy(d_vec.begin(), d_vec.end(), result.begin());
```

Sources: [thrust/host_vector.h:190-201](), [thrust/device_vector.h:174-183](), [testing/vector.cu:137-197]()

### Vector of Vectors

Vectors can contain other vectors as elements, which is useful for handling nested data structures:

```cpp
// Create a vector of vectors on the host
thrust::host_vector<thrust::host_vector<int>> nested_h_vec(10);
for(int i = 0; i < 10; i++) {
    nested_h_vec[i].resize(i+1, i);
}

// Transfer to device (each inner vector will be copied to device memory)
thrust::device_vector<thrust::device_vector<int>> nested_d_vec = nested_h_vec;
```

Sources: [testing/cuda/device_side_universal_vector.cu:6-56]()

### Custom Data Types

Vectors can store custom data types, as long as they are copyable:

```cpp
struct MyStruct {
    int x;
    float y;
    
    __host__ __device__
    bool operator==(const MyStruct& other) const {
        return x == other.x && y == other.y;
    }
};

// Create a vector of custom structures
thrust::device_vector<MyStruct> d_vec(100);
```

Sources: [testing/vector.cu:712-763]()

## Conclusion

Thrust's vector containers provide a powerful and flexible way to manage data across host and device memory spaces. They combine the familiar interface of `std::vector` with automatic memory management for CUDA devices, making it easier to write efficient heterogeneous computing code.

By understanding the different vector types, their memory management strategies, and common usage patterns, developers can effectively leverage Thrust's vector containers to build high-performance CUDA applications.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/allocator.cu](testing/allocator.cu)
- [testing/tuple_algorithms.cu](testing/tuple_algorithms.cu)
- [thrust/allocate_unique.h](thrust/allocate_unique.h)
- [thrust/detail/allocator/allocator_traits.h](thrust/detail/allocator/allocator_traits.h)
- [thrust/detail/allocator/allocator_traits.inl](thrust/detail/allocator/allocator_traits.inl)
- [thrust/detail/allocator/copy_construct_range.h](thrust/detail/allocator/copy_construct_range.h)
- [thrust/detail/allocator/copy_construct_range.inl](thrust/detail/allocator/copy_construct_range.inl)
- [thrust/detail/allocator/default_construct_range.h](thrust/detail/allocator/default_construct_range.h)
- [thrust/detail/allocator/default_construct_range.inl](thrust/detail/allocator/default_construct_range.inl)
- [thrust/detail/allocator/destroy_range.h](thrust/detail/allocator/destroy_range.h)
- [thrust/detail/allocator/destroy_range.inl](thrust/detail/allocator/destroy_range.inl)
- [thrust/detail/allocator/fill_construct_range.h](thrust/detail/allocator/fill_construct_range.h)
- [thrust/detail/allocator/fill_construct_range.inl](thrust/detail/allocator/fill_construct_range.inl)
- [thrust/detail/contiguous_storage.h](thrust/detail/contiguous_storage.h)
- [thrust/detail/contiguous_storage.inl](thrust/detail/contiguous_storage.inl)
- [thrust/system/cpp/detail/memory.inl](thrust/system/cpp/detail/memory.inl)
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

</details>



## Purpose and Scope

This document describes the memory management subsystem in Thrust, which provides abstractions and mechanisms for allocating, deallocating, and managing memory across different execution environments. The memory management system allows Thrust algorithms to efficiently operate on data in different memory spaces while providing a consistent interface.

The document covers allocators, memory resources, pointer abstractions, allocation/deallocation operations, and memory lifecycle management. For information about device pointers and references specifically, see [Device Pointers and References](#2.4).

## Overview

Thrust's memory management system is designed to work across different backends (CUDA, CPP, OpenMP, TBB) while providing a consistent programming interface. The system consists of several key components:

1. **Allocators** - Types responsible for memory allocation and deallocation
2. **Memory Resources** - Underlying resources providing memory
3. **Pointer Abstractions** - Smart pointer types that maintain type safety across memory spaces
4. **Memory Operations** - Functions for basic memory management tasks
5. **Vector Containers** - High-level containers built on top of the memory management system

These components work together to provide a comprehensive memory management solution that abstracts away the complexity of different memory spaces.

```mermaid
graph TD
    subgraph "Thrust Memory Management System"
        A["Allocator Abstractions"] --> B["Backend-Specific Allocators"]
        A --> C["Allocator Traits"]
        A --> G["Vector Implementation"]
        
        B --> D["CUDA Allocators"]
        B --> E["CPP Allocators"]
        B --> F["Other Backend Allocators"]
        
        H["Memory Resources"] --> B
        
        I["Memory Operations"] --> J["malloc/free"]
        I --> K["construct/destroy"]
        
        L["Pointer Abstractions"] --> M["device_ptr"]
        L --> N["raw pointers"]
        
        G --> O["host_vector"]
        G --> P["device_vector"]
        G --> Q["universal_vector"]
    end
```

Sources:
- [thrust/system/cuda/memory.h:30-104]()
- [thrust/detail/allocator/allocator_traits.h:259-401]()
- [thrust/system/cpp/memory.h:30-95]()
- [thrust/system/omp/memory.h:30-96]()
- [thrust/system/tbb/memory.h:30-98]()

## Allocators

Allocators in Thrust are responsible for memory allocation and deallocation. Each backend has its own allocator implementations that encapsulate the details of memory management for that specific execution environment.

### Allocator Types

Thrust provides several types of allocators:

1. **Regular Allocators** (e.g., `cuda::allocator`, `cpp::allocator`) - Allocate memory in their respective memory spaces
2. **Universal Allocators** (e.g., `cuda::universal_allocator`) - Allocate memory that can be accessed from both host and device code

```mermaid
graph TD
    subgraph "Thrust Allocator Hierarchy"
        A["Allocator Interface"] --> B["Backend-Specific Allocators"]
        
        B --> C["cuda::allocator<T>"]
        B --> D["cpp::allocator<T>"]
        B --> E["omp::allocator<T>"]
        B --> F["tbb::allocator<T>"]
        
        G["Universal Allocators"] --> H["cuda::universal_allocator<T>"]
        G --> I["cpp::universal_allocator<T>"]
        G --> J["omp::universal_allocator<T>"]
        G --> K["tbb::universal_allocator<T>"]
    end
```

### Allocator Implementation

Backend-specific allocators are implemented as stateless resource allocators that delegate to their respective memory resources:

```cpp
template<typename T>
using allocator = thrust::mr::stateless_resource_allocator<
  T, thrust::system::cuda::memory_resource
>;
```

Sources:
- [thrust/system/cuda/memory.h:67-75]()
- [thrust/system/cpp/memory.h:67-75]()
- [thrust/system/omp/memory.h:67-75]()
- [thrust/system/tbb/memory.h:67-77]()

### Universal Allocators

Universal allocators allocate memory that can be accessed by both host and device code. They are particularly useful for data that needs to be shared between host and device operations:

```cpp
template<typename T>
using universal_allocator = thrust::mr::stateless_resource_allocator<
  T, thrust::system::cuda::universal_memory_resource
>;
```

Sources:
- [thrust/system/cuda/memory.h:77-83]()
- [thrust/system/cpp/memory.h:77-83]()
- [thrust/system/omp/memory.h:77-83]()
- [thrust/system/tbb/memory.h:77-85]()

## Allocator Traits

Thrust provides an `allocator_traits` template that offers a uniform interface to work with any allocator type. This is similar to `std::allocator_traits` but is designed to work across different execution environments.

```mermaid
graph TD
    subgraph "Allocator Traits System"
        A["allocator_traits<Alloc>"] --> B["Memory Allocation"]
        A --> C["Object Construction"]
        A --> D["Object Destruction"]
        A --> E["Memory Deallocation"]
        
        F["allocator_system<Alloc>"] --> G["System Tag Extraction"]
        
        B --> H["allocate()"]
        E --> I["deallocate()"]
        C --> J["construct()"]
        D --> K["destroy()"]
    end
```

### Key Operations

`allocator_traits` provides several key operations:

1. **Allocation/Deallocation**:
   - `allocate` - Allocates memory for objects
   - `deallocate` - Releases allocated memory

2. **Construction/Destruction**:
   - `construct` - Constructs objects in allocated memory
   - `destroy` - Destroys objects before deallocation

3. **Property Access**:
   - `max_size` - Maximum number of elements an allocator can allocate
   - `system` - Access to the execution system of the allocator

Sources:
- [thrust/detail/allocator/allocator_traits.h:259-401]()
- [thrust/detail/allocator/allocator_traits.inl:32-460]()

## Memory Operations

Thrust provides low-level memory operations for direct memory management.

### malloc and free

Each backend provides its own implementation of `malloc` and `free`:

```cpp
// CUDA example
inline __host__ __device__ pointer<void> malloc(std::size_t n);
template <typename T>
inline __host__ __device__ pointer<T> malloc(std::size_t n);
inline __host__ __device__ void free(pointer<void> ptr);
```

### Memory Range Operations

Thrust also provides higher-level operations for common memory range tasks:

1. **Construction**:
   - `default_construct_range` - Default constructs a range of objects
   - `fill_construct_range` - Constructs a range with a specific value
   - `copy_construct_range` - Constructs a range by copying from another range

2. **Destruction**:
   - `destroy_range` - Destroys a range of objects

```mermaid
graph LR
    subgraph "Memory Range Operations"
        A["contiguous_storage"] --> B["allocate()"]
        A --> C["deallocate()"]
        A --> D["construct operations"]
        A --> E["destroy operations"]
        
        D --> F["default_construct_n()"]
        D --> G["uninitialized_fill_n()"]
        D --> H["uninitialized_copy()"]
        
        E --> I["destroy()"]
    end
```

Sources:
- [thrust/system/cuda/memory.h:34-65]()
- [thrust/system/cpp/memory.h:34-65]()
- [thrust/system/omp/memory.h:34-65]()
- [thrust/system/tbb/memory.h:34-67]()
- [thrust/detail/allocator/default_construct_range.inl:32-111]()
- [thrust/detail/allocator/fill_construct_range.inl:32-113]()
- [thrust/detail/allocator/copy_construct_range.inl:32-309]()
- [thrust/detail/allocator/destroy_range.inl:32-166]()

## Contiguous Storage

The `contiguous_storage` class is a core component in Thrust's memory management system. It provides a mechanism for managing a contiguous block of memory with associated allocation, deallocation, and element manipulation functionality.

### Key Features

1. **Memory Management**:
   - Allocation and deallocation of memory blocks
   - Support for different allocator types

2. **Element Operations**:
   - Construction and destruction of elements
   - Fill, copy, and default construction utilities

3. **Iterator Support**:
   - Iterators for traversing the contiguous memory
   - Compatibility with Thrust algorithms

```mermaid
graph TD
    subgraph "contiguous_storage<T,Alloc>"
        A["Memory Block Management"] --> B["allocate/deallocate"]
        A --> C["swap"]
        
        D["Element Operations"] --> E["default_construct_n"]
        D --> F["uninitialized_fill_n"]
        D --> G["uninitialized_copy"]
        D --> H["destroy"]
        
        I["Iterator Support"] --> J["begin/end"]
        I --> K["data"]
    end
```

Sources:
- [thrust/detail/contiguous_storage.h:32-224]()
- [thrust/detail/contiguous_storage.inl:32-548]()

## Backend-Specific Memory Management

Each backend in Thrust (CUDA, CPP, OpenMP, TBB) implements its own version of the memory management interfaces. This allows Thrust to operate efficiently across different execution environments while providing a consistent API.

### CUDA Memory Management

The CUDA backend implements memory management using CUDA runtime functions:

```mermaid
graph TD
    subgraph "CUDA Memory Management"
        A["cuda::malloc/free"] --> B["CUDA Runtime"]
        A --> C["Device Memory"]
        
        D["cuda::allocator<T>"] --> A
        
        E["cuda::universal_allocator<T>"] --> F["CUDA Unified Memory"]
        F --> G["cudaMallocManaged()"]
    end
```

The CUDA backend supports both regular device memory and unified memory.

Sources:
- [thrust/system/cuda/memory.h:30-104]()
- [thrust/system/cuda/detail/memory.inl:20-51]()

### CPP Memory Management

The CPP backend implements memory management using standard C++ memory allocation:

```mermaid
graph TD
    subgraph "CPP Memory Management"
        A["cpp::malloc/free"] --> B["Standard C++ Allocation"]
        A --> C["Host Memory"]
        
        D["cpp::allocator<T>"] --> A
    end
```

Sources:
- [thrust/system/cpp/memory.h:30-95]()
- [thrust/system/cpp/detail/memory.inl:20-51]()

### Other Backends

The OpenMP and TBB backends follow a similar pattern, providing their own implementations of the memory management interfaces.

Sources:
- [thrust/system/omp/memory.h:30-96]()
- [thrust/system/omp/detail/memory.inl:20-85]()
- [thrust/system/tbb/memory.h:30-98]()
- [thrust/system/tbb/detail/memory.inl:20-86]()

## Vector Containers and Memory Management

Thrust's vector containers (`host_vector`, `device_vector`, etc.) are built on top of the memory management system. They provide high-level container abstractions that handle memory management automatically.

```mermaid
graph TD
    subgraph "Vector Container Memory Management"
        A["Vector Containers"] --> B["host_vector<T>"]
        A --> C["device_vector<T>"]
        A --> D["universal_vector<T>"]
        
        B --> E["cpp::allocator<T>"]
        C --> F["cuda::allocator<T>"]
        D --> G["cuda::universal_allocator<T>"]
        
        H["vector_base<T,Allocator>"] --> I["contiguous_storage<T,Allocator>"]
        I --> J["Allocator"]
        I --> K["Memory Block"]
    end
```

### Backend-Specific Vectors

Each backend (CUDA, CPP, OpenMP, TBB) provides its own vector implementations:

1. **Regular Vectors**:
   - `cuda::vector<T>`
   - `cpp::vector<T>`
   - `omp::vector<T>`
   - `tbb::vector<T>`

2. **Universal Vectors**:
   - `cuda::universal_vector<T>`
   - `cpp::universal_vector<T>`
   - `omp::universal_vector<T>`
   - `tbb::universal_vector<T>`

Sources:
- [thrust/system/cuda/vector.h:30-86]()
- [thrust/system/cpp/vector.h:30-82]()
- [thrust/system/omp/vector.h:30-82]()
- [thrust/system/tbb/vector.h:30-82]()

## Advanced Memory Management

### Memory Lifecycle

Thrust provides several mechanisms for managing the lifecycle of objects in memory:

1. **Construction**:
   - Default construction
   - Fill construction
   - Copy construction

2. **Destruction**:
   - Range destruction
   - Element-wise destruction

3. **Memory Reuse**:
   - Allocator rebinding
   - Swap functionality

### Allocator-Aware Construction and Destruction

Thrust implements allocator-aware construction and destruction through a set of helper functions that understand the properties of both allocators and the types being constructed/destroyed:

1. **Construction Helpers**:
   - Check if an allocator has custom construction behavior
   - Handle trivial vs. non-trivial types differently

2. **Destruction Helpers**:
   - Check if an allocator has custom destruction behavior
   - Optimize for trivial destructors

Sources:
- [thrust/detail/allocator/default_construct_range.inl:32-111]()
- [thrust/detail/allocator/fill_construct_range.inl:32-113]()
- [thrust/detail/allocator/copy_construct_range.inl:32-309]()
- [thrust/detail/allocator/destroy_range.inl:32-166]()

## Smart Memory Management

Thrust includes support for smart memory management through utilities like `allocate_unique`, which provides a `std::unique_ptr`-like semantics with allocator awareness:

```mermaid
graph TD
    subgraph "Smart Memory Management"
        A["allocate_unique<T>"] --> B["std::unique_ptr with allocator_delete"]
        A --> C["Automatic Lifetime Management"]
        
        D["allocate_unique_n<T>"] --> E["Array Memory Management"]
        
        F["uninitialized_allocate_unique<T>"] --> G["Allocation without Construction"]
    end
```

Sources:
- [thrust/allocate_unique.h:31-439]()

## Conclusion

Thrust's memory management system provides a comprehensive set of tools for working with memory across different execution environments. By abstracting the details of memory allocation, construction, destruction, and deallocation, Thrust enables efficient and safe memory usage in heterogeneous computing environments.

The system is designed to be extensible, allowing custom allocators and memory resources to be integrated seamlessly. The consistent interface across backends enables portable code while still taking advantage of backend-specific optimizations.

---

# Page: Iterators and Adaptors

# Iterators and Adaptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/constant_iterator.cu](testing/constant_iterator.cu)
- [testing/reverse_iterator.cu](testing/reverse_iterator.cu)
- [thrust/detail/tuple_transform.h](thrust/detail/tuple_transform.h)
- [thrust/detail/type_traits.h](thrust/detail/type_traits.h)
- [thrust/detail/type_traits/has_trivial_assign.h](thrust/detail/type_traits/has_trivial_assign.h)
- [thrust/detail/type_traits/iterator/is_output_iterator.h](thrust/detail/type_traits/iterator/is_output_iterator.h)
- [thrust/detail/type_traits/result_of_adaptable_function.h](thrust/detail/type_traits/result_of_adaptable_function.h)
- [thrust/iterator/constant_iterator.h](thrust/iterator/constant_iterator.h)
- [thrust/iterator/counting_iterator.h](thrust/iterator/counting_iterator.h)
- [thrust/iterator/detail/any_assign.h](thrust/iterator/detail/any_assign.h)
- [thrust/iterator/detail/constant_iterator_base.h](thrust/iterator/detail/constant_iterator_base.h)
- [thrust/iterator/detail/counting_iterator.inl](thrust/iterator/detail/counting_iterator.inl)
- [thrust/iterator/detail/discard_iterator_base.h](thrust/iterator/detail/discard_iterator_base.h)
- [thrust/iterator/detail/iterator_adaptor_base.h](thrust/iterator/detail/iterator_adaptor_base.h)
- [thrust/iterator/detail/normal_iterator.h](thrust/iterator/detail/normal_iterator.h)
- [thrust/iterator/detail/permutation_iterator_base.h](thrust/iterator/detail/permutation_iterator_base.h)
- [thrust/iterator/detail/retag.h](thrust/iterator/detail/retag.h)
- [thrust/iterator/detail/reverse_iterator.inl](thrust/iterator/detail/reverse_iterator.inl)
- [thrust/iterator/detail/reverse_iterator_base.h](thrust/iterator/detail/reverse_iterator_base.h)
- [thrust/iterator/detail/tagged_iterator.h](thrust/iterator/detail/tagged_iterator.h)
- [thrust/iterator/detail/transform_iterator.inl](thrust/iterator/detail/transform_iterator.inl)
- [thrust/iterator/detail/zip_iterator.inl](thrust/iterator/detail/zip_iterator.inl)
- [thrust/iterator/detail/zip_iterator_base.h](thrust/iterator/detail/zip_iterator_base.h)
- [thrust/iterator/discard_iterator.h](thrust/iterator/discard_iterator.h)
- [thrust/iterator/iterator_adaptor.h](thrust/iterator/iterator_adaptor.h)
- [thrust/iterator/iterator_facade.h](thrust/iterator/iterator_facade.h)
- [thrust/iterator/permutation_iterator.h](thrust/iterator/permutation_iterator.h)
- [thrust/iterator/retag.h](thrust/iterator/retag.h)
- [thrust/iterator/reverse_iterator.h](thrust/iterator/reverse_iterator.h)
- [thrust/iterator/transform_iterator.h](thrust/iterator/transform_iterator.h)
- [thrust/iterator/zip_iterator.h](thrust/iterator/zip_iterator.h)

</details>



This page documents the iterator system and various iterator adaptors in Thrust. Iterators are core components that provide a uniform way to traverse and manipulate data across different memory spaces. Iterator adaptors extend the functionality of basic iterators by transforming their behavior.

For information about memory management and vector containers that use these iterators, see [Memory Management](#2.2) and [Vector Containers](#2.1).

## Iterator Foundation

The Thrust library provides a powerful iterator system that builds on the concepts established in the C++ Standard Template Library (STL) but extends them to accommodate parallel processing across different memory spaces (host, device, etc.).

```mermaid
graph TD
    A["Iterator Foundation"] --> B["iterator_facade"]
    A --> C["iterator_adaptor"]
    B --> D["Base Iterators"]
    C --> E["Fancy Iterators"]
    
    D --> D1["host_vector::iterator"]
    D --> D2["device_vector::iterator"]
    
    E --> E1["transform_iterator"]
    E --> E2["zip_iterator"]
    E --> E3["counting_iterator"]
    E --> E4["constant_iterator"]
    E --> E5["permutation_iterator"]
    E --> E6["reverse_iterator"]
    E --> E7["discard_iterator"]
    
    F["Iterator Operations"] --> G["retag"]
    F --> H["reinterpret_tag"]
```

The iterator system is built on two primary base classes:

1. **`iterator_facade`**: A class template that implements most of an iterator's functionality based on a small set of core operations you provide.
2. **`iterator_adaptor`**: A simplified interface for creating iterators that adapt the behavior of other iterators.

Sources: [thrust/iterator/iterator_facade.h](), [thrust/iterator/iterator_adaptor.h]()

## Core Iterator Classes

### iterator_facade

`iterator_facade` serves as a base class for defining custom iterators with minimal effort. It handles most of the boilerplate code required for standard-compliant iterators.

```cpp
template<typename Derived, typename Value, typename System, typename Traversal, 
         typename Reference, typename Difference = std::ptrdiff_t>
class iterator_facade;
```

To implement an iterator using `iterator_facade`, you need to:
1. Derive your class from `iterator_facade`
2. Befriend `thrust::iterator_core_access`
3. Implement core functions like `dereference()`, `equal()`, `increment()`, etc.

Sources: [thrust/iterator/iterator_facade.h:244-404]()

### iterator_adaptor

`iterator_adaptor` simplifies the process of creating iterators that adapt or modify the behavior of another iterator (the base iterator). It builds on top of `iterator_facade`.

```cpp
template<typename Derived, typename Base, typename Value = use_default,
         typename System = use_default, typename Traversal = use_default,
         typename Reference = use_default, typename Difference = use_default>
class iterator_adaptor;
```

Most of Thrust's fancy iterators are built using `iterator_adaptor`.

Sources: [thrust/iterator/iterator_adaptor.h:113-233]()

## Fancy Iterators

Thrust provides several specialized iterator adaptors (also called "fancy iterators") that adapt basic iterators to provide additional functionality:

```mermaid
graph LR
    A["Basic Iterator"] --> B["transform_iterator"]
    A --> C["permutation_iterator"]
    A --> D["reverse_iterator"]
    
    E["Value Generator"] --> F["counting_iterator"]
    E --> G["constant_iterator"]
    
    H["Multiple Iterators"] --> I["zip_iterator"]
    
    J["Output Sink"] --> K["discard_iterator"]
```

### transform_iterator

`transform_iterator` adapts an existing iterator by applying a function to the elements when they are dereferenced. This allows for on-the-fly transformation of data without requiring additional storage.

```cpp
template<class AdaptableUnaryFunction, class Iterator, class Reference = use_default, 
         class Value = use_default>
class transform_iterator;
```

Example usage:
```cpp
// Create a transform_iterator that applies square_root to each element
transform_iterator<square_root, FloatIterator> iter(v.begin(), square_root());
```

Sources: [thrust/iterator/transform_iterator.h:188-326](), [thrust/iterator/detail/transform_iterator.inl]()

### zip_iterator

`zip_iterator` combines multiple iterators into a single iterator that, when dereferenced, produces a tuple containing the values from each of the input iterators.

```cpp
template<typename IteratorTuple>
class zip_iterator;
```

This is particularly useful for:
- Creating a virtual array of structures (AoS) from separate arrays (SoA)
- Operating on multiple sequences simultaneously

Example usage:
```cpp
// Combine iterators from two vectors into a single iterator
auto iter = make_zip_iterator(thrust::make_tuple(vec1.begin(), vec2.begin()));
```

Sources: [thrust/iterator/zip_iterator.h:138-221](), [thrust/iterator/detail/zip_iterator.inl](), [thrust/iterator/detail/zip_iterator_base.h]()

### counting_iterator

`counting_iterator` generates a sequence of values on-the-fly by incrementing an internal counter, without storing the sequence in memory.

```cpp
template<typename Incrementable, typename System = use_default,
         typename Traversal = use_default, typename Difference = use_default>
class counting_iterator;
```

This is useful for:
- Generating index sequences
- Creating ranges without allocating storage

Example usage:
```cpp
// Generate the sequence [0, 1, 2, 3, ...]
counting_iterator<int> first(0);
```

Sources: [thrust/iterator/counting_iterator.h:127-223](), [thrust/iterator/detail/counting_iterator.inl]()

### constant_iterator

`constant_iterator` always returns the same value when dereferenced, regardless of its position. It's like a counting iterator that counts but always yields the same value.

```cpp
template<typename Value, typename Incrementable = use_default, 
         typename System = use_default>
class constant_iterator;
```

This is useful for:
- Creating sequences of identical values without storage
- Providing a constant value to algorithms that expect ranges

Example usage:
```cpp
// Create an iterator that always returns 42
constant_iterator<int> iter(42);
```

Sources: [thrust/iterator/constant_iterator.h:95-202](), [thrust/iterator/detail/constant_iterator_base.h]()

### permutation_iterator

`permutation_iterator` adapts an iterator by applying an index map (another iterator) to access elements in a reordered fashion.

```cpp
template<typename ElementIterator, typename IndexIterator>
class permutation_iterator;
```

This allows for:
- Reordering elements without copying them
- Implementing gather/scatter operations

Example usage:
```cpp
// Access elements of values using the indices from indices
permutation_iterator<ElementIterator, IndexIterator> iter(values.begin(), indices.begin());
```

Sources: [thrust/iterator/permutation_iterator.h:117-189](), [thrust/iterator/detail/permutation_iterator_base.h]()

### reverse_iterator

`reverse_iterator` adapts a bidirectional iterator to traverse the sequence in the opposite direction.

```cpp
template<typename BidirectionalIterator>
class reverse_iterator;
```

This is useful for:
- Processing ranges in reverse order
- Implementing algorithms that work backwards

Example usage:
```cpp
// Create a reverse view of a vector
reverse_iterator<Iterator> iter(values.end());
```

Sources: [thrust/iterator/reverse_iterator.h:143-214](), [thrust/iterator/detail/reverse_iterator.inl](), [thrust/iterator/detail/reverse_iterator_base.h]()

### discard_iterator

`discard_iterator` is a special output iterator that ignores any values assigned to it.

```cpp
template<typename System = use_default>
class discard_iterator;
```

This is useful for:
- Ignoring unwanted output from algorithms
- Counting outputs without storing them

Example usage:
```cpp
// Ignore keys in reduce_by_key and store only values
reduce_by_key(keys.begin(), keys.end(), values.begin(),
              make_discard_iterator(), result.begin());
```

Sources: [thrust/iterator/discard_iterator.h:92-147](), [thrust/iterator/detail/discard_iterator_base.h]()

## Iterator System Tags and Retagging

Thrust supports different execution backends (CUDA, host, etc.) through a system of tags. Iterators are associated with a specific system tag that determines where the data resides and how operations should be performed.

```mermaid
graph TD
    A["any_system_tag"] --> B["host_system_tag"]
    A --> C["device_system_tag"]
    C --> D["cuda::tag"]
    B --> E["cpp::tag"]
    B --> F["omp::tag"]
    B --> G["tbb::tag"]
    
    H["Retagging Operations"] --> I["retag"]
    H --> J["reinterpret_tag"]
    
    I --> K["Change system only if compatible"]
    J --> L["Force system change"]
```

### Retagging Functions

Thrust provides functions to convert iterators between different system tags:

- `retag<Tag>(iterator)`: Converts an iterator to a new system tag if the tags are compatible (one converts to the other).
- `reinterpret_tag<Tag>(iterator)`: Forces conversion to a new system tag without compatibility checks.

These functions are crucial for operations that need to cross system boundaries.

Sources: [thrust/iterator/detail/retag.h](), [thrust/iterator/retag.h]()

## Creating Custom Iterators

When implementing custom iterators, you typically use one of two approaches:

1. **For completely new iterators**: Derive from `iterator_facade` and implement the core operations.
2. **For adapting existing iterators**: Derive from `iterator_adaptor` and provide the customized behavior.

### Custom Iterator Example Pattern

1. Define your iterator class deriving from the appropriate base
2. Implement required operations
3. Optionally create a `make_*_iterator` helper function

```cpp
// Pattern for creating a custom iterator adaptor
template<typename BaseIterator>
class my_custom_iterator 
    : public thrust::iterator_adaptor<
        my_custom_iterator<BaseIterator>,
        BaseIterator
      >
{
    // Implementation details
};

// Helper function
template<typename BaseIterator>
my_custom_iterator<BaseIterator> make_my_custom_iterator(BaseIterator base);
```

Sources: [thrust/iterator/transform_iterator.h:329-346](), [thrust/iterator/permutation_iterator.h:192-207]()

## Iterator Metafunctions and Type Traits

Thrust provides various type traits and metafunctions for working with iterators:

- `iterator_traits<Iterator>`: Access properties of an iterator type
- `iterator_system<Iterator>`: Determine the system tag of an iterator
- `iterator_value<Iterator>`, `iterator_reference<Iterator>`, etc.: Access associated types

These metafunctions are essential for writing generic code that works with different iterator types.

Sources: [thrust/detail/type_traits.h](), [thrust/iterator/detail/iterator_adaptor_base.h]()

## Usage Best Practices

1. **Prefer factory functions**: Use `make_*_iterator` functions instead of constructing iterators directly.
2. **Compose iterators**: Combine multiple iterator adaptors to achieve complex transformations.
3. **Consider memory locality**: Choose appropriate iterators based on memory access patterns.
4. **Minimize data movement**: Use iterators to avoid unnecessary data transfers between host and device.

By effectively using Thrust's iterator system, you can write generic, efficient code that works across different memory spaces and execution backends.

---

# Page: Device Pointers and References

# Device Pointers and References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thrust/detail/device_ptr.inl](thrust/detail/device_ptr.inl)
- [thrust/detail/pointer.h](thrust/detail/pointer.h)
- [thrust/detail/pointer.inl](thrust/detail/pointer.inl)
- [thrust/detail/reference.h](thrust/detail/reference.h)
- [thrust/detail/type_traits/pointer_traits.h](thrust/detail/type_traits/pointer_traits.h)
- [thrust/device_ptr.h](thrust/device_ptr.h)
- [thrust/device_reference.h](thrust/device_reference.h)
- [thrust/iterator/detail/iterator_traits.inl](thrust/iterator/detail/iterator_traits.inl)

</details>



## Introduction

This document provides a detailed explanation of `device_ptr` and `device_reference` in the Thrust library. These classes facilitate interaction with device memory (such as GPU memory) from host code, providing a type-safe way to reference and manipulate device-side data. 

For information about general memory management in Thrust, including allocators and memory resources, see [Memory Management](#2.2). For details about iterators and iterator adaptors that build upon device pointers, see [Iterators and Adaptors](#2.3).

Sources: [thrust/device_ptr.h:16-62](), [thrust/device_reference.h:17-60]()

## Core Concepts

### Device Pointers and References Overview

```mermaid
graph TD
    subgraph "Memory Access Model"
        A["Host Code"] -->|"creates"| B["device_ptr&lt;T&gt;"]
        B -->|"points to"| C["Device Memory"]
        B -->|"dereference (*)"| D["device_reference&lt;T&gt;"]
        D -->|"get address (&)"| B
        D -->|"references"| C
        D -->|"implicit conversion"| E["T (value_type)"]
        E -->|"assignment"| D
    end
```

Device pointers and references form the foundation of Thrust's device memory access model, enabling host code to safely interact with device memory through a well-defined interface.

Sources: [thrust/device_ptr.h:35-62](), [thrust/device_reference.h:35-104]()

## Device Pointers

`device_ptr<T>` is a pointer-like object that points to memory associated with the device system (such as GPU memory). It provides a type-safe way to reference memory that resides on the device.

### Key Characteristics

- Can be dereferenced safely from anywhere, including the host
- Supports pointer arithmetic
- Is not a smart pointer (no automatic memory management)
- Dereferencing produces a `device_reference<T>`
- Used to dispatch algorithms to the device system

```mermaid
classDiagram
    class device_ptr~T~ {
        +device_ptr()
        +device_ptr(nullptr_t)
        +device_ptr(U* ptr)
        +device_ptr(device_ptr~U~& other)
        +operator=(device_ptr~U~& other)
        +operator=(nullptr_t)
        +T* get()
        +T* operator->()
        +operator bool()
    }
    
    class thrust_pointer {
        +pointer
        +reference
        +value_type
        +difference_type
    }

    thrust_pointer <|-- device_ptr~T~ : inherits
```

Sources: [thrust/device_ptr.h:35-62](), [thrust/device_ptr.h:63-168]()

### Creating Device Pointers

There are several ways to create a `device_ptr`:

1. Explicitly construct from a raw pointer:
   ```cpp
   device_ptr<int> ptr(raw_device_pointer);
   ```

2. Use `device_pointer_cast`:
   ```cpp
   device_ptr<int> ptr = device_pointer_cast(raw_device_pointer);
   ```

3. Through allocators and containers (implicitly):
   ```cpp
   device_vector<int> vec(10);  // Contains device_ptr internally
   ```

Sources: [thrust/device_ptr.h:183-203](), [thrust/detail/device_ptr.inl:28-39]()

### Implementation Details

`device_ptr<T>` inherits from `thrust::pointer<T, thrust::device_system_tag, thrust::device_reference<T>, thrust::device_ptr<T>>`, which provides the core pointer-like functionality with system-specific behavior.

The template parameters explain:
- `T` - The pointed-to type
- `thrust::device_system_tag` - Tag indicating device memory system
- `thrust::device_reference<T>` - The reference type returned when dereferenced
- `thrust::device_ptr<T>` - The derived type (CRTP pattern)

Sources: [thrust/device_ptr.h:63-79](), [thrust/detail/pointer.h:121-224]()

## Device References

`device_reference<T>` acts as a reference-like wrapper for values stored in device memory. It is primarily obtained by dereferencing a `device_ptr<T>`.

### Key Characteristics

- Result of dereferencing a `device_ptr<T>`
- Taking its address yields a `device_ptr<T>`
- Can be implicitly converted to its value type (with a device-to-host copy)
- Assigning to a `device_reference` causes a host-to-device copy
- Supports various operations like arithmetic, logical, and bitwise operations

```mermaid
classDiagram
    class device_reference~T~ {
        +device_reference(device_reference~OtherT~ &other)
        +device_reference(pointer &ptr)
        +operator=(device_reference~OtherT~ &other)
        +operator=(value_type &x)
        +operator value_type()
        +pointer operator&()
        +device_reference& operator++()
        +value_type operator++(int)
        +device_reference& operator--()
        +device_reference& operator+=(const T &rhs)
        +Additional arithmetic operators...
        +Additional bitwise operators...
    }
    
    class thrust_reference {
        +pointer
        +value_type
    }

    thrust_reference <|-- device_reference~T~ : inherits
```

Sources: [thrust/device_reference.h:35-104](), [thrust/device_reference.h:183-307]()

### Usage Patterns

`device_reference` allows host code to indirectly manipulate device memory:

```cpp
device_vector<int> vec(1, 0);
device_reference<int> ref = vec[0];  // Get reference to device memory

// Perform operations
ref = 42;          // Assign a value (host-to-device copy)
int x = ref + 10;  // Use in expressions (device-to-host copy)
ref += 5;          // Compound assignment (device-to-host-to-device copy)
std::cout << ref;  // Output value (device-to-host copy)
```

Sources: [thrust/device_reference.h:41-100](), [thrust/device_reference.h:307-467]()

### Performance Implications

Operations on `device_reference` often involve device-host data transfers:

```mermaid
sequenceDiagram
    participant Host
    participant device_reference
    participant Device

    Host->>device_reference: ref = 10
    device_reference->>Device: Copy 10 to device

    Host->>device_reference: x = ref + 5
    device_reference->>Device: Read value from device
    Device->>device_reference: Return value
    device_reference->>Host: Return value + 5

    Host->>device_reference: ref += 10
    device_reference->>Device: Read current value
    Device->>device_reference: Return value
    device_reference->>Host: Compute value + 10
    Host->>device_reference: Assign result
    device_reference->>Device: Write result to device
```

These transfers can be expensive, so it's important to use `device_reference` judiciously in performance-critical code.

Sources: [thrust/device_reference.h:102-104](), [thrust/detail/reference.h:179-186]()

### Limitations

`device_reference` has some important limitations:

1. Cannot directly access member variables or functions of complex objects
2. Must be cast when used with varargs functions like `printf`
3. Compound operators (like `+=`) require device-host-device copies

Sources: [thrust/device_reference.h:106-178]()

## Implementation Hierarchy

The relationship between device pointers, references, and the underlying Thrust abstractions:

```mermaid
graph TD
    subgraph "Class Inheritance"
        A["thrust::pointer&lt;T, device_system_tag, device_reference&lt;T&gt;, device_ptr&lt;T&gt;&gt;"] -->|"base class"| B["device_ptr&lt;T&gt;"]
        C["thrust::reference&lt;T, device_ptr&lt;T&gt;, device_reference&lt;T&gt;&gt;"] -->|"base class"| D["device_reference&lt;T&gt;"]
    end

    subgraph "Memory Access Model"
        B -->|"dereference"| D
        D -->|"address-of"| B
    end
```

The inheritance pattern uses the Curiously Recurring Template Pattern (CRTP) to provide static polymorphism, allowing specialized behavior while maintaining performance.

Sources: [thrust/device_ptr.h:64-70](), [thrust/device_reference.h:183-196](), [thrust/detail/pointer.h:121-224](), [thrust/detail/reference.h:47-382]()

## Device Pointers and System Tags

`device_ptr` is associated with the `device_system_tag`, which is used for dispatching algorithms to the appropriate backend implementation. The tag system integrates with Thrust's backend dispatching mechanism.

```mermaid
graph TD
    subgraph "System Tags Hierarchy"
        A["thrust::any_system_tag"] --> B["thrust::host_system_tag"]
        A --> C["thrust::device_system_tag"]
        C --> D["thrust::cuda::tag"]
        B --> E["thrust::cpp::tag"]
        B --> F["thrust::omp::tag"]
        B --> G["thrust::tbb::tag"]
    end
    
    subgraph "Pointers"
        H["device_ptr&lt;T&gt;"] -->|"associated with"| C
        I["host_ptr&lt;T&gt;"] -->|"associated with"| B
    end
```

The system tag is used by Thrust's algorithm dispatching system to determine which backend should execute the algorithm.

Sources: [thrust/iterator/detail/iterator_traits.inl:113-131](), [thrust/detail/type_traits/pointer_traits.h:320-327]()

## Best Practices

### When to Use Device Pointers

- When you need to explicitly reference device memory from host code
- When integrating with custom CUDA code or libraries
- When implementing specialized algorithms that need direct memory access

### When to Avoid Device Pointers

- In performance-critical code that repeatedly accesses device memory from the host
- When simpler abstractions like `device_vector` are sufficient
- When implementing purely device-side algorithms (raw pointers are often better)

### Performance Considerations

1. **Minimize Host-Device Transfers**: Every operation on a `device_reference` potentially involves a device-host transfer
   
2. **Batch Operations**: Use algorithm-level operations rather than element-by-element manipulation
   
3. **Prefer Higher-Level Abstractions**: When possible, use containers and algorithms rather than direct pointer manipulation

Sources: [thrust/device_reference.h:102-104]()

## Related Thrust Components

- **Device Vectors**: High-level containers that manage device memory and use device pointers internally
- **Iterators**: Build on device pointers to provide various iteration patterns
- **Algorithms**: Use device pointers and references to operate on device memory
- **Memory Management**: Provides functions to allocate and deallocate device memory

Sources: [thrust/device_ptr.h:56-61]()

---

# Page: Algorithms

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

# Page: Sorting and Merging

# Sorting and Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thrust/system/cuda/detail/adjacent_difference.h](thrust/system/cuda/detail/adjacent_difference.h)
- [thrust/system/cuda/detail/async/exclusive_scan.h](thrust/system/cuda/detail/async/exclusive_scan.h)
- [thrust/system/cuda/detail/async/inclusive_scan.h](thrust/system/cuda/detail/async/inclusive_scan.h)
- [thrust/system/cuda/detail/copy_if.h](thrust/system/cuda/detail/copy_if.h)
- [thrust/system/cuda/detail/extrema.h](thrust/system/cuda/detail/extrema.h)
- [thrust/system/cuda/detail/merge.h](thrust/system/cuda/detail/merge.h)
- [thrust/system/cuda/detail/partition.h](thrust/system/cuda/detail/partition.h)
- [thrust/system/cuda/detail/reduce.h](thrust/system/cuda/detail/reduce.h)
- [thrust/system/cuda/detail/reduce_by_key.h](thrust/system/cuda/detail/reduce_by_key.h)
- [thrust/system/cuda/detail/scan.h](thrust/system/cuda/detail/scan.h)
- [thrust/system/cuda/detail/scan_by_key.h](thrust/system/cuda/detail/scan_by_key.h)
- [thrust/system/cuda/detail/set_operations.h](thrust/system/cuda/detail/set_operations.h)
- [thrust/system/cuda/detail/sort.h](thrust/system/cuda/detail/sort.h)
- [thrust/system/cuda/detail/unique.h](thrust/system/cuda/detail/unique.h)
- [thrust/system/cuda/detail/unique_by_key.h](thrust/system/cuda/detail/unique_by_key.h)

</details>



## Purpose and Scope

This document covers Thrust's sorting and merging algorithms, which provide efficient parallel implementations for ordering and combining sequences on CUDA-capable GPUs. These operations are fundamental building blocks for many parallel algorithms and data processing tasks.

For scan operations, see [Reduction and Scan Operations](#3.2). For set operations like set_intersection and set_union, see [Searching and Mismatch Operations](#3.3).

## Overview

Thrust provides several sorting and merging algorithms that are implemented for different execution policies, with specialized versions for CUDA execution. These implementations leverage NVIDIA's CUB library for highly optimized device-level primitives.

```mermaid
graph TD
    A["Thrust Sorting & Merging API"] --> B["Sort Operations"]
    A --> C["Merge Operations"]
    
    B --> D["sort()"]
    B --> E["stable_sort()"]
    B --> F["sort_by_key()"]
    B --> G["stable_sort_by_key()"]
    
    C --> H["merge()"]
    C --> I["merge_by_key()"]
    
    D --> J["__smart_sort"]
    E --> J
    F --> J
    G --> J
    
    J --> K["Smart Algorithm Selection"]
    
    K -->|"Numeric type &<br>standard comparator"| L["radix_sort"]
    K -->|"Non-numeric type or<br>custom comparator"| M["merge_sort"]
    
    L --> N["CUB::DeviceRadixSort"]
    M --> O["CUB::DeviceMergeSort"]
```

Sources: [thrust/system/cuda/detail/sort.h:383-486](), [thrust/system/cuda/detail/sort.h:492-623]()

## Sorting Algorithms

Thrust provides both unstable (`sort`, `sort_by_key`) and stable (`stable_sort`, `stable_sort_by_key`) sorting algorithms. The stable versions preserve the relative order of equal elements.

### Smart Algorithm Selection

Thrust automatically selects the most efficient sorting algorithm based on the data type and comparator:

1. **Radix Sort** - Used for arithmetic types with standard comparators (`thrust::less` or `thrust::greater`)
2. **Merge Sort** - Used for non-arithmetic types or custom comparators

```mermaid
graph LR
    A["sort() / stable_sort() call"] --> B["smart_sort"]
    B --> C{"Arithmetic type<br>with standard<br>comparator?"}
    C -->|"Yes"| D["radix_sort"]
    C -->|"No"| E["merge_sort"]
    D --> F["Result"]
    E --> F
```

Sources: [thrust/system/cuda/detail/sort.h:387-407]()

### Radix Sort

Radix sort is a non-comparative sorting algorithm that processes numbers digit by digit. It's used for arithmetic types with standard comparators as it's typically faster than comparison-based sorting algorithms.

Key characteristics:
- Only works on arithmetic types (integers, floating point)
- Only works with `thrust::less` or `thrust::greater` comparators
- Implemented using CUB's `DeviceRadixSort`
- Different variants for sorting keys only (`SortKeys`/`SortKeysDescending`) and key-value pairs (`SortPairs`/`SortPairsDescending`)

Sources: [thrust/system/cuda/detail/sort.h:206-304](), [thrust/system/cuda/detail/sort.h:446-480]()

### Merge Sort

Merge sort is a comparison-based sorting algorithm that divides the input into smaller segments, sorts them, and then merges the sorted segments. Thrust uses it for non-arithmetic types or when custom comparators are provided.

Key characteristics:
- Works with any type and comparator
- Implemented using CUB's `DeviceMergeSort`
- Inherently stable (preserves order of equal elements)

Sources: [thrust/system/cuda/detail/sort.h:59-204](), [thrust/system/cuda/detail/sort.h:416-429]()

### Sort By Key

The `sort_by_key` and `stable_sort_by_key` algorithms sort key-value pairs by the keys. These are useful when you need to keep associated values with their keys during sorting.

```cpp
// Example usage
thrust::device_vector<int> keys = {3, 1, 4, 2};
thrust::device_vector<char> values = {'a', 'b', 'c', 'd'};
thrust::sort_by_key(keys.begin(), keys.end(), values.begin());
// keys = {1, 2, 3, 4}, values = {'b', 'd', 'a', 'c'}
```

Sources: [thrust/system/cuda/detail/sort.h:534-581]()

## Merging Algorithms

Merging algorithms combine multiple sorted sequences into a single sorted sequence.

### Merge Path

The merge path algorithm is a key component of parallel merging operations. It determines where to partition the input sequences for balanced parallel merging.

```mermaid
graph TD
    A["merge()"] --> B["merge_path()"]
    B --> C["Find partition points"]
    C --> D["Balanced merge partitions"]
    D --> E["Parallel merging"]
    E --> F["Merged output"]
```

Sources: [thrust/system/cuda/detail/merge.h:52-87]()

### Serial Merge

For small sequences or individual thread work, Thrust uses a serial merge implementation.

```cpp
template <class It, class T2, class CompareOp, int ITEMS_PER_THREAD>
THRUST_DEVICE_FUNCTION void
serial_merge(It keys_shared,
            int keys1_beg,
            int keys2_beg,
            int keys1_count,
            int keys2_count,
            T2 (&output)[ITEMS_PER_THREAD],
            int (&indices)[ITEMS_PER_THREAD],
            CompareOp compare_op)
```

Sources: [thrust/system/cuda/detail/merge.h:89-128]()

### Merge Agent

The `MergeAgent` performs the actual merging in parallel on the GPU.

Key characteristics:
- Supports merging keys only or key-value pairs
- Uses merge path to determine partition points
- Optimized for different hardware architectures (SM30, SM35, SM52, SM60)

Sources: [thrust/system/cuda/detail/merge.h:293-771]()

## Performance Considerations

### Algorithm Selection

Thrust's smart algorithm selection has the following performance implications:

1. **For arithmetic types with standard comparators**:
   - Radix sort is preferred (faster, but not stable by default)
   - Performance scales well with large sequences

2. **For other types or custom comparators**:
   - Merge sort is used (slower, but always stable)
   - Performance depends on the complexity of the comparison operation

### Architecture-Specific Tuning

Both sorting and merging algorithms include architecture-specific tuning parameters that optimize performance for different NVIDIA GPU architectures:

```mermaid
graph LR
    A["Architecture-specific tuning"] --> B["SM30 (Kepler)"]
    A --> C["SM35 (Kepler)"]
    A --> D["SM52 (Maxwell)"]
    A --> E["SM60 (Pascal)"]
    
    B --> F["Tuned parameters<br>for Kepler"]
    C --> G["Tuned parameters<br>for Kepler+"]
    D --> H["Tuned parameters<br>for Maxwell"]
    E --> I["Tuned parameters<br>for Pascal"]
    
    F --> J["ITEMS_PER_THREAD,<br>BLOCK_THREADS,<br>etc."]
    G --> J
    H --> J
    I --> J
```

Sources: [thrust/system/cuda/detail/sort.h:387-407](), [thrust/system/cuda/detail/merge.h:187-267]()

## Usage Examples

### Basic Sorting

```cpp
// Sort a vector of integers
thrust::device_vector<int> d_vec = {5, 3, 8, 1, 2, 7};
thrust::sort(d_vec.begin(), d_vec.end());
// d_vec = {1, 2, 3, 5, 7, 8}

// Sort with custom comparator
thrust::sort(d_vec.begin(), d_vec.end(), thrust::greater<int>());
// d_vec = {8, 7, 5, 3, 2, 1}
```

### Stable Sorting

```cpp
// Stable sort preserves order of equal elements
struct DataItem {
    int key;
    int original_index;
};
thrust::device_vector<DataItem> items = {{3, 0}, {1, 1}, {3, 2}, {2, 3}};
thrust::stable_sort(items.begin(), items.end(),
    [](const DataItem& a, const DataItem& b) { return a.key < b.key; });
// items = {{1, 1}, {2, 3}, {3, 0}, {3, 2}} - Note the 3s preserve original order
```

### Sort By Key

```cpp
// Sort keys and carry values along
thrust::device_vector<int> keys = {3, 1, 4, 2};
thrust::device_vector<char> values = {'a', 'b', 'c', 'd'};
thrust::sort_by_key(keys.begin(), keys.end(), values.begin());
// keys = {1, 2, 3, 4}, values = {'b', 'd', 'a', 'c'}
```

### Merging

```cpp
// Merge two sorted sequences
thrust::device_vector<int> a = {1, 3, 5, 7};
thrust::device_vector<int> b = {2, 4, 6, 8};
thrust::device_vector<int> result(a.size() + b.size());
thrust::merge(a.begin(), a.end(), b.begin(), b.end(), result.begin());
// result = {1, 2, 3, 4, 5, 6, 7, 8}
```

## Implementation Details

### Sort Implementation Dispatch

Thrust uses template metaprogramming to dispatch to the appropriate sorting algorithm:

1. `sort()` and other user-facing functions call into `smart_sort`
2. `smart_sort` examines the type and comparator using type traits
3. Based on the analysis, it dispatches to either `radix_sort` or `merge_sort`
4. The selected algorithm is executed on the GPU

Sources: [thrust/system/cuda/detail/sort.h:492-623]()

### Memory Management

Both sorting and merging algorithms need temporary storage for their operations:

1. Size of temporary storage is determined in a first step
2. Temporary storage is allocated using `temporary_array`
3. The algorithm is executed with the allocated storage
4. Results are copied back if necessary (for non-contiguous iterators)

Sources: [thrust/system/cuda/detail/sort.h:416-484]()

### CUB Integration

Thrust's sorting and merging algorithms leverage NVIDIA's CUB library for low-level primitives:

- `cub::DeviceRadixSort` for radix sort
- `cub::DeviceMergeSort` for merge sort

This integration provides highly optimized implementations that take advantage of GPU-specific features and optimizations.

Sources: [thrust/system/cuda/detail/sort.h:53-55](), [thrust/system/cuda/detail/merge.h:45-47]()

## Summary

Thrust provides a comprehensive set of sorting and merging algorithms that are optimized for CUDA execution. The library automatically selects the most efficient algorithm based on the data type and operation, allowing developers to focus on their application logic rather than implementation details.

The main sorting algorithms are:
- `sort` - Unstable sort
- `stable_sort` - Stable sort
- `sort_by_key` - Unstable sort by key
- `stable_sort_by_key` - Stable sort by key

The main merging algorithm is:
- `merge` - Merge two sorted sequences

These algorithms provide efficient parallel implementations that scale well with large datasets on CUDA-capable GPUs.

---

# Page: Reduction and Scan Operations

# Reduction and Scan Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



This document covers the reduction and scan parallel primitives provided by the Thrust library. These operations are fundamental building blocks for many parallel algorithms, allowing efficient data aggregation and prefix computations on both CPU and GPU. For information about other algorithmic categories, see [Sorting and Merging](#3.1) and [Searching and Mismatch Operations](#3.3).

## Overview

Thrust provides two primary categories of data aggregation primitives:

1. **Reduction operations** - Combine elements from input sequences into a single value or a sequence of values grouped by keys
2. **Scan operations** - Compute cumulative operations across sequences, producing a new sequence of the same length

Both categories offer a variety of interfaces, including transformations, custom binary operations, and segmented versions that operate on separate groups within the data.

## Reduction Operations

Reduction operations combine all elements in an input range into a single value using a binary operation.

```mermaid
flowchart TD
    subgraph "Reduction Operations"
        reduce["reduce()"]
        reduce_by_key["reduce_by_key()"]
        transform_reduce["transform_reduce()"]
    end

    reduce --> summation["Sum of elements"]
    reduce --> minmax["Min/max of elements"]
    reduce --> custom["Custom reduction"]
    
    reduce_by_key --> segmented["Segmented reduction"]
    
    transform_reduce --> transformed["Transform + Reduce"]
```

Sources: [testing/reduce.cu:33-39](), [thrust/system/cuda/detail/reduce.h:53-67]()

### Basic Reduction

The basic `reduce` function combines elements from a range using a binary operation (by default, addition).

Syntax variants:
```
// Sum reduction with default initialized value (0)
result = thrust::reduce(first, last);

// Custom reduction with initial value
result = thrust::reduce(first, last, init, binary_op);
```

Example:
```
// Sum integers [1, -2, 3] starting with init=10
// Result = 10 + 1 + (-2) + 3 = 12
thrust::reduce(data.begin(), data.end(), 10, thrust::plus<int>());
```

The operation is associative but not necessarily left-to-right or right-to-left ordered when executing in parallel.

Sources: [testing/reduce.cu:79-94](), [thrust/system/cuda/detail/reduce.h:600-648]()

### Key-Value Reduction (reduce_by_key)

The `reduce_by_key` function performs a segmented reduction, combining values that share the same key.

```mermaid
flowchart LR
    subgraph "Input Sequences"
        keys["Keys: 1 1 1 2 2 3 3 3"]
        values["Values: 5 7 9 2 3 4 1 3"]
    end
    
    op[fa:fa-cog "reduce_by_key()"]
    
    subgraph "Output"
        out_keys["Unique Keys: 1 2 3"]
        out_values["Reduced Values: 21 5 8"]
    end
    
    keys --> op
    values --> op
    op --> out_keys
    op --> out_values
```

This function returns a pair of iterators pointing to the end of the resulting key and value sequences.

Sources: [thrust/system/cuda/detail/reduce_by_key.h:74-241]()

### Transform and Reduce

The `transform_reduce` function applies a unary operation to each element before reducing them:

```mermaid
flowchart LR
    subgraph "Input"
        input["Values: 1, 3, -2, 4, -5"]
    end
    
    transform["Apply unary_op (e.g., negate)"]
    reduce["Reduce with binary_op (e.g., plus)"]
    
    subgraph "Transform Phase"
        transformed["Values: -1, -3, 2, -4, 5"]
    end
    
    subgraph "Output"
        output["Result: -1"]
    end
    
    input --> transform
    transform --> transformed
    transformed --> reduce
    reduce --> output
```

Example:
```
// Apply negation to each element, then sum with initial value 0
// Result = 0 + (-1) + (-3) + 2 + (-4) + 5 = -1
thrust::transform_reduce(
    input.begin(), input.end(),    // Input range
    thrust::negate<int>(),         // Transform op
    0,                             // Initial value
    thrust::plus<int>()            // Reduction op
);
```

Sources: [testing/transform_reduce.cu:70-86]()

## Scan Operations

Scan operations compute cumulative operations across a sequence, producing a new sequence of the same length. Thrust provides both inclusive and exclusive scan variants.

```mermaid
flowchart TD
    subgraph "Scan Operations"
        inclusive_scan["inclusive_scan()"]
        exclusive_scan["exclusive_scan()"]
        transform_scan["transform_scan(inclusive/exclusive)"]
        scan_by_key["scan_by_key(inclusive/exclusive)"]
    end
    
    inclusive_scan --> running_sum["Running sum (includes current element)"]
    exclusive_scan --> prefix_sum["Prefix sum (excludes current element)"]
    transform_scan --> custom_scan["Custom transform before scan"]
    scan_by_key --> segmented_scan["Segmented scan operations"]
```

Sources: [testing/scan.cu:25-106](), [thrust/system/cuda/detail/scan.h:45-67]()

### Inclusive Scan

The `inclusive_scan` function computes a cumulative sum (or other operation) including the current element:

```
// Input:  [1, 3, -2, 4, -5]
// Output: [1, 4, 2, 6, 1]  // Each element is sum of itself and all previous
```

Sources: [testing/scan.cu:210-226](), [thrust/system/cuda/detail/scan.h:212-268]()

### Exclusive Scan

The `exclusive_scan` function computes a cumulative sum (or other operation) excluding the current element:

```
// Input:    [1, 3, -2, 4, -5]
// Output:   [0, 1, 4, 2, 6]  // Each element is sum of all previous (using init=0)
```

With custom init value:
```
// Input:    [1, 3, -2, 4, -5]
// Init:     10
// Output:   [10, 11, 14, 12, 16]
```

Sources: [testing/scan.cu:229-246](), [thrust/system/cuda/detail/scan.h:270-349]()

### Transform Scan

The `transform_scan` functions apply a unary transformation to each element before scanning. They come in both inclusive and exclusive variants:

```mermaid
flowchart LR
    subgraph "Input"
        input["Values: 1, 3, -2, 4, -5"]
    end
    
    transform["Apply unary_op (e.g., negate)"]
    scan["Inclusive/Exclusive scan with binary_op"]
    
    subgraph "Transform Phase"
        transformed["Values: -1, -3, 2, -4, 5"]
    end
    
    subgraph "Output Example (Inclusive)"
        output["Results: -1, -4, -2, -6, -1"]
    end
    
    input --> transform
    transform --> transformed
    transformed --> scan
    scan --> output
```

Example:
```
// Apply negation to each element, then compute inclusive scan
thrust::transform_inclusive_scan(
    input.begin(), input.end(),        // Input range
    output.begin(),                    // Output range
    thrust::negate<int>(),             // Transform operation
    thrust::plus<int>()                // Scan operation
);
```

Sources: [testing/transform_scan.cu:142-168](), [thrust/system/cuda/detail/transform_scan.h:46-71](), [thrust/system/detail/generic/transform_scan.inl:38-60]()

## Implementation Details

The Thrust library implements these operations with backend-specific optimizations. For CUDA, the implementation leverages the CUB library for high-performance device primitives.

### Reduction Implementation

```mermaid
flowchart TD
    subgraph "Thrust API Layer"
        thrust_reduce["thrust::reduce()"]
        thrust_reduce_by_key["thrust::reduce_by_key()"]
    end
    
    subgraph "CUDA Implementation Layer"
        cuda_cub_reduce["cuda_cub::reduce()"]
        cuda_cub_reduce_by_key["cuda_cub::reduce_by_key()"]
    end
    
    subgraph "CUB Primitives Layer"
        cub_device_reduce["cub::DeviceReduce"]
        cub_block_reduce["cub::BlockReduce"]
    end
    
    thrust_reduce --> cuda_cub_reduce
    thrust_reduce_by_key --> cuda_cub_reduce_by_key
    
    cuda_cub_reduce --> cub_device_reduce
    cuda_cub_reduce_by_key --> cub_block_reduce
```

The implementation includes sophisticated tuning parameters based on:
- Data type size
- Architecture compute capability (SM30, SM35, SM52, etc.)
- Memory access patterns

Sources: [thrust/system/cuda/detail/reduce.h:71-148](), [thrust/system/cuda/detail/reduce_by_key.h:71-162]()

### Scan Implementation

```mermaid
flowchart TD
    subgraph "Thrust API Layer"
        thrust_scan["thrust::scan()"]
        thrust_scan_by_key["thrust::scan_by_key()"]
    end
    
    subgraph "CUDA Implementation Layer"
        cuda_cub_scan["cuda_cub::scan()"]
        cuda_cub_scan_by_key["cuda_cub::scan_by_key()"]
    end
    
    subgraph "CUB Primitives Layer"
        cub_device_scan["cub::DeviceScan"]
        cub_device_scan_by_key["cub::DeviceScanByKey"]
    end
    
    thrust_scan --> cuda_cub_scan
    thrust_scan_by_key --> cuda_cub_scan_by_key
    
    cuda_cub_scan --> cub_device_scan
    cuda_cub_scan_by_key --> cub_device_scan_by_key
```

The scan implementation processes data in tiles, manages temporary storage, and handles thread synchronization automatically.

Sources: [thrust/system/cuda/detail/scan.h:60-104](), [thrust/system/cuda/detail/scan_by_key.h:60-166]()

## Performance Considerations

When using reduction and scan operations, consider the following:

1. **Memory Allocation**: The operations may require temporary storage allocation, which can affect performance when executed repeatedly

2. **Specialized Operations**: For common operations like summing, using the default operation is preferred as it may have specialized implementations

3. **Data Type Impact**: The size of data types affects the tuning parameters. Smaller types generally allow more items per thread

4. **Custom Binary Operations**: When providing custom operations, ensure they are associative and compatible with parallel execution

5. **Asynchronous Execution**: For newer CUDA devices, async versions of scan and reduce operations are available for overlapping computation with other work

## Example Use Cases

| Operation | Common Use Cases |
|-----------|-----------------|
| `reduce` | Computing sum, finding min/max value, and general aggregation |
| `reduce_by_key` | Histogram computation, sparse vector addition |
| `inclusive_scan` | Running totals, cumulative distributions |
| `exclusive_scan` | Memory allocation offsets, parallel radix sort |
| `transform_scan` | Filtered scans, numeric integration |

Sources: [testing/reduce.cu](), [testing/scan.cu](), [testing/transform_scan.cu]()

## Related Operations

The reduction and scan operations often work alongside other parallel primitives:

1. [Sorting and Merging](#3.1) - Often used before `reduce_by_key` to group similar keys together
2. [Searching and Mismatch Operations](#3.3) - Can utilize results from scans for binary searches
3. [Functionals and Transforms](#3.4) - Provide the transformation and reduction operations

---

# Page: Searching and Mismatch Operations

# Searching and Mismatch Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/is_partitioned.cu](testing/is_partitioned.cu)
- [testing/partition_point.cu](testing/partition_point.cu)
- [thrust/detail/internal_functional.h](thrust/detail/internal_functional.h)
- [thrust/detail/mismatch.inl](thrust/detail/mismatch.inl)
- [thrust/mismatch.h](thrust/mismatch.h)
- [thrust/system/cuda/detail/find.h](thrust/system/cuda/detail/find.h)
- [thrust/system/cuda/detail/remove.h](thrust/system/cuda/detail/remove.h)
- [thrust/system/cuda/detail/replace.h](thrust/system/cuda/detail/replace.h)
- [thrust/system/detail/generic/find.h](thrust/system/detail/generic/find.h)
- [thrust/system/detail/generic/find.inl](thrust/system/detail/generic/find.inl)
- [thrust/system/detail/generic/mismatch.h](thrust/system/detail/generic/mismatch.h)
- [thrust/system/detail/generic/mismatch.inl](thrust/system/detail/generic/mismatch.inl)

</details>



This page documents the searching and mismatch operations provided by the Thrust library. These operations allow you to find elements in sequences and detect differences between sequences in parallel computing environments. These algorithms are part of Thrust's parallel algorithm portfolio, complementing other algorithm categories like [Sorting and Merging Operations](#3.1) and [Reduction and Scan Operations](#3.2).

## Overview of Searching and Mismatch Operations

Thrust provides several searching and mismatch operations that follow the naming conventions and interfaces of the C++ Standard Library while enabling efficient parallel execution across different backends (CUDA, CPU, etc.).

```mermaid
graph TD
    subgraph "Searching Operations"
        A["find"] --> B["find_if"]
        A --> C["find_if_not"]
        D["partition_point"] --> E["is_partitioned"]
    end
    
    subgraph "Mismatch Operations"
        F["mismatch"] --> G["mismatch with predicate"]
    end
    
    H["Algorithm Base"]
    H --> A
    H --> F
```

Sources: [thrust/mismatch.h:16-258](), [thrust/system/detail/generic/find.h:16-63]()

## Find Operations

Thrust's find operations locate elements in a sequence based on different criteria. These operations return an iterator pointing to the found element or to the end of the sequence if no matching element is found.

### Basic Find Operations

There are three main find operations:

1. `find` - Locates an element equal to a specific value
2. `find_if` - Locates the first element that satisfies a predicate
3. `find_if_not` - Locates the first element that does not satisfy a predicate

Each operation accepts an execution policy, allowing you to specify how the operation should be parallelized.

```cpp
// Basic find usage examples
thrust::find(thrust::device, first, last, value);           // Find value
thrust::find_if(thrust::device, first, last, pred);         // Find where pred(x) is true
thrust::find_if_not(thrust::device, first, last, pred);     // Find where pred(x) is false
```

### Implementation Details

The find operations are implemented using reduction-based parallel scanning of the input range. For efficiency, especially with large sequences, the implementation:

1. Breaks the input sequence into intervals
2. Processes each interval in parallel
3. Uses early-out strategies to return as soon as a matching element is found

```mermaid
flowchart TD
    A["Input Sequence"] --> B["Split into Intervals"]
    B --> C["Process Interval 1"]
    B --> D["Process Interval 2"]
    B --> E["Process Interval N"]
    C --> F["Check for Match"]
    D --> F
    E --> F
    F -->|"Match Found"| G["Return Iterator"]
    F -->|"No Match"| H["Process Next Interval"]
    H --> F
    F -->|"All Intervals Checked"| I["Return Last"]
```

Sources: [thrust/system/detail/generic/find.inl:16-151](), [thrust/system/cuda/detail/find.h:27-219]()

## Mismatch Operations

The `mismatch` operation compares two ranges and finds the first position where they differ. It returns a pair of iterators pointing to the mismatched elements in each range.

### Variants of Mismatch

Thrust provides two main variants of `mismatch`:

1. Basic `mismatch` - Uses equality comparison (`==`) to detect differences
2. Predicate-based `mismatch` - Uses a user-provided binary predicate for comparison

```cpp
// Basic mismatch usage examples
thrust::mismatch(thrust::device, first1, last1, first2);              // Default equality comparison
thrust::mismatch(thrust::device, first1, last1, first2, predicate);   // Custom binary predicate
```

### Implementation Details

The `mismatch` operation is implemented using:

1. Zip iterators to combine the two input sequences
2. A binary predicate to compare elements
3. A find-based algorithm to locate the first mismatch

```mermaid
flowchart TD
    A["Input Sequences"] --> B["Zip Iterators"]
    B --> C["Create Combined View"]
    C --> D["Apply find_if_not with\nBinary Predicate"]
    D --> E["Extract Component\nIterators"]
    E --> F["Return Iterator Pair"]
```

Sources: [thrust/mismatch.h:16-258](), [thrust/system/detail/generic/mismatch.inl:16-76]()

## Execution Policy Support

All searching and mismatch operations in Thrust support execution policies, allowing you to control where and how the operations are executed. This enables you to target different backends (CPU, CUDA, etc.) and control parallelization strategies.

```cpp
// Execution policy examples
thrust::find(thrust::device, first, last, value);     // Run on device (e.g., GPU)
thrust::find(thrust::host, first, last, value);       // Run on host (CPU)
thrust::find(thrust::cuda::par, first, last, value);  // Run with CUDA parallelism
```

The implementation uses a backend dispatching system that selects the appropriate implementation based on the execution policy and iterator types.

Sources: [thrust/detail/mismatch.inl:16-90](), [thrust/system/detail/generic/find.inl:16-151]()

## Advanced Usage Patterns

### Custom Predicates

Both find and mismatch operations support custom predicates for more flexible searching and comparison:

```cpp
// Custom predicate examples
thrust::find_if(first, last, thrust::greater<int>());  // Find first element > 0
thrust::mismatch(first1, last1, first2,
                thrust::not_equal_to<int>());         // Find where elements are equal
```

### Using Negated Predicates

Thrust provides utility functors for negating predicates:

```mermaid
graph TD
    subgraph "Predicate Negation"
        A["Predicate"] --> B["thrust::detail::not1"]
        A --> C["thrust::detail::not2"]
        B --> D["Negated Unary Predicate"]
        C --> E["Negated Binary Predicate"]
    end
    
    subgraph "Usage in Search Functions"
        F["find_if_not"] --> B
        G["custom search logic"] --> B
        H["custom mismatch logic"] --> C
    end
```

Sources: [thrust/detail/internal_functional.h:38-88]()

## Performance Considerations

### Interval-Based Processing

For large input sequences, Thrust's search operations use an interval-based approach to:

1. Improve memory locality
2. Enable early-out when matches are found
3. Balance parallelism and overhead

The implementation uses intervals of approximately 1MB in size, adjustable based on the input type:

```cpp
const difference_type interval_threshold = 1 << 20;  // ~1MB
const difference_type interval_size = (thrust::min)(interval_threshold, n);
```

### Backend-Specific Optimizations

Different backends implement the search operations with specialized optimizations:

1. **CUDA Backend**: Uses CUDA-specific reductions and early termination strategies
2. **CPU Backends**: Optimized for CPU execution patterns

Sources: [thrust/system/cuda/detail/find.h:27-219](), [thrust/system/detail/generic/find.inl:92-132]()

## Related Functionality

### Partition-Related Search Operations

Thrust also provides search operations related to partitioned sequences:

1. `partition_point` - Finds the point where a partitioned range transitions
2. `is_partitioned` - Checks if a range is partitioned according to a predicate

```cpp
// Partition-related search examples
thrust::partition_point(first, last, pred);  // Find where partitioned range transitions
thrust::is_partitioned(first, last, pred);   // Check if range is partitioned
```

### Integration with Other Thrust Components

Searching and mismatch operations integrate with Thrust's broader ecosystem:

```mermaid
graph TD
    subgraph "Searching & Mismatch"
        A["find operations"]
        B["mismatch operations"]
    end
    
    subgraph "Core Thrust Components"
        C["Iterators"]
        D["Execution Policies"]
        E["Functional Objects"]
        F["Device Memory"]
    end
    
    subgraph "Related Algorithms"
        G["Partition"]
        H["Copy_if"]
        I["Remove/Remove_if"]
    end
    
    A --> C
    A --> D
    A --> E
    B --> C
    B --> D
    B --> E
    A --> F
    B --> F
    A <--> G
    A <--> H
    A <--> I
```

Sources: [testing/partition_point.cu:1-134](), [testing/is_partitioned.cu:1-102](), [thrust/system/cuda/detail/remove.h:27-135](), [thrust/system/cuda/detail/replace.h:27-214]()

## Using with Custom Types

The searching and mismatch operations work with custom types as long as:

1. For `find`: The type supports equality comparison (`==`)
2. For `find_if`/`find_if_not`: Your predicate can operate on the type
3. For `mismatch`: The types from both sequences can be compared

When using custom types, you may need to provide custom comparison functors:

```cpp
// Example with custom type
struct Point { 
    int x, y;
    // Point-specific operations 
};

// Custom comparison
struct ComparePoints {
    __host__ __device__
    bool operator()(const Point& a, const Point& b) {
        return a.x == b.x && a.y == b.y;
    }
};

// Usage
thrust::mismatch(points1.begin(), points1.end(), points2.begin(), ComparePoints());
```

Sources: [thrust/detail/internal_functional.h:110-138]()

## Summary

Thrust's searching and mismatch operations provide efficient parallel implementations for finding elements and differences between sequences. These operations:

1. Follow the C++ Standard Library naming conventions
2. Support different execution policies for targeting various backends
3. Enable custom comparison logic via predicates
4. Use optimized parallel algorithms internally
5. Integrate with Thrust's broader ecosystem of algorithms and data structures

These operations form an essential part of Thrust's parallel algorithm portfolio, enabling efficient data processing across heterogeneous computing environments.

---

# Page: Functionals and Transforms

# Functionals and Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/binary_search.cu](testing/binary_search.cu)
- [testing/counting_iterator.cu](testing/counting_iterator.cu)
- [testing/cuda/scan.cu](testing/cuda/scan.cu)
- [testing/cuda/transform_scan.cu](testing/cuda/transform_scan.cu)
- [testing/dereference.cu](testing/dereference.cu)
- [testing/fill.cu](testing/fill.cu)
- [testing/for_each.cu](testing/for_each.cu)
- [testing/functional.cu](testing/functional.cu)
- [testing/gather.cu](testing/gather.cu)
- [testing/generate.cu](testing/generate.cu)
- [testing/reduce.cu](testing/reduce.cu)
- [testing/replace.cu](testing/replace.cu)
- [testing/scan.cu](testing/scan.cu)
- [testing/scatter.cu](testing/scatter.cu)
- [testing/transform.cu](testing/transform.cu)
- [testing/transform_reduce.cu](testing/transform_reduce.cu)
- [testing/transform_scan.cu](testing/transform_scan.cu)
- [thrust/detail/functional.inl](thrust/detail/functional.inl)
- [thrust/functional.h](thrust/functional.h)
- [thrust/system/cuda/detail/transform_scan.h](thrust/system/cuda/detail/transform_scan.h)
- [thrust/system/detail/generic/transform_scan.inl](thrust/system/detail/generic/transform_scan.inl)

</details>



This document explains the functional objects (functors) and transformation operations in the Thrust library. Functionals provide the building blocks for expressing computations on elements in Thrust containers, while transform operations apply these functionals to ranges of data. Together, they form a powerful system for performing element-wise operations and complex data transformations in a parallel programming model.

## Overview

Thrust's functionals and transforms enable a programming model similar to the C++ Standard Library's algorithms and functional objects, but optimized for parallel execution on CPUs and GPUs. For information about scanning operations, see [Reduction and Scan Operations](#3.2).

```mermaid
graph TD
    subgraph "Functionals System"
        A["Function Objects"] --> B["Base Classes"]
        A --> C["Arithmetic Operations"]
        A --> D["Comparison Operations"]
        A --> E["Logical Operations"]
        A --> F["Bitwise Operations"]
        A --> G["Custom Functors"]
    end

    subgraph "Transform Operations"
        H["transform"] --> I["transform - Basic"]
        H --> J["transform_if"]
        H --> K["transform_scan"]
        H --> L["transform_reduce"]
    end

    A -.-> H
```

Sources: [thrust/functional.h:1-1500]()</p>

## Function Objects (Functionals)

Thrust provides a rich set of predefined function objects that can be used with various algorithms like `transform`, `reduce`, and `sort`.

### Base Classes

Thrust defines two base classes for function objects:

- `unary_function<Argument, Result>`: Base class for functors that take one argument
- `binary_function<Argument1, Argument2, Result>`: Base class for functors that take two arguments

These base classes provide type definitions that help algorithms determine the argument and return types of functors.

```mermaid
classDiagram
    class unary_function {
        +typedef Argument argument_type
        +typedef Result result_type
    }
    
    class binary_function {
        +typedef Argument1 first_argument_type
        +typedef Argument2 second_argument_type
        +typedef Result result_type
    }
    
    class negate~T~ {
        +T operator()(const T& x)
    }
    
    class plus~T~ {
        +T operator()(const T& lhs, const T& rhs)
    }
    
    unary_function <|-- negate
    binary_function <|-- plus
```

Sources: [thrust/functional.h:67-80](), [thrust/functional.h:107-126]()

The above classes serve primarily as base classes that provide type information. With C++11 and later, their use is optional as template parameter deduction can often determine the types automatically.

### Predefined Function Objects

Thrust provides several categories of predefined function objects:

#### Arithmetic Operations

| Functor | Description | Example Usage |
|---------|-------------|---------------|
| `plus<T>` | Addition (`x + y`) | `thrust::plus<int>()(5, 3)` returns `8` |
| `minus<T>` | Subtraction (`x - y`) | `thrust::minus<int>()(5, 3)` returns `2` |
| `multiplies<T>` | Multiplication (`x * y`) | `thrust::multiplies<int>()(5, 3)` returns `15` |
| `divides<T>` | Division (`x / y`) | `thrust::divides<int>()(6, 3)` returns `2` |
| `modulus<T>` | Modulo (`x % y`) | `thrust::modulus<int>()(5, 3)` returns `2` |
| `negate<T>` | Negation (`-x`) | `thrust::negate<int>()(5)` returns `-5` |
| `square<T>` | Square (`x * x`) | `thrust::square<int>()(5)` returns `25` |

Sources: [thrust/functional.h:209-235](), [thrust/functional.h:272-297](), [thrust/functional.h:335-361](), [thrust/functional.h:398-424](), [thrust/functional.h:461-487](), [thrust/functional.h:521-542](), [thrust/functional.h:575-596]()

#### Comparison Operations

| Functor | Description | Example Usage |
|---------|-------------|---------------|
| `equal_to<T>` | Equality (`x == y`) | `thrust::equal_to<int>()(5, 5)` returns `true` |
| `not_equal_to<T>` | Inequality (`x != y`) | `thrust::not_equal_to<int>()(5, 3)` returns `true` |
| `greater<T>` | Greater than (`x > y`) | `thrust::greater<int>()(5, 3)` returns `true` |
| `less<T>` | Less than (`x < y`) | `thrust::less<int>()(3, 5)` returns `true` |
| `greater_equal<T>` | Greater than or equal (`x >= y`) | `thrust::greater_equal<int>()(5, 5)` returns `true` |
| `less_equal<T>` | Less than or equal (`x <= y`) | `thrust::less_equal<int>()(3, 5)` returns `true` |

Sources: [thrust/functional.h:619-645](), [thrust/functional.h:661-686](), [thrust/functional.h:702-727](), [thrust/functional.h:743-768](), [thrust/functional.h:784-809](), [thrust/functional.h:825-850]()

#### Logical Operations

| Functor | Description | Example Usage |
|---------|-------------|---------------|
| `logical_and<T>` | Logical AND (`x && y`) | `thrust::logical_and<bool>()(true, false)` returns `false` |
| `logical_or<T>` | Logical OR (`x \|\| y`) | `thrust::logical_or<bool>()(true, false)` returns `true` |
| `logical_not<T>` | Logical NOT (`!x`) | `thrust::logical_not<bool>()(true)` returns `false` |

Sources: [thrust/functional.h:874-900](), [thrust/functional.h:915-941](), [thrust/functional.h:970-996]()

#### Bitwise Operations

| Functor | Description | Example Usage |
|---------|-------------|---------------|
| `bit_and<T>` | Bitwise AND (`x & y`) | `thrust::bit_and<int>()(5, 3)` returns `1` |
| `bit_or<T>` | Bitwise OR (`x \| y`) | `thrust::bit_or<int>()(5, 3)` returns `7` |
| `bit_xor<T>` | Bitwise XOR (`x ^ y`) | `thrust::bit_xor<int>()(5, 3)` returns `6` |

Sources: [thrust/functional.h:1040-1066](), [thrust/functional.h:1070-1096](), [thrust/functional.h:1100-1126]()

### Transparent Function Objects

Thrust also provides "transparent" or type-erased versions of functors using the empty template parameter:

```cpp
thrust::plus<> plus_functor;
int result = plus_functor(1, 2);  // Type deduced automatically
```

This allows functors to work with mixed types without explicit template specification.

Sources: [thrust/functional.h:141-169](), [thrust/functional.h:647-648]()

### Custom Functors

You can define your own functors for use with Thrust algorithms. Here's a simple example:

```cpp
struct square_root {
    __host__ __device__
    float operator()(const float& x) const {
        return sqrtf(x);
    }
};

// Use with transform
thrust::transform(input.begin(), input.end(), output.begin(), square_root());
```

Custom functors should be decorated with `__host__ __device__` to work on both CPU and GPU.

Sources: [testing/transform.cu:11-20](), [testing/reduce.cu:9-16]()

## Transform Operations

Thrust provides several transform operations that apply functors to ranges of data:

```mermaid
graph LR
    subgraph "Data Ranges"
        A["Input Range(s)"]
    end
    
    subgraph "Function Objects"
        B["Unary or Binary functor"]
        C["Predicate (optional)"]
    end
    
    subgraph "Transform Algorithms"
        D["transform"]
        E["transform_if"]
        F["transform_scan"]
        G["transform_reduce"]
    end
    
    subgraph "Result"
        H["Output Range"]
    end
    
    A --> D & E & F & G
    B --> D & E & F & G
    C --> E
    D & E & F & G --> H
```

Sources: [testing/transform.cu:1-100](), [testing/transform_scan.cu:1-100](), [testing/transform_reduce.cu:1-100]()

### Basic Transform

The `transform` function applies a unary or binary functor to each element in the input range(s) and stores the result in the output range:

```cpp
// Unary transform: output[i] = op(input[i])
thrust::transform(
    input.begin(), input.end(),    // Input range
    output.begin(),                // Output range
    thrust::negate<float>()        // Unary operation
);

// Binary transform: output[i] = op(input1[i], input2[i])
thrust::transform(
    input1.begin(), input1.end(),   // First input range
    input2.begin(),                 // Second input range
    output.begin(),                 // Output range
    thrust::plus<float>()           // Binary operation
);
```

Sources: [testing/transform.cu:263-270](), [testing/transform.cu:629-636]()

### Transform If

The `transform_if` function applies a unary or binary functor only to elements for which a predicate returns true:

```cpp
// Applies negate only to elements where the predicate is true
thrust::transform_if(
    input.begin(), input.end(),     // Input range
    stencil.begin(),                // Stencil range for predicate
    output.begin(),                 // Output range
    thrust::negate<float>(),        // Unary operation
    is_positive()                   // Predicate
);
```

Sources: [testing/transform.cu:575-582]()

### Transform Scan

The `transform_scan` operations combine a transformation with a prefix scan:

```cpp
// Inclusive transform scan: output[i] = op(input[0]) + op(input[1]) + ... + op(input[i])
thrust::transform_inclusive_scan(
    input.begin(), input.end(),     // Input range
    output.begin(),                 // Output range
    thrust::negate<int>(),          // Transformation
    thrust::plus<int>()             // Scan operation
);

// Exclusive transform scan: output[i] = init + op(input[0]) + ... + op(input[i-1])
thrust::transform_exclusive_scan(
    input.begin(), input.end(),     // Input range
    output.begin(),                 // Output range
    thrust::negate<int>(),          // Transformation
    0,                              // Initial value
    thrust::plus<int>()             // Scan operation
);
```

The transformation is applied to each element before the scan operation. This can be more efficient than performing separate transform and scan operations.

Sources: [thrust/system/detail/generic/transform_scan.inl:37-60](), [thrust/system/detail/generic/transform_scan.inl:63-86](), [testing/transform_scan.cu:157-175]()

### Transform Reduce

The `transform_reduce` operation combines a transformation with a reduction:

```cpp
// Transform and reduce: apply op to each element, then reduce with binary_op
thrust::transform_reduce(
    input.begin(), input.end(),     // Input range
    thrust::negate<int>(),          // Transformation
    0,                              // Initial value
    thrust::plus<int>()             // Reduction operation
);
```

This operation transforms each element and then reduces them using a binary operation, which is more efficient than separate transform and reduce operations.

Sources: [testing/transform_reduce.cu:93-94]()

## Implementation Details

Thrust's transform operations are designed to work efficiently with different execution policies and backends (CUDA, OpenMP, TBB, etc.).

```mermaid
graph TD
    subgraph "Transform Implementation"
        A["High-Level Algorithm<br>transform, transform_if, etc."]
        B["Dispatch Mechanism"]
        C["Backend-Specific Implementation"]
        
        A --> B
        B --> C
    end
    
    subgraph "Backends"
        D["CUDA Implementation"]
        E["CPP Implementation"]
        F["OpenMP Implementation"]
        G["TBB Implementation"]
    end
    
    C --> D & E & F & G
```

Sources: [thrust/system/cuda/detail/transform_scan.h:37-70](), [thrust/system/detail/generic/transform_scan.inl:37-60]()

### Type Handling

Thrust's transform operations handle types carefully to ensure correctness:

1. For `transform_inclusive_scan`, the type used for accumulation is determined from the input and transformation function.
2. For `transform_exclusive_scan`, the type comes from the initial value.

This is important when working with mixed-precision operations.

Sources: [thrust/system/detail/generic/transform_scan.inl:51-59](), [thrust/system/detail/generic/transform_scan.inl:77-84]()

## Best Practices

### When to Use Transform Operations

1. **Use `transform` when**: You need to apply a simple operation to each element of a container.
2. **Use `transform_if` when**: You need to apply an operation conditionally to elements.
3. **Use `transform_scan` when**: You need to compute a running total of transformed values.
4. **Use `transform_reduce` when**: You need to compute a single result from transformed values.

### Performance Considerations

1. **Combined operations**: Use `transform_scan` and `transform_reduce` instead of separate transform + scan/reduce operations for better performance.
2. **Custom functors**: Keep functors simple to allow for compiler optimizations.
3. **Memory access patterns**: Try to ensure coalesced memory access for better performance on GPUs.

### Common Patterns

Here's an example that demonstrates several transform operations working together:

```cpp
// Example: Process sensor readings
thrust::device_vector<float> raw_readings = get_sensor_data();
thrust::device_vector<float> calibrated(raw_readings.size());
thrust::device_vector<float> filtered(raw_readings.size());
float total_energy;

// Calibrate readings
thrust::transform(
    raw_readings.begin(), raw_readings.end(),
    calibrated.begin(),
    calibration_functor()
);

// Filter out invalid readings
thrust::transform_if(
    calibrated.begin(), calibrated.end(),
    calibrated.begin(),  // Use calibrated data as stencil
    filtered.begin(),
    process_reading(),
    is_valid_reading()
);

// Compute cumulative energy
thrust::transform_inclusive_scan(
    filtered.begin(), filtered.end(),
    cumulative.begin(),
    compute_energy(),
    thrust::plus<float>()
);

// Calculate total energy
total_energy = thrust::transform_reduce(
    filtered.begin(), filtered.end(),
    compute_energy(),
    0.0f,
    thrust::plus<float>()
);
```

Sources: [testing/transform.cu:456-457](), [testing/transform_scan.cu:260-279](), [testing/transform_reduce.cu:93-94]()

## Conclusion

Thrust's functionals and transforms provide powerful tools for data processing on parallel architectures. They combine the familiar syntax of STL algorithms with the performance benefits of parallel execution, making them a key part of the Thrust programming model. By using these operations effectively, you can write clean, efficient code for both CPU and GPU.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/monte_carlo.cu](examples/monte_carlo.cu)
- [testing/random.cu](testing/random.cu)
- [testing/type_traits.cu](testing/type_traits.cu)
- [thrust/complex.h](thrust/complex.h)
- [thrust/detail/complex/arithmetic.h](thrust/detail/complex/arithmetic.h)
- [thrust/detail/complex/catrig.h](thrust/detail/complex/catrig.h)
- [thrust/detail/complex/catrigf.h](thrust/detail/complex/catrigf.h)
- [thrust/detail/complex/ccosh.h](thrust/detail/complex/ccosh.h)
- [thrust/detail/complex/ccoshf.h](thrust/detail/complex/ccoshf.h)
- [thrust/detail/complex/cexp.h](thrust/detail/complex/cexp.h)
- [thrust/detail/complex/cexpf.h](thrust/detail/complex/cexpf.h)
- [thrust/detail/complex/clog.h](thrust/detail/complex/clog.h)
- [thrust/detail/complex/clogf.h](thrust/detail/complex/clogf.h)
- [thrust/detail/complex/complex.inl](thrust/detail/complex/complex.inl)
- [thrust/detail/complex/cpow.h](thrust/detail/complex/cpow.h)
- [thrust/detail/complex/cproj.h](thrust/detail/complex/cproj.h)
- [thrust/detail/complex/csinh.h](thrust/detail/complex/csinh.h)
- [thrust/detail/complex/csinhf.h](thrust/detail/complex/csinhf.h)
- [thrust/detail/complex/csqrt.h](thrust/detail/complex/csqrt.h)
- [thrust/detail/complex/csqrtf.h](thrust/detail/complex/csqrtf.h)
- [thrust/detail/complex/ctanh.h](thrust/detail/complex/ctanh.h)
- [thrust/detail/complex/ctanhf.h](thrust/detail/complex/ctanhf.h)
- [thrust/detail/complex/stream.h](thrust/detail/complex/stream.h)
- [thrust/detail/config/compiler_fence.h](thrust/detail/config/compiler_fence.h)
- [thrust/detail/integer_traits.h](thrust/detail/integer_traits.h)
- [thrust/detail/numeric_traits.h](thrust/detail/numeric_traits.h)
- [thrust/detail/type_traits/function_traits.h](thrust/detail/type_traits/function_traits.h)
- [thrust/detail/type_traits/is_metafunction_defined.h](thrust/detail/type_traits/is_metafunction_defined.h)
- [thrust/random.h](thrust/random.h)
- [thrust/random/detail/discard_block_engine.inl](thrust/random/detail/discard_block_engine.inl)
- [thrust/random/detail/linear_congruential_engine.inl](thrust/random/detail/linear_congruential_engine.inl)
- [thrust/random/detail/linear_congruential_engine_discard.h](thrust/random/detail/linear_congruential_engine_discard.h)
- [thrust/random/detail/linear_feedback_shift_engine.inl](thrust/random/detail/linear_feedback_shift_engine.inl)
- [thrust/random/detail/mod.h](thrust/random/detail/mod.h)
- [thrust/random/detail/subtract_with_carry_engine.inl](thrust/random/detail/subtract_with_carry_engine.inl)
- [thrust/random/detail/uniform_int_distribution.inl](thrust/random/detail/uniform_int_distribution.inl)
- [thrust/random/detail/uniform_real_distribution.inl](thrust/random/detail/uniform_real_distribution.inl)
- [thrust/random/detail/xor_combine_engine.inl](thrust/random/detail/xor_combine_engine.inl)
- [thrust/random/detail/xor_combine_engine_max.h](thrust/random/detail/xor_combine_engine_max.h)
- [thrust/random/discard_block_engine.h](thrust/random/discard_block_engine.h)
- [thrust/random/linear_congruential_engine.h](thrust/random/linear_congruential_engine.h)
- [thrust/random/linear_feedback_shift_engine.h](thrust/random/linear_feedback_shift_engine.h)
- [thrust/random/subtract_with_carry_engine.h](thrust/random/subtract_with_carry_engine.h)
- [thrust/random/uniform_int_distribution.h](thrust/random/uniform_int_distribution.h)
- [thrust/random/uniform_real_distribution.h](thrust/random/uniform_real_distribution.h)
- [thrust/random/xor_combine_engine.h](thrust/random/xor_combine_engine.h)

</details>



This page explores the advanced features of the Thrust library that go beyond the core containers and algorithms. We'll cover specialized functionality that enhances Thrust's utility for specific computational domains including type traits, random number generation, and complex number support. These features enable more sophisticated GPU accelerated applications without requiring direct CUDA programming.

## Type Traits and Metaprogramming

The Thrust library includes a comprehensive type traits system that provides compile-time information about types. These traits enable template metaprogramming techniques that help optimize performance and provide generic programming abstractions.

### Key Type Traits

Thrust provides several categories of type traits:

| Category | Purpose | Examples |
|----------|---------|----------|
| Type Properties | Determine properties of types | `is_pod`, `is_contiguous_iterator` |
| Type Transformations | Transform one type to another | `remove_reference`, `promoted_numerical_type` |
| Operator Properties | Check properties of operators | `is_commutative` |

The `is_pod` trait helps determine whether a type is a "Plain Old Data" type, which can be optimized for memory operations:

```cpp
thrust::detail::is_pod<int>::value        // true
thrust::detail::is_pod<float>::value      // true
thrust::detail::is_pod<non_pod>::value    // false
```

The `is_contiguous_iterator` trait identifies iterators that point to contiguous memory:

```cpp
thrust::is_contiguous_iterator<int*>::value                     // true
thrust::is_contiguous_iterator<thrust::device_ptr<int>>::value  // true
thrust::is_contiguous_iterator<CountingIterator>::value         // false
```

The `is_commutative` trait helps the library optimize certain algorithms by identifying commutative operations:

```cpp
thrust::detail::is_commutative<thrust::plus<int>>::value        // true
thrust::detail::is_commutative<thrust::minus<int>>::value       // false
```

Sources: [testing/type_traits.cu:1-126](), [thrust/detail/numeric_traits.h:1-130](), [thrust/detail/integer_traits.h:1-150]()

### Type Traits in Thrust Implementation

```mermaid
graph TD
    subgraph "Type Traits System"
        A["Type Traits"]
        B["Optimization Traits"]
        C["Iterator Traits"]
        D["Value Type Detection"]
        
        A --> B
        A --> C
        A --> D
        
        E["is_pod<T>"]
        F["is_contiguous_iterator<T>"]
        G["is_commutative<Op>"]
        H["numeric_difference<T>"]
        
        B --> E
        C --> F
        B --> G
        D --> H
    end
    
    subgraph "Library Components Using Type Traits"
        AA["Algorithm Dispatch"]
        BB["Memory Operations"]
        CC["Iterator Operations"]
        
        AA --> B
        BB --> E
        CC --> F
        AA --> G
    end
```

Sources: [thrust/detail/type_traits.h](), [thrust/type_traits/is_contiguous_iterator.h](), [thrust/detail/complex/complex.inl:333-334]()

## Random Number Generation

Thrust provides a comprehensive random number generation system similar to the C++ Standard Library's `<random>` facilities but with support for both host and device execution.

### Random Number Engines

A random number engine produces a sequence of pseudo-random integers. Thrust provides several engine types:

| Engine Type | Description | Example |
|-------------|-------------|---------|
| `linear_congruential_engine` | Implements linear congruential algorithm | `minstd_rand`, `minstd_rand0` |
| `subtract_with_carry_engine` | Implements subtract-with-carry algorithm | `ranlux24_base`, `ranlux48_base` |
| `discard_block_engine` | Discards values from base engine | `ranlux24`, `ranlux48` |
| `xor_combine_engine` | Combines output from multiple engines | `taus88` |
| `linear_feedback_shift_engine` | Implements linear feedback shift algorithm | Used in `taus88` |

Example usage of a random engine:

```cpp
thrust::default_random_engine rng(seed);  // Initialize with a seed
result_type random_value = rng();         // Generate a random number
```

### Random Number Distributions

Distributions transform the output of engines to follow specific probability distributions:

| Distribution Type | Description | Result Type |
|-------------------|-------------|-------------|
| `uniform_int_distribution` | Produces uniform integers in a range | Integer types |
| `uniform_real_distribution` | Produces uniform reals in a range | Floating-point types | 
| `normal_distribution` | Produces normally distributed reals | Floating-point types |

Example usage of a distribution:

```cpp
thrust::uniform_real_distribution<float> dist(0.0f, 1.0f);
float random_value = dist(rng);  // Generate a random float in [0,1)
```

### Random Number Generation Architecture

```mermaid
graph TD
    subgraph "Random Number Generation System"
        A["Random Engines"]
        B["Random Distributions"]
        C["Engine Adaptors"]
        
        A -->|"generates raw numbers"| B
        C -->|"modifies behavior"| A
        
        subgraph "Engines"
            D["linear_congruential_engine"]
            E["subtract_with_carry_engine"]
            F["linear_feedback_shift_engine"]
        end
        
        subgraph "Adaptors"
            G["discard_block_engine"]
            H["xor_combine_engine"]
        end
        
        subgraph "Distributions"
            I["uniform_int_distribution"]
            J["uniform_real_distribution"]
            K["normal_distribution"]
        end
        
        A --- D
        A --- E
        A --- F
        C --- G
        C --- H
        B --- I
        B --- J
        B --- K
    end
```

Sources: [thrust/random.h:1-118](), [thrust/random/linear_congruential_engine.h:1-294](), [thrust/random/subtract_with_carry_engine.h:1-256](), [thrust/random/xor_combine_engine.h:1-271](), [thrust/random/linear_feedback_shift_engine.h:1-272](), [thrust/random/uniform_real_distribution.h:1-350]()

### Example: Monte Carlo Pi Estimation

The `monte_carlo.cu` example demonstrates using Thrust's random number generation to estimate π:

```cpp
struct estimate_pi : public thrust::unary_function<unsigned int, float> {
    __host__ __device__
    float operator()(unsigned int thread_id) {
        unsigned int seed = hash(thread_id);
        thrust::default_random_engine rng(seed);
        thrust::uniform_real_distribution<float> u01(0, 1);
        
        // Take N samples in a quarter circle
        float sum = 0;
        for(unsigned int i = 0; i < N; ++i) {
            float x = u01(rng);
            float y = u01(rng);
            float dist = sqrtf(x*x + y*y);
            if(dist <= 1.0f)
                sum += 1.0f;
        }
        return sum * 4.0f / N;
    }
};
```

This example leverages parallel execution by generating independent random streams across multiple threads.

Sources: [examples/monte_carlo.cu:1-81](), [testing/random.cu:1-932]()

## Complex Numbers

Thrust provides a `complex<T>` class template for representing complex numbers, which is designed to work in both host and device code, unlike `std::complex`.

### Complex Class Template

The `complex<T>` class implements a complex number with real and imaginary parts of type `T`:

| Component | Description |
|-----------|-------------|
| Constructors | Create complex numbers from real/imaginary parts |
| Accessors | `real()`, `imag()` to get component values |
| Arithmetic | `+`, `-`, `*`, `/` operations between complex numbers |
| Elementary Functions | `exp`, `log`, `pow`, `sqrt` |
| Trigonometric Functions | `sin`, `cos`, `tan` and their inverses |
| Hyperbolic Functions | `sinh`, `cosh`, `tanh` and their inverses |

Example of creating and using complex numbers:

```cpp
thrust::complex<float> z1(1.0f, 2.0f);           // 1 + 2i
thrust::complex<float> z2 = z1 * z1;             // Complex multiplication
thrust::complex<float> z3 = thrust::exp(z1);     // Complex exponential
float magnitude = thrust::abs(z1);               // Magnitude of complex number
```

### Complex Number Architecture

```mermaid
graph TD
    subgraph "Complex Number System"
        A["thrust::complex<T>"]
        B["Basic Operations"]
        C["Elementary Functions"]
        D["Trigonometric Functions"]
        E["Hyperbolic Functions"]
        
        A --- B
        A --- C
        A --- D
        A --- E
        
        B1["operator+/operator-"]
        B2["operator*/operator/"]
        B3["operator==, etc."]
        
        C1["exp/log/pow"]
        C2["sqrt/norm/abs"]
        
        D1["sin/cos/tan"]
        D2["asin/acos/atan"]
        
        E1["sinh/cosh/tanh"]
        E2["asinh/acosh/atanh"]
        
        B --- B1
        B --- B2
        B --- B3
        
        C --- C1
        C --- C2
        
        D --- D1
        D --- D2
        
        E --- E1
        E --- E2
    end
```

Unlike `std::complex`, Thrust's implementation:
1. Works in both host and device code
2. Supports special handling for GPU/CUDA contexts
3. Provides additional optimizations for performance

### Implementation Details

Thrust's complex implementation manages its memory layout carefully to ensure efficient operations:

```cpp
template <typename T>
struct complex {
    // ... public interface ...
  private:
    typename detail::complex_storage<T, sizeof(T) * 2>::type data;
};
```

The `complex_storage` type is carefully implemented to handle alignment requirements across different compilers and architectures, ensuring optimal performance.

For numerical operations, specialized implementations handle edge cases (infinities, NaN values) and provide optimized algorithms for various functions like square root, logarithm, and trigonometric functions.

Sources: [thrust/complex.h:1-1048](), [thrust/detail/complex/complex.inl:1-356](), [thrust/detail/complex/catrig.h:1-696](), [thrust/detail/complex/clog.h:1-214](), [thrust/detail/complex/csqrt.h:1-246]()

## Integration with Core Thrust Features

These advanced features are designed to work seamlessly with core Thrust components like algorithms and containers.

```mermaid
graph TD
    subgraph "Thrust Advanced Features"
        A["Type Traits System"]
        B["Random Number Generation"]
        C["Complex Numbers"]
    end
    
    subgraph "Core Thrust Components"
        D["Algorithms"]
        E["Containers"]
        F["Iterators"]
        G["Execution Policies"]
    end
    
    A -->|"optimizes"| D
    A -->|"specializes for"| F
    B -->|"used in"| D
    C -->|"stored in"| E
    C -->|"processed by"| D
    G -->|"controls execution of"| D
```

For example, you can store complex numbers in Thrust containers and process them with Thrust algorithms:

```cpp
// Create a vector of complex numbers
thrust::device_vector<thrust::complex<float>> complex_vector(100);

// Fill with random complex numbers
thrust::default_random_engine rng;
thrust::uniform_real_distribution<float> dist(-1.0f, 1.0f);
thrust::transform(thrust::counting_iterator<int>(0),
                thrust::counting_iterator<int>(100),
                complex_vector.begin(),
                [&] __device__ (int i) {
                    return thrust::complex<float>(dist(rng), dist(rng));
                });

// Compute the magnitude of each complex number
thrust::device_vector<float> magnitudes(100);
thrust::transform(complex_vector.begin(), complex_vector.end(),
                magnitudes.begin(),
                thrust::abs<thrust::complex<float>>);
```

The advanced features covered in this page extend Thrust's functionality beyond basic parallel algorithms and data structures, enabling more sophisticated applications while maintaining high performance on GPU hardware.

---

# Page: Type Traits and Metaprogramming

# Type Traits and Metaprogramming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/type_traits.cu](testing/type_traits.cu)
- [thrust/detail/config/compiler_fence.h](thrust/detail/config/compiler_fence.h)
- [thrust/detail/type_traits.h](thrust/detail/type_traits.h)
- [thrust/detail/type_traits/function_traits.h](thrust/detail/type_traits/function_traits.h)
- [thrust/detail/type_traits/has_trivial_assign.h](thrust/detail/type_traits/has_trivial_assign.h)
- [thrust/detail/type_traits/is_metafunction_defined.h](thrust/detail/type_traits/is_metafunction_defined.h)
- [thrust/detail/type_traits/result_of_adaptable_function.h](thrust/detail/type_traits/result_of_adaptable_function.h)
- [thrust/iterator/detail/retag.h](thrust/iterator/detail/retag.h)
- [thrust/iterator/retag.h](thrust/iterator/retag.h)

</details>



## Purpose and Scope

This page documents the type traits and metaprogramming facilities provided by the Thrust library. These utilities enable compile-time type inspection, type manipulation, and conditional compilation that power much of Thrust's generic programming model. They form the foundation for Thrust's ability to work efficiently across different execution backends while maintaining a unified interface.

The type traits system in Thrust provides similar functionality to the C++ Standard Library's `<type_traits>` header, but is extended with CUDA-specific capabilities and optimized for heterogeneous computing.

Sources: [thrust/detail/type_traits.h:17-21]()

## Type Traits System Overview

The Thrust type traits system provides mechanisms for type inspection and transformation at compile time. It consists of several interrelated components that work together to enable generic programming across different backend systems.

```mermaid
graph TD
    subgraph "Type Traits Foundation"
        A["integral_constant<T,v>"] --> B["true_type"]
        A --> C["false_type"]
    end

    subgraph "Type Classification"
        D["is_integral<T>"]
        E["is_floating_point<T>"]
        F["is_arithmetic<T>"]
        G["is_pointer<T>"]
        H["is_pod<T>"]
        I["is_void<T>"]
    end

    subgraph "Type Transformation"
        J["add_const<T>"]
        K["remove_const<T>"]
        L["add_volatile<T>"]
        M["remove_volatile<T>"]
        N["add_cv<T>"]
        O["remove_cv<T>"]
        P["add_reference<T>"]
        Q["remove_reference<T>"]
    end

    subgraph "Type Relationships"
        R["is_same<T1,T2>"]
        S["is_convertible<From,To>"]
        T["is_base_of<Base,Derived>"]
    end

    subgraph "Metaprogramming Utilities"
        U["enable_if<Condition,T>"]
        V["disable_if<Condition,T>"]
        W["conditional<B,T,F>"]
        X["eval_if<Condition,Then,Else>"]
        Y["and_<Conditions...>"]
        Z["or_<Conditions...>"]
        AA["not_<Condition>"]
    end

    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> R
    A --> S
    A --> T
    Y --> U
    Z --> U
    AA --> V
```

Sources: [thrust/detail/type_traits.h:38-66](), [thrust/detail/type_traits.h:69-156](), [thrust/detail/type_traits.h:369-414](), [thrust/detail/type_traits.h:447-466]()

## Core Type Traits

### Type Classification Traits

These type traits determine fundamental properties of types:

| Type Trait | Purpose |
|------------|---------|
| `is_integral<T>` | Checks if `T` is an integral type (int, char, etc.) |
| `is_floating_point<T>` | Checks if `T` is a floating-point type |
| `is_arithmetic<T>` | Checks if `T` is an arithmetic type (integral or floating-point) |
| `is_pointer<T>` | Checks if `T` is a pointer type |
| `is_void<T>` | Checks if `T` is void |
| `is_reference<T>` | Checks if `T` is a reference type |
| `is_device_reference<T>` | Checks if `T` is a device reference |
| `is_device_ptr<T>` | Checks if `T` is a device pointer |
| `is_const<T>` | Checks if `T` is const-qualified |
| `is_volatile<T>` | Checks if `T` is volatile-qualified |

These traits inherit from either `true_type` or `false_type` depending on whether the condition is met, providing a uniform interface for compile-time type checks.

```cpp
// Example of type traits usage:
template<typename T>
typename enable_if<is_arithmetic<T>::value, void>::type
process_numeric(T value) {
    // Implementation for numeric types
}
```

Sources: [thrust/detail/type_traits.h:69-119](), [thrust/detail/type_traits.h:151-155](), [thrust/detail/type_traits.h:206-212]()

### Memory-Related Type Traits

These traits help in determining memory-related properties of types, particularly important for GPU computing:

| Type Trait | Purpose |
|------------|---------|
| `is_pod<T>` | Checks if `T` is a Plain Old Data type |
| `has_trivial_constructor<T>` | Checks if `T` has a trivial constructor |
| `has_trivial_copy_constructor<T>` | Checks if `T` has a trivial copy constructor |
| `has_trivial_destructor<T>` | Checks if `T` has a trivial destructor |
| `has_trivial_assign<T>` | Checks if `T` has a trivial assignment operator |

These traits are crucial for optimizations in memory operations, particularly when copying data between host and device.

Sources: [thrust/detail/type_traits.h:121-149](), [thrust/detail/type_traits/has_trivial_assign.h:35-42]()

## Type Transformations

### Type Modifier Traits

These traits add or remove qualifiers from types:

```mermaid
graph TD
    subgraph "Type Transformations"
        A["Original Type T"] --> B["add_const<T>"]
        A --> C["remove_const<T>"]
        A --> D["add_volatile<T>"]
        A --> E["remove_volatile<T>"]
        A --> F["add_cv<T>"]
        A --> G["remove_cv<T>"]
        A --> H["add_reference<T>"]
        A --> I["remove_reference<T>"]
        A --> J["make_unsigned<T>"]
    end

    subgraph "Transformation Results"
        B --> K["const T"]
        C --> L["T (non-const)"]
        D --> M["volatile T"]
        E --> N["T (non-volatile)"]
        F --> O["const volatile T"]
        G --> P["T (no cv-qualifiers)"]
        H --> Q["T&"]
        I --> R["T (not a reference)"]
        J --> S["unsigned equivalent of T"]
    end
```

Sources: [thrust/detail/type_traits.h:157-203](), [thrust/detail/type_traits.h:227-238](), [thrust/detail/type_traits.h:490-543]()

### Type Comparison Traits

These traits compare types in various ways:

| Type Trait | Purpose |
|------------|---------|
| `is_same<T1,T2>` | Checks if `T1` and `T2` are the same type |
| `is_different<T1,T2>` | Checks if `T1` and `T2` are different types |
| `is_convertible<From,To>` | Checks if `From` is convertible to `To` |
| `is_one_convertible_to_the_other<T1,T2>` | Checks if either type is convertible to the other |
| `is_base_of<Base,Derived>` | Checks if `Base` is a base class of `Derived` |

These traits are fundamental for template metaprogramming and SFINAE-based overload resolution.

Sources: [thrust/detail/type_traits.h:240-355](), [thrust/detail/type_traits.h:359-365](), [thrust/detail/type_traits.h:560-598]()

## Metaprogramming Utilities

### Logical Operations

Thrust provides logical operations to combine type traits:

```cpp
// Logical AND of multiple type traits
template<typename... Conditions>
struct and_;

// Logical OR of multiple type traits
template<typename... Conditions>
struct or_;

// Logical NOT of a type trait
template<typename Boolean>
struct not_;
```

These can be used to create complex compile-time conditions:

```cpp
// Example: Check if T is an arithmetic type but not bool
template<typename T>
struct is_non_bool_arithmetic : 
    and_<is_arithmetic<T>, not_<is_same<T, bool>>> {};
```

Sources: [thrust/detail/type_traits.h:369-414]()

### Conditional Type Selection

These utilities select types based on compile-time conditions:

| Utility | Purpose |
|---------|---------|
| `conditional<B,T,F>` | If `B` is true, provides type `T`, otherwise `F` |
| `eval_if<B,Then,Else>` | If `B` is true, provides `Then::type`, otherwise `Else::type` |
| `enable_if<B,T>` | Provides type `T` if `B` is true, otherwise no type |
| `disable_if<B,T>` | Provides type `T` if `B` is false, otherwise no type |

These are commonly used for SFINAE-based template specialization and overload resolution.

Sources: [thrust/detail/type_traits.h:416-437](), [thrust/detail/type_traits.h:447-466]()

### SFINAE Utilities

Thrust provides several specialized SFINAE utilities:

| Utility | Purpose |
|---------|---------|
| `enable_if_convertible<T1,T2,Result>` | Enables `Result` if `T1` is convertible to `T2` |
| `disable_if_convertible<T1,T2,Result>` | Enables `Result` if `T1` is not convertible to `T2` |
| `enable_if_different<T1,T2,Result>` | Enables `Result` if `T1` and `T2` are different types |
| `enable_if_base_of<Base,Derived,Result>` | Enables `Result` if `Base` is a base of `Derived` |

These utilities simplify common SFINAE patterns in template metaprogramming.

Sources: [thrust/detail/type_traits.h:457-472](), [thrust/detail/type_traits.h:601-607]()

## Function and Iterator Metaprogramming

### Function Traits

Thrust provides traits for examining and manipulating function objects:

```mermaid
graph TD
    subgraph "Function Traits"
        A["has_result_type<T>"] --> B["is_adaptable_unary_function<T>"]
        C["has_argument_type<T>"] --> B
        A --> D["is_adaptable_binary_function<T>"]
        E["has_first_argument_type<T>"] --> D
        F["has_second_argument_type<T>"] --> D
        G["is_commutative<BinaryFunction>"] --> H["Optimized algorithm selection"]
    end

    subgraph "Result Type Deduction"
        I["result_of_adaptable_function<Signature>"] --> J["Determines return type"]
        K["invoke_result<F,Args...>"] --> L["C++11/17 compatible result type"]
    end
```

These traits help determine properties of function objects, which is crucial for algorithm optimizations and generic programming.

Sources: [thrust/detail/type_traits/function_traits.h:42-93](), [thrust/detail/type_traits/result_of_adaptable_function.h:32-56]()

### Iterator Retagging

Thrust provides utilities for changing the system tag of iterators:

| Function | Purpose |
|----------|---------|
| `retag<Tag>(iterator)` | Converts an iterator to use the specified system tag if tags are convertible |
| `reinterpret_tag<Tag>(iterator)` | Converts an iterator to use the specified system tag without conversion check |

Iterator retagging is essential for cross-system operations in Thrust, allowing iterators from one system (e.g., host) to be adapted for use with another system (e.g., device).

Sources: [thrust/iterator/detail/retag.h:30-143](), [thrust/iterator/retag.h:34-62]()

## Type Promotion and Numeric Conversions

Thrust provides utilities for type promotion in numeric operations:

| Utility | Purpose |
|---------|---------|
| `larger_type<T1,T2>` | Determines the larger of two types |
| `promoted_numerical_type<T1,T2>` | Determines the result type of operations between `T1` and `T2` |
| `make_unsigned<T>` | Converts a type to its unsigned equivalent |
| `largest_available_float` | Provides the largest available floating-point type |

These utilities ensure correct type handling in numeric algorithms, particularly important for mixed-type operations.

```cpp
// Example of type promotion:
template<typename T1, typename T2>
typename promoted_numerical_type<T1,T2>::type
add(T1 a, T2 b) {
    return a + b;
}
```

Sources: [thrust/detail/type_traits.h:545-676]()

## Advanced Usage Patterns

### SFINAE with enable_if

One of the most common metaprogramming patterns in Thrust is using `enable_if` for SFINAE (Substitution Failure Is Not An Error):

```cpp
// Enable a function only for integral types
template<typename T>
typename enable_if<is_integral<T>::value, void>::type
process(T value);

// Enable a function only for floating-point types
template<typename T>
typename enable_if<is_floating_point<T>::value, void>::type
process(T value);
```

This pattern allows different implementations based on type properties without explicit specialization.

Sources: [thrust/detail/type_traits.h:447-454]()

### Lazy Evaluation

Thrust uses lazy evaluation in many metaprogramming contexts to avoid instantiating templates until necessary:

```cpp
// Regular enable_if
template<bool, typename T>
struct enable_if {};

// Lazy version that only evaluates T::type when needed
template<bool, typename T>
struct lazy_enable_if {};
```

The lazy versions are particularly useful when the inner type might be invalid for some template parameters.

Sources: [thrust/detail/type_traits.h:450-451]()

## Implementation Notes

### C++ Standard Library Integration

Thrust's type traits system is designed to work seamlessly with the C++ Standard Library:

- For C++11 and later, some traits use `std::` equivalents where available
- The system provides compatibility with both older and newer compilers
- CUDA-specific extensions are provided through `cuda::std::` namespace

```cpp
// Use std::is_convertible in C++11 and later
#if THRUST_CPP_DIALECT >= 2011
using std::is_convertible;
#else
// Custom implementation for older compilers
template<typename From, typename To>
struct is_convertible : /* ... */ {};
#endif
```

This hybrid approach ensures Thrust works across a wide range of environments while leveraging standard facilities where possible.

Sources: [thrust/detail/type_traits.h:276-357](), [thrust/detail/type_traits.h:560-599]()

### Implementation for CUDA

Thrust's type traits are particularly optimized for CUDA development:

- Type traits respect CUDA's memory model and execution boundaries
- Special handling for device references and pointers
- Integration with CUDA's standard library through `cuda::std::` namespace

This ensures type traits work correctly in both host and device code.

Sources: [thrust/detail/type_traits.h:27-29](), [thrust/detail/type_traits.h:139-146](), [thrust/detail/type_traits.h:694-700]()

---

# Page: Random Number Generation

# Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/monte_carlo.cu](examples/monte_carlo.cu)
- [testing/random.cu](testing/random.cu)
- [thrust/detail/integer_traits.h](thrust/detail/integer_traits.h)
- [thrust/detail/numeric_traits.h](thrust/detail/numeric_traits.h)
- [thrust/random.h](thrust/random.h)
- [thrust/random/detail/discard_block_engine.inl](thrust/random/detail/discard_block_engine.inl)
- [thrust/random/detail/linear_congruential_engine.inl](thrust/random/detail/linear_congruential_engine.inl)
- [thrust/random/detail/linear_congruential_engine_discard.h](thrust/random/detail/linear_congruential_engine_discard.h)
- [thrust/random/detail/linear_feedback_shift_engine.inl](thrust/random/detail/linear_feedback_shift_engine.inl)
- [thrust/random/detail/mod.h](thrust/random/detail/mod.h)
- [thrust/random/detail/subtract_with_carry_engine.inl](thrust/random/detail/subtract_with_carry_engine.inl)
- [thrust/random/detail/uniform_int_distribution.inl](thrust/random/detail/uniform_int_distribution.inl)
- [thrust/random/detail/uniform_real_distribution.inl](thrust/random/detail/uniform_real_distribution.inl)
- [thrust/random/detail/xor_combine_engine.inl](thrust/random/detail/xor_combine_engine.inl)
- [thrust/random/detail/xor_combine_engine_max.h](thrust/random/detail/xor_combine_engine_max.h)
- [thrust/random/discard_block_engine.h](thrust/random/discard_block_engine.h)
- [thrust/random/linear_congruential_engine.h](thrust/random/linear_congruential_engine.h)
- [thrust/random/linear_feedback_shift_engine.h](thrust/random/linear_feedback_shift_engine.h)
- [thrust/random/subtract_with_carry_engine.h](thrust/random/subtract_with_carry_engine.h)
- [thrust/random/uniform_int_distribution.h](thrust/random/uniform_int_distribution.h)
- [thrust/random/uniform_real_distribution.h](thrust/random/uniform_real_distribution.h)
- [thrust/random/xor_combine_engine.h](thrust/random/xor_combine_engine.h)

</details>



This document describes the random number generation system within the Thrust library. The system provides facilities for generating high-quality random numbers on both host and device, supporting various algorithms and statistical distributions. For information about other utilities in Thrust, see [Advanced Features](#4).

## Purpose and Scope

The random number generation system in Thrust follows a design similar to C++'s `<random>` library but is adapted for use in parallel computing environments. It consists of two main components:

1. **Random Number Engines** - Classes that generate uniformly distributed random integers
2. **Random Number Distributions** - Classes that transform the output of engines to follow specific statistical distributions

The system is designed to work efficiently in both CPU and GPU contexts with the `__host__ __device__` qualifiers enabling code to run in both environments.

Sources: [thrust/random.h:16-52](), [thrust/random/linear_congruential_engine.h:40-110]()

## Architecture Overview

The random number generation system is built around the concept of separating the generation algorithm from the distribution of the output. This allows users to mix and match different engines with different distributions.

```mermaid
graph TD
    subgraph "Random Number Generation System"
        A["Random Number Engines"] -->|"produces uniform integers"| C["Random Values"]
        B["Random Number Distributions"] -->|"transforms"| C
        A -->|"feeds"| B
    end

    subgraph "Engine Types"
        D["Linear Congruential Engine"]
        E["Subtract With Carry Engine"]
        F["Linear Feedback Shift Engine"]
        G["XOR Combine Engine"]
        H["Discard Block Engine"]
    end

    subgraph "Distribution Types"
        I["Uniform Int Distribution"]
        J["Uniform Real Distribution"]
        K["Normal Distribution"]
    end

    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    B --> I
    B --> J
    B --> K
```

Sources: [thrust/random.h:26-37](), [thrust/random/linear_congruential_engine.h:40-53]()

## Random Number Engines

Random number engines are the core generators that produce sequences of pseudo-random integers. Thrust provides several types of engines with different characteristics and qualities.

### Engine Hierarchy

```mermaid
graph TD
    subgraph "Engine Base Templates"
        A["linear_congruential_engine&lt;UIntType,a,c,m&gt;"]
        B["subtract_with_carry_engine&lt;UIntType,w,s,r&gt;"]
        C["linear_feedback_shift_engine&lt;UIntType,w,k,q,s&gt;"]
        D["xor_combine_engine&lt;Engine1,s1,Engine2,s2&gt;"]
        E["discard_block_engine&lt;Engine,p,r&gt;"]
    end

    subgraph "Predefined Engines"
        F["minstd_rand"]
        G["minstd_rand0"]
        H["ranlux24_base"]
        I["ranlux48_base"]
        J["taus88"]
        K["ranlux24"]
        L["ranlux48"]
        M["default_random_engine"]
    end

    A --> F
    A --> G
    B --> H
    B --> I
    E --> K
    E --> L
    D --> J
    F --> M
```

Sources: [thrust/random.h:65-100](), [thrust/random/linear_congruential_engine.h:264-279](), [thrust/random/subtract_with_carry_engine.h:228-240](), [thrust/random/xor_combine_engine.h:70-209](), [thrust/random/discard_block_engine.h:75-192]()

### Linear Congruential Engine

The `linear_congruential_engine` implements the recurrence relation:

```
x_i = (a * x_{i-1} + c) mod m
```

Where:
- `a` is the multiplier
- `c` is the increment
- `m` is the modulus
- `x_i` is the sequence of integers produced

Predefined types include:
- `minstd_rand0`: Implements Minimal Standard generator with parameters (16807, 0, 2147483647)
- `minstd_rand`: Improved Minimal Standard generator with parameters (48271, 0, 2147483647)
- `default_random_engine`: Currently an alias for `minstd_rand`

```cpp
// Creating and using a linear congruential engine
thrust::minstd_rand rng(seed);  // Initialize with a seed
unsigned int random_number = rng();  // Generate a random number
```

Sources: [thrust/random/linear_congruential_engine.h:40-53](), [thrust/random/linear_congruential_engine.h:264-279](), [thrust/random.h:95-100]()

### Subtract With Carry Engine

The `subtract_with_carry_engine` implements a subtract-with-carry algorithm by Marsaglia & Zaman, which is a modular linear function of the form:
```
TA(x_i) = (a * x_i) mod b
```
where `b` is of the form `m^r - m^s + 1` and `a = b - (b-1)/m`.

Predefined types include:
- `ranlux24_base`: 24-bit engine for `ranlux24`
- `ranlux48_base`: 48-bit engine for `ranlux48`

Sources: [thrust/random/subtract_with_carry_engine.h:41-64](), [thrust/random/subtract_with_carry_engine.h:223-240]()

### Linear Feedback Shift Engine

The `linear_feedback_shift_engine` implements a linear feedback shift algorithm based on Tausworthe's 1965 work.

Sources: [thrust/random/linear_feedback_shift_engine.h:48-60]()

### XOR Combine Engine

The `xor_combine_engine` adapts two existing random number engines and produces values by combining the values produced by each using bitwise XOR.

Predefined types include:
- `taus88`: Implements L'Ecuyer's 1996 three-component Tausworthe random number generator

Sources: [thrust/random/xor_combine_engine.h:41-69](), [thrust/random.h:78-93]()

### Discard Block Engine

The `discard_block_engine` adapts an existing base engine and produces random values by discarding some of the values returned by the base engine. Each cycle returns `r` values and discards `p-r` values.

Predefined types include:
- `ranlux24`: Implements RANLUX level-3 algorithm (discard 23 values per 223)
- `ranlux48`: Implements RANLUX level-4 algorithm (discard 11 values per 389)

Sources: [thrust/random/discard_block_engine.h:42-74](), [thrust/random.h:60-75]()

## Random Number Distributions

Distributions transform the raw output of random number engines to follow specific statistical patterns.

### Distribution Hierarchy

```mermaid
graph TD
    subgraph "Distribution Base Templates"
        A["uniform_int_distribution&lt;IntType&gt;"]
        B["uniform_real_distribution&lt;RealType&gt;"]
        C["normal_distribution&lt;RealType&gt;"]
    end

    subgraph "Typical Instantiations"
        D["uniform_int_distribution&lt;int&gt;"]
        E["uniform_int_distribution&lt;unsigned int&gt;"]
        F["uniform_real_distribution&lt;float&gt;"]
        G["uniform_real_distribution&lt;double&gt;"]
        H["normal_distribution&lt;float&gt;"]
        I["normal_distribution&lt;double&gt;"]
    end

    A --> D
    A --> E
    B --> F
    B --> G
    C --> H
    C --> I
```

Sources: [thrust/random/uniform_int_distribution.h:86-216](), [thrust/random/uniform_real_distribution.h:85-213](), [testing/random.cu:835-931]()

### Uniform Integer Distribution

The `uniform_int_distribution` produces random integers uniformly distributed across a closed range `[a, b]`:

```cpp
// Create a distribution for integers in range [1, 100]
thrust::uniform_int_distribution<int> dist(1, 100);
int random_value = dist(engine);  // Generate a random integer
```

Sources: [thrust/random/uniform_int_distribution.h:40-85](), [thrust/random/uniform_int_distribution.h:104-111]()

### Uniform Real Distribution

The `uniform_real_distribution` produces random floating-point numbers uniformly distributed across a half-open range `[a, b)`:

```cpp
// Create a distribution for floats in range [0.0, 1.0)
thrust::uniform_real_distribution<float> dist(0.0f, 1.0f);
float random_value = dist(engine);  // Generate a random float
```

Sources: [thrust/random/uniform_real_distribution.h:40-84](), [thrust/random/uniform_real_distribution.h:109-110]()

### Normal Distribution

The `normal_distribution` produces random floating-point numbers following a normal (Gaussian) distribution with a specified mean and standard deviation.

Sources: [testing/random.cu:901-931]()

## Generation Process

The generation of a random number involves the interaction between an engine and a distribution:

```mermaid
sequenceDiagram
    participant User
    participant Distribution
    participant Engine
    
    User->>Engine: Create engine(seed)
    User->>Distribution: Create distribution(parameters)
    
    User->>Distribution: operator()(engine)
    activate Distribution
    Distribution->>Engine: operator()
    activate Engine
    Engine-->>Distribution: raw random value
    deactivate Engine
    
    Distribution->>Distribution: Transform raw value to match distribution
    Distribution-->>User: Distributed random value
    deactivate Distribution
```

Sources: [thrust/random/detail/uniform_real_distribution.inl:52-80](), [thrust/random/detail/uniform_int_distribution.inl:57-89]()

## Usage Examples

### Basic Usage

```cpp
#include <thrust/random.h>

// Create a random number engine with a specific seed
thrust::default_random_engine engine(12345);

// Create a distribution for values in [0, 100)
thrust::uniform_int_distribution<int> dist(0, 99);

// Generate a random number
int random_number = dist(engine);
```

### Monte Carlo Pi Estimation

The following example shows how to use random number generation to estimate the value of π through Monte Carlo simulation:

```cpp
#include <thrust/random.h>
#include <thrust/transform_reduce.h>
#include <thrust/iterator/counting_iterator.h>

struct estimate_pi {
  __host__ __device__
  float operator()(unsigned int thread_id) {
    // Seed a random number generator
    thrust::default_random_engine rng(hash(thread_id));
    
    // Create a mapping from random numbers to [0,1)
    thrust::uniform_real_distribution<float> u01(0, 1);
    
    float sum = 0;
    unsigned int N = 10000;
    
    // Generate random points and check if they fall within a quarter circle
    for(unsigned int i = 0; i < N; ++i) {
      float x = u01(rng);
      float y = u01(rng);
      float dist = sqrtf(x*x + y*y);
      if(dist <= 1.0f) sum += 1.0f;
    }
    
    // Multiply by 4 to get the area of the whole circle
    // Divide by N to get the estimate of π
    return 4.0f * sum / N;
  }
};

// Generate many estimates and average them
float pi_estimate = thrust::transform_reduce(
    thrust::counting_iterator<int>(0),
    thrust::counting_iterator<int>(30000),
    estimate_pi(),
    0.0f,
    thrust::plus<float>()
) / 30000;
```

Sources: [examples/monte_carlo.cu:23-60]()

## Engine Properties and Operations

All random number engines have the following common properties and operations:

| Property/Operation | Description |
|--------------------|-------------|
| `min` | The minimum value the engine can produce |
| `max` | The maximum value the engine can produce |
| `default_seed` | The default value used to seed the engine |
| `Engine()` | Default constructor using default seed |
| `Engine(result_type s)` | Constructor with specific seed |
| `void seed()` | Reset to initial state with default seed |
| `void seed(result_type s)` | Reset to initial state with specific seed |
| `result_type operator()()` | Generate the next random value |
| `void discard(unsigned long long z)` | Advance the state z times |
| `operator==`, `operator!=` | Compare engine states |
| `operator<<`, `operator>>` | Stream operations for serialization |

Sources: [thrust/random/linear_congruential_engine.h:123-201](), [thrust/random/subtract_with_carry_engine.h:97-162]()

## Distribution Properties and Operations

All random number distributions have the following common properties and operations:

| Property/Operation | Description |
|--------------------|-------------|
| `min()` | The minimum value the distribution can produce |
| `max()` | The maximum value the distribution can produce |
| `param_type param()` | Get the parameters of the distribution |
| `void param(const param_type& parm)` | Set the parameters of the distribution |
| `result_type operator()(Engine& e)` | Generate a random value using the engine |
| `result_type operator()(Engine& e, const param_type& parm)` | Generate using specific parameters |
| `void reset()` | Reset the distribution's state |
| `operator==`, `operator!=` | Compare distribution parameters |
| `operator<<`, `operator>>` | Stream operations for serialization |

Sources: [thrust/random/uniform_int_distribution.h:152-213](), [thrust/random/uniform_real_distribution.h:150-211]()

## Performance Considerations

When generating random numbers in parallel computing environments, consider the following:

1. **Seed Management**: Ensure different threads/blocks use different seeds to avoid correlation
2. **Engine Choice**: Different engines have different quality/performance trade-offs:
   - `minstd_rand` is fast but lower quality
   - `ranlux48` is higher quality but slower
   - `taus88` offers a good balance of speed and quality
3. **Thread Divergence**: Minimize conditionals in random number generation code
4. **Memory Usage**: Some engines have larger state sizes than others

Sources: [thrust/random.h:95-100](), [testing/random.cu:354-405](), [testing/random.cu:579-629]()

---

# Page: Complex Numbers

# Complex Numbers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thrust/complex.h](thrust/complex.h)
- [thrust/detail/complex/arithmetic.h](thrust/detail/complex/arithmetic.h)
- [thrust/detail/complex/catrig.h](thrust/detail/complex/catrig.h)
- [thrust/detail/complex/catrigf.h](thrust/detail/complex/catrigf.h)
- [thrust/detail/complex/ccosh.h](thrust/detail/complex/ccosh.h)
- [thrust/detail/complex/ccoshf.h](thrust/detail/complex/ccoshf.h)
- [thrust/detail/complex/cexp.h](thrust/detail/complex/cexp.h)
- [thrust/detail/complex/cexpf.h](thrust/detail/complex/cexpf.h)
- [thrust/detail/complex/clog.h](thrust/detail/complex/clog.h)
- [thrust/detail/complex/clogf.h](thrust/detail/complex/clogf.h)
- [thrust/detail/complex/complex.inl](thrust/detail/complex/complex.inl)
- [thrust/detail/complex/cpow.h](thrust/detail/complex/cpow.h)
- [thrust/detail/complex/cproj.h](thrust/detail/complex/cproj.h)
- [thrust/detail/complex/csinh.h](thrust/detail/complex/csinh.h)
- [thrust/detail/complex/csinhf.h](thrust/detail/complex/csinhf.h)
- [thrust/detail/complex/csqrt.h](thrust/detail/complex/csqrt.h)
- [thrust/detail/complex/csqrtf.h](thrust/detail/complex/csqrtf.h)
- [thrust/detail/complex/ctanh.h](thrust/detail/complex/ctanh.h)
- [thrust/detail/complex/ctanhf.h](thrust/detail/complex/ctanhf.h)
- [thrust/detail/complex/stream.h](thrust/detail/complex/stream.h)

</details>



This page describes the `thrust::complex<T>` class template that provides a device-compatible implementation of complex numbers in Thrust. It offers functionality equivalent to `std::complex` but works in both host and device code, making it suitable for use in CUDA applications.

## Overview

The Thrust Complex Numbers library implements a templated complex number type with the associated mathematical operations and functions. It is designed as a CUDA-compatible alternative to the C++ Standard Library's `std::complex` template.

```mermaid
graph TD
    subgraph "Thrust Complex Numbers System"
        A["thrust::complex<T>"] --> B["Basic Operations"]
        A --> C["Mathematical Functions"]
        A --> D["Stream Operators"]
        A --> E["STL Compatibility"]
        
        B --> B1["Arithmetic (+,-,*,/)"]
        B --> B2["Comparison (==, !=)"]
        B --> B3["Basic Functions (abs, arg, norm)"]
        
        C --> C1["Exponential (exp, log)"]
        C --> C2["Trigonometric (sin, cos, tan)"]
        C --> C3["Hyperbolic (sinh, cosh, tanh)"]
        C --> C4["Inverse Trig (asin, acos, atan)"]
        C --> C5["Inverse Hyper (asinh, acosh, atanh)"]
        
        E --> E1["std::complex Conversion"]
        E --> E2["Stream IO"]
    end
```

Sources: [thrust/complex.h:1-1048]()

## Complex Class Template

The `thrust::complex<T>` template class represents complex numbers with real and imaginary parts of type `T`. It is primarily designed for `float` and `double` types, although other types may work as well.

### Class Definition

The class provides constructors, accessors, arithmetic operators, and conversion functions:

```mermaid
classDiagram
    class "thrust::complex~T~" {
        +T real()
        +T imag()
        +void real(T re)
        +void imag(T im)
        +complex~T~ operator+(const complex~T~&)
        +complex~T~ operator-(const complex~T~&)
        +complex~T~ operator*(const complex~T~&)
        +complex~T~ operator/(const complex~T~&)
        +bool operator==(const complex~T~&)
        +operator std::complex~T~()
    }
```

Sources: [thrust/complex.h:153-460]()

The internal representation of the complex number uses a specialized storage type to ensure proper alignment:

```cpp
template <typename T>
struct complex {
    // Internal storage with proper alignment
    typename detail::complex_storage<T, sizeof(T) * 2>::type data;
    
    // Value type typedef
    typedef T value_type;
    
    // Constructors, operators, and methods...
};
```

Sources: [thrust/complex.h:153-460](), [thrust/complex.h:71-140]()

## Constructors and Operators

### Constructors

The complex class provides several constructors for different initialization scenarios:

| Constructor | Description |
|-------------|-------------|
| `complex()` | Default constructor, initializes to (0,0) |
| `complex(const T& re)` | Scalar constructor, initializes to (re,0) |
| `complex(const T& re, const T& im)` | Component constructor |
| `complex(const complex<T>&)` | Copy constructor |
| `complex(const complex<U>&)` | Converting copy constructor |
| `complex(const std::complex<T>&)` | Conversion from std::complex |

Sources: [thrust/complex.h:164-235](), [thrust/detail/complex/complex.inl:29-127]()

### Arithmetic Operators

The complex class provides the standard arithmetic operators:

| Operator | Description |
|----------|-------------|
| `+`, `-`, `*`, `/` | Binary arithmetic operators |
| `+=`, `-=`, `*=`, `/=` | Compound assignment operators |
| Unary `+`, `-` | Unary arithmetic operators |

These operators work with complex-complex, complex-scalar, and scalar-complex combinations.

Sources: [thrust/complex.h:297-696](), [thrust/detail/complex/complex.inl:184-256](), [thrust/detail/complex/arithmetic.h:30-178]()

### Comparison Operators

Equality operators that work with complex-complex, complex-scalar, and scalar-complex combinations:

```cpp
// Compare two complex numbers
bool operator==(const complex<T0>& x, const complex<T1>& y);
bool operator!=(const complex<T0>& x, const complex<T1>& y);

// Compare complex with scalar
bool operator==(const complex<T0>& x, const T1& y);
bool operator!=(const complex<T0>& x, const T1& y);

// Compare scalar with complex
bool operator==(const T0& x, const complex<T1>& y);
bool operator!=(const T0& x, const complex<T1>& y);
```

Sources: [thrust/complex.h:939-1032](), [thrust/detail/complex/complex.inl:260-330]()

## Basic Complex Functions

The library provides the standard set of complex number functions:

| Function | Description |
|----------|-------------|
| `abs(z)` | Returns the magnitude (absolute value) of `z` |
| `arg(z)` | Returns the phase angle (argument) of `z` in radians |
| `norm(z)` | Returns the squared magnitude of `z` |
| `conj(z)` | Returns the complex conjugate of `z` |
| `polar(m, theta)` | Returns a complex with magnitude `m` and phase `theta` |
| `proj(z)` | Returns the projection of `z` onto the Riemann sphere |

Sources: [thrust/complex.h:464-516](), [thrust/detail/complex/arithmetic.h:180-301](), [thrust/detail/complex/cproj.h:29-70]()

```mermaid
graph LR
    Z["complex<T> z"] --> |"abs(z)"| A["Magnitude (scalar)"]
    Z --> |"arg(z)"| B["Phase angle (scalar)"]
    Z --> |"norm(z)"| C["Squared magnitude (scalar)"]
    Z --> |"conj(z)"| D["Complex conjugate"]
    Z --> |"proj(z)"| E["Riemann projection"]
    
    F["Magnitude m, angle theta"] --> |"polar(m,theta)"| G["complex<T>"]
```

Sources: [thrust/complex.h:464-516]()

## Mathematical Functions

The library provides a comprehensive set of mathematical functions for complex numbers, roughly categorized as follows:

### Exponential and Power Functions

| Function | Description |
|----------|-------------|
| `exp(z)` | Complex exponential function |
| `log(z)` | Complex natural logarithm |
| `log10(z)` | Complex base-10 logarithm |
| `pow(x,y)` | Complex power function |
| `sqrt(z)` | Complex square root |

Sources: [thrust/complex.h:700-775](), [thrust/detail/complex/cexp.h](), [thrust/detail/complex/clog.h](), [thrust/detail/complex/csqrt.h](), [thrust/detail/complex/cpow.h]()

### Trigonometric Functions

| Function | Description |
|----------|-------------|
| `sin(z)` | Complex sine |
| `cos(z)` | Complex cosine |
| `tan(z)` | Complex tangent |
| `asin(z)` | Complex arc sine |
| `acos(z)` | Complex arc cosine |
| `atan(z)` | Complex arc tangent |

Sources: [thrust/complex.h:778-867](), [thrust/detail/complex/csinh.h:167-170](), [thrust/detail/complex/ccosh.h:175-178](), [thrust/detail/complex/ctanh.h:164-168](), [thrust/detail/complex/catrig.h:350-356]()

### Hyperbolic Functions

| Function | Description |
|----------|-------------|
| `sinh(z)` | Complex hyperbolic sine |
| `cosh(z)` | Complex hyperbolic cosine |
| `tanh(z)` | Complex hyperbolic tangent |
| `asinh(z)` | Complex inverse hyperbolic sine |
| `acosh(z)` | Complex inverse hyperbolic cosine |
| `atanh(z)` | Complex inverse hyperbolic tangent |

Sources: [thrust/complex.h:806-904](), [thrust/detail/complex/csinh.h:186-204](), [thrust/detail/complex/ccosh.h:195-213](), [thrust/detail/complex/ctanh.h:184-200](), [thrust/detail/complex/catrig.h:723-742]()

```mermaid
graph TD
    A["Mathematical Functions"] --> B["Exponential Functions"]
    A --> C["Trigonometric Functions"]
    A --> D["Hyperbolic Functions"]
    
    B --> B1["exp(z)"]
    B --> B2["log(z)"]
    B --> B3["log10(z)"]
    B --> B4["pow(x,y)"]
    B --> B5["sqrt(z)"]
    
    C --> C1["sin(z), cos(z), tan(z)"]
    C --> C2["asin(z), acos(z), atan(z)"]
    
    D --> D1["sinh(z), cosh(z), tanh(z)"]
    D --> D2["asinh(z), acosh(z), atanh(z)"]
```

Sources: [thrust/complex.h:700-904]()

### Implementation Details

The implementation provides generic template versions of the functions that work with any type `T`, but also includes specialized optimized versions for `float` and `double`. These optimized versions are often adapted from FreeBSD's msun library.

```cpp
// Generic implementation
template <typename ValueType>
__host__ __device__
inline complex<ValueType> exp(const complex<ValueType>& z) {
    return polar(std::exp(z.real()), z.imag());
}

// Specialized implementation for double
template <>
__host__ __device__
inline complex<double> exp(const complex<double>& z) {
    return detail::complex::cexp(z);
}

// Specialized implementation for float
template <>
__host__ __device__
inline complex<float> exp(const complex<float>& z) {
    return detail::complex::cexpf(z);
}
```

Sources: [thrust/detail/complex/cexp.h:173-183](), [thrust/detail/complex/cexpf.h:157-163]()

## Handling Special Values

The complex number implementation carefully handles special values like NaN and infinity, ensuring consistent behavior across all functions:

```mermaid
graph LR
    A["Special Values"] --> B["NaN Handling"]
    A --> C["Infinity Handling"]
    A --> D["Precision Issues"]
    
    B --> B1["NaN propagation"]
    B --> B2["NaN + finite"]
    B --> B3["NaN + infinity"]
    
    C --> C1["infinity + finite"]
    C --> C2["infinity + infinity"]
    C --> C3["infinity + NaN"]
    
    D --> D1["Underflow avoidance"]
    D --> D2["Overflow avoidance"]
    D --> D3["Precision maintenance"]
```

Sources: [thrust/detail/complex/catrig.h:300-325](), [thrust/detail/complex/csqrt.h:78-97](), [thrust/detail/complex/cexp.h:130-148]()

## Stream Input/Output

The library provides stream operators for input and output of complex numbers:

```cpp
// Output stream operator for complex<T>
template <typename T, typename CharT, typename Traits>
std::basic_ostream<CharT, Traits>& 
operator<<(std::basic_ostream<CharT, Traits>& os, const complex<T>& z);

// Input stream operator for complex<T>
template <typename T, typename CharT, typename Traits>
std::basic_istream<CharT, Traits>& 
operator>>(std::basic_istream<CharT, Traits>& is, complex<T>& z);
```

The output format is `(real,imag)`, and the input recognizes the formats:
- `real`
- `(real)`
- `(real,imag)`

Sources: [thrust/complex.h:909-934](), [thrust/detail/complex/stream.h:25-72]()

## Interoperability with std::complex

Thrust's complex template is designed to be interoperable with `std::complex`, providing:

1. Constructors and assignment operators from `std::complex`
2. Conversion operators to `std::complex`
3. Comparison operators between `thrust::complex` and `std::complex`

```cpp
// Conversion from std::complex<T>
template <typename T>
complex<T>::complex(const std::complex<T>& z);

// Conversion to std::complex<T>
template <typename T>
complex<T>::operator std::complex<T>() const;

// Comparison with std::complex
template <typename T0, typename T1>
bool operator==(const complex<T0>& x, const std::complex<T1>& y);
```

Sources: [thrust/complex.h:223-235](), [thrust/complex.h:454-456](), [thrust/complex.h:954-964]()

## CUDA Compatibility

A key feature of `thrust::complex` is its compatibility with CUDA's programming model. Functions are decorated with `__host__ __device__` specifiers to indicate they can be called from either host (CPU) or device (GPU) code.

```cpp
template <typename T>
__host__ __device__
inline complex<T> abs(const complex<T>& z) {
    return hypot(z.real(), z.imag());
}
```

This distinguishes it from `std::complex`, which is host-only, making `thrust::complex` the appropriate choice for CUDA applications that need complex number support.

Sources: [thrust/complex.h:170-447](), [thrust/complex.h:469-775]()

## Conclusion

The `thrust::complex<T>` template provides a comprehensive complex number implementation for CUDA applications. It offers all the functionality of `std::complex` while being compatible with both host and device code. The implementation includes carefully optimized versions for float and double types with proper handling of special cases.

For numeric types and metaprogramming facilities to support complex numbers, see [Type Traits and Metaprogramming](#4.1).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [ci/axis/cpu.yml](ci/axis/cpu.yml)
- [ci/axis/gpu.yml](ci/axis/gpu.yml)
- [ci/common/build.bash](ci/common/build.bash)
- [ci/common/determine_build_parallelism.bash](ci/common/determine_build_parallelism.bash)
- [ci/common/memmon.py](ci/common/memmon.py)
- [ci/common/memmon_config/procps/toprc](ci/common/memmon_config/procps/toprc)
- [ci/cpu/build.bash](ci/cpu/build.bash)
- [ci/gpu/build.bash](ci/gpu/build.bash)
- [ci/local/build.bash](ci/local/build.bash)
- [cmake/AppendOptionIfAvailable.cmake](cmake/AppendOptionIfAvailable.cmake)
- [cmake/DetectSupportedStandards.cmake](cmake/DetectSupportedStandards.cmake)
- [cmake/PrintCTestRunTimes.cmake](cmake/PrintCTestRunTimes.cmake)
- [cmake/PrintNinjaBuildTimes.cmake](cmake/PrintNinjaBuildTimes.cmake)
- [cmake/ThrustBuildCompilerTargets.cmake](cmake/ThrustBuildCompilerTargets.cmake)
- [cmake/ThrustBuildTargetList.cmake](cmake/ThrustBuildTargetList.cmake)
- [cmake/ThrustCompilerHacks.cmake](cmake/ThrustCompilerHacks.cmake)
- [cmake/ThrustCudaConfig.cmake](cmake/ThrustCudaConfig.cmake)
- [cmake/ThrustFindThrust.cmake](cmake/ThrustFindThrust.cmake)
- [cmake/ThrustMultiConfig.cmake](cmake/ThrustMultiConfig.cmake)
- [cmake/detect_compute_archs.cu](cmake/detect_compute_archs.cu)
- [generate_mk.py](generate_mk.py)
- [internal/benchmark/bench.mk](internal/benchmark/bench.mk)
- [internal/build/common_build.mk](internal/build/common_build.mk)
- [internal/build/common_compiler.mk](internal/build/common_compiler.mk)
- [internal/build/common_detect.mk](internal/build/common_detect.mk)
- [internal/build/generic_example.mk](internal/build/generic_example.mk)
- [internal/build/generic_test.mk](internal/build/generic_test.mk)
- [internal/build/testframework.mk](internal/build/testframework.mk)
- [internal/build/warningstester.mk](internal/build/warningstester.mk)
- [testing/async_reduce.cmake](testing/async_reduce.cmake)
- [testing/cuda/CMakeLists.txt](testing/cuda/CMakeLists.txt)
- [testing/unittest_static_assert.cmake](testing/unittest_static_assert.cmake)
- [thrust/cmake/FindTBB.cmake](thrust/cmake/FindTBB.cmake)
- [thrust/detail/config/deprecated.h](thrust/detail/config/deprecated.h)
- [thrust/detail/dependencies_aware_execution_policy.h](thrust/detail/dependencies_aware_execution_policy.h)

</details>



The Thrust build system is designed to support compiling the Thrust library across multiple backends (CUDA, CPP, OpenMP, TBB), C++ dialects (11, 14, 17, 20), and platforms. This page describes the three main components of the build system: CMake, Makefile, and CI scripts, and explains how they work together to build and test Thrust.

For information about installation, see the project's README file. For details about the testing framework, see [Testing Framework](#6).

## Overview

Thrust's build infrastructure consists of three main components:

```mermaid
graph TD
    subgraph "Thrust Build System"
        A["CMake Build System"] 
        B["Makefile Build System"]
        C["CI Build System"]
    end
    
    A --> D["Multi-Config Support"]
    A --> E["Target Generation"]
    A --> F["CUDA Configuration"]
    
    B --> G["Project Generation"]
    B --> H["Common Build Utilities"]
    
    C --> I["Build Scripts"]
    C --> J["Coverage Plans"]
    C --> K["Memory Monitoring"]
    
    style A stroke-width:2px
    style B stroke-width:1px
    style C stroke-width:2px
```

1. **CMake Build System** - The primary modern build system, providing a flexible way to build Thrust libraries, tests, examples, and benchmarks.
2. **Makefile Build System** - A legacy build system maintained for compatibility with existing workflows.
3. **CI Build System** - Scripts used for automated testing in continuous integration pipelines.

Sources: [CMakeLists.txt](), [Makefile](), [ci/common/build.bash]()

## CMake Build System

### Project Configuration

The top-level CMakeLists.txt defines the project and provides various configuration options:

```mermaid
graph TD
    subgraph "CMake Configuration Options"
        A["THRUST_ENABLE_HEADER_TESTING"] --> A1["Test that all public headers compile"]
        B["THRUST_ENABLE_TESTING"] --> B1["Build Thrust testing suite"]
        C["THRUST_ENABLE_EXAMPLES"] --> C1["Build Thrust examples"]
        D["THRUST_ENABLE_BENCHMARKS"] --> D1["Build Thrust runtime benchmarks"]
        E["THRUST_INCLUDE_CUB_CMAKE"] --> E1["Build CUB tests and examples (requires CUDA)"]
        F["THRUST_ENABLE_INSTALL_RULES"] --> F1["Enable installation of Thrust"]
    end
```

Key options include:

- `THRUST_ENABLE_HEADER_TESTING` - Test that all public headers compile (default: ON)
- `THRUST_ENABLE_TESTING` - Build Thrust testing suite (default: ON)
- `THRUST_ENABLE_EXAMPLES` - Build Thrust examples (default: ON)
- `THRUST_ENABLE_BENCHMARKS` - Build Thrust runtime benchmarks (default: OFF)
- `THRUST_INCLUDE_CUB_CMAKE` - Build CUB tests and examples (default: OFF)

The CMake build system first determines whether Thrust is the top-level project or a subproject:

```cmake
if ("${CMAKE_SOURCE_DIR}" STREQUAL "${CMAKE_CURRENT_LIST_DIR}")
  set(THRUST_TOPLEVEL_PROJECT ON)
else()
  set(THRUST_TOPLEVEL_PROJECT OFF)
endif()
```

This affects the default behavior of some options, such as whether to install Thrust:

```cmake
option(THRUST_ENABLE_INSTALL_RULES "Enable installation of Thrust" ${THRUST_TOPLEVEL_PROJECT})
```

Sources: [CMakeLists.txt:1-86]()

### Multi-Configuration Support

Thrust supports building multiple configurations simultaneously, controlled by the `THRUST_ENABLE_MULTICONFIG` option:

```mermaid
graph TD
    subgraph "Multi-Configuration System"
        A["Host Systems"] --> A1["CPP"]
        A --> A2["TBB"]
        A --> A3["OMP"]
        
        B["Device Systems"] --> B1["CUDA"]
        B --> B2["CPP"]
        B --> B3["TBB"]
        B --> B4["OMP"]
        
        C["C++ Dialects"] --> C1["C++11"]
        C --> C2["C++14"]
        C --> C3["C++17"]
        C --> C4["C++20"]
        
        D["Workload Types"] --> D1["SMALL (3 configs)"]
        D --> D2["MEDIUM (6 configs)"]
        D --> D3["LARGE (8 configs)"]
        D --> D4["FULL (12 configs)"]
    end
```

When multi-configuration is enabled, you can specify:

1. **Host Systems** - The systems that control execution
   ```cmake
   option(THRUST_MULTICONFIG_ENABLE_SYSTEM_CPP "Generate build configurations that use CPP." ON)
   option(THRUST_MULTICONFIG_ENABLE_SYSTEM_TBB "Generate build configurations that use TBB." OFF)
   option(THRUST_MULTICONFIG_ENABLE_SYSTEM_OMP "Generate build configurations that use OpenMP." OFF)
   ```

2. **Device Systems** - The systems that execute code
   ```cmake
   option(THRUST_MULTICONFIG_ENABLE_SYSTEM_CUDA "Generate build configurations that use CUDA." ON)
   ```

3. **C++ Dialects** - The C++ standards to use
   ```cmake
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_ALL "Generate build configurations for all C++ standards supported by the configured compilers." OFF)
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_LATEST "Generate a single build configuration for the most recent C++ standard supported by the configured compilers." OFF)
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_CPP11 "Generate C++11 build configurations." OFF)
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_CPP14 "Generate C++14 build configurations." ON)
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_CPP17 "Generate C++17 build configurations." OFF)
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_CPP20 "Generate C++20 build configurations." OFF)
   ```

4. **Workload Type** - Controls how many host/device combinations are built
   ```cmake
   set(THRUST_MULTICONFIG_WORKLOAD SMALL CACHE STRING
     "Limit host/device configs: SMALL (up to 3 h/d combos per dialect), MEDIUM(6), LARGE(8), FULL(12)"
   )
   ```

Sources: [cmake/ThrustMultiConfig.cmake:1-129]()

### Target Generation

Targets are generated for each enabled configuration using the `thrust_build_target_list()` function defined in `cmake/ThrustBuildTargetList.cmake`. This function:

1. Initializes the `THRUST_TARGETS` list
2. For each valid combination of host system, device system, and C++ dialect:
   - Creates a target with the name format `thrust.<host>.<device>.cpp<dialect>`
   - Sets properties on the target to record its configuration
   - Adds the target to the `THRUST_TARGETS` list

```mermaid
graph TD
    A["thrust_build_target_list()"] --> B["Initialize THRUST_TARGETS list"]
    
    B --> C["Check if THRUST_ENABLE_MULTICONFIG is enabled"]
    
    C --"Yes"--> D["_thrust_build_target_list_multiconfig()"]
    D --> D1["For each Host System"]
    D1 --> D2["For each Device System"]
    D2 --> D3["For each C++ Dialect"]
    D3 --> D4["Check if configuration is valid"]
    D4 --> D5["Create target: thrust.host.device.cppdialect"]
    D5 --> D6["Add target to THRUST_TARGETS list"]
    
    C --"No"--> E["_thrust_build_target_list_singleconfig()"]
    E --> E1["Create single target: thrust"]
    E1 --> E2["Add target to THRUST_TARGETS list"]
```

For example, with CPP host, CUDA device, and C++14, the following target would be created:
```
thrust.cpp.cuda.cpp14
```

Sources: [cmake/ThrustBuildTargetList.cmake:1-339]()

### CUDA Configuration

CUDA-specific configuration is handled in `cmake/ThrustCudaConfig.cmake`, which:

1. Enables CUDA as a language
2. Defines known compute architectures (SM versions)
3. Splits CUDA flags into base flags and flags for Relocatable Device Code (RDC) and non-RDC builds
4. Auto-detects compute architectures on the current system if requested
5. Sets up compiler-specific CUDA flags

```mermaid
graph TD
    A["ThrustCudaConfig.cmake"] --> B["Enable CUDA language"]
    B --> C["Define known compute architectures (SM versions)"]
    C --> D["Split CUDA flags for RDC and non-RDC builds"]
    
    D --> E["Auto-detect compute architectures if requested"]
    E --> F["Enable/disable specific compute architectures"]
    
    F --> G["Configure RDC options for tests and examples"]
    G --> H["Set final CUDA flags"]
```

For each compute architecture, an option is added to enable or disable it:

```cmake
option(THRUST_ENABLE_COMPUTE_50 "Enable code generation for sm_50" ON)
option(THRUST_ENABLE_COMPUTE_60 "Enable code generation for sm_60" ON)
# ...
```

Options are also provided to control RDC (Relocatable Device Code) usage:

```cmake
option(THRUST_ENABLE_TESTS_WITH_RDC
  "Build all Thrust tests with RDC; tests that require RDC are not affected by this option."
  ${option_init}
)
```

Sources: [cmake/ThrustCudaConfig.cmake:1-200]()

### Compiler Configuration

Compiler-specific configuration is handled in `cmake/ThrustBuildCompilerTargets.cmake`, which:

1. Creates compiler interface targets with appropriate compiler flags
2. Sets up warning flags and options for different compilers
3. Configures dialect-specific compiler options

```cmake
function(thrust_build_compiler_targets)
  # ... Set up compiler flags based on compiler ID ...
  
  add_library(thrust.compiler_interface INTERFACE)
  # ... Add compiler flags to the interface target ...
  
  add_library(thrust.promote_cudafe_warnings INTERFACE)
  # ... Add CUDA-specific warning flags ...
  
  add_library(thrust.silence_unreachable_code_warnings INTERFACE)
  # ... Add flags to silence unreachable code warnings ...
  
  add_library(thrust.compiler_interface_cpp11 INTERFACE)
  add_library(thrust.compiler_interface_cpp14 INTERFACE)
  # ... Add dialect-specific compiler flags ...
endfunction()
```

Sources: [cmake/ThrustBuildCompilerTargets.cmake:1-191]()

## Makefile Build System

### Overview

The Makefile-based build system is an alternative to the CMake system, primarily used for compatibility with existing build systems and workflows.

```mermaid
graph TD
    A["Top-level Makefile"] --> B["generate_mk.py"]
    B --> C["Generate individual makefiles"]
    C --> C1["Test makefiles (*.mk)"]
    C --> C2["Example makefiles (*.mk)"]
    C --> C3["testing.mk/examples.mk/dependencies.mk"]
    
    A --> D["Common Build Utilities"]
    D --> D1["common_build.mk"]
    D --> D2["common_compiler.mk"]
    D --> D3["common_detect.mk"]
    
    C1 --> E["generic_test.mk"]
    C2 --> F["generic_example.mk"]
    
    E --> G["common_build.mk"]
    F --> G
```

The top-level `Makefile` defines the project and sets up various options:

```makefile
# Force C++11 mode. NVCC will ignore it if the host compiler doesn't support it.
export CXX_STD := c++11

export CCCL_ENABLE_DEPRECATIONS := 1

export VERBOSE := 1
```

It also sets up environment variables to control what gets built:

```makefile
# Use these environment variables to control what gets built:
#
#   TEST_ALL
#   TEST_UNITTESTS
#   TEST_EXAMPLES
#   TEST_BENCH
#   TEST_OTHER
```

Sources: [Makefile:1-160]()

### Project Generation

The Makefile system uses `generate_mk.py` to generate build files for tests and examples. This script:

1. Scans through unit tests and examples in the Thrust source directory
2. Generates a makefile for each test and example
3. Also generates `testing.mk`, `examples.mk`, and `dependencies.mk`

```python
def generate_test_mk(mk_path, test_path, group, TEST_DIR):
    print('Generating makefiles in "'+mk_path+'" for tests in "'+test_path+'"')
    src_cu  = Glob("*.cu",  test_path, ".*testframework.cu$")
    src_cxx = Glob("*.cpp", test_path)
    src_cu.sort();
    src_cxx.sort();
    src_all = src_cu + src_cxx;
    tests_all = []
    dependencies_all = []
    for s in src_all:
        fn = os.path.splitext(os.path.basename(s));
        t = "thrust."+group+"."+fn[0]
        e = fn[1]
        mkfile = test_template % {"TEST_SRC" : s,  "TEST_NAME" : t}
        f = open(os.path.join(mk_path,t+".mk"), 'w')
        f.write(mkfile)
        f.close()
        tests_all.append(os.path.join(mk_path,t))
        dependencies_all.append(t+": testframework")
    return [tests_all, dependencies_all]
```

Sources: [generate_mk.py:1-146]()

### Common Build Utilities

Common build configurations are defined in:
- `internal/build/common_build.mk` - Common build rules
- `internal/build/common_compiler.mk` - Compiler-specific flags
- `internal/build/common_detect.mk` - Platform detection

These files handle compiler detection, flag configuration, and platform-specific settings.

Sources: [internal/build/common_build.mk:1-89](), [internal/build/common_compiler.mk:1-160](), [internal/build/common_detect.mk:1-15]()

## CI Build System

### Overview

The CI build system consists of scripts that are used in automated testing pipelines:

```mermaid
graph TD
    A["ci/common/build.bash"] --> B["Configure Build Environment"]
    B --> C["Determine Build Parallelism (determine_build_parallelism.bash)"]
    C --> D["Configure CMake"]
    D --> E["Start Memory Monitoring (memmon.py)"]
    E --> F["Build Code"]
    F --> G["Stop Memory Monitoring"]
    G --> H["Run Tests"]
    H --> I["Check Memory Monitoring Results"]
    I --> J["Report Build/Test Results"]
    
    K["Coverage Plan (Exhaustive/Thorough/Minimal)"] --> D
    L["Build Type (CPU/GPU)"] --> D
    M["Compiler Type (gcc, clang, nvcxx)"] --> D
```

The main build script is `ci/common/build.bash`, which:

1. Configures the build environment
2. Determines build parallelism
3. Configures CMake with appropriate flags
4. Builds the code
5. Runs the tests
6. Reports results

```bash
source ${WORKSPACE}/ci/common/determine_build_parallelism.bash ${DETERMINE_PARALLELISM_FLAGS}
echo_and_run_timed "Configure" cmake .. --log-level=VERBOSE ${CMAKE_FLAGS}
echo_and_run_timed "Build" cmake --build . ${CMAKE_BUILD_FLAGS} -j ${PARALLEL_LEVEL}
echo_and_run_timed "Test" ctest ${CTEST_FLAGS}
```

Sources: [ci/common/build.bash:1-439]()

### Coverage Plans

The CI system supports different coverage plans which control how many configurations are built and tested:

- **Exhaustive** - Builds and tests all configurations
- **Thorough** - Builds and tests a subset of configurations
- **Minimal** - Builds and tests a minimal set of configurations

```bash
case "${COVERAGE_PLAN}" in
  Exhaustive)
    append CMAKE_FLAGS "-DTHRUST_ENABLE_MULTICONFIG=ON"
    append CMAKE_FLAGS "-DTHRUST_IGNORE_DEPRECATED_CPP_11=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_ENABLE_DIALECT_ALL=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_ENABLE_SYSTEM_CPP=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_ENABLE_SYSTEM_TBB=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_ENABLE_SYSTEM_OMP=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_ENABLE_SYSTEM_CUDA=ON"
    append CMAKE_FLAGS "-DTHRUST_INCLUDE_CUB_CMAKE=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_WORKLOAD=LARGE"
    ;;
  # ... other plans ...
esac
```

The coverage plan is determined automatically based on the build type and mode:

```bash
if [[ -z "${COVERAGE_PLAN}" ]]; then
  if [[ "${CXX_TYPE}" == "nvcxx" ]]; then
    COVERAGE_PLAN="Minimal"
  elif [[ "${BUILD_TYPE}" == "cpu" ]] && [[ "${BUILD_MODE}" == "branch" ]]; then
    COVERAGE_PLAN="Exhaustive"
  elif [[ "${BUILD_TYPE}" == "cpu" ]]; then
    COVERAGE_PLAN="Thorough"
  elif [[ "${BUILD_TYPE}" == "gpu" ]]; then
    COVERAGE_PLAN="Minimal"
  fi
fi
```

Sources: [ci/common/build.bash:178-251]()

### Memory Monitoring

The CI system monitors memory usage during the build using `memmon.py` to ensure that no build step exceeds a specified memory threshold:

```bash
# Monitor memory usage. Thresholds in GiB:
python3 ${WORKSPACE}/ci/common/memmon.py \
  --log-threshold 0.0 \
  --fail-threshold ${MIN_MEMORY_PER_THREAD} \
  --log-file ${MEMMON_LOG} \
  &
memmon_pid=$!
```

The script monitors memory usage of all processes and logs if any exceeds the threshold:

```python
if mem >= args.fail_threshold:
    # Print a notice immediately -- this helps identify the failures
    # as they happen, since `com` may not provide enough info.
    print("memmon.py failure: Build step exceed memory threshold:\n"
          "  - Threshold: %3.1f GiB\n"
          "  - Usage:     %3.1f GiB\n"
          "  - Command:   %s" % (args.fail_threshold, mem, com))
```

Sources: [ci/common/memmon.py:1-111]()

### Build Parallelism Detection

The CI system detects available build parallelism using `determine_build_parallelism.bash`, which:

1. Detects the number of logical and physical CPUs
2. Determines the total available memory
3. Calculates the maximum number of build threads based on CPU and memory constraints
4. Sets the `PARALLEL_LEVEL` environment variable

```bash
export CPU_BOUND_THREADS=$(awk "BEGIN { printf \"%.04g\", int(${PHYSICAL_CPUS} * ${MAX_THREADS_PER_CORE}) }")
export MEM_BOUND_THREADS=$(awk "BEGIN { printf \"%.04g\", int(${TOTAL_MEM} / ${MIN_MEMORY_PER_THREAD}) }")

if [[ -z "${PARALLEL_LEVEL}" ]]; then
  # Pick the smaller of the two as the default.
  if [[ "${MEM_BOUND_THREADS}" -lt "${CPU_BOUND_THREADS}" ]]; then
    export PARALLEL_LEVEL=${MEM_BOUND_THREADS}
  else
    export PARALLEL_LEVEL=${CPU_BOUND_THREADS}
  fi
fi
```

Sources: [ci/common/determine_build_parallelism.bash:1-119]()

## Using the Build System

### Building with CMake

To build Thrust using CMake:

```bash
mkdir build && cd build
cmake ..
cmake --build .
```

To run tests:

```bash
ctest
```

To build with specific options:

```bash
cmake .. -DTHRUST_ENABLE_MULTICONFIG=ON -DTHRUST_MULTICONFIG_WORKLOAD=SMALL
cmake --build .
```

### Building with Makefile

To build Thrust using the Makefile system:

```bash
make
```

To build specific components:

```bash
make TEST_UNITTESTS=1 TEST_EXAMPLES=1
```

### Building Locally with CI Scripts

To build Thrust locally using the CI scripts:

```bash
./ci/local/build.bash
```

You can specify build options:

```bash
./ci/local/build.bash --coverage-plan Thorough --cmake-build-type Release
```

## Continuous Integration

Thrust uses GitHub Actions for continuous integration testing. The CI configuration is defined in YAML files in the `ci/axis` directory:

- `ci/axis/cpu.yml` - Configuration for CPU-only builds
- `ci/axis/gpu.yml` - Configuration for GPU builds

These files define the testing matrix, specifying combinations of:
- SDK type and version
- Operating system type and version
- Compiler type and version

```yaml
SDK_TYPE:
  - cuda

SDK_VER:
  - 11.7.0-devel

OS_TYPE:
  - ubuntu

OS_VER:
  - 20.04

CXX_TYPE:
  - gcc

CXX_VER:
  - 9
```

The CI system builds and tests Thrust using the `ci/cpu/build.bash` and `ci/gpu/build.bash` scripts, which are thin wrappers around `ci/common/build.bash`.

Sources: [ci/axis/cpu.yml:1-62](), [ci/axis/gpu.yml:1-23](), [ci/cpu/build.bash:1-15](), [ci/gpu/build.bash:1-15]()

## Summary

The Thrust build system is a comprehensive and flexible system that supports multiple backends, dialects, and platforms. It provides both CMake and Makefile-based build systems, as well as CI scripts for automated testing. The system is designed to be extensible and configurable, allowing for easy addition of new backends and dialects.

Main components:
- CMake Build System - Primary modern build system
- Makefile Build System - Legacy build system for compatibility
- CI Build System - Scripts for automated testing

Key features:
- Multi-configuration support (host systems, device systems, C++ dialects)
- CUDA configuration (compute architectures, RDC support)
- Memory monitoring during builds
- Flexible coverage plans for CI testing

Sources: [CMakeLists.txt](), [Makefile](), [ci/common/build.bash]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/AppendOptionIfAvailable.cmake](cmake/AppendOptionIfAvailable.cmake)
- [cmake/DetectSupportedStandards.cmake](cmake/DetectSupportedStandards.cmake)
- [cmake/PrintNinjaBuildTimes.cmake](cmake/PrintNinjaBuildTimes.cmake)
- [cmake/ThrustBuildCompilerTargets.cmake](cmake/ThrustBuildCompilerTargets.cmake)
- [cmake/ThrustBuildTargetList.cmake](cmake/ThrustBuildTargetList.cmake)
- [cmake/ThrustCompilerHacks.cmake](cmake/ThrustCompilerHacks.cmake)
- [cmake/ThrustCudaConfig.cmake](cmake/ThrustCudaConfig.cmake)
- [cmake/ThrustFindThrust.cmake](cmake/ThrustFindThrust.cmake)
- [cmake/ThrustMultiConfig.cmake](cmake/ThrustMultiConfig.cmake)
- [testing/async_reduce.cmake](testing/async_reduce.cmake)
- [testing/cuda/CMakeLists.txt](testing/cuda/CMakeLists.txt)
- [testing/unittest_static_assert.cmake](testing/unittest_static_assert.cmake)
- [thrust/detail/config/deprecated.h](thrust/detail/config/deprecated.h)

</details>



This document describes the CMake configuration system used to build the Thrust library. It explains how to configure Thrust using CMake, the available options, and the internal architecture of the build system. For information about the Makefile build system, see [Makefile System](#5.2), and for Continuous Integration details, see [Continuous Integration](#5.3).

## Overview

Thrust's CMake system provides a flexible configuration mechanism that supports:

1. Building Thrust as a top-level project or including it as a dependency
2. Building for multiple host/device system combinations (CPP, CUDA, OpenMP, TBB)
3. Supporting different C++ dialect versions (11, 14, 17, 20)
4. Configuring CUDA-specific options like compute architectures
5. Applying appropriate compiler flags for different compiler vendors

```mermaid
graph TD
    subgraph "Thrust CMake System"
        A["CMakeLists.txt"] --> B["ThrustMultiConfig"]
        A --> C["ThrustBuildTargetList"]
        A --> D["ThrustCudaConfig"]
        A --> E["ThrustBuildCompilerTargets"]
        A --> F["ThrustHeaderTesting"]
        B --> C
        D --> C
    end

    subgraph "Outputs"
        G["THRUST_TARGETS"] 
        H["Build Configuration"]
        I["Test Configuration"]
    end

    C --> G
    A --> H
    A --> I
```

Sources: [CMakeLists.txt:1-155](), [cmake/ThrustMultiConfig.cmake:1-130](), [cmake/ThrustBuildTargetList.cmake:1-340](), [cmake/ThrustCudaConfig.cmake:1-201]()

## Basic Usage

### Requirements

- CMake 3.15 minimum for including Thrust as a subdirectory
- CMake 3.17 minimum for building Thrust's standalone tests/examples
- CMake 3.18.3 minimum for C++17 + CUDA support

### Basic Configuration Options

These options control which components of Thrust are built:

| Option | Description | Default |
|--------|-------------|---------|
| `THRUST_ENABLE_HEADER_TESTING` | Test that all public headers compile | ON |
| `THRUST_ENABLE_TESTING` | Build Thrust testing suite | ON |
| `THRUST_ENABLE_EXAMPLES` | Build Thrust examples | ON |
| `THRUST_ENABLE_BENCHMARKS` | Build Thrust runtime benchmarks | OFF |
| `THRUST_INCLUDE_CUB_CMAKE` | Build CUB tests and examples (Requires CUDA) | OFF |
| `THRUST_ENABLE_INSTALL_RULES` | Enable installation of Thrust | AUTO |

Example of configuring Thrust with CMake:

```bash
cmake -DTHRUST_ENABLE_TESTING=ON -DTHRUST_ENABLE_EXAMPLES=ON ..
```

Sources: [CMakeLists.txt:1-86]()

## Top-level vs Subdirectory Usage

Thrust can be used in two ways:

1. **Top-level project**: When Thrust is built as a standalone project
2. **Subdirectory**: When Thrust is included in another project via `add_subdirectory()`

The build system automatically detects which mode is being used:

```mermaid
flowchart TD
    A["CMake Project"] --> B{"Is Thrust the\ntop-level project?"}
    B -->|"Yes"| C["Full Build Configuration\n- Testing\n- Examples\n- Benchmarks"]
    B -->|"No"| D["Subdirectory Mode\n- Only interface targets\n- No testing/examples"]
```

Sources: [CMakeLists.txt:14-61]()

## Multi-Configuration System

One of the key features of Thrust's CMake system is the ability to build multiple configurations simultaneously. This is controlled by the `THRUST_ENABLE_MULTICONFIG` option.

### Configuration Components

Each configuration consists of:

1. **Host System**: The host backend (CPP, OMP, TBB)
2. **Device System**: The device backend (CUDA, CPP, OMP, TBB)
3. **C++ Dialect**: The C++ standard to use (11, 14, 17, 20)

### Enabling Multi-Config

To enable the multi-configuration system:

```bash
cmake -DTHRUST_ENABLE_MULTICONFIG=ON ..
```

### Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `THRUST_MULTICONFIG_ENABLE_SYSTEM_CPP` | Enable CPP system | ON |
| `THRUST_MULTICONFIG_ENABLE_SYSTEM_CUDA` | Enable CUDA system | ON |
| `THRUST_MULTICONFIG_ENABLE_SYSTEM_OMP` | Enable OpenMP system | OFF |
| `THRUST_MULTICONFIG_ENABLE_SYSTEM_TBB` | Enable TBB system | OFF |
| `THRUST_MULTICONFIG_ENABLE_DIALECT_CPP11` | Enable C++11 | OFF |
| `THRUST_MULTICONFIG_ENABLE_DIALECT_CPP14` | Enable C++14 | ON |
| `THRUST_MULTICONFIG_ENABLE_DIALECT_CPP17` | Enable C++17 | OFF |
| `THRUST_MULTICONFIG_ENABLE_DIALECT_CPP20` | Enable C++20 | OFF |
| `THRUST_MULTICONFIG_ENABLE_DIALECT_ALL` | Enable all supported dialects | OFF |
| `THRUST_MULTICONFIG_ENABLE_DIALECT_LATEST` | Enable only latest supported dialect | OFF |

### Workload Configuration

The `THRUST_MULTICONFIG_WORKLOAD` option controls which host/device combinations are enabled:

| Workload | Description | Configurations |
|----------|-------------|----------------|
| SMALL | Minimal coverage | CPP_OMP, CPP_TBB, CPP_CUDA |
| MEDIUM | Cheap extended coverage | SMALL + CPP_CPP, TBB_TBB, OMP_OMP |
| LARGE | Expensive extended coverage | MEDIUM + OMP_CUDA, TBB_CUDA |
| FULL | Complete cross product | LARGE + OMP_CPP, TBB_CPP, OMP_TBB, TBB_OMP |

```mermaid
graph TD
    subgraph "Multi-Config System"
        A["THRUST_ENABLE_MULTICONFIG"] --> B["Host Systems"]
        A --> C["Device Systems"]
        A --> D["C++ Dialects"]
        A --> E["Workload"]
        
        B --> B1["CPP"]
        B --> B2["OMP"]
        B --> B3["TBB"]
        
        C --> C1["CUDA"]
        C --> C2["CPP"]
        C --> C3["OMP"]
        C --> C4["TBB"]
        
        D --> D1["C++11"]
        D --> D2["C++14"]
        D --> D3["C++17"]
        D --> D4["C++20"]
        
        E --> E1["SMALL"]
        E --> E2["MEDIUM"]
        E --> E3["LARGE"]
        E --> E4["FULL"]
    end
    
    F["Target Generation"] --> F1["thrust.cpp.cuda.cpp14"]
    F --> F2["thrust.tbb.cuda.cpp17"]
    F --> F3["thrust.omp.omp.cpp14"]
    F --> F4["..."]
    
    A --> F
```

Sources: [cmake/ThrustMultiConfig.cmake:1-130](), [cmake/ThrustBuildTargetList.cmake:146-291]()

## Thrust Target System

The CMake system generates interface targets for each enabled configuration. These targets are stored in the `THRUST_TARGETS` list.

### Target Naming Convention

Each generated target follows this naming pattern:
```
thrust.<host>.<device>.cpp<dialect>
```

For example: `thrust.cpp.cuda.cpp14` for a configuration using the CPP host system, CUDA device system, and C++14.

### Target Properties

Each target has the following properties:

| Property | Description | Values |
|----------|-------------|--------|
| HOST | Host system | CPP, OMP, TBB |
| DEVICE | Device system | CUDA, CPP, OMP, TBB |
| DIALECT | C++ standard | 11, 14, 17, 20 |
| PREFIX | Unique prefix | e.g., "thrust.cpp.cuda.cpp14" |

### Using Target Properties

You can query these properties using the `thrust_get_target_property` function:

```cmake
thrust_get_target_property(host_system my_target_name HOST)
thrust_get_target_property(device_system my_target_name DEVICE)
thrust_get_target_property(cpp_dialect my_target_name DIALECT)
```

Sources: [cmake/ThrustBuildTargetList.cmake:1-143](), [cmake/ThrustBuildTargetList.cmake:257-291]()

## CUDA Configuration

When CUDA is enabled as a device system, additional configuration options become available.

### Compute Architecture Selection

Thrust allows configuring which CUDA compute architectures (SM versions) to generate code for:

```mermaid
flowchart TD
    A["CUDA Configuration"] --> B{"Auto-detect\nArchitectures?"}
    B -->|"Yes"| C["Detect GPUs in System"]
    B -->|"No"| D["Manual Selection"]
    
    D --> E["THRUST_ENABLE_COMPUTE_XX Options"]
    E --> F["SM 35, 37, 50, 52, etc."]
    
    C --> G["Build for Detected Architectures"]
    
    H["THRUST_CUDA_FLAGS_BASE"]
    I["THRUST_CUDA_FLAGS_RDC"]
    I --> J["Compatible with SM 35, 50, etc."]
    K["THRUST_CUDA_FLAGS_NO_RDC"]
    K --> L["Compatible with All SMs"]
    
    E --> H
    E --> I
    E --> K
    G --> H
    G --> I
    G --> K
```

#### Architecture Selection Options

| Option | Description | Default |
|--------|-------------|---------|
| `THRUST_AUTO_DETECT_COMPUTE_ARCHS` | Automatically detect compute architectures | OFF |
| `THRUST_DISABLE_ARCH_BY_DEFAULT` | Disable all architectures by default | OFF/ON* |
| `THRUST_ENABLE_COMPUTE_XX` | Enable code generation for SM XX | Varies |
| `THRUST_ENABLE_COMPUTE_FUTURE` | Enable future architecture (PTX) | ON |

*ON if using NVC++ compiler

### Relocatable Device Code (RDC)

RDC options control whether device code is linked separately or at compile time:

| Option | Description | Default |
|--------|-------------|---------|
| `THRUST_ENABLE_TESTS_WITH_RDC` | Build tests with RDC | OFF/ON* |
| `THRUST_ENABLE_EXAMPLES_WITH_RDC` | Build examples with RDC | OFF/ON* |

*ON if using NVC++ compiler

Note that some compute architectures (SM 53, 62, 72) do not support RDC and will generate errors if RDC is enabled with these architectures.

Sources: [cmake/ThrustCudaConfig.cmake:1-201]()

## Compiler Configuration

Thrust generates interface targets that handle compiler-specific options and warnings.

### Compiler Interface Targets

| Target | Description |
|--------|-------------|
| `thrust.compiler_interface` | Common compiler flags and definitions |
| `thrust.compiler_interface_cpp11` | C++11-specific compiler options |
| `thrust.compiler_interface_cpp14` | C++14-specific compiler options |
| `thrust.promote_cudafe_warnings` | CUDA-specific warning promotion |
| `thrust.silence_unreachable_code_warnings` | Silences unreachable code warnings |

### Compiler-Specific Options

The build system applies different flags based on the compiler:

1. **MSVC**: `/W4`, `/WX` (in Release mode), and various warning suppressions
2. **GCC/Clang**: `-Werror`, `-Wall`, `-Wextra`, and various warning options
3. **NVC++**: CUDA-specific options like `-cppsuffix=cu`

```mermaid
flowchart TD
    A["Compiler Detection"] --> B{"Which compiler?"}
    B -->|"MSVC"| C["MSVC Options\n/W4, /WX, etc."]
    B -->|"GCC"| D["GCC Options\n-Wall, -Werror, etc."]
    B -->|"Clang"| E["Clang Options\n-Wall, -Werror, etc."]
    B -->|"NVC++"| F["NVC++ Options\n-cppsuffix=cu, etc."]
    B -->|"Intel"| G["Intel Options"]
    
    H["thrust.compiler_interface"] --> C
    H --> D
    H --> E
    H --> F
    H --> G
    
    I["Dialect-Specific Options"] --> J["thrust.compiler_interface_cpp11"]
    I --> K["thrust.compiler_interface_cpp14"]
```

Sources: [cmake/ThrustBuildCompilerTargets.cmake:1-191]()

## Additional Build Options

### General Build Flags

| Option | Description | Default |
|--------|-------------|---------|
| `THRUST_IGNORE_DEPRECATED_CPP_DIALECT` | Don't warn about deprecated C++ standards | OFF |
| `THRUST_IGNORE_DEPRECATED_CPP_11` | Don't warn about deprecated C++11 | OFF |
| `THRUST_IGNORE_DEPRECATED_COMPILER` | Don't warn about deprecated compilers | OFF |
| `THRUST_IGNORE_CUB_VERSION_CHECK` | Don't warn about mismatched CUB versions | OFF |
| `THRUST_IGNORE_DEPRECATED_API` | Don't warn about deprecated Thrust or CUB APIs | OFF |

### Implementation Details

The `thrust_build_target_list()` function is responsible for generating all the Thrust interface targets based on the configuration options. It:

1. Clears the existing target list
2. Sets up generic configuration flags
3. Creates a meta-target for all Thrust targets
4. Calls either `_thrust_build_target_list_multiconfig()` or `_thrust_build_target_list_singleconfig()`
5. Generates the interface targets for each configuration

Sources: [cmake/ThrustBuildTargetList.cmake:304-339]()

## Practical Examples

### Building a Simple Thrust Project

To build a simple project using Thrust:

```cmake
cmake_minimum_required(VERSION 3.15)
project(MyThrustProject)

# Add Thrust as a subdirectory
add_subdirectory(path/to/thrust)

# Create an executable
add_executable(my_app main.cpp)

# Link against Thrust
target_link_libraries(my_app PRIVATE thrust)
```

### Using Multi-Configuration

To build multiple configurations:

```cmake
cmake_minimum_required(VERSION 3.17)
project(MyThrustProject)

# Enable multi-config and configure specific systems/dialects
add_subdirectory(path/to/thrust)
set(THRUST_ENABLE_MULTICONFIG ON)
set(THRUST_MULTICONFIG_ENABLE_SYSTEM_CUDA ON)
set(THRUST_MULTICONFIG_ENABLE_SYSTEM_OMP ON)
set(THRUST_MULTICONFIG_ENABLE_DIALECT_CPP17 ON)

# Create an executable for each thrust target
foreach(thrust_target IN LISTS THRUST_TARGETS)
  thrust_get_target_properties(${thrust_target})
  
  # Build executable only for CUDA device targets
  if(${thrust_target}_DEVICE STREQUAL "CUDA")
    add_executable(my_app_${${thrust_target}_PREFIX} main.cpp)
    target_link_libraries(my_app_${${thrust_target}_PREFIX} PRIVATE ${thrust_target})
  endif()
endforeach()
```

Sources: [CMakeLists.txt:57-61](), [cmake/ThrustBuildTargetList.cmake:116-143]()

## Conclusion

Thrust's CMake configuration system provides a flexible way to build the library for different host/device system combinations and C++ dialects. The multi-configuration system allows building and testing multiple configurations simultaneously, while the target properties system provides a clean way to query and use the configuration information.

For advanced users, the system provides fine-grained control over CUDA compute architectures, compiler flags, and build options. For most users, the default configuration should work well, with only minor adjustments needed for specific use cases.

---

# Page: Makefile System

# Makefile System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [generate_mk.py](generate_mk.py)
- [internal/benchmark/bench.mk](internal/benchmark/bench.mk)
- [internal/build/common_build.mk](internal/build/common_build.mk)
- [internal/build/common_compiler.mk](internal/build/common_compiler.mk)
- [internal/build/common_detect.mk](internal/build/common_detect.mk)
- [internal/build/generic_example.mk](internal/build/generic_example.mk)
- [internal/build/generic_test.mk](internal/build/generic_test.mk)
- [internal/build/testframework.mk](internal/build/testframework.mk)
- [internal/build/warningstester.mk](internal/build/warningstester.mk)
- [thrust/detail/dependencies_aware_execution_policy.h](thrust/detail/dependencies_aware_execution_policy.h)

</details>



## Purpose and Scope

The Makefile system in the Thrust library provides a powerful and flexible build infrastructure for compiling the library, examples, unit tests, and benchmarks. This document describes the architecture of the Makefile system, its key components, their interactions, and how to use them. For information about the CMake configuration, see [CMake Configuration](#5.1), and for details about the continuous integration build system, see [Continuous Integration](#5.3).

## Makefile System Architecture

The Makefile system consists of a top-level Makefile, a Python script for generating makefiles, common build files, and specialized makefiles for specific components.

```mermaid
graph TD
    A["Makefile"] --> B["generate_mk.py"]
    A --> C["common_build.mk"]
    A --> D["testing.mk"]
    A --> E["examples.mk"]
    A --> F["dependencies.mk"]
    
    B --> D
    B --> E
    B --> F
    
    G["common_detect.mk"] --> C
    H["common_compiler.mk"] --> C
    
    I["generic_test.mk"] --> C
    J["generic_example.mk"] --> C
    
    K["Test Sources"] --> B
    L["Example Sources"] --> B
    
    D --> I
    E --> J
    
    A --> M["Special Component Makefiles"]
    M --> N["testframework.mk"]
    M --> O["bench.mk"]
    M --> P["warningstester.mk"]
```

Sources: [Makefile:1-162](), [generate_mk.py:1-147](), [internal/build/common_build.mk:1-90](), [internal/build/common_detect.mk:1-16](), [internal/build/common_compiler.mk:1-159](), [internal/build/generic_test.mk:1-24](), [internal/build/generic_example.mk:1-14](), [internal/build/testframework.mk:1-18](), [internal/benchmark/bench.mk:1-21](), [internal/build/warningstester.mk:1-64]()

## Top-level Makefile

The top-level Makefile serves as the entry point for building Thrust, controlling what components get built and how they are built. It allows selective building of unit tests, examples, benchmarks, and other components.

### Build Control Variables

The Makefile uses environment variables to control what gets built:

| Variable | Purpose |
|----------|---------|
| `TEST_ALL` | Build all components (tests, examples, benchmarks, etc.) |
| `TEST_UNITTESTS` | Build unit tests |
| `TEST_EXAMPLES` | Build examples |
| `TEST_BENCH` | Build benchmarks |
| `TEST_OTHER` | Build other components (e.g., warnings tester) |

If none of these variables are set, the default behavior is to build everything.

Sources: [Makefile:50-70]()

### Makefiles Generation Process

The Makefile system uses the `generate_mk.py` script to automatically generate makefiles for all tests and examples.

```mermaid
flowchart TD
    A["generate_mk.py"] --> B["Scan test directories"]
    A --> C["Scan example directories"]
    
    B --> D["Generate individual test makefiles"]
    C --> E["Generate individual example makefiles"]
    
    D --> F["Create testing.mk"]
    E --> G["Create examples.mk"]
    
    D --> H["Create dependencies.mk"]
    
    subgraph "Generated Files"
        F
        G
        H
        I["Individual Test Makefiles"]
        J["Individual Example Makefiles"]
    end
    
    D --> I
    E --> J
```

Sources: [generate_mk.py:1-147](), [Makefile:48]()

### Build Process Flow

When you run `make` in the Thrust directory, the following process occurs:

1. The top-level Makefile determines what components to build based on environment variables
2. It includes the generated makefiles (`testing.mk`, `examples.mk`, `dependencies.mk`)
3. Common build settings are applied from `common_build.mk`
4. Individual components are built according to their specific makefiles

Sources: [Makefile:71-106](), [Makefile:159-162]()

## Generated Makefiles

The `generate_mk.py` script generates several makefiles:

1. Individual makefiles for each unit test
2. Individual makefiles for each example
3. `testing.mk` - includes all test makefiles
4. `examples.mk` - includes all example makefiles
5. `dependencies.mk` - specifies dependencies between tests

### Structure of Generated Test Makefiles

Each generated test makefile follows this template:

```
TEST_SRC   := path/to/test.cu
TEST_NAME  := thrust.test.test_name
include $(ROOTDIR)/thrust/internal/build/generic_test.mk
```

Sources: [generate_mk.py:16-20]()

### Structure of Generated Example Makefiles

Each generated example makefile follows this template:

```
EXAMPLE_SRC   := path/to/example.cu
EXAMPLE_NAME  := thrust.example.example_name
include $(ROOTDIR)/thrust/internal/build/generic_example.mk
```

Sources: [generate_mk.py:21-25]()

## Common Build Files

The Makefile system includes several common build files that provide shared functionality across different components.

### common_build.mk

This file contains common build settings for all Thrust components, including:

- Library dependencies
- Include paths
- Compiler-specific flags
- Architecture-specific settings

Sources: [internal/build/common_build.mk:1-90]()

### common_detect.mk

This file detects the build environment and configuration, determining:

- C++ standard version
- Build profile
- Platform-specific settings

Sources: [internal/build/common_detect.mk:1-16]()

### common_compiler.mk

This file provides compiler-specific settings and flags:

- Platform-specific compiler flags (Linux, Darwin, Windows)
- Warning flags and error promotion
- C++ standard selection
- Compiler version detection and specific workarounds

Sources: [internal/build/common_compiler.mk:1-159]()

## Special Component Builds

The Makefile system includes specialized makefiles for building specific components.

### Test Framework

The test framework is built using `testframework.mk`, which compiles the core testing infrastructure used by all unit tests.

Sources: [internal/build/testframework.mk:1-18]()

### Benchmarking System

The benchmarking system is built using `bench.mk`, which compiles the benchmarking infrastructure for performance testing.

Sources: [internal/benchmark/bench.mk:1-21]()

### Warnings Tester

The warnings tester is built using `warningstester.mk`, which compiles a tool for testing compiler warnings with Thrust headers.

Sources: [internal/build/warningstester.mk:1-64]()

## File Relationships and Dependencies

The following diagram illustrates the relationships and dependencies between the different files in the Makefile system:

```mermaid
graph TD
    subgraph "Top Level"
        A["Makefile"]
    end
    
    subgraph "Generation Tools"
        B["generate_mk.py"]
    end
    
    subgraph "Generated Files"
        C["testing.mk"]
        D["examples.mk"]
        E["dependencies.mk"]
        F["Individual Test Makefiles"]
        G["Individual Example Makefiles"]
    end
    
    subgraph "Common Build Files"
        H["common_build.mk"]
        I["common_detect.mk"]
        J["common_compiler.mk"]
    end
    
    subgraph "Generic Templates"
        K["generic_test.mk"]
        L["generic_example.mk"]
    end
    
    subgraph "Special Components"
        M["testframework.mk"]
        N["bench.mk"]
        O["warningstester.mk"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    A --> C
    A --> D
    A --> E
    
    F --> K
    G --> L
    
    K --> H
    L --> H
    M --> H
    N --> H
    O --> H
    
    H --> I
    H --> J
    
    A --> M
    A --> N
    A --> O
```

Sources: [Makefile:1-162](), [generate_mk.py:1-147](), [internal/build/common_build.mk:1-90](), [internal/build/generic_test.mk:1-24](), [internal/build/generic_example.mk:1-14]()

## Using the Makefile System

### Basic Build

To build all components, simply run:

```
make
```

### Selective Building

To build only specific components, set the appropriate environment variables:

```
# Build only unit tests
TEST_UNITTESTS=1 make

# Build only examples
TEST_EXAMPLES=1 make

# Build only benchmarks
TEST_BENCH=1 make

# Build only warnings tester
TEST_OTHER=1 make
```

### Advanced Building

The Makefile system supports additional build options:

```
# Build with verbose output
VERBOSE=1 make

# Build with specific C++ standard
CXX_STD=c++14 make

# Build with specific profile
PROFILE=release make
```

Sources: [Makefile:17-70]()

## Integration with CUDA

The Makefile system integrates with CUDA by defining appropriate compilation flags, include paths, and library paths. It also provides platform-specific settings for CUDA compilation on different operating systems.

Sources: [internal/build/common_build.mk:41-76](), [internal/build/common_compiler.mk:1-159]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/axis/cpu.yml](ci/axis/cpu.yml)
- [ci/axis/gpu.yml](ci/axis/gpu.yml)
- [ci/common/build.bash](ci/common/build.bash)
- [ci/common/determine_build_parallelism.bash](ci/common/determine_build_parallelism.bash)
- [ci/common/memmon.py](ci/common/memmon.py)
- [ci/common/memmon_config/procps/toprc](ci/common/memmon_config/procps/toprc)
- [ci/cpu/build.bash](ci/cpu/build.bash)
- [ci/gpu/build.bash](ci/gpu/build.bash)
- [ci/local/build.bash](ci/local/build.bash)
- [cmake/PrintCTestRunTimes.cmake](cmake/PrintCTestRunTimes.cmake)
- [cmake/detect_compute_archs.cu](cmake/detect_compute_archs.cu)
- [thrust/cmake/FindTBB.cmake](thrust/cmake/FindTBB.cmake)

</details>



This document describes the Continuous Integration (CI) system used by the Thrust library. The CI system ensures code quality by automatically building and testing the codebase across multiple configurations. For information about the broader build system architecture, see [Build System](#5).

## 1. CI System Overview

The Thrust CI system is designed to validate code changes across multiple platforms, compilers, and configurations. It provides automated building and testing of the codebase upon commit or pull request, ensuring compatibility and correctness across different environments.

```mermaid
flowchart TD
    subgraph "CI System"
        A["CI Trigger"] --> B["Build Environment Setup"]
        B --> C["Build Configuration"]
        C --> D["Compilation"]
        D --> E["Testing"]
        E --> F["Results Reporting"]
    end
    
    subgraph "Build Matrix"
        G["CPU Builds"] 
        H["GPU Builds"]
    end
    
    subgraph "Coverage Plans"
        I["Minimal"]
        J["Thorough"] 
        K["Exhaustive"]
    end
    
    C --> G
    C --> H
    G --> I
    G --> J
    G --> K
    H --> I
```

The CI system integrates with the broader build system architecture, providing automated validation of changes across multiple configurations.

Sources: [ci/common/build.bash:1-440](), [ci/cpu/build.bash:1-15](), [ci/gpu/build.bash:1-15]()

## 2. CI Architecture

The CI system consists of several interconnected components that work together to build and test the Thrust library across different configurations.

```mermaid
graph TD
    subgraph "Entry Points"
        A["ci/cpu/build.bash"] 
        B["ci/gpu/build.bash"]
        C["ci/local/build.bash"]
    end
    
    subgraph "Core Components"
        D["ci/common/build.bash"]
        E["ci/common/determine_build_parallelism.bash"]
        F["ci/common/memmon.py"]
    end
    
    subgraph "Configuration"
        G["ci/axis/cpu.yml"]
        H["ci/axis/gpu.yml"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    G --> A
    H --> B
```

Sources: [ci/common/build.bash:1-440](), [ci/cpu/build.bash:1-15](), [ci/gpu/build.bash:1-15](), [ci/local/build.bash:1-225](), [ci/axis/cpu.yml:1-62](), [ci/axis/gpu.yml:1-23]()

### 2.1 Key Components

1. **Entry Points**: 
   - `ci/cpu/build.bash`: Entry point for CPU-only builds
   - `ci/gpu/build.bash`: Entry point for GPU builds
   - `ci/local/build.bash`: Script for running CI builds locally

2. **Core Components**:
   - `ci/common/build.bash`: Main build script that handles environment setup, compilation, testing, and result reporting
   - `ci/common/determine_build_parallelism.bash`: Script that analyzes system resources to determine optimal parallelism
   - `ci/common/memmon.py`: Memory monitoring script that tracks resource usage during builds

3. **Configuration**:
   - `ci/axis/cpu.yml`: Configuration for CPU build matrix
   - `ci/axis/gpu.yml`: Configuration for GPU build matrix

Sources: [ci/common/build.bash:9-11](), [ci/cpu/build.bash:9-10](), [ci/gpu/build.bash:9-10](), [ci/local/build.bash:9-10]()

## 3. Build Types

The CI system supports different build types to ensure compatibility across various environments.

### 3.1 CPU Builds

CPU builds focus on testing the Thrust library without GPU acceleration. They validate that the code works correctly on CPU-only systems.

The configuration for CPU builds is defined in `ci/axis/cpu.yml` and includes:

| Parameter | Values |
|-----------|--------|
| SDK_TYPE | cuda |
| SDK_VER | 11.7.0-devel |
| OS_TYPE | ubuntu |
| OS_VER | 20.04 |
| CXX_TYPE | clang, gcc, icc |
| CXX_VER | Various versions (5-12 and latest) |

Sources: [ci/axis/cpu.yml:1-62](), [ci/cpu/build.bash:1-15]()

### 3.2 GPU Builds

GPU builds test the Thrust library with CUDA acceleration enabled. They validate that CUDA-specific code paths work correctly.

The configuration for GPU builds is defined in `ci/axis/gpu.yml` and includes:

| Parameter | Values |
|-----------|--------|
| SDK_TYPE | cuda |
| SDK_VER | 11.7.0-devel |
| OS_TYPE | ubuntu |
| OS_VER | 20.04 |
| CXX_TYPE | gcc |
| CXX_VER | 9 |

Sources: [ci/axis/gpu.yml:1-23](), [ci/gpu/build.bash:1-15]()

### 3.3 Local Builds

The `ci/local/build.bash` script enables developers to run CI builds locally using Docker containers. This allows testing changes against the CI environment before committing code.

Key options for local builds include:

```
-h, -help, --help             Print help message
-r <path>, --repository <path> Path to the repository
-i <image>, --image <image>   Docker image to use
-l, --local-image            Use local version of image instead of pulling from Docker hub
-s, --shell-only             Skip building and testing and launch interactive shell
-d, --disable-gpus           Don't start container with NVIDIA runtime and GPUs attached
-c, --clean                  Delete build directory if it exists
-j <threads>, --jobs <threads> Number of threads to use when building
-b <type>, --cmake-build-type <plan> CMake build type (Release, RelWithDebInfo, Debug)
-p <plan>, --coverage-plan <plan> Coverage plan (Exhaustive, Thorough, Minimal)
```

Sources: [ci/local/build.bash:10-52](), [ci/local/build.bash:80-120]()

## 4. Coverage Plans

The CI system offers three coverage plans that determine the scope and depth of testing:

| Coverage Plan | Description | Key Settings |
|---------------|-------------|--------------|
| **Exhaustive** | Comprehensive testing across all supported configurations | THRUST_MULTICONFIG_ENABLE_DIALECT_ALL=ON, THRUST_MULTICONFIG_ENABLE_SYSTEM_CPP=ON, THRUST_MULTICONFIG_ENABLE_SYSTEM_TBB=ON, THRUST_MULTICONFIG_ENABLE_SYSTEM_OMP=ON, THRUST_MULTICONFIG_ENABLE_SYSTEM_CUDA=ON, THRUST_MULTICONFIG_WORKLOAD=LARGE |
| **Thorough** | Comprehensive testing with a smaller workload | THRUST_ENABLE_BENCHMARKS=ON, THRUST_MULTICONFIG_ENABLE_DIALECT_ALL=ON, THRUST_MULTICONFIG_ENABLE_SYSTEM_*=ON, THRUST_MULTICONFIG_WORKLOAD=SMALL, multiple compute architectures |
| **Minimal** | Basic testing with minimal configurations | THRUST_MULTICONFIG_ENABLE_DIALECT_LATEST=ON, THRUST_MULTICONFIG_ENABLE_SYSTEM_CPP=ON, THRUST_MULTICONFIG_ENABLE_SYSTEM_CUDA=ON, THRUST_MULTICONFIG_WORKLOAD=SMALL |

Sources: [ci/common/build.bash:177-251]()

## 5. CI Workflow

The CI workflow involves several stages, from environment setup to result reporting:

```mermaid
sequenceDiagram
    participant CI as "CI System"
    participant Setup as "Environment Setup"
    participant Config as "Build Configuration"
    participant Build as "Build Process"
    participant Test as "Testing"
    participant Report as "Results Reporting"
    
    CI->>Setup: Initialize environment
    Setup->>Setup: Determine system topology
    Setup->>Setup: Configure sccache
    Setup->>Config: Set build flags
    Config->>Config: Set coverage plan options
    Config->>Build: Configure CMake
    Build->>Build: Compile with memory monitoring
    Build->>Test: Run tests
    Test->>Report: Collect test results
    Report->>Report: Print compile statistics
    Report->>Report: Print slowest build steps
    Report->>Report: Print slowest test steps
    Report->>Report: Print memory usage stats
    Report->>CI: Return build status
```

Sources: [ci/common/build.bash:63-97](), [ci/common/build.bash:282-320](), [ci/common/build.bash:325-352](), [ci/common/build.bash:358-366](), [ci/common/build.bash:372-420]()

### 5.1 Environment Setup

The CI process begins by setting up the environment:

1. Loading environment variables from `/etc/cccl.bashrc`
2. Configuring sccache for build acceleration
3. Setting up build paths
4. Determining system topology for parallelism

Sources: [ci/common/build.bash:63-97](), [ci/common/build.bash:282-290]()

### 5.2 Build Configuration

Based on the build type and coverage plan, the CI system configures the build with appropriate CMake flags:

1. Setting compiler flags and build type
2. Configuring coverage plan options
3. Setting test inclusion/exclusion patterns

Sources: [ci/common/build.bash:118-273]()

### 5.3 Build Process

The build process involves:

1. Configuring the build with CMake
2. Running the build with the determined parallelism level
3. Monitoring memory usage during the build

Sources: [ci/common/build.bash:325-352]()

### 5.4 Testing

After building, tests are run using CTest:

1. Running tests with appropriate flags
2. Capturing test output for analysis
3. Tracking test execution times

Sources: [ci/common/build.bash:358-366]()

### 5.5 Results Reporting

Finally, the CI system reports various metrics:

1. Compilation statistics from sccache
2. Slowest build steps from Ninja logs
3. Slowest test steps from CTest logs
4. Memory usage statistics
5. Overall build and test status

Sources: [ci/common/build.bash:372-439]()

## 6. Memory Monitoring

The CI system includes a memory monitoring component (`memmon.py`) that tracks memory usage during builds:

```mermaid
flowchart TD
    A["Build Process"] --> B["memmon.py"]
    B --> C["Memory Monitoring"]
    C --> D["Memory Usage Log"]
    D --> E["Report Memory Violations"]
    
    subgraph "Memory Thresholds"
        F["Log Threshold"]
        G["Fail Threshold"]
    end
    
    F --> C
    G --> E
```

Key features of the memory monitoring system:

1. Tracks memory usage of each build process
2. Records processes that exceed the logging threshold
3. Flags processes that exceed the failure threshold
4. Produces a memory usage report at the end of the build

Sources: [ci/common/memmon.py:1-111](), [ci/common/build.bash:337-349]()

### 6.1 Memory Thresholds

The memory monitoring system uses two thresholds:

1. **Log Threshold**: Memory usage above this level is recorded (default: 0.0 GiB)
2. **Fail Threshold**: Memory usage above this level is flagged as a violation (default: varies by compiler, typically 2.0-3.0 GiB)

Sources: [ci/common/memmon.py:29-36](), [ci/common/build.bash:152-171]()

## 7. Build Parallelism

The `determine_build_parallelism.bash` script analyzes system resources to determine the optimal build parallelism:

```mermaid
flowchart TD
    A["System Analysis"] --> B["Determine Logical CPUs"]
    A --> C["Determine Physical CPUs"]
    A --> D["Calculate Total Memory"]
    
    B --> E["Calculate CPU-bound Threads"]
    C --> E
    D --> F["Calculate Memory-bound Threads"]
    
    E --> G["Select Smaller of CPU/Memory-bound Threads"]
    F --> G
    
    G --> H["Set PARALLEL_LEVEL"]
```

The script calculates two constraints:

1. **CPU-bound threads**: `PHYSICAL_CPUS * MAX_THREADS_PER_CORE`
2. **Memory-bound threads**: `TOTAL_MEM / MIN_MEMORY_PER_THREAD`

The smaller of these two values is chosen as the build parallelism level to ensure the build doesn't exhaust system resources.

Sources: [ci/common/determine_build_parallelism.bash:1-120](), [ci/common/build.bash:289-289]()

## 8. Local CI Usage

Developers can run CI builds locally using the `ci/local/build.bash` script. This allows testing changes against the CI environment before committing code.

### 8.1 Basic Usage

```bash
./ci/local/build.bash
```

This will build and test your local repository using a gpuCI Docker image.

### 8.2 Custom Configuration

The script supports various options for customizing the build:

```bash
./ci/local/build.bash --coverage-plan Thorough --cmake-build-type Debug --disable-gpus
```

This example runs a CPU-only build with the Thorough coverage plan in Debug mode.

### 8.3 Interactive Shell

For debugging purposes, you can launch an interactive shell in the CI environment:

```bash
./ci/local/build.bash --shell-only
```

This starts a container with the CI environment but skips building and testing.

Sources: [ci/local/build.bash:1-225]()

## 9. CI Environment Matrix

The CI system tests across a matrix of environments defined in the YAML configuration files:

### 9.1 CPU Matrix

The CPU builds test across multiple compiler types and versions:

| Compiler | Versions |
|----------|----------|
| GCC | 5, 6, 7, 8, 9, 10, 11 |
| Clang | 7, 8, 9, 10, 11, 12 |
| ICC | latest |

Sources: [ci/axis/cpu.yml:18-62]()

### 9.2 GPU Matrix

The GPU builds focus on a more limited configuration:

| Compiler | Version |
|----------|---------|
| GCC | 9 |

Sources: [ci/axis/gpu.yml:18-23]()

## 10. Summary

The Thrust CI system provides a comprehensive framework for validating code changes across multiple platforms, compilers, and configurations. It ensures that the library maintains compatibility and correctness as it evolves.

Key components include:
- Build entry points for different build types
- Configuration for build matrices
- Coverage plans for different testing depths
- Memory monitoring to detect resource issues
- Parallelism determination for optimal resource usage
- Local CI capabilities for developer testing

Sources: [ci/common/build.bash:1-440](), [ci/cpu/build.bash:1-15](), [ci/gpu/build.bash:1-15](), [ci/local/build.bash:1-225]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/out_of_memory_recovery.cu](testing/out_of_memory_recovery.cu)
- [testing/unittest/testframework.h](testing/unittest/testframework.h)
- [testing/zip_iterator_reduce_by_key.cu](testing/zip_iterator_reduce_by_key.cu)

</details>



## Purpose and Scope

The Thrust testing framework provides a comprehensive set of tools for validating the functionality, performance, and robustness of the Thrust library. This document explains the architecture and components of the testing system, and provides guidance on how to write new tests for Thrust. The framework is designed to test algorithms and containers across different memory spaces (host, device, and universal) and with various data types.

Sources: [testing/unittest/testframework.h:1-10]()

## Core Components

The testing framework is built around the following core components:

```mermaid
graph TD
    subgraph "Thrust Testing Framework Core"
        A["UnitTest Base Class"] --> B["Unit Test Implementation Classes"]
        C["UnitTestDriver"] --> D["Test Registration"]
        C --> E["Test Execution"]
        C --> F["Test Result Tracking"]
        
        G["Test Declaration Macros"] --> B
        G --> D
        
        H["Type Lists"] --> B
        I["Test Utilities"] --> B
        I --> E
    end
    
    B --> C
```

Sources: [testing/unittest/testframework.h:311-350]()

### UnitTest Base Class

The `UnitTest` class serves as the base class for all unit tests in Thrust. It provides the common interface and functionality that all tests must implement.

```mermaid
classDiagram
    class UnitTest {
        +std::string name
        +UnitTest()
        +UnitTest(const char* name)
        +virtual ~UnitTest()
        +virtual void run()
        +bool operator<(const UnitTest&)
    }
    
    UnitTest <|-- SimpleUnitTest
    UnitTest <|-- VariableUnitTest
    UnitTest <|-- VectorUnitTest
    
    class SimpleUnitTest {
        +SimpleUnitTest()
        +SimpleUnitTest(const char* name)
        +void run()
    }
    
    class VariableUnitTest {
        +VariableUnitTest()
        +VariableUnitTest(const char* name)
        +void run()
    }
    
    class VectorUnitTest {
        +VectorUnitTest()
        +VectorUnitTest(const char* name)
        +void run()
    }
```

Key features of the `UnitTest` class:
- A string `name` that identifies the test
- A virtual `run()` method that contains the test implementation
- Comparison operator for test ordering

Sources: [testing/unittest/testframework.h:311-323]()

### UnitTestDriver

The `UnitTestDriver` class manages the execution of unit tests. It maintains a map of registered tests and provides methods to run and list them.

```cpp
class UnitTestDriver {
  typedef std::map<std::string, UnitTest*> TestMap;
  TestMap test_map;
  // ...
public:
  void register_test(UnitTest* test);
  virtual bool run_tests(const ArgumentSet& args, const ArgumentMap& kwargs);
  void list_tests(void);
  static UnitTestDriver &s_driver();
};
```

Sources: [testing/unittest/testframework.h:327-350]()

## Test Declaration Macros

The testing framework provides a variety of macros for declaring different types of tests. These macros abstract away the boilerplate code required to create and register test classes.

### Simple Unit Tests

```mermaid
graph TD
    A["DECLARE_UNITTEST(TEST)"] --> B["Creates TEST##UnitTest class"]
    B --> C["Derives from UnitTest"]
    B --> D["Implements run() method"]
    B --> E["Creates instance that auto-registers"]
    
    F["DECLARE_UNITTEST_WITH_NAME(TEST, NAME)"] --> G["Similar to DECLARE_UNITTEST but with custom name"]
```

The `DECLARE_UNITTEST` macro creates a class that derives from `UnitTest` and implements the `run()` method to call the test function. It also creates an instance of the class, which automatically registers with the `UnitTestDriver`.

Sources: [testing/unittest/testframework.h:353-371]()

### Vector Tests

```mermaid
graph TD
    A["DECLARE_VECTOR_UNITTEST(VTEST)"] --> B["Creates three test functions"]
    B --> C["VTEST##Host for host_vector"]
    B --> D["VTEST##Device for device_vector"]
    B --> E["VTEST##Universal for universal_vector"]
    
    F["DECLARE_INTEGRAL_VECTOR_UNITTEST(VTEST)"] --> G["Similar but only for integral types"]
```

The vector test macros create three separate tests for host, device, and universal memory vectors. Each test is instantiated with various data types to ensure comprehensive coverage.

Sources: [testing/unittest/testframework.h:375-428]()

### Generic and Sized Tests

```mermaid
graph TD
    A["DECLARE_GENERIC_UNITTEST(TEST)"] --> B["Runs TEST for multiple data types"]
    
    C["DECLARE_SIZED_UNITTEST(TEST)"] --> D["Runs TEST for multiple array sizes"]
    
    E["DECLARE_VARIABLE_UNITTEST(TEST)"] --> F["Runs TEST for multiple types and sizes"]
    
    G["DECLARE_INTEGRAL_VARIABLE_UNITTEST(TEST)"] --> H["Like VARIABLE but only for integral types"]
```

These macros allow tests to be run with different data types, array sizes, or both, enabling thorough validation across various scenarios.

Sources: [testing/unittest/testframework.h:431-505]()

## Type Lists and Type Handling

The framework defines several type lists that group related data types for testing. This enables tests to be automatically run with appropriate sets of types.

| Type List | Description | Types |
|-----------|-------------|-------|
| ThirtyTwoBitTypes | 32-bit types | int, unsigned int, float |
| SixtyFourBitTypes | 64-bit types | long long, unsigned long long, double |
| IntegralTypes | All integral types | char, signed char, unsigned char, short, ... |
| FloatingPointTypes | Floating point types | float, double |
| NumericTypes | All numeric types including custom | int, float, ..., custom_numeric |

The framework also includes a custom numeric type (`custom_numeric`) for testing algorithms with non-trivial types.

Sources: [testing/unittest/testframework.h:23-277]()

## Template Test Classes

For more complex testing scenarios, the framework provides template classes that handle type iteration and test instantiation:

```mermaid
classDiagram
    class SimpleUnitTest~TestName, TypeList~ {
        +SimpleUnitTest()
        +SimpleUnitTest(const char* name)
        +void run()
    }
    
    class VariableUnitTest~TestName, TypeList~ {
        +VariableUnitTest()
        +VariableUnitTest(const char* name)
        +void run()
    }
    
    class VectorUnitTest~TestName, TypeList, Vector, Alloc~ {
        +VectorUnitTest()
        +VectorUnitTest(const char* name)
        +void run()
    }
```

- `SimpleUnitTest`: Runs a test for each type in a type list
- `VariableUnitTest`: Runs a test for each type in a type list with multiple sizes
- `VectorUnitTest`: Tests vector operations with different types and allocators

Sources: [testing/unittest/testframework.h:523-603]()

## Writing Tests

### Example: Creating a Simple Test

To create a basic unit test, use the `DECLARE_UNITTEST` macro:

```cpp
void test_my_algorithm() {
    int data[5] = {1, 2, 3, 4, 5};
    thrust::device_vector<int> d_data(data, data + 5);
    
    thrust::sort(d_data.begin(), d_data.end(), thrust::greater<int>());
    
    thrust::host_vector<int> h_result = d_data;
    ASSERT_EQUAL(h_result[0], 5);
    ASSERT_EQUAL(h_result[4], 1);
}
DECLARE_UNITTEST(test_my_algorithm);
```

This creates a test class named `test_my_algorithmUnitTest` and an instance that automatically registers with the test driver.

Sources: [testing/unittest/testframework.h:353-361]()

### Example: Testing Vector Operations

To test an algorithm across different vector types and data types:

```cpp
template <typename Vector>
void TestVectorSort() {
    Vector v(4);
    v[0] = 2;
    v[1] = 4;
    v[2] = 1;
    v[3] = 3;
    
    thrust::sort(v.begin(), v.end());
    
    ASSERT_EQUAL(v[0], 1);
    ASSERT_EQUAL(v[1], 2);
    ASSERT_EQUAL(v[2], 3);
    ASSERT_EQUAL(v[3], 4);
}
DECLARE_VECTOR_UNITTEST(TestVectorSort);
```

This creates three test functions (`TestVectorSortHost`, `TestVectorSortDevice`, and `TestVectorSortUniversal`) that test the sort algorithm on host, device, and universal vectors with various data types.

Sources: [testing/unittest/testframework.h:375-406]()

### Example: Testing with Multiple Types and Sizes

For tests that need to run with different data types and array sizes:

```cpp
template <typename T>
void TestSort(size_t n) {
    thrust::host_vector<T> h_data = unittest::random_integers<T>(n);
    thrust::device_vector<T> d_data = h_data;
    
    thrust::sort(h_data.begin(), h_data.end());
    thrust::sort(d_data.begin(), d_data.end());
    
    ASSERT_EQUAL(h_data, d_data);
}
DECLARE_VARIABLE_UNITTEST(TestSort);
```

This runs the test with multiple data types and array sizes defined by the `get_test_sizes()` function.

Sources: [testing/unittest/testframework.h:465-485]()

## Handling Special Cases

### Known Failures

The framework allows for marking tests as "known failures" in specific circumstances:

```cpp
if(condition_for_known_failure) {
    KNOWN_FAILURE;
}
```

This is useful when a test cannot pass due to hardware limitations or known bugs that are tracked elsewhere.

Sources: [testing/zip_iterator_reduce_by_key.cu:75-83]()

### Error Recovery Testing

The framework can be used to test error recovery mechanisms:

```cpp
void test_out_of_memory_recovery() {
    try {
        thrust::device_vector<non_trivial> x(1);
        // Attempt allocation that will fail
        thrust::device_vector<thrust::detail::uint32_t> y(0x00ffffffffffffff);
    }
    catch (...) { }
}
DECLARE_UNITTEST(test_out_of_memory_recovery);
```

This tests whether the library can properly handle and recover from out-of-memory errors.

Sources: [testing/out_of_memory_recovery.cu:23-33]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant Test as "Test Definition"
    participant Macro as "Test Macro"
    participant TestClass as "Test Class"
    participant Driver as "UnitTestDriver"
    participant Runner as "Test Runner"
    
    Test->>Macro: Define test function
    Macro->>TestClass: Create test class
    Macro->>TestClass: Create instance
    TestClass->>Driver: Auto-register with driver
    Runner->>Driver: Request test execution
    Driver->>TestClass: Call run() method
    TestClass->>Test: Execute test function
    Test-->>TestClass: Return test result
    TestClass-->>Driver: Report test status
    Driver-->>Runner: Return overall test results
```

This diagram illustrates the flow of test execution from definition to results reporting.

Sources: [testing/unittest/testframework.h:311-350]()

## Assertion Mechanism

While the provided files don't show the implementation of assertions, the framework includes assertion macros like `ASSERT_EQUAL` for validating test results. These macros likely throw exceptions or set error flags when assertions fail.

```mermaid
graph TD
    A["ASSERT_EQUAL(a, b)"] --> B["Compare a and b"]
    B -->|"Equal"| C["Continue test"]
    B -->|"Not equal"| D["Report failure"]
    D --> E["Include file/line info"]
    D --> F["May abort test"]
    
    G["Other assert macros"] --> H["ASSERT_LEQUAL, ASSERT_GEQUAL, etc."]
```

Sources: [testing/zip_iterator_reduce_by_key.cu:68-70]()

## Conclusion

The Thrust testing framework provides a robust and flexible system for testing the library's functionality across different memory spaces, data types, and array sizes. It offers a variety of macros and template classes to simplify test creation and execution, while supporting special cases like known failures and error recovery testing.

To write new tests for Thrust, developers should:

1. Identify the appropriate test macro for their needs
2. Implement the test function or template
3. Apply the macro to register the test
4. Run the tests using the UnitTestDriver

This framework ensures that Thrust algorithms and containers are thoroughly tested and robust across a wide range of scenarios.

---

# Page: Developer Guidelines

# Developer Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/github_pages/releases.md](docs/github_pages/releases.md)
- [examples/version.cu](examples/version.cu)
- [thrust/version.h](thrust/version.h)

</details>



## Purpose and Scope

This document provides guidelines for developers working with, modifying, or contributing to the Thrust library. It covers the contribution workflow, code style conventions, version management, building and testing procedures, and best practices for Thrust development. For information about using Thrust in your own projects, see the [Overview](#1).

Sources: [README.md:155-200]()

## Contribution Workflow

The following diagram illustrates the typical workflow for contributing to Thrust:

```mermaid
graph TD
    A["Fork Repository"] --> B["Clone Repository <br> git clone --recursive"]
    B --> C["Set Up Build Environment"]
    C --> D["Create Feature Branch"]
    D --> E["Make Changes"]
    E --> F["Build and Test <br> ci/local/build.bash"]
    F -- "Issues Found" --> E
    F -- "Tests Pass" --> G["Commit Changes"]
    G --> H["Push to Fork"]
    H --> I["Create Pull Request"]
    I --> J["Address Review Feedback"]
    J --> K["PR Merged"]
```

### Setting Up Development Environment

The recommended approach for Thrust development is to use the containerized development system:

1. Clone the repository recursively (to include submodules like CUB):
   ```bash
   git clone --recursive https://github.com/NVIDIA/thrust.git
   cd thrust
   ```

2. Build and run tests using the containerized environment:
   ```bash
   ci/local/build.bash
   ```

This script handles the environment setup, configuration, building, and testing in a clean containerized environment with all dependencies installed.

Sources: [README.md:162-169](), [README.md:174-192]()

### Manual Build Setup

If you prefer not to use the containerized environment, you can manually set up your build:

1. Create a build directory:
   ```bash
   mkdir build
   cd build
   ```

2. Configure the build using one of these methods:
   - Command line: `cmake ..`
   - ncurses GUI (Linux only): `ccmake ..`
   - Graphical UI: `cmake-gui` (set source/build directories in the app)

3. Build:
   ```bash
   cmake --build . -j ${NUM_JOBS}
   ```

4. Run tests:
   ```bash
   ctest
   ```

Sources: [README.md:174-192]()

## Build System Architecture

Thrust uses CMake as its build system, with support for multiple configurations and backends:

```mermaid
graph TD
    A["CMake Build System"] --> B["Configuration"]
    B --> C["Host System <br> CPP/OMP/TBB"]
    B --> D["Device System <br> CUDA/CPP/OMP/TBB"]
    B --> E["C++ Dialect <br> C++14/C++17"]
    A --> F["Build Targets"]
    F --> G["Unit Tests"]
    F --> H["Examples"]
    F --> I["Header Tests"]
    A --> J["Installation"]
    J --> K["CMake Package Config"]
    
    subgraph "Multi-Config Options"
        L["THRUST_ENABLE_MULTICONFIG"]
        M["thrust_build_target_list"]
    end
    
    L --> A
```

### Multi-Configuration Support

Thrust's CMake system supports multi-config builds, allowing you to build and test multiple combinations of host and device systems at once. See the CONTRIBUTING.md file in the repository for detailed information on multi-config CMake options.

Sources: [README.md:155-169](), [README.md:195-197]()

## Version Management

Thrust uses a structured versioning scheme defined in the `thrust/version.h` header file. This is the only Thrust header guaranteed to change with every release.

```mermaid
graph TD
    A["THRUST_VERSION <br> (single number)"] --> B["THRUST_MAJOR_VERSION <br> (THRUST_VERSION / 100000)"]
    A --> C["THRUST_MINOR_VERSION <br> (THRUST_VERSION / 100 % 1000)"]
    A --> D["THRUST_SUBMINOR_VERSION <br> (THRUST_VERSION % 100)"]
    A --> E["THRUST_PATCH_NUMBER <br> (always 0 for future releases)"]
```

### Accessing Version Information

You can access version information in your code using the macros defined in `thrust/version.h`:

```cpp
#include <thrust/version.h>

// Version components
int major = THRUST_MAJOR_VERSION;     // 2
int minor = THRUST_MINOR_VERSION;     // 0 
int subminor = THRUST_SUBMINOR_VERSION; // 0
int patch = THRUST_PATCH_NUMBER;      // 0
```

Current version is 2.0.0 (as of this writing).

Sources: [thrust/version.h:30-75](), [examples/version.cu:1-14](), [docs/github_pages/releases.md:10-13]()

## Code Style and Conventions

When contributing to Thrust, adhere to the following conventions:

### Deprecation Markings

When functionality is deprecated:

1. Use the `THRUST_DEPRECATED` macro to mark deprecated APIs
2. If needed, provide an alternative functionality or migration path
3. Document the deprecation in code comments and in the pull request

### Cross-Platform Compatibility

Thrust supports multiple backends (CUDA, CPP, OpenMP, TBB) and must maintain compatibility across them:

1. Use appropriate execution policy tags to dispatch algorithms
2. Test changes across all supported backends
3. Use appropriate abstractions rather than backend-specific code

### Memory Management Conventions

When working with Thrust's memory system:

1. Use appropriate allocators based on which memory space you need (host, device, universal)
2. Consider using the memory resource system based on C++17's `std::pmr` for advanced allocation needs
3. For cross-system operations, use `thrust::is_contiguous_iterator` and `thrust::is_trivially_relocatable` to ensure optimal performance

Sources: [CHANGELOG.md:50-112]()

## Testing Framework

Thrust has a comprehensive testing infrastructure:

```mermaid
graph TD
    A["Testing System"] --> B["Unit Tests <br> (via CTest)"]
    A --> C["Examples <br> (as functional tests)"]
    A --> D["Header Tests <br> (compilation only)"]
    
    B --> E["DECLARE_UNITTEST Macro"]
    B --> F["UnitTestDriver"]
    
    G["ci/local/build.bash"] --> H["Containerized Test Environment"]
    H --> I["Configure"]
    I --> J["Build"]
    J --> K["Test"]
```

### Writing Tests

When adding new features or fixing bugs, you should add or update tests:

1. Unit tests should be placed in the `testing/` directory
2. Examples demonstrating usage should be added to `examples/`
3. Use the `DECLARE_UNITTEST` macro to define new unit tests

### Running Tests

Tests can be run using CTest after building Thrust:

```bash
cd build
ctest
```

Or using the containerized environment:

```bash
ci/local/build.bash
```

Sources: [README.md:162-169](), [README.md:189-192]()

## Best Practices

### Performance Considerations

1. **Algorithm Selection**: Choose the appropriate Thrust algorithm for your task; often there are specialized algorithms that will perform better than generic ones
2. **Memory Transfers**: Minimize data movement between host and device
3. **Execution Policies**: Use the appropriate execution policy for your needs:
   - `thrust::host` for CPU execution
   - `thrust::device` for GPU execution
   - `thrust::cuda::par` for CUDA-specific tuning
   - `thrust::cuda::par_nosync` when you need to avoid synchronization

### Extending Thrust

When extending Thrust with custom functionality:

1. **Custom Iterators**: For specialized data access patterns, implement custom iterators by inheriting from `thrust::iterator_facade` or `thrust::iterator_adaptor`
2. **Custom Function Objects**: Create reusable function objects for use with algorithms like `thrust::transform`
3. **Custom Allocators**: For specialized memory management, implement custom allocators using the memory resource framework

Sources: [CHANGELOG.md:194-259]()

### Common Pitfalls

1. **Synchronization**: Remember that synchronous Thrust algorithms block until completion; use asynchronous algorithms when you need non-blocking behavior
2. **Large Element Counts**: Be aware that some algorithms may have limitations with very large element counts (>2^31-1)
3. **Debug vs. Release Performance**: Thrust algorithms may have significantly different performance in debug builds

Sources: [CHANGELOG.md:194-234]()

## Compatibility Considerations

### Compiler Support

Thrust requires modern C++ compilers. As of Thrust 2.0:

- C++03 is no longer supported
- C++11 is deprecated
- GCC < 5, Clang < 7, and MSVC < 2019 are deprecated

### CUDA Compatibility

Thrust works best with recent CUDA versions:

1. Test your code with the CUDA version targeted by your application
2. Be aware of CUDA-specific limitations or optimizations
3. Check the version matrix in the documentation to ensure compatibility between Thrust and CUDA versions

Sources: [CHANGELOG.md:41-112](), [docs/github_pages/releases.md:9-30]()