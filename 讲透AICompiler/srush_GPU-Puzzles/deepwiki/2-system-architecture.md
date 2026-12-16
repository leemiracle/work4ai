<!-- source: DeepWiki mcp.deepwiki.com · repo srush/GPU-Puzzles · page 2 System Architecture · fetched 2026-11-17 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.ipynb](GPU_puzzlers.ipynb)
- [GPU_puzzlers.py](GPU_puzzlers.py)
- [GPU_puzzlers_files/GPU_puzzlers_14_1.svg](GPU_puzzlers_files/GPU_puzzlers_14_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_58_1.svg](GPU_puzzlers_files/GPU_puzzlers_58_1.svg)
- [lib.py](lib.py)
- [robot.png](robot.png)

</details>



This page describes the high-level architecture of the GPU Puzzles system, explaining the key components and their relationships that enable an interactive GPU programming learning environment. For specific details about the central class that powers the puzzles, see [CudaProblem Class](#2.1), and for information about how executions are visualized, see [Visualization System](#2.2).

## Overview

The GPU Puzzles system provides an educational platform for teaching GPU programming concepts through interactive puzzles. It combines a Python-based simulation environment for visualization with actual CUDA execution for verification, allowing users to learn GPU programming principles in a hands-on manner.

### System Components Overview

```mermaid
graph TD
    subgraph "User-Facing Components"
        Notebook["GPU_puzzlers.ipynb<br>Main Interactive Notebook"]
        README["README.md<br>Documentation & Instructions"]
    end

    subgraph "Core Implementation"
        GPU_puzzlers["GPU_puzzlers.py<br>Puzzle Definitions"]
        lib["lib.py<br>Execution Engine"]
        CudaProblem["CudaProblem Class<br>Puzzle Infrastructure"]
    end

    Notebook --> GPU_puzzlers
    Notebook --> CudaProblem
    GPU_puzzlers --> CudaProblem
    CudaProblem --> lib
```

Sources: [GPU_puzzlers.ipynb:37-152](), [lib.py:327-458]()

The system architecture consists of the following key components:

1. **User Interface**: The `GPU_puzzlers.ipynb` Jupyter notebook provides an interactive interface where users write and test their solutions.

2. **Puzzle Definitions**: The `GPU_puzzlers.py` file contains the definitions of all puzzles, including reference implementations.

3. **Core Infrastructure**: The `lib.py` file contains the core classes that power the puzzles, including:
   - `CudaProblem`: The central class for puzzle definition, execution, and verification
   - Supporting classes for coordinates, CUDA simulation, and visualization

## Core Classes and Relationships

The system is built around several interrelated classes that handle different aspects of puzzle definition, execution, and visualization:

```mermaid
classDiagram
    class CudaProblem {
        +name: string
        +fn: function
        +inputs: list
        +out: array
        +args: tuple
        +blockspergrid: Coord
        +threadsperblock: Coord
        +spec: function
        +run_cuda() array
        +run_python() dict
        +check() bool
        +show(sparse) SVG
        +score(results) void
    }
    
    class Coord {
        +x: int
        +y: int
        +enumerate() iterator
        +tuple() tuple
    }
    
    class Cuda {
        +blockIdx: Coord
        +blockDim: Coord
        +threadIdx: Coord
        +caches: list
        +shared: Shared
        +syncthreads() void
    }
    
    class Shared {
        +cuda: Cuda
        +array(size, dtype) Table
    }
    
    class Table {
        +name: string
        +array: ndarray
        +incoming: list
        +__getitem__(index) Scalar
        +__setitem__(index, val) void
    }
    
    CudaProblem --> Coord : uses
    CudaProblem ..> Cuda : creates in run_python()
    Cuda *-- Shared : provides
    Shared ..> Table : creates
    CudaProblem --> Table : tracks input/output data
```

Sources: [lib.py:53-83](), [lib.py:86-98](), [lib.py:112-125](), [lib.py:128-165](), [lib.py:327-458]()

### Class Responsibilities

| Class | Primary Responsibility | Key Methods |
|-------|------------------------|-------------|
| `CudaProblem` | Encapsulates a puzzle with its inputs, outputs, and execution parameters | `run_cuda()`, `run_python()`, `check()`, `show()` |
| `Coord` | Represents 2D coordinates for thread and block indices | `enumerate()`, `tuple()` |
| `Cuda` | Simulates the CUDA execution environment | `syncthreads()`, `finish()` |
| `Shared` | Simulates GPU shared memory | `array()` |
| `Table` | Tracks data dependencies for visualization | `__getitem__()`, `__setitem__()` |

Sources: [lib.py:327-458](), [lib.py:86-98](), [lib.py:128-165](), [lib.py:112-125](), [lib.py:53-83]()

## Execution Flow

The system supports two execution modes that work together to provide both visualization and verification:

### Execution Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Notebook as "GPU_puzzlers.ipynb"
    participant CudaProblem
    participant run_python as "run_python()"
    participant run_cuda as "run_cuda()"
    
    User->>Notebook: Implements puzzle solution
    Notebook->>CudaProblem: Creates problem instance
    
    Note over CudaProblem,run_python: Visualization Flow
    CudaProblem->>run_python: Execute for visualization
    run_python-->>CudaProblem: Return execution trace
    CudaProblem->>Notebook: Generate SVG visualization
    
    Note over CudaProblem,run_cuda: Verification Flow
    User->>Notebook: Calls problem.check()
    Notebook->>CudaProblem: Verify solution
    CudaProblem->>run_cuda: Execute on GPU via Numba
    run_cuda-->>CudaProblem: Return GPU results
    CudaProblem->>CudaProblem: Compare with spec using np.testing.assert_allclose()
    CudaProblem-->>Notebook: Return verification result
    Notebook-->>User: Display success/failure
```

Sources: [lib.py:338-345](), [lib.py:347-363](), [lib.py:399-457]()

### Python Execution (Visualization)

The `run_python()` method creates a simulated CUDA environment to track execution:

1. It creates instances of the `Cuda`, `Shared`, and `Table` classes
2. It executes the user's code with this simulation environment
3. It tracks data flow and dependencies between inputs, shared memory, and outputs
4. The `show()` method uses this information to generate SVG diagrams visualizing the execution

### CUDA Execution (Verification)

The `run_cuda()` method executes the code on the actual GPU:

1. It uses Numba's `cuda.jit` to compile the user's Python code to CUDA
2. It executes the compiled code on the GPU with the specified thread and block dimensions
3. The `check()` method compares the GPU results with the expected output from the reference implementation

## Puzzle Structure

Each puzzle in GPU Puzzles follows a consistent structure:

```mermaid
graph TD
    subgraph "Puzzle Definition Pattern"
        spec["spec_function(inputs)<br>Reference implementation"]
        test["test_function(cuda)<br>Template for user solution"]
        problem["CudaProblem instance<br>Links implementation to verification"]
    end
    
    subgraph "User Interaction Methods"
        show["problem.show()<br>Visualize execution"]
        check["problem.check()<br>Verify solution"]
    end
    
    spec --> problem
    test --> problem
    problem --> show
    problem --> check
```

Sources: [GPU_puzzlers.py:67-85](), [GPU_puzzlers.py:97-116]()

A typical puzzle definition includes:

1. A specification function (`spec`) that defines the expected output
2. A test function template that users need to implement
3. A `CudaProblem` instance that connects the test function with inputs, outputs, and execution parameters
4. Methods to visualize the execution (`show()`) and verify the solution (`check()`)

## Educational Progression

The puzzles are organized in a progressive learning path that builds competency in GPU programming concepts:

```mermaid
graph TD
    subgraph "Basic Operations"
        Map["1. Map<br>Single-element processing"]
        Zip["2. Zip<br>Combining elements"]
        Guards["3. Guards<br>Boundary checking"]
        Map2D["4. Map 2D<br>2D data processing"]
        Broadcast["5. Broadcast<br>Data distribution"]
    end

    subgraph "Thread Organization"
        Blocks["6. Blocks<br>Thread block organization"]
        Blocks2D["7. Blocks 2D<br>2D thread organization"]
    end

    subgraph "Memory Management"
        Shared["8. Shared Memory<br>Fast data sharing"]
        Pooling["9. Pooling<br>Data reduction"]
    end
    
    subgraph "Advanced Algorithms"
        Dot["10. Dot Product<br>Vector multiplication"]
        Conv["11. 1D Convolution<br>Sliding window operations"]
        Prefix["12. Prefix Sum<br>Cumulative calculations"]
        Axis["13. Axis Sum<br>Dimensional reduction"]
        MatMul["14. Matrix Multiply<br>Matrix operations"]
    end

    Map --> Zip --> Guards --> Map2D --> Broadcast
    Broadcast --> Blocks --> Blocks2D
    Blocks2D --> Shared --> Pooling
    Pooling --> Dot --> Conv --> Prefix --> Axis --> MatMul
```

Sources: [GPU_puzzlers.py:47-693]()

This progression ensures that users build a solid foundation before advancing to more complex concepts. For more details on the puzzle progression, see [Puzzle Progression](#4).

## Visualization Architecture

The visualization system transforms execution traces into SVG diagrams that illustrate:

```mermaid
flowchart TD
    subgraph "Visualization Process"
        results["run_python() Results"]
        score["score() Method<br>Calculate efficiency metrics"]
        draw["draw_results() Function<br>Generate SVG visualization"]
        svg["SVG Diagram"]
    end
    
    results --> score
    results --> draw
    draw --> svg
    
    subgraph "Visualization Elements"
        threads["Thread visualization<br>(colored circles)"]
        arrays["Array visualization<br>(grid cells)"]
        connections["Data flow connections<br>(arrows)"]
        blocks["Block organization<br>(rectangular groups)"]
    end
    
    draw --> threads
    draw --> arrays
    draw --> connections
    draw --> blocks
```

Sources: [lib.py:167-323](), [lib.py:393-397]()

The visualization shows:
- Thread and block organization
- Input and output arrays
- Shared memory arrays
- Data flow between these elements
- Execution efficiency metrics (global/shared memory reads/writes)

For detailed information about the visualization system, see [Visualization System](#2.2).

## System Integration

The entire system works together to provide a complete educational experience:

1. Users read puzzle instructions in the Jupyter notebook
2. They implement their solution in the provided function template
3. They can visualize their solution execution using `problem.show()`
4. They verify their solution with `problem.check()`
5. Upon success, they progress to the next puzzle with more advanced concepts

This integration of instruction, implementation, visualization, and verification creates an effective learning environment for GPU programming concepts.

Sources: [GPU_puzzlers.ipynb:37-152](), [GPU_puzzlers.py:47-693](), [lib.py:327-458]()

---

