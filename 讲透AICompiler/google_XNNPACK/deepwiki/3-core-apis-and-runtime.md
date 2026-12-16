<!-- source: DeepWiki mcp.deepwiki.com · repo google/XNNPACK · page 3 Core APIs and Runtime · fetched 2026-11-17 -->

# Core APIs and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [bench/qs8-gemm.cc](bench/qs8-gemm.cc)
- [bench/qu8-gemm.cc](bench/qu8-gemm.cc)
- [include/xnnpack.h](include/xnnpack.h)
- [scripts/generate-f32-qs8-vcvt.sh](scripts/generate-f32-qs8-vcvt.sh)
- [scripts/generate-qs8-gemm.sh](scripts/generate-qs8-gemm.sh)
- [scripts/generate-qs8-igemm.sh](scripts/generate-qs8-igemm.sh)
- [src/enums/datatype-strings.c](src/enums/datatype-strings.c)
- [src/enums/operator-type.c](src/enums/operator-type.c)
- [src/init.c](src/init.c)
- [src/memory-planner.c](src/memory-planner.c)
- [src/microparams-init.c](src/microparams-init.c)
- [src/operator-run.c](src/operator-run.c)
- [src/operators/unary-elementwise-nc.c](src/operators/unary-elementwise-nc.c)
- [src/runtime.c](src/runtime.c)
- [src/subgraph.c](src/subgraph.c)
- [src/subgraph/argmax-pooling-2d.c](src/subgraph/argmax-pooling-2d.c)
- [src/subgraph/average-pooling-2d.c](src/subgraph/average-pooling-2d.c)
- [src/subgraph/binary.c](src/subgraph/binary.c)
- [src/subgraph/convolution-2d.c](src/subgraph/convolution-2d.c)
- [src/subgraph/deconvolution-2d.c](src/subgraph/deconvolution-2d.c)
- [src/subgraph/depthwise-convolution-2d.c](src/subgraph/depthwise-convolution-2d.c)
- [src/subgraph/fully-connected.c](src/subgraph/fully-connected.c)
- [src/subgraph/max-pooling-2d.c](src/subgraph/max-pooling-2d.c)
- [src/subgraph/reshape-helpers.c](src/subgraph/reshape-helpers.c)
- [src/subgraph/static-constant-pad.c](src/subgraph/static-constant-pad.c)
- [src/tensor.c](src/tensor.c)
- [src/xnnpack/compute.h](src/xnnpack/compute.h)
- [src/xnnpack/config.h](src/xnnpack/config.h)
- [src/xnnpack/gemm.h](src/xnnpack/gemm.h)
- [src/xnnpack/igemm.h](src/xnnpack/igemm.h)
- [src/xnnpack/internal.h](src/xnnpack/internal.h)
- [src/xnnpack/memory-planner.h](src/xnnpack/memory-planner.h)
- [src/xnnpack/microfnptr.h](src/xnnpack/microfnptr.h)
- [src/xnnpack/microparams-init.h](src/xnnpack/microparams-init.h)
- [src/xnnpack/microparams.h](src/xnnpack/microparams.h)
- [src/xnnpack/node-type-defs.h](src/xnnpack/node-type-defs.h)
- [src/xnnpack/operator-type.h](src/xnnpack/operator-type.h)
- [src/xnnpack/operator.h](src/xnnpack/operator.h)
- [src/xnnpack/params.h](src/xnnpack/params.h)
- [src/xnnpack/subgraph.h](src/xnnpack/subgraph.h)
- [src/xnnpack/vcvt.h](src/xnnpack/vcvt.h)
- [test/f32-qs8-vcvt.cc](test/f32-qs8-vcvt.cc)
- [test/f32-qu8-vcvt.cc](test/f32-qu8-vcvt.cc)
- [test/indirection.cc](test/indirection.cc)
- [test/qu8-gemm-minmax-rndnu.cc](test/qu8-gemm-minmax-rndnu.cc)
- [test/qu8-gemm-minmax-rndnu.yaml](test/qu8-gemm-minmax-rndnu.yaml)
- [test/qu8-igemm-minmax-rndnu.cc](test/qu8-igemm-minmax-rndnu.cc)
- [test/qu8-igemm-minmax-rndnu.yaml](test/qu8-igemm-minmax-rndnu.yaml)

