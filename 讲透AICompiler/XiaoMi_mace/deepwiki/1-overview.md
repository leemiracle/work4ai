<!-- source: DeepWiki mcp.deepwiki.com · repo XiaoMi/mace · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [JOBS.md](JOBS.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/development/how_to_debug.rst](docs/development/how_to_debug.rst)
- [docs/installation/env_requirement.rst](docs/installation/env_requirement.rst)
- [docs/installation/manual_setup.rst](docs/installation/manual_setup.rst)
- [docs/introduction.rst](docs/introduction.rst)
- [docs/mace-logo.png](docs/mace-logo.png)
- [docs/user_guide/advanced_usage.rst](docs/user_guide/advanced_usage.rst)
- [docs/user_guide/advanced_usage_cmake.rst](docs/user_guide/advanced_usage_cmake.rst)
- [docs/user_guide/basic_usage.rst](docs/user_guide/basic_usage.rst)
- [docs/user_guide/basic_usage_cmake.rst](docs/user_guide/basic_usage_cmake.rst)
- [docs/user_guide/benchmark.rst](docs/user_guide/benchmark.rst)
- [docs/zh/installation/env_requirement.rst](docs/zh/installation/env_requirement.rst)
- [docs/zh/user_guide/basic_usage.rst](docs/zh/user_guide/basic_usage.rst)
- [mace/codegen/BUILD.bazel](mace/codegen/BUILD.bazel)
- [mace/codegen/tools/gen_version_source.sh](mace/codegen/tools/gen_version_source.sh)
- [mace/libmace/engines/base_engine.cc](mace/libmace/engines/base_engine.cc)
- [mace/libmace/engines/base_engine.h](mace/libmace/engines/base_engine.h)
- [mace/libmace/mace_engine.cc](mace/libmace/mace_engine.cc)
- [mace/ops/opencl/cl/space_to_depth.cl](mace/ops/opencl/cl/space_to_depth.cl)
- [mace/ops/opencl/image/space_to_depth.h](mace/ops/opencl/image/space_to_depth.h)
- [test/ccbenchmark/mace/ops/space_to_depth_benchmark.cc](test/ccbenchmark/mace/ops/space_to_depth_benchmark.cc)
- [test/ccunit/mace/ops/space_to_depth_test.cc](test/ccunit/mace/ops/space_to_depth_test.cc)

</details>



MACE (Mobile AI Compute Engine) is a deep learning inference framework optimized for mobile and embedded devices. It provides a high-performance, low-power solution for running neural network models on heterogeneous computing platforms including Android, iOS, Linux, and Windows devices.

This page provides a comprehensive overview of the MACE architecture, its core components, and how they interact together. MACE is designed with the following key objectives:

- **Performance**: Optimized with NEON, OpenCL, and Hexagon DSP, and incorporates the Winograd algorithm to accelerate convolution operations
- **Power efficiency**: Supports chip-dependent power options like big.LITTLE scheduling and Adreno GPU hints
- **UI responsiveness**: Automatically breaks OpenCL kernels into smaller units to maintain responsive UIs
- **Memory optimization**: Implements graph-level memory allocation and buffer reuse strategies
- **Model protection**: Provides model encryption through code conversion and constant obfuscation
- **Cross-platform support**: Works across various SoCs and platforms
- **Framework compatibility**: Supports TensorFlow, Caffe, and ONNX model formats

Sources: [README.md:20-48](). [README_zh.md:18-38]()

## System Architecture

