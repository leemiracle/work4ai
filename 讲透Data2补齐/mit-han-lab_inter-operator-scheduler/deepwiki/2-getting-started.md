<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/inter-operator-scheduler · page 2 Getting Started · fetched 2026-11-22 -->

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

