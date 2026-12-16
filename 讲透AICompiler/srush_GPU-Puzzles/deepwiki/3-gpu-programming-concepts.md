<!-- source: DeepWiki mcp.deepwiki.com · repo srush/GPU-Puzzles · page 3 GPU Programming Concepts · fetched 2026-11-17 -->

# GPU Programming Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.py](GPU_puzzlers.py)
- [README.md](README.md)

</details>



This page provides an overview of the fundamental GPU programming concepts taught through the GPU-Puzzles repository. It explains the key architectural elements and programming paradigms that underpin effective GPU computation. For information about how CUDA is implemented using Numba specifically, see [CUDA and Numba](#3.1). For an overview of the puzzle progression, see [Puzzle Progression](#4).

## GPU Computing Architecture

At the core of GPU programming is a massively parallel architecture that differs significantly from traditional CPU computing. Understanding this architecture is essential for writing efficient GPU code.

```mermaid
graph TD
    subgraph "GPU Architecture Hierarchy"
        Grid["Grid"]
        Block["Thread Block"]
        Thread["Thread"]
        
        Grid -->|"Contains multiple"| Block
        Block -->|"Contains multiple"| Thread
    end

    subgraph "Memory Hierarchy"
        GlobalMem["Global Memory<br>(Device Memory)"]
        SharedMem["Shared Memory<br>(Per Block)"]
        RegMem["Register Memory<br>(Per Thread)"]
        
        GlobalMem -->|"Accessible by"| Grid
        SharedMem -->|"Accessible by"| Block
        RegMem -->|"Accessible by"| Thread
    end

    subgraph "CUDA Model in Puzzles"
        CudaThreadIdx["cuda.threadIdx"]
        CudaBlockIdx["cuda.blockIdx"]
        CudaBlockDim["cuda.blockDim"]
        CudaShared["cuda.shared"]
        CudaSync["cuda.syncthreads()"]
    end

    Thread --- CudaThreadIdx
    Block --- CudaBlockIdx
    Block --- CudaBlockDim
    SharedMem --- CudaShared
    SharedMem --- CudaSync
```

Sources: [README.md:57-70](). [GPU_puzzlers.py:220-223]()

### Threads and Thread Indices

In GPU programming, each individual unit of work is performed by a **thread**. Threads can be identified by their indices, which is accessed in the CUDA programming model through `threadIdx`. In the GPU Puzzles, this is represented as `cuda.threadIdx.x` for 1D operations and `cuda.threadIdx.y` for the second dimension in 2D operations.

```mermaid
graph LR
    subgraph "2D Thread Structure"
        direction TB
        Thread0_0["Thread (0,0)"]
        Thread0_1["Thread (0,1)"]
        Thread0_2["Thread (0,2)"]
        Thread1_0["Thread (1,0)"]
        Thread1_1["Thread (1,1)"]
        Thread1_2["Thread (1,2)"]
    end
    
    ProgrammingModel["GPU Programming Model<br>Access via:<br>cuda.threadIdx.x<br>cuda.threadIdx.y"]
    
    Thread0_0 & Thread0_1 & Thread0_2 & Thread1_0 & Thread1_1 & Thread1_2 --- ProgrammingModel
```

Sources: [README.md:69-70](). [GPU_puzzlers.py:73-74](). [GPU_puzzlers.py:163-164]()

### Blocks and Grids

Threads are organized into **blocks**, and blocks are organized into a **grid**. This hierarchical organization is essential because:

1. GPUs have hardware limitations on the number of threads per block (typically 1024)
2. Threads within the same block can communicate through shared memory
3. Blocks can be scheduled independently on different streaming multiprocessors

In the puzzles, blocks are accessed via `cuda.blockIdx` and block dimensions via `cuda.blockDim`.

```mermaid
graph TD
    subgraph "Thread Block Organization"
        Grid["Grid"] 
        Block1["Block (0,0)"]
        Block2["Block (1,0)"]
        Block3["Block (0,1)"]
        Block4["Block (1,1)"]
        
        ThreadsB1["Threads<br>0-511"]
        ThreadsB2["Threads<br>0-511"]
        ThreadsB3["Threads<br>0-511"]
        ThreadsB4["Threads<br>0-511"]
        
        Grid --> Block1 & Block2 & Block3 & Block4
        Block1 --> ThreadsB1
        Block2 --> ThreadsB2
        Block3 --> ThreadsB3
        Block4 --> ThreadsB4
    end

    AccessCode["Accessed in code via:<br>cuda.blockIdx.x, cuda.blockIdx.y<br>cuda.blockDim.x, cuda.blockDim.y"]
    
    Block1 & Block2 & Block3 & Block4 --- AccessCode
```

Sources: [README.md:362-363](). [GPU_puzzlers.py:227-228](). [GPU_puzzlers.py:259-261]()

### Thread Indexing Pattern

A critical pattern in GPU programming is calculating the global index of a thread, which combines the block index and thread index:

```
global_index = blockIdx * blockDim + threadIdx
```

This pattern appears in nearly every GPU kernel and is essential for mapping threads to data. In the puzzles, this pattern is first introduced explicitly in Puzzle 6 (Blocks).

Sources: [README.md:367-368](). [GPU_puzzlers.py:227](). [GPU_puzzlers.py:367-368]()

## Memory Types and Management

GPU programming involves understanding and utilizing different types of memory, each with different scope, lifetime, and performance characteristics.

```mermaid
graph TD
    subgraph "GPU Memory Hierarchy"
        GlobalMem["Global Memory<br>- Accessible by all threads<br>- Slowest<br>- Largest"]
        SharedMem["Shared Memory<br>- Accessible by threads in same block<br>- Faster<br>- Limited size"]
        RegisterMem["Register Memory<br>- Per-thread<br>- Fastest<br>- Very limited"]
        
        GlobalMem --> SharedMem --> RegisterMem
    end
    
    subgraph "Code Representation"
        ArrayIn["Input arrays (a, b)<br>Global Memory"]
        ArrayOut["Output array (out)<br>Global Memory"]
        SharedArr["cuda.shared.array()<br>Shared Memory"]
        LocalVars["Local variables<br>Register Memory"]
    end
    
    GlobalMem --- ArrayIn & ArrayOut
    SharedMem --- SharedArr
    RegisterMem --- LocalVars
```

Sources: [README.md:487-495](). [GPU_puzzlers.py:300-303]()

### Global Memory

Global memory is the main memory visible to all threads on the GPU. In the puzzles, input arrays (`a`, `b`) and output arrays (`out`) reside in global memory. Accessing global memory is relatively slow compared to other memory types.

### Shared Memory

Shared memory is a high-speed memory visible to all threads within the same block. It serves as a programmable cache allowing threads in a block to cooperate and share data efficiently. In the puzzles, shared memory is declared using:

```python
shared = cuda.shared.array(SIZE, numba.float32)
```

The size of shared memory must be known at compile time (constant), and after writing to shared memory, threads must be synchronized using `cuda.syncthreads()` to ensure all threads see the updated values.

Sources: [README.md:488-492](). [GPU_puzzlers.py:301-309]()

### Thread Synchronization

Synchronization between threads is crucial for correct execution, especially when using shared memory. The `cuda.syncthreads()` function creates a barrier where all threads in a block must wait until all other threads in the same block reach the barrier.

Key points about synchronization:
- Only synchronizes threads within the same block
- Essential when threads depend on data written by other threads
- Improper synchronization can lead to race conditions or deadlocks

Sources: [README.md:491-492](). [GPU_puzzlers.py:307-309]()

## Basic GPU Operations

The puzzles introduce several fundamental GPU operations that form the building blocks of more complex algorithms.

```mermaid
flowchart TD
    subgraph "Basic GPU Operations"
        Map["Map<br>One-to-one transformation"]
        Zip["Zip<br>Element-wise combination"]
        Guard["Guards<br>Boundary checking"]
        Map2D["Map 2D<br>Two-dimensional processing"]
        Broadcast["Broadcast<br>Expanding dimensions"]
    end

    subgraph "Code Implementation"
        Thread["Thread<br>cuda.threadIdx.x/y"]
        Block["Block<br>cuda.blockIdx.x/y"]
        BlockDim["Block Dimension<br>cuda.blockDim.x/y"]
        IndexCalc["Global Index Calculation<br>blockIdx * blockDim + threadIdx"]
        BoundaryCheck["Boundary Check<br>if i < size"]
    end

    Map --- Thread
    Zip --- Thread
    Guard --- Thread & BoundaryCheck
    Map2D --- Thread
    Broadcast --- Thread
    Block & BlockDim --- IndexCalc
```

Sources: [README.md:54-180](). [GPU_puzzlers.py:47-210]()

### Map Operations

Map operations apply a function to each element of an array independently. These are perfectly suited for GPU parallelism since each thread can process one element without coordinating with other threads.

In Puzzle 1, each thread adds 10 to an element of array `a`:

```python
def call(out, a) -> None:
    local_i = cuda.threadIdx.x
    # Each thread processes one element
```

Sources: [README.md:54-70](). [GPU_puzzlers.py:71-76]()

### Zip Operations

Zip operations combine corresponding elements from multiple arrays. In Puzzle 2, each thread adds corresponding elements from arrays `a` and `b`:

```python
def call(out, a, b) -> None:
    local_i = cuda.threadIdx.x
    # Each thread combines elements from a and b
```

Sources: [README.md:122-139](). [GPU_puzzlers.py:101-107]()

### Guards for Boundary Checking

A critical concept in GPU programming is handling cases where there are more threads than data elements. In Puzzle 3, guards are introduced to check boundaries:

```python
def call(out, a, size) -> None:
    local_i = cuda.threadIdx.x
    # Thread should only operate if within bounds
```

Sources: [README.md:183-193](). [GPU_puzzlers.py:129-134]()

## Advanced Algorithms

The puzzles progress to more complex algorithms that form the foundation of deep learning and other GPU-accelerated applications.

```mermaid
flowchart TD
    subgraph "Advanced GPU Algorithms"
        Pool["Pooling<br>Local region reduction"]
        Dot["Dot Product<br>Vector multiplication"]
        Conv["1D Convolution<br>Sliding window operation"]
        PrefixSum["Prefix Sum<br>Parallel scan algorithm"]
        MatMul["Matrix Multiplication<br>Block-based computation"]
    end

    subgraph "Key Techniques"
        SharedMem["Shared Memory<br>cuda.shared.array()"]
        Sync["Thread Synchronization<br>cuda.syncthreads()"]
        BlockLevel["Block-level Collaboration"]
        ParallelReduction["Parallel Reduction<br>Tree-based summation"]
        TiledProcessing["Tiled Processing<br>Block-by-block computation"]
    end

    Pool --- SharedMem & Sync
    Dot --- SharedMem & Sync & ParallelReduction
    Conv --- SharedMem & Sync & TiledProcessing
    PrefixSum --- SharedMem & Sync & ParallelReduction
    MatMul --- SharedMem & Sync & TiledProcessing & BlockLevel
```

Sources: [README.md:557-758](). [GPU_puzzlers.py:423-667]()

### Pooling and Reduction

Pooling operations combine multiple input elements into a single output element, such as summing or finding the maximum value in a window. These operations require coordination between threads and typically use shared memory for efficiency.

In Puzzle 9, each thread computes a sum of 3 adjacent elements:

```python
def call(out, a, size) -> None:
    shared = cuda.shared.array(TPB, numba.float32)
    i = cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x
    local_i = cuda.threadIdx.x
    # Load data to shared memory and compute local sums
```

Sources: [README.md:557-597](). [GPU_puzzlers.py:350-373]()

### Convolution

Convolution operations slide a kernel over an input array, computing weighted sums at each position. This is a fundamental operation in image processing and neural networks.

Puzzle 11 implements a 1D convolution:

```python
def call(out, a, b, a_size, b_size) -> None:
    i = cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x
    local_i = cuda.threadIdx.x
    # Load data to shared memory and compute convolution
```

Sources: [README.md:695-789](). [GPU_puzzlers.py:430-490]()

### Parallel Prefix Sum

The parallel prefix sum (scan) algorithm efficiently computes running totals in parallel. This is a key building block for many parallel algorithms. Puzzle 12 implements this algorithm using a tree-based approach:

```python
def call(out, a, size: int) -> None:
    cache = cuda.shared.array(TPB, numba.float32)
    i = cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x
    local_i = cuda.threadIdx.x
    # Implement parallel scan algorithm
```

Sources: [README.md:817-912](). [GPU_puzzlers.py:509-564]()

### Matrix Multiplication

Matrix multiplication is one of the most important operations in deep learning. Puzzle 14 implements an efficient tiled matrix multiplication algorithm:

```python
def call(out, a, b, size: int) -> None:
    a_shared = cuda.shared.array((TPB, TPB), numba.float32)
    b_shared = cuda.shared.array((TPB, TPB), numba.float32)
    i = cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x
    j = cuda.blockIdx.y * cuda.blockDim.y + cuda.threadIdx.y
    local_i = cuda.threadIdx.x
    local_j = cuda.threadIdx.y
    # Load data to shared memory and compute dot products
```

This implementation uses shared memory to store blocks of input matrices, enabling threads in a block to cooperatively compute portions of the output matrix.

Sources: [README.md:1016-1140](). [GPU_puzzlers.py:628-687]()

## Performance Considerations

Efficient GPU programming requires understanding several performance considerations:

| Consideration | Description | Impact |
|---------------|-------------|--------|
| Memory Access Patterns | Coalesced memory access for global memory | Significant performance improvement when threads access consecutive memory addresses |
| Warp Divergence | Threads in a warp taking different execution paths | Performance degradation when threads in the same warp follow different branches |
| Occupancy | Ratio of active warps to maximum possible warps | Higher occupancy typically leads to better latency hiding |
| Shared Memory Bank Conflicts | Multiple threads accessing the same bank | Serializes access, reducing parallel efficiency |
| Thread Synchronization Overhead | Cost of `syncthreads()` | Frequent synchronization points can reduce performance |

The puzzles in the repository implicitly teach these considerations through the implementation of increasingly complex algorithms.

Sources: [README.md:562-563](). [README.md:1021-1026]()

## Conclusion

GPU programming concepts build upon each other, from understanding the basic thread and memory model to implementing complex parallel algorithms. The GPU-Puzzles repository provides a hands-on approach to mastering these concepts through interactive exercises.

For more detailed information about how CUDA is specifically implemented using Numba, refer to [CUDA and Numba](#3.1). To see how these concepts are progressively introduced through the puzzles, see [Puzzle Progression](#4).

---

