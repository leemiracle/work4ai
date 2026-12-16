<!-- source: DeepWiki mcp.deepwiki.com · repo srush/GPU-Puzzles · page 4 Puzzle Progression · fetched 2026-11-17 -->

# Puzzle Progression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.ipynb](GPU_puzzlers.ipynb)
- [GPU_puzzlers.py](GPU_puzzlers.py)
- [README.md](README.md)

</details>



## Introduction

The GPU-Puzzles repository provides a structured learning path for understanding GPU programming through a series of increasingly complex puzzles. This page outlines how these puzzles progressively introduce fundamental GPU concepts, from basic operations to advanced algorithms. For information about the technical infrastructure supporting these puzzles, see [System Architecture](#2).

The puzzles are designed to teach GPU programming concepts in a hands-on manner, using NUMBA to directly map Python code to CUDA kernels. By working through these puzzles sequentially, learners can develop a strong intuition for GPU programming without getting lost in abstraction.

## Learning Path Overview

The puzzle progression is carefully structured to build knowledge incrementally, with each puzzle introducing new concepts while reinforcing previously learned skills.

```mermaid
graph TD
    Start["Start Learning"] --> Basic

    subgraph "Basic Operations"
        Basic["1. Map (map_test)<br>Single-element processing"]
        Zip["2. Zip (zip_test)<br>Combining elements"]
        Guards["3. Guards (map_guard_test)<br>Boundary checking"]
        Map2D["4. Map 2D (map_2D_test)<br>2D data processing"]
        Broadcast["5. Broadcast (broadcast_test)<br>Data distribution"]
    end

    subgraph "Block Management"
        Blocks["6. Blocks (map_block_test)<br>Thread block organization"]
        Blocks2D["7. Blocks 2D (map_block2D_test)<br>2D thread organization"]
    end

    subgraph "Memory Optimization"
        Shared["8. Shared Memory (shared_test)<br>Fast data sharing"]
        Pooling["9. Pooling (pool_test)<br>Data reduction"]
    end
    
    subgraph "Advanced Algorithms"
        Dot["10. Dot Product (dot_test)<br>Vector multiplication"]
        Conv["11. 1D Convolution (conv_test)<br>Sliding window operations"]
        Prefix["12. Prefix Sum (sum_test)<br>Cumulative calculations"]
        Axis["13. Axis Sum (axis_sum_test)<br>Dimensional reduction"]
        MatMul["14. Matrix Multiply (mm_oneblock_test)<br>Matrix operations"]
    end

    Basic --> Zip --> Guards --> Map2D --> Broadcast
    Broadcast --> Blocks --> Blocks2D
    Blocks2D --> Shared --> Pooling
    Pooling --> Dot --> Conv --> Prefix --> Axis --> MatMul
```

Sources: [GPU_puzzlers.py:47-693](), [README.md:55-1158]()

## Puzzle Implementation Structure

Each puzzle is implemented using the `CudaProblem` class, which encapsulates the puzzle definition, execution, and verification. The structure ensures a consistent learning experience.

```mermaid
classDiagram
    class CudaProblem {
        +name: string
        +fn: function
        +inputs: list
        +out: array
        +blockspergrid: Coord
        +threadsperblock: Coord
        +spec: function
        +run_cuda()
        +run_python()
        +check()
        +show()
    }
    
    class CUDA_Kernel {
        +threadIdx: Coord
        +blockIdx: Coord
        +blockDim: Coord
        +shared: SharedMemory
        +syncthreads()
    }
    
    class TestFunction {
        +Returns kernel function
    }
    
    class KernelFunction {
        +call(out, *inputs, *params): None
    }
    
    CudaProblem --> TestFunction: takes as fn
    TestFunction --> KernelFunction: returns
    KernelFunction --> CUDA_Kernel: uses
```

Sources: [GPU_puzzlers.py:67-86](), [README.md:74-93]()

## Basic Operations

The first five puzzles introduce fundamental GPU programming concepts, focusing on single-element processing and simple data transformations.

| Puzzle | Function | Purpose | Key Concepts |
|--------|----------|---------|-------------|
| 1. Map | `map_test` | Add 10 to each element | Thread indexing, Element-wise operations |
| 2. Zip | `zip_test` | Add corresponding elements from two arrays | Multiple input arrays |
| 3. Guards | `map_guard_test` | Add 10 with boundary checking | Thread boundary checking |
| 4. Map 2D | `map_2D_test` | Add 10 to elements in a 2D array | 2D thread indexing |
| 5. Broadcast | `broadcast_test` | Add two vectors to form a 2D array | Broadcasting |

### Map Implementation Pattern

The Map puzzle introduces the core pattern used throughout the collection - a test function that returns a CUDA kernel:

```python
def map_test(cuda):
    def call(out, a) -> None:
        local_i = cuda.threadIdx.x
        # Thread i processes element i
        out[local_i] = a[local_i] + 10
    return call
```

This pattern appears in [GPU_puzzlers.py:71-76]() and forms the foundation for all subsequent puzzles.

Sources: [GPU_puzzlers.py:67-86](), [README.md:74-93]()

## Block Management

The next two puzzles teach how to scale computations beyond the limits of a single thread block, which is critical for processing larger datasets.

| Puzzle | Function | Purpose | Key Concepts |
|--------|----------|---------|-------------|
| 6. Blocks | `map_block_test` | Process large arrays with limited threads per block | Block indexing, Global thread ID |
| 7. Blocks 2D | `map_block2D_test` | Process large 2D arrays | 2D block organization |

### Global Thread ID Calculation

A key concept introduced in these puzzles is the global thread ID calculation:

```python
i = cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x
```

This formula appears in [GPU_puzzlers.py:227]() and enables threads to determine their global position across multiple blocks, allowing computations to scale to large datasets.

Sources: [GPU_puzzlers.py:225-246](), [README.md:365-386]()

## Memory Optimization

These puzzles introduce techniques for optimizing memory access patterns, which is crucial for maximizing GPU performance.

| Puzzle | Function | Purpose | Key Concepts |
|--------|----------|---------|-------------|
| 8. Shared Memory | `shared_test` | Use fast shared memory | Shared memory allocation, Thread synchronization |
| 9. Pooling | `pool_test` | Sum the last 3 elements | Data reduction, Sliding window operations |

### Shared Memory Usage Pattern

Shared memory is introduced in the `shared_test` function [GPU_puzzlers.py:301-313]():

```python
def shared_test(cuda):
    def call(out, a, size) -> None:
        shared = cuda.shared.array(TPB, numba.float32)
        i = cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x
        local_i = cuda.threadIdx.x

        if i < size:
            shared[local_i] = a[i]
            cuda.syncthreads()
            
            # Now use the faster shared memory
            out[i] = shared[local_i] + 10
    return call
```

This introduces the critical performance optimization technique of using shared memory to reduce global memory access latency.

Sources: [GPU_puzzlers.py:301-329](), [README.md:499-527]()

## Advanced Algorithms

The final five puzzles apply all previous concepts to implement complex algorithms commonly used in scientific computing and machine learning.

| Puzzle | Function | Purpose | Key Concepts |
|--------|----------|---------|-------------|
| 10. Dot Product | `dot_test` | Compute vector dot product | Reduction operations, Parallel summation |
| 11. 1D Convolution | `conv_test` | Implement 1D convolution | Sliding window, Shared memory tiling |
| 12. Prefix Sum | `sum_test` | Compute running sums | Parallel scan algorithm |
| 13. Axis Sum | `axis_sum_test` | Sum along an axis | Multi-dimensional reduction |
| 14. Matrix Multiply | `mm_oneblock_test` | Multiply matrices | Tiled matrix multiplication |

### Matrix Multiplication Algorithm

The Matrix Multiply puzzle represents the culmination of all concepts, implementing an efficient matrix multiplication algorithm:

```mermaid
graph TD
    subgraph "Matrix Multiplication Algorithm"
        LoadA["1. Load Block of Matrix A<br>into Shared Memory"]
        LoadB["2. Load Block of Matrix B<br>into Shared Memory"]
        Sync1["3. Synchronize Threads"]
        Compute["4. Each Thread Computes<br>Partial Dot Product"]
        Sync2["5. Synchronize Threads"]
        Repeat["6. Repeat for All Blocks"]
        Write["7. Write Result to<br>Output Matrix"]
    end
    
    LoadA --> LoadB --> Sync1 --> Compute --> Sync2 --> Repeat --> Write
```

This algorithm, implemented in [GPU_puzzlers.py:634-645](), demonstrates how to optimize matrix multiplication by minimizing global memory accesses through shared memory usage.

Sources: [GPU_puzzlers.py:634-646](), [README.md:1036-1158]()

## Computational Operations Hierarchy

The puzzles can be organized into a hierarchy of computational operations, illustrating how they progress from simple transformations to complex algorithms.

```mermaid
graph TD
    subgraph "GPU Computational Operations"
        direction TB
        DataTrans["Data Transformations"]
        MemOps["Memory Operations"]
        MathOps["Mathematical Operations"]
    end
    
    subgraph "Data Transformations"
        Map["Map (map_test)"]
        Map2D["Map 2D (map_2D_test)"]
        Zip["Zip (zip_test)"]
        Broadcast["Broadcast (broadcast_test)"]
        Guards["Guards (map_guard_test)"]
    end
    
    subgraph "Memory Operations"
        Blocks["Blocks (map_block_test)"]
        Blocks2D["Blocks 2D (map_block2D_test)"]
        SharedMem["Shared Memory (shared_test)"]
    end
    
    subgraph "Mathematical Operations"
        Reduction["Reduction Operations"]
        LinearAlg["Linear Algebra"]
    end
    
    subgraph "Reduction Operations"
        Pooling["Pooling (pool_test)"]
        AxisSum["Axis Sum (axis_sum_test)"]
        PrefixSum["Prefix Sum (sum_test)"]
    end
    
    subgraph "Linear Algebra"
        Dot["Dot Product (dot_test)"]
        Conv["1D Convolution (conv_test)"]
        MatMul["Matrix Multiplication (mm_oneblock_test)"]
    end
    
    DataTrans --> Map & Map2D & Zip & Broadcast & Guards
    MemOps --> Blocks & Blocks2D & SharedMem
    MathOps --> Reduction & LinearAlg
    Reduction --> Pooling & AxisSum & PrefixSum
    LinearAlg --> Dot & Conv & MatMul
```

Sources: [GPU_puzzlers.py:47-693](), [README.md:55-1158]()

## Thread and Block Indexing Patterns

Throughout the puzzle progression, various thread and block indexing patterns are introduced to organize parallel computation:

| Pattern | Formula | Used In | Purpose |
|---------|---------|---------|---------|
| Thread Index | `local_i = cuda.threadIdx.x` | Map, Zip | Access elements in a single block |
| Global Index | `i = cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x` | Blocks, Shared | Access elements across multiple blocks |
| 2D Thread Index | `local_i = cuda.threadIdx.x`<br>`local_j = cuda.threadIdx.y` | Map 2D, Broadcast | Access 2D array elements in a single block |
| 2D Global Index | `i = cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x`<br>`j = cuda.blockIdx.y * cuda.blockDim.y + cuda.threadIdx.y` | Blocks 2D, Matrix Multiply | Access 2D array elements across multiple blocks |

These patterns form the foundation of GPU programming, enabling efficient parallel data processing across thousands of threads.

Sources: [GPU_puzzlers.py:71-645](), [README.md:74-1158]()

## Progression Strategy

The puzzle progression follows a strategic learning path designed to build GPU programming skills incrementally:

1. **Basic Concepts**: Start with fundamental concepts like thread indexing and element-wise operations
2. **Scaling Up**: Learn how to scale computations beyond single thread blocks
3. **Performance Optimization**: Introduce shared memory and efficient data access patterns
4. **Algorithm Implementation**: Apply all concepts to implement complex algorithms

This careful progression allows learners to gradually build intuition for GPU programming, starting with simple operations and working toward complex algorithms that power modern machine learning and scientific computing.

Sources: [README.md:11-19](), [GPU_puzzlers.py:12-20]()

## Relationship to CUDA Programming Model

The puzzles closely align with NVIDIA's CUDA programming model, introducing concepts that directly map to CUDA's execution hierarchy:

| CUDA Concept | Introduced In | Implementation |
|--------------|---------------|----------------|
| Thread | Map, Zip | `cuda.threadIdx.x` |
| Thread Block | Blocks | `cuda.blockIdx.x`, `cuda.blockDim.x` |
| Grid | Blocks 2D | Multiple blocks in 2D arrangement |
| Shared Memory | Shared Memory | `cuda.shared.array()` |
| Thread Synchronization | Shared Memory | `cuda.syncthreads()` |

This direct mapping to CUDA concepts means that skills learned through these puzzles transfer directly to real-world GPU programming.

Sources: [GPU_puzzlers.py:67-693](), [README.md:74-1158]()

By working through this carefully designed puzzle progression, learners can develop a comprehensive understanding of GPU programming principles, from basic parallelism to complex algorithm optimization techniques, preparing them for real-world GPU programming challenges.

---

