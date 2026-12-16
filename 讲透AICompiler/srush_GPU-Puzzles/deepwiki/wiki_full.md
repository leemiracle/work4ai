# Page: Overview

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

# Page: System Architecture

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

# Page: CudaProblem Class

# CudaProblem Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers_files/GPU_puzzlers_14_1.svg](GPU_puzzlers_files/GPU_puzzlers_14_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_58_1.svg](GPU_puzzlers_files/GPU_puzzlers_58_1.svg)
- [README.md](README.md)
- [lib.py](lib.py)
- [robot.png](robot.png)

</details>



The `CudaProblem` class is the core infrastructure component of the GPU-Puzzles system, providing the foundation for defining, executing, visualizing, and validating GPU programming puzzles. It serves as a bridge between user-written CUDA kernel functions and their execution and visualization, enabling an interactive learning experience without requiring users to handle low-level GPU programming details.

## Class Structure

The `CudaProblem` class encapsulates all the necessary components for a GPU programming puzzle:

```mermaid
classDiagram
    class CudaProblem {
        +name: str
        +fn: function
        +inputs: list
        +out: array
        +args: Tuple[int]
        +blockspergrid: Coord
        +threadsperblock: Coord
        +spec: function
        +run_cuda()
        +run_python()
        +score()
        +show()
        +check()
    }
    
    class Coord {
        +x: int
        +y: int
        +enumerate()
        +tuple()
    }
    
    class Cuda {
        +threadIdx
        +blockIdx
        +blockDim
        +shared
        +syncthreads()
        +finish()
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

Sources: [lib.py:328-336](), [lib.py:85-98](), [lib.py:128-164](), [lib.py:53-83](), [lib.py:112-125]()

## Attributes

The `CudaProblem` class is defined with these key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Identifier for the puzzle (e.g., "Map", "Zip") |
| `fn` | `function` | User-defined function to be executed on the GPU |
| `inputs` | `list` | List of NumPy arrays representing input data |
| `out` | `array` | NumPy array for storing the output |
| `args` | `tuple` | Additional arguments to pass to the function (default: empty tuple) |
| `blockspergrid` | `Coord` | Dimensions of the grid of blocks (default: 1×1) |
| `threadsperblock` | `Coord` | Dimensions of each block of threads (default: 1×1) |
| `spec` | `function` | Reference implementation for validating the solution |

Sources: [lib.py:328-336]()

## Methods

### run_cuda()

This method compiles and executes the user's function on the GPU:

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

The method:
1. Takes the user function
2. Passes the `numba.cuda` module to it
3. Compiles it using Numba's JIT compiler
4. Executes it with the specified block and grid dimensions
5. Returns the output array

Sources: [lib.py:338-346]()

### run_python()

This method simulates the execution of the user's function in Python for visualization:

```python
def run_python(self):
    results = {}
    fn = self.fn
    for _, block in self.blockspergrid.enumerate():
        results[block] = {}
        for tt, pos in self.threadsperblock.enumerate():
            # Create Tables for inputs and output
            # Execute function for each thread
            # Track results
    return results
```

The method:
1. Iterates over each block in the grid
2. Iterates over each thread in each block
3. Creates `Table` objects to track inputs and outputs
4. Executes the function for each thread position
5. Returns a structured result for visualization

Sources: [lib.py:347-363]()

### score()

This method analyzes the memory access patterns of the solution:

```python
def score(self, results):
    # Count global reads, global writes, shared reads, shared writes
    # Print a table with the results
```

The method counts and reports:
- Global memory reads
- Global memory writes
- Shared memory reads
- Shared memory writes

This helps users understand the efficiency of their solution from a memory access perspective.

Sources: [lib.py:365-391]()

### show()

This method visualizes the execution of the user's function:

```python
def show(self, sparse=False):
    results = self.run_python()
    self.score(results)
    return draw_results(results, self.name,
                        self.threadsperblock.x, self.threadsperblock.y, sparse)
```

The method:
1. Runs the Python simulation
2. Calculates memory access statistics
3. Generates and displays a visualization showing data flow

Sources: [lib.py:393-397]()

### check()

This method validates whether the user's solution produces the correct output:

```python
def check(self):
    x = self.run_cuda()
    y = self.spec(*self.inputs)
    try:
        np.testing.assert_allclose(x, y)
        print("Passed Tests!")
        # Display success animation
    except AssertionError:
        print("Failed Tests.")
        print("Yours:", x)
        print("Spec :", y)
```

The method:
1. Runs the user's function using actual CUDA execution
2. Runs the specification function with the same inputs
3. Compares the results
4. Displays a success or failure message

Sources: [lib.py:399-458]()

## Execution Flow

The following diagram illustrates how the `CudaProblem` class orchestrates the execution and validation of GPU puzzles:

```mermaid
sequenceDiagram
    participant User
    participant Problem as CudaProblem
    participant Python as Python Simulation
    participant JIT as Numba JIT
    participant GPU as CUDA GPU
    
    User->>Problem: Create problem with function & inputs
    User->>Problem: show()
    Problem->>Python: run_python()
    Python-->>Problem: simulation results
    Problem->>Problem: score(results)
    Problem-->>User: visualization of execution
    
    User->>Problem: check()
    Problem->>JIT: Compile function with numba.cuda.jit
    JIT->>GPU: Execute compiled function
    GPU-->>Problem: result
    Problem->>Problem: Compare with spec output
    Problem-->>User: Success/Failure message
```

The execution flow involves:
1. **Problem Creation**: The user creates a `CudaProblem` with their solution function
2. **Visualization**: The `show()` method simulates execution for visualization
3. **Validation**: The `check()` method runs the solution on the GPU and verifies the output

Sources: [lib.py:338-458](), [README.md:90-115]()

## Supporting Classes

The `CudaProblem` class relies on several supporting classes:

### Coord

The `Coord` class represents 2D coordinates for the CUDA grid and block dimensions:

```python
@dataclass(frozen=True, eq=True)
class Coord:
    x: int
    y: int

    def enumerate(self):
        # Generates all (index, coord) pairs in the range
    
    def tuple(self):
        return (self.x, self.y)
```

Sources: [lib.py:85-98]()

### Cuda

The `Cuda` class simulates the CUDA programming model in Python:

```python
class Cuda:
    blockIdx: Coord  # Current block index
    blockDim: Coord  # Block dimensions
    threadIdx: Coord # Current thread index
    caches: list     # Shared memory caches
    shared: Shared   # Shared memory manager
    
    def syncthreads(self):
        # Simulates CUDA's __syncthreads()
    
    def finish(self):
        # Finalizes the execution state
```

This class provides thread and block indices and shared memory functionality that mimics actual CUDA execution.

Sources: [lib.py:128-164]()

### Table

The `Table` class tracks data movement for visualization:

```python
class Table:
    name: str         # Table name (e.g., "a", "out")
    incoming: list    # List of data dependencies
    array: ndarray    # Underlying NumPy array
    
    def __getitem__(self, index):
        # Handles reading from the array
    
    def __setitem__(self, index, val):
        # Handles writing to the array and tracks dependencies
```

The `Table` class records which input values contribute to each output value, enabling the visualization of data flow.

Sources: [lib.py:53-83]()

### Shared

The `Shared` class simulates GPU shared memory:

```python
class Shared:
    def __init__(self, cuda):
        self.cuda = cuda
    
    def array(self, size, ig):
        # Creates a shared memory array
```

This class allows simulating the shared memory functionality in CUDA, which is crucial for many GPU optimization patterns.

Sources: [lib.py:112-125]()

## System Integration

The `CudaProblem` class serves as the central component in the GPU Puzzles system:

```mermaid
flowchart TD
    subgraph "User Interface"
        Notebook["Jupyter Notebook"]
    end
    
    subgraph "Core Components"
        CP["CudaProblem Class"]
        Puzzles["GPU_puzzlers.py<br>Puzzle Definitions"]
        
        subgraph "Execution & Visualization"
            PySim["Python Simulation"]
            CUDA["CUDA Execution"]
            Viz["Visualization Engine"]
        end
    end
    
    Notebook --> CP
    Notebook --> Puzzles
    Puzzles --> CP
    CP --> PySim
    CP --> CUDA
    PySim --> Viz
    Viz --> Notebook
```

Integration flow:
1. Users interact with puzzles through a Jupyter notebook
2. Each puzzle is defined as a `CudaProblem` instance
3. The `CudaProblem` handles both simulation (for visualization) and actual CUDA execution (for validation)
4. Results are displayed back to the user in the notebook

Sources: [README.md:11-20](), [README.md:74-115]()

## Example Usage

Here's an example of how a simple puzzle is defined and used with `CudaProblem`:

```python
def map_spec(a):
    return a + 10  # The expected output

def map_test(cuda):
    def call(out, a) -> None:
        local_i = cuda.threadIdx.x
        # User implementation goes here
        out[local_i] = a[local_i] + 10
    return call

SIZE = 4
out = np.zeros((SIZE,))
a = np.arange(SIZE)
problem = CudaProblem(
    "Map", map_test, [a], out, threadsperblock=Coord(SIZE, 1), spec=map_spec
)
problem.show()  # Visualize execution
problem.check() # Validate solution
```

In this example:
1. `map_spec` defines the expected behavior (adding 10 to each element)
2. `map_test` contains the user's CUDA implementation
3. A `CudaProblem` is created with these functions, input data, and output array
4. The `show()` method visualizes the execution
5. The `check()` method validates the solution

Sources: [README.md:74-115]()

## Summary

The `CudaProblem` class is the foundation of the GPU-Puzzles learning system, providing:

1. A structured way to define GPU programming puzzles
2. Execution of user code on the GPU via Numba
3. Simulation of CUDA execution for visualization
4. Analysis of memory access patterns
5. Validation of solution correctness

By handling the complexities of GPU execution and visualization, it allows users to focus on learning GPU programming concepts through hands-on problem solving.

---

# Page: Visualization System

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers_files/GPU_puzzlers_14_1.svg](GPU_puzzlers_files/GPU_puzzlers_14_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_17_1.svg](GPU_puzzlers_files/GPU_puzzlers_17_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_28_1.svg](GPU_puzzlers_files/GPU_puzzlers_28_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_50_1.svg](GPU_puzzlers_files/GPU_puzzlers_50_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_58_1.svg](GPU_puzzlers_files/GPU_puzzlers_58_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_64_1.svg](GPU_puzzlers_files/GPU_puzzlers_64_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_73_1.svg](GPU_puzzlers_files/GPU_puzzlers_73_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_76_1.svg](GPU_puzzlers_files/GPU_puzzlers_76_1.svg)
- [lib.py](lib.py)
- [robot.png](robot.png)

</details>



The GPU-Puzzles visualization system provides graphical representations of GPU kernel executions to help users understand how threads access and transform data. This system makes parallel execution patterns visible, enabling easier debugging and comprehension of GPU operations. The visualizations track data dependencies and show the flow of information between different memory locations and threads.

## Core Components

The visualization system is built around several key classes that track data flow and render visual elements.

```mermaid
classDiagram
    class Table {
        +name: string
        +array: ndarray
        +incoming: list
        +__getitem__()
        +__setitem__()
    }
    
    class Scalar {
        +location: tuple
        +__mul__()
        +__add__()
    }
    
    class ScalarHistory {
        +last_fn: string
        +inputs: list
        +__add__()
    }
    
    class Cuda {
        +blockIdx: Coord
        +blockDim: Coord
        +threadIdx: Coord
        +caches: list
        +shared: Shared
        +syncthreads()
        +finish()
    }
    
    class Shared {
        +cuda: Cuda
        +array()
    }
    
    class CudaProblem {
        +name: string
        +fn: function
        +inputs: list
        +out: array
        +show()
        +run_python()
    }
    
    CudaProblem --> Cuda: "creates"
    Cuda --> Shared: "has"
    Table --> Scalar: "returns"
    Scalar --> ScalarHistory: "creates"
    Table ..> ScalarHistory: "tracks"
```

Sources: [lib.py:13-165]()

### Data Tracking Classes

The visualization system tracks data flow through three primary classes:

1. **Table** [lib.py:53-83](): Represents a data array and tracks operations performed on it. Each table has a name, the underlying array, and an `incoming` list that records operations.

2. **Scalar** [lib.py:30-51](): Represents a single value with a location (array name and indices). When operations like addition or multiplication are performed, the scalar creates a `ScalarHistory`.

3. **ScalarHistory** [lib.py:13-28](): Tracks the operations that produced a scalar value, maintaining a record of the operation type and input values.

When a kernel reads or writes data, these classes record the operations, building a complete record of data dependencies for visualization.

Sources: [lib.py:13-83]()

### Execution Simulation Classes

To track operations accurately, the system simulates CUDA execution:

1. **Cuda** [lib.py:128-164](): Simulates the CUDA execution environment, providing access to thread and block indices and synchronization primitives.

2. **Shared** [lib.py:112-125](): Simulates shared memory in CUDA, allowing threads within a block to share data.

3. **Coord** [lib.py:85-99](): Represents 2D coordinates for block and thread indices, with utility methods for enumeration.

These classes work together to emulate a CUDA runtime environment in Python, allowing precise tracking of how threads access and modify data.

Sources: [lib.py:85-164]()

## Visualization Process Flow

The visualization process follows a structured flow from execution to rendering:

```mermaid
flowchart TD
    A["CudaProblem.show()"] --> B["run_python()"]
    B --> C["Track Memory Operations"]
    B --> C1["Record thread accesses"]
    C1 --> C2["Build dependency graph"]
    C --> D["Create Tables with Dependencies"]
    D --> E["draw_results()"]
    E --> F["draw_base()"]
    F --> G["draw_connect()"]
    G --> H["Final SVG Visualization"]
    
    subgraph "Memory Tracking"
    C
    C1
    C2
    D
    end
    
    subgraph "Visualization Rendering"
    E
    F
    G
    H
    end
