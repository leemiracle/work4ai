<!-- source: DeepWiki mcp.deepwiki.com · repo ARM-software/ComputeLibrary · page 3 Core Library Components · fetched 2026-11-17 -->

# Core Library Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filelist.json](filelist.json)
- [src/BUILD.bazel](src/BUILD.bazel)

</details>



The Core Library Components form the fundamental building blocks of the Arm Compute Library (ACL). This page provides an overview of these essential components, their organization, and their roles within the library's architecture. The Core Library serves as the foundation upon which the higher-level functionality is built, providing the primitive operations, data structures, and utilities needed to implement optimized computational kernels across different hardware targets.

For information about specific backend implementations (CPU, GPU), see [CPU Backend](#3.1) and [GPU Backend](#3.2). For details on the tensor system, see [Tensor Interface](#3.3).

## Core Library in ACL Architecture

The Core Library sits at the foundation of the Arm Compute Library's layered architecture, providing the essential abstractions and implementations that higher layers build upon.

```mermaid
flowchart TB
    subgraph "Arm Compute Library Architecture"
        subgraph "High-Level APIs"
            GraphAPI["Graph API"]
            CAPI["C API"]
            NAPI["NEON Functions API"]
            CLAPI["OpenCL Functions API"]
        end
        
        subgraph "Runtime Layer"
            Runtime["Runtime System"]
            Memory["Memory Management"]
            Scheduler["Scheduler"]
        end
        
        subgraph "Core Library"
            direction LR
            CoreInterfaces["Core Interfaces"]
            CPUKernels["CPU Kernels (NEON/SVE/SVE2)"]
            GPUKernels["GPU Kernels (OpenCL)"]
            CoreUtils["Core Utilities"]
            HWDetection["Hardware Detection"]
        end
        
        GraphAPI --> Runtime
        CAPI --> Runtime
        NAPI --> Runtime
        CLAPI --> Runtime
        
        Runtime --> CoreInterfaces
        Memory --> CoreInterfaces
        Scheduler --> CPUKernels
        Scheduler --> GPUKernels
        
        CoreInterfaces --> CPUKernels
        CoreInterfaces --> GPUKernels
        CPUKernels -.-> CoreUtils
        GPUKernels -.-> CoreUtils
        CPUKernels -.-> HWDetection
        GPUKernels -.-> HWDetection
    end
```

The Core Library provides fundamental building blocks for:
- **Abstract interfaces** for components like tensors, kernels, and windows
- **Hardware-specific kernel implementations** (NEON, SVE, SVE2, OpenCL)
- **Utility functions** for data type conversion, layout handling, and math operations
- **Hardware feature detection** to optimize execution on different platforms

Sources:
- [src/core/ITensor.cpp]()
- [src/core/IKernel.cpp]()
- [src/common/cpuinfo/CpuInfo.cpp]()
- [src/core/GPUTarget.cpp]()

## Core Components Organization

The Core Library components are organized into several key subsystems working together to provide the foundation for efficient computation.

```mermaid
classDiagram
    class ITensor {
        +info() : TensorInfo
        +buffer() : void*
        +allocate()
        +parent() : ITensor*
    }
    
    class IKernel {
        +window() : Window
        +configure()
        +run()
    }
    
    class Window {
        +slide_window_slice_1D()
        +slide_window_slice_2D()
        +compute_number_of_iterations()
    }
    
    class TensorInfo {
        +init()
        +set_data_type()
        +set_data_layout()
        +set_tensor_shape()
        +tensor_shape() : TensorShape
    }
    
    class IAccessWindow {
        +update_window_and_padding()
        +compute_valid_region()
    }

    ITensor --> TensorInfo : uses
    IKernel --> Window : uses
    IKernel --> ITensor : operates on
    IKernel --> IAccessWindow : uses
    Window --> ITensor : defines regions
```

Key subsystems include:
1. **Tensor system**: Abstractions for multidimensional data arrays
2. **Kernel framework**: Interface for computational kernels and execution
3. **Window system**: Defines work partitioning for parallel execution
4. **Hardware abstraction**: Feature detection and optimized code paths
5. **Utility functions**: Helper routines for common operations

Sources:
- [src/core/ITensor.cpp]()
- [src/core/IKernel.cpp]()
- [src/core/IAccessWindow.cpp]()
- [src/core/TensorInfo.cpp]()
- [src/core/SubTensorInfo.cpp]()

## Tensor System

The tensor system provides abstractions for multidimensional data arrays and forms the foundation of the data management in ACL.

### Tensor Hierarchy

```mermaid
classDiagram
    class ITensor {
        <<interface>>
        +info() : TensorInfo
        +buffer() : void*
        +allocate()
        +parent() : ITensor*
    }
    
    class ICLTensor {
        <<interface>>
        +cl_buffer() : cl::Buffer
        +map()
        +unmap()
    }
    
    class Tensor {
        -_allocator : ITensorAllocator
        -_info : TensorInfo
        +allocator() : ITensorAllocator
    }
    
    class CLTensor {
        -_buffer : cl::Buffer
        -_mapping : void*
        +map()
        +unmap()
    }
    
    class SubTensor {
        -_parent : ITensor*
        -_coords : Coordinates
        -_valid_region : ValidRegion
    }
    
    class TensorInfo {
        -_tensor_shape : TensorShape
        -_data_type : DataType
        -_data_layout : DataLayout
        -_strides_in_bytes : Strides
        +init()
        +set_data_type()
    }
    
    ITensor <|-- Tensor
    ITensor <|-- SubTensor
    ITensor <|-- ICLTensor
    ICLTensor <|-- CLTensor
    Tensor --> TensorInfo
    SubTensor --> TensorInfo
    CLTensor --> TensorInfo
```

The tensor system includes:
- **ITensor**: Abstract interface for all tensor operations
- **TensorInfo**: Contains shape, data type, and layout information
- **Tensor**: CPU implementation of the ITensor interface
- **SubTensor**: Represents a view into another tensor
- **ICLTensor/CLTensor**: OpenCL-specific tensor implementations

Sources:
- [src/core/ITensor.cpp]()
- [src/core/ITensorPack.cpp]()
- [src/core/TensorInfo.cpp]()
- [src/core/SubTensorInfo.cpp]()
- [src/runtime/Tensor.cpp]()
- [src/runtime/SubTensor.cpp]()
- [src/runtime/CL/CLTensor.cpp]()

### Tensor Data Organization

Tensors in ACL can use different data layouts and types to optimize for specific hardware or operations:

| Layout | Description | Typical Usage |
|--------|-------------|--------------|
| NCHW   | Batch-Channels-Height-Width | Traditional layout, optimized for some operations |
| NHWC   | Batch-Height-Width-Channels | Optimized for many NEON/SVE operations |
| NDHWC  | Batch-Depth-Height-Width-Channels | 3D data (e.g., for 3D convolutions) |

| Data Type | Description | Supported On |
|-----------|-------------|--------------|
| F32       | 32-bit floating point | All platforms |
| F16       | 16-bit floating point | ARMv8.2-A+ with FP16 support |
| QASYMM8   | 8-bit asymmetric quantized | All platforms |
| QASYMM8_SIGNED | 8-bit signed asymmetric quantized | All platforms |
| QSYMM16   | 16-bit symmetric quantized | All platforms |

Sources:
- [src/core/utils/DataTypeUtils.cpp]()
- [src/core/utils/DataLayoutUtils.cpp]()
- [src/core/utils/FormatUtils.cpp]()

## Kernel Framework

The kernel framework provides the structure for implementing computational operations that can be executed on different hardware backends.

### Kernel Hierarchy

```mermaid
classDiagram
    class IKernel {
        <<interface>>
        +window() : Window
        +border_size() : BorderSize
        +configure()
        +run()
    }
    
    class ICLKernel {
        <<interface>>
        +cl() : cl::Kernel
        +add_3D_tensor_argument()
        +add_2D_tensor_argument()
        +run_op()
    }
    
    class CPPKernel {
        +run(Window) : void
    }
    
    class NEKernel {
        +execute() : void
    }
    
    class CLKernel {
        -_kernel : cl::Kernel
        -_lws : cl::NDRange
        -_gws : cl::NDRange
        +run() : void
    }
    
    IKernel <|-- CPPKernel
    IKernel <|-- NEKernel
    IKernel <|-- ICLKernel
    ICLKernel <|-- CLKernel
```

The kernel framework includes:
- **IKernel**: Base interface for all kernels
- **Window**: Defines regions of tensor to process
- **CPPKernel**: Generic C++ kernel implementation
- **NEKernel**: NEON-optimized kernel base class
- **ICLKernel/CLKernel**: OpenCL kernel implementations

Sources:
- [src/core/IKernel.cpp]()
- [src/core/CPP/kernels/CPPPermuteKernel.cpp]()
- [src/core/CL/ICLKernel.cpp]()
- [src/core/CL/ICLSimpleKernel.cpp]()

### Window System

The window system partitions work for efficient parallel execution:

```mermaid
flowchart LR
    subgraph "Window System"
        Window["Window
        - Dimensions
        - Iteration ranges"]
        
        subgraph "Sliding Process"
            dim1["Dimension 1
            start - end - step"]
            dim2["Dimension 2
            start - end - step"]
            dim3["Dimension 3
            start - end - step"]
        end
        
        Window --> dim1
        Window --> dim2
        Window --> dim3
        
        dim1 --> Execution["Execution
        - Compute valid region
        - Split for parallelism"]
        dim2 --> Execution
        dim3 --> Execution
    end
```

The window system:
- Defines multi-dimensional iteration spaces
- Supports sliding operations for tensor traversal
- Handles work division for parallel execution
- Computes valid regions for operations with padding

Sources:
- [src/core/Helpers.cpp]()
- [src/core/helpers/WindowHelpers.cpp]()
- [src/core/AccessWindowAutoPadding.cpp]()
- [src/core/AccessWindowStatic.cpp]()
- [src/core/AccessWindowTranspose.cpp]()

## Utilities and Support Functions

The Core Library provides various utility functions that support kernel implementation and operation.

### Math Utilities

A comprehensive set of mathematical functions optimized for performance:
- Vector math operations
- Matrix operations
- Rounding and conversion functions
- Quantization helpers
- Fast math approximations

Sources:
- [src/core/utils/Math.cpp]()
- [src/core/utils/helpers/fft.cpp]()
- [src/core/Rounding.cpp]()
- [src/core/utils/quantization/AsymmHelpers.cpp]()

### Type and Layout Utilities

Functions for handling data types and layouts:
- Data type conversion
- Layout transformation
- Format utilities
- Activation function helpers

Sources:
- [src/core/utils/DataTypeUtils.cpp]()
- [src/core/utils/DataLayoutUtils.cpp]()
- [src/core/utils/FormatUtils.cpp]()
- [src/core/utils/ActivationFunctionUtils.cpp]()
- [src/core/utils/helpers/tensor_transform.cpp]()

### Validation and Error Handling

Utilities for validating inputs and handling errors:
- Parameter validation
- Error status tracking
- Logging facilities

| Error Status | Description |
|--------------|-------------|
| OK           | Operation completed successfully |
| RUNTIME_ERROR | Runtime error occurred |
| OUT_OF_MEMORY | Memory allocation failed |
| UNSUPPORTED_FEATURE | Feature not supported on target platform |

Sources:
- [src/core/Error.cpp]()
- [src/core/Validate.cpp]()
- [src/core/utils/logging/Logger.cpp]()
- [src/core/utils/logging/LoggerRegistry.cpp]()

## Hardware Feature Detection

One of the core library's key roles is detecting and leveraging hardware-specific features for optimal performance.

### CPU Feature Detection

```mermaid
flowchart TB
    CpuInfo["CpuInfo
    - Cache information
    - Core count
    - Instruction set detection"]
    
    CpuInfo --> CpuModel["CpuModel
    - Model ID detection
    - Vendor ID
    - Architecture version"]
    
    CpuInfo --> CpuIsaInfo["CpuIsaInfo
    - NEON
    - FP16
    - Dot Product
    - SVE/SVE2
    - I8MM"]
    
    CpuIsaInfo --> SelectBestImplementation["Select Optimized Implementation"]
    
    SelectBestImplementation --> NEON["NEON Kernels"]
    SelectBestImplementation --> SVE["SVE Kernels"]
    SelectBestImplementation --> SVE2["SVE2 Kernels"]
    SelectBestImplementation --> Generic["Generic C++ Kernels"]
```

The CPU feature detection system:
- Identifies available instruction sets (NEON, SVE, SVE2)
- Detects CPU-specific features (FP16, dot product, matrix multiplication)
- Determines cache sizes and core counts
- Enables runtime selection of optimal kernel implementations

Sources:
- [src/common/cpuinfo/CpuInfo.cpp]()
- [src/common/cpuinfo/CpuModel.cpp]()
- [src/common/cpuinfo/CpuIsaInfo.cpp]()
- [src/core/utils/AssemblyUtils.cpp]()

### GPU Target Detection

For OpenCL-based execution, the library includes GPU target detection:
- Mali GPU identification
- Compute capability detection
- OpenCL feature probing
- Workgroup size optimization

Sources:
- [src/core/GPUTarget.cpp]()
- [src/core/CL/OpenCL.cpp]()
- [src/core/CL/CLKernelLibrary.cpp]()
- [src/core/CL/CLHelpers.cpp]()

## Cross-Platform Support

The Core Library provides abstractions to support cross-platform development:

```mermaid
flowchart TB
    CommonAbstractions["Common Abstractions
    - ITensor
    - IKernel
    - Window"]
    
    CommonAbstractions --> CPUImplementation["CPU Implementation
    - NEON/SVE/SVE2 kernels
    - Thread pool execution"]
    
    CommonAbstractions --> GPUImplementation["GPU Implementation
    - OpenCL kernels
    - GPU memory management"]
    
    CPUImplementation --> NEFunctions["NEON Functions API"]
    GPUImplementation --> CLFunctions["OpenCL Functions API"]
    
    NEFunctions --> Applications["Applications"]
    CLFunctions --> Applications
```

Cross-platform support includes:
- Common interfaces for CPU and GPU implementations
- Consistent tensor and memory models
- Unified error handling and logging
- Platform-specific optimizations

Sources:
- [src/core/Validate.cpp]()
- [src/core/Error.cpp]()
- [src/core/utils/logging/Logger.cpp]()
- [src/core/NEON/kernels/NEFillBorderKernel.cpp]()
- [src/core/CL/kernels/CLFillBorderKernel.cpp]()

## Summary

The Core Library Components form the fundamental building blocks of the Arm Compute Library, providing:

1. **Data structures**: Tensors, windows, and other containers for efficient data handling
2. **Computational abstractions**: Kernel interfaces and implementations for different hardware targets
3. **Feature detection**: Runtime identification of hardware capabilities
4. **Utility functions**: Common operations needed across the library
5. **Cross-platform support**: Unified interfaces for CPU and GPU execution

These components enable higher-level functionality like the Runtime and Graph API while ensuring that computations can be efficiently executed on diverse Arm hardware.

Sources:
- [src/core/Version.cpp]()
- [src/common/IOperator.cpp]()
- [src/core/Utils.cpp]()

---