```mermaid
graph TD
    subgraph "Model Conversion Pipeline"
        converter["Model Converter\nconverter.py"]
        transformer["Transformer"]
        model_formats["Framework Adapters\n(TF, Caffe, ONNX)"]
        validation["Validation System"]
        
        converter --> transformer
        transformer --> model_formats
        converter --> validation
    end
    
    subgraph "Core Runtime"
        engine["MaceEngine"]
        tensor["Tensor & Workspace"]
        ops["Operations Library"]
        
        engine --> tensor
        engine --> ops
    end
    
    subgraph "Hardware Backends"
        runtime["Runtime System"]
        cpu["CPU Runtime"]
        opencl["OpenCL GPU Runtime"]
        hexagon["Hexagon DSP Runtime"]
        apu["APU Runtime"]
        
        runtime --> cpu
        runtime --> opencl
        runtime --> hexagon
        runtime --> apu
    end
    
    subgraph "Optimization Systems"
        tuner["Parameter Tuner"]
        quantization["Quantization"]
        
        tuner --> runtime
        quantization --> converter
        quantization --> ops
    end
    
    converter ==> engine
    engine --> runtime
    
    classDef primary stroke-width:2px;
    class converter,transformer,engine,tensor,runtime,ops primary;
```

The MACE architecture consists of four main components:

1. **Model Conversion Pipeline**: Transforms models from various deep learning frameworks into MACE's internal format
2. **Core Runtime**: Manages the execution of models, including tensor management and operation execution
3. **Hardware Backends**: Provides optimized implementations for different hardware (CPU, GPU, DSP, APU)
4. **Optimization Systems**: Includes parameter tuning and quantization mechanisms

Sources: [README.md:20-48](). [docs/introduction.rst:10-31](). [docs/user_guide/advanced_usage.rst:7-13]()

## Data Flow and Execution Pipeline

```mermaid
flowchart LR
    subgraph "Model Conversion"
        input_model["Input Model\n(TF/Caffe/ONNX)"] --> converter["tools/converter.py"]
        converter --> framework_converter["Framework-Specific Converter"]
        framework_converter --> transformer["Transformer"]
        transformer --> model_pb["MACE Model\n(.pb/.data files)"]
    end
    
    subgraph "Model Execution"
        model_pb --> mace_engine["MaceEngine"]
        mace_engine --> memory_mgmt["Memory Management\n(Workspace)"]
        mace_engine --> op_exec["Operation Execution"]
        memory_mgmt --> tensor_mgmt["Tensor Management"]
        op_exec --> delegation["Hardware Delegation"]
        delegation --> cpu_ops["CPU Operations"]
        delegation --> gpu_ops["GPU Operations"]
        delegation --> dsp_ops["DSP Operations"]
        delegation --> apu_ops["APU Operations"]
        tensor_mgmt --> output["Output Tensors"]
    end
    
    classDef primary stroke-width:2px;
    class converter,mace_engine,op_exec,delegation primary;
```

This diagram illustrates the data flow through MACE:

1. **Model Conversion**: Input models from frameworks like TensorFlow, Caffe, or ONNX are converted through `converter.py`, which invokes framework-specific converters and transformers to produce MACE model files (.pb and .data)

2. **Model Execution**: The MaceEngine loads the converted model, manages memory through Workspace, executes operations, and delegates computation to the appropriate hardware backend

Sources: [docs/user_guide/basic_usage.rst:304-376](). [docs/user_guide/advanced_usage.rst:31-72](). [mace/libmace/mace_engine.cc:77-145]()

## Core Classes and Relationships

```mermaid
classDiagram
    class MaceEngine {
        +Run(inputs, outputs)
        +Init(net_def, inputs, outputs, config)
        +ReleaseIntermediateBuffer()
    }
    
    class BaseEngine {
        +Init()
        +Forward()
        +BeforeRun()
        +Run()
        +AfterRun()
    }
    
    class Tensor {
        -shape_
        -buffer_
        -data_format_
        +Resize(shape)
        +data<T>()
        +mutable_data<T>()
    }
    
    class Workspace {
        -tensor_map_
        -tensor_buffer_
        +CreateTensor()
        +GetTensor()
    }
    
    class Operation {
        +Run(context)
    }
    
    class Runtime {
        +Init()
        +AllocateBufferForTensor()
    }
    
    class MaceTensor {
        -shape_
        -data_
        +data()
        +shape()
    }
    
    MaceEngine --> BaseEngine : implements
    BaseEngine --> Runtime : uses
    BaseEngine --> Workspace : uses
    Workspace o-- Tensor : contains
    BaseEngine --> Operation : executes
    MaceEngine --> MaceTensor : uses for I/O
    
    class CPURuntime {
    }
    
    class OpenCLRuntime {
    }
    
    class HexagonRuntime {
    }
    
    class APURuntime {
    }
    
    Runtime <|-- CPURuntime
    Runtime <|-- OpenCLRuntime
    Runtime <|-- HexagonRuntime
    Runtime <|-- APURuntime
```