```

Sources: [lib.py:347-397](), [lib.py:260-322]()

The visualization process consists of these key steps:

1. **Execution Simulation**: The `run_python` method [lib.py:347-362]() simulates the kernel execution for each block and thread, recording all memory accesses.

2. **Dependency Tracking**: As each thread executes, the system tracks:
   - Which locations are read from (inputs to operations)
   - Which locations are written to (outputs of operations)
   - The relationships between reads and writes (data dependencies)

3. **Visual Element Creation**: The `draw_base` function [lib.py:234-239]() creates the basic structure showing inputs, shared memory tables, and outputs.

4. **Connection Drawing**: The `draw_connect` function [lib.py:222-229]() adds lines showing data flow between elements based on the recorded dependencies.

5. **Final Assembly**: The `draw_results` function [lib.py:260-322]() assembles all elements into a complete SVG visualization.

Sources: [lib.py:234-322](), [lib.py:347-362]()

## Visual Elements and Representation

The visualization uses specific graphical elements to represent different aspects of GPU execution:

```mermaid
flowchart TD
    A["VisualizationComponents"] --> B["ThreadRepresentation"]
    A --> C["DataTables"]
    A --> D["Connections"]
    A --> E["BlockOrganization"]
    
    B --> B1["CirclesWithRobotIcons"]
    B --> B2["ThreadPositionIndicators"]
    
    C --> C1["InputTables"]
    C --> C2["SharedMemoryTables"]
    C --> C3["OutputTables"]
    
    D --> D1["DataFlowLines"]
    D --> D2["AccessPoints"]
    
    E --> E1["BlockContainers"]
    E --> E2["BlockLabels"]
```

Sources: [lib.py:242-256](), [lib.py:176-210]()

### Thread Representation

Threads are visualized as circles with robot icons. Each thread has a unique position indicator based on its thread index within the block:

```
+-------+-------+-------+
|       |       |       |
|   0   |   1   |   2   |
|       |       |       |
+-------+-------+-------+
|       |       |       |
|   3   |   4   |   5   |
|       |       |       |
+-------+-------+-------+
|       |       |       |
|   6   |   7   |   8   |
|       |       |       |
+-------+-------+-------+
```

The `draw_coins` function [lib.py:242-250]() creates these thread icons and positions them according to their thread indices.

Sources: [lib.py:242-250]()

### Data Tables

Data tables represent arrays that threads read from and write to:

1. **Input Tables**: Show the initial data provided to the kernel
2. **Shared Memory Tables**: Show data in shared memory, which changes as the kernel executes
3. **Output Tables**: Show the result data produced by the kernel

Each cell in a table represents a memory location, and the `draw_table` function [lib.py:212-219]() creates these visual representations.

Sources: [lib.py:176-187](), [lib.py:212-219]()

### Data Flow Connections

Connections show how data flows between memory locations and threads:

1. **Read Operations**: Lines connecting from memory locations to thread positions
2. **Write Operations**: Lines connecting from thread positions to memory locations
3. **Data Dependencies**: Patterns showing which operations depend on which data

The `myconnect` function [lib.py:190-210]() draws these connections based on the recorded dependencies in the `incoming` list of each `Table`.

Sources: [lib.py:190-210](), [lib.py:222-229]()

### Block Organization

GPU threads execute in blocks, and the visualization reflects this organization:

1. **Block Containers**: Rectangles grouping threads that execute in the same block
2. **Block Labels**: Text identifiers showing the block's coordinates
3. **Block Arrangement**: The overall layout showing how blocks relate to each other

This organization is handled by the `draw_results` function [lib.py:260-322](), which arranges blocks according to their grid position.

Sources: [lib.py:260-322]()

## Performance Analysis

The visualization system also provides quantitative analysis of kernel performance characteristics:

```
# Matrix Multiplication (Simple)
 
Score (Max Per Thread):
| Global Reads | Global Writes | Shared Reads | Shared Writes |
|           2 |            1 |            0 |             0 | 
```

The `score` method [lib.py:366-391]() analyzes memory access patterns and reports metrics such as:

1. **Global Reads**: Number of reads from global memory per thread
2. **Global Writes**: Number of writes to global memory per thread
3. **Shared Reads**: Number of reads from shared memory per thread
4. **Shared Writes**: Number of writes to shared memory per thread

These metrics help users understand the memory access efficiency of their kernels.

Sources: [lib.py:366-391]()

## Usage

To visualize a CUDA kernel, you create a `CudaProblem` instance and call its `show` method:

```python
problem = CudaProblem(
    name="Example",
    fn=my_kernel,
    inputs=[input_array],
    out=output_array,
    blockspergrid=Coord(1, 1),
    threadsperblock=Coord(3, 3)
)
problem.show()
```

The visualization system will:

1. Execute the kernel using Python simulation
2. Track all memory accesses and data dependencies
3. Generate a visual representation showing threads, data flow, and memory access patterns
4. Display the resulting SVG visualization

This visualization makes it possible to see complex parallel execution patterns that would otherwise be invisible.

Sources: [lib.py:393-397]()

## Example Visualizations

The system produces different visualizations depending on the GPU operation being performed:

### Simple Map Operation

For a simple map operation (applying a function to each element):

- Each thread reads from one input location
- Each thread writes to one output location
- No shared memory or inter-thread communication

This creates a straightforward visualization with direct connections from input to output.

Sources: [GPU_puzzlers_files/GPU_puzzlers_14_1.svg]()

### 2D Map Operation

For operations on 2D data (like image processing):

- Threads are arranged in a 2D grid
- Each thread processes one element in the 2D array
- Connections show the mapping from input to output locations

Sources: [GPU_puzzlers_files/GPU_puzzlers_28_1.svg]()

### Reduction Operations

For reduction operations (like summing an array):

- Multiple threads read from different input locations
- Results are combined (reduced) into fewer output values
- Connections converge to show the reduction pattern

Sources: [GPU_puzzlers_files/GPU_puzzlers_58_1.svg]()

### Convolution Operations

For convolution operations:

- Each thread reads from multiple overlapping input locations
- Each thread writes to one output location
- Complex connection patterns show the sliding window access

Sources: [GPU_puzzlers_files/GPU_puzzlers_50_1.svg]()

### Matrix Multiplication

For matrix multiplication:

- Each thread reads from multiple rows and columns
- Each thread computes one output element
- Dense connection patterns show the complex data access

Sources: [GPU_puzzlers_files/GPU_puzzlers_76_1.svg]()

These visualizations help users understand the data access patterns and thread cooperation in different GPU algorithms, making complex parallel operations more intuitive.

---

# Page: GPU Programming Concepts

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

# Page: CUDA and Numba

# CUDA and Numba

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.py](GPU_puzzlers.py)
- [README.md](README.md)

</details>



This page explains how the GPU-Puzzles repository uses Numba to translate Python code into CUDA kernels for GPU execution. It covers the fundamental relationship between Python, Numba, and CUDA in the codebase, as well as the core CUDA programming concepts that are taught through the puzzles. For information about the progression of GPU programming puzzles, see [Puzzle Progression](#4).

## Purpose and Role of Numba and CUDA

GPU Puzzles uses Numba as a bridge between Python and CUDA programming. While the code appears to be written in Python, it is compiled by Numba directly into CUDA kernels that execute on the GPU. This approach allows users to learn and write low-level GPU code without leaving the Python ecosystem.

```mermaid
flowchart LR
    subgraph "User Writes"
        PythonLike["Python-like Code"]
    end
    
    subgraph "Behind the Scenes"
        Numba["Numba JIT Compiler"]
        CUDA["CUDA Kernel"]
        GPU["GPU Execution"]
    end
    
    PythonLike --> Numba
    Numba --> CUDA
    CUDA --> GPU
```

Sources: [README.md:14-16](), [GPU_puzzlers.py:15-17]()

## CUDA Programming Model in GPU-Puzzles

The CUDA programming model in GPU-Puzzles follows NVIDIA's parallel computing platform, which is organized around several key abstractions:

```mermaid
flowchart TD
    CUDA["CUDA Programming Model"]
    
    CUDA --> Threads["Threads"]
    CUDA --> Blocks["Thread Blocks"]
    CUDA --> Grid["Grid of Blocks"]
    CUDA --> Memory["Memory Hierarchy"]
    
    Threads --> ThreadIdx["cuda.threadIdx.x/y/z"]
    Blocks --> BlockIdx["cuda.blockIdx.x/y/z"]
    Blocks --> BlockDim["cuda.blockDim.x/y/z"]
    
    Memory --> Global["Global Memory"]
    Memory --> Shared["Shared Memory<br>cuda.shared.array()"]
    Memory --> Sync["Synchronization<br>cuda.syncthreads()"]
```

### Threads and Thread Indexing

In CUDA, each parallel task is executed by a thread. Threads are the basic unit of parallel execution in the CUDA model. In the GPU-Puzzles codebase:

- `cuda.threadIdx.x` and `cuda.threadIdx.y` are used to identify the current thread within a block
- Each thread typically processes one element of data

Example from Map puzzle:
```python
def call(out, a) -> None:
    local_i = cuda.threadIdx.x
    # Each thread processes one array element
```

Sources: [GPU_puzzlers.py:72-74](), [README.md:70-71]()

### Thread Blocks and Grid Organization

Threads are organized into blocks, and blocks are organized into a grid:

- `cuda.blockIdx.x` identifies the current block
- `cuda.blockDim.x` provides the size of the block (number of threads)
- The global thread index is computed as: `cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x`

```mermaid
graph TD
    subgraph "GPU Execution Hierarchy"
        Grid["Grid"]
        Block1["Block (0,0)"]
        Block2["Block (1,0)"]
        Block3["Block (0,1)"]
        Block4["Block (1,1)"]
        
        Thread11["Thread (0,0)"]
        Thread12["Thread (1,0)"]
        Thread13["Thread (0,1)"]
        Thread14["Thread (1,1)"]
        
        Grid --> Block1
        Grid --> Block2
        Grid --> Block3
        Grid --> Block4
        
        Block1 --> Thread11
        Block1 --> Thread12
        Block1 --> Thread13
        Block1 --> Thread14
    end
```

The repository progressively introduces these concepts:
1. Simple 1D thread indexing (Puzzles 1-3)
2. 2D thread indexing (Puzzles 4-5)
3. Block organization (Puzzles 6-7)

Sources: [GPU_puzzlers.py:226-228](), [README.md:359-361]()

### Memory Model

CUDA provides different types of memory with varying performance characteristics:

1. **Global Memory**: Accessible by all threads, but slow
2. **Shared Memory**: Fast memory accessible within a thread block
3. **Thread Synchronization**: Required when threads in a block need to coordinate

```python
shared = cuda.shared.array(TPB, numba.float32)
# Write to shared memory
shared[local_i] = value
# Ensure all threads have written to shared memory
cuda.syncthreads()
# Now safely read from shared memory
```

Sources: [GPU_puzzlers.py:300-309](), [README.md:487-492]()

## Numba's CUDA Implementation

Numba provides a Python interface to CUDA through its `numba.cuda` module. The key components used in GPU-Puzzles are:

```mermaid
classDiagram
    class cuda {
        +threadIdx
        +blockIdx
        +blockDim
        +gridDim
        +shared
        +syncthreads()
    }
    
    class threadIdx {
        +x
        +y
        +z
    }
    
    class blockIdx {
        +x
        +y
        +z
    }
    
    class blockDim {
        +x
        +y
        +z
    }
    
    class shared {
        +array()
    }
    
    cuda --> threadIdx
    cuda --> blockIdx
    cuda --> blockDim
    cuda --> shared
```

### Python to CUDA Translation

Numba translates Python functions into CUDA kernels through just-in-time (JIT) compilation. In GPU-Puzzles, this is structured as:

1. A Python function that takes a `cuda` object and returns a `call` function
2. The inner `call` function becomes the CUDA kernel
3. The `CudaProblem` class handles the compilation and execution

```python
def map_test(cuda):
    def call(out, a) -> None:
        local_i = cuda.threadIdx.x
        # Kernel implementation here

    return call
```

Sources: [GPU_puzzlers.py:71-76](), [README.md:78-83]()

## Python-to-CUDA Restrictions

An important aspect of writing CUDA kernels with Numba is understanding the restrictions compared to regular Python:

| Python Feature | Availability in CUDA | Reason |
|----------------|----------------------|--------|
| Standard libraries | Limited | Most Python libraries can't be compiled to CUDA |
| List comprehensions | Not available | Requires dynamic memory allocation |
| Dynamic types | Limited | CUDA code is statically typed |
| NumPy operations | Limited subset | Must be translatable to CUDA equivalents |
| Python classes | Not available | CUDA doesn't support object-oriented features |
| Dynamic memory allocation | Not available | Memory must be pre-allocated |

Sources: [README.md:60-62](), [GPU_puzzlers.py:53-60]()

## Kernel Execution Configuration

When launching a CUDA kernel, the execution configuration specifies how threads and blocks are organized:

```python
problem = CudaProblem(
    "Map", map_test, [a], out, 
    threadsperblock=Coord(SIZE, 1),  # Thread block dimensions
    spec=map_spec
)
```

For more complex problems, blocks-per-grid is also specified:

```python
problem = CudaProblem(
    "Blocks",
    map_block_test,
    [a],
    out,
    [SIZE],
    threadsperblock=Coord(4, 1),     # Thread block dimensions
    blockspergrid=Coord(3, 1),       # Grid dimensions
    spec=map_spec,
)
```

Sources: [GPU_puzzlers.py:82-84](), [GPU_puzzlers.py:236-245]()

## CUDA Kernel Development Pattern

The repository teaches a specific pattern for developing CUDA kernels:

1. **Thread Indexing**: Calculate the global index of the current thread
2. **Memory Access**: Load data from global to shared memory (if using shared memory)
3. **Synchronization**: Ensure all threads have loaded data with `cuda.syncthreads()`
4. **Computation**: Perform the required calculation
5. **Write Result**: Store the result back to global memory

This pattern is consistently used across all puzzles in the repository, with increasing complexity as new concepts are introduced.

```mermaid
sequenceDiagram
    participant Thread as "CUDA Thread"
    participant Shared as "Shared Memory"
    participant Global as "Global Memory"
    
    Thread->>Global: 1. Read input data
    Thread->>Shared: 2. Store in shared memory
    Thread->>Thread: 3. Synchronize threads
    Thread->>Shared: 4. Read data (fast access)
    Thread->>Thread: 5. Perform computation
    Thread->>Global: 6. Write result