</details>



This document provides a comprehensive overview of XNNPACK's core APIs and runtime system, which together enable the creation, management, and execution of neural network operations. These components serve as the foundation for defining computational graphs and efficiently executing them on various hardware platforms.

## Overview

XNNPACK's core API and runtime system form the central architecture that integrates all the library's functionality. The system provides:

- A public API for library initialization, operation creation, and execution
- A subgraph system for defining computational graphs
- A runtime engine for memory management and execution
- Workspace management and caching mechanisms
- Thread pool integration for parallel execution

```mermaid
graph TD
    subgraph "API Layer"
        INIT["xnn_initialize()"]
        CREATE["Create APIs<br>xnn_create_*"]
        SUBGRAPH["Subgraph APIs<br>xnn_create_subgraph()"]
        RUNTIME["Runtime APIs<br>xnn_create_runtime()"]
        RUN["Run APIs<br>xnn_run_*()"]
        
        INIT --> CREATE
        CREATE --> SUBGRAPH
        SUBGRAPH --> RUNTIME
        RUNTIME --> RUN
    end
    
    subgraph "Core Components"
        HW["Hardware Config"]
        OPERATOR["Operators"]
        MEMORY["Memory<br>Management"]
        PARAMS["Parameters"]
        THREAD["Thread Pool"]
        
        HW <--> OPERATOR
        OPERATOR <--> MEMORY
        OPERATOR <--> PARAMS
        OPERATOR <--> THREAD
    end
    
    INIT --> HW
    CREATE --> OPERATOR
    RUNTIME --> MEMORY
    RUN --> OPERATOR
    RUN --> THREAD
```

Sources: [include/xnnpack.h:1-225](), [src/init.c:1-85](), [src/runtime.c:1-200]()

## Library Initialization

Before using any functionality, XNNPACK must be initialized through `xnn_initialize()`. This function performs crucial setup operations:

1. Detects the host hardware capabilities
2. Sets up memory management through a custom or default allocator
3. Initializes global parameters

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XNNAPI as "XNNPACK API"
    participant HWConfig as "Hardware Config"
    participant Params as "Global Parameters"
    
    App->>XNNAPI: xnn_initialize(allocator)
    XNNAPI->>HWConfig: xnn_init_hardware_config()
    HWConfig-->>XNNAPI: hardware_config
    
    alt hardware not supported
        XNNAPI-->>App: xnn_status_unsupported_hardware
    else hardware supported
        XNNAPI->>Params: Set allocator (custom or default)
        XNNAPI->>Params: Set init_flags
        XNNAPI-->>App: xnn_status_success
    end
```

The initialization code in `src/init.c` shows this process:

```c
enum xnn_status xnn_initialize(const struct xnn_allocator* allocator) {
  const struct xnn_hardware_config* hardware_config = xnn_init_hardware_config();
  if (hardware_config == NULL) {
    xnn_log_error("XNNPACK initialization failed: hardware not supported");
    return xnn_status_unsupported_hardware;
  }

  if (allocator == NULL) {
    allocator = &xnn_default_allocator;
  }
  // Set up allocator and other parameters
  // ...
  
