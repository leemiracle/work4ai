<!-- source: DeepWiki mcp.deepwiki.com · repo srush/GPU-Puzzles · page 5 Implementation Details · fetched 2026-11-17 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.py](GPU_puzzlers.py)
- [GPU_puzzlers_files/GPU_puzzlers_14_1.svg](GPU_puzzlers_files/GPU_puzzlers_14_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_58_1.svg](GPU_puzzlers_files/GPU_puzzlers_58_1.svg)
- [lib.py](lib.py)
- [robot.png](robot.png)

</details>



This page examines the technical implementation of the GPU Puzzles system, explaining how it executes GPU code, emulates GPU operations for visualization, and verifies solutions. For information about the educational concepts taught through the puzzles, see [GPU Programming Concepts](#3).

## System Architecture Overview

The GPU Puzzles system centers around the `CudaProblem` class, which encapsulates each puzzle and provides methods for execution, verification, and visualization. The system implements two parallel execution paths:

1. Python emulation for visualization and debugging
2. CUDA execution using Numba for performance and validation

```mermaid
graph TD
    subgraph "Core Components"
        CudaProblem["CudaProblem<br>lib.py"]
        run_cuda["run_cuda()<br>lib.py"]
        run_python["run_python()<br>lib.py"]
        check["check()<br>lib.py"]
        show["show()<br>lib.py"]
    end
    
    subgraph "Execution Paths"
        Python["Python Emulation"]
        CUDA["CUDA Execution"]
        Visualization["Visualization"]
        Verification["Verification"]
    end
    
    CudaProblem --> run_python
    run_python --> Python
    Python --> Visualization
    Visualization --> show
    
    CudaProblem --> run_cuda
    run_cuda --> CUDA
    CUDA --> Verification
    Verification --> check
```

Sources: [lib.py:327-457](), [lib.py:338-345](), [lib.py:347-362](), [lib.py:399-457](), [lib.py:393-397]()

## The CudaProblem Class

The `CudaProblem` class is the central component of the system. It defines each puzzle's properties and behaviors:

```mermaid
classDiagram
    class CudaProblem {
        +name: str
        +fn: function
        +inputs: list
        +out: ndarray
        +args: Tuple[int]
        +blockspergrid: Coord
        +threadsperblock: Coord
        +spec: function
        +run_cuda()
        +run_python()
        +check()
        +show()
        +score()
    }
    
    class Coord {
        +x: int
        +y: int
        +enumerate()
        +tuple()
    }
    
    class Cuda {
        +blockIdx: Coord
        +blockDim: Coord
        +threadIdx: Coord
        +caches: list
        +shared: Shared
        +syncthreads()
        +finish()
        +rounds()
    }
    
    class Table {
        +name: string
        +array: ndarray
        +incoming: list
        +__getitem__()
        +__setitem__()
    }
    
    class Shared {
        +array()
    }
    
    CudaProblem --> Coord : uses
    CudaProblem --> Cuda : simulates
    Cuda --> Shared : provides
    Shared --> Table : creates
    CudaProblem --> Table : tracks data
```

The `CudaProblem` class takes several parameters:
- `name`: The puzzle's name
- `fn`: Function containing the GPU kernel to be implemented
- `inputs`: List of input arrays
- `out`: Output array to store results
- `args`: Additional arguments required by the function
- `blockspergrid`: Grid dimensions for CUDA execution
- `threadsperblock`: Block dimensions for CUDA execution
- `spec`: Reference function defining expected output for verification

Sources: [lib.py:327-457](), [lib.py:85-98](), [lib.py:128-164](), [lib.py:53-83](), [lib.py:112-125]()

## Python Emulation System

The Python emulation system creates a simulated CUDA environment to track and visualize GPU operations without actually running code on the GPU.

### Key Components

| Component | Purpose |
|-----------|---------|
| `Cuda` class | Represents the CUDA execution environment with `threadIdx`, `blockIdx`, `blockDim` |
| `Shared` class | Simulates GPU shared memory |
| `Table` class | Tracks data dependencies for visualization |
| `Coord` class | Handles 2D coordinates for thread and block indices |

### Emulation Process

```mermaid
graph TD
    subgraph "Python Emulation Flow"
        Start["Start run_python()"]
        LoopBlocks["Loop through blocks"]
        LoopThreads["Loop through threads"]
        CreateCuda["Create Cuda instance<br>for thread/block"]
        CreateTables["Create Tables<br>for inputs/outputs"]
        RunUserFn["Run user function"]
        TrackDeps["Track data dependencies"]
        StoreResults["Store results"]
        Complete["Return results"]
    end
    
    Start --> LoopBlocks
    LoopBlocks --> LoopThreads
    LoopThreads --> CreateCuda
    CreateCuda --> CreateTables
    CreateTables --> RunUserFn
    RunUserFn --> TrackDeps
    TrackDeps --> StoreResults
    StoreResults --> LoopThreads
    LoopThreads --> LoopBlocks
    LoopBlocks --> Complete
```

The emulation creates a virtual CUDA environment for each thread in each block. For each thread:

1. It creates a `Cuda` instance with the appropriate `threadIdx`, `blockIdx`, and `blockDim` values
2. It wraps input arrays in `Table` objects to track data access
3. It executes the user function, monitoring read/write operations
4. It captures the data dependencies for visualization

The `Cuda` class simulates essential CUDA functionality:
- Thread and block indices via `threadIdx` and `blockIdx`
- Block dimensions via `blockDim`
- Shared memory via the `shared` property
- Thread synchronization via the `syncthreads()` method

Sources: [lib.py:347-362](), [lib.py:128-164](), [lib.py:112-125](), [lib.py:53-83](), [lib.py:85-98]()

## CUDA Execution

The system uses Numba's CUDA JIT compiler to translate Python functions into actual CUDA kernels for GPU execution:

```mermaid
graph TD
    subgraph "CUDA Execution Flow"
        Start["Start run_cuda()"]
        GetFunction["Get user function"]
        ApplyNumba["Apply numba.cuda.jit"]
        ConfigureKernel["Configure kernel<br>with block/grid dimensions"]
        ExecuteKernel["Execute on GPU"]
        ReturnResult["Return result"]
    end
    
    Start --> GetFunction
    GetFunction --> ApplyNumba
    ApplyNumba --> ConfigureKernel
    ConfigureKernel --> ExecuteKernel
    ExecuteKernel --> ReturnResult
```

The `run_cuda` method performs the following steps:
1. Gets the user-provided function
2. Applies Numba's CUDA JIT compiler to transform it into a CUDA kernel
3. Configures the kernel with the appropriate thread and block dimensions
4. Executes the kernel on the GPU
5. Returns the result for verification

The implementation is remarkably concise, as Numba handles most of the complexity of compiling Python to CUDA and managing GPU memory:

```python
def run_cuda(self):
    fn = self.fn
    fn = fn(numba.cuda)
    jitfn = numba.cuda.jit(fn)
    jitfn[self.blockspergrid.tuple(), self.threadsperblock.tuple()](
        self.out, *self.inputs, *self.args
    )
    return self.out
```

Sources: [lib.py:338-345](), [GPU_puzzlers.py:14-22]()

## Visualization System

The visualization system generates interactive SVG diagrams that illustrate GPU operations and data flow:

```mermaid
graph TD
    subgraph "Visualization Process"
        CudaProblem["CudaProblem"]
        RunPython["run_python()"]
        Results["Execution results"]
        Show["show()"]
        Score["score()<br>Calculate metrics"]
        DrawResults["draw_results()"]
        DrawBase["draw_base()<br>Create layout"]
        DrawConnect["draw_connect()<br>Show data flow"]
        DrawCoins["draw_coins()<br>Show threads"]
        SVG["Generate SVG"]
    end
    
    CudaProblem --> RunPython
    RunPython --> Results
    Results --> Show
    Show --> Score
    Show --> DrawResults
    DrawResults --> DrawBase
    DrawResults --> DrawConnect
    DrawResults --> DrawCoins
    DrawResults --> SVG
```

The visualization system:
1. Uses the data dependencies captured during Python emulation
2. Calculates performance metrics like reads and writes
3. Generates SVG diagrams showing:
   - Thread and block organization
   - Data flow between threads and memory
   - Execution pattern of the kernel

The visualization distinguishes between different types of memory operations:
- Global reads: Accessing input arrays
- Global writes: Writing to output arrays
- Shared reads: Reading from shared memory
- Shared writes: Writing to shared memory

This visualization makes abstract GPU concepts concrete, allowing users to see exactly how their code manipulates data across threads and blocks.

Sources: [lib.py:393-397](), [lib.py:365-391](), [lib.py:260-322](), [lib.py:234-239](), [lib.py:220-228](), [lib.py:242-250]()

## Complete Execution Flow

The complete execution flow integrates both emulation and actual GPU execution:

```mermaid
sequenceDiagram
    participant User
    participant CudaProblem
    participant PythonEmulation
    participant Visualization
    participant NumbaCompiler
    participant GPU
    
    User->>CudaProblem: Create problem with function
    User->>CudaProblem: Call show()
    CudaProblem->>PythonEmulation: run_python()
    PythonEmulation->>CudaProblem: Return emulation results
    CudaProblem->>Visualization: Generate visualization
    Visualization->>User: Display SVG diagram
    
    User->>CudaProblem: Call check()
    CudaProblem->>NumbaCompiler: Compile function
    NumbaCompiler->>GPU: Execute kernel
    GPU->>CudaProblem: Return results
    CudaProblem->>CudaProblem: Compare with spec
    CudaProblem->>User: Display success/failure
```

This dual-path approach provides several benefits:
1. **Debugging**: Developers can visualize execution before running on the GPU
2. **Education**: Users can see exactly how GPU parallelism works
3. **Verification**: Solutions can be automatically checked against specifications
4. **Performance**: Real metrics can be calculated from actual execution

Sources: [lib.py:327-457](), [lib.py:338-345](), [lib.py:347-362](), [lib.py:399-457](), [lib.py:393-397]()

## Performance Metrics

The system tracks and reports key performance metrics for each puzzle solution:

| Metric | Description |
|--------|-------------|
| Global Reads | Number of reads from global memory per thread |
| Global Writes | Number of writes to global memory per thread |
| Shared Reads | Number of reads from shared memory per thread |
| Shared Writes | Number of writes to shared memory per thread |

These metrics help users understand the efficiency of their implementations, as minimizing global memory access is a key optimization technique in GPU programming.

The `score` method analyzes the execution trace from Python emulation to calculate these metrics, providing immediate feedback on solution quality.

Sources: [lib.py:365-391]()

## Implementation Details Summary

The GPU Puzzles system effectively bridges the gap between abstract GPU concepts and practical implementation through:

1. A dual execution approach that enables both visualization and actual GPU execution
2. A sophisticated Python emulation system that tracks data dependencies
3. Integration with Numba for seamless Python-to-CUDA compilation
4. An interactive visualization system that makes GPU operations tangible
5. Automatic verification of solutions against specifications

This design makes it possible to learn GPU programming concepts interactively, with immediate visual feedback and performance metrics.

---