```

Sources: [GPU_puzzlers.py:300-313](), [README.md:501-508]()

## Advanced CUDA Patterns

As the puzzles progress, more advanced CUDA patterns are introduced:

1. **Reduction Operations**: Efficiently combining multiple values (dot product, sum)
2. **Parallel Prefix Sum**: Calculating cumulative sums in parallel
3. **Convolution**: Sliding window operations with shared memory optimization
4. **Matrix Multiplication**: Optimized block-based matrix multiplication

These patterns demonstrate how to efficiently implement common algorithms on the GPU by properly utilizing CUDA's execution and memory models.

Sources: [GPU_puzzlers.py:390-400](), [GPU_puzzlers.py:430-447](), [GPU_puzzlers.py:629-644]()

## Summary

In GPU-Puzzles, Numba provides a Python interface to CUDA programming that enables learning GPU programming concepts without leaving the Python ecosystem. The puzzles progressively introduce CUDA concepts such as thread indexing, block organization, shared memory usage, and synchronization, all through a Python-like syntax that Numba compiles into efficient CUDA kernels.

---

# Page: Puzzle Progression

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

# Page: Basic Operations

# Basic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.py](GPU_puzzlers.py)
- [GPU_puzzlers_files/GPU_puzzlers_101_1.svg](GPU_puzzlers_files/GPU_puzzlers_101_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_104_1.svg](GPU_puzzlers_files/GPU_puzzlers_104_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_16_1.svg](GPU_puzzlers_files/GPU_puzzlers_16_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_21_1.svg](GPU_puzzlers_files/GPU_puzzlers_21_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_22_1.svg](GPU_puzzlers_files/GPU_puzzlers_22_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_27_1.svg](GPU_puzzlers_files/GPU_puzzlers_27_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_31_1.svg](GPU_puzzlers_files/GPU_puzzlers_31_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_43_1.svg](GPU_puzzlers_files/GPU_puzzlers_43_1.svg)

</details>



This page explains the introductory puzzles in the GPU-Puzzles repository that cover fundamental GPU parallel operations. These operations form the foundation for understanding more complex GPU algorithms and patterns covered in later sections. For information about thread block management, see [Block Management](#4.2).

## What are Basic Operations?

Basic operations represent the fundamental parallel computation patterns that are building blocks for GPU programming. In GPU-Puzzles, these include:

1. **Map** - Apply a function to each element of an array
2. **Zip** - Combine corresponding elements from two arrays
3. **Guards** - Safely handle boundary conditions
4. **Map 2D** - Apply operations to 2D data
5. **Broadcast** - Combine vectors to create higher-dimensional outputs

Understanding these patterns is essential before moving to more complex GPU operations that involve thread blocks, shared memory, and advanced algorithms.

```mermaid
flowchart TD
    subgraph "Basic GPU Operations"
        Map["Map: Element-wise\nTransformation"]
        Zip["Zip: Element-wise\nCombination"]
        Guards["Guards: Boundary\nChecking"]
        Map2D["Map 2D: Matrix\nOperations"]
        Broadcast["Broadcast: Dimension\nExpansion"]
    end

    Map --> Zip --> Guards --> Map2D --> Broadcast
    Broadcast --> |Next Step| Blocks["Thread Block Management\n(Section 4.2)"]
```

Sources: [GPU_puzzlers.py:47-214]()

## Common Structure of GPU Operations

All the basic operations in GPU-Puzzles follow a consistent pattern:

1. Each puzzle defines a kernel function that runs on the GPU
2. The kernel operates on input data and produces output data
3. Each thread processes one or more elements of the input data
4. The thread's index (via `cuda.threadIdx.x` and sometimes `cuda.threadIdx.y`) determines which elements it processes

The `CudaProblem` class creates a visualization of the threads, input data, and output data to help understand how the operation works.

```mermaid
flowchart LR
    subgraph "GPU Execution Model"
        direction TB
        Input["Input Data"]
        Threads["Parallel Threads"]
        Kernel["Kernel Function"]
        Output["Output Data"]
    end

    Input --> Kernel
    Threads --> Kernel
    Kernel --> Output

    subgraph "Thread Organization" 
        direction TB
        tIdx["threadIdx.x/y\n(Thread Position)"]
        bIdx["blockIdx.x/y\n(Block Position)"]
        bDim["blockDim.x/y\n(Block Size)"]
    end
    
    tIdx -.-> Threads
    bIdx -.-> Threads
    bDim -.-> Threads
```

Sources: [GPU_puzzlers.py:53-65](), [GPU_puzzlers.py:71-84]()

## Map Operation

The Map operation applies the same function to each element of an array independently. This is the most basic parallel operation where each thread processes one element.

### Purpose

Map transforms each element of an input array without any dependencies between elements. It's ideal for GPU processing because each element can be processed completely independently.

### Implementation

In the Map puzzle, each thread:
1. Identifies its position using `cuda.threadIdx.x`
2. Reads the corresponding element from the input array
3. Applies a function (adding 10)
4. Writes the result to the output array

```mermaid
flowchart LR
    subgraph "Map Operation"
        direction TB
        subgraph "Input Array"
            I0["0"]
            I1["1"]
            I2["2"]
            I3["3"]
        end
        
        subgraph "Parallel Threads"
            T0["Thread 0"]
            T1["Thread 1"]
            T2["Thread 2"]
            T3["Thread 3"]
        end
        
        subgraph "Kernel"
            K["out[i] = a[i] + 10"]
        end
        
        subgraph "Output Array"
            O0["10"]
            O1["11"]
            O2["12"]
            O3["13"]
        end
        
        I0 --> T0
        I1 --> T1
        I2 --> T2
        I3 --> T3
        
        T0 --> K
        T1 --> K
        T2 --> K
        T3 --> K
        
        K --> O0
        K --> O1
        K --> O2
        K --> O3
    end
```

The solution for the Map puzzle involves using the thread index to access the correct input and output elements:

```python
def call(out, a) -> None:
    local_i = cuda.threadIdx.x
    out[local_i] = a[local_i] + 10
```

Sources: [GPU_puzzlers.py:47-89](), [GPU_puzzlers_files/GPU_puzzlers_16_1.svg]()

## Zip Operation

The Zip operation combines elements from two arrays at the same position, producing a single output array.

### Purpose

Zip is used to perform element-wise operations between two arrays, such as addition, multiplication, or comparison. Like Map, it's highly parallelizable because each pair of elements can be processed independently.

### Implementation

In the Zip puzzle, each thread:
1. Identifies its position using `cuda.threadIdx.x`
2. Reads the corresponding elements from both input arrays
3. Applies an operation (addition)
4. Writes the result to the output array

```mermaid
flowchart LR
    subgraph "Zip Operation"
        direction TB
        subgraph "Input Arrays"
            direction TB
            subgraph "Array A"
                A0["0"]
                A1["1"]
                A2["2"]
                A3["3"]
            end
            
            subgraph "Array B"
                B0["0"]
                B1["1"]
                B2["2"]
                B3["3"]
            end
        end
        
        subgraph "Parallel Threads"
            T0["Thread 0"]
            T1["Thread 1"]
            T2["Thread 2"]
            T3["Thread 3"]
        end
        
        subgraph "Kernel"
            K["out[i] = a[i] + b[i]"]
        end
        
        subgraph "Output Array"
            O0["0"]
            O1["2"]
            O2["4"]
            O3["6"]
        end
        
        A0 --> T0
        A1 --> T1
        A2 --> T2
        A3 --> T3
        
        B0 --> T0
        B1 --> T1
        B2 --> T2
        B3 --> T3
        
        T0 --> K
        T1 --> K
        T2 --> K
        T3 --> K
        
        K --> O0
        K --> O1
        K --> O2
        K --> O3
    end
```

The solution for the Zip puzzle:

```python
def call(out, a, b) -> None:
    local_i = cuda.threadIdx.x
    out[local_i] = a[local_i] + b[local_i]
```

Sources: [GPU_puzzlers.py:91-121](), [GPU_puzzlers_files/GPU_puzzlers_22_1.svg]()

## Guards Operation

The Guards operation deals with a fundamental challenge in GPU programming: when there are more threads than data elements, you need to prevent out-of-bounds memory access.

### Purpose

Guards ensure that threads don't access memory beyond the input array's bounds, which would cause errors. This is a common pattern in GPU programming because typically thread counts are a multiple of a hardware-specific number (e.g., 32 or 64), which may not match the data size exactly.

### Implementation

In the Guards puzzle, each thread:
1. Identifies its position using `cuda.threadIdx.x`
2. Checks if its index is within the bounds of the input array
3. If so, performs the operation (adding 10)
4. If not, does nothing

```mermaid
flowchart LR
    subgraph "Guards Operation"
        direction TB
        subgraph "Input Array (size 4)"
            I0["0"]
            I1["1"]
            I2["2"]
            I3["3"]
        end
        
        subgraph "Parallel Threads (size 8)"
            T0["Thread 0"]
            T1["Thread 1"]
            T2["Thread 2"]
            T3["Thread 3"]
            T4["Thread 4"]
            T5["Thread 5"]
            T6["Thread 6"]
            T7["Thread 7"]
        end
        
        subgraph "Kernel"
            K["if i < size:\n  out[i] = a[i] + 10"]
        end
        
        subgraph "Output Array (size 4)"
            O0["10"]
            O1["11"]
            O2["12"]
            O3["13"]
        end
        
        I0 --> T0
        I1 --> T1
        I2 --> T2
        I3 --> T3
        
        T0 --> K
        T1 --> K
        T2 --> K
        T3 --> K
        T4 --> K
        T5 --> K
        T6 --> K
        T7 --> K
        
        K --> O0
        K --> O1
        K --> O2
        K --> O3
    end
```

The solution for the Guards puzzle adds a bounds check:

```python
def call(out, a, size) -> None:
    local_i = cuda.threadIdx.x
    if local_i < size:
        out[local_i] = a[local_i] + 10
```

Sources: [GPU_puzzlers.py:123-153](), [GPU_puzzlers_files/GPU_puzzlers_21_1.svg]()

## Map 2D Operation

The Map 2D operation extends the Map concept to two-dimensional data (matrices), requiring two-dimensional thread indexing.

### Purpose

Map 2D allows for processing 2D data structures like images or matrices. Each thread is responsible for one element of the 2D array, identified by its x and y coordinates.

### Implementation

In the Map 2D puzzle, each thread:
1. Identifies its position using `cuda.threadIdx.x` and `cuda.threadIdx.y`
2. Checks if both indices are within bounds
3. Performs the operation (adding 10)
4. Writes the result to the 2D output array

```mermaid
flowchart TB
    subgraph "Map 2D Operation"
        direction TB
        subgraph "Input 2D Array (2x2)"
            direction TB
            I00["0"] --- I01["1"]
            I10["2"] --- I11["3"]
            I00 --- I10
            I01 --- I11
        end
        
        subgraph "Thread Grid (3x3)"
            direction TB
            T00["T(0,0)"] --- T01["T(0,1)"] --- T02["T(0,2)"]
            T10["T(1,0)"] --- T11["T(1,1)"] --- T12["T(1,2)"]
            T20["T(2,0)"] --- T21["T(2,1)"] --- T22["T(2,2)"]
            T00 --- T10 --- T20
            T01 --- T11 --- T21
            T02 --- T12 --- T22
        end
        
        subgraph "Kernel"
            K["if i<size and j<size:\n  out[i,j] = a[i,j] + 10"]
        end
        
        subgraph "Output 2D Array (2x2)"
            direction TB
            O00["10"] --- O01["11"]
            O10["12"] --- O11["13"]
            O00 --- O10
            O01 --- O11
        end
        
        I00 ---> T00
        I01 ---> T01
        I10 ---> T10
        I11 ---> T11
        
        T00 --> K
        T01 --> K
        T02 --> K
        T10 --> K
        T11 --> K
        T12 --> K
        T20 --> K
        T21 --> K
        T22 --> K
        
        K --> O00
        K --> O01
        K --> O10
        K --> O11
    end
```

The solution for the Map 2D puzzle:

```python
def call(out, a, size) -> None:
    local_i = cuda.threadIdx.x
    local_j = cuda.threadIdx.y
    if local_i < size and local_j < size:
        out[local_i, local_j] = a[local_i, local_j] + 10
