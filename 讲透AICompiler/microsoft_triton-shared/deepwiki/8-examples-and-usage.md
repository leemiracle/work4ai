<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/triton-shared · page 8 Examples and Usage · fetched 2026-11-17 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/test_load_2d_tensor_block.py](python/examples/test_load_2d_tensor_block.py)
- [python/examples/test_load_2d_tensor_col.py](python/examples/test_load_2d_tensor_col.py)
- [python/examples/test_matmul.py](python/examples/test_matmul.py)
- [python/examples/test_modulo.py](python/examples/test_modulo.py)
- [python/examples/test_reduce.py](python/examples/test_reduce.py)
- [python/examples/test_softmax.py](python/examples/test_softmax.py)
- [python/examples/test_splat.py](python/examples/test_splat.py)
- [python/examples/test_vec_add.py](python/examples/test_vec_add.py)

</details>



This page provides practical examples of using triton-shared for accelerating common neural network operations. It demonstrates how to implement kernels using Triton's programming model, optimize their performance, and benchmark them against reference implementations. For information about the architecture and conversion systems, see [Architecture](#2) and [Conversion Systems](#3).

## Overview of Examples

The triton-shared repository includes comprehensive example implementations that demonstrate Triton kernels for common operations and memory access patterns:

**Core Operation Examples**
```mermaid
flowchart TD
    Examples["triton-shared Examples"] --> BasicOps["Basic Operations"]
    Examples --> MemoryPatterns["Memory Access Patterns"]
    Examples --> CompilerInspection["Compiler Pipeline Inspection"]
    
    BasicOps --> VecAdd["Vector Addition\n(add_kernel)"]
    BasicOps --> MatMul["Matrix Multiplication\n(matmul_kernel)"]
    BasicOps --> Softmax["Softmax\n(softmax_kernel)"]
    BasicOps --> Reduce["Reduction\n(reduce_kernel_2d)"]
    BasicOps --> Splat["Splat Operation\n(splat)"]
    
    MemoryPatterns --> Load2DCol["2D Column Loading\n(test_load_2d_tensor_col)"]
    MemoryPatterns --> Load2DBlock["2D Block Loading\n(test_load_2d_tensor_block)"]
    MemoryPatterns --> ModuloOps["Modulo Patterns\n(test_modulo)"]
    
    CompilerInspection --> InspectIR["Intermediate Representations\n(ttir, ttsharedir, llir)"]
    
    VecAdd --> VecAddFile["test_vec_add.py"]
    MatMul --> MatMulFile["test_matmul.py"]
    Softmax --> SoftmaxFile["test_softmax.py"]
    Reduce --> ReduceFile["test_reduce.py"]
    Splat --> SplatFile["test_splat.py"]
    Load2DCol --> Load2DColFile["test_load_2d_tensor_col.py"]
    Load2DBlock --> Load2DBlockFile["test_load_2d_tensor_block.py"]
    ModuloOps --> ModuloFile["test_modulo.py"]
```

Sources: [python/examples/test_vec_add.py](), [python/examples/test_matmul.py](), [python/examples/test_softmax.py](), [python/examples/test_reduce.py](), [python/examples/test_splat.py](), [python/examples/test_load_2d_tensor_col.py](), [python/examples/test_load_2d_tensor_block.py](), [python/examples/test_modulo.py]()

## Common Structure of Examples

All examples follow a similar structure:

1. **Kernel Definition**: A function decorated with `@triton.jit` that implements the core computation
2. **Python Wrapper**: A function that sets up inputs/outputs and launches the kernel
3. **Test Function**: Verifies correctness against a PyTorch reference implementation
4. **Benchmark Function**: Measures performance compared to PyTorch

```mermaid
flowchart TD
    KernelDef["@triton.jit\nKernel Definition"] --> ProgramID["tl.program_id(axis)\nParallelization"]
    ProgramID --> MemPointers["Pointer Arithmetic\nOffsets Calculation"]
    MemPointers --> MemLoad["tl.load(ptr, mask)\nLoad Input Data"]
    MemLoad --> Compute["Computation\n(tl.dot, arithmetic ops)"]
    Compute --> MemStore["tl.store(ptr, value, mask)\nStore Result"]
    
    subgraph "Meta-parameters"
        BlockSize["BLOCK_SIZE: tl.constexpr\n(Tile Size)"]
        NumWarps["num_warps\n(Threads per Kernel)"]
    end
    
    subgraph "Launch Grid"
        GridSize["grid = lambda meta: (...)\n(Number of Kernels)"]
    end
    
    BlockSize --> KernelDef
    NumWarps --> KernelDef
    GridSize --> KernelDef
```

