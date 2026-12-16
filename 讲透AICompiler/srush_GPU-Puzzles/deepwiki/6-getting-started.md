<!-- source: DeepWiki mcp.deepwiki.com · repo srush/GPU-Puzzles · page 6 Getting Started · fetched 2026-11-17 -->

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