```

Sources: [GPU_puzzlers.py:155-180]()

## Broadcast Operation

The Broadcast operation combines two vectors to produce a 2D matrix where each element is the sum of the corresponding elements from the two vectors.

### Purpose

Broadcasting creates higher-dimensional outputs from lower-dimensional inputs. It's a common pattern in numerical computing and machine learning, such as adding a bias vector to every row of a matrix.

### Implementation

In the Broadcast puzzle, each thread:
1. Identifies its position using `cuda.threadIdx.x` and `cuda.threadIdx.y`
2. Checks if both indices are within bounds
3. Reads from vector `a` using the x-coordinate and vector `b` using the y-coordinate
4. Computes the sum and writes to the 2D output array

```mermaid
flowchart LR
    subgraph "Broadcast Operation"
        direction TB
        subgraph "Input Vectors"
            direction TB
            subgraph "Vector A (2x1)"
                A0["0"]
                A1["1"]
            end
            
            subgraph "Vector B (1x2)"
                B0["0"] --- B1["1"]
            end
        end
        
        subgraph "Thread Grid (3x3)"
            direction TB
            T00["T(0,0)"] --- T01["T(0,1)"] --- T02["T(0,2)"]
            T10["T(1,0)"] --- T11["T(1,1)"] --- T12["T(1,2)"]
            T20["T(2,0)"] --- T21["T(2,1)"] --- T22["T(2,2)"]
            T00 --- T10 --- T20
            T01 --- T11 --- T21
            T02 --- T12 --- T22
        end
        
        subgraph "Kernel"
            K["if i<size and j<size:\n  out[i,j] = a[i,0] + b[0,j]"]
        end
        
        subgraph "Output Matrix (2x2)"
            direction TB
            O00["0"] --- O01["1"]
            O10["1"] --- O11["2"]
            O00 --- O10
            O01 --- O11
        end
        
        A0 --> T00
        A0 --> T01
        A1 --> T10
        A1 --> T11
        
        B0 --> T00
        B0 --> T10
        B1 --> T01
        B1 --> T11
        
        T00 --> K
        T01 --> K
        T02 --> K
        T10 --> K
        T11 --> K
        T12 --> K
        T20 --> K
        T21 --> K
        T22 --> K
        
        K --> O00
        K --> O01
        K --> O10
        K --> O11
    end
```

The solution for the Broadcast puzzle:

```python
def call(out, a, b, size) -> None:
    local_i = cuda.threadIdx.x
    local_j = cuda.threadIdx.y
    if local_i < size and local_j < size:
        out[local_i, local_j] = a[local_i, 0] + b[0, local_j]
```

Sources: [GPU_puzzlers.py:182-214](), [GPU_puzzlers_files/GPU_puzzlers_27_1.svg]()

## Relationship Between Basic Operations and Thread Model

All basic operations share the same relationship with CUDA's thread model, where thread indices directly map to data element positions.

```mermaid
classDiagram
    class Thread {
        +threadIdx.x: int
        +threadIdx.y: int
        +access_data()
        +perform_computation()
    }
    
    class CUDAKernel {
        +handle_input_data()
        +produce_output_data()
        +manage_thread_access()
    }
    
    class Operation {
        <<interface>>
        +Map
        +Zip
        +Guards
        +Map2D
        +Broadcast
    }
    
    Thread --> CUDAKernel : executes
    CUDAKernel --> Operation : implements
    
    note for Thread "Each thread processes a single\nelement identified by its indices"
    note for Operation "Basic operations define\nthe computation pattern"
```

## Key Patterns for Basic Operations

| Operation | Input Dimensions | Output Dimensions | Thread Model | Key Feature |
|-----------|-----------------|-------------------|--------------|-------------|
| Map       | 1D vector       | 1D vector         | 1D threads   | Element-wise transformation |
| Zip       | Two 1D vectors  | 1D vector         | 1D threads   | Element-wise combination |
| Guards    | 1D vector       | 1D vector         | 1D threads (more than data) | Boundary checking |
| Map 2D    | 2D matrix       | 2D matrix         | 2D threads   | 2D data processing |
| Broadcast | Two vectors (2×1, 1×2) | 2D matrix (2×2) | 2D threads | Creating higher-dimensional data |

Sources: [GPU_puzzlers.py:47-214]()

## Conclusion

These basic operations establish the foundational patterns for GPU programming:
1. **One-to-one mapping** between threads and data elements
2. **Independent processing** of elements for maximum parallelism
3. **Guard conditions** to handle thread/data size mismatches
4. **Multi-dimensional data handling** with corresponding thread organization
5. **Creating higher-dimensional data** through broadcasting

After mastering these operations, the next step is to understand how to organize threads into blocks for handling larger datasets, which is covered in [Block Management](#4.2).

---

# Page: Block Management

# Block Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.py](GPU_puzzlers.py)
- [GPU_puzzlers_files/GPU_puzzlers_24_1.svg](GPU_puzzlers_files/GPU_puzzlers_24_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_32_1.svg](GPU_puzzlers_files/GPU_puzzlers_32_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_34_1.svg](GPU_puzzlers_files/GPU_puzzlers_34_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_37_1.svg](GPU_puzzlers_files/GPU_puzzlers_37_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_61_1.svg](GPU_puzzlers_files/GPU_puzzlers_61_1.svg)

</details>



This page explains how thread blocks are organized and managed in GPU programming within the GPU-Puzzles framework. It focuses on both 1D and 2D block arrangements (Puzzles 6 and 7) and explains how to efficiently process data arrays that exceed the number of threads available in a single block. For information about basic thread operations, see [Basic Operations](#4.1), and for memory optimization techniques within blocks, see [Memory Optimization](#4.3).

## CUDA Execution Model and Block Hierarchy

In CUDA programming, computation is organized in a hierarchical structure:

```mermaid
graph TD
    Grid["Grid (blockspergrid)"] --> Block1["Block (0,0)"]
    Grid --> Block2["Block (1,0)"]
    Grid --> BlockN["..."]
    Block1 --> Thread1["Thread (0,0)"]
    Block1 --> Thread2["Thread (1,0)"]
    Block1 --> ThreadN["..."]
```

Key components in this hierarchy:

1. **Grid**: The entire computation, configured using `blockspergrid` in CudaProblem
2. **Blocks**: Groups of threads that execute together on a single streaming multiprocessor
3. **Threads**: Individual execution units, configured using `threadsperblock` in CudaProblem

The CUDA runtime provides several built-in variables essential for block management:

| Variable | Purpose |
|----------|---------|
| `blockIdx` | The index of the current block within the grid |
| `blockDim` | The dimensions of each block (number of threads) |
| `threadIdx` | The index of the current thread within its block |

Sources: [GPU_puzzlers.py:225-246](), [GPU_puzzlers.py:258-283]()

## 1D Block Management (Puzzle 6)

Puzzle 6 introduces 1D block management, where blocks are arranged linearly. This approach is used when there are more elements to process than available threads in a single block.

### Global Index Calculation in 1D

The global index is calculated using the following formula:

```mermaid
graph LR
    BlockIdx["cuda.blockIdx.x"] --> Multiply["×"]
    BlockDim["cuda.blockDim.x"] --> Multiply
    Multiply --> Add["+"]
    ThreadIdx["cuda.threadIdx.x"] --> Add
    Add --> GlobalIdx["Global Index i"]
```

This formula maps each thread to a unique global position:

```
global_index = blockIdx.x * blockDim.x + threadIdx.x
```

### Example: 1D Block Implementation

In Puzzle 6 (`map_block_test` function), the global index calculation is implemented:

```python
def map_block_test(cuda):
    def call(out, a, size) -> None:
        i = cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x
        # Check bounds and process element
        if i < size:
            out[i] = a[i] + 10
    return call
```

The key aspects to note:

1. The global index calculation combines block and thread indices
2. The boundary check prevents out-of-bounds access
3. Each thread processes a single element at its global index

Sources: [GPU_puzzlers.py:225-246](), [GPU_puzzlers_files/GPU_puzzlers_37_1.svg]()

## 2D Block Management (Puzzle 7)

Puzzle 7 extends block management to 2D arrays, essential for processing matrices and images.

### 2D Block Organization

In 2D block management, both blocks and threads are organized in two dimensions:

```mermaid
graph TD
    subgraph "Grid"
        B00["Block (0,0)"]
        B01["Block (0,1)"]
        B10["Block (1,0)"]
        B11["Block (1,1)"]
    end
    
    subgraph "Block"
        T00["Thread (0,0)"]
        T01["Thread (0,1)"]
        T02["Thread (0,2)"]
        T10["Thread (1,0)"]
        T11["Thread (1,1)"]
        T12["Thread (1,2)"]
        T20["Thread (2,0)"]
        T21["Thread (2,1)"]
        T22["Thread (2,2)"]
    end
    
    B00 --> Block
```

### Global Index Calculation in 2D

For 2D data, we calculate indices for both dimensions:

```
global_i = blockIdx.x * blockDim.x + threadIdx.x
global_j = blockIdx.y * blockDim.y + threadIdx.y
```

### Example: 2D Block Implementation

In Puzzle 7 (`map_block2D_test` function), the 2D global index calculation is implemented:

```python
def map_block2D_test(cuda):
    def call(out, a, size) -> None:
        i = cuda.blockIdx.x * cuda.blockDim.x + cuda.threadIdx.x
        # Calculate j index similarly
        j = cuda.blockIdx.y * cuda.blockDim.y + cuda.threadIdx.y
        # Check bounds for both dimensions
        if i < size and j < size:
            out[i, j] = a[i, j] + 10
    return call
```

Key aspects:

1. Separate global index calculations for both dimensions (i and j)
2. Boundary checks for both dimensions
3. Access to 2D array elements using the calculated coordinates

Sources: [GPU_puzzlers.py:258-283](), [GPU_puzzlers_files/GPU_puzzlers_34_1.svg]()

## Block Configuration in CudaProblem

The `CudaProblem` class allows specification of block configuration through parameters:

```python
problem = CudaProblem(
    "Blocks 2D",
    map_block2D_test,
    [a],
    out,
    [SIZE],
    threadsperblock=Coord(3, 3),
    blockspergrid=Coord(2, 2),
    spec=map_spec
)
```

This creates:
- 2×2 = 4 blocks total (2 in each dimension)
- 3×3 = 9 threads per block
- 4×9 = 36 threads total to process a 5×5 array

```mermaid
graph TD
    CudaProblem["CudaProblem"] --> BlocksPerGrid["blockspergrid: Coord"]
    CudaProblem --> ThreadsPerBlock["threadsperblock: Coord"]
    CudaProblem --> KernelFunction["fn: function"]
    
    BlocksPerGrid --> Coord1["Coord(2, 2)"]
    ThreadsPerBlock --> Coord2["Coord(3, 3)"]
    KernelFunction --> MapBlock["map_block_test"]
    KernelFunction --> MapBlock2D["map_block2D_test"]
    
    MapBlock --> BlockIdx1["cuda.blockIdx.x"]
    MapBlock --> BlockDim1["cuda.blockDim.x"]
    MapBlock --> ThreadIdx1["cuda.threadIdx.x"]
    
    MapBlock2D --> BlockIdx2["cuda.blockIdx.x/y"]
    MapBlock2D --> BlockDim2["cuda.blockDim.x/y"]
    MapBlock2D --> ThreadIdx2["cuda.threadIdx.x/y"]
```

Sources: [GPU_puzzlers.py:233-246](), [GPU_puzzlers.py:269-283]()

## Global Index Calculation Example

Here's a concrete example showing global index calculation in a 1D scenario with 2 blocks, each containing 4 threads:

```mermaid
graph TD
    subgraph "Blocks"
        B00["Block (0)"]
        B10["Block (1)"]
    end
    
    B00 --> T00["Thread (0)<br>Global: 0"]
    B00 --> T01["Thread (1)<br>Global: 1"]
    B00 --> T02["Thread (2)<br>Global: 2"]
    B00 --> T03["Thread (3)<br>Global: 3"]
    
    B10 --> S00["Thread (0)<br>Global: 4"]
    B10 --> S01["Thread (1)<br>Global: 5"]
    B10 --> S02["Thread (2)<br>Global: 6"]
    B10 --> S03["Thread (3)<br>Global: 7"]
```

In the above example:
- For Block 0, Thread 2: global_index = 0 * 4 + 2 = 2
- For Block 1, Thread 1: global_index = 1 * 4 + 1 = 5

Sources: [GPU_puzzlers.py:225-230]()

## Best Practices for Block Management

When working with block management, consider these best practices:

| Practice | Description |
|----------|-------------|
| **Dimensionality Selection** | Choose 1D or 2D blocks based on your data structure |
| **Boundary Checks** | Always include checks (`if i < size`) to prevent out-of-bounds access |
| **Block Size Optimization** | Use block sizes that optimize GPU utilization (typically multiples of 32) |
| **Work Distribution** | Ensure work is evenly distributed across blocks for maximum parallelism |

Sources: [GPU_puzzlers.py:225-246](), [GPU_puzzlers.py:258-283]()

## Related Topics

- [Basic Operations](#4.1): Understanding fundamental thread operations before moving to block management
- [Memory Optimization](#4.3): Using shared memory within blocks for better performance

Sources: [GPU_puzzlers.py:225-246](), [GPU_puzzlers.py:258-283](), [GPU_puzzlers.py:299-333]()

---

# Page: Memory Optimization

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.py](GPU_puzzlers.py)
- [GPU_puzzlers_files/GPU_puzzlers_27_1.svg](GPU_puzzlers_files/GPU_puzzlers_27_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_43_1.svg](GPU_puzzlers_files/GPU_puzzlers_43_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_55_1.svg](GPU_puzzlers_files/GPU_puzzlers_55_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_84_1.svg](GPU_puzzlers_files/GPU_puzzlers_84_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_92_1.svg](GPU_puzzlers_files/GPU_puzzlers_92_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_99_1.svg](GPU_puzzlers_files/GPU_puzzlers_99_1.svg)

</details>



This page covers memory optimization techniques in GPU programming, specifically focusing on shared memory usage and pooling operations. This material is a critical part of the GPU Puzzles progression, building upon the foundation established in [Block Management](#4.2) and preparing for the [Advanced Algorithms](#4.4) that follow.

## Introduction to GPU Memory Hierarchy

GPU memory is organized in a hierarchical structure with different access patterns, sizes, and latencies. Understanding and optimizing memory usage is crucial for achieving good performance in GPU computing.

```mermaid
graph TD
    subgraph "Memory Hierarchy"
        direction TB
        GlobalMem["Global Memory"]
        SharedMem["Shared Memory"]
        LocalMem["Local Memory"]
        Registers["Registers"]
    end
    
    subgraph "Access Characteristics"
        direction TB
        Size["Size:\nLargest → Smallest"]
        Latency["Latency:\nHighest → Lowest"]
        Scope["Scope:\nDevice → Thread"]
    end
    
    GlobalMem --- Size
    SharedMem --- Size
    LocalMem --- Size
    Registers --- Size
    
    GlobalMem --- Latency
    SharedMem --- Latency
    LocalMem --- Latency
    Registers --- Latency
    
    GlobalMem --- Scope
    SharedMem --- Scope
    LocalMem --- Scope
    Registers --- Scope