  return xnn_status_success;
}
```

Sources: [src/init.c:47-80](), [include/xnnpack.h:186-207](), [src/xnnpack/params.h:1-32]()

## Subgraph Definition

The subgraph system provides a representation of computational graphs using Values (tensors) and Nodes (operations).

### Subgraph Creation

A subgraph is created using `xnn_create_subgraph()`. This function allocates memory for the subgraph structure and initializes it:

```mermaid
classDiagram
    class xnn_subgraph {
        uint32_t external_value_ids
        struct xnn_value* values
        size_t num_values
        struct xnn_node* nodes
        size_t num_nodes
    }
    
    class xnn_value {
        uint32_t id
        enum xnn_datatype datatype
        struct xnn_shape shape
        size_t size
        enum xnn_allocation_type allocation_type
        uint32_t flags
        void* data
        uint32_t producer
        uint32_t first_consumer
        uint32_t num_consumers
    }
    
    class xnn_node {
        enum xnn_node_type type
        uint32_t id
        uint32_t inputs[XNN_MAX_INPUTS]
        uint32_t num_inputs
        uint32_t outputs[XNN_MAX_OUTPUTS]
        uint32_t num_outputs
        union params
    }
    
    xnn_subgraph "1" --> "*" xnn_value : contains
    xnn_subgraph "1" --> "*" xnn_node : contains
```

### Value Definition

Values in a subgraph represent tensors with specific properties:

- **Data type**: The type of elements (e.g., fp32, fp16, quantized int8)
- **Shape**: Dimensions of the tensor
- **Allocation type**: How memory is allocated (external, workspace, static)
- **Flags**: Marking values as inputs, outputs, or persistent

Values are added to a subgraph using functions like `xnn_define_tensor_value()` or `xnn_define_quantized_tensor_value()`.

### Node Definition

Nodes represent operations to be performed on Values. Each node type (e.g., convolution, fully connected, elementwise) has specific parameters. Nodes are added to the subgraph through operator-specific functions like `xnn_define_convolution_2d()` or `xnn_define_fully_connected()`.

Sources: [src/subgraph.c:107-148](), [src/xnnpack/subgraph.h:60-220](), [src/subgraph/fully-connected.c:1-50]()

## Runtime System

The runtime system converts a defined subgraph into an executable form, managing memory allocation and execution.

### Runtime Creation

A runtime is created from a subgraph using `xnn_create_runtime()` or its variants. This process involves:

1. Converting the subgraph representation to an optimized form
2. Planning memory allocation for workspace tensors
3. Setting up operator execution

```mermaid
graph TD
    subgraph "Runtime Creation"
        SG["Subgraph"] --> PLAN["Memory Planning"]
        PLAN --> OPT["Graph Optimization"]
        OPT --> ALLOC["Memory Allocation"]
        ALLOC --> SETUP["Operator Setup"]
    end
    
    subgraph "Runtime Execution"
        INPUTS["Set External Inputs"] --> EXEC["Execute Operations"]
        EXEC --> OUTPUTS["Get External Outputs"]
    end
    
    SETUP --> INPUTS
```

### Memory Planning

The memory planner analyzes the subgraph to determine:
- Which tensors can share memory
- The optimal order of execution to minimize memory usage
- Size requirements for workspace allocation

### Runtime Execution

Once a runtime is created, it can be executed with `xnn_run_runtime()`. This function:

1. Configures thread pool usage
2. Sets up execution context
3. Invokes operators in the correct sequence
4. Manages intermediate tensor data

Sources: [src/runtime.c:185-217](), [src/runtime.c:350-400](), [src/runtime.c:1167-1200]()

## Memory Management

XNNPACK provides several mechanisms for memory management to optimize performance.

### Workspace

The workspace system allocates a single block of memory used for intermediate tensors and operator temporary storage:

```c
enum xnn_status xnn_create_workspace(xnn_workspace_t* workspace_out) {
  struct xnn_workspace* workspace = NULL;
  workspace = xnn_allocate_zero_memory(sizeof(struct xnn_workspace));
  if (workspace == NULL) {
    xnn_log_error("failed to allocate memory for workspace descriptor");
    return xnn_status_out_of_memory;
  }
  workspace->ref_count = 1;
  *workspace_out = workspace;
  return xnn_status_success;
}
```

A workspace can be shared between multiple runtimes to reduce memory usage.

### Weights Cache

The weights cache mechanism provides memory for storing packed weights. This allows:
- Sharing weights between multiple operators
- Avoiding redundant weight packing operations
- Optimizing memory access patterns for specific hardware

```mermaid
graph TD
    subgraph "Memory Management"
        ALLOC["Allocator"]
        
        subgraph "Workspace System"
            WS["Workspace"]
            INT["Intermediate Tensors"]
            TEMP["Temporary Storage"]
            
            WS --> INT
            WS --> TEMP
        end
        
        subgraph "Cache System"
            WCACHE["Weights Cache"]
            PACKED["Packed Weights"]
            
            WCACHE --> PACKED
        end
        
        ALLOC --> WS
        ALLOC --> WCACHE
    end
