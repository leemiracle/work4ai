<!-- source: DeepWiki mcp.deepwiki.com · repo srush/GPU-Puzzles · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.ipynb](GPU_puzzlers.ipynb)
- [README.md](README.md)

</details>



GPU Puzzles is an interactive educational repository designed to teach GPU programming concepts through hands-on coding challenges. Created by Sasha Rush, this repository provides a series of progressively challenging puzzles that allow users to learn GPU programming by directly writing CUDA kernels in a Python-like syntax through Numba.

## Purpose and Scope

The primary goal of GPU Puzzles is to help users gain intuition about GPU programming without being overwhelmed by the complexities of traditional CUDA development. The repository is structured as a series of puzzles that progress from basic operations like map and zip to advanced algorithms such as matrix multiplication. By working through these puzzles, users can gain a practical understanding of GPU programming concepts that form the foundation of modern machine learning systems.

For detailed information about the system's architecture and components, see [System Architecture](#2).

Sources: [README.md:5-9](), [GPU_puzzlers.ipynb:32-36]()

## Educational Approach

Unlike traditional educational materials that begin with concepts and theory, GPU Puzzles adopts a "learn by doing" approach. Users are immediately engaged in coding exercises that directly implement GPU kernels. Each puzzle presents a specific GPU programming challenge with:

1. A clear objective for what the kernel should accomplish
2. Input and output specifications
3. A visualization of the thread/block structure
4. A harness for testing the solution

The exercises use Numba, which allows writing CUDA kernels using Python syntax. While the code looks like Python, it is compiled to actual CUDA code for GPU execution, providing the benefits of CUDA with the accessibility of Python.

Sources: [README.md:11-16](), [GPU_puzzlers.ipynb:45-50]()

## System Architecture

The GPU Puzzles system is built around several key components that work together to provide an interactive learning experience:

```mermaid
graph TD
    subgraph "User Interface"
        Notebook["GPU_puzzlers.ipynb<br>Interactive Jupyter Notebook"]
    end
    
    subgraph "Core Components"
        Puzzlers["GPU_puzzlers.py<br>Puzzle Definitions"]
        CudaProblem["CudaProblem Class<br>Puzzle Infrastructure"]
        lib["lib.py<br>Execution & Visualization"]
    end
    
    Notebook --> Puzzlers
    Notebook --> CudaProblem
    Puzzlers --> CudaProblem
    CudaProblem --> lib
```

**Key Components:**

1. **Interactive Notebook** (`GPU_puzzlers.ipynb`): The main interface where users write code to solve puzzles.
   
2. **CudaProblem Class**: The central infrastructure that:
   - Defines puzzle parameters (thread dimensions, block sizes)
   - Runs user solution code on both Python emulation and CUDA
   - Verifies solutions against expected outputs
   - Visualizes GPU execution patterns

3. **Visualization Engine**: Generates SVG diagrams showing thread organization, data flow, and execution patterns to help users understand how their code operates on the GPU.

Sources: [GPU_puzzlers.ipynb:100-153](), [README.md:11-21]()

## Educational Progression

The puzzles are carefully sequenced to build on each other, introducing new GPU programming concepts at each step:

```mermaid
graph TD
    Start("Start Learning") --> Basic

    subgraph "Basic Operations"
        Basic["1. Map<br>Single-element processing"]
        Zip["2. Zip<br>Combining elements"]
        Guards["3. Guards<br>Boundary checking"]
        Map2D["4. Map 2D<br>2D data processing"]
        Broadcast["5. Broadcast<br>Data distribution"]
    end

    subgraph "Thread Organization"
        Blocks["6. Blocks<br>Managing thread blocks"]
        Blocks2D["7. Blocks 2D<br>2D thread organization"]
    end

    subgraph "Memory Management"
        Shared["8. Shared Memory<br>Fast data sharing"]
        Pooling["9. Pooling<br>Data reduction"]
    end
    
    subgraph "Advanced Algorithms"
        Dot["10. Dot Product<br>Vector multiplication"]
        Conv["11. 1D Convolution<br>Sliding window ops"]
        Prefix["12. Prefix Sum<br>Cumulative calculations"]
        Axis["13. Axis Sum<br>Dimensional reduction"]
        MatMul["14. Matrix Multiply<br>Matrix operations"]
    end

    Basic --> Zip --> Guards --> Map2D --> Broadcast
    Broadcast --> Blocks --> Blocks2D
    Blocks2D --> Shared --> Pooling
    Pooling --> Dot --> Conv --> Prefix --> Axis --> MatMul
```

The puzzles build from fundamental GPU programming concepts to advanced algorithms:

1. **Basic Operations** (Puzzles 1-5): Introduce core concepts like thread indexing, data manipulation, and boundary conditions.
   
2. **Thread Organization** (Puzzles 6-7): Teach how to manage large datasets with limited threads using block structures.
   
3. **Memory Management** (Puzzles 8-9): Cover shared memory usage for improved performance and thread synchronization.
   
4. **Advanced Algorithms** (Puzzles 10-14): Implement complex operations that form the foundation of GPU-accelerated computing in machine learning.

For more details on the specific puzzles, see [Puzzle Progression](#4).

Sources: [GPU_puzzlers.ipynb:184-188](), [GPU_puzzlers.ipynb:384-388](), [GPU_puzzlers.ipynb:484-494]()

## Core Classes and Components

The system is built around the `CudaProblem` class, which encapsulates all aspects of puzzle definition, execution, and verification:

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
    
    class Coord {
        +x: int
        +y: int
    }
    
    CudaProblem -- Coord: uses
    
    class Table {
        +name: string
        +array: ndarray
        +incoming: list
    }
    
    CudaProblem -- Table: tracks data
```

- **CudaProblem**: The main class that defines each puzzle's parameters, runs the solution, and verifies results.
- **Coord**: A simple class for representing 2D coordinates, used to specify thread and block dimensions.
- **Table**: Helps track data dependencies for visualization.

For more implementation details, see [CudaProblem Class](#2.1).

Sources: [GPU_puzzlers.ipynb:149-152](), [GPU_puzzlers.ipynb:324-345]()

## Getting Started

To begin using GPU Puzzles:

1. Open the notebook in Google Colab using the provided link
2. Make a copy of the notebook to your own Google Drive
3. Enable GPU acceleration in Colab settings (`Runtime > Change runtime type > Hardware accelerator > GPU`)
4. Work through the puzzles sequentially, implementing the CUDA kernels as instructed

The notebook includes installation commands for the necessary dependencies and provides detailed instructions for each puzzle.

For detailed setup instructions, see [Getting Started](#6).

Sources: [README.md:23-27](), [GPU_puzzlers.ipynb:73-77]()

## Technical Environment

GPU Puzzles uses:

- **Numba**: A just-in-time compiler that translates Python code to CUDA kernels
- **NumPy**: For array operations in the Python environment
- **Jupyter/Colab**: For the interactive coding environment
- **Visualization libraries**: To render thread/block diagrams and execution patterns

Each puzzle provides a template function where users need to implement specific GPU operations, along with visualization of the thread/block structure and a validation mechanism to check the implementation.

Sources: [README.md:14-16](), [GPU_puzzlers.ipynb:149-152]()

## Conclusion

GPU Puzzles provides a unique, hands-on approach to learning GPU programming by directly implementing CUDA kernels in a Python-like syntax. By working through the progressively challenging puzzles, users can develop practical skills and intuition about GPU programming that form the foundation of modern machine learning systems.

For those who prefer a guided approach, a video walkthrough is available as a companion to the repository.

Sources: [README.md:32](), [GPU_puzzlers.ipynb:51-53]()

---