```

Sources: [GPU_puzzlers.py:289-333]()

## Shared Memory

Shared memory is a key optimization technique in GPU programming. It serves as a fast, block-level cache that can be accessed by all threads within a thread block.

### Characteristics of Shared Memory

- **Scope**: Available to all threads within the same block
- **Lifetime**: Exists for the duration of the executing block
- **Performance**: Much faster than global memory (typically 5-10x)
- **Size**: Limited (typically 16-64KB per block in modern GPUs)
- **Declaration**: Requires a compile-time constant size

```mermaid
graph TB
    subgraph "Global Memory"
        A1["Data A[0]"] --> A2["Data A[1]"] --> A3["Data A[2]"] --> A4["..."] --> AN["Data A[N-1]"]
    end
    
    subgraph "Block 0"
        subgraph "Shared Memory"
            S0["shared[0]"]
            S1["shared[1]"]
            S2["shared[2]"]
            S3["shared[3]"]
        end
        
        subgraph "Threads"
            T0["Thread 0"]
            T1["Thread 1"]
            T2["Thread 2"]
            T3["Thread 3"]
        end
    end
    
    A1 --> T0 --> S0
    A2 --> T1 --> S1
    A3 --> T2 --> S2
    A4 --> T3 --> S3
```

Sources: [GPU_puzzlers.py:289-315]()

### Basic Shared Memory Pattern

The basic pattern for using shared memory involves:

1. Load data from global memory into shared memory
2. Synchronize threads using `cuda.syncthreads()`
3. Perform computations using the data in shared memory
4. Write results back to global memory

This pattern is demonstrated in Puzzle 8 of the GPU Puzzles:

```mermaid
sequenceDiagram
    participant GM as "Global Memory"
    participant SM as "Shared Memory"
    participant T as "Thread"
    
    GM->>T: Read a[i]
    T->>SM: Write shared[local_i]
    Note over T: syncthreads()
    T->>SM: Read shared[local_i]
    T->>T: Add 10
    T->>GM: Write out[i]
```

Sources: [GPU_puzzlers.py:300-312]()

### Thread Synchronization

Thread synchronization is critical when using shared memory. The `cuda.syncthreads()` function creates a barrier that all threads in a block must reach before any thread can proceed. This ensures that:

1. All threads have finished writing to shared memory before any thread reads from it
2. All threads have finished reading from shared memory before any thread overwrites it

Without proper synchronization, race conditions can occur, leading to incorrect results.

## Pooling Operations with Shared Memory

Pooling is a common operation in many algorithms, especially in machine learning and image processing. It involves combining values from a window of elements using operations like sum, average, or max.

### Pooling Implementation

Puzzle 9 in the GPU Puzzles demonstrates a 1D pooling operation that computes the sum of the last 3 positions for each element:

```mermaid
graph LR
    subgraph "Input Array a"
        A0["0"] --> A1["1"] --> A2["2"] --> A3["3"] --> A4["4"] --> A5["5"] --> A6["6"] --> A7["7"]
    end
    
    subgraph "Output Array out"
        O0["0"]
        O1["1"]
        O2["3"]
        O3["6"]
        O4["9"]
        O5["12"]
        O6["15"]
        O7["18"]
    end
    
    subgraph "Window Examples"
        W0["[0]"]
        W1["[0,1]"]
        W2["[0,1,2]"]
        W3["[1,2,3]"]
    end
    
    A0 --- W0
    A0 --> W1
    A1 --> W1
    A0 --> W2
    A1 --> W2
    A2 --> W2
    A1 --> W3
    A2 --> W3
    A3 --> W3
    
    W0 --- O0
    W1 --- O1
    W2 --- O2
    W3 --- O3
```

Sources: [GPU_puzzlers.py:335-374]()

### Implementing Pooling with Shared Memory

To implement pooling efficiently with shared memory:

1. Each thread loads one element from global memory into shared memory
2. Threads synchronize
3. Each thread computes the sum of its window by accessing shared memory
4. Results are written back to global memory

This approach requires only 1 global read and 1 global write per thread, making it much more efficient than reading directly from global memory multiple times.

```mermaid
flowchart TD
    subgraph "Pooling Algorithm"
        A["Load a[i] into shared[local_i]"]
        B["Synchronize threads"]
        C["For each thread, calculate sum of window"]
        D["Write sum to out[i]"]
    end
    
    A --> B --> C --> D
    
    subgraph "Window Calculation"
        E["Initialize sum = 0"]
        F["Determine window start (max(local_i-2, 0))"]
        G["Iterate from start to local_i"]
        H["Add shared[j] to sum"]
    end
    
    C --> E --> F --> G --> H
    H --> |"Loop"| G
```

Sources: [GPU_puzzlers.py:349-373]()

## Shared Memory Best Practices

### Size Declaration

Shared memory size must be declared as a compile-time constant:

```
shared = cuda.shared.array(TPB, numba.float32)
```

Where `TPB` (threads per block) is defined as a constant at the module level.

### Boundary Handling

When using shared memory to access neighboring elements, be careful with boundary conditions:

1. Ensure array bounds checking when accessing shared memory
2. For operations like pooling, handle edge cases where the window might exceed array boundaries

### Memory Access Patterns

To maximize performance:

1. Avoid bank conflicts by ensuring threads access different memory banks
2. Ensure coalesced memory access when loading from global to shared memory
3. Keep shared memory usage below the hardware limit (check your GPU specifications)

### Thread Synchronization Considerations

1. Call `cuda.syncthreads()` after all threads in a block have written to shared memory
2. Call `cuda.syncthreads()` before any thread reads values written by other threads
3. Avoid conditional `syncthreads()` calls that only some threads execute, as this can lead to deadlocks

```mermaid
graph TD
    subgraph "Thread Block"
        T0["Thread 0"]
        T1["Thread 1"]
        T2["Thread 2"]
        T3["Thread 3"]
        
        subgraph "Shared Memory"
            S0["shared[0]"]
            S1["shared[1]"]
            S2["shared[2]"]
            S3["shared[3]"]
        end
        
        Barrier["syncthreads() Barrier"]
    end
    
    T0 --> S0
    T1 --> S1
    T2 --> S2
    T3 --> S3
    
    S0 --> Barrier
    S1 --> Barrier
    S2 --> Barrier
    S3 --> Barrier
    
    Barrier --> T0
    Barrier --> T1
    Barrier --> T2
    Barrier --> T3
```

Sources: [GPU_puzzlers.py:296-310]()

## Memory Optimization and Advanced Algorithms

Memory optimization techniques, particularly shared memory, are essential for implementing efficient GPU algorithms. The shared memory concepts covered in this section form the foundation for the more complex algorithms introduced in the [Advanced Algorithms](#4.4) section, including Dot Product, Convolution, and Matrix Multiplication.

For example, the Dot Product algorithm (Puzzle 10) builds on these concepts to compute vector multiplications with optimal memory access patterns, and Matrix Multiplication (Puzzle 14) uses shared memory to efficiently compute block-based matrix operations.

Sources: [GPU_puzzlers.py:389-693]()

---

# Page: Advanced Algorithms

# Advanced Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.py](GPU_puzzlers.py)
- [GPU_puzzlers_files/GPU_puzzlers_17_1.svg](GPU_puzzlers_files/GPU_puzzlers_17_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_50_1.svg](GPU_puzzlers_files/GPU_puzzlers_50_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_56_1.svg](GPU_puzzlers_files/GPU_puzzlers_56_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_64_1.svg](GPU_puzzlers_files/GPU_puzzlers_64_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_76_1.svg](GPU_puzzlers_files/GPU_puzzlers_76_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_79_1.svg](GPU_puzzlers_files/GPU_puzzlers_79_1.svg)

</details>



This page covers the advanced GPU algorithms implemented in the GPU-Puzzles repository: dot product, 1D convolution, prefix sum, axis sum, and matrix multiplication. These algorithms demonstrate sophisticated parallel computation patterns and build upon the foundational GPU programming concepts introduced in the [Basic Operations](#4.1), [Block Management](#4.2), and [Memory Optimization](#4.3) sections. They represent real-world computational patterns essential for high-performance computing and machine learning applications.

## Algorithm Overview

The following diagram illustrates the relationship between the advanced algorithms and their key computational patterns:

```mermaid
graph TD
    AA["Advanced Algorithms"] --> DP["Dot Product (Puzzle 10)"]
    AA --> CONV["1D Convolution (Puzzle 11)"]
    AA --> PS["Prefix Sum (Puzzle 12)"]
    AA --> AS["Axis Sum (Puzzle 13)"]
    AA --> MM["Matrix Multiplication (Puzzle 14)"]
    
    DP --> RED["Reduction Pattern"]
    CONV --> SW["Sliding Window Pattern"]
    PS --> TP["Tree-based Parallel Pattern"]
    AS --> DR["Dimension Reduction Pattern"]
    MM --> TILE["Tiling Pattern"]
    
    RED --> SM["Shared Memory Usage"]
    SW --> SM
    TP --> SM
    DR --> SM
    TILE --> SM
```

Sources: [GPU_puzzlers.py:380-693]()

## Dot Product (Puzzle 10)

The dot product computes the sum of element-wise products of two vectors. In GPU programming, this requires a reduction operation to efficiently compute the final sum.

### Implementation Structure

```mermaid
graph TD
    subgraph "Dot Product Algorithm"
        Load["1. Load elements: shared[local_i] = a[i] * b[i]"] --> Sync1["2. Synchronize: cuda.syncthreads()"]
        Sync1 --> Reduce["3. Reduce: Parallel tree-based reduction"]
        Reduce --> Sync2["4. Synchronize: cuda.syncthreads()"]
        Sync2 --> Store["5. Store: if local_i == 0: out[0] = shared[0]"]
    end
```

The implementation in the `dot_test` function requires:
1. Shared memory allocation for storing intermediate products
2. Loading and multiplying corresponding elements from vectors `a` and `b`
3. Synchronizing threads to ensure all products are computed
4. Performing a parallel reduction in shared memory to compute the sum
5. Having thread 0 store the final result in the output

This algorithm demonstrates the reduction pattern, which efficiently computes aggregate values using a tree-based approach with logarithmic complexity (O(log n)) instead of linear complexity (O(n)).

Sources: [GPU_puzzlers.py:390-420]()

## 1D Convolution (Puzzle 11)

1D convolution applies a filter (kernel) over an input array, computing weighted sums at each position. This is a fundamental operation in signal processing and neural networks.

### Implementation Structure

```mermaid
graph TD
    subgraph "1D Convolution Algorithm"
        LoadA["1. Load input array to shared memory"] --> Sync1["2. Synchronize threads"]
        Sync1 --> Compute["3. Compute convolution: sum values within kernel window"]
        Compute --> Boundary["4. Handle boundary conditions"]
        Boundary --> Store["5. Store result to output array"]
    end
```

The implementation in the `conv_test` function requires:
1. Loading input data into shared memory with appropriate padding
2. Synchronizing threads to ensure all data is loaded
3. Computing the convolution as a weighted sum within the kernel window
4. Handling boundary conditions to avoid out-of-bounds access
5. Storing the result in the output array

Key challenges include:
- Managing shared memory efficiently for both the input array and the kernel
- Correctly handling boundary conditions where the kernel extends beyond the input array
- Ensuring coalesced memory access for optimal performance

Sources: [GPU_puzzlers.py:428-495]()

## Prefix Sum (Puzzle 12)

The prefix sum (also known as scan or cumulative sum) computes running sums of array elements. For each position, the output is the sum of all preceding elements plus the element at that position.

### Implementation Structure

```mermaid
graph TD
    subgraph "Prefix Sum Algorithm"
        LoadData["1. Load data into shared memory"] --> Sync1["2. Synchronize threads"]
        Sync1 --> UpSweep["3. Up-sweep phase (reduction)"]
        UpSweep --> Sync2["4. Synchronize threads"]
        Sync2 --> DownSweep["5. Down-sweep phase (distribution)"]
        DownSweep --> Sync3["6. Synchronize threads"]
        Sync3 --> Store["7. Store final results"]
    end
```

The implementation follows the work-efficient parallel scan algorithm:
1. Loading input data into shared memory
2. Performing the up-sweep (reduction) phase with logarithmic steps
3. Setting the last element to zero (for exclusive scan)
4. Performing the down-sweep (distribution) phase
5. Storing the final results in the output array

This diagram from the code comments illustrates the algorithm's pattern:
![](https://user-images.githubusercontent.com/35882/178757889-1c269623-93af-4a2e-a7e9-22cd55a42e38.png)

The prefix sum algorithm achieves O(n log n) work complexity with O(log n) step complexity, making it efficient for parallel execution.

Sources: [GPU_puzzlers.py:497-569]()

## Axis Sum (Puzzle 13)

Axis sum computes the sum along a specified axis of a multi-dimensional array. This operation is essential for operations like mean computation in neural networks.

### Implementation Structure

```mermaid
graph TD
    subgraph "Axis Sum Algorithm"
        LoadBatch["1. Load data for specific batch"] --> Sync1["2. Synchronize threads"]
        Sync1 --> Reduce["3. Perform reduction within shared memory"]
        Reduce --> Sync2["4. Synchronize threads"]
        Sync2 --> Store["5. Store result for this batch/block"]
    end