```

Sources: [src/runtime.c:92-123](), [src/runtime.c:125-183](), [src/xnnpack/cache.h:1-50]()

## Operator Lifecycle

XNNPACK operators follow a defined lifecycle with distinct phases.

### Creation

Operators are created using type-specific functions like `xnn_create_convolution2d_nhwc_*()`. This sets up:
- Operation parameters (kernel size, stride, etc.)
- Data type and quantization parameters
- Input/output configuration

### Reshape

The reshape phase updates operator dimensions when input sizes change. This is particularly important for operations that need to adapt to different batch sizes or feature map dimensions.

### Setup

The setup phase connects an operator to specific input/output tensors, ensuring:
- Memory alignment
- Proper indirection buffer setup
- Thread workload distribution

### Run

The run phase performs the actual computation. It:
1. Selects the appropriate micro-kernel based on hardware capabilities
2. Divides work among available threads
3. Executes the computation with optimized assembly

```mermaid
stateDiagram-v2
    [*] --> Created: xnn_create_*()
    Created --> Reshaped: xnn_reshape_*()
    Reshaped --> Setup: xnn_setup_*()
    Setup --> Running: xnn_run_*()
    Running --> Setup: Change inputs/outputs
    Running --> Reshaped: Change dimensions
    Running --> [*]: xnn_delete_*()
    Setup --> [*]: xnn_delete_*()
    Reshaped --> [*]: xnn_delete_*()
    Created --> [*]: xnn_delete_*()
```

Sources: [src/operator-run.c:1-100](), [src/xnnpack/operator.h:1-120](), [src/operators/unary-elementwise-nc.c:1-60]()

## Parallelization Strategy

XNNPACK uses a sophisticated parallelization system to distribute computation across available threads.

### Parallelization Types

The system supports various parallelization patterns defined in `xnn_parallelization_type`:

```c
enum xnn_parallelization_type {
  xnn_parallelization_type_invalid = 0,
  xnn_parallelization_type_1d,
  xnn_parallelization_type_1d_with_thread,
  xnn_parallelization_type_1d_tile_1d,
  xnn_parallelization_type_1d_tile_1d_dynamic,
  xnn_parallelization_type_2d,
  xnn_parallelization_type_2d_with_thread,
  xnn_parallelization_type_2d_tile_1d,
  xnn_parallelization_type_2d_tile_2d,
  // More types...
};
```

Each type corresponds to a different way of dividing work across dimensions of the computation.

### Compute Parameters

The `compute_parameters` structure encapsulates the parallelization strategy:

```c
struct compute_parameters {
  enum xnn_parallelization_type type;
  union {
    pthreadpool_task_1d_t task_1d;
    pthreadpool_task_1d_with_thread_t task_1d_with_thread;
    pthreadpool_task_1d_tile_1d_t task_1d_tile_1d;
    // More task types...
  };
  const void* context;
};
```

This allows operators to select the most efficient parallelization approach based on:
- The operation type
- Input dimensions
- Number of available threads
- Hardware capabilities

Sources: [src/xnnpack/compute.h:20-54](), [src/operator-run.c:200-300]()

## Microkernel System

At the heart of XNNPACK's performance is the microkernel system, which provides highly optimized low-level computation routines.

```mermaid
graph TD
    subgraph "Operator Layer"
        OP["Operator<br>xnn_operator_t"]
        COMP["Compute Function<br>xnn_compute_*"]
        PARAMS["Micro Parameters<br>xnn_*_params"]
    end
    
    subgraph "Microkernel Layer"
        UK["Microkernel<br>xnn_ukernel"]
        CONFIG["Microkernel Config<br>xnn_*_config"]
        FN["Function Pointer<br>xnn_*_ukernel_fn"]
    end
    
    subgraph "Hardware Layer"
        HWCFG["Hardware Config"]
        ISA["ISA Detection"]
        SIMD["SIMD Abstraction"]
    end
    
    OP --> COMP
    COMP --> UK
    OP --> PARAMS
    PARAMS --> UK
    UK --> FN
    CONFIG --> UK
    HWCFG --> CONFIG
    ISA --> HWCFG
    FN --> SIMD