Key classes in the MACE framework:

- **MaceEngine**: The main interface for users to run models
- **BaseEngine**: The internal implementation of MaceEngine
- **Tensor**: Represents a multidimensional array of data
- **Workspace**: Manages tensors and memory allocation
- **Operation**: Base class for all operations (layers) in a model
- **Runtime**: Abstract interface for different hardware backends
- **MaceTensor**: User-facing tensor class used for inputs and outputs

Sources: [mace/libmace/mace_engine.cc:26-152](). [mace/libmace/engines/base_engine.h:34-99](). [mace/libmace/engines/base_engine.cc:40-211]()

## Key Components

### Model Conversion Pipeline

The model conversion pipeline transforms models from popular frameworks like TensorFlow, Caffe, and ONNX into MACE's internal format. This process involves several steps:

1. **Framework-specific Conversion**: Each supported framework has a dedicated converter
2. **Transformation**: The transformer applies optimizations like operator fusion
3. **Validation**: The validation system verifies the converted model's correctness
4. **Output Generation**: The pipeline generates model graph and weight files

The conversion is configured using a YAML deployment file that specifies model details and conversion options.

Sources: [docs/user_guide/basic_usage.rst:93-141](). [docs/user_guide/advanced_usage.rst:13-42]()

### Core Runtime System

The core runtime system is responsible for executing the converted models:

| Component | Description |
|-----------|-------------|
| MaceEngine | Main entry point that manages model execution |
| Tensor | Represents multi-dimensional data with support for different memory formats |
| Workspace | Manages tensor allocation and memory optimization |
| Operations | Implementations of neural network layers and operations |

The MaceEngine class provides a user-friendly API for loading models and running inference.

Sources: [mace/libmace/mace_engine.cc:153-231](). [docs/user_guide/basic_usage.rst:299-376]()

### Hardware Backends

MACE supports multiple hardware backends through its runtime abstraction:

| Backend | Description |
|---------|-------------|
| CPU | Uses ARM NEON for optimization; works on all devices |
| GPU | Uses OpenCL for GPU acceleration; includes tuning for specific SoCs |
| DSP | Supports Qualcomm Hexagon DSP for specialized acceleration |
| APU | Supports dedicated AI accelerators on certain SoCs |

Each backend implements optimized versions of operations for its specific hardware. The runtime system automatically dispatches operations to the appropriate backend based on the configuration.

Sources: [README.md:23-27](). [docs/user_guide/advanced_usage.rst:338-429]()

### Optimization Systems

MACE includes several optimization techniques to improve performance and efficiency:

1. **Parameter Tuning**: Automatically tunes OpenCL kernels for specific devices
2. **Quantization**: Supports model quantization to reduce size and improve performance
3. **Memory Optimization**: Implements buffer reuse and release strategies
4. **Operation Fusion**: Combines multiple operations to reduce memory transfers

These optimizations can be configured in the model deployment file and through the API.

Sources: [docs/user_guide/advanced_usage.rst:430-518](). [docs/user_guide/advanced_usage.rst:576-618]()

## Model Execution Workflow

The typical workflow for using MACE involves:

1. **Convert a model** using the converter tool with a deployment YAML file
2. **Build MACE library** for the target platform
3. **Load the model** using MaceEngine
4. **Prepare input data** in MaceTensor format
5. **Run inference** with the MaceEngine::Run method
6. **Process outputs** from the resulting MaceTensor objects

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Engine as "MaceEngine"
    participant Tensors as "Tensor Management"
    participant Ops as "Operations"
    participant HW as "Hardware Backend"
    
    App->>Engine: Create(config)
    App->>Engine: Init(model, inputs, outputs)
    App->>Engine: Run(input_tensors, output_tensors)
    activate Engine
    Engine->>Tensors: Allocate input/output tensors
    Engine->>Ops: Schedule operations
    activate Ops
    Ops->>HW: Delegate computation
    activate HW
    HW-->>Ops: Complete computation
    deactivate HW
    Ops-->>Engine: Complete execution
    deactivate Ops
    Engine-->>App: Return results
    deactivate Engine
    App->>Engine: ReleaseIntermediateBuffer() (optional)
```

This sequence diagram shows how an application interacts with MACE to perform inference, including optional memory optimization steps.

Sources: [docs/user_guide/basic_usage.rst:94-177](). [docs/user_guide/basic_usage.rst:299-376]()

## Common Use Cases

### Basic Model Inference

```cpp
// 1. Create MaceEngine instance with configuration
MaceEngineConfig config;
std::shared_ptr<MaceEngine> engine;

// 2. Initialize engine with model
CreateMaceEngineFromProto(model_graph_proto,
                         model_graph_proto_size,
                         model_weights_data,
                         model_weights_data_size,
                         input_names,
                         output_names,
                         device_type,
                         &engine);

// 3. Prepare input and output tensors
std::map<std::string, MaceTensor> inputs;
std::map<std::string, MaceTensor> outputs;
// Fill inputs with data...

// 4. Run inference
engine->Run(inputs, &outputs);

// 5. Process outputs...
```

This pattern represents the most common usage of MACE for running inference on a converted model.

Sources: [docs/user_guide/basic_usage.rst:304-376]()

### Model Optimization

MACE provides several ways to optimize models for mobile deployment:

1. **Quantization**: Reduces precision to improve performance and reduce size
   ```yaml
   quantize_large_weights: 1
   ```

2. **Half-precision storage**: Stores weights in FP16 format while computing in FP32
   ```yaml
   data_type: fp16_fp32
   ```

3. **Memory optimization**: Releases intermediate buffers between inferences
   ```cpp
   engine->ReleaseIntermediateBuffer();
   ```

4. **Shared memory**: Allows multiple engines to share intermediate memory
   ```cpp
   CreateMaceEngineFromProto(..., &engine_B, nullptr, engine_A.get());
   ```

Sources: [docs/user_guide/advanced_usage.rst:576-663](). [mace/libmace/mace_engine.cc:225-226]()

## Performance Considerations

MACE provides tools for benchmarking and profiling model performance:

```bash
python tools/converter.py run --config=/path/to/model_file.yml --benchmark
```

The benchmark tool provides detailed statistics on:
- Overall model execution time
- Per-operation execution time
- Memory usage
- Computation efficiency (GMACPS - Giga Multiply-Accumulate Per Second)

For optimal performance, MACE recommends:
- Using the appropriate hardware backend for your model
- Tuning for specific SoCs when using GPU
- Properly configuring thread settings and CPU affinity
- Considering quantization for large models

Sources: [docs/user_guide/benchmark.rst:8-156](). [docs/user_guide/advanced_usage.rst:444-483]()

## Deployment Considerations

When deploying MACE in production applications, consider:

1. **Library size**: Customize the build to include only required components
   ```bash
   bash tools/bazel_build_standalone_lib.sh -abi=arm64-v8a -runtimes=cpu,gpu
   ```

2. **Model protection**: Convert models to C++ code or use obfuscation
   ```yaml
   model_graph_format: code
   model_data_format: code
   obfuscate: 1
   ```

3. **Memory usage**: Use memory optimization techniques for constrained environments
   ```cpp
   engine->ReleaseIntermediateBuffer();
   ```

4. **Error handling**: Implement proper fallback strategies
   ```cpp
   if (create_engine_status != MaceStatus::MACE_SUCCESS) {
     // Fall back to CPU implementation
   }
   ```

Sources: [docs/user_guide/advanced_usage.rst:176-240](). [docs/user_guide/advanced_usage.rst:521-574]()

---