```

The implementation in the `axis_sum_test` function:
1. Uses batch indexing with `blockIdx.y` to handle multi-dimensional data
2. Loads data from the specified batch into shared memory
3. Synchronizes threads to ensure all data is loaded
4. Performs a reduction in shared memory similar to the dot product
5. Stores the result for the specific batch in the output array

This algorithm extends the reduction pattern to work efficiently with multi-dimensional data, computing sums along a specified dimension.

Sources: [GPU_puzzlers.py:571-613]()

## Matrix Multiplication (Puzzle 14)

Matrix multiplication is a fundamental operation in linear algebra and deep learning. Efficient GPU implementation uses tiling to leverage shared memory.

### Implementation Structure

```mermaid
graph TD
    subgraph "Matrix Multiplication Algorithm"
        LoadTiles["1. Load tiles from matrices A and B to shared memory"] --> Sync1["2. Synchronize threads"]
        Sync1 --> Compute["3. Compute partial products for output element"]
        Compute --> NextTile["4. Move to next tile (for larger matrices)"]
        NextTile --> Sync2["5. Synchronize threads"]
        Sync2 --> Store["6. Store final result to output matrix"]
    end
```

The implementation in the `mm_oneblock_test` function:
1. Allocates shared memory for tiles from both input matrices
2. Loads tiles into shared memory, with each thread loading one element per tile
3. Synchronizes threads to ensure all data is loaded
4. Each thread computes one element of the output matrix using the tiles
5. For larger matrices, iteratively processes multiple tiles
6. Stores the final result in the output matrix

The tiling approach dramatically reduces global memory accesses, as each element in a tile is read once from global memory but used multiple times from shared memory. This is one of the most important optimizations for matrix operations on GPUs.

Sources: [GPU_puzzlers.py:629-693]()

## Code-Algorithm Mapping

This diagram maps the advanced algorithm concepts to their implementations in the codebase:

```mermaid
graph LR
    subgraph "Algorithm Concepts"
        DP["Dot Product"] --> RED["Reduction Operations"]
        CONV["1D Convolution"] --> SW["Sliding Window Operations"]
        PS["Prefix Sum"] --> Scan["Parallel Scan Algorithm"]
        AS["Axis Sum"] --> DR["Dimensional Reduction"]
        MM["Matrix Multiply"] --> Tile["Tiled Matrix Operations"]
    end
    
    subgraph "Function Implementations"
        RED --> DotTest["dot_test (GPU_puzzlers.py:390-400)"]
        SW --> ConvTest["conv_test (GPU_puzzlers.py:442-446)"]
        Scan --> SumTest["sum_test (GPU_puzzlers.py:518-523)"]
        DR --> AxisTest["axis_sum_test (GPU_puzzlers.py:584-590)"]
        Tile --> MatmulTest["mm_oneblock_test (GPU_puzzlers.py:634-643)"]
    end
```

Sources: [GPU_puzzlers.py:390-693]()

## Optimization Patterns

These advanced algorithms demonstrate key optimization patterns for GPU programming:

```mermaid
graph TD
    subgraph "GPU Algorithm Optimization Patterns"
        SM["Shared Memory Usage"] --> Cache["Cache frequently accessed data<br>using cuda.shared.array"]
        Sync["Thread Synchronization"] --> Barrier["Coordinate threads with<br>cuda.syncthreads()"]
        ParRed["Parallel Reduction"] --> Tree["Use tree-based approaches<br>with logarithmic complexity"]
        Tile["Tiling Strategies"] --> Block["Block data into shared memory<br>to minimize global memory access"]
    end
```

### Key Optimization Techniques

| Technique | Description | Example Usage |
|-----------|-------------|--------------|
| Shared Memory | Cache data to reduce global memory accesses | All algorithms use `cuda.shared.array` |
| Thread Synchronization | Coordinate work between threads | All algorithms use `cuda.syncthreads()` |
| Parallel Reduction | Efficiently compute sums | Dot Product, Axis Sum |
| Tiling | Process data in chunks that fit in shared memory | Matrix Multiplication |
| Memory Coalescing | Organize memory accesses for efficiency | All algorithms strive for coalesced access |
| Boundary Handling | Handle edge cases correctly | 1D Convolution |
| Tree-based Algorithms | Logarithmic complexity for operations | Prefix Sum |

Sources: [GPU_puzzlers.py:390-693]()

## Performance Considerations

When implementing these advanced algorithms, several performance considerations are critical:

1. **Shared Memory Usage**: Carefully size shared memory arrays to maximize occupancy
2. **Thread Synchronization**: Minimize synchronization points to reduce overhead
3. **Memory Access Patterns**: Ensure coalesced memory access for maximum bandwidth
4. **Tiling Strategy**: Choose appropriate tile sizes based on shared memory capacity
5. **Warp Divergence**: Minimize branching conditions that cause thread divergence
6. **Occupancy**: Balance thread block size with register usage to maximize occupancy

These advanced algorithms demonstrate sophisticated GPU programming patterns essential for high-performance computing applications. By understanding these patterns and their implementations, you can develop efficient GPU algorithms for complex computational tasks in machine learning and scientific computing.

Sources: [GPU_puzzlers.py:390-693]()

---

# Page: Implementation Details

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

# Page: Python Emulation

# Python Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.py](GPU_puzzlers.py)
- [GPU_puzzlers_files/GPU_puzzlers_14_1.svg](GPU_puzzlers_files/GPU_puzzlers_14_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_58_1.svg](GPU_puzzlers_files/GPU_puzzlers_58_1.svg)
- [lib.py](lib.py)
- [robot.png](robot.png)

</details>



The Python Emulation system in GPU-Puzzles provides a mechanism to simulate GPU execution within Python, enabling visualization and debugging of GPU kernels. This system is essential for the educational purpose of the repository, allowing users to see how their code executes across threads and blocks without needing to understand low-level GPU operations. For information about actual CUDA execution on the GPU, see [CUDA Execution](#5.2).

## Architecture Overview

The Python emulation system creates a simulated CUDA environment that mimics key GPU concepts like threads, blocks, and shared memory. It executes user-defined CUDA kernels in pure Python while tracking data flow and dependencies for visualization.

```mermaid
flowchart TD
    subgraph "Python Emulation System"
        CudaProblem["CudaProblem Class"] --> run_python["run_python()"]
        run_python --> Cuda["Cuda Class"]
        
        Cuda --> threadIdx["threadIdx, blockIdx, blockDim"]
        Cuda --> syncthreads["syncthreads()"]
        Cuda --> SharedMem["Shared Memory"]
        
        SharedMem --> Table["Table Class"]
        Table --> Scalar["Scalar & ScalarHistory"]
    end
    
    User["User's Kernel Function"] --> run_python
    run_python --> Visualization["Visualization Output"]
```

Sources: [lib.py:347-363](), [lib.py:128-165]()

## Key Components

The Python emulation system comprises several specialized classes that work together to simulate GPU execution:

### CudaProblem Class

The `CudaProblem` class is the central container for each puzzle, managing both GPU execution and Python emulation:

- **Purpose**: Encapsulates a GPU puzzle with inputs, expected outputs, and execution configuration
- **Key Methods**:
  - `run_python()`: Simulates GPU execution in Python for visualization
  - `run_cuda()`: Compiles and runs the kernel on the actual GPU
  - `show()`: Visualizes the execution results
  - `check()`: Verifies if the solution is correct

Sources: [lib.py:327-458]()

### Cuda Class

The `Cuda` class emulates the CUDA runtime environment:

- **Purpose**: Simulates CUDA-specific structures and functions
- **Key Properties**:
  - `threadIdx`: Current thread index
  - `blockIdx`: Current block index
  - `blockDim`: Dimensions of a thread block
- **Key Methods**:
  - `syncthreads()`: Simulates thread synchronization barrier
  - `finish()`: Finalizes the execution for visualization

```mermaid
classDiagram
    class Cuda {
        +blockIdx: Coord
        +blockDim: Coord
        +threadIdx: Coord
        +caches: list
        +shared: Shared
        +saved: list
        +syncthreads()
        +finish()
        +rounds()
    }
    
    class Shared {
        +cuda: Cuda
        +array(size, type)
    }
    
    Cuda --> Shared
```

Sources: [lib.py:128-165](), [lib.py:112-125]()

### Table and Reference Tracking

The system uses specialized classes to track data flow and dependencies:

- **Table Class**: Wraps arrays and records data dependencies
  - Tracks read and write operations through `__getitem__` and `__setitem__`
  - Records incoming dependencies for visualization

- **Scalar & ScalarHistory Classes**: Track operations on individual values
  - `Scalar`: Represents a value at a specific location
  - `ScalarHistory`: Records operations applied to scalars

- **RefList Class**: Manages references across synchronization points

Sources: [lib.py:53-83](), [lib.py:14-51](), [lib.py:101-110]()

## Emulation Process

The Python emulation executes user-defined CUDA kernels by simulating the parallel nature of GPU execution in a sequential manner:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant CudaProblem
    participant run_python as "run_python()"
    participant Cuda as "Cuda Environment"
    participant Table as "Table Objects"
    participant Visualization
    
    User->>CudaProblem: Create problem definition
    CudaProblem->>run_python: Execute in Python
    
    loop For each block
        loop For each thread
            run_python->>Table: Create input/output tables
            run_python->>Cuda: Create Cuda environment
            run_python->>User: Call user kernel function
            User->>Cuda: Access thread indices
            User->>Table: Read/write data
            User->>Cuda: Use shared memory
            User->>Cuda: Call syncthreads()
            Cuda->>Table: Record data dependencies
        end
    end
    
    run_python->>CudaProblem: Return execution results
    CudaProblem->>Visualization: Visualize execution
```

Sources: [lib.py:347-363]()

### Step-by-Step Execution Flow

1. **Initialization**:
   - `CudaProblem` creates a new execution context
   - For each block and thread, Python objects are created to represent GPU data and functionality

2. **Kernel Execution**:
   - The user-defined kernel function is called with the simulated environment
   - Thread indices are provided via the `Cuda` object
   - Data access is tracked through `Table` objects

3. **Synchronization**:
   - When `syncthreads()` is called, the system simulates a barrier synchronization
   - Memory states are captured before and after synchronization points

4. **Result Collection**:
   - Data dependencies and execution flow are recorded for visualization
   - Results are compared with expected outputs for validation

Sources: [lib.py:347-363](), [lib.py:152-154]()

## Data Flow Tracking and Visualization

A key feature of the Python emulation is its ability to track and visualize data flow within the kernel:

### Data Dependency Tracking

The system tracks:
- Which threads read from and write to which memory locations
- Data dependencies between operations
- Memory states before and after synchronization points

This is achieved through the `Table` class which wraps arrays and records all access operations:

```mermaid
flowchart TD
    Kernel["User Kernel"] --> Read["Read Operation"]
    Kernel --> Write["Write Operation"]
    
    Read --> Table["Table.__getitem__()"]
    Write --> TableSet["Table.__setitem__()"]
    
    TableSet --> RecordDep["Record Dependency"]
    RecordDep --> Incoming["Table.incoming List"]
    
    Incoming --> Visualize["Visualization Engine"]
```

Sources: [lib.py:53-83](), [lib.py:183-194]()

### Visualization Details

The visualization system uses the collected dependency information to create diagrams that show:

1. Thread execution across blocks
2. Data movement between memory locations
3. The effect of synchronization points
4. Final computation results

This is implemented in the `draw_results` function and related rendering code.

Sources: [lib.py:252-322](), [lib.py:392-397]()

## Example Usage

In a typical workflow:

1. User writes a CUDA kernel in Python
2. The `CudaProblem` class executes the kernel in two ways:
   - Through Python emulation using `run_python()`
   - On the actual GPU using `run_cuda()`
3. Emulation results are visualized to help understand execution
4. GPU results are used to verify correctness

The following table compares Python emulation with actual GPU execution:

| Feature | Python Emulation | GPU Execution |
|---------|------------------|---------------|
| Speed | Slower (sequential) | Faster (parallel) |
| Visualization | Detailed tracking | None |
| Debugging | Transparent data flow | Limited |
| Accuracy | Functionally identical | Real hardware |
| Purpose | Educational | Performance |

Sources: [lib.py:338-345](), [lib.py:347-363](), [lib.py:399-458]()

## Implementation Details

### Thread and Block Emulation

The Python emulation sequentially iterates through all thread and block combinations, simulating the parallel execution of a GPU:

```python
# Pseudocode representation of the thread/block iteration
for block in blockspergrid:
    for thread in threadsperblock:
        # Create Cuda environment for this thread
        cuda = Cuda(block, threadsperblock, thread)
        
        # Call user kernel with this environment
        fn(cuda)(out, *inputs, *args)
```

This sequential execution preserves the functional behavior while making the execution traceable and visualizable.

Sources: [lib.py:347-352]()

### Shared Memory Implementation

The shared memory emulation creates arrays that are accessible to all threads within a block:

1. When a kernel requests shared memory, a new `Table` object is created
2. This table is added to the `caches` list in the `Cuda` object
3. Upon calling `syncthreads()`, the system captures the state of shared memory
4. A new `Table` is created to represent the shared memory after synchronization

This approach allows the system to track data movement into and out of shared memory.

Sources: [lib.py:112-125](), [lib.py:142-154]()

### Limitations of the Emulation

While the Python emulation is functionally equivalent to GPU execution, there are some inherent limitations:

1. **Performance**: The emulation runs sequentially in Python, not in parallel on a GPU
2. **Timing**: Real-world GPU timing and race conditions are not represented
3. **Memory Model**: Some aspects of the GPU memory model are simplified
4. **Hardware Details**: Architecture-specific behaviors are not emulated

These limitations are acceptable for the educational purpose of the repository, as the focus is on understanding the programming model rather than hardware details.

Sources: [lib.py:347-363]()

## Conclusion

