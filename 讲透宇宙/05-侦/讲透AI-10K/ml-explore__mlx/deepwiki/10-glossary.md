<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/metal.rst](docs/src/python/metal.rst)
- [docs/src/python/ops.rst](docs/src/python/ops.rst)
- [mlx/allocator.h](mlx/allocator.h)
- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/backend/metal/allocator.cpp](mlx/backend/metal/allocator.cpp)
- [mlx/backend/metal/allocator.h](mlx/backend/metal/allocator.h)
- [mlx/backend/metal/device.cpp](mlx/backend/metal/device.cpp)
- [mlx/backend/metal/device.h](mlx/backend/metal/device.h)
- [mlx/backend/metal/kernels/fp_quantized.h](mlx/backend/metal/kernels/fp_quantized.h)
- [mlx/backend/metal/kernels/fp_quantized.metal](mlx/backend/metal/kernels/fp_quantized.metal)
- [mlx/backend/metal/kernels/fp_quantized_nax.h](mlx/backend/metal/kernels/fp_quantized_nax.h)
- [mlx/backend/metal/kernels/quantized.h](mlx/backend/metal/kernels/quantized.h)
- [mlx/backend/metal/kernels/quantized.metal](mlx/backend/metal/kernels/quantized.metal)
- [mlx/backend/metal/kernels/quantized_nax.h](mlx/backend/metal/kernels/quantized_nax.h)
- [mlx/backend/metal/metal.cpp](mlx/backend/metal/metal.cpp)
- [mlx/backend/metal/metal.h](mlx/backend/metal/metal.h)
- [mlx/backend/metal/primitives.cpp](mlx/backend/metal/primitives.cpp)
- [mlx/backend/metal/quantized.cpp](mlx/backend/metal/quantized.cpp)
- [mlx/backend/metal/resident.cpp](mlx/backend/metal/resident.cpp)
- [mlx/backend/metal/resident.h](mlx/backend/metal/resident.h)
- [mlx/ops.cpp](mlx/ops.cpp)
- [mlx/ops.h](mlx/ops.h)
- [mlx/primitives.cpp](mlx/primitives.cpp)
- [mlx/primitives.h](mlx/primitives.h)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [python/src/metal.cpp](python/src/metal.cpp)
- [python/src/ops.cpp](python/src/ops.cpp)
- [python/tests/test_autograd.py](python/tests/test_autograd.py)
- [python/tests/test_ops.py](python/tests/test_ops.py)
- [python/tests/test_quantized.py](python/tests/test_quantized.py)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)
- [tests/ops_tests.cpp](tests/ops_tests.cpp)
- [tests/residency_tests.cpp](tests/residency_tests.cpp)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts specific to the MLX codebase. It aims to provide an onboarding engineer with a comprehensive understanding of the terminology used throughout the project, along with relevant code pointers for deeper exploration.

## Array

The fundamental data structure in MLX, representing a multi-dimensional array. It is a core component of the computation graph and supports various data types. An `array` in MLX is a C++ object that holds metadata (shape, strides, dtype) and a pointer to the actual data buffer. It also tracks its computational history through a `Primitive` and its inputs, enabling lazy evaluation.

**Key Characteristics:**
*   **Lazy Evaluation:** Operations on `array`s are not immediately executed but rather build a computation graph. Evaluation happens only when explicitly requested (e.g., via `mx.eval()`) or when data is accessed.
*   **Data Types (`Dtype`):** MLX supports various data types, including floating-point (e.g., `float32`, `float16`, `bfloat16`), integer (e.g., `int32`, `uint32`), and boolean [mlx/ops.h:50-50]().
*   **Shape and Strides:** An `array`'s `Shape` defines its dimensions, and `Strides` define how to traverse its elements in memory [python/tests/test_ops.py:53-58]().
*   **Status:** An `array` can be `unscheduled`, `evaluated`, or `available`. `unscheduled` means it's part of the computation graph but not yet computed [mlx/transforms.cpp:124-124]().
*   **Primitive Association:** Each `array` that is the result of a computation is associated with a `Primitive` object, which describes the operation that produced it [mlx/transforms.cpp:86-89]().

**Code Pointers:**
*   Definition and operations: [mlx/ops.h:23-36]()
*   Python Bindings for shape casting: [python/src/ops.cpp:53-58]()

Sources: [mlx/ops.h](), [python/src/ops.cpp](), [mlx/transforms.cpp](), [python/tests/test_ops.py]()

## Primitive

An abstract base class representing a fundamental operation in MLX. Every operation (e.g., addition, matrix multiplication, reshape) is implemented as a concrete subclass of `Primitive`. Primitives are the nodes in the computation graph.

