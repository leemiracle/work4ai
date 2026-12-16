# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the IOS (Inter-Operator Scheduler) system, a CNN acceleration framework that achieves performance improvements through inter-operator parallelism. IOS addresses the performance gap between peak hardware capabilities and actual utilization, particularly under smaller batch sizes, by automatically scheduling multiple operators to execute in parallel.

For detailed installation instructions, see [Installation and Build](#2.1). For hands-on usage examples, see [Quick Start Guide](#2.2). For comprehensive performance analysis, see [Performance Analysis](#7).

**Sources:** [README.md:1-34]()

## System Architecture

IOS consists of a Python frontend for graph definition and optimization, integrated with a high-performance C++ CUDA runtime for execution. The system uses dynamic programming to find optimal execution schedules that partition computation graphs into parallel stages.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Python Frontend Layer"
        A["ios.__init__.py<br/>Main API"] --> B["ios.ir<br/>Graph IR System"]
        A --> C["ios.optimizer<br/>DP Optimization"]
        D["ios.models<br/>Model Library"] --> B
        E["ios.cost_model<br/>IOSCostModel"] --> C
    end
    
    subgraph "Runtime Integration"
        F["ios_runtime.py<br/>Python Bridge"] --> G["ctypes_utils.py<br/>C++ Interface"]
        H["trt_runtime.py<br/>TensorRT Bridge"] --> G
    end
    
    subgraph "C++ Execution Engine"
        I["libios_runtime.so<br/>Core Runtime"] --> J["ops.cu<br/>CUDA Operations"]
        I --> K["profile.cu<br/>CUPTI Profiling"]
        L["libtrt_runtime.so<br/>TensorRT Runtime"] --> M["TensorRT Libraries"]
    end
    
    subgraph "Build System"
        N["CMakeLists.txt<br/>Main Build"] --> O["config.cmake<br/>User Config"]
        N --> P["FindCUDA.cmake<br/>CUDA Detection"]
    end
    
    A --> F
    C --> F
    F --> I
    H --> L
    N --> I
    N --> L
```

**Sources:** [README.md:93-136](), system architecture diagrams from prompt

## Core Methodology

### Inter-Operator Parallelism Concept

IOS partitions computation graphs into multiple *stages*, where each stage contains one or more operators and has an associated *parallelization strategy*. The key strategies are:

- **Sequential**: Operators execute one after another
- **Parallel**: Independent operators execute simultaneously  
- **Merge**: Multiple operators are fused and executed together

### Schedule Optimization Process

```mermaid
flowchart TD
    subgraph "Graph Definition"
        A["ios.placeholder()"] --> B["ios.Graph"]
        C["ios.conv2d()"] --> B
        D["ios.pool2d()"] --> B  
        B --> E["graph.init_weights()"]
    end
    
    subgraph "Dynamic Programming Optimization"
        E --> F["ios.optimize()"]
        F --> G["optimizer.py<br/>dp_parallel_merge"]
        F --> H["optimizer.py<br/>dp_parallel"]
        F --> I["optimizer.py<br/>dp_merge"]
        
        G --> J["IOSCostModel<br/>Hardware Execution"]
        H --> J
        I --> J
    end
    
    subgraph "Runtime Execution"
        J --> K["ios_runtime.graph_latency()"]
        J --> L["ios_runtime.graph_inference()"]
        K --> M["libios_runtime.so"]
        L --> M
        M --> N["ops.cu<br/>CUDA Kernels"]
    end
```

The dynamic programming algorithm exploits common sub-schedules among different possible schedules to efficiently search the exponentially large space of feasible schedules.

**Sources:** [README.md:43-58](), [README.md:115-136]()

## Key System Components

### Python IR System

The `ios.ir` module provides the intermediate representation for defining computation graphs:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| `Graph` | Computation graph container | Holds `Block` and `Node` objects |
| `Block` | Stage grouping | Contains multiple `Node` objects |
| `Node` | Individual operators | Conv2d, Pool2d, Identity, etc. |
| `Value` | Data flow representation | Connects nodes with tensor shapes |

### Optimization Engine

The `ios.optimizer` module implements the core scheduling algorithm:

- `dp_parallel_merge`: Full optimization with both parallel and merge strategies
- `dp_parallel`: Parallel-only optimization
- `dp_merge`: Merge-only optimization  
- `sequential`: Baseline sequential scheduling

### Runtime Integration

```mermaid
graph LR
    subgraph "Python Bridge Layer"
        A["ios_runtime.py"] --> B["ctypes_utils.py"] 
        C["trt_runtime.py"] --> B
        D["tvm_utils.py"] --> E["External Frameworks"]
        F["taso_utils.py"] --> E
    end
    
    subgraph "Native Runtime"
        B --> G["libios_runtime.so"]
        B --> H["libtrt_runtime.so"]
        G --> I["ops.cu<br/>CUDA Kernels"]
        G --> J["profile.cu<br/>CUPTI Profiling"]  
        H --> K["TensorRT Engine"]
    end
    
    subgraph "Hardware Layer"
        I --> L["cuDNN Libraries"]
        I --> M["CUDA Runtime"]
        K --> L
        J --> N["CUPTI APIs"]
    end
```

**Sources:** [README.md:99-136](), Python package structure from system diagrams

## Performance Characteristics

IOS achieves **1.1 to 1.5x** performance improvements over state-of-the-art frameworks like TensorRT across modern CNN benchmarks. Key performance benefits include:

### Framework Comparison Results

| Framework | Inception V3 | RandWire | NasNet | SqueezeNet | GeoMean |
|-----------|--------------|----------|---------|------------|---------|
| TensorRT | 5.21ms | 8.33ms | 24.66ms | 0.80ms | 5.41ms |
| TVM-cuDNN | 4.88ms | 6.86ms | 26.87ms | 0.90ms | 5.54ms |
| TASO | 5.70ms | 8.42ms | 21.29ms | 0.82ms | 5.37ms |
| **IOS** | **4.03ms** | **6.02ms** | **16.04ms** | **0.73ms** | **4.11ms** |

### Optimization Benefits

- **Hardware Specialization**: Schedules can be optimized for specific GPU architectures (V100, K80) and batch sizes
- **Consistent Improvement**: Performance gains maintained across different batch sizes (1-128)
- **Efficient Search**: Dynamic programming reduces optimization time compared to exhaustive search
- **Higher GPU Utilization**: Inter-operator parallelism increases active warps and device utilization

**Sources:** [README.md:27-41](), [README.md:369-378](), [README.md:439-505]()

## Experimental Framework

IOS includes a comprehensive experimental framework for performance evaluation and comparison:

- **Latency Benchmarking** ([experiments/latency/](#6.1)): Compares scheduling strategies and frameworks
- **Utilization Analysis** ([experiments/utilization/](#6.2)): Profiles GPU utilization using CUPTI
- **Specialization Studies** ([experiments/specialization/](#6.3)): Evaluates device and batch size specialization
- **Framework Comparisons**: Integrates TensorRT, TVM, TASO, TensorFlow, and PyTorch for evaluation

The system supports multiple CNN models including Inception V3, RandWire, NASNet, and SqueezeNet through the `ios.models` library.

**Sources:** [README.md:169-607](), experimental framework diagrams from prompt

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [config.cmake](config.cmake)

</details>



This document provides installation instructions and basic usage examples for the IOS (Inter-Operator Scheduler) system. It covers building the C++ runtime, installing the Python package, and running your first optimized CNN inference.

For detailed architecture information, see [Core Architecture](#3). For advanced optimization techniques, see [Advanced Topics](#8). For comprehensive benchmarking, see [Experimental Framework](#6).

## Overview

IOS accelerates CNN inference through inter-operator parallelism by partitioning computation graphs into stages that can execute operators in parallel or merge them for better GPU utilization. The system consists of a CUDA-based C++ runtime and a Python frontend for graph definition and optimization.

```mermaid
graph TD
    A["User Code"] --> B["ios.placeholder()<br/>ios.conv2d()<br/>ios.Graph()"]
    B --> C["ios.optimize()"]
    C --> D["ios.ios_runtime.graph_inference()"]
    
    E["CMakeLists.txt<br/>config.cmake"] --> F["ios_runtime.so<br/>trt_runtime.so"]
    F --> D
    
    G["python/setup.py"] --> H["IOS Python Package"]
    H --> B
    H --> C
    H --> D
```

Sources: [README.md:93-136](), [CMakeLists.txt:1-75](), [config.cmake:1-18]()

## Installation and Build Process

The installation process involves three main steps: building the C++ runtime libraries, configuring optional components, and installing the Python package.

### Build Process Flow

```mermaid
flowchart TB
    subgraph "Prerequisites"
        A["CMake 3.10+"]
        B["CUDA Toolkit 10.0+"] 
        C["cuDNN 7.6.5+"]
    end
    
    subgraph "Configuration"
        D["config.cmake"] --> E["USE_CUDA"]
        D --> F["USE_TRT"] 
        D --> G["USE_DATA_TYPE"]
        D --> H["USE_TENSOR_CORE"]
    end
    
    subgraph "Build Phase"
        I["cmake/FindCUDA.cmake"] --> J["CUDA Detection"]
        K["CMakeLists.txt"] --> L["ios_runtime target"]
        K --> M["trt_runtime target"]
        N["src/ios/*"] --> L
        O["src/trt/*"] --> M
        P["src/utils/*"] --> L
        P --> M
    end
    
    subgraph "Output"
        Q["build/libios_runtime.so"]
        R["build/libtrt_runtime.so"]
        S["python/setup.py install"]
    end
    
    A --> K
    B --> K  
    C --> K
    E --> J
    F --> M
    J --> L
    L --> Q
    M --> R
    Q --> S
    R --> S
```

Sources: [README.md:65-90](), [CMakeLists.txt:16-41](), [config.cmake:1-18]()

### Step-by-Step Installation

#### Prerequisites

Ensure you have the required dependencies installed:

| Component | Version | Purpose |
|-----------|---------|---------|
| CMake | 3.10+ | Build system |
| CUDA Toolkit | 10.0+ | GPU computation |
| cuDNN | 7.6.5+ | Deep learning primitives |

#### Build C++ Runtime

Clone and build the IOS runtime libraries:

```bash
git clone https://github.com/mit-han-lab/inter-operator-scheduler.git ios
cd ios
mkdir build
cd build
cmake ..
make -j4
cd ..
```

The build process creates `libios_runtime.so` in the build directory. Optional TensorRT support can be enabled by modifying [config.cmake:8]() to set `USE_TRT` to your TensorRT installation path.

#### Install Python Package

After building the C++ runtime, install the Python interface:

```bash
cd python
python setup.py install --user
```

This installs the `ios` Python package which provides the frontend API for graph definition and optimization.

Sources: [README.md:72-90](), [CMakeLists.txt:36-41]()

### Configuration Options

The [config.cmake:1-18]() file controls build-time options:

| Option | Values | Description |
|--------|--------|-------------|
| `USE_CUDA` | `ON`, `/path/to/cuda` | CUDA toolkit location |
| `USE_TRT` | `OFF`, `/path/to/tensorrt` | TensorRT integration |
| `USE_DATA_TYPE` | `FLOAT32`, `FLOAT16`, `INT8` | Computation precision |
| `USE_TENSOR_CORE` | `ON`, `OFF` | Hardware acceleration |

Sources: [config.cmake:1-18](), [CMakeLists.txt:42-63]()

## Basic Usage Workflow

The typical IOS workflow involves three phases: graph definition, optimization, and execution. Each phase uses specific Python API functions that interface with the underlying C++ runtime.

### Usage Pipeline

```mermaid
graph LR
    subgraph "Graph Definition"
        A["ios.placeholder()"] --> B["ios.Block()"]
        B --> C["ios.conv2d()<br/>ios.pool2d()<br/>ios.identity()"]
        C --> D["ios.Graph()"]
        D --> E["graph.init_weights()"]
    end
    
    subgraph "Optimization"  
        E --> F["ios.optimize()"]
        F --> G["opt_type:<br/>dp_parallel<br/>dp_merge<br/>dp_parallel_merge"]
        G --> H["optimized_graph"]
    end
    
    subgraph "Execution"
        H --> I["ios.ios_runtime.graph_latency()"]
        H --> J["ios.ios_runtime.graph_inference()"] 
        I --> K["Performance Metrics"]
        J --> L["Inference Results"]
    end
```

Sources: [README.md:99-136]()

### Simple Example

Here's a minimal example that demonstrates the complete workflow:

```python
import numpy as np
import ios

def create_sample_network():
    v = ios.placeholder(output_shape=(375, 15, 15))
    block = ios.Block(enter_node=v.node)
    
    # Create parallel convolution branches
    v1 = ios.conv2d(block, inputs=[[v]], out_channels=375, 
                    kernel=(3, 3), stride=(1, 1), padding=(1, 1), act='relu')
    v2 = ios.conv2d(block, inputs=[[v]], out_channels=750, 
                    kernel=(3, 3), stride=(1, 1), padding=(1, 1), act='relu')
    v3 = ios.conv2d(block, inputs=[[v]], out_channels=375, 
                    kernel=(3, 3), stride=(1, 1), padding=(1, 1), act='relu')
    
    # Sequential operation on first branch
    v1 = ios.conv2d(block, inputs=[[v1]], out_channels=750, 
                    kernel=(3, 3), stride=(1, 1), padding=(1, 1), act='relu')
    
    # Concatenate results
    out = ios.identity(block, inputs=[[v1], [v2], [v3]], is_exit=True)
    
    graph = ios.Graph(name="demo", input=v.node, blocks=[block])
    graph.init_weights()
    return graph

# Define computation graph
graph = create_sample_network()

# Optimize execution schedule  
optimized_graph = ios.optimize(graph, batch_size=1, 
                              opt_type='dp_parallel', compute_weight=True)

# Measure performance
dummy_input = np.random.randn(1, 375, 15, 15)
seq_latency, _ = ios.ios_runtime.graph_latency(graph, batch_size=1, repeat=6)
opt_latency, _ = ios.ios_runtime.graph_latency(optimized_graph, batch_size=1, repeat=6)

print(f'Sequential schedule: {np.mean(seq_latency):.3f} ms')  
print(f'Optimized schedule:  {np.mean(opt_latency):.3f} ms')

# Run inference
output = ios.ios_runtime.graph_inference(optimized_graph, batch_size=1, input=dummy_input)
```

Sources: [README.md:103-136]()

### Key API Components

The main Python API components for basic usage:

| Function/Class | Purpose | Key Parameters |
|----------------|---------|----------------|
| `ios.placeholder()` | Define input tensors | `output_shape` |
| `ios.Block()` | Group operators | `enter_node` |  
| `ios.conv2d()` | Convolution layers | `out_channels`, `kernel`, `stride`, `padding` |
| `ios.Graph()` | Complete computation graph | `name`, `input`, `blocks` |
| `ios.optimize()` | Find optimal schedule | `batch_size`, `opt_type` |
| `ios.ios_runtime.graph_latency()` | Measure performance | `batch_size`, `repeat` |
| `ios.ios_runtime.graph_inference()` | Execute inference | `batch_size`, `input` |

### Optimization Types

The `ios.optimize()` function supports several optimization strategies:

| `opt_type` | Strategy | Use Case |
|------------|----------|----------|
| `sequential` | No optimization | Baseline comparison |
| `dp_merge` | Operator merging only | Memory-constrained scenarios |
| `dp_parallel` | Parallelization only | Compute-bound scenarios |  
| `dp_parallel_merge` | Both strategies | Best overall performance |

Sources: [README.md:118-119]()

## Expected Output

When running the sample code above, you should see output similar to:

```
Sequential(
  [1]Conv2d(0)
  [2]Conv2d(0) 
  [3]Conv2d(0)
  [4]Conv2d(1)
  [5]Concat(4,2,3)
)
Sequential schedule: 0.486 ms

Sequential(
  Parallel(
    [1]Conv2d(0)
    [2]Conv2d(0)
  )
  Parallel(
    [4]Conv2d(1)
    [3]Conv2d(0)
  )  
  [5]Concat(4,2,3)
)
Optimized schedule: 0.333 ms
```

This output shows how IOS partitions the original sequential execution into parallel stages, achieving better GPU utilization and reduced latency.

Sources: [README.md:137-162]()

## Next Steps

After completing this basic setup:

- **Learn the architecture**: Read [Core Architecture](#3) to understand the system design
- **Explore models**: See [Model Library](#4) for pre-built CNN implementations  
- **Run experiments**: Use [Experimental Framework](#6) for comprehensive benchmarking
- **Advanced usage**: Check [Advanced Topics](#8) for custom model development and system extensions
- **Framework comparisons**: See [External Framework Support](#5.2) for TensorRT, TVM, and TASO integration

For troubleshooting installation issues, verify that CUDA and cuDNN are properly installed and that the `LD_LIBRARY_PATH` includes the necessary library directories.

Sources: [README.md:169-607]()

---

# Page: Installation and Build

# Installation and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/FindCUDA.cmake](cmake/FindCUDA.cmake)
- [config.cmake](config.cmake)

</details>



This page provides detailed instructions for building the IOS (Inter-Operator Scheduler) system from source, including CMake configuration, dependency management, and build options. The build system is designed to support various CUDA configurations and optional integrations with TensorRT.

For information about using the built system, see [Quick Start Guide](#2.2). For details about the runtime integration after building, see [Python-C++ Bridge](#5.1).

## Prerequisites and Dependencies

The IOS system requires several core dependencies for compilation:

### Required Dependencies
- **CMake 3.10 or higher** - Build system coordinator
- **CUDA Toolkit** - Core GPU compute platform including:
  - CUDA Runtime (`cudart`)
  - cuDNN library for deep learning primitives
  - CUPTI profiling library
  - CUDA driver library
- **C++11 compatible compiler** - For host code compilation

### Optional Dependencies
- **TensorRT** - NVIDIA inference optimization library for framework comparison
- **Tensor Core Support** - For hardware-accelerated mixed precision computation

**Build Configuration Architecture**

```mermaid
flowchart TB
    subgraph "Configuration Layer"
        A["config.cmake<br/>User Configuration"] --> B["CMakeLists.txt<br/>Main Build Script"]
        B --> C["cmake/FindCUDA.cmake<br/>CUDA Detection Module"]
    end
    
    subgraph "Dependency Resolution"
        C --> D["CUDA_FOUND<br/>Discovery Status"]
        D --> E["CUDA Libraries<br/>cudart, cudnn, cupti, cublas"]
        B --> F["TensorRT Detection<br/>nvinfer library"]
        F --> G["TRT_LIBRARY<br/>Optional Runtime"]
    end
    
    subgraph "Target Generation"
        E --> H["ios_runtime<br/>Core CUDA Library"]
        G --> I["trt_runtime<br/>TensorRT Integration"]
        H --> J["libios_runtime.so<br/>Shared Library Output"]
        I --> K["libtrt_runtime.so<br/>Optional TRT Output"]
    end
    
    subgraph "Compiler Configuration"
        B --> L["CMAKE_CUDA_FLAGS<br/>-O2 -arch compute_70"]
        B --> M["CMAKE_CXX_FLAGS<br/>-O2 -Wall -fPIC"]
        L --> H
        M --> H
        M --> I
    end
```

Sources: [CMakeLists.txt:1-75](), [config.cmake:1-18](), [cmake/FindCUDA.cmake:1-96]()

## Configuration Options

The build system uses a configuration file to customize compilation options. Create or modify `config.cmake` in the project root to adjust these settings:

### Core Configuration Parameters

| Parameter | Values | Description |
|-----------|--------|-------------|
| `USE_CUDA` | `ON` or `/path/to/cuda` | Enable CUDA support with auto-detection or custom path |
| `USE_TRT` | `OFF` or `/path/to/tensorrt` | Enable TensorRT integration for performance comparison |
| `USE_DATA_TYPE` | `FLOAT32`, `FLOAT16`, `INT8` | Set computational precision level |
| `USE_TENSOR_CORE` | `ON`, `OFF` | Enable Tensor Core acceleration for supported operations |

**Configuration Processing Flow**

```mermaid
flowchart LR
    subgraph "Configuration Loading"
        A["config.cmake<br/>Source File"] --> B["CMakeLists.txt:5-11<br/>Config Include Logic"]
        B --> C["Binary Dir Check<br/>CMAKE_CURRENT_BINARY_DIR"]
        B --> D["Source Dir Check<br/>CMAKE_CURRENT_SOURCE_DIR"]
    end
    
    subgraph "CUDA Configuration"
        E["USE_CUDA Setting"] --> F{CUDA Detection}
        F -->|"ON"| G["find_package(CUDA)<br/>Auto Search"]
        F -->|"Path"| H["Custom CUDA Path<br/>Manual Discovery"]
        G --> I["FindCUDA.cmake:24-40<br/>Library Resolution"]
        H --> I
    end
    
    subgraph "Feature Flags"
        J["USE_TENSOR_CORE"] --> K{Tensor Core Check}
        K -->|"ON"| L["USE_TENSOR_CORE Definition<br/>CMakeLists.txt:48"]
        M["USE_DATA_TYPE"] --> N{Data Type Selection}
        N -->|"INT8"| O["USE_INT8 Definition"]
        N -->|"FLOAT16"| P["USE_FLOAT16 Definition"] 
        N -->|"FLOAT32"| Q["USE_FLOAT32 Definition"]
    end
    
    I --> R["Target Compilation<br/>ios_runtime"]
    L --> R
    O --> R
    P --> R
    Q --> R
```

Sources: [CMakeLists.txt:4-11](), [config.cmake:1-18](), [CMakeLists.txt:42-63]()

### Default Configuration

The provided configuration enables basic CUDA support with single precision:

```cmake
# config.cmake defaults
set(USE_CUDA ON)                # Auto-detect CUDA
set(USE_TRT OFF)               # Disable TensorRT
set(USE_DATA_TYPE FLOAT32)     # Single precision
set(USE_TENSOR_CORE OFF)       # Disable Tensor Cores
```

Sources: [config.cmake:3-17]()

## Build Process

### Step 1: Configure Build Environment

Create a build directory and configure the project:

```bash
mkdir build
cd build
cmake ..
```

The CMake configuration will automatically:
- Detect CUDA installation using [cmake/FindCUDA.cmake:22-95]()
- Resolve required libraries including cuDNN and CUPTI
- Set compiler flags for optimal performance [CMakeLists.txt:30-31]()
- Generate appropriate build targets

### Step 2: Compile Libraries

Execute the build process:

```bash
make -j$(nproc)
```

This produces two primary shared libraries:

**Library Build Targets**

```mermaid
flowchart TB
    subgraph "Source Organization"
        A["src/ios/*<br/>Core Runtime Sources"] --> B["IOS_SRCS<br/>CMakeLists.txt:13"]
        C["src/trt/*<br/>TensorRT Sources"] --> D["TRT_SRCS<br/>CMakeLists.txt:14"]
        E["src/utils/*<br/>Shared Utilities"] --> B
        E --> D
    end
    
    subgraph "Target Compilation"
        B --> F["ios_runtime<br/>CMakeLists.txt:36"]
        D --> G["trt_runtime<br/>CMakeLists.txt:69"]
        
        F --> H["CUDA Libraries<br/>cudart, cudnn, cupti"]
        G --> I["TensorRT Library<br/>nvinfer"]
        
        H --> J["libios_runtime.so<br/>Core Runtime Output"]
        I --> K["libtrt_runtime.so<br/>TensorRT Integration"]
    end
    
    subgraph "Compiler Configuration"
        L["CMAKE_CUDA_FLAGS<br/>-O2 -arch compute_70"] --> F
        M["CMAKE_CXX_FLAGS<br/>-O2 -Wall -fPIC"] --> F
        M --> G
        N["CUDA_SEPARABLE_COMPILATION<br/>ON"] --> F
    end
```

Sources: [CMakeLists.txt:13-14](), [CMakeLists.txt:36-40](), [CMakeLists.txt:67-72](), [CMakeLists.txt:65]()

### Step 3: Library Linking Configuration

The build system automatically configures library dependencies:

- **ios_runtime** links against [CMakeLists.txt:37-40]():
  - `CUDA_CUDA_LIBRARY` - CUDA driver interface
  - `CUDA_CUDNN_LIBRARY` - Deep learning primitives
  - `CUDA_CUDART_LIBRARY` - CUDA runtime
  - `CUDA_CUPTI_LIBRARY` - Profiling interface

- **trt_runtime** (if enabled) links against [CMakeLists.txt:71]():
  - `TRT_LIBRARY` - TensorRT inference engine
  - `CUDA_CUDNN_LIBRARY` - cuDNN primitives
  - `CUDA_CUDART_LIBRARY` - CUDA runtime

## Build Verification

### Verify Shared Libraries

After successful compilation, verify the generated libraries:

```bash
ls -la libios_runtime.so
ls -la libtrt_runtime.so  # If TensorRT enabled
```

### Check Library Dependencies

Verify CUDA library linkage:

```bash
ldd libios_runtime.so | grep -E "(cuda|cupti|cudnn)"
```

Expected output should show successful linking to CUDA runtime libraries found by the FindCUDA module [cmake/FindCUDA.cmake:87-93]().

### Compiler Architecture Configuration

The build system configures CUDA compilation for compute capability 7.0 and enables position-independent code generation [CMakeLists.txt:30-31]():

```cmake
set(CMAKE_CUDA_FLAGS "-O2 -arch compute_70 -Xcompiler=-fPIC")
set(CMAKE_CXX_FLAGS "-O2 -Wall -fPIC -Wno-deprecated-declarations")
```

This ensures compatibility with modern GPU architectures while maintaining performance optimization.

**CUDA Discovery and Resolution Process**

```mermaid
flowchart TB
    subgraph "CUDA Detection Logic"
        A["USE_CUDA=ON<br/>Auto Detection"] --> B["find_package(CUDA)<br/>FindCUDA.cmake:25"]
        C["USE_CUDA=/path<br/>Manual Path"] --> D["Custom Path Setup<br/>FindCUDA.cmake:27-29"]
        
        B --> E["CUDA_TOOLKIT_ROOT_DIR<br/>System Discovery"]
        D --> E
    end
    
    subgraph "Library Resolution"
        E --> F["CUDA Include Dirs<br/>FindCUDA.cmake:29"]
        E --> G["Library Search Paths<br/>lib64, lib, stubs"]
        
        G --> H["cudart Library<br/>FindCUDA.cmake:36-38"]
        G --> I["cudnn Library<br/>FindCUDA.cmake:69-73"]
        G --> J["cupti Library<br/>FindCUDA.cmake:74-80"]
        G --> K["cublas Library<br/>FindCUDA.cmake:81-85"]
        G --> L["cuda Driver Library<br/>FindCUDA.cmake:58-64"]
    end
    
    subgraph "Build Integration"
        F --> M["include_directories<br/>CMakeLists.txt:20-21"]
        H --> N["CUDA_CUDART_LIBRARY<br/>Target Link"]
        I --> O["CUDA_CUDNN_LIBRARY<br/>Target Link"]
        J --> P["CUDA_CUPTI_LIBRARY<br/>Target Link"]
        L --> Q["CUDA_CUDA_LIBRARY<br/>Target Link"]
        
        N --> R["ios_runtime Target<br/>CMakeLists.txt:37-40"]
        O --> R
        P --> R
        Q --> R
    end
```

Sources: [cmake/FindCUDA.cmake:22-40](), [cmake/FindCUDA.cmake:58-85](), [CMakeLists.txt:17-26](), [CMakeLists.txt:37-40]()

The build system provides comprehensive dependency resolution and flexible configuration options to support various deployment scenarios while maintaining optimal performance characteristics for GPU-accelerated neural network execution.

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/tests/resnet/main.py](experiments/tests/resnet/main.py)
- [python/ios/models/randwire.py](python/ios/models/randwire.py)
- [python/ios/models/randwire_graphs/generated/ws-320-20-0.75-x.txt](python/ios/models/randwire_graphs/generated/ws-320-20-0.75-x.txt)
- [python/ios/models/resnet.py](python/ios/models/resnet.py)

</details>



This guide demonstrates how to define neural network models, optimize their execution schedules, and measure performance using the IOS Python API. For installation instructions, see [Installation and Build](#2.1). For detailed architecture information, see [Core Architecture](#3).

## Basic Workflow Overview

IOS follows a three-step workflow: define a computation graph, optimize the execution schedule, and execute on the runtime. The system transforms sequential operator execution into optimized parallel schedules.

```mermaid
flowchart TD
    A["Model Definition"] --> B["Graph Creation"]
    B --> C["Schedule Optimization"]
    C --> D["Runtime Execution"]
    
    subgraph "Model Definition"
        E["ios.placeholder()"]
        F["ios.conv2d()"]
        G["ios.pool2d()"]
        H["ios.Block()"]
    end
    
    subgraph "Graph Creation"
        I["ios.Graph()"]
        J["graph.init_weights()"]
        K["graph.sequential_schedule()"]
    end
    
    subgraph "Schedule Optimization"
        L["ios.optimize()"]
        M["Cost Models"]
        N["Dynamic Programming"]
    end
    
    subgraph "Runtime Execution"
        O["ios.ios_runtime.graph_latency()"]
        P["ios.ios_runtime.graph_inference()"]
        Q["GPU Execution"]
    end
    
    A --> E
    E --> I
    I --> L
    L --> O
```

Sources: [README.md:93-136](), [python/ios/models/resnet.py:1-84]()

## Using Pre-built Models

IOS provides several pre-built neural network models that can be used immediately. The model library includes popular architectures with optimized implementations.

### Available Models

| Model Type | Function | Input Shape | Description |
|------------|----------|-------------|-------------|
| ResNet | `ios.models.resnet18()` | (3, 224, 224) | 18-layer ResNet |
| ResNet | `ios.models.resnet34()` | (3, 224, 224) | 34-layer ResNet |
| ResNet | `ios.models.resnet50()` | (3, 224, 224) | 50-layer ResNet |
| RandWire | `ios.models.randwire_large()` | (3, 224, 224) | Large RandWire network |

### Basic Usage Example

```python
import numpy as np
import ios

# Load a pre-built model
graph = ios.models.resnet18()

# Optimize the execution schedule
optimized_graph = ios.optimize(graph, batch_size=1, opt_type='dp_parallel')

# Measure performance
seq_latency = ios.ios_runtime.graph_latency(graph, batch_size=1, repeat=6)
opt_latency = ios.ios_runtime.graph_latency(optimized_graph, batch_size=1, repeat=6)

print(f'Sequential: {np.mean(seq_latency):.3f} ms')
print(f'Optimized:  {np.mean(opt_latency):.3f} ms')
```

Sources: [experiments/tests/resnet/main.py:1-22](), [README.md:120-136](), [python/ios/models/resnet.py:40-84]()

## Creating Custom Models

Custom models are built using `ios.Block` containers and operator functions. Each block represents a stage in the computation graph with specific parallelization strategies.

### Core API Components

```mermaid
graph TD
    A["ios.placeholder()"] --> B["ios.Block()"]
    B --> C["Operators"]
    C --> D["ios.Graph()"]
    
    subgraph "Operators"
        E["ios.conv2d()"]
        F["ios.pool2d()"]
        G["ios.identity()"]
        H["ios.addition()"]
        I["ios.activation()"]
    end
    
    subgraph "Graph Properties"
        J["graph.init_weights()"]
        K["graph.sequential_schedule()"]
        L["input/output nodes"]
    end
    
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    D --> J
    D --> K
    D --> L
```

### Custom Model Example

```python
import ios

def sample_network():
    # Create input placeholder
    v = ios.placeholder(output_shape=(375, 15, 15))
    block = ios.Block(enter_node=v.node)
    
    # Define parallel branches
    v1 = ios.conv2d(block, inputs=[[v]], out_channels=375, kernel=(3, 3), 
                    stride=(1, 1), padding=(1, 1), act='relu')
    v2 = ios.conv2d(block, inputs=[[v]], out_channels=750, kernel=(3, 3), 
                    stride=(1, 1), padding=(1, 1), act='relu')
    v3 = ios.conv2d(block, inputs=[[v]], out_channels=375, kernel=(3, 3), 
                    stride=(1, 1), padding=(1, 1), act='relu')
    
    # Sequential operation
    v1 = ios.conv2d(block, inputs=[[v1]], out_channels=750, kernel=(3, 3), 
                    stride=(1, 1), padding=(1, 1), act='relu')
    
    # Concatenation with exit marker
    out = ios.identity(block, inputs=[[v1], [v2], [v3]], is_exit=True)
    
    # Create and initialize graph
    graph = ios.Graph(name="sample", input=v.node, blocks=[block])
    graph.init_weights()
    return graph

# Use the custom model
graph = sample_network()
```

Sources: [README.md:103-116](), [python/ios/models/resnet.py:3-38]()

## Optimizing Execution Schedules

The `ios.optimize()` function uses dynamic programming to find optimal execution schedules. Different optimization types provide trade-offs between optimization time and performance gains.

### Optimization Types

| Type | Description | Use Case |
|------|-------------|----------|
| `'sequential'` | No optimization | Baseline comparison |
| `'dp_merge'` | Merge parallelization only | Fast optimization |
| `'dp_parallel'` | Inter-operator parallelization | Balanced approach |
| `'dp_parallel_merge'` | Both strategies | Maximum performance |

### Optimization Process

```mermaid
graph TD
    A["Input Graph"] --> B["ios.optimize()"]
    B --> C["Dynamic Programming"]
    C --> D["Cost Model Evaluation"]
    D --> E["Schedule Selection"]
    E --> F["Optimized Graph"]
    
    subgraph "Parameters"
        G["batch_size"]
        H["opt_type"]
        I["compute_weight"]
    end
    
    subgraph "Cost Models"
        J["IOSCostModel"]
        K["RandomCostModel"]
    end
    
    B --> G
    B --> H
    B --> I
    D --> J
    D --> K
```

### Usage Example

```python
# Optimize with different strategies
optimized_graph = ios.optimize(
    graph, 
    batch_size=1, 
    opt_type='dp_parallel_merge',
    compute_weight=True,
    verbose=True
)

print("Original schedule:")
print(graph)
print("\nOptimized schedule:")
print(optimized_graph)
```

Sources: [README.md:118-119](), [README.md:307-328]()

## Measuring Performance

IOS provides detailed performance profiling through the `ios.ios_runtime` module. Performance measurements include end-to-end latency and per-stage timing breakdown.

### Latency Measurement

```python
# Basic latency measurement
latency = ios.ios_runtime.graph_latency(graph, batch_size=1, repeat=6)
print(f'Average latency: {np.mean(latency):.3f} ms')

# Detailed stage profiling
latency, stage_latency = ios.ios_runtime.graph_latency(
    graph, batch_size=1, repeat=6, profile_stage=True
)
stage_times = np.mean(np.array(stage_latency).reshape(6, -1), axis=0)
print(f'Stage timings: {stage_times}')
```

### Performance Comparison

```mermaid
graph TD
    A["Graph Definition"] --> B["Sequential Schedule"]
    A --> C["Optimized Schedule"]
    
    B --> D["ios.ios_runtime.graph_latency()"]
    C --> E["ios.ios_runtime.graph_latency()"]
    
    D --> F["Sequential Timing"]
    E --> G["Optimized Timing"]
    
    F --> H["Performance Comparison"]
    G --> H
    
    subgraph "Profiling Options"
        I["repeat count"]
        J["profile_stage"]
        K["batch_size"]
    end
    
    D --> I
    E --> I
```

Sources: [README.md:121-131](), [experiments/tests/resnet/main.py:10-18]()

## Running Inference

The `ios.ios_runtime` module provides inference capabilities with dummy or real input data.

### Inference Example

```python
import numpy as np

# Create dummy input matching model requirements
dummy_input = np.random.randn(1, 375, 15, 15)

# Run inference
output = ios.ios_runtime.graph_inference(
    optimized_graph, 
    batch_size=1, 
    input=dummy_input
)

print(f'Input shape: {dummy_input.shape}')
print(f'Output shape: {output.shape}')
```

Sources: [README.md:133-135]()

## Visualizing Graphs

IOS includes visualization tools to understand graph structure and optimization results.

### Graph Visualization

```python
# Visualize original graph
ios.draw(graph, fname='original.png', label=graph.name)

# Visualize optimized graph
ios.draw(optimized_graph, fname='optimized.png', label=optimized_graph.name)
```

### Schedule Comparison

The visualization shows how operators are grouped into stages with different parallelization strategies:

```mermaid
graph TD
    A["Sequential Schedule"] --> B["Stage 1: Conv2d(0)"]
    B --> C["Stage 2: Conv2d(0)"]
    C --> D["Stage 3: Conv2d(0)"]
    D --> E["Stage 4: Conv2d(1)"]
    E --> F["Stage 5: Concat(4,2,3)"]
    
    G["Optimized Schedule"] --> H["Parallel Stage 1"]
    H --> I["Parallel Stage 2"]
    I --> J["Stage 3: Concat"]
    
    subgraph "Parallel Stage 1"
        K["Conv2d(0)"]
        L["Conv2d(0)"]
    end
    
    subgraph "Parallel Stage 2"
        M["Conv2d(1)"]
        N["Conv2d(0)"]
    end
    
    H --> K
    H --> L
    I --> M
    I --> N
```

Sources: [README.md:137-167](), [experiments/tests/resnet/main.py:8-14]()

## Complete Example

Here's a complete example combining all the concepts:

```python
import numpy as np
import ios

def complete_example():
    # 1. Define or load model
    graph = ios.models.resnet18()  # or custom model
    
    # 2. Optimize schedule
    optimized_graph = ios.optimize(
        graph, 
        batch_size=1, 
        opt_type='dp_parallel_merge'
    )
    
    # 3. Measure performance
    seq_latency = ios.ios_runtime.graph_latency(graph, batch_size=1, repeat=6)
    opt_latency = ios.ios_runtime.graph_latency(optimized_graph, batch_size=1, repeat=6)
    
    # 4. Run inference
    dummy_input = np.random.randn(1, 3, 224, 224)
    output = ios.ios_runtime.graph_inference(optimized_graph, batch_size=1, input=dummy_input)
    
    # 5. Visualize results
    ios.draw(graph, fname='sequential.png')
    ios.draw(optimized_graph, fname='optimized.png')
    
    # 6. Report results
    speedup = np.mean(seq_latency) / np.mean(opt_latency)
    print(f'Sequential: {np.mean(seq_latency):.3f} ms')
    print(f'Optimized:  {np.mean(opt_latency):.3f} ms')
    print(f'Speedup: {speedup:.2f}x')
    
    return optimized_graph, output

if __name__ == "__main__":
    complete_example()
```

Sources: [README.md:93-167](), [experiments/tests/resnet/main.py:1-22]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ios/ir.py](python/ios/ir.py)
- [src/ios/ios_runtime.cu](src/ios/ios_runtime.cu)

</details>



This document describes the core architecture of the Inter-Operator Scheduler (IOS) system, including the relationship between its Python frontend and C++ runtime components, and how they work together to enable CNN acceleration through inter-operator parallelism.

For information about building and installing the system, see [Installation and Build](#2.1). For details about running experiments and performance evaluation, see [Experimental Framework](#6).

## System Overview

IOS consists of three main architectural layers that work together to optimize and execute CNN computations:

**System Architecture Overview**
```mermaid
graph TB
    subgraph "Python Frontend Layer"
        A[ios.ir.Graph] --> B["Graph Definition<br/>(Conv, Pool, Sequential)"]
        C["ios.models<br/>(ResNet, RandWire)"] --> B
        D[ios.optimize] --> E["Cost Models<br/>(IOSCostModel, RandomCostModel)"]
    end
    
    subgraph "Integration Layer"
        F["ios_runtime.py"] --> G["ctypes Interface"]
        H["trt_runtime.py<br/>tvm_utils.py"] --> G
    end
    
    subgraph "C++ Runtime Layer"
        I["ios_runtime.cu<br/>Graph struct"] --> J["Operations<br/>(ConvOP, PoolOP)"]
        I --> K["CudnnContext<br/>CUDA Streams"]
        L["profile.cu<br/>CUPTI Integration"] --> I
    end
    
    A --> F
    D --> F
    F --> I
    G --> I
```

Sources: [README.md:27-58](), [src/ios/ios_runtime.cu:1-50](), [python/ios/ir.py:1-20]()

The architecture enables a clear separation between graph definition (Python), optimization (Python), and execution (C++ CUDA), while providing seamless integration between these layers.

## Python IR System Architecture

The Python IR (Intermediate Representation) system provides the foundation for defining and manipulating computation graphs. The core abstractions are designed around a hierarchical structure:

**Python IR Class Hierarchy**
```mermaid
graph TD
    A["Graph"] --> B["Block[]"]
    B --> C["enter_node: Node"]
    B --> D["inner_nodes: Node[]"]
    B --> E["exit_node: Node"]
    B --> F["stages: List[List[List[str]]]"]
    
    G["Node (base class)"] --> H["Conv"]
    G --> I["Pool"] 
    G --> J["Sequential"]
    G --> K["Identity"]
    G --> L["Placeholder"]
    
    M["Value"] --> N["node: Node"]
    M --> O["begin: int"]
    M --> P["end: int"]
    
    H --> Q["inputs: Sequence[Sequence[Value]]"]
    H --> R["weight: ndarray"]
    H --> S["bias: ndarray"]
```

Sources: [python/ios/ir.py:980-1133](), [python/ios/ir.py:84-243](), [python/ios/ir.py:800-978]()

### Core IR Classes

The IR system is built around several key classes:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `Graph` | Top-level computation graph container | `name`, `input`, `blocks` |
| `Block` | DAG of operators with execution schedule | `enter_node`, `exit_node`, `inner_nodes`, `stages` |
| `Node` | Base class for all operators | `type`, `name`, `inputs`, `output_shape` |
| `Value` | Tensor slice reference | `node`, `begin`, `end` |

Sources: [python/ios/ir.py:980-1003](), [python/ios/ir.py:800-831](), [python/ios/ir.py:84-116](), [python/ios/ir.py:19-51]()

### Operator Implementations

Each operator type extends the base `Node` class with specific functionality:

**Operator Type Mapping**
```mermaid
graph LR
    A["Conv<br/>(python/ios/ir.py:280)"] --> B["ConvOP<br/>(src/ios/ios_runtime.cu:207)"]
    C["Pool<br/>(python/ios/ir.py:464)"] --> D["PoolOP<br/>(src/ios/ios_runtime.cu:488)"]
    E["Sequential<br/>(python/ios/ir.py:399)"] --> F["Sequential<br/>(src/ios/ios_runtime.cu:912)"]
    G["Identity<br/>(python/ios/ir.py:632)"] --> H["Identity<br/>(src/ios/ios_runtime.cu:1012)"]
```

Sources: [python/ios/ir.py:280-397](), [python/ios/ir.py:464-565](), [src/ios/ios_runtime.cu:207-348](), [src/ios/ios_runtime.cu:488-574]()

## C++ Runtime Architecture

The C++ runtime layer handles the actual execution of computation graphs on GPU hardware using CUDA and cuDNN. The architecture is designed around efficient GPU resource management and parallel execution.

**C++ Runtime Components**
```mermaid
graph TB
    subgraph "Execution Context"
        A["CudnnContext[MAX_NUM_GROUPS]<br/>contexts[10]"] --> B["cudnnHandle_t dnn"]
        A --> C["cudaStream_t stream"] 
        A --> D["data_type* space<br/>(workspace memory)"]
    end
    
    subgraph "Graph Execution"
        E["Graph struct<br/>(ios_runtime.cu:1091)"] --> F["stages[MAX_NUM_NODES][MAX_NUM_GROUPS][MAX_GROUP_SIZE]<br/>NodeBase* stages"]
        E --> G["Placeholder inputs[MAX_NUM_NODES]"]
        E --> H["Conv convs[MAX_NUM_NODES]"]
        E --> I["Pool pools[MAX_NUM_NODES]"]
    end
    
    subgraph "Operation Structs"
        J["ConvOP"] --> K["cudnnConvolutionDescriptor_t"]
        J --> L["cudnnFilterDescriptor_t"]
        M["PoolOP"] --> N["cudnnPoolingDescriptor_t"]
        O["ElementOP"] --> P["cudnnOpTensorDescriptor_t"]
    end
    
    A --> E
    J --> A
    M --> A
    O --> A
```

Sources: [src/ios/ios_runtime.cu:127-148](), [src/ios/ios_runtime.cu:1091-1183](), [src/ios/ios_runtime.cu:207-348]()

### Memory and Stream Management

The runtime uses a sophisticated memory and stream management system to enable parallel execution:

- **Multiple CUDA Streams**: Up to `MAX_NUM_GROUPS` (10) concurrent execution streams for parallel operator execution
- **Workspace Memory**: Pre-allocated workspace of `CONTEXT_WORKSPACE_SIZE` (128MB) per context for cuDNN operations  
- **Algorithm Caching**: `ConvAlgMap` caches optimal cuDNN algorithms for different convolution configurations

Sources: [src/ios/ios_runtime.cu:45-50](), [src/ios/ios_runtime.cu:91-125](), [src/ios/ios_runtime.cu:127-148]()

### Graph Execution Model

The C++ runtime executes graphs using a three-level hierarchy that maps directly to the Python IR structure:

```mermaid
graph TB
    A["Graph.forward()"] --> B["Stage Execution Loop<br/>(num_stages iterations)"]
    B --> C["Group Execution<br/>(stage_num_seq[i] parallel groups)"]
    C --> D["Sequential Execution<br/>(stage_seq_num_op[i][j] operators)"]
    D --> E["NodeBase->forward()<br/>(Individual operator execution)"]
    
    F["Synchronization Points"] --> G["cudaDeviceSynchronize()<br/>(Between stages when needed)"]
    F --> H["cudaEventRecord()<br/>(For profiling stage latency)"]
```

Sources: [src/ios/ios_runtime.cu:1297-1315](), [src/ios/ios_runtime.cu:1418-1447]()

## Integration Architecture

The integration layer bridges the Python frontend and C++ runtime through a ctypes-based interface that enables seamless communication while maintaining performance.

**Python-C++ Integration Flow**
```mermaid
graph TB
    subgraph "Python Layer"
        A["ios.optimize()"] --> B["Graph.export_config()"]
        B --> C["JSON serialization"]
    end
    
    subgraph "Integration Bridge" 
        D["ios_runtime.py<br/>ctypes interface"] --> E["graph_latency()<br/>extern C function"]
        D --> F["graph_inference()<br/>extern C function"]
        G["ctypes_utils.py<br/>memory management"] --> D
    end
    
    subgraph "C++ Runtime"
        H["graph_latency(graph_json, ...)"] --> I["Json::Value parsing"]
        I --> J["Graph.init_graph()"] 
        J --> K["Graph.measure_latency()"]
    end
    
    C --> D
    E --> H
    F --> H
```

Sources: [README.md:99-136](), [src/ios/ios_runtime.cu:1478-1520]()

### External Framework Integration

IOS provides integration with multiple external frameworks for performance comparison and alternative execution paths:

| Framework | Integration Module | Runtime Library | Purpose |
|-----------|-------------------|-----------------|---------|
| TensorRT | `trt_runtime.py` | `libtrt_runtime.so` | High-performance inference engine |
| TVM | `tvm_utils.py` | Direct Python binding | Tensor compiler framework |  
| TASO | `taso_utils.py` | Direct Python binding | Graph optimization framework |

Sources: [README.md:174-181](), [README.md:205-233]()

## Execution Flow Architecture

The complete execution flow demonstrates how all architectural components work together to process a computation graph from definition to execution:

**Complete Execution Pipeline**
```mermaid
graph TD
    subgraph "Graph Definition Phase"
        A["User Code<br/>ios.conv2d(), ios.pool2d()"] --> B["Graph Construction<br/>ios.ir.Graph"]
        B --> C["Block Creation<br/>ios.ir.Block"] 
        C --> D["Node Creation<br/>Conv, Pool, etc."]
    end
    
    subgraph "Optimization Phase"
        E["ios.optimize()<br/>optimizer.py"] --> F["Dynamic Programming<br/>dp_parallel, dp_merge"]
        F --> G["Cost Model Evaluation<br/>IOSCostModel.latency()"]
        G --> H["Schedule Generation<br/>stages assignment"]
    end
    
    subgraph "Runtime Phase"
        I["ios_runtime.graph_latency()"] --> J["JSON Config Parsing<br/>json_from_cstr()"]
        J --> K["C++ Graph.init_graph()<br/>NodeBase construction"]
        K --> L["Resource Allocation<br/>map() functions"]
        L --> M["Execution<br/>forward() functions"]
        M --> N["Result Collection<br/>measure_latency()"]
    end
    
    D --> E
    H --> I
```

Sources: [README.md:94-136](), [src/ios/ios_runtime.cu:1480-1484](), [src/ios/ios_runtime.cu:1153-1182]()

This architecture enables IOS to achieve its primary goal of inter-operator parallelism by providing:

1. **Flexible Graph Representation**: Python IR system allows easy graph construction and manipulation
2. **Efficient Parallel Execution**: C++ runtime with multi-stream CUDA execution  
3. **Optimized Scheduling**: Dynamic programming-based optimization finds optimal execution strategies
4. **Seamless Integration**: ctypes bridge maintains performance while enabling Python-C++ communication

Sources: [README.md:43-58](), [README.md:27-33]()

---

# Page: C++ Runtime System

# C++ Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ios/ops.h](include/ios/ops.h)
- [src/ios/ios_runtime.cu](src/ios/ios_runtime.cu)
- [src/ios/ops.cu](src/ios/ops.cu)
- [src/ios/profile.cu](src/ios/profile.cu)

</details>



## Purpose and Scope

The C++ Runtime System provides the core CUDA-based execution engine for the IOS (Inter-Operator Scheduler) framework. It implements optimized neural network operations using cuDNN, manages GPU memory and contexts, and enables parallel execution of operations across multiple CUDA streams. This system translates the high-level graph representations from the Python IR System (see [Python IR System](#3.2)) into efficient GPU kernel executions.

For information about the Python-C++ interface that bridges to this runtime, see [Python-C++ Bridge](#5.1). For details about the optimization strategies that determine execution schedules, see [Optimization Engine](#3.3).

## System Architecture Overview

```mermaid
graph TB
    subgraph "Runtime Core"
        IOS_RT[ios_runtime.cu<br/>"Main Runtime System"] --> CUDNN_CTX["CudnnContext<br/>Resource Management"]
        IOS_RT --> GRAPH_EXEC["Graph Execution Engine"]
        IOS_RT --> NODE_HIER["Node Hierarchy System"]
    end
    
    subgraph "CUDA Operations Layer"
        OPS_H[ops.h<br/>"Operation Definitions"] --> OPS_CU[ops.cu<br/>"CUDA Kernels"]
        OPS_CU --> STRIDE_OPS["assign_with_stride_*<br/>Memory Operations"]
        OPS_CU --> ACCUM_OPS["accumulate_sum_*<br/>Tensor Arithmetic"]
    end
    
    subgraph "cuDNN Integration"
        CUDNN_CTX --> CONV_ALGO["ConvAlgMap<br/>Algorithm Selection"]
        CUDNN_CTX --> CONV_OP["ConvOP<br/>Convolution Operations"]
        CUDNN_CTX --> POOL_OP["PoolOP<br/>Pooling Operations"]
        CUDNN_CTX --> ACT_OP["ActivationOP<br/>Activation Functions"]
        CUDNN_CTX --> ELEM_OP["ElementOP<br/>Elementwise Operations"]
    end
    
    subgraph "Node System"
        NODE_HIER --> NODE_BASE["NodeBase<br/>Base Node Interface"]
        NODE_BASE --> CONV_NODE["Conv Node"]
        NODE_BASE --> POOL_NODE["Pool Node"]
        NODE_BASE --> ACT_NODE["Activation Node"]
        NODE_BASE --> ELEM_NODE["Element Node"]
        NODE_BASE --> IDENT_NODE["Identity Node"]
    end
    
    subgraph "Profiling System"
        PROFILE[profile.cu<br/>"CUPTI Integration"] --> SAMPLING["sampling_func<br/>Event Collection"]
        PROFILE --> CUPTI_EVENTS["GPU Event Monitoring"]
    end
    
    subgraph "Execution Management"
        GRAPH_EXEC --> STAGES["Multi-Stage Execution"]
        STAGES --> PARALLEL_STREAMS["Parallel CUDA Streams"]
        STAGES --> CONTEXT_ASSIGN["Context Assignment"]
    end
    
    IOS_RT --> PROFILE
    CONV_OP --> OPS_CU
    POOL_OP --> OPS_CU
    ACT_OP --> OPS_CU
    ELEM_OP --> OPS_CU
```

Sources: [src/ios/ios_runtime.cu:1-1500](), [include/ios/ops.h:1-41](), [src/ios/ops.cu:1-50](), [src/ios/profile.cu:1-147]()

## Core Components

### CudnnContext and Resource Management

The `CudnnContext` class manages cuDNN handles, CUDA streams, and workspace memory for efficient GPU operations:

```mermaid
graph LR
    subgraph "CudnnContext Management"
        CUDNN_HANDLE[cudnnHandle_t dnn] --> STREAM[cudaStream_t stream]
        STREAM --> WORKSPACE["Workspace Memory<br/>128MB allocated"]
        WORKSPACE --> INIT["Context Initialization<br/>MAX_NUM_GROUPS arrays"]
    end
    
    subgraph "Algorithm Selection"
        CONV_KEY["ConvKey<br/>Operation Parameters"] --> ALG_MAP["ConvAlgMap<br/>Algorithm Cache"]
        ALG_MAP --> FILE_PERSIST["conv2alg.txt<br/>Persistent Storage"]
        ALG_MAP --> CUDNN_FIND["cudnnFindConvolutionForwardAlgorithmEx"]
    end
    
    subgraph "Data Type Support"
        CONFIG_FLAGS["Compile-time Flags<br/>USE_FLOAT16, USE_INT8"] --> DATA_TYPES["data_type typedef<br/>cudnn_data_type"]
        DATA_TYPES --> TENSOR_CORE["Tensor Core Support<br/>USE_TENSOR_CORE"]
    end
```

The system maintains multiple contexts for parallel execution and implements efficient algorithm selection with persistent caching:

- **Context Array**: [src/ios/ios_runtime.cu:147]() defines `contexts[MAX_NUM_GROUPS]` for parallel stream management
- **Workspace Management**: [src/ios/ios_runtime.cu:132-144]() allocates 128MB workspace per context
- **Algorithm Caching**: [src/ios/ios_runtime.cu:91-125]() implements `ConvAlgMap` for optimal cuDNN algorithm selection

Sources: [src/ios/ios_runtime.cu:127-148](), [src/ios/ios_runtime.cu:91-125](), [src/ios/ios_runtime.cu:19-43]()

### Operation Implementations

The runtime implements specialized operation classes for different neural network layers:

| Operation Class | Purpose | Key Methods | cuDNN Integration |
|---|---|---|---|
| `ConvOP` | Convolution operations | `init()`, `map()`, `forward()`, `unmap()` | `cudnnConvolutionForward`, `cudnnAddTensor` |
| `PoolOP` | Pooling operations | `init()`, `map()`, `forward()`, `unmap()` | `cudnnPoolingForward` |
| `ActivationOP` | Activation functions | `init()`, `map()`, `forward()`, `unmap()` | `cudnnActivationForward` |
| `ElementOP` | Elementwise operations | `init()`, `map()`, `forward()`, `unmap()` | `cudnnOpTensor` |

Each operation follows a consistent lifecycle:
1. **Initialization**: [src/ios/ios_runtime.cu:239-256]() - Configure operation parameters
2. **Mapping**: [src/ios/ios_runtime.cu:263-307]() - Allocate GPU memory and create cuDNN descriptors  
3. **Forward Pass**: [src/ios/ios_runtime.cu:308-333]() - Execute the operation on GPU
4. **Unmapping**: [src/ios/ios_runtime.cu:334-347]() - Clean up resources

Sources: [src/ios/ios_runtime.cu:207-348](), [src/ios/ios_runtime.cu:488-574](), [src/ios/ios_runtime.cu:350-429](), [src/ios/ios_runtime.cu:431-486]()

### Node Hierarchy System

The node system provides a unified interface for different neural network components:

```mermaid
graph TD
    subgraph "Node Interface"
        NODE_BASE["NodeBase<br/>Abstract Base Class"] --> VIRTUAL_METHODS["Virtual Methods:<br/>map(), forward(), unmap()"]
        NODE_BASE --> CONTEXT_MGT["Context Management<br/>set_context()"]
        NODE_BASE --> OUTPUT_DATA["Output Management<br/>output_data pointer"]
    end
    
    subgraph "Concrete Node Types"
        PLACEHOLDER["Placeholder<br/>Input tensors"] --> NODE_BASE
        CONV["Conv<br/>Convolution + Activation"] --> NODE_BASE
        POOL["Pool<br/>Pooling operations"] --> NODE_BASE
        IDENTITY["Identity<br/>Pass-through"] --> NODE_BASE
        ACTIVATION["Activation<br/>Standalone activations"] --> NODE_BASE
        ELEMENT["Element<br/>Elementwise operations"] --> NODE_BASE
    end
    
    subgraph "Composite Structures"
        VALUE["Value<br/>Tensor slicing"] --> NODE_BASE
        TERM["Term<br/>Sum of Values"] --> NODE_BASE
        INPUT["Input<br/>Concatenation"] --> NODE_BASE
        SEQUENTIAL["Sequential<br/>Linear execution"] --> NODE_BASE
    end
    
    subgraph "Graph Structure"
        GRAPH["Graph<br/>Complete network"] --> STAGE_MGMT["Multi-stage Execution<br/>stages[MAX_NUM_NODES]"]
        GRAPH --> NODE_ARRAYS["Node Storage Arrays<br/>convs[], pools[], etc."]
    end
```

The node hierarchy enables flexible graph construction and execution:
- **Base Interface**: [src/ios/ios_runtime.cu:577-594]() defines `NodeBase` with virtual methods
- **Composite Nodes**: [src/ios/ios_runtime.cu:673-755]() implement complex operations like `Term` for tensor summation
- **Graph Management**: [src/ios/ios_runtime.cu:1091-1213]() handles multi-stage parallel execution

Sources: [src/ios/ios_runtime.cu:577-594](), [src/ios/ios_runtime.cu:814-852](), [src/ios/ios_runtime.cu:1091-1300]()

## Execution Model

The runtime implements a sophisticated execution model that enables inter-operator parallelism:

```mermaid
graph TD
    subgraph "Graph Initialization"
        JSON_CONFIG["JSON Configuration<br/>Graph definition"] --> GRAPH_INIT["Graph.init_graph()<br/>Parse and construct"]
        GRAPH_INIT --> NODE_MAP["node_map<br/>String to NodeBase*"]
        NODE_MAP --> STAGE_CONFIG["Stage Configuration<br/>Parallel groups"]
    end
    
    subgraph "Multi-Stage Execution"
        STAGE_CONFIG --> STAGE_LOOP["for each stage"]
        STAGE_LOOP --> PARALLEL_SEQ["Multiple Sequences<br/>stage_num_seq[i]"]
        PARALLEL_SEQ --> CONTEXT_ASSIGN["Context Assignment<br/>contexts + stream_id"]
    end
    
    subgraph "Node Execution Pipeline"
        CONTEXT_ASSIGN --> MAP_PHASE["Map Phase<br/>node->map()"]
        MAP_PHASE --> FORWARD_PHASE["Forward Phase<br/>node->forward()"]
        FORWARD_PHASE --> UNMAP_PHASE["Unmap Phase<br/>node->unmap()"]
    end
    
    subgraph "Parallel Stream Management"
        CONTEXT_ASSIGN --> STREAM_0["Context[0]<br/>Stream 0"]
        CONTEXT_ASSIGN --> STREAM_1["Context[1]<br/>Stream 1"] 
        CONTEXT_ASSIGN --> STREAM_N["Context[N]<br/>Stream N"]
        
        STREAM_0 --> GPU_EXEC_0["GPU Execution<br/>Parallel Operations"]
        STREAM_1 --> GPU_EXEC_1["GPU Execution<br/>Parallel Operations"]
        STREAM_N --> GPU_EXEC_N["GPU Execution<br/>Parallel Operations"]
    end
```

The execution model supports three key phases:

1. **Graph Construction**: [src/ios/ios_runtime.cu:1153-1182]() parses JSON configuration to build node graph
2. **Stage Execution**: [src/ios/ios_runtime.cu:1168-1180]() assigns nodes to parallel contexts
3. **Inter-operator Parallelism**: Different operation sequences execute concurrently on separate CUDA streams

Sources: [src/ios/ios_runtime.cu:1153-1300](), [src/ios/ios_runtime.cu:1404-1456]()

## Memory Management

The runtime implements efficient memory management for GPU tensors and intermediate results:

### Custom CUDA Kernels

The system includes custom CUDA kernels for tensor operations that are not efficiently handled by cuDNN:

| Kernel Function | Purpose | Usage |
|---|---|---|
| `assign_with_stride_src` | Copy with source stride | Tensor concatenation |
| `assign_with_stride_dst` | Copy with destination stride | Tensor slicing |
| `accumulate_sum_2` to `accumulate_sum_5` | Multi-tensor summation | Term aggregation |

These kernels enable efficient tensor reshaping and aggregation:
- **Stride Operations**: [src/ios/ops.cu:16-24]() handle tensor slicing and concatenation
- **Summation Kernels**: [src/ios/ops.cu:26-48]() perform multi-input tensor addition
- **Kernel Invocation**: [src/ios/ios_runtime.cu:669]() and [src/ios/ios_runtime.cu:734-744]() call custom kernels

Sources: [src/ios/ops.cu:6-48](), [src/ios/ios_runtime.cu:669](), [src/ios/ios_runtime.cu:734-745]()

## Profiling System

The runtime includes comprehensive GPU profiling capabilities using CUPTI:

```mermaid
graph LR
    subgraph "Profile Initialization"
        INIT_PROFILE["init_profile()<br/>CUDA context setup"] --> CU_CONTEXT["CUcontext creation<br/>Device management"]
    end
    
    subgraph "Event Collection"
        SAMPLING_THREAD["sampling_func()<br/>Background thread"] --> CUPTI_EVENTS["CUPTI Event Collection<br/>Continuous monitoring"]
        CUPTI_EVENTS --> EVENT_GROUP["CUpti_EventGroup<br/>Event grouping"]
        EVENT_GROUP --> EVENT_VALUES["Event value collection<br/>10ms sampling"]
    end
    
    subgraph "Data Output"
        EVENT_VALUES --> TIME_SERIES["Time series data<br/>Event counts + timestamps"]
        TIME_SERIES --> STDOUT["Console output<br/>Profiling results"]
    end
```

The profiling system provides real-time GPU utilization monitoring:
- **CUPTI Integration**: [src/ios/profile.cu:59-78]() configures continuous event collection  
- **Sampling Thread**: [src/ios/profile.cu:49-143]() runs background profiling with configurable sampling rate
- **Event Collection**: [src/ios/profile.cu:101-123]() captures GPU performance counters

Sources: [src/ios/profile.cu:36-47](), [src/ios/profile.cu:49-143]()

## Data Type Support

The runtime supports multiple numerical precisions through compile-time configuration:

| Configuration | Data Type | cuDNN Type | Tensor Format | Use Case |
|---|---|---|---|---|
| `USE_FLOAT32` (default) | `float` | `CUDNN_DATA_FLOAT` | `CUDNN_TENSOR_NCHW` | Full precision |
| `USE_FLOAT16` | `__half` | `CUDNN_DATA_HALF` | `CUDNN_TENSOR_NHWC` | Mixed precision |
| `USE_INT8` | `int8_t` | `CUDNN_DATA_INT8` | `CUDNN_TENSOR_NHWC` | Quantized inference |
| `USE_TENSOR_CORE` | Any | `CUDNN_TENSOR_OP_MATH_ALLOW_CONVERSION` | Any | Hardware acceleration |

The data type system is configured through preprocessor definitions:
- **Type Definitions**: [src/ios/ios_runtime.cu:19-37]() define `data_type` and cuDNN parameters
- **Tensor Core Support**: [src/ios/ios_runtime.cu:39-43]() enables hardware acceleration when available
- **Header Definitions**: [include/ios/ops.h:8-15]() provide type definitions for kernel compilation

Sources: [src/ios/ios_runtime.cu:19-43](), [include/ios/ops.h:8-15]()

---

# Page: Python IR System

# Python IR System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/__init__.py](python/ios/__init__.py)
- [python/ios/ir.py](python/ios/ir.py)
- [python/ios/models/common.py](python/ios/models/common.py)

</details>



The Python IR (Intermediate Representation) System provides the core data structures and abstractions for defining computation graphs in IOS. This system enables users to construct neural network models as directed acyclic graphs (DAGs) of operators, which can then be optimized and executed by the IOS runtime. For information about the optimization algorithms that operate on these IR structures, see [Optimization Engine](#3.3). For details on how the IR integrates with the C++ runtime, see [Python-C++ Bridge](#5.1).

## Core IR Architecture

The IR system follows a three-level hierarchy: `Graph` contains multiple `Block`s, each `Block` contains multiple `Node`s (operators), and `Node`s consume and produce `Value`s representing tensor data.

```mermaid
graph TB
    subgraph "IR Hierarchy"
        G[Graph] --> B1[Block1]
        G --> B2[Block2]
        G --> BN[BlockN]
        
        B1 --> N1[Node1]
        B1 --> N2[Node2]
        B1 --> N3[Node3]
        
        N1 --> V1[Value1]
        N2 --> V2[Value2]
        N3 --> V3[Value3]
        
        V1 --> N2
        V2 --> N3
    end
    
    subgraph "Node Types"
        NT1[Placeholder] 
        NT2[Conv]
        NT3[Pool]
        NT4[Sequential]
        NT5[Identity]
        NT6[Element]
        NT7[Activation]
        NT8[Relu]
    end
```

**Graph Hierarchy Structure**

Sources: [python/ios/ir.py:980-1133]()

## Value System and Tensor Slicing

The `Value` class represents tensor slices through a `(node, begin, end)` triple, enabling channel-wise slicing and flexible tensor operations. This design supports operator fusion and fine-grained data flow control.

```mermaid
graph LR
    subgraph "Value Representation"
        N1[Node_A] 
        V1["Value(Node_A, 0, 64)"] 
        V2["Value(Node_A, 64, 128)"]
        V3["Value(Node_A, 128, 192)"]
        
        N1 --> V1
        N1 --> V2  
        N1 --> V3
    end
    
    subgraph "Input Structure"
        T1[Term1] --> V1
        T1 --> V4["Value(Node_B, 0, 32)"]
        T2[Term2] --> V2
        T3[Term3] --> V3
        
        I[Inputs] --> T1
        I --> T2
        I --> T3
    end
```

**Value-based Tensor Slicing and Input Organization**

The input system uses a two-level structure where terms contain values that are summed, and terms are concatenated along the channel dimension:

| Level | Operation | Purpose |
|-------|-----------|---------|
| Value | Channel slice | `[begin:end)` slice of a node's output |
| Term | Element-wise sum | Sum multiple values element-wise |
| Input | Concatenation | Concatenate terms along channel dimension |

Sources: [python/ios/ir.py:19-82](), [python/ios/ir.py:99-116]()

## Node Types and Operators

The IR system provides both atomic and compound operators. All operators inherit from the `Node` base class and implement standard interfaces for shape inference, performance estimation, and serialization.

### Atomic Operators

```mermaid
graph TB
    subgraph "Atomic Operators"
        PH[Placeholder<br/>Input nodes] 
        C[Conv<br/>Convolution + activation]
        P[Pool<br/>max/avg/global pooling]
        I[Identity<br/>Pass-through/concat]
        E[Element<br/>Element-wise ops]
        R[Relu<br/>ReLU activation]
        A[Activation<br/>sigmoid/tanh/relu]
    end
    
    subgraph "Node Interface"
        NI1["infer_shape()"]
        NI2["flops()"] 
        NI3["memory_access()"]
        NI4["kernels()"]
        NI5["export_config()"]
        NI6["readable_lines()"]
    end
    
    PH -.-> NI1
    C -.-> NI1
    P -.-> NI1
```

**Atomic Operator Types and Standard Interface**

Sources: [python/ios/ir.py:245-798]()

### Compound Operators

The `Sequential` operator allows grouping multiple operations into a single schedulable unit:

```mermaid
graph LR
    subgraph "Sequential Operator"
        SEQ[Sequential] --> SN1[Node1]
        SEQ --> SN2[Node2] 
        SEQ --> SN3[Node3]
        
        SN1 --> SN2
        SN2 --> SN3
    end
    
    subgraph "Common Compounds"
        SC1[sep_conv<br/>DepthConv + PointConv]
        SC2[relu_conv<br/>ReLU + Conv]
        SC3[relu_sep_conv<br/>ReLU + SepConv]
    end
```

**Sequential Compound Operators**

Sources: [python/ios/ir.py:399-462](), [python/ios/models/common.py:365-444]()

## Block Organization and Scheduling

`Block`s group operators and define execution schedules. Each block has an enter node (not included), exit node (included), and inner nodes. Blocks support both sequential and parallel execution schedules.

```mermaid
graph TB
    subgraph "Block Structure"
        EN[Enter Node<br/>not in block] --> IN1[Inner Node 1]
        EN --> IN2[Inner Node 2]
        IN1 --> EX[Exit Node<br/>in block]
        IN2 --> EX
        IN1 --> IN2
    end
    
    subgraph "Scheduling Stages"
        S1[Stage 1] --> G1[Group 1<br/>Node A]
        S1 --> G2[Group 2<br/>Node B,C]
        S2[Stage 2] --> G3[Group 3<br/>Node D]
        
        G1 -.->|sequential| G2
        G2 -.->|parallel| G3
    end
```

**Block Organization and Multi-level Scheduling**

The scheduling system uses a three-level hierarchy:
- **Stages**: Execute sequentially
- **Groups**: Within a stage, execute in parallel  
- **Operators**: Within a group, execute sequentially

Sources: [python/ios/ir.py:800-978]()

## Graph Construction API

The `common.py` module provides high-level functions for constructing computation graphs using a builder pattern:

```mermaid
graph LR
    subgraph "Construction Flow"
        PH[placeholder] --> B[Block]
        CV[conv2d] --> B
        PL[pool2d] --> B
        ID[identity] --> B
        RL[relu] --> B
        
        B --> V[Value]
        V --> CV
        V --> PL
        V --> ID
    end
    
    subgraph "Helper Functions"
        H1[new_name]
        H2[reset_name]
        H3[sequential]
        H4[sep_conv]
        H5[relu_conv]
    end
```

**Graph Construction API Flow**

Key construction functions:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `placeholder(output_shape)` | Create input node | Shape tuple |
| `conv2d(block, inputs, out_channels, ...)` | Add convolution | Block, inputs, channels, kernel, stride, padding, groups, activation |
| `pool2d(block, inputs, pool_type, ...)` | Add pooling | Block, inputs, type, kernel, stride, padding |
| `identity(block, inputs)` | Add identity/concat | Block, inputs |
| `sequential(block, hint_name, nodes)` | Create compound op | Block, name, node list |

Sources: [python/ios/models/common.py:30-484]()

## Configuration and Serialization

The IR system supports complete serialization and deserialization through configuration dictionaries, enabling graph persistence and inter-process communication:

```mermaid
graph LR
    subgraph "Serialization Process"
        G1[Graph] --> EC[export_config]
        EC --> CFG[Config Dict]
        CFG --> FC[from_config]  
        FC --> G2[Graph]
    end
    
    subgraph "Config Structure"
        GC[Graph Config] --> IC[Input Config]
        GC --> BC[Blocks Config]
        BC --> NC[Node Config]
        NC --> VC[Value Config]
    end
```

**Configuration-based Serialization System**

Each IR component implements:
- `export_config()` - Serialize to dictionary
- `from_config(config, name2node)` - Deserialize from dictionary
- Maintains full fidelity including shapes, parameters, and scheduling

Sources: [python/ios/ir.py:53-70](), [python/ios/ir.py:117-144](), [python/ios/ir.py:1025-1046]()

## Performance Analysis Integration

The IR system includes built-in performance modeling through standardized metrics computed by each operator:

| Metric | Method | Purpose |
|--------|--------|---------|
| FLOPs | `flops()` | Floating point operations count |
| Memory Access | `memory_access()` | Memory bandwidth requirements |
| Kernel Calls | `kernels()` | GPU kernel launch overhead |
| Schedule Operators | `schedule_operators()` | Parallelizable units |

These metrics integrate with the cost models used by the optimization engine to evaluate different execution schedules.

Sources: [python/ios/ir.py:158-188](), [python/ios/ir.py:1091-1115]()

---

# Page: Optimization Engine

# Optimization Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/cost_model.py](python/ios/cost_model.py)
- [python/ios/optimizer.py](python/ios/optimizer.py)

</details>



The Optimization Engine is the core component of the IOS system responsible for automatically finding optimal execution schedules for neural network computation graphs. It uses dynamic programming techniques to explore different parallelization strategies and generates optimized schedules that minimize overall execution latency.

This document covers the dynamic programming optimizer, cost model integration, and graph transformation algorithms. For information about the cost models themselves, see [Cost Models](#3.3). For details about the runtime execution of optimized graphs, see [C++ Runtime System](#3.1).

## Optimization Strategies Overview

The optimization engine supports three main strategies for scheduling operators, controlled by the `opt_type` parameter in the main `optimize` function:

| Strategy | Description | Operator Merging | Concurrent Execution |
|----------|-------------|------------------|---------------------|
| `dp_parallel_merge` | Uses both merging and parallel execution | ✓ | ✓ |
| `dp_parallel` | Only concurrent execution of operators | ✗ | ✓ |
| `dp_merge` | Only operator merging | ✓ | ✗ |

```mermaid
graph TD
    A[Input_Graph] --> B{Optimization_Strategy}
    B -->|dp_parallel_merge| C["Both_Strategies"]
    B -->|dp_parallel| D["Parallel_Only"]  
    B -->|dp_merge| E["Merge_Only"]
    
    C --> F["check_merge()"]
    C --> G["ending_iterator()"]
    D --> G
    E --> F
    
    F --> H["Merged_Conv_Operations"]
    G --> I["Parallel_Execution_Groups"]
    
    H --> J["Cost_Evaluation"]
    I --> J
    J --> K["Dynamic_Programming"]
    K --> L["Optimal_Schedule"]
    L --> M["Optimized_Graph"]
```

The engine determines optimal schedules by evaluating the latency cost of different operator groupings and selecting the combination that minimizes total execution time.

Sources: [python/ios/optimizer.py:37-98](), [python/ios/optimizer.py:538-589]()

## Dynamic Programming Algorithm

The core optimization algorithm uses dynamic programming to explore all valid operator scheduling combinations. The algorithm is implemented in the `dop` function which recursively evaluates states representing sets of unscheduled operators.

```mermaid
graph TB
    subgraph "State_Representation"
        A["Binary_State_s"] --> B["state2iset()"]
        B --> C["Operator_Indices"]
    end
    
    subgraph "DP_Core_dop()"
        D["Current_State_s"] --> E{"s == 0?"}
        E -->|Yes| F["Return_0.0"]
        E -->|No| G{"s in dp?"}
        G -->|Yes| H["Return_dp[s]"]
        G -->|No| I["Enumerate_Endings"]
    end
    
    subgraph "Strategy_Evaluation"
        I --> J{"merge in opt_type?"}
        I --> K{"parallel in opt_type?"}
        J -->|Yes| L["check_merge()"]
        K -->|Yes| M["ending_iterator()"]
        L --> N["Merge_Stage_Latency"]
        M --> O["Parallel_Stage_Latency"]
    end
    
    subgraph "Recursive_Optimization"
        N --> P["dop(s - consumed)"]
        O --> P
        P --> Q["Total_Cost = Recursive + Stage"]
        Q --> R["Update_Minimum"]
        R --> S["Store_dp[s]_and_ep[s]"]
    end
```

The algorithm uses bit manipulation to represent operator sets efficiently, where each bit position corresponds to an operator index. The `state2iset` function converts these bit patterns back to operator index lists.

Sources: [python/ios/optimizer.py:513-594](), [python/ios/optimizer.py:208-219](), [python/ios/optimizer.py:197-206]()

## Cost Model Integration

The optimization engine integrates with cost models through the `CostModel` interface to evaluate the execution latency of different scheduling decisions. Two main cost models are supported:

```mermaid
graph LR
    subgraph "Cost_Model_Interface"
        A["CostModel"] --> B["get_stage_latency()"]
        A --> C["get_block_latency()"]
        A --> D["get_graph_latency()"]
    end
    
    subgraph "Implementations"
        E["IOSCostModel"] --> F["Hardware_Execution"]
        G["RandomCostModel"] --> H["Random_Values"]
    end
    
    subgraph "Optimizer_Integration"
        I["latency()_function"] --> J["Stage_Evaluation"]
        J --> K["merge_latency_dict"]
        J --> L["parallel_latency_dict"]
    end
    
    E --> B
    G --> B
    B --> I
```

The `latency` function serves as the interface between the optimizer and cost models, caching results in `merge_latency` and `parallel_latency` dictionaries to avoid redundant measurements.

Sources: [python/ios/optimizer.py:297-341](), [python/ios/cost_model.py:7-20](), [python/ios/cost_model.py:36-48]()

## Graph Transformation Process

The optimization process transforms the input graph through several key phases, ultimately producing an optimized graph with explicit stage scheduling:

```mermaid
flowchart TD
    subgraph "Input_Processing"
        A["Graph"] --> B["Block_Partitioning"]
        B --> C["Node_Indexing_nid/idn"]
        C --> D["Graph_Construction_build_graph()"]
    end
    
    subgraph "Analysis_Phase"
        D --> E["graph_chain_decomposition()"]
        E --> F["Chain_Analysis"]
        F --> G["Transitive_Closure"]
        G --> H["Dependency_Graph"]
    end
    
    subgraph "Optimization_Phase"
        H --> I["Dynamic_Programming_dop()"]
        I --> J["State_Enumeration"]
        J --> K["Cost_Evaluation"]
        K --> L["Optimal_Decisions_ep"]
    end
    
    subgraph "Construction_Phase"
        L --> M["get_stage_list()"]
        M --> N["construct()"]
        N --> O["New_Block_Creation"]
        O --> P["Optimized_Graph"]
    end
```

Each block in the original graph is processed independently, with operators partitioned into manageable chunks based on the `max_part_size` parameter.

Sources: [python/ios/optimizer.py:125-194](), [python/ios/optimizer.py:343-357](), [python/ios/optimizer.py:609-746]()

## Key Algorithms and Data Structures

### Chain Decomposition Algorithm

The `graph_chain_decomposition` function identifies operator chains that can be executed together, which is crucial for the parallel execution strategy:

```mermaid
graph TD
    A["Input_Graph"] --> B["graph_transitive_closure()"]
    B --> C["Transitive_Closure_Graph"]
    C --> D["longest_chain()"]
    D --> E["Extract_Longest_Chain"]
    E --> F["sub_graph()"]
    F --> G["Remove_Chain_from_Graph"]
    G --> H{"Graph_Empty?"}
    H -->|No| D
    H -->|Yes| I["Chain_List"]
```

### Ending Iterator

The `ending_iterator` function enumerates valid parallel execution groups by finding operator subsets where all edges flow from unscheduled to scheduled operators:

```mermaid
graph LR
    subgraph "Chain_Processing"
        A["Chains"] --> B["Begin/End_Calculation"]
        B --> C["max_group_size_Constraint"]
    end
    
    subgraph "Enumeration"
        C --> D["Cartesian_Product"]
        D --> E["Group_Generation"]
        E --> F["Disjoint_Check"]
    end
    
    subgraph "Validation"
        F --> G["max_num_groups_Check"]
        G --> H["Valid_Endings"]
    end
```

### Operator Merging Validation

The `check_merge` function validates whether convolution operators can be merged based on compatibility constraints:

- Same input/output resolution
- Same stride parameters  
- Same activation function
- Groups parameter equals 1
- Single input dependency

Sources: [python/ios/optimizer.py:435-447](), [python/ios/optimizer.py:450-511](), [python/ios/optimizer.py:245-279]()

## Stage Construction and Execution

The final phase constructs the optimized graph by creating new blocks with explicit stage information. The `construct` function handles two main cases:

1. **Merge Stages**: Multiple convolution operators are combined into a single larger convolution with concatenated output channels
2. **Parallel Stages**: Operators are grouped for concurrent execution while preserving their individual identities

The constructed stages are stored in the `stages` attribute of each block, providing the runtime system with explicit scheduling instructions.

Sources: [python/ios/optimizer.py:609-746](), [python/ios/optimizer.py:596-607]()

---

# Page: Model Library

# Model Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/models/randwire.py](python/ios/models/randwire.py)
- [python/ios/models/randwire_graphs/generated/ws-320-20-0.75-x.txt](python/ios/models/randwire_graphs/generated/ws-320-20-0.75-x.txt)
- [python/ios/models/resnet.py](python/ios/models/resnet.py)

</details>



This document describes the pre-built neural network models available in the IOS system, including ResNet and RandWire architectures. These models serve as test cases for the inter-operator scheduling optimization and demonstrate the system's capabilities across different network topologies.

For information about the underlying IR system used to define these models, see [Python IR System](#3.2). For details about model optimization and scheduling, see [Optimization Engine](#3.3).

## Overview

The IOS Model Library provides implementations of popular CNN architectures optimized for inter-operator parallelism evaluation. All models are implemented using the IOS IR system and can be optimized using various scheduling strategies.

### Model Library Architecture

```mermaid
graph TB
    subgraph "python/ios/models/"
        A["common.py<br/>Shared Utilities"] --> B["resnet.py<br/>ResNet Family"]
        A --> C["randwire.py<br/>RandWire Family"]
        
        subgraph "randwire_graphs/generated/"
            D["ws-16-4-0.75-2.txt<br/>Small Topology"]
            E["ws-32-4-0.75-3.txt<br/>Medium Topology"]
            F["ws-32-4-0.75-4.txt<br/>Large Topology"]
            G["ws-32-4-0.75-5.txt<br/>XLarge Topology"]
            H["ws-320-20-0.75-x.txt<br/>XLarge Single Stage"]
        end
        
        C --> D
        C --> E
        C --> F
        C --> G
        C --> H
    end
    
    subgraph "Available Models"
        I["resnet18()<br/>18-layer ResNet"]
        J["resnet34()<br/>34-layer ResNet"]
        K["resnet50()<br/>50-layer ResNet"]
        L["randwire_large()<br/>Multi-stage RandWire"]
        M["randwire_xlarge()<br/>Single-stage RandWire"]
    end
    
    B --> I
    B --> J
    B --> K
    C --> L
    C --> M
    
    subgraph "IOS IR System"
        N["Graph<br/>Top-level container"]
        O["Block<br/>Execution units"]
        P["Value<br/>Tensor connections"]
    end
    
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

**Sources:** [python/ios/models/resnet.py:1-84](), [python/ios/models/randwire.py:1-103]()

## ResNet Models

The ResNet implementation provides three standard variants: ResNet-18, ResNet-34, and ResNet-50. Each model follows the standard ResNet architecture with residual connections.

### ResNet Construction Components

| Component | Function | Purpose |
|-----------|----------|---------|
| `resnet_front` | Initial convolution and pooling | Feature extraction frontend |
| `basic_block` | 2-layer residual block | Building block for ResNet-18/34 |
| `bottleneck` | 3-layer residual block | Building block for ResNet-50+ |
| `resnet_block` | Multi-layer stage | Groups multiple residual blocks |

### ResNet Model Construction Flow

```mermaid
flowchart TD
    A["reset_name()<br/>Initialize naming"] --> B["placeholder()<br/>Input tensor (3,224,224)"]
    
    B --> C["resnet_front()<br/>Conv7x7 + MaxPool"]
    
    C --> D["resnet_block()<br/>Stage 1"]
    D --> E["resnet_block()<br/>Stage 2"] 
    E --> F["resnet_block()<br/>Stage 3"]
    F --> G["resnet_block()<br/>Stage 4"]
    
    subgraph "Stage Details"
        H["basic_block/bottleneck<br/>Residual computation"]
        I["conv2d + addition<br/>Skip connections"]
    end
    
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I
    
    G --> J["Graph()<br/>Model container"]
    J --> K["init_weights()<br/>Weight initialization"]
    K --> L["sequential_schedule()<br/>Default scheduling"]
```

**Sources:** [python/ios/models/resnet.py:3-84]()

### ResNet Variants

Each ResNet variant uses different configurations:

- **ResNet-18**: Uses `basic_block` with [2,2,2,2] layers per stage
- **ResNet-34**: Uses `basic_block` with [3,4,6,3] layers per stage  
- **ResNet-50**: Uses `bottleneck` with [3,4,6,3] layers per stage and 4x expansion

The models differ in the `block_func` parameter and `layers` count passed to `resnet_block()`.

**Sources:** [python/ios/models/resnet.py:40-84]()

## RandWire Models

RandWire networks use randomly wired graph topologies instead of traditional sequential architectures. The IOS implementation includes two variants optimized for different evaluation scenarios.

### RandWire Construction Components

| Component | Function | Purpose |
|-----------|----------|---------|
| `randwire_small_front` | Downsampling frontend | Reduces spatial dimensions |
| `randwire_regular_front` | Standard frontend | Single downsampling step |
| `randwire_stage` | Graph-based stage | Implements random connectivity |
| `randwire_tail` | Classification head | Global pooling + final conv |
| `read_graph` | Graph parser | Loads topology from files |

### RandWire Graph Processing

```mermaid
graph TD
    A["Graph File<br/>ws-*.txt"] --> B["read_graph()<br/>Parse topology"]
    
    B --> C["n nodes, m edges<br/>Adjacency list"]
    C --> D["Topological Sort<br/>Dependency ordering"]
    
    D --> E["Node Processing Loop"]
    
    subgraph "Node Types"
        F["Input Nodes<br/>in_degree[u] == 0"]
        G["Internal Nodes<br/>in_degree[u] > 0"]
        H["Output Nodes<br/>out_degree[u] == 0"]
    end
    
    E --> F
    E --> G
    E --> H
    
    F --> I["rwconv2d()<br/>stride=(2,2)"]
    G --> J["rwconv2d()<br/>stride=(1,1)"]
    H --> K["identity()<br/>Aggregation"]
    
    I --> L["outputs[u]<br/>Node result"]
    J --> L
    K --> M["Stage Output<br/>Merged tensors"]
```

**Sources:** [python/ios/models/randwire.py:8-70]()

### Graph Topology Format

The graph files use a simple text format:

```
n          # Number of nodes
m          # Number of edges  
u1 v1      # Edge from node u1 to v1
u2 v2      # Edge from node u2 to v2
...
```

For example, `ws-320-20-0.75-x.txt` defines a 320-node graph with 3200 edges representing a complex random topology.

**Sources:** [python/ios/models/randwire_graphs/generated/ws-320-20-0.75-x.txt:1-3203]()

## Model Instantiation API

All models follow a consistent instantiation pattern:

```python
# ResNet models
graph = resnet18()    # Returns Graph object
graph = resnet34()    # Returns Graph object  
graph = resnet50()    # Returns Graph object

# RandWire models
graph = randwire_large()   # Multi-stage variant
graph = randwire_xlarge()  # Single-stage variant
```

Each function returns a `Graph` object with:
- Initialized weights via `init_weights()`
- Default sequential scheduling
- Ready for optimization and execution

### Model Specifications

| Model | Input Shape | Stages | Parameters | Graph File |
|-------|-------------|--------|------------|------------|
| `resnet18` | (3,224,224) | 5 blocks | ~11M | N/A |
| `resnet34` | (3,224,224) | 5 blocks | ~21M | N/A |
| `resnet50` | (3,224,224) | 5 blocks | ~25M | N/A |
| `randwire_large` | (3,224,224) | 6 blocks | Variable | 4 graph files |
| `randwire_xlarge` | (3,224,224) | 3 blocks | Variable | 1 graph file |

**Sources:** [python/ios/models/resnet.py:40-84](), [python/ios/models/randwire.py:72-102]()

## Integration with IOS System

Models integrate seamlessly with the IOS optimization and runtime systems:

### Model-to-Runtime Flow

```mermaid
flowchart LR
    A["Model Function<br/>resnet18()"] --> B["Graph Object<br/>Blocks + IR nodes"]
    
    B --> C["Optimizer<br/>Schedule generation"]
    C --> D["Runtime Selection"]
    
    subgraph "Runtime Options"
        E["ios_runtime<br/>CUDA execution"]
        F["trt_runtime<br/>TensorRT execution"]
        G["TVM/TASO<br/>Alternative backends"]
    end
    
    D --> E
    D --> F
    D --> G
    
    E --> H["Performance Results<br/>Latency + utilization"]
    F --> H
    G --> H
```

The models serve as standardized benchmarks for evaluating different scheduling strategies and runtime optimizations across the IOS system.

**Sources:** [python/ios/models/resnet.py:52-53](), [python/ios/models/randwire.py:86-87](), [python/ios/models/randwire.py:100-101]()

---

# Page: Runtime Integration

# Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/contrib/ctypes_utils.py](python/ios/contrib/ctypes_utils.py)
- [python/ios/contrib/ios_runtime.py](python/ios/contrib/ios_runtime.py)
- [python/ios/contrib/trt_runtime.py](python/ios/contrib/trt_runtime.py)

</details>



This document explains the overall architecture for how the Python frontend of the IOS system communicates with C++ runtime libraries and external frameworks. It covers the high-level integration patterns, library loading mechanisms, and data serialization strategies used to bridge Python and native code execution.

For detailed information about the ctypes-based Python-C++ bridge implementation, see [Python-C++ Bridge](#5.1). For specific external framework integrations like TVM, TASO, and TensorRT, see [External Framework Support](#5.2).

## Runtime Integration Architecture

The IOS system employs a layered architecture where the Python frontend coordinates with multiple C++ runtime backends through a standardized interface. This design allows seamless switching between different execution engines while maintaining a consistent Python API.

### System Integration Overview

```mermaid
graph TB
    subgraph "Python Frontend Layer"
        A[ios.ir.Graph] --> B["Graph.export_config()"]
        C[ios.optimize] --> D["Optimization Results"]
        E["User API Functions"] --> F["graph_latency(), graph_inference()"]
    end
    
    subgraph "Runtime Integration Layer"
        G["contrib/ios_runtime.py"] --> H["load_ios_library()"]
        I["contrib/trt_runtime.py"] --> J["load_trt_library()"]
        K["contrib/ctypes_utils.py"] --> L["c_string(), c_ndarray_list()"]
    end
    
    subgraph "Native Library Discovery"
        M["Library Search Paths"] --> N["libios_runtime.so"]
        M --> O["libtrt_runtime.so"]
        P["Dynamic Loading"] --> Q["ctypes.cdll.LoadLibrary()"]
    end
    
    subgraph "C++ Runtime Backends"
        R["IOS CUDA Runtime"] --> S["Graph Execution"]
        T["TensorRT Runtime"] --> U["Optimized Inference"]
        V["External Frameworks"] --> W["TVM, TASO Integration"]
    end
    
    B --> G
    B --> I
    D --> G
    F --> G
    F --> I
    G --> H
    I --> J
    H --> P
    J --> P
    L --> G
    L --> I
    N --> R
    O --> T
    Q --> R
    Q --> T
    R --> S
    T --> U
```

Sources: [python/ios/contrib/ios_runtime.py:1-25](), [python/ios/contrib/trt_runtime.py:1-25]()

### Runtime Backend Selection

The system supports multiple execution backends through a unified interface pattern. Each runtime module follows the same structure for library loading and function invocation:

```mermaid
graph LR
    subgraph "Runtime Modules"
        A["ios_runtime.py"] --> B["IOS Backend"]
        C["trt_runtime.py"] --> D["TensorRT Backend"]
        E["External Modules"] --> F["TVM/TASO Backends"]
    end
    
    subgraph "Common Interface"
        G["graph_latency()"] --> H["Latency Measurement"]
        I["graph_inference()"] --> J["Inference Execution"]
        K["Library Loading"] --> L["Dynamic Library Discovery"]
    end
    
    subgraph "Native Libraries"
        M["libios_runtime.so"] --> N["CUDA Operations"]
        O["libtrt_runtime.so"] --> P["TensorRT Engine"]
        Q["External Libraries"] --> R["Framework-Specific Code"]
    end
    
    A --> G
    A --> I
    A --> K
    C --> G
    C --> I
    C --> K
    E --> G
    E --> I
    E --> K
    K --> M
    K --> O
    K --> Q
```

Sources: [python/ios/contrib/ios_runtime.py:26-51](), [python/ios/contrib/trt_runtime.py:26-41]()

## C++ Library Interface

The runtime integration relies on a standardized C function interface that each backend library implements. This allows the Python frontend to call the same functions across different execution engines.

### Library Loading Mechanism

Each runtime module implements a robust library discovery system that searches multiple potential paths for the required shared libraries:

| Runtime | Library Name | Search Paths |
|---------|--------------|--------------|
| IOS Backend | `libios_runtime.so` | Current dir, parent dirs, build dirs |
| TensorRT Backend | `libtrt_runtime.so` | Current dir, parent dirs, build dirs |

The loading process follows this pattern in [python/ios/contrib/ios_runtime.py:18-24]():

```mermaid
graph TD
    A["load_ios_library()"] --> B{"Try Library Paths"}
    B -->|"libios_runtime.so"| C["Load from current dir"]
    B -->|"../libios_runtime.so"| D["Load from parent dir"]
    B -->|"../../build/libios_runtime.so"| E["Load from build dir"]
    C -->|"Success"| F["Return Library Handle"]
    D -->|"Success"| F
    E -->|"Success"| F
    C -->|"OSError"| G["Try Next Path"]
    D -->|"OSError"| G
    E -->|"OSError"| G
    G --> H["FileNotFoundError"]
```

Sources: [python/ios/contrib/ios_runtime.py:8-24](), [python/ios/contrib/trt_runtime.py:8-24]()

### Function Call Interface

Both runtime backends implement the same core functions with consistent signatures:

```mermaid
graph TB
    subgraph "Python Function Calls"
        A["graph_latency(graph, batch_size, ...)"] --> B["JSON Config Export"]
        C["graph_inference(graph, batch_size, input)"] --> D["Input/Output Handling"]
    end
    
    subgraph "Data Marshalling"
        B --> E["c_string(json.dumps())"]
        D --> F["c_ndarray_list(), c_string_list()"]
        G["ctypes Conversions"] --> H["c_int(), c_void_p()"]
    end
    
    subgraph "C++ Library Calls"
        E --> I["lib.graph_latency()"]
        F --> J["lib.graph_inference()"]
        H --> I
        H --> J
    end
    
    subgraph "Result Processing"
        I --> K["ctypes.c_float array"]
        J --> L["numpy.ndarray output"]
        K --> M["Python float list"]
        L --> N["Return numpy array"]
    end
```

Sources: [python/ios/contrib/ios_runtime.py:26-51](), [python/ios/contrib/ios_runtime.py:114-135]()

## Data Serialization and Communication

The runtime integration requires converting Python objects to C-compatible data structures. This is handled through a comprehensive serialization system.

### Graph Configuration Export

The IOS IR system exports computation graphs as JSON configurations that can be consumed by C++ backends:

```mermaid
graph LR
    subgraph "Python Objects"
        A["Graph"] --> B["graph.export_config()"]
        C["Block"] --> D["block.export_config()"] 
        E["Node"] --> F["node.export_config()"]
    end
    
    subgraph "JSON Serialization"
        B --> G["Graph JSON Config"]
        D --> H["Block JSON Config"]
        F --> I["Node JSON Config"]
    end
    
    subgraph "C++ Data Structures"
        G --> J["c_string(json.dumps())"]
        H --> J
        I --> J
        J --> K["char* for C++ parsing"]
    end
    
    K --> L["C++ Runtime Processing"]
```

Sources: [python/ios/contrib/ios_runtime.py:38-46](), [python/ios/contrib/trt_runtime.py:33-39]()

### Tensor Data Conversion

Neural network weights and activations are converted using specialized ctypes utilities:

| Python Type | C Type | Converter Function |
|-------------|--------|--------------------|
| `str` | `char*` | `c_string()` |
| `List[str]` | `char**` | `c_string_list()` |
| `List[np.ndarray]` | `void**` | `c_ndarray_list()` |
| `np.ndarray` | `void*` | `c_ndarray()` |
| `int` | `c_int` | `c_int()` |

### Memory Management Pattern

The system uses ctypes to manage memory pointers between Python and C++:

```mermaid
graph TD
    subgraph "Python Memory"
        A["numpy.ndarray"] --> B["input.ctypes.data_as(c_void_p)"]
        C["Conv weights/bias"] --> D["c_ndarray_list([node.weight, node.bias])"]
    end
    
    subgraph "C++ Memory Interface"
        B --> E["Input tensor pointer"]
        D --> F["Weight/bias pointer array"]
        G["Output buffer allocation"] --> H["np.empty()"]
        H --> I["output.ctypes.data_as(c_void_p)"]
    end
    
    subgraph "Runtime Execution"
        E --> J["C++ Function Call"]
        F --> J
        I --> J
        J --> K["Direct memory writes"]
        K --> L["Python numpy array updated"]
    end
```

Sources: [python/ios/contrib/ctypes_utils.py:14-41](), [python/ios/contrib/ios_runtime.py:114-135]()

## Runtime Selection and Loading

The runtime integration supports dynamic selection between different execution backends based on user requirements and system capabilities.

### Global Library State Management

Each runtime module maintains global state for loaded libraries to avoid repeated loading:

```mermaid
stateDiagram-v2
    [*] --> Unloaded
    Unloaded --> LibrarySearch: "First function call"
    LibrarySearch --> Loaded: "Library found"
    LibrarySearch --> Error: "Library not found"
    Loaded --> FunctionCall: "Subsequent calls"
    FunctionCall --> Loaded: "Return to cached state"
    Error --> [*]: "FileNotFoundError raised"
```

The pattern in [python/ios/contrib/ios_runtime.py:27-29]() shows:
- Global `lib` variable initialized to `None`
- Lazy loading on first function call
- Library handle cached for subsequent calls

### Performance Measurement Integration

All runtime backends support consistent performance measurement interfaces:

| Parameter | Purpose | Type |
|-----------|---------|------|
| `batch_size` | Input batch dimension | `int` |
| `warmup` | GPU warmup iterations | `int` |
| `number` | Measurement iterations | `int` |
| `repeat` | Repeat measurements | `int` |
| `profile_stage` | Stage-level profiling | `bool` |

Sources: [python/ios/contrib/ios_runtime.py:26-51](), [python/ios/contrib/ios_runtime.py:53-77](), [python/ios/contrib/trt_runtime.py:26-41]()

---

# Page: Python-C++ Bridge

# Python-C++ Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/contrib/ctypes_utils.py](python/ios/contrib/ctypes_utils.py)
- [python/ios/contrib/ios_runtime.py](python/ios/contrib/ios_runtime.py)
- [python/ios/contrib/trt_runtime.py](python/ios/contrib/trt_runtime.py)

</details>



## Purpose and Scope

The Python-C++ Bridge system enables the Python frontend to communicate with high-performance C++ runtime libraries through a ctypes-based interface. This bridge handles dynamic library loading, data type conversion, and function call marshalling between Python and native CUDA-accelerated C++ implementations.

This document covers the ctypes utilities, library loading mechanisms, and runtime interfaces. For information about the C++ runtime implementation details, see [C++ Runtime System](#3.1). For external framework integration patterns, see [External Framework Support](#5.2).

## Architecture Overview

The bridge system consists of three main components: utility functions for data conversion, runtime-specific bridge modules, and a dynamic library loading mechanism.

### Bridge Component Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        A[ios.ir] --> B["Graph, Block, Node objects"]
        C[NumPy arrays] --> D["Model weights and inputs"]
    end
    
    subgraph "Bridge Layer"
        E["ctypes_utils.py"] --> F["c_string()"]
        E --> G["c_ndarray_list()"]
        E --> H["c_string_list()"]
        
        I["ios_runtime.py"] --> J["load_ios_library()"]
        I --> K["graph_latency()"]
        I --> L["graph_inference()"]
        
        M["trt_runtime.py"] --> N["load_trt_library()"]
        M --> O["graph_latency()"]
        M --> P["graph_inference()"]
    end
    
    subgraph "Native Libraries"
        Q["libios_runtime.so"] --> R["CUDA kernels"]
        S["libtrt_runtime.so"] --> T["TensorRT engine"]
    end
    
    B --> I
    D --> E
    F --> I
    G --> I
    H --> I
    J --> Q
    N --> S
```

Sources: [python/ios/contrib/ctypes_utils.py:1-41](), [python/ios/contrib/ios_runtime.py:1-136](), [python/ios/contrib/trt_runtime.py:1-65]()

## Data Conversion Layer

The `ctypes_utils` module provides essential functions for converting Python objects to C-compatible types that can be passed to native libraries.

### Data Type Conversion Functions

| Python Type | C Type | Function | Purpose |
|-------------|--------|----------|---------|
| `str` | `char*` | `c_string()` | JSON configuration strings |
| `List[str]` | `char**` | `c_string_list()` | Node name arrays |
| `List[np.ndarray]` | `float**` | `c_ndarray_list()` | Weight and bias arrays |
| `np.ndarray` | `float*` | `c_ndarray()` | Single tensor data |
| `int` | `int` | `c_int()` | Scalar parameters |

### Conversion Implementation Details

```mermaid
flowchart LR
    subgraph "Python Objects"
        A["Graph.export_config()"] --> B["JSON string"]
        C["conv_nodes"] --> D["List[Conv]"]
        E["node.weight"] --> F["np.ndarray"]
    end
    
    subgraph "Conversion Functions"
        B --> G["c_string()"]
        D --> H["c_string_list()"]
        F --> I["c_ndarray_list()"]
    end
    
    subgraph "C Types"
        G --> J["ctypes.c_char_p"]
        H --> K["ctypes.POINTER(c_char_p)"]
        I --> L["ctypes.POINTER(c_void_p)"]
    end
    
    subgraph "Native Library"
        J --> M["graph_latency()"]
        K --> M
        L --> M
    end
```

Sources: [python/ios/contrib/ctypes_utils.py:14-32]()

## Library Loading Mechanism

Both runtime bridges implement a robust library loading system that searches multiple paths to locate the appropriate shared libraries.

### Dynamic Library Discovery

The loading mechanism searches predefined paths in order of preference:

```mermaid
flowchart TD
    A["load_ios_library()"] --> B{"Search libname_list"}
    B --> C["./libios_runtime.so"]
    C --> D["Success?"]
    D -->|No| E["../libios_runtime.so"]
    E --> F["Success?"]
    F -->|No| G["../../libios_runtime.so"]
    G --> H["Success?"]
    H -->|No| I["../build/libios_runtime.so"]
    I --> J["Success?"]
    J -->|No| K["../../build/libios_runtime.so"]
    K --> L["Success?"]
    L -->|No| M["../../../build/libios_runtime.so"]
    M --> N["Success?"]
    N -->|No| O["FileNotFoundError"]
    D -->|Yes| P["ctypes.cdll.LoadLibrary"]
    F -->|Yes| P
    H -->|Yes| P
    J -->|Yes| P
    L -->|Yes| P
    N -->|Yes| P
```

Sources: [python/ios/contrib/ios_runtime.py:8-24](), [python/ios/contrib/trt_runtime.py:8-24]()

## Runtime Interface Implementation

### IOS Runtime Bridge

The `ios_runtime.py` module provides the primary interface to the CUDA-based IOS execution engine, supporting multi-level profiling and execution.

#### Core Function Mapping

| Python Function | C++ Function | Purpose |
|-----------------|--------------|---------|
| `graph_latency()` | `graph_latency` | Full graph performance measurement |
| `block_latency()` | `block_latency` | Individual block profiling |
| `stage_latency()` | `stage_latency` | Stage-level profiling |
| `graph_inference()` | `graph_inference` | Forward pass execution |

#### Function Call Structure

```mermaid
sequenceDiagram
    participant P as "Python Code"
    participant B as "ios_runtime.py"
    participant U as "ctypes_utils"
    participant C as "libios_runtime.so"
    
    P->>B: graph_latency(graph, batch_size)
    B->>B: load_ios_library() if needed
    B->>U: c_string(json.dumps(config))
    U->>B: ctypes.c_char_p
    B->>C: lib.graph_latency(config, batch_size, ...)
    C->>B: results array
    B->>P: [float] latency measurements
```

Sources: [python/ios/contrib/ios_runtime.py:26-51](), [python/ios/contrib/ios_runtime.py:114-136]()

### TensorRT Runtime Bridge

The `trt_runtime.py` module provides a parallel interface for TensorRT-accelerated execution, maintaining API compatibility with the IOS runtime.

#### TensorRT Integration Pattern

```mermaid
graph LR
    subgraph "Python Interface"
        A["trt_runtime.graph_latency()"] --> B["JSON config export"]
        C["trt_runtime.graph_inference()"] --> D["Weight extraction"]
    end
    
    subgraph "Data Preparation"
        B --> E["c_string()"]
        D --> F["c_string_list()"]
        D --> G["c_ndarray_list()"]
    end
    
    subgraph "Native Call"
        E --> H["libtrt_runtime.graph_latency"]
        F --> I["libtrt_runtime.graph_inference"]
        G --> I
    end
```

Sources: [python/ios/contrib/trt_runtime.py:26-41](), [python/ios/contrib/trt_runtime.py:43-64]()

## Performance Profiling Capabilities

The bridge system supports multi-granularity performance measurement with optional stage-level profiling.

### Profiling Hierarchy

```mermaid
graph TB
    A["Graph Level"] --> B["graph_latency()"]
    A --> C["graph_inference()"]
    
    D["Block Level"] --> E["block_latency()"]
    
    F["Stage Level"] --> G["stage_latency()"]
    
    subgraph "Profiling Options"
        H["profile_stage=True"] --> I["Stage timing breakdown"]
        J["profile_stage=False"] --> K["Total execution time"]
    end
    
    B --> H
    B --> J
    E --> H  
    E --> J
    G --> H
    G --> J
```

### Result Data Structure

The profiling functions return different data structures based on the `profile_stage` parameter:

| Mode | Return Value | Description |
|------|-------------|-------------|
| `profile_stage=False` | `List[float]` | Total execution times per repeat |
| `profile_stage=True` | `Tuple[List[float], List[float]]` | Total times and per-stage breakdown |

Sources: [python/ios/contrib/ios_runtime.py:26-77](), [python/ios/contrib/ios_runtime.py:80-111]()

## Memory Management and Data Flow

The bridge handles memory management for large tensor data through careful ctypes pointer manipulation and NumPy array interfacing.

### Memory Handling Pattern

```mermaid
flowchart TD
    subgraph "Python Memory"
        A["np.ndarray input"] --> B["input.ctypes.data_as()"]
        C["np.empty() output"] --> D["output.ctypes.data_as()"]
    end
    
    subgraph "Pointer Conversion"
        B --> E["ctypes.c_void_p"]
        D --> F["ctypes.c_void_p"]
    end
    
    subgraph "Native Function"
        E --> G["C++ function call"]
        F --> G
        G --> H["In-place result writing"]
    end
    
    subgraph "Return Path"
        H --> I["Modified NumPy array"]
        I --> J["Python result"]
    end
```

Sources: [python/ios/contrib/ios_runtime.py:114-135](), [python/ios/contrib/ctypes_utils.py:24-32]()

---

# Page: External Framework Support

# External Framework Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/taso_utils.py](python/ios/taso_utils.py)
- [python/ios/tvm_utils.py](python/ios/tvm_utils.py)

</details>



This page documents the IOS system's integration with external deep learning frameworks, specifically TVM and TASO. The external framework support provides conversion utilities that transform IOS intermediate representation (IR) into framework-specific formats, enabling performance comparisons and alternative execution paths.

For information about the Python-C++ bridge that connects IOS's native runtime, see [Python-C++ Bridge](#5.1). For experimental comparisons between frameworks, see [Framework Comparisons](#6.3).

## Architecture Overview

The external framework support system operates as a bridge layer between IOS IR and external frameworks. It provides conversion utilities that transform IOS computation graphs into framework-specific representations while preserving semantic equivalence.

```mermaid
graph TB
    subgraph "IOS IR Layer"
        A["Graph"] --> B["Block"]
        B --> C["Node Types"]
        C --> D["Conv"]
        C --> E["Pool"] 
        C --> F["Identity"]
        C --> G["Element"]
        C --> H["Sequential"]
    end
    
    subgraph "Conversion Layer"
        I["tvm_utils.py"] --> J["graph2relay()"]
        I --> K["block2relay()"]
        I --> L["conv2relay()"]
        
        M["taso_utils.py"] --> N["graph_ios2taso()"]
        M --> O["conv2d()"]
        M --> P["pool2d()"]
    end
    
    subgraph "External Frameworks"
        Q["TVM Relay Module"] --> R["TVM Runtime"]
        S["TASO Graph"] --> T["TASO Runtime"]
    end
    
    subgraph "Execution Support"
        U["graph_latency_local()"] --> V["Local Execution"]
        W["graph_latency_rpc()"] --> X["RPC Execution"]
        Y["tune_and_compile()"] --> Z["Auto-tuning"]
        
        AA["graph_latency()"] --> BB["TASO Optimization"]
    end
    
    A --> I
    A --> M
    J --> Q
    N --> S
    Q --> U
    Q --> W
    Q --> Y
    S --> AA
```

Sources: [python/ios/tvm_utils.py:1-407](), [python/ios/taso_utils.py:1-230]()

## TVM Integration

The TVM integration provides comprehensive support for converting IOS IR to TVM Relay format and executing models with optional auto-tuning capabilities.

### IR Conversion System

The conversion system transforms IOS computation graphs into TVM Relay modules through several specialized functions:

```mermaid
graph LR
    subgraph "IOS IR Components"
        A["Graph.nodes()"] --> B["enter_node"]
        A --> C["exit_node"]
        A --> D["inner_nodes"]
    end
    
    subgraph "TVM Conversion Functions"
        E["graph2relay()"] --> F["relay.Module"]
        G["block2relay()"] --> F
        H["conv2relay()"] --> F
        
        I["conv2d()"] --> J["relay.nn.conv2d"]
        I --> K["relay.nn.bias_add"]
        
        L["pool2d()"] --> M["relay.nn.global_avg_pool2d"]
        L --> N["relay.nn.avg_pool2d"]
        L --> O["relay.nn.max_pool2d"]
        
        P["sequential()"] --> Q["do_layer()"]
    end
    
    subgraph "Output"
        F --> R["params dict"]
        F --> S["relay.Function"]
    end
    
    A --> E
    B --> I
    C --> L
    E --> R
    E --> S
```

The `graph2relay()` function handles the complete graph conversion process, managing node-to-variable mappings and parameter dictionaries. For channel slicing operations, it uses `relay.strided_slice()` to extract specific channel ranges from intermediate tensors.

Sources: [python/ios/tvm_utils.py:94-136](), [python/ios/tvm_utils.py:29-45](), [python/ios/tvm_utils.py:48-58]()

### Compilation and Execution Support

The TVM integration provides multiple execution modes with different optimization levels:

| Function | Purpose | Auto-tuning | Execution Mode |
|----------|---------|-------------|----------------|
| `compile()` | Basic compilation | No | Local/RPC |
| `tune_and_compile()` | Optimized compilation | Yes | Local/RPC |
| `graph_latency_local()` | Local measurement | Optional | Local only |
| `graph_latency_rpc()` | Remote measurement | No | RPC only |

The auto-tuning system supports multiple tuner algorithms including genetic algorithm (`GATuner`), XGBoost (`XGBTuner`), and random search (`RandomTuner`). Configuration files are saved to `./tvm_schedule_configs` directory with naming pattern `{graph.name}_{device}_{batch_size}.log`.

Sources: [python/ios/tvm_utils.py:317-321](), [python/ios/tvm_utils.py:230-315](), [python/ios/tvm_utils.py:341-386]()

### Version Compatibility

The system handles TVM API changes across versions through version detection:

```mermaid
graph TD
    A["tvm_minor_version()"] --> B{TVM Version}
    B -->|"<= 6"| C["relay.Module.from_expr()"]
    B -->|"> 6"| D["tvm.ir.IRModule.from_expr()"]
    
    E["Target Detection"] --> F{Target String}
    F -->|"cuda*"| G["tvm.gpu()"]
    F -->|"other"| H["tvm.cpu()"]
```

Sources: [python/ios/tvm_utils.py:16-17](), [python/ios/tvm_utils.py:132-135]()

## TASO Integration

The TASO integration provides conversion from IOS IR to TASO computation graphs with support for optimization and performance measurement.

### Graph Conversion Process

The `graph_ios2taso()` function performs the primary conversion, handling the mapping between IOS node types and TASO operations:

```mermaid
graph TB
    subgraph "IOS Node Types"
        A["Conv"] --> B["conv2d()"]
        C["Pool"] --> D["pool2d()"]
        E["Identity"] --> F["pass-through"]
        G["Element"] --> H["add/mul operations"]
        I["Sequential"] --> J["sequential()"]
    end
    
    subgraph "TASO Operations"
        B --> K["tg.conv2d()"]
        D --> L["tg.avgpool2d()"]
        D --> M["tg.maxpool2d()"]
        H --> N["tg.add()"]
        H --> O["tg.mul()"]
        J --> P["recursive conversion"]
    end
    
    subgraph "Padding Mode Translation"
        Q["PyTorch-style padding"] --> R["get_conv_pool_pads()"]
        R --> S["VALID/SAME modes"]
        S --> K
        S --> L
        S --> M
    end
    
    K --> T["check_shape()"]
    L --> T
    M --> T
```

The conversion process includes shape verification through `check_shape()` to ensure semantic equivalence between IOS IR and TASO representations.

Sources: [python/ios/taso_utils.py:143-189](), [python/ios/taso_utils.py:61-75](), [python/ios/taso_utils.py:78-94]()

### Padding Mode Conversion

A critical aspect of TASO integration is handling different padding conventions between IOS (PyTorch-style) and TASO (TensorFlow-style):

```mermaid
graph LR
    A["IOS Padding Parameters"] --> B["get_conv_pool_pads()"]
    B --> C{Padding Analysis}
    C -->|"sum(padding) == 0 && kernel > 2"| D["VALID"]
    C -->|"otherwise"| E["SAME"]
    
    F["Shape Verification"] --> G["check_shape()"]
    G --> H{Shape Match}
    H -->|"No"| I["Error Exit"]
    H -->|"Yes"| J["Continue"]
```

Sources: [python/ios/taso_utils.py:7-26](), [python/ios/taso_utils.py:29-40](), [python/ios/taso_utils.py:43-59]()

### Performance Measurement

The TASO integration provides latency measurement with optional graph optimization:

```mermaid
graph TD
    A["graph_latency()"] --> B["graph_ios2taso()"]
    B --> C{Optimize Flag}
    C -->|"True"| D["taso.optimize()"]
    C -->|"False"| E["Direct Measurement"]
    
    D --> F["Optimized Graph"]
    E --> G["Original Graph"]
    
    F --> H["tg.run_time()"]
    G --> H
    
    H --> I["Repeat Measurement"]
    I --> J["List[float] Results"]
    
    subgraph "Optimization Parameters"
        K["alpha: relaxation coefficient"]
        L["budget: iteration budget"]
    end
    
    K --> D
    L --> D
```

Sources: [python/ios/taso_utils.py:192-229]()

## Framework Abstraction

Both TVM and TASO integrations follow a common pattern for framework abstraction:

1. **IR Translation**: Convert IOS IR nodes to framework-specific operations
2. **Parameter Management**: Handle weight and bias parameter conversion
3. **Shape Verification**: Ensure semantic equivalence through shape checking
4. **Execution Interface**: Provide unified latency measurement APIs
5. **Error Handling**: Validate conversions and provide debugging information

This abstraction enables seamless switching between execution backends while maintaining consistent interfaces for performance evaluation and model deployment.

Sources: [python/ios/tvm_utils.py:67-91](), [python/ios/taso_utils.py:106-133]()

---

# Page: Experimental Framework

# Experimental Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/latency/main.py](experiments/latency/main.py)
- [experiments/utilization/main.py](experiments/utilization/main.py)

</details>



## Purpose and Scope

The Experimental Framework provides a comprehensive benchmarking and evaluation system for measuring the performance of the IOS (Inter-Operator Scheduler) system. This framework enables systematic comparison of IOS optimization strategies against other deep learning frameworks and execution methods, including TensorRT, TVM, TASO, and TensorFlow.

The framework encompasses latency benchmarking across multiple neural network models, GPU utilization analysis, and automated result collection. For specific details about running latency experiments, see [Latency Benchmarking](#6.1). For GPU utilization profiling, see [Utilization Analysis](#6.2). For comparing IOS against external frameworks, see [Framework Comparisons](#6.3).

## Framework Architecture

The experimental framework is organized around two main experiment categories: latency measurement and utilization analysis. The system provides automated orchestration of experiments across different models, batch sizes, and optimization strategies.

### Experiment Execution Flow

```mermaid
graph TD
    A["main()"] --> B["Parse Arguments"]
    B --> C{"Optimization Type"}
    
    C -->|"trt"| D["trt_runtime.graph_latency()"]
    C -->|"tf/tf_xla"| E["ios.tf_utils.graph_latency()"]
    C -->|"taso/taso_seq"| F["ios.taso_utils.graph_latency()"]
    C -->|"tvm_cudnn/tvm_tune"| G["ios.tvm_utils.graph_latency_local()"]
    C -->|"sequential/greedy"| H["graph.sequential_schedule()"]
    C -->|"dp_*"| I["optimize()"]
    
    H --> J["IOSCostModel"]
    I --> J
    J --> K["cost_model.get_graph_latency()"]
    
    D --> L["Results Collection"]
    E --> L
    F --> L
    G --> L
    K --> L
    
    L --> M["Output Generation"]
    M --> N["summary.txt"]
    M --> O["latency.json"]
    M --> P["Graph Visualization"]
```

Sources: [experiments/latency/main.py:77-175]()

### Model and Optimization Support Matrix

The framework supports multiple neural network models and optimization strategies through a unified interface:

| Component | Supported Options | Code Reference |
|-----------|-------------------|----------------|
| **Models** | `inception_v3`, `randwire`, `nasnet`, `squeezenet` | [experiments/latency/main.py:34-39]() |
| **IOS Optimizations** | `sequential`, `greedy`, `dp_parallel_merge`, `dp_parallel`, `dp_merge` | [experiments/latency/main.py:20-21]() |
| **External Frameworks** | `trt`, `tf`, `tf_xla`, `tvm_cudnn`, `tvm_tune`, `taso`, `taso_seq` | [experiments/latency/main.py:20-21]() |
| **Hardware Targets** | `1080ti`, `1080`, `v100`, `titanxp`, `2080ti`, `cpu`, `k80` | [experiments/latency/main.py:15-16]() |

Sources: [experiments/latency/main.py:15-21](), [experiments/latency/main.py:34-39]()

## Experiment Types and Configuration

### Latency Experiment Configuration

The latency experiments are configured through command-line arguments that specify the experimental parameters:

```mermaid
graph LR
    A["Experiment Configuration"] --> B["--model"]
    A --> C["--opt_type"]
    A --> D["--device"]
    A --> E["--bs (batch_size)"]
    A --> F["--warmup"]
    A --> G["--number"]
    A --> H["--repeat"]
    
    B --> I["name2model mapping"]
    C --> J["Framework Selection"]
    D --> K["Hardware Target"]
    E --> L["Batch Size"]
    F --> M["Warmup Iterations"]
    G --> N["Measurement Iterations"]
    H --> O["Repeat Count"]
```

Sources: [experiments/latency/main.py:12-27]()

### Utilization Experiment Design

The utilization experiments focus on GPU profiling metrics using CUPTI events:

```mermaid
graph TD
    A["Utilization Experiments"] --> B["event2index mapping"]
    B --> C["active_warps_pm"]
    B --> D["l2_subp0_read_sector_misses"]
    B --> E["l2_subp0_total_read_sector_queries"]
    B --> F["l2_subp1_read_sector_misses"]
    B --> G["l2_subp1_total_read_sector_queries"]
    
    H["model_a()"] --> I["Custom Graph Generation"]
    I --> J["Sequential Schedule"]
    I --> K["IOS Schedule"]
    
    J --> L["IOSCostModel.get_graph_latency()"]
    K --> L
    L --> M["Profile Data Collection"]
```

Sources: [experiments/utilization/main.py:24-30](), [experiments/utilization/main.py:7-18]()

## Data Collection and Output Management

### Output Directory Structure

The framework creates organized output directories for experiment results:

```
./outputs/{ename}/{device}-{model}-bs{bs}-{opt_type}-idx{index}-r{r}-s{s}-{warmup}-{number}-{repeat}/
├── summary.txt          # Human-readable summary
├── latency.json         # Raw latency measurements
├── arguments.txt        # Experiment configuration
├── {model_name}.png     # Graph visualization
├── {model_name}.json    # Graph configuration export
└── {model_name}_blocks/ # Per-block visualizations
    ├── 0.png
    ├── 1.png
    └── ...
```

Sources: [experiments/latency/main.py:29-32](), [experiments/latency/main.py:159-164]()

### Performance Metrics Collection

The framework collects comprehensive performance metrics for each optimization strategy:

```mermaid
graph TD
    A["Performance Metrics"] --> B["Optimization Time"]
    A --> C["Graph Latency"]
    A --> D["Block-level Latency"]
    A --> E["Statistical Analysis"]
    
    B --> F["t2 - t1 measurement"]
    C --> G["graph_latency array"]
    D --> H["block_latency per block"]
    E --> I["np.mean()"]
    E --> J["np.std()"]
    
    K["logs dictionary"] --> L["latency"]
    K --> M["opt_time"]
    K --> N["mean"]
    K --> O["std"]
    K --> P["block_latency"]
```

Sources: [experiments/latency/main.py:147-157]()

## Integration with IOS Core Components

### Cost Model Integration

The experimental framework integrates closely with the IOS optimization engine through the `IOSCostModel` class:

```mermaid
graph LR
    A["Experiment Framework"] --> B["IOSCostModel()"]
    B --> C["get_graph_latency()"]
    B --> D["get_block_latency()"]
    
    E["optimize()"] --> F["Graph Optimization"]
    F --> G["Optimized Schedule"]
    G --> C
    
    H["External Frameworks"] --> I["trt_runtime"]
    H --> J["ios.tf_utils"]
    H --> K["ios.taso_utils"]
    H --> L["ios.tvm_utils"]
    
    I --> M["Comparative Measurements"]
    J --> M
    K --> M
    L --> M
```

Sources: [experiments/latency/main.py:132-149](), [experiments/latency/main.py:81-130]()

### Graph Visualization and Export

The framework provides comprehensive visualization and configuration export capabilities:

- **Graph Visualization**: Uses `draw()` function to generate PNG visualizations of optimized graphs
- **Block Visualization**: Generates per-block visualizations using `draw_block()` for detailed analysis
- **Configuration Export**: Exports graph configurations to JSON format using `graph.export_config()`

Sources: [experiments/latency/main.py:158-164]()

The experimental framework serves as the primary validation system for IOS performance claims, enabling reproducible benchmarking across different hardware configurations, neural network models, and optimization strategies.

---

# Page: Latency Benchmarking

# Latency Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [experiments/latency/main.py](experiments/latency/main.py)
- [experiments/latency/run_expr_batchsize.sh](experiments/latency/run_expr_batchsize.sh)
- [experiments/latency/run_expr_schedules.sh](experiments/latency/run_expr_schedules.sh)
- [experiments/latency/tvm_schedule_configs/inception_v3_None_1.log](experiments/latency/tvm_schedule_configs/inception_v3_None_1.log)
- [experiments/latency/tvm_schedule_configs/nasnet_large_None_1.log](experiments/latency/tvm_schedule_configs/nasnet_large_None_1.log)

</details>



This document describes the latency benchmarking system used to evaluate the performance of different scheduling strategies in the IOS system. The benchmarking framework compares IOS optimization techniques against baseline sequential scheduling and external deep learning frameworks including TensorRT, TVM, and TASO.

For information about the underlying optimization algorithms being benchmarked, see [Optimization Engine](#3.3). For details about GPU utilization profiling during these experiments, see [Utilization Analysis](#6.2).

## Overview

The latency benchmarking system is centered around `experiments/latency/main.py`, which provides a unified interface for running performance comparisons across different models, hardware targets, and optimization strategies. The system measures end-to-end inference latency with statistical rigor through configurable warmup periods and multiple measurement rounds.

**Experiment Flow Diagram**
```mermaid
flowchart TD
    A[main.py] --> B{Optimization Type}
    
    B -->|IOS Variants| C[ios.optimizer.optimize]
    B -->|Sequential/Greedy| D[graph.sequential_schedule / graph.greedy_schedule]
    B -->|TensorRT| E[ios.contrib.trt_runtime]
    B -->|TensorFlow| F[ios.tf_utils]
    B -->|TVM| G[ios.tvm_utils]
    B -->|TASO| H[ios.taso_utils]
    
    C --> I[IOSCostModel.get_graph_latency]
    D --> I
    E --> J[External Framework Measurement]
    F --> J
    G --> J
    H --> J
    
    I --> K[Results Collection]
    J --> K
    
    K --> L[JSON Output]
    K --> M[Graph Visualization]
    K --> N[Summary Statistics]
```

Sources: [experiments/latency/main.py:77-175]()

## Experiment Configuration

The benchmarking system accepts multiple configuration parameters that control the experimental setup:

| Parameter | Purpose | Options |
|-----------|---------|---------|
| `--model` | Neural network to benchmark | `inception_v3`, `randwire`, `nasnet`, `squeezenet` |
| `--opt_type` | Optimization strategy | `sequential`, `greedy`, `dp_parallel_merge`, `dp_parallel`, `dp_merge`, `trt`, `tf`, `tf_xla`, `tvm_cudnn`, `taso`, `taso_seq`, `tvm_tune` |
| `--device` | Target hardware | `1080ti`, `1080`, `v100`, `titanxp`, `2080ti`, `cpu`, `k80` |
| `--bs` | Batch size | Integer (default: 1) |
| `--warmup` | Warmup iterations | Integer (default: 2) |
| `--number` | Measurement iterations | Integer (default: 6) |
| `--repeat` | Repeat cycles | Integer (default: 6) |

Sources: [experiments/latency/main.py:12-26]()

## Optimization Strategy Implementation

**Optimization Strategy Mapping**
```mermaid
graph TB
    subgraph "IOS Native Strategies"
        A[sequential] --> A1["graph.sequential_schedule()"]
        B[greedy] --> B1["graph.greedy_schedule()"] 
        C[dp_parallel_merge] --> C1["optimize(graph, 'dp_parallel_merge')"]
        D[dp_parallel] --> D1["optimize(graph, 'dp_parallel')"]
        E[dp_merge] --> E1["optimize(graph, 'dp_merge')"]
    end
    
    subgraph "External Framework Integration"
        F[trt] --> F1["trt_runtime.graph_latency()"]
        G[tf] --> G1["tf_utils.graph_latency()"]
        H[tf_xla] --> H1["tf_utils.graph_latency(xla=True)"]
        I[tvm_cudnn] --> I1["tvm_utils.graph_latency_local(target='cuda -libs=cudnn')"]
        J[tvm_tune] --> J1["tvm_utils.graph_latency_local(target='cuda', tune=True)"]
        K[taso] --> K1["taso_utils.graph_latency(optimize=True)"]
        L[taso_seq] --> L1["taso_utils.graph_latency(optimize=False)"]
    end
    
    C1 --> M[IOSCostModel]
    D1 --> M
    E1 --> M
    M --> N["get_graph_latency()"]
```

The system implements two categories of optimization strategies:

### IOS Native Strategies
- **Sequential**: Basic sequential execution with `graph.sequential_schedule()`
- **Greedy**: Heuristic scheduling with `graph.greedy_schedule()` 
- **Dynamic Programming Variants**: Call `optimize()` function with strategy parameter:
  - `dp_parallel_merge`: Both parallelization and operator merging
  - `dp_parallel`: Parallelization only
  - `dp_merge`: Operator merging only

### External Framework Integration
- **TensorRT**: NVIDIA's inference optimizer via `trt_runtime.graph_latency()`
- **TensorFlow**: Native TF execution via `tf_utils.graph_latency()`
- **TensorFlow XLA**: XLA-accelerated execution
- **TVM**: Tensor compiler with cuDNN backend or auto-tuning
- **TASO**: Graph substitution optimizer with configurable budget

Sources: [experiments/latency/main.py:81-130](), [experiments/latency/main.py:131-157]()

## Model Library Integration

The benchmarking system integrates with the IOS model library through a mapping dictionary:

```python
name2model = {
    'inception_v3': inception_v3,
    'randwire': randwire_large,
    'nasnet': nasnet_large,
    'squeezenet': squeezenet
}
```

Each model is instantiated as a graph object that supports the IOS intermediate representation and can be optimized using any of the supported strategies.

Sources: [experiments/latency/main.py:34-39](), [experiments/latency/main.py:7]()

## Results Collection and Output

**Results Output Structure**
```mermaid
graph TB
    A[Experiment Execution] --> B[Performance Measurement]
    B --> C[results_dict]
    
    C --> D[latency_array]
    C --> E[optimization_time] 
    C --> F[mean_latency]
    C --> G[std_latency]
    C --> H[block_latency_array]
    
    D --> I[latency.json]
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J[experiment_output_directory]
    K[summary.txt] --> J
    L[arguments.txt] --> J
    M[graph_visualization.png] --> J
    N[block_visualizations/] --> J
```

The system generates comprehensive output for each experiment:

### Performance Metrics
- **Latency measurements**: Array of measured inference times
- **Optimization time**: Time spent finding optimal schedule
- **Statistical summaries**: Mean and standard deviation of latency
- **Block-level latency**: Per-block timing for IOS strategies

### Output Files
- `latency.json`: Complete performance data in structured format
- `summary.txt`: Human-readable performance summary using `summary_str()` function
- `arguments.txt`: Experiment configuration for reproducibility
- Graph visualizations: PNG files showing optimized computation graphs
- Block visualizations: Individual block diagrams with timing information

Sources: [experiments/latency/main.py:150-172](), [experiments/latency/main.py:42-74]()

## Batch Experiment Orchestration

The system provides shell scripts for running systematic comparisons across multiple experimental dimensions:

### Schedule Comparison Experiments
`run_expr_schedules.sh` compares all IOS scheduling strategies across multiple models:

```bash
models="inception_v3 randwire nasnet squeezenet"
opt_types="sequential greedy dp_merge dp_parallel dp_parallel_merge"
```

### Batch Size Scaling Experiments  
`run_expr_batchsize.sh` evaluates performance scaling across different batch sizes:

```bash
models="inception_v3"
opt_types="sequential trt dp_parallel_merge" 
# Tests batch sizes: 1 16 32 64 128
```

Both scripts automatically aggregate results using pattern matching on output directories and generate consolidated summaries.

Sources: [experiments/latency/run_expr_schedules.sh:1-18](), [experiments/latency/run_expr_batchsize.sh:1-18]()

## TVM Auto-Tuning Integration

The system integrates with TVM's auto-tuning capabilities through pre-generated schedule configuration files. These `.log` files contain optimized tensor operation schedules discovered through search:

- Schedule configurations stored in `experiments/latency/tvm_schedule_configs/`
- Format: JSON entries with tensor operation parameters and performance results
- Used by `tvm_tune` optimization type for fair comparison with hand-tuned schedules

The auto-tuning results provide a strong baseline for comparing IOS scheduling against state-of-the-art tensor compiler optimizations.

Sources: [experiments/latency/tvm_schedule_configs/nasnet_large_None_1.log:1-52](), [experiments/latency/tvm_schedule_configs/inception_v3_None_1.log:1-44]()

---

# Page: Utilization Analysis

# Utilization Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/utilization/draw_curve.py](experiments/utilization/draw_curve.py)
- [experiments/utilization/main.py](experiments/utilization/main.py)
- [experiments/utilization/run_expr_utilization.sh](experiments/utilization/run_expr_utilization.sh)

</details>



## Purpose and Scope

The Utilization Analysis system provides GPU resource utilization profiling capabilities to evaluate the effectiveness of IOS's inter-operator scheduling approach. This system measures and compares GPU hardware utilization metrics between sequential execution and IOS's parallel execution strategies, offering insights beyond simple latency measurements.

For basic latency benchmarking, see [Latency Benchmarking](#6.1). For comparing against external frameworks, see [Framework Comparisons](#6.3).

## System Overview

The utilization analysis framework consists of three main components that work together to profile GPU resource usage during neural network execution:

```mermaid
flowchart TD
    A[main.py] --> B["IOSCostModel"]
    A --> C["model_a()"]
    A --> D["Sequential Schedule"]
    A --> E["IOS Schedule"]
    
    F[run_expr_utilization.sh] --> A
    F --> G["sudo execution"]
    F --> H[draw_curve.py]
    
    B --> I["GPU Profiling"]
    I --> J["CUPTI Events"]
    J --> K["active_warps_pm"]
    J --> L["l2_cache_misses"]
    
    I --> M["Log Files"]
    M --> N["seq_0.txt"]
    M --> O["ios_0.txt"]
    
    H --> N
    H --> O
    H --> P["Utilization Plots"]
    P --> Q["ActiveWarps.png"]
```

**Utilization Analysis Workflow**

Sources: [experiments/utilization/main.py:1-72](), [experiments/utilization/draw_curve.py:1-71](), [experiments/utilization/run_expr_utilization.sh:1-4]()

## Profiling Infrastructure

### GPU Event Monitoring

The system monitors specific GPU hardware events to assess utilization efficiency:

| Event Name | Index | Purpose |
|------------|-------|---------|
| `active_warps_pm` | 0 | Measures active GPU warps over time |
| `l2_subp0_read_sector_misses` | 1 | L2 cache miss rate for subpartition 0 |
| `l2_subp0_total_read_sector_queries` | 2 | Total L2 queries for subpartition 0 |
| `l2_subp1_read_sector_misses` | 3 | L2 cache miss rate for subpartition 1 |
| `l2_subp1_total_read_sector_queries` | 4 | Total L2 queries for subpartition 1 |

The profiling system uses a magic number encoding where `warmup = 10000 + event_index` to enable specific CUPTI event collection [experiments/utilization/main.py:39]().

### Model Architecture for Testing

The utilization experiments use a synthetic model `model_a()` designed to highlight scheduling differences:

```mermaid
graph TD
    A["placeholder(ch, r, r)"] --> B["conv2d_1(ch)"]
    A --> C["conv2d_2(ch*2)"]
    A --> D["conv2d_3(ch)"]
    
    B --> E["conv2d_4(ch*2)"]
    
    E --> F["identity([v1,v2,v3])"]
    C --> F
    D --> F
    
    G["Sequential Schedule"] --> H["[[1]] -> [[4]] -> [[3]] -> [[2]] -> [[5]]"]
    I["IOS Schedule"] --> J["[[1,2]] -> [[3,4]] -> [[5]]"]
```

**Test Model Structure and Scheduling Strategies**

Sources: [experiments/utilization/main.py:7-18](), [experiments/utilization/main.py:50-58]()

## Experiment Execution Workflow

### Execution Process

The utilization analysis follows a structured workflow:

```mermaid
sequenceDiagram
    participant S as "run_expr_utilization.sh"
    participant M as "main.py"
    participant C as "IOSCostModel"
    participant G as "GPU Hardware"
    participant D as "draw_curve.py"
    
    S->>M: Execute with --ename seq --event 0
    M->>C: get_graph_latency(graph_seq, ...)
    C->>G: Profile with CUPTI events
    G->>C: Return utilization metrics
    C->>M: Profiling data with timestamps
    M->>S: Output to seq_0.txt
    
    S->>M: Execute with --ename ios --event 0  
    M->>C: get_graph_latency(graph_ios, ...)
    C->>G: Profile with CUPTI events
    G->>C: Return utilization metrics
    C->>M: Profiling data with timestamps
    M->>S: Output to ios_0.txt
    
    S->>D: draw_curve.py --seq_log_file seq_0.txt --ios_log_file ios_0.txt
    D->>D: Parse log files and compute running averages
    D->>S: Generate ActiveWarps.png
```

**Utilization Profiling Execution Sequence**

### Runtime Configuration

The profiling system uses specific parameters optimized for utilization analysis:

- **batch_size**: 1 [experiments/utilization/main.py:38]()
- **warmup**: 10000 + event_index (enables profiling) [experiments/utilization/main.py:39]()
- **number**: 1500 measurement iterations [experiments/utilization/main.py:40]()
- **repeat**: 1 repetition [experiments/utilization/main.py:41]()

Sources: [experiments/utilization/main.py:33-66](), [experiments/utilization/run_expr_utilization.sh:1-4]()

## Data Visualization and Analysis

### Log File Processing

The `draw_curve.py` script processes raw profiling logs into visualization-ready data:

```mermaid
flowchart LR
    A["Raw Log Files"] --> B["read_log()"]
    B --> C["Parse warps and timestamps"]
    C --> D["Compute delta warps"]
    D --> E["running_mean(dwarps, k)"]
    E --> F["Truncate data"]
    F --> G["Plot comparison"]
    
    H["seq_0.txt"] --> B
    I["ios_0.txt"] --> B
    
    G --> J["ActiveWarps.png"]
```

**Data Processing Pipeline**

### Running Average Calculation

The system applies running average smoothing to reduce noise in utilization measurements [experiments/utilization/draw_curve.py:12-16]():

```mermaid
graph TD
    A["Raw Delta Warps"] --> B["running_mean(x, k)"]
    B --> C["Smoothed Data Points"]
    
    D["k=2 (default)"] --> B
    E["Configurable via --running_mean_k"] --> D
```

**Running Average Processing**

### Output Visualization

The visualization system generates comparative plots showing utilization differences:

- **X-axis**: Time stamps during execution
- **Y-axis**: Active warps per timestamp (delta values)
- **Data series**: Sequential vs IOS execution
- **Output format**: PNG files with readable event names

Sources: [experiments/utilization/draw_curve.py:19-66]()

## Interpreting Results

### Utilization Metrics

The primary metric `active_warps_pm` measures GPU compute utilization by tracking active warps over time. Higher utilization indicates better GPU resource usage.

### Scheduling Efficiency Analysis

The comparison between sequential and IOS schedules reveals:

- **Sequential**: Operations execute one after another, potentially underutilizing GPU resources
- **IOS**: Parallel execution of compatible operations maximizes resource utilization

### Event Name Mapping

The system provides readable names for technical GPU events:

| Technical Name | Readable Name |
|---------------|---------------|
| `active_warps_pm` | `ActiveWarps` |

This mapping improves chart readability and user comprehension [experiments/utilization/draw_curve.py:38-40]().

Sources: [experiments/utilization/main.py:24-30](), [experiments/utilization/draw_curve.py:38-66]()

---

# Page: Framework Comparisons

# Framework Comparisons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/tests/graph_dp_summary/graph_dp_summary.py](experiments/tests/graph_dp_summary/graph_dp_summary.py)
- [experiments/tests/large_graph/main.py](experiments/tests/large_graph/main.py)
- [experiments/tests/taso_inceptionv3_bs/main.py](experiments/tests/taso_inceptionv3_bs/main.py)
- [experiments/tests/tvm_cudnn/main.py](experiments/tests/tvm_cudnn/main.py)

</details>



This document describes the experimental infrastructure for comparing IOS performance against other deep learning frameworks including TVM, TASO, and TensorRT. The framework comparison system enables systematic evaluation of scheduling strategies and runtime optimizations across different execution backends.

For general latency benchmarking methodologies, see [Latency Benchmarking](#6.1). For GPU utilization analysis, see [Utilization Analysis](#6.2).

## Purpose and Scope

The framework comparison system provides standardized interfaces for evaluating IOS against established deep learning frameworks. The primary goals are:

- **Performance Benchmarking**: Compare execution latency across different optimization strategies
- **Validation**: Verify that IOS optimizations provide measurable improvements over baseline approaches  
- **Integration Testing**: Ensure compatibility between IOS IR and external framework representations
- **Research Evaluation**: Support systematic comparison of inter-operator scheduling against traditional approaches

## Supported Frameworks

The comparison system integrates with multiple external frameworks through dedicated utility modules:

| Framework | Integration Module | Purpose |
|-----------|-------------------|---------|
| **TVM** | `ios.tvm_utils` | Auto-scheduling and kernel optimization comparison |
| **TASO** | `ios.taso_utils` | Graph-level optimization comparison |
| **TensorRT** | `ios.contrib.trt_runtime` | NVIDIA-optimized inference comparison |
| **Native IOS** | `ios.contrib.ios_runtime` | Inter-operator parallel scheduling |

### Framework Integration Architecture

```mermaid
graph TB
    subgraph "IOS Graph Definition"
        A["ios.Graph"] --> B["Model Definition<br/>(ResNet, RandWire, etc.)"]
        B --> C["IOS IR Format<br/>(Blocks, Nodes, Values)"]
    end
    
    subgraph "Framework Translation Layer"
        C --> D["ios.tvm_utils.graph_latency_local()"]
        C --> E["ios.taso_utils.graph_latency()"] 
        C --> F["ios.contrib.trt_runtime.graph_latency()"]
        C --> G["ios.contrib.ios_runtime.graph_latency()"]
    end
    
    subgraph "External Frameworks"
        D --> H["TVM Relay IR<br/>Auto-tuning"]
        E --> I["TASO Graph<br/>Substitution Rules"]
        F --> J["TensorRT Network<br/>Layer Fusion"]
        G --> K["IOS Runtime<br/>Inter-op Parallelism"]
    end
    
    subgraph "Performance Measurement"
        H --> L["Execution Latency"]
        I --> L
        J --> L  
        K --> L
        L --> M["Comparative Analysis"]
    end
```

Sources: [experiments/tests/tvm_cudnn/main.py:1-42](), [experiments/tests/taso_inceptionv3_bs/main.py:1-144]()

## Comparison Methodology

### Latency Measurement Protocol

The framework comparison system uses standardized measurement parameters to ensure fair comparisons:

```python
# Standard measurement configuration
batch_size = 16
number = 1      # Number of executions per measurement
repeat = 15     # Number of measurement repetitions
warmup = 1      # Warmup iterations before measurement
```

Each framework implements this protocol through its respective utility module:

### TVM Integration

TVM comparisons use auto-scheduling with cuDNN backends:

```python
ios.tvm_utils.graph_latency_local(
    graph, 
    batch_size=16, 
    number=1, 
    repeat=15, 
    target='cuda --libs=cudnn'
)
```

Sources: [experiments/tests/tvm_cudnn/main.py:37]()

### TASO Integration

TASO comparisons support both optimized and unoptimized execution:

```python
ios.taso_utils.graph_latency(
    graph, 
    batchsize=16, 
    warmup=1, 
    number=1, 
    repeat=15, 
    optimize=False,  # Can be toggled for optimization comparison
    budget=-1
)
```

Sources: [experiments/tests/tvm_cudnn/main.py:38]()

### Native TASO Usage

For direct TASO framework testing, models are defined using TASO's native API:

```python
graph = inception_v3(batch_size=128)
opt_graph = taso.optimize(graph, alpha=1.0, budget=100)

baseline_time = graph.run_time()
optimized_time = opt_graph.run_time()
```

Sources: [experiments/tests/taso_inceptionv3_bs/main.py:138-142]()

## Experimental Framework Integration

### Model Definition and Translation

The comparison system requires models to be defined once in IOS IR format and then translated to each target framework:

```mermaid
graph LR
    subgraph "IOS Model Definition"
        A["inception_v3()"] --> B["ios.Graph<br/>Blocks and Nodes"]
        C["randwire_xlarge()"] --> B
        D["Custom Models"] --> B
    end
    
    subgraph "Framework Translation"
        B --> E["TVM Translation<br/>Relay IR"]
        B --> F["TASO Translation<br/>Native Graph"]
        B --> G["TensorRT Translation<br/>Network Definition"]
        B --> H["IOS Native<br/>Runtime Graph"]
    end
    
    subgraph "Performance Comparison"
        E --> I["TVM Latency"]
        F --> J["TASO Latency"]
        G --> K["TensorRT Latency"]
        H --> L["IOS Latency"]
        
        I --> M["Comparative Results"]
        J --> M
        K --> M
        L --> M
    end
```

Sources: [experiments/tests/tvm_cudnn/main.py:33-34](), [experiments/tests/large_graph/main.py:6-11]()

### Sample Network Testing

The framework supports testing with both predefined models and custom network architectures:

```python
def sample_network():
    v = ios.placeholder(output_shape=(375, 15, 15))
    block = ios.Block(enter_node=v.node)
    v1 = ios.conv2d(block, inputs=[[v]], out_channels=375, kernel=(3, 3), stride=(1, 1), padding=(1, 1), act='relu')
    v2 = ios.conv2d(block, inputs=[[v]], out_channels=750, kernel=(3, 3), stride=(1, 1), padding=(1, 1), act='relu')
    v3 = ios.conv2d(block, inputs=[[v]], out_channels=375, kernel=(3, 3), stride=(1, 1), padding=(1, 1), act='relu')
    v1 = ios.conv2d(block, inputs=[[v1]], out_channels=750, kernel=(3, 3), stride=(1, 1), padding=(1, 1), act='relu')
    out = ios.identity(block, inputs=[[v1], [v2], [v3]], is_exit=True)  # concat v1, v2, and v3
    graph = ios.Graph(name="demo", input=v.node, blocks=[block])
    graph.init_weights()
    return graph
```

Sources: [experiments/tests/tvm_cudnn/main.py:8-18]()

## Performance Analysis Workflow

### Comparison Execution Pipeline

```mermaid
flowchart TD
    subgraph "Model Preparation"
        A["Load IOS Model<br/>(inception_v3, randwire, etc.)"] --> B["Initialize Weights<br/>graph.init_weights()"]
        B --> C["Set Sequential Schedule<br/>graph.sequential_schedule()"]
    end
    
    subgraph "Framework Execution"
        C --> D["IOS Native Runtime<br/>ios_runtime.graph_latency()"]
        C --> E["TVM Execution<br/>tvm_utils.graph_latency_local()"]
        C --> F["TASO Execution<br/>taso_utils.graph_latency()"]
        C --> G["TensorRT Execution<br/>trt_runtime.graph_latency()"]
    end
    
    subgraph "Result Collection"
        D --> H["Collect Latency<br/>Measurements"]
        E --> H
        F --> H
        G --> H
        
        H --> I["Statistical Analysis<br/>(mean, std dev)"]
        I --> J["Performance Comparison<br/>Speedup Calculation"]
    end
```

Sources: [experiments/tests/large_graph/main.py:6-16](), [experiments/tests/tvm_cudnn/main.py:35-38]()

### Optimization Comparison

The system supports comparing both baseline sequential execution and optimized schedules:

```python
# Sequential baseline
graph.sequential_schedule()
sequential_latency = ios.ios_runtime.graph_latency(graph, batch_size=1, repeat=6)

# IOS optimized schedule
optimized_graph = ios.optimize(graph, batch_size=1, verbose=True)
optimized_latency = ios.ios_runtime.graph_latency(optimized_graph, batch_size=1, repeat=6)

print(f' Sequential schedule: {np.mean(sequential_latency):.3f} ms')
print(f'  Optimized schedule: {np.mean(optimized_latency):.3f} ms')
```

Sources: [experiments/tests/large_graph/main.py:7-15]()

## Framework-Specific Considerations

### TVM Integration

- **Target Configuration**: Uses `'cuda --libs=cudnn'` for GPU execution with cuDNN support
- **Auto-scheduling**: Leverages TVM's auto-tuning capabilities for kernel optimization
- **Relay IR**: Automatic translation from IOS IR to TVM Relay intermediate representation

### TASO Integration

- **Graph Optimization**: Supports both optimized (`optimize=True`) and baseline (`optimize=False`) execution
- **Budget Control**: Configurable optimization budget for controlling search time
- **Native Model Definition**: Supports direct TASO model definition for validation

### TensorRT Integration  

- **Layer Fusion**: Automatic kernel fusion and optimization for NVIDIA GPUs
- **Precision Control**: Support for FP32, FP16, and INT8 precision modes
- **Runtime Optimization**: Just-in-time compilation and optimization

Sources: [experiments/tests/tvm_cudnn/main.py:1-42](), [experiments/tests/taso_inceptionv3_bs/main.py:1-144]()

---

# Page: Performance Analysis

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/frameworks_comparison.png](figures/frameworks_comparison.png)
- [figures/large_batchsize.png](figures/large_batchsize.png)
- [figures/schedules.png](figures/schedules.png)
- [figures/utilization.png](figures/utilization.png)

</details>



This document covers the comprehensive performance analysis framework in IOS, including experimental methodologies, benchmarking infrastructure, and key performance insights. For information about the optimization algorithms that drive performance improvements, see [Optimization Engine](#3.3). For details about hardware profiling tools, see [Hardware Profiling](#8.3).

## Overview

The IOS system includes an extensive performance analysis framework designed to evaluate inter-operator scheduling effectiveness across different models, hardware configurations, and execution strategies. The analysis encompasses latency measurements, GPU utilization profiling, and comprehensive comparisons with state-of-the-art frameworks including TensorRT, TVM, TASO, and TensorFlow.

The performance analysis demonstrates that IOS consistently outperforms existing frameworks by 1.1 to 1.5x on modern CNN benchmarks, with particularly significant improvements at small batch sizes where traditional frameworks fail to fully utilize available GPU parallelism.

## Experimental Framework Architecture

The experimental infrastructure is organized into specialized modules for different types of performance analysis:

```mermaid
flowchart TD
    A[experiments/] --> B["latency/"]
    A --> C["utilization/"]
    A --> D["specialization/"]
    
    B --> E["main.py<br/>Primary benchmark runner"]
    B --> F["run_expr_schedules.sh<br/>Schedule comparison"]
    B --> G["run_expr_frameworks.sh<br/>Framework comparison"]
    B --> H["run_expr_batchsize.sh<br/>Batch size analysis"]
    
    C --> I["run_expr_utilization.sh<br/>GPU utilization profiling"]
    C --> J["active_warps.png<br/>Utilization visualization"]
    
    D --> K["run_expr_spec_batchsize.sh<br/>Batch size specialization"]
    D --> L["run_expr_spec_device.sh<br/>Device specialization"]
    D --> M["schedules/<br/>Pre-computed schedules"]
    
    E --> N["ios.optimize()<br/>Schedule optimization"]
    E --> O["ios.ios_runtime.graph_latency()<br/>Latency measurement"]
    E --> P["ios.trt_runtime.graph_latency()<br/>TensorRT comparison"]
    
    I --> Q["CUPTI Profiling<br/>Active warps tracking"]
    Q --> R["profile.cu<br/>GPU profiling implementation"]
```

Sources: [README.md:169-607](), [experiments/latency/main.py](), [src/profile.cu]()

## Performance Measurement Infrastructure

The system provides multiple measurement modalities through different runtime interfaces:

```mermaid
graph LR
    A["Performance<br/>Measurement"] --> B["ios_runtime.graph_latency()"]
    A --> C["trt_runtime.graph_latency()"]
    A --> D["CUPTI Profiling"]
    A --> E["TVM Integration"]
    
    B --> F["Native CUDA<br/>Execution Timing"]
    C --> G["TensorRT<br/>Baseline Comparison"]
    D --> H["GPU Utilization<br/>Active Warps"]
    E --> I["AutoTVM<br/>Kernel Optimization"]
    
    F --> J["profile.cu<br/>CUDA Events"]
    G --> K["contrib/trt_runtime.py<br/>ctypes Bridge"]
    H --> L["experiments/utilization/<br/>Visualization"]
    I --> M["contrib/tvm_utils.py<br/>TVM Integration"]
```

Sources: [README.md:122-136](), [contrib/ios_runtime.py](), [contrib/trt_runtime.py](), [src/profile.cu]()

## Key Performance Metrics

### Latency Analysis

The primary performance metric is end-to-end inference latency measured across different scheduling strategies:

| Schedule Type | Inception V3 | RandWire | NasNet | SqueezeNet |
|---------------|--------------|----------|---------|------------|
| Sequential    | 6.51 ms     | 8.49 ms  | 22.95 ms| 0.86 ms    |
| Greedy        | 4.62 ms     | 6.27 ms  | 16.78 ms| 0.98 ms    |
| IOS-Merge     | 5.39 ms     | 8.54 ms  | 22.94 ms| 0.74 ms    |
| IOS-Parallel  | 4.11 ms     | 6.02 ms  | 16.04 ms| 0.82 ms    |
| IOS-Both      | 4.03 ms     | 6.02 ms  | 16.04 ms| 0.73 ms    |

The `IOS-Both` strategy combining both parallel execution and operator merging achieves the best performance across all tested models, with geometric mean speedup of 1.4x over sequential execution.

Sources: [README.md:321-327]()

### Framework Comparison Results

IOS demonstrates consistent advantages over state-of-the-art frameworks:

| Framework      | Inception V3 | RandWire | NasNet  | SqueezeNet |
|----------------|--------------|----------|---------|------------|
| TensorFlow     | 7.95 ms     | 12.06 ms | 24.73 ms| 2.63 ms    |
| TensorFlow-XLA | 9.95 ms     | 16.61 ms | 34.66 ms| 4.08 ms    |
| TASO           | 5.70 ms     | 8.42 ms  | 21.29 ms| 0.82 ms    |
| TVM-cuDNN      | 4.88 ms     | 6.86 ms  | 26.87 ms| 0.90 ms    |
| TensorRT       | 5.21 ms     | 8.33 ms  | 24.66 ms| 0.80 ms    |
| **IOS**        | **4.03 ms** | **6.02 ms**| **16.04 ms**| **0.73 ms** |

IOS achieves geometric mean speedup of 2.16x over TensorFlow and 1.32x over TensorRT, with particularly strong improvements on complex architectures like NasNet.

Sources: [README.md:371-377]()

## GPU Utilization Analysis

### Active Warps Profiling

The system includes CUPTI-based profiling to measure GPU utilization through active warps tracking:

```mermaid
sequenceDiagram
    participant E as "Experiment Runner"
    participant P as "profile.cu"
    participant C as "CUPTI API"
    participant G as "GPU Hardware"
    
    E->>P: "Initialize profiling"
    P->>C: "cuptiActivityEnable()"
    C->>G: "Start activity tracking"
    
    E->>P: "Execute schedule"
    loop "During execution"
        G->>C: "Active warp events"
        C->>P: "Collect metrics"
    end
    
    P->>E: "Return utilization data"
    E->>E: "Generate visualization"
```

The utilization analysis reveals that IOS achieves significantly higher GPU utilization compared to sequential scheduling, with sustained higher active warp counts throughout execution.

Sources: [README.md:408-433](), [src/profile.cu](), [experiments/utilization/run_expr_utilization.sh]()

### Utilization Visualization Results

The active warps profiling demonstrates IOS's superior hardware utilization:

- **Sequential scheduling**: Lower peak utilization with significant idle periods
- **IOS scheduling**: Sustained higher utilization through parallel operator execution
- **Measurement interval**: ~2.1 ms between timestamps on average
- **Hardware metric**: Active warps representing actually executed instructions (1 warp = 32 instructions)

Sources: [README.md:415-419](), [figures/utilization.png]()

## Specialization Analysis

### Batch Size Specialization

IOS supports hardware-specific and batch-size-specific optimization, with schedules specialized for target configurations achieving optimal performance:

```mermaid
graph TD
    A["Schedule<br/>Specialization"] --> B["Batch Size<br/>Optimization"]
    A --> C["Device<br/>Optimization"]
    
    B --> D["BS=1<br/>4.04 ms"]
    B --> E["BS=32<br/>27.62 ms"]
    B --> F["BS=128<br/>102.96 ms"]
    
    C --> G["V100<br/>4.02 ms"]
    C --> H["K80<br/>13.93 ms"]
    
    D --> I["schedules/<br/>Precomputed"]
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J["experiments/specialization/<br/>Validation"]
```

Specialized schedules show 28% improvement when optimized for batch size 1 versus generic schedules, and 8% improvement when optimized for batch size 32.

Sources: [README.md:435-505]()

## Search Time Optimization

### Schedule Pruning Analysis

The system includes schedule pruning strategies to balance optimization time with solution quality:

```mermaid
graph LR
    A["Schedule Pruning<br/>Parameters"] --> B["r = recursion depth"]
    A --> C["s = search width"]
    
    B --> D["r=1: 5-17 sec"]
    B --> E["r=2: 17-360 sec"]
    B --> F["r=3: 29-641 sec"]
    
    C --> G["s=3: Lower cost"]
    C --> H["s=8: Higher quality"]
    
    D --> I["Trade-off Analysis<br/>Time vs Quality"]
    E --> I
    F --> I
    G --> I
    H --> I
```

The analysis shows diminishing returns beyond r=2, s=8 parameters, with optimization costs ranging from seconds to hours depending on model complexity and search parameters.

Sources: [README.md:507-537]()

## Batch Size Scaling Analysis

### Throughput Across Batch Sizes

IOS demonstrates consistent improvements across different batch sizes, particularly excelling at smaller batch sizes where traditional frameworks struggle:

The throughput analysis for Inception V3 across batch sizes 1, 16, 32, 64, and 128 shows:

- **Batch Size 1**: IOS achieves 22% improvement over TensorRT
- **Batch Size 16**: 18% improvement over TensorRT  
- **Batch Size 32**: 11% improvement over TensorRT
- **Batch Size 64**: 9% improvement over TensorRT
- **Batch Size 128**: 4% improvement over TensorRT

The diminishing relative advantage at larger batch sizes reflects increased GPU utilization from larger batch processing, reducing the impact of inter-operator parallelism optimizations.

Sources: [README.md:539-572](), [figures/large_batchsize.png]()

## Orthogonal Optimization Comparison

### Intra vs Inter-Operator Parallelism

The system includes analysis comparing inter-operator parallelism (IOS) with intra-operator parallelism (AutoTVM):

```mermaid
flowchart TD
    A["Parallelism<br/>Strategies"] --> B["Inter-Operator<br/>(IOS)"]
    A --> C["Intra-Operator<br/>(AutoTVM)"]
    
    B --> D["Schedule multiple<br/>operators in parallel"]
    B --> E["Dynamic programming<br/>optimization"]
    B --> F["Minutes to hours<br/>optimization time"]
    
    C --> G["Optimize individual<br/>kernel performance"]
    C --> H["Auto-tuning<br/>search space"]
    C --> I["Hours to days<br/>optimization time"]
    
    D --> J["Complementary<br/>Approaches"]
    G --> J
    
    J --> K["Combined optimization<br/>potential"]
```

AutoTVM optimization times are two orders of magnitude higher than IOS (26 hours vs minutes), while providing orthogonal benefits that could be combined for further performance improvements.

Sources: [README.md:574-606]()

## Performance Analysis Tools Integration

The experimental framework integrates multiple external tools for comprehensive analysis:

- **TensorRT Integration**: `contrib/trt_runtime.py` provides baseline comparisons
- **TVM Integration**: `contrib/tvm_utils.py` enables AutoTVM analysis  
- **TASO Integration**: External framework comparison capabilities
- **CUPTI Profiling**: Hardware utilization measurement through `profile.cu`
- **Visualization Tools**: Automated plot generation for results analysis

Sources: [contrib/trt_runtime.py](), [contrib/tvm_utils.py](), [src/profile.cu]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/models/common.py](python/ios/models/common.py)
- [python/ios/optimizer.py](python/ios/optimizer.py)

</details>



This document covers advanced usage patterns, internal system mechanisms, and extension points for power users and developers working with the IOS (Inter-Operator Scheduler) system. Topics include understanding the dynamic programming optimization algorithm, developing custom cost models, advanced graph construction patterns, and performance debugging techniques.

For basic usage and getting started with IOS, see [Getting Started](#2). For information about the core runtime system implementation, see [Core Architecture](#3).

## Understanding the Optimization Algorithm

The IOS optimization engine uses dynamic programming to find optimal execution schedules by exploring the space of valid operator groupings and execution strategies. The core algorithm is implemented in the `optimize()` function and supporting dynamic programming routines.

### Dynamic Programming State Representation

The optimizer represents computation states using bitsets where each bit corresponds to an operator in the current block. The state space is explored systematically using memoized dynamic programming.

```mermaid
graph TD
    subgraph "State Representation"
        A[s_binary_state] --> B["state2iset()"]
        B --> C["Set of Operator Indices"]
        C --> D["state2nset()"]
        D --> E["Set of Node Objects"]
    end
    
    subgraph "Dynamic Programming Core"
        F["dop(s, ...)"] --> G{"s == 0?"}
        G -->|Yes| H["Return 0.0"]
        G -->|No| I{"s in dp?"}
        I -->|Yes| J["Return dp[s]"]
        I -->|No| K["Explore Transitions"]
        K --> L["ending_iterator()"]
        K --> M["check_merge()"] 
        L --> N["Parallel Execution"]
        M --> O["Operator Merge"]
        N --> P["latency()"]
        O --> P
        P --> Q["Update dp[s], ep[s]"]
    end
    
    subgraph "Schedule Construction"
        R["get_stage_list()"] --> S["Extract Optimal Path"]
        S --> T["construct()"]
        T --> U["Build Optimized Graph"]
    end
    
    Q --> R
```

**Dynamic Programming State Management**

Sources: [python/ios/optimizer.py:513-594]()

The `dop()` function implements the core dynamic programming recursion. Each state `s` represents a subset of operators that need to be scheduled, encoded as a bitset. The function explores two types of transitions:

1. **Merge transitions** - combining compatible operators into fused kernels
2. **Parallel transitions** - executing independent operator groups concurrently

### Optimization Strategies and Parameters

The optimizer supports multiple scheduling strategies controlled by the `opt_type` parameter:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `dp_parallel_merge` | Both parallel execution and operator merging | General optimization (default) |
| `dp_parallel` | Only parallel execution | Memory-constrained scenarios |
| `dp_merge` | Only operator merging | Single-stream execution |
| `sequential` | No optimization | Baseline comparison |

**Key Optimization Parameters:**

```mermaid
graph LR
    subgraph "Search Space Control"
        A["max_num_groups"] --> B["Parallel Group Limit"]
        C["max_group_size"] --> D["Operators per Group"]
        E["max_part_size"] --> F["Block Partitioning"]
    end
    
    subgraph "Cost Model Integration"
        G["cost_model"] --> H["IOSCostModel"]
        G --> I["RandomCostModel"]
        G --> J["Custom CostModel"]
    end
    
    subgraph "Measurement Parameters"
        K["warmup"] --> L["Profiling Setup"]
        M["number"] --> L
        N["repeat"] --> L
        L --> O["Stage Latency"]
    end
```

Sources: [python/ios/optimizer.py:37-98](), [python/ios/optimizer.py:456-511]()

## Advanced Graph Construction Patterns

The IOS IR system provides flexible primitives for constructing complex computation graphs through the utilities in `common.py`.

### Compound Operator Construction

Advanced models often require compound operators that combine multiple primitive operations. The system provides several pre-built compound operators and utilities for creating custom ones.

```mermaid
graph TB
    subgraph "Primitive Operators"
        A["conv2d()"] --> B["Conv Node"]
        C["pool2d()"] --> D["Pool Node"] 
        E["relu()"] --> F["Relu Node"]
        G["identity()"] --> H["Identity Node"]
    end
    
    subgraph "Compound Operators"
        I["sep_conv()"] --> J["DepthwiseConv + PointwiseConv"]
        K["relu_conv()"] --> L["Relu + Conv"]
        M["relu_sep_conv()"] --> N["Relu + SeparableConv"]
        O["sequential()"] --> P["Custom Node Sequence"]
    end
    
    subgraph "Advanced Patterns"
        Q["get_parts()"] --> R["Block Partitioning"]
        S["Value Concatenation"] --> T["Multi-input Operators"]
        U["Residual Connections"] --> V["Skip Connection Patterns"]
    end
    
    J --> P
    L --> P
    N --> P
    P --> W["Block Construction"]
    R --> W
    T --> W
    V --> W
```

**Sequential Operator Construction Pattern:**

Sources: [python/ios/models/common.py:327-363](), [python/ios/models/common.py:365-403]()

The `sequential()` function creates compound operators by chaining multiple primitive operators together. This pattern is used extensively in separable convolutions and other compound operations:

- `sep_conv()` - Creates depthwise + pointwise convolution pairs
- `relu_sep_conv()` - Adds activation before separable convolution  
- `relu_conv()` - Combines activation with standard convolution

### Block Partitioning for Large Graphs

For computation graphs with many operators, the `get_parts()` utility enables controlled partitioning of blocks to manage optimization complexity.

```mermaid
graph LR
    subgraph "Large Block Problem"
        A["Block with N Operators"] --> B{"N > max_part_size?"}
        B -->|Yes| C["Automatic Partitioning"]
        B -->|No| D["Single Part"]
    end
    
    subgraph "Manual Partitioning"
        E["split_vars"] --> F["get_parts()"]
        F --> G["Custom Part Boundaries"]
        G --> H["Guided Optimization"]
    end
    
    subgraph "Optimization Impact"
        I["State Space Size"] --> J["2^N complexity"]
        K["Partitioned Blocks"] --> L["2^(N/k) per part"]
        L --> M["Manageable Complexity"]
    end
    
    C --> K
    G --> K
    J --> N["Exponential Blowup"]
    M --> O["Tractable Optimization"]
```

Sources: [python/ios/models/common.py:486-517](), [python/ios/optimizer.py:132-138]()

## Custom Cost Model Development

The optimization quality depends heavily on accurate cost models that predict the execution time of operator groups. The system provides extensible cost model interfaces for custom hardware or execution strategies.

### Cost Model Architecture

```mermaid
graph TB
    subgraph "CostModel Interface"
        A["CostModel"] --> B["get_stage_latency()"]
        B --> C["stage_seqs: List[List[Node]]"]
        B --> D["batch_size: int"]
        B --> E["measurement_params"]
    end
    
    subgraph "Built-in Models"
        F["IOSCostModel"] --> G["Hardware Execution"]
        G --> H["CUDA Runtime"]
        H --> I["Actual Measurements"]
        
        J["RandomCostModel"] --> K["Synthetic Costs"]
        K --> L["Testing/Debugging"]
    end
    
    subgraph "Custom Model Development"
        M["Custom CostModel"] --> N["Implement get_stage_latency()"]
        N --> O["Hardware-specific Logic"]
        N --> P["Analytical Models"]
        N --> Q["Learned Models"]
    end
    
    A --> F
    A --> J
    A --> M
```

**Cost Model Integration Points:**

Sources: [python/ios/optimizer.py:297-341]()

The `latency()` function shows how cost models are integrated into the optimization process:

1. **Merge Cost Evaluation** - For operator fusion candidates
2. **Parallel Cost Evaluation** - For concurrent execution groups  
3. **Stage Latency Caching** - Results cached in `merge_latency` and `parallel_latency` dictionaries

### Implementing Custom Cost Models

Custom cost models should inherit from the base `CostModel` class and implement the `get_stage_latency()` method. The method receives:

- `stage_seqs` - List of operator sequences to execute
- `batch_size` - Input batch size for measurements
- `warmup`, `number`, `repeat` - Measurement parameters

## Optimization State Space Analysis

Understanding the optimization state space is crucial for debugging performance issues and tuning optimization parameters.

### Chain Decomposition and Endings

The optimizer uses graph chain decomposition to structure the search space efficiently. This technique identifies independent execution paths that can be optimized separately.

```mermaid
graph TB
    subgraph "Graph Analysis"
        A["build_graph()"] --> B["Operator Dependency Graph"]
        B --> C["topological_order()"]
        B --> D["graph_transitive_closure()"]
        C --> E["Valid Execution Orders"]
        D --> F["Dependency Relationships"]
    end
    
    subgraph "Chain Decomposition" 
        G["graph_chain_decomposition()"] --> H["longest_chain()"]
        H --> I["Extract Critical Path"]
        I --> J["Remove Chain Operators"]
        J --> K["Repeat Until Empty"]
        K --> L["List of Chains"]
    end
    
    subgraph "Ending Generation"
        M["ending_iterator()"] --> N["Valid Operator Groups"]
        N --> O["Parallel Execution Candidates"]
        L --> M
        F --> M
    end
    
    B --> G
    E --> O
```

**Chain Decomposition Algorithm:**

Sources: [python/ios/optimizer.py:435-447](), [python/ios/optimizer.py:405-422]()

The chain decomposition process:
1. `longest_chain()` finds the critical path through the dependency graph
2. Operators in the longest chain are removed from consideration
3. Process repeats until all operators are assigned to chains
4. `ending_iterator()` uses chain structure to generate valid parallel execution groups

### State Space Debugging

The optimization process can be instrumented with debugging information to understand the search space exploration:

```mermaid
graph LR
    subgraph "Debug Information Collection"
        A["debug_dp_info"] --> B["#states"]
        A --> C["#transitions"] 
        A --> D["#schedules"]
        A --> E["width"]
        A --> F["stage_latency"]
        A --> G["dp"]
    end
    
    subgraph "State Space Metrics"
        H["Total States Explored"] --> I["Optimization Complexity"]
        J["Transition Count"] --> I
        K["Schedule Candidates"] --> L["Solution Quality"]
        M["Maximum Width"] --> N["Parallelism Level"]
    end
    
    B --> H
    C --> J
    D --> K  
    E --> M
    F --> O["Performance Predictions"]
    G --> P["Optimal Subproblems"]
```

Sources: [python/ios/optimizer.py:104-115](), [python/ios/optimizer.py:159-185]()

## Performance Debugging and Profiling

Advanced users often need to diagnose optimization performance issues or understand why certain scheduling decisions were made.

### Optimization Parameter Tuning

The optimization behavior can be significantly affected by parameter choices:

```mermaid
graph TD
    subgraph "Search Space Parameters"
        A["max_num_groups"] --> B["Parallel Overhead vs Opportunity"]
        C["max_group_size"] --> D["Memory vs Parallelism Tradeoff"]  
        E["max_part_size"] --> F["Optimization Time vs Quality"]
    end
    
    subgraph "Measurement Parameters"
        G["warmup"] --> H["Stable Measurements"]
        I["number"] --> J["Statistical Accuracy"]
        K["repeat"] --> J
    end
    
    subgraph "Strategy Selection"
        L["opt_type"] --> M["Optimization Focus"]
        M --> N["dp_parallel_merge: General"]
        M --> O["dp_parallel: Memory Constrained"]  
        M --> P["dp_merge: Single Stream"]
    end
```

**Parameter Impact Analysis:**

| Parameter | Impact on Optimization | Recommended Range |
|-----------|----------------------|-------------------|
| `max_num_groups` | Controls maximum parallel streams | 4-16 for modern GPUs |
| `max_group_size` | Limits operators per parallel group | 1-5 for most workloads |
| `max_part_size` | Block subdivision for large graphs | 50-200 operators |
| `warmup` | Measurement stability | 2-5 iterations |
| `number` × `repeat` | Measurement accuracy | 36-100 total measurements |

Sources: [python/ios/optimizer.py:75-89]()

### Optimization Progress Monitoring

For large optimization problems, progress monitoring helps understand the optimization timeline:

Sources: [python/ios/optimizer.py:118-123](), [python/ios/optimizer.py:591-593]()

The optimizer provides progress tracking through:
- State exploration progress bars using `tqdm`
- State count estimation via `graph_dp_summary()`
- Real-time updates during `dop()` execution

This advanced usage information enables power users to effectively tune the IOS system for specific workloads and hardware configurations, develop custom cost models for specialized scenarios, and debug optimization performance issues.

---

# Page: Custom Model Development

# Custom Model Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/ir.py](python/ios/ir.py)
- [python/ios/models/common.py](python/ios/models/common.py)

</details>



This document provides a comprehensive guide for defining new neural network models using the IOS Intermediate Representation (IR) system. It covers the core concepts, APIs, and patterns needed to construct custom computation graphs that can be optimized and executed by the IOS runtime.

For information about pre-built model implementations, see [Model Library](#4). For details about the optimization process after model definition, see [Optimization Engine](#3.3).

## IOS IR System Overview

The IOS system uses a hierarchical computation graph representation consisting of three main levels: `Graph`, `Block`, and `Node`. Understanding this structure is essential for custom model development.

```mermaid
graph TB
    subgraph "Graph Level"
        G["Graph<br/>name: str<br/>input: Placeholder<br/>blocks: List[Block]"]
    end
    
    subgraph "Block Level" 
        B1["Block<br/>enter_node: Node<br/>exit_node: Node<br/>inner_nodes: List[Node]<br/>stages: List[List[List[str]]]"]
        B2["Block"]
        B3["Block"]
    end
    
    subgraph "Node Level"
        N1["Placeholder"]
        N2["Conv"]
        N3["Pool"] 
        N4["Identity"]
        N5["Sequential"]
        N6["Relu"]
    end
    
    subgraph "Value System"
        V1["Value<br/>node: Node<br/>begin: int<br/>end: int"]
        V2["Value"]
        V3["Value"]
    end
    
    G --> B1
    G --> B2 
    G --> B3
    B1 --> N1
    B1 --> N2
    B2 --> N3
    B2 --> N4
    B3 --> N5
    B3 --> N6
    N1 --> V1
    N2 --> V2
    N3 --> V3
```

**Core IR Components**

| Component | Purpose | Key Properties |
|-----------|---------|----------------|
| `Graph` | Top-level computation graph | Contains blocks, single input placeholder |
| `Block` | Operator grouping with DAG structure | Enter/exit nodes, execution stages |  
| `Node` | Individual operators | Type, inputs, output shape, weight parameters |
| `Value` | Tensor slice references | References node output channels [begin:end) |

Sources: [python/ios/ir.py:980-1133]()

## Model Construction Workflow

Creating a custom model follows a systematic process using the construction utilities provided in the common module.

```mermaid
flowchart TD
    A["reset_name()"] --> B["placeholder(output_shape)"]
    B --> C["Create Block objects"]
    C --> D["Add operators using<br/>conv2d(), pool2d(), etc."]
    D --> E["Set block.exit_node"]
    E --> F["Create Graph(name, input, blocks)"]
    F --> G["graph.infer_shape()"]
    G --> H["graph.init_weights()"]
    H --> I["graph.sequential_schedule()"]
    
    subgraph "Available Operators"
        J["conv2d()<br/>pool2d()<br/>relu()<br/>identity()<br/>activation()"]
        K["sequential()<br/>sep_conv()<br/>relu_conv()<br/>element()"]
    end
    
    D --> J
    D --> K
```

**Construction Functions Mapping**

| Function | Creates Node Type | Purpose |
|----------|------------------|---------|
| `placeholder()` | `Placeholder` | Graph input |
| `conv2d()` | `Conv` | Convolution with activation |
| `pool2d()` | `Pool` | Pooling operations |  
| `relu()` | `Relu` | ReLU activation |
| `identity()` | `Identity` | Identity/concatenation |
| `sequential()` | `Sequential` | Compound operator sequence |

Sources: [python/ios/models/common.py:30-517]()

## Basic Model Construction Example

Here's the fundamental pattern for building custom models:

### Step 1: Initialize Model Construction
```python
# Reset global name counter for consistent naming
reset_name()

# Create input placeholder
input_val = placeholder((3, 224, 224))  # (channels, height, width)
```

### Step 2: Create Blocks and Add Operators
```python
# Create first block
block1 = Block(enter_node=input_val.node)

# Add convolution operator
conv_out = conv2d(block1, [[input_val]], out_channels=64, 
                  kernel=(3, 3), stride=(1, 1), padding=(1, 1))

# Add pooling operator as exit node
pool_out = pool2d(block1, [[conv_out]], pool_type='max', 
                  kernel=(2, 2), stride=(2, 2), is_exit=True)
```

### Step 3: Complete Graph Construction  
```python
# Create graph with blocks
graph = Graph("CustomModel", input_val.node, [block1])

# Infer shapes and initialize weights
graph.infer_shape()
graph.init_weights()
graph.sequential_schedule()
```

Sources: [python/ios/models/common.py:30-42](), [python/ios/ir.py:999-1133]()

## Operator Input/Output System

The IOS system uses a flexible input representation that supports channel slicing and tensor operations.

```mermaid
graph TB
    subgraph "Input Structure"
        A["inputs: Sequence[Sequence[Value]]"]
        A --> B["Term 1: [Value, Value]"] 
        A --> C["Term 2: [Value]"]
        A --> D["Term N: [Value, Value, Value]"]
    end
    
    subgraph "Value Structure"
        E["Value(node, begin, end)"]
        E --> F["node: Node - source operator"]
        E --> G["begin: int - channel start"]
        E --> H["end: int - channel end"]
    end
    
    subgraph "Processing"
        I["Values in Term → Element-wise Addition"]
        J["Terms → Channel Concatenation"] 
        K["Result → Operator Input"]
    end
    
    B --> I
    C --> I  
    D --> I
    I --> J
    J --> K
    E --> I
```

**Input Processing Rules:**
1. Values within a term are element-wise added
2. Terms are concatenated along channel dimension
3. Single input term: `[[value]]`
4. Multiple terms: `[[value1, value2], [value3]]` 

Sources: [python/ios/ir.py:19-82](), [python/ios/ir.py:99-116]()

## Operator Reference

### Core Operators

**Convolution Operator**
```python
conv2d(block, inputs, out_channels, kernel=(1,1), stride=(1,1), 
       padding=(0,0), groups=1, act="relu", is_exit=False)
```

Key parameters from `Conv` class:
- `out_channels`: Output channel count
- `kernel`: Convolution kernel size tuple  
- `stride`: Stride size tuple
- `groups`: Group convolution factor
- `act`: Activation function ('relu', 'sigmoid', 'tanh', 'identity')

**Pooling Operator**
```python
pool2d(block, inputs, pool_type, kernel=(1,1), stride=(1,1), 
       padding=(0,0), is_exit=False)
```

Supported `pool_type` values:
- `'max'`: Max pooling
- `'avg'`: Average pooling  
- `'global_max'`: Global max pooling
- `'global_avg'`: Global average pooling

**Identity/Concatenation**
```python
identity(block, inputs, is_exit=False)
```

Handles tensor concatenation when multiple input terms provided.

Sources: [python/ios/ir.py:280-397](), [python/ios/ir.py:464-565](), [python/ios/models/common.py:44-148]()

### Compound Operators  

**Sequential Operator**
Creates compound operations executed in sequence:

```python
sequential(block, hint_name, nodes, is_exit=False)
```

**Separable Convolution**
Combines depth-wise and point-wise convolutions:

```python
sep_conv(block, inputs, out_channels, kernel, stride, padding, is_exit=False)
```

Implementation creates `Sequential` with two `Conv` nodes:
1. Depth-wise convolution with `groups=input_channels`
2. Point-wise convolution with `kernel=(1,1)`

Sources: [python/ios/ir.py:399-462](), [python/ios/models/common.py:327-404]()

## Advanced Model Patterns

### Multi-Branch Architectures

For models with branching paths like ResNet or Inception:

```python
# Create branches with different operations
branch1 = conv2d(block, [[input_val]], 64, kernel=(1,1))
branch2 = conv2d(block, [[input_val]], 64, kernel=(3,3), padding=(1,1)) 

# Concatenate branches using identity with multiple terms
merged = identity(block, [[branch1], [branch2]], is_exit=True)
```

### Residual Connections

Implement skip connections using element-wise addition:

```python
# Main path
main_path = conv2d(block, [[input_val]], 64, kernel=(3,3), padding=(1,1))
main_path = conv2d(block, [[main_path]], 64, kernel=(3,3), padding=(1,1), act='identity')

# Residual connection using element addition  
residual = addition(block, [[input_val, main_path]], is_exit=True)
```

### Custom Activation Patterns

Combine activations with other operations:

```python
# ReLU + Convolution compound operator
relu_conv_out = relu_conv(block, [[input_val]], 64, kernel=(3,3))

# Custom activation sequence
names = [new_name(), new_name()]
nodes = [
    Activation(names[0], names[0], [[input_val]], 'tanh', inplace=False),
    Conv(names[1], names[1], None, 64, (3,3), (1,1), (1,1), 1, 'identity')
]
custom_out = sequential(block, 'TanhConv', nodes)
```

Sources: [python/ios/models/common.py:216-284](), [python/ios/models/common.py:406-484]()

## Block Management and Scheduling

Blocks provide execution scheduling control through the `stages` mechanism:

```mermaid
graph TB
    subgraph "Block Structure"
        A["Block.enter_node"]
        B["Block.inner_nodes[]"] 
        C["Block.exit_node"]
        D["Block.stages[][][]"]
    end
    
    subgraph "Stage Hierarchy"
        E["Stage 0: [[group1], [group2]]"]
        F["Stage 1: [[group3]]"] 
        G["Stage N: [[groupN]]"]
    end
    
    subgraph "Execution Model"
        H["Stages: Sequential"]
        I["Groups in Stage: Parallel"]
        J["Nodes in Group: Sequential"]
    end
    
    A --> B
    B --> C  
    D --> E
    D --> F
    D --> G
    E --> H
    H --> I
    I --> J
```

**Scheduling Methods:**
- `block.sequential_schedule()`: All operators in sequence
- `block.greedy_schedule(max_streams)`: Parallel execution where possible

Sources: [python/ios/ir.py:867-908]()

## Shape Inference and Weight Initialization

The IOS system provides automatic shape inference and weight initialization:

### Shape Inference Process
```python
graph.infer_shape()  # Propagates shapes through all operators
```

Each operator implements `infer_shape()` method:
- Uses input shapes to compute output shapes
- Handles padding, stride, and kernel size calculations
- Updates `output_shape` property

### Weight Initialization  
```python
graph.init_weights()  # Initialize Conv operator weights randomly
```

Only `Conv` operators require weight initialization:
- Weights: Uniform distribution based on fan-in
- Bias: Uniform distribution matching weights
- Shape determined by `weight_shape` and `bias_shape` properties

Sources: [python/ios/ir.py:1048-1070](), [python/ios/ir.py:360-376]()

## Best Practices

1. **Always call `reset_name()`** before model construction to ensure consistent operator naming
2. **Use `is_exit=True`** for the final operator in each block  
3. **Call `infer_shape()`** after graph construction but before optimization
4. **Initialize weights** with `init_weights()` before execution
5. **Set execution schedule** with `sequential_schedule()` or `greedy_schedule()`
6. **Use compound operators** (`sequential`, `sep_conv`) for common patterns
7. **Leverage the input system** for complex tensor routing and concatenation

Sources: [python/ios/models/common.py:22-28](), [python/ios/ir.py:1072-1089]()

---

# Page: Extending the Optimizer

# Extending the Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/cost_model.py](python/ios/cost_model.py)
- [python/ios/optimizer.py](python/ios/optimizer.py)

</details>



This document covers how to extend and customize the IOS optimization engine, including modifying the dynamic programming algorithm, creating custom cost models, and implementing new optimization strategies. The optimizer is the core component responsible for finding optimal execution schedules using dynamic programming techniques.

For information about using the existing optimizer, see [Core Architecture](#3). For details about the Python-C++ runtime integration, see [Runtime Integration](#5).

## Optimizer Architecture Overview

The IOS optimizer consists of three main components that work together to find optimal execution schedules:

### Main Components

```mermaid
graph TB
    subgraph "Main Optimizer Interface"
        A[optimize] --> B["graph_dp_summary"]
        A --> C["Optimization Parameters"]
    end
    
    subgraph "Dynamic Programming Core"
        D[dop] --> E["State Exploration"]
        D --> F["ending_iterator"]
        D --> G["Transition Evaluation"]
    end
    
    subgraph "Cost Model Interface"
        H[CostModel] --> I[IOSCostModel]
        H --> J[RandomCostModel]
        H --> K["Custom Cost Models"]
    end
    
    subgraph "Graph Processing"
        L["build_graph"] --> M["graph_chain_decomposition"]
        L --> N["topological_order"]
        M --> O["longest_chain"]
    end
    
    subgraph "Stage Construction"
        P["latency"] --> Q["check_merge"]
        P --> R["check_parallel"]
        S["construct"] --> T["get_stage_list"]
    end
    
    A --> D
    A --> H
    D --> L
    D --> P
    D --> S
    H --> P
```

The `optimize` function in [python/ios/optimizer.py:37-194]() serves as the main entry point, coordinating between graph processing, dynamic programming optimization, and cost model evaluation.

**Sources:** [python/ios/optimizer.py:37-194]()

### Optimization Types and Strategies

The optimizer supports three main strategies controlled by the `opt_type` parameter:

| Strategy | Description | Merging | Parallel Execution |
|----------|-------------|---------|-------------------|
| `dp_parallel_merge` | Both strategies enabled | ✓ | ✓ |
| `dp_parallel` | Only parallel execution | ✗ | ✓ |
| `dp_merge` | Only operator merging | ✓ | ✗ |

```mermaid
graph LR
    subgraph "Optimization Strategy Selection"
        A["opt_type Parameter"] --> B{"Strategy Type"}
        B -->|"dp_parallel_merge"| C["Both Strategies"]
        B -->|"dp_parallel"| D["Parallel Only"]
        B -->|"dp_merge"| E["Merge Only"]
    end
    
    subgraph "Strategy Implementation"
        C --> F["check_merge + check_parallel"]
        D --> G["check_parallel"]
        E --> H["check_merge"]
    end
    
    subgraph "Core Functions"
        F --> I["Lines 538-553 + 574-589"]
        G --> J["Lines 574-589"]
        H --> K["Lines 538-553"]
    end
```

**Sources:** [python/ios/optimizer.py:58-63](), [python/ios/optimizer.py:538-589]()

## Cost Model Extension

### Cost Model Interface

The `CostModel` base class defines the interface for measuring execution latencies:

```mermaid
graph TB
    subgraph "CostModel Base Class"
        A[CostModel] --> B["get_stage_latency"]
        A --> C["get_block_latency"] 
        A --> D["get_graph_latency"]
    end
    
    subgraph "Existing Implementations"
        E[IOSCostModel] --> B
        F[RandomCostModel] --> B
        E --> C
        F --> C
        E --> D
        F --> D
    end
    
    subgraph "Custom Implementation"
        G["YourCostModel"] --> B
        G --> C
        G --> D
        G --> H["Custom Logic"]
    end
```

**Sources:** [python/ios/cost_model.py:7-20]()

### Implementing Custom Cost Models

To create a custom cost model, inherit from `CostModel` and implement the three required methods:

The interface methods are:
- `get_stage_latency(stage, batch_size, warmup, number, repeat, profile_stage=False)` - Returns latency for a single stage
- `get_block_latency(block, batch_size, warmup, number, repeat, profile_stage=False)` - Returns latency for a block
- `get_graph_latency(graph, batch_size, warmup, number, repeat, profile_stage=False)` - Returns latency for entire graph

The `stage` parameter in `get_stage_latency` is structured as `List[List[Node]]`, representing sequences of nodes that can execute in parallel.

**Sources:** [python/ios/cost_model.py:12-19]()

### Example Cost Model Patterns

The existing implementations provide patterns for different approaches:

- **Hardware-based (`IOSCostModel`)**: Delegates to actual runtime execution via [python/ios/contrib/ios_runtime.py]()
- **Simulation-based (`RandomCostModel`)**: Uses random values for testing and debugging

**Sources:** [python/ios/cost_model.py:22-49]()

## Dynamic Programming Algorithm Extension

### Core DP Function Structure

The `dop` function implements the main dynamic programming algorithm:

```mermaid
graph TD
    subgraph "dop Function Structure"
        A["dop(s, ...)"] --> B{"Base Case: s == 0"}
        B -->|Yes| C["Return 0.0"]
        B -->|No| D{"Already computed?"}
        D -->|Yes| E["Return dp[s]"]
        D -->|No| F["Initialize dpv = 1e19"]
    end
    
    subgraph "Strategy Evaluation"
        F --> G{"'merge' in opt_type?"}
        G -->|Yes| H["Merge Strategy Loop"]
        H --> I["check_merge"]
        I --> J["Recursive call"]
        
        F --> K{"'parallel' in opt_type?"}
        K -->|Yes| L["Parallel Strategy Loop"]
        L --> M["ending_iterator"]
        M --> N["Recursive call"]
    end
    
    subgraph "Result Selection"
        J --> O["Update dpv if better"]
        N --> O
        O --> P["Store in dp[s]"]
        P --> Q["Return dpv"]
    end
```

**Sources:** [python/ios/optimizer.py:513-594]()

### Key Extension Points

1. **State Representation**: States are represented as bitmasks where each bit represents an operator node [python/ios/optimizer.py:167]()

2. **Transition Generation**: 
   - Merge transitions: [python/ios/optimizer.py:538-553]()
   - Parallel transitions: [python/ios/optimizer.py:574-589]()

3. **Validity Checking**:
   - `check_merge`: Validates operator merging constraints [python/ios/optimizer.py:245-278]()
   - `check_parallel`: Validates parallel execution constraints [python/ios/optimizer.py:281-294]()

**Sources:** [python/ios/optimizer.py:245-294](), [python/ios/optimizer.py:538-589]()

## Advanced Customization Points

### Modifying Chain Decomposition

The graph is decomposed into chains for efficient parallel execution enumeration:

```mermaid
graph LR
    subgraph "Chain Decomposition Process"
        A["graph_chain_decomposition"] --> B["graph_transitive_closure"]
        B --> C["longest_chain"]
        C --> D["sub_graph"]
        D --> E["Repeat until empty"]
    end
    
    subgraph "Supporting Functions"
        F["topological_order"] --> B
        G["transitive_closure_to_graph"] --> C
    end
```

The `ending_iterator` function uses this decomposition to efficiently enumerate valid parallel execution groups [python/ios/optimizer.py:450-510]().

**Sources:** [python/ios/optimizer.py:435-447](), [python/ios/optimizer.py:450-510]()

### Extending Merge Constraints

The `check_merge` function enforces constraints for operator merging:

- Currently only supports Conv layer merging [python/ios/optimizer.py:258]()
- Requires identical input/output resolutions and strides [python/ios/optimizer.py:268-273]()
- Ensures single input dependency [python/ios/optimizer.py:276-277]()

To extend merging support, modify the validation logic in `check_merge`.

**Sources:** [python/ios/optimizer.py:245-278]()

### Custom Stage Construction

The `construct` function builds the optimized graph from DP results:

- Handles merge stages by creating combined Conv operations [python/ios/optimizer.py:662-711]()
- Preserves parallel stages as separate node sequences [python/ios/optimizer.py:713-743]()
- Manages weight copying when `compute_weight=True` [python/ios/optimizer.py:678-705]()

**Sources:** [python/ios/optimizer.py:609-746]()

## Implementation Guidelines

### Debugging and Profiling

The optimizer supports extensive debugging through the `debug_dp_info` parameter:

- State exploration statistics [python/ios/optimizer.py:107-114]()
- Stage latency measurements [python/ios/optimizer.py:173-178]()
- DP decision tracking [python/ios/optimizer.py:179-183]()

Use `graph_dp_summary` for lightweight profiling without actual optimization [python/ios/optimizer.py:17-35]().

**Sources:** [python/ios/optimizer.py:17-35](), [python/ios/optimizer.py:104-184]()

### Performance Considerations

- State space grows exponentially with graph size
- Partitioning controlled by `max_part_size` parameter [python/ios/optimizer.py:79-80]()
- Parallel group limits: `max_num_groups` and `max_group_size` [python/ios/optimizer.py:75-88]()

**Sources:** [python/ios/optimizer.py:132-137]()

---

# Page: Hardware Profiling

# Hardware Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/utilization/main.py](experiments/utilization/main.py)
- [src/ios/profile.cu](src/ios/profile.cu)

</details>



This document covers the hardware profiling capabilities of the IOS system, which uses CUPTI (CUDA Profiling Tools Interface) to collect GPU performance metrics during model execution. The profiling system enables detailed analysis of GPU utilization, memory access patterns, and other hardware events to evaluate the effectiveness of different scheduling strategies.

For information about performance benchmarking and latency measurement, see [Latency Benchmarking](#6.1). For GPU utilization analysis and visualization, see [Utilization Analysis](#6.2).

## CUPTI Integration Architecture

The IOS system integrates CUPTI for low-level GPU profiling through a dedicated C++ module that handles event collection and sampling.

```mermaid
graph TB
    subgraph "Python Layer"
        A["IOSCostModel"] --> B["get_graph_latency()"]
        C["experiments/utilization/main.py"] --> B
    end
    
    subgraph "C++ Runtime"
        D["profile.cu"] --> E["init_profile()"]
        D --> F["sampling_func()"]
        E --> G["cuInit/cuCtxCreate"]
        F --> H["cuptiEventGroupCreate"]
        F --> I["cuptiEventGroupReadEvent"]
    end
    
    subgraph "CUPTI/CUDA"
        J["CUpti_EventGroup"] --> K["Event Collection"]
        L["CUPTI_EVENT_COLLECTION_MODE_CONTINUOUS"] --> K
        M["Hardware Counters"] --> K
    end
    
    B --> D
    G --> J
    H --> J
    I --> K
    K --> N["Event Values"]
    N --> O["stdout/file output"]
```

**CUPTI Profiling Architecture**

The profiling system initializes a CUDA context and creates CUPTI event groups to collect hardware performance metrics in real-time during graph execution.

Sources: [src/ios/profile.cu:36-47](), [src/ios/profile.cu:49-143]()

## Event Collection and Sampling

The profiling system implements continuous event sampling using a dedicated thread that periodically reads hardware counters.

```mermaid
flowchart LR
    subgraph "Initialization Phase"
        A["init_profile()"] --> B["cuInit(0)"]
        B --> C["cuDeviceGet()"]
        C --> D["cuCtxCreate()"]
    end
    
    subgraph "Event Setup"
        E["cuptiEventGroupCreate()"] --> F["cuptiEventGetIdFromName()"]
        F --> G["cuptiEventGroupAddEvent()"]
        G --> H["cuptiEventGroupEnable()"]
    end
    
    subgraph "Sampling Loop"
        I["testStart = 1"] --> J["while(!testComplete)"]
        J --> K["cuptiEventGroupReadEvent()"]
        K --> L["eventVal += eventValues[j]"]
        L --> M["vc.push_back(eventVal)"]
        M --> N["usleep(1)"]
        N --> J
    end
    
    subgraph "Output"
        O["Event Values"] --> P["Timestamp Pairs"]
        P --> Q["printf output"]
    end
    
    D --> E
    H --> I
    M --> O
```

**Event Sampling Flow**

The sampling thread continuously reads event counters at microsecond intervals, storing both event values and timestamps for detailed analysis.

Sources: [src/ios/profile.cu:99-125](), [src/ios/profile.cu:132-133]()

## Experimental Integration

The profiling system integrates with the experimental framework to enable performance comparison between different scheduling strategies.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `IOSCostModel` | Performance measurement interface | Calls profiling through warmup parameter |
| `warmup = 10000 + event_index` | Profiling activation | Magic number enables CUPTI collection |
| `get_graph_latency()` | Execution with profiling | Measures latency while collecting events |
| Sequential vs IOS schedules | Strategy comparison | Different stage configurations for profiling |

The experimental integration uses a special warmup parameter encoding to activate profiling:

```mermaid
graph TD
    A["main()"] --> B["model_a() - Sequential"]
    A --> C["model_a() - IOS Parallel"]
    
    B --> D["stages = [[['1']], [['4']], [['3']], [['2']], [['5']]]"]
    C --> E["stages = [[['1'], ['2']], [['3'], ['4']], [['5']]]"]
    
    D --> F["IOSCostModel.get_graph_latency()"]
    E --> F
    
    F --> G["warmup = 10000 + event_index"]
    G --> H["Enable CUPTI Profiling"]
    H --> I["Execute Graph with Profiling"]
    I --> J["Collect Hardware Events"]
```

**Profiling Integration with Experiments**

The experiment system uses different graph configurations to compare sequential versus parallel scheduling strategies while collecting hardware performance metrics.

Sources: [experiments/utilization/main.py:38-39](), [experiments/utilization/main.py:50-63]()

## Available Profiling Events

The system supports multiple hardware events for comprehensive performance analysis:

| Event Name | Index | Description |
|------------|-------|-------------|
| `active_warps_pm` | 0 | Number of active warps per multiprocessor |
| `l2_subp0_read_sector_misses` | 1 | L2 cache read misses on subpartition 0 |
| `l2_subp0_total_read_sector_queries` | 2 | Total L2 read queries on subpartition 0 |
| `l2_subp1_read_sector_misses` | 3 | L2 cache read misses on subpartition 1 |
| `l2_subp1_total_read_sector_queries` | 4 | Total L2 read queries on subpartition 1 |

Event selection is controlled through command line arguments:

```mermaid
graph LR
    A["--event parameter"] --> B["event2index mapping"]
    B --> C["CUPTI Event ID"]
    C --> D["cuptiEventGetIdFromName()"]
    D --> E["Hardware Counter"]
    
    F["--ename parameter"] --> G["Schedule Selection"]
    G --> H["Sequential/IOS execution"]
```

**Event Selection and Execution**

The profiling system allows selection of specific hardware events and scheduling strategies for targeted performance analysis.

Sources: [experiments/utilization/main.py:24-30](), [experiments/utilization/main.py:34-36]()

## Profiling Output Format

The profiling system generates timestamped event data for analysis:

```mermaid
graph TD
    A["Event Collection"] --> B["std::vector<unsigned long long> vc"]
    A --> C["std::vector<unsigned long long> tvc"]
    
    B --> D["Event Values"]
    C --> E["Timestamps (nanoseconds)"]
    
    D --> F["printf('%llu %llu\n', vc[i], tvc[i])"]
    E --> F
    
    F --> G["Event Value | Timestamp"]
    G --> H["Analysis/Visualization"]
    
    I["Event Statistics"] --> J["Event Name"]
    I --> K["#Stamps"]
    I --> L["Duration"]
    I --> M["Average duration between stamps"]
```

**Profiling Data Output Structure**

The system outputs paired event values and timestamps, along with collection statistics for post-processing and visualization.

Sources: [src/ios/profile.cu:93-96](), [src/ios/profile.cu:127-133]()

## Error Handling and Validation

The profiling system includes comprehensive error checking for both CUDA and CUPTI operations:

```mermaid
graph TB
    A["CUDA Operations"] --> B["CHECK_CU_ERROR macro"]
    C["CUPTI Operations"] --> D["CHECK_CUPTI_ERROR macro"]
    
    B --> E["Print error + exit"]
    D --> F["cuptiGetResultString() + exit"]
    
    G["Memory Allocation"] --> H["malloc() validation"]
    H --> I["NULL check + exit"]
    
    J["Event Reading"] --> K["bytesRead validation"]
    K --> L["Size mismatch check"]
```

**Error Handling in Profiling System**

Robust error checking ensures reliable profiling operation and clear failure diagnostics.

Sources: [src/ios/profile.cu:12-27](), [src/ios/profile.cu:88-91](), [src/ios/profile.cu:106-109]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [experiments/latency/run_expr_batchsize.sh](experiments/latency/run_expr_batchsize.sh)
- [experiments/latency/run_expr_schedules.sh](experiments/latency/run_expr_schedules.sh)
- [experiments/latency/tvm_schedule_configs/inception_v3_None_1.log](experiments/latency/tvm_schedule_configs/inception_v3_None_1.log)
- [experiments/latency/tvm_schedule_configs/nasnet_large_None_1.log](experiments/latency/tvm_schedule_configs/nasnet_large_None_1.log)

</details>



This guide provides essential information for contributors and developers working on the IOS (Inter-Operator Scheduler) codebase. It covers project structure, development workflow, testing procedures, and debugging practices specific to the system implementation.

For information about using the IOS system as an end user, see [Getting Started](#2). For details about the core architecture components, see [Core Architecture](#3).

## Project Structure and Organization

The IOS codebase follows a structured layout that separates Python frontend code, C++ runtime implementation, experimental framework, and build configuration.

### Repository Layout

```mermaid
graph TD
    subgraph "Root Directory"
        A["LICENSE"] --> B["MIT License"]
        C[".gitignore"] --> D["Build artifacts<br/>Python bytecode<br/>IDE files"]
    end
    
    subgraph "Source Code Organization"
        E["python/"] --> F["Python IR System<br/>Model definitions<br/>Optimization engine"]
        G["src/"] --> H["C++ runtime<br/>CUDA kernels<br/>cuDNN integration"]
        I["include/"] --> J["Public C++ headers<br/>API definitions"]
    end
    
    subgraph "Build and Configuration"
        K["CMakeLists.txt"] --> L["Main build script<br/>Dependency detection"]
        M["config.cmake"] --> N["Hardware configuration<br/>Feature flags"]
        O["cmake/"] --> P["Custom CMake modules<br/>FindCUDA.cmake"]
    end
    
    subgraph "Experimental Framework"
        Q["experiments/"] --> R["Latency benchmarks<br/>Utilization analysis<br/>Framework comparisons"]
        S["experiments/latency/"] --> T["Performance evaluation<br/>Schedule comparison<br/>Batch size studies"]
    end
```

**Sources:** [.gitignore:1-138](), [LICENSE:1-22]()

### Development Dependencies

The project requires specific development tools and libraries for building and testing:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| CMake | Build system | [CMakeLists.txt]() |
| CUDA Toolkit | GPU computation | [FindCUDA.cmake]() |
| cuDNN | Neural network primitives | [config.cmake]() |
| TensorRT | Framework integration | [config.cmake]() |
| Python 3.x | Frontend and scripting | [.gitignore:11-135]() |

**Sources:** [.gitignore:11-135]()

## Development Workflow

The development process involves building both Python and C++ components, running experiments, and validating performance improvements.

### Build Process Workflow

```mermaid
flowchart LR
    subgraph "Configuration Phase"
        A["config.cmake"] --> B["Hardware Detection"]
        B --> C["Feature Flags<br/>USE_CUDA<br/>USE_TRT<br/>USE_TENSOR_CORE"]
    end
    
    subgraph "Build Phase"
        C --> D["CMakeLists.txt"]
        D --> E["FindCUDA.cmake<br/>Library Detection"]
        E --> F["Compile C++ Sources<br/>src/ios/<br/>src/trt/"]
        F --> G["Link Shared Libraries<br/>libios_runtime.so<br/>libtrt_runtime.so"]
    end
    
    subgraph "Python Integration"
        G --> H["ctypes Bindings"]
        H --> I["Python Package<br/>python/ios/"]
        I --> J["Development Install<br/>pip install -e ."]
    end
    
    subgraph "Validation"
        J --> K["Unit Tests"]
        K --> L["Experiment Scripts<br/>experiments/latency/"]
        L --> M["Performance Validation"]
    end
```

**Sources:** [.gitignore:19-38](), [.gitignore:133-138]()

### Experimental Development Cycle

The project includes a comprehensive experimental framework for validating optimizations and comparing against other frameworks.

```mermaid
graph TB
    subgraph "Experiment Design"
        A["run_expr_schedules.sh"] --> B["Schedule Comparison<br/>sequential, greedy<br/>dp_merge, dp_parallel<br/>dp_parallel_merge"]
        C["run_expr_batchsize.sh"] --> D["Batch Size Analysis<br/>1, 16, 32, 64, 128"]
    end
    
    subgraph "Model Testing"
        E["Model Selection"] --> F["inception_v3<br/>randwire<br/>nasnet<br/>squeezenet"]
        F --> G["TVM Configuration<br/>*.log files"]
        G --> H["Schedule Tuning<br/>Auto-tuning results"]
    end
    
    subgraph "Execution Pipeline"
        B --> I["main.py"]
        D --> I
        I --> J["Performance Collection<br/>Latency measurement<br/>GPU utilization"]
        J --> K["Result Analysis<br/>outputs/ directory<br/>summary files"]
    end
    
    subgraph "Validation"
        K --> L["Framework Comparison<br/>TRT, TVM, TASO"]
        L --> M["Performance Regression<br/>Detection"]
        M --> N["CI/CD Integration"]
    end
```

**Sources:** [experiments/latency/run_expr_schedules.sh:1-18](), [experiments/latency/run_expr_batchsize.sh:1-18]()

## Code Organization and Development Patterns

### Python Package Structure

The Python frontend follows a modular design with clear separation between IR definition, optimization, and runtime integration.

```mermaid
graph TD
    subgraph "ios Python Package"
        A["__init__.py"] --> B["Public API<br/>placeholder()<br/>conv2d()<br/>pool2d()"]
        C["ir.py"] --> D["Intermediate Representation<br/>Graph, Block, Node<br/>Value definitions"]
        E["optimizer.py"] --> F["Dynamic Programming<br/>Schedule generation<br/>Cost model integration"]
        G["cost_model.py"] --> H["IOSCostModel<br/>RandomCostModel<br/>Hardware profiling"]
    end
    
    subgraph "Model Definitions"
        I["models/"] --> J["common.py<br/>Shared utilities<br/>Layer definitions"]
        J --> K["ResNet<br/>RandWire<br/>NASNet<br/>SqueezeNet"]
    end
    
    subgraph "Runtime Integration"
        L["contrib/"] --> M["ios_runtime.py<br/>ctypes interface"]
        M --> N["trt_runtime.py<br/>TensorRT bridge"]
        N --> O["ctypes_utils.py<br/>Shared utilities"]
    end
    
    A --> C
    A --> E
    E --> G
    M --> A
    I --> A
```

**Sources:** [.gitignore:11-14]()

### C++ Runtime Architecture

The C++ runtime implements GPU execution with CUDA kernels and cuDNN integration.

```mermaid
graph TB
    subgraph "Core Runtime"
        A["ios_runtime.cu"] --> B["Graph Execution<br/>Scheduling<br/>Memory management"]
        C["ops.cu"] --> D["CUDA Kernels<br/>Convolution<br/>Pooling<br/>Activation"]
        E["profile.cu"] --> F["CUPTI Integration<br/>Performance metrics<br/>Utilization tracking"]
    end
    
    subgraph "TensorRT Integration"
        G["trt_runtime/"] --> H["TensorRT Bridge<br/>Engine creation<br/>Inference execution"]
        H --> I["Framework comparison<br/>Baseline performance"]
    end
    
    subgraph "Shared Infrastructure"
        J["utils/"] --> K["Memory utilities<br/>Error handling<br/>Debug support"]
        K --> L["Profiling helpers<br/>Timer utilities"]
    end
    
    B --> C
    B --> E
    B --> K
    H --> K
    C --> F
```

**Sources:** [.gitignore:17]()

## Testing and Validation Framework

### Experiment Execution

The experimental framework provides systematic performance evaluation across different models, batch sizes, and optimization strategies.

#### Schedule Comparison Testing

The schedule comparison experiments evaluate different optimization strategies:

```bash
# From run_expr_schedules.sh
models="inception_v3 randwire nasnet squeezenet"
opt_types="sequential greedy dp_merge dp_parallel dp_parallel_merge"
```

Each experiment combination is executed with:
- Model specification (`--model`)
- Batch size (`--bs`)
- Optimization type (`--opt_type`)
- Device target (`--device v100`)
- Experiment name (`--ename schedule`)

**Sources:** [experiments/latency/run_expr_schedules.sh:2-3]()

#### Batch Size Analysis

The batch size experiments focus on scalability analysis:

```bash
# From run_expr_batchsize.sh
models="inception_v3"
opt_types="sequential trt dp_parallel_merge"
# Batch sizes: 1 16 32 64 128
```

This provides insights into:
- Memory scaling behavior
- Throughput optimization
- Framework comparison at different scales

**Sources:** [experiments/latency/run_expr_batchsize.sh:2-3]()

### TVM Integration and Auto-tuning

The project includes extensive TVM configuration files that store auto-tuned schedules for different operations and models.

| Model | Configuration File | Operations Covered |
|-------|-------------------|-------------------|
| NASNet Large | `nasnet_large_None_1.log` | Depthwise conv, standard conv |
| Inception v3 | `inception_v3_None_1.log` | Multi-scale convolutions |

Each log entry contains:
- Operator configuration (`topi_nn_conv2d`, `topi_nn_depthwise_conv2d_nchw`)
- Tensor shapes and data types
- Tiling strategies (`tile_f`, `tile_y`, `tile_x`, `tile_rc`)
- Unrolling parameters (`auto_unroll_max_step`, `unroll_explicit`)
- Performance results and validation scores

**Sources:** [experiments/latency/tvm_schedule_configs/nasnet_large_None_1.log:1-52](), [experiments/latency/tvm_schedule_configs/inception_v3_None_1.log:1-44]()

## Development Environment Setup

### Build Configuration

The build system supports multiple hardware configurations and optional features:

```cmake
# Key configuration options in config.cmake
set(USE_CUDA ON)           # Enable CUDA support
set(USE_TRT ON)            # Enable TensorRT integration
set(USE_TENSOR_CORE ON)    # Enable Tensor Core usage
set(FLOAT32 ON)            # Enable FP32 precision
set(FLOAT16 OFF)           # Disable FP16 precision
set(INT8 OFF)              # Disable INT8 quantization
```

### Ignored Files and Build Artifacts

The development environment excludes specific files from version control:

| Category | Pattern | Purpose |
|----------|---------|---------|
| Build outputs | `build/`, `cmake-build-debug/` | Compiled binaries |
| Python bytecode | `__pycache__/`, `*.py[cod]` | Runtime artifacts |
| Shared libraries | `*.so` | Native libraries |
| IDE files | `.vscode`, `.idea/` | Editor configuration |
| Experiment outputs | `**/outputs`, `**/*_ignore` | Result files |

**Sources:** [.gitignore:1-138]()

## Debugging and Profiling

### GPU Profiling Integration

The system includes CUPTI integration for detailed GPU performance analysis:

```cpp
// profile.cu provides:
// - Kernel execution timing
// - Memory transfer profiling  
// - GPU utilization metrics
// - Active warp tracking
```

### Experiment Result Analysis

Experiment scripts generate summary files for performance analysis:

```bash
# From experiment scripts
echo "Summaries: "
cat $(find outputs/. | grep "summary" | grep "$ename")
```

Results include:
- Latency measurements across different configurations
- Framework comparison metrics
- GPU utilization statistics
- Memory usage patterns

**Sources:** [experiments/latency/run_expr_schedules.sh:16-17](), [experiments/latency/run_expr_batchsize.sh:16-17]()

## Contributing Guidelines

### Code Organization Principles

1. **Separation of Concerns**: Python frontend handles graph construction and optimization, C++ runtime handles execution
2. **Modular Design**: Clear interfaces between IR system, optimizer, and runtime
3. **Comprehensive Testing**: Experimental framework validates all changes
4. **Performance Focus**: All modifications must demonstrate performance improvements

### Development Workflow

1. **Environment Setup**: Configure build system with appropriate hardware flags
2. **Code Changes**: Implement modifications in appropriate language layer
3. **Build Validation**: Ensure clean compilation of both Python and C++ components
4. **Experimental Validation**: Run relevant experiment scripts to validate performance
5. **Result Analysis**: Compare against baseline performance metrics

### File Organization Standards

- Python modules in `python/` directory with clear API boundaries
- C++ implementation in `src/` with public headers in `include/`
- Experimental scripts in `experiments/` with consistent naming conventions
- Build configuration centralized in root-level CMake files

**Sources:** [.gitignore:1-138](), [LICENSE:1-22]()