<!-- source: DeepWiki mcp.deepwiki.com · repo ARM-software/ComputeLibrary · page 7 Using the Library · fetched 2026-11-17 -->

# Using the Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/neon_sgemm.cpp](examples/neon_sgemm.cpp)
- [utils/GraphUtils.cpp](utils/GraphUtils.cpp)

</details>



This document provides a comprehensive guide on how to integrate and use the Arm Compute Library (ACL) in your applications. It focuses on the general usage patterns, API interfaces, and best practices for working with the library. For specific topics like building the library, see [Building the Library](#2), or for examples, see [Examples](#7.1).

## Integration Approaches

The Arm Compute Library offers multiple integration approaches to accommodate different application requirements and development styles.

```mermaid
flowchart LR
    subgraph "Application Code"
        AppCode["User Application"]
    end

    subgraph "Integration Methods"
        DirectAPI["Direct C++ API"]
        GraphAPI["Graph API"]
        CAPI["C API"]
    end

    subgraph "ACL Implementation"
        Core["Core Library"]
        Runtime["Runtime Layer"]
    end

    AppCode --> DirectAPI
    AppCode --> GraphAPI
    AppCode --> CAPI
    
    DirectAPI --> Core
    GraphAPI --> Runtime --> Core
    CAPI --> Core
```

Sources: [examples/neon_sgemm.cpp:24-27]()

### Direct C++ API

The Direct C++ API provides low-level access to individual operators and functions, offering fine-grained control over execution. This approach is recommended when:

- You need precise control over each operation
- Your application has a fixed computation structure
- You want to minimize overhead between operations

### Graph API

The Graph API offers a higher-level abstraction for building neural network graphs that can be optimized and executed as a whole. This approach is best when:

- You're implementing a neural network model
- You want automatic optimization of the execution flow
- Your application benefits from fused operations

### C API

The C API provides language interoperability, allowing integration with applications written in languages other than C++.

## Basic Usage Pattern

When using the Arm Compute Library, most applications follow this basic pattern:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Tensor as "Tensor Management"
    participant Function as "Function/Kernel"
    participant Scheduler as "Scheduler"
    
    App->>Tensor: 1. Initialize tensors
    App->>Tensor: 2. Allocate memory
    App->>Tensor: 3. Fill input tensors
    App->>Function: 4. Configure function
    App->>Function: 5. Run function
    Function->>Scheduler: 6. Schedule workloads
    Scheduler-->>Function: 7. Execute workloads
    Function-->>Tensor: 8. Write results
    Tensor-->>App: 9. Access output data
```

Sources: [examples/neon_sgemm.cpp:193-278]()

## Working with Tensors

Tensors are the primary data structures in ACL. They represent multidimensional arrays of data on which operations are performed.

### Tensor Initialization

To initialize a tensor, you need to:
1. Define a `TensorInfo` structure with the desired shape and data type
2. Initialize the allocator with this information
3. Allocate memory for the tensor

```
// Initialize tensor with specific shape
TensorInfo info(TensorShape(width, height), 1, DataType::F32);
tensor.allocator()->init(info);
tensor.allocator()->allocate();
```

Sources: [examples/neon_sgemm.cpp:184-190](), [utils/GraphUtils.cpp:196-201]()

### Memory Management

Tensors use an allocator-based memory management system:

```mermaid
flowchart TD
    subgraph "Tensor Memory Management"
        TensorAlloc["TensorAllocator"]
        MemMgmt["Memory Management System"]
        Tensor["Tensor"]
    end
    
    Tensor -->|"uses"| TensorAlloc
    TensorAlloc -->|"allocate()"| MemMgmt
    TensorAlloc -->|"free()"| MemMgmt
    MemMgmt -->|"manage"| Memory["Memory Blocks"]
```

Sources: [examples/neon_sgemm.cpp:227-234]()

Key memory management operations:
- `tensor.allocator()->init(info)` - Initialize tensor with shape information
- `tensor.allocator()->allocate()` - Allocate memory
- Deallocation typically happens automatically when tensors go out of scope

## Configuring and Running Functions

Functions in ACL represent operations that can be performed on tensors. The basic pattern for using them is:

1. Create a function instance
2. Configure it with input/output tensors and parameters
3. Run the function

For example, to configure and run a GEMM operation:

```
// Create and configure function
NEGEMM gemm;
GEMMInfo gemm_info = {false, false, is_constant_b_c};
gemm.configure(&src0, &src1, &src2, &dst, alpha, beta, gemm_info);

// Run the function
gemm.run();
```

Sources: [examples/neon_sgemm.cpp:213-214](), [examples/neon_sgemm.cpp:270]()

## Multithreading Configuration

ACL provides built-in multithreading support through its scheduler system. You can configure the number of threads:

```
// Set number of threads (0 = use all available cores)
Scheduler::get().set_num_threads(num_threads);
```

Sources: [examples/neon_sgemm.cpp:260]()

## Data Input/Output Methods

The library provides several ways to load and save data:

### NPY File Loading

For working with NumPy array files (.npy):

```
// Load from NPY file
NPYLoader loader;
loader.open(filename);
loader.fill_tensor(tensor);

// Save to NPY file
save_to_npy(tensor, output_filename, is_fortran);
```

Sources: [examples/neon_sgemm.cpp:154-164](), [examples/neon_sgemm.cpp:274-277](), [utils/GraphUtils.cpp:785-801]()

### Random Data Generation

For testing or benchmarking:

```
// Fill tensor with random data
fill_random_tensor(tensor, min_value, max_value);
```

Sources: [examples/neon_sgemm.cpp:252-257](), [utils/GraphUtils.cpp:674-783]()

### Image Loading

For computer vision applications:

```
// Load image into tensor
ImageLoader loader;
loader.open(filename);
loader.fill_planar_tensor(tensor, bgr_format);
```

Sources: [utils/GraphUtils.cpp:264-313]()

## Graph API Usage

When using the Graph API for neural networks, the workflow differs slightly:

```mermaid
flowchart TD
    subgraph "Graph API Usage"
        Create["Create Graph"]
        Add["Add Layers/Nodes"]
        Connect["Connect Nodes"]
        Finalize["Finalize Graph"]
        Run["Run Graph"]
    end
    
    Create --> Add
    Add --> Connect
    Connect --> Finalize
    Finalize --> Run
    
    subgraph "Node Types"
        InputLayer["InputLayer"]
        ConvLayer["ConvolutionLayer"]
        PoolLayer["PoolingLayer"]
        ActivLayer["ActivationLayer"]
        FCLayer["FullyConnectedLayer"]
        OutputLayer["OutputLayer"]
    end
    
    Add --> InputLayer
    Add --> ConvLayer
    Add --> PoolLayer
    Add --> ActivLayer
    Add --> FCLayer
    Add --> OutputLayer
```

Sources: [utils/GraphUtils.cpp:25-31]()

## Best Practices

### Performance Optimization

1. **Data Layout**
   - Choose appropriate data layouts (NCHW vs. NHWC) based on your target hardware
   - NHWC is typically better for NEON implementations

2. **Memory Management**
   - Reuse tensors when possible to minimize allocations
   - Consider using the memory manager system for complex applications

3. **Function Selection**
   - Select appropriate function implementations based on your target hardware
   - Use the NEFunctions for Arm CPU with NEON
   - Use CLFunctions for Mali GPU with OpenCL

4. **Batch Processing**
   - Process data in batches when possible to amortize overhead

5. **Input Data Preprocessing**
   - Use the provided preprocessors for common tasks (e.g., image normalization)

Sources: [utils/GraphUtils.cpp:68-143]()

### Typical Use Cases

#### Neural Network Inference

```mermaid
flowchart LR
    subgraph "Neural Network Inference Workflow"
        LoadModel["Load Model Parameters"]
        PrepInput["Preprocess Input"]
        AllocTensors["Allocate Tensors"]
        RunInference["Run Inference"]
        PostProcess["Post-process Output"]
    end
    
    LoadModel --> AllocTensors
    PrepInput --> RunInference
    AllocTensors --> RunInference
    RunInference --> PostProcess
```

#### Image Processing

For image processing applications, you'll typically:
1. Load images into tensors
2. Apply preprocessing (e.g., normalization, color conversion)
3. Run processing functions (convolution, filtering, etc.)
4. Post-process and display or save results

Sources: [utils/GraphUtils.cpp:264-313](), [utils/GraphUtils.cpp:529-598]()

## Advanced Features

### Dynamic Tensor Support

ACL supports dynamic tensor shapes, allowing you to configure functions once and reuse them with tensors of different shapes:

```
// Set tensor as dynamic
tensor.info()->set_tensor_shape(TensorShape()).set_dynamic(true);

// Configure function with dynamic tensor
function.configure(&input, &output, parameters);

// Later, set actual shape and run
tensor.info()->set_tensor_shape(actual_shape);
function.run();
```

Sources: [examples/neon_sgemm.cpp:199-207](), [examples/neon_sgemm.cpp:216-225]()

### Validation

For validating your implementation, ACL provides utilities to compare outputs against reference data:

- Compare tensor outputs with expected results
- Measure accuracy metrics for classification
- Visualize detection results

Sources: [utils/GraphUtils.cpp:405-527]()

## Example Application Structure

A typical ACL application structure often follows this pattern:

```mermaid
classDiagram
    class Application {
        +initialize()
        +load_data()
        +setup_compute()
        +run_compute()
        +process_results()
    }
    
    class TensorManagement {
        +create_tensors()
        +allocate_memory()
        +fill_input_data()
        +access_output_data()
    }
    
    class ComputeOperations {
        +create_functions()
        +configure_functions()
        +run_functions()
    }
    
    Application --> TensorManagement
    Application --> ComputeOperations
```

Sources: [examples/neon_sgemm.cpp:51-289]()

## Summary

This document has provided an overview of how to use the Arm Compute Library in your applications. For more detailed examples, refer to the [Examples](#7.1) section, and for validation of your implementation, see the [Validation Framework](#7.2) documentation.

Remember that the key to effective use of the Arm Compute Library is understanding the tensor system, properly configuring functions/operators for your specific needs, and following the memory management patterns outlined in this guide.

---