The Python emulation system in GPU-Puzzles provides a powerful educational tool that makes GPU programming concepts concrete and visible. By simulating GPU execution in Python, it allows users to see exactly how their code executes across threads and blocks, helping to build intuition for parallel programming concepts without requiring deep knowledge of GPU hardware.

---

# Page: CUDA Execution

# CUDA Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.py](GPU_puzzlers.py)
- [GPU_puzzlers_files/GPU_puzzlers_14_1.svg](GPU_puzzlers_files/GPU_puzzlers_14_1.svg)
- [GPU_puzzlers_files/GPU_puzzlers_58_1.svg](GPU_puzzlers_files/GPU_puzzlers_58_1.svg)
- [README.md](README.md)
- [lib.py](lib.py)
- [robot.png](robot.png)

</details>



This page documents how the GPU Puzzles system compiles and executes actual CUDA code on the GPU. It covers the process of converting Python-like code written by learners into optimized CUDA kernels that run efficiently on NVIDIA GPUs. For information about how the system emulates GPU execution in Python for visualization and debugging, see [Python Emulation](#5.1).

## Overview

At its core, GPU Puzzles uses the Numba library to translate Python code into CUDA kernels that execute on the GPU. The `CudaProblem` class orchestrates this process, providing a framework for defining puzzle requirements, compiling user solutions, executing them on the GPU, and verifying the results.

```mermaid
graph TB
    subgraph "CUDA Execution Flow"
        direction LR
        UserCode["User's Python Code Solution"]
        NumbaCompile["Numba JIT Compilation"]
        CUDAKernel["CUDA Kernel"]
        GPUExecution["GPU Execution"]
        Results["Output Results"]
        
        UserCode --> NumbaCompile
        NumbaCompile --> CUDAKernel
        CUDAKernel --> GPUExecution
        GPUExecution --> Results
    end
```

Sources: [lib.py:338-346](), [README.md:14-16]()

## Compilation Process

### Python to CUDA Translation

GPU Puzzles leverages Numba's just-in-time (JIT) compilation capabilities to translate Python functions into CUDA kernels. This happens through the `run_cuda` method in the `CudaProblem` class.

```mermaid
flowchart LR
    A["User Function"] -->|"Wrapped with numba.cuda"| B["CUDA-Ready Function"]
    B -->|"JIT Compilation"| C["CUDA Kernel"]
    C -->|"Launch Configuration"| D["Executable Kernel"]
    
    subgraph "run_cuda Method"
        B
        C
        D
    end
```

When a user provides a solution to a puzzle, the following transformation happens:

1. The user-defined function (e.g., `map_test`) is provided with a `cuda` object
2. This function returns a callable that defines the kernel logic
3. The callable is compiled using `numba.cuda.jit()`
4. The resulting kernel is executed with the specified grid and block dimensions

Sources: [lib.py:338-345](), [GPU_puzzlers.py:71-76]()

## Kernel Launch Configuration

One of the key aspects of CUDA programming is configuring the grid and block dimensions. In GPU Puzzles, this is handled through `blockspergrid` and `threadsperblock` parameters in the `CudaProblem` constructor.

```mermaid
classDiagram
    class CudaProblem {
        +fn: function
        +blockspergrid: Coord
        +threadsperblock: Coord
        +run_cuda()
    }
    
    class Coord {
        +x: int
        +y: int
        +tuple(): tuple
    }
    
    CudaProblem --> Coord: uses for dimensions
```

The `Coord` class provides a convenient way to specify the x and y dimensions for both the grid (blocks) and the block (threads) configuration. These are converted to tuples when launching the CUDA kernel.

Sources: [lib.py:85-98](), [lib.py:342-344]()

## Execution Process

### Kernel Execution Flow

The execution of CUDA kernels follows this sequence:

1. The `run_cuda` method is called on a `CudaProblem` instance
2. The user's function is wrapped with `numba.cuda`
3. The function is JIT-compiled with `numba.cuda.jit`
4. The kernel is launched with the specified grid and block dimensions
5. Output data is returned after kernel execution completes

```mermaid
sequenceDiagram
    participant CP as CudaProblem
    participant NC as numba.cuda
    participant GPU as GPU
    
    CP->>CP: run_cuda()
    CP->>NC: fn(numba.cuda)
    NC->>NC: jit(fn)
    NC->>GPU: Launch kernel
    GPU->>GPU: Execute kernel
    GPU->>CP: Return output data
```

Sources: [lib.py:338-346]()

### Memory Management

CUDA execution involves transferring data between the host (CPU) and device (GPU) memory. In GPU Puzzles, Numba handles these transfers automatically:

1. Input arrays are transferred to the GPU
2. The kernel operates on GPU memory
3. Results are transferred back to the host

The `run_cuda` method passes input arrays, output arrays, and additional arguments to the kernel:

```mermaid
graph LR
    subgraph "CPU Memory"
        Inputs["Input Arrays"]
        OutputArray["Output Array"]
        Args["Additional Args"]
    end
    
    subgraph "GPU Memory"
        GPUInputs["GPU Input Arrays"]
        GPUOutput["GPU Output Array"]
        GPUArgs["GPU Arguments"]
        Kernel["CUDA Kernel"]
    end
    
    Inputs -->|"Transfer"| GPUInputs
    OutputArray -->|"Allocate"| GPUOutput
    Args -->|"Transfer"| GPUArgs
    
    GPUInputs --> Kernel
    GPUArgs --> Kernel
    Kernel --> GPUOutput
    
    GPUOutput -->|"Transfer back"| OutputArray
```

Sources: [lib.py:341-345]()

## Result Verification

After a kernel executes, the `check` method in `CudaProblem` verifies the results against a reference implementation:

1. Runs the user's solution using `run_cuda()`
2. Computes the expected output using the `spec` function
3. Compares the results using `np.testing.assert_allclose()`
4. Reports success or displays the differences

```mermaid
sequenceDiagram
    participant CP as CudaProblem
    participant UC as User Code
    participant Spec as Specification

    CP->>UC: run_cuda()
    UC->>CP: Return actual output
    CP->>Spec: spec(*inputs)
    Spec->>CP: Return expected output
    CP->>CP: Compare results
    alt Results match
        CP->>CP: Display success message
    else Results differ
        CP->>CP: Display differences
    end
```

Sources: [lib.py:399-457](), [GPU_puzzlers.py:114-121]()

## Integration with the Learning Framework

The CUDA execution system is integrated into the broader learning framework through the `CudaProblem` class. Each puzzle follows this workflow:

1. Define a specification function that implements the desired behavior
2. Create a test function that users must complete
3. Instantiate a `CudaProblem` with appropriate parameters
4. Call `show()` to visualize the problem
5. Call `check()` to execute and verify the user's solution

```mermaid
flowchart TD
    subgraph "Puzzle Definition"
        SpecFunction["Specification Function"]
        TestFunction["Test Function Template"]
        ProblemInstance["CudaProblem Instance"]
    end
    
    subgraph "User Interaction"
        SolutionCode["User's Solution Code"]
        Visualization["Visualization via show()"]
        Verification["Verification via check()"]
    end
    
    subgraph "CUDA Execution"
        Compilation["JIT Compilation"]
        Execution["GPU Execution"]
        ResultComparison["Result Comparison"]
    end
    
    SpecFunction --> ProblemInstance
    TestFunction --> ProblemInstance
    ProblemInstance --> Visualization
    
    SolutionCode --> TestFunction
    ProblemInstance --> Verification
    
    Verification --> Compilation
    Compilation --> Execution
    Execution --> ResultComparison
    SpecFunction --> ResultComparison
```

Sources: [GPU_puzzlers.py:89-92](), [lib.py:398-457]()

## CUDA vs Python Emulation

The GPU Puzzles system provides two execution paths: actual CUDA execution and Python emulation:

```mermaid
graph TD
    subgraph "Execution Paths"
        UserCode["User's Solution"]
        
        subgraph "CUDA Execution"
            CUDACompile["JIT Compilation"]
            GPUExec["GPU Execution"]
            Results["Actual GPU Results"]
        end
        
        subgraph "Python Emulation"
            PyEmulation["Thread-by-Thread Emulation"]
            VisualState["Visual State Tracking"]
            Visualization["Interactive Visualization"]
        end
        
        UserCode --> CUDACompile
        UserCode --> PyEmulation
        
        CUDACompile --> GPUExec --> Results
        PyEmulation --> VisualState --> Visualization
    end
```

- **CUDA Execution (`run_cuda`)**: Compiles and runs the code on the GPU for performance and verification
- **Python Emulation (`run_python`)**: Executes the code in Python while tracking data flow for visualization

Sources: [lib.py:338-346](), [lib.py:347-363]()

## Error Handling

When CUDA kernels fail, either during compilation or execution, the system handles errors through Numba's error system. Common errors include:

1. Type errors (Python dynamic types vs CUDA static types)
2. Unsupported Python features in CUDA context
3. Out-of-bounds memory access
4. Thread synchronization issues

The system provides informative error messages to help users debug their solutions.

Sources: [lib.py:399-457](), [README.md:53-62]()

## CUDA Environment Requirements

For the puzzles to execute actual CUDA code, the system requires:

1. NVIDIA GPU with CUDA support
2. Numba library with CUDA capabilities
3. Compatible CUDA driver and toolkit

When running in Google Colab, users must select a GPU runtime using the "Runtime / Change runtime type" option and set the "Hardware accelerator" to "GPU".

Sources: [README.md:23-25]()

## Summary

The CUDA execution system in GPU Puzzles provides a bridge between Python code and GPU hardware, allowing learners to write GPU kernels in a familiar Python syntax while experiencing true GPU acceleration. The `CudaProblem` class orchestrates the compilation, execution, and verification process, enabling an interactive learning experience that combines the ease of Python with the power of GPU computing.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_puzzlers.ipynb](GPU_puzzlers.ipynb)
- [README.md](README.md)

</details>



This page provides detailed instructions for setting up and running GPU-Puzzles, an interactive learning tool designed to teach GPU programming concepts through hands-on coding challenges.

## Overview

GPU-Puzzles is an educational tool that teaches GPU programming through a series of progressively more challenging puzzles. Instead of learning through theoretical concepts, you'll dive directly into writing CUDA code using Python and Numba. The puzzles are designed to build intuition about GPU architecture and programming patterns by having you implement common operations like mapping, reduction, and matrix multiplication.

For a broader overview of the system, see [Overview](#1). For technical details about the underlying implementation, see [Implementation Details](#5).

Sources: [README.md:5-19]()

## Requirements

To work with GPU-Puzzles, you'll need:

1. A Python environment with the following packages:
   - Numba
   - NumPy
   - Jupyter Notebook or Google Colab
2. Access to a GPU (either local or cloud-based)

Sources: [README.md:20-25](), [GPU_puzzlers.ipynb:42-53]()

## Setup Options

There are two primary ways to set up GPU-Puzzles:

### Option 1: Google Colab (Recommended)

Google Colab provides free GPU access and is the recommended environment for these puzzles.

1. Open the notebook in Google Colab using this link: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/srush/GPU-Puzzles/blob/main/GPU_puzzlers.ipynb)
2. Make your own copy of the notebook by going to **File > Save a copy in Drive**
3. Enable GPU acceleration:
   - Go to **Runtime > Change runtime type**
   - Set **Hardware accelerator** to **GPU**
   - Click **Save**
4. Run the setup cell to install dependencies:
   ```python
   !pip install -qqq git+https://github.com/chalk-diagrams/planar git+https://github.com/danoneata/chalk@srush-patch-1
   !wget -q https://github.com/srush/GPU-Puzzles/raw/main/robot.png https://github.com/srush/GPU-Puzzles/raw/main/lib.py
   ```

### Option 2: Local Setup

If you prefer to run the puzzles locally:

1. Clone the repository:
   ```bash
   git clone https://github.com/srush/GPU-Puzzles.git
   cd GPU-Puzzles
   ```
2. Install dependencies:
   ```bash
   pip install numba numpy jupyter
   pip install git+https://github.com/chalk-diagrams/planar git+https://github.com/danoneata/chalk@srush-patch-1
   ```
3. Ensure you have local GPU support configured for Numba

4. Launch Jupyter Notebook:
   ```bash
   jupyter notebook GPU_puzzlers.ipynb
   ```

Sources: [README.md:23-27](), [GPU_puzzlers.ipynb:129-132]()

## Setup Flow Diagram

```mermaid
flowchart TD
    subgraph "Setup Process"
        A["Choose Environment"] --> B1["Google Colab Setup"]
        A --> B2["Local Setup"]
        
        B1 --> C1["Open Notebook in Colab"]
        C1 --> D1["Make Copy of Notebook"]
        D1 --> E1["Enable GPU Runtime"]
        E1 --> F["Run Setup Cell"]
        
        B2 --> C2["Clone Repository"]
        C2 --> D2["Install Dependencies"]
        D2 --> E2["Configure GPU Support"]
        E2 --> F
        
        F --> G["Import Required Libraries"]
        G --> H["Start Solving Puzzles"]
    end
```

Sources: [README.md:23-27](), [GPU_puzzlers.ipynb:129-153]()

## Running Your First Puzzle

Once you've set up the environment, you can start working on the puzzles. The notebook guides you through a series of puzzles, starting with simple operations and progressively getting more complex.

### How Puzzles Work

Each puzzle follows this structure:

1. **Problem Description**: Explains what you need to implement
2. **Function Template**: Contains a `call` function with placeholders for your code
3. **Visual Representation**: Shows the puzzle's input and output structure
4. **Check Function**: Verifies your solution against the expected output

Sources: [GPU_puzzlers.ipynb:184-188](), [GPU_puzzlers.ipynb:326-345]()

### Puzzle Execution Flow