Sources: [python/examples/test_vec_add.py:8-34](), [python/examples/test_matmul.py:33-108](), [python/examples/test_layernorm.py:29-76](), [python/examples/test_softmax.py:8-29]()

## Vector Addition Example

The vector addition example demonstrates the simplest use case of Triton - element-wise operations with 1D parallelism.

### Key Implementation Details

1. The kernel `add_kernel` takes input pointers, output pointer, size, and block size
2. It divides the input vectors into blocks processed by different program instances
3. It uses masks to handle cases where the vector size isn't a multiple of the block size

```
@triton.jit
def add_kernel(
    x_ptr,          # Pointer to first input vector
    y_ptr,          # Pointer to second input vector
    output_ptr,     # Pointer to output vector
    n_elements,     # Size of the vector
    BLOCK_SIZE: tl.constexpr,  # Number of elements per program
):
    # Get program ID and calculate offsets
    pid = tl.program_id(axis=0)
    block_start = pid * BLOCK_SIZE
    offsets = block_start + tl.arange(0, BLOCK_SIZE)
    mask = offsets < n_elements
    
    # Load inputs, compute sum, and store result
    x = tl.load(x_ptr + offsets, mask=mask)
    y = tl.load(y_ptr + offsets, mask=mask)
    output = x + y
    tl.store(output_ptr + offsets, output, mask=mask)
```

The Python wrapper function `add()` allocates the output tensor and launches the kernel with an appropriate grid size.

Sources: [python/examples/test_vec_add.py:8-34](), [python/examples/test_vec_add.py:37-53]()

## Matrix Multiplication Example

The matrix multiplication example demonstrates a more complex operation with 2D tiled access patterns.

### Key Implementation Details

1. The kernel `matmul_kernel` implements a blocked matrix multiplication algorithm
2. It uses a grouped ordering of program IDs to promote L2 cache reuse
3. It accumulates partial results in higher precision (float32) for numerical stability
4. It supports fusing activation functions (like leaky_relu) into the kernel

### Memory Access Pattern

```mermaid
flowchart TD
    MatrixA["Matrix A (M×K)"] --> Blocks["Tiled Blocks"]
    MatrixB["Matrix B (K×N)"] --> Blocks
    Blocks --> DotProduct["tl.dot(a, b)\nMatrix Multiplication"]
    DotProduct --> Accumulate["accumulator += result\nAccumulate Results"]
    Accumulate --> Optional["Optional Activation\n(e.g., leaky_relu)"]
    Optional --> StoreOutput["Store to Output Matrix C"]
    
    subgraph "Per-Block Processing"
        LoadA["Load Block from A\na = tl.load(a_ptrs, mask)"]
        LoadB["Load Block from B\nb = tl.load(b_ptrs, mask)"]
        Multiply["Multiply Blocks\naccumulator += tl.dot(a, b)"]
        AdvanceK["Advance to Next K Block"]
        
        LoadA --> LoadB --> Multiply --> AdvanceK
        AdvanceK --> |"Loop until K dimension\nis fully processed"| LoadA
    end
```

Sources: [python/examples/test_matmul.py:33-108](), [python/examples/test_matmul.py:119-142]()

## Reduction Example

The reduction example demonstrates how to implement efficient parallel reduction operations using `tl.make_block_ptr` and `triton.language.sum`.

### Key Implementation Details

1. The kernel `reduce_kernel_2d` processes reductions along one dimension using block pointers
2. It uses `tl.make_block_ptr` for structured memory access with proper boundary checking
3. It demonstrates how to inspect the compilation pipeline intermediate representations
4. Each program instance processes a different stride of the input data

### Processing Flow

```mermaid
flowchart TD
    InputTensor["Input Tensor\n(n_elements × tl.num_programs)"] --> ProgramGrid["Program Grid\n(n_cols programs)"]
    
    subgraph "Per-Program Operations"
        BlockPtr["Create Block Pointer\ntl.make_block_ptr(base, shape, strides, offsets)"]
        LoadData["Load Block\ntl.load(block_ptr, boundary_check=[0])"]
        Reduce["Reduce Sum\ntl.sum(x, axis=0)"]
        StoreResult["Store Result\ntl.store(output_ptr + pid0, output)"]
        
        BlockPtr --> LoadData --> Reduce --> StoreResult
    end
    
    ProgramGrid --> BlockPtr
    StoreResult --> OutputTensor["Output Tensor\n(n_cols,)"]
    
    subgraph "Compiler Inspection"
        CompileSource["triton.compiler.ASTSource"]
        CompileTarget["triton.compile(src, target)"]
        InspectIRs["ret.asm['ttir']\nret.asm['ttsharedir']\nret.asm['llir']\nret.asm['obj']"]
        
        CompileSource --> CompileTarget --> InspectIRs
    end
```