```

### Microkernel Types

XNNPACK defines various microkernel types for different operations:

- GEMM (General Matrix Multiplication)
- IGEMM (Indirect GEMM, used for convolution)
- DWCONV (Depthwise Convolution)
- VUNARY (Vector Unary operations)
- VBINARY (Vector Binary operations)

Each type has specific function signatures and parameters defined in headers like `src/xnnpack/gemm.h` and `src/xnnpack/igemm.h`.

### Hardware Optimization

Microkernels are selected based on hardware capabilities to leverage:
- SIMD instructions (AVX512, NEON, etc.)
- Cache characteristics
- Register usage patterns

This selection happens at runtime based on the hardware detection performed during initialization.

Sources: [src/xnnpack/gemm.h:1-100](), [src/xnnpack/igemm.h:1-100](), [src/xnnpack/microfnptr.h:1-50]()

## Usage Example Flow

To illustrate how these components work together, here's a typical usage flow:

1. **Initialize XNNPACK**:
   ```c
   xnn_initialize(NULL);  // Use default allocator
   ```

2. **Create a subgraph**:
   ```c
   xnn_subgraph_t subgraph;
   xnn_create_subgraph(/* external_value_ids */ 2, /* flags */ 0, &subgraph);
   ```

3. **Define input and output values**:
   ```c
   uint32_t input_id, output_id;
   xnn_define_tensor_value(subgraph, xnn_datatype_fp32, /* dims */ ..., 
                          /* data */ NULL, /* external_id */ 0,
                          XNN_VALUE_FLAG_EXTERNAL_INPUT, &input_id);
   xnn_define_tensor_value(subgraph, xnn_datatype_fp32, /* dims */ ..., 
                          /* data */ NULL, /* external_id */ 1,
                          XNN_VALUE_FLAG_EXTERNAL_OUTPUT, &output_id);
   ```

4. **Define an operation**:
   ```c
   xnn_define_fully_connected(subgraph, /* input_id */ input_id,
                             /* filter_id */ ..., /* bias_id */ ...,
                             /* output_id */ output_id, /* flags */ 0);
   ```

5. **Create a runtime**:
   ```c
   xnn_runtime_t runtime;
   xnn_create_runtime(subgraph, &runtime);
   ```

6. **Execute the runtime**:
   ```c
   xnn_setup_runtime(runtime, /* thread_pool */ NULL);
   xnn_run_runtime(runtime, /* thread_pool */ NULL);
   ```

7. **Clean up**:
   ```c
   xnn_delete_runtime(runtime);
   xnn_delete_subgraph(subgraph);
   xnn_deinitialize();
   ```

Sources: [include/xnnpack.h:185-225](), [include/xnnpack.h:300-350](), [include/xnnpack.h:600-650]()

## Conclusion

XNNPACK's Core APIs and Runtime system provide a powerful foundation for neural network inference. The architecture balances flexibility, performance, and memory efficiency through:

1. A clear API for defining and executing neural network operations
2. A subgraph system for representing computational graphs
3. A runtime system for optimized execution
4. Sophisticated memory management mechanisms
5. Efficient parallelization across available threads
6. Highly optimized microkernels for various platforms

These components work together to enable high-performance neural network inference on a wide range of devices, from mobile phones to high-end servers.

---