```mermaid
graph TD
    subgraph "Puzzle Execution Process"
        direction LR
        A["User Code"] --> B["CudaProblem.check()"]
        B --> C{"Valid Solution?"}
        
        C -->|"Yes"| D["Success Message"]
        C -->|"No"| E["Error Message with Expected Output"]
        
        subgraph "Internal Execution Flow"
            B --> F["run_cuda()"]
            B --> G["run_python()"]
            F --> H["Compile with Numba"]
            H --> I["Execute on GPU"]
            G --> J["Execute Reference Implementation"]
            I --> K["Compare Results"]
            J --> K
        end
    end
```

Sources: [GPU_puzzlers.ipynb:374-376](), [GPU_puzzlers.ipynb:569-570]()

## The Puzzle Structure

The puzzles are structured to teach you various GPU programming concepts progressively. Each puzzle is represented by a `CudaProblem` instance with the following components:

| Component | Description |
|-----------|-------------|
| `name` | Name of the puzzle |
| `fn` | Function that returns the CUDA kernel |
| `inputs` | Input arrays for the kernel |
| `out` | Output array to store results |
| `blockspergrid` | Grid dimensions (using `Coord` objects) |
| `threadsperblock` | Block dimensions (using `Coord` objects) |
| `spec` | Reference implementation for validation |

Here's an example of a puzzle definition:

```python
problem = CudaProblem(
    "Map", map_test, [a], out, threadsperblock=Coord(SIZE, 1), spec=map_spec
)
```

Sources: [GPU_puzzlers.ipynb:338-344]()

## Writing CUDA Code with Numba

When writing solutions, keep in mind that the code looks like Python but is actually translated to CUDA. There are some important limitations:

1. You cannot use Python features like list comprehensions
2. You cannot access NumPy properties like `shape` or `size` (these are provided as function arguments)
3. Only basic operations are supported: arithmetic operations, array indexing, loops, and conditionals
4. Local variables are supported

Each thread has access to its indices through:
- `cuda.threadIdx.x`, `cuda.threadIdx.y` - Thread indices within a block
- `cuda.blockIdx.x`, `cuda.blockIdx.y` - Block indices
- `cuda.blockDim.x`, `cuda.blockDim.y` - Block dimensions

For shared memory operations:
- Use `cuda.shared.array()` to allocate shared memory
- Call `cuda.syncthreads()` to synchronize threads within a block

Sources: [GPU_puzzlers.ipynb:198-206](), [GPU_puzzlers.ipynb:216-217](), [GPU_puzzlers.ipynb:488-494]()

## GPU Programming Concepts

As you progress through the puzzles, you'll learn these key GPU programming concepts:

1. **Basic Thread Operations**: Single-thread operations (Map, Zip)
2. **Thread Coordination**: Working with boundary conditions (Guards)
3. **Multi-dimensional Operations**: Working with 2D data (Map 2D, Broadcast)
4. **Block Management**: Organizing threads into blocks (Blocks, Blocks 2D)
5. **Memory Management**: Using shared memory for efficiency (Shared, Pooling)
6. **Advanced Algorithms**: Implementing complex operations (Dot Product, Convolution, Prefix Sum, Axis Sum, Matrix Multiply)

For more details on these concepts, see [GPU Programming Concepts](#3).

Sources: [README.md:54-121](), [README.md:183-1158]()

## Troubleshooting

If you encounter issues:

1. **Compilation Errors**: Usually due to using unsupported Python features. Stick to basic operations.
2. **Incorrect Results**: Check thread indices and array bounds. Make sure you're accessing the correct elements.
3. **GPU Not Available**: In Colab, verify that you've enabled GPU runtime. For local setup, check your CUDA installation.
4. **Library Not Found**: Run the setup cell again to install dependencies.

## Next Steps

After getting set up and understanding the basics, you're ready to start solving puzzles! Begin with Puzzle 1 (Map) and work your way through the challenges. 

For a more detailed breakdown of the puzzle progression, see [Puzzle Progression](#4).

Sources: [README.md:54-120]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides guidelines for contributing to the GPU-Puzzles repository. The repository is designed as an educational tool to teach GPU programming through interactive puzzles using NUMBA to translate Python code to CUDA kernels. For an overview of the repository's purpose and structure, see [Overview](#1).

## Types of Contributions

The GPU-Puzzles repository welcomes several types of contributions:

1. **New puzzles**: Extending the learning path with additional GPU programming concepts
2. **Puzzle improvements**: Enhancing existing puzzles with clearer instructions or better visualizations
3. **Documentation**: Improving explanations, adding comments, or creating additional learning resources
4. **Bug fixes**: Correcting issues in the puzzle implementations or supporting code
5. **Performance optimizations**: Improving the efficiency of example solutions or the puzzle framework

```mermaid
graph TD
    subgraph "Contribution Types"
        NewPuzzles["New Puzzles"]
        Improvements["Puzzle Improvements"]
        Docs["Documentation"]
        Bugs["Bug Fixes"]
        Perf["Performance Optimizations"]
    end
    
    NewPuzzles --> LearningPath["Extends the Learning Path"]
    Improvements --> UserExp["Enhances User Experience"]
    Docs --> Understanding["Improves Understanding"]
    Bugs --> Reliability["Increases Reliability"]
    Perf --> Efficiency["Improves Efficiency"]
```

Sources: [README.md:5-20]()

## Development Environment Setup

To contribute to GPU-Puzzles, you'll need to set up a development environment with the required dependencies:

1. **Fork and clone the repository**: Start by forking the repository on GitHub and cloning it to your local machine

2. **Install dependencies**:
   - NUMBA (for CUDA kernel compilation)
   - NumPy (for array operations)
   - Jupyter (for notebook functionality)
   - Chalk (for visualizations)

3. **GPU access**: A CUDA-compatible GPU is required for testing puzzles

```mermaid
flowchart LR
    subgraph "Setup Process"
        direction TB
        Fork["Fork Repository"]
        Clone["Clone to Local Machine"]
        Install["Install Dependencies"]
        Configure["Configure GPU Access"]
        Test["Run Existing Puzzles"]
    end
    
    Fork --> Clone --> Install --> Configure --> Test
```

Sources: [README.md:23-36]()

## Repository Structure

Understanding the repository structure is essential for effective contributions:

```mermaid
graph TD
    subgraph "Core Components"
        direction LR
        Notebook["GPU_puzzlers.ipynb<br>Main Interactive Notebook"]
        PuzzlerDefs["GPU_puzzlers.py<br>Puzzle Definitions"]
        LibFile["lib.py<br>Core Framework"]
    end
    
    subgraph "Supporting Components"
        VisualizationAssets["SVG Diagrams"]
        Documentation["README.md"]
    end
    
    Notebook --> PuzzlerDefs
    Notebook --> LibFile
    LibFile --> VisualizationAssets
    Documentation --> Notebook
```

Sources: [README.md:1-42]()

## Creating New Puzzles

When creating new puzzles, follow these guidelines to ensure they integrate well with the existing progression:

### Puzzle Structure

Each puzzle in GPU-Puzzles follows a standard structure:

1. **Specification function**: Defines the expected output using pure Python/NumPy
2. **Test function**: Implements the GPU kernel to be completed by the user
3. **Input data**: Test data for the puzzle
4. **CudaProblem instance**: Encapsulates the puzzle with visualization and validation

```mermaid
classDiagram
    class PuzzleStructure {
        +spec_function() : Output reference implementation
        +test_function() : GPU kernel with missing code
        +input_data : Test arrays
        +CudaProblem : Validation and visualization
    }
    
    class CudaProblem {
        +name : string
        +fn : function
        +inputs : list
        +out : array
        +blockspergrid : Coord
        +threadsperblock : Coord
        +spec : function
        +run_cuda()
        +run_python()
        +check()
        +show()
    }
    
    PuzzleStructure --> CudaProblem : uses
```

Sources: [README.md:55-116](), [README.md:122-180]()

### Educational Progression

New puzzles should fit into the educational progression and teach concepts in a logical order:

1. **Basic Operations** → **Block Management** → **Memory Optimization** → **Advanced Algorithms**
2. Each puzzle should build on concepts taught in previous puzzles
3. Each puzzle should focus on a specific GPU programming concept

```mermaid
graph TD
    subgraph "Current Puzzle Progression"
        direction TB
        Basic["Basic Operations<br>1-5"]
        Blocks["Block Management<br>6-7"]
        Memory["Memory Optimization<br>8-9"]
        Algorithms["Advanced Algorithms<br>10-14"]
    end
    
    subgraph "Integration Points for New Puzzles"
        direction TB
        ExtendBasic["New Basic Operations"]
        ExtendBlocks["New Block Management Techniques"]
        ExtendMemory["New Memory Optimization Strategies"]
        ExtendAlgorithms["New Advanced Algorithms"]
        NewConcepts["Entirely New Concept Categories"]
    end
    
    Basic --> Blocks --> Memory --> Algorithms
    Basic --> ExtendBasic
    Blocks --> ExtendBlocks
    Memory --> ExtendMemory
    Algorithms --> ExtendAlgorithms
    Algorithms --> NewConcepts
```

Sources: [README.md:55-1158]()

## Coding Standards

When contributing code to GPU-Puzzles, adhere to these standards:

1. **CUDA/Numba constraints**:
   - Code must be compatible with Numba's CUDA implementation
   - Avoid Python features not supported in CUDA context (list comprehensions, NumPy properties, etc.)
   - Limit operations to basic arithmetic, array indexing, loops, and conditionals

2. **Code clarity**:
   - Provide clear comments explaining the GPU concepts being demonstrated
   - Use descriptive variable names
   - Keep solutions concise and focused on the concept being taught

3. **Performance considerations**:
   - Optimize for educational clarity first, performance second
   - Document the performance characteristics (global reads/writes, shared memory usage)

```mermaid
graph TD
    subgraph "Code Requirements"
        CudaCompatibility["CUDA/Numba Compatibility"]
        Clarity["Code Clarity"]
        Performance["Performance Considerations"]
        Progression["Educational Progression"]
    end
    
    subgraph "Constraints"
        NoListComp["No List Comprehensions"]
        NoNumpyProps["No NumPy Properties"]
        BasicOps["Basic Operations Only"]
        ClearComments["Clear Comments"]
        DescriptiveNames["Descriptive Variables"]
        Conciseness["Conciseness"]
        EducationalFocus["Educational Focus"]
    end
    
    CudaCompatibility --> NoListComp & NoNumpyProps & BasicOps
    Clarity --> ClearComments & DescriptiveNames & Conciseness
    Performance --> EducationalFocus
    Progression --> EducationalFocus
```

Sources: [README.md:59-65]()

## Testing Guidelines

Before submitting a contribution, ensure that:

1. **All puzzles work**: Run through the entire notebook to verify that all puzzles work correctly
2. **Validation passes**: Each puzzle has a `.check()` method that validates its output against the specification
3. **Visualizations work**: The `.show()` method should produce clear visualizations of the operations
4. **Performance is reasonable**: Check the score displayed for each puzzle to ensure reasonable GPU memory access patterns

```mermaid
flowchart LR
    subgraph "Testing Process"
        direction TB
        RunNotebook["Run Full Notebook"]
        CheckValidation["Validate Against Spec"]
        VerifyVisualization["Verify Visualizations"]
        AssessPerformance["Assess Performance"]
    end
    
    RunNotebook --> CheckValidation --> VerifyVisualization --> AssessPerformance
```

Sources: [README.md:93-116](), [README.md:175-180]()

## Documentation Requirements

Good documentation is essential for educational materials. When contributing:

1. **Puzzle descriptions**: Clearly explain what the puzzle is teaching and the expected outcome
2. **Comments**: Add clear comments to illustrate key GPU concepts in the code
3. **Tips and warnings**: Include tips and warnings about common pitfalls
4. **Performance characteristics**: Document the expected performance characteristics

### Example Documentation Format

| Section | Content |
|---------|---------|
| Puzzle Title | Concise title describing the concept |
| Description | Brief explanation of the concept being taught |
| Task | Clear description of what the user needs to implement |
| Tips | Helpful hints for solving the puzzle |
| Warnings | Common pitfalls to avoid |
| Expected Output | Description of the expected output |

Sources: [README.md:55-70](), [README.md:182-191]()

## Pull Request Process

When submitting contributions to GPU-Puzzles, follow this process:

1. **Create a branch**: Create a new branch for your contribution
2. **Make changes**: Implement your changes according to the guidelines
3. **Test thoroughly**: Ensure all puzzles work correctly
4. **Submit PR**: Submit a pull request with a clear description of your changes
5. **Review process**: Respond to review feedback and make necessary adjustments

```mermaid
sequenceDiagram
    participant Contributor
    participant Repository
    participant Maintainer
    
    Contributor->>Repository: Fork Repository
    Contributor->>Contributor: Create Branch
    Contributor->>Contributor: Implement Changes
    Contributor->>Contributor: Test Changes
    Contributor->>Repository: Submit Pull Request
    Repository->>Maintainer: Notify of PR
    Maintainer->>Repository: Review Changes
    
    alt Changes Approved
        Maintainer->>Repository: Merge Changes
        Repository->>Contributor: Notify of Merge
    else Changes Need Work
        Maintainer->>Repository: Request Changes
        Repository->>Contributor: Notify of Requested Changes
        Contributor->>Contributor: Implement Requested Changes
        Contributor->>Repository: Update Pull Request
    end
```

Sources: [README.md:1-4]()

## Code of Conduct

To maintain a positive educational community:

1. **Be respectful**: Treat all contributors with respect
2. **Focus on education**: Remember that the repository is an educational resource
3. **Give constructive feedback**: When reviewing contributions, provide constructive feedback
4. **Be patient with learners**: Not all contributors will have the same level of GPU programming expertise

Sources: [README.md:5-20](), [LICENSE:1-22]()

## License and Copyright

When contributing to GPU-Puzzles, be aware that:

1. All contributions will be under the MIT License
2. You must have the right to contribute any code you submit
3. Your contributions will be credited appropriately

Sources: [LICENSE:1-22]()