**Key Responsibilities:**
*   **`eval_cpu` / `eval_gpu`:** Implement the actual computation on the CPU or GPU [mlx/primitives.h:70-75]().
*   **`jvp` (Jacobian-Vector Product):** Defines how to compute the forward-mode automatic differentiation for the primitive [mlx/primitives.h:80-83]().
*   **`vjp` (Vector-Jacobian Product):** Defines how to compute the reverse-mode automatic differentiation (gradients) for the primitive [mlx/primitives.h:88-92]().
*   **`vmap`:** Defines how to vectorize the primitive [mlx/primitives.h:100-102]().
*   **`name`:** Returns a string name for the primitive [mlx/primitives.h:105-105]().
*   **`is_equivalent`:** Checks if two primitives are functionally equivalent (used for caching and graph optimization) [mlx/primitives.h:108-110]().
*   **`output_shapes`:** Infers the output shapes given the input shapes [mlx/primitives.h:114-115]().

**Code Pointers:**
*   Definition: [mlx/primitives.h:49-125]()
*   Example Implementations: `Abs` [mlx/primitives.h:162-174](), `Add` [mlx/primitives.h:176-188](), `AddMM` [mlx/primitives.h:190-205]()
*   Base `jvp`, `vjp`, `vmap` implementations (throwing `std::invalid_argument` if not overridden): [mlx/primitives.cpp:178-209]()

### Primitive Hierarchy Example
```mermaid
graph TD
    "Primitive" --> "UnaryPrimitive"
    "Primitive" --> "AddMM"
    "UnaryPrimitive" --> "Abs"
    "UnaryPrimitive" --> "Add"
```
Sources: [mlx/primitives.h](), [mlx/primitives.cpp]()

## Computation Graph

The implicit graph formed by `array`s and `Primitive`s. When operations are applied to `array`s, they don't immediately compute results but instead add nodes (primitives) and edges (arrays) to this graph. This enables lazy evaluation, automatic differentiation, and graph optimizations like compilation.

**Key Concepts:**
*   **Nodes:** `Primitive` instances representing operations.
*   **Edges:** `array` instances representing data flow between operations.
*   **Lazy Evaluation:** The graph is built first, and computation is deferred until `mx.eval()` is called or an array's data is accessed.
*   **Tracing:** The process of building the computation graph. This happens automatically when MLX operations are used.
*   **Tape:** During evaluation, a "tape" (a `std::deque<array>`) is constructed, which is an ordered list of arrays to be computed [mlx/transforms.cpp:80-81]().

**Code Pointers:**
*   Graph building logic (DFS traversal): [mlx/transforms.cpp:111-178]()
*   Tape construction: [mlx/transforms.cpp:180-210]()

### Computation Graph Example
```mermaid
graph TD
    "InputX" --> "Add"
    "InputY" --> "Add"
    "Add" --> "OutputZ"
    "OutputZ" --> "Multiply"
    "InputW" --> "Multiply"
    "Multiply" --> "FinalResult"
```
Sources: [mlx/transforms.cpp]()

## Lazy Evaluation