Sources: [python/examples/test_reduce.py:8-30](), [python/examples/test_reduce.py:44-61]()

## Softmax Example

The softmax example demonstrates how to implement a row-wise normalization operation.

### Key Implementation Details

1. The kernel `softmax_kernel` processes each row of the input independently
2. It subtracts the maximum value for numerical stability
3. It computes the exponential and normalizes by the sum
4. It adapts the number of warps based on the block size for optimal performance

### Processing Flow

```mermaid
flowchart TD
    Input["Input Matrix"] --> RowProcess["Process Each Row\n(One program per row)"]
    
    subgraph "Per-Row Operations"
        LoadRow["Load Row\nrow = tl.load(input_ptrs, mask)"]
        FindMax["Find Maximum\ntl.max(row, axis=0)"]
        Subtract["Subtract Maximum\nrow_minus_max = row - max"]
        Exponentiate["Exponentiate\nnumerator = tl.exp(row_minus_max)"]
        SumExp["Sum Exponents\ndenominator = tl.sum(numerator)"]
        Normalize["Normalize\nsoftmax_output = numerator / denominator"]
        Store["Store Result\ntl.store(output_ptrs, softmax_output)"]
        
        LoadRow --> FindMax --> Subtract --> Exponentiate --> SumExp --> Normalize --> Store
    end
    
    RowProcess --> LoadRow
    Store --> Output["Output Matrix"]
```

Sources: [python/examples/test_softmax.py:8-29](), [python/examples/test_softmax.py:32-58]()

## Benchmarking Utilities

The examples include a benchmarking utility to measure and compare performance:

```python
@benchmark.measure()
def bench_function(size, provider):
    # Setup input data
    # Execute operation based on provider ('torch' or 'triton')
    # Measure performance
```

Key features of the benchmarking utility:

| Feature | Description |
|---------|-------------|
| Wall Time | Measures real elapsed time using `time.perf_counter()` |
| CPU Time | Measures process CPU time using `time.process_time()` |
| Statistics | Reports average, minimum, standard deviation, and maximum times |
| Multiple Runs | Executes each operation multiple times for reliable measurements |
| CPU Backend | Selects the appropriate CPU backend for Triton |

Sources: [python/examples/test_vec_add.py:71-78](), [python/examples/test_matmul.py:160-167](), [python/examples/test_softmax.py:68-75]()

## Using the CPU Backend

All examples demonstrate the use of the CPU backend for Triton.

To use the CPU backend:

1. Import the required modules:
   ```python
   import triton
   from triton.backends.triton_shared.driver import CPUDriver
   ```

2. Set the CPU driver as active:
   ```python
   def select_cpu_backend():
       triton.runtime.driver.set_active(CPUDriver())
   ```

3. Call this function before executing any Triton kernels:
   ```python
   if __name__ == "__main__":
       benchmark.select_cpu_backend()
       # Execute kernels...
   ```

Sources: [python/examples/test_vec_add.py:81-82](), [python/examples/test_matmul.py:170-171](), [python/examples/test_softmax.py:78-79]()

## Best Practices

Based on the examples, here are some best practices for using triton-shared:

1. **Memory Access Patterns**:
   - Use tiled access patterns for better cache utilization
   - Use masks to handle boundary conditions

2. **Numerical Stability**:
   - Accumulate in higher precision (float32) when possible
   - Use techniques like maximum subtraction in softmax
   - Add small epsilon values to denominators to prevent division by zero

3. **Performance Optimization**:
   - Adjust block sizes based on the operation and data size
   - Scale the number of warps with problem complexity
   - Use constexpr meta-parameters for compile-time optimization

4. **Validation**:
   - Always test against a reference implementation
   - Use appropriate tolerance values for floating-point comparisons
   - Test with various input shapes and sizes

Sources: [python/examples/test_vec_add.py](), [python/examples/test_matmul.py](), [python/examples/test_layernorm.py](), [python/examples/test_softmax.py]()

---