A core design principle in MLX where computations are not performed immediately when an operation is called. Instead, a computation graph is built, and execution is deferred until the results are explicitly needed (e.g., by calling `mx.eval()` or accessing an array's data). This allows for optimizations like graph fusion and efficient memory management.

**Mechanism:**
1.  **Graph Construction:** Each MLX operation on `array` objects creates a `Primitive` and links it to its input `array`s, forming a directed acyclic graph (DAG). The output `array`s are marked as `unscheduled` [mlx/transforms.cpp:86-89]().
2.  **Deferred Execution:** The actual computation (calling `eval_cpu` or `eval_gpu` on primitives) only occurs when `mx.eval()` is invoked or when an `array`'s data is accessed.
3.  **`eval_impl`:** The central function responsible for traversing the computation graph, scheduling primitives, and executing them on the appropriate backend [mlx/transforms.cpp:80-82]().

**Benefits:**
*   **Optimization:** Allows the MLX runtime to analyze the entire graph and apply optimizations (e.g., kernel fusion, memory reuse) before execution.
*   **Automatic Differentiation:** The computation graph is essential for efficiently computing gradients.
*   **Backend Agnostic:** The graph can be executed on different backends (CPU, Metal, CUDA) without changing the user-facing code.

**Code Pointers:**
*   `eval_impl` function: [mlx/transforms.cpp:80-210]()
*   Async eval checks: [mlx/transforms.cpp:125-128]()

Sources: [mlx/transforms.cpp]()

## Automatic Differentiation (Autograd)

MLX provides automatic differentiation capabilities, allowing users to compute gradients of functions with respect to their inputs. This is achieved through the `jvp` (Jacobian-Vector Product) for forward-mode AD and `vjp` (Vector-Jacobian Product) for reverse-mode AD.

**Key Concepts:**
*   **`jvp` (Jacobian-Vector Product):** Computes the product of the Jacobian of a function with a given tangent vector. Useful for forward-mode AD. Each `Primitive` can implement its own `jvp` method [mlx/primitives.h:80-83]().
*   **`vjp` (Vector-Jacobian Product):** Computes the product of a cotangent vector with the Jacobian of a function. This is the core of reverse-mode AD, used for backpropagation. Each `Primitive` can implement its own `vjp` method [mlx/primitives.h:88-92]().
*   **`mx.jvp` / `mx.vjp`:** Python functions that transform a function to evaluate directional derivatives and vector-Jacobian products [python/tests/test_autograd.py:21-42]().

**Code Pointers:**
*   `Primitive::jvp` virtual method: [mlx/primitives.h:80-83]()
*   `Primitive::vjp` virtual method: [mlx/primitives.h:88-92]()
*   Example `Abs::vjp` implementation: [mlx/primitives.cpp:219-226]()
*   Python autograd tests: [python/tests/test_autograd.py:20-60]()

Sources: [mlx/primitives.h](), [mlx/primitives.cpp](), [python/tests/test_autograd.py]()

## Compilation (`mx.compile`)

MLX offers a compilation feature (`mx.compile`) to optimize and fuse sequences of operations into a single, more efficient kernel. This can significantly improve performance by reducing overheads associated with launching multiple small kernels.

**Mechanism:**
1.  **Tracing:** When a function is compiled and executed, MLX traces its execution to build a computation graph [mlx/transforms.cpp:125-128]().
2.  **Graph Optimization:** The traced graph undergoes optimization passes, including simplification and fusion of operations.
3.  **Kernel Generation:** Specialized hardware kernels are generated for the fused subgraphs.
4.  **Caching:** Compiled primitives and kernels are cached based on input shapes and types for reuse.

**Code Pointers:**
*   Tracing restrictions in `eval_impl`: [mlx/transforms.cpp:125-134]()

Sources: [mlx/transforms.cpp]()

## Backend

MLX supports multiple hardware backends for computation, including CPU, Metal (for Apple Silicon), and CUDA (for NVIDIA GPUs). The backend is chosen automatically or can be specified by the user.

**Key Components:**
*   **`Device`:** An abstraction for a computational device (CPU, GPU).
*   **`Stream`:** Represents a sequence of operations on a specific device. Operations within a stream are ordered, but operations across different streams can run concurrently [mlx/transforms.cpp:144-153]().
*   **`CommandEncoder`:** A backend-specific object responsible for encoding commands (primitive executions) to the hardware.
    *   Metal: `metal::get_command_encoder` [mlx/backend/metal/quantized.cpp:58-58]()
*   **`eval_cpu` / `eval_gpu`:** Each `Primitive` implements these methods to perform its computation on the respective backend [mlx/primitives.h:70-75]().

**Code Pointers:**
*   Metal device singleton and library loading: [mlx/backend/metal/device.cpp:82-102]()
*   Quantized kernel wrapping for Metal: [mlx/backend/metal/quantized.cpp:20-36]()

### Backend Architecture
```mermaid
graph TD
    "CppAPI" --> "Primitive"
    "Primitive" --> "eval_cpu"
    "Primitive" --> "eval_gpu"
    "eval_cpu" --> "CPUBackend"
    "eval_gpu" --> "MetalBackend"
    "eval_gpu" --> "CUDABackend"
    "MetalBackend" --> "MTL_Device"
    "CUDABackend" --> "CUDA_Device"
```
Sources: [mlx/primitives.h](), [mlx/backend/metal/device.cpp](), [mlx/backend/metal/quantized.cpp](), [mlx/transforms.cpp]()

## Quantization

MLX supports various quantization schemes to reduce model size and improve inference speed, particularly on specialized hardware.

**Key Concepts:**
*   **Quantization Modes:**
    *   `Affine`: Standard affine quantization [mlx/primitives.h:155-155]().
    *   `Mxfp4`, `Mxfp8`: MLX-specific floating-point quantization formats (4-bit and 8-bit) [mlx/primitives.h:155-155]().
    *   `Nvfp4`: NVIDIA's 4-bit floating-point format [mlx/primitives.h:155-155]().
*   **`mx.quantize` / `mx.dequantize`:** Python APIs for quantizing and dequantizing arrays [python/tests/test_quantized.py:23-41]().
*   **Group Size (`group_size`):** The number of weights that share the same quantization parameters (scale and bias) [mlx/ops.cpp:110-116]().
*   **Bits (`bits`):** The number of bits used to represent each quantized weight [mlx/ops.cpp:110-116]().

**Code Pointers:**
*   Quantization modes definition: [mlx/primitives.h:155-160]()
*   `validate_quantized_input`: [mlx/ops.cpp:110-150]()
*   Quantization test suite: [python/tests/test_quantized.py:23-108]()

Sources: [mlx/primitives.h](), [mlx/ops.cpp](), [python/tests/test_quantized.py]()

## `mlx.fast`

A namespace within MLX that contains highly optimized implementations of common operations, often with custom kernels for specific backends. These operations are designed for performance-critical parts of neural networks.

**Key Features:**
*   **Specialized Kernels:** Leverages hand-optimized kernels for operations like normalization, attention, and positional encoding.

**Code Pointers:**
*   Quantized Metal operations utilizing fast primitives: [mlx/backend/metal/quantized.cpp:1-30]()

Sources: [mlx/backend/metal/quantized.cpp]()

## `StreamOrDevice`

A utility type used in MLX C++ APIs to allow functions to accept either a `Stream` object or a `Device` object. This provides flexibility for users to specify where and how an operation should be executed.

**Code Pointers:**
*   `arange` overloads accepting `StreamOrDevice`: [mlx/ops.h:23-36]()

Sources: [mlx/ops.h]